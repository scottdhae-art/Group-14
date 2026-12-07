"""Session-scoped historical uploads and validation feedback."""

from secrets import token_bytes

import streamlit as st
from streamlit.runtime.memory_uploaded_file_manager import MemoryUploadedFileManager
from streamlit.runtime.scriptrunner_utils.script_run_context import get_script_run_ctx

from config import MAX_HISTORICAL_BILLS
from modules.bill_analysis import analyze_bill
from modules.bill_document import BillError
from modules.bill_history import add_history, snapshot


HISTORY_KEY = "eido_bill_history"
IDENTITY_KEY = "eido_bill_matching_secret"
HISTORICAL_FILE_KEY = "eido_historical_file"
HISTORY_REVISION_KEY = "eido_bill_history_revision"
HISTORY_SELECTION_KEY = "eido_bill_history_selection"


def comparison_key():
    if IDENTITY_KEY not in st.session_state:
        st.session_state[IDENTITY_KEY] = token_bytes(32)
    return st.session_state[IDENTITY_KEY]


def release_upload(file_id):
    if file_id:
        context = get_script_run_ctx()
        if context and isinstance(context.uploaded_file_mgr, MemoryUploadedFileManager):
            context.uploaded_file_mgr.remove_file(context.session_id, file_id)


def _release_pending():
    release_upload(st.session_state.pop(HISTORICAL_FILE_KEY, None))


def _history_uploader_key(scope):
    return f"historic_upload_{scope[0]}_{scope[1]}_{st.session_state.get(HISTORY_REVISION_KEY, 0)}"


def reset_pending_history(scope):
    _release_pending()
    if scope:
        st.session_state.pop(_history_uploader_key(scope), None)
    st.session_state.pop(HISTORY_SELECTION_KEY, None)
    st.session_state[HISTORY_REVISION_KEY] = st.session_state.get(HISTORY_REVISION_KEY, 0) + 1


def clear_history_scope(scope):
    reset_pending_history(scope)
    st.session_state.pop(HISTORY_KEY, None)
    st.session_state.pop(IDENTITY_KEY, None)


def show_history_manager(active, scope, invalidate):
    records = st.session_state.get(HISTORY_KEY, [])
    st.subheader("Manage historical bills")
    st.caption(
        f"Add up to {MAX_HISTORICAL_BILLS} earlier bills from the same account or service. "
        "Each needs a billing period, matching identifiers and a confirmed currency. Identifiers stay private."
    )
    if not active.period or not active.identity or not active.currency:
        st.info("To enable comparison, upload an active bill with a clear billing period, account or service identifier, and currency.")
        if not records:
            return
    selected = st.selectbox(
        "Historical billing period",
        [None, *(record.period for record in records)],
        format_func=lambda period: period.label if period else "Add a different billing period",
        key=HISTORY_SELECTION_KEY,
    )
    uploaded = st.file_uploader(
        "Upload an earlier PDF or TXT bill",
        type=("pdf", "txt"), key=_history_uploader_key(scope), on_change=_release_pending,
    )
    if uploaded:
        st.session_state[HISTORICAL_FILE_KEY] = uploaded.file_id
    action = "Replace historical bill" if selected else "Add historical bill"
    with st.container(horizontal=True):
        save = st.button(action, key="store_historical_bill", disabled=uploaded is None)
        remove = st.button("Remove selected bill", key="remove_historical_bill", disabled=selected is None)
    if save:
        try:
            bill = analyze_bill(
                uploaded.name, uploaded.getvalue(), active.provider, comparison_key=comparison_key(), build_index=False,
            )
            updated = add_history(records, active, snapshot(bill), replace_period=selected)
        except BillError as error:
            st.warning(str(error))
        else:
            st.session_state[HISTORY_KEY] = updated
            invalidate()
            reset_pending_history(scope)
            st.rerun()
    if remove:
        st.session_state[HISTORY_KEY] = [record for record in records if record.period != selected]
        invalidate()
        reset_pending_history(scope)
        st.rerun()
