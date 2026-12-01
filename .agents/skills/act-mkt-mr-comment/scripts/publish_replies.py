import argparse
import fcntl
import os
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote
from host_cli import HostAPI, HostError


class ReplyError(ValueError):
    def __init__(self, message, code=3):
        super().__init__(message)
        self.code = code


def validate(doc):
    if doc.get('kind') not in ('gitlab', 'github') or not isinstance(doc.get('project'), str) or not doc['project'] or type(doc.get('iid')) is not int or doc['iid'] < 1:
        raise ReplyError('invalid review identity')
    for key in ('host', 'expectedHeadSha', 'sourceBranch', 'targetBranch'):
        if not isinstance(doc.get(key), str) or not doc[key]:
            raise ReplyError('missing ' + key)
    for key in ('sourceProjectId', 'targetProjectId'):
        if type(doc.get(key)) is not int or doc[key] < 1:
            raise ReplyError('missing ' + key)
    if not isinstance(doc.get('actions'), list):
        raise ReplyError('actions must be an array')
    ids, markers = set(), set()
    for action in doc['actions']:
        for key in ('id', 'body', 'marker'):
            if not isinstance(action.get(key), str) or not action[key].strip():
                raise ReplyError('missing action ' + key)
        if action['id'] in ids or action['marker'] in markers:
            raise ReplyError('duplicate action ID or marker')
        ids.add(action['id'])
        markers.add(action['marker'])
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9:._/-]*', action['marker']):
            raise ReplyError('invalid marker')
        valid_types = ('gitlab-discussion', 'gitlab-note') if doc['kind'] == 'gitlab' else ('github-review', 'github-issue')
        if action.get('type') not in valid_types or type(action.get('parentId')) is not int or action['parentId'] < 1:
            raise ReplyError('invalid native parent identity')
        if action['type'] == 'gitlab-discussion' and not re.fullmatch(r'[A-Za-z0-9_-]+', action.get('discussionId', '')):
            raise ReplyError('missing discussion ID')


def base_path(doc):
    if doc['kind'] == 'gitlab':
        return f'projects/{quote(doc["project"], safe="")}/merge_requests/{doc["iid"]}'
    return f'repos/{doc["project"]}/pulls/{doc["iid"]}'


def guard(api, doc):
    review = api.request(base_path(doc))
    if doc['kind'] == 'gitlab':
        state, head = review['state'], review['diff_refs']['head_sha']
        actual = (review['source_project_id'], review['target_project_id'], review['source_branch'], review['target_branch'])
        opened = state == 'opened'
    else:
        state, head = review['state'], review['head']['sha']
        actual = (review['head']['repo']['id'] if review['head']['repo'] else None, review['base']['repo']['id'], review['head']['ref'], review['base']['ref'])
        opened = state == 'open' and not review['merged']
    if not opened:
        raise ReplyError('review is closed or merged', 11)
    expected = tuple(doc[key] for key in ('sourceProjectId', 'targetProjectId', 'sourceBranch', 'targetBranch'))
    if head != doc['expectedHeadSha'] or actual != expected:
        raise ReplyError('review source/target changed; refresh approval', 10)
    return review


def comments(api, doc):
    base = base_path(doc)
    if doc['kind'] == 'gitlab':
        result = []
        for discussion in api.pages(base + '/discussions'):
            for note in discussion['notes']:
                result.append(dict(note, nativeKind='gitlab-note' if discussion.get('individual_note') else 'gitlab-discussion', discussionId=discussion['id']))
        return result
    review = [dict(c, nativeKind='github-review') for c in api.pages(base + '/comments')]
    general = [dict(c, nativeKind='github-issue') for c in api.pages(f'repos/{doc["project"]}/issues/{doc["iid"]}/comments')]
    return review + general


def body_for(action):
    return action['body'] + '\n\n<!-- ' + action['marker'] + ' -->'


