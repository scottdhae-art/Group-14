import streamlit as st
import base64

from pathlib import Path
from components.bill_upload import show_bill_upload
from components.chat_interface import show_chat_interface
from components.theme import apply_divider
from components.theme import show_footer



def show_flow(*, mode="production"):

    st.markdown(
        """
        <style>

        /* MAIN BACKGROUND */
        .stApp {
            background:
                radial-gradient(
                    ellipse at 0% 70%,
                    rgba(190, 65, 255, 0.16),
                    transparent 30%
                ),
                radial-gradient(
                    ellipse at 100% 40%,
                    rgba(255, 65, 180, 0.14),
                    transparent 30%
                ),
                #080711;

            color: #FFFFFF;
        }

        /* HEADER */
        header[data-testid="stHeader"] {
            background: transparent;
        }

        /* MAIN CONTENT */
        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* WELCOME HEADING */
        .welcome-title {
            text-align: center;
            color: #FFF9EE;
            font-size: 46px;
            font-weight: 800;
            text-shadow:
                0 0 8px rgba(255, 255, 255, 0.25),
                0 0 20px rgba(190, 120, 255, 0.18);
            margin-bottom: 15px;
        }

        /* DESCRIPTION */
        .welcome-description {
            text-align: center;
            color: #E5DFED;
            font-size: 18px;
            margin-bottom: 35px;
        }

        /* FEATURE CARDS */
        .feature-card {
            background: rgba(20, 15, 30, 0.85);
            border: 1.5px solid #C66BDA;
            border-radius: 15px;
            padding: 25px 20px;
            min-height: 145px;

            box-shadow:
                0 0 8px rgba(220, 100, 255, 0.25),
                0 0 18px rgba(255, 90, 190, 0.12);

            transition: 0.3s ease;
        }

        /* CARD HOVER */
        .feature-card:hover {
            border-color: #FF8AD8;

            box-shadow:
                0 0 12px rgba(255, 100, 210, 0.45),
                0 0 25px rgba(180, 90, 255, 0.25);

            transform: translateY(-4px);
        }

        /* CARD TITLES */
        .feature-card h3 {
            color: #FFF5FF;
            font-size: 23px;
            margin-top: 0;
            margin-bottom: 18px;
        }

        /* CARD DESCRIPTIONS */
        .feature-card p {
            color: #E5DFED;
            font-size: 16px;
            line-height: 1.6;
            margin-bottom: 0;
        }

        /* DIVIDER */
        .custom-divider {
            height: 1px;

            background: linear-gradient(
                to right,
                transparent,
                #C66BDA,
                #FF8AD8,
                transparent
            );

            margin-top: 55px;
            margin-bottom: 35px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


    # LOAD TRANSPARENT FLOW LOGO
    flow_path = Path(__file__).parent.parent / "assets" / "flow_logo.svg"

    with open(flow_path, "rb") as file:
        flow_logo = base64.b64encode(file.read()).decode("utf-8")

    # DISPLAY FLOW LOGO
    st.html(f"""
    <div style="
        display: flex;
        justify-content: center;
        align-items: center;
        margin-bottom: 20px;
    ">
        <img
            src="data:image/svg+xml;base64,{flow_logo}"
            alt="Flow Logo"
            style="
                width: 250px;
                height: auto;
                object-fit: contain;
            "
        >
    </div>
    """)

    # WELCOME SECTION
    st.markdown(
        """
        <h1 class="welcome-title">
            Welcome to Flow Support!
        </h1>

        <p class="welcome-description">
            Your Flow assistant.
            Get help understanding your bills,
            internet/phone services and general enquiries.
        </p>
        """,
        unsafe_allow_html=True
    )

    # FEATURE CARDS
    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <h3>🌐 Internet Troubleshooting</h3>
                <p>
                    Get guidance on common internet
                    connection problems.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <h3>📡 Internet Service Support</h3>
                <p>
                    Learn more about Flow internet
                    services and general support.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <h3>📱 Connectivity Guidance</h3>
                <p>
                    Find helpful information about
                    connectivity and service issues.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # CHATBOT
    show_chat_interface("Flow", mode=mode)
    show_bill_upload("Flow", mode=mode)
    
    # DIVIDER
    apply_divider()
    
    # FOOTER
    show_footer()

