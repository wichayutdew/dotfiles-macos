import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path


class SnapshotError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise SnapshotError(message)


def identity(value):
    require(isinstance(value, str) and bool(value.strip()), 'tracker IDs must be nonempty strings')
    return value


def identifiers(value):
    require(isinstance(value, list), 'expected an ID list')
    return [identity(item) for item in value]


def object_response(value, keys):
    require(isinstance(value, dict), 'adapter response must be an object')
    require(set(keys) <= value.keys(), f'adapter response missing {sorted(set(keys) - value.keys())}')


def reject_cycles(edges, label):
    graph = {}
    for source, target in edges:
        graph.setdefault(source, []).append(target)
    active, done = set(), set()

    def visit(node):
        require(node not in active, f'{label} cycle at {node}')
        if node in done:
            return
        active.add(node)
        for target in graph.get(node, []):
            visit(target)
        active.remove(node)
        done.add(node)

    for node in graph:
        visit(node)


class Snapshot:
    def __init__(self, argv, request, timeout=30, max_records=1000, max_pages=10000):
        require(isinstance(argv, list) and bool(argv) and all(isinstance(item, str) and item for item in argv), 'adapter file must contain a nonempty JSON argv array')
        object_response(request, ('schema_version', 'tracker', 'root_id', 'scope', 'original_input'))
        require(set(request) <= {'schema_version', 'tracker', 'root_id', 'scope', 'original_input', 'context_ids'}, 'unknown request fields')
        require(type(request['schema_version']) is int and request['schema_version'] == 1, 'request schema_version must be 1')
        identity(request['tracker'])
        identity(request['root_id'])
        require(request['scope'] in ('story', 'epic'), 'scope must be story or epic')
        require(isinstance(request['original_input'], str), 'original_input must be a string')
        identifiers(request.get('context_ids', []))
        self.argv, self.request, self.timeout = argv, request, timeout
        self.max_records, self.max_pages = max_records, max_pages
        self.responses, self.records, self.relations = [], {}, []
        self.scope_ids, self.parents, self.dependencies = [], [], []
        self.relation_ids, self.expanded, self.page_count = {}, set(), 0
        self.reasons = {}

    def call(self, operation, **values):
        request = {'protocol_version': 1, 'tracker': self.request['tracker'], 'operation': operation, **values}
        try:
            result = subprocess.run(self.argv, input=json.dumps(request), text=True, capture_output=True, timeout=self.timeout, check=False)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise SnapshotError(f'adapter {operation} failed: {type(error).__name__}') from error
        try:
            response = json.loads(result.stdout)
        except json.JSONDecodeError as error:
            raise SnapshotError(f'adapter {operation} returned invalid JSON (exit {result.returncode})') from error
        self.responses.append({'request': request, 'response': response})
        require(result.returncode == 0, f'adapter {operation} failed with exit {result.returncode}')
        require(isinstance(response, dict) and 'error' not in response, f'adapter {operation} reported an error')
        return response

    def record(self, item_id, reason):
        self.reasons.setdefault(item_id, [])
        if reason not in self.reasons[item_id]:
            self.reasons[item_id].append(reason)
        if item_id in self.records:
            return self.records[item_id]
        require(len(self.records) < self.max_records, 'maximum record count exceeded; snapshot incomplete')
        response = self.call('record', id=item_id)
        object_response(response, ('id', 'record_complete', 'raw', 'parents', 'requirements'))
        require(response['id'] == item_id, f'record identity mismatch for {item_id}')
        require(response['record_complete'] is True, f'incomplete raw record: {item_id}')
        require(isinstance(response['raw'], dict), f'raw record must be a complete object: {item_id}')
        identifiers(response['parents'])
        identifiers(response['requirements'])
        self.records[item_id] = response
        self.parents.extend((parent, item_id) for parent in response['parents'])
        reject_cycles(self.parents, 'hierarchy')
        return response

    def pages(self, operation, item_id):
        cursor, cursors = None, set()
        while True:
            require(self.page_count < self.max_pages, 'maximum page count exceeded; snapshot incomplete')
            self.page_count += 1
            response = self.call(operation, id=item_id, cursor=cursor, **({'include_completed': True} if operation == 'children' else {}))
            object_response(response, ('id', 'items', 'next_cursor', 'raw'))
            require(response['id'] == item_id, f'{operation} page identity mismatch for {item_id}')
            require(isinstance(response['items'], list), 'page items must be a list')
            if operation == 'children':
                require(response.get('all_statuses') is True, 'child page omitted completed statuses')
            yield response['items']
            cursor = response['next_cursor']
            if cursor is None:
                return
            identity(cursor)
            require(cursor not in cursors, f'repeated pagination cursor for {operation} {item_id}')
            cursors.add(cursor)

    def descendants(self, item_id, active=None):
        active = set() if active is None else active
        require(item_id not in active, f'hierarchy cycle at {item_id}')
        if item_id in self.scope_ids:
            return
        self.record(item_id, 'scope')
        self.scope_ids.append(item_id)
        active.add(item_id)
        for page in self.pages('children', item_id):
            for child in identifiers(page):
                self.parents.append((item_id, child))
                reject_cycles(self.parents, 'hierarchy')
                self.descendants(child, active)
        active.remove(item_id)

    def links(self, item_id):
        for page in self.pages('relations', item_id):
            for relation in page:
                object_response(relation, ('id', 'source', 'target', 'kind', 'native_type', 'raw'))
                for key in ('id', 'source', 'target', 'native_type'):
                    identity(relation[key])
                require(relation['kind'] in ('blocks', 'other'), 'relation kind must be blocks or other')
                require(item_id in (relation['source'], relation['target']), f'unrelated relation returned for {item_id}')
                old = self.relation_ids.get(relation['id'])
                require(old is None or old == relation, f'contradictory native relation {relation["id"]}')
                if old is None:
                    self.relation_ids[relation['id']] = relation
                    self.relations.append(relation)
                    if relation['kind'] == 'blocks':
                        self.dependencies.append((relation['source'], relation['target']))
                        reject_cycles(self.dependencies, 'dependency')
                if relation['kind'] == 'blocks' and relation['target'] == item_id:
                    yield relation['source']

    def run(self):
        description = self.call('describe')
        object_response(description, ('protocol_version', 'tracker', 'read_only', 'capabilities'))
        require(type(description['protocol_version']) is int and description['protocol_version'] == 1, 'unsupported adapter protocol')
        require(description['tracker'] == self.request['tracker'] and description['read_only'] is True, 'adapter tracker/read-only contract mismatch')
        capabilities = description['capabilities']
        object_response(capabilities, ('complete_records', 'relations', 'all_children', 'native_dependencies'))
        require(capabilities['complete_records'] is True and capabilities['relations'] is True, 'adapter cannot retrieve complete records/relations')
        require(type(capabilities['native_dependencies']) is bool, 'native_dependencies capability must be boolean')
        if self.request['scope'] == 'epic':
            require(capabilities['all_children'] is True, 'adapter cannot retrieve complete epic hierarchy')
            self.descendants(self.request['root_id'])
        else:
            self.record(self.request['root_id'], 'scope')
            self.scope_ids.append(self.request['root_id'])
        queue = [(item_id, 'scope', True) for item_id in self.scope_ids]
        queue.extend((item_id, 'requested_context', True) for item_id in self.request.get('context_ids', []))
        position = 0
        parent_expanded = set()
        while position < len(queue):
            item_id, reason, follow_links = queue[position]
            position += 1
            record = self.record(item_id, reason)
            if item_id not in parent_expanded:
                parent_expanded.add(item_id)
                queue.extend((parent, f'parent_of:{item_id}', False) for parent in record['parents'])
            if not follow_links or item_id in self.expanded:
                continue
            self.expanded.add(item_id)
            queue.extend((reference, f'requirement_of:{item_id}', True) for reference in record['requirements'])
            queue.extend((blocker, f'prerequisite_of:{item_id}', True) for blocker in self.links(item_id))
        return {'schema_version': 1, 'complete': True, 'request': self.request, 'scope_ids': self.scope_ids, 'records': [{'id': item_id, 'reasons': self.reasons[item_id], 'response': response} for item_id, response in self.records.items()], 'relations': self.relations, 'hierarchy': [{'parent': parent, 'child': child} for parent, child in dict.fromkeys(self.parents)], 'dependency_coverage': 'native' if capabilities['native_dependencies'] else 'textual_review_required', 'raw_responses': self.responses}


