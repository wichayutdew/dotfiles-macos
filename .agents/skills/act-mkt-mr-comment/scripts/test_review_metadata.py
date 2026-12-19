import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import review_metadata as metadata


REVISION = "a" * 40
LATER = "b" * 40
PROOF = "https://example.test/overflow"
BEHAVIOR = "Reject overflow explicitly."
CRITERION = "Overflow returns an error"
TEMPLATE_NOTE = "Keep the public demo name in the README."
FALLBACK = f"""# Jira ticket
https://jira.example.test/browse/ACTB-3186

# Experiment Id
123

# Problem(s) / Goal(s)
Widening the sum changes the return type.

# Benefit(s)
Callers can keep the i32 contract.

# Change(s)
- {BEHAVIOR}

# Acceptance criteria(s)
| Acceptance criteria | Proof |
| --- | --- |
| {CRITERION} | [Response]({PROOF}) |
"""


def payload(*, template=False):
    description = (
        f"## Summary\n{BEHAVIOR}\n\n## Required verification\n{CRITERION}: {PROOF}\n\n{TEMPLATE_NOTE}\n"
        if template else FALLBACK
    )
    title = "[ACTB-3186] Reject overflow in i32 addition"
    return {
        "title": title,
        "description": description,
        "jiraTicket": "ACTB-3186",
        "repositoryTemplate": template,
        "scope": {
            "behavior": BEHAVIOR,
            "acceptance": [CRITERION],
            "proof": PROOF,
            "superseded": ["returns i64"],
            "evidenceLinks": [PROOF],
        },
        "preserved": [TEMPLATE_NOTE] if template else [],
        "revision": REVISION,
        "assessment": {"title": True, "description": True},
        "readback": {"revision": REVISION, "title": title, "description": description},
    }


