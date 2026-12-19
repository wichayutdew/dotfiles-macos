#!/usr/bin/env python3
"""Preview and record skill improvement opportunities in GitLab/GitHub issues."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import quote


def required(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value.strip()


def repository(data):
    provider, repo = required(data, "provider"), required(data, "repo")
    if provider not in {"gitlab", "github"}:
        raise ValueError("provider must be gitlab or github")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+", repo):
        raise ValueError("repo must be a group/project path, not a URL")
    if any(p in {".", ".."} or p.startswith("-") for p in repo.split("/")):
        raise ValueError("invalid repository path")
    if provider == "github" and len(repo.split("/")) != 2:
        raise ValueError("GitHub repo must be owner/repo")
    return provider, repo


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def render(data):
    provider, repo = repository(data)
    fields = {k: required(data, k) for k in (
        "skill", "source", "problem_key", "title", "problem", "expected",
        "evidence", "kind", "improvement", "benefit",
    )}
    if len(fields["title"]) > 100 or "\n" in fields["title"]:
        raise ValueError("title must be a single line of at most 100 characters")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", fields["problem_key"]):
        raise ValueError("problem_key must be a stable lowercase kebab-case key")
    if fields["kind"] not in {"deterministic", "judgment", "mixed"}:
        raise ValueError("kind must be deterministic, judgment or mixed")
    acceptance = data.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance or any(
        not isinstance(v, str) or not v.strip() for v in acceptance
    ):
        raise ValueError("acceptance must contain nonempty pass/fail criteria")
    side_notes = data.get("side_notes", [])
    if not isinstance(side_notes, list):
        raise ValueError("side_notes must be an array")
    notes = []
    for note in side_notes:
        if not isinstance(note, dict):
            raise ValueError("each side note must be an object")
        notes.append("- **{repo}**: {problem}\n  Measure: {measure}\n  Verify: {verification}".format(
            **{k: required(note, k) for k in ("repo", "problem", "measure", "verification")}
        ))
    key = digest("\n".join((provider, repo.lower(), fields["skill"], fields["problem_key"])))
    body = (
        f"<!-- act-mkt-improvement:v1 {key} -->\n\n"
        f"## 1. Skill to improve\n{fields['skill']}\n\n"
        f"Source: {provider}:{repo} — {fields['source']}\n"
        f"Problem key: `{fields['problem_key']}`\n\n"
        f"## 2. Current behavior\n{fields['problem']}\n\n"
        f"Expected: {fields['expected']}\n\nEvidence: {fields['evidence']}\n\n"
        f"## 3. Proposed improvement\nType: {fields['kind']}\n\n{fields['improvement']}\n\n"
        "## 4. Goal and benefit\n"
        + "\n".join(f"- [ ] {item.strip()}" for item in acceptance)
        + f"\n\nBenefit: {fields['benefit']}\n\n## 5. Repository side notes\n"
        + ("\n".join(notes) if notes else "None identified.") + "\n"
    )
    if data.get("regression_of"):
        body += f"\nVerified regression of: {required(data, 'regression_of')}\n"
    body += f"\n<!-- act-mkt-evidence:v1 {digest(body)} -->\n"
    return fields["title"], body, key


class API:
    def __init__(self, data):
        self.provider, self.repo = repository(data)
        self.cli = "glab" if self.provider == "gitlab" else "gh"
        self.base = (f"projects/{quote(self.repo, safe='')}" if self.provider == "gitlab"
                     else f"repos/{self.repo}")

    def request(self, endpoint, method="GET", payload=None):
        args = [self.cli, "api", endpoint, "--method", method]
        if payload is not None:
            args += ["--header", "Content-Type: application/json", "--input", "-"]
        try:
            result = subprocess.run(args, input=json.dumps(payload) if payload is not None else None,
                                    text=True, capture_output=True, timeout=60, check=True)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(
                f"{self.cli} {method} failed for {endpoint}. Check authentication/access. "
                "For a write, inspect remote state before retrying."
            ) from exc
        return json.loads(result.stdout)

    def pages(self, endpoint):
        separator = "&" if "?" in endpoint else "?"
        page = 1
        while True:
            rows = self.request(f"{endpoint}{separator}per_page=100&page={page}")
            if not isinstance(rows, list):
                raise ValueError("expected a list response; retrieval incomplete")
            yield from rows
            if len(rows) < 100:
                break
            page += 1

    def issues(self, state):
        state = "opened" if state == "open" and self.provider == "gitlab" else state
        ordering = ("sort=asc&order_by=created_at" if self.provider == "gitlab"
                    else "sort=created&direction=asc")
        for row in self.pages(f"{self.base}/issues?state={state}&{ordering}"):
            if "pull_request" not in row:
                yield row

    def number(self, row):
        return row["iid" if self.provider == "gitlab" else "number"]

    def url(self, row):
        return row["web_url" if self.provider == "gitlab" else "html_url"]

    def body(self, row):
        return row.get("description" if self.provider == "gitlab" else "body") or ""

    def comments(self, row):
        suffix = "notes" if self.provider == "gitlab" else "comments"
        return list(self.pages(f"{self.base}/issues/{self.number(row)}/{suffix}"))

    def threads(self):
        for row in self.issues("all"):
            yield row, [self.body(row)] + [note.get("body") or "" for note in self.comments(row)]


def find_candidates(data, api, terms):
    _, rendered, key = render(data)
    marker = f"<!-- act-mkt-improvement:v1 {key} -->"
    evidence = rendered.splitlines()[-1]
    if any(not term.strip() for term in terms):
        raise ValueError("search terms must be nonempty")
    phrases = [term.strip().casefold() for term in terms] or [required(data, "skill").casefold()]
    for row, texts in api.threads():
        if any(marker in text for text in texts):
            match = "recorded-evidence" if any(evidence in text for text in texts) else "problem-marker"
        elif any(phrase in text.casefold() for text in [row["title"], *texts] for phrase in phrases):
            match = "text"
        else:
            continue
        yield {"issue": api.number(row), "state": row["state"], "title": row["title"],
               "url": api.url(row), "match": match}


def discover(data, api, terms, limit, save=None):
    if limit < 1:
        raise ValueError("--limit must be positive")
    if save is not None and save.exists():
        raise ValueError(f"snapshot already exists: {save}; choose a new path")
    matches = sorted(find_candidates(data, api, terms),
                     key=lambda row: (row["match"] == "text", row["issue"]))
    snapshot = {"provider": api.provider, "repo": api.repo, "matches": matches, "limit": limit}
    if save is not None:
        descriptor = os.open(save, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(snapshot, stream, ensure_ascii=False)
    return candidate_page(snapshot, 1)


def candidate_page(snapshot, page):
    matches, limit = snapshot["matches"], snapshot["limit"]
    if not isinstance(matches, list) or type(limit) is not int or limit < 1:
        raise ValueError("invalid candidate snapshot")
    if page < 1:
        raise ValueError("--page must be positive")
    start = (page - 1) * limit
    return {"matches": matches[start:start + limit], "total": len(matches),
            "nextPage": page + 1 if start + limit < len(matches) else None}


def record(data, api, selected=None):
    title, body, key = render(data)
    marker = f"<!-- act-mkt-improvement:v1 {key} -->"
    matches = []
    for row, texts in api.threads():
        if any(marker in text for text in texts) or api.number(row) == selected:
            matches.append((row, texts))
    if len(matches) > 1:
        raise ValueError("multiple matching issues; reconcile them before publishing")
    if selected is not None and (not matches or api.number(matches[0][0]) != selected):
        raise ValueError("selected issue not found, or problem key belongs to another issue")
    if matches:
        row, texts = matches[0]
        if row["state"] not in {"open", "opened"}:
            raise ValueError(f"matching issue is closed: {api.url(row)}; verify a regression first")
        evidence = body.splitlines()[-1]
        if any(evidence in text for text in texts):
            return {"action": "unchanged", "url": api.url(row)}
        suffix = "notes" if api.provider == "gitlab" else "comments"
        api.request(f"{api.base}/issues/{api.number(row)}/{suffix}", "POST", {"body": body})
        return {"action": "added-evidence", "url": api.url(row)}
    field = "description" if api.provider == "gitlab" else "body"
    row = api.request(f"{api.base}/issues", "POST", {"title": title, field: body})
    return {"action": "created", "url": api.url(row)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("find", help="list matching issues and comments, including closed issues")
    find.add_argument("--input", required=True)
    find.add_argument("--term", action="append", default=[], help="literal symptom phrase; repeat for alternatives (default: skill name)")
    find.add_argument("--save", type=Path, help="write ranked summaries to a new private file for offline paging")
    find.add_argument("--limit", type=int, default=20, help="maximum summaries per page")
    page = commands.add_parser("page", help="read a page from a saved discovery snapshot offline")
    page.add_argument("--snapshot", required=True, type=Path)
    page.add_argument("--page", required=True, type=int)
    publish = commands.add_parser("record", help="preview locally, or publish with --apply")
    publish.add_argument("--input", required=True)
    publish.add_argument("--apply", action="store_true")
    publish.add_argument("--issue", type=int, help="verified existing issue number for this lesson")
    args = parser.parse_args()
    try:
        if args.command == "page":
            snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
            print(json.dumps(candidate_page(snapshot, args.page), ensure_ascii=False))
            return
        data = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if args.command == "find":
            print(json.dumps(discover(data, API(data), args.term, args.limit, args.save), ensure_ascii=False))
        elif args.apply:
            if args.issue is not None and args.issue <= 0:
                raise ValueError("--issue must be positive")
            print(json.dumps(record(data, API(data), args.issue)))
        else:
            title, body, _ = render(data)
            print(f"Title: {title}\n\n{body}")
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
