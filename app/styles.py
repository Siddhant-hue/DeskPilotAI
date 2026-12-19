
import streamlit as st


def apply_custom_styles():
    st.markdown(
        """
        <style>
        /* ==========================================
           DESKPILOT AI — OBSIDIAN NEON THEME
           ========================================== */

        :root {
            color-scheme: dark !important;

            --bg: #0B111B;
            --sidebar: #101A28;
            --surface: #152233;
            --surface-hover: #1B2B3E;
            --border: #26384B;

            --text: #F2F7FC;
            --muted: #AFC0D2;

            --teal: #35D6C3;
            --cyan: #48B8F5;
            --amber: #F5B84B;
            --coral: #FF7777;
            --green: #4BD69B;
        }

        /* ==========================================
           MAIN APPLICATION
           ========================================== */

        html, body, .stApp {
            background: var(--bg) !important;
            color: var(--text) !important;
        }

        .stApp {
            color-scheme: dark !important;
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(
                    circle at 85% 5%,
                    rgba(53, 214, 195, 0.08),
                    transparent 28%
                ),
                var(--bg) !important;
        }

        [data-testid="stHeader"] {
            background: rgba(11, 17, 27, 0.95) !important;
        }

        /* ==========================================
           SIDEBAR
           ========================================== */

        [data-testid="stSidebar"] {
            background: var(--sidebar) !important;
            border-right: 1px solid var(--border);
        }

        [data-testid="stSidebar"] * {
            color: var(--text) !important;
        }

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label {
            color: var(--muted) !important;
        }

        /* ==========================================
           TYPOGRAPHY
           ========================================== */

        h1, h2, h3, h4, h5, h6 {
            color: var(--text) !important;
            letter-spacing: -0.4px;
        }

        p, li, label {
            color: var(--muted);
        }

        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {
            color: var(--muted) !important;
        }

        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p {
            color: #D5E1ED !important;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] * {
            color: #9FB1C4 !important;
        }

        /* ==========================================
           METRIC CARDS
           ========================================== */

        [data-testid="stMetric"] {
            background: linear-gradient(
                145deg,
                #192A3D,
                #142131
            ) !important;
            border: 1px solid var(--border);
            border-radius: 15px;
            padding: 18px;
            transition: all 0.25s ease;
        }

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] * {
            color: var(--muted) !important;
        }

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] * {
            color: #F5FAFF !important;
        }

        [data-testid="stMetricDelta"] {
            color: var(--teal) !important;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-4px);
            border-color: var(--teal) !important;
            box-shadow: 0 8px 25px rgba(53, 214, 195, 0.13);
        }

        /* ==========================================
           CONTAINERS AND CARDS
           ========================================== */

        [data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 16px !important;
            transition: all 0.25s ease;
        }

        [data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #35566A !important;
        }

        /* ==========================================
           TEXT INPUTS AND TEXT AREAS
           ========================================== */

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        .stDateInput input {
            background: #101C2B !important;
            color: #F2F7FC !important;
            border: 1px solid #34495F !important;
            border-radius: 10px !important;
        }

        .stTextInput input::placeholder,
        .stTextArea textarea::placeholder {
            color: #8799AC !important;
        }

        .stTextInput input:focus,
        .stTextArea textarea:focus,
        .stNumberInput input:focus {
            border-color: var(--teal) !important;
            box-shadow: 0 0 0 1px var(--teal) !important;
        }

        /* ==========================================
           SELECT BOXES AND DROPDOWNS
           ========================================== */

        [data-baseweb="select"] > div {
            background: #101C2B !important;
            color: #F2F7FC !important;
            border-color: #34495F !important;
            border-radius: 10px !important;
        }

        [data-baseweb="select"] * {
            color: #F2F7FC !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background: #18283A !important;
            color: #F2F7FC !important;
        }

        [role="option"] {
            color: #F2F7FC !important;
        }

        [role="option"]:hover {
            background: #263D50 !important;
        }

        /* ==========================================
           BUTTONS — COMPACT SIZE
           ========================================== */

        .stButton > button,
        [data-testid="stFormSubmitButton"] > button {
            width: auto !important;
            min-width: 105px !important;
            max-width: 180px !important;
            min-height: 38px !important;
            padding: 0.4rem 1.1rem !important;

            background: linear-gradient(
                110deg,
                #159E94,
                #27C7B5
            ) !important;

            color: #071A1B !important;
            border: none !important;
            border-radius: 9px !important;
            font-size: 0.9rem !important;
            font-weight: 700 !important;

            transition: all 0.22s ease !important;
        }

        .stButton > button p,
        [data-testid="stFormSubmitButton"] > button p {
            color: #071A1B !important;
            font-weight: 700 !important;
        }

        .stButton > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(
                110deg,
                #27C7B5,
                #48DCCB
            ) !important;

            transform: translateY(-2px);
            box-shadow: 0 5px 18px rgba(53, 214, 195, 0.25);
        }

        /* ==========================================
           TABS
           ========================================== */

        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid var(--border);
        }

        .stTabs [data-baseweb="tab"] {
            color: var(--muted) !important;
        }

        .stTabs [data-baseweb="tab"] p {
            color: inherit !important;
        }

        .stTabs [aria-selected="true"] {
            color: var(--teal) !important;
            border-bottom-color: var(--teal) !important;
        }

        /* ==========================================
           DATA TABLES
           ========================================== */

        [data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 12px;
            overflow: hidden;
        }

        [data-testid="stTable"] {
            background: var(--surface) !important;
            color: var(--text) !important;
        }

        /* ==========================================
           EXPANDERS
           ========================================== */

        [data-testid="stExpander"] {
            background: var(--surface) !important;
            border: 1px solid var(--border) !important;
            border-radius: 12px !important;
            transition: border-color 0.25s ease;
        }

        [data-testid="stExpander"]:hover {
            border-color: var(--teal) !important;
        }

        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary p {
            color: var(--text) !important;
        }

        /* ==========================================
           ALERTS AND STATUS MESSAGES
           ========================================== */

        [data-testid="stAlert"] {
            border-radius: 12px !important;
        }

        /* ==========================================
           PROGRESS BARS
           ========================================== */

        [data-testid="stProgressBar"] > div > div {
            background: var(--teal) !important;
            box-shadow: 0 0 8px rgba(53, 214, 195, 0.3);
            transition: width 0.6s ease-in-out;
        }

        /* ==========================================
           RADIO BUTTONS AND CHECKBOXES
           ========================================== */

        [data-testid="stRadio"] label,
        [data-testid="stCheckbox"] label {
            color: var(--text) !important;
        }

        /* ==========================================
           LINKS
           ========================================== */

        .stApp a {
            color: var(--cyan) !important;
        }

        /* ==========================================
           ANIMATIONS
           ========================================== */

        @keyframes pageFadeIn {
            from {
                opacity: 0;
                transform: translateY(12px);
            }

            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .main .block-container {
            animation: pageFadeIn 0.65s ease-out;
        }

        @keyframes tealGlow {
            0%, 100% {
                box-shadow: 0 0 5px rgba(53, 214, 195, 0.08);
            }

            50% {
                box-shadow: 0 0 15px rgba(53, 214, 195, 0.2);
            }
        }

        [data-testid="stMetric"]:hover {
            animation: tealGlow 2s infinite;
        }

        /* ==========================================
           SCROLLBAR
           ========================================== */

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-track {
            background: var(--bg);
        }

        ::-webkit-scrollbar-thumb {
            background: #34495F;
            border-radius: 10px;
        }

        /* ==========================================
           FOOTER
           ========================================== */

        footer {
            visibility: hidden;
        }

        /* ==========================================
           ACCESSIBILITY
           ========================================== */

        @media (prefers-reduced-motion: reduce) {
            *,
            *::before,
            *::after {
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True
    )
