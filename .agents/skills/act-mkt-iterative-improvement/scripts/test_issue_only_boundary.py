#!/usr/bin/env python3
"""Scenario checks for the feedback-capture issue-only boundary."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
FIXTURES = SCRIPTS / "fixtures" / "issue-only-boundary.json"
CHECKER = SCRIPTS / "issue_only_boundary.py"

sys.path.insert(0, str(SCRIPTS))
import issue_only_boundary as boundary


class IssueOnlyBoundaryTest(unittest.TestCase):
    def test_feedback_only_writes_an_issue_without_a_diff_or_mr(self) -> None:
        decision = boundary.decide(
            "Remember this correction and log it as an improvement issue."
        )
        self.assertEqual(decision["route"], "issue-only")
        self.assertTrue(decision["issue_write"])
        self.assertFalse(decision["source_diff"])
        self.assertFalse(decision["mr"])
        self.assertFalse(decision["implementation_allowed"])

    def test_explicit_implementation_request_is_not_blocked(self) -> None:
        decision = boundary.decide(
            "Please implement the improvement and open a merge request."
        )
        self.assertEqual(decision["route"], "implement")
        self.assertTrue(decision["implementation_allowed"])
        self.assertEqual(decision["source_diff"], "allowed")
        self.assertEqual(decision["mr"], "allowed")

    def test_do_not_implement_overrides_an_implementation_phrase(self) -> None:
        decision = boundary.decide(
            "Please implement the improvement later, but do not implement it in this turn."
        )
        self.assertEqual(decision["route"], "issue-only")
        self.assertFalse(decision["source_diff"])
        self.assertFalse(decision["mr"])

    def test_local_capture_and_separate_implementation(self) -> None:
        draft = boundary.decide("Capture this in a draft. Do not post the issue.")
        self.assertEqual(draft["route"], "draft-only")
        self.assertFalse(draft["issue_write"])
        implement = boundary.decide("Please implement the improvement, but do not create an issue.")
        self.assertTrue(implement["implementation_allowed"])
        self.assertFalse(implement["issue_write"])

    def test_fixture_file_and_cli(self) -> None:
        fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertEqual(boundary.check_fixtures(fixtures), [])
        completed = subprocess.run(
            [sys.executable, str(CHECKER), "check", "--fixtures", str(FIXTURES)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue(json.loads(completed.stdout)["ok"])

    def test_skill_states_the_boundary(self) -> None:
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("does not authorize a skill-source edit", text)
        self.assertIn("skill-change MR", text)
        self.assertIn("issue_only_boundary.py", text)
        self.assertIn("forbids a", text)
        self.assertIn("source diff", text)
        self.assertNotIn("then continue the original task", text)


if __name__ == "__main__":
    unittest.main()
