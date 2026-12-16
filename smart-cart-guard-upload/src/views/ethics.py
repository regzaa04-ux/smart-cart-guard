"""
views/ethics.py - Page 5: Ethics & Trust
Structured Ethical AI governance card covering UU PDP, transparency, autonomy,
anti-dual-use (dark patterns), and fairness.
"""
import streamlit as st


def render_ethics():
    st.markdown(
        """
        <h2 class="sc-page-title">Ethics, Privacy & Trust</h2>
        <p class="sc-page-desc">
            Analisis Ethical AI untuk Smart Cart Guard — mengacu pada UU PDP No. 27/2022,
            SE Menkominfo No. 9/2023 tentang Etika AI, dan UNESCO Recommendation on the Ethics of AI.
        </p>
        """,
        unsafe_allow_html=True,
    )

    pillars = [
        (
            "Privasi & Minimisasi Data",
            "UU PDP No. 27/2022",
            "#ECFDF5",
            "#047857",
            "Hanya memproses sinyal perilaku sesi dan ringkasan agregat transaksi. Tidak mengumpulkan nama, "
            "gender, usia, lokasi presisi, atau isi percakapan. Idealnya inferensi dijalankan secara on-device.",
        ),
        (
            "Transparansi & Explainability",
            "Explainable AI (SHAP)",
            "#EFF6FF",
            "#1D4ED8",
            "Pengguna selalu berhak tahu mengapa sistem memberi peringatan. Setiap skor disertai alasan dalam "
            "bahasa awam serta kontribusi fitur SHAP, bukan keputusan kotak hitam.",
        ),
        (
            "Otonomi Pengguna (Bukan Paternalisme)",
            "Libertarian Nudge",
            "#FFFBEB",
            "#B45309",
            "Smart Cart Guard bersifat opt-in dan hanya memberikan jeda refleksi (cooling-off). Sistem tidak pernah "
            "memblokir transaksi secara permanen—keputusan akhir tetap di tangan pengguna.",
        ),
        (
            "Pencegahan Dual-Use & Dark Pattern",
            "Purpose Limitation",
            "#FFF1F2",
            "#BE123C",
            "Risiko terbesar model deteksi impulsif adalah penyalahgunaan oleh platform untuk menargetkan iklan "
            "agresif ke pengguna rentan. Skor risiko wajib terisolasi dari modul pemasaran/rekomendasi.",
        ),
        (
            "Fairness & Audit Bias",
            "Non-Discrimination",
            "#F5F3FF",
            "#6D28D9",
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
                        <div style="display:inline-block; background:{bg}; color:{fg}; font-size:0.72rem;
                                    font-weight:700; padding:0.25rem 0.65rem; border-radius:8px; margin-bottom:0.65rem;">
                            {tag}
                        </div>
                        <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1.02rem;
                                    color:#0F172A; margin-bottom:0.45rem;">
                            {title}
                        </div>
                        <div style="font-size:0.88rem; line-height:1.6; color:#475569;">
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
            <div class="sc-navy-accent" style="font-size:0.78rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase;">
                MODEL GOVERNANCE COMMITMENT
            </div>
            <div class="sc-navy-title" style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.2rem; font-weight:700; margin-top:0.35rem;">
                AI untuk Kesejahteraan Finansial, Bukan Eksploitasi Perhatian
            </div>
            <div style="font-size:0.9rem; margin-top:0.5rem; line-height:1.65;">
                Smart Cart Guard dirancang sebagai <em>user-aligned AI</em>: berpihak pada kesejahteraan konsumen
                di era e-commerce yang penuh stimulus urgensi. Seluruh metrik, keterbatasan data simulasi, dan
                hak opt-out pengguna disajikan secara terbuka untuk mendukung standar akademik dan industri.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
