import copy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import improvement_issues as issues


def feedback(provider="gitlab"):
    return {"provider": provider, "repo": "team/skills", "skill": "example-review",
            "source": "skills/example-review/SKILL.md at abc123",
            "problem_key": "missing-target-validation", "title": "Validate the review target",
            "problem": "A review used the wrong branch.", "expected": "Use the requested branch.",
            "evidence": "Requested branch a, reviewed branch b.", "kind": "deterministic",
            "improvement": "Resolve and compare git rev-parse HEAD with the requested SHA.",
            "acceptance": ["A mismatched SHA stops publication."],
            "benefit": "Prevents reviews of stale code.", "side_notes": []}


class FakeAPI(issues.API):
    """In-memory provider with real endpoint routing and page boundaries."""
    def __init__(self, data):
        super().__init__(data)
        self.rows, self.notes, self.writes, self.reads = [], {}, [], []
        self.fail_after_create = False

    def add(self, body="", state=None, pr=False):
        number = len(self.rows) + 1
        row = {"iid" if self.provider == "gitlab" else "number": number,
               "description" if self.provider == "gitlab" else "body": body,
               "web_url" if self.provider == "gitlab" else "html_url": f"https://example.test/{number}",
               "title": "Existing issue", "state": state or ("opened" if self.provider == "gitlab" else "open")}
        if pr:
            row["pull_request"] = {"url": "https://example.test/pr"}
        self.rows.append(row)
        self.notes[number] = []
        return row

    def request(self, endpoint, method="GET", payload=None):
        path, query = urlsplit(endpoint).path, parse_qs(urlsplit(endpoint).query)
        root = f"{self.base}/issues"
        if method == "POST":
            self.writes.append((path, copy.deepcopy(payload)))
            if path == root:
                row = self.add(payload.get("description", payload.get("body")))
                row["title"] = payload["title"]
                if self.fail_after_create:
                    self.fail_after_create = False
                    raise RuntimeError("connection lost after server stored issue")
                return row
            number = int(path[len(root) + 1:].split("/")[0])
            self.notes[number].append(payload)
            return payload
        self.reads.append(endpoint)
        if path == root:
            state = query["state"][0]
            if self.provider == "github":
                assert query["sort"] == ["created"] and query["direction"] == ["asc"]
            rows = [r for r in self.rows if state == "all" or r["state"] == state]
        else:
            number = int(path[len(root) + 1:].split("/")[0])
            rows = self.notes[number]
        start = (int(query["page"][0]) - 1) * 100
        return rows[start:start + 100]


