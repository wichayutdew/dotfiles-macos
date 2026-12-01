import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]


class InvestigationToolsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.installed = self.root / 'standalone-skill'
        shutil.copytree(SKILL, self.installed)
        self.cwd = self.root / 'unrelated-cwd'
        self.cwd.mkdir()
        self.script = self.installed / 'scripts' / 'investigation-tools.py'
        self.result = self.root / 'query-result.json'
        self.result.write_text('{"executed": true}')
        self.proof = {'status': 'measured', 'source': 'route timer at revision abc123', 'selection': 'production, disjoint regions', 'query': 'executed aggregate query', 'result_path': self.result.name, 'executed_at': '2026-11-30T00:05:00Z', 'assumptions': [], 'limitations': [], 'visual': 'local/unpublished'}
        self.model = {**self.proof, 'status': 'modeled', 'assumptions': ['Comparable baseline and increment windows; effective requests already include cache and retries.']}
        self.window = {'start': '2026-11-30T00:00:00Z', 'end': '2026-11-30T00:02:00Z'}

    def tearDown(self):
        self.temp.cleanup()

    def run_cli(self, *args, success=True):
        result = subprocess.run([sys.executable, str(self.script), *map(str, args)], cwd=self.cwd, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return json.loads(result.stdout if success else result.stderr)

    def calculate(self, payload, success=True):
        path = self.root / 'input.json'
        path.write_text(json.dumps({'schema_version': 1, **payload}))
        return self.run_cli('calculate', path, success=success)

    def traffic(self):
        return {'window': self.window, 'step_seconds': 60, 'unit': 'count', 'quantity': 'requests', 'missing': 'unknown', 'series_disjoint': True, 'series': [{'id': 'region-a', 'buckets': [{'start': '2026-11-30T00:00:00Z', 'end': '2026-11-30T00:01:00Z', 'value': 600}, {'start': '2026-11-30T00:01:00Z', 'end': '2026-11-30T00:02:00Z', 'value': 0}]}, {'id': 'region-b', 'buckets': [{'start': '2026-11-30T00:00:00Z', 'end': '2026-11-30T00:01:00Z', 'value': 0}, {'start': '2026-11-30T00:01:00Z', 'end': '2026-11-30T00:02:00Z', 'value': 1200}]}], 'provenance': self.proof}

    def capacity(self):
        return {'window': self.window, 'unit': 'requests/second', 'baseline_average': 5, 'baseline_peak': 10, 'eligible_actions': 1200, 'eligible_peak_actions_per_second': 20, 'exposure': 0.5, 'requests_per_action': 2, 'throughput_per_pod': 10, 'headroom_fraction': 0.2, 'minimum_pods': 2, 'current_pods': 2, 'maximum_pods': 3, 'provenance': self.model}

    def storage(self):
        return {'window': self.window, 'unit': 'bytes', 'retained_records': 100, 'bytes_per_record': 20, 'backfill': [{'start': '2026-11-29T00:00:00Z', 'end': '2026-11-30T00:00:00Z', 'bytes': 200}], 'free_bytes': 2000, 'reserve_fraction': 0.1, 'provenance': self.model}

    def test_disjoint_peaks_are_aligned_before_summing(self):
        result = self.calculate({'traffic': self.traffic()})['traffic']
        self.assertEqual(result['total'], 1800)
        self.assertEqual(result['average_rate'], 15)
        self.assertEqual(result['peak_bucket_average_rate'], 20)
        self.assertEqual(result['coverage_fraction'], 1)

    def test_missing_bucket_does_not_become_measured_zero(self):
        traffic = self.traffic()
        traffic['series'][1]['buckets'].pop()
        result = self.calculate({'traffic': traffic})['traffic']
        self.assertEqual(result['observed_total'], 600)
        self.assertEqual(result['coverage_fraction'], 0.75)
        self.assertIsNone(result['average_rate'])
        self.assertIsNone(result['peak_bucket_average_rate'])
        self.assertIsNone(result['buckets'][1]['rate'])
        self.assertEqual(result['observed_peak_lower_bound'], 10)
        traffic['missing'] = 'reject'
        self.assertIn('missing buckets', self.calculate({'traffic': traffic}, False)['error'])

    def test_rate_units_and_explicit_zero_preserve_full_window_average(self):
        for unit, multiplier in [('count/second', 1 / 60), ('count/minute', 1)]:
            traffic = self.traffic()
            traffic['unit'] = unit
            for series in traffic['series']:
                for bucket in series['buckets']:
                    bucket['value'] *= multiplier
            result = self.calculate({'traffic': traffic})['traffic']
            self.assertEqual(result['average_rate'], 15)
            self.assertEqual(result['total'], 1800)

    def test_duplicate_overlapping_and_unaligned_buckets_are_rejected(self):
        for mutation in ('duplicate', 'overlap', 'unaligned'):
            traffic = self.traffic()
            buckets = traffic['series'][0]['buckets']
            if mutation == 'duplicate':
                buckets.append(copy.deepcopy(buckets[0]))
            elif mutation == 'overlap':
                buckets[0]['end'] = '2026-11-30T00:02:00Z'
            else:
                buckets[0]['start'] = '2026-11-30T00:00:30Z'
            self.calculate({'traffic': traffic}, False)

    def test_timezone_offsets_are_normalized(self):
        traffic = self.traffic()
        traffic['window'] = {'start': '2026-11-30T07:00:00+07:00', 'end': '2026-11-30T07:02:00+07:00'}
        self.assertEqual(self.calculate({'traffic': traffic})['traffic']['total'], 1800)
        traffic['window']['end'] = '2026-11-30T00:02:00'
        self.assertIn('offset', self.calculate({'traffic': traffic}, False)['error'])

    def test_schema_units_and_nonfinite_values_fail(self):
        for field, invalid in [('unit', 'requests/hour'), ('step_seconds', True), ('series_disjoint', False), ('missing', 'zero')]:
            traffic = self.traffic()
            traffic[field] = invalid
            self.calculate({'traffic': traffic}, False)
        traffic = self.traffic()
        traffic['series'][0]['buckets'][0]['value'] = float('nan')
        self.assertIn('invalid JSON number', self.calculate({'traffic': traffic}, False)['error'])

    def test_capacity_rounding_headroom_and_availability_applied_once(self):
        result = self.calculate({'capacity': self.capacity()})['capacity']
        self.assertEqual(result['forecast_average'], 15)
        self.assertEqual(result['forecast_peak'], 30)
        self.assertEqual(result['required_pods'], 4)
        self.assertEqual(result['additional_pods'], 2)
        self.assertTrue(result['exceeds_maximum'])
        capacity = self.capacity()
        capacity['minimum_pods'] = 5
        capacity['maximum_pods'] = 10
        self.assertEqual(self.calculate({'capacity': capacity})['capacity']['required_pods'], 5)

    def test_unknown_throughput_leaves_pods_unknown(self):
        capacity = self.capacity()
        capacity['throughput_per_pod'] = None
        result = self.calculate({'capacity': capacity})['capacity']
        self.assertEqual(result['forecast_peak'], 30)
        self.assertIsNone(result['required_pods'])
        self.assertIsNone(result['exceeds_maximum'])
        self.assertIn('throughput_per_pod', result['unknowns'])
        capacity['eligible_actions'] = None
        self.assertIsNone(self.calculate({'capacity': capacity})['capacity']['forecast_average'])

    def test_capacity_rejects_ambiguous_multipliers_and_invalid_assumptions(self):
        for field, value in [('extra_headroom', 2), ('throughput_per_pod', 0), ('headroom_fraction', 1), ('unit', 'requests/minute'), ('baseline_peak', 1)]:
            capacity = self.capacity()
            capacity[field] = value
            self.calculate({'capacity': capacity}, False)

    def test_storage_reserve_backfill_and_expansion(self):
        result = self.calculate({'storage': self.storage()})['storage']
        self.assertEqual(result['retained_growth'], 2200)
        self.assertEqual(result['usable_space'], 1800)
        self.assertEqual(result['additional_usable_bytes'], 400)
        self.assertEqual(result['additional_raw_bytes'], 445)

    def test_storage_rejects_double_counted_backfill_and_preserves_unknowns(self):
        for overlap in ('retention', 'backfill'):
            storage = self.storage()
            if overlap == 'retention':
                storage['backfill'][0]['end'] = self.window['end']
            else:
                storage['backfill'].append(copy.deepcopy(storage['backfill'][0]))
            self.assertIn('overlaps', self.calculate({'storage': storage}, False)['error'])
        storage = self.storage()
        storage['bytes_per_record'] = None
        result = self.calculate({'storage': storage})['storage']
        self.assertIsNone(result['retained_growth'])
        self.assertIsNone(result['additional_raw_bytes'])

    def test_provenance_requires_execution_evidence_or_explicit_model(self):
        for field in ('query', 'result_path', 'executed_at'):
            traffic = self.traffic()
            traffic['provenance'] = {**self.proof, field: None}
            self.assertIn('measured evidence', self.calculate({'traffic': traffic}, False)['error'])
        capacity = self.capacity()
        capacity['provenance'] = {**self.model, 'assumptions': []}
        self.assertIn('assumptions', self.calculate({'capacity': capacity}, False)['error'])
        self.result.unlink()
        self.assertIn('file missing', self.calculate({'traffic': self.traffic()}, False)['error'])

    def test_selected_rfc_template_structure_and_local_evidence(self):
        report = self.root / 'report.md'
        report.write_text((self.installed / 'generic' / 'rfc.md').read_text().replace('[traffic evidence guide](traffic-evidence.md)', 'traffic evidence guide').replace('[calculation contract](../references/calculation-inputs.md)', 'calculation contract') + '\n[evidence](query-result.json:1)\n')
        result = self.run_cli('report', report, '--template', 'rfc')
        self.assertTrue(result['headings_checked'])
        self.assertEqual(result['local_links_checked'], 1)
        report.write_text(report.read_text().replace('## Potential risks', '## Missing required section'))
        self.assertIn('H2 headings', self.run_cli('report', report, '--template', 'rfc', success=False)['error'])

    def test_custom_template_and_user_heading_override(self):
        report = self.root / 'custom.md'
        report.write_text('# Narrow answer\n## Result\nVerified.\n```md\n## Ignored\n[fake](missing.md)\n```\n')
        self.assertFalse(self.run_cli('report', report, '--template', 'custom')['headings_checked'])
        override = self.root / 'headings.json'
        override.write_text('["Result"]')
        self.assertTrue(self.run_cli('report', report, '--template', 'rfc', '--headings', override)['headings_checked'])
        override.write_text('["Answer"]')
        self.run_cli('report', report, '--template', 'custom', '--headings', override, success=False)

    def test_report_local_links_lines_and_manifest(self):
        report = self.root / 'report.md'
        report.write_text('# Answer\n[evidence](query-result.json)\n[remote](https://example.test/evidence)\n')
        manifest = self.root / 'proof.json'
        manifest.write_text(json.dumps([{'claim': 'Observed request count', 'quantity': 'requests', 'unit': 'count', 'window': self.window, 'provenance': self.proof}]))
        result = self.run_cli('report', report, '--template', 'custom', '--evidence', manifest)
        self.assertEqual(result['local_links_checked'], 1)
        self.assertEqual(result['evidence_records_checked'], 1)
        report.write_text('[evidence](query-result.json:9)')
        self.assertIn('line out of range', self.run_cli('report', report, '--template', 'custom', success=False)['error'])
        report.write_text('')
        self.assertIn('empty', self.run_cli('report', report, '--template', 'custom', success=False)['error'])
        report.write_text('[missing](missing.json)')
        self.assertIn('file missing', self.run_cli('report', report, '--template', 'custom', success=False)['error'])


if __name__ == '__main__':
    unittest.main()
