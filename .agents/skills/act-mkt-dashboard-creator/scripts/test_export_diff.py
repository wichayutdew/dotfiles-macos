import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("export_diff.py").resolve()


class ExportDiffTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.base = self.root / "accepted.json"
        self.final = self.root / "export.json"

    def run_diff(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), str(self.final), *args],
                              cwd=self.root, text=True, capture_output=True)

    def test_digest_is_for_saved_bytes_even_after_formatting_only(self):
        self.base.write_bytes(b'{"value":1,"panels":[]}\n')
        self.final.write_bytes(b'{"panels": [], "value": 1.00}')
        digest = hashlib.sha256(self.final.read_bytes()).hexdigest()
        self.assertEqual(json.loads(self.run_diff().stdout), {"sha256": digest})
        record = json.loads(self.run_diff("--base", self.base).stdout)
        self.assertEqual(record["sha256"], digest)
        self.assertNotEqual(record["baseSha256"], digest)
        self.assertEqual(record["changeCount"], 0)

    def test_selector_relabel_and_large_number_change_have_exact_paths(self):
        self.base.write_text('{"a~/b":false,"gone":{"nested":1},"links":[0],"panels":[{"targets":[{"legend":"old"}]}],"n":0.10000000000000000001}')
        self.final.write_text('{"a~/b":0,"links":[0,1],"panels":[{"targets":[{"legend":"new"}]}],"n":0.10000000000000000002}')
        record = json.loads(self.run_diff("--base", self.base).stdout)
        self.assertEqual(record["paths"], [
            ["replace", "/a~0~1b"], ["remove", "/gone"], ["add", "/links/1"],
            ["replace", "/n"], ["replace", "/panels/0/targets/0/legend"]
        ])

    def test_companion_array_and_bounded_output(self):
        self.base.write_text("[]")
        self.final.write_text(json.dumps([{"panelId": i} for i in range(15)]))
        short = json.loads(self.run_diff("--base", self.base).stdout)
        full = json.loads(self.run_diff("--base", self.base, "--all-paths").stdout)
        self.assertEqual((short["changeCount"], short["omitted"], len(short["paths"])), (15, 3, 12))
        self.assertEqual(full["paths"][-1], ["add", "/14"])
        self.assertEqual(full["omitted"], 0)

    def test_invalid_or_ambiguous_input_returns_no_digest(self):
        self.base.write_text("{}")
        for invalid in ['{"key":1,"key":1}', '{"v":NaN}', '{"x":Infinity}', 'false', '??']:
            with self.subTest(invalid=invalid):
                self.final.write_text(invalid)
                result = self.run_diff("--base", self.base)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
        self.final.write_text("{}")
        self.base.write_text("{")
        self.assertEqual(self.run_diff("--base", self.base).returncode, 2)
