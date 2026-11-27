
import streamlit as st


def apply_theme():

    st.markdown(
        """
        <style>

        .stApp {
            background:
                radial-gradient(
                    ellipse at 10% 35%,
                    rgba(170, 35, 180, 0.30),
                    transparent 38%
                ),
                radial-gradient(
                    ellipse at 90% 55%,
                    rgba(105, 35, 190, 0.28),
                    transparent 40%
                ),
                radial-gradient(
                    ellipse at 20% 100%,
                    rgba(130, 30, 170, 0.20),
                    transparent 35%
                ),
                #08050D;

            color: #FFFFFF;
        }

        
        header[data-testid="stHeader"] {
            background: transparent;
        }

        
        .block-container {
            padding-top: 2rem;
            padding-bottom: 1rem;
        }
        
        
        
        .welcome-section {
            text-align: center;
            margin-top: 65px;
            margin-bottom: 38px;
        }

        .welcome-section h1 {
            color: #FFFFFF;
            font-size: 52px;
            font-weight: 800;
            margin-bottom: 12px;
        }

        .welcome-section h3 {
            color: #FFFFFF;
            font-size: 27px;
            font-weight: 700;
            margin-bottom: 16px;
        }

        .welcome-section p {
            color: #D8D2E0;
            font-size: 18px;
        }
        
        
        .provider-heading {
            text-align: center;
            color: #FFFFFF;
            font-size: 30px;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .provider-subheading {
            text-align: center;
            color: #D8D2E0;
            font-size: 16px;
            margin-bottom: 30px;
        }
        
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_divider():
    
    st.markdown(
                """
                <style>
                    @keyframes movingGlow {
                        0% {
                            background-position: 0% 50%;
                        }
                        100% {
                            background-position: 200% 50%;
                        }
                    }
    
                    .footer-divider {
                        width: 100%;
                        height: 2px;
                        margin: 28px auto 38px;
                        background: linear-gradient(
                            90deg,
                            transparent,
                            #C044FF,
                            #FF5AB4,
                            transparent,
                            #C044FF
                        );
                        background-size: 200% 100%;
                        animation: movingGlow 4s linear infinite;
                        box-shadow: 0 0 8px rgba(192, 68, 255, 0.5);
                    }
                </style>
    
                <div class="footer-divider"></div>
                """,
                unsafe_allow_html=True
            )


def show_footer():

        st.markdown(
            """
            <p style="text-align: center; color: #C8BED6; font-size: 13px;">
                🔒 Your privacy matters. Eido is a research prototype and does not access live utility accounts.
            </p>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <p style="text-align: center; color: #A99CB9; font-size: 11px;">
                Eido was developed for educational purposes.
            </p>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown(
            """
            <p style ="text-align: center; color: #A99CB9; font-size: 11px;">
                Copyright © 2026 Eido Personal. All rights reserved.
            </p>
            """,
            unsafe_allow_html=True
        )
