"""
views/ethics.py - Page 5: Ethics, Privacy & Expert Perspectives
Structured Ethical AI governance card + verified peer-reviewed expert
perspectives on impulse buying, dark patterns, and cooling-off nudges.
"""
import streamlit as st


def render_ethics():
    st.markdown(
        """
        <h2 class="sc-page-title">🌿 Ethics, Privacy & Expert Perspectives</h2>
        <p class="sc-page-desc">
            Landasan ilmiah dari pakar psikologi konsumen & ekonomi perilaku serta prinsip Ethical AI
            (UU PDP No. 27/2022, SE Menkominfo No. 9/2023, dan UNESCO Recommendation on the Ethics of AI).
        </p>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # Section 1: Perspektif Pakar & Landasan Ilmiah (Jurnal Peer-Reviewed)
    # -----------------------------------------------------------------------
    st.markdown(
        '<div class="sc-section-label">🎓 PERSPEKTIF PAKAR & VALIDASI ILMIAH (JURNAL PEER-REVIEWED)</div>',
        unsafe_allow_html=True,
    )

    experts = [
        (
            "Prof. Kathleen D. Vohs & Ronald J. Faber (2007)",
            "Journal of Consumer Research, Vol. 33(4)",
            "#CCFBF1",
            "#115E59",
            "Ego Depletion & Kontrol Diri",
            "“Ketika energi regulasi diri seseorang menipis (ego depletion), dorongan belanja impulsif dan "
            "nominal yang dibelanjakan meningkat signifikan karena rem rasional melemah.”",
            "Memvalidasi fitur jam akses larut malam (hour_of_day) dan kecepatan add-to-cart (time_to_cart_sec).",
        ),
        (
            "Prof. Drazen Prelec & George Loewenstein (1998)",
            "Marketing Science, Vol. 17(1)",
            "#FEF9C3",
            "#713F12",
            "Pain of Paying & Payment Decoupling",
            "“Pembayaran non-tunai dan tunda memisahkan rasa sakit membayar dari momen membeli (payment "
            "decoupling), sehingga hambatan mental untuk belanja konsumtif runtuh.”",
            "Memvalidasi fitur PayLater / E-Wallet 1-klik (payment_method) serta konversi biaya ke satuan jam kerja.",
        ),
        (
            "Ray Sin, Ted Harris, Simon Nilsson & Talia Beck (2025)",
            "Behavioural Public Policy · Cambridge Univ. Press, 9(1)",
            "#FFEDD5",
            "#9A3412",
            "Dark Patterns vs. Digital Nudge",
            "“Intervensi digital nudge berupa jeda penundaan (cooling-off) dan pertanyaan refleksi efektif "
            "meredam impulse buying akibat dark patterns tanpa merampas kebebasan konsumen.”",
            "Memvalidasi mekanisme Cooling-Off 15–24 jam, tombol Tahan Dulu, dan hak penuh opt-out.",
        ),
    ]

    exp_cols = st.columns(3, gap="medium")
    for col, (author, journal, bg, fg, topic, quote, mapping) in zip(exp_cols, experts):
        with col:
            st.markdown(
                f"""
                <div class="sc-card" style="display:flex; flex-direction:column; justify-content:space-between;">
                    <div>
                        <div style="display:inline-block; background:{bg}; color:{fg}; font-size:0.74rem;
                                    font-weight:800; padding:0.25rem 0.68rem; border-radius:999px; margin-bottom:0.65rem;">
                            🎓 {topic}
                        </div>
                        <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:0.98rem;
                                    color:#0F172A; line-height:1.3;">
                            {author}
                        </div>
                        <div style="font-size:0.76rem; font-weight:700; color:#0D9488; margin:0.18rem 0 0.65rem 0;">
                            {journal}
                        </div>
                        <div style="font-size:0.86rem; line-height:1.58; color:#334155; font-style:italic;
                                    background:#FFFDF9; border-left:3.5px solid {fg}; padding:0.6rem 0.75rem;
                                    border-radius:0 10px 10px 0; margin-bottom:0.75rem;">
                            {quote}
                        </div>
                    </div>
                    <div style="font-size:0.8rem; color:#1E293B; background:#F8FAFC; border:1px solid #E2E8F0;
                                padding:0.55rem 0.7rem; border-radius:10px; line-height:1.45;">
                        <strong style="color:#0F766E;">Penerapan di Smart Cart Guard:</strong> {mapping}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div style="background:#F0FDFA; border:1px solid #99F6E4; border-radius:16px;
                    padding:0.85rem 1.05rem; margin:0.9rem 0 1.45rem 0; color:#115E59; font-size:0.86rem; line-height:1.55;">
            <strong style="color:#0F766E;">📚 Konteks Psikologi Konsumen Indonesia & Transparansi:</strong>
            Kajian psikologi di Indonesia (antara lain publikasi Fakultas Psikologi UGM, BRPKM UNAIR, serta edukasi
            psikolog klinis) turut menekankan bahwa kombinasi <em>FOMO flash sale</em>, motif hedonis, dan kemudahan
            <em>PayLater</em> menjadi pemicu utama <em>impulse buying</em> pada dewasa awal, dengan aturan jeda 24 jam
            sebagai strategi kontrol diri yang direkomendasikan. Seluruh pandangan di atas bersumber dari literatur &
            publikasi ilmiah; wawancara pakar primer dijadwalkan sebagai tahap validasi lanjutan (<em>future work</em>).
        </div>
        """,
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # Section 2: 6 Pilar Ethical AI Governance
    # -----------------------------------------------------------------------
    st.markdown(
        '<div class="sc-section-label">🛡️ 6 PILAR ETHICAL AI & TATA KELOLA</div>',
        unsafe_allow_html=True,
    )

    pillars = [
        (
            "Privasi & Minimisasi Data",
            "UU PDP No. 27/2022",
            "#CCFBF1",
            "#115E59",
            "Hanya memproses sinyal perilaku sesi dan ringkasan agregat transaksi. Tidak mengumpulkan nama, "
            "gender, usia, lokasi presisi, atau isi percakapan. Idealnya inferensi dijalankan secara on-device.",
        ),
        (
            "Transparansi & Explainability",
            "Explainable AI (SHAP)",
            "#E0F2FE",
            "#0369A1",
            "Pengguna selalu berhak tahu mengapa sistem memberi peringatan. Setiap skor disertai alasan dalam "
            "bahasa awam serta kontribusi fitur SHAP, bukan keputusan kotak hitam.",
        ),
        (
            "Otonomi Pengguna (Bukan Paternalisme)",
            "Libertarian Nudge",
            "#FEF9C3",
            "#713F12",
            "Smart Cart Guard bersifat opt-in dan hanya memberikan jeda refleksi (cooling-off). Sistem tidak pernah "
            "memblokir transaksi secara permanen—keputusan akhir tetap di tangan pengguna.",
        ),
        (
            "Pencegahan Dual-Use & Dark Pattern",
            "Purpose Limitation",
            "#FFE4E6",
            "#9F1239",
            "Risiko terbesar model deteksi impulsif adalah penyalahgunaan oleh platform untuk menargetkan iklan "
            "agresif ke pengguna rentan. Skor risiko wajib terisolasi dari modul pemasaran/rekomendasi.",
        ),
        (
            "Fairness & Audit Bias",
            "Non-Discrimination",
            "#F3E8FF",
            "#6B21A8",
            "Fitur seperti PayLater atau hari gajian berpotensi menjadi proksi status ekonomi. Diperlukan audit "
            "False Positive Rate (FPR) lintas segmen agar kelompok tertentu tidak mengalami friksi berlebihan.",
        ),
        (
            "Kejujuran Ilmiah & Batasan Model",
            "Human-in-the-Loop",
            "#F1F5F9",
            "#334155",
            "Hasil prediksi adalah estimasi probabilitas perilaku, bukan diagnosis psikologis/klinis. Bahasa "
            "intervensi dibuat netral dan suportif tanpa melabeli pengguna sebagai 'boros'.",
        ),
    ]

    for i in range(0, len(pillars), 2):
        cols = st.columns(2, gap="medium")
        for col, (title, tag, bg, fg, desc) in zip(cols, pillars[i : i + 2]):
            with col:
                st.markdown(
                    f"""
                    <div class="sc-card" style="margin-bottom:0.85rem;">
                        <div style="display:inline-block; background:{bg}; color:{fg}; font-size:0.74rem;
                                    font-weight:800; padding:0.25rem 0.68rem; border-radius:999px; margin-bottom:0.65rem;">
                            {tag}
                        </div>
                        <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.05rem;
                                    color:#0F172A; margin-bottom:0.45rem;">
                            {title}
                        </div>
                        <div style="font-size:0.89rem; line-height:1.6; color:#334155;">
                            {desc}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sc-card-navy">
            <div class="sc-navy-accent" style="font-size:0.78rem; font-weight:800; letter-spacing:0.08em; text-transform:uppercase;">
                MODEL GOVERNANCE COMMITMENT
            </div>
            <div class="sc-navy-title" style="font-family:'Nunito',sans-serif; font-size:1.25rem; font-weight:900; margin-top:0.35rem;">
                AI untuk Kesejahteraan Finansial, Bukan Eksploitasi Perhatian
            </div>
            <div style="font-size:0.92rem; margin-top:0.5rem; line-height:1.65;">
                Smart Cart Guard dirancang sebagai <em>user-aligned AI</em>: berpihak pada kesejahteraan konsumen
                di era e-commerce yang penuh stimulus urgensi. Seluruh metrik, landasan jurnal pakar, keterbatasan
                data simulasi, dan hak opt-out pengguna disajikan secara terbuka untuk mendukung standar akademik dan industri.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
