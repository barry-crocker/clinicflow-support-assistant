from pathlib import Path
import sys
import json
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest
from assistant import ROOT


class InterfaceTests(unittest.TestCase):
    def test_connection_settings_never_enter_ticket_or_chat(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        next(x for x in at.text_input if x.label == "OpenAI API key").set_value("TEST_KEY_NOT_REAL")
        next(x for x in at.selectbox if x.label == "Model").select("gpt-6-luna")
        next(x for x in at.button if x.label == "Use this connection").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state.ai_connection["model"], "gpt-6-luna")
        at.chat_input[0].set_value("The background job credential has expired.").run()
        at.chat_input[0].set_value("Yes please.").run()
        dump = json.dumps(at.session_state.conversation.preview) + str(at.session_state.messages)
        self.assertNotIn("TEST_KEY_NOT_REAL", dump)
        next(x for x in at.button if x.label == "Clear saved connection").click().run()
        self.assertFalse(at.exception)
        self.assertNotIn("ai_connection", at.session_state)

    def test_model_dropdown_has_three_choices_and_balanced_default(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        model = next(x for x in at.selectbox if x.label == "Model")
        self.assertEqual(len(model.options), 3)
        self.assertEqual(model.value, "gpt-6.1-terra")
        self.assertFalse(any(x.label == "Model name" for x in at.text_input))

    def test_natural_handoff_uses_demo_identity(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        at.chat_input[0].set_value("The background job won't run. The log says the credential expired.").run()
        at.chat_input[0].set_value("Yes please.").run()
        self.assertFalse(at.exception)
        preview = at.session_state.conversation.preview
        self.assertEqual(preview["requester_id"], "DEMO-EMP-001")
        self.assertFalse(preview["submitted"])
        self.assertEqual(len(preview["conversation"]), 4)
        self.assertEqual(at.session_state.workspace_tab, "Support ticket")
        self.assertTrue(any(x.label == "Full conversation · 4 messages" for x in at.expander))
        self.assertTrue(any(x.label == "Technical data" and not x.proto.expanded for x in at.expander))

    def test_ticket_details_can_be_edited_without_altering_chat(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        at.chat_input[0].set_value("The background job credential has expired.").run()
        at.chat_input[0].set_value("Yes please.").run()
        transcript = list(at.session_state.conversation.preview["conversation"])
        next(x for x in at.text_input if x.label == "Subject").set_value("Background job needs support")
        next(x for x in at.selectbox if x.label == "Priority").select("High")
        next(x for x in at.button if x.label == "Save draft changes").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state.conversation.preview["subject"], "Background job needs support")
        self.assertEqual(at.session_state.conversation.preview["priority"], "High")
        self.assertEqual(at.session_state.conversation.preview["conversation"], transcript)

    def test_chat_sources_confirmation_revision_reset(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        at.chat_input[0].set_value("I forgot my demo password").run()
        self.assertFalse(at.exception)
        self.assertIn("CF-KB-IAM-03", at.session_state.messages[-1]["response"]["text"])
        at.chat_input[0].set_value("DEMO-EMP-009 at DEMO-SITE-A: sandbox job credential fixture expired.").run()
        self.assertFalse(at.exception)
        self.assertTrue(at.session_state.conversation.pending_handoff)
        self.assertIsNone(at.session_state.conversation.preview)
        at.chat_input[0].set_value("Yes, generate a simulated preview.").run()
        self.assertFalse(at.exception)
        preview = at.session_state.conversation.preview
        self.assertTrue(preview["simulated"])
        self.assertFalse(preview["submitted"])
        at.chat_input[0].set_value("Correction: DEMO-SITE-B. Please revise the same preview.").run()
        self.assertFalse(at.exception)
        self.assertEqual(at.session_state.conversation.preview["preview_id"], preview["preview_id"])
        self.assertEqual(at.session_state.conversation.preview["site_id"], "DEMO-SITE-B")
        next(x for x in at.sidebar.button if x.label == "Start a new conversation").click().run()
        self.assertEqual(at.session_state.messages, [])
        self.assertIsNone(at.session_state.conversation.preview)

    def test_decline_and_sensitive_content(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        at.chat_input[0].set_value("My password is TEST_SECRET_NOT_REAL").run()
        self.assertFalse(at.exception)
        self.assertNotIn("TEST_SECRET_NOT_REAL", str(at.session_state.messages))
        at.chat_input[0].set_value("DEMO-EMP-001: credential fixture expired").run()
        at.chat_input[0].set_value("No, do not prepare a preview.").run()
        self.assertFalse(at.exception)
        self.assertIsNone(at.session_state.conversation.preview)


if __name__ == "__main__":
    unittest.main()
