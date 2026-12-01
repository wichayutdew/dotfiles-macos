import argparse
import ast
import hashlib
import json
import re
import sys
from pathlib import Path


def patch_path(value):
    value = value.split('\t', 1)[0]
    if value.startswith('"'):
        value = ast.literal_eval(value)
        try:
            value = value.encode('latin1').decode('utf8')
        except (UnicodeError, ValueError):
            pass
    if value == '/dev/null':
        return None
    if not value.startswith(('a/', 'b/')):
        raise ValueError('unsupported diff path')
    return value[2:]


def anchors(patch):
    result = {}
    old_path = new_path = None
    old_line = new_line = None
    old_left = new_left = 0
    def complete():
        if old_left or new_left:
            raise ValueError('truncated diff hunk')
    for line in patch.splitlines():
        if line.startswith('diff --git '):
            complete()
            old_path = new_path = None
            old_line = new_line = None
        elif line.startswith('--- ') and old_line is None:
            old_path = patch_path(line[4:])
        elif line.startswith('+++ ') and old_line is None:
            new_path = patch_path(line[4:])
        elif line.startswith('@@ '):
            complete()
            match = re.match(r'^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
            if not match or not (old_path or new_path):
                raise ValueError('malformed diff hunk')
            old_line, old_left, new_line, new_left = int(match[1]), int(match[2] or 1), int(match[3]), int(match[4] or 1)
            result.setdefault(new_path or old_path, dict(oldPath=old_path or new_path, new=set(), old=set()))
        elif old_line is not None and (old_left or new_left):
            row = result[new_path or old_path]
            if line.startswith('+'):
                row['new'].add(new_line)
                new_line += 1
                new_left -= 1
            elif line.startswith('-'):
                row['old'].add(old_line)
                old_line += 1
                old_left -= 1
            elif line.startswith(' '):
                old_line += 1
                new_line += 1
                old_left -= 1
                new_left -= 1
            elif line.startswith('\\'):
                continue
            else:
                raise ValueError('malformed diff content')
            if old_left < 0 or new_left < 0:
                raise ValueError('diff hunk length mismatch')
    complete()
    return result


def validate(document, index, patch):
    if document.get('kind') not in ('gitlab', 'github') or type(document.get('iid')) is not int or document['iid'] < 1:
        raise ValueError('invalid review kind or number')
    for key in ('kind', 'host', 'project', 'iid'):
        if document.get(key) != index.get(key):
            raise ValueError(f'action identity mismatch: {key}')
    if document.get('expectedHeadSha') != index.get('headSha') or not index.get('headSha'):
        raise ValueError('stale action head')
    if not index.get('baseBranchSha') or document.get('baseBranchSha') != index['baseBranchSha']:
        raise ValueError('stale action target revision')
    if document['kind'] == 'gitlab' and document.get('diffRefs') != index.get('diffRefs'):
        raise ValueError('stale action diff refs')
    if index.get('diffSha256') != hashlib.sha256(patch.encode()).hexdigest():
        raise ValueError('diff digest does not match evidence index')
    for field, expected in (('sourceProjectId', index['sourceProject']['id']), ('targetProjectId', index['targetProject']['id']), ('sourceBranch', index['sourceBranch']), ('targetBranch', index['targetBranch'])):
        if document.get(field) != expected:
            raise ValueError(f'action source/target mismatch: {field}')
    entries = document.get('actions')
    if not isinstance(entries, list):
        raise ValueError('actions must be an array')
    diff = anchors(patch)
    ids, markers = set(), set()
    for action in entries:
        for key in ('id', 'body', 'marker'):
            if not isinstance(action.get(key), str) or not action[key].strip():
                raise ValueError(f'missing action {key}')
        if action['id'] in ids or action['marker'] in markers:
            raise ValueError('duplicate action ID or marker')
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9:._/-]*', action['marker']):
            raise ValueError('invalid action marker')
        ids.add(action['id'])
        markers.add(action['marker'])
        if action.get('type') == 'generic-comment':
            if not isinstance(action.get('reason'), str) or not action['reason'].strip():
                raise ValueError('generic comment requires a reason')
        elif action.get('type') == 'inline-comment':
            line, side, path = action.get('line'), action.get('side', 'new'), action.get('path')
            if type(line) is not int or line < 1 or side not in ('old', 'new'):
                raise ValueError('invalid line or side')
            if path not in diff or line not in diff[path][side]:
                raise ValueError('anchor is not a changed line on the requested side')
            if action.get('oldPath', path) != diff[path]['oldPath']:
                raise ValueError('renamed action requires matching oldPath')
        else:
            raise ValueError('unsupported action type')
    return {'valid': True, 'actions': len(entries), 'headSha': index['headSha']}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('actions')
    parser.add_argument('--approved-sha256')
    args = parser.parse_args()
    path = Path(args.actions).resolve()
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if args.approved_sha256 and args.approved_sha256 != digest:
        raise ValueError('actions differ from the approved digest')
    doc = json.loads(raw)
    index_path = Path(doc['evidenceIndex'])
    if not index_path.is_absolute():
        index_path = path.parent / index_path
    index = json.loads(index_path.read_text())
    result = validate(doc, index, (index_path.parent / 'diff.patch').read_text())
    result['actionsSha256'] = digest
    print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
