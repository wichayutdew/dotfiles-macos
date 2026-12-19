import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_cli import HostAPI, HostError
from review_snapshot import fetch, delta
from validate_actions import anchors, validate
from publish_review import Journal, PublicationError, publish, body_for

PATCH = 'diff --git a/old.txt b/new.txt\n--- a/old.txt\n+++ b/new.txt\n@@ -2,2 +2,2 @@\n-old\n+new\n same\n'


def fixture():
    index = dict(kind='gitlab', host='gitlab.agodadev.io', project='group/repo', iid=7, headSha='abc', baseBranchSha='target-tip',
                 diffRefs=dict(base_sha='base', start_sha='start', head_sha='abc'), sourceProject={'id': 2}, targetProject={'id': 1},
                 sourceBranch='feature', targetBranch='main', diffSha256=hashlib.sha256(PATCH.encode()).hexdigest())
    doc = {key: index[key] for key in ('kind', 'host', 'project', 'iid', 'sourceBranch', 'targetBranch', 'diffRefs', 'baseBranchSha')}
    doc.update(expectedHeadSha='abc', sourceProjectId=2, targetProjectId=1,
               actions=[dict(id='F1', marker='act-mkt-review:F1', type='inline-comment', body='Fix this', path='new.txt', oldPath='old.txt', line=2, side='new')])
    return index, doc


class TransportTests(unittest.TestCase):
    @patch.dict(os.environ, {'ACT_MKT_GITLAB_TRANSPORT': 'proxy'}, clear=True)
    @patch('host_cli.subprocess.run')
    def test_proxy_json_stdin_and_host_guard(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, '{"id": 1}', '')
        self.assertEqual(HostAPI('gitlab', 'gitlab.agodadev.io').request('projects/1/notes', 'POST', {'body': 'line\n$literal'}), {'id': 1})
        args, kwargs = run.call_args
        self.assertNotIn('--hostname', args[0])
        self.assertIn('Content-Type: application/json', args[0])
        self.assertEqual(json.loads(kwargs['input']), {'body': 'line\n$literal'})
        with self.assertRaises(HostError):
            HostAPI('gitlab', 'other.example')

    @patch.dict(os.environ, {'ACT_MKT_GITLAB_TRANSPORT': 'direct'}, clear=True)
    @patch('host_cli.subprocess.run')
    def test_direct_host_and_no_timeout_retry(self, run):
        run.side_effect = subprocess.TimeoutExpired('glab', 1)
        with self.assertRaises(HostError):
            HostAPI('gitlab', 'git.example').request('projects/1', 'PUT', {})
        self.assertEqual(run.call_count, 1)
        self.assertIn('git.example', run.call_args.args[0])

    @patch.dict(os.environ, {'CODEMASTER_WORKSPACE_ID': 'x'}, clear=True)
    def test_auto_proxy(self):
        self.assertTrue(HostAPI('gitlab', 'gitlab.agodadev.io').proxy)
        self.assertFalse(HostAPI('github', 'github.com').proxy)

    def test_paginated_object_and_repeated_pages(self):
        api = HostAPI('github', 'github.com')
        with patch.object(api, 'request', side_effect=[{'check_runs': list(range(100))}, {'check_runs': [100]}]) as request:
            self.assertEqual(len(api.pages('repos/a/b/check-runs?filter=all', 'check_runs')), 101)
            self.assertIn('page=2', request.call_args.args[0])
        with patch.object(api, 'request', return_value=list(range(100))):
            with self.assertRaisesRegex(HostError, 'repeated'):
                api.pages('rows')


class ActionTests(unittest.TestCase):
    def test_changed_lines_rename_and_deletion(self):
        index, doc = fixture()
        self.assertTrue(validate(doc, index, PATCH)['valid'])
        doc['actions'][0]['side'] = 'old'
        self.assertTrue(validate(doc, index, PATCH)['valid'])
        deleted = 'diff --git a/a.txt b/a.txt\n--- a/a.txt\n+++ /dev/null\n@@ -1 +0,0 @@\n-gone\n'
        self.assertEqual(anchors(deleted)['a.txt']['old'], {1})
        self.assertEqual(anchors(deleted)['a.txt']['new'], set())

    def test_reject_context_line_stale_head_digest_and_paths(self):
        for field, value in [('line', 3), ('line', 2.5), ('line', True), ('oldPath', 'wrong.txt'), ('path', 'absent.txt')]:
            index, doc = fixture()
            doc['actions'][0][field] = value
            with self.assertRaises(ValueError):
                validate(doc, index, PATCH)
        index, doc = fixture()
        doc['expectedHeadSha'] = 'stale'
        with self.assertRaisesRegex(ValueError, 'stale'):
            validate(doc, index, PATCH)
        index, doc = fixture()
        with self.assertRaisesRegex(ValueError, 'digest'):
            validate(doc, index, PATCH + '\n')
        doc['baseBranchSha'] = 'stale-base'
        with self.assertRaisesRegex(ValueError, 'target revision'):
            validate(doc, index, PATCH)

    def test_reject_truncated_hunk_and_duplicate_ids(self):
        with self.assertRaisesRegex(ValueError, 'truncated'):
            anchors(PATCH.replace(' same\n', ''))
        index, doc = fixture()
        doc['actions'].append(dict(doc['actions'][0], marker='different'))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            validate(doc, index, PATCH)


