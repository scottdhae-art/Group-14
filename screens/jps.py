import streamlit as st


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