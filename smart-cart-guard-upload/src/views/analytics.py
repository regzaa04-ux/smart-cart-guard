"""
views/analytics.py - Page 4: Model Insights & Evaluation
Clean startup-grade ML performance dashboard for academic defense.
Uses high-contrast HTML tables & white-background Altair charts so readability is
100% preserved even on dark-mode devices.
"""
import altair as alt
import pandas as pd
import streamlit as st

from features import ALL_FEATURES, FEATURE_LABELS


def _render_comparison_table(metrics: dict) -> str:
    best = metrics["best_model"]
    headers = ["Algoritma", "CV F1", "Accuracy", "Precision", "Recall", "F1", "ROC-AUC"]
    th_html = "".join(
        f'<th style="padding:0.6rem 0.65rem; text-align:{"left" if i == 0 else "right"}; '
        'color:#0F172A; font-weight:800; font-size:0.8rem; white-space:nowrap;">'
        f'{h}</th>'
        for i, h in enumerate(headers)
    )
    rows_html = []
    for name, res in metrics["results"].items():
        t = res["test"]
        is_best = name == best
        bg = "#ECFDF5" if is_best else "#FFFFFF"
        fw = "800" if is_best else "500"
        name_lbl = f"{name} ★" if is_best else name
        vals = [
            f"{res['cv_f1']:.3f}",
            f"{t['accuracy']*100:.1f}%",
            f"{t['precision']*100:.1f}%",
            f"{t['recall']*100:.1f}%",
            f"{t['f1']*100:.1f}%",
            f"{t['roc_auc']:.3f}",
        ]
        tds = (
            f'<td style="padding:0.62rem 0.65rem; font-weight:{fw}; color:{"#047857" if is_best else "#0F172A"}; '
            f'white-space:nowrap;">{name_lbl}</td>'
            + "".join(
                f'<td style="padding:0.62rem 0.65rem; text-align:right; font-weight:{fw}; '
                f'color:{"#065F46" if is_best else "#334155"};">{v}</td>'
                for v in vals
            )
        )
        rows_html.append(f'<tr style="background:{bg}; border-bottom:1px solid #E2E8F0;">{tds}</tr>')

    return (
        '<div style="overflow-x:auto; border:1px solid #E2E8F0; border-radius:12px;">'
        '<table style="width:100%; border-collapse:collapse; font-size:0.86rem;">'
        f'<thead><tr style="background:#F1F5F9; border-bottom:1.5px solid #CBD5E1;">{th_html}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody></table></div>'
    )