class ReviewMetadataTest(unittest.TestCase):
    def test_refresh_keeps_repository_template_exactly(self):
        data = payload(template=True)
        expected = {"title": data["title"], "description": data["description"]}
        self.assertEqual(metadata.refresh(data), expected)
        self.assertEqual(metadata.refresh(data), expected)
        self.assertTrue(metadata.check(data, REVISION)["idempotent"])
        data["description"] = data["description"].replace(TEMPLATE_NOTE, "")
        with self.assertRaisesRegex(ValueError, "unrelated section missing"):
            metadata.refresh(data)

    def test_rejects_stale_contract_and_chronology(self):
        for text, error in (
            ("The function returns i64.", "superseded contract"),
            ("Progress: address review.", "chronology"),
        ):
            data = payload()
            data["description"] += text
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, error):
                metadata.refresh(data)

    def test_fallback_requires_jira_url_and_proof_table(self):
        for before, after, error in (
            ("https://jira.example.test/browse/ACTB-3186", "ACTB-3186", "Jira issue URL"),
            ("| Acceptance criteria | Proof |", "| Scenario | Result |", "proof table"),
        ):
            data = payload()
            data["description"] = data["description"].replace(before, after)
            with self.subTest(before=before), self.assertRaisesRegex(ValueError, error):
                metadata.refresh(data)

    def test_ticket_prefix_and_eight_word_limit(self):
        metadata.validate_title("Draft: [ACTB-3186] Keep sum safe when the addends overflow now", "ACTB-3186")
        with self.assertRaisesRegex(ValueError, "eight words"):
            metadata.validate_title("[ACTB-3186] Keep sum safe when the addends overflow at runtime", "ACTB-3186")
        with self.assertRaisesRegex(ValueError, "in brackets"):
            metadata.validate_title("[ACTB-9999] Reject overflow", "ACTB-3186")
        metadata.validate_title("Reject overflow", None)

    def test_check_rejects_missing_assessment_mismatch_and_stale_sha(self):
        data = payload()
        data["assessment"] = {"title": True}
        with self.assertRaisesRegex(ValueError, "must both be assessed"):
            metadata.check(data, REVISION)
        data = payload()
        data["readback"]["title"] = "[ACTB-3186] Update addition"
        with self.assertRaisesRegex(ValueError, "differs from host readback"):
            metadata.check(data, REVISION)
        with self.assertRaisesRegex(ValueError, "stale"):
            metadata.check(payload(), LATER)
        data = payload()
        data["readback"]["revision"] = LATER
        with self.assertRaisesRegex(ValueError, "stale"):
            metadata.check(data, REVISION)

    def test_compare_native_response_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            proposal = Path(directory) / "intent.json"
            response = Path(directory) / "response.json"
            command = [sys.executable, str(Path(metadata.__file__)), "compare",
                       "--input", str(proposal), "--readback", str(response)]
            data = payload()
            del data["readback"]
            gitlab = "https://git.example.test/a/b/-/merge_requests/2"
            github = "https://github.example.test/a/b/pull/2"
            for url, record, body_field in (
                (gitlab, {"web_url": gitlab, "sha": REVISION, "state": "opened"}, "description"),
                (github, {"html_url": github, "head": {"sha": REVISION}, "state": "open"}, "body"),
            ):
                data["reviewUrl"] = url
                proposal.write_text(json.dumps(data))
                record.update({"title": data["title"], body_field: data["description"]})
                for changes, different in (
                    ({}, []), ({"title": "Earlier title"}, ["title"]),
                    ({body_field: None}, [body_field]),
                    ({"title": "Earlier title", body_field: "Earlier body"}, ["title", body_field]),
                ):
                    with self.subTest(url=url, changes=changes):
                        response.write_text(json.dumps({**record, **changes}))
                        result = subprocess.run(command, cwd=directory, capture_output=True, text=True)
                        self.assertEqual(result.returncode, int(bool(different)), result.stderr)
                        self.assertEqual(json.loads(result.stdout), {"revision": REVISION, "different": different})
                if url == gitlab:
                    record[body_field] = data["description"].rstrip() + "\n\n> ✅ _Done by CodeMaster_"
                    self.assertEqual(metadata.compare(data, record)["different"], [body_field])
                    self.assertEqual(metadata.compare(data, record, proxy_footer=True)["different"], [])
                    record[body_field] += "\nAnother contributor's note"
                    self.assertEqual(metadata.compare(data, record, proxy_footer=True)["different"], [body_field])

    def test_compare_rejects_invalid_identity_revision_or_evidence(self):
        url = "https://git.example.test/n/p/-/merge_requests/2"
        data = dict(payload(), reviewUrl=url)
        record = dict(web_url=url, state="opened", sha=REVISION, title=data["title"], description=data["description"])
        for mismatch in ({"web_url": url + "3"}, {"sha": LATER}, {"state": "closed"},
                         {"diff_refs": {"head_sha": LATER}}, {"title": None}):
            with self.subTest(mismatch=mismatch), self.assertRaises(ValueError):
                metadata.compare(data, {**record, **mismatch})
        for mismatch in ({"revision": "abc"}, {"assessment": {}}, {"description": "Lost criteria"}):
            with self.subTest(mismatch=mismatch), self.assertRaises(ValueError):
                metadata.compare({**data, **mismatch}, record)

    def test_cli_refresh_and_check(self):
        data = payload()
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "metadata.json"
            source.write_text(json.dumps(data), encoding="utf-8")
            cli = [sys.executable, str(Path(metadata.__file__))]
            refreshed = subprocess.check_output([*cli, "refresh", "--input", str(source)], text=True)
            self.assertEqual(json.loads(refreshed)["description"], data["description"])
            checked = subprocess.check_output(
                [*cli, "check", "--input", str(source), "--expected-revision", REVISION], text=True
            )
            self.assertEqual(json.loads(checked)["revision"], REVISION)


if __name__ == "__main__":
    unittest.main()
