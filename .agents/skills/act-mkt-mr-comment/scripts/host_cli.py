import argparse
import json
import math
import os
import re
import subprocess
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit


class HostError(RuntimeError):
    pass


class HostAPI:
    def __init__(self, kind, host):
        if kind not in ('gitlab', 'github') or not re.fullmatch(r'[A-Za-z0-9.-]+(?::[0-9]+)?', host):
            raise HostError('invalid kind or logical host')
        self.kind, self.host = kind, host.lower()
        self.timeout = float(os.environ.get('ACT_MKT_HOST_TIMEOUT', '60'))
        if not math.isfinite(self.timeout) or self.timeout <= 0:
            raise HostError('timeout must be positive')
        mode = os.environ.get('ACT_MKT_GITLAB_TRANSPORT', 'auto')
        if mode not in ('auto', 'proxy', 'direct'):
            raise HostError('invalid GitLab transport')
        managed = any(k.startswith('CODEMASTER_') or k.startswith('CM_') for k in os.environ)
        self.proxy = kind == 'gitlab' and (mode == 'proxy' or (mode == 'auto' and managed))
        if self.proxy and self.host != os.environ.get('ACT_MKT_GITLAB_PROXY_HOST', 'gitlab.agodadev.io').lower():
            raise HostError('logical host does not match configured GitLab proxy host')

    def _run(self, endpoint, method='GET', payload=None, headers=()):
        if not endpoint or endpoint.startswith(('/', '-')) or '://' in endpoint or '\n' in endpoint:
            raise HostError('endpoint must be a relative API path')
        args = ['glab' if self.kind == 'gitlab' else 'gh', 'api']
        if not self.proxy:
            args += ['--hostname', self.host]
        args += ['--method', method, endpoint]
        for header in headers:
            args += ['--header', header]
        body = None
        if payload is not None:
            args += ['--header', 'Content-Type: application/json', '--input', '-']
            body = json.dumps(payload, ensure_ascii=False)
        try:
            result = subprocess.run(args, input=body, capture_output=True, text=True, timeout=self.timeout, check=False)
        except subprocess.TimeoutExpired as exc:
            raise HostError('host request timed out; reconcile writes before retrying') from exc
        except OSError as exc:
            raise HostError(str(exc)) from exc
        if result.returncode:
            raise HostError(f'host request failed ({result.returncode}): {result.stderr.strip()}')
        return result.stdout

    def request(self, endpoint, method='GET', payload=None, headers=()):
        raw = self._run(endpoint, method, payload, headers)
        try:
            return json.loads(raw) if raw.strip() else None
        except json.JSONDecodeError as exc:
            raise HostError('host returned non-JSON response') from exc

    def raw(self, endpoint, accept=None):
        return self._run(endpoint, headers=[f'Accept: {accept}'] if accept else [])

    def pages(self, endpoint, array_key=None):
        parsed = urlsplit(endpoint)
        params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        params['per_page'] = '100'
        rows, seen = [], set()
        for page in range(1, 10001):
            params['page'] = str(page)
            path = urlunsplit(('', '', parsed.path, urlencode(params), ''))
            result = self.request(path)
            values = result.get(array_key) if array_key and isinstance(result, dict) else result
            if not isinstance(values, list):
                raise HostError('paginated response has no expected array')
            if values:
                signature = json.dumps(values, sort_keys=True)
                if signature in seen:
                    raise HostError('pagination repeated a page')
                seen.add(signature)
            rows.extend(values)
            if len(values) < 100:
                return rows
        raise HostError('pagination exceeded 10000 pages')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('kind', choices=['gitlab', 'github'])
    parser.add_argument('host')
    parser.add_argument('endpoint')
    parser.add_argument('-X', '--method', default='GET')
    parser.add_argument('--paginate', action='store_true')
    parser.add_argument('--array-key')
    parser.add_argument('-H', '--header', action='append', default=[])
    parser.add_argument('--input')
    args = parser.parse_args()
    api = HostAPI(args.kind, args.host)
    payload = None
    if args.input:
        payload = json.load(sys.stdin) if args.input == '-' else json.loads(open(args.input).read())
    if args.paginate:
        if args.method != 'GET' or payload is not None:
            raise HostError('pagination is read-only')
        result = api.pages(args.endpoint, args.array_key)
    else:
        result = api.request(args.endpoint, args.method, payload, args.header)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except (HostError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