class SnapshotTests(unittest.TestCase):
    def test_gitlab_fork_identity_and_changed_revision(self):
        target = dict(id=1, path_with_namespace='group/repo', web_url='https://gitlab.agodadev.io/group/repo', http_url_to_repo='https://gitlab.agodadev.io/group/repo.git')
        source = dict(id=2, path_with_namespace='author/repo', web_url='https://gitlab.agodadev.io/author/repo', http_url_to_repo='https://gitlab.agodadev.io/author/repo.git')
        review = dict(iid=7, source_project_id=2, target_project_id=1, source_branch='feature', target_branch='main', state='opened', diff_refs={'head_sha': 'abc', 'base_sha': 'base', 'start_sha': 'start'}, web_url=target['web_url']+'/-/merge_requests/7')
        class API:
            def request(self, endpoint):
                return {'projects/group%2Frepo': target, 'projects/2': source, 'projects/1/merge_requests/7': review, 'projects/1/merge_requests/7/approvals': {}, 'projects/1/repository/branches/main': {'commit': {'id': 'target-tip'}}}[endpoint]
            def pages(self, endpoint):
                return []
            def raw(self, endpoint):
                return PATCH
        with tempfile.TemporaryDirectory() as out:
            index = fetch(review['web_url'], out, API())
            self.assertEqual(index['sourceProject']['id'], 2)
            self.assertEqual(index['targetProject']['id'], 1)
            self.assertIn('/author/repo.git', index['sourceCloneUrl'])
            self.assertTrue((Path(out)/'snapshot.json').exists())
        api = API()
        original = api.request
        count = 0
        def moved(endpoint):
            nonlocal count
            value = original(endpoint)
            if endpoint == 'projects/1/merge_requests/7':
                count += 1
                if count == 2:
                    return dict(value, diff_refs={'head_sha': 'moved'})
            return value
        api.request = moved
        with tempfile.TemporaryDirectory() as out, self.assertRaisesRegex(HostError, 'changed'):
            fetch(review['web_url'], out, api)

    def test_delta_uses_native_kind_and_detects_edited_feedback(self):
        before = dict(identity={'iid': 1}, revision={'headSha': 'a'}, status={}, comments=[dict(id=1, nativeKind='github-issue', body='before')])
        after = copy.deepcopy(before)
        after['comments'][0]['body'] = 'edited'
        after['comments'].append(dict(id=1, nativeKind='github-review', body='inline'))
        after['revision']['headSha'] = 'b'
        result = delta(before, after)
        self.assertTrue(result['revisionChanged'])
        self.assertEqual(len(result['changed']), 1)
        self.assertEqual(len(result['added']), 1)

    def test_github_fetch_paginates_checks_and_preserves_fork(self):
        repo = dict(id=1, full_name='team/repo', html_url='https://github.com/team/repo', clone_url='https://github.com/team/repo.git')
        fork = dict(id=2, full_name='fork/repo', html_url='https://github.com/fork/repo', clone_url='https://github.com/fork/repo.git')
        review = dict(number=7, head=dict(repo=fork, sha='abc', ref='feature'), base=dict(repo=repo, sha='base', ref='main'), state='open', merged=False, draft=False, html_url=repo['html_url']+'/pull/7')
        class API:
            calls = []
            def request(self, endpoint):
                return review
            def pages(self, endpoint, array_key=None):
                self.calls.append((endpoint, array_key))
                return []
            def raw(self, endpoint, accept):
                return PATCH
        api = API()
        with tempfile.TemporaryDirectory() as out:
            index = fetch(review['html_url'], out, api)
            self.assertEqual(index['sourceProject']['id'], 2)
        self.assertIn(('repos/team/repo/commits/abc/check-runs', 'check_runs'), api.calls)
        self.assertIn(('repos/team/repo/commits/abc/statuses', None), api.calls)