def inspect(action, rows, review, kind):
    parents = [r for r in rows if r['id'] == action['parentId'] and r['nativeKind'] == action['type']]
    if len(parents) != 1:
        raise ReplyError('native parent missing or ambiguous')
    parent = parents[0]
    if action['type'] == 'gitlab-discussion' and parent['discussionId'] != action['discussionId']:
        raise ReplyError('native discussion mismatch')
    if action['type'] == 'github-review' and parent.get('in_reply_to_id'):
        raise ReplyError('GitHub replies require the original root comment as parentId')
    if action['type'] in ('gitlab-note', 'github-issue'):
        reference = review['web_url'] + '#note_' + str(parent['id']) if kind == 'gitlab' else parent['html_url']
        if reference not in action['body']:
            raise ReplyError('general reply must include approved native parent URL')
    marker = '<!-- ' + action['marker'] + ' -->'
    hits = [r for r in rows if marker in r.get('body', '')]
    if len(hits) > 1:
        raise ReplyError('duplicate reply marker')
    if not hits:
        return None
    hit = hits[0]
    if hit['body'] != body_for(action) or hit['nativeKind'] != action['type']:
        raise ReplyError('existing reply body/type conflict')
    if action['type'] == 'gitlab-discussion' and hit['discussionId'] != action['discussionId']:
        raise ReplyError('existing reply discussion conflict')
    if action['type'] == 'github-review' and hit.get('in_reply_to_id') != action['parentId']:
        raise ReplyError('existing reply parent conflict')
    return hit


class Journal:
    def __init__(self, path, doc):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = self.path.with_suffix(self.path.suffix + '.lock').open('a')
        try:
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            self.lock.close()
            raise ReplyError('reply delivery is already running') from exc
        fingerprint = hashlib.sha256(json.dumps(doc, sort_keys=True).encode()).hexdigest()
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {'fingerprint': fingerprint, 'actions': {}}
        if self.data['fingerprint'] != fingerprint:
            self.lock.close()
            raise ReplyError('journal belongs to different actions; reconcile it before using a new journal')

    def set(self, action_id, value):
        self.data['actions'][action_id] = value
        temp = self.path.with_suffix(self.path.suffix + '.tmp')
        with temp.open('w') as stream:
            json.dump(self.data, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, self.path)

    def close(self):
        self.lock.close()


def publish(doc, api, apply=False, journal=None):
    validate(doc)
    if apply and journal is None:
        raise ReplyError('persistent journal required for delivery')
    review = guard(api, doc)
    rows = comments(api, doc)
    for action in doc['actions']:
        inspect(action, rows, review, doc['kind'])
    results = []
    for action in doc['actions']:
        review = guard(api, doc)
        rows = comments(api, doc)
        existing = inspect(action, rows, review, doc['kind'])
        if existing:
            if journal is not None:
                journal.set(action['id'], dict(status='confirmed', replyId=existing['id']))
            results.append(dict(id=action['id'], status='existing', replyId=existing['id']))
            continue
        if not apply:
            results.append(dict(id=action['id'], status='would-post'))
            continue
        previous = journal.data['actions'].get(action['id'])
        if previous:
            return results + [dict(id=action['id'], status='unconfirmed', error='prior write is not visible; reconcile before retrying')], 1
        base = base_path(doc)
        if action['type'] == 'gitlab-discussion':
            endpoint = base + '/discussions/' + action['discussionId'] + '/notes'
        elif action['type'] == 'gitlab-note':
            endpoint = base + '/notes'
        elif action['type'] == 'github-review':
            endpoint = base + '/comments/' + str(action['parentId']) + '/replies'
        else:
            endpoint = f'repos/{doc["project"]}/issues/{doc["iid"]}/comments'
        error = None
        journal.set(action['id'], dict(status='in-flight', endpoint=endpoint))
        try:
            api.request(endpoint, 'POST', {'body': body_for(action)})
        except HostError as exc:
            error = str(exc)
        try:
            back = inspect(action, comments(api, doc), review, doc['kind'])
        except HostError as exc:
            return results + [dict(id=action['id'], status='unconfirmed', error=str(exc))], 1
        if back is None:
            return results + [dict(id=action['id'], status='unconfirmed', error=error or 'reply absent after post')], 1
        journal.set(action['id'], dict(status='confirmed', replyId=back['id']))
        results.append(dict(id=action['id'], status='created', replyId=back['id']))
        guard(api, doc)
    return results, 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('actions')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--approved-sha256')
    parser.add_argument('--journal')
    args = parser.parse_args()
    raw = Path(args.actions).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if args.apply and args.approved_sha256 != digest:
        raise ReplyError('supply SHA256 of the exact human-approved actions')
    doc = json.loads(raw)
    journal = Journal(args.journal or str(Path(args.actions).resolve()) + '.delivery.json', doc) if args.apply else None
    try:
        results, code = publish(doc, HostAPI(doc['kind'], doc['host']), args.apply, journal)
    finally:
        if journal:
            journal.close()
    print(json.dumps(dict(actionsSha256=digest, actions=results), indent=2))
    return code


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (HostError, ValueError, KeyError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(getattr(exc, 'code', 3))
