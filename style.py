from textwrap import dedent

import streamlit as st


def apply_styles(theme: str = "Chic", mode: str = "Light") -> None:
    """Apply the Study Planner's custom colors, typography, and layout."""
    palettes = {
        ("Chic", "Light"): {
            "background": "#E8C4C4",
            "card": "#FBF5EC",
            "text": "#141010",
            "accent": "#7B0A1E",
            "hover": "#650719",
            "outline": "#141010",
            "accent_text": "#FBF5EC",
            "heading": "#7B0A1E",
        },
        ("Chic", "Dark"): {
            "background": "#261B1E",
            "card": "#35252A",
            "text": "#FBF5EC",
            "accent": "#E88C9D",
            "hover": "#F0A5B2",
            "outline": "#FBF5EC",
            "accent_text": "#261B1E",
            "heading": "#E88C9D",
        },
        ("Soft", "Light"): {
            "background": "#CFE8F3",
            "card": "#D4EDD9",
            "text": "#1F3A44",
            "accent": "#F9D976",
            "hover": "#F2CB4D",
            "outline": "#1F3A44",
            "accent_text": "#1F3A44",
            "heading": "#1F3A44",
        },
        ("Soft", "Dark"): {
            "background": "#172D36",
            "card": "#27413C",
            "text": "#EAF5F5",
            "accent": "#F9D976",
            "hover": "#FFE89B",
            "outline": "#CFE8F3",
            "accent_text": "#1F3A44",
            "heading": "#EAF5F5",
        },
    }
    if theme not in {"Chic", "Soft"}:
        theme = "Chic"
    if mode not in {"Light", "Dark"}:
        mode = "Light"

    palette = palettes[(theme, mode)]
    page_pattern = (
        """repeating-linear-gradient(
            115deg,
            transparent 0 34px,
            color-mix(in srgb, var(--ink) 3%, transparent) 34px 40px,
            transparent 40px 78px,
            color-mix(in srgb, var(--ink) 2%, transparent) 78px 82px,
            transparent 82px 132px
        )"""
        if theme == "Chic"
        else "none"
    )
    theme_variables = f"""
        :root {{
            --blush: {palette['background']};
            --cream: {palette['card']};
            --ink: {palette['text']};
            --cherry: {palette['accent']};
            --accent-hover: {palette['hover']};
            --outline: {palette['outline']};
            --accent-text: {palette['accent_text']};
            --heading: {palette['heading']};
            --page-pattern: {page_pattern};
            color-scheme: {mode.lower()};
        }}
    """

    html = (
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Permanent+Marker&family=Playfair+Display:ital,wght@1,500;1,600;1,700&display=swap');

        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: var(--blush);
            background-image: var(--page-pattern);
            background-size: 300px 240px;
            background-attachment: fixed;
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
            padding: 11rem clamp(1rem, 5vw, 3.5rem) 4rem;
        }

        .disco-corner {
            position: fixed;
            z-index: 2;
            top: 2.8rem;
            right: 1.5rem;
            width: 150px;
            height: 110px;
            pointer-events: none !important;
        }

        .disco-corner * {
            pointer-events: none !important;
        }

        .soft-header-art {
            position: fixed;
            z-index: 1;
            top: 0;
            right: 0;
            width: min(440px, 42vw);
            height: 180px;
            overflow: hidden;
            background:
                radial-gradient(ellipse at 72% 24%, rgba(249, 217, 118, 0.48), transparent 40%),
                radial-gradient(ellipse at 48% 30%, rgba(207, 232, 243, 0.92), transparent 52%),
                radial-gradient(ellipse at 82% 72%, rgba(212, 237, 217, 0.82), transparent 50%);
            pointer-events: none !important;
        }

        .soft-header-art * {
            pointer-events: none !important;
        }

        .soft-header-art svg {
            width: 100%;
            height: 100%;
            opacity: 0.9;
        }

        .hanging-ball {
            transform-box: fill-box;
            transform-origin: top center;
            animation: gentle-sway 7s ease-in-out infinite;
        }

        .hanging-ball.secondary {
            animation-delay: -2.5s;
        }

        .twinkle {
            transform-box: fill-box;
            transform-origin: center;
            animation: soft-twinkle 3.2s ease-in-out infinite;
        }

        .twinkle.secondary {
            animation-delay: -1.6s;
        }

        @keyframes gentle-sway {
            0%, 100% { transform: rotate(-1.5deg); }
            50% { transform: rotate(1.5deg); }
        }

        @keyframes soft-twinkle {
            0%, 100% { opacity: 0.48; }
            50% { opacity: 0.9; }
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

        /* Keep Streamlit's icon font so icon names never show as text */
        [data-testid="stIconMaterial"],
        [data-testid="stExpanderIcon"],
        [data-testid="stExpanderIcon"] *,
        [data-testid="stExpander"] summary [class*="st-"][aria-hidden="true"],
        span[class*="material-symbols"] {
            font-family: "Material Symbols Rounded", "Material Symbols Outlined" !important;
            font-style: normal !important;
            font-weight: 400 !important;
            font-feature-settings: "liga" !important;
            letter-spacing: normal !important;
            text-transform: none !important;
            white-space: nowrap !important;
        }

        /* Draw our own expander arrow so it never depends on the icon font */
        [data-testid="stExpander"] summary [data-testid="stIconMaterial"] {
            display: none !important;
        }

        [data-testid="stExpander"] summary::before {
            content: "▸";
            margin-right: 0.6rem;
            font-family: sans-serif !important;
            color: var(--ink);
        }

        [data-testid="stExpander"] details[open] > summary::before {
            content: "▾";
        }

        h1 {
            color: var(--heading) !important;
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
            position: relative;
            background: var(--cream) !important;
            border: 1px solid var(--outline) !important;
            border-radius: 14px !important;
            box-shadow: 4px 4px 0 var(--outline) !important;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
        [data-testid="stForm"] {
            padding: 1rem;
        }

        /* Flat, Notion-like add rows inside the day card */
        [class*="st-key-week-day-"] [data-testid="stForm"],
        [class*="st-key-subject-card-"] [data-testid="stForm"] {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
        }

        [class*="st-key-week-day-"] [data-testid="stForm"]::before,
        [class*="st-key-week-day-"] [data-testid="stForm"]::after,
        [class*="st-key-subject-card-"] [data-testid="stForm"]::before,
        [class*="st-key-subject-card-"] [data-testid="stForm"]::after {
            display: none !important;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"].st-key-week-day-today {
            border: 2px solid var(--cherry) !important;
            box-shadow: 5px 5px 0 var(--cherry) !important;
        }

        .today-task-progress {
            display: flex;
            align-items: center;
            gap: 1.25rem;
            width: fit-content;
            max-width: 100%;
            margin: 0 0 1.5rem;
            padding: 1rem 1.4rem;
            background: var(--cream);
            border: 1px solid var(--outline);
            border-radius: 16px;
            box-shadow: 4px 4px 0 var(--outline);
        }

        .today-task-ring {
            position: relative;
            flex: 0 0 150px;
            width: 150px;
            height: 150px;
        }

        .today-task-ring svg {
            width: 100%;
            height: 100%;
        }

        .today-task-ring-track,
        .today-task-ring-value {
            fill: none;
            stroke-width: 11;
        }

        .today-task-ring-track {
            stroke: color-mix(in srgb, var(--cherry) 20%, transparent);
        }

        .today-task-ring-value {
            stroke: var(--cherry);
            stroke-linecap: round;
        }

        .today-task-ring-center {
            position: absolute;
            inset: 0;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 0.1rem;
            pointer-events: none;
        }

        .today-task-ring-center strong {
            color: var(--heading);
            font-family: "Playfair Display", serif;
            font-size: 2.2rem;
            line-height: 1;
        }

        .today-task-ring-center span,
        .today-task-progress-copy span {
            color: var(--ink);
            font-size: 0.85rem;
        }

        .today-task-progress-copy {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }

        .today-task-progress-copy strong {
            color: var(--ink);
            font-family: "Playfair Display", serif;
            font-size: 1.15rem;
            font-style: italic;
        }

        .study-clock {
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 1.5rem 0;
        }

        .study-clock strong {
            color: var(--heading);
            font-size: clamp(3rem, 14vw, 6rem);
            font-variant-numeric: tabular-nums;
            line-height: 1;
        }

        .task-carried-over {
            display: inline-block;
            margin-left: 0.4rem;
            padding: 0.1rem 0.45rem;
            color: var(--accent-text);
            background: var(--cherry);
            border: 1px solid var(--outline);
            border-radius: 999px;
            font-size: 0.7rem;
            font-weight: 700;
        }

        .week-day-title {
            display: flex;
            align-items: center;
            gap: 0.7rem;
            min-height: 2.8rem;
            margin-bottom: 0.5rem;
        }

        .week-day-title svg {
            width: 2.7rem;
            height: 2.7rem;
            flex: 0 0 2.7rem;
            fill: none;
            stroke: var(--heading);
            stroke-linecap: round;
            stroke-linejoin: round;
            stroke-width: 1.7;
            pointer-events: none;
        }

        .week-day-title h3 {
            margin: 0;
        }

        .week-today-badge {
            display: inline-block;
            margin-left: 0.45rem;
            padding: 0.18rem 0.55rem;
            color: var(--accent-text);
            background: var(--cherry);
            border: 1px solid var(--outline);
            border-radius: 999px;
            font-family: "DM Sans", sans-serif;
            font-size: 0.68rem;
            font-style: normal;
            font-weight: 700;
            vertical-align: middle;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]::before,
        [data-testid="stForm"]::before,
        [data-testid="stMetric"]::before {
            position: absolute;
            top: 0;
            right: 0;
            left: 0;
            height: 5px;
            background-color: var(--cream);
            background-image: repeating-linear-gradient(
                112deg,
                transparent 0 6px,
                color-mix(in srgb, var(--ink) 72%, transparent) 6px 8px,
                transparent 8px 13px,
                color-mix(in srgb, var(--ink) 42%, transparent) 13px 15px,
                transparent 15px 20px
            );
            content: "";
            pointer-events: none !important;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]::after,
        [data-testid="stForm"]::after,
        [data-testid="stMetric"]::after {
            position: absolute;
            right: 0;
            bottom: 0;
            left: 0;
            height: 6px;
            background-color: var(--cream);
            background-image: radial-gradient(
                ellipse at center,
                transparent 30%,
                color-mix(in srgb, var(--ink) 66%, transparent) 40% 49%,
                transparent 58%
            );
            background-size: 16px 7px;
            content: "";
            opacity: 0.72;
            pointer-events: none !important;
        }

        [data-testid="stDataFrame"],
        [data-testid="stVegaLiteChart"] {
            overflow: hidden;
            border: 1px solid var(--outline);
            border-radius: 12px;
            background: var(--cream);
            box-shadow: 3px 3px 0 var(--outline);
        }

        [data-testid="stDataFrame"] *,
        [data-testid="stVegaLiteChart"] text {
            color: var(--ink) !important;
            fill: var(--ink) !important;
        }

        [data-testid="stVegaLiteChart"] svg,
        [data-testid="stVegaLiteChart"] canvas {
            background: var(--cream) !important;
        }

        [data-testid="stMetric"] {
            padding: 1rem;
        }

        [data-testid="stAlert"] {
            color: var(--ink);
            background: var(--cream) !important;
            border: 1px solid var(--outline);
            border-left: 4px solid var(--heading);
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
            border: 1px solid var(--outline);
            border-radius: 8px;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"],
        [role="listbox"],
        [role="option"] {
            color: var(--ink) !important;
            background: var(--cream) !important;
        }

        [data-baseweb="tab-list"] {
            border-bottom: 1px solid var(--outline);
        }

        [data-baseweb="tab"] {
            color: var(--ink) !important;
        }

        [data-baseweb="tab"][aria-selected="true"] {
            color: var(--heading) !important;
            border-bottom-color: var(--heading) !important;
        }

        .stButton > button,
        .stFormSubmitButton > button {
            min-height: 2.7rem;
            color: var(--accent-text) !important;
            background: var(--cherry) !important;
            border: 1px solid var(--outline) !important;
            border-radius: 999px;
            box-shadow: 3px 3px 0 var(--outline);
            font-family: "DM Sans", sans-serif;
            font-weight: 700;
            transition: transform 120ms ease, box-shadow 120ms ease;
        }

        .stButton > button *,
        .stFormSubmitButton > button * {
            color: var(--accent-text) !important;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            color: var(--accent-text) !important;
            background: var(--accent-hover) !important;
            border-color: var(--outline) !important;
            box-shadow: 1px 1px 0 var(--outline);
            transform: translate(2px, 2px);
        }

        .stButton > button:focus-visible,
        .stFormSubmitButton > button:focus-visible {
            outline: 3px solid var(--outline);
            outline-offset: 3px;
        }

        .stApp:has(.soft-header-art)
        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]::before,
        .stApp:has(.soft-header-art)
        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]::after,
        .stApp:has(.soft-header-art) [data-testid="stForm"]::before,
        .stApp:has(.soft-header-art) [data-testid="stForm"]::after,
        .stApp:has(.soft-header-art) [data-testid="stMetric"]::before,
        .stApp:has(.soft-header-art) [data-testid="stMetric"]::after {
            display: none !important;
        }

        .stApp:has(.soft-header-art) .disco-corner {
            display: none !important;
        }

        @media (max-width: 640px) {
            .block-container {
                padding: 8.5rem 0.85rem 2rem;
            }

            .disco-corner {
                top: 2.8rem;
                right: 0.7rem;
                width: 88px;
                height: 68px;
            }

            .soft-header-art {
                width: 210px;
                height: 110px;
                opacity: 0.78;
            }

            .today-task-progress {
                gap: 0.8rem;
                padding: 0.75rem 1rem;
            }

            .today-task-ring {
                flex-basis: 118px;
                width: 118px;
                height: 118px;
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

        @media (prefers-reduced-motion: reduce) {
            .hanging-ball,
            .twinkle {
                animation: none !important;
            }

            .stButton > button,
            .stFormSubmitButton > button {
                transition: none !important;
            }
        }
        </style>
        """.replace("</style>", f"{theme_variables}</style>")
        + (
            dedent("""
        <div class="disco-corner" aria-hidden="true">
            <svg viewBox="0 0 180 130" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
                <defs>
                    <radialGradient id="mirror-ball" cx="32%" cy="28%" r="75%">
                        <stop offset="0" stop-color="#FBF5EC"/>
                        <stop offset=".58" stop-color="#E8C4C4"/>
                        <stop offset="1" stop-color="#7B0A1E"/>
                    </radialGradient>
                    <pattern id="mirror-tiles" width="8" height="8" patternUnits="userSpaceOnUse">
                        <path d="M0 0H8M0 0V8" fill="none" stroke="#141010" stroke-opacity=".3" stroke-width=".7"/>
                    </pattern>
                    <clipPath id="large-ball-clip"><circle cx="48" cy="58" r="20"/></clipPath>
                    <clipPath id="small-ball-clip"><circle cx="120" cy="48" r="14"/></clipPath>
                </defs>
                <g class="hanging-ball">
                    <path d="M48 0V37" fill="none" stroke="#141010" stroke-width="1.2"/>
                    <circle cx="48" cy="58" r="20" fill="url(#mirror-ball)" stroke="#141010" stroke-width="1.2"/>
                    <g clip-path="url(#large-ball-clip)">
                        <rect x="27" y="37" width="42" height="42" fill="url(#mirror-tiles)"/>
                    </g>
                    <path d="M37 48A13 13 0 0 1 49 40" fill="none" stroke="#FBF5EC" stroke-opacity=".85" stroke-width="2"/>
                </g>
                <g class="hanging-ball secondary">
                    <path d="M120 0V33" fill="none" stroke="#141010" stroke-width="1"/>
                    <circle cx="120" cy="48" r="14" fill="url(#mirror-ball)" stroke="#141010" stroke-width="1"/>
                    <g clip-path="url(#small-ball-clip)">
                        <rect x="105" y="33" width="30" height="30" fill="url(#mirror-tiles)"/>
                    </g>
                    <path d="M113 41A8 8 0 0 1 121 36" fill="none" stroke="#FBF5EC" stroke-opacity=".85" stroke-width="1.5"/>
                </g>
                <path class="twinkle" d="M93 71L96 79L104 82L96 85L93 93L90 85L82 82L90 79Z" fill="#7B0A1E"/>
                <path class="twinkle secondary" d="M151 37L153 43L159 45L153 47L151 53L149 47L143 45L149 43Z" fill="#141010"/>
                <circle cx="78" cy="30" r="1.7" fill="#7B0A1E"/>
                <circle cx="156" cy="70" r="1.4" fill="#7B0A1E"/>
            </svg>
        </div>
        """)
            if theme == "Chic"
            else dedent("""
        <div class="soft-header-art" aria-hidden="true">
            <svg viewBox="0 0 440 180" xmlns="http://www.w3.org/2000/svg">
                <path d="M188 141c35-30 71-45 119-39 42 5 75 28 110 43v35H188Z"
                      fill="#D4EDD9" opacity=".8"/>
                <path d="M202 151c50-24 93-20 142-6 28 8 49 18 73 35H202Z"
                      fill="#CFE8F3" opacity=".9"/>
                <circle cx="319" cy="74" r="44" fill="#F9D976" opacity=".86"/>
                <path d="M319 21v-9m0 124v-9m53-53h10m-126 0h10m90-38 7-7m-88 88 7-7m74 0 7 7m-88-88 7 7"
                      fill="none" stroke="#F9D976" stroke-width="3" stroke-linecap="round"/>
                <path d="M367 162c8-32 9-63 2-93m0 12c-14-20-29-24-42-21 7 15 20 24 40 27m-33-2c-12-17-25-20-37-17 7 14 18 21 35 23m38-18c11-20 25-26 39-23-6 16-18 25-37 30m-1 16c14-17 28-19 39-14-8 14-20 20-37 20"
                      fill="none" stroke="#1F3A44" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
        </div>
        """)
        )
    )
    st.markdown(dedent(html).strip(), unsafe_allow_html=True)
