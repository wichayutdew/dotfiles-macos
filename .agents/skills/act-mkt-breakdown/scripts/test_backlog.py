import copy
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("backlog", ROOT / "backlog.py")
backlog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(backlog)


class BacklogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.install = self.root / "standalone skill"
        shutil.copytree(ROOT, self.install)
        self.draft = json.loads((ROOT / "fixtures/backlog.json").read_text())
        self.draft_path = self.root / "draft.json"
        self.journal = self.root / "journal.json"
        self.remote = self.root / "fixture-tracker.json"
        self.write(self.draft_path, self.draft)

    def write(self, path, value):
        path.write_text(json.dumps(value))

    def cli(self, command, *args, code=0):
        argv = [sys.executable, str(self.install / "backlog.py"), command, "--draft", str(self.draft_path)]
        if command not in ("validate", "render", "lint", "propose"):
            argv += ["--journal", str(self.journal)]
        result = subprocess.run(argv + list(args), cwd="/", capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result

    def prepare(self):
        approval = self.root / "approval.json"
        self.write(approval, {"decision": "approved-create", "draftDigest": backlog.digest(self.draft), "evidence": "Fixture user approved this exact proposal in DEMO."})
        return self.cli("prepare", "--approval", str(approval))

    def run_adapter(self, limit=20, code=0):
        return self.cli("run", "--adapter-json", json.dumps([sys.executable, str(self.install / "fixtures/tracker_adapter.py"), str(self.remote)]), "--limit", str(limit), code=code)

    def receipt(self, request, **values):
        response = {"operationKey": request["operationKey"], "requestDigest": request["requestDigest"], "phase": "readback", "evidence": {"reference": "fixture-readback.json", "observedAt": "2026-12-01T13:00:00Z"}, **values}
        path = self.root / "receipt.json"
        self.write(path, response)
        return path

    def test_render_and_validate_in_isolated_install(self):
        info = json.loads(self.cli("validate").stdout)
        self.assertEqual(info["storyOrder"], ["S1", "S2"])
        result = self.cli("render").stdout
        self.assertIn(info["draftDigest"], result)
        self.assertIn("S1 blocks S2", result)
        self.assertEqual(result.count("## Things to do"), 2)
        self.assertIn('"project": "DEMO"', result)

    def test_proposal_matches_reviewed_markdown_and_preserves_edits(self):
        proposal = json.loads(self.cli("propose").stdout)
        output = Path(proposal["output"])
        self.assertEqual(output.read_text(), self.cli("render").stdout)
        self.assertEqual(proposal["warnings"], json.loads(self.cli("lint").stdout)["warnings"])
        self.assertEqual(proposal["draftDigest"], backlog.digest(self.draft))
        self.assertEqual(proposal, json.loads(self.cli("propose").stdout))
        output.write_text("User added a timezone criterion.")
        self.assertIn("preserve its edits", self.cli("propose", code=2).stderr)
        self.assertEqual(output.read_text(), "User added a timezone criterion.")
        approval = self.root / "approval.json"
        self.write(approval, {"decision": "approved-create", "draftDigest": proposal["draftDigest"], "evidence": "Original proposal"})
        rejected = self.cli("prepare", "--approval", str(approval), "--proposal", str(output), code=2)
        self.assertIn("reviewed Markdown differs", rejected.stderr)
        self.assertFalse(self.journal.exists())
        self.draft["stories"][0]["sections"]["Acceptance criteria"].append("Display the timezone in the deadline.")
        self.write(self.draft_path, self.draft)
        revised = json.loads(self.cli("propose").stdout)
        self.assertNotEqual(revised["output"], proposal["output"])
        self.assertIn("Display the timezone", Path(revised["output"]).read_text())
        self.cli("prepare", "--approval", str(approval), "--proposal", revised["output"], code=2)
        self.assertFalse(self.journal.exists())
        self.write(approval, {"decision": "approved-create", "draftDigest": revised["draftDigest"], "evidence": "Revised proposal"})
        self.cli("prepare", "--approval", str(approval), "--proposal", revised["output"])
        self.assertFalse(self.remote.exists())

    def test_invalid_proposal_never_writes_output(self):
        output = self.root / "proposal.md"
        story = self.concise_story()
        story["sections"]["Scope / goal"] = story["sections"]["Acceptance criteria"][:1]
        self.write(self.draft_path, self.draft)
        result = self.cli("propose", "--output", str(output), code=2)
        self.assertEqual(json.loads(result.stdout), json.loads(self.cli("lint", code=2).stdout))
        self.assertFalse(output.exists())
        output.write_text("Human-edited proposal")
        del self.draft["sourceReport"]
        self.write(self.draft_path, self.draft)
        self.cli("propose", "--output", str(output), code=2)
        self.assertEqual(output.read_text(), "Human-edited proposal")

    def jira_draft(self, criteria_field=None):
        self.draft["schemaVersion"] = 2
        self.draft["destination"]["tracker"] = "jira"
        self.draft["hierarchy"]["acceptanceCriteriaField"] = criteria_field
        for story in self.draft["stories"]:
            service, change = story["title"].split("]", 1)
            story["title"] = f"{service}] {change}"
            old_sections = story["sections"]
            story["sections"] = {
                "Repositories": [f"https://git.example.org/activities/{service[1:]}.git"],
                "Problem(s) / Goal(s)": old_sections["Scope / goal"],
                "Benefit(s)": ["Travelers can see when cancellation is available."],
                "Acceptance criteria(s)": old_sections["Acceptance criteria"],
            }
        self.write(self.draft_path, self.draft)

    def test_jira_story_description_matches_approved_render_and_tracker_payload(self):
        self.jira_draft()
        description = (
            "https://git.example.org/activities/activity-search.git\n\n"
            "# Problem(s) / Goal(s)\n\nReturn the existing cancellation deadline with each offer.\n\n"
            "# Benefit(s)\n\nTravelers can see when cancellation is available.\n\n"
            "# Acceptance criteria(s)\n\n" + backlog.bullets(self.draft["stories"][0]["sections"]["Acceptance criteria(s)"])
        )
        self.assertIn(description, self.cli("render").stdout)
        self.prepare()
        self.run_adapter()
        objects = [value["observed"] for value in json.loads(self.remote.read_text())["objects"].values()]
        story = next(value for value in objects if value.get("title", "").startswith("[activity-search] "))
        self.assertEqual(story["fields"], {"description": description})

    def test_jira_criteria_appear_once_in_the_approved_dedicated_field(self):
        field = "customfield_10096"
        self.jira_draft(field)
        criterion = "A rendered arrival preserves the cross-sell source platform."
        self.draft["stories"][0]["sections"]["Acceptance criteria(s)"] = [criterion]
        self.write(self.draft_path, self.draft)
        proposal = json.loads(self.cli("propose").stdout)
        reviewed = Path(proposal["output"]).read_text()
        self.assertEqual(reviewed.count(criterion), 1)
        self.assertIn(f"### Acceptance criteria → `{field}`\n\n- {criterion}", reviewed)
        approval = self.root / "approval.json"
        self.write(approval, {"decision": "approved-create", "draftDigest": proposal["draftDigest"], "evidence": "Fixture user approved the mapped Jira fields."})
        self.cli("prepare", "--approval", str(approval), "--proposal", proposal["output"])
        self.run_adapter()
        objects = [value["observed"] for value in json.loads(self.remote.read_text())["objects"].values()]
        story = next(value for value in objects if value.get("title", "").startswith("[activity-search] "))
        self.assertIn(story["fields"]["description"], reviewed)
        self.assertNotIn(criterion, story["fields"]["description"])
        self.assertEqual(story["fields"][field], f"- {criterion}")
        epic = next(value for value in objects if value.get("title") == self.draft["epic"]["title"])
        self.assertNotIn(field, epic["fields"])

    def test_schema_titles_sections_ids_paths_and_cycles(self):
        cases = []
        invalid = copy.deepcopy(self.draft)
        invalid["stories"][0]["title"] = "[api]one two three four five six seven eight nine ten eleven"
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["stories"][0]["sections"]["Extra"] = ["Unexpected"]
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["stories"][1]["id"] = "S1"
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["epic"]["paths"][0]["stories"] = ["S99"]
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        del invalid["epic"]["paths"][0]["check"]
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["dependencies"].append({"prerequisite": "S2", "dependent": "S1", "condition": "cycle"})
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["dependencies"][0]["prerequisite"] = "S99"
        cases.append(invalid)
        invalid = copy.deepcopy(self.draft)
        invalid["stories"][0]["sections"]["Scope / goal"] = ["Needs {{S2.id}}"]
        cases.append(invalid)
        for invalid in cases:
            with self.subTest(draft=invalid):
                with self.assertRaises(backlog.Invalid):
                    backlog.validate(invalid)

    def test_exact_approval_and_destination_are_required(self):
        approval = self.root / "approval.json"
        self.write(approval, {"decision": "approved-create", "draftDigest": "wrong", "evidence": "Approved"})
        self.cli("prepare", "--approval", str(approval), code=2)
        self.assertFalse(self.journal.exists())
        self.prepare()
        self.draft["destination"]["project"] = "OTHER"
        self.write(self.draft_path, self.draft)
        self.assertIn("draft changed", self.cli("next", code=2).stderr)

    def test_unresolved_questions_and_existing_journal_block_prepare(self):
        self.prepare()
        approval = self.root / "approval.json"
        self.assertIn("journal exists", self.cli("prepare", "--approval", str(approval), code=2).stderr)
        self.journal.unlink()
        self.draft["questions"] = ["Which project?"]
        self.write(self.draft_path, self.draft)
        self.assertIn("unresolved questions", self.cli("prepare", "--approval", str(approval), code=2).stderr)

    def test_partial_run_resumes_and_resolves_native_ids(self):
        self.prepare()
        self.run_adapter(limit=2, code=3)
        journal = json.loads(self.journal.read_text())
        self.assertEqual(journal["actions"]["item:S1"]["state"], "confirmed")
        self.assertEqual(journal["actions"]["item:S2"]["state"], "pending")
        self.run_adapter()
        self.run_adapter()
        state = json.loads(self.remote.read_text())
        self.assertEqual(sum(call["operation"] == "create" for call in state["calls"]), 4)
        story = next(value["observed"] for value in state["objects"].values() if value["observed"].get("title", "").startswith("[activities-web]"))
        self.assertIn("FIXTURE-2", story["fields"]["description"])
        self.assertEqual(story["parent"], {"field": "parent", "id": "FIXTURE-1"})

    def test_failed_create_response_uses_readback_without_duplicates(self):
        self.prepare()
        self.write(self.remote, {"objects": {}, "calls": [], "mode": "fail-after-create", "modeAction": "item:S1"})
        self.run_adapter()
        calls = json.loads(self.remote.read_text())["calls"]
        self.assertEqual(sum(call == {"operation": "create", "actionId": "item:S1"} for call in calls), 1)

    def test_reverse_native_link_blocks_without_reversal_or_duplicate(self):
        self.prepare()
        self.write(self.remote, {"objects": {}, "calls": [], "mode": "reverse", "modeAction": "link:S1:S2"})
        self.run_adapter(code=3)
        self.run_adapter(code=3)
        journal = json.loads(self.journal.read_text())
        self.assertEqual(journal["actions"]["link:S1:S2"]["state"], "reverse")
        self.assertEqual(sum(call["operation"] == "create" for call in json.loads(self.remote.read_text())["calls"]), 3)

    def test_readback_mismatch_does_not_confirm_same_title_or_invent_success(self):
        self.prepare()
        request = json.loads(self.cli("next").stdout)["request"]
        same_title = {**request["expected"], "identity": {"field": "labels", "value": "different-operation"}}
        path = self.receipt(request, status="found", observed=same_title, remote={"id": "EXISTING-1", "url": "https://fixture.invalid/EXISTING-1"})
        self.cli("receipt", "--action", "item:E", "--request-digest", request["requestDigest"], "--file", str(path), code=2)
        self.assertEqual(json.loads(self.journal.read_text())["actions"]["item:E"]["state"], "pending")
        self.write(self.remote, {"objects": {}, "calls": [], "mode": "wrong-content", "modeAction": "item:E"})
        self.run_adapter(code=2)
        self.assertEqual(json.loads(self.journal.read_text())["actions"]["item:E"]["state"], "uncertain")
        self.run_adapter(code=2)
        self.assertEqual(sum(call["operation"] == "create" for call in json.loads(self.remote.read_text())["calls"]), 1)

    def test_found_receipt_cannot_hide_reversed_native_endpoints(self):
        self.prepare()
        self.run_adapter(limit=3, code=3)
        request = json.loads(self.cli("next").stdout)["request"]
        observed = {**request["expected"], "prerequisite": request["expected"]["dependent"], "dependent": request["expected"]["prerequisite"]}
        path = self.receipt(request, status="found", observed=observed, remote={"id": "LINK-1", "url": "https://fixture.invalid/LINK-1"})
        self.cli("receipt", "--action", "link:S1:S2", "--request-digest", request["requestDigest"], "--file", str(path), code=2)
        self.assertEqual(json.loads(self.journal.read_text())["actions"]["link:S1:S2"]["state"], "pending")

    def test_native_mcp_receipts_crash_checkpoint_and_unknown_probe(self):
        self.prepare()
        request = json.loads(self.cli("next").stdout)["request"]
        args = ("--action", "item:E", "--request-digest", request["requestDigest"])
        self.cli("begin", *args, code=2)
        path = self.receipt(request, status="absent", complete=True, retrySafe=False)
        self.cli("receipt", *args, "--file", str(path), code=2)
        path = self.receipt(request, status="absent", complete=True, retrySafe=True)
        self.cli("receipt", *args, "--file", str(path))
        begun = json.loads(self.cli("begin", *args).stdout)
        self.cli("begin", *args, code=2)
        self.cli("receipt", *args, "--file", str(path), code=2)
        request = begun["request"]
        args = ("--action", "item:E", "--request-digest", request["requestDigest"])
        self.cli("receipt", *args, "--file", str(path), code=2)
        self.write(self.remote, {"objects": {}, "calls": [], "mode": "unknown"})
        self.run_adapter(code=3)
        self.assertFalse(any(call["operation"] == "create" for call in json.loads(self.remote.read_text())["calls"]))
        path = self.receipt(request, status="found", observed=request["expected"], remote={"id": "DEMO-1", "url": "https://fixture.invalid/DEMO-1"})
        self.cli("receipt", "--action", "item:E", "--request-digest", "stale", "--file", str(path), code=2)
        self.cli("receipt", *args, "--file", str(path))
        self.assertEqual(json.loads(self.cli("next").stdout)["request"]["expected"]["parent"]["id"], "DEMO-1")

    def test_dedicated_acceptance_field_and_approved_reference_fallback(self):
        self.draft["hierarchy"]["acceptanceCriteriaField"] = "custom_acceptance"
        self.draft["relationship"] = {"representation": "reference", "field": "description", "heading": "Blocked by"}
        self.write(self.draft_path, self.draft)
        self.prepare()
        self.run_adapter()
        objects = [value["observed"] for value in json.loads(self.remote.read_text())["objects"].values()]
        story = next(value for value in objects if value.get("title", "").startswith("[activity-search]"))
        self.assertIn("custom_acceptance", story["fields"])
        self.assertNotIn("## Acceptance criteria", story["fields"]["description"])
        relation = next(value for value in objects if value["kind"] == "relationship")
        self.assertEqual((relation["prerequisite"], relation["dependent"]), ("FIXTURE-2", "FIXTURE-3"))
        self.assertEqual(relation["heading"], "Blocked by")


    def concise_story(self, story_id="S1"):
        story = next(item for item in self.draft["stories"] if item["id"] == story_id)
        story["sections"]["Acceptance criteria"] = [
            "Request a refundable offer and confirm the known deadline is present.",
            "Request a non-refundable offer and confirm the card says it cannot be cancelled.",
            "Request an offer with no deadline and confirm the card shows that gap.",
        ]
        return story

    def test_lint_warns_on_long_prose_and_accepts_concise_and_detail(self):
        self.write(self.draft_path, self.draft)
        warned = json.loads(self.cli("lint").stdout)
        self.assertTrue(any("usually 3-5" in item for item in warned["warnings"]))
        self.assertEqual(warned["errors"], [])
        self.cli("validate")
        self.concise_story()
        self.write(self.draft_path, self.draft)
        concise = json.loads(self.cli("lint").stdout)
        self.assertFalse(any(item.startswith("S1:") and "usually 3-5" in item for item in concise["warnings"]))
        story = self.concise_story()
        story["sections"]["Scope / goal"] = ["Return the deadline. Also explain the history of the investigation and repeat the implementation advice for every reader who opens the story."]
        story["metadata"] = {"presentation": "detail"}
        self.write(self.draft_path, self.draft)
        detailed = json.loads(self.cli("lint").stdout)
        self.assertFalse(any("one sentence" in item for item in detailed["warnings"]))
        self.cli("validate")

    def test_lint_fails_duplicated_acceptance_criteria_and_warns_for_missing_flow(self):
        story = self.concise_story()
        story["sections"]["Scope / goal"] = ["Request a refundable offer and confirm the known deadline is present."]
        self.write(self.draft_path, self.draft)
        failed = json.loads(self.cli("lint", code=2).stdout)
        self.assertTrue(any("repeated" in item for item in failed["errors"]))
        story = self.concise_story("S1")
        story["sections"]["Scope / goal"] = ["Return the cancellation deadline with each offer."]
        other = self.concise_story("S2")
        story["sections"]["Repositories"] = ["activity-search", "activities-web"]
        other["sections"]["Repositories"] = ["activities-web"]
        self.write(self.draft_path, self.draft)
        missing = json.loads(self.cli("lint").stdout)
        self.assertTrue(any("compact flow" in item for item in missing["warnings"]))
        story["sections"]["Things to do"].append("Flow: search returns the deadline, then web renders it. 1. Search. 2. Render.")
        self.write(self.draft_path, self.draft)
        covered = json.loads(self.cli("lint").stdout)
        self.assertFalse(any("compact flow" in item and item.startswith("S1:") for item in covered["warnings"]))
        self.assertFalse(any("compact flow" in item and item.startswith("S2:") for item in covered["warnings"]))


if __name__ == "__main__":
    unittest.main()