class PublicationAPI:
    def __init__(self, document, visible=True, timeout=False):
        self.document = document
        self.visible, self.timeout = visible, timeout
        self.posts, self.stored = [], []
        self.target_head = document['baseBranchSha']
        self.source_head = document['expectedHeadSha']
        self.closed = False

    def request(self, endpoint, method='GET', payload=None):
        doc = self.document
        if method == 'GET':
            if '/repository/branches/' in endpoint:
                return {'commit': {'id': self.target_head}}
            if doc['kind'] == 'gitlab':
                return dict(state='closed' if self.closed else 'opened', source_project_id=doc['sourceProjectId'], target_project_id=doc['targetProjectId'], source_branch=doc['sourceBranch'], target_branch=doc['targetBranch'], diff_refs=dict(doc['diffRefs'], head_sha=self.source_head))
            return dict(state='closed' if self.closed else 'open', merged=False, head=dict(repo={'id': doc['sourceProjectId']}, ref=doc['sourceBranch'], sha=self.source_head), base=dict(repo={'id': doc['targetProjectId']}, ref=doc['targetBranch'], sha=self.target_head))
        self.posts.append((endpoint, copy.deepcopy(payload)))
        if doc['kind'] == 'gitlab':
            note = dict(payload, id=100 + len(self.stored))
            self.stored.append(dict(id='D' + str(len(self.stored)), individual_note=endpoint.endswith('/notes'), notes=[note]))
        elif endpoint.endswith('/reviews'):
            for item in payload['comments']:
                self.stored.append(dict(item, id=100 + len(self.stored), commit_id=payload['commit_id'], nativeKind='review'))
        else:
            self.stored.append(dict(payload, id=100 + len(self.stored), nativeKind='issue'))
        if self.timeout:
            raise HostError('accepted write timed out before response')
        return {'id': 100}

    def pages(self, endpoint):
        if not self.visible:
            return []
        if self.document['kind'] == 'gitlab':
            return copy.deepcopy(self.stored)
        kind = 'issue' if '/issues/' in endpoint else 'review'
        return [copy.deepcopy(row) for row in self.stored if row['nativeKind'] == kind]


class PublicationRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def document(self, kind):
        index, doc = fixture()
        doc['kind'] = kind
        doc['host'] = 'github.com' if kind == 'github' else doc['host']
        if kind == 'github':
            del doc['diffRefs']
        return doc

    def journal(self, doc, writable=True):
        digest = hashlib.sha256(json.dumps(doc).encode()).hexdigest()
        journal = Journal(self.root / (doc['kind'] + '.json'), digest, doc, writable)
        self.addCleanup(journal.close)
        return journal

    def test_accepted_but_invisible_write_never_reposts_after_restart(self):
        for kind in ('gitlab', 'github'):
            with self.subTest(kind=kind):
                doc = self.document(kind)
                api = PublicationAPI(doc, visible=False, timeout=True)
                journal = self.journal(doc)
                results, code = publish(api, doc, journal)
                self.assertEqual(code, 1)
                self.assertEqual(results[0]['status'], 'not-found-after-post')
                self.assertEqual(journal.data['actions']['F1']['status'], 'in-flight')
                journal.close()
                recovered = self.journal(doc)
                results, code = publish(api, doc, recovered)
                self.assertEqual(code, 1)
                self.assertEqual(results[0]['status'], 'unconfirmed')
                self.assertEqual(len(api.posts), 1)
                api.visible = True
                results, code = publish(api, doc, recovered)
                self.assertEqual(code, 0)
                self.assertEqual(results[0]['status'], 'existing')
                self.assertEqual(len(api.posts), 1)
                self.assertEqual(recovered.data['actions']['F1']['status'], 'confirmed')

    def test_uncertain_batch_blocks_generic_comments_and_other_missing_actions(self):
        doc = self.document('github')
        doc['actions'].append(dict(doc['actions'][0], id='F2', marker='act-mkt-review:F2'))
        doc['actions'].append(dict(id='G1', marker='act-mkt-review:G1', body='Evidence', type='generic-comment', reason='Missing proof'))
        api = PublicationAPI(doc, visible=False)
        journal = self.journal(doc)
        self.assertEqual(publish(api, doc, journal)[1], 1)
        self.assertEqual(set(journal.data['actions']), {'F1', 'F2'})
        self.assertEqual(len(api.posts), 1)
        self.assertEqual(api.posts[0][1]['event'], 'COMMENT')
        self.assertEqual(publish(api, doc, journal)[1], 1)
        self.assertEqual(len(api.posts), 1)

    def test_changed_base_with_same_head_stops_both_hosts_before_write(self):
        for kind in ('gitlab', 'github'):
            with self.subTest(kind=kind):
                doc = self.document(kind)
                doc['actions'][0]['side'] = 'old'
                api = PublicationAPI(doc)
                api.target_head = 'moved-base'
                with self.assertRaises(PublicationError) as error:
                    publish(api, doc, self.journal(doc))
                self.assertEqual(error.exception.code, 10)
                self.assertEqual(api.posts, [])

    def test_reconciliation_checks_root_parent_and_native_id(self):
        for kind in ('gitlab', 'github'):
            with self.subTest(kind=kind):
                doc = self.document(kind)
                api = PublicationAPI(doc)
                journal = self.journal(doc)
                self.assertEqual(publish(api, doc, journal)[1], 0)
                if kind == 'gitlab':
                    api.stored[0]['notes'][0]['id'] = 999
                else:
                    api.stored[0]['id'] = 999
                results, code = publish(api, doc, journal)
                self.assertEqual(code, 3)
                self.assertEqual(results[0]['reason'], 'journal-identity-mismatch')
                self.assertEqual(len(api.posts), 1)
                if kind == 'gitlab':
                    api.stored[0]['notes'].insert(0, {'id': 42, 'body': 'Other root'})
                else:
                    api.stored[0]['in_reply_to_id'] = 42
                self.assertEqual(publish(api, doc, journal)[1], 3)

    def test_lock_and_approved_document_binding(self):
        doc = self.document('gitlab')
        journal = self.journal(doc)
        with self.assertRaisesRegex(PublicationError, 'already running'):
            self.journal(doc)
        publish(PublicationAPI(doc, visible=False), doc, journal)
        journal.close()
        changed = copy.deepcopy(doc)
        changed['actions'][0]['body'] = 'Different approved body'
        with self.assertRaisesRegex(PublicationError, 'different approved actions'):
            self.journal(changed)

    def test_dry_run_does_not_create_or_modify_journal(self):
        doc = self.document('gitlab')
        api = PublicationAPI(doc)
        journal = self.journal(doc, writable=False)
        result, code = publish(api, doc, journal, dry=True)
        self.assertEqual(code, 0)
        self.assertEqual(result[0]['status'], 'would-post')
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(api.posts, [])


