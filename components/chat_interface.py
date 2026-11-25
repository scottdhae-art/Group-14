import streamlit as st


def show_chat_interface(provider):

    st.subheader(f"Eido | {provider} Assistant")
    st.caption("Your personal utility support assistant 💙")


    if f"{provider}_messages" not in st.session_state:
        st.session_state[f"{provider}_messages"] = [
            {
            "role": "assistant",
            "content": f"Hello! I'm Eido 💛, your {provider} support assistant. How can I help you today? 💜"
        }
        ]


    if st.session_state[f"{provider}_messages"]:
        if st.button("Clear conversation", key=f"{provider}_clear"):
            st.session_state[f"{provider}_messages"] = []
            st.rerun()


    for message in st.session_state[f"{provider}_messages"]:
        with st.chat_message(
            message["role"],
            avatar="🤖" if message["role"] == "assistant" else "👤"
            ):
            st.write(message["content"])


    question = st.chat_input("Ask Eido a question...")


    if question and question.strip():
        st.session_state[f"{provider}_messages"].append(
            {"role": "user", "content": question}
        )

        with st.chat_message("user", avatar = "👤"):
            st.write(question)


        response = {
            "answer": "Thanks for your question! I'm getting ready to help you. 💛",
                "sources": [],
                "found": True
        }

        st.session_state[f"{provider}_messages"].append(
            {
                "role": "assistant", "content": response,
                "content": response["answer"],
                "sources": response["sources"],
                "found": response["found"]
            }
        )

        with st.chat_message("assistant", avatar="🤖"):
            st.write(response["answer"])
