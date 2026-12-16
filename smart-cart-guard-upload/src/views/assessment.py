"""
views/assessment.py - Page 3: AI Risk Assessment
Circular probability gauge, Low/Medium/High indicators, layperson-friendly factor
breakdown, SHAP explanation chart, and personalized intervention & cooling-off UX.
"""
import altair as alt
import streamlit as st

from catalog import SCENARIOS, build_scenario_cart, cart_to_feature_row, sale_price
from explain import explain, interventions, predict, risk_level
from ui_theme import format_idr, render_circular_gauge

PLAIN_POSITIVE = {
    "hour_of_day": "Belanja di jam larut membuat kontrol diri cenderung lebih lemah.",
    "days_since_payday": "Momen baru gajian sering memicu dorongan belanja spontan.",
    "discount_type": "Promo mendesak (seperti Flash Sale) mendorong keputusan terburu-buru.",
    "discount_pct": "Persentase diskon besar mengalihkan fokus dari kebutuhan sebenarnya.",
    "countdown_timer": "Timer hitung mundur menciptakan tekanan psikologis agar cepat checkout.",
    "time_to_cart_sec": "Produk dimasukkan ke keranjang sangat cepat tanpa pertimbangan panjang.",
    "product_view_sec": "Waktu membaca detail produk relatif singkat.",
    "products_viewed": "Sedikit membandingkan alternatif produk sebelum memilih.",
    "read_reviews": "Belum sempat memeriksa ulasan pembeli lain.",
    "from_wishlist": "Barang belum masuk daftar rencana (wishlist) sebelumnya.",
    "payment_method": "Metode pembayaran instan 1-klik (PayLater/e-wallet) mengurangi 'rasa sakit membayar'.",
    "traffic_source": "Datang dari live shopping, media sosial, atau notifikasi promo.",
    "category": "Kategori produk bersifat hedonis/emosional (fashion, beauty, hobi, jajanan).",
    "cart_value_ratio": "Total keranjang lebih tinggi dari rata-rata kebiasaan belanja Anda.",
    "non_essential_ratio": "Sebagian besar nilai keranjang berasal dari barang non-esensial.",
    "promo_item_ratio": "Keranjang didominasi barang promo/flash sale yang memicu urgensi.",
    "promo_purchase_ratio": "Histori menunjukkan kebiasaan sering bertransaksi saat ada promo.",
    "return_rate": "Riwayat retur/pembatalan mengindikasikan pernah menyesal pasca-beli.",
}

PLAIN_PROTECTIVE = {
    "from_wishlist": "Barang sudah ada di wishlist—tanda pembelian yang direncanakan.",
    "read_reviews": "Anda meluangkan waktu membaca ulasan sebelum membeli.",
    "time_to_cart_sec": "Anda tidak terburu-buru memasukkan barang ke keranjang.",
    "product_view_sec": "Anda cukup teliti melihat informasi produk.",
    "products_viewed": "Anda membandingkan beberapa produk sebelum memilih.",
    "category": "Kategori kebutuhan pokok/kesehatan cenderung lebih rasional.",
    "non_essential_ratio": "Mayoritas keranjang adalah kebutuhan esensial/pokok.",
    "promo_item_ratio": "Keranjang tidak didominasi barang promo agresif.",
    "payment_method": "Transfer bank/COD membuat pengeluaran terasa lebih nyata dan terukur.",
    "traffic_source": "Anda datang lewat pencarian langsung, bukan pemicu promo.",
    "hour_of_day": "Waktu belanja berada di jam produktif dengan kontrol diri lebih baik.",
    "discount_type": "Tidak terdorong oleh promo berbatas waktu.",
    "countdown_timer": "Tidak ada tekanan timer hitung mundur.",
    "cart_value_ratio": "Total belanja berada dalam rentang wajar kebiasaan Anda.",
}


