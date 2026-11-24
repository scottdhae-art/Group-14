import streamlit as st


def show_digicel():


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