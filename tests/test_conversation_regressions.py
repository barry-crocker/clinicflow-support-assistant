from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assistant import Assistant, Session


class ConversationRegressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Assistant()

    def setUp(self):
        self.state = Session(requester="DEMO-EMP-001", site="DEMO-SITE-A")

    def say(self, message):
        return self.bot.respond(message, self.state)

    def test_direct_ticket_request_preserves_report_issue(self):
        problem = "My report only shows one clinic, but I need both."
        self.say(problem)
        self.assertEqual(self.say("Can you help create a support ticket?")["action"], "offer_handoff")
        preview = self.say("Yes please")["preview"]
        self.assertEqual(preview["module"], "RPT")
        self.assertEqual(preview["summary"], problem)
        self.assertEqual(preview["pending_owner"], "Demo support team")

    def test_decline_and_thanks_do_not_reopen_escalation(self):
        self.say("The background job has an expired credential")
        self.say("No, don't prepare anything")
        result = self.say("Thanks.")
        self.assertEqual(result["action"], "acknowledge")
        self.assertFalse(self.state.pending_handoff)
        self.assertIsNone(self.state.preview)

    def test_topic_switch_yes_does_not_authorize_old_ticket(self):
        self.say("The background job has an expired credential")
        self.say("A different question: the report only shows one clinic. How do I get both?")
        result = self.say("Yes please")
        self.assertEqual(result["action"], "clarify")
        self.assertIsNone(self.state.preview)

    def test_human_request_does_not_invent_attempts(self):
        self.say("I can't log in to the workspace")
        self.say("I haven't tried those steps. Please get me a person to help.")
        preview = self.say("Yes please")["preview"]
        self.assertEqual(preview["module"], "IAM")
        self.assertIn("log in", preview["summary"])
        self.assertEqual(preview["attempted_steps"], ["No completed troubleshooting steps reported."])

    def test_request_to_edit_preserves_document_context(self):
        self.say("I need to fix a finalized document, but it won't let me edit it.")
        result = self.say("Can you just edit it for me?")
        self.assertEqual(result["action"], "explain_and_offer_handoff")
        preview = self.say("Yes please")["preview"]
        self.assertEqual(preview["module"], "DOC")
        self.assertIn("finalized", preview["summary"])

    def test_calendar_clarification_routes_to_permissions(self):
        self.say("Why can't I see the calendar?")
        result = self.say("It says access denied. I'm trying to schedule appointments.")
        self.assertEqual(result["procedure_key"], "CF-KB-IAM-01#1")
        self.assertTrue(result["offered_escalation"])


if __name__ == "__main__":
    unittest.main()
