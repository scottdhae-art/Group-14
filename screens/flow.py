import streamlit as st



def show_flow():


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