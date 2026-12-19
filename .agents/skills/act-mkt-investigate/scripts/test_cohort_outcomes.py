import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("cohort-outcomes.py")


class CohortOutcomesTest(unittest.TestCase):
    def run_cli(self, cohort, events):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "cohort.csv").write_text(cohort, encoding="utf-8")
            (root / "events.csv").write_text(events, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), "--cohort", "cohort.csv", "--events", "events.csv"],
                cwd=root, capture_output=True, text=True, check=False,
            )

    def test_retains_eligible_units_and_separates_observations(self):
        cohort = "unit,group\nprivate-a,A\nprivate-a,A\nprivate-b,A\nprivate-c,A\nprivate-d,B\n"
        events = ("unit,outcome\nprivate-a,success\nprivate-a,success\nprivate-b,failure\n"
                  "private-b,success\nprivate-d,failure\noutside-x,success\noutside-x,failure\n")
        run = self.run_cli(cohort, events)
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result["groups"]["A"], {
            "eligible": 3, "repeated_cohort_rows": 1, "event_rows": 4, "repeated_event_rows": 1,
            "matched": 2, "success_only": 1, "failure_only": 0, "conflicting": 1, "no_observation": 1,
        })
        self.assertEqual(result["groups"]["B"]["failure_only"], 1)
        self.assertEqual(result["outside_cohort_event_rows"], 2)
        self.assertEqual(result["outside_cohort_units"], 1)
        self.assertNotIn("private-", run.stdout)
        self.assertNotIn("outside-x", run.stdout)

    def test_empty_observations_keep_all_groups(self):
        run = self.run_cli('unit,group\n"unit,one",first\nunit-two,second\n', "unit,outcome\n")
        self.assertEqual(run.returncode, 0, run.stderr)
        groups = json.loads(run.stdout)["groups"]
        self.assertEqual(set(groups), {"first", "second"})
        for counts in groups.values():
            self.assertEqual(counts["eligible"], 1)
            self.assertEqual(counts["no_observation"], 1)
            self.assertEqual(counts["failure_only"], 0)

    def test_invalid_inputs_return_no_counts_or_unit_identifiers(self):
        valid_cohort = "unit,group\nprivate-key,A\n"
        valid_events = "unit,outcome\n"
        cases = [
            (valid_cohort + "private-key,B\n", valid_events),
            ("unit,arm\nprivate-key,A\n", valid_events),
            (valid_cohort, "unit,result\nprivate-key,success\n"),
            (valid_cohort, valid_events + "private-key,error\n"),
            (valid_cohort, valid_events + "private-key,\n"),
            (valid_cohort, valid_events + "private-key,success,extra\n"),
            (valid_cohort, valid_events + '"private-key,success\n'),
        ]
        for cohort, events in cases:
            with self.subTest(cohort=cohort, events=events):
                run = self.run_cli(cohort, events)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, "")
                self.assertNotIn("private-key", run.stderr)


if __name__ == "__main__":
    unittest.main()
