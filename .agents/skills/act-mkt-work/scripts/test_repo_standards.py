import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repo_standards import discover, evaluate


ROOT = Path(__file__).resolve().parent


def record(**overrides):
    base = {
        "discovery": {
            "applicable": [".agents/skills/feature-coverage/SKILL.md"],
            "readBeforeEdits": [".agents/skills/feature-coverage/SKILL.md"],
            "noneApply": False,
        },
        "plan": {"recordedPaths": [".agents/skills/feature-coverage/SKILL.md"], "requirementsPresent": True, "finding": ""},
        "preMr": {"requirementsPresent": True, "siblingPattern": "shared PrepareBooking runner", "checks": [{"command": ":functional-test:test", "result": "passed"}]},
        "coverage": {
            "interaction": "mocked-e2e",
            "selectedLayer": "functional",
            "existingCoverageSufficient": False,
            "addedScenarios": True,
            "usesSharedFixtures": True,
            "usesSharedRunner": True,
            "genericRunnerHardcoded": False,
            "parallelHarness": False,
            "commands": [":functional-test:test passed"],
        },
    }
    base.update(overrides)
    return base


class RepoStandardsTests(unittest.TestCase):
    def test_discover_reads_nested_skills_and_records_empty_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / ".agents" / "skills" / "init-fake-feature"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: init-fake-feature\n---\n")
            (root / "AGENTS.md").write_text("skills")
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "node_modules" / "pkg" / "SKILL.md").write_text("skip")
            found = discover(root)
            self.assertEqual(found["agents"], ["AGENTS.md"])
            self.assertEqual(found["skills"], [".agents/skills/init-fake-feature/SKILL.md"])
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(discover(tmp), {"agents": [], "skills": []})
            empty = record()
            empty["discovery"] = {"applicable": [], "readBeforeEdits": [], "noneApply": True}
            empty["plan"] = {"recordedPaths": [], "requirementsPresent": False, "finding": "none apply"}
            empty.pop("coverage")
            self.assertEqual(evaluate(empty), [])
            empty["plan"]["finding"] = ""
            self.assertTrue(evaluate(empty))

    def test_applicable_skill_must_be_read_and_carried(self):
        self.assertEqual(evaluate(record()), [])
        missed = record()
        missed["discovery"]["readBeforeEdits"] = []
        self.assertTrue(any("before edits" in item for item in evaluate(missed)))
        missed["discovery"]["noneApply"] = True
        self.assertTrue(any("do not record" in item for item in evaluate(missed)))

    def test_layer_selection_reuses_architecture_and_existing_coverage(self):
        external = record()
        external["coverage"]["interaction"] = "external-api"
        external["coverage"]["selectedLayer"] = "functional"
        self.assertTrue(any("integration" in item for item in evaluate(external)))
        external["coverage"]["selectedLayer"] = "integration"
        external["coverage"]["commands"] = [":activity-search-integration-test:test passed"]
        self.assertEqual(evaluate(external), [])
        sufficient = record()
        sufficient["coverage"]["existingCoverageSufficient"] = True
        sufficient["coverage"]["addedScenarios"] = True
        self.assertTrue(any("duplicated" in item for item in evaluate(sufficient)))
        sufficient["coverage"]["addedScenarios"] = False
        sufficient["coverage"]["commands"] = []
        self.assertEqual(evaluate(sufficient), [])
        hardcoded = record()
        hardcoded["coverage"]["genericRunnerHardcoded"] = True
        hardcoded["coverage"]["parallelHarness"] = True
        hardcoded["coverage"]["usesSharedFixtures"] = False
        messages = evaluate(hardcoded)
        self.assertTrue(any("generic runner" in item for item in messages))
        self.assertTrue(any("parallel" in item for item in messages))
        self.assertTrue(any("shared runners" in item for item in messages))

    def test_cli_check_exits_for_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "record.json"
            path.write_text(json.dumps(record()))
            passed = subprocess.run([sys.executable, str(ROOT / "repo_standards.py"), "check", "--record", str(path)], capture_output=True, text=True)
            self.assertEqual(passed.returncode, 0, passed.stdout + passed.stderr)
            bad = record()
            bad["coverage"]["genericRunnerHardcoded"] = True
            path.write_text(json.dumps(bad))
            failed = subprocess.run([sys.executable, str(ROOT / "repo_standards.py"), "check", "--record", str(path)], capture_output=True, text=True)
            self.assertEqual(failed.returncode, 2)


if __name__ == "__main__":
    unittest.main()
