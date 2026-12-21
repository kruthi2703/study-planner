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
            background-color: var(--blush);
            background-image: repeating-linear-gradient(
                115deg,
                transparent 0 34px,
                rgba(20, 16, 16, 0.028) 34px 40px,
                transparent 40px 78px,
                rgba(20, 16, 16, 0.018) 78px 82px,
                transparent 82px 132px
            );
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
            position: relative;
            background: var(--cream) !important;
            border: 1px solid var(--ink) !important;
            border-radius: 14px !important;
            box-shadow: 4px 4px 0 var(--ink) !important;
        }

        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"],
        [data-testid="stForm"] {
            padding: 1rem;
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
            border: 1px solid var(--ink);
            border-radius: 16px;
            box-shadow: 4px 4px 0 var(--ink);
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
            stroke: rgba(123, 10, 30, 0.16);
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
            color: var(--cherry);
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

        .task-carried-over {
            display: inline-block;
            margin-left: 0.4rem;
            padding: 0.1rem 0.45rem;
            color: var(--cream);
            background: var(--cherry);
            border: 1px solid var(--ink);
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
            stroke: var(--cherry);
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
            color: var(--cream);
            background: var(--cherry);
            border: 1px solid var(--ink);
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
                rgba(20, 16, 16, 0.72) 6px 8px,
                transparent 8px 13px,
                rgba(20, 16, 16, 0.42) 13px 15px,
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
                rgba(20, 16, 16, 0.66) 40% 49%,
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
                padding: 8.5rem 0.85rem 2rem;
            }

            .disco-corner {
                top: 2.8rem;
                right: 0.7rem;
                width: 88px;
                height: 68px;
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
        """,
        unsafe_allow_html=True,
    )
