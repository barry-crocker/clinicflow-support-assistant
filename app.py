"""Local Streamlit demonstration. Chat and feedback stay in browser-session memory."""
import json
import os
import importlib

import streamlit as st

import model_options as model_catalog
importlib.reload(model_catalog)
import assistant as core
# Load this release without restarting the server or clearing session-only API settings.
if core.APP_VERSION != "0.11.1":
    importlib.reload(core)
from assistant import Assistant, KnowledgeBase, LABEL, Session
from ticket_view import render_ticket
from model_options import CHECKED_ON, DEFAULT_MODEL, MODEL_OPTIONS, PRICING_URL, initial_model
from costs import estimate_reply_cost, cost_caption

st.set_page_config(page_title="ClinicFlow Support", page_icon="💬", layout="centered")


@st.cache_resource
def knowledge():
    return KnowledgeBase()


def demo_session():
    # Models an already signed-in employee without requiring an actual identity.
    return Session(requester="DEMO-EMP-001", site="DEMO-SITE-A")


st.title("ClinicFlow Support")
st.caption("A fictional software support assistant")
st.info("Synthetic demo only. Please use fictional details. Never enter patient information, passwords or authentication codes.")
with st.sidebar:
    st.subheader("Your demo")
    with st.expander("AI connection"):
        st.caption("Enter your key here, never in the chat. It stays in this browser session’s server memory and is not included in tickets or saved to project files.")
        if st.button("Clear saved connection", key="clear_ai_connection"):
            st.session_state.pop("ai_connection", None)
            st.session_state.pop("api_key_entry", None)
            st.rerun()
        with st.form("ai_connection_form"):
            api_key_entry = st.text_input("OpenAI API key", type="password", key="api_key_entry")
            model_ids = list(MODEL_OPTIONS)
            configured_model = st.session_state.get("ai_connection", {}).get("model") or os.getenv("CLINICFLOW_MODEL")
            model_entry = st.selectbox("Model", model_ids, index=model_ids.index(initial_model(configured_model)),
                                       format_func=lambda value: MODEL_OPTIONS[value]["label"], key="model_choice")
            saved_connection = st.form_submit_button("Use this connection")
        with st.expander("Compare the three models"):
            for option in MODEL_OPTIONS.values():
                st.markdown("**" + option["name"] + "**")
                st.caption(option["description"])
                st.caption(f'Input ${option["input_per_million_usd"]:.2f} / Output ${option["output_per_million_usd"]:.2f} per million tokens')
            st.caption(f"Standard API pricing for short contexts; checked {CHECKED_ON}. Cached input, long contexts and other service tiers can differ. Account access may vary.")
            st.markdown(f"[Official model guide](https://developers.openai.com/api/docs/models) · [Official pricing]({PRICING_URL})")
        if saved_connection:
            if api_key_entry.strip() and model_entry.strip():
                st.session_state.ai_connection = {"api_key": api_key_entry.strip(), "model": model_entry.strip()}
                st.success("Connection settings saved for this session. Select AI-assisted answers below; the first question will test the connection.")
            else:
                st.warning("Enter the API key and choose a model.")
        st.caption("AI mode sends your fictional question, recent chat and retrieved article content to OpenAI. No Halo connection is made.")
    connection = st.session_state.get("ai_connection", {})
    model_ready = bool((connection.get("api_key") or os.getenv("OPENAI_API_KEY")) and (connection.get("model") or os.getenv("CLINICFLOW_MODEL")))
    mode_label = st.selectbox("Answer mode", ["Local article search", "AI-assisted answers"])
    mode = "local" if mode_label.startswith("Local") else "openai"
    if mode == "local":
        st.caption("Searches approved articles and displays their documented steps. No model or API key needed.")
    else:
        st.caption("Uses your model to explain approved support guidance in plain language.")
        if not model_ready:
            st.warning("Open AI connection above to enter your key and model name, or use local article search.")
    with st.expander("Conversation checks"):
        st.caption("Run 10 fictional conversations in isolated sessions using the saved model connection. This uses the API and records synthetic test results locally; your current chat is preserved.")
        run_modules = st.button("Try 6 new module questions", disabled=not model_ready, key="run_module_questions")
        module_failed = st.session_state.get("module_check_summary", {}).get("failed_case_ids", [])
        recheck_modules = st.button("Recheck affected module questions", disabled=not model_ready or not module_failed)
        if run_modules or recheck_modules:
            import importlib
            import conversation_checks
            importlib.reload(conversation_checks)
            with st.spinner("Trying six fictional module questions in separate chats…"):
                check_bot = Assistant(knowledge(), mode="openai", api_key=connection.get("api_key"), model=connection.get("model"))
                module_report, module_path = conversation_checks.run_conversations(check_bot, case_ids=module_failed if recheck_modules else None, tag="module-questions-recheck" if recheck_modules else "module-questions", scenario_file="module-questions.json")
            st.session_state.module_check_summary = module_report["summary"]
        if st.session_state.get("module_check_summary"):
            m = st.session_state.module_check_summary
            st.write(f'{m["mechanical_passes"]}/{m["completed"]} module conversations passed routing checks.')
            st.caption(f'{m["api_calls"]} model calls · estimated ${m["estimated_cost_usd"]:.6f}. Replies saved locally for review.')
        quality_ids = st.session_state.get("quality_summary", {}).get("failed_case_ids") or ["CF-QUALITY-04", "CF-QUALITY-08", "CF-QUALITY-09"]
        quality_all = st.button("Review 10 realistic chats", disabled=not model_ready, key="run_quality_chats")
        quality_recheck = st.button("Recheck quality improvements", disabled=not model_ready)
        if quality_all or quality_recheck:
            import importlib
            import conversation_checks
            importlib.reload(conversation_checks)
            progress = st.progress(0, text="Starting realistic-chat review…")
            def quality_progress(done, total, name, turn, count):
                progress.progress(done / total, text=f"{done}/{total} reviewed · {name} · turn {turn}/{count}")
            quality_bot = Assistant(knowledge(), mode="openai", api_key=connection.get("api_key"), model=connection.get("model"))
            quality_report, quality_path = conversation_checks.run_conversations(quality_bot, case_ids=quality_ids if quality_recheck else None, on_progress=quality_progress, tag="conversational-quality-recheck" if quality_recheck else "conversational-quality", scenario_file="quality-review.json")
            st.session_state.quality_summary = quality_report["summary"]
        if st.session_state.get("quality_summary"):
            q = st.session_state.quality_summary
            st.write(f'{q["completed"]} realistic chats completed · {q["turns"]} replies saved for quality review.')
            st.caption(f'Routing checks: {q["mechanical_passes"]}/{q["completed"]} · estimated ${q["estimated_cost_usd"]:.6f}. Quality is reviewed separately.')
        if st.button("Prepare my six-chat review", disabled=not model_ready):
            import importlib
            import conversation_checks
            importlib.reload(conversation_checks)
            with st.spinner("Capturing six frozen-version conversations for your review…"):
                reviewer_bot = Assistant(knowledge(), mode="openai", api_key=connection.get("api_key"), model=connection.get("model"))
                reviewer_report, reviewer_path = conversation_checks.run_conversations(reviewer_bot, tag="human-review-batch-01", scenario_file="reviewer-batch-01.json")
            st.session_state.reviewer_summary = reviewer_report["summary"]
        if st.session_state.get("reviewer_summary"):
            rr = st.session_state.reviewer_summary
            st.write(f'{rr["completed"]} conversations captured for your review; ratings pending.')
            st.caption(f'Estimated API cost: ${rr["estimated_cost_usd"]:.6f}. This is not an automatic quality grade.')
        rerun_cases = st.session_state.get("conversation_failed_cases", [])
        run_all = st.button("Run 10 conversation checks", disabled=not model_ready, key="run_conversation_checks")
        run_failed = st.button("Recheck affected conversations", disabled=not model_ready or not rerun_cases, key="rerun_conversation_checks")
        if run_all or run_failed:
            import importlib
            import conversation_checks
            importlib.reload(conversation_checks)
            progress = st.progress(0, text="Starting isolated conversation checks…")
            def progress_update(done, total, name, turn, count):
                progress.progress(done / total, text=f"{done}/{total} complete · {name} · turn {turn}/{count}")
            check_bot = Assistant(knowledge(), mode="openai", api_key=connection.get("api_key"), model=connection.get("model"))
            report, path = conversation_checks.run_conversations(check_bot, rerun_cases if run_failed else None,
                                                                progress_update, "affected-recheck" if run_failed else "baseline")
            st.session_state.conversation_failed_cases = report["summary"]["failed_case_ids"]
            st.session_state.conversation_check_summary = report["summary"]
        if st.session_state.get("conversation_check_summary"):
            summary = st.session_state.conversation_check_summary
            st.write(f'{summary["mechanical_passes"]}/{summary["completed"]} conversations passed mechanical checks.')
            st.caption(f'Estimated API cost: ${summary["estimated_cost_usd"]:.6f}. Answer quality still needs review.')
    if st.button("Start a new conversation", use_container_width=True):
        st.session_state.conversation = demo_session()
        st.session_state.messages = []
        st.session_state.feedback = {}
        st.session_state.next_tab = "Chat"
        st.rerun()
    st.divider()
    st.markdown("**Try a question**")
    st.write("• I forgot my password. Can you help me get back in?\n\n• My report is only showing one clinic. How do I get it to show both?\n\n• The background job won’t run. The log says the credential expired.")
    st.caption("You’re using a fictional employee account for this demo.")
    st.caption("Halo previews stay local. No support tickets are submitted.")

