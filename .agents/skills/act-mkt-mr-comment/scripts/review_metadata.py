import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


JIRA_KEY = r"[A-Z][A-Z0-9_]*-[0-9]+"
SHA = re.compile(r"(?:[a-f0-9]{40}|[a-f0-9]{64})")


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("metadata input must be an object")
    return data


def scope_of(data):
    scope = data.get("scope", data)
    if not isinstance(scope, dict):
        raise ValueError("final scope required")
    for key in ("behavior", "proof"):
        value = scope.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"scope {key} required")
    acceptance = scope.get("acceptance")
    if not isinstance(acceptance, list) or not acceptance or any(not isinstance(item, str) or not item.strip() for item in acceptance):
        raise ValueError("current acceptance criteria required")
    for key in ("superseded", "evidenceLinks"):
        values = scope.get(key) or []
        if not isinstance(values, list) or any(not isinstance(item, str) for item in values):
            raise ValueError(f"scope {key} must be strings")
    return scope


def validate_title(title, jira_ticket):
    if jira_ticket is not None and (
        not isinstance(jira_ticket, str) or not re.fullmatch(JIRA_KEY, jira_ticket)
    ):
        raise ValueError("jiraTicket must be a Jira issue key")
    prefix = f"[{jira_ticket}] " if jira_ticket else ""
    subject = title.removeprefix("Draft: ")
    if not subject.startswith(prefix):
        raise ValueError("title must start with the Jira issue key in brackets")
    summary = subject[len(prefix):]
    if (
        not summary
        or summary != summary.strip()
        or summary.startswith("[")
        or len(summary.splitlines()) != 1
        or len(summary.split()) > 8
    ):
        raise ValueError("title needs a concise implementation summary of at most eight words")


def validate_description(description, jira_ticket, repository_template):
    if not isinstance(repository_template, bool):
        raise ValueError("repositoryTemplate must be a boolean")
    if repository_template:
        return
    headings = ["# Jira ticket"]
    if "# Experiment Id" in description.splitlines():
        headings.append("# Experiment Id")
    headings.extend(["# Problem(s) / Goal(s)", "# Benefit(s)", "# Change(s)", "# Acceptance criteria(s)"])
    actual = [line for line in description.splitlines() if line in headings]
    if actual != headings:
        raise ValueError("fallback description must include the required headings in order")
    if jira_ticket:
        jira_section = description.partition("# Jira ticket\n")[2].split("\n# ", 1)[0]
        if not re.search(rf"https?://[^\s)]+/{re.escape(jira_ticket)}\b", jira_section):
            raise ValueError("Jira ticket section needs the linked Jira issue URL")
    acceptance = description.partition("# Acceptance criteria(s)\n")[2]
    if "| Acceptance criteria | Proof |" not in acceptance.splitlines():
        raise ValueError("acceptance criteria section needs the acceptance criteria and proof table")


def reject_superseded(text, scope, where):
    folded = text.casefold()
    for phrase in scope.get("superseded") or []:
        if phrase.strip() and phrase.casefold() in folded:
            raise ValueError(f"superseded contract remains in the {where}")


def refresh(data):
    scope = scope_of(data)
    for field in ("title", "description"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"desired {field} required")
    title, description = data["title"], data["description"]
    validate_title(title, data.get("jiraTicket"))
    validate_description(description, data.get("jiraTicket"), data.get("repositoryTemplate"))
    if re.search(r"^(?:Update|Progress):", description, re.MULTILINE):
        raise ValueError("chronology leaked into description")
    if scope["behavior"] not in description or scope["proof"] not in description:
        raise ValueError("description must include the final behavior and current proof")
    for item in scope["acceptance"]:
        if item not in description:
            raise ValueError("description omits a current acceptance criterion")
    reject_superseded(title, scope, "title")
    reject_superseded(description, scope, "description")
    for snippet in data.get("preserved") or []:
        if not isinstance(snippet, str) or snippet not in description:
            raise ValueError("unrelated section missing")
    for link in scope.get("evidenceLinks") or []:
        if link.strip() and link not in description:
            raise ValueError("evidence link missing")
    return {"title": title, "description": description}


