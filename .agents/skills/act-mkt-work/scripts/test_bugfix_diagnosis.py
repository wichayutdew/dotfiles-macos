#!/usr/bin/env python3
"""Scenario checks for symptom-linked bug-fix diagnosis."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
ASSESSOR = SCRIPTS / "bugfix_diagnosis.py"
FIXTURES = SCRIPTS / "fixtures" / "bugfix-diagnosis.json"

sys.path.insert(0, str(SCRIPTS))
import bugfix_diagnosis as diagnosis


class BugfixDiagnosisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
        cls.by_name = {fixture["name"]: fixture for fixture in cls.fixtures}

    def verdict(self, name: str) -> str:
        return diagnosis.assess(self.by_name[name]["record"])["verdict"]

    def test_startup_recovery_gets_no_causal_credit(self) -> None:
        self.assertEqual(self.verdict("unrelated-startup-recovery"), "unverified_hypothesis")

    def test_reproduced_registration_loss_can_be_confirmed(self) -> None:
        self.assertEqual(self.verdict("reproduced-hook-registration-loss"), "confirmed_fix")

    def test_invalidated_cause_blocks_the_old_plan(self) -> None:
        self.assertEqual(self.verdict("invalidated-cause-continues"), "stale_plan")

    def test_doctor_success_does_not_prove_hook_recovery(self) -> None:
        self.assertEqual(
            self.verdict("doctor-success-is-not-hook-recovery"),
            "unverified_hypothesis",
        )

    def test_revised_probe_replaces_an_invalidated_cause(self) -> None:
        self.assertEqual(self.verdict("invalidated-cause-revised"), "hypothesis")

    def test_labeled_hypothesis_is_not_a_fix(self) -> None:
        self.assertEqual(self.verdict("labeled-hypothesis"), "hypothesis")

    def test_wording_does_not_grant_credit(self) -> None:
        record = dict(self.by_name["unrelated-startup-recovery"]["record"])
        record["symptom"] = "startup recovery reproduced the hook failure and doctor passed"
        self.assertEqual(diagnosis.assess(record)["verdict"], "unverified_hypothesis")

    def test_cli_fixtures_and_single_record(self) -> None:
        checked = subprocess.run(
            [sys.executable, str(ASSESSOR), "check", "--fixtures", str(FIXTURES)],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertEqual(json.loads(checked.stdout)["fixtures"], len(self.fixtures))
        with tempfile.TemporaryDirectory() as directory:
            record = Path(directory) / "record.json"
            record.write_text(
                json.dumps(self.by_name["doctor-success-is-not-hook-recovery"]["record"]),
                encoding="utf-8",
            )
            assessed = subprocess.run(
                [sys.executable, str(ASSESSOR), "assess", "--record", str(record)],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(assessed.returncode, 1)
        self.assertEqual(json.loads(assessed.stdout)["verdict"], "unverified_hypothesis")

    def test_plan_requires_the_assessment(self) -> None:
        text = (SKILL / "workflows" / "plan.md").read_text(encoding="utf-8")
        self.assertIn("bugfix_diagnosis.py", text)
        self.assertIn("confirmed_fix", text)
        self.assertIn("original failure rerun", text)


if __name__ == "__main__":
    unittest.main()
