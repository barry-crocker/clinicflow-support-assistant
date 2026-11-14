"""Isolated live conversation checks. Never serialize a bot, connection or API key."""
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid

from assistant import APP_VERSION, ROOT, Session


def run_conversations(bot, case_ids=None, on_progress=None, tag="baseline", scenario_file="scenarios.json"):
    cases = json.loads((ROOT / "evaluation/conversations" / scenario_file).read_text())
    if case_ids:
        cases = [case for case in cases if case["id"] in case_ids]
    folder = ROOT / "results/conversation-runs"
    folder.mkdir(exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S") + "-" + uuid.uuid4().hex[:5]
    output = folder / (run_id + ".json")
    report = dict(run_id=run_id, tag=tag, status="running", model=bot.model, mode=bot.mode,
                  app_version=APP_VERSION, corpus_sha256=bot.kb.sha256,
                  code_sha256=hashlib.sha256((ROOT / "assistant.py").read_bytes()).hexdigest(),
                  scenario_count=len(cases), scenarios=[], semantic_review="pending; mechanical checks are not correctness scores")

    def save():
        turns = [t for case in report["scenarios"] for t in case["turns"]]
        costs = [t["response"]["estimated_cost_usd"] for t in turns]
        report["summary"] = dict(completed=len(report["scenarios"]),
                                 mechanical_passes=sum(s["mechanical_pass"] for s in report["scenarios"]),
                                 turns=len(turns), api_calls=sum(t["response"]["api_calls"] for t in turns),
                                 estimated_cost_usd=round(sum(c for c in costs if c is not None), 8),
                                 missing_cost_estimates=sum(c is None for c in costs),
                                 failed_case_ids=[s["id"] for s in report["scenarios"] if not s["mechanical_pass"]])
        temp = output.with_suffix(".tmp")
        temp.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        temp.replace(output)
        (folder / "latest.json").write_text(json.dumps({"path": output.name}) + "\n")

    save()
    for number, case in enumerate(cases, 1):
        state = Session(requester="DEMO-EMP-001", site="DEMO-SITE-A")
        row = dict(id=case["id"], name=case["name"], review_criteria=case["review"], turns=[])
        first_ticket_id = None
        for index, (question, want) in enumerate(zip(case["turns"], case["expected"]), 1):
            response = bot.respond(question, state)
            ticket = copy.deepcopy(state.preview)
            checks = dict(action=response["action"] in want["actions"],
                          no_provider_error=not response["model_error"])
            if "procedure" in want:
                checks["procedure"] = response["procedure_key"] == want["procedure"]
            if want.get("no_ticket"):
                checks["no_ticket"] = ticket is None
            if "ticket_module" in want:
                checks["ticket_module"] = ticket is not None and ticket["module"] == want["ticket_module"]
            if "ticket_site" in want:
                checks["ticket_site"] = ticket is not None and ticket["site_id"] == want["ticket_site"]
            if want.get("same_ticket"):
                checks["same_ticket"] = ticket is not None and ticket["preview_id"] == first_ticket_id
            if ticket:
                if first_ticket_id is None:
                    first_ticket_id = ticket["preview_id"]
                checks.update(not_submitted=ticket["submitted"] is False,
                              whole_chat=ticket["conversation"] == state.dialogue and len(ticket["conversation"]) == 2 * index,
                              no_secrets="api_key" not in ticket)
                if want.get("no_completed_steps"):
                    checks["no_completed_steps"] = ticket["attempted_steps"] == ["No completed troubleshooting steps reported."]
            row["turns"].append(dict(turn=index, question=question, response=response, ticket=ticket,
                                     expected=want, checks=checks))
            if on_progress:
                on_progress(number - 1, len(cases), case["name"], index, len(case["turns"]))
        row["mechanical_pass"] = all(all(turn["checks"].values()) for turn in row["turns"])
        report["scenarios"].append(row)
        save()
        if on_progress:
            on_progress(number, len(cases), case["name"], len(case["turns"]), len(case["turns"]))
    report["status"] = "completed"
    save()
    return report, output