class IssueTests(unittest.TestCase):
    def test_single_skill_copy_records_without_external_tools(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "installed"
            shutil.copytree(Path(issues.__file__).resolve().parents[1], skill,
                            ignore=shutil.ignore_patterns("__pycache__"))
            other = root / "other"
            other.mkdir()
            source = other / "feedback.json"
            source.write_text(json.dumps(feedback()))
            script = skill / "scripts/improvement_issues.py"
            with patch.dict("os.environ", {"PATH": str(other)}):
                preview = subprocess.run([sys.executable, str(script), "record", "--input", str(source)],
                                         cwd=other, check=True, capture_output=True, text=True)
            self.assertIn(feedback()["expected"], preview.stdout)
            self.assertEqual(list(other.iterdir()), [source])

    def test_repeat_and_new_evidence_are_idempotent_on_both_providers(self):
        for provider in ("gitlab", "github"):
            with self.subTest(provider=provider):
                data = feedback(provider)
                api = FakeAPI(data)
                self.assertEqual(issues.record(data, api)["action"], "created")
                self.assertEqual(issues.record(data, api)["action"], "unchanged")
                data["evidence"] = "Second occurrence with a different requested SHA."
                self.assertEqual(issues.record(data, api)["action"], "added-evidence")
                self.assertEqual(issues.record(data, api)["action"], "unchanged")
                self.assertEqual(len(api.rows), 1)
                self.assertEqual(len(api.writes), 2)

    def test_closed_match_and_multiple_matches_do_not_write(self):
        for provider in ("gitlab", "github"):
            data = feedback(provider)
            api = FakeAPI(data)
            row = api.add(issues.render(data)[1], state="closed")
            with self.assertRaisesRegex(ValueError, "closed"):
                issues.record(data, api)
            row["state"] = "opened" if provider == "gitlab" else "open"
            api.add(issues.render(data)[1])
            with self.assertRaisesRegex(ValueError, "multiple"):
                issues.record(data, api)
            self.assertEqual(api.writes, [])

    def test_verified_regression_uses_a_new_key_and_links_the_closed_issue(self):
        data = feedback()
        api = FakeAPI(data)
        closed = api.add(issues.render(data)[1], state="closed")
        data.update(problem_key="wrong-target-after-fix", regression_of=api.url(closed))
        with self.assertRaisesRegex(ValueError, "closed"):
            issues.record(data, api, selected=1)
        self.assertEqual(issues.record(data, api)["action"], "created")
        self.assertEqual(len(api.rows), 2)
        self.assertIn("Verified regression of: " + api.url(closed), api.body(api.rows[1]))
        self.assertEqual(len(api.writes), 1)

    def test_adopt_legacy_issue_without_overwriting_body(self):
        api = FakeAPI(feedback())
        row = api.add("Existing human description")
        self.assertEqual(issues.record(feedback(), api, selected=1)["action"], "added-evidence")
        self.assertEqual(api.body(row), "Existing human description")
        self.assertEqual(issues.record(feedback(), api)["action"], "unchanged")
        with self.assertRaisesRegex(ValueError, "selected issue"):
            issues.record(feedback(), api, selected=8)

    def test_reconcile_timeout_after_successful_create(self):
        api = FakeAPI(feedback())
        api.fail_after_create = True
        with self.assertRaises(RuntimeError):
            issues.record(feedback(), api)
        self.assertEqual(issues.record(feedback(), api)["action"], "unchanged")
        self.assertEqual(len(api.rows), 1)

    def test_record_finds_legacy_evidence_across_issue_and_comment_pages(self):
        for provider in ("gitlab", "github"):
            with self.subTest(provider=provider):
                data = feedback(provider)
                api = FakeAPI(data)
                for _ in range(100):
                    api.add("Unrelated issue")
                api.add("Legacy description")
                api.notes[101] = [{"body": "Earlier comment"} for _ in range(100)]
                api.notes[101].append({"body": issues.render(data)[1]})
                if provider == "github":
                    api.add(issues.render(data)[1], pr=True)
                self.assertEqual(issues.record(data, api),
                                 {"action": "unchanged", "url": "https://example.test/101"})
                self.assertEqual(api.writes, [])
                self.assertTrue(any("page=2" in request for request in api.reads))

    def test_find_distinguishes_text_markers_and_evidence_across_pages(self):
        for provider in ("gitlab", "github"):
            with self.subTest(provider=provider):
                data = feedback(provider)
                api = FakeAPI(data)
                for _ in range(99):
                    api.add("Unrelated")
                legacy = api.add("Old issue", state="closed")
                api.notes[100] = [{"body": "Old note"} for _ in range(100)]
                api.notes[100].append({"body": "Wrong HEAD in a reused checkout"})
                marked = api.add(issues.render(data)[1])
                if provider == "github":
                    api.add("Wrong HEAD in PR body", pr=True)
                data["evidence"] = "A later occurrence with a different SHA."
                same_key = list(issues.find_candidates(data, api, ["WRONG head", "other symptom"]))
                self.assertEqual([(row["issue"], row["state"], row["match"]) for row in same_key],
                                 [(100, "closed", "text"), (101, marked["state"], "problem-marker")])
                self.assertEqual(same_key[0]["url"], api.url(legacy))
                self.assertNotIn("reused checkout", json.dumps(same_key))
                api.notes[101].append({"body": issues.render(data)[1]})
                exact = list(issues.find_candidates(data, api, ["unmatched text"]))
                self.assertEqual([(row["issue"], row["match"]) for row in exact], [(101, "recorded-evidence")])
                api.add("Unmarked reference to EXAMPLE-REVIEW")
                self.assertEqual([row["match"] for row in issues.find_candidates(data, api, [])],
                                 ["recorded-evidence", "text"])
                self.assertFalse(api.writes)

    def test_page_two_uses_saved_results_with_provider_unavailable(self):
        data = feedback()
        api = FakeAPI(data)
        api.add("unmarked example-review with private body")
        api.add(issues.render(data)[1])
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory) / "matches.json"
            first = issues.discover(data, api, [], 1, store)
            self.assertEqual((first["matches"][0]["issue"], first["total"], first["nextPage"]), (2, 2, 2))
            acquired = store.read_bytes()
            self.assertNotIn(b"private body", acquired)
            self.assertEqual(store.stat().st_mode & 0o077, 0)
            reads = list(api.reads)
            with self.assertRaisesRegex(ValueError, "already exists"):
                issues.discover(data, api, [], 1, store)
            self.assertEqual(store.read_bytes(), acquired)
            api.rows.clear()
            argv = ["improvement_issues.py", "page", "--snapshot", str(store), "--page", "2"]
            with patch.object(sys, "argv", argv), patch.object(issues, "API") as provider, \
                    patch.object(sys, "stdout", new_callable=io.StringIO) as out:
                issues.main()
                provider.assert_not_called()
            second = json.loads(out.getvalue())
            self.assertEqual((second["matches"][0]["issue"], second["nextPage"]), (1, None))
            self.assertEqual(api.reads, reads)
            self.assertFalse(api.writes)

    def test_find_cli_refuses_partial_discovery(self):
        data = feedback()
        api = FakeAPI(data)
        api.add(issues.render(data)[1])
        last = api.add("Another issue")
        comments = api.comments

        def fail_read(row):
            if row is last:
                raise RuntimeError("could not read remaining comments")
            return comments(row)

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "lesson.json"
            source.write_text(json.dumps(data))
            argv = ["improvement_issues.py", "find", "--input", str(source)]
            with patch.object(sys, "argv", argv), patch.object(issues, "API", return_value=api), \
                    patch.object(api, "comments", side_effect=fail_read), \
                    patch.object(sys, "stdout", new_callable=io.StringIO) as out, \
                    patch.object(sys, "stderr", new_callable=io.StringIO) as err:
                with self.assertRaises(SystemExit) as failed:
                    issues.main()
                self.assertEqual(failed.exception.code, 1)
                self.assertIn("remaining comments", err.getvalue())
                self.assertEqual(out.getvalue(), "")
        self.assertFalse(api.writes)

    def test_reconcile_uncertain_note_without_posting_a_second_copy(self):
        data = feedback()
        api = FakeAPI(data)
        issues.record(data, api)
        data["evidence"] = "Another branch mismatch."
        request = api.request

        def accept_then_disconnect(endpoint, method="GET", payload=None):
            result = request(endpoint, method, payload)
            if method == "POST":
                raise RuntimeError("lost response")
            return result

        with patch.object(api, "request", side_effect=accept_then_disconnect):
            with self.assertRaisesRegex(RuntimeError, "lost response"):
                issues.record(data, api)
        candidates = list(issues.find_candidates(data, api, []))
        self.assertEqual(candidates[0]["match"], "recorded-evidence")
        self.assertEqual(issues.record(data, api)["action"], "unchanged")
        self.assertEqual(len(api.writes), 2)
        self.assertEqual(len(api.notes[1]), 1)

    def test_cli_payload_preserves_shell_metacharacters_and_newlines(self):
        payload = {"body": "line one\n`touch /tmp/should-not-exist` $(env) 'quoted' \\"}
        for provider in ("gitlab", "github"):
            api = issues.API(feedback(provider))
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "{}")) as run:
                api.request(f"{api.base}/issues", "POST", payload)
            args, kwargs = run.call_args
            self.assertIsInstance(args[0], list)
            self.assertEqual(json.loads(kwargs["input"]), payload)
            self.assertFalse(kwargs.get("shell", False))
            self.assertNotIn("--hostname", args[0])
            self.assertIn("Content-Type: application/json", args[0])

    def test_invalid_feedback_fails_before_writes(self):
        for key, value in (("repo", "https://example.test/group/repo"), ("acceptance", []),
                           ("kind", "careful"), ("title", "x" * 101),
                           ("side_notes", [{"repo": "repo"}])):
            with self.subTest(key=key):
                data = feedback()
                data[key] = value
                with self.assertRaises(ValueError):
                    issues.render(data)


if __name__ == "__main__":
    unittest.main()
