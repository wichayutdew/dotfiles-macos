import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reply_tone import check_reply


class ReplyToneTests(unittest.TestCase):
    def test_representative_replies_state_decision_and_reason(self):
        required = "Metadata calls bypass the time budget. Please apply the shared deadline to them too."
        optional = "Could we reuse the existing helper here?"
        completed = "The shared deadline now covers metadata calls. The executor test checks the 600-second budget."
        self.assertEqual(check_reply(required, "required-request"), [])
        self.assertEqual(check_reply(optional, "optional-suggestion"), [])
        self.assertEqual(check_reply(completed, "completed-fix"), [])
        self.assertLessEqual(len(required.split(". ")), 2)

    def test_required_request_rejects_bare_imperative_and_optional_wording(self):
        self.assertIn("bare imperative", check_reply("Enforce one deadline across all SQL calls.", "required-request"))
        self.assertIn("required request needs courteous please", check_reply("Enforce one deadline across all SQL calls.", "required-request"))
        self.assertIn("required request reads as optional", check_reply("Could we apply the shared deadline?", "required-request"))

    def test_optional_suggestion_stays_optional(self):
        self.assertIn("optional suggestion reads as required", check_reply("Please reuse the existing helper.", "optional-suggestion"))
        self.assertIn("optional suggestion needs optional wording", check_reply("Reuse the existing helper.", "optional-suggestion"))

    def test_completed_fix_avoids_requests_and_unsupported_verification(self):
        self.assertIn("completed fix reports the action instead of requesting it", check_reply("Please apply the deadline.", "completed-fix"))
        self.assertIn("verification claim needs evidence", check_reply("Verified.", "completed-fix"))
        self.assertIn("reply contains filler", check_reply("I think maybe the deadline now covers metadata calls.", "completed-fix"))
        self.assertIn("reply needs one or two sentences", check_reply("The deadline now covers metadata. The test checks it. A third sentence remains.", "required-request"))


if __name__ == "__main__":
    unittest.main()
