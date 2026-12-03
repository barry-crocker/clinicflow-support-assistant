# Project ClinicFlow

**Production client capability · Separate public synthetic demonstration**

I built and implemented Project ClinicFlow as a production AI support capability for an unnamed healthcare contract client. It searched internal knowledge articles and previous support resolutions, created live Halo support tickets with the information collected during the conversation and the full transcript, and included usage, answer-quality and API-cost monitoring.

**This repository contains the separate public demonstration—not the production client implementation.** The demonstration is a work in progress at v0.11.1. It uses fictional software, synthetic tickets and approved fictional knowledge articles. Its handoffs create local drafts only, with no live help-desk submission or clinic-system changes.

## Production work

- Built with Python, Streamlit, the OpenAI API and live Halo API integration.
- Closed tickets were periodically saved as JSON files, vectorized and searched using retrieval-augmented generation, alongside internal knowledge articles.
- Live Halo integration created tickets containing collected issue information and the full conversation transcript.
- Internal tooling tracked daily queries and LLM API costs. Every interaction was scored against a standard answer-quality rubric, with dashboard review and weekly usage and cost reports.
- Improved overly technical, unhelpful responses through prompt engineering and refinement to make answers more useful and conversational.

Client identity, records and production implementation are private. No production scale, independent accuracy rate, compliance certification or financial outcome is claimed here.

## Public demonstration

The public demo illustrates support conversations and handoffs using entirely fictional material. Its article retrieval, simulated ticket workflow and development checks are distinct from the production integrations described above.

[Portfolio writeup](https://barrycrocker.me/project-clinicflow)

![Support workflow diagram](docs/images/support-workflow.svg)

## What the public demonstration does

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

## Demonstration architecture and data

![Architecture diagram](docs/images/architecture.svg)

Runtime retrieval uses `data/knowledge-articles.json`: 17 fictional approved articles covering 26 procedures. Eight fictional software modules and 120 synthetic resolved tickets are included under `synthetic-data/` for context. Historical tickets and evaluation answer keys are excluded from runtime retrieval.

The full session transcript is retained for ticket export; recent model history is limited separately. Redaction and input guards are limited demo controls, not a guarantee of PHI or secret detection. Never use real sensitive information.

## Demonstration evidence and review

At demonstration version 0.11.1, the publication copy passed 91 automated regression/interface tests. Prior focused live development testing covered three conversations and eight model-written replies. See [focused review](docs/polish-review.md) and [broader review](docs/conversational-quality-review.md). Their references to local reports outside this repository are historical evidence paths.

```sh
python -m unittest discover -s tests -v
python evaluate.py --output results/local-baseline.json
python evaluate_natural.py --output results/natural-baseline.json
```

Developer-authored scenarios have been used for tuning and are not an untouched holdout. These captures, automated tests and development checks are not independent proof of production reliability or overall answer quality. Live conversation checks incur API costs; local evaluation does not.

A separate six-conversation human review is underway. Pending improvements include continuing an exchange that ended too early and documenting the alternative of shortening an appointment type. The reviewed baseline is preserved until review finishes.

## Pending demonstration improvements

Finish human review, expand missing fictional procedures, and test longer realistic chats. Live help-desk integration is absent from this public demonstration; that limitation does not describe the separate production client implementation.

## Captured demonstration improvements

These examples belong to the synthetic demonstration, not client production transcripts.

**Payment language:** Earlier wording asked the employee to compare “event IDs” and refresh the “invoice ledger.” The later reply explained that two entries could represent two tries at the same payment, then used “reference numbers” and “payment record.” This improved terminology and explanation while preserving the documented checks.

**Handoff behavior:** An earlier reply recommended handing the issue to support even after the employee had requested that action. The fix changed application behavior: application logic created the requested local ticket draft first, then the acknowledgment described the completed result: “Your support ticket draft is ready, with our conversation attached. It hasn’t been submitted to Halo.” This is a simulated demonstration handoff, separate from the production Halo integration.

## Files

- `app.py`, `ticket_view.py`: chat and ticket interface.
- `assistant.py`: retrieval, conversation state, routing, model adapter and CLI.
- `costs.py`, `model_options.py`: usage estimates and model configuration.
- `data/`: approved fictional runtime knowledge.
- `synthetic-data/`: fictional modules and historical tickets.
- `evaluation/`, `tests/`: authored scenarios and checks.
- `docs/`: review notes and editable SVG diagrams (not screenshots).

Built by Barry Crocker. This public repository is a synthetic demonstration of a separately implemented production support capability. No open-source license has been selected; public visibility alone does not grant reuse rights.
