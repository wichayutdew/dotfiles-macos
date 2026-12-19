import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import review_delivery as delivery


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

    def test_current_summary_replaces_stale_region_and_keeps_author_text(self):
        summary = delivery.render_owned_summary({
            'behavior': 'Pricing follows the shared path.',
            'validation': [
                {'scenario': 'CI', 'status': 'pending', 'observed': 'pipeline running'},
                {'scenario': 'CI', 'status': 'passed', 'observed': 'required jobs passed', 'evidence': '[pipeline](https://example.test/pipeline)'},
            ],
            'screenshots': [{'image': '![confirmed price](https://example.test/proof.png)', 'explanation': 'The price page shows the shared pricing path.'}],
            'chronology': ['First we thought the model was missing.'],
        })
        self.table.write_text(summary)
        description = (
            '## Change\nAuthor summary\n\n'
            '<!-- ai-only-start -->\n'
            'CI is pending.\nMissing model warning.\n'
            '<!-- ai-only-end -->\n\n'
            '## Release\nAuthor checklist\n'
        )
        self.body.write_text(json.dumps({'state': 'opened', 'description': description}))
        completed = subprocess.run(
            ['bash', str(SCRIPT), 'gitlab', 'local', 'project', '1', str(self.table), '--dry-run'],
            env=self.env, text=True, capture_output=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        updated = json.loads(completed.stdout)['after']
        self.assertTrue(updated.startswith('## Change\nAuthor summary\n\n'))
        self.assertTrue(updated.endswith('## Release\nAuthor checklist\n'))
        self.assertNotIn('CI is pending.', updated)
        self.assertNotIn('Missing model warning.', updated)
        self.assertNotIn('pipeline running', updated)
        self.assertIn('required jobs passed', updated)
        self.assertIn('https://example.test/proof.png', updated)

    def test_missing_or_ambiguous_heading(self):
        for body in ("## Change\n", "## Test results\n\n## Test results\n"):
            with self.subTest(body=body):
                self.assertEqual(self.render(body).returncode, 3)
