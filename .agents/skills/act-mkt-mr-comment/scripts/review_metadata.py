import argparse
import json
from pathlib import Path
import re
import sys


MARKER_START = "<!-- ai-only-start -->"
MARKER_END = "<!-- ai-only-end -->"
OWNED_HEADINGS = ("## Behavior", "## Acceptance", "## Validation")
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
    for key in ("capability", "behavior", "proof"):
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


def title_for(capability):
    text = capability.strip()
    if text.casefold().startswith("add "):
        text = text[4:].strip()
    if not text:
        raise ValueError("final capability required")
    return "feat: add " + text


def canonical_summary(scope):
    behavior = scope["behavior"].strip()
    lines = ["## Behavior", behavior, "", "## Acceptance"]
    for item in scope["acceptance"]:
        lines.append("- " + item.strip())
    lines.extend(["", "## Validation", f"- current: passed — {behavior} {scope['proof'].strip()}"])
    text = "\n".join(lines).strip() + "\n"
    reject_superseded(text, scope, "final summary")
    if text.startswith("Update:") or text.startswith("Progress:") or "\nUpdate:" in text or "\nProgress:" in text:
        raise ValueError("chronology leaked into summary")
    return text


def reject_superseded(text, scope, where):
    folded = text.casefold()
    for phrase in scope.get("superseded") or []:
        if phrase.strip() and phrase.casefold() in folded:
            raise ValueError(f"superseded contract remains in the {where}")


def segments(text):
    if text.count(MARKER_START) != text.count(MARKER_END):
        raise ValueError("malformed metadata markers")
    parts = []
    rest = text
    while rest:
        start = rest.find(MARKER_START)
        if start == -1:
            parts.append(("text", rest))
            break
        if start:
            parts.append(("text", rest[:start]))
        end = rest.find(MARKER_END, start + len(MARKER_START))
        if end == -1:
            raise ValueError("malformed metadata markers")
        parts.append(("owned", rest[start + len(MARKER_START):end]))
        rest = rest[end + len(MARKER_END):]
        if rest.startswith("\n"):
            rest = rest[1:]
    return parts


def owned_paragraph(paragraph, scope):
    stripped = paragraph.strip()
    if not stripped:
        return False
    if stripped.startswith(OWNED_HEADINGS) or stripped.startswith(("Update:", "Progress:")):
        return True
    folded = stripped.casefold()
    return any(phrase.strip() and phrase.casefold() in folded for phrase in scope.get("superseded") or [])


def refresh(data):
    scope = scope_of(data)
    prior = data.get("priorDescription", "")
    if not isinstance(prior, str):
        raise ValueError("priorDescription must be a string")
    summary = canonical_summary(scope).strip()
    pieces = []
    inserted = False

    def insert():
        nonlocal inserted
        if not inserted:
            pieces.append(summary)
            inserted = True

    for kind, chunk in segments(prior):
        if kind == "owned":
            insert()
            continue
        for paragraph in chunk.split("\n\n"):
            if not paragraph.strip():
                continue
            if owned_paragraph(paragraph, scope):
                insert()
            else:
                pieces.append(paragraph.strip())
    if not inserted:
        pieces.append(summary)
    description = "\n\n".join(pieces).strip() + "\n"
    missing = [link.strip() for link in scope.get("evidenceLinks") or [] if link.strip() and link not in description]
    if missing:
        description = description.rstrip() + "\n\n## Evidence\n" + "\n".join(missing) + "\n"
    title = title_for(scope["capability"])
    reject_superseded(title, scope, "title")
    reject_superseded(description, scope, "description")
    return {"title": title, "description": description}


def check(data, expected):
    if not isinstance(expected, str) or not SHA.fullmatch(expected):
        raise ValueError("expected revision must be a full SHA")
    if data.get("revision") != expected:
        raise ValueError("recorded source SHA is stale")
    assessment = data.get("assessment")
    if not isinstance(assessment, dict) or assessment.get("title") is not True or assessment.get("description") is not True:
        raise ValueError("title and description must both be assessed")
    for field in ("title", "description"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"desired {field} required")
    readback = data.get("readback")
    if not isinstance(readback, dict):
        raise ValueError("readback required")
    if readback.get("revision") != expected:
        raise ValueError("readback source SHA is stale")
    if readback.get("title") != data["title"] or readback.get("description") != data["description"]:
        raise ValueError("desired field differs from host readback")
    scope = scope_of(data)
    if scope["capability"].casefold() not in data["title"].casefold():
        raise ValueError("title does not name the final capability")
    if scope["behavior"] not in data["description"] or scope["proof"] not in data["description"]:
        raise ValueError("description does not explain the final behavior and current proof")
    for item in scope["acceptance"]:
        if item not in data["description"]:
            raise ValueError("description omits a current acceptance criterion")
    reject_superseded(data["title"], scope, "title")
    reject_superseded(data["description"], scope, "description")
    for snippet in data.get("preserved") or []:
        if not isinstance(snippet, str) or snippet not in data["description"]:
            raise ValueError("unrelated section missing")
    for link in scope.get("evidenceLinks") or []:
        if link.strip() and link not in data["description"]:
            raise ValueError("evidence link missing")
    return {"revision": expected, "title": data["title"], "idempotent": True}


def main():
    parser = argparse.ArgumentParser(description="Refresh and check MR title and description against the final implementation.")
    parser.add_argument("command", choices=["refresh", "check"])
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--expected-revision")
    args = parser.parse_args()
    data = load(args.input)
    if args.command == "refresh":
        print(json.dumps(refresh(data), indent=2))
        return
    if not args.expected_revision:
        parser.error("check requires --expected-revision")
    print(json.dumps(check(data, args.expected_revision), indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(3)
