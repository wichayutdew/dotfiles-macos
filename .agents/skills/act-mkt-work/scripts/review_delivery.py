import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote, urlsplit

from host_cli import HostAPI, HostError
from review_metadata import description_matches, validate_description, validate_title
from task_context import digest, locked, read_json, write_json


def validate(data):
    if not isinstance(data, dict) or data.get('kind') not in ('gitlab', 'github'):
        raise ValueError('kind must be gitlab or github')
    allowed = {'kind', 'host', 'sourceProject', 'targetProject', 'sourceBranch', 'targetBranch', 'expectedHeadSha', 'expectedTargetSha', 'title', 'description', 'draft', 'evidence', 'jiraTicket', 'repositoryTemplate'}
    if set(data) - allowed:
        raise ValueError('unknown publication fields: ' + ', '.join(sorted(set(data) - allowed)))
    for key in ('host', 'sourceProject', 'targetProject', 'sourceBranch', 'targetBranch', 'expectedHeadSha', 'title'):
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f'{key} required')
    for field in ('sourceProject', 'targetProject'):
        parts = data[field].split('/')
        if len(parts) < 2 or any(not re.fullmatch(r'[A-Za-z0-9_.-]+', part) or part in ('.', '..') or part.startswith('-') for part in parts):
            raise ValueError('invalid repository path')
        if data['kind'] == 'github' and len(parts) != 2:
            raise ValueError('GitHub requires owner/repository')
    for field in ('sourceBranch', 'targetBranch'):
        if any(ord(character) < 32 for character in data[field]):
            raise ValueError('branch contains a control character')
    for field in ('expectedHeadSha', 'expectedTargetSha'):
        if field in data and not re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})', data[field]):
            raise ValueError(f'{field} must be a full SHA')
    validate_title(data['title'], data.get('jiraTicket'))
    if not isinstance(data.get('description', ''), str) or not isinstance(data.get('draft', True), bool):
        raise ValueError('invalid description or draft flag')
    check_evidence(data.get('evidence'), data['expectedHeadSha'])
    repository_template = data.get('repositoryTemplate')
    validate_description(data['description'], data.get('jiraTicket'), repository_template)
    if repository_template:
        for scenario in data['evidence']['scenarios']:
            links = re.findall(r'\[[^\]]+\]\((https://[^\s)]+)\)', scenario['evidence'])
            if any(link not in data['description'] for link in links):
                raise ValueError('review description must contain current verified proof')
    elif render_evidence(data['evidence'], by_criterion=True).strip() not in data['description']:
        raise ValueError('review description must contain current verified proof')
    return data


def project_path(kind, project):
    return 'projects/' + quote(project, safe='') if kind == 'gitlab' else 'repos/' + project


def resolve(api, project):
    root = project_path(api.kind, project)
    row = api.request(root)
    name = row.get('path_with_namespace' if api.kind == 'gitlab' else 'full_name')
    url = row.get('web_url' if api.kind == 'gitlab' else 'html_url', '')
    if not isinstance(name, str) or name.lower() != project.lower() or urlsplit(url).netloc.lower() != api.host:
        raise ValueError('host/project metadata does not match approved identity')
    return row


def branch_head(api, project, branch):
    root = project_path(api.kind, project)
    if api.kind == 'gitlab':
        row = api.request(root + '/repository/branches/' + quote(branch, safe=''))
        if row.get('name') != branch:
            raise ValueError('branch identity mismatch')
        return row['commit']['id']
    row = api.request(root + '/git/ref/heads/' + quote(branch, safe=''))
    if row.get('ref') != 'refs/heads/' + branch or row.get('object', {}).get('type') != 'commit':
        raise ValueError('branch identity mismatch')
    return row['object']['sha']


def matches(api, row, data, source, target):
    if api.kind == 'gitlab':
        return (row.get('source_project_id'), row.get('target_project_id'), row.get('source_branch'), row.get('target_branch')) == (
            source['id'], target['id'], data['sourceBranch'], data['targetBranch'])
    head, base = row.get('head') or {}, row.get('base') or {}
    return ((head.get('repo') or {}).get('full_name', '').lower(), (base.get('repo') or {}).get('full_name', '').lower(), head.get('ref'), base.get('ref')) == (
        data['sourceProject'].lower(), data['targetProject'].lower(), data['sourceBranch'], data['targetBranch'])


