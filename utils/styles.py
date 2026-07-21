import streamlit as st


def apply_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1450px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        [data-testid="stAppViewContainer"] {
            background: linear-gradient(
                135deg,
                #F7FBFC 0%,
                #EEF7F8 50%,
                #F5FAFB 100%
            );
        }

        [data-testid="stSidebar"] {
            background: #E4F0F3;
            border-right: 1px solid #C8DEE3;
        }

        [data-testid="stMetric"] {
            background: rgba(255, 255, 255, 0.88);
            border: 1px solid #D5E5E9;
            border-radius: 14px;
            padding: 16px;
        }

        div[data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.80);
            border: 1px solid #D1E2E6;
            border-radius: 16px;
            padding: 20px;
        }

        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button {
            border-radius: 10px;
            font-weight: 700;
        }

        h1, h2, h3 {
            color: #172733;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
