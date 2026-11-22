import streamlit as st

st.set_page_config(
    page_title="EIDO - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)

st.title("EIDO - Smart Utility Assistant")

st.write(
    "Welcome to EIDO, your AI-powered "
    "customer support assistant."
)

st.subheader("Select Your Utility Provider")

provider = st.selectbox(
    "Choose a provider:",
    ["JPS", "Digicel", "Flow", "NWC"]
)

question = st.text_input(
    "How can EIDO assist you today?"
)

if st.button("Ask EIDO"):
    if question.strip():
        st.info(
            "The AI response system is currently "
            "under development."
        )
    else:
        st.warning("Please enter a question.")