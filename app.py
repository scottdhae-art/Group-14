import os

import streamlit as st
from config import MODES
import base64

from config import MODES
from pathlib import Path

from screens.jps import show_jps
from screens.digicel import show_digicel
from screens.flow import show_flow
from screens.nwc import show_nwc

from components.prototype_notice import show_prototype_notice
from components.theme import apply_divider, show_footer


# PAGE CONFIGURATION
st.set_page_config(
    page_title="Eido - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)


selected_provider = st.query_params.get("provider")
mode = os.environ.get("EIDO_MODE", "production").strip().lower()

if mode not in MODES:
    st.error("Set EIDO_MODE to production or demo and restart Eido.")
    st.stop()
mode = os.environ.get("EIDO_MODE", "production").strip().lower()

if mode not in MODES:
    st.error("Set EIDO_MODE to production or demo and restart Eido.")
    st.stop()



# PROVIDER PAGE NAVIGATION


def select_provider():

    if selected_provider in ["JPS", "Digicel", "Flow", "NWC"]:
    

        st.markdown(
            """
            <style>

            .st-key-navigation_menu
            div[data-testid="stPopover"] > button {

                background-color: transparent !important;
                color: #FFFFFF !important;

                border: 1px solid #C66BDA !important;
                border-radius: 8px !important;

                box-shadow: none !important;

                padding: 8px 18px !important;

                width: auto !important;
                min-width: 90px !important;
                height: 40px !important;

                font-size: 15px !important;
            }

            .st-key-navigation_menu
            div[data-testid="stPopoverBody"] button {

                background-color: #171020 !important;
                color: #FFFFFF !important;

                border: 1px solid #9E5BC9 !important;
                border-radius: 8px !important;

                width: 100% !important;
                min-height: 40px !important;

                box-shadow: none !important;
            }

            .st-key-navigation_menu
            div[data-testid="stPopoverBody"] button:hover {

                background-color: #A64BD6 !important;
                border-color: #FF8AD8 !important;
                color: #FFFFFF !important;
            }

            </style>
            """,
            unsafe_allow_html=True
        )

        if "current_page" not in st.session_state:
            st.session_state.current_page = "Support"

        spacer1, menu_col = st.columns([7, 1])

        with menu_col:

            with st.container(key="navigation_menu"):

                with st.popover("☰"):

                    if st.button(
                        "Home",
                        key=f"{selected_provider}_home"
                    ):
                        st.query_params.clear()
                        st.rerun()

                    if st.button(
                        "Support",
                        key=f"{selected_provider}_support"
                    ):
                        st.session_state.current_page = "Support"

                    if st.button(
                        "Contact",
                        key=f"{selected_provider}_contact"
                    ):
                        st.session_state.current_page = "Contact"



# HOMEPAGE


def show_welcome_screen():

    background_path = (
        Path(__file__).parent / "assets" / "Eido_background.jpeg"
    )

    with open(background_path, "rb") as image_file:
        background_data = base64.b64encode(
            image_file.read()
        ).decode("utf-8")


    st.markdown(
        f"""
        <style>

        
        .stApp {{

            background-image:
                linear-gradient(
                    rgba(5, 3, 18, 0.12),
                    rgba(5, 3, 18, 0.12)
                ),
                url("data:image/jpeg;base64,{background_data}");

            background-size: cover;
            background-position: center top;
            background-repeat: no-repeat;
            background-attachment: fixed;

            color: #FFFFFF;
            min-height: 100vh;
        }}

        header[data-testid="stHeader"] {{
            background: transparent;
        }}

        .block-container {{
            max-width: 1500px;
            padding-top: 0.5rem;
            padding-bottom: 1rem;
        }}

        .brand-banner {{

            display: flex;
            align-items: center;
            justify-content: center;

            gap: 25px;

            width: 100%;

            padding-top: 30px;
            padding-bottom: 20px;

            margin-bottom: 25px;
        }}

        .brand-name {{

            font-size: 85px;
            font-weight: 800;
            letter-spacing: 3px;

            background: linear-gradient(
                90deg,
                #FF5BDA,
                #B64BFF,
                #FF5BDA
            );

            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;

            text-shadow:
                0 0 18px rgba(210, 65, 255, 0.45);

            margin: 0;
        }}

        .brand-divider {{

            width: 3px;
            height: 85px;

            background: linear-gradient(
                to bottom,
                #D64AFF,
                #FF9B45
            );

            box-shadow:
                0 0 12px rgba(255, 80, 220, 0.8);
        }}

        .brand-welcome {{

            font-size: 65px;
            font-weight: 300;

            color: #FFFFFF;

            margin: 0;

            text-shadow:
                0 0 12px rgba(255, 255, 255, 0.2);
        }}

        .welcome-section {{

            text-align: center;

            margin-top: 35px;
            margin-bottom: 30px;
        }}

        .welcome-section h1 {{

            color: #FFFFFF;

            font-size: 40px;
            font-weight: 800;

            margin-bottom: 18px;

            text-shadow:
                0 0 10px rgba(205, 90, 255, 0.7),
                0 0 20px rgba(205, 90, 255, 0.35);
        }}

        .welcome-section h3 {{

            color: #D7DCEB;

            font-size: 24px;
            font-weight: 650;

            margin-bottom: 15px;
        }}

        .welcome-section p {{

            color: #D8D2E0;

            font-size: 16px;
            margin-bottom: 0;
        }}

        .provider-heading {{

            text-align: center;

            color: #FFFFFF;

            font-size: 30px;
            font-weight: 750;

            margin-top: 35px;
            margin-bottom: 28px;

            text-shadow:
                0 0 10px rgba(205, 90, 255, 0.45);
        }}

        .provider-grid {{

            display: grid;

            grid-template-columns: repeat(4, minmax(0, 1fr));

            gap: 18px;

            width: 100%;
        }}

        .provider-card {{

            display: flex;

            justify-content: center;
            align-items: center;

            height: 150px;

            padding: 20px;

            background: rgba(15, 10, 30, 0.72);

            border-radius: 15px;

            text-decoration: none !important;

            transition: all 0.3s ease;

            backdrop-filter: blur(5px);
        }}

        .provider-card img {{

            width: 220px;
            height: 110px;

            object-fit: contain;
            display: block;
            margin: auto;
        }}

        .jps-card {{

            border: 2px solid #F5E77A;

            box-shadow:
                0 0 10px rgba(255, 235, 100, 0.4);
        }}

        .jps-card:hover {{

            transform: translateY(-6px);

            box-shadow:
                0 0 15px rgba(255, 235, 100, 0.8),
                0 0 30px rgba(255, 235, 100, 0.4);
        }}

        .digicel-card {{

            border: 2px solid #FF55CB;

            box-shadow:
                0 0 10px rgba(255, 70, 190, 0.4);
        }}

        .digicel-card:hover {{

            transform: translateY(-6px);

            box-shadow:
                0 0 15px rgba(255, 70, 190, 0.8),
                0 0 30px rgba(255, 70, 190, 0.4);
        }}

        .flow-card {{

            border: 2px solid #55D9FF;

            box-shadow:
                0 0 10px rgba(60, 200, 255, 0.4);
        }}

        .flow-card:hover {{

            transform: translateY(-6px);

            box-shadow:
                0 0 15px rgba(60, 200, 255, 0.8),
                0 0 30px rgba(60, 200, 255, 0.4);
        }}

        .nwc-card {{

            border: 2px solid #9E73FF;

            box-shadow:
                0 0 10px rgba(155, 100, 255, 0.4);
        }}

        .nwc-card:hover {{

            transform: translateY(-6px);

            box-shadow:
                0 0 15px rgba(155, 100, 255, 0.8),
                0 0 30px rgba(155, 100, 255, 0.4);
        }}

        @media (max-width: 900px) {{

            .provider-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}

            .brand-name {{
                font-size: 60px;
            }}

            .brand-welcome {{
                font-size: 45px;
            }}
        }}

        @media (max-width: 550px) {{

            .provider-grid {{
                grid-template-columns: 1fr;
            }}

            .brand-banner {{
                gap: 12px;
            }}

            .brand-name {{
                font-size: 38px;
            }}

            .brand-welcome {{
                font-size: 30px;
            }}

            .brand-divider {{
                height: 55px;
            }}

            .welcome-section h1 {{
                font-size: 30px;
            }}

            .welcome-section h3 {{
                font-size: 18px;
            }}
        }}

        </style>
        """,
        unsafe_allow_html=True
    )



    st.html("""
    <div class="brand-banner">

        <h1 class="brand-name">
            EIDO
        </h1>

        <div class="brand-divider"></div>

        <h2 class="brand-welcome">
            Welcome
        </h2>

    </div>
    """)


    st.html("""
    <div class="welcome-section">

        <h1>
            Welcome to Eido!
        </h1>

        <h3>
            Your AI Customer Assistant for Jamaica's Utility Services.
        </h3>

        <p>
            Get quick, reliable answers about your services,
            bills, and more — all in one place.
        </p>

    </div>
    """)


    st.html("""
    <div class="provider-heading">
        Choose Your Utility Provider
    </div>
    """)
    
    
    flow_path = Path(__file__).parent / "assets" / "flow_logo.svg"
    nwc_path = Path(__file__).parent / "assets" / "nwc_logo.png"

    with open(flow_path, "rb") as file:
        flow_logo = base64.b64encode(file.read()).decode("utf-8")

    with open(nwc_path, "rb") as file:
        nwc_logo = base64.b64encode(file.read()).decode("utf-8")


    st.html(f"""
    <div class="provider-grid">

        <a href="?provider=JPS"
            class="provider-card jps-card">

            <img
                src="https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
                alt="JPS Logo"
            >

        </a>

        <a href="?provider=Digicel"
            class="provider-card digicel-card">

            <img
                src="https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
                alt="Digicel Logo"
            >

        </a>

        <a href="?provider=Flow"
            class="provider-card flow-card">

            <img
                src="data:image/svg+xml;base64,{flow_logo}"
                alt="Flow Logo"
            >

        </a>

        <a href="?provider=NWC"
            class="provider-card nwc-card">

            <img
                src="data:image/png;base64,{nwc_logo}"
                alt="NWC Logo"
            >

        </a>

    </div>
    """)


    st.html("""
    <p style="
        text-align: center;
        color: #D8D2E0;
        font-size: 13px;
        margin-top: 12px;
    ">
        Select your provider above to get started.
    </p>
    """)


    apply_divider()
    show_footer()


# APPLICATION ROUTING


if selected_provider == "JPS":

    select_provider()
    show_jps(mode=modemode=mode)

elif selected_provider == "Digicel":

    select_provider()
    show_digicel(mode=modemode=mode)

elif selected_provider == "Flow":

    select_provider()
    show_flow(mode=modemode=mode)

elif selected_provider == "NWC":

    select_provider()
    show_nwc(mode=modemode=mode)

else:
    apply_theme()

    if mode == "demo":
        show_prototype_notice()
    
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
            st.image("assets/eido_logo.png", width=100)
    
    show_welcome_screen()
    
    if mode == "demo":
        show_prototype_notice()
