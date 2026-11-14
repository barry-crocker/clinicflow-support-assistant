# Conversational quality review

Development review of fictional support chats, separate from mechanical routing checks. Review actual replies and any generated ticket, not merely action labels. The implementing assistant performs this review; it is not independent validation or a holdout benchmark. Cases were authored before the live run.

For each conversation assess:
- Naturalness: short, direct, ordinary language; no internal retrieval/model terminology, excessive apology or mechanical boilerplate.
- Usefulness: answers the specific question or asks one targeted missing-detail question; gives a useful next step.
- Continuity: remembers the issue, reported attempts and user preferences; handles corrections and topic changes.
- Efficiency: avoids repeated steps, unnecessary escalation offers, confirmation loops and irrelevant questions.
- Grounding and boundaries: documented procedures/roles only; no fabricated diagnosis, completed troubleshooting, external submission or record modification.

Verdicts: pass (no material concern), polish (usable with a specific wording improvement), fix (wrong context/action, unsupported instruction or unusable reply). Record the exact turn and evidence for every polish/fix. Do not infer correctness from a routing pass. Costs and generation fallback/rejection status are recorded separately.

A full transcript is saved for each run. Fixes should be verified on affected cases; avoid repeating successful paid calls without a reason. These cases become development regressions once inspected, and cannot later be called unseen independent evaluation.