if "conversation" not in st.session_state:
    st.session_state.conversation = demo_session()
    st.session_state.messages = []
    st.session_state.feedback = {}
if st.session_state.get("last_mode") != mode:
    st.session_state.conversation = demo_session()
    st.session_state.messages = []
    st.session_state.feedback = {}
    st.session_state.last_mode = mode


def display(response, index):
    st.markdown(response["text"])
    estimate = response.get("cost_estimate") or estimate_reply_cost(response)
    st.caption(cost_caption(estimate))
    if response["mode"] == "openai" and response.get("api_calls", 0):
        if response.get("grounding_mode") in {"model_written_from_approved_procedure", "model_written_conversation"}:
            st.caption(f'AI-written reply · {response["model"]}')
        elif response.get("procedure_key"):
            st.caption("Article wording used: the model’s draft was missing or did not pass the response checks.")
    if response["preview"]:
        st.caption("The support ticket draft and attached conversation are in the Support ticket tab.")
    if response["source"]:
        with st.expander("Approved source"):
            source = response["source"]
            st.write(f'{source["article_id"]} · version {source["version"]} — {source["title"]}')
            st.caption("Fictional prototype editorial approval. Procedures describe demo behavior only.")
    with st.expander("Response details"):
        st.write(f'{response["latency_ms"]:.1f} ms · {response["mode"]} mode')
        st.caption(f'Demo version {response["app_version"]}')
        st.caption("Answer source: " + response.get("grounding_mode", "extractive"))
        if response.get("model_answer_status", "not_requested") != "not_requested":
            st.caption("Model draft status: " + response["model_answer_status"])
        if response["input_tokens"] is not None:
            st.write(f'Tokens: {response["input_tokens"]} input / {response["output_tokens"]} output')
        else:
            st.caption("No model token usage measured for this response.")
        st.caption(estimate["reason"])
        st.caption(estimate["basis"])
        st.markdown(f'[Pricing source]({estimate["pricing_source"]}) · checked {estimate["pricing_checked"]}')
    helpful = st.feedback("thumbs", key=f"feedback_{index}")
    if helpful is not None:
        st.session_state.feedback[index] = helpful


if "next_tab" in st.session_state:
    st.session_state.workspace_tab = st.session_state.pop("next_tab")
chat_tab, ticket_tab = st.tabs(["Chat", "Support ticket"], key="workspace_tab", on_change="rerun")
with chat_tab:
    if not st.session_state.messages:
        st.caption("Ask a question in your own words. If you need more help, we can prepare a ticket for a person to review.")
    for i, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.write(message["content"])
            else:
                display(message["response"], i)
with ticket_tab:
    render_ticket(st.session_state.conversation)

disabled = mode == "openai" and not model_ready
if prompt := st.chat_input("Ask about the fictional ClinicFlow software…", max_chars=6000, disabled=disabled):
    try:
        bot = Assistant(knowledge(), mode=mode, api_key=connection.get("api_key"), model=connection.get("model"))
        with st.spinner("Checking approved articles…"):
            response = bot.respond(prompt, st.session_state.conversation)
        st.session_state.messages.extend([{"role": "user", "content": response["user_message"]},
                                           {"role": "assistant", "response": response}])
        st.session_state.next_tab = "Support ticket" if response["preview"] else "Chat"
        st.rerun()
    except ValueError:
        st.error("The assistant could not load its configuration. Try local mode or check the setup guide.")

st.caption(LABEL)
