import unittest
from unittest.mock import patch
from assistant import Assistant, Session

class ModuleIntakeTests(unittest.TestCase):
    def test_vague_module_request_uses_ai_for_wording_only(self):
        for question in ["Something looks wrong in billing. Can you help?", "I need help with scheduling", "Something is wrong in registration"]:
            with self.subTest(question=question):
                bot = Assistant(mode="openai", api_key="synthetic-not-a-real-key", model="gpt-6.1-terra")
                with patch.object(bot, "_model_choice", side_effect=AssertionError("Do not retrieve a procedure for vague intake")), patch.object(bot, "_conversation_reply", return_value=("Of course—what looks wrong in billing?", {"api_calls": 1, "input_tokens": 100, "output_tokens": 20, "model_answer_status": "accepted"})) as voice:
                    result = bot.respond(question, Session(requester="DEMO-EMP-001", site="DEMO-SITE-A"))
                self.assertEqual(result["action"], "clarify")
                self.assertEqual(result["api_calls"], 1)
                voice.assert_called_once()
                self.assertIn("what looks wrong", result["text"])
                self.assertIsNone(result["preview"])
