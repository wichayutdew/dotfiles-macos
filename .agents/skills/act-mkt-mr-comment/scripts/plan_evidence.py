import argparse
import hashlib
import json
from pathlib import Path


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def write_patch(destination, text):
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return {"path": str(path), "digest": digest(text), "proposed": True, "applied": False}


def patch_problems(text):
    problems = []
    if not text.strip():
        problems.append("patch is empty")
        return problems
    if "@@" not in text:
        problems.append("patch is missing a @@ range")
    if not any(line.startswith("+") or line.startswith("-") for line in text.splitlines() if not line.startswith(("+++", "---"))):
        problems.append("patch is missing a +/- change")
    return problems


def check(record, root):
    errors = []
    notes = list(record.get("incompleteSections") or [])
    if record.get("codeChanging") is False:
        if record.get("exemption") != "no-code":
            errors.append("a reply-only plan needs an explicit no-code exemption")
        if record.get("claimsValidatedImplementation"):
            errors.append("creating or linking a patch does not validate the implementation")
        return {"errors": errors, "incompleteSections": notes}
    patch_ref = record.get("patch")
    if not patch_ref:
        errors.append("code-changing plan is missing a patch link")
        return {"errors": errors, "incompleteSections": notes}
    path = Path(patch_ref)
    if not path.is_absolute():
        path = Path(root) / path
    if not path.is_file():
        errors.append("patch link is missing or broken")
        return {"errors": errors, "incompleteSections": notes}
    text = path.read_text()
    errors.extend(patch_problems(text))
    if record.get("digest") != digest(text):
        errors.append("patch digest is stale; refresh the plan reference")
    if record.get("sourceRevision") != record.get("boundRevision"):
        errors.append("patch source revision does not match the bound revision")
    if record.get("claimsValidatedImplementation"):
        errors.append("creating or linking a patch does not validate the implementation")
    return {"errors": errors, "incompleteSections": notes}


def chat_review(message, show_diff=False):
    errors = []
    lowered = message.lower()
    for token in ("architecture", "behavior", "tradeoff", "verification", "decision"):
        if token not in lowered and not (token == "tradeoff" and "alternative" in lowered):
            errors.append(f"lead with {token}")
    if ".artifacts" not in message and "patch" not in lowered:
        errors.append("link the saved patch")
    shows_diff = "@@" in message or "\n+" in message or "\n-" in message
    if show_diff and not shows_diff:
        errors.append("show the +/- diff when the reviewer asks for line changes")
    if not show_diff and shows_diff:
        errors.append("keep the raw diff in the linked evidence unless it was requested")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Check saved proposed-diff evidence for an MR comment plan.")
    parser.add_argument("command", choices=("check",))
    parser.add_argument("--plan", required=True)
    args = parser.parse_args()
    plan_path = Path(args.plan)
    result = check(json.loads(plan_path.read_text()), plan_path.parent)
    print(json.dumps(result, indent=2))
    return 2 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