def atomic_write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, prefix=f'.{path.name}.', delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(value, stream, ensure_ascii=False, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def main():
    parser = argparse.ArgumentParser(description='Read-only complete tracker snapshot through an explicit JSON argv bridge.')
    parser.add_argument('--adapter', type=Path, required=True, help='JSON argv array for a verified read-only provider bridge')
    parser.add_argument('--request', type=Path, required=True, help='schema-v1 request preserving original input and story/epic scope')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--timeout', type=float, default=30)
    parser.add_argument('--max-records', type=int, default=1000)
    parser.add_argument('--max-pages', type=int, default=10000)
    arguments = parser.parse_args()
    snapshot = None
    try:
        require(math.isfinite(arguments.timeout) and arguments.timeout > 0 and arguments.max_records > 0 and arguments.max_pages > 0, 'limits must be positive')
        snapshot = Snapshot(json.loads(arguments.adapter.read_text()), json.loads(arguments.request.read_text()), arguments.timeout, arguments.max_records, arguments.max_pages)
        result = snapshot.run()
        atomic_write(arguments.output, result)
        print(json.dumps({'complete': True, 'output': str(arguments.output.resolve()), 'scope_ids': result['scope_ids'], 'record_count': len(result['records'])}))
    except (SnapshotError, OSError, ValueError, RecursionError) as error:
        print(json.dumps({'complete': False, 'error': str(error), 'raw_responses': snapshot.responses if snapshot else []}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
