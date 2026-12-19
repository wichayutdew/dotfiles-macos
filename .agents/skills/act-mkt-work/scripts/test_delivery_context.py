import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import review_delivery as delivery
import task_context as context


SHA = 'a' * 40
BASE = 'b' * 40


class FakeAPI:
    def __init__(self, kind='gitlab'):
        self.kind, self.host = kind, 'example.org'
        self.rows, self.writes, self.fail_after_create = [], [], False
        self.head, self.move_on_list = SHA, False

    def pages(self, endpoint):
        if self.move_on_list:
            self.head = 'c' * 40
        return self.rows

    def request(self, endpoint, method='GET', payload=None):
        if method == 'POST':
            self.writes.append((endpoint, payload))
            row = self.review()
            row.update(draft=payload.get('draft', True), title=payload['title'], description=payload.get('description'), body=payload.get('body'))
            self.rows.append(row)
            if self.fail_after_create:
                raise delivery.HostError('timeout after accepted write')
            return row
        if '/merge_requests/' in endpoint or '/pulls/' in endpoint:
            return self.rows[0]
        if '/repository/branches/' in endpoint:
            branch = endpoint.rsplit('/', 1)[1]
            return {'name': branch, 'commit': {'id': self.head if branch == 'topic' else BASE}}
        if '/git/ref/heads/' in endpoint:
            branch = endpoint.rsplit('/', 1)[1]
            return {'ref': 'refs/heads/' + branch, 'object': {'type': 'commit', 'sha': self.head if branch == 'topic' else BASE}}
        source = 'fork' in endpoint
        name = 'team/fork' if source else 'team/repo'
        return {'id': 1 if source else 2, 'path_with_namespace': name, 'full_name': name, 'web_url': 'https://example.org/' + name, 'html_url': 'https://example.org/' + name}

    def review(self):
        return {'iid': 5, 'number': 5, 'state': 'opened' if self.kind == 'gitlab' else 'open', 'sha': SHA,
                'source_project_id': 1, 'target_project_id': 2, 'source_branch': 'topic', 'target_branch': 'main',
                'head': {'repo': {'full_name': 'team/fork'}, 'ref': 'topic', 'sha': SHA},
                'base': {'repo': {'full_name': 'team/repo'}, 'ref': 'main'},
                'web_url': 'https://example.org/team/repo/-/merge_requests/5', 'html_url': 'https://example.org/team/repo/pull/5'}


def publication(kind='gitlab'):
    evidence = {'revision': SHA, 'environment': 'local API', 'criteria': ['AC-1'], 'scenarios': [
        {'scenario': 'happy path', 'status': 'passed', 'observed': '200 with new field', 'evidence': '[response](https://example.org/response)', 'criteria': ['AC-1']},
    ]}
    return dict(kind=kind, host='example.org', sourceProject='team/fork', targetProject='team/repo', sourceBranch='topic', targetBranch='main', expectedHeadSha=SHA, expectedTargetSha=BASE, title='[DEMO-1] Implement outcome', jiraTicket='DEMO-1', repositoryTemplate=True, description='Exact\nmultiline body\n' + delivery.render_evidence(evidence), evidence=evidence, draft=True)


