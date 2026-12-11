#!/usr/bin/env python3
"""Pre-push checks for failed, pending, stale, and passing trees."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
CHECKER = SCRIPTS / "pre_push_evidence.py"

sys.path.insert(0, str(SCRIPTS))
import pre_push_evidence as gate


CANDIDATE = {
    "head": "abc123",
    "diff_fingerprint": "fp-final",
    "target_revision": "develop@def456",
    "required_commands": [":server:test", ":server:gqlCompatibilityTest"],
    "requires_target_merge": True,
}


def command(name: str, **overrides) -> dict:
    row = {
        "command": name,
        "cwd": "/repo",
        "exit_code": 0,
        "state": "passed",
        "head": CANDIDATE["head"],
        "diff_fingerprint": CANDIDATE["diff_fingerprint"],
        "target_revision": CANDIDATE["target_revision"],
        "completed_at": "2026-12-04T08:00:00Z",
        "merged_tree": True,
    }
    row.update(overrides)
    return row


class PrePushEvidenceTest(unittest.TestCase):
    def test_failed_compile_blocks_push(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test", exit_code=1, state="failed"), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertFalse(result["allow_push"])
        self.assertIn(":server:test: failed", result["blocks"])

    def test_pending_test_blocks_push(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test", state="pending", exit_code=None), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertFalse(result["allow_push"])
        self.assertIn(":server:test: pending", result["blocks"])

    def test_stale_pass_after_edit_blocks_push(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test", diff_fingerprint="fp-old"), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertFalse(result["allow_push"])
        self.assertIn(":server:test: stale", result["blocks"])

    def test_target_revision_change_blocks_push(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test", target_revision="develop@old"), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertFalse(result["allow_push"])
        self.assertIn(":server:test: stale", result["blocks"])

    def test_source_only_pass_misses_merged_tree(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test", merged_tree=False), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertFalse(result["allow_push"])
        self.assertIn(":server:test: missing target-merged tree", result["blocks"])

    def test_passing_final_tree_allows_push(self) -> None:
        result = gate.assess(
            {"commands": [command(":server:test"), command(":server:gqlCompatibilityTest")]},
            CANDIDATE,
        )
        self.assertTrue(result["allow_push"])
        self.assertEqual(result["blocks"], [])

    def test_fingerprint_changes_after_an_edit(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=repo, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=repo, check=True)
            (repo / "Spec.scala").write_text("class Spec\n", encoding="utf-8")
            subprocess.run(["git", "add", "Spec.scala"], cwd=repo, check=True)
            subprocess.run(["git", "commit", "-m", "initial"], cwd=repo, check=True, capture_output=True)
            before = gate.tree_fingerprint(repo)
            (repo / "Spec.scala").write_text("class Spec { val buckets: BucketsService }\n", encoding="utf-8")
            after = gate.tree_fingerprint(repo)
        self.assertNotEqual(before["diff_fingerprint"], after["diff_fingerprint"])
        self.assertEqual(before["head"], after["head"])

    def test_cli_and_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            evidence = root / "evidence.json"
            candidate = root / "candidate.json"
            evidence.write_text(json.dumps({"commands": [command(":server:test", exit_code=1, state="failed")]}), encoding="utf-8")
            candidate.write_text(json.dumps(CANDIDATE), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(CHECKER), "check", "--evidence", str(evidence), "--candidate", str(candidate)],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(completed.returncode, 1)
        self.assertFalse(json.loads(completed.stdout)["allow_push"])
        for name in ("verify.md", "publish.md"):
            self.assertIn("pre_push_evidence.py", (SKILL / "workflows" / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
