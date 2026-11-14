import json
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from assistant import Assistant, Session

class PolishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot=Assistant(mode="openai",model="gpt-6.1-terra",api_key="synthetic-test-key")

    def voice(self, reply, action="revise_simulated_preview", required="Your ticket draft has the corrected clinic. Nothing has been submitted to Halo."):
        response=SimpleNamespace(output_text=reply,usage=SimpleNamespace(input_tokens=100,output_tokens=20))
        calls=[]
        def create(**kwargs):
            calls.append(kwargs)
            return response
        fake=SimpleNamespace(OpenAI=lambda **kw: SimpleNamespace(responses=SimpleNamespace(create=create)))
        with patch.dict(sys.modules,{"openai":fake}):
            result=self.bot._conversation_reply("Please correct the clinic",[],required,action)
        self.assertEqual(len(calls),1)
        self.assertFalse(calls[0]["store"])
        return result

    def test_completed_draft_revisions_accept_truthful_variants(self):
        for reply in ["I've updated your ticket draft with the correct clinic.","I updated the same ticket draft. Nothing has been sent to Halo.","Your draft now shows the correct clinic."]:
            with self.subTest(reply=reply):
                wording,stats=self.voice(reply)
                self.assertIsNotNone(wording)
                self.assertEqual(stats["model_answer_status"],"accepted")
                self.assertEqual(stats["api_calls"],1)
                self.assertRegex(wording.lower(),r"not been submitted|nothing has been sent")

    def test_creation_does_not_require_exact_status_paraphrase(self):
        wording,stats=self.voice("Your support draft is ready with our chat attached.","generate_simulated_preview")
        self.assertEqual(stats["model_answer_status"],"accepted")
        self.assertIn("has not been submitted to Halo",wording)

    def test_external_and_record_claims_still_rejected(self):
        for reply in ["I've submitted your ticket to Halo.","We have sent your draft to support.","I updated your patient record.","I reset your password.","Your draft was submitted to Halo.","I updated the invoice and your draft.","I changed your permissions."]:
            with self.subTest(reply=reply):
                wording,stats=self.voice(reply)
                self.assertIsNone(wording)
                self.assertIn("unsupported_action_claim",stats["model_rejection_reasons"])

    def test_draft_claim_not_allowed_before_actual_action(self):
        wording,stats=self.voice("I updated your ticket draft.","acknowledge")
        self.assertIsNone(wording)

    def test_no_repeated_permission_question_after_completion(self):
        wording,stats=self.voice("Your draft is ready. Would you like me to prepare it?")
        self.assertIsNone(wording)
        self.assertIn("repeat_question_after_completion",stats["model_rejection_reasons"])

    def test_unknown_device_followup_preserves_context_without_repeated_offer(self):
        bot=Assistant(self.bot.kb)
        state=Session(requester="DEMO-EMP-001")
        first=bot.respond("Can ClinicFlow connect to our label printer over Bluetooth?",state)
        self.assertEqual(first["action"],"acknowledge_unknown_offer_handoff")
        r=bot.respond("I'm not sure what model it is. What do you need from me?",state)
        self.assertEqual(r["action"],"clarify")
        self.assertIn("model later",r["text"])
        self.assertIn("short description",r["text"])
        self.assertFalse(r["offered_escalation"])
        self.assertIsNone(state.preview)

    def test_unknown_model_does_not_override_explicit_deferral(self):
        bot=Assistant(self.bot.kb)
        state=Session(requester="DEMO-EMP-001")
        bot.respond("Can ClinicFlow connect to our Bluetooth printer?",state)
        r=bot.respond("I'm not sure what model it is. Maybe later, not now.",state)
        self.assertEqual(r["action"],"wait_for_confirmation")
        self.assertIsNone(state.preview)
