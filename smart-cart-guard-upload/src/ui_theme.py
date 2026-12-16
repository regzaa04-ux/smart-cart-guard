"""
ui_theme.py - Design system & reusable HTML/CSS components for Smart Cart Guard.
Direction: Modern Fintech & E-Commerce SaaS (Emerald Green, Navy, White, Soft Gray).
"""
import base64
from pathlib import Path

import streamlit as st

# Design Tokens
EMERALD = "#059669"
EMERALD_LIGHT = "#10B981"
EMERALD_SOFT = "#ECFDF5"
NAVY = "#0F172A"
SLATE = "#475569"
MUTED = "#64748B"
BORDER = "#E2E8F0"
BG = "#F8FAFC"
WHITE = "#FFFFFF"
AMBER = "#D97706"
AMBER_SOFT = "#FFFBEB"
ROSE = "#E11D48"
ROSE_SOFT = "#FFF1F2"


def inject_theme():
    """Inject Google Fonts (Plus Jakarta Sans & Inter) and custom SaaS CSS."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        /* Global typography & background */
        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #0F172A;
        }
        h1, h2, h3, h4, .sc-heading {
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
            letter-spacing: -0.025em;
            color: #0F172A;
        }
        .stApp {
            background-color: #F8FAFC;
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
            padding-top: 1.5rem !important;
            padding-bottom: 4rem !important;
            max-width: 1220px !important;
        }

        /* Top brand bar */
        .sc-topbar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 0.75rem 1.25rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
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
            color: white;
            font-weight: 800;
            font-size: 1.1rem;
            box-shadow: 0 4px 10px rgba(5, 150, 105, 0.25);
        }
        .sc-brand-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
            font-size: 1.08rem;
            color: #0F172A;
            line-height: 1.1;
        }
        .sc-brand-sub {
            font-size: 0.74rem;
            color: #64748B;
            font-weight: 500;
        }
        .sc-pill-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: #ECFDF5;
            color: #047857;
            border: 1px solid #A7F3D0;
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
        }

        /* Navigation buttons row */
        div[data-testid="stHorizontalBlock"].sc-nav-row {
            gap: 0.5rem;
        }

        /* Custom SaaS Card */
        .sc-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 18px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
            height: 100%;
        }
        .sc-card:hover {
            box-shadow: 0 8px 24px rgba(15, 23, 42, 0.07);
            border-color: #CBD5E1;
        }
        .sc-card-flat {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }
        .sc-card-navy {
            background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
            color: #FFFFFF;
            border-radius: 20px;
            padding: 2rem 2.25rem;
            box-shadow: 0 12px 32px rgba(15, 23, 42, 0.16);
        }

        /* Hero Section */
        .sc-hero {
            background: radial-gradient(circle at 90% 10%, rgba(16, 185, 129, 0.18) 0%, rgba(15, 23, 42, 0) 45%),
                        linear-gradient(135deg, #0F172A 0%, #132238 60%, #0D3B2E 100%);
            border-radius: 24px;
            padding: 3rem 2.75rem;
            color: #FFFFFF;
            position: relative;
            overflow: hidden;
            box-shadow: 0 20px 44px rgba(15, 23, 42, 0.15);
            margin-bottom: 1.75rem;
        }
        .sc-hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(16, 185, 129, 0.16);
            border: 1px solid rgba(52, 211, 153, 0.35);
            color: #6EE7B7;
            padding: 0.35rem 0.85rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            margin-bottom: 1rem;
        }
        .sc-hero h1 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: clamp(1.9rem, 3.6vw, 2.85rem);
            font-weight: 800;
            line-height: 1.15;
            color: #FFFFFF !important;
            margin: 0 0 1rem 0;
            max-width: 720px;
        }
        .sc-hero p {
            font-size: 1.04rem;
            line-height: 1.65;
            color: #CBD5E1;
            max-width: 640px;
            margin: 0;
        }

        /* KPI stat card */
        .sc-kpi {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        .sc-kpi-label {
            font-size: 0.76rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.35rem;
        }
        .sc-kpi-val {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.75rem;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
        }
        .sc-kpi-sub {
            font-size: 0.78rem;
            color: #059669;
            font-weight: 500;
            margin-top: 0.3rem;
        }

        /* Product card */
        .sc-product-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            transition: all 0.2s ease;
            margin-bottom: 0.5rem;
        }
        .sc-product-card:hover {
            border-color: #10B981;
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
            color: #FFFFFF;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.2rem 0.55rem;
            border-radius: 8px;
            box-shadow: 0 2px 6px rgba(225, 29, 72, 0.3);
        }
        .sc-cat-tag {
            position: absolute;
            top: 10px;
            right: 10px;
            background: rgba(15, 23, 42, 0.76);
            backdrop-filter: blur(6px);
            color: #FFFFFF;
            font-size: 0.68rem;
            font-weight: 600;
            padding: 0.2rem 0.55rem;
            border-radius: 8px;
        }
        .sc-product-body {
            padding: 0.9rem 1rem 0.85rem 1rem;
        }
        .sc-product-name {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 700;
            font-size: 0.94rem;
            color: #0F172A;
            margin-bottom: 0.35rem;
            line-height: 1.3;
            min-height: 2.45rem;
        }
        .sc-price-now {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
            font-size: 1.02rem;
            color: #059669;
        }
        .sc-price-old {
            font-size: 0.78rem;
            color: #94A3B8;
            text-decoration: line-through;
            margin-left: 0.4rem;
        }

        /* Risk Badges */
        .sc-risk-badge {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            padding: 0.4rem 1rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.88rem;
            letter-spacing: 0.01em;
        }
        .sc-risk-low { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }
        .sc-risk-medium { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }
        .sc-risk-high { background: #FFF1F2; color: #BE123C; border: 1px solid #FECDD3; }

        /* Factor pill list */
        .sc-factor-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.7rem 0.9rem;
            border-radius: 12px;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            margin-bottom: 0.55rem;
            gap: 0.75rem;
        }
        .sc-factor-up { border-left: 4px solid #E11D48; }
        .sc-factor-down { border-left: 4px solid #059669; }

        /* Streamlit button overrides */
        .stButton > button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            font-family: 'Inter', sans-serif !important;
            transition: all 0.16s ease !important;
            border: 1px solid #E2E8F0 !important;
            padding: 0.52rem 1rem !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            box-shadow: 0 4px 14px rgba(5, 150, 105, 0.28) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            box-shadow: 0 6px 18px rgba(5, 150, 105, 0.36) !important;
            transform: translateY(-1px);
        }
        .stButton > button[kind="secondary"] {
            background: #FFFFFF !important;
            color: #0F172A !important;
        }
        .stButton > button[kind="secondary"]:hover {
            border-color: #059669 !important;
            color: #059669 !important;
            background: #F0FDF4 !important;
        }

        /* Native bordered container styled as SaaS card */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 18px !important;
            padding: 0.45rem 0.65rem !important;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
        }

        /* Expander styling */
        div[data-testid="stExpander"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0 !important;
            border-radius: 14px !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }

        /* Divider */
        .sc-divider {
            height: 1px;
            background: #E2E8F0;
            margin: 1.5rem 0;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .sc-hero { padding: 1.85rem 1.35rem; }
            .block-container { padding-top: 0.75rem !important; }
            .sc-topbar { padding: 0.65rem 0.9rem; }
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
        "style=\"font-family:'Plus Jakarta Sans',sans-serif; font-size:36px; font-weight:800; fill:#0F172A;\">"
        f'{pct*100:.1f}%</text>'
        '<text x="100" y="120" text-anchor="middle" '
        "style=\"font-family:'Inter',sans-serif; font-size:12px; font-weight:600; fill:#64748B; letter-spacing:0.06em;\">"
        'IMPULSE SCORE</text></svg>'
        f'<div style="margin-top:0.5rem;"><span class="sc-risk-badge {badge_cls}">● {level_en} Risk · Risiko {level_id}</span></div>'
        '<div style="font-size:0.78rem; color:#64748B; margin-top:0.65rem; text-align:center;">'
        'Low &lt; 40% &nbsp;|&nbsp; Medium 40–69% &nbsp;|&nbsp; High ≥ 70%</div>'
        '</div>'
    )