class PublisherCLI(unittest.TestCase):
    @unittest.skipUnless(shutil.which('jq') and shutil.which('bash'), 'requires Bash and jq')
    def test_isolated_dry_run_publish_and_duplicate_readback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copytree(Path(__file__).resolve().parent, root/'scripts')
            index, doc = fixture()
            (root/'index.json').write_text(json.dumps(index))
            (root/'diff.patch').write_text(PATCH)
            doc['evidenceIndex'] = 'index.json'
            path = root/'actions.json'
            path.write_text(json.dumps(doc))
            state = root/'state.json'
            state.write_text(json.dumps(dict(notes=[], writes=0)))
            cli = root/'glab'
            cli.write_text('''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
args=sys.argv[1:]
assert '--hostname' not in args
method=args[args.index('--method')+1]
endpoint=args[args.index('--method')+2]
p=Path(os.environ['FIXTURE_STATE'])
s=json.loads(p.read_text())
if method=='POST':
    payload=json.load(sys.stdin)
    s['writes']+=1
    s['notes'].append({'id':'D1','notes':[dict(payload,id=42)]})
    p.write_text(json.dumps(s))
    print('{}')
elif '/discussions' in endpoint:
    print(json.dumps(s['notes']))
elif '/repository/branches/' in endpoint:
    print(json.dumps({'commit':{'id':'target-tip'}}))
else:
    print(json.dumps({'state':'opened','source_project_id':2,'target_project_id':1,'source_branch':'feature','target_branch':'main','diff_refs':{'head_sha':'abc','base_sha':'base','start_sha':'start'}}))
''')
            cli.chmod(0o755)
            env = dict(os.environ, PATH=str(root)+os.pathsep+os.environ['PATH'], ACT_MKT_GITLAB_TRANSPORT='proxy', FIXTURE_STATE=str(state), PYTHONDONTWRITEBYTECODE='1')
            command = ['bash', str(root/'scripts/publish-review.sh'), str(path)]
            dry = subprocess.run(command+['--dry-run'], cwd='/tmp', env=env, text=True, capture_output=True)
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertEqual(json.loads(dry.stdout)[0]['status'], 'would-post')
            approval = subprocess.run(command+['--dry-run', '--with-digest'], cwd='/tmp', env=env, text=True, capture_output=True)
            self.assertEqual(approval.returncode, 0, approval.stderr)
            preview = json.loads(approval.stdout)
            self.assertEqual(preview['results'], json.loads(dry.stdout))
            digest = preview['actionsSha256']
            self.assertEqual(digest, hashlib.sha256(path.read_bytes()).hexdigest())
            for status in ('created', 'existing'):
                result = subprocess.run(command+['--approved-sha256', digest], cwd='/tmp', env=env, text=True, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)[0]['status'], status)
            self.assertEqual(json.loads(state.read_text())['writes'], 1)
            rejected = subprocess.run(command+['--approved-sha256', 'wrong'], cwd='/tmp', env=env, text=True, capture_output=True)
            self.assertEqual(rejected.returncode, 3)


if __name__ == '__main__':
    unittest.main()
