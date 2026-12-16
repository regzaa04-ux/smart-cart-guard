"""
views/analytics.py - Page 4: Model Insights & Evaluation
Clean startup-grade ML performance dashboard for academic defense.
"""
import altair as alt
import pandas as pd
import streamlit as st

from features import ALL_FEATURES, FEATURE_LABELS


def render_analytics(metrics: dict, global_fi: pd.DataFrame):
    best = metrics["best_model"]
    m = metrics["results"][best]["test"]
    n_feat = metrics.get("n_features", len(ALL_FEATURES))

    st.markdown("## Model Insights & Evaluation")
    st.caption(
        f"Evaluasi objektif pipeline Machine Learning (`{best}` terpilih via 5-Fold Stratified CV · "
        f"{metrics['n_rows']:,} sampel · {n_feat} fitur terseleksi · dilatih {metrics['trained_at']})."
    )

    if "synthetic" in str(metrics.get("data", "")):
        st.info(
            "**Catatan Integritas Akademik:** Model saat ini dilatih pada dataset simulasi (sintetis) berbasis "
            "hipotesis literatur psikologi konsumen untuk memvalidasi arsitektur pipeline. Untuk validasi empiris "
            "manusia nyata, latih ulang menggunakan data kuesioner/log nyata via `python src/train.py --data data/data_nyata.csv`."
        )

    # KPI Row
    cols = st.columns(5)
    acc_sub = "✓ Target ≥ 85% tercapai" if m["accuracy"] >= 0.85 else "Proporsi prediksi benar"
    kpi_items = [
        ("Accuracy", f"{m['accuracy']*100:.1f}%", acc_sub),
        ("Precision", f"{m['precision']*100:.1f}%", "Ketepatan alarm impulsif"),
        ("Recall", f"{m['recall']*100:.1f}%", "Cakupan kasus impulsif"),
        ("F1-Score", f"{m['f1']*100:.1f}%", "Harmoni Precision & Recall"),
        ("ROC-AUC", f"{m['roc_auc']:.3f}", "Kualitas pemeringkatan"),
    ]
    for col, (label, val_str, sub) in zip(cols, kpi_items):
        with col:
            st.markdown(
                f"""
                <div class="sc-kpi">
                    <div class="sc-kpi-label">{label}</div>
                    <div class="sc-kpi-val">{val_str}</div>
                    <div class="sc-kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Comparison Table + Confusion Matrix
    left, right = st.columns([1.45, 1.0], gap="large")
    with left:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; font-size:1.05rem; '
                'color:#0F172A; margin-bottom:0.2rem;">Perbandingan Algoritma (Test Set)</div>'
                '<div style="font-size:0.82rem; color:#64748B; margin-bottom:0.75rem;">'
                'Seleksi model dilakukan berdasarkan skor CV-F1 untuk mencegah <em>data leakage</em> pada test set.</div>',
                unsafe_allow_html=True,
            )
            comp = pd.DataFrame(
                {
                    name: {
                        "CV F1": res["cv_f1"],
                        "Accuracy": res["test"]["accuracy"],
                        "Precision": res["test"]["precision"],
                        "Recall": res["test"]["recall"],
                        "F1": res["test"]["f1"],
                        "ROC-AUC": res["test"]["roc_auc"],
                    }
                    for name, res in metrics["results"].items()
                }
            ).T
            st.dataframe(comp.style.format("{:.3f}").highlight_max(axis=0, color="#D1FAE5"), width="stretch")

            dropped = metrics.get("dropped_features", [])
            if dropped:
                st.caption(
                    f"**Optimasi Feature Selection:** {len(dropped)} fitur bising/berkontribusi rendah dihapus "
                    f"(`{', '.join(dropped)}`) dan digantikan sinyal komposisi keranjang dinamis "
                    "(`non_essential_ratio`, `promo_item_ratio`)."
                )

    with right:
        cm = m["confusion_matrix"]
        tn, fp = cm[0][0], cm[0][1]
        fn, tp = cm[1][0], cm[1][1]
        st.markdown(
            f"""
            <div class="sc-card">
                <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1.05rem;
                            color:#0F172A; margin-bottom:0.25rem;">
                    Confusion Matrix ({best})
                </div>
                <div style="font-size:0.82rem; color:#64748B; margin-bottom:0.9rem;">
                    Distribusi prediksi pada 20% data uji (hold-out set).
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.65rem;">
                    <div style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:700; color:#047857;">TRUE NEGATIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#065F46;">{tn}</div>
                        <div style="font-size:0.74rem; color:#047857;">Terencana → Aman</div>
                    </div>
                    <div style="background:#FFFBEB; border:1px solid #FDE68A; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:700; color:#B45309;">FALSE POSITIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#92400E;">{fp}</div>
                        <div style="font-size:0.74rem; color:#B45309;">Friksi tak perlu</div>
                    </div>
                    <div style="background:#FFF1F2; border:1px solid #FECDD3; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:700; color:#BE123C;">FALSE NEGATIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#9F1239;">{fn}</div>
                        <div style="font-size:0.74rem; color:#BE123C;">Impulsif terlewat</div>
                    </div>
                    <div style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:700; color:#047857;">TRUE POSITIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#065F46;">{tp}</div>
                        <div style="font-size:0.74rem; color:#047857;">Impulsif terdeteksi</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Global Feature Importance
    with st.container(border=True):
        st.markdown(
            '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; font-size:1.05rem; '
            'color:#0F172A; margin-bottom:0.2rem;">Global Feature Importance (Permutation Importance · ΔF1)</div>'
            '<div style="font-size:0.82rem; color:#64748B; margin-bottom:0.75rem;">'
            'Mengukur seberapa besar penurunan F1-Score di test set ketika nilai tiap fitur diacak—model-agnostic pada level fitur asli.</div>',
            unsafe_allow_html=True,
        )
        g = global_fi.head(10).assign(label=lambda x: x["feature"].map(FEATURE_LABELS))
        chart = (
            alt.Chart(g)
            .mark_bar(cornerRadiusEnd=6, color="#059669", height=22)
            .encode(
                x=alt.X("importance_mean:Q", title="Penurunan F1-Score (ΔF1)"),
                y=alt.Y("label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=240, labelOverlap=False)),
                tooltip=[
                    alt.Tooltip("label:N", title="Fitur"),
                    alt.Tooltip("importance_mean:Q", title="Rata-rata ΔF1", format=".4f"),
                    alt.Tooltip("importance_std:Q", title="Std Dev", format=".4f"),
                ],
            )
            .properties(height=320)
            .configure_view(strokeWidth=0)
            .configure_axis(gridColor="#F1F5F9", labelColor="#334155", titleColor="#64748B")
        )
        st.altair_chart(chart, width="stretch")
