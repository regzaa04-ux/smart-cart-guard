"""
ui_theme.py - Cheerful e-commerce design system for Smart Cart Guard.
Palette: Warm Cream background, Fresh Teal/Mint primary, Warm Coral for cart/promo,
Sunshine Yellow highlights. Forces a high-contrast light look even if the device
or Streamlit host defaults to dark mode.
"""
import base64
from pathlib import Path

import streamlit as st

# Design Tokens
CREAM = "#FFFDF9"
TEAL = "#0D9488"
TEAL_DARK = "#0F766E"
MINT = "#10B981"
MINT_SOFT = "#F0FDFA"
CORAL = "#F97316"
CORAL_DARK = "#EA580C"
CORAL_SOFT = "#FFF7ED"
SUN = "#FACC15"
SUN_SOFT = "#FEF9C3"
INK = "#0F172A"
INK_2 = "#1E293B"
BODY = "#334155"
MUTED = "#475569"
BORDER = "#E2E8F0"
INPUT_BORDER = "#CBD5E1"


# ---------------------------------------------------------------------------
# Toast queue (so toasts survive st.rerun())
# ---------------------------------------------------------------------------
def queue_toast(msg: str, icon: str = "🛒"):
    st.session_state.setdefault("_toast_queue", []).append((msg, icon))


def flush_toasts():
    for msg, icon in st.session_state.pop("_toast_queue", []):
        st.toast(msg, icon=icon)


