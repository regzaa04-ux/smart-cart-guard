"""
views/overview.py - Page 1: Overview (Cheerful Hero, Friendly Copy, Quick KPIs)
"""
import streamlit as st

from features import ALL_FEATURES


def render_overview(metrics: dict, on_navigate):
    best = metrics["best_model"]
    m = metrics["results"][best]["test"]
    n_feat = metrics.get("n_features", len(ALL_FEATURES))

    # Cheerful Bright Hero Banner (Mint -> Sky -> Peach, dark high-contrast text)
    st.markdown(
        """
        <div class="sc-hero">
            <div class="sc-hero-badge">
                <span>✨</span> Teman Cerdas Anti-Khilaf · Psikologi Digital & Explainable AI
            </div>
            <h1>Yuk, Cek Dulu Sebelum Khilaf Checkout!</h1>
            <p>
                <strong>Smart Cart Guard</strong> menemani belanjamu secara real-time—membaca sinyal
                <em>impulse buying</em> sebelum tombol bayar diklik, menjelaskan alasannya lewat
                <em>TreeSHAP</em>, dan memberi jeda lembut supaya dompet tetap aman tanpa memaksa.
            </p>
            <div class="sc-hero-emoji">🛒🛡️</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # CTA Row
    c_cta1, c_cta2, c_spacer = st.columns([1.45, 1.35, 2.2])
    with c_cta1:
        if st.button("🛍️ Mulai Simulasi Belanja →", type="primary", use_container_width=True, key="hero_start_sim"):
            on_navigate("Shopping Simulation")
            st.rerun()
    with c_cta2:
        if st.button("🎓 Perspektif Pakar & Etika AI", type="secondary", use_container_width=True, key="hero_ethics"):
            on_navigate("Ethics & Trust")
            st.rerun()

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Quick KPI Strip
    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        ("🧠 AI Engine", best, "Terpilih via 5-Fold Stratified CV"),
        ("🎯 Test Accuracy", f"{m['accuracy']*100:.1f}%", f"ROC-AUC {m['roc_auc']:.3f} · Target ≥ 85%"),
        ("✨ Behavioral Signals", f"{n_feat} Fitur", "Hasil seleksi fitur bernilai tinggi"),
        ("🔍 Explainability", "TreeSHAP", "Alasan transparan per sesi"),
    ]
    for col, (lbl, val, sub) in zip([k1, k2, k3, k4], kpis):
        with col:
            st.markdown(
                f"""
                <div class="sc-kpi">
                    <div class="sc-kpi-label">{lbl}</div>
                    <div class="sc-kpi-val">{val}</div>
                    <div class="sc-kpi-sub">{sub}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.65rem'></div>", unsafe_allow_html=True)

    # Capabilities Section
    st.markdown(
        """
        <h3 style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.45rem; color:#0F172A; margin-bottom:0.25rem;">
            ✨ Gimana Cara Smart Cart Guard Menjagamu?
        </h3>
        <p class="sc-page-desc">
            Ringan, transparan, dan bersahabat—hadir tepat sebelum kamu menekan tombol Bayar.
        </p>
        """,
        unsafe_allow_html=True,
    )

    f1, f2, f3 = st.columns(3, gap="medium")
    cards = [
        (
            "01 · Baca Sinyal Psikologi Digital",
            "Mengenali momen rawan khilaf: belanja larut malam, flash sale & countdown timer, "
            "dominasi barang non-esensial, kecepatan masuk keranjang, hingga PayLater 1-klik.",
            "#CCFBF1",
            "#115E59",
            "🧠 STEP 1",
        ),
        (
            "02 · Jelaskan Alasannya (TreeSHAP)",
            "Bukan kotak hitam yang bikin bingung! Setiap skor risiko langsung disertai penjelasan "
            "pemicu utama dalam bahasa sehari-hari beserta grafik kontribusi SHAP.",
            "#FEF9C3",
            "#713F12",
            "🔍 STEP 2",
        ),
        (
            "03 · Jeda Lembut & Tetap Bebas",
            "Belanja terencana jalan terus tanpa gangguan. Kalau risiko tinggi, muncul jeda cooling-off "
            "dan hitung-hitungan jam kerja—tetapi keputusan akhir 100% tetap di tanganmu.",
            "#FFEDD5",
            "#9A3412",
            "⏸️ STEP 3",
        ),
    ]
    for col, (title, body, bg, fg, tag) in zip([f1, f2, f3], cards):
        with col:
            st.markdown(
                f"""
                <div class="sc-card">
                    <div style="display:inline-block; background:{bg}; color:{fg}; font-weight:800;
                                font-size:0.75rem; padding:0.28rem 0.72rem; border-radius:999px; margin-bottom:0.8rem;">
                        {tag}
                    </div>
                    <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.08rem;
                                color:#0F172A; margin-bottom:0.5rem;">
                        {title}
                    </div>
                    <div style="font-size:0.9rem; line-height:1.6; color:#334155;">
                        {body}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="sc-card-flat" style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem;">
            <div>
                <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.05rem; color:#0F172A;">
                    Siap tes seberapa aman keranjang belanjamu? 🛒
                </div>
                <div style="font-size:0.88rem; color:#475569; margin-top:0.2rem;">
                    Coba pilih produk di katalog, masukkan barang incaranmu sendiri, lalu buka popup keranjang dan klik <strong>Analyze My Cart</strong>!
                </div>
            </div>
            <div style="font-size:0.8rem; color:#115E59; font-weight:800; background:#CCFBF1; padding:0.42rem 0.9rem; border-radius:999px;">
                COMP6065001 · Artificial Intelligence
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
