
import streamlit as st
from modules.bill_calculator import calculate_bill

st.set_page_config(
    page_title="EIDO - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)

st.title("EIDO - Smart Utility Assistant")

st.write(
    "Welcome to EIDO, your AI-powered "
    "customer support assistant."
)

st.subheader("Select Your Utility Provider")

provider = st.selectbox(
    "Choose a provider:",
    ["JPS", "Digicel", "Flow", "NWC"]
)

st.divider()

# AI Customer Support Section
st.subheader("Ask EIDO")

question = st.text_input(
    "How can EIDO assist you today?"
)

if st.button("Ask EIDO"):
    if question.strip():
        st.info(
            "The AI response system is currently "
            "under development."
        )
    else:
        st.warning("Please enter a question.")

st.divider()

# Electricity Bill Calculator
st.subheader("Electricity Bill Calculator")

st.write(
    "Enter your electricity consumption "
    "to calculate your estimated bill."
)

units_used = st.number_input(
    "Electricity usage (kWh)",
    min_value=0.0,
    step=1.0
)

if st.button("Calculate Electricity Bill"):
    bill = calculate_bill(units_used)

    st.write("### Bill Breakdown")

    st.write(f"Energy Charge: JMD ${bill['energy_charge']:,.2f}")
    st.write(f"Fuel Charge: JMD ${bill['fuel_charge']:,.2f}")
    st.write(f"Service Charge: JMD ${bill['service_charge']:,.2f}")
    st.write(f"Fixed Adjustment: JMD ${bill['fixed_adjustment']:,.2f}")
    st.write(f"Subtotal: JMD ${bill['subtotal']:,.2f}")
    st.write(f"Tax: JMD ${bill['tax']:,.2f}")

    st.success(
        f"Total Estimated Bill: JMD ${bill['total_bill']:,.2f}"
    )
