import streamlit as st
from screens.jps import show_jps
from screens.digicel import show_digicel
from screens.flow import show_flow
from screens.nwc import show_nwc
from components.prototype_notice import show_prototype_notice


st.set_page_config(
    page_title="Eido - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)

selected_provider = st.query_params.get("provider")

def select_provider():
    if selected_provider in ["JPS", "Digicel", "Flow", "NWC"]:
        
        st.markdown(
        """
        <style>
        
        div[data-testid="stButton"] {
            display: flex;
            justify-content: flex-end;
        }
        
        div[data-testid="stButton"] > button {
            background-color: transparent;
            border: none;
            box-shadow: none;
            padding: 5px 10px;
            min-height: 35px;
            width: auto;
            font-size: 14px;
            font-weight: 600;
            white-space: nowrap;
        }
        
        div[data-testid="stButton"] > button:hover {
            background-color: rgba(128, 128, 128, 0.12);
            border: none;
        }
        
        </style>
        
        """,
        unsafe_allow_html=True
        )
        
        spacer1, nav1, nav2, nav3 = st.columns([7, 1, 1, 1])
        
        if "current_page" not in st.session_state:
            st.session_state.current_page = "Support"
        
        with nav1:
            if st.button("Home"):
                st.query_params.clear()
                st.rerun()
        
        with nav2:
            if st.button("Support"):
                st.session_state.current_page = "Support"

        with nav3:
            if st.button("Contact"):
                st.session_state.current_page = "Contact"


def show_welcome_screen():



    banner_left, banner_center, banner_right = st.columns([0.2, 5, 0.2])

    with banner_center:
        st.markdown("""
            <style>
                .stApp{
                    background:
                        radial-gradient(ellipse at 10% 20%, rgba(160, 40, 220, 0.25), transparent 40%),
                        radial-gradient(ellipse at 90% 80%, rgba(255, 70, 130, 0.20), transparent 40%),
                        radial-gradient(ellipse at 80% 10%, rgba(255, 140, 40, 0.15), transparent 35%),
                        #100D19;
                    background-size: 300% 300%;
                    animation: cosmicDrift 3s ease-in-out infinite alternate;
                    color: #F4EEF8;
                    }
                    
                    header[data-testid="stHeader"] {
                        background-color: #100D19;
                    }
                    
                    @keyframes cosmicDrift {
                        0% {
                            background-position: 0% 50%;
                        }
                        100% {
                            background-position: 100% 50%;
                        }
                    }
                    div[data-testid="stImage"] {
                    position: fixed;
                    top: 15px;
                    left: 20px;
                    z-index: 999999;
                    }
                </style>
                """, 
                unsafe_allow_html=True
            )
            
        st.image("assets/eido_logo.png", width=150)
            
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
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                        transition: all 0.3s ease;
                    }
                
                    .jps:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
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
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                        transition: all 0.3s ease;
                    }
                    
                    .digi:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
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
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                        transition: all 0.3s ease;
                    }
                    
                    .flow:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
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
                        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                        transition: all 0.3s ease;
                    }
                    
                    .nwc:hover{
                        transform: translateY(-5px);
                        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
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


        st.divider()
        st.markdown(
            """
            <p style="text-align: center; color: #666; font-size: 13px;">
                🔒 Your privacy matters. Eido is a research prototype and does not access live utility accounts.
            </p>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <p style="text-align: center; color: #888; font-size: 11px;">
                Eido was developed for educational purposes.
            </p>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown(
            """
            <p style ="text-align: center; color: #888; font-size: 11px;">
                Copyright © 2026 Eido Personal. All rights reserved.
            </p>
            """,
            unsafe_allow_html=True
        )

if selected_provider == "JPS":
    select_provider()
    show_jps()
    
elif selected_provider == "Digicel":
    select_provider()
    show_digicel()
    
elif selected_provider == "Flow":
    select_provider()
    show_flow()
    
elif selected_provider == "NWC":
    select_provider()
    show_nwc()
    
else:
    show_welcome_screen()
