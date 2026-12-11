#!/usr/bin/env python3
"""Block a push until required local checks match the candidate tree."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


REQUIRED_FIELDS = ("command", "cwd", "head", "diff_fingerprint", "target_revision", "completed_at")


def tree_fingerprint(repo: Path) -> dict:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    diff = subprocess.check_output(["git", "diff", "HEAD"], cwd=repo)
    cached = subprocess.check_output(["git", "diff", "--cached"], cwd=repo)
    status = subprocess.check_output(["git", "status", "--porcelain", "-uall"], cwd=repo, text=True)
    digest = hashlib.sha256()
    digest.update(diff)
    digest.update(b"\0")
    digest.update(cached)
    digest.update(b"\0")
    for line in status.splitlines():
        if not line.startswith("?? "):
            continue
        path = repo / line[3:]
        if path.is_file():
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return {"head": head, "diff_fingerprint": digest.hexdigest()}


def assess(evidence: dict, candidate: dict) -> dict:
    required = candidate.get("required_commands")
    if not isinstance(required, list) or not required:
        return {"allow_push": False, "blocks": ["required_commands is empty"]}
    rows = evidence.get("commands")
    if not isinstance(rows, list):
        return {"allow_push": False, "blocks": ["commands must be a list"]}
    by_command: dict[str, dict] = {}
    for row in rows:
        if isinstance(row, dict) and row.get("command"):
            by_command[str(row["command"])] = row
    blocks: list[str] = []
    for command in required:
        row = by_command.get(command)
        if row is None:
            blocks.append(f"{command}: missing")
            continue
        if row.get("state") == "pending" or row.get("exit_code") is None:
            blocks.append(f"{command}: pending")
            continue
        if row.get("state") != "passed" or row.get("exit_code") != 0:
            blocks.append(f"{command}: failed")
            continue
        missing = [field for field in REQUIRED_FIELDS if not row.get(field)]
        if missing:
            blocks.append(f"{command}: incomplete record")
            continue
        stale = (
            row.get("head") != candidate.get("head")
            or row.get("diff_fingerprint") != candidate.get("diff_fingerprint")
            or row.get("target_revision") != candidate.get("target_revision")
        )
        if stale:
            blocks.append(f"{command}: stale")
            continue
        if candidate.get("requires_target_merge") and row.get("merged_tree") is not True:
            blocks.append(f"{command}: missing target-merged tree")
    return {"allow_push": not blocks, "blocks": blocks}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    check.add_argument("--evidence", type=Path, required=True)
    check.add_argument("--candidate", type=Path, required=True)
    fingerprint = sub.add_parser("fingerprint")
    fingerprint.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "fingerprint":
        print(json.dumps(tree_fingerprint(args.repo)))
        return 0
    result = assess(
        json.loads(args.evidence.read_text(encoding="utf-8")),
        json.loads(args.candidate.read_text(encoding="utf-8")),
    )
    print(json.dumps(result))
    return 0 if result["allow_push"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
