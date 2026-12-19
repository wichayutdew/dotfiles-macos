#!/usr/bin/env python3
"""Check that a shared-change inventory covers every discovered caller."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


ASSERTIONS = {"verified", "no_fixture", "intentionally_excluded", "gap"}


def mentioned_missing(narrative: str, endpoints: list[str]) -> list[str]:
    remaining = narrative
    missing: list[str] = []
    for name in sorted(endpoints, key=len, reverse=True):
        pattern = re.compile(re.escape(name))
        if pattern.search(remaining):
            remaining = pattern.sub(" ", remaining, count=1)
        else:
            missing.append(name)
    return missing


def check_inventory(record: dict) -> list[str]:
    discovered = record.get("discovered_endpoints")
    rows = record.get("rows")
    if not isinstance(discovered, list) or not discovered:
        return ["discovered_endpoints must list every traced caller"]
    if not isinstance(rows, list):
        return ["rows must be a list"]
    findings: list[str] = []
    names = [row.get("endpoint") for row in rows if isinstance(row, dict)]
    if len(names) != len(rows):
        findings.append("every row needs an endpoint")
    if len(names) != len(set(names)):
        findings.append("duplicate endpoint rows")
    missing = sorted(set(discovered) - set(names))
    extra = sorted(set(names) - set(discovered))
    if missing:
        findings.append("missing rows for " + ", ".join(missing))
    if extra:
        findings.append("rows are not discovered callers: " + ", ".join(str(item) for item in extra))
    active: list[str] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        assertion = row.get("assertion")
        endpoint = str(row.get("endpoint"))
        if assertion not in ASSERTIONS:
            findings.append(f"{endpoint}: assertion must be verified, no_fixture, intentionally_excluded, or gap")
            continue
        if assertion != "intentionally_excluded":
            active.append(endpoint)
        if assertion == "verified" and not row.get("fixture"):
            findings.append(f"{endpoint}: verified coverage needs fixture evidence")
        if assertion == "no_fixture":
            if row.get("fixture"):
                findings.append(f"{endpoint}: no_fixture cannot claim fixture evidence")
            if row.get("reachable") is not True:
                findings.append(f"{endpoint}: no_fixture must still record that the endpoint is reachable")
        input_source = row.get("input_source") or row.get("pricing_source")
        if not input_source or not row.get("expected_call"):
            findings.append(f"{endpoint}: input source and expected call condition are required")
    narrative = record.get("narrative") or ""
    if len(discovered) > 1:
        omitted = mentioned_missing(narrative, active)
        if omitted:
            findings.append(
                "narrative or diagram omits reachable callers: " + ", ".join(omitted)
            )
    return findings


def check_scope(record: dict) -> dict:
    groups = record.get("fixture_groups")
    if not isinstance(groups, list):
        return {"ok": False, "reason": "fixture_groups required"}
    exceptions = [
        group["name"]
        for group in groups
        if isinstance(group, dict) and not group.get("has_fixture") and not group.get("skipped")
    ]
    if record.get("requirement") != "all_fixture_bearing":
        return {"ok": True, "flagged": False, "no_fixture_exceptions": exceptions}
    proposal = record.get("proposal") if isinstance(record.get("proposal"), dict) else {}
    if proposal.get("mode") == "selected_cases":
        return {
            "ok": False,
            "flagged": True,
            "rule": "generic fixture-presence",
            "no_fixture_exceptions": exceptions,
            "reason": "a selected-case assertion does not cover every non-skipped fixture-bearing case",
        }
    if proposal.get("mode") != "fixture_presence":
        return {"ok": False, "flagged": True, "rule": "generic fixture-presence", "no_fixture_exceptions": exceptions}
    return {
        "ok": True,
        "flagged": False,
        "rule": "generic fixture-presence",
        "no_fixture_exceptions": exceptions,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["check", "check-scope"])
    parser.add_argument("--record", type=Path, required=True)
    args = parser.parse_args(argv)
    record = json.loads(args.record.read_text(encoding="utf-8"))
    if args.command == "check":
        findings = check_inventory(record)
        print(json.dumps({"ok": not findings, "findings": findings}))
        return 1 if findings else 0
    result = check_scope(record)
    print(json.dumps(result))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
