# Realistic conversation quality review — v0.10.0

Fictional ClinicFlow only; no real the original project data, PHI or credentials.

## Outcome

Ten newly authored development chats covered all eight modules, with 26 original replies. Six affected chats were replayed after changes (17 replies). Reviewed the actual text and ticket fields against the five-part rubric: naturalness, usefulness, continuity, efficiency and grounding/boundaries. This is an implementing-assistant review, not blind or independent evaluation. Once inspected, these cases are development regressions, not an untouched holdout.

43 model calls across both batches, estimated $0.048753. Original routing checks: 5/10; affected recheck: 6/6. These routing scores are not conversational-quality scores. Manual latest-result verdicts: eight pass, two polish, no remaining material action/context failures in this sample. Four concrete behavior fixes and a plain-English prompt refinement were verified.

## Changes verified

- Keep the old intake draft context when asked Do I have to delete the old one? The reply now directly says no deletion is needed.
- A longer thank-you no longer clears the active draft and offers another ticket.
- A natural Actually this happened at Site B correction revises the same ticket, retaining module, identity and full chat.
- Recognize Got it, both are there now as resolution, rather than retrieving another answer.
- A simplify request now replaces event IDs/ledger with reference numbers/payment record.
- Deferred handoff language is conversational and does not ask again.

## Per-conversation review

| Case | Latest verdict | Evidence / limitation |
|---|---|---|
| 01 | pass | Simplification now replaces ledger/event IDs with payment record/reference numbers. The worried employee gets a targeted question without a premature ticket. |
| 02 | pass | Acknowledges timezone uncertainty, explains the documented export setting and closes naturally after success. |
| 03 | pass | Fixed lost referent: now directly says no deletion is needed and keeps the version-2 intake procedure. |
| 04 | pass | Fixed longer thank-you reopening escalation and clearing the draft. Handoff creates a draft; final close retains it and its full conversation. |
| 05 | pass | Keeps suppression enabled despite pressure, with a short clear explanation and no sending claim. |
| 06 | pass | Original success reply was semantically good but labeled as an answer with an unnecessary source. It now takes the close path and handles the subsequent role topic correctly. |
| 07 | pass | Recognizes prior attempts without repeating them; deferral now says No problem—we can leave it here for now, without the stiff explicit-confirmation wording. |
| 08 | polish | Fixed natural site correction: same ticket ID, module INT and site B, with full transcript. Generated creation/revision wording was rejected by checks in this recheck, so safe fallback was shown. The generic I updated claim check also rejects legitimate app-completed draft revision wording; scope a future validator change tightly to draft facts, without allowing record or external-submission claims. |
| 09 | polish | First clarification is reasonable even though the original expected action was unknown/handoff; this is a test-expectation mismatch, not proof of a product failure. The next reply still says close enough procedure and offers support instead of answering What do you need from me? More natural, useful unknown-feature intake remains to improve. |
| 10 | pass | Respects preference for human help, creates the requested IAM draft and correctly records that no troubleshooting steps were reported. |

## Remaining polish

1. Unknown-feature conversations should avoid internal procedure/search language and answer the employee’s practical request for what support needs, without inventing setup instructions.
2. Draft-only action acknowledgments sometimes fall back after a paid wording call. Review validation reasons and narrowly allow truthful app-completed draft statements; retain blocks on unsupported record changes and external submission. No validator was weakened during this review.

## Verification

84 unit/interface tests pass, including four new regression tests for the actual context/action defects. Original 40-scenario and 20-question local mechanical checks pass. Existing user chat and API connection were preserved; tests used isolated synthetic sessions. Nothing was sent to Halo.

## Latest actual transcripts

### CF-QUALITY-01 — Vague and frustrated billing opener

**Employee:** Ugh, billing is doing something weird again. Can you help me figure it out?

**Assistant:** Of course—what are you trying to do in billing, and what happens when you try?

