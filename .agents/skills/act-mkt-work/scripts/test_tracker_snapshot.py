import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name('tracker_snapshot.py')
BRIDGE = '''import json
import sys
from pathlib import Path
request = json.load(sys.stdin)
fixture = json.loads(Path(sys.argv[1]).read_text())
with Path(sys.argv[2]).open('a') as log:
    log.write(json.dumps(request) + '\\n')
key = '|'.join([request['operation'], request.get('id', ''), request.get('cursor') or ''])
response = fixture.get(key, {'error': {'message': 'unavailable ' + key}})
print(json.dumps(response))
'''


class TrackerSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.script = self.root / 'installed' / 'tracker_snapshot.py'
        self.script.parent.mkdir()
        shutil.copyfile(SCRIPT, self.script)
        self.cwd = self.root / 'unrelated'
        self.cwd.mkdir()
        self.bridge = self.root / 'bridge.py'
        self.bridge.write_text(BRIDGE)
        self.fixture_path, self.log = self.root / 'fixture.json', self.root / 'requests.jsonl'
        self.argv = self.root / 'adapter.json'
        self.argv.write_text(json.dumps([sys.executable, str(self.bridge), str(self.fixture_path), str(self.log)]))
        self.request = {'schema_version': 1, 'tracker': 'fixture-team', 'root_id': 'E', 'scope': 'epic', 'original_input': 'Complete E exactly as requested.\nKeep this unchanged.'}
        self.request_path, self.output = self.root / 'request.json', self.root / 'snapshot.json'
        self.fixture = {'describe||': {'protocol_version': 1, 'tracker': 'fixture-team', 'read_only': True, 'capabilities': {'complete_records': True, 'relations': True, 'all_children': True, 'native_dependencies': True}}}
        for item, parents in [('E', []), ('A', ['E']), ('B', ['E']), ('N', ['A']), ('P', []), ('C', []), ('U', [])]:
            self.fixture[f'record|{item}|'] = {'id': item, 'record_complete': True, 'parents': parents, 'requirements': [], 'raw': {'key': item, 'description': 'Original **formatting**\nwith Thai ไทย', 'acceptance_criteria': ['First', 'Second'], 'status': 'Done' if item == 'B' else 'Open', 'updated': '2026-12-01T00:00:00Z'}}
            self.fixture[f'children|{item}|'] = self.page(item, [], children=True)
            self.fixture[f'relations|{item}|'] = self.page(item, [])
        self.fixture['children|E|'] = self.page('E', ['A'], 'second', True)
        self.fixture['children|E|second'] = self.page('E', ['A', 'B'], children=True)
        self.fixture['children|A|'] = self.page('A', ['N'], children=True)
        self.fixture['record|A|']['requirements'] = ['C']
        self.prerequisite = self.edge('edge-pa', 'P', 'A')
        self.outgoing = self.edge('edge-au', 'A', 'U')
        self.fixture['relations|A|'] = self.page('A', [self.prerequisite], 'two')
        self.fixture['relations|A|two'] = self.page('A', [self.outgoing])
        self.fixture['relations|P|'] = self.page('P', [self.prerequisite])

    def tearDown(self):
        self.temp.cleanup()

    def page(self, item, items, cursor=None, children=False):
        value = {'id': item, 'items': items, 'next_cursor': cursor, 'raw': {'native_page': copy.deepcopy(items), 'untouched_metadata': 'preserved'}}
        if children:
            value['all_statuses'] = True
        return value

    def edge(self, edge_id, source, target):
        return {'id': edge_id, 'source': source, 'target': target, 'kind': 'blocks', 'native_type': 'blocks', 'raw': {'original_native_id': edge_id}}

    def run_cli(self, success=True, extra=()):
        self.fixture_path.write_text(json.dumps(self.fixture))
        self.request_path.write_text(json.dumps(self.request))
        result = subprocess.run([sys.executable, str(self.script), '--adapter', str(self.argv), '--request', str(self.request_path), '--output', str(self.output), *extra], cwd=self.cwd, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return json.loads(self.output.read_text()) if success else json.loads(result.stderr)

    def calls(self):
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def test_epic_all_pages_completed_nested_records_and_native_dependencies(self):
        result = self.run_cli()
        self.assertEqual(result['scope_ids'], ['E', 'A', 'N', 'B'])
        records = {entry['id']: entry for entry in result['records']}
        self.assertEqual(set(records), {'E', 'A', 'B', 'N', 'P', 'C'})
        self.assertEqual(records['B']['response']['raw']['status'], 'Done')
        self.assertEqual(records['A']['response']['raw'], self.fixture['record|A|']['raw'])
        self.assertEqual(result['request']['original_input'], self.request['original_input'])
        self.assertEqual(result['relations'], [self.prerequisite, self.outgoing])
        self.assertTrue(all(call['include_completed'] for call in self.calls() if call['operation'] == 'children'))
        self.assertEqual(sum(call['operation'] == 'record' and call['id'] == 'A' for call in self.calls()), 1)
        self.assertIn(self.fixture['children|E|second'], [item['response'] for item in result['raw_responses']])

    def test_story_parent_is_context_without_siblings_or_descendants(self):
        self.request.update(root_id='A', scope='story')
        result = self.run_cli()
        self.assertEqual(result['scope_ids'], ['A'])
        records = {entry['id']: entry for entry in result['records']}
        self.assertEqual(set(records), {'A', 'E', 'P', 'C'})
        self.assertEqual(records['E']['reasons'], ['parent_of:A'])
        self.assertFalse(any(call['operation'] == 'children' for call in self.calls()))
        self.assertFalse(any(call['operation'] == 'relations' and call['id'] == 'E' for call in self.calls()))

    def test_explicit_context_does_not_expand_implementation_scope(self):
        self.request.update(root_id='A', scope='story', context_ids=['B'])
        result = self.run_cli()
        self.assertEqual(result['scope_ids'], ['A'])
        self.assertIn('B', [entry['id'] for entry in result['records']])
        self.assertNotIn('N', [entry['id'] for entry in result['records']])

    def test_repeated_cursor_preserves_previous_output_and_failure_evidence(self):
        self.output.write_text('previous complete snapshot')
        self.fixture['children|E|second']['next_cursor'] = 'second'
        result = self.run_cli(False)
        self.assertIn('repeated pagination cursor', result['error'])
        self.assertEqual(self.output.read_text(), 'previous complete snapshot')
        self.assertGreater(len(result['raw_responses']), 1)
        self.assertEqual(list(self.root.glob('.snapshot.json.*')), [])

    def test_missing_completed_statuses_or_incomplete_records_fail(self):
        self.fixture['children|E|']['all_statuses'] = False
        self.assertIn('completed', self.run_cli(False)['error'])
        self.fixture['children|E|']['all_statuses'] = True
        self.fixture['record|B|']['record_complete'] = False
        self.assertIn('incomplete raw record', self.run_cli(False)['error'])
        self.assertFalse(self.output.exists())

    def test_hierarchy_and_native_dependency_cycles_fail(self):
        self.fixture['children|N|'] = self.page('N', ['E'], children=True)
        self.assertIn('hierarchy cycle', self.run_cli(False)['error'])
        self.fixture['children|N|'] = self.page('N', [], children=True)
        self.fixture['relations|P|'] = self.page('P', [self.prerequisite, self.edge('reverse', 'A', 'P')])
        self.assertIn('dependency cycle', self.run_cli(False)['error'])
        self.assertFalse(self.output.exists())

    def test_provider_error_fails_closed_with_raw_error(self):
        self.fixture['record|P|'] = {'error': {'code': 'forbidden', 'message': 'P inaccessible'}}
        result = self.run_cli(False)
        self.assertEqual(result['raw_responses'][-1]['response'], self.fixture['record|P|'])
        self.assertFalse(self.output.exists())

    def test_identity_mismatch_and_conflicting_native_link_fail(self):
        self.fixture['record|B|']['id'] = 'wrong'
        self.assertIn('identity mismatch', self.run_cli(False)['error'])
        self.fixture['record|B|']['id'] = 'B'
        self.fixture['relations|P|']['items'][0] = {**self.prerequisite, 'native_type': 'different'}
        self.assertIn('contradictory native relation', self.run_cli(False)['error'])

    def test_textual_dependency_fallback_is_explicit(self):
        self.fixture['describe||']['capabilities']['native_dependencies'] = False
        for key in list(self.fixture):
            if key.startswith('relations|'):
                self.fixture[key] = self.page(self.fixture[key]['id'], [])
        result = self.run_cli()
        self.assertEqual(result['dependency_coverage'], 'textual_review_required')
        self.assertEqual(result['records'][0]['response']['raw'], self.fixture['record|E|']['raw'])

    def test_limits_do_not_emit_partial_snapshot(self):
        for args in [('--max-records', '2'), ('--max-pages', '1')]:
            result = self.run_cli(False, args)
            self.assertIn('snapshot incomplete', result['error'])
            self.assertFalse(self.output.exists())

    def test_unsupported_bridge_and_shell_string_are_rejected(self):
        self.fixture['describe||']['read_only'] = False
        self.assertIn('read-only contract', self.run_cli(False)['error'])
        self.argv.write_text(json.dumps('python bridge.py'))
        self.assertIn('JSON argv array', self.run_cli(False)['error'])

    def test_success_replaces_output_atomically_with_owner_only_permissions(self):
        self.output.write_text('old')
        result = self.run_cli()
        self.assertTrue(result['complete'])
        self.assertEqual(self.output.stat().st_mode & 0o777, 0o600)
        self.assertEqual(list(self.root.glob('.snapshot.json.*')), [])


if __name__ == '__main__':
    unittest.main()
