import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_CEILING
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Invalid(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Invalid(message)


def shape(value, required, optional=()):
    need(isinstance(value, dict), 'expected an object')
    need(set(required) <= value.keys(), f'missing fields: {sorted(set(required) - value.keys())}')
    need(value.keys() <= set(required) | set(optional), f'unknown fields: {sorted(value.keys() - set(required) - set(optional))}')


def number(value, name, minimum=0, maximum=None, nullable=False, integer=False):
    if value is None and nullable:
        return None
    need(isinstance(value, (int, float, Decimal)) and not isinstance(value, bool), f'{name}: expected a number')
    result = Decimal(str(value))
    need(result.is_finite() and result >= minimum, f'{name}: expected finite number >= {minimum}')
    need(maximum is None or result <= maximum, f'{name}: exceeds {maximum}')
    need(not integer or result == result.to_integral_value(), f'{name}: expected integer')
    return result


def string(value, name):
    need(isinstance(value, str) and bool(value.strip()), f'{name}: expected nonempty string')
    return value


def instant(value):
    string(value, 'timestamp')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as error:
        raise Invalid(f'invalid timestamp: {value}') from error
    need(parsed.tzinfo is not None, 'timestamps need an explicit UTC offset')
    return parsed.astimezone(timezone.utc)


def window(value):
    shape(value, ('start', 'end'))
    start, end = instant(value['start']), instant(value['end'])
    need(end > start, 'window end must follow start')
    return start, end


def seconds(start, end):
    delta = end - start
    return Decimal(delta.days * 86400 + delta.seconds) + Decimal(delta.microseconds) / 1000000


def local_file(value, base):
    string(value, 'local evidence path')
    path = Path(value)
    path = path if path.is_absolute() else base / path
    need(path.is_file(), f'local evidence file missing: {path}')
    return path


def provenance(value, base):
    shape(value, ('status', 'source', 'selection', 'query', 'result_path', 'executed_at', 'assumptions', 'limitations', 'visual'))
    need(value['status'] in ('measured', 'derived', 'modeled', 'unavailable', 'failed'), 'invalid provenance status')
    for key in ('source', 'selection', 'visual'):
        string(value[key], key)
    for key in ('assumptions', 'limitations'):
        need(isinstance(value[key], list), f'{key}: expected list')
        for entry in value[key]:
            string(entry, key)
    if value['query'] is not None:
        string(value['query'], 'query')
    if value['result_path'] is not None:
        local_file(value['result_path'], base)
    if value['executed_at'] is not None:
        instant(value['executed_at'])
    if value['status'] == 'measured':
        need(all(value[key] is not None for key in ('query', 'result_path', 'executed_at')), 'measured evidence needs executed query, result and timestamp')
    if value['status'] == 'modeled':
        need(bool(value['assumptions']), 'modeled evidence needs explicit assumptions')
    if value['status'] in ('unavailable', 'failed'):
        need(bool(value['limitations']), 'unavailable/failed evidence needs a limitation')
    return value


def traffic(value, base):
    shape(value, ('window', 'step_seconds', 'unit', 'quantity', 'missing', 'series_disjoint', 'series', 'provenance'))
    proof = provenance(value['provenance'], base)
    need(proof['status'] in ('measured', 'derived', 'modeled'), 'unavailable evidence cannot supply traffic')
    start, end = window(value['window'])
    step = number(value['step_seconds'], 'step_seconds', minimum=1, integer=True)
    duration = seconds(start, end)
    need(duration % step == 0, 'window must contain whole buckets')
    count = int(duration / step)
    need(count <= 1000000, 'window exceeds 1000000 buckets')
    need(value['unit'] in ('count', 'count/second', 'count/minute'), 'traffic unit must be count, count/second or count/minute')
    string(value['quantity'], 'quantity')
    need(value['missing'] in ('unknown', 'reject'), 'missing policy must be unknown or reject')
    need(value['series_disjoint'] is True, 'confirm series represent disjoint counted populations before summing')
    need(isinstance(value['series'], list) and bool(value['series']), 'traffic needs at least one series')
    identities, values = set(), []
    for series in value['series']:
        shape(series, ('id', 'buckets'))
        identity = string(series['id'], 'series id')
        need(identity not in identities, f'duplicate series id: {identity}')
        identities.add(identity)
        need(isinstance(series['buckets'], list), 'buckets must be a list')
        buckets = {}
        for bucket in series['buckets']:
            shape(bucket, ('start', 'end', 'value'))
            left, right = window({'start': bucket['start'], 'end': bucket['end']})
            offset = seconds(start, left)
            need(start <= left < right <= end and seconds(left, right) == step and offset % step == 0, 'buckets must align, not overlap, and match step/window')
            index = int(offset / step)
            need(index not in buckets, 'duplicate or overlapping bucket')
            sample = number(bucket['value'], 'bucket value', nullable=True)
            divisor = step if value['unit'] == 'count' else (Decimal(60) if value['unit'] == 'count/minute' else Decimal(1))
            buckets[index] = None if sample is None else sample / divisor
        values.append(buckets)
    known = sum(sample is not None for series in values for sample in series.values())
    complete = known == count * len(values)
    need(complete or value['missing'] == 'unknown', 'missing buckets or null measurements')
    combined = []
    observed_total, lower_peak = Decimal(0), Decimal(0)
    for index in range(count):
        samples = [series.get(index) for series in values]
        observed = sum((sample for sample in samples if sample is not None), Decimal(0))
        observed_total += observed * step
        lower_peak = max(lower_peak, observed)
        combined.append({'start': (start + timedelta(seconds=int(step) * index)).isoformat(), 'rate': observed if all(sample is not None for sample in samples) else None, 'observed_rate': observed})
    return {'window': value['window'], 'status': proof['status'], 'quantity': value['quantity'], 'rate_unit': f"{value['quantity']}/second", 'window_seconds': duration, 'complete': complete, 'coverage_fraction': Decimal(known) / (count * len(values)), 'observed_total': observed_total, 'total': observed_total if complete else None, 'average_rate': observed_total / duration if complete else None, 'peak_bucket_average_rate': lower_peak if complete else None, 'observed_peak_lower_bound': lower_peak, 'step_seconds': step, 'buckets': combined, 'provenance': proof}


def capacity(value, base):
    shape(value, ('window', 'unit', 'baseline_average', 'baseline_peak', 'eligible_actions', 'eligible_peak_actions_per_second', 'exposure', 'requests_per_action', 'throughput_per_pod', 'headroom_fraction', 'minimum_pods', 'current_pods', 'maximum_pods', 'provenance'))
    proof = provenance(value['provenance'], base)
    need(proof['status'] == 'modeled', 'capacity must be labeled modeled')
    start, end = window(value['window'])
    need(value['unit'] == 'requests/second', 'capacity rates must use requests/second')
    baseline_average, baseline_peak, actions, peak_actions, throughput = [number(value[key], key, nullable=True) for key in ('baseline_average', 'baseline_peak', 'eligible_actions', 'eligible_peak_actions_per_second', 'throughput_per_pod')]
    need(throughput is None or throughput > 0, 'throughput must be positive or null')
    need(baseline_average is None or baseline_peak is None or baseline_peak >= baseline_average, 'baseline peak cannot be below average')
    need(actions is None or peak_actions is None or peak_actions >= actions / seconds(start, end), 'eligible peak cannot be below average')
    exposure = number(value['exposure'], 'exposure', maximum=1)
    calls = number(value['requests_per_action'], 'requests_per_action')
    reserve = number(value['headroom_fraction'], 'headroom_fraction', maximum=1)
    need(reserve < 1, 'headroom_fraction must be less than 1')
    minimum, current, maximum = [number(value[key], key, integer=True) for key in ('minimum_pods', 'current_pods', 'maximum_pods')]
    need(maximum >= minimum and maximum >= current, 'maximum_pods must cover minimum/current pods')
    increment_average = None if actions is None else actions / seconds(start, end) * exposure * calls
    increment_peak = None if peak_actions is None else peak_actions * exposure * calls
    average = None if baseline_average is None or increment_average is None else baseline_average + increment_average
    peak = None if baseline_peak is None or increment_peak is None else baseline_peak + increment_peak
    pods = None if peak is None or throughput is None else max(int((peak / (throughput * (1 - reserve))).to_integral_value(rounding=ROUND_CEILING)), int(minimum))
    return {'window': value['window'], 'status': 'modeled', 'rate_unit': value['unit'], 'increment_average': increment_average, 'increment_peak': increment_peak, 'forecast_average': average, 'forecast_peak': peak, 'required_pods': pods, 'additional_pods': None if pods is None else max(0, pods - int(current)), 'exceeds_maximum': None if pods is None else pods > maximum, 'unknowns': [key for key in ('baseline_average', 'baseline_peak', 'eligible_actions', 'eligible_peak_actions_per_second', 'throughput_per_pod') if value[key] is None], 'peak_interpretation': 'conservative sum of baseline and incremental peaks, not a jointly observed peak', 'provenance': proof}


def storage(value, base):
    shape(value, ('window', 'unit', 'retained_records', 'bytes_per_record', 'backfill', 'free_bytes', 'reserve_fraction', 'provenance'))
    proof = provenance(value['provenance'], base)
    need(proof['status'] == 'modeled', 'storage must be labeled modeled')
    retained_window = window(value['window'])
    need(value['unit'] == 'bytes', 'storage unit must be bytes')
    records = number(value['retained_records'], 'retained_records', nullable=True, integer=True)
    size = number(value['bytes_per_record'], 'bytes_per_record', nullable=True)
    free = number(value['free_bytes'], 'free_bytes', nullable=True)
    reserve = number(value['reserve_fraction'], 'reserve_fraction', maximum=1)
    need(reserve < 1, 'reserve_fraction must be less than 1')
    need(isinstance(value['backfill'], list), 'backfill must be a list')
    intervals, extra = [retained_window], Decimal(0)
    for item in value['backfill']:
        shape(item, ('start', 'end', 'bytes'))
        left, right = window({'start': item['start'], 'end': item['end']})
        need(all(right <= start or left >= end for start, end in intervals), 'backfill overlaps retained records or other backfill')
        intervals.append((left, right))
        extra += number(item['bytes'], 'backfill bytes', integer=True)
    growth = None if records is None or size is None else (records * size + extra).to_integral_value(rounding=ROUND_CEILING)
    usable = None if free is None else free * (1 - reserve)
    deficit = None if growth is None or usable is None else max(Decimal(0), growth - usable)
    return {'window': value['window'], 'status': 'modeled', 'unit': 'bytes', 'retained_growth': growth, 'usable_space': usable, 'additional_usable_bytes': deficit, 'additional_raw_bytes': None if deficit is None else (deficit / (1 - reserve)).to_integral_value(rounding=ROUND_CEILING), 'provenance': proof}


def calculate(document, base):
    shape(document, ('schema_version',), ('traffic', 'capacity', 'storage'))
    need(type(document['schema_version']) is int and document['schema_version'] == 1, 'schema_version must be 1')
    need(len(document) > 1, 'supply traffic, capacity or storage')
    return {'schema_version': 1, **{name: function(document[name], base) for name, function in (('traffic', traffic), ('capacity', capacity), ('storage', storage)) if name in document}}


def prose_lines(text):
    active = None
    for line in text.splitlines():
        match = re.match(r'^\s{0,3}(`{3,}|~{3,})', line)
        if match:
            marker = match.group(1)
            if active is None:
                active = marker
            elif marker[0] == active[0] and len(marker) >= len(active):
                active = None
        elif active is None:
            yield line


def headings(text):
    return [match.group(1).strip().rstrip('#').rstrip() for line in prose_lines(text) if (match := re.match(r'^##\s+(.+)$', line))]


def check_report(path, template, override, evidence):
    document = path.read_text()
    need(bool(document.strip()), 'report is empty')
    expected = None
    if override:
        expected = read_json(override)
        need(isinstance(expected, list) and all(isinstance(item, str) and item.strip() for item in expected), 'heading override must be a JSON string list')
    elif template != 'custom':
        filename = 'rfc.md' if template == 'rfc' else 'investigation-result.md'
        expected = headings((Path(__file__).resolve().parents[1] / 'generic' / filename).read_text())
    if expected is not None:
        need(headings(document) == expected, f'expected H2 headings in this order: {expected}')
    checked = 0
    for line in prose_lines(document):
        for match in re.finditer(r'!?\[[^\]]*\]\((<[^>]+>|[^\s)]+)(?:\s+[\"\'][^)]*)?\)', line):
            target = match.group(1).strip('<>')
            if target.startswith('#') or re.match(r'^(?:https?|mailto|data|app|codex)\:', target):
                continue
            target = unquote(urlsplit(target).path) if not re.search(r':\d+$', target) else unquote(target.split('#')[0])
            anchored = re.fullmatch(r'(.+):(\d+)', target)
            candidate = local_file(anchored.group(1) if anchored else target, path.parent)
            if anchored:
                need(1 <= int(anchored.group(2)) <= len(candidate.read_text().splitlines()), f'local evidence line out of range: {target}')
            checked += 1
    if evidence:
        records = read_json(evidence)
        need(isinstance(records, list), 'evidence manifest must be a list')
        for record in records:
            shape(record, ('claim', 'quantity', 'unit', 'window', 'provenance'))
            for key in ('claim', 'quantity', 'unit'):
                string(record[key], key)
            window(record['window'])
            provenance(record['provenance'], evidence.parent)
    return {'valid': True, 'template': template, 'headings_checked': expected is not None, 'local_links_checked': checked, 'evidence_records_checked': len(records) if evidence else 0, 'scope': 'structure and local file existence; not source truth, remote links or semantic claim coverage'}


def read_json(path):
    def invalid_constant(value):
        raise Invalid(f'invalid JSON number: {value}')
    return json.loads(path.read_text(), parse_float=Decimal, parse_constant=invalid_constant)


def main():
    parser = argparse.ArgumentParser(description='Calculate investigation traffic/capacity/storage or validate report structure; no network or writes.')
    commands = parser.add_subparsers(dest='command', required=True)
    calc = commands.add_parser('calculate', help='validate and calculate schema-v1 JSON; see references/calculation-inputs.md')
    calc.add_argument('input', type=Path)
    report = commands.add_parser('report', help='check selected template, inline local links and optional evidence manifest')
    report.add_argument('input', type=Path)
    report.add_argument('--template', choices=('rfc', 'investigation', 'custom'), required=True)
    report.add_argument('--headings', type=Path, help='user-authoritative JSON list replacing default H2 headings')
    report.add_argument('--evidence', type=Path)
    arguments = parser.parse_args()
    try:
        result = calculate(read_json(arguments.input), arguments.input.resolve().parent) if arguments.command == 'calculate' else check_report(arguments.input.resolve(), arguments.template, arguments.headings, arguments.evidence.resolve() if arguments.evidence else None)
        print(json.dumps(result, indent=2, default=lambda value: int(value) if value == value.to_integral_value() else float(value)))
    except (Invalid, OSError, UnicodeError, json.JSONDecodeError, ArithmeticError, ValueError) as error:
        print(json.dumps({'error': str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
