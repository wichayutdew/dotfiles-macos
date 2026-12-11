import unittest
from pathlib import Path

from requirement_trace import criteria, evaluate


PILLARS = Path(__file__).resolve().parents[1] / "generic" / "review-pillars.md"


def tracker(**overrides):
    base = {
        "kind": "jira",
        "accessible": True,
        "url": "https://agoda.atlassian.net/browse/ACTB-3196",
        "updatedAt": "2026-12-10T00:00:00Z",
        "acceptanceCriteria": ["Send the mapped campaign."],
        "embeddedAcceptanceCriteria": ["Send the mapped campaign."],
    }
    base.update(overrides)
    return base


def record(**overrides):
    base = {
        "tracker": tracker(),
        "mr": {"headSha": "abc", "headAt": "2026-12-11T00:00:00Z", "claims": [{"id": "c1", "text": "Send the mapped campaign."}]},
        "observations": [
            {"text": "Send the mapped campaign.", "id": "c1", "implementation": "Send the mapped campaign.", "mrText": "Send the mapped campaign.", "storyText": "Send the mapped campaign.", "evidence": "SearchPage.tsx:10@abc"},
        ],
    }
    base.update(overrides)
    return base


class RequirementTraceTests(unittest.TestCase):
    def test_jira_description_and_dedicated_field_dedup_and_other_tracker(self):
        self.assertEqual(criteria(tracker()), ["Send the mapped campaign."])
        result = evaluate(record())
        self.assertEqual([row["text"] for row in result["rows"] if row["origin"] == "tracker"], ["Send the mapped campaign."])
        self.assertTrue(all(row["status"] == "matched" for row in result["rows"]))
        other = record(tracker=tracker(kind="linear", url="https://tracker.example/story/1"))
        self.assertEqual(evaluate(other)["errors"], [])
        hidden = record(tracker={"kind": "jira", "accessible": False, "url": "https://agoda.atlassian.net/browse/ACTB-3196"}, requirementsPass=True)
        blocked = evaluate(hidden)
        self.assertIn("unverified", blocked["boundary"])
        self.assertFalse(blocked["requirementsPass"])
        self.assertTrue(blocked["errors"])

    def test_discrepancy_classes_chronology_and_optional_work(self):
        impl_mr = record()
        impl_mr["observations"] = [
            {"text": "Send the mapped campaign.", "implementation": "Forward the raw suffix.", "mrText": "Forward the raw suffix.", "evidence": "SearchPage.tsx:12@abc"},
            {"id": "c1", "implementation": "Forward the raw suffix.", "mrText": "Forward the raw suffix.", "storyText": "Send the mapped campaign.", "evidence": "SearchPage.tsx:12@abc"},
        ]
        impl_mr["mr"]["claims"] = [{"id": "c1", "text": "Forward the raw suffix."}]
        classes = set(evaluate(impl_mr)["discrepancies"])
        self.assertIn("implementation-vs-story", classes)
        self.assertIn("mr-description-vs-story", classes)
        story_match = record()
        story_match["mr"]["claims"] = [{"id": "c1", "text": "Forward the raw suffix."}]
        story_match["observations"] = [
            {"text": "Send the mapped campaign.", "implementation": "Send the mapped campaign.", "mrText": "Forward the raw suffix.", "evidence": "SearchPage.tsx:12@abc"},
            {"id": "c1", "implementation": "Send the mapped campaign.", "mrText": "Forward the raw suffix.", "storyText": "Send the mapped campaign.", "evidence": "SearchPage.tsx:12@abc"},
        ]
        self.assertIn("implementation-vs-mr", evaluate(story_match)["discrepancies"])
        later = record(tracker=tracker(updatedAt="2026-12-12T00:00:00Z"))
        self.assertIn("updated after", evaluate(later)["chronology"])
        extra = record(extraImplementation=[{"text": "Rename a local helper.", "evidence": "Helper.tsx:4@abc"}], optionalStoryWork=[{"text": "Also refresh the unrelated banner."}])
        origins = {row["origin"] for row in evaluate(extra)["rows"]}
        self.assertEqual(origins, {"tracker", "mr", "extra", "optional-story"})
        self.assertEqual(evaluate(extra)["errors"], [])

    def test_standalone_mr_stays_reviewable_and_publication_gate_remains(self):
        alone = evaluate({"tracker": None, "mr": {"headSha": "abc", "headAt": "2026-12-11T00:00:00Z", "claims": []}, "inventedStory": True})
        self.assertIn("no associated tracker", alone["boundary"])
        self.assertFalse(alone["requirementsPass"])
        self.assertTrue(alone["errors"])
        text = PILLARS.read_text()
        self.assertIn("This skill never approves, merges, or resolves the MR.", text)
        self.assertIn("Publication posts only comments a human has approved.", text)


if __name__ == "__main__":
    unittest.main()
