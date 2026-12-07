import streamlit as st
from components.bill_upload import show_bill_upload
from components.demo_billing import show_demo_billing
from components.chat_interface import show_chat_interface
from modules.bill_calculator import MAX_DEMO_USAGE_KWH, SampleBill
from components.theme import apply_divider
from components.theme import show_footer


def show_sample_bill():
    with st.expander("Fictional JPS sample bill"):
        st.caption("Demonstration data. Rates and charges are fictional and for classroom use only.")
        try:
            sample = SampleBill.load()
        except (OSError, ValueError, KeyError, TypeError):
            st.error("The fictional sample bill could not be loaded.")
            return

        usage = st.number_input(
            "Sample electricity usage (kWh)",
            min_value=0.0,
            max_value=float(MAX_DEMO_USAGE_KWH),
            value=float(sample.usage_kwh),
            step=1.0,
            format="%.2f",
            key="jps_sample_usage",
        )
        try:
            bill = sample.calculate(usage)
        except ValueError as error:
            st.error(str(error))
            return
        st.write(f"Energy charge at JMD {sample.energy_rate:.2f}/kWh · JMD {bill.energy_charge:,.2f}")
        st.write(f"Fixed charge · JMD {bill.fixed_charge:,.2f}")
        st.write(f"Subtotal · JMD {bill.subtotal:,.2f}")
        st.write(f"Sample tax ({sample.tax_rate:.0%}) · JMD {bill.tax:,.2f}")
        st.metric("Fictional total", f"JMD {bill.total:,.2f}")


def show_jps(*, mode="production"):

    st.markdown(
        """
        <style>

        /* MAIN BACKGROUND */
        .stApp {
            background:
                radial-gradient(
                    ellipse at 0% 70%,
                    rgba(190, 65, 255, 0.16),
                    transparent 30%
                ),
                radial-gradient(
                    ellipse at 100% 40%,
                    rgba(255, 65, 180, 0.14),
                    transparent 30%
                ),
                #080711;

            color: #FFFFFF;
        }

        /* REMOVE DEFAULT HEADER BACKGROUND */
        header[data-testid="stHeader"] {
            background: transparent;
        }

        /* MAIN CONTENT WIDTH */
        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        /* WELCOME HEADING */
        .welcome-title {
            text-align: center;
            color: #FFF9EE;
            font-size: 46px;
            font-weight: 800;
            text-shadow:
                0 0 8px rgba(255, 255, 255, 0.25),
                0 0 20px rgba(190, 120, 255, 0.18);
            margin-bottom: 15px;
        }

        /* DESCRIPTION */
        .welcome-description {
            text-align: center;
            color: #E5DFED;
            font-size: 18px;
            margin-bottom: 35px;
        }

        /* FEATURE CARD CONTAINER */
        .feature-card {
            background: rgba(20, 15, 30, 0.85);
            border: 1.5px solid #C66BDA;
            border-radius: 15px;
            padding: 25px 20px;
            min-height: 145px;
            box-shadow:
                0 0 8px rgba(220, 100, 255, 0.25),
                0 0 18px rgba(255, 90, 190, 0.12);
            transition: 0.3s ease;
        }

        /* CARD HOVER EFFECT */
        .feature-card:hover {
            border-color: #FF8AD8;
            box-shadow:
                0 0 12px rgba(255, 100, 210, 0.45),
                0 0 25px rgba(180, 90, 255, 0.25);
            transform: translateY(-4px);
        }

        /* CARD TITLES */
        .feature-card h3 {
            color: #FFF5FF;
            font-size: 23px;
            margin-top: 0;
            margin-bottom: 18px;
        }

        /* CARD DESCRIPTIONS */
        .feature-card p {
            color: #E5DFED;
            font-size: 16px;
            line-height: 1.6;
            margin-bottom: 0;
        }

        /* DIVIDER */
        .custom-divider {
            height: 1px;
            background: linear-gradient(
                to right,
                transparent,
                #C66BDA,
                #FF8AD8,
                transparent
            );
            margin-top: 55px;
            margin-bottom: 35px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    st.image(
            "https://cdn.brandfetch.io/id8Wii_Vrl/w/2015/h/684/theme/light/logo.png?c=1dxbfHSJFAPEGdCLU4o5B",
            width=170
        )

    # WELCOME SECTION
    st.markdown(
        """
        <h1 class="welcome-title">
            Welcome to JPS Support!
        </h1>

        <p class="welcome-description">
            Your electricity service assistant.
            Get help understanding your bills,
            electricity services and general enquiries.
        </p>
        """,
        unsafe_allow_html=True
    )

    # FEATURE CARDS
    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <h3>💡 Electricity-Saving Tips</h3>
                <p>
                    Learn practical ways to conserve electricity
                    and reduce your monthly electricity bill.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <h3>🧾 Understanding Your Bill</h3>
                <p>
                    Understand your electricity charges,
                    usage and bill breakdown.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <h3>⚡ Outage Reporting</h3>
                <p>
                    Learn how to report electricity outages
                    and service problems.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # CHATBOT
    if mode == "demo":
        show_sample_bill()
        show_demo_billing()
    show_chat_interface("JPS", mode=mode)
    show_bill_upload("JPS", mode=mode)
    
    # DIVIDER
    apply_divider()
    
    # FOOTER
    show_footer()
