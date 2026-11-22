import streamlit as st

st.set_page_config(
    page_title="EIDO - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)

selected_provider = st.query_params.get("provider")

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
    
    with st.sidebar:
        st.title("EIDO 😇")
        st.divider()
        
        st.subheader("Navigation")
        
        page = st.radio(
            "Select a section:",
            ["Chat", "Sample Bill", "About Eido", "Help & Support"]
        )
        
        if page == "Chat":
            st.title("How can we help you today?")
        
        
        elif page == "Sample Bill":
            st.title("Sample Electricity Bill")
        
        elif page == "About Eido":
            st.title("About Eido")
        
        elif page == "Help & Support":
            st.title("Help & Support")
    
    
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
            "Hey! Welcome to EIDO! 💛 "
            "Let's get your question sorted out!"
        )


elif selected_provider == "Digicel":
    st.image("https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B", width=200)
    st.markdown(
        """
        <h1 style = "text-align: center; "> Welcome to Digicel Support </h1>
        <p style = "text-align: center; ">
            Your Digicel assistant. Get help understanding your bills, internet services and general inquiries.
        </p>
        """,
        unsafe_allow_html= True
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