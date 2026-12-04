import re

import streamlit as st
from modules.backend import MAX_QUESTION_LENGTH, answer_utility_question
from modules.response_handler import SENSITIVE_PROMPT
from modules.support_routing import SUGGESTIONS


MARKDOWN_PUNCTUATION = re.compile(r"([\\`*_{}\[\]()#+\-.!|>~<])")


def show_chat_interface(provider, *, mode="production"):
    name = provider or "Utility"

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

    panel = st.popover("💬", help="Chat with Eido") if provider else st.container(border=True)
    with panel:

        # CHAT HEADING
        st.markdown(
            f"""
            <div class="chat-heading">
                Eido | {name} Assistant
            </div>

            <div class="chat-description">
                Your personal utility support assistant 💙
            </div>
            """,
            unsafe_allow_html=True
        )

        if mode == "demo":
            st.caption("Demonstration mode · Fictional source material")

        # INITIALIZE CHAT HISTORY
        history_key = f"{name}_{mode}_messages"
        messages = st.session_state.setdefault(
            history_key,
            [
                {
                    "role": "assistant",
                    "content": (
                        f"Hello! I'm Eido 💙, your {name} "
                        "support assistant. How can I help you today? 💙"
                    )
                }
            ]
        )

        # CLEAR CONVERSATION
        if messages:
            if st.button(
                "Clear conversation",
                key=f"{name}_clear"
            ):
                messages.clear()
                st.rerun()

        # DISPLAY CHAT HISTORY
        for message in messages:

            with st.chat_message(
                message["role"],
                avatar="🤖" if message["role"] == "assistant" else "👤"
            ):
                st.markdown(MARKDOWN_PUNCTUATION.sub(r"\\\1", message["content"]))
                engine_labels = {
                    "tfidf": "Retrieval-only assistance",
                    "qwen": "Local Qwen assistance",
                    "hybrid": "Hybrid AI assistance",
                    "hybrid_retrieval": "Hybrid retrieval assistance",
                    "mixed": "Local AI and retrieval assistance",
                }
                if label := engine_labels.get(message.get("engine")):
                    st.caption(label)
                if message.get("sources"):
                    with st.expander("Sources"):
                        for source in message["sources"]:
                            title = source["title"] or source["filename"]
                            location = f"{source['filename']} · page {source['page']}"
                            if source.get("content_kind") == "prepared_summary":
                                location = f"Project-prepared summary · {source['source_section']}"
                            st.text(
                                f"{title}\n{location}\n"
                                f"{source['passage_id']}"
                            )
                            if source["source_url"]:
                                st.markdown(f"[Open source]({source['source_url']})")
                for referral in message.get("referrals", ()):
                    st.markdown(f"[{referral['label']}]({referral['url']})")

        suggested_provider = provider.upper() if provider else st.selectbox(
            "Utility for suggested questions", list(SUGGESTIONS), key="eido_home_suggestion_provider",
        )
        suggested = dict(SUGGESTIONS[suggested_provider])
        selected = st.selectbox(
            "Suggested utility questions", ["Choose a topic", *suggested], key=f"{name}_suggestion",
        )
        use_suggestion = st.button("Ask suggested question", key=f"{name}_ask_suggestion", disabled=selected not in suggested)
        keyword = mode == "demo" and st.checkbox(
            "Keyword fallback · partial demonstration", key=f"{name}_keyword_fallback",
        )
        question = st.chat_input(
            "Ask Eido a question...",
            key=f"{name}_chat_input",
            max_chars=MAX_QUESTION_LENGTH,
        )
        if use_suggestion:
            question = suggested[selected]
        if question and question.strip():
            response = answer_utility_question(question, provider, mode=mode, keyword=keyword, fallback_keyword=True)
            shown_question = (
                "[Private account question omitted]"
                if SENSITIVE_PROMPT.search(question) or response["reason"] in {"account_specific", "urgent_safety", "human_support"}
                else question
            )
            messages.extend([
                {"role": "user", "content": shown_question},
                {
                    "role": "assistant",
                    "content": response["answer"],
                    "sources": response["sources"],
                    "engine": response.get("engine") if response["sources"] else None,
                    "referrals": response.get("referrals", []),
                },
            ])
            st.rerun()

