#!/usr/bin/env python3
"""Identify common feedback, draft-only and implementation request phrases."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


EXPLICIT_REQUESTS = (
    "please implement",
    "implement the improvement",
    "implement this improvement",
    "open a merge request",
    "opening a merge request",
    "create a merge request",
    "standing implementation run",
    "explicit implementation request",
    "explicitly requests implementation",
)
DRAFT_ONLY_REQUESTS = (
    "draft only",
    "draft-only",
    "only draft",
    "just draft",
)
NO_ISSUE_WRITE = (
    "do not post the issue",
    "do not file the issue",
    "do not publish the issue",
    "do not create an issue",
)
ISSUE_ONLY_OVERRIDES = (
    "do not implement",
    "don't implement",
    "do not change the skill",
    "without implementing",
)


def route_for(request: str) -> str:
    text = " ".join(request.lower().split())
    if any(phrase in text for phrase in DRAFT_ONLY_REQUESTS):
        return "draft-only"
    if not any(phrase in text for phrase in ISSUE_ONLY_OVERRIDES):
        if any(phrase in text for phrase in EXPLICIT_REQUESTS):
            return "implement"
    if any(phrase in text for phrase in NO_ISSUE_WRITE):
        return "draft-only"
    return "issue-only"


def effects_for(route: str) -> dict:
    if route == "implement":
        return {
            "route": route,
            "issue_write": False,
            "source_diff": "allowed",
            "mr": "allowed",
            "implementation_allowed": True,
        }
    if route not in {"draft-only", "issue-only"}:
        raise ValueError(f"unknown route: {route}")
    return {
        "route": route,
        "issue_write": route == "issue-only",
        "source_diff": False,
        "mr": False,
        "implementation_allowed": False,
    }


def decide(request: str) -> dict:
    return effects_for(route_for(request))


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_fixtures(fixtures: list) -> list[str]:
    failures: list[str] = []
    for fixture in fixtures:
        actual = decide(fixture["request"])
        expect = fixture["expect"]
        for key, expected in expect.items():
            if actual.get(key) != expected:
                failures.append(
                    f"{fixture.get('name', '?')}: {key} expected {expected!r}, "
                    f"got {actual.get(key)!r}"
                )
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    source = check.add_mutually_exclusive_group(required=True)
    source.add_argument("--request-file", type=Path)
    source.add_argument("--fixtures", type=Path)
    args = parser.parse_args(argv)

    if args.fixtures is not None:
        failures = check_fixtures(load_json(args.fixtures))
        if failures:
            for failure in failures:
                print(failure, file=sys.stderr)
            return 1
        print(json.dumps({"ok": True, "fixtures": str(args.fixtures)}))
        return 0

    decision = decide(args.request_file.read_text(encoding="utf-8"))
    print(json.dumps(decision))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