def render_analytics(metrics: dict, global_fi: pd.DataFrame):
    best = metrics["best_model"]
    m = metrics["results"][best]["test"]
    n_feat = metrics.get("n_features", len(ALL_FEATURES))

    st.markdown(
        f"""
        <h2 class="sc-page-title">📊 Model Insights & Evaluation</h2>
        <p class="sc-page-desc">
            Evaluasi objektif pipeline Machine Learning (<strong>{best}</strong> terpilih via 5-Fold Stratified CV ·
            <strong>{metrics['n_rows']:,} sampel</strong> · <strong>{n_feat} fitur terseleksi</strong> · dilatih {metrics['trained_at']}).
        </p>
        """,
        unsafe_allow_html=True,
    )

    if "synthetic" in str(metrics.get("data", "")):
        st.markdown(
            """
            <div style="background:#EFF6FF; border:1.5px solid #BFDBFE; border-radius:12px;
                        padding:0.85rem 1.05rem; margin-bottom:1rem; color:#1E3A8A; font-size:0.88rem; line-height:1.55;">
                <strong style="color:#1E3A8A;">Catatan Integritas Akademik:</strong>
                Model saat ini dilatih pada dataset simulasi (sintetis) berbasis hipotesis literatur psikologi konsumen
                untuk memvalidasi arsitektur pipeline. Untuk validasi empiris manusia nyata, latih ulang menggunakan data
                kuesioner/log nyata via <code style="background:#DBEAFE; color:#1E3A8A; padding:0.1rem 0.35rem; border-radius:5px;">python src/train.py --data data/data_nyata.csv</code>.
            </div>
            """,
            unsafe_allow_html=True,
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
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.06rem; '
                'color:#0F172A; margin-bottom:0.2rem;">Perbandingan Algoritma (Test Set)</div>'
                '<div style="font-size:0.84rem; color:#475569; margin-bottom:0.8rem;">'
                'Seleksi model dilakukan berdasarkan skor CV-F1 untuk mencegah <em>data leakage</em> pada test set.</div>'
                + _render_comparison_table(metrics),
                unsafe_allow_html=True,
            )

            dropped = metrics.get("dropped_features", [])
            if dropped:
                st.markdown(
                    f'<div style="font-size:0.82rem; color:#475569; margin-top:0.75rem; line-height:1.5;">'
                    f'<strong style="color:#0F172A;">Optimasi Feature Selection:</strong> {len(dropped)} fitur bising/berkontribusi rendah dihapus '
                    f'(<code style="background:#F1F5F9; color:#0F172A; padding:0.1rem 0.35rem; border-radius:4px;">{", ".join(dropped)}</code>) '
                    'dan digantikan sinyal komposisi keranjang dinamis '
                    '(<code style="background:#F1F5F9; color:#0F172A; padding:0.1rem 0.35rem; border-radius:4px;">non_essential_ratio</code>, '
                    '<code style="background:#F1F5F9; color:#0F172A; padding:0.1rem 0.35rem; border-radius:4px;">promo_item_ratio</code>).</div>',
                    unsafe_allow_html=True,
                )

    with right:
        cm = m["confusion_matrix"]
        tn, fp = cm[0][0], cm[0][1]
        fn, tp = cm[1][0], cm[1][1]
        st.markdown(
            f"""
            <div class="sc-card">
                <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:1.06rem;
                            color:#0F172A; margin-bottom:0.25rem;">
                    Confusion Matrix ({best})
                </div>
                <div style="font-size:0.84rem; color:#475569; margin-bottom:0.9rem;">
                    Distribusi prediksi pada 20% data uji (hold-out set).
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:0.65rem;">
                    <div style="background:#ECFDF5; border:1px solid #84E1BC; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:800; color:#03543F;">TRUE NEGATIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#065F46;">{tn}</div>
                        <div style="font-size:0.75rem; font-weight:600; color:#047857;">Terencana → Aman</div>
                    </div>
                    <div style="background:#FFFBEB; border:1px solid #FCD34D; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:800; color:#92400E;">FALSE POSITIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#92400E;">{fp}</div>
                        <div style="font-size:0.75rem; font-weight:600; color:#B45309;">Friksi tak perlu</div>
                    </div>
                    <div style="background:#FFF1F2; border:1px solid #FDA4AF; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:800; color:#9F1239;">FALSE NEGATIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#9F1239;">{fn}</div>
                        <div style="font-size:0.75rem; font-weight:600; color:#BE123C;">Impulsif terlewat</div>
                    </div>
                    <div style="background:#ECFDF5; border:1px solid #84E1BC; border-radius:12px; padding:0.9rem; text-align:center;">
                        <div style="font-size:0.72rem; font-weight:800; color:#03543F;">TRUE POSITIVE</div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.6rem; font-weight:800; color:#065F46;">{tp}</div>
                        <div style="font-size:0.75rem; font-weight:600; color:#047857;">Impulsif terdeteksi</div>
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
            '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.06rem; '
            'color:#0F172A; margin-bottom:0.2rem;">Global Feature Importance (Permutation Importance · ΔF1)</div>'
            '<div style="font-size:0.84rem; color:#475569; margin-bottom:0.75rem;">'
            'Mengukur seberapa besar penurunan F1-Score di test set ketika nilai tiap fitur diacak—model-agnostic pada level fitur asli.</div>',
            unsafe_allow_html=True,
        )
        g = global_fi.head(10).assign(label=lambda x: x["feature"].map(FEATURE_LABELS))
        chart = (
            alt.Chart(g)
            .mark_bar(cornerRadiusEnd=8, color="#0D9488", height=22)
            .encode(
                x=alt.X("importance_mean:Q", title="ΔF1 (Importance)"),
                y=alt.Y("label:N", sort="-x", title=None, axis=alt.Axis(labelLimit=155, labelOverlap=False)),
                tooltip=[
                    alt.Tooltip("label:N", title="Fitur"),
                    alt.Tooltip("importance_mean:Q", title="Rata-rata ΔF1", format=".4f"),
                    alt.Tooltip("importance_std:Q", title="Std Dev", format=".4f"),
                ],
            )
            .properties(height=320)
            .configure(background="#FFFFFF")
            .configure_view(strokeWidth=0, fill="#FFFFFF")
            .configure_axis(gridColor="#E2E8F0", labelColor="#1E293B", titleColor="#334155")
        )
        st.altair_chart(chart, width="stretch")
