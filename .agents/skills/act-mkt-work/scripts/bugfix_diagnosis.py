#!/usr/bin/env python3
"""Assess whether a bug-fix plan is tied to the failing behavior."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REQUIRED = (
    "symptom",
    "working_control",
    "failing_path",
    "candidate_cause",
    "discriminating_test",
    "discriminating_result",
    "proposed_boundary",
    "causal_link_demonstrated",
    "original_failure_rerun",
    "claim",
)
RESULTS = {"reproduced", "not_run", "contradicted"}
CLAIMS = {"confirmed_fix", "hypothesis"}


def assess(record: dict) -> dict:
    missing = [field for field in REQUIRED if field not in record or record[field] in ("", None)]
    if missing:
        return {"verdict": "incomplete", "missing": missing}
    if record["claim"] not in CLAIMS:
        return {"verdict": "incomplete", "missing": ["claim"]}
    if record["discriminating_result"] not in RESULTS:
        return {"verdict": "incomplete", "missing": ["discriminating_result"]}
    if record.get("user_invalidated_cause") and (
        record.get("continues_old_plan") or not record.get("revised_probe")
    ):
        return {
            "verdict": "stale_plan",
            "reason": "invalidated cause needs a revised probe before another repair",
        }
    if record["claim"] == "hypothesis":
        return {"verdict": "hypothesis"}
    confirmed = (
        record["causal_link_demonstrated"] is True
        and record["original_failure_rerun"] is True
        and record["discriminating_result"] == "reproduced"
        and record["proposed_boundary"] == record["failing_path"]
    )
    if confirmed:
        return {"verdict": "confirmed_fix"}
    return {
        "verdict": "unverified_hypothesis",
        "reason": "confirmed_fix requires a reproduced failing path, an original-failure rerun, a demonstrated causal link, and the same proposed boundary",
    }


def check_fixtures(fixtures: list) -> list[str]:
    failures: list[str] = []
    for fixture in fixtures:
        actual = assess(fixture["record"])
        if actual.get("verdict") != fixture["expect"]:
            failures.append(
                f"{fixture.get('name', '?')}: expected {fixture['expect']}, "
                f"got {actual.get('verdict')}"
            )
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    assess_cmd = sub.add_parser("assess")
    assess_cmd.add_argument("--record", type=Path, required=True)
    check = sub.add_parser("check")
    check.add_argument("--fixtures", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.command == "check":
        fixtures = json.loads(args.fixtures.read_text(encoding="utf-8"))
        failures = check_fixtures(fixtures)
        if failures:
            for failure in failures:
                print(failure, file=sys.stderr)
            return 1
        print(json.dumps({"ok": True, "fixtures": len(fixtures)}))
        return 0

    record = json.loads(args.record.read_text(encoding="utf-8"))
    result = assess(record)
    print(json.dumps(result))
    claim = record.get("claim")
    if result["verdict"] == "confirmed_fix":
        return 0
    if result["verdict"] == "hypothesis" and claim == "hypothesis":
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
