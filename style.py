import streamlit as st


def apply_styles() -> None:
    """Apply the Study Planner's custom colors, typography, and layout."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Permanent+Marker&family=Playfair+Display:ital,wght@1,500;1,600;1,700&display=swap');

        :root {
            --blush: #E8C4C4;
            --cream: #FBF5EC;
            --ink: #141010;
            --cherry: #7B0A1E;
        }

        .stApp,
        [data-testid="stAppViewContainer"] {
            background: var(--blush);
            color: var(--ink);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stSidebar"] {
            background: var(--cream);
        }

        .block-container {
            max-width: 1080px;
            padding: 2rem clamp(1rem, 5vw, 3.5rem) 4rem;
        }

        html,
        body,
        [class*="st-"],
        input,
        textarea,
        button {
            color: var(--ink);
            font-family: "DM Sans", sans-serif;
        }

        h1 {
            color: var(--cherry) !important;
            font-family: "Permanent Marker", cursive !important;
            font-size: clamp(2.5rem, 6vw, 4rem);
            line-height: 1.1;
            letter-spacing: 0.01em;
        }

        h2,
        h3,
        h4 {
            color: var(--ink);
            font-family: "Playfair Display", serif !important;
            font-style: italic;
            font-weight: 600;
        }

        p,
        label,
        [data-testid="stMarkdownContainer"] {
            color: var(--ink);
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
        [data-testid="stForm"],
        [data-testid="stMetric"] {
            background: var(--cream) !important;
            border: 1px solid var(--ink) !important;
            border-radius: 14px !important;
            box-shadow: 4px 4px 0 var(--ink) !important;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
        [data-testid="stForm"] {
            padding: 1rem;
        }

        [data-testid="stDataFrame"],
        [data-testid="stVegaLiteChart"] {
            overflow: hidden;
            border: 1px solid var(--ink);
            border-radius: 12px;
            background: var(--cream);
            box-shadow: 3px 3px 0 var(--ink);
        }

        [data-testid="stMetric"] {
            padding: 1rem;
        }

        [data-testid="stAlert"] {
            color: var(--ink);
            background: var(--cream) !important;
            border: 1px solid var(--ink);
            border-left: 4px solid var(--cherry);
            border-radius: 10px;
        }

        [data-testid="stAlert"] > div {
            color: var(--ink);
            background: var(--cream) !important;
            border: 0 !important;
            border-radius: inherit;
        }

        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        [data-baseweb="select"] > div,
        [data-baseweb="input"] > div,
        textarea {
            color: var(--ink);
            background: var(--cream);
            border: 1px solid var(--ink);
            border-radius: 8px;
        }

        .stButton > button,
        .stFormSubmitButton > button {
            min-height: 2.7rem;
            color: var(--cream) !important;
            background: var(--cherry) !important;
            border: 1px solid var(--ink) !important;
            border-radius: 999px;
            box-shadow: 3px 3px 0 var(--ink);
            font-family: "DM Sans", sans-serif;
            font-weight: 700;
            transition: transform 120ms ease, box-shadow 120ms ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            color: var(--cream) !important;
            background: #650719 !important;
            border-color: var(--ink) !important;
            box-shadow: 1px 1px 0 var(--ink);
            transform: translate(2px, 2px);
        }

        .stButton > button:focus-visible,
        .stFormSubmitButton > button:focus-visible {
            outline: 3px solid var(--ink);
            outline-offset: 3px;
        }

        @media (max-width: 640px) {
            .block-container {
                padding: 1.25rem 0.85rem 2rem;
            }

            h1 {
                font-size: clamp(2.2rem, 11vw, 3rem);
            }

            h2 {
                font-size: 1.6rem;
            }

            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap;
                gap: 0.65rem;
            }

            [data-testid="stHorizontalBlock"] > [data-testid="column"] {
                flex: 1 1 100% !important;
                width: 100% !important;
                min-width: 100% !important;
            }

            [data-testid="stButton"],
            [data-testid="stFormSubmitButton"] {
                width: 100% !important;
            }

            .stButton > button,
            .stFormSubmitButton > button {
                width: 100% !important;
                min-height: 2.8rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
