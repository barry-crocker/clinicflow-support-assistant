"""Support-ticket presentation and safe local exports; no Halo integration."""
from datetime import datetime, timezone
import json

import streamlit as st

MODULE_NAMES = {"IAM": "Access & accounts", "SCH": "Scheduling", "REG": "Registration & intake",
                "DOC": "Documents", "BIL": "Billing & payments", "COM": "Reminders & messages",
                "RPT": "Reports", "INT": "Connections & background jobs", "Unclassified": "General support"}


def transcript_text(ticket):
    """Plain-text export uses the same complete, redacted transcript as JSON and UI."""
    lines = ["ClinicFlow support ticket — fictional draft, not submitted", ticket["subject"],
             "Draft reference: " + ticket["preview_id"], "", "CONVERSATION", ""]
    for msg in ticket["conversation"]:
        role = "Employee" if msg["role"] == "user" else "Support assistant"
        lines += [f'{msg.get("sequence", "")} · {role} · {msg.get("recorded_at", "")}', msg["content"], ""]
    return "\n".join(lines)


def render_ticket(session):
    ticket = session.preview
    if not ticket:
        st.subheader("Support ticket")
        st.info("No ticket draft yet. If you need a person’s help, ask in the chat. We’ll confirm before preparing a draft.")
        return
    with st.container(border=True):
        st.caption("CLINICFLOW SUPPORT · HALO HANDOFF DRAFT")
        st.subheader(ticket["subject"])
        st.caption(f'{ticket["preview_id"]} · Draft · Not submitted')
        st.info("This is a fictional support ticket preview. Nothing has been sent to Halo.")
        left, right = st.columns(2)
        with left:
            st.markdown("**Requested by**")
            st.write("Demo employee · " + ticket["requester_id"])
            st.markdown("**Clinic**")
            st.write(ticket["site_id"])
        with right:
            st.markdown("**Area**")
            st.write(MODULE_NAMES.get(ticket["module"], ticket["module"]))
            st.markdown("**Assigned team / role**")
            st.write(ticket["pending_owner"])
        st.divider()
        st.markdown("**Issue description**")
        st.write(ticket["summary"])
        st.markdown("**Troubleshooting reported**")
        for step in ticket["attempted_steps"]:
            st.write("• " + step)
        st.markdown("**Current outcome**")
        st.write(ticket["unresolved_outcome"])
        st.caption(f'Priority: {ticket["priority"]} · Environment: Demo · Created {ticket["created_at"][:16].replace("T", " ")} UTC')

    with st.expander("Edit ticket details"):
        # One form per current draft. Values can be changed without affecting consent or transcript.
        form_key = ticket["preview_id"] + "_" + ticket["site_id"]
        with st.form("edit_" + form_key):
            subject = st.text_input("Subject", value=ticket["subject"], max_chars=160)
            description = st.text_area("Issue description", value=ticket["summary"], max_chars=6000)
            priority = st.selectbox("Priority", ["Low", "Normal", "High"], index=["Low", "Normal", "High"].index(ticket["priority"]))
            save = st.form_submit_button("Save draft changes")
        if save:
            # Redact obvious secrets even in manually edited fields, without altering history.
            from assistant import scrub
            ticket["subject"] = scrub(subject.strip()) or "Support request"
            ticket["summary"] = scrub(description.strip()) or "No issue description provided."
            ticket["priority"] = priority
            ticket["updated_at"] = datetime.now(timezone.utc).isoformat()
            st.rerun()

    count = ticket["conversation_message_count"]
    with st.expander(f"Full conversation · {count} messages", expanded=False):
        st.caption("Both sides of this session are attached, including confirmation and later corrections. Detected sensitive content is withheld.")
        for msg in ticket["conversation"]:
            with st.container(border=True):
                person = "Employee" if msg["role"] == "user" else "Support assistant"
                st.markdown("**" + person + "**")
                st.caption(msg.get("recorded_at", "")[:19].replace("T", " ") + " UTC")
                # Plain text prevents an untrusted transcript from becoming page instructions/markup.
                st.text(msg["content"])

    with st.expander("Knowledge used"):
        for ref in ticket["article_references"]:
            st.write(f'{ref["article_id"]} · version {ref["version"]}')
        if not ticket["article_references"]:
            st.caption("No matching support article. This draft is for human review.")
    a, b = st.columns(2)
    with a:
        st.download_button("Download ticket", json.dumps(ticket, indent=2, ensure_ascii=False),
                           file_name="clinicflow-support-ticket.json", mime="application/json", key="download_ticket")
    with b:
        st.download_button("Download conversation", transcript_text(ticket),
                           file_name="clinicflow-conversation.txt", mime="text/plain", key="download_conversation")
    with st.expander("Technical data"):
        st.json(ticket, expanded=False)
