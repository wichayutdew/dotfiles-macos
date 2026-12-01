import argparse
from contextlib import contextmanager
import copy
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def read_json(path):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('refusing a symlink state file')
    return json.loads(path.read_text())


def write_json(path, value):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('refusing a symlink state file')
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as handle:
            temporary = handle.name
            json.dump(value, handle, indent=2, allow_nan=False)
            handle.write('\n')
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


@contextmanager
def locked(path):
    path = Path(path)
    descriptor = os.open(str(path) + '.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, 'a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def absolute(value, field):
    if not isinstance(value, str) or not value or not Path(value).is_absolute():
        raise ValueError(f'{field} must be an absolute path')


def validate(value):
    if not isinstance(value, dict) or not isinstance(value.get('workspace'), dict):
        raise ValueError('context needs a workspace object')
    workspace = value['workspace']
    for field in ('root', 'launchDirectory'):
        absolute(workspace.get(field), 'workspace.' + field)
    if not isinstance(workspace.get('workId'), str) or not workspace['workId'].strip():
        raise ValueError('workspace.workId is required')
    if workspace.get('workIdSource') not in ('tracker', 'summary'):
        raise ValueError('workspace.workIdSource must be tracker or summary')
    repositories = value.get('repositories', [])
    if not isinstance(repositories, list):
        raise ValueError('repositories must be an array')
    names, paths = set(), set()
    for repo in repositories:
        if not isinstance(repo, dict) or not isinstance(repo.get('name'), str) or not repo['name']:
            raise ValueError('repository name required')
        absolute(repo.get('cwd'), 'repository.cwd')
        if repo['name'] in names or repo['cwd'] in paths:
            raise ValueError('duplicate repository name or cwd')
        if repo.get('role') not in ('primary', 'editable', 'reference'):
            raise ValueError('invalid repository role')
        if not isinstance(repo.get('origin'), str) or not repo['origin']:
            raise ValueError('repository origin required')
        names.add(repo['name'])
        paths.add(repo['cwd'])
    path_fields = {'taskContext', 'contextPath', 'localReportPath', 'planPath', 'cleanupLedger'}

    def inspect(node):
        if isinstance(node, dict):
            for key, item in node.items():
                if key in path_fields and item is not None:
                    absolute(item, key)
                inspect(item)
            approval = node.get('approval')
            if isinstance(approval, dict) and approval.get('status') == 'approved' and not approval.get('evidence'):
                raise ValueError('approved state requires recorded human authorization evidence')
            review = node.get('review') if node is value.get('investigation') else None
            if isinstance(review, dict) and review.get('decision') == 'accepted' and not review.get('acceptanceEvidence'):
                raise ValueError('accepted report requires acceptance evidence')
        elif isinstance(node, list):
            for item in node:
                inspect(item)

    inspect(value)
    digest(value)
    return value


def merge(current, patch):
    result = copy.deepcopy(current)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def update(path, patch, expected):
    if not isinstance(patch, dict):
        raise ValueError('patch must be an object')
    with locked(path):
        current = validate(read_json(path))
        if digest(current) != expected:
            raise ValueError('stale checkpoint digest; reread before updating')
        result = validate(merge(current, patch))
        if result['workspace'] != current['workspace']:
            raise ValueError('patch cannot rebind workspace identity')
        if digest(read_json(path)) != expected:
            raise ValueError('checkpoint changed during update')
        write_json(path, result)
        return result


def main():
    parser = argparse.ArgumentParser(description='Validate or atomically patch a task checkpoint; preserve unrelated fields.')
    parser.add_argument('command', choices=['validate', 'init', 'patch'])
    parser.add_argument('path', type=Path)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--expect', help='digest returned by validate; required for patch')
    args = parser.parse_args()
    if args.command == 'validate':
        result = validate(read_json(args.path))
    elif args.command == 'init':
        if not args.input:
            parser.error('init requires --input')
        with locked(args.path):
            if args.path.exists() or args.path.is_symlink():
                raise ValueError('checkpoint already exists; validate and patch it')
            result = validate(read_json(args.input))
            write_json(args.path, result)
    else:
        if not args.input or not args.expect:
            parser.error('patch requires --input and --expect')
        result = update(args.path, read_json(args.input), args.expect)
    print(json.dumps({'path': str(args.path.resolve()), 'digest': digest(result), 'context': result}, indent=2))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
