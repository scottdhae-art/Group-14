import streamlit as st
from components.chat_interface import show_chat_interface

def show_nwc():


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
    
    show_chat_interface("NWC")
