from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assistant import Assistant, Session


class HandoffCommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.local = Assistant()
        cls.ai = Assistant(cls.local.kb, mode="openai", model="gpt-6.1-terra", api_key="synthetic-test-key")

    def issue(self, requester="DEMO-EMP-001"):
        state = Session(requester=requester)
        self.local.respond("I can't log in to the workspace.", state)
        state.reported_attempts = ["User reports a fresh session still shows Unable to complete operation."]
        return state

    def direct_action(self, message, state):
        def voice(question, history, required_reply, action):
            if action == "generate_simulated_preview":
                self.assertIsNotNone(state.preview)  # Action must already be complete before wording.
            return required_reply, dict(api_calls=1, input_tokens=100, output_tokens=20, model_answer_status="accepted")
        with patch.object(self.ai, "_model_choice", side_effect=AssertionError("Control language must not call procedure selection")), patch.object(self.ai, "_conversation_reply", side_effect=voice) as wording:
            result = self.ai.respond(message, state)
        self.assertEqual(result["api_calls"], 1)
        self.assertGreater(result["estimated_cost_usd"], 0)
        wording.assert_called_once()
        return result

    def test_exact_reported_phrase_creates_draft_instead_of_suggesting_it(self):
        state = self.issue()
        with patch.object(self.ai.kb, "search", side_effect=AssertionError("Known issue needs no new search")):
            result = self.direct_action("ok let's hand it over to support", state)
        self.assertEqual(result["action"], "generate_simulated_preview")
        self.assertIn("draft is ready", result["text"])
        self.assertFalse(result["offered_escalation"])
        self.assertNotIn("Would you like", result["text"])
        self.assertEqual(result["preview"]["summary"], "I can't log in to the workspace.")
        self.assertEqual(result["preview"]["module"], "IAM")
        self.assertEqual(result["preview"]["conversation_message_count"], 4)

    def test_explicit_command_variants_skip_procedure_selection_and_confirmation_loop(self):
        for text in ["Let's escalate this", "Please pass this to support", "Go ahead and send this to support",
                     "Can you open a support ticket?", "I want to escalate this", "Please draft a ticket"]:
            with self.subTest(text=text):
                self.assertIsNotNone(self.direct_action(text, self.issue())["preview"])

    def test_negation_and_uncertainty_do_not_create_a_draft(self):
        for text in ["Don't hand it over to support", "Maybe let's send this to support later",
                     "If that fails, let's hand it over to support", "Let's escalate this, but not yet"]:
            with self.subTest(text=text):
                self.assertIsNone(self.direct_action(text, self.issue())["preview"])

    def test_handoff_question_explains_without_procedure_lookup_or_draft(self):
        result = self.direct_action("What happens when we hand it over to support?", self.issue())
        self.assertEqual(result["action"], "explain_handoff")
        self.assertIsNone(result["preview"])

    def test_missing_identity_is_collected_without_reconfirmation(self):
        state = self.issue(requester=None)
        result = self.direct_action("Let's hand it over to support", state)
        self.assertEqual(result["action"], "clarify_requester")
        result = self.direct_action("DEMO-EMP-005", state)
        self.assertEqual(result["action"], "generate_simulated_preview")
        self.assertEqual(result["preview"]["requester_id"], "DEMO-EMP-005")

    def test_missing_problem_is_collected_without_reconfirmation(self):
        state = Session(requester="DEMO-EMP-001")
        self.assertIsNone(self.direct_action("Please open a support ticket", state)["preview"])
        self.assertIsNone(self.direct_action("Yes please", state)["preview"])
        result = self.direct_action("I can't log in to the workspace", state)
        self.assertEqual(result["action"], "generate_simulated_preview")
        self.assertEqual(result["preview"]["module"], "IAM")

    def test_cancel_while_collecting_problem_does_not_create_ticket(self):
        state = Session(requester="DEMO-EMP-001")
        self.direct_action("Please open a support ticket", state)
        result = self.direct_action("No, don't do it", state)
        self.assertEqual(result["action"], "respect_decline")
        self.assertIsNone(state.preview)

    def test_repeated_handoff_command_reuses_draft(self):
        state = self.issue()
        first = self.direct_action("Let's hand it over to support", state)["preview"]
        second = self.direct_action("Please pass this to support", state)["preview"]
        self.assertEqual(first["preview_id"], second["preview_id"])
        self.assertFalse(second["submitted"])
        self.assertEqual(second["conversation_message_count"], 6)

    def test_still_not_working_keeps_known_issue_with_ai_wording(self):
        state = self.issue()
        state.clarification_pending = True
        with patch.object(self.ai, "_conversation_reply", return_value=("Sorry that didn’t help. Would you like me to draft a local support ticket?", {"api_calls": 1, "input_tokens": 100, "output_tokens": 20, "model_answer_status": "accepted"})):
            result = self.ai.respond("still not working", state)
        self.assertEqual(result["api_calls"], 1)
        self.assertEqual(result["action"], "offer_handoff")
        self.assertEqual(result["procedure_key"], "CF-KB-IAM-03#1")
        self.assertEqual(state.issue, "I can't log in to the workspace.")
