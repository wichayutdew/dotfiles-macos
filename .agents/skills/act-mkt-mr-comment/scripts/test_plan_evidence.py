import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan_evidence import chat_review, check, digest, write_patch


PATCH = """diff --git a/SearchPage.tsx b/SearchPage.tsx
--- a/SearchPage.tsx
+++ b/SearchPage.tsx
@@ -10,1 +10,2 @@
-return false
+startTrackedSearch(locationSearch)
"""


def plan(**overrides):
    base = {
        "codeChanging": True,
        "patch": "proposed.patch",
        "digest": digest(PATCH),
        "sourceRevision": "abc123",
        "boundRevision": "abc123",
        "claimsValidatedImplementation": False,
        "incompleteSections": [],
    }
    base.update(overrides)
    return base


class PlanEvidenceTests(unittest.TestCase):
    def test_code_changing_plan_requires_a_bound_patch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / ".artifacts" / "proposed.patch"
            write_patch(target, PATCH)
            record = plan(patch=str(target))
            self.assertEqual(check(record, root)["errors"], [])
            record["digest"] = "stale"
            self.assertTrue(any("stale" in item for item in check(record, root)["errors"]))
            record = plan(patch=str(target), sourceRevision="other")
            self.assertTrue(any("bound revision" in item for item in check(record, root)["errors"]))
            record = plan(patch=str(root / "missing.patch"))
            self.assertTrue(any("broken" in item for item in check(record, root)["errors"]))
            (root / "empty.patch").write_text("   \n")
            self.assertTrue(any("empty" in item for item in check(plan(patch=str(root / "empty.patch"), digest=digest("   \n")), root)["errors"]))
            self.assertTrue(any("missing a patch" in item for item in check(plan(patch=None), root)["errors"]))

    def test_refresh_and_exemption_do_not_touch_a_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "dev@example.com"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Dev"], cwd=root, check=True, capture_output=True)
            (root / "README.md").write_text("before\n")
            subprocess.run(["git", "add", "README.md"], cwd=root, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "base"], cwd=root, check=True, capture_output=True)
            before = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True).stdout
            first = write_patch(root / ".artifacts" / "proposed.patch", PATCH)
            revised = PATCH.replace("+startTrackedSearch(locationSearch)", "+startTrackedSearch(locationSearch, 'willAppear')")
            second = write_patch(root / ".artifacts" / "proposed.patch", revised)
            self.assertNotEqual(first["digest"], second["digest"])
            record = plan(patch=".artifacts/proposed.patch", digest=second["digest"])
            self.assertEqual(check(record, root)["errors"], [])
            tracked = subprocess.run(["git", "status", "--porcelain", "--", "README.md"], cwd=root, check=True, capture_output=True, text=True).stdout
            diff = subprocess.run(["git", "diff", "HEAD"], cwd=root, check=True, capture_output=True, text=True).stdout
            after = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True).stdout
            self.assertEqual(tracked, "")
            self.assertEqual(diff, "")
            self.assertEqual(before, after)
            self.assertEqual((root / "README.md").read_text(), "before\n")
            exempt = {"codeChanging": False, "exemption": "no-code", "claimsValidatedImplementation": False}
            self.assertEqual(check(exempt, root)["errors"], [])
            claimed = plan(patch=".artifacts/proposed.patch", digest=second["digest"], claimsValidatedImplementation=True, incompleteSections=["unresolved branch"])
            result = check(claimed, root)
            self.assertTrue(any("does not validate" in item for item in result["errors"]))
            self.assertEqual(result["incompleteSections"], ["unresolved branch"])

    def test_chat_keeps_the_diff_behind_the_evidence_link(self):
        message = "Architecture stays in the view. Behavior searches once. Tradeoff avoids recording a refused URL. Verification is the new test. Decision is the empty-ref branch. Evidence: .artifacts/proposed.patch"
        self.assertEqual(chat_review(message), [])
        self.assertTrue(chat_review(message + "\n@@ -1 +1 @@\n+start"))
        self.assertEqual(chat_review(message + "\n@@ -1 +1 @@\n+start", show_diff=True), [])
        self.assertTrue(any("decision" in item for item in chat_review("A short note.")))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_patch(root / "proposed.patch", PATCH)
            path = root / "plan.json"
            path.write_text(json.dumps(plan()))
            completed = subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "plan_evidence.py"), "check", "--plan", str(path)], capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stdout + completed.stderr)


if __name__ == "__main__":
    unittest.main()