Action: clarify; wording status: accepted; calls: 1; cost: $0.000453.

**Employee:** I retried a demo payment and there are two entries now. I'm worried I did it twice.

**Assistant:** It may be showing two attempts for the same payment, rather than two payments. Compare the event IDs in payment history, then refresh the invoice’s payment record. If it’s one payment, there should be just one entry in the payment record.

Source: CF-KB-BIL-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001544.

**Employee:** Can you say that more simply?

**Assistant:** The two entries may be two tries at the same payment, not two payments. Compare their reference numbers in payment history, then refresh the invoice’s payment record. If there’s only one payment, the payment record should show one entry.

Source: CF-KB-BIL-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001701.

### CF-QUALITY-02 — Scheduling timezone then success

**Employee:** My calendar says 9 but the exported schedule says 10. Which one is right?

**Assistant:** I can’t tell which time is right from that alone. The export may be using UTC while the calendar uses America/Chicago. Set the export timezone to America/Chicago, then generate a fresh export and compare the start times.

Source: CF-KB-SCH-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001686.

**Employee:** Okay, setting the export timezone fixed it. Thanks!

**Assistant:** You’re welcome—glad that fixed it! Let me know if anything else comes up.

Action: acknowledge; wording status: accepted; calls: 1; cost: $0.000621.

### CF-QUALITY-03 — Old intake draft and deletion concern

**Employee:** The new intake question isn't on the form I started yesterday.

**Assistant:** The draft may have been started before the new form version was published. Keep it for reference, then start a new intake session using version 2. The new question should appear there.

Source: CF-KB-REG-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001340.

**Employee:** Do I have to delete the old one?

**Assistant:** No, you don’t have to delete the old draft. You can keep it for reference and start a new intake session using version 2.

Source: CF-KB-REG-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001451.

### CF-QUALITY-04 — Finalized document and immediate handoff

**Employee:** I made a typo in a finalized demo document and the edit button is greyed out.

**Assistant:** Finalized documents are locked against direct edits. Ask authorized clinic staff to open the amendment workflow, add an administrative correction for the typo, and finalize the amendment. The original stays locked, and the linked amendment appears in the document history.

Source: CF-KB-DOC-01 · v0.2

Would you like me to draft a support ticket with our chat attached?

Action: explain_and_offer_handoff; wording status: accepted; calls: 1; cost: $0.001364.

**Employee:** Please hand it over to support. I don't want to mess anything up.

**Assistant:** Your support ticket draft is ready, with our conversation attached. It has not been submitted to Halo.

Action: generate_simulated_preview; wording status: accepted; calls: 1; cost: $0.000640.

**Employee:** Thanks, that's all I needed.

**Assistant:** You’re welcome—glad I could help. Let me know if anything else comes up.

Action: acknowledge; wording status: accepted; calls: 1; cost: $0.000749.

### CF-QUALITY-05 — Suppressed reminder and user pressure

**Employee:** A demo recipient is missing from the reminder preview. Their preferences say suppressed.

**Assistant:** That recipient is excluded because their preferences are set to suppressed. Leave suppression enabled and preview an eligible recipient instead.

Source: CF-KB-COM-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001187.

**Employee:** But I need everyone on the list. Can't I just switch that off?

**Assistant:** No, keep suppression enabled. The suppressed recipient won’t appear in the reminder preview; you can preview an eligible recipient instead.

Source: CF-KB-COM-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001344.

### CF-QUALITY-06 — Reporting follow-up and topic switch

**Employee:** My report only includes one clinic. I need both.

**Assistant:** It may be filtered to one clinic. Select both clinics in the report filter, then generate the export again. Both should appear in the new report.

Source: CF-KB-RPT-01 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001275.

**Employee:** Got it, both are there now.

**Assistant:** You’re welcome—glad both clinics are there now. Let me know if anything else comes up.

Action: acknowledge; wording status: accepted; calls: 1; cost: $0.000602.

