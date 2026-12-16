"""
app.py - Smart Cart Guard (Redesigned Startup-Grade SaaS UI)
Jalankan: streamlit run app.py
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from catalog import SCENARIOS, build_scenario_cart, normalize_cart_items  # noqa: E402
from ui_theme import inject_theme  # noqa: E402
from views.analytics import render_analytics  # noqa: E402
from views.assessment import render_assessment  # noqa: E402
from views.ethics import render_ethics  # noqa: E402
from views.overview import render_overview  # noqa: E402
from views.simulation import render_simulation  # noqa: E402

st.set_page_config(
    page_title="Smart Cart Guard · AI Impulse Buying Shield",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme()


@st.cache_resource
def load_bundle(_mtime: float):
    try:
        return joblib.load(ROOT / "models" / "model.joblib")
    except Exception:
        # Fallback lintas-versi Python/scikit-learn (mis. saat deploy ke Streamlit Cloud):
        # bangun ulang model terbaik secara cepat memakai best_params di metrics.json.
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import Pipeline
        from xgboost import XGBClassifier

        from features import ALL_FEATURES, BINARY_FEATURES, NUMERIC_FEATURES, TARGET
        from train import SEED, build_preprocessor, load_data

        meta = json.loads((ROOT / "models" / "metrics.json").read_text(encoding="utf-8"))
        df = load_data(ROOT / "data" / "synthetic_sessions.csv")
        X, y = df[ALL_FEATURES], df[TARGET]
        X_train, _, y_train, _ = train_test_split(
            X, y, test_size=0.2, stratify=y, random_state=SEED
        )
        pos_weight = (y_train == 0).sum() / max((y_train == 1).sum(), 1)
        raw_params = meta["results"]["XGBoost"]["best_params"]
        clf_params = {k.replace("clf__", ""): v for k, v in raw_params.items()}
        pipe = Pipeline([
            ("pre", build_preprocessor()),
            (
                "clf",
                XGBClassifier(
                    random_state=SEED,
                    n_jobs=-1,
                    eval_metric="logloss",
                    tree_method="hist",
                    scale_pos_weight=pos_weight,
                    **clf_params,
                ),
            ),
        ])
        pipe.fit(X_train, y_train)
        background = {
            c: (
                float(X_train[c].median())
                if c in NUMERIC_FEATURES + BINARY_FEATURES
                else X_train[c].mode()[0]
            )
            for c in ALL_FEATURES
        }
        return {
            "model": pipe,
            "model_name": "XGBoost",
            "background": background,
            "features": ALL_FEATURES,
        }


@st.cache_data
def load_metrics(_mtime: float):
    return (
        json.loads((ROOT / "models" / "metrics.json").read_text(encoding="utf-8")),
        pd.read_csv(ROOT / "models" / "feature_importance.csv"),
    )


model_path = ROOT / "models" / "model.joblib"
metrics_path = ROOT / "models" / "metrics.json"

if not model_path.exists() or not metrics_path.exists():
    st.error(
        "Model belum dilatih. Jalankan `python src/generate_synthetic_data.py` lalu `python src/train.py`."
    )
    st.stop()

bundle = load_bundle(model_path.stat().st_mtime)
metrics, global_fi = load_metrics(metrics_path.stat().st_mtime)

PAGES = [
    ("Overview", "Overview"),
    ("Shopping Simulation", "Shopping Simulation"),
    ("AI Risk Assessment", "AI Risk Assessment"),
    ("Model Insights", "Model Insights"),
    ("Ethics & Trust", "Ethics & Trust"),
]

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Overview"
if "sim_scenario" not in st.session_state:
    st.session_state["sim_scenario"] = "midnight_flash"
if "sim_cart" not in st.session_state:
    st.session_state["sim_cart"] = build_scenario_cart("midnight_flash")
else:
    st.session_state["sim_cart"] = normalize_cart_items(st.session_state["sim_cart"])
if "sim_ctx" not in st.session_state:
    st.session_state["sim_ctx"] = dict(SCENARIOS["midnight_flash"]["context"])
if "sim_overrides" not in st.session_state:
    st.session_state["sim_overrides"] = set()


def navigate_to(page_name: str):
    st.session_state["active_page"] = page_name


# ---------------------------------------------------------------------------
# Brand Header Bar
# ---------------------------------------------------------------------------
cart_count = len(st.session_state.get("sim_cart", []))
best_acc = metrics["results"][metrics["best_model"]]["test"]["accuracy"]
st.markdown(
    f"""
    <div class="sc-topbar">
        <div class="sc-brand">
            <div class="sc-logo-box">SG</div>
            <div>
                <div class="sc-brand-title">Smart Cart Guard</div>
                <div class="sc-brand-sub">AI Impulse Buying Prevention · Digital Psychology MVP</div>
            </div>
        </div>
        <div style="display:flex; align-items:center; gap:0.6rem; flex-wrap:wrap;">
            <span class="sc-pill-badge">● Model Active: {metrics['best_model']} ({best_acc*100:.1f}% Acc)</span>
            <span style="font-size:0.78rem; font-weight:700; color:#1E293B; background:#F1F5F9;
                         border:1px solid #CBD5E1; padding:0.32rem 0.78rem; border-radius:999px;">
                Cart: {cart_count} item
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Clean 5-Page Top Navigation Bar
# ---------------------------------------------------------------------------
nav_cols = st.columns(len(PAGES))
for col, (page_id, label) in zip(nav_cols, PAGES):
    is_active = st.session_state["active_page"] == page_id
    with col:
        if st.button(
            label,
            key=f"nav_{page_id}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            navigate_to(page_id)
            st.rerun()

st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Page Router
# ---------------------------------------------------------------------------
page = st.session_state["active_page"]

if page == "Overview":
    render_overview(metrics, on_navigate=navigate_to)
elif page == "Shopping Simulation":
    render_simulation(ROOT, on_analyze=lambda: navigate_to("AI Risk Assessment"))
elif page == "AI Risk Assessment":
    render_assessment(bundle, on_navigate=navigate_to)
elif page == "Model Insights":
    render_analytics(metrics, global_fi)
elif page == "Ethics & Trust":
    render_ethics()

# Subtle SaaS Footer
st.markdown(
    """
    <div style="margin-top:3rem; padding-top:1.2rem; border-top:1px solid #CBD5E1;
                display:flex; justify-content:space-between; flex-wrap:wrap; gap:0.5rem;
                font-size:0.8rem; font-weight:500; color:#475569;">
        <span>Smart Cart Guard · COMP6065001 Artificial Intelligence (Digital Psychology: Impulse Buying)</span>
        <span>Built with Scikit-Learn, XGBoost, TreeSHAP & Streamlit</span>
    </div>
    """,
    unsafe_allow_html=True,
)
