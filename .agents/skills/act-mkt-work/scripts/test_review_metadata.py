import json
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import unittest

import review_metadata as metadata


OLD = "a" * 40
NEW = "b" * 40
LATER = "c" * 40

PRIOR = textwrap.dedent("""\
    Keep the public demo name in the README.

    Template: fill the test plan.

    Bot: generated checklist stays.

    Evidence: [overflow cases](https://example.test/overflow)

    The sum widens to i64 for the demo.

    <!-- ai-only-start -->
    ## Behavior
    sum(i32, i32) widens to i64.
    See [cases](https://example.test/cases).
    <!-- ai-only-end -->

    Progress: first delivery recorded the widening.
    """)

I64_SCOPE = {
    "capability": "checked i32 addition",
    "behavior": "sum(i32, i32) returns i32 and rejects overflow explicitly",
    "acceptance": ["return i32", "reject overflow explicitly"],
    "proof": "https://example.test/overflow",
    "superseded": ["widens to i64", "i64 widening", "returns i64"],
    "evidenceLinks": ["https://example.test/cases", "https://example.test/overflow"],
}

PRESERVED = [
    "Keep the public demo name in the README.",
    "Template: fill the test plan.",
    "Bot: generated checklist stays.",
    "https://example.test/overflow",
]


def widened():
    return metadata.refresh({"priorDescription": PRIOR, "scope": I64_SCOPE})


class ReviewMetadataTest(unittest.TestCase):
    def test_i64_widening_refreshes_to_checked_i32(self):
        result = widened()
        self.assertIn("checked i32 addition", result["title"])
        self.assertNotIn("i64", result["title"].casefold())
        self.assertIn("rejects overflow explicitly", result["description"])
        self.assertNotIn("widens to i64", result["description"].casefold())
        self.assertNotIn("i64 widening", result["description"].casefold())
        for snippet in PRESERVED:
            self.assertIn(snippet, result["description"])
        self.assertIn("https://example.test/cases", result["description"])
        self.assertNotIn("Progress:", result["description"])

    def test_scope_change_updates_both_fields_without_a_progress_log(self):
        first = widened()
        second = metadata.refresh({
            "priorTitle": first["title"],
            "priorDescription": first["description"] + "\nProgress: shipped two addends only.\n",
            "scope": {
                "capability": "checked i32 slice sum",
                "behavior": "sum a slice of i32 values and reject overflow explicitly",
                "acceptance": ["sum every i32 in the slice", "reject overflow explicitly"],
                "proof": "https://example.test/slice",
                "superseded": [
                    "sum(i32, i32) returns i32 and rejects overflow explicitly",
                    "two addends only",
                    "widens to i64",
                ],
                "evidenceLinks": ["https://example.test/cases", "https://example.test/slice"],
            },
        })
        self.assertNotEqual(second["title"], first["title"])
        self.assertIn("checked i32 slice sum", second["title"])
        self.assertIn("sum a slice of i32 values and reject overflow explicitly", second["description"])
        self.assertIn("sum every i32 in the slice", second["description"])
        self.assertNotIn("two addends only", second["description"])
        self.assertNotIn("sum(i32, i32) returns i32 and rejects overflow explicitly", second["description"])
        self.assertNotIn("Progress:", second["description"])
        self.assertNotIn("Update:", second["description"])
        for snippet in PRESERVED:
            self.assertIn(snippet, second["description"])

    def test_repeat_refresh_is_idempotent_and_check_accepts_matching_readback(self):
        result = widened()
        again = metadata.refresh({"priorDescription": result["description"], "scope": I64_SCOPE})
        self.assertEqual(again, result)
        payload = self.payload(result, NEW)
        self.assertEqual(metadata.check(payload, NEW)["idempotent"], True)
        self.assertEqual(metadata.check(payload, NEW), metadata.check(payload, NEW))

    def test_check_rejects_missing_assessment_mismatch_and_stale_sha(self):
        result = widened()
        missing = self.payload(result, NEW)
        del missing["assessment"]
        with self.assertRaisesRegex(ValueError, "must both be assessed"):
            metadata.check(missing, NEW)
        partial = self.payload(result, NEW)
        partial["assessment"] = {"title": True}
        with self.assertRaisesRegex(ValueError, "must both be assessed"):
            metadata.check(partial, NEW)
        mismatch = self.payload(result, NEW)
        mismatch["readback"]["title"] = "feat: ACTB-3186 add Rust integer sum demo"
        with self.assertRaisesRegex(ValueError, "differs from host readback"):
            metadata.check(mismatch, NEW)
        stale = self.payload(result, NEW)
        with self.assertRaisesRegex(ValueError, "stale"):
            metadata.check(stale, LATER)
        readback_stale = self.payload(result, NEW)
        readback_stale["readback"]["revision"] = OLD
        with self.assertRaisesRegex(ValueError, "stale"):
            metadata.check(readback_stale, NEW)
        preserved = self.payload(result, NEW)
        preserved["title"] = "feat: ACTB-3186 add Rust integer sum demo"
        preserved["readback"]["title"] = preserved["title"]
        with self.assertRaisesRegex(ValueError, "final capability"):
            metadata.check(preserved, NEW)

    def test_cli_refresh_and_check(self):
        result = widened()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "refresh.json"
            source.write_text(json.dumps({"priorDescription": PRIOR, "scope": I64_SCOPE}), encoding="utf-8")
            refreshed = self.invoke("refresh", source)
            self.assertEqual(json.loads(refreshed.stdout), result)
            checked = root / "check.json"
            checked.write_text(json.dumps(self.payload(result, NEW)), encoding="utf-8")
            passed = self.invoke("check", checked, NEW)
            self.assertEqual(json.loads(passed.stdout)["revision"], NEW)
            failed = self.invoke("check", checked, LATER, expect=3)
            self.assertIn("stale", failed.stderr)

    def payload(self, result, revision):
        return {
            "revision": revision,
            "scope": I64_SCOPE,
            "title": result["title"],
            "description": result["description"],
            "assessment": {"title": True, "description": True},
            "readback": {"revision": revision, "title": result["title"], "description": result["description"]},
            "preserved": PRESERVED,
        }

    def invoke(self, command, path, revision=None, expect=0):
        script = Path(metadata.__file__)
        args = [sys.executable, str(script), command, "--input", str(path)]
        if revision:
            args.extend(["--expected-revision", revision])
        completed = subprocess.run(args, capture_output=True, text=True, check=False)
        self.assertEqual(completed.returncode, expect, completed.stderr)
        return completed


if __name__ == "__main__":
    unittest.main()