def verify_review(api, row, data, source, target):
    if not matches(api, row, data, source, target):
        raise ValueError('review source/target identity mismatch')
    state = row.get('state')
    if state not in ('opened', 'open') or row.get('merged'):
        raise ValueError('matching review is closed or merged; refresh scope')
    sha = row.get('sha') if api.kind == 'gitlab' else (row.get('head') or {}).get('sha')
    if sha != data['expectedHeadSha']:
        raise ValueError('review head moved; refresh evidence')


def verify_creation(api, row, data):
    title = data['title']
    if api.kind == 'gitlab' and data.get('draft', True) and not title.startswith('Draft: '):
        title = 'Draft: ' + title
    expected = data.get('description', '')
    observed = row.get('description' if api.kind == 'gitlab' else 'body', '')
    if row.get('title') != title or not description_matches(expected, observed, proxy_footer=getattr(api, 'proxy', False)):
        raise ValueError('created review content differs from approved payload')
    if api.kind == 'github' and row.get('draft') is not data.get('draft', True):
        raise ValueError('created review draft state differs from approved payload')


def upsert(data, api, journal, apply=False):
    validate(data)
    prior = read_json(journal) if journal and Path(journal).exists() else None
    if prior and prior.get('intent') != digest(data):
        raise ValueError('journal belongs to another publication intent')
    source, target = resolve(api, data['sourceProject']), resolve(api, data['targetProject'])
    if branch_head(api, data['sourceProject'], data['sourceBranch']) != data['expectedHeadSha']:
        raise ValueError('source head moved; refresh evidence')
    if data.get('expectedTargetSha') and branch_head(api, data['targetProject'], data['targetBranch']) != data['expectedTargetSha']:
        raise ValueError('target head moved; refresh stack')
    target_root = project_path(api.kind, data['targetProject'])
    collection = '/merge_requests' if api.kind == 'gitlab' else '/pulls'
    rows = api.pages(target_root + collection + '?state=all')
    found = [row for row in rows if matches(api, row, data, source, target)]
    if len(found) > 1:
        raise ValueError('multiple matching reviews; reconcile before publication')
    if found:
        number = found[0]['iid' if api.kind == 'gitlab' else 'number']
        row = api.request(target_root + collection + '/' + str(number))
        verify_review(api, row, data, source, target)
        if prior and prior.get('status') == 'uncertain':
            verify_creation(api, row, data)
        result = {'status': 'existing', 'number': number, 'url': row['web_url' if api.kind == 'gitlab' else 'html_url'], 'sha': data['expectedHeadSha']}
        if apply:
            write_json(journal, {'intent': digest(data), 'status': 'confirmed', 'result': result})
        return result
    if prior and prior.get('status') in ('uncertain', 'confirmed'):
        raise ValueError('prior publication not reconciled; do not create another review')
    if not apply:
        return {'status': 'would-create', 'intent': digest(data)}
    if api.kind == 'gitlab':
        payload = {'source_branch': data['sourceBranch'], 'target_branch': data['targetBranch'], 'target_project_id': target['id'],
                   'title': ('Draft: ' if data.get('draft', True) and not data['title'].startswith('Draft: ') else '') + data['title'],
                   'description': data.get('description', ''), 'squash': True, 'remove_source_branch': True}
        endpoint = project_path(api.kind, data['sourceProject']) + collection
    else:
        owner, name = data['sourceProject'].split('/')
        payload = {'head': owner + ':' + data['sourceBranch'], 'head_repo': name, 'base': data['targetBranch'],
                   'title': data['title'], 'body': data.get('description', ''), 'draft': data.get('draft', True)}
        endpoint = target_root + collection
    if branch_head(api, data['sourceProject'], data['sourceBranch']) != data['expectedHeadSha']:
        raise ValueError('source head moved during publication')
    if data.get('expectedTargetSha') and branch_head(api, data['targetProject'], data['targetBranch']) != data['expectedTargetSha']:
        raise ValueError('target head moved during publication')
    write_json(journal, {'intent': digest(data), 'status': 'uncertain'})
    created = api.request(endpoint, 'POST', payload)
    number = created['iid' if api.kind == 'gitlab' else 'number']
    row = api.request(target_root + collection + '/' + str(number))
    verify_review(api, row, data, source, target)
    verify_creation(api, row, data)
    result = {'status': 'created', 'number': number, 'url': row['web_url' if api.kind == 'gitlab' else 'html_url'], 'sha': data['expectedHeadSha']}
    write_json(journal, {'intent': digest(data), 'status': 'confirmed', 'result': result})
    return result


