
import streamlit as st

from modules.bill_calculator import calculate_bill
from modules.bill_reader import read_uploaded_bill
from modules.bill_details import extract_bill_details, get_missing_fields
from modules.electricity_faq import (
    ELECTRICITY_FAQS,
    answer_electricity_question
)
from modules.jps_tariffs import (
    get_jps_customer_types,
    get_jps_tariff_profile
)


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="EIDO - Smart Utility Assistant",
    page_icon="💡",
    layout="wide"
)


# ==========================================================
# PROVIDER INFORMATION
# ==========================================================

PROVIDERS = {
    "JPS": {
        "logo": "https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
    },
    "Digicel": {
        "logo": "https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
    },
    "Flow": {
        "logo": "https://cdn.bitrefill.com/primg/w360h216/flow-jamaica.webp"
    },
    "NWC": {
        "logo": "https://jis.gov.jm/media/nwc-logo.jpg?utm_source=chatgpt.com"
    }
}


# ==========================================================
# LANDING PAGE
# ==========================================================

def show_landing_page():

    banner_left, banner_center, banner_right = st.columns([1, 2, 1])

    with banner_center:

        st.markdown(
            """
            <div style="text-align: center;">
                <h1>Welcome to Eido!</h1>
                <h3>Your AI Customer Assistant for Jamaica's Utility Services.</h3>
                <p>
                    Get quick, reliable answers about your services,
                    bills, and more — all in one place.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        """
        <h2 style="text-align: center;">
            Choose Your Utility Provider
        </h2>
        <p style="text-align: center;">
            Select your provider below to get started.
        </p>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <style>
            .provider-card {
                background-color: white;
                padding: 25px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
                transition: all 0.3s ease;
                height: 150px;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .provider-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 8px 20px rgba(0, 0, 0, 0.15);
            }

            .provider-card img {
                width: 100%;
                height: 120px;
                object-fit: contain;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(
            """
            <a href="?provider=JPS" style="text-decoration: none;">
                <div class="provider-card">
                    <img
                        src="https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
                        alt="JPS Logo">
                </div>
            </a>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <a href="?provider=Digicel" style="text-decoration: none;">
                <div class="provider-card">
                    <img
                        src="https://cdn.brandfetch.io/idSjsHlTo-/w/820/h/257/theme/dark/logo.png?c=1dxbfHSJFAPEGdCLU4o5B"
                        alt="Digicel Logo">
                </div>
            </a>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            """
            <a href="?provider=Flow" style="text-decoration: none;">
                <div class="provider-card">
                    <img
                        src="https://cdn.bitrefill.com/primg/w360h216/flow-jamaica.webp"
                        alt="Flow Logo">
                </div>
            </a>
            """,
            unsafe_allow_html=True
        )

    with col4:

        st.markdown(
            """
            <a href="?provider=NWC" style="text-decoration: none;">
                <div class="provider-card">
                    <img
                        src="https://jis.gov.jm/media/nwc-logo.jpg?utm_source=chatgpt.com"
                        alt="NWC Logo">
                </div>
            </a>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown(
        """
        <p style="text-align: center; color: #666; font-size: 13px;">
            🔒 Your privacy matters. Eido is a research prototype
            and does not access live utility accounts.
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


# ==========================================================
# JPS CUSTOMER CATEGORY
# ==========================================================

def show_jps_customer_information():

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

    return customer_type, tariff_profile


# ==========================================================
# ASK EIDO - ELECTRICITY QUESTIONS
# ==========================================================

def show_electricity_faq():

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


# ==========================================================
# CUSTOMER BILL UPLOAD AND READING
# ==========================================================

def show_jps_bill_reader(customer_type, tariff_profile):

    st.subheader("Upload and Read Your Utility Bill")

    st.write(
        "Upload your JPS utility bill in PDF, JPG or PNG format. "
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

                # BILL INFORMATION VALIDATION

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

                # BILL CALCULATOR AND COMPARISON

                st.subheader("Bill Calculator and Verification")

                units_text = bill_details["units_used"]
                amount_text = bill_details["total_amount_due"]

                if (
                    units_text != "Not found"
                    and amount_text != "Not found"
                ):

                    try:

                        units_used = float(
                            str(units_text).replace(",", "").strip()
                        )

                        uploaded_amount = float(
                            str(amount_text)
                            .replace(",", "")
                            .replace("$", "")
                            .replace("JMD", "")
                            .strip()
                        )

                        if units_used < 0 or uploaded_amount < 0:
                            raise ValueError(
                                "Negative bill values are invalid."
                            )

                        st.write(
                            f"**Selected JPS customer category:** "
                            f"{customer_type}"
                        )

                        st.write(
                            f"**JPS rate class:** "
                            f"{tariff_profile['rate_class']}"
                        )

                        calculated_bill = calculate_bill(units_used)

                        estimated_total = calculated_bill["total_bill"]

                        difference = uploaded_amount - estimated_total

                        st.write(
                            f"**Units extracted from bill:** "
                            f"{units_used:,.2f} kWh"
                        )

                        st.write(
                            f"**Amount on uploaded bill:** "
                            f"JMD ${uploaded_amount:,.2f}"
                        )

                        st.write(
                            f"**Demonstration estimate:** "
                            f"JMD ${estimated_total:,.2f}"
                        )

                        st.write(
                            f"**Difference:** "
                            f"JMD ${difference:,.2f}"
                        )

                        st.warning(
                            "This is only a demonstration comparison. "
                            "The calculator uses sample rates and a "
                            "sample tax assumption. It does not yet "
                            "calculate the official JPS tariff for "
                            "your selected customer category."
                        )

                        st.caption(
                            "Actual JPS bills may include energy "
                            "charges, fuel charges, IPP variable "
                            "charges, customer charges, FX adjustments "
                            "and applicable taxes. These values can "
                            "change between billing periods."
                        )

                    except (ValueError, TypeError):

                        st.warning(
                            "EIDO could not calculate a reliable "
                            "comparison because the extracted units "
                            "or bill amount are not valid numbers. "
                            "Please check the original bill."
                        )

                else:

                    st.warning(
                        "The calculator cannot run because EIDO "
                        "could not identify both the electricity "
                        "consumption and total amount due. "
                        "Please check the uploaded bill."
                    )

                st.divider()

                # ORIGINAL EXTRACTED BILL TEXT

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


# ==========================================================
# PROVIDER PAGE
# ==========================================================

def show_provider_page(provider):

    st.button(
        "← Back to Provider Selection",
        on_click=return_to_landing_page
    )

    st.divider()

    st.image(
        PROVIDERS[provider]["logo"],
        width=200
    )

    st.title(f"EIDO - {provider} Customer Assistant")

    if provider == "JPS":

        customer_type, tariff_profile = show_jps_customer_information()

        st.divider()

        show_electricity_faq()

        st.divider()

        show_jps_bill_reader(customer_type, tariff_profile)

    elif provider == "Digicel":

        st.subheader("Digicel Customer Support")

        st.info(
            "Digicel has been added as a selectable provider. "
            "Its bill-reading, account information and calculation "
            "features are still being developed."
        )

        st.write(
            "EIDO will support Digicel-specific customer questions "
            "and bill analysis in a future development stage."
        )

    elif provider == "Flow":

        st.subheader("Flow Customer Support")

        st.info(
            "Flow has been added as a selectable provider. "
            "Its bill-reading, account information and calculation "
            "features are still being developed."
        )

        st.write(
            "EIDO will support Flow-specific customer questions "
            "and bill analysis in a future development stage."
        )

    elif provider == "NWC":

        st.subheader("NWC Customer Support")

        st.info(
            "NWC has been added as a selectable provider. "
            "Its water bill-reading and calculation features "
            "are still being developed."
        )


# ==========================================================
# RETURN TO LANDING PAGE
# ==========================================================

def return_to_landing_page():

    st.query_params.clear()


# ==========================================================
# MAIN APPLICATION
# ==========================================================

selected_provider = st.query_params.get("provider")

if selected_provider in PROVIDERS:

    show_provider_page(selected_provider)

else:

    show_landing_page()