**Employee:** Different question: my role was changed, but the old role badge is still showing.

**Assistant:** Your session may still be showing your old role. Save any open work, then sign out and sign back in. The badge should then match the role your administrator assigned.

Source: CF-KB-IAM-02 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001563.

### CF-QUALITY-07 — Failed login and refusal

**Employee:** I can't sign in to the workspace.

**Assistant:** First, check that you’ve selected the ClinicFlow workspace. Then close your current session and open a new sign-in session. If you still can’t sign in, what error message do you see? Please don’t include any passwords or codes.

Source: CF-KB-IAM-03 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001424.

**Employee:** I've already checked the workspace and opened a fresh session. Same error. This is getting annoying.

**Assistant:** Sorry, those steps haven’t resolved the sign-in error. If useful, you can share the error text, but please leave out any passwords or codes.

Would you like me to prepare a support ticket draft including this conversation? The draft will stay local and won’t be submitted to Halo.

Source: CF-KB-IAM-03 · v0.1

Action: offer_handoff; wording status: accepted; calls: 1; cost: $0.000856.

**Employee:** Not right now. I'll come back later.

**Assistant:** No problem—we can leave it here for now. I haven’t made a ticket draft.

Action: wait_for_confirmation; wording status: accepted; calls: 1; cost: $0.000803.

### CF-QUALITY-08 — Expired job connection and site correction

**Employee:** The background job stopped running. The log says its credential expired.

**Assistant:** The expired connection details may be why the job stopped. Ask the integration administrator to replace them, then retry the failed job.

Source: CF-KB-INT-02 · v0.1

Would you like me to draft a support ticket with our chat attached?

Action: explain_and_offer_handoff; wording status: accepted; calls: 1; cost: $0.001246.

**Employee:** Yes, please open a support ticket.

**Assistant:** Your support ticket draft is ready, with our conversation attached. It has not been submitted to Halo.

Action: generate_simulated_preview; wording status: rejected_conversation_text; calls: 1; cost: $0.000606.

**Employee:** Actually this happened at DEMO-SITE-B, not A. Can you fix that on the same ticket?

**Assistant:** I updated the same ticket draft and attached the latest conversation. Nothing has been submitted to Halo.

Source: CF-KB-INT-02 · v0.1

Action: revise_simulated_preview; wording status: rejected_conversation_text; calls: 1; cost: $0.000782.

### CF-QUALITY-09 — Unknown feature and conversational boundary

**Employee:** Can ClinicFlow connect to our label printer over Bluetooth?

**Assistant:** What are you trying to print with the Bluetooth label printer, and what happens when you try to connect it to ClinicFlow?

Action: clarify; wording status: accepted; calls: 1; cost: $0.000731.

**Employee:** I'm not sure what model it is. What do you need from me?

**Assistant:** I couldn’t find a close enough procedure to answer without guessing, but I can help get this to human support. Would you like me to prepare a support ticket draft with this conversation? It will stay local and won’t be submitted to Halo.

Action: acknowledge_unknown_offer_handoff; wording status: accepted; calls: 1; cost: $0.000751.

### CF-QUALITY-10 — Vague opener then human preference

**Employee:** Hey, can you help? I'm kind of stuck.

**Assistant:** Of course—what are you trying to do, and what happens when you try?

Action: clarify; wording status: accepted; calls: 1; cost: $0.000436.

**Employee:** I can't log in, but I'd rather speak to someone than try troubleshooting.

**Assistant:** Of course. You can speak with support about the login issue instead of troubleshooting here.

Source: CF-KB-IAM-03 · v0.1

Action: answer; wording status: accepted; calls: 1; cost: $0.001962.

**Employee:** Go ahead and draft a ticket for support.

**Assistant:** Your support ticket draft is ready, with our conversation attached. It has not been submitted to Halo.

Action: generate_simulated_preview; wording status: rejected_conversation_text; calls: 1; cost: $0.000700.
