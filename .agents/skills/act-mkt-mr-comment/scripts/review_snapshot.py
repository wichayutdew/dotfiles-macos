import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit
from host_cli import HostAPI, HostError


def identity(url):
    parsed = urlsplit(url)
    if parsed.scheme not in ('https', 'http') or parsed.username or parsed.password:
        raise HostError('invalid review URL')
    match = re.fullmatch(r'/(.+)/-/merge_requests/([1-9][0-9]*)/?', parsed.path)
    kind = 'gitlab'
    if not match:
        match = re.fullmatch(r'/([^/]+/[^/]+)/pull/([1-9][0-9]*)/?', parsed.path)
        kind = 'github'
    if not match:
        raise HostError('unsupported review URL')
    return kind, parsed.netloc.lower(), match[1], int(match[2])


def project_identity(project, host, path=None):
    if urlsplit(project['web_url']).netloc.lower() != host:
        raise HostError('project URL does not match logical host')
    if path and project['path_with_namespace'] != path:
        raise HostError('project path mismatch')
    return {'id': project['id'], 'path': project['path_with_namespace'], 'url': project['web_url'],
            'cloneUrl': project['http_url_to_repo']}


def fetch(url, out, api=None):
    kind, host, project, number = identity(url)
    api = api or HostAPI(kind, host)
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for name in ('index.json', 'snapshot.json'):
        (out / name).unlink(missing_ok=True)
    def save(name, value):
        (out / name).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    comments = []
    if kind == 'gitlab':
        target = api.request('projects/' + quote(project, safe=''))
        target_id = project_identity(target, host, project)
        base = f'projects/{target["id"]}/merge_requests/{number}'
        review = api.request(base)
        if review['target_project_id'] != target['id'] or review['iid'] != number:
            raise HostError('review target identity mismatch')
        source = target if review['source_project_id'] == target['id'] else api.request(f'projects/{review["source_project_id"]}')
        source_id = project_identity(source, host)
        if source_id['id'] != review['source_project_id']:
            raise HostError('source repository identity mismatch')
        branch_path = f'projects/{target["id"]}/repository/branches/{quote(review["target_branch"], safe="")}'
        target_head = api.request(branch_path)['commit']['id']
        save('mr.json', review)
        diffs = api.pages(base + '/diffs')
        discussions = api.pages(base + '/discussions')
        checks = api.pages(base + '/pipelines')
        save('commits.json', api.pages(base + '/commits'))
        save('diffs.json', diffs)
        save('discussions.json', discussions)
        save('pipelines.json', checks)
        save('approvals.json', api.request(base + '/approvals'))
        patch = api.raw(base + '/raw_diffs')
        for discussion in discussions:
            for note in discussion['notes']:
                comments.append(dict(note, nativeKind='gitlab-discussion', discussionId=discussion['id'], individualNote=discussion.get('individual_note', False)))
        files = [dict(path=d['new_path'], oldPath=d['old_path'], new=d['new_file'], deleted=d['deleted_file'], renamed=d['renamed_file'], generated=d.get('generated_file', False)) for d in diffs]
        index = dict(state=review['state'], draft=review.get('draft', False), sourceBranch=review['source_branch'], targetBranch=review['target_branch'],
                     diffRefs=review['diff_refs'], headSha=review['diff_refs']['head_sha'], baseBranchSha=target_head, url=review['web_url'],
                     discussions={'total': len(discussions), 'unresolved': [d['id'] for d in discussions if any(n.get('resolvable') and not n.get('resolved') for n in d['notes'])]})
        revision = lambda r: (r['source_project_id'], r['target_project_id'], r['source_branch'], r['target_branch'], r['diff_refs'], r['state'])
        status = dict(checks=checks, mergeStatus=review.get('detailed_merge_status'), approvals=json.loads((out / 'approvals.json').read_text()))
    else:
        base = f'repos/{project}/pulls/{number}'
        review = api.request(base)
        if review['base']['repo']['full_name'].lower() != project.lower() or review['number'] != number:
            raise HostError('review target identity mismatch')
        if not review['head']['repo']:
            raise HostError('source repository is unavailable')
        def gh_project(p):
            if urlsplit(p['html_url']).netloc.lower() != host:
                raise HostError('repository URL does not match logical host')
            return dict(id=p['id'], path=p['full_name'], url=p['html_url'], cloneUrl=p['clone_url'])
        source_id, target_id = gh_project(review['head']['repo']), gh_project(review['base']['repo'])
        head = review['head']['sha']
        save('pr.json', review)
        review_comments = api.pages(base + '/comments')
        issue_comments = api.pages(f'repos/{project}/issues/{number}/comments')
        checks = api.pages(f'repos/{project}/commits/{head}/check-runs', 'check_runs')
        statuses = api.pages(f'repos/{project}/commits/{head}/statuses')
        reviews = api.pages(base + '/reviews')
        raw_files = api.pages(base + '/files')
        if len(raw_files) >= 3000:
            raise HostError('GitHub file API limit reached; retrieve complete diff locally')
        commits = api.pages(base + '/commits')
        if 'commits' in review and len(commits) != review['commits']:
            raise HostError('incomplete GitHub commits; retrieve remaining history locally')
        if 'changed_files' in review and len(raw_files) != review['changed_files']:
            raise HostError('incomplete GitHub files; retrieve complete diff locally')
        for name, value in [('review_comments', review_comments), ('issue_comments', issue_comments), ('reviews', reviews), ('checks', checks), ('statuses', statuses), ('commits', commits), ('files', raw_files)]:
            save(name + '.json', value)
        patch = api.raw(base, 'application/vnd.github.diff')
        comments = [dict(c, nativeKind='github-review') for c in review_comments] + [dict(c, nativeKind='github-issue') for c in issue_comments]
        files = [dict(path=f['filename'], oldPath=f.get('previous_filename', f['filename']), new=f['status'] == 'added', deleted=f['status'] == 'removed', renamed=f['status'] == 'renamed', generated=False) for f in raw_files]
        index = dict(state=review['state'], draft=review['draft'], sourceBranch=review['head']['ref'], targetBranch=review['base']['ref'],
                     headSha=head, baseBranchSha=review['base']['sha'], url=review['html_url'], reviewComments=len(review_comments))
        revision = lambda r: (r['head']['repo']['id'] if r['head']['repo'] else None, r['base']['repo']['id'], r['head']['ref'], r['base']['ref'], r['head']['sha'], r['base']['sha'], r['state'], r['merged'])
        status = dict(checks=checks, statuses=statuses, reviews=reviews, mergeable=review.get('mergeable'), mergeState=review.get('mergeable_state'))
    for f in files:
        f['generated'] = f['generated'] or bool(re.search(r'(^|/)(generated|vendor|dist)/|(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|go\.sum|.*\.snap|.*\.min\.js)$', f['path']))
    if revision(review) != revision(api.request(base)):
        raise HostError('review changed during fetch; refresh the snapshot')
    if kind == 'gitlab' and api.request(branch_path)['commit']['id'] != target_head:
        raise HostError('target branch changed during fetch; refresh the snapshot')
    (out / 'diff.patch').write_text(patch)
    index.update(kind=kind, host=host, project=project, iid=number, sourceProject=source_id, targetProject=target_id,
                 cloneUrl=target_id['cloneUrl'], sourceCloneUrl=source_id['cloneUrl'], files=files,
                 diffSha256=hashlib.sha256(patch.encode()).hexdigest(), evidenceDir=str(out))
    snapshot = dict(identity={k: index[k] for k in ('kind', 'host', 'project', 'iid')},
                    revision={k: index.get(k) for k in ('headSha', 'diffRefs', 'baseBranchSha', 'sourceProject', 'targetProject', 'sourceBranch', 'targetBranch', 'state')},
                    comments=comments, status=status)
    save('snapshot.json', snapshot)
    save('index.json', index)
    return index


def delta(before, after):
    if before['identity'] != after['identity']:
        raise HostError('cannot compare different reviews')
    def keyed(snapshot):
        rows = {(c['nativeKind'], str(c['id'])): c for c in snapshot['comments']}
        if len(rows) != len(snapshot['comments']):
            raise HostError('duplicate native comment identity')
        return rows
    old, new = keyed(before), keyed(after)
    return dict(identity=after['identity'], revisionChanged=before['revision'] != after['revision'],
                statusChanged=before['status'] != after['status'], added=[new[k] for k in new if k not in old],
                changed=[new[k] for k in new if k in old and new[k] != old[k]], removed=[old[k] for k in old if k not in new])


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='command', required=True)
    sub = commands.add_parser('fetch')
    sub.add_argument('url')
    sub.add_argument('out')
    sub = commands.add_parser('delta')
    sub.add_argument('before')
    sub.add_argument('after')
    args = parser.parse_args()
    result = fetch(args.url, args.out) if args.command == 'fetch' else delta(json.loads(Path(args.before).read_text()), json.loads(Path(args.after).read_text()))
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except (HostError, ValueError, KeyError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
