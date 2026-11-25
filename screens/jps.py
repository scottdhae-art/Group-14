import streamlit as st
from components.chat_interface import show_chat_interface

def show_jps():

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
    
    show_chat_interface("JPS")