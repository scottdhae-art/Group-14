"""Provider navigation using Streamlit's native collapsible sidebar."""

import streamlit as st


PROVIDER_ICONS = {
    "JPS": ":material/bolt:",
    "NWC": ":material/water_drop:",
    "Flow": ":material/router:",
    "Digicel": ":material/smartphone:",
}


def _navigate(provider):
    if provider is None:
        st.query_params.pop("provider", None)
    else:
        st.query_params["provider"] = provider


def show_sidebar_navigation(current_provider):
    with st.sidebar:
        st.subheader("Navigation")
        st.button(
            "Home", key=f"{current_provider}_home", icon=":material/home:",
            on_click=_navigate, args=(None,),
        )
        st.subheader("Utility providers")
        for provider, icon in PROVIDER_ICONS.items():
            active = provider == current_provider
            st.button(
                provider, key=f"nav_{provider}", icon=icon,
                type="primary" if active else "secondary",
                on_click=_navigate, args=(provider,),
            )