def assessed_revision(data):
    revision = data.get("revision")
    if not isinstance(revision, str) or not SHA.fullmatch(revision):
        raise ValueError("recorded revision must be a full SHA")
    assessment = data.get("assessment")
    if not isinstance(assessment, dict) or assessment.get("title") is not True or assessment.get("description") is not True:
        raise ValueError("title and description must both be assessed")
    return revision


def check(data, expected):
    if not isinstance(expected, str) or not SHA.fullmatch(expected):
        raise ValueError("expected revision must be a full SHA")
    if assessed_revision(data) != expected:
        raise ValueError("recorded source SHA is stale")
    refresh(data)
    readback = data.get("readback")
    if not isinstance(readback, dict):
        raise ValueError("readback required")
    if readback.get("revision") != expected:
        raise ValueError("readback source SHA is stale")
    if readback.get("title") != data["title"] or readback.get("description") != data["description"]:
        raise ValueError("desired field differs from host readback")
    return {"revision": expected, "title": data["title"], "idempotent": True}


def description_matches(desired, observed, *, proxy_footer=False):
    if observed == desired:
        return True
    return proxy_footer and observed == desired.rstrip() + "\n\n> ✅ _Done by CodeMaster_"


def compare(data, record, proxy_footer=False):
    revision = assessed_revision(data)
    desired = refresh(data)
    url = data.get("reviewUrl")
    if not isinstance(url, str) or not url:
        raise ValueError("metadata needs the canonical reviewUrl")
    parsed = urlsplit(url)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("expected an absolute canonical reviewUrl")
    path = parsed.path
    if re.search(r"/-/merge_requests/[1-9][0-9]*$", path):
        url_field, body_field, open_state = "web_url", "description", "opened"
        head = record.get("sha")
        diff_refs = record.get("diff_refs") or {}
        if not isinstance(diff_refs, dict) or diff_refs.get("head_sha", head) != head:
            raise ValueError("inconsistent GitLab readback source SHAs")
    elif re.search(r"/pull/[1-9][0-9]*$", path):
        if proxy_footer:
            raise ValueError("proxy footer applies only to GitLab")
        url_field, body_field, open_state = "html_url", "body", "open"
        source = record.get("head")
        if not isinstance(source, dict):
            raise ValueError("expected native GitHub head record")
        head = source.get("sha")
    else:
        raise ValueError("expected a canonical GitLab MR or GitHub PR URL")
    if record.get(url_field) != url:
        raise ValueError("readback belongs to another review")
    if record.get("state") != open_state or record.get("merged") is True:
        raise ValueError("review is no longer open")
    if head != revision:
        raise ValueError("readback source SHA is stale")
    if not isinstance(record.get("title"), str) or body_field not in record:
        raise ValueError("incomplete native title or body")
    body = record[body_field]
    if body is not None and not isinstance(body, str):
        raise ValueError("invalid native body")
    changes = []
    if desired["title"] != record["title"]:
        changes.append("title")
    if not description_matches(desired["description"], body, proxy_footer=proxy_footer):
        changes.append(body_field)
    return {"revision": revision, "different": changes}


def main():
    parser = argparse.ArgumentParser(description="Refresh and check MR title and description against the final implementation.")
    parser.add_argument("command", choices=["refresh", "check", "compare"])
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--expected-revision")
    parser.add_argument("--readback", type=Path, help="Native response from the GitLab MR or GitHub PR detail API.")
    parser.add_argument("--proxy-footer", action="store_true", help="Allow the GitLab proxy's standard appended attribution.")
    args = parser.parse_args()
    if args.command != "compare" and (args.readback or args.proxy_footer):
        parser.error("--readback and --proxy-footer require compare")
    data = load(args.input)
    if args.command == "compare":
        if not args.readback or args.expected_revision:
            parser.error("compare takes --readback and uses the input revision")
        result = compare(data, load(args.readback), args.proxy_footer)
        print(json.dumps(result))
        return 1 if result["different"] else 0
    if args.command == "refresh":
        print(json.dumps(refresh(data), indent=2))
        return
    if not args.expected_revision:
        parser.error("check requires --expected-revision")
    print(json.dumps(check(data, args.expected_revision), indent=2))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
