import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assistant import Assistant, Session
from ticket_view import transcript_text


class TranscriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Assistant()

    def draft(self, state):
        self.bot.respond("The background job has an expired credential fixture.", state)
        return self.bot.respond("Yes please.", state)

    def test_whole_chat_includes_confirmation_and_acknowledgment(self):
        state = Session(requester="DEMO-EMP-001", site="DEMO-SITE-A")
        self.bot.respond("I forgot my password", state)
        result = self.draft(state)
        transcript = result["preview"]["conversation"]
        self.assertEqual(len(transcript), 6)
        self.assertEqual(transcript, state.dialogue)
        self.assertEqual(transcript[-2]["content"], "Yes please.")
        self.assertIn("with our conversation attached", transcript[-1]["content"])
        self.assertEqual(transcript[0]["content"], "I forgot my password")
        self.assertNotIn("conversation", transcript[-1])

    def test_chat_is_not_silently_cut_at_40_messages(self):
        state = Session(requester="DEMO-EMP-001")
        for i in range(25):
            self.bot.respond(f"I forgot my password, question {i}", state)
        result = self.draft(state)
        self.assertEqual(len(result["preview"]["conversation"]), 54)
        self.assertIn("question 0", result["preview"]["conversation"][0]["content"])

    def test_sensitive_message_is_withheld_in_all_exports(self):
        state = Session(requester="DEMO-EMP-001")
        self.bot.respond("My password is NOT_A_REAL_SECRET", state)
        result = self.draft(state)
        dump = json.dumps(result["preview"]) + transcript_text(result["preview"])
        self.assertNotIn("NOT_A_REAL_SECRET", dump)
        self.assertIn("withheld", dump)

    def test_full_accepted_message_not_silently_truncated(self):
        state = Session(requester="DEMO-EMP-001")
        message = "I forgot my password. " + "A fictional detail. " * 350 + "END_OF_MESSAGE"
        self.bot.respond(message, state)
        result = self.draft(state)
        self.assertTrue(result["preview"]["conversation"][0]["content"].endswith("END_OF_MESSAGE"))

    def test_revision_retains_creation_and_full_conversation(self):
        state = Session(requester="DEMO-EMP-001", site="DEMO-SITE-A")
        old = self.draft(state)["preview"]
        revised = self.bot.respond("Correction: DEMO-SITE-B. Please revise the draft.", state)["preview"]
        self.assertEqual(old["created_at"], revised["created_at"])
        self.assertEqual(old["preview_id"], revised["preview_id"])
        self.assertEqual(revised["conversation"], state.dialogue)
        self.assertEqual(len(old["conversation"]), 4)
        self.assertEqual(len(revised["conversation"]), 6)

    def test_declined_handoff_has_no_ticket_or_export(self):
        state = Session(requester="DEMO-EMP-001")
        self.bot.respond("The job has an expired credential fixture", state)
        r = self.bot.respond("No thanks, do not prepare a ticket", state)
        self.assertIsNone(r["preview"])
        self.assertIsNone(state.preview)

    def test_thanks_after_creation_updates_transcript_without_losing_ticket(self):
        state = Session(requester="DEMO-EMP-001")
        old = self.draft(state)["preview"]
        self.bot.respond("Thanks!", state)
        self.assertEqual(state.preview["preview_id"], old["preview_id"])
        self.assertEqual(state.preview["conversation_message_count"], 6)
        self.assertEqual(state.preview["conversation"][-2]["content"], "Thanks!")


if __name__ == "__main__":
    unittest.main()
