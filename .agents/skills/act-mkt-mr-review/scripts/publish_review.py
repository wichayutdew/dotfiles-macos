import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote
from host_cli import HostAPI, HostError
from validate_actions import validate


class PublicationError(ValueError):
    def __init__(self, message, code=3):
        super().__init__(message)
        self.code = code


class Journal:
    def __init__(self, path, digest, document, writable):
        self.path = Path(path).resolve()
        self.writable = writable
        self.lock = None
        if writable:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.lock = self.path.with_suffix(self.path.suffix + '.lock').open('a')
            try:
                fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                self.close()
                raise PublicationError('review publication is already running') from exc
        try:
            self.data = json.loads(self.path.read_text()) if self.path.exists() else dict(approvedSha256=digest, document=document, actions={})
            if self.data.get('approvedSha256') != digest or self.data.get('document') != document or not isinstance(self.data.get('actions'), dict):
                raise PublicationError('journal belongs to different approved actions; reconcile prior delivery first')
        except BaseException:
            self.close()
            raise

    def save(self):
        temporary = self.path.with_suffix(self.path.suffix + '.tmp')
        with temporary.open('w') as stream:
            json.dump(self.data, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, self.path)
        directory = os.open(str(self.path.parent), os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    def begin(self, actions, endpoint, payload):
        if not self.writable:
            raise PublicationError('read-only journal')
        for action in actions:
            if action['id'] in self.data['actions']:
                raise PublicationError('prior attempt must be reconciled before another POST', 1)
        for action in actions:
            self.data['actions'][action['id']] = dict(status='in-flight', action=action, endpoint=endpoint, payload=payload)
        self.save()

    def confirm(self, action, result):
        if self.writable:
            previous = self.data['actions'].get(action['id'], {})
            self.data['actions'][action['id']] = dict(previous, status='confirmed', action=action, native=native_identity(result))
            self.save()

    def close(self):
        if self.lock is not None:
            self.lock.close()


def body_for(action):
    return action['body'] + '\n\n<!-- ' + action['marker'] + ' -->'


def native_identity(result):
    return {key: result[key] for key in ('discussionId', 'noteId', 'commentId') if key in result}


def review_base(doc):
    if doc['kind'] == 'gitlab':
        return f'projects/{quote(doc["project"], safe="")}/merge_requests/{doc["iid"]}'
    return f'repos/{doc["project"]}/pulls/{doc["iid"]}'


def guard(api, doc):
    current = api.request(review_base(doc))
    if doc['kind'] == 'gitlab':
        if current['state'] != 'opened':
            raise PublicationError('review is closed or merged', 11)
        identity = (current['source_project_id'], current['target_project_id'], current['source_branch'], current['target_branch'])
        if current['diff_refs'] != doc['diffRefs']:
            raise PublicationError('GitLab diff refs moved; refresh approval', 10)
        branch = api.request(f'projects/{doc["targetProjectId"]}/repository/branches/{quote(doc["targetBranch"], safe="")}')
        head, base = current['diff_refs']['head_sha'], branch['commit']['id']
    else:
        if current['state'] != 'open' or current.get('merged'):
            raise PublicationError('review is closed or merged', 11)
        identity = (current['head']['repo']['id'] if current['head']['repo'] else None, current['base']['repo']['id'], current['head']['ref'], current['base']['ref'])
        head, base = current['head']['sha'], current['base']['sha']
    expected = tuple(doc[key] for key in ('sourceProjectId', 'targetProjectId', 'sourceBranch', 'targetBranch'))
    if identity != expected or head != doc['expectedHeadSha'] or base != doc['baseBranchSha']:
        raise PublicationError('source/target identity or revision moved; refresh approval', 10)


def comments(api, doc):
    base = review_base(doc)
    if doc['kind'] == 'gitlab':
        return [dict(note, discussionId=discussion['id'], root=(i == 0), individualNote=discussion.get('individual_note', False))
                for discussion in api.pages(base + '/discussions') for i, note in enumerate(discussion['notes'])]
    inline = [dict(row, nativeKind='review') for row in api.pages(base + '/comments')]
    general = [dict(row, nativeKind='issue') for row in api.pages(f'repos/{doc["project"]}/issues/{doc["iid"]}/comments')]
    return inline + general


def reconcile(doc, action, rows, journal):
    result = dict(id=action['id'], type=action['type'])
    marker = '<!-- ' + action['marker'] + ' -->'
    hits = [row for row in rows if marker in (row.get('body') or '')]
    if not hits:
        if action['id'] in journal.data['actions']:
            return dict(result, status='unconfirmed', reason='prior-write-not-visible')
        return dict(result, status='missing')
    if len(hits) != 1:
        return dict(result, status='conflict', reason='duplicate-marker')
    hit = hits[0]
    if hit['body'] != body_for(action):
        return dict(result, status='conflict', reason='body-mismatch')
    if doc['kind'] == 'gitlab':
        position = hit.get('position')
        if action['type'] == 'generic-comment':
            matching = hit['root'] and hit['individualNote'] and position is None
        else:
            expected = dict(doc['diffRefs'], position_type='text', old_path=action.get('oldPath', action['path']), new_path=action['path'])
            expected.update(old_line=action['line'] if action.get('side', 'new') == 'old' else None,
                            new_line=action['line'] if action.get('side', 'new') != 'old' else None, line_range=None)
            matching = hit['root'] and not hit['individualNote'] and position is not None and all(position.get(key) == value for key, value in expected.items())
        result.update(discussionId=hit['discussionId'], noteId=hit['id'])
    else:
        if action['type'] == 'generic-comment':
            matching = hit['nativeKind'] == 'issue'
        else:
            matching = (hit['nativeKind'] == 'review' and not hit.get('in_reply_to_id') and hit.get('commit_id') == doc['expectedHeadSha']
                        and hit.get('path') == action['path'] and hit.get('line') == action['line']
                        and hit.get('side') == ('LEFT' if action.get('side', 'new') == 'old' else 'RIGHT') and hit.get('start_line') is None)
        result['commentId'] = hit['id']
    if not matching:
        return dict(result, status='conflict', reason='native-type-or-anchor-mismatch')
    prior = journal.data['actions'].get(action['id'])
    if prior and (prior.get('action') != action or (prior.get('native') and prior['native'] != native_identity(result))):
        return dict(result, status='conflict', reason='journal-identity-mismatch')
    return dict(result, status='existing')


def status_code(results):
    if any(row['status'] == 'conflict' for row in results):
        return 3
    if any(row['status'] in ('unconfirmed', 'not-found-after-post', 'readback-unavailable') for row in results):
        return 1
    return 0


def preflight(api, doc, journal):
    guard(api, doc)
    rows = comments(api, doc)
    results = [reconcile(doc, action, rows, journal) for action in doc['actions']]
    for action, result in zip(doc['actions'], results):
        if result['status'] == 'existing':
            journal.confirm(action, result)
    return results


def payload_for(doc, actions):
    base = review_base(doc)
    if doc['kind'] == 'github' and actions[0]['type'] == 'inline-comment':
        return base + '/reviews', dict(commit_id=doc['expectedHeadSha'], event='COMMENT', body='', comments=[
            dict(path=a['path'], line=a['line'], side='LEFT' if a.get('side', 'new') == 'old' else 'RIGHT', body=body_for(a)) for a in actions])
    action = actions[0]
    payload = {'body': body_for(action)}
    if doc['kind'] == 'github':
        return f'repos/{doc["project"]}/issues/{doc["iid"]}/comments', payload
    if action['type'] == 'inline-comment':
        position = dict(doc['diffRefs'], position_type='text', old_path=action.get('oldPath', action['path']), new_path=action['path'])
        position['old_line' if action.get('side', 'new') == 'old' else 'new_line'] = action['line']
        payload['position'] = position
        return base + '/discussions', payload
    return base + '/notes', payload


def publish(api, doc, journal, dry=False):
    results = preflight(api, doc, journal)
    code = status_code(results)
    if code:
        return results, code
    if dry:
        return [dict(r, status='would-post') if r['status'] == 'missing' else r for r in results], 0
    if doc['kind'] == 'github':
        groups = [[a for a in doc['actions'] if a['type'] == 'inline-comment']]
        groups += [[a] for a in doc['actions'] if a['type'] == 'generic-comment']
    else:
        groups = [[a] for a in doc['actions']]
    created = set()
    for group in groups:
        if not group:
            continue
        results = preflight(api, doc, journal)
        code = status_code(results)
        if code:
            return results, code
        by_id = {row['id']: row for row in results}
        missing = [a for a in group if by_id[a['id']]['status'] == 'missing']
        if not missing:
            continue
        endpoint, payload = payload_for(doc, missing)
        journal.begin(missing, endpoint, payload)
        try:
            api.request(endpoint, 'POST', payload)
        except HostError:
            pass
        try:
            rows = comments(api, doc)
        except HostError:
            return [dict(row, status='readback-unavailable') if row['id'] in {a['id'] for a in missing} else row for row in results], 1
        for action in missing:
            result = reconcile(doc, action, rows, journal)
            if result['status'] == 'existing':
                journal.confirm(action, result)
                result['status'] = 'created'
                created.add(action['id'])
            elif result['status'] == 'unconfirmed':
                result['status'] = 'not-found-after-post'
            by_id[action['id']] = result
        results = [by_id[a['id']] for a in doc['actions']]
        code = status_code(results)
        if code:
            return results, code
        guard(api, doc)
    results = preflight(api, doc, journal)
    code = status_code(results)
    return [dict(row, status='created') if row['id'] in created and row['status'] == 'existing' else row for row in results], code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('actions')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--with-digest', action='store_true', help='Include the exact action-file digest with the reconciliation results.')
    parser.add_argument('--approved-sha256')
    parser.add_argument('--journal')
    args = parser.parse_args()
    path = Path(args.actions).resolve()
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if not args.dry_run and args.approved_sha256 != digest:
        raise PublicationError('supply digest of exact human-approved actions with --approved-sha256')
    document = json.loads(raw)
    index_path = Path(document['evidenceIndex'])
    if not index_path.is_absolute():
        index_path = path.parent / index_path
    index = json.loads(index_path.read_text())
    validate(document, index, (index_path.parent / 'diff.patch').read_text())
    journal = Journal(args.journal or str(path) + '.delivery.json', digest, document, not args.dry_run)
    try:
        result, code = publish(HostAPI(document['kind'], document['host']), document, journal, args.dry_run)
        if args.with_digest:
            result = {"actionsSha256": digest, "results": result}
        print(json.dumps(result, indent=2))
        return code
    finally:
        journal.close()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except HostError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(getattr(exc, 'code', 3))
