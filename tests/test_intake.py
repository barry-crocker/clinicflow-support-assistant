from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assistant import Assistant, Session


class IntakeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Assistant()

    def test_general_openers_are_welcoming_not_escalations(self):
        for message in ["I need some help with the software", "Hi", "Hello there!", "Can you help me?",
                        "I'm having trouble with ClinicFlow.", "I don't know where to start.", "I'm stuck."]:
            with self.subTest(message=message):
                state = Session()
                result = self.bot.respond(message, state)
                self.assertEqual(result["action"], "clarify")
                self.assertIn("What are you trying to do?", result["text"])
                self.assertFalse(result["offered_escalation"])
                self.assertEqual(result["api_calls"], 0)
                self.assertIsNone(state.preview)

    def test_details_after_opener_reach_the_correct_guide(self):
        state = Session()
        self.bot.respond("I need some help with the software", state)
        result = self.bot.respond("My report only shows one clinic, but I need both.", state)
        self.assertEqual(result["procedure_key"], "CF-KB-RPT-01#2")
        self.assertEqual(state.issue, "My report only shows one clinic, but I need both.")

    def test_ai_mode_keeps_intake_action_with_model_wording(self):
        bot = Assistant(self.bot.kb, mode="openai", model="gpt-6.1-terra", api_key="synthetic-test-key")
        with patch.object(bot, "_model_choice", side_effect=AssertionError("No procedure lookup for intake")), patch.object(bot, "_conversation_reply", return_value=("Sure—what are you trying to do?", {"api_calls": 1, "input_tokens": 100, "output_tokens": 20, "model_answer_status": "accepted"})):
            result = bot.respond("I need some help with the software", Session())
        self.assertEqual(result["action"], "clarify")
        self.assertFalse(result["offered_escalation"])
        self.assertEqual(result["api_calls"], 1)

    def test_handoff_keeps_actual_problem_and_entire_chat(self):
        state = Session(requester="DEMO-EMP-001")
        self.bot.respond("I need some help with the software", state)
        self.bot.respond("My report only shows one clinic, but I need both.", state)
        self.bot.respond("Can you get me a person to help?", state)
        result = self.bot.respond("Yes please", state)
        ticket = result["preview"]
        self.assertEqual(ticket["module"], "RPT")
        self.assertIn("report", ticket["summary"])
        self.assertEqual(ticket["conversation"][0]["content"], "I need some help with the software")
        self.assertEqual(ticket["conversation_message_count"], 8)

    def test_specific_unknown_question_still_escalates(self):
        state = Session()
        result = self.bot.respond("How do I connect an inventory scanner?", state)
        self.assertEqual(result["action"], "acknowledge_unknown_offer_handoff")

    def test_low_similarity_first_asks_for_details(self):
        state = Session()
        result = self.bot.respond("The thing on the other screen is behaving strangely", state)
        self.assertEqual(result["action"], "clarify")
        self.assertFalse(result["offered_escalation"])


if __name__ == "__main__":
    unittest.main()
