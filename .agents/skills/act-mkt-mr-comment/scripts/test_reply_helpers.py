import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host_cli import HostError
from publish_replies import Journal, ReplyError, body_for, publish


def fixture(kind='gitlab'):
    action = dict(id='R1', type='gitlab-discussion', parentId=10, discussionId='discussion-1', body='Verified fix', marker='act-mkt-reply:R1')
    if kind == 'github':
        action.update(type='github-review')
        del action['discussionId']
    return dict(kind=kind, host='gitlab.agodadev.io' if kind == 'gitlab' else 'github.com', project='group/repo', iid=7,
                expectedHeadSha='abc', sourceProjectId=2, targetProjectId=1, sourceBranch='feature', targetBranch='main', actions=[action])


class API:
    def __init__(self, kind='gitlab', timeout=False, visible=True):
        self.kind, self.timeout, self.visible = kind, timeout, visible
        self.posts = []
        self.discussions = [dict(id='discussion-1', individual_note=False, notes=[dict(id=10, body='Please fix')])]
        self.inline = [dict(id=10, body='Please fix')]
        self.general = [dict(id=20, body='Please fix', html_url='https://github.com/group/repo/pull/7#issuecomment-20')]
        if kind == 'gitlab':
            self.review = dict(state='opened', diff_refs={'head_sha': 'abc'}, source_project_id=2, target_project_id=1, source_branch='feature', target_branch='main', web_url='https://gitlab.agodadev.io/group/repo/-/merge_requests/7')
        else:
            self.review = dict(state='open', merged=False, head=dict(sha='abc', repo={'id': 2}, ref='feature'), base=dict(repo={'id': 1}, ref='main'))

    def request(self, endpoint, method='GET', payload=None):
        if method == 'GET':
            return copy.deepcopy(self.review)
        self.posts.append((endpoint, payload))
        if self.visible:
            row = dict(id=100, body=payload['body'])
            if self.kind == 'gitlab':
                self.discussions[0]['notes'].append(row)
            else:
                self.inline.append(dict(row, in_reply_to_id=10))
        if self.timeout:
            raise HostError('timeout')
        return dict(id=100)

    def pages(self, endpoint):
        if self.kind == 'gitlab':
            return copy.deepcopy(self.discussions)
        return copy.deepcopy(self.general if '/issues/' in endpoint else self.inline)


class ReplyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)/'delivery.json'

    def journal(self, doc):
        journal = Journal(self.path, doc)
        self.addCleanup(journal.close)
        return journal

    def test_timeout_with_successful_readback_and_repeat_does_not_post(self):
        for kind in ('gitlab', 'github'):
            with self.subTest(kind=kind):
                self.path = Path(self.temp.name)/(kind+'.json')
                doc, api = fixture(kind), API(kind, timeout=True)
                journal = self.journal(doc)
                results, code = publish(doc, api, True, journal)
                self.assertEqual(code, 0)
                self.assertEqual(results[0]['status'], 'created')
                self.assertEqual(journal.data['actions']['R1']['status'], 'confirmed')
                results, code = publish(doc, api, True, journal)
                self.assertEqual(results[0]['status'], 'existing')
                self.assertEqual(len(api.posts), 1)
                if kind == 'github':
                    self.assertTrue(api.posts[0][0].endswith('/comments/10/replies'))

    def test_uncertain_invisible_post_blocks_retry_across_process_restarts(self):
        doc, api = fixture(), API(timeout=True, visible=False)
        journal = self.journal(doc)
        self.assertEqual(publish(doc, api, True, journal)[1], 1)
        journal.close()
        recovered = self.journal(doc)
        self.assertEqual(publish(doc, api, True, recovered)[1], 1)
        self.assertEqual(len(api.posts), 1)
        self.assertEqual(recovered.data['actions']['R1']['status'], 'in-flight')

    def test_duplicate_or_conflicting_marker_blocks_all_writes(self):
        doc, api = fixture(), API()
        doc['actions'].append(dict(doc['actions'][0], id='R2', marker='other'))
        api.discussions[0]['notes'].append(dict(id=100, body=body_for(doc['actions'][1])+'edited'))
        with self.assertRaisesRegex(ReplyError, 'conflict'):
            publish(doc, api, True, self.journal(doc))
        self.assertEqual(api.posts, [])
        api.discussions[0]['notes'].append(copy.deepcopy(api.discussions[0]['notes'][-1]))
        with self.assertRaisesRegex(ReplyError, 'duplicate'):
            publish(doc, api)

    def test_moved_closed_and_changed_fork_guards(self):
        for change, code in [({'state': 'closed'}, 11), ({'diff_refs': {'head_sha': 'moved'}}, 10), ({'source_project_id': 9}, 10)]:
            doc, api = fixture(), API()
            api.review.update(change)
            with self.assertRaises(ReplyError) as caught:
                publish(doc, api)
            self.assertEqual(caught.exception.code, code)
            self.assertEqual(api.posts, [])

    def test_wrong_parent_and_type_never_fall_back(self):
        doc, api = fixture(), API()
        doc['actions'][0]['discussionId'] = 'wrong'
        with self.assertRaisesRegex(ReplyError, 'mismatch'):
            publish(doc, api)
        doc['actions'][0]['type'] = 'gitlab-note'
        with self.assertRaisesRegex(ReplyError, 'parent'):
            publish(doc, api)
        doc, api = fixture('github'), API('github')
        api.inline[0]['in_reply_to_id'] = 9
        with self.assertRaisesRegex(ReplyError, 'original root'):
            publish(doc, api)

    def test_general_reply_requires_exact_parent_reference(self):
        doc, api = fixture('github'), API('github')
        doc['actions'][0].update(type='github-issue', parentId=20)
        with self.assertRaisesRegex(ReplyError, 'parent URL'):
            publish(doc, api)
        doc['actions'][0]['body'] += '\n' + api.general[0]['html_url']
        self.assertEqual(publish(doc, api)[0][0]['status'], 'would-post')

    def test_journal_rejects_different_actions_and_concurrent_runner(self):
        doc = fixture()
        journal = self.journal(doc)
        with self.assertRaisesRegex(ReplyError, 'already running'):
            Journal(self.path, doc)
        journal.set('R1', {'status': 'in-flight'})
        journal.close()
        doc['actions'][0]['body'] = 'changed'
        with self.assertRaisesRegex(ReplyError, 'different actions'):
            Journal(self.path, doc)

    def test_read_only_cli_from_isolated_skill_install(self):
        root = Path(self.temp.name)
        shutil.copytree(Path(__file__).resolve().parent, root/'scripts')
        doc = fixture()
        path = root/'actions.json'
        path.write_text(json.dumps(doc))
        cli = root/'glab'
        cli.write_text('''#!/usr/bin/env python3
import json, sys
args=sys.argv[1:]
assert '--hostname' not in args
assert args[args.index('--method')+1]=='GET'
endpoint=args[args.index('--method')+2]
if '/discussions' in endpoint:
    print(json.dumps([{'id':'discussion-1','individual_note':False,'notes':[{'id':10,'body':'Please fix'}]}]))
else:
    print(json.dumps({'state':'opened','source_project_id':2,'target_project_id':1,'source_branch':'feature','target_branch':'main','diff_refs':{'head_sha':'abc'}}))
''')
        cli.chmod(0o755)
        env = dict(os.environ, PATH=str(root)+os.pathsep+os.environ['PATH'], ACT_MKT_GITLAB_TRANSPORT='proxy', PYTHONDONTWRITEBYTECODE='1')
        result = subprocess.run([sys.executable, str(root/'scripts/publish_replies.py'), str(path)], cwd='/tmp', env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['actions'][0]['status'], 'would-post')
        self.assertFalse(Path(str(path)+'.delivery.json').exists())
        denied = subprocess.run([sys.executable, str(root/'scripts/publish_replies.py'), str(path), '--apply', '--approved-sha256', 'wrong'], cwd='/tmp', env=env, text=True, capture_output=True)
        self.assertEqual(denied.returncode, 3)


if __name__ == '__main__':
    unittest.main()
