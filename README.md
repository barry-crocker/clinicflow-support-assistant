# ClinicFlow Support Assistant

**Work in progress · Local prototype v0.11.1 · Fictional data only**

An AI-assisted support demo exploring a practical question: can employees get useful software help, then hand the conversation to a person without starting over?

[Portfolio writeup](https://barrycrocker.me/project-clinicflow)

![Support workflow diagram](docs/images/support-workflow.svg)

## What works today

- Streamlit browser chat with local article search and optional OpenAI responses.
- Multi-turn clarification and troubleshooting grounded in approved fictional procedures, with citations.
- Model selection and estimated model cost per reply.
- Readable simulated support tickets with the complete redacted session transcript and downloads.
- Application-owned routing and ticket actions, followed by model-written acknowledgments.
- Repeatable scripted conversations and regression/interface tests.

All modules, clinics and support records are fictional. No real company support data or protected health information is included. Ticket handoffs are local drafts: there is no Halo submission, clinic integration, account reset, or record change.

## Run locally

Python 3.11 or newer:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-openai.txt
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --browser.gatherUsageStats false
```

Windows: activate with `.venv\Scripts\activate`. Open http://127.0.0.1:8501. Local mode needs no API key; `requirements.txt` alone is sufficient for that mode.

For AI mode, expand **AI connection**, enter your own key in the masked field, choose a model, save the connection, and select AI-assisted answers. Keys remain in the local server session. Never enter credentials or real patient data in chat. CLI use also supports `OPENAI_API_KEY` and `CLINICFLOW_MODEL` environment variables.

Model availability and pricing can change; review `model_options.py` before relying on estimates. Live requests incur API charges. Cost estimates are not invoices. This unauthenticated demo should stay bound to localhost.

Try: “I need some help with the software,” then describe a fictional sign-in or scheduling issue.

## Architecture and data

![Architecture diagram](docs/images/architecture.svg)

Runtime retrieval uses `data/knowledge-articles.json`: 17 fictional approved articles covering 26 procedures. Eight fictional software modules and 120 synthetic resolved tickets are included under `synthetic-data/` for context. Historical tickets and evaluation answer keys are excluded from runtime retrieval.

The full session transcript is retained for ticket export; recent model history is limited separately. Redaction and input guards are limited demo controls, not a guarantee of PHI or secret detection. Never use real sensitive information.

## Evidence and review

The publication copy passes 91 automated regression/interface tests. Prior focused live development testing covered three conversations and eight model-written replies. See [focused review](docs/polish-review.md) and [broader review](docs/conversational-quality-review.md). Their references to local reports outside this repository are historical evidence paths.

```sh
python -m unittest discover -s tests -v
python evaluate.py --output results/local-baseline.json
python evaluate_natural.py --output results/natural-baseline.json
```

Developer-authored scenarios have been used for tuning and are not an untouched holdout. Mechanical checks do not establish overall answer quality or production reliability. Live conversation checks incur API costs; local evaluation does not.

A separate six-conversation human review is underway. Pending improvements include continuing an exchange that ended too early and documenting the alternative of shortening an appointment type. The reviewed baseline is preserved until review finishes.

## Next steps

Finish human review, expand missing fictional procedures, and test longer realistic chats. Production integrations, access controls, observability, privacy review and broader evaluation remain future work. No production readiness or business impact is claimed.

## Files

- `app.py`, `ticket_view.py`: chat and ticket interface.
- `assistant.py`: retrieval, conversation state, routing, model adapter and CLI.
- `costs.py`, `model_options.py`: usage estimates and model configuration.
- `data/`: approved fictional runtime knowledge.
- `synthetic-data/`: fictional modules and historical tickets.
- `evaluation/`, `tests/`: authored scenarios and checks.
- `docs/`: review notes and editable SVG diagrams (not screenshots).

Created by Barry Crocker as an applied AI product-building project. No open-source license has been selected; public visibility alone does not grant reuse rights.
