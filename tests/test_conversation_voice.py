import unittest
from unittest.mock import patch
from assistant import Assistant, Session

class ConversationVoiceTests(unittest.TestCase):
    def setUp(self):
        self.bot=Assistant(mode="openai",model="gpt-6.1-terra",api_key="synthetic-test-key")

    def test_fallback_preserves_question_and_reports_failure(self):
        with patch.object(self.bot,"_conversation_reply",side_effect=RuntimeError("do not expose me")):
            r=self.bot.respond("Something looks wrong in billing. Can you help?",Session())
        self.assertEqual(r["action"],"clarify")
        self.assertIsNone(r["preview"])
        self.assertEqual(r["model_error"],"model_request_failed")
        self.assertIsNone(r["estimated_cost_usd"])
        self.assertNotIn("expose",r["text"])

    def test_secret_refusal_never_calls_voice(self):
        with patch.object(self.bot,"_conversation_reply",side_effect=AssertionError("secret must remain local")) as voice:
            r=self.bot.respond("Can I share my password?",Session())
        voice.assert_not_called()
        self.assertEqual(r["api_calls"],0)

    def test_actual_ai_text_is_retained_in_transcript(self):
        state=Session()
        with patch.object(self.bot,"_conversation_reply",return_value=("Of course—what looks wrong in billing?",dict(api_calls=1,input_tokens=100,output_tokens=12,model_answer_status="accepted"))) as voice:
            r=self.bot.respond("Something looks wrong in billing. Can you help?",state)
        voice.assert_called_once()
        self.assertEqual(state.dialogue[-1]["content"],r["text"])
        self.assertEqual(r["grounding_mode"],"model_written_conversation")
        self.assertGreater(r["estimated_cost_usd"],0)
