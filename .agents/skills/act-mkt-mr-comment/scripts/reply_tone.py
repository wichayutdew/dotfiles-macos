import argparse
import re
import sys
from pathlib import Path


FILLER = ("just wanted to", "as an ai", "hope this helps", "i think maybe", "kindly do the needful")
BARE_IMPERATIVE = re.compile(
    r"^(enforce|apply|remove|add|fix|use|keep|update|change|make|do|check|delete|drop)\b",
    re.I,
)
EVIDENCE = ("test", "check", "sha", "observed", "result", "pipeline", "output", "covers", "now")
OPTIONAL = ("could we", "could you", "consider", "one option is")


def sentences(text):
    stripped = text.strip()
    if not stripped:
        return []
    parts = []
    for match in re.finditer(r"[^.!?]+[.!?]?", stripped):
        part = match.group(0).strip()
        if part:
            parts.append(part)
    return parts


def check_reply(text, intent):
    errors = []
    body = (text or "").strip()
    if not body:
        return ["reply is empty"]
    if intent not in {"required-request", "optional-suggestion", "completed-fix"}:
        return ["unknown reply intent"]
    lowered = body.lower()
    if len(sentences(body)) > 2:
        errors.append("reply needs one or two sentences")
    if any(phrase in lowered for phrase in FILLER):
        errors.append("reply contains filler")
    if "verified" in lowered and not any(word in lowered for word in EVIDENCE):
        errors.append("verification claim needs evidence")
    bare = bool(BARE_IMPERATIVE.match(body))
    if intent == "required-request":
        if "please" not in lowered:
            errors.append("required request needs courteous please")
        if bare:
            errors.append("bare imperative")
        if lowered.startswith("could we") or lowered.startswith("could you"):
            errors.append("required request reads as optional")
    elif intent == "optional-suggestion":
        if not any(phrase in lowered for phrase in OPTIONAL):
            errors.append("optional suggestion needs optional wording")
        if "please" in lowered or re.search(r"\bmust\b", lowered):
            errors.append("optional suggestion reads as required")
        if bare:
            errors.append("bare imperative")
    else:
        if "please" in lowered or bare:
            errors.append("completed fix reports the action instead of requesting it")
        if not any(word in lowered for word in EVIDENCE):
            errors.append("completed fix needs the action and evidence")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Check a drafted MR reply for concise courteous wording.")
    parser.add_argument("--intent", required=True, choices=("required-request", "optional-suggestion", "completed-fix"))
    parser.add_argument("--text", required=True, type=Path)
    args = parser.parse_args()
    errors = check_reply(args.text.read_text(encoding="utf-8"), args.intent)
    for error in errors:
        print(error)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
