# Ten realistic conversation checks

All questions, identities and tickets are fictional. `scenarios.json` is the editable input set plus evaluator expectations; those expectations are never passed to the support assistant or model. `review.json` records the implementing assistant's review of the final replies and ticket artifacts. It is not an independent grading exercise.

In the running demo, expand Conversation checks in the sidebar and choose Run 10 conversation checks. It uses the saved model/key without revealing or writing the key, creates a fresh synthetic Session per scenario, and preserves the user's main chat/draft. This makes paid model calls; recorded token estimates are shown afterward. Results are written under results/conversation-runs with unique run IDs. Recheck affected conversations reruns the mechanical failures from the last live batch.

The runner records every user/assistant turn, selected/cited procedure, model status, usage and estimated cost, ticket snapshots, expected actions and invariant checks. A complete ticket must remain unsubmitted and contain the exact redacted chat through the current turn. Compare the replies and snapshots manually against each review criterion; action-label matches alone do not establish answer quality.

Use a new version/new unseen conversations for an independent holdout. This set became a development regression set when fixes were based on it. Older user-created drafts and historical chat replies are not automatically rewritten by the update.