def inject_theme():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@500;600;700;800;900&family=Inter:wght@400;500;600;700&display=swap');

        /* ================= 1. FORCE CHEERFUL LIGHT MODE ================= */
        :root, [data-theme="dark"], [data-theme="light"], .stApp {
            color-scheme: light !important;
            --primary-color: #0D9488;
            --background-color: #FFFDF9;
            --secondary-background-color: #F0FDFA;
            --text-color: #0F172A;
        }
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: #FFFDF9 !important;
            color: #0F172A !important;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }
        .stApp {
            background:
                radial-gradient(circle at 8% 0%, rgba(16,185,129,0.07) 0%, rgba(255,253,249,0) 32%),
                radial-gradient(circle at 96% 8%, rgba(249,115,22,0.07) 0%, rgba(255,253,249,0) 30%),
                #FFFDF9 !important;
        }

        /* ================= 2. TYPOGRAPHY ================= */
        [data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4,
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
            font-family: 'Nunito', 'Inter', sans-serif !important;
            color: #0F172A !important;
            font-weight: 900 !important;
            letter-spacing: -0.02em;
        }
        [data-testid="stMain"] p, [data-testid="stMain"] li, .stMarkdown p, .stMarkdown li {
            color: #334155 !important;
            line-height: 1.6 !important;
        }
        .stMarkdown strong, .stMarkdown b { color: #0F172A !important; }
        [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {
            color: #334155 !important; opacity: 1 !important;
        }
        .sc-page-title {
            font-family: 'Nunito', 'Inter', sans-serif !important;
            font-size: clamp(1.7rem, 3.6vw, 2.25rem) !important;
            font-weight: 900 !important;
            color: #0F172A !important;
            line-height: 1.15 !important;
            margin: 0 0 0.3rem 0 !important;
        }
        .sc-page-desc {
            font-size: 0.97rem !important;
            color: #334155 !important;
            line-height: 1.6 !important;
            margin: 0 0 0.9rem 0 !important;
        }
        .sc-section-label {
            font-family: 'Nunito', sans-serif !important;
            font-size: 0.86rem !important;
            font-weight: 900 !important;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #1E293B !important;
            margin-bottom: 0.6rem !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header[data-testid="stHeader"] { visibility: hidden; height: 0.4rem; }
        [data-testid="stToolbar"], [data-testid="stDecoration"] {display: none !important;}
        .block-container { padding-top: 1.2rem !important; padding-bottom: 4rem !important; max-width: 1240px !important; }

        /* ================= 3. FORM WIDGETS ================= */
        [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label, label {
            color: #1E293B !important;
            font-weight: 700 !important;
            font-size: 0.9rem !important;
            opacity: 1 !important;
        }
        [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input, [data-testid="stTextArea"] textarea,
        div[data-baseweb="input"], div[data-baseweb="base-input"], div[data-baseweb="base-input"] > input {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            caret-color: #0D9488 !important;
        }
        div[data-baseweb="input"], div[data-baseweb="base-input"] {
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 12px !important;
        }
        div[data-baseweb="input"]:focus-within, div[data-baseweb="base-input"]:focus-within {
            border-color: #0D9488 !important;
            box-shadow: 0 0 0 3px rgba(13,148,136,0.15) !important;
        }
        input::placeholder, textarea::placeholder { color: #64748B !important; -webkit-text-fill-color: #64748B !important; }
        [data-testid="stNumberInput"] button { background-color: #F8FAFC !important; color: #0F172A !important; }
        [data-testid="stNumberInput"] button svg { fill: #0F172A !important; color: #0F172A !important; }

        /* --- SELECTBOX: always white across BOTH BaseWeb & React Aria (Streamlit 1.4x–1.68+) --- */
        [data-testid="stSelectbox"] .react-aria-ComboBox,
        [data-testid="stSelectbox"] [role="group"],
        [data-testid="stSelectbox"] div[data-baseweb="select"],
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
        [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div > div,
        div[data-baseweb="select"],
        div[data-baseweb="select"] > div,
        div[data-baseweb="select"] > div > div {
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        [data-testid="stSelectbox"] [role="group"],
        div[data-baseweb="select"] > div {
            border: 1.5px solid #CBD5E1 !important;
            border-radius: 12px !important;
            box-shadow: none !important;
        }
        [data-testid="stSelectbox"] [role="group"]:focus-within,
        div[data-baseweb="select"] > div:focus-within {
            border-color: #0D9488 !important;
            box-shadow: 0 0 0 3px rgba(13,148,136,0.15) !important;
        }
        [data-testid="stSelectbox"] input[role="combobox"],
        [data-testid="stSelectbox"] button[aria-label="Open"],
        div[data-baseweb="select"] input {
            background-color: transparent !important;
            background: transparent !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            border: none !important;
        }
        [data-testid="stSelectbox"] *,
        div[data-baseweb="select"] * {
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        [data-testid="stSelectbox"] svg,
        div[data-baseweb="select"] svg {
            fill: #334155 !important;
            color: #334155 !important;
        }

        /* Dropdown popover list (BOTH React Aria [role="listbox"]/[role="option"] & BaseWeb) */
        .react-aria-Popover,
        .react-aria-ListBox,
        [role="listbox"],
        div[data-baseweb="popover"],
        div[data-baseweb="popover"] > div,
        ul[data-baseweb="menu"],
        [data-testid="stSelectboxVirtualDropdown"] {
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
            color: #0F172A !important;
        }
        .react-aria-Popover,
        [role="listbox"],
        div[data-baseweb="popover"] > div {
            border: 1px solid #CBD5E1 !important;
            border-radius: 12px !important;
            box-shadow: 0 12px 28px rgba(15,23,42,0.14) !important;
        }
        [role="option"],
        [role="option"] * {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        [role="option"]:hover,
        [role="option"]:hover *,
        [role="option"][data-focused="true"],
        [role="option"][data-focused="true"] *,
        [role="option"][data-selected="true"],
        [role="option"][data-selected="true"] *,
        [role="option"][aria-selected="true"],
        [role="option"][aria-selected="true"] * {
            background-color: #CCFBF1 !important;
            color: #0F766E !important;
            -webkit-text-fill-color: #0F766E !important;
            font-weight: 700 !important;
        }

        /* Radio & checkbox (BOTH React Aria data-rac & native inputs — zero dark dots/boxes) */
        [role="radiogroup"] label,
        [role="radiogroup"] label p,
        [data-testid="stRadioOption"],
        [data-testid="stRadioOption"] p,
        [data-testid="stRadio"] label p,
        [data-testid="stCheckbox"] label,
        [data-testid="stCheckbox"] label p {
            color: #1E293B !important;
            -webkit-text-fill-color: #1E293B !important;
            font-weight: 600 !important;
            opacity: 1 !important;
        }
        /* Unselected React Aria Radio circle (stRadioOption > row div > outer circle div > inner dot div) */
        [data-testid="stRadioOption"]:not([data-selected="true"]) > div > div:first-of-type {
            background-color: #FFFFFF !important;
            border: 2px solid #94A3B8 !important;
        }
        [data-testid="stRadioOption"]:not([data-selected="true"]) > div > div:first-of-type > div {
            background-color: #FFFFFF !important;
        }
        /* Selected React Aria Radio circle */
        [data-testid="stRadioOption"][data-selected="true"] > div > div:first-of-type {
            background-color: #0D9488 !important;
            border: 2px solid #0D9488 !important;
        }
        [data-testid="stRadioOption"][data-selected="true"] > div > div:first-of-type > div {
            background-color: #FFFFFF !important;
        }
        /* Unchecked & Checked React Aria Checkbox square (hidden element precedes div, so use :first-of-type) */
        [data-testid="stCheckbox"] label:not([data-selected="true"]) > div:first-of-type {
            background-color: #FFFFFF !important;
            border: 2px solid #94A3B8 !important;
        }
        [data-testid="stCheckbox"] label[data-selected="true"] > div:first-of-type {
            background-color: #0D9488 !important;
            border-color: #0D9488 !important;
        }
        [data-testid="stCheckbox"] label[data-selected="true"] svg {
            color: #FFFFFF !important;
            stroke: #FFFFFF !important;
        }
        input[type="radio"], input[type="checkbox"] { accent-color: #0D9488 !important; }

        /* Slider */
        [data-testid="stSlider"] p, [data-testid="stSlider"] div { color: #1E293B !important; }
        [data-testid="stSlider"] [data-testid="stThumbValue"] { color: #0F766E !important; font-weight: 800 !important; }

        /* Form & expander */
        [data-testid="stForm"] {
            background: #FFFFFF !important;
            border: 1.5px dashed #99F6E4 !important;
            border-radius: 18px !important;
            padding: 1rem 1.1rem !important;
        }
        div[data-testid="stExpander"], div[data-testid="stExpander"] details {
            background-color: #FFFFFF !important;
            border: 1.5px solid #E2E8F0 !important;
            border-radius: 18px !important;
            box-shadow: 0 4px 14px rgba(15,23,42,0.04) !important;
            overflow: hidden;
        }
        div[data-testid="stExpander"] summary { background-color: #FFFFFF !important; padding: 0.85rem 1.05rem !important; }
        div[data-testid="stExpander"] summary:hover { background-color: #F0FDFA !important; }
        div[data-testid="stExpander"] summary p, div[data-testid="stExpander"] summary span {
            color: #0F172A !important; font-weight: 800 !important; font-size: 0.97rem !important;
        }
        div[data-testid="stExpander"] summary svg { fill: #0F172A !important; color: #0F172A !important; }
        div[data-testid="stExpanderDetails"] { background-color: #FFFFFF !important; }

        /* Alerts, toasts, and @st.dialog modals (force bright light surface even under dark host theme) */
        [data-testid="stAlert"] p, [data-testid="stAlert"] div { color: #0F172A !important; }
        [data-testid="stToast"] {
            background: #FFFFFF !important;
            border: 1.5px solid #99F6E4 !important;
            border-radius: 16px !important;
            box-shadow: 0 10px 26px rgba(13,148,136,0.18) !important;
        }
        [data-testid="stToast"] * { color: #0F172A !important; font-weight: 600 !important; }

        /* @st.dialog modal (tag-agnostic [role="dialog"] works for BOTH <section role="dialog"> & <div role="dialog">) */
        [role="dialog"],
        [role="dialog"] > div,
        [data-testid="stDialog"] [role="dialog"],
        [data-testid="stDialog"] section,
        [aria-modal="true"],
        [aria-modal="true"] > div {
            background-color: #FFFDF9 !important;
            background: #FFFDF9 !important;
            color: #0F172A !important;
            border-radius: 24px !important;
        }
        [role="dialog"], [data-testid="stDialog"] section {
            border: 1.5px solid #E2E8F0 !important;
            box-shadow: 0 24px 60px rgba(15,23,42,0.24) !important;
        }
        [role="dialog"] h1, [role="dialog"] h2, [role="dialog"] h3,
        [role="dialog"] [data-testid="stHeading"] *,
        [role="dialog"] [data-testid="stDialogHeader"] *,
        [role="dialog"] header * {
            font-family: 'Nunito', sans-serif !important;
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
            font-weight: 900 !important;
        }
        [role="dialog"] p, [role="dialog"] label, [role="dialog"] [data-testid="stWidgetLabel"] * {
            color: #1E293B !important;
        }
        [role="dialog"] button[aria-label="Close"] {
            background: #F1F5F9 !important;
            color: #0F172A !important;
            border-radius: 999px !important;
        }
        [role="dialog"] button[aria-label="Close"] svg {
            fill: #0F172A !important;
            color: #0F172A !important;
        }
        /* Buttons inside dialog */
        [role="dialog"] button[kind="secondary"],
        [role="dialog"] button[data-testid="stBaseButton-secondary"] {
            background: #FFFFFF !important;
            color: #0F172A !important;
            border: 1.5px solid #CBD5E1 !important;
        }
        [role="dialog"] button[kind="secondary"] p,
        [role="dialog"] button[data-testid="stBaseButton-secondary"] p {
            color: #0F172A !important;
            -webkit-text-fill-color: #0F172A !important;
        }
        [role="dialog"] button[kind="secondary"]:hover,
        [role="dialog"] button[data-testid="stBaseButton-secondary"]:hover {
            background: #FFF1F2 !important;
            border-color: #F43F5E !important;
        }
        [role="dialog"] button[kind="primary"],
        [role="dialog"] button[data-testid="stBaseButton-primary"] {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
        }
        [role="dialog"] button[kind="primary"] p,
        [role="dialog"] button[data-testid="stBaseButton-primary"] p {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            font-weight: 800 !important;
        }

        /* ================= 4. HEADER & BADGES ================= */
        .sc-topbar {
            display: flex; align-items: center; justify-content: space-between;
            background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 20px;
            padding: 0.7rem 1.1rem; box-shadow: 0 6px 18px rgba(15,23,42,0.05);
            flex-wrap: wrap; gap: 0.6rem;
        }
        .sc-brand { display: flex; align-items: center; gap: 0.7rem; }
        .sc-logo-box {
            width: 42px; height: 42px; border-radius: 14px;
            background: linear-gradient(135deg, #10B981 0%, #0D9488 55%, #F97316 140%);
            display: flex; align-items: center; justify-content: center;
            font-size: 1.3rem; box-shadow: 0 6px 14px rgba(13,148,136,0.28);
        }
        .sc-brand-title { font-family: 'Nunito', sans-serif; font-weight: 900; font-size: 1.15rem; color: #0F172A !important; line-height: 1.1; }
        .sc-brand-sub { font-size: 0.78rem; color: #475569 !important; font-weight: 600; }
        .sc-pill-badge {
            display: inline-flex; align-items: center; gap: 0.35rem;
            background: #CCFBF1 !important; color: #115E59 !important; border: 1px solid #5EEAD4 !important;
            padding: 0.32rem 0.85rem; border-radius: 999px; font-size: 0.78rem; font-weight: 800;
        }
        .sc-pill-sun {
            display: inline-flex; align-items: center; gap: 0.35rem;
            background: #FEF9C3 !important; color: #713F12 !important; border: 1px solid #FACC15 !important;
            padding: 0.32rem 0.85rem; border-radius: 999px; font-size: 0.78rem; font-weight: 800;
        }
        .sc-pill-solid {
            display: inline-flex; align-items: center; gap: 0.4rem;
            background: #0D9488 !important; color: #FFFFFF !important;
            padding: 0.45rem 1rem; border-radius: 999px; font-size: 0.84rem; font-weight: 800;
            box-shadow: 0 4px 12px rgba(13,148,136,0.28);
        }
        .sc-pill-custom {
            display: inline-flex; align-items: center; gap: 0.4rem;
            background: #FEF9C3 !important; color: #713F12 !important; border: 1.5px solid #FACC15 !important;
            padding: 0.45rem 1rem; border-radius: 999px; font-size: 0.84rem; font-weight: 800;
        }

        /* ================= 5. CARDS ================= */
        .sc-card, .sc-card-flat {
            background: #FFFFFF !important;
            border: 1px solid #EEF2F6 !important;
            border-radius: 20px;
            padding: 1.35rem 1.45rem;
            box-shadow: 0 8px 24px rgba(15,23,42,0.05);
            transition: transform 0.18s ease, box-shadow 0.18s ease;
            height: 100%;
            color: #1E293B !important;
        }
        .sc-card:hover { transform: translateY(-3px); box-shadow: 0 14px 30px rgba(15,23,42,0.08); }

        /* Light cheerful "navy" card (kept class name for compatibility) */
        .sc-card-navy {
            background: linear-gradient(120deg, #CCFBF1 0%, #E0F2FE 55%, #FFEDD5 100%) !important;
            border: 1px solid #A5F3FC !important;
            border-radius: 24px; padding: 1.8rem 2rem;
            box-shadow: 0 12px 28px rgba(13,148,136,0.12);
        }
        .sc-card-navy div, .sc-card-navy p, .sc-card-navy span { color: #334155 !important; }
        .sc-card-navy .sc-navy-accent { color: #0F766E !important; }
        .sc-card-navy .sc-navy-title { color: #0F172A !important; }

        /* Hero: bright mint -> sky -> peach, dark text */
        .sc-hero {
            background:
                radial-gradient(circle at 88% 18%, rgba(250,204,21,0.35) 0%, rgba(250,204,21,0) 30%),
                linear-gradient(120deg, #CCFBF1 0%, #E0F2FE 52%, #FFEDD5 100%) !important;
            border: 1px solid #BAE6FD;
            border-radius: 28px;
            padding: 2.6rem 2.4rem;
            position: relative; overflow: hidden;
            box-shadow: 0 18px 40px rgba(13,148,136,0.12);
            margin-bottom: 1.4rem;
        }
        .sc-hero-badge {
            display: inline-flex; align-items: center; gap: 0.4rem;
            background: #FFFFFF; border: 1px solid #99F6E4; color: #0F766E !important;
            padding: 0.38rem 0.9rem; border-radius: 999px; font-size: 0.8rem; font-weight: 800; margin-bottom: 1rem;
        }
        .sc-hero-badge span { color: #0F766E !important; }
        .sc-hero h1 {
            font-family: 'Nunito', sans-serif !important;
            font-size: clamp(1.8rem, 3.8vw, 2.9rem) !important;
            font-weight: 900 !important; line-height: 1.12 !important;
            color: #0F172A !important; margin: 0 0 0.9rem 0 !important; max-width: 760px;
        }
        .sc-hero p { font-size: 1.04rem !important; line-height: 1.65 !important; color: #334155 !important; max-width: 660px; margin: 0 !important; }
        .sc-hero strong { color: #0F766E !important; }
        .sc-hero em { color: #C2410C !important; font-style: normal; font-weight: 700; }
        .sc-hero-emoji { position: absolute; right: 2.2rem; bottom: 1.4rem; font-size: 4.2rem; opacity: 0.9; }

        .sc-kpi {
            background: #FFFFFF !important; border: 1px solid #EEF2F6 !important; border-radius: 20px;
            padding: 1.1rem 1.25rem; box-shadow: 0 6px 18px rgba(15,23,42,0.04);
            transition: transform 0.18s ease;
        }
        .sc-kpi:hover { transform: translateY(-3px); }
        .sc-kpi-label { font-size: 0.76rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.05em; color: #475569 !important; margin-bottom: 0.3rem; }
        .sc-kpi-val { font-family: 'Nunito', sans-serif; font-size: 1.8rem; font-weight: 900; color: #0F172A !important; line-height: 1.15; }
        .sc-kpi-sub { font-size: 0.8rem; color: #0F766E !important; font-weight: 700; margin-top: 0.3rem; }

        /* Product cards */
        .sc-product-card {
            background: #FFFFFF !important; border: 1px solid #EEF2F6 !important; border-radius: 20px;
            overflow: hidden; box-shadow: 0 8px 22px rgba(15,23,42,0.05);
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
            margin-bottom: 0.55rem;
        }
        .sc-product-card:hover { transform: translateY(-3px); border-color: #5EEAD4 !important; box-shadow: 0 16px 32px rgba(13,148,136,0.14); }
        .sc-product-card.in-cart { border: 2px solid #10B981 !important; }
        .sc-product-img-wrap { position: relative; background: #F8FAFC; aspect-ratio: 4 / 3; width: 100%; overflow: hidden; }
        .sc-product-img-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.35s ease; }
        .sc-product-card:hover .sc-product-img-wrap img { transform: scale(1.04); }
        .sc-discount-tag {
            position: absolute; top: 10px; left: 10px; background: #F97316; color: #FFFFFF !important;
            font-size: 0.74rem; font-weight: 800; padding: 0.25rem 0.62rem; border-radius: 999px;
            box-shadow: 0 3px 8px rgba(249,115,22,0.35);
        }
        .sc-cat-tag {
            position: absolute; top: 10px; right: 10px; background: rgba(255,255,255,0.92);
            color: #0F172A !important; font-size: 0.72rem; font-weight: 800; padding: 0.25rem 0.62rem; border-radius: 999px;
        }
        .sc-incart-tag {
            position: absolute; bottom: 10px; left: 10px; background: #10B981; color: #FFFFFF !important;
            font-size: 0.72rem; font-weight: 800; padding: 0.25rem 0.62rem; border-radius: 999px;
        }
        .sc-product-body { padding: 0.85rem 1rem 0.8rem 1rem; }
        .sc-product-name { font-family: 'Nunito', sans-serif; font-weight: 800; font-size: 0.98rem; color: #0F172A !important; margin-bottom: 0.3rem; line-height: 1.3; min-height: 2.5rem; }
        .sc-price-now { font-family: 'Nunito', sans-serif; font-weight: 900; font-size: 1.08rem; color: #EA580C !important; }
        .sc-price-old { font-size: 0.8rem; color: #64748B !important; text-decoration: line-through; margin-left: 0.4rem; }

        /* Risk badges & factor rows */
        .sc-risk-badge { display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.42rem 1rem; border-radius: 999px; font-weight: 800; font-size: 0.88rem; }
        .sc-risk-low { background: #CCFBF1 !important; color: #115E59 !important; border: 1px solid #5EEAD4 !important; }
        .sc-risk-medium { background: #FEF9C3 !important; color: #713F12 !important; border: 1px solid #FACC15 !important; }
        .sc-risk-high { background: #FFE4E6 !important; color: #9F1239 !important; border: 1px solid #FDA4AF !important; }
        .sc-factor-row {
            display: flex; align-items: center; justify-content: space-between;
            padding: 0.75rem 0.95rem; border-radius: 16px; background: #FFFDF9 !important;
            border: 1px solid #EEF2F6 !important; margin-bottom: 0.55rem; gap: 0.75rem;
        }
        .sc-factor-up { border-left: 5px solid #F43F5E !important; }
        .sc-factor-down { border-left: 5px solid #10B981 !important; }
        .sc-rec-list { list-style: none; padding: 0; margin: 0.35rem 0 0.75rem 0; }
        .sc-rec-list li {
            position: relative; padding: 0.5rem 0.7rem 0.5rem 1.35rem; margin-bottom: 0.4rem;
            background: #FFFDF9; border: 1px solid #EEF2F6; border-radius: 14px;
            font-size: 0.89rem; line-height: 1.5; color: #1E293B !important;
        }
        .sc-rec-list li::before { content: "•"; position: absolute; left: 0.55rem; top: 0.45rem; color: #0D9488; font-weight: 900; }
        .sc-rec-list li strong { color: #0F172A !important; }

        /* ================= 6. BUTTONS ================= */
        .stButton > button, [data-testid="stFormSubmitButton"] > button {
            border-radius: 14px !important;
            font-weight: 800 !important;
            font-family: 'Nunito', 'Inter', sans-serif !important;
            transition: all 0.16s ease !important;
            padding: 0.58rem 1rem !important;
            min-height: 2.7rem !important;
        }
        .stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover { transform: translateY(-2px); }
        .stButton > button:active { transform: translateY(0) scale(0.98); }
        [data-testid="stMain"] button[kind="primary"],
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"],
        [data-testid="stMain"] button[data-testid="stBaseButton-primaryFormSubmit"],
        .stButton button[kind="primary"],
        [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(135deg, #14B8A6 0%, #0D9488 100%) !important;
            color: #FFFFFF !important; border: none !important;
            box-shadow: 0 6px 16px rgba(13,148,136,0.28) !important;
        }
        [data-testid="stMain"] button[kind="primary"] p,
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"] p,
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"] span,
        [data-testid="stMain"] button[data-testid="stBaseButton-primaryFormSubmit"] p,
        [data-testid="stFormSubmitButton"] button p {
            color: #FFFFFF !important; font-weight: 800 !important;
        }
        .stButton > button[kind="primary"]:hover, [data-testid="stFormSubmitButton"] > button:hover {
            background: linear-gradient(135deg, #2DD4BF 0%, #0D9488 100%) !important;
            box-shadow: 0 10px 22px rgba(13,148,136,0.34) !important;
        }
        .stButton > button[kind="secondary"] {
            background: #FFFFFF !important; color: #0F172A !important; border: 1.5px solid #CBD5E1 !important;
        }
        .stButton > button[kind="secondary"] p { color: #0F172A !important; font-weight: 700 !important; }
        .stButton > button[kind="secondary"]:hover { border-color: #0D9488 !important; background: #F0FDFA !important; }
        .stButton > button[kind="secondary"]:hover p { color: #0F766E !important; }
        .stButton > button:disabled { opacity: 0.55 !important; transform: none !important; }

        /* Coral cart CTA buttons (higher specificity than secondary/primary base rules) */
        .st-key-cart_cta .stButton > button[kind="secondary"],
        .st-key-cart_cta .stButton > button[kind="primary"],
        .st-key-cart_cta button,
        .st-key-hdr_cart .stButton > button[kind="secondary"],
        .st-key-hdr_cart .stButton > button[kind="primary"],
        .st-key-hdr_cart button {
            background: linear-gradient(135deg, #FB923C 0%, #F97316 55%, #EA580C 100%) !important;
            color: #FFFFFF !important; border: none !important;
            box-shadow: 0 8px 20px rgba(249,115,22,0.34) !important;
            min-height: 3rem !important; font-size: 1rem !important;
        }
        .st-key-cart_cta .stButton > button p,
        .st-key-hdr_cart .stButton > button p {
            color: #FFFFFF !important; font-weight: 900 !important; font-size: 1rem !important;
        }
        .st-key-cart_cta .stButton > button:hover,
        .st-key-hdr_cart .stButton > button:hover {
            background: linear-gradient(135deg, #FDBA74 0%, #F97316 55%, #EA580C 100%) !important;
            box-shadow: 0 12px 26px rgba(249,115,22,0.42) !important;
        }

        /* Sunshine "hold" button */
        .st-key-hold_cta .stButton > button[kind="secondary"],
        .st-key-hold_cta .stButton > button[kind="primary"],
        .st-key-hold_cta button {
            background: linear-gradient(135deg, #FDE047 0%, #FACC15 100%) !important;
            color: #713F12 !important; border: 1.5px solid #EAB308 !important;
            box-shadow: 0 8px 18px rgba(234,179,8,0.3) !important;
        }
        .st-key-hold_cta .stButton > button p { color: #713F12 !important; font-weight: 900 !important; }
        .st-key-hold_cta .stButton > button:hover {
            background: linear-gradient(135deg, #FEF08A 0%, #FACC15 100%) !important;
        }

        /* Navigation: active tab gets a coral underline and pure white text */
        .st-key-nav_bar button[kind="primary"],
        .st-key-nav_bar button[data-testid="stBaseButton-primary"] {
            border-bottom: 4px solid #F97316 !important;
            color: #FFFFFF !important;
        }
        .st-key-nav_bar button[kind="primary"] *,
        .st-key-nav_bar button[data-testid="stBaseButton-primary"] * {
            color: #FFFFFF !important;
            font-weight: 800 !important;
        }
        .st-key-nav_bar button { min-height: 2.6rem !important; font-size: 0.86rem !important; padding: 0.48rem 0.55rem !important; }

        /* Bordered containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF !important;
            border: 1px solid #EEF2F6 !important;
            border-radius: 20px !important;
            box-shadow: 0 8px 22px rgba(15,23,42,0.05) !important;
        }
        .sc-divider { height: 1px; background: #EEF2F6; margin: 1.3rem 0; }

        /* ================= 7. MOBILE ================= */
        @media (max-width: 768px) {
            .block-container { padding-left: 0.8rem !important; padding-right: 0.8rem !important; padding-top: 0.7rem !important; }
            .sc-hero { padding: 1.6rem 1.25rem; border-radius: 22px; }
            .sc-hero-emoji { display: none; }
            .sc-card { padding: 1.1rem 1.05rem; }
            .sc-factor-row { flex-direction: column; align-items: flex-start; gap: 0.4rem; }
            .st-key-nav_bar button { font-size: 0.82rem !important; padding: 0.45rem 0.5rem !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def img_to_data_uri(path: Path) -> str:
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml"}.get(ext, "image/png")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def format_idr(amount: int) -> str:
    return f"Rp {amount:,.0f}".replace(",", ".")


def render_circular_gauge(prob: float, level_en: str, level_id: str) -> str:
    pct = max(0.0, min(1.0, prob))
    r = 76
    circ = 2 * 3.14159265 * r
    dash = circ * pct
    gap = circ - dash
    color_map = {
        "Low": ("#10B981", "#CCFBF1", "sc-risk-low", "Aman 😊"),
        "Medium": ("#F59E0B", "#FEF9C3", "sc-risk-medium", "Hati-hati 🤔"),
        "High": ("#F43F5E", "#FFE4E6", "sc-risk-high", "Rawan Khilaf 😬"),
    }
    stroke, track, badge_cls, mood = color_map[level_en]
    return (
        '<div style="display:flex; flex-direction:column; align-items:center; padding:0.6rem 0;">'
        '<svg width="200" height="200" viewBox="0 0 200 200">'
        f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="{track}" stroke-width="16" />'
        f'<circle cx="100" cy="100" r="{r}" fill="none" stroke="{stroke}" stroke-width="16" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.2f} {gap:.2f}" transform="rotate(-90 100 100)" />'
        '<text x="100" y="96" text-anchor="middle" '
        "style=\"font-family:'Nunito',sans-serif; font-size:30px; font-weight:900; fill:#0F172A;\">"
        f'{pct*100:.1f}%</text>'
        '<text x="100" y="121" text-anchor="middle" '
        "style=\"font-family:'Inter',sans-serif; font-size:12px; font-weight:700; fill:#475569; letter-spacing:0.06em;\">"
        'IMPULSE SCORE</text></svg>'
        f'<div style="margin-top:0.45rem;"><span class="sc-risk-badge {badge_cls}">{mood} · {level_en} Risk</span></div>'
        '<div style="font-size:0.8rem; font-weight:600; color:#475569; margin-top:0.6rem; text-align:center;">'
        'Low &lt; 40% &nbsp;|&nbsp; Medium 40–69% &nbsp;|&nbsp; High ≥ 70%</div>'
        '</div>'
    )
