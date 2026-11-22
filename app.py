
import streamlit as st

from modules.bill_reader import read_uploaded_bill
from modules.bill_details import extract_bill_details, get_missing_fields
from modules.bill_verification import verify_bill_charges
from modules.electricity_faq import (
    ELECTRICITY_FAQS,
    answer_electricity_question
)
from modules.jps_tariffs import (
    get_jps_customer_types,
    get_jps_tariff_profile
)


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

# ==========================================================
# UTILITY PROVIDER SELECTION
# ==========================================================

st.subheader("Select Your Utility Provider")

provider = st.selectbox(
    "Choose a provider:",
    ["JPS", "Digicel", "Flow", "NWC"]
)

# ==========================================================
# JPS CUSTOMER CATEGORY
# ==========================================================

customer_type = None
tariff_profile = None

if provider == "JPS":

    st.subheader("JPS Customer Information")

    customer_type = st.selectbox(
        "Select your customer category:",
        get_jps_customer_types()
    )

    tariff_profile = get_jps_tariff_profile(customer_type)

    if tariff_profile:

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "JPS Rate Class",
                tariff_profile["rate_class"]
            )

        with col2:
            st.metric(
                "GCT Rate",
                f"{tariff_profile['gct_rate'] * 100:.0f}%"
            )

        st.caption(tariff_profile["description"])

        st.info(
            "These details identify your customer category "
            "and applicable GCT setting. They are not a "
            "complete calculation of your JPS electricity bill."
        )

st.divider()

# ==========================================================
# ASK EIDO - ELECTRICITY QUESTIONS
# ==========================================================

st.subheader("Ask EIDO")

st.write(
    "Have a question about electricity? "
    "Type your question or select one of our common questions."
)

selected_question = st.selectbox(
    "Common electricity questions:",
    ["Select a question"] + list(ELECTRICITY_FAQS.keys())
)

customer_question = st.text_input(
    "Or type your own question:",
    placeholder="Example: Why is my electricity bill so high?"
)

if st.button("Ask EIDO"):

    if customer_question.strip():

        answer = answer_electricity_question(customer_question)

        st.write("### EIDO's Answer")
        st.info(answer)

    elif selected_question != "Select a question":

        answer = answer_electricity_question(selected_question)

        st.write("### EIDO's Answer")
        st.info(answer)

    else:

        st.warning("Please select or type a question.")

st.divider()

# ==========================================================
# CUSTOMER BILL UPLOAD AND READING
# ==========================================================

st.subheader("Upload and Read Your Utility Bill")

st.write(
    "Upload your utility bill in PDF, JPG or PNG format. "
    "EIDO will extract and identify information from your bill."
)

uploaded_bill = st.file_uploader(
    "Choose your bill",
    type=["pdf", "jpg", "jpeg", "png"],
    accept_multiple_files=False
)

