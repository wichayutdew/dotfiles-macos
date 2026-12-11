import argparse
import json
from pathlib import Path

SKIP = {".git", "node_modules", ".gradle", "build", "target", "dist"}
LAYERS = {"external-api": "integration", "mocked-e2e": "functional"}


def discover(root):
    root = Path(root)
    agents, skills = [], []
    for path in root.rglob("*"):
        if not path.is_file() or any(part in SKIP for part in path.parts):
            continue
        relative = path.relative_to(root).as_posix()
        if path.name == "AGENTS.md":
            agents.append(relative)
        elif path.name == "SKILL.md":
            skills.append(relative)
    return {"agents": sorted(agents), "skills": sorted(skills)}


def evaluate(record):
    errors = []
    discovery = record.get("discovery") or {}
    applicable = discovery.get("applicable") or []
    read = discovery.get("readBeforeEdits") or []
    plan = record.get("plan") or {}
    pre_mr = record.get("preMr") or {}
    if applicable:
        if discovery.get("noneApply"):
            errors.append("applicable repository skills were found; do not record that none apply")
        unread = [item for item in applicable if item not in read]
        if unread:
            errors.append("read applicable repository skills before edits: " + ", ".join(unread))
        missing = [item for item in applicable if item not in (plan.get("recordedPaths") or [])]
        if missing:
            errors.append("record applicable skill paths in the plan: " + ", ".join(missing))
        if not plan.get("requirementsPresent") or not pre_mr.get("requirementsPresent"):
            errors.append("carry repository skill requirements into the plan and the pre-MR check")
        if not pre_mr.get("siblingPattern"):
            errors.append("name the sibling implementation or test pattern reused")
        if not pre_mr.get("checks"):
            errors.append("record the relevant check command and result")
    elif not discovery.get("noneApply") or plan.get("finding") != "none apply":
        errors.append("record that no applicable repository skill was found")
    coverage = record.get("coverage")
    if coverage:
        interaction = coverage.get("interaction")
        expected = LAYERS.get(interaction)
        sufficient = bool(coverage.get("existingCoverageSufficient"))
        if expected and not sufficient and coverage.get("selectedLayer") != expected:
            errors.append(f"{interaction} changes use {expected} coverage in the existing module")
        if sufficient and coverage.get("addedScenarios"):
            errors.append("existing sufficient coverage is recorded instead of duplicated")
        if expected and not sufficient:
            if not coverage.get("addedScenarios"):
                errors.append("add the missing scenarios in the existing module")
            if not coverage.get("commands"):
                errors.append("record the affected module command and result")
        if coverage.get("genericRunnerHardcoded"):
            errors.append("reject hard-coded scenario assertions in a generic runner")
        if coverage.get("parallelHarness"):
            errors.append("reject a parallel feature-specific harness")
        if coverage.get("addedScenarios") and not (coverage.get("usesSharedFixtures") and coverage.get("usesSharedRunner")):
            errors.append("reuse existing JSON fixtures and shared runners")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Discover repository skills and check coverage decisions.")
    sub = parser.add_subparsers(dest="command", required=True)
    found = sub.add_parser("discover")
    found.add_argument("--root", required=True)
    check = sub.add_parser("check")
    check.add_argument("--record", required=True)
    args = parser.parse_args()
    if args.command == "discover":
        print(json.dumps(discover(args.root), indent=2))
        return 0
    errors = evaluate(json.loads(Path(args.record).read_text()))
    print(json.dumps({"errors": errors}, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
