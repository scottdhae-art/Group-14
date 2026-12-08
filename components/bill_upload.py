"""Shared upload and bill Q&A controls for a single active provider session."""

import streamlit as st

from components.bill_dashboard import (
    reset_dashboard, show_breakdown, show_evidence, show_overview, show_trends,
)
from components.bill_session_history import (
    HISTORY_KEY, clear_history_scope, comparison_key, release_upload, reset_pending_history, show_history_manager,
)
from config import MAX_BILL_PDF_PAGES, MAX_BILL_UPLOAD_MB
from modules.backend import MAX_QUESTION_LENGTH
from modules.bill_analysis import analyze_bill, answer_bill_question
from modules.bill_analytics import BillAnalytics
from modules.bill_document import BillError
from modules.bill_history import snapshot


SCOPE_KEY = "eido_bill_scope"
STATE_KEY = "eido_active_bill"
UPLOAD_ID_KEY = "eido_bill_upload_id"
UPLOAD_REVISION_KEY = "eido_upload_revision"
QUESTION_REVISION_KEY = "eido_bill_question_revision"
MAX_BILL_ANSWERS = 20


def _uploader_key(scope):
    provider, mode = scope
    return f"bill_upload_{provider}_{mode}_{st.session_state.get(UPLOAD_REVISION_KEY, 0)}"


def _question_key(scope):
    return f"{_uploader_key(scope)}_question_{st.session_state.get(QUESTION_REVISION_KEY, 0)}"


def _invalidate_dashboard():
    scope = st.session_state.get(SCOPE_KEY)
    if scope:
        st.session_state.pop(_question_key(scope), None)
    st.session_state[QUESTION_REVISION_KEY] = st.session_state.get(QUESTION_REVISION_KEY, 0) + 1
    state = st.session_state.get(STATE_KEY, {})
    if "answers" in state:
        state["answers"].clear()
    reset_dashboard()


def _discard_analysis():
    _invalidate_dashboard()
    reset_pending_history(st.session_state.get(SCOPE_KEY))
    st.session_state.pop(STATE_KEY, None)
    release_upload(st.session_state.pop(UPLOAD_ID_KEY, None))


def _clear_upload():
    scope = st.session_state.get(SCOPE_KEY)
    _discard_analysis()
    if scope:
        st.session_state.pop(_uploader_key(scope), None)
    st.session_state[UPLOAD_REVISION_KEY] = st.session_state.get(UPLOAD_REVISION_KEY, 0) + 1


def _clear_all_bills():
    _clear_upload()
    clear_history_scope(st.session_state.get(SCOPE_KEY))


def sync_bill_scope(provider, mode):
    """Drop the previous bill before rendering Home, another provider, or another mode."""
    scope = (provider.upper(), mode) if provider else None
    if scope != st.session_state.get(SCOPE_KEY):
        _clear_all_bills()
        st.session_state[SCOPE_KEY] = scope


def _show_evidence(evidence):
    for source in evidence:
        st.text(f"{source.location}\n{source.excerpt}")


def _show_bill_chat(state, scope):
    st.caption("Bill answers use validated uploaded evidence. Provider policy questions use approved public sources.")
    question = st.chat_input(
        "Ask about this bill",
        key=_question_key(scope),
        max_chars=MAX_QUESTION_LENGTH,
    )
    if question and question.strip():
        answer = answer_bill_question(question, state["bill"])
        state["answers"].append(answer)
        del state["answers"][:-MAX_BILL_ANSWERS]
    for answer in state["answers"]:
        with st.chat_message("assistant"):
            st.caption(answer.kind)
            st.text(answer.text)
            for referral in answer.referrals:
                st.markdown(f"[{referral['label']}]({referral['url']})")
            if answer.evidence:
                with st.expander("Bill answer sources"):
                    _show_evidence(answer.evidence)


def _show_bill(state, scope):
    st.success(f"Issuer identified as {scope[0]}.")
    active = snapshot(state["bill"])
    st.subheader("Bill summary")
    analytics = BillAnalytics.from_history(active, st.session_state.get(HISTORY_KEY, []))
    show_overview(analytics)
    st.subheader("Bill visualization")
    show_breakdown(analytics)
    with st.expander("Historical distribution (optional)"):
        show_history_manager(active, scope, _invalidate_dashboard)
        show_trends(analytics, stored_count=len(st.session_state.get(HISTORY_KEY, [])))
    show_evidence(analytics)
    st.subheader("Ask EIDO About Your Bill")
    _show_bill_chat(state, scope)


def show_bill_upload(provider, *, mode):
    scope = (provider.upper(), mode)
    
        # BILL READING STYLING
    st.markdown(
        """
        <style>


        .st-key-eido-bill-panel {
            background-color: #100B1A;
            border: 1px solid #C66BDA;
            border-radius: 18px;
            padding: 18px;
            box-shadow: 0 0 15px rgba(190, 90, 255, 0.3);
        }


        .st-key-eido-bill-panel h2,
        .st-key-eido-bill-panel h3 {
            color: #F5F1FA !important;
            font-family: inherit !important;
            font-weight: 700 !important;
        }


        .st-key-eido-bill-panel [data-testid="stMetric"] {
            background-color: #171022;
            border: 1px solid #75418A;
            border-radius: 14px;
            padding: 14px;
        }


        .st-key-eido-bill-panel [data-testid="stMetricValue"] {
            font-size: 1.35rem !important;
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: clip !important;
            overflow-wrap: anywhere !important;
        }

.st-key-eido-bill-panel [data-testid="stMetricLabel"] {
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}


        .st-key-eido-bill-panel [data-testid="stExpander"] {
            background-color: #100B1A;
            border: 1px solid #75418A;
            border-radius: 14px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
    
    with st.container(key="eido-bill-panel"):
        with st.expander("Analyse a bill"):
            st.subheader("Upload Utility Bill")
            st.caption(
                f"Use a text PDF or UTF-8 TXT up to {MAX_BILL_UPLOAD_MB} MB and {MAX_BILL_PDF_PAGES} PDF pages. "
                "Use fictional bills for classroom testing. An account or service identifier is used privately only to match historical bills."
            )
            if st.session_state.get(HISTORY_KEY):
                st.button("Clear entire bill history", key="clear_all_bill_history", on_click=_clear_all_bills)
            uploaded = st.file_uploader(
                f"Upload a {provider} bill",
                type=("pdf", "txt"),
                key=_uploader_key(scope),
                on_change=_discard_analysis,
            )
            if uploaded is None:
                return
            st.session_state[UPLOAD_ID_KEY] = uploaded.file_id
            st.button("Clear bill", key=f"clear_bill_{scope[0]}_{mode}", on_click=_clear_upload)
            if STATE_KEY not in st.session_state:
                try:
                    bill = analyze_bill(uploaded.name, uploaded.getvalue(), provider, comparison_key=comparison_key())
                except BillError as error:
                    st.session_state[STATE_KEY] = {"error": str(error)}
                else:
                    st.session_state[STATE_KEY] = {"bill": bill, "answers": []}
            state = st.session_state[STATE_KEY]
            if "error" in state:
                st.warning(state["error"])
            else:
                st.caption("File type and readable text validated.")
                _show_bill(state, scope)
