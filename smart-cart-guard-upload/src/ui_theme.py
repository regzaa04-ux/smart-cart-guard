"""
ui_theme.py - Design system & reusable HTML/CSS components for Smart Cart Guard.
Direction: Modern Fintech & E-Commerce SaaS (Emerald Green, Navy, White, Soft Gray).
Enforces high-contrast light mode even when browser/OS or Streamlit host defaults to dark mode.
"""
import base64
from pathlib import Path

import streamlit as st

# Design Tokens
EMERALD = "#059669"
EMERALD_DARK = "#047857"
EMERALD_LIGHT = "#10B981"
EMERALD_SOFT = "#ECFDF5"
NAVY = "#0F172A"
SLATE_DARK = "#1E293B"
SLATE = "#334155"
MUTED = "#475569"
BORDER = "#E2E8F0"
INPUT_BORDER = "#CBD5E1"
BG = "#F8FAFC"
WHITE = "#FFFFFF"
AMBER = "#B45309"
AMBER_SOFT = "#FFFBEB"
ROSE = "#BE123C"
ROSE_SOFT = "#FFF1F2"


def inject_theme():
    """Inject Google Fonts and strict high-contrast light-mode SaaS CSS (desktop + mobile)."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        /* ================================================================
           1. FORCE HIGH-CONTRAST LIGHT MODE TOKENS (Overrides OS/Streamlit Dark Mode)
           ================================================================ */
        :root,
        [data-theme="dark"],
        [data-theme="light"],
        .stApp {
            color-scheme: light !important;
            --primary-color: #059669;
            --background-color: #F8FAFC;
            --secondary-background-color: #FFFFFF;
            --text-color: #0F172A;
            --font: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: #F8FAFC !important;
            color: #0F172A !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        /* ================================================================
           2. HIGH-CONTRAST TYPOGRAPHY (Headings, Paragraphs, Captions, Lists)
           ================================================================ */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4,
        .stMarkdown h1,
        .stMarkdown h2,
        .stMarkdown h3,
        .stMarkdown h4,
        .sc-heading {
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
            letter-spacing: -0.025em;
            color: #0F172A !important;
            font-weight: 800 !important;
        }

        [data-testid="stMain"] h2 {
            font-size: clamp(1.55rem, 3.2vw, 2.05rem) !important;
            line-height: 1.2 !important;
            margin-bottom: 0.35rem !important;
        }

        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        .stMarkdown p,
        .stMarkdown li {
            color: #334155 !important;
            line-height: 1.6 !important;
        }

        .stMarkdown strong,
        .stMarkdown b {
            color: #0F172A !important;
        }

        [data-testid="stCaptionContainer"],
        [data-testid="stCaptionContainer"] p,
        .stCaption,
        .stCaption p {
            color: #334155 !important;
            font-size: 0.94rem !important;
            line-height: 1.55 !important;
            opacity: 1 !important;
        }

        /* Explicit page title & description helpers */
        .sc-page-title {
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
            font-size: clamp(1.6rem, 3.5vw, 2.1rem) !important;
            font-weight: 800 !important;
            color: #0F172A !important;
            letter-spacing: -0.025em;
            line-height: 1.2 !important;
            margin: 0 0 0.35rem 0 !important;
        }
        .sc-page-desc {
            font-size: 0.95rem !important;
            color: #334155 !important;
            line-height: 1.6 !important;
            margin: 0 0 0.85rem 0 !important;
        }
        .sc-section-label {
            font-size: 0.82rem !important;
            font-weight: 800 !important;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #1E293B !important;
            margin-bottom: 0.6rem !important;
        }

        /* Hide default Streamlit chrome */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] {
            background: rgba(248, 250, 252, 0.85);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid #E2E8F0;
            height: 0.5rem;
            visibility: hidden;
        }
        [data-testid="stToolbar"] {display: none !important;}
        [data-testid="stDecoration"] {display: none !important;}

        /* Main container spacing */
        .block-container {
            padding-top: 1.35rem !important;
            padding-bottom: 4rem !important;
            max-width: 1220px !important;
        }

        /* ================================================================
           3. FORM LABELS, INPUTS, SELECTBOX, RADIO, CHECKBOX, SLIDER, EXPANDER
           ================================================================ */
        /* All widget labels */
        [data-testid="stWidgetLabel"],
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label,
        label,
        .stTextInput label,
        .stNumberInput label,
        .stSelectbox label,
        .stRadio label,
        .stSlider label,
        .stCheckbox label {
            color: #1E293B !important;
            font-weight: 600 !important;
            font-size: 0.9rem !important;
            opacity: 1 !important;
        }

        /* Text input & Number input boxes */
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input,
        [data-testid="stTextArea"] textarea,
        div[data-baseweb="input"],
        div[data-baseweb="base-input"],
        div[data-baseweb="base-input"] > input {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            -webkit-text-fill-color: #1E293B !important;
            caret-color: #059669 !important;
        }

        div[data-baseweb="input"],
        div[data-baseweb="base-input"] {
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 10px !important;
            box-shadow: none !important;
        }

        div[data-baseweb="input"]:focus-within,
        div[data-baseweb="base-input"]:focus-within {
            border-color: #059669 !important;
            box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.14) !important;
        }

        input::placeholder,
        textarea::placeholder {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            opacity: 1 !important;
        }

        /* Number input +/- stepper buttons */
        [data-testid="stNumberInput"] button,
        [data-testid="stNumberInputStepUp"],
        [data-testid="stNumberInputStepDown"] {
            background-color: #F8FAFC !important;
            color: #1E293B !important;
            border-left: 1px solid #E2E8F0 !important;
        }
        [data-testid="stNumberInput"] button:hover {
            background-color: #ECFDF5 !important;
            color: #059669 !important;
        }
        [data-testid="stNumberInput"] button svg {
            fill: #1E293B !important;
            color: #1E293B !important;
        }

        /* Selectbox control & dropdown menu */
        div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        div[data-baseweb="select"] > div:focus-within {
            border-color: #059669 !important;
            box-shadow: 0 0 0 3px rgba(5, 150, 105, 0.14) !important;
        }
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] div,
        div[data-baseweb="select"] input {
            color: #1E293B !important;
            -webkit-text-fill-color: #1E293B !important;
        }
        div[data-baseweb="select"] svg {
            fill: #334155 !important;
            color: #334155 !important;
        }

        /* Selectbox popover dropdown list */
        div[data-baseweb="popover"],
        div[data-baseweb="popover"] > div,
        ul[data-baseweb="menu"],
        ul[role="listbox"] {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
        }
        ul[role="listbox"] li,
        li[role="option"],
        li[role="option"] span,
        li[role="option"] div {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
        }
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {
            background-color: #ECFDF5 !important;
            color: #047857 !important;
        }
        li[role="option"][aria-selected="true"] span,
        li[role="option"][aria-selected="true"] div {
            background-color: transparent !important;
            color: #047857 !important;
            font-weight: 600 !important;
        }

        /* Radio buttons & Checkboxes */
        div[role="radiogroup"] label,
        div[role="radiogroup"] label p,
        div[role="radiogroup"] label span,
        [data-testid="stRadio"] label p,
        [data-testid="stCheckbox"] label p,
        [data-testid="stCheckbox"] span {
            color: #1E293B !important;
            font-weight: 500 !important;
            opacity: 1 !important;
        }
        div[role="radiogroup"] input[type="radio"]:checked + div,
        [data-testid="stRadio"] [aria-checked="true"] {
            accent-color: #059669 !important;
        }
        [data-testid="stCheckbox"] input[type="checkbox"] {
            accent-color: #059669 !important;
        }

        /* Slider ticks & values */
        [data-testid="stSlider"] [data-testid="stSliderTickBarMin"],
        [data-testid="stSlider"] [data-testid="stSliderTickBarMax"],
        [data-testid="stSlider"] [data-testid="stThumbValue"],
        [data-testid="stSlider"] p,
        [data-testid="stSlider"] div {
            color: #1E293B !important;
        }
        [data-testid="stSlider"] [data-testid="stThumbValue"] {
            color: #047857 !important;
            font-weight: 700 !important;
        }

        /* Form container */
        [data-testid="stForm"] {
            background-color: #FFFFFF !important;
            border: 1.5px solid #E2E8F0 !important;
            border-radius: 14px !important;
            padding: 1rem 1.1rem !important;
        }

        /* Expander (Header + Content) */
        div[data-testid="stExpander"],
        div[data-testid="stExpander"] details {
            background-color: #FFFFFF !important;
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 14px !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
            overflow: hidden;
        }
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary:hover {
            background-color: #F8FAFC !important;
            color: #0F172A !important;
            padding: 0.78rem 1rem !important;
        }
        div[data-testid="stExpander"] summary p,
        div[data-testid="stExpander"] summary span,
        div[data-testid="stExpander"] summary div {
            color: #0F172A !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            opacity: 1 !important;
        }
        div[data-testid="stExpander"] summary svg {
            fill: #0F172A !important;
            color: #0F172A !important;
        }
        div[data-testid="stExpanderDetails"] {
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            padding-top: 0.5rem !important;
        }

        /* Streamlit Alerts (info / success / warning / error) */
        [data-testid="stAlert"] {
            border-radius: 12px !important;
            border: 1px solid #CBD5E1 !important;
        }
        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span,
        [data-testid="stAlert"] div {
            color: #0F172A !important;
        }
        [data-testid="stAlert"] strong {
            color: #0F172A !important;
        }
        [data-testid="stAlertContainer"] {
            background-color: #EFF6FF !important;
            border: 1px solid #BFDBFE !important;
            border-radius: 12px !important;
        }

        /* Tooltip / Help icon */
        [data-testid="stTooltipIcon"] svg {
            color: #475569 !important;
            stroke: #475569 !important;
        }

        /* ================================================================
           4. TOP BRAND BAR & NAVIGATION
           ================================================================ */
        .sc-topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 0.75rem 1.25rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            flex-wrap: wrap;
            gap: 0.75rem;
        }
        .sc-brand {
            display: flex;
            align-items: center;
            gap: 0.65rem;
        }
        .sc-logo-box {
            width: 38px;
            height: 38px;
            border-radius: 11px;
            background: linear-gradient(135deg, #059669 0%, #0F172A 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #FFFFFF !important;
            font-weight: 800;
            font-size: 1.1rem;
            box-shadow: 0 4px 10px rgba(5, 150, 105, 0.25);
        }
        .sc-brand-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
            font-size: 1.08rem;
            color: #0F172A !important;
            line-height: 1.15;
        }
        .sc-brand-sub {
            font-size: 0.76rem;
            color: #475569 !important;
            font-weight: 500;
        }
        .sc-pill-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: #DEF7EC !important;
            color: #03543F !important;
            border: 1px solid #84E1BC !important;
            padding: 0.34rem 0.85rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .sc-pill-solid {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: #059669 !important;
            color: #FFFFFF !important;
            border: 1px solid #047857 !important;
            padding: 0.42rem 0.95rem;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 700;
            box-shadow: 0 2px 8px rgba(5, 150, 105, 0.22);
        }
        .sc-pill-custom {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: #FEF3C7 !important;
            color: #92400E !important;
            border: 1.5px solid #F59E0B !important;
            padding: 0.42rem 0.95rem;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 700;
        }

        /* ================================================================
           5. CARDS & DARK HERO SECTIONS (Explicit Contrast Preservation)
           ================================================================ */
        .sc-card {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 18px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
            height: 100%;
            color: #1E293B !important;
        }
        .sc-card:hover {
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.07);
            border-color: #CBD5E1 !important;
        }
        .sc-card-flat {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
            color: #1E293B !important;
        }

        /* Dark Navy Cards — preserve crisp light text inside */
        .sc-card-navy {
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%) !important;
            color: #FFFFFF !important;
            border-radius: 20px;
            padding: 2rem 2.25rem;
            box-shadow: 0 12px 32px rgba(15, 23, 42, 0.16);
        }
        .sc-card-navy div,
        .sc-card-navy p,
        .sc-card-navy span {
            color: #E2E8F0 !important;
        }
        .sc-card-navy .sc-navy-accent {
            color: #6EE7B7 !important;
        }
        .sc-card-navy .sc-navy-title {
            color: #FFFFFF !important;
        }

        .sc-hero {
            background: radial-gradient(circle at 90% 10%, rgba(16, 185, 129, 0.18) 0%, rgba(15, 23, 42, 0) 45%),
                        linear-gradient(135deg, #0F172A 0%, #132238 60%, #0D3B2E 100%) !important;
            border-radius: 24px;
            padding: 2.75rem 2.5rem;
            color: #FFFFFF !important;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 44px rgba(15, 23, 42, 0.15);
            margin-bottom: 1.5rem;
        }
        .sc-hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid rgba(52, 211, 153, 0.4);
            color: #6EE7B7 !important;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .sc-hero-badge span {
            color: #6EE7B7 !important;
        }
        .sc-hero h1 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: clamp(1.75rem, 3.6vw, 2.8rem) !important;
            font-weight: 800 !important;
            line-height: 1.15 !important;
            color: #FFFFFF !important;
            margin: 0 0 1rem 0 !important;
            max-width: 720px;
        }
        .sc-hero p {
            font-size: 1.02rem !important;
            line-height: 1.65 !important;
            color: #CBD5E1 !important;
            max-width: 640px;
            margin: 0 !important;
        }
        .sc-hero strong, .sc-hero em {
            color: #FFFFFF !important;
        }

        /* KPI stat card */
        .sc-kpi {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .sc-kpi-label {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #475569 !important;
            margin-bottom: 0.35rem;
        }
        .sc-kpi-val {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.75rem;
            font-weight: 800;
            color: #0F172A !important;
            line-height: 1.15;
        }
        .sc-kpi-sub {
            font-size: 0.78rem;
            color: #047857 !important;
            font-weight: 600;
            margin-top: 0.3rem;
        }

        /* Product card */
        .sc-product-card {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            transition: all 0.2s ease;
            margin-bottom: 0.5rem;
        }
        .sc-product-card:hover {
            border-color: #10B981 !important;
            box-shadow: 0 8px 20px rgba(5, 150, 105, 0.1);
            transform: translateY(-2px);
        }
        .sc-product-img-wrap {
            position: relative;
            background: #F3F5F8;
            aspect-ratio: 1 / 1;
            width: 100%;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .sc-product-img-wrap img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
        .sc-discount-tag {
            position: absolute;
            top: 10px;
            left: 10px;
            background: #E11D48;
            color: #FFFFFF !important;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.22rem 0.58rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(225, 29, 72, 0.3);
        }
        .sc-cat-tag {
            position: absolute;
            top: 10px;
            right: 10px;
            background: rgba(15, 23, 42, 0.82);
            backdrop-filter: blur(6px);
            color: #FFFFFF !important;
            font-size: 0.7rem;
            font-weight: 600;
            padding: 0.22rem 0.58rem;
            border-radius: 8px;
        }
        .sc-product-body {
            padding: 0.9rem 1rem 0.85rem 1rem;
        }
        .sc-product-name {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 700;
            font-size: 0.94rem;
            color: #0F172A !important;
            margin-bottom: 0.35rem;
            line-height: 1.3;
            min-height: 2.45rem;
        }
        .sc-price-now {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
            font-size: 1.02rem;
            color: #047857 !important;
        }
        .sc-price-old {
            font-size: 0.78rem;
            color: #64748B !important;
            text-decoration: line-through;
            margin-left: 0.4rem;
        }

        /* Risk Badges */
        .sc-risk-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.42rem 1rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.88rem;
            letter-spacing: 0.01em;
        }
        .sc-risk-low { background: #DEF7EC !important; color: #03543F !important; border: 1px solid #84E1BC !important; }
        .sc-risk-medium { background: #FEF3C7 !important; color: #92400E !important; border: 1px solid #FCD34D !important; }
        .sc-risk-high { background: #FFE4E6 !important; color: #9F1239 !important; border: 1px solid #FDA4AF !important; }

        /* Factor pill list */
        .sc-factor-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.75rem 0.95rem;
            border-radius: 12px;
            background: #F8FAFC !important;
            border: 1px solid #E2E8F0 !important;
            margin-bottom: 0.55rem;
            gap: 0.75rem;
        }
        .sc-factor-up { border-left: 4px solid #E11D48 !important; }
        .sc-factor-down { border-left: 4px solid #059669 !important; }

        /* Recommendation bullet items (explicit high-contrast HTML) */
        .sc-rec-list {
            list-style: none;
            padding: 0;
            margin: 0.35rem 0 0.75rem 0;
        }
        .sc-rec-list li {
            position: relative;
            padding: 0.45rem 0.65rem 0.45rem 1.25rem;
            margin-bottom: 0.35rem;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            font-size: 0.88rem;
            line-height: 1.5;
            color: #1E293B !important;
        }
        .sc-rec-list li::before {
            content: "•";
            position: absolute;
            left: 0.5rem;
            top: 0.42rem;
            color: #059669;
            font-weight: 800;
        }
        .sc-rec-list li strong {
            color: #0F172A !important;
        }

        /* ================================================================
           6. BUTTONS (Primary, Secondary, Form Submit — Desktop & Mobile)
           ================================================================ */
        .stButton > button,
        [data-testid="stFormSubmitButton"] > button {
            border-radius: 12px !important;
            font-weight: 700 !important;
            font-family: 'Inter', sans-serif !important;
            transition: all 0.16s ease !important;
            padding: 0.58rem 1rem !important;
            min-height: 2.65rem !important;
        }

        /* Primary solid Emerald button */
        .stButton > button[kind="primary"],
        .stButton > button[data-testid="stBaseButton-primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[data-testid="stBaseButton-primaryFormSubmit"] {
            background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
            color: #FFFFFF !important;
            border: 1.5px solid #047857 !important;
            box-shadow: 0 4px 12px rgba(5, 150, 105, 0.25) !important;
        }
        .stButton > button[kind="primary"] p,
        .stButton > button[data-testid="stBaseButton-primary"] p,
        [data-testid="stFormSubmitButton"] > button p {
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }
        .stButton > button[kind="primary"]:hover,
        .stButton > button[data-testid="stBaseButton-primary"]:hover,
        [data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            box-shadow: 0 6px 16px rgba(5, 150, 105, 0.34) !important;
            transform: translateY(-1px);
        }

        /* Secondary high-contrast outline button */
        .stButton > button[kind="secondary"],
        .stButton > button[data-testid="stBaseButton-secondary"] {
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1.5px solid #CBD5E1 !important;
        }
        .stButton > button[kind="secondary"] p,
        .stButton > button[data-testid="stBaseButton-secondary"] p {
            color: #0F172A !important;
            font-weight: 600 !important;
        }
        .stButton > button[kind="secondary"]:hover,
        .stButton > button[data-testid="stBaseButton-secondary"]:hover {
            border-color: #059669 !important;
            color: #047857 !important;
            background: #ECFDF5 !important;
        }
        .stButton > button[kind="secondary"]:hover p,
        .stButton > button[data-testid="stBaseButton-secondary"]:hover p {
            color: #047857 !important;
        }

        /* Active navigation button highlight */
        .sc-nav-active-marker + div .stButton > button[kind="primary"] {
            border-bottom: 3px solid #022C22 !important;
        }

        /* Native bordered container styled as crisp white SaaS card */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF !important;
            border: 1.5px solid #E2E8F0 !important;
            border-radius: 18px !important;
            padding: 0.55rem 0.75rem !important;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
            color: #1E293B !important;
        }

        /* Divider */
        .sc-divider {
            height: 1px;
            background: #E2E8F0;
            margin: 1.4rem 0;
        }

        /* ================================================================
           7. MOBILE RESPONSIVENESS (<= 768px)
           ================================================================ */
        @media (max-width: 768px) {
            .sc-hero { padding: 1.65rem 1.25rem; border-radius: 18px; }
            .block-container {
                padding-top: 0.75rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
            }
            .sc-topbar {
                padding: 0.7rem 0.9rem;
                border-radius: 14px;
            }
            .sc-card {
                padding: 1.15rem 1.1rem;
                border-radius: 16px;
            }
            .sc-factor-row {
                flex-direction: column;
                align-items: flex-start;
                gap: 0.45rem;
            }
            .stButton > button,
            [data-testid="stFormSubmitButton"] > button {
                padding: 0.62rem 0.85rem !important;
                font-size: 0.92rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def img_to_data_uri(path: Path) -> str:
    """Encode local image (jpg/png/svg) as data URI for clean HTML cards."""
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml"}.get(ext, "image/png")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def format_idr(amount: int) -> str:
    return f"Rp {amount:,.0f}".replace(",", ".")


def render_circular_gauge(prob: float, level_en: str, level_id: str) -> str:
    """Return a crisp SVG circular gauge for impulse buying probability."""
    pct = max(0.0, min(1.0, prob))
    r = 76
    circ = 2 * 3.14159265 * r
    dash = circ * pct
    gap = circ - dash

    color_map = {
        "Low": ("#059669", "#D1FAE5", "sc-risk-low"),
        "Medium": ("#D97706", "#FEF3C7", "sc-risk-medium"),
        "High": ("#E11D48", "#FFE4E6", "sc-risk-high"),
    }
    stroke, track, badge_cls = color_map[level_en]

    return (
        '<div style="display:flex; flex-direction:column; align-items:center; justify-content:center; padding: 0.75rem 0;">'
        '<svg width="200" height="200" viewBox="0 0 200 200">'
        '<defs><filter id="gaugeShadow" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="{stroke}" flood-opacity="0.22"/>'
        '</filter></defs>'
        f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="{track}" stroke-width="15" />'
        f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="{stroke}" stroke-width="15" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.2f} {gap:.2f}" '
        'transform="rotate(-90 100 100)" filter="url(#gaugeShadow)" />'
        '<text x="100" y="95" text-anchor="middle" '
        "style=\"font-family:'Plus Jakarta Sans',sans-serif; font-size:30px; font-weight:800; fill:#0F172A;\">"
        f'{pct*100:.1f}%</text>'
        '<text x="100" y="120" text-anchor="middle" '
        "style=\"font-family:'Inter',sans-serif; font-size:12px; font-weight:700; fill:#475569; letter-spacing:0.06em;\">"
        'IMPULSE SCORE</text></svg>'
        f'<div style="margin-top:0.5rem;"><span class="sc-risk-badge {badge_cls}">● {level_en} Risk · Risiko {level_id}</span></div>'
        '<div style="font-size:0.8rem; font-weight:500; color:#475569; margin-top:0.65rem; text-align:center;">'
        'Low &lt; 40% &nbsp;|&nbsp; Medium 40–69% &nbsp;|&nbsp; High ≥ 70%</div>'
        '</div>'
    )
