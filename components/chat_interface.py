
import streamlit as st


def show_chat_interface(provider):

    # CHATBOT STYLING
    st.markdown(
        """
        <style>
        
        
        /* FLOATING CHAT BUTTON - PARENT CONTAINER */
        div[data-testid="stElementContainer"]:has(
            div[data-testid="stPopover"]
        ) {
            position: fixed !important;
            bottom: 25px !important;
            right: 30px !important;

            width: 65px !important;
            height: 65px !important;

            z-index: 99999 !important;
        }

        /* POPOVER CONTAINER */
        div[data-testid="stPopover"] {
            width: 65px !important;
            height: 65px !important;
        }

        /* CHAT ICON BUTTON */
        div[data-testid="stPopover"] button {
            width: 65px !important;
            height: 65px !important;

            min-width: 65px !important;
            max-width: 65px !important;

            border-radius: 50% !important;

            background: #A64BD6 !important;
            color: white !important;

            border: 2px solid #FF8AD8 !important;

            font-size: 28px !important;

            display: flex !important;
            align-items: center !important;
            justify-content: center !important;

            box-shadow:
                0 0 12px rgba(220, 100, 255, 0.7),
                0 0 25px rgba(255, 100, 200, 0.4) !important;
        }

        /* HOVER EFFECT */
        div[data-testid="stPopover"] button:hover {
            background: #D65DB1 !important;
            transform: scale(1.08);
        }


    
        /* CHAT WINDOW */
        div[data-testid="stPopoverBody"] {
            background: #100B1A;
            border: 1px solid #C66BDA;
            border-radius: 18px;
            box-shadow:
                0 0 15px rgba(190, 90, 255, 0.3);
        }

        /* CHAT HEADING */
        .chat-heading {
            color: #F9F5FF;
            font-size: 25px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        /* CHAT DESCRIPTION */
        .chat-description {
            color: #D8CDE5;
            font-size: 14px;
            margin-bottom: 15px;
        }

        /* CHAT MESSAGES */
        [data-testid="stChatMessage"] {
            background: rgba(22, 15, 35, 0.85);
            border: 1px solid #9E5BC9;
            border-radius: 15px;
            padding: 12px;
            margin-bottom: 10px;

            box-shadow:
                0 0 10px rgba(170, 80, 255, 0.18);
        }

        /* MESSAGE TEXT */
        [data-testid="stChatMessage"] p {
            color: #F8F2FF;
            font-size: 14px;
            line-height: 1.5;
        }

        /* CHAT INPUT */
        [data-testid="stChatInput"] {
            border: 1.5px solid #D66DCB;
            border-radius: 25px;
            background: rgba(30, 20, 48, 0.95);

            box-shadow:
                0 0 10px rgba(220, 100, 255, 0.25);
        }

        [data-testid="stChatInput"] textarea {
            color: white !important;
            background: transparent !important;
        }

        [data-testid="stChatInput"] textarea::placeholder {
            color: #D5B5E8 !important;
        }

        /* CLEAR CONVERSATION */
        div.stButton > button {
            background: transparent;
            color: #E8C5FF;
            border: none;
            font-size: 13px;
        }

        div.stButton > button:hover {
            color: #FF8AD8;
            background: transparent;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    # FLOATING CHAT ICON
    with st.popover("💬", help="Chat with Eido"):

        # CHAT HEADING
        st.markdown(
            f"""
            <div class="chat-heading">
                Eido | {provider} Assistant
            </div>

            <div class="chat-description">
                Your personal utility support assistant 💙
            </div>
            """,
            unsafe_allow_html=True
        )

        # INITIALIZE CHAT HISTORY
        if f"{provider}_messages" not in st.session_state:

            st.session_state[f"{provider}_messages"] = [
                {
                    "role": "assistant",
                    "content": (
                        f"Hello! I'm Eido 💙, your {provider} "
                        "support assistant. How can I help you today? 💙"
                    )
                }
            ]

        # CLEAR CONVERSATION
        if st.session_state[f"{provider}_messages"]:

            if st.button(
                "Clear conversation",
                key=f"{provider}_clear"
            ):
                st.session_state[f"{provider}_messages"] = []
                st.rerun()

        # DISPLAY CHAT HISTORY
        for message in st.session_state[f"{provider}_messages"]:

            with st.chat_message(
                message["role"],
                avatar="🤖" if message["role"] == "assistant" else "👤"
            ):
                st.write(message["content"])

        # CHAT INPUT
        question = st.chat_input(
            "Ask Eido a question...",
            key=f"{provider}_chat_input"
        )

        if question and question.strip():

            # SAVE USER MESSAGE
            st.session_state[f"{provider}_messages"].append(
                {
                    "role": "user",
                    "content": question
                }
            )

            # TEMPORARY ASSISTANT RESPONSE
            response = {
                "answer": (
                    "Thanks for your question! I'm getting ready "
                    "to help you. 💙"
                ),
                "sources": [],
                "found": True
            }

            # SAVE ASSISTANT RESPONSE
            st.session_state[f"{provider}_messages"].append(
                {
                    "role": "assistant",
                    "content": response["answer"],
                    "sources": response["sources"],
                    "found": response["found"]
                }
            )

            st.rerun()

