import os

import streamlit as st
from config import MODES
from screens.jps import show_jps
from screens.digicel import show_digicel
from screens.flow import show_flow
from screens.nwc import show_nwc
from components.prototype_notice import show_prototype_notice
from components.theme import apply_theme
from components.theme import show_footer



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


def select_provider():

    if selected_provider in ["JPS", "Digicel", "Flow", "NWC"]:

        # NAVIGATION STYLING
        st.markdown(
            """
            <style>

            /* NAVIGATION MENU BUTTON */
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

            /* NAVIGATION DROPDOWN BUTTONS */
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

            /* NAVIGATION HOVER EFFECT */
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

            # NAVIGATION CONTAINER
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



def show_welcome_screen():



    banner_left, banner_center, banner_right = st.columns([0.2, 5, 0.2])

    with banner_center:
        
        
        st.markdown(
            """
            <div style="text-align: center;">
                <h1>Welcome to Eido!</h1>
                <h3>Your AI Customer Assistant for Jamaica's Utility Services.</h3>
                <p>Get quick, reliable answers about your services, bills, and more — all in one place.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <h2 style="text-align: center;">Choose Your Utility Provider</h2>
            <p style="text-align: center;">Select your provider below to get started.</p>
            """,
            unsafe_allow_html=True
        )
        col1, col2, col3, col4 = st.columns(4)

        st.write("")
        with col1:
        
            st.markdown(
            
                """
                <a href="?provider=JPS" style="text-decoration: none;">
                    <div class='jps'>
                        <img src="https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B" alt="JPS Logo">
                    </div>
                </a>
            
                <style>
                    .jps{
                        background-color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        border: 1px solid rgba(192, 68, 255, 0.65);
                        box-shadow: 0 0 12px rgba(192, 68, 255, 0.35);
                        transition: all 0.3s ease;
                    }
                
                    .jps:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 22px rgba(255, 90, 180, 0.4);
                    }
                
                    .jps img {
                        width: 70%;
                        height: 120px;
                        object-fit: contain;
                    }
                </style>
                """,
                unsafe_allow_html= True
            )



        with col2:
            
            st.markdown(
                
                """
                <a href="?provider=Digicel" style="text-decoration: none;">
                    <div class='digi'>
                        <img src="https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B" alt="Digicel Logo">
                    </div>
                </a>
            
                <style>
                    .digi{
                        background-color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        border: 1px solid rgba(192, 68, 255, 0.65);
                        box-shadow: 0 0 12px rgba(192, 68, 255, 0.35);
                        transition: all 0.3s ease;
                    }
                    
                    .digi:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 22px rgba(255, 90, 180, 0.4);
                    }
                    
                    
                    .digi img {
                        width: 70%;
                        height: 120px;
                        object-fit: contain;
                    }
                </style>
                """,
                unsafe_allow_html= True
            )



        with col3:
            st.markdown(
                
                """
                <a href="?provider=Flow" style="text-decoration: none;">
                    <div class='flow'>
                        <img src="https://cdn.bitrefill.com/primg/w360h216/flow-jamaica.webp" alt="Flow Logo" width="150">
                    </div>
                </a>
                
                <style>
                    .flow{
                        background-color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        border: 1px solid rgba(192, 68, 255, 0.65);
                        box-shadow: 0 0 12px rgba(192, 68, 255, 0.35);
                        transition: all 0.3s ease;
                    }
                    
                    .flow:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 22px rgba(255, 90, 180, 0.4);
                    }
                    
                    .flow img {
                        width: 150%;
                        height: 120px;
                        object-fit: contain;
                    }
                </style>
                """,
                unsafe_allow_html= True
            )



        with col4:
            st.markdown(
                """
                <a href="?provider=NWC" style="text-decoration: none;">
                    <div class='nwc'>
                        <img src="https://jis.gov.jm/media/nwc-logo.jpg?utm_source=chatgpt.com" alt="NWC Logo">
                    </div>
                </a>
                
                <style>
                    .nwc{
                        background-color: white;
                        padding: 25px;
                        border-radius: 15px;
                        text-align: center;
                        border: 1px solid rgba(192, 68, 255, 0.65);
                        box-shadow: 0 0 12px rgba(192, 68, 255, 0.35);
                        transition: all 0.3s ease;
                    }
                    
                    .nwc:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 22px rgba(255, 90, 180, 0.4);
                    }
                    .nwc img {
                        width: 130%;
                        height: 120px;
                        object-fit: contain;
                    }
                </style>
                """,
                unsafe_allow_html= True
            )


        st.markdown(
            """
            <style>
                @keyframes movingGlow {
                    0% {
                        background-position: 0% 50%;
                    }
                    100% {
                        background-position: 200% 50%;
                    }
                }

                .footer-divider {
                    width: 100%;
                    height: 2px;
                    margin: 28px auto 38px;
                    background: linear-gradient(
                        90deg,
                        transparent,
                        #C044FF,
                        #FF5AB4,
                        transparent,
                        #C044FF
                    );
                    background-size: 200% 100%;
                    animation: movingGlow 4s linear infinite;
                    box-shadow: 0 0 8px rgba(192, 68, 255, 0.5);
                }
            </style>

            <div class="footer-divider"></div>
            """,
            unsafe_allow_html=True
        )

        show_footer()

if selected_provider == "JPS":
    select_provider()
    show_jps(mode=mode)
    
elif selected_provider == "Digicel":
    select_provider()
    show_digicel(mode=mode)
    
elif selected_provider == "Flow":
    select_provider()
    show_flow(mode=mode)
    
elif selected_provider == "NWC":
    select_provider()
    show_nwc(mode=mode)
    
else:
    apply_theme()

    if mode == "demo":
        show_prototype_notice()
    
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
            st.image("assets/eido_logo.png", width=100)
    
    show_welcome_screen()
