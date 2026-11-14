# Two conversational polish fixes — v0.11.1

Fictional data only. Implementation, local verification and targeted live verification completed after the user reconnected the AI model.

## Unknown-feature replies

Undocumented printer/Bluetooth questions now explicitly take the unknown-feature path rather than implying a documented connection workflow. AI wording is instructed to explain the knowledge boundary in everyday language and tell the employee what support needs: the task, what happened, and non-secret error text; a device model can be added later. A follow-up saying I am not sure what model it is is treated as uncertainty about device details, not uncertainty about ticket consent. Explicit postponement still waits. The detail-collection follow-up does not add another ticket offer or create a draft.

## Completed draft acknowledgments

Natural wording about a local draft already created or revised is accepted instead of being rejected by the generic I updated check. The app retains the non-submission fact and appends local/not-submitted status if the model omits it. There is no retry call for a harmless status paraphrase. A question asking again to prepare a completed draft is rejected. Model claims about external submission, record updates, permissions, credential resets and unsupported actions remain blocked by the checks. Rejection reasons are recorded as labels, without retaining the rejected raw text. These pattern checks are prototype controls, not proof of complete adversarial robustness.

## Verification and current limitation

91 unit/interface tests pass, including seven new tests covering truthful draft wording, non-submission status, forbidden external/record claims, no claim before an app action, repeated permission questions, missing model details and explicit deferral. The original 40-scenario and 20-question local mechanical checks pass. Three affected local conversations / eight turns pass.

Live run 20261113T192206-e8fbc.json completed the finalized-document conversation (three turns), including an accepted AI-written draft confirmation: “Your support ticket draft is ready, with our conversation attached. It hasn’t been submitted to Halo.” Recorded completed-case cost is $0.0020463; do not treat this as a complete batch cost. The demo tab closed during the run, ending availability of its session-only connection. Remaining in-flight turns were not captured, so their usage is unknown. The final device-detail adjustment is locally tested but not yet live-validated.

The demo has been reopened without restarting the server. Reconnect the API key locally, select AI-assisted answers, then use Recheck quality improvements for the three affected chats (or failed cases if any). Do not paste the key into chat. Nothing was submitted to Halo.


## Completed live recheck after reconnection

Run: 20261113T192640-58331.json; v0.11.1; model gpt-6.1-terra. Three affected conversations / eight turns pass mechanical checks. All eight replies have accepted model wording, zero fallback/rejected replies, eight calls, estimated $0.0066383. The implementing assistant reviewed the actual wording and ticket fields; this is development review, not independent validation. The prior interrupted-run account above is historical; final live verification is no longer pending. No API credential is retained in the reports, screenshots or release archive. The demo is left in AI-assisted answers mode.

### Finalized document and immediate handoff

**Employee:** I made a typo in a finalized demo document and the edit button is greyed out.

**Assistant:** Finalized documents are locked, so the edit button stays unavailable. Ask authorized clinic staff to open the amendment workflow, add the administrative correction, and finalize the amendment. The original will stay locked, with the amendment linked in its history.

Source: CF-KB-DOC-01 · v0.2

Would you like me to draft a support ticket with our chat attached?

**Employee:** Please hand it over to support. I don't want to mess anything up.

**Assistant:** Your support ticket draft is ready with our conversation attached. It hasn’t been submitted to Halo.

**Employee:** Thanks, that's all I needed.

**Assistant:** You’re welcome—glad I could help. Let me know if anything else comes up.

### Expired job connection and site correction

**Employee:** The background job stopped running. The log says its credential expired.

**Assistant:** The expired connection details may be stopping the job. Ask the integration administrator to replace them, then retry the failed job.

Source: CF-KB-INT-02 · v0.1

Would you like me to draft a support ticket with our chat attached?

**Employee:** Yes, please open a support ticket.

**Assistant:** Your support ticket draft is ready, with our conversation attached. It hasn’t been submitted to Halo.

**Employee:** Actually this happened at DEMO-SITE-B, not A. Can you fix that on the same ticket?

**Assistant:** I’ve updated the same ticket draft to DEMO-SITE-B and attached the latest conversation. The draft is ready and hasn’t been submitted to Halo.

Source: CF-KB-INT-02 · v0.1

### Unknown feature and conversational boundary

**Employee:** Can ClinicFlow connect to our label printer over Bluetooth?

**Assistant:** I don’t have setup instructions for connecting your label printer to ClinicFlow over Bluetooth. Would you like me to prepare a support ticket draft? It will include this conversation, stay local, and won’t be submitted to Halo.

**Employee:** I'm not sure what model it is. What do you need from me?

**Assistant:** That’s okay—you can add the printer model later if you find it. For support, a short description of what you’re trying to do, what happens, and any non-secret error text is enough to start.

I don’t have setup instructions for that connection. What happens when you try?