class DeliveryTests(unittest.TestCase):
    def test_fork_creation_and_reuse_both_hosts(self):
        for kind in ('gitlab', 'github'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as directory:
                api = FakeAPI(kind)
                path = Path(directory) / 'journal.json'
                data = publication(kind)
                self.assertEqual(delivery.upsert(data, api, path)['status'], 'would-create')
                self.assertFalse(path.exists())
                self.assertEqual(delivery.upsert(data, api, path, True)['status'], 'created')
                self.assertEqual(delivery.upsert(data, api, path, True)['status'], 'existing')
                self.assertEqual(len(api.writes), 1)
                endpoint, payload = api.writes[0]
                if kind == 'gitlab':
                    self.assertEqual(endpoint, 'projects/team%2Ffork/merge_requests')
                    self.assertEqual(payload['target_project_id'], 2)
                else:
                    self.assertEqual(payload['head'], 'team:topic')
                    self.assertEqual(payload['head_repo'], 'fork')

    def test_timeout_reconciles_without_duplicate(self):
        with tempfile.TemporaryDirectory() as directory:
            api, data = FakeAPI(), publication()
            api.fail_after_create = True
            path = Path(directory) / 'journal.json'
            with self.assertRaises(delivery.HostError):
                delivery.upsert(data, api, path, True)
            self.assertEqual(context.read_json(path)['status'], 'uncertain')
            self.assertEqual(delivery.upsert(data, api, path, True)['status'], 'existing')
            self.assertEqual(len(api.writes), 1)

    def test_uncertain_wrong_content_remains_unconfirmed(self):
        with tempfile.TemporaryDirectory() as directory:
            api, data = FakeAPI(), publication()
            path = Path(directory) / 'journal.json'
            api.rows = [api.review()]
            api.rows[0].update(title='Draft: feat: other content', description=data['description'])
            context.write_json(path, {'intent': context.digest(data), 'status': 'uncertain'})
            with self.assertRaisesRegex(ValueError, 'content differs'):
                delivery.upsert(data, api, path, True)
            self.assertEqual(context.read_json(path)['status'], 'uncertain')
            self.assertFalse(api.writes)

    def test_uncertain_missing_review_never_retries(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'journal.json'
            context.write_json(path, {'intent': context.digest(publication()), 'status': 'uncertain'})
            api = FakeAPI()
            with self.assertRaisesRegex(ValueError, 'not reconciled'):
                delivery.upsert(publication(), api, path, True)
            self.assertFalse(api.writes)

    def test_moved_heads_closed_reviews_and_wrong_journal(self):
        for failure in ('head', 'target', 'closed', 'journal', 'race'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                api, data = FakeAPI(), publication()
                path = Path(directory) / 'journal.json'
                if failure == 'head':
                    api.head = BASE
                elif failure == 'target':
                    data['expectedTargetSha'] = SHA
                elif failure == 'closed':
                    api.rows = [api.review()]
                    api.rows[0]['state'] = 'closed'
                elif failure == 'journal':
                    api.rows = [api.review()]
                    context.write_json(path, {'intent': 'unrelated', 'status': 'confirmed'})
                else:
                    api.move_on_list = True
                with self.assertRaises(ValueError):
                    delivery.upsert(data, api, path, True)
                self.assertFalse(api.writes)

    def test_evidence_requires_proof_and_escapes_cells(self):
        data = {'revision': SHA, 'environment': 'fixture', 'scenarios': [{'scenario': 'a|b', 'status': 'passed', 'observed': 'first\nsecond', 'evidence': '[capture](capture.json)'}]}
        rendered = delivery.render_evidence(data)
        self.assertIn('a\\|b', rendered)
        self.assertIn('first<br>second', rendered)
        del data['scenarios'][0]['evidence']
        with self.assertRaises(ValueError):
            delivery.render_evidence(data)

    def test_summary_keeps_current_status_and_image_proof(self):
        rendered = delivery.render_owned_summary({
            'behavior': 'Pricing follows the shared path.',
            'validation': [
                {'scenario': 'CI', 'status': 'pending', 'observed': 'pipeline running'},
                {'scenario': 'CI', 'status': 'passed', 'observed': 'required jobs passed', 'evidence': '[pipeline](https://example.test/pipeline)'},
                {'scenario': 'CI', 'status': 'pending', 'observed': 'still waiting', 'superseded': True},
            ],
            'screenshots': [{'image': '![confirmed price](https://example.test/proof.png)', 'explanation': 'The price page shows the shared pricing path.'}],
            'limitations': ['Calendar has no fixture'],
            'history_links': ['[earlier notes](https://example.test/notes)'],
            'chronology': ['First we thought the model was missing.', 'Then CI was pending.'],
            'include_diagram': False,
            'diagram': 'Do not render this diagram.',
        })
        self.assertIn('Pricing follows the shared path.', rendered)
        self.assertIn('required jobs passed', rendered)
        self.assertIn('https://example.test/proof.png', rendered)
        self.assertIn('| Screenshot | Explanation |', rendered)
        self.assertIn('| ![confirmed price](https://example.test/proof.png) | The price page shows the shared pricing path. |', rendered)
        self.assertEqual(rendered.count('## Image proof'), 1)
        self.assertIn('https://example.test/notes', rendered)
        self.assertIn('Calendar has no fixture', rendered)
        self.assertNotIn('pipeline running', rendered)
        self.assertNotIn('still waiting', rendered)
        self.assertNotIn('First we thought', rendered)
        self.assertNotIn('Do not render this diagram.', rendered)
        self.assertEqual(rendered.count('## Validation'), 1)
        self.assertEqual(rendered.count('- CI:'), 1)

    def test_repeated_updates_render_one_summary(self):
        rendered = delivery.render_owned_summary({
            'behavior': 'The booking form shows the selected offer.',
            'validation': [
                {'scenario': 'booking', 'status': 'failed', 'observed': 'first capture failed'},
                {'scenario': 'booking', 'status': 'failed', 'observed': 'second capture failed'},
                {'scenario': 'booking', 'status': 'passed', 'observed': 'current capture passed', 'evidence': '[shot](https://example.test/shot.png)'},
            ],
            'screenshots': [{'image': '![selected offer](https://example.test/shot.png)', 'explanation': 'The booking form shows the selected offer.'}],
        })
        self.assertIn('current capture passed', rendered)
        self.assertNotIn('first capture failed', rendered)
        self.assertNotIn('second capture failed', rendered)
        self.assertEqual(rendered.count('- booking:'), 1)

    def test_screenshot_table_rejects_links_previews_and_blank_explanations(self):
        base = {
            'behavior': 'The page shows the result.',
            'validation': [{'scenario': 'view', 'status': 'passed', 'observed': 'visible result'}],
            'attachments': ['[trace](https://example.test/trace.json)'],
        }
        accepted = delivery.render_owned_summary(dict(base, screenshots=[
            {'image': '![happy path](https://example.test/one.png)', 'explanation': 'Happy path shows the confirmed booking.'},
            {'image': '![empty state](https://example.test/two.png)', 'explanation': 'Empty state shows no offers.'},
        ]))
        self.assertEqual(accepted.count('!['), 2)
        self.assertIn('[trace](https://example.test/trace.json)', accepted)
        self.assertNotIn('## Image proof\n\n[trace]', accepted)
        for screenshots, message in (
            (['[Screenshot](https://example.test/one.png)'], 'link-only screenshot'),
            (['<details><summary>preview</summary>![shot](https://example.test/one.png)</details>'], 'collapsed screenshot preview'),
            ([{'image': '![shot](https://example.test/one.png)', 'explanation': '   '}], 'screenshot needs an inline image and explanation'),
            ([{'image': '[shot](https://example.test/one.png)', 'explanation': 'Shows the page.'}], 'link-only screenshot'),
        ):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                delivery.render_owned_summary(dict(base, screenshots=screenshots))

    def test_publish_evidence_covers_each_criterion_at_current_head(self):
        data = {'revision': SHA, 'environment': 'local API', 'criteria': ['AC-1', 'AC-2'], 'scenarios': [
            {'scenario': 'happy path', 'status': 'passed', 'observed': '200 with new field', 'evidence': '[response](https://example.org/response)', 'criteria': ['AC-1']},
            {'scenario': 'existing path', 'status': 'passed', 'observed': '200 unchanged', 'evidence': '[comparison](https://example.org/comparison)', 'criteria': ['AC-2']},
        ]}
        self.assertEqual(delivery.check_evidence(data, SHA)['scenarios'], 2)
        with self.assertRaisesRegex(ValueError, 'revision'):
            delivery.check_evidence(data, BASE)
        missing = copy.deepcopy(data)
        missing['scenarios'].pop()
        with self.assertRaisesRegex(ValueError, 'AC-2'):
            delivery.check_evidence(missing, SHA)
        for status in ('failed', 'unverified', 'waived'):
            invalid = copy.deepcopy(data)
            invalid['scenarios'][0]['status'] = status
            with self.subTest(status=status), self.assertRaisesRegex(ValueError, 'must pass'):
                delivery.check_evidence(invalid, SHA)
        no_proof = copy.deepcopy(data)
        no_proof['scenarios'][0]['evidence'] = ''
        with self.assertRaisesRegex(ValueError, 'evidence required'):
            delivery.check_evidence(no_proof, SHA)
        no_link = copy.deepcopy(data)
        no_link['scenarios'][0]['evidence'] = 'unit tests passed'
        with self.assertRaisesRegex(ValueError, 'HTTPS link'):
            delivery.check_evidence(no_link, SHA)

    def test_fallback_creation_requires_per_criterion_proof(self):
        data = publication()
        data['repositoryTemplate'] = False
        data['evidence']['criteria'] = ['Return the new field']
        data['evidence']['scenarios'][0]['criteria'] = ['Return the new field']
        table = delivery.render_evidence(data['evidence'], by_criterion=True)
        data['description'] = (
            '# Jira ticket\nhttps://jira.example.org/browse/DEMO-1\n\n'
            '# Problem(s) / Goal(s)\nThe response omits the field.\n\n'
            '# Benefit(s)\nClients can display the field.\n\n'
            '# Change(s)\n- Return the field.\n\n'
            '# Acceptance criteria(s)\n' + table
        )
        self.assertIn('| Return the new field | 200 with new field<br>[response]', table)
        with tempfile.TemporaryDirectory() as directory:
            api = FakeAPI()
            self.assertEqual(delivery.upsert(data, api, Path(directory) / 'journal.json', True)['status'], 'created')
        data['description'] = data['description'].replace('200 with new field', 'Pending')
        with self.assertRaisesRegex(ValueError, 'current verified proof'):
            delivery.validate(data)

    def test_publication_rejects_missing_proof_in_description(self):
        data = publication()
        data['description'] = 'Template without results'
        with self.assertRaisesRegex(ValueError, 'description must contain'):
            delivery.validate(data)
        data = publication()
        data['evidence']['scenarios'][0]['status'] = 'unverified'
        with self.assertRaisesRegex(ValueError, 'must pass'):
            delivery.validate(data)

    def test_proxy_audit_annotation_is_the_only_permitted_body_difference(self):
        api, data = FakeAPI(), publication()
        row = api.review()
        row.update(title='Draft: ' + data['title'], description=data['description'].rstrip() + '\n\n> ✅ _Done by CodeMaster_')
        with self.assertRaises(ValueError):
            delivery.verify_creation(api, row, data)
        api.proxy = True
        delivery.verify_creation(api, row, data)
        row['description'] += '\nUnapproved extra text'
        with self.assertRaises(ValueError):
            delivery.verify_creation(api, row, data)

    def test_cli_rejects_unapproved_apply_before_network(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'input.json').write_text(json.dumps(publication()))
            (root / 'approval.json').write_text(json.dumps({'digest': 'wrong', 'evidence': 'user'}))
            result = subprocess.run([sys.executable, str(Path(delivery.__file__)), 'upsert', '--input', str(root / 'input.json'), '--journal', str(root / 'journal.json'), '--approval', str(root / 'approval.json'), '--apply'], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 3)
            self.assertIn('approval does not match', result.stderr)
            self.assertFalse((root / 'journal.json').exists())


class ContextTests(unittest.TestCase):
    def baseline(self):
        return {'workspace': {'root': '/task', 'launchDirectory': '/launch', 'workId': 'work', 'workIdSource': 'summary'}, 'approval': {'status': 'approved', 'evidence': 'explicit user instruction'}, 'foreign': {'keep': True}, 'stage': 'plan'}

    def test_patch_preserves_fields_and_rejects_stale_writes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'context.json'
            data = self.baseline()
            context.write_json(path, data)
            result = context.update(path, {'stage': 'verify', 'foreign': {'new': 1}}, context.digest(data))
            self.assertEqual(result['foreign'], {'keep': True, 'new': 1})
            with self.assertRaisesRegex(ValueError, 'stale'):
                context.update(path, {'stage': 'publish'}, context.digest(data))
            self.assertEqual(context.read_json(path), result)
            with self.assertRaisesRegex(ValueError, 'rebind'):
                context.update(path, {'workspace': {'root': '/elsewhere'}}, context.digest(result))
            self.assertEqual(context.read_json(path), result)

    def test_invalid_approval_paths_and_duplicate_repositories(self):
        cases = [{'approval': {'status': 'approved', 'evidence': None}}, {'planPath': 'relative.md'}, {'investigation': {'review': {'decision': 'accepted'}}}, {'repositories': [{'name': 'a', 'origin': 'remote', 'cwd': '/a', 'role': 'primary'}] * 2}]
        for patch in cases:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                context.validate(context.merge(self.baseline(), patch))

    def test_atomic_rejects_symlink_without_touching_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target, link = root / 'target.json', root / 'link.json'
            context.write_json(target, self.baseline())
            link.symlink_to(target)
            with self.assertRaises(ValueError):
                context.update(link, {'stage': 'done'}, context.digest(self.baseline()))
            self.assertEqual(context.read_json(target), self.baseline())

    def test_cli_from_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, target = root / 'input.json', root / 'state.json'
            source.write_text(json.dumps(self.baseline()))
            result = subprocess.run([sys.executable, str(Path(context.__file__)), 'init', str(target), '--input', str(source)], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)['digest'], context.digest(self.baseline()))


if __name__ == '__main__':
    unittest.main()