def render_evidence(data, *, by_criterion=False):
    def cell(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('evidence fields must be nonempty strings')
        return value.strip().replace('|', '\\|').replace('\n', '<br>')
    rows = data.get('scenarios')
    if not isinstance(rows, list) or not rows:
        raise ValueError('at least one scenario required')
    if by_criterion:
        check_evidence(data, data.get('revision'))
        result = ['| Acceptance criteria | Proof |', '| --- | --- |']
        for criterion in data['criteria']:
            proof = '<br>'.join(
                f"{cell(row['observed'])}<br>{cell(row['evidence'])}"
                for row in rows if criterion in row['criteria']
            )
            result.append(f'| {cell(criterion)} | {proof} |')
        return '\n'.join(result) + '\n'
    result = [f"Revision: {cell(data.get('revision'))} · Environment: {cell(data.get('environment'))}", '', '| Scenario | Result |', '| --- | --- |']
    for row in rows:
        if row.get('status') not in ('passed', 'failed', 'pending', 'unverified', 'waived'):
            raise ValueError('invalid scenario status')
        observation = cell(row.get('observed'))
        proof = cell(row.get('evidence')) if row.get('evidence') else ''
        if row['status'] in ('passed', 'failed') and not proof:
            raise ValueError('executed scenarios require evidence')
        criterion_ids = row.get('criteria') or []
        label = cell(row.get('scenario')) + (f" ({', '.join(cell(item) for item in criterion_ids)})" if criterion_ids else '')
        result.append(f"| {label} | {row['status']}: {observation}" + (f'<br>{proof}' if proof else '') + ' |')
    return '\n'.join(result) + '\n'


def screenshot_row(shot):
    if isinstance(shot, str):
        text = shot.strip()
        lowered = text.lower()
        if '<details' in lowered or '</details>' in lowered:
            raise ValueError('collapsed screenshot preview')
        if text.startswith('[') and '](' in text:
            raise ValueError('link-only screenshot')
        raise ValueError('screenshot needs an inline image and explanation')
    if not isinstance(shot, dict):
        raise ValueError('screenshot row required')
    image = shot.get('image')
    explanation = shot.get('explanation')
    if not isinstance(image, str) or not image.strip() or not isinstance(explanation, str) or not explanation.strip():
        raise ValueError('screenshot needs an inline image and explanation')
    image = image.strip()
    explanation = explanation.strip()
    blob = f'{image} {explanation}'.lower()
    if '<details' in blob or '</details>' in blob:
        raise ValueError('collapsed screenshot preview')
    if not re.fullmatch(r'!\[[^\]\n]+\]\(https://[^\s)]+\)', image):
        if re.fullmatch(r'\[[^\]\n]+\]\(https://[^\s)]+\)', image):
            raise ValueError('link-only screenshot')
        raise ValueError('screenshot must render inline')
    if '|' in explanation or '\n' in explanation:
        raise ValueError('screenshot explanation must be one table cell')
    return image, explanation


def render_owned_summary(data):
    def cell(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('summary fields must be nonempty strings')
        return value.strip()

    behavior = cell(data.get('behavior'))
    rows = data.get('validation')
    if not isinstance(rows, list) or not rows:
        raise ValueError('current validation required')
    current = {}
    order = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('validation row required')
        if row.get('superseded'):
            continue
        name = cell(row.get('scenario'))
        if row.get('status') not in ('passed', 'failed', 'pending', 'unverified', 'waived'):
            raise ValueError('invalid scenario status')
        if name not in current:
            order.append(name)
        current[name] = row
    if not order:
        raise ValueError('current validation required')
    lines = ['## Behavior', behavior, '', '## Validation']
    for name in order:
        row = current[name]
        proof = row.get('evidence') or ''
        if proof and not isinstance(proof, str):
            raise ValueError('evidence must be a string')
        lines.append(f"- {name}: {row['status']} — {cell(row.get('observed'))}" + (f" {proof.strip()}" if proof else ''))
    shots = data.get('screenshots') or []
    if data.get('image_proof') != 'not_applicable' and (not isinstance(shots, list) or not shots):
        raise ValueError('visible image proof required')
    if shots:
        lines.extend(['', '## Image proof', '', '| Screenshot | Explanation |', '| --- | --- |'])
        for shot in shots:
            image, explanation = screenshot_row(shot)
            lines.append(f'| {image} | {explanation} |')
    attachments = data.get('attachments') or []
    if attachments:
        lines.extend(['', '## Supporting files'])
        for item in attachments:
            link = cell(item)
            if link.startswith('![') or '<details' in link.lower():
                raise ValueError('supporting file must stay a link')
            if '](' not in link:
                raise ValueError('supporting file must be a link')
            lines.append(link)
    limitations = data.get('limitations') or []
    if limitations:
        lines.extend(['', '## Unresolved limitations'])
        for item in limitations:
            lines.append('- ' + cell(item))
    history = data.get('history_links') or []
    if history:
        lines.extend(['', '## History'])
        for item in history:
            link = cell(item)
            if '](' not in link:
                raise ValueError('history must be a link')
            lines.append(link)
    if data.get('include_diagram'):
        lines.extend(['', '## Flow', cell(data.get('diagram'))])
    text = '\n'.join(lines) + '\n'
    for stale in data.get('chronology') or []:
        if isinstance(stale, str) and stale and stale in text:
            raise ValueError('chronology leaked into summary')
    for row in rows:
        if not isinstance(row, dict):
            continue
        replaced = row.get('superseded') or current.get(row.get('scenario')) is not row
        observed = row.get('observed')
        if replaced and isinstance(observed, str) and observed and observed in text:
            raise ValueError('superseded status leaked')
    return text


def check_evidence(data, expected_revision):
    if not isinstance(data, dict):
        raise ValueError('evidence object required')
    if not isinstance(expected_revision, str) or not re.fullmatch(r'(?:[a-f0-9]{40}|[a-f0-9]{64})', expected_revision) or data.get('revision') != expected_revision:
        raise ValueError('evidence revision does not match source head')
    if not isinstance(data.get('environment'), str) or not data['environment'].strip():
        raise ValueError('evidence environment required')
    criteria = data.get('criteria')
    if not isinstance(criteria, list) or not criteria or any(not isinstance(item, str) or not item.strip() for item in criteria):
        raise ValueError('nonempty acceptance criteria required')
    if len(criteria) != len(set(criteria)):
        raise ValueError('duplicate acceptance criterion')
    scenarios = data.get('scenarios')
    if not isinstance(scenarios, list) or not scenarios:
        raise ValueError('observed scenarios required')
    covered = set()
    for row in scenarios:
        if not isinstance(row, dict) or row.get('status') != 'passed':
            raise ValueError('every required scenario must pass')
        for field in ('scenario', 'observed', 'evidence'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f'scenario {field} required')
        if not re.search(r'\[[^\]]+\]\(https://[^\s)]+\)', row['evidence']):
            raise ValueError('scenario evidence needs a reviewer-accessible HTTPS link')
        mapped = row.get('criteria')
        if not isinstance(mapped, list) or not mapped or any(item not in criteria for item in mapped):
            raise ValueError('scenario must map to listed acceptance criteria')
        covered.update(mapped)
    missing = set(criteria) - covered
    if missing:
        raise ValueError('acceptance criteria lack passing proof: ' + ', '.join(sorted(missing)))
    return {'revision': expected_revision, 'criteria': criteria, 'scenarios': len(scenarios)}


def main():
    parser = argparse.ArgumentParser(description='Reconcile/create an approved review or render recorded scenario evidence.')
    parser.add_argument('command', choices=['upsert', 'prepare', 'render-evidence', 'render-summary', 'check-evidence'])
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--journal', type=Path)
    parser.add_argument('--approval', type=Path)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--expected-revision')
    parser.add_argument('--by-criterion', action='store_true')
    args = parser.parse_args()
    data = read_json(args.input)
    if args.command == 'check-evidence':
        if not args.expected_revision:
            parser.error('check-evidence requires --expected-revision')
        print(json.dumps(check_evidence(data, args.expected_revision), indent=2))
        return
    if args.command == 'render-evidence':
        print(render_evidence(data, by_criterion=args.by_criterion), end='')
        return
    if args.command == 'render-summary':
        print(render_owned_summary(data), end='')
        return
    validate(data)
    if args.command == 'prepare':
        print(json.dumps({'digest': digest(data), 'publication': data}, indent=2))
        return
    if args.apply:
        if not args.journal or not args.approval:
            parser.error('--apply requires --journal and --approval')
        approval = read_json(args.approval)
        if approval.get('digest') != digest(data) or not approval.get('evidence'):
            raise ValueError('approval does not match the publication payload')
    api = HostAPI(data['kind'], data['host'])
    if args.apply:
        with locked(args.journal):
            result = upsert(data, api, args.journal, True)
    else:
        result = upsert(data, api, args.journal)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, HostError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