if uploaded_bill is not None:

    st.success("Your bill was uploaded successfully!")

    st.write(f"File name: {uploaded_bill.name}")
    st.write(f"File size: {uploaded_bill.size / 1024:.2f} KB")

    if uploaded_bill.type in ["image/jpeg", "image/png"]:

        st.write("### Bill Preview")

        st.image(
            uploaded_bill,
            caption="Uploaded Customer Bill",
            width="stretch"
        )

    if st.button("Read My Bill"):

        with st.spinner("EIDO is reading your bill..."):

            extracted_text = read_uploaded_bill(uploaded_bill)

        if extracted_text.startswith(
            ("Image reading error:", "PDF reading error:", "Unsupported")
        ):

            st.error(extracted_text)

        elif extracted_text.strip():

            st.success("Bill text extracted successfully!")

            bill_details = extract_bill_details(extracted_text)

            # ==================================================
            # CUSTOMER BILL INFORMATION
            # ==================================================

            st.subheader("Customer Bill Information")

            st.write(
                f"**Customer Name:** "
                f"{bill_details['customer_name']}"
            )

            st.write(
                f"**Account Number:** "
                f"{bill_details['account_number']}"
            )

            st.write(
                f"**Utility Provider:** "
                f"{bill_details['utility_provider']}"
            )

            st.write(
                f"**Billing Period:** "
                f"{bill_details['billing_period']}"
            )

            st.write(
                f"**Due Date:** "
                f"{bill_details['due_date']}"
            )

            st.write(
                f"**Electricity Consumption:** "
                f"{bill_details['units_used']} kWh"
            )

            st.write(
                f"**Total Amount Due:** "
                f"JMD ${bill_details['total_amount_due']}"
            )

            st.divider()

            # ==================================================
            # BILL INFORMATION VALIDATION
            # ==================================================

            st.subheader("Bill Information Validation")

            missing_fields = get_missing_fields(bill_details)

            if missing_fields:

                st.warning(
                    "Some important information could not be "
                    "identified from this bill."
                )

                st.write("**Missing information:**")

                for field in missing_fields:
                    st.write(f"- {field}")

                st.info(
                    "Please check the original bill to confirm "
                    "the missing information."
                )

            else:

                st.success(
                    "All required bill information was identified."
                )

            st.divider()

            # ==================================================
            # EXTRACTED BILL CHARGES
            # ==================================================

            st.subheader("Extracted Bill Charges")

            charge_fields = {
                "energy_charge": "Energy Charge",
                "fuel_charge": "Fuel Charge",
                "ipp_variable_charge": "IPP Variable Charge",
                "customer_charge": "Customer Charge",
                "fx_adjustment": "FX Adjustment",
                "gct": "GCT"
            }

            for field, label in charge_fields.items():

                value = bill_details.get(field, "Not found")

                if value != "Not found":

                    st.write(
                        f"**{label}:** JMD ${value}"
                    )

                else:

                    st.write(
                        f"**{label}:** Not identified"
                    )

            st.divider()

            # ==================================================
            # BILL CHARGE VERIFICATION
            # ==================================================

            st.subheader("JPS Bill Charge Verification")

            if provider == "JPS":

                verification = verify_bill_charges(bill_details)

                st.write(verification["message"])

                if verification["status"] == "Match":

                    st.success("Bill charges match the total.")

                    st.metric(
                        "Extracted Charges Total",
                        f"JMD ${verification['charge_total']:,.2f}"
                    )

                    st.metric(
                        "Bill Total",
                        f"JMD ${verification['bill_total']:,.2f}"
                    )

                    st.metric(
                        "Difference",
                        f"JMD ${verification['difference']:,.2f}"
                    )

                elif verification["status"] == "Mismatch":

                    st.error("Bill charge mismatch detected.")

                    st.metric(
                        "Extracted Charges Total",
                        f"JMD ${verification['charge_total']:,.2f}"
                    )

                    st.metric(
                        "Bill Total",
                        f"JMD ${verification['bill_total']:,.2f}"
                    )

                    st.metric(
                        "Difference",
                        f"JMD ${verification['difference']:,.2f}"
                    )

                else:

                    st.warning(verification["message"])

                    if verification["charge_total"] is not None:

                        st.write(
                            f"**Charges identified so far:** "
                            f"JMD ${verification['charge_total']:,.2f}"
                        )

                    if verification["bill_total"] is not None:

                        st.write(
                            f"**Bill total:** "
                            f"JMD ${verification['bill_total']:,.2f}"
                        )

                    if verification["missing_charges"]:

                        st.write("**Charges not identified:**")

                        for charge in verification["missing_charges"]:
                            st.write(f"- {charge}")

            else:

                st.info(
                    "The current charge verification module "
                    "is configured for JPS bills."
                )

            st.caption(
                "Verification checks whether the extracted "
                "individual charges add up to the extracted bill "
                "total. It does not independently confirm that "
                "JPS applied the correct tariff or tax."
            )

            st.divider()

            # ==================================================
            # ORIGINAL EXTRACTED BILL TEXT
            # ==================================================

            st.subheader("Original Extracted Bill Text")

            st.text_area(
                "Text found in your bill:",
                value=extracted_text,
                height=300
            )

        else:

            st.warning(
                "No readable text was found. "
                "The bill may be a scanned PDF or an unclear image."
            )
