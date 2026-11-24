import streamlit as st

st.set_page_config(
    page_title="Eido - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)

selected_provider = st.query_params.get("provider")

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


if selected_provider == "JPS":
    st.image("https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B", width=200)
    
    st.markdown(
        """
        <h1 style = "text-align: center; "> Welcome to JPS Support! </h1>
        <p style="text-align: center;">
            Your electricity service assistant. Get help understanding your bills,
            electricity services and general enquiries.
        </p>
        """,
        unsafe_allow_html= True
    )
    
    
    
    
    col5, col6, col7 = st.columns(3)
    
    with col5:
        with st.container(border=True):
            st.markdown("### 💡 Electricity-Saving Tips")
            st.write("Learn practical ways to conserve electricity")
    
    with col6:
        with st.container(border=True):
            st.markdown("### 🧾 Understanding Your Bill")
            st.write("Understand your electricity charges, usage and bill breakdown")
    
    with col7:
        with st.container(border=True):
            st.markdown("### ⚡ Outage Reporting")
            st.write("Learn how to report electricity outages and service problems.")
    
    st.markdown("---")

    st.subheader("JPS Support Assistant")

    st.write(
        "Hello! I'm Eido, your JPS support assistant. "
        "How can I help you today?"
    )
    user_question = st.chat_input("Ask EIDO a question...")
    
    if user_question:
        st.chat_message("user").write(user_question)
        st.chat_message("assistant").write(
            "Hey! Welcome to Eido! 💛 "
            "Let's get your question sorted out!"
        )


elif selected_provider == "Digicel":
    
    st.image("https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B", width=200)
    
    st.markdown(
        """
        
        <h1 style = "text-align: center; "> Welcome to Digicel Support </h1>
        <p style = "text-align: center; ">
            Your mobile services assistant. Get help with mobile services, data support and general inquiries.
        </p>
        
        """,
        unsafe_allow_html= True
    )
    col8, col9, col10 = st.columns(3)
    
    with col8:
        with st.container(border=True):
            st.markdown("### Mobile Services")
            st.write("Learn about mobile services and general mobile support.")
    
    with col9:
        with st.container(border=True):
            st.markdown("### Mobile Data Support")
            st.write("Get guidance on mobile data and connectivity")
    
    with col10:
        with st.container(border=True):
            st.markdown("### Account & Service Help")
            st.write("Find general guidance about Digicel Services.")
    
    st.markdown("---")
    
    st.subheader("Digicel Support Assistant")
    
    st.write(
        "Hello! I'm Eido, your mobile support assistant. "
        "How can I help you today?"
    )
    user_question = st.chat_input("Ask EIDO a question...")
        
    if user_question:
        st.chat_message("user").write(user_question)
        st.chat_message("assistant").write(
            "Hey! Welcome to Eido! 💛 "
            "Let's get your question sorted out!"
        )


elif selected_provider == "Flow":
    st.image("https://cdn.bitrefill.com/primg/w360h216/flow-jamaica.webp", width=200)
    
    st.markdown(
            """
            
            <h1 style = "text-align: center; "> Welcome to Flow Support </h1>
            <p style = "text-align: center; ">
                Your Flow assistant. Get help understanding your bills, internet/phone services and general inquiries.
            </p>
            
            """,
            unsafe_allow_html= True
        )
    
    col11, col12, col13 = st.columns(3)
    
    with col11:
        with st.container(border=True):
            st.markdown("### Internet Troubleshooting")
            st.write("Get guidance on common internet connection problems.")
    
    with col12:
        with st.container(border=True):
            st.markdown("### Internet Service Support")
            st.write("Learn more about Flow internet services and general support")
    
    with col13:
        with st.container(border=True):
            st.markdown("### Connectivity Guidance")
            st.write("Find helpful information about connectivity and service issues.")
    
    st.markdown("---")
        
    st.subheader("Flow Support Assistant")
        
    st.write(
        "Hello! I'm Eido, your Flow support assistant. "
        "How can I help you today?"
    )
    user_question = st.chat_input("Ask EIDO a question...")
            
    if user_question:
        st.chat_message("user").write(user_question)
        st.chat_message("assistant").write(
            "Hey! Welcome to Eido! 💛 "
            "Let's get your question sorted out!"
        )



elif selected_provider == "NWC":
    st.image("https://jis.gov.jm/media/nwc-logo.jpg?utm_source=chatgpt.com", width=200)
    st.markdown(
            """
            <h1 style = "text-align: center; "> Welcome to NWC Support </h1>
            <p style = "text-align: center; ">
                Your water service assistant. Get help understanding your bills, water services and general inquiries.
            </p>
            """,
            unsafe_allow_html= True
        )
    
    
    col14, col15, col16 = st.columns(3)
    
    
    with col14:
        with st.container(border=True):
            st.markdown("### Water Service Information")
            st.write("Learn about water services, supply and general inquiries.")
    
    
    with col15:
        with st.container(border=True):
            st.markdown("### Reporting Service Problems")
            st.write("Find guidance on reporting leaks, water disruptions and other service problems.")
    
    
    with col16:
        with st.container(border=True):
            st.markdown("### Water Conservation")
            st.write("Discover practical ways to conserve water and reduce wastage.")
    
    
    st.markdown("---")
        
    st.subheader("National Water Commission Support Assistant")
        
    st.write(
        "Hello! I'm Eido, your water service support assistant. "
        "How can I help you today?"
    )
    user_question = st.chat_input("Ask EIDO a question...")
            
    if user_question:
        st.chat_message("user").write(user_question)
        st.chat_message("assistant").write(
            "Hey! Welcome to Eido! 💛 "
            "Let's get your question sorted out!"
        )

else:
    # HOME SCREEN
    banner_left, banner_center, banner_right = st.columns([1, 2, 1])
    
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