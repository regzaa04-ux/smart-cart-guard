"""
views/overview.py - Page 1: Overview (Hero, Value Prop, Start CTA, AI Capabilities)
"""
import streamlit as st

from features import ALL_FEATURES


def render_overview(metrics: dict, on_navigate):
    best = metrics["best_model"]
    m = metrics["results"][best]["test"]
    n_feat = metrics.get("n_features", len(ALL_FEATURES))

    # Hero Section
    st.markdown(
        """
        <div class="sc-hero">
            <div class="sc-hero-badge">
                <span>●</span> AI-Powered Behavioral Finance Guardian · Digital Psychology
            </div>
            <h1>Lindungi Keputusan Belanja Anda Sebelum Checkout.</h1>
            <p>
                <strong>Smart Cart Guard</strong> memprediksi probabilitas <em>impulse buying</em> secara real-time
                sebelum transaksi terjadi—menggunakan sinyal perilaku digital dan <em>Explainable AI (SHAP)</em>
                untuk memberikan intervensi lembut yang tetap menghormati kendali penuh pengguna.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # CTA Row
    c_cta1, c_cta2, c_spacer = st.columns([1.4, 1.3, 2.3])
    with c_cta1:
        if st.button("Mulai Simulasi Belanja →", type="primary", use_container_width=True, key="hero_start_sim"):
            on_navigate("Shopping Simulation")
            st.rerun()
    with c_cta2:
        if st.button("Lihat Transparansi & Etika AI", type="secondary", use_container_width=True, key="hero_ethics"):
            on_navigate("Ethics & Trust")
            st.rerun()

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Quick KPI Strip
    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        ("AI Engine", best, "Terpilih via 5-Fold Stratified CV"),
        ("Test Accuracy", f"{m['accuracy']*100:.1f}%", f"ROC-AUC {m['roc_auc']:.3f} · Target ≥ 85%"),
        ("Behavioral Signals", f"{n_feat} Fitur", "Hasil seleksi fitur bernilai tinggi"),
        ("Explainability", "TreeSHAP", "Alasan transparan per sesi"),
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

    st.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)

    # Capabilities Section
    st.markdown(
        """
        <h3 style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:1.35rem; color:#0F172A; margin-bottom:0.25rem;">
            Bagaimana Smart Cart Guard Bekerja
        </h3>
        <p class="sc-page-desc">
            Dirancang sebagai lapisan proteksi cerdas (nudge layer) yang terintegrasi tepat sebelum tombol Bayar.
        </p>
        """,
        unsafe_allow_html=True,
    )

    f1, f2, f3 = st.columns(3)
    cards = [
        (
            "01 · Deteksi Sinyal Psikologi Digital",
            "Membaca pola waktu akses (larut malam / habis gajian), urgensi promo (flash sale & countdown timer), "
            "komposisi barang non-esensial, kecepatan memasukkan barang ke keranjang, hingga metode pembayaran 1-klik/PayLater.",
            "#ECFDF5",
            "#047857",
        ),
        (
            "02 · Explainable AI (SHAP)",
            "Bukan kotak hitam. Setiap skor risiko disertai penjelasan faktor pemicu dalam bahasa yang mudah dipahami "
            "orang awam serta kontribusi nilai SHAP untuk transparansi penuh.",
            "#EFF6FF",
            "#1D4ED8",
        ),
        (
            "03 · Intervensi Adaptif & Etis",
            "Risiko rendah berjalan mulus tanpa friksi. Risiko tinggi mengaktifkan cooling-off period, menyembunyikan "
            "timer urgensi, dan menampilkan estimasi biaya dalam jam kerja—namun selalu bisa dilewati pengguna.",
            "#FFFBEB",
            "#B45309",
        ),
    ]
    for col, (title, body, bg, fg) in zip([f1, f2, f3], cards):
        with col:
            st.markdown(
                f"""
                <div class="sc-card">
                    <div style="display:inline-block; background:{bg}; color:{fg}; font-weight:700;
                                font-size:0.74rem; padding:0.28rem 0.65rem; border-radius:8px; margin-bottom:0.8rem;">
                        CAPABILITY
                    </div>
                    <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1.05rem;
                                color:#0F172A; margin-bottom:0.55rem;">
                        {title}
                    </div>
                    <div style="font-size:0.9rem; line-height:1.6; color:#475569;">
                        {body}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)

    # Bottom Callout for Academic / Startup Demo Context
    st.markdown(
        """
        <div class="sc-card-flat" style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem;">
            <div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1rem; color:#0F172A;">
                    Siap mencoba simulasi keranjang belanja?
                </div>
                <div style="font-size:0.88rem; color:#64748B; margin-top:0.2rem;">
                    Pilih produk, coba skenario preset atau tambahkan barang incaran custom Anda, lalu klik <strong>Analyze My Cart</strong>.
                </div>
            </div>
            <div style="font-size:0.8rem; color:#059669; font-weight:600; background:#ECFDF5; padding:0.4rem 0.85rem; border-radius:999px;">
                COMP6065001 · Artificial Intelligence
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