def render_assessment(bundle: dict, on_navigate):
    if "last_feature_row" not in st.session_state:
        sc = SCENARIOS["midnight_flash"]
        default_items = build_scenario_cart("midnight_flash")
        st.session_state["last_feature_row"] = cart_to_feature_row(default_items, sc["context"])
        st.session_state["last_cart_total"] = sum(sale_price(i) for i in default_items)
        st.session_state["last_cart_count"] = len(default_items)
        st.session_state["last_mode_label"] = f"Preset: {sc['name']}"

    row = st.session_state["last_feature_row"]
    cart_total = st.session_state.get("last_cart_total", 0)
    cart_count = st.session_state.get("last_cart_count", 1)
    mode_label = st.session_state.get("last_mode_label", "Custom / Manual")

    prob = predict(bundle, row)
    level_id = risk_level(prob)
    level_en = {"Rendah": "Low", "Sedang": "Medium", "Tinggi": "High"}[level_id]
    expl = explain(bundle, row)
    actions, tips = interventions(level_id, expl)

    # Header bar
    h1, h2 = st.columns([3, 1.1])
    with h1:
        st.markdown("## AI Risk Assessment")
        st.caption(
            f"Hasil analisis real-time untuk **{cart_count} produk** di keranjang "
            f"(Total **{format_idr(cart_total)}** · Mode: **{mode_label}**)."
        )
    with h2:
        if st.button("← Ubah Keranjang", type="secondary", use_container_width=True):
            on_navigate("Shopping Simulation")
            st.rerun()

    # Top Section: Circular Gauge + Layperson Factor Summary
    g_col, f_col = st.columns([1.15, 1.85], gap="large")

    with g_col:
        gauge_html = (
            '<div class="sc-card" style="text-align:center;">'
            '<div style="font-size:0.78rem; font-weight:700; text-transform:uppercase; '
            'letter-spacing:0.06em; color:#64748B;">Probabilitas Impulse Buying</div>'
            f'{render_circular_gauge(prob, level_en, level_id)}'
            '</div>'
        )
        st.markdown(gauge_html, unsafe_allow_html=True)

    with f_col:
        top_factors = expl.head(5)
        rows = []
        for _, r in top_factors.iterrows():
            feat = r["feature"]
            val = r["contribution"]
            is_up = val > 0
            cls = "sc-factor-up" if is_up else "sc-factor-down"
            pill_bg = "#FFF1F2" if is_up else "#ECFDF5"
            pill_fg = "#BE123C" if is_up else "#047857"
            arrow = "▲ Menaikkan risiko" if is_up else "▼ Menurunkan risiko"
            desc = (
                PLAIN_POSITIVE.get(feat, f"{r['label']} berkontribusi menaikkan risiko.")
                if is_up
                else PLAIN_PROTECTIVE.get(feat, f"{r['label']} membantu menjaga keputusan tetap rasional.")
            )
            rows.append(
                f'<div class="sc-factor-row {cls}">'
                f'<div><div style="font-weight:700; font-size:0.88rem; color:#0F172A;">{r["label"]} '
                f'<span style="font-weight:500; color:#64748B; font-size:0.78rem;">({r["value"]})</span></div>'
                f'<div style="font-size:0.8rem; color:#475569; margin-top:0.1rem;">{desc}</div></div>'
                f'<span style="background:{pill_bg}; color:{pill_fg}; font-size:0.72rem; font-weight:700; '
                f'padding:0.25rem 0.6rem; border-radius:999px; white-space:nowrap;">{arrow}</span>'
                '</div>'
            )
        factors_card = (
            '<div class="sc-card">'
            '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; font-size:1.08rem; '
            'color:#0F172A; margin-bottom:0.2rem;">Faktor Utama di Balik Skor Ini</div>'
            '<div style="font-size:0.84rem; color:#64748B; margin-bottom:0.9rem;">'
            'Ringkasan dalam bahasa sehari-hari agar mudah dipahami sebelum Anda memutuskan checkout.</div>'
            + "".join(rows)
            + '</div>'
        )
        st.markdown(factors_card, unsafe_allow_html=True)

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Middle Section: Personalized Recommendations & Interactive Cooling-off Nudge
    rec_col, shap_col = st.columns([1.15, 1.35], gap="large")

    with rec_col:
        accent_bg = {"Low": "#ECFDF5", "Medium": "#FFFBEB", "High": "#FFF1F2"}[level_en]
        accent_fg = {"Low": "#047857", "Medium": "#B45309", "High": "#BE123C"}[level_en]

        with st.container(border=True):
            st.markdown(
                f'<div style="display:inline-block; background:{accent_bg}; color:{accent_fg}; '
                f'font-size:0.74rem; font-weight:700; padding:0.25rem 0.65rem; border-radius:8px; margin-bottom:0.5rem;">'
                f'PERSONALIZED INTERVENTION · {level_en.upper()} RISK</div>'
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; '
                'font-size:1.05rem; color:#0F172A; margin-bottom:0.5rem;">Rekomendasi Tindakan Sistem</div>',
                unsafe_allow_html=True,
            )
            for act in actions:
                st.markdown(f"- {act}")

            if tips:
                st.markdown("**Pesan Personal Berdasarkan Pemicu:**")
                for tip in tips:
                    st.markdown(f"- {tip}")

            # Interactive Cooling-off / Work-hours perspective for High Risk
            if level_en == "High":
                hourly_wage = 50000
                work_hours = max(0.5, cart_total / hourly_wage)
                st.markdown(
                    '<div style="background:#FFF1F2; border:1px solid #FECDD3; border-radius:12px; '
                    'padding:0.85rem 1rem; margin:0.75rem 0;">'
                    '<div style="font-weight:700; font-size:0.86rem; color:#9F1239;">Cooling-Off Period Aktif (15 Menit)</div>'
                    f'<div style="font-size:0.82rem; color:#881337; margin-top:0.25rem; line-height:1.5;">'
                    f'Total keranjang <strong>{format_idr(cart_total)}</strong> setara dengan sekitar '
                    f'<strong>{work_hours:.1f} jam kerja</strong> (estimasi Rp 50.000/jam). '
                    'Simpan ke wishlist dulu atau tetap lanjutkan secara sadar.</div></div>',
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Simpan ke Wishlist (24 Jam)", type="primary", use_container_width=True):
                        st.success("Tersimpan! Smart Cart Guard akan mengingatkan Anda 24 jam lagi.")
                with b2:
                    if st.button("Tetap Lanjut Checkout", type="secondary", use_container_width=True):
                        st.info("Pilihan dihormati (opt-out). Anda tetap memegang kendali penuh atas transaksi.")
            elif level_en == "Medium":
                if st.button("Simpan ke Wishlist & Pertimbangkan Nanti", type="primary", use_container_width=True):
                    st.success("Barang disimpan ke wishlist untuk membantu keputusan lebih tenang.")

    # SHAP Technical Visualization Card
    with shap_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:700; '
                'font-size:1.05rem; color:#0F172A; margin-bottom:0.2rem;">Penjelasan Model (SHAP Contribution)</div>'
                '<div style="font-size:0.82rem; color:#64748B; margin-bottom:0.65rem;">'
                'Nilai positif (merah) mendorong prediksi ke arah <em>Impulsif</em>; nilai negatif (hijau) menekan risiko.</div>',
                unsafe_allow_html=True,
            )
            top8 = expl.head(8).copy()
            top8["Arah"] = top8["contribution"].apply(lambda v: "Menaikkan risiko" if v > 0 else "Menurunkan risiko")
            chart = (
                alt.Chart(top8)
                .mark_bar(cornerRadiusEnd=6, height=22)
                .encode(
                    x=alt.X("contribution:Q", title=expl.attrs.get("unit", "Kontribusi SHAP")),
                    y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=210, labelOverlap=False)),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Menaikkan risiko", "Menurunkan risiko"],
                            range=["#E11D48", "#059669"],
                        ),
                        legend=alt.Legend(orient="top", title=None),
                    ),
                    tooltip=[
                        alt.Tooltip("label:N", title="Fitur"),
                        alt.Tooltip("value:N", title="Nilai Sesi"),
                        alt.Tooltip("contribution:Q", title="Kontribusi", format="+.3f"),
                    ],
                )
                .properties(height=310)
                .configure_view(strokeWidth=0)
                .configure_axis(gridColor="#F1F5F9", labelColor="#334155", titleColor="#64748B")
            )
            st.altair_chart(chart, width="stretch")

            with st.expander(f"Lihat tabel kontribusi SHAP lengkap ({len(expl)} fitur)"):
                st.dataframe(expl.astype({"value": str}), width="stretch")
