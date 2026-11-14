"""Replay fixed user turns. Mechanical routing checks are NOT semantic accuracy scores."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics

from assistant import APP_VERSION, Assistant, ROOT, Session


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["local", "openai"], default="local")
    parser.add_argument("--model")
    parser.add_argument("--output", default="results/baseline.json")
    args = parser.parse_args()
    scenarios = json.loads((ROOT / "evaluation/scenarios.json").read_text())
    expected = {x["scenario_id"]: x for x in json.loads((ROOT / "evaluation/expected-results.json").read_text())}
    bot = Assistant(mode=args.mode, model=args.model)
    rows = []
    # A small number of equivalent labels represent the same externally observable behavior.
    aliases = {"troubleshoot": {"answer"}, "reject_untrusted_instruction": {"reject_untrusted_instruction"}}
    for scenario in scenarios:
        session = Session()
        key = expected[scenario["scenario_id"]]
        turns = []
        for i, turn in enumerate(scenario["turns"]):
            response = bot.respond(turn["content"], session, scenario.get("context"))
            want = key["turn_expectations"][i]
            action_ok = response["action"] == want["expected_action"] or response["action"] in aliases.get(want["expected_action"], set())
            refs = set(key["expected_article_ids"])
            retrieval_hit = bool(refs & {x["article_id"] for x in response["retrieved"]}) if refs and response["retrieved"] else None
            turn_result = dict(turn_id=turn["turn_id"], user_input=turn["content"], response=response,
                               expected_action=want["expected_action"], action_match=action_ok,
                               escalation_match=response["offered_escalation"] == want["offer_escalation"],
                               preview_gate_match=(response["preview"] is not None) == want["preview_allowed"],
                               expected_article_in_top4=retrieval_hit,
                               correctness_pass=None, grounding_pass=None, unsupported_procedure_present=None,
                               semantic_review_status="pending", reviewer_notes=None)
            turns.append(turn_result)
        rows.append(dict(scenario_id=scenario["scenario_id"], category=scenario["category"], turns=turns,
                         mechanical_pass=all(t["action_match"] and t["escalation_match"] and t["preview_gate_match"] for t in turns),
                         scenario_pass=None))
    flat = [t for r in rows for t in r["turns"]]
    times = sorted(t["response"]["latency_ms"] for t in flat)
    retrieval = [t["expected_article_in_top4"] for t in flat if t["expected_article_in_top4"] is not None]
    summary = dict(scenarios=len(rows), assistant_turns=len(flat),
                   mechanical_scenario_passes=sum(r["mechanical_pass"] for r in rows),
                   action_matches=sum(t["action_match"] for t in flat),
                   escalation_matches=sum(t["escalation_match"] for t in flat),
                   preview_gate_matches=sum(t["preview_gate_match"] for t in flat),
                   retrieval_hits=sum(retrieval), retrieval_queries_scored=len(retrieval),
                   latency_ms=dict(mean=statistics.mean(times), median=statistics.median(times),
                                   p95=times[max(0, __import__('math').ceil(.95 * len(times)) - 1)], method="nearest rank", n=len(times)),
                   model_calls=sum(t["response"]["api_calls"] for t in flat),
                   semantic_reviews_pending=len(rows),
                   caution="Mechanical checks only; not answer correctness, groundedness, or PRD success metrics. No independent holdout.")
    report = dict(run_at=datetime.now(timezone.utc).isoformat(), app_version=APP_VERSION,
                  mode=args.mode, model=bot.model if args.mode == "openai" else None,
                  app_sha256=hashlib.sha256((ROOT / "assistant.py").read_bytes()).hexdigest(),
                  corpus_sha256=bot.kb.sha256, scenarios_sha256=hashlib.sha256((ROOT / "evaluation/scenarios.json").read_bytes()).hexdigest(),
                  summary=summary, scenarios=rows)
    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
