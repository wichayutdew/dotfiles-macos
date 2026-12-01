import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("update-managed-region.sh")


class TestSectionPlacement(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.body = root / "mr.json"
        self.table = root / "results.md"
        self.table.write_text("| Scenario | Result |\n| --- | --- |\n| Happy path | Passed |\n")
        fake_cli = root / "glab"
        fake_cli.write_text('#!/bin/sh\ncat "$TEST_MR"\n')
        fake_cli.chmod(0o755)
        self.env = dict(os.environ, ACT_MKT_GITLAB_TRANSPORT="direct", TEST_MR=str(self.body), PATH=f"{root}:{os.environ['PATH']}")

    def render(self, description):
        self.body.write_text(json.dumps({"state": "opened", "description": description}))
        return subprocess.run(
            ["bash", str(SCRIPT), "gitlab", "local", "project", "1", str(self.table),
             "--dry-run", "--under-heading", "## Test results"],
            env=self.env, text=True, capture_output=True,
        )

    def test_template_placement_and_repeat(self):
        prefix = "## Change\r\nAuthor summary\r\n\r\n## Test results\r\n"
        suffix = "Author evidence\r\n\r\n## Release\r\nAuthor checklist\r\n"
        first = self.render(prefix + suffix)
        self.assertEqual(first.returncode, 0, first.stderr)
        updated = json.loads(first.stdout)["after"]
        self.assertTrue(updated.startswith(prefix))
        self.assertTrue(updated.endswith(suffix))
        self.assertIn(self.table.read_text(), updated[len(prefix):-len(suffix)])
        second = self.render(updated)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertFalse(json.loads(second.stdout)["changed"])

    def test_missing_or_ambiguous_heading(self):
        for body in ("## Change\n", "## Test results\n\n## Test results\n"):
            with self.subTest(body=body):
                self.assertEqual(self.render(body).returncode, 3)
