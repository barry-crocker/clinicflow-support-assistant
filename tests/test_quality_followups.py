import unittest
from assistant import Assistant, Session

class QualityFollowupTests(unittest.TestCase):
    def setUp(self):
        self.bot=Assistant()
        self.s=Session(requester="DEMO-EMP-001",site="DEMO-SITE-A")
    def test_old_intake_draft_followup_keeps_procedure(self):
        self.bot.respond("The new intake question isn't on the form I started yesterday.",self.s)
        r=self.bot.respond("Do I have to delete the old one?",self.s)
        self.assertEqual(r["procedure_key"],"CF-KB-REG-01#1")
        self.assertIsNone(r["preview"])
    def test_long_thank_you_keeps_existing_draft(self):
        self.bot.respond("I need to correct a finalized document.",self.s)
        first=self.bot.respond("Please hand it over to support",self.s)["preview"]
        r=self.bot.respond("Thanks, that's all I needed.",self.s)
        self.assertEqual(r["action"],"acknowledge")
        self.assertEqual(self.s.preview["preview_id"],first["preview_id"])
        self.assertFalse(r["offered_escalation"])
    def test_natural_site_correction_revises_same_draft(self):
        self.bot.respond("The background job has an expired credential.",self.s)
        first=self.bot.respond("Please open a support ticket",self.s)["preview"]
        r=self.bot.respond("Actually this happened at DEMO-SITE-B, not A. Can you fix that on the same ticket?",self.s)
        self.assertEqual(r["action"],"revise_simulated_preview")
        self.assertEqual(r["preview"]["preview_id"],first["preview_id"])
        self.assertEqual(r["preview"]["site_id"],"DEMO-SITE-B")
    def test_success_without_thanks_closes(self):
        self.bot.respond("My report only shows one clinic.",self.s)
        r=self.bot.respond("Got it, both are there now.",self.s)
        self.assertEqual(r["action"],"acknowledge")
        self.assertFalse(r["offered_escalation"])
