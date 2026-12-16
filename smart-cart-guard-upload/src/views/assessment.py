"""
views/assessment.py - Page 3: AI Risk Assessment
Circular probability gauge, Low/Medium/High indicators, layperson-friendly factor
breakdown, SHAP explanation chart, and personalized intervention & cooling-off UX.
High-contrast light styling guaranteed across desktop & mobile (even under OS dark mode).
"""
import html
import re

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


def _md_inline_to_html(text: str) -> str:
    """Safely convert simple **bold** and *italic* markdown to high-contrast HTML."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def _render_shap_html_table(expl) -> str:
    rows_html = []
    for idx, r in expl.iterrows():
        c = float(r["contribution"])
        bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
        c_color = "#BE123C" if c > 0 else ("#047857" if c < 0 else "#475569")
        rows_html.append(
            f'<tr style="background:{bg}; border-bottom:1px solid #E2E8F0;">'
            f'<td style="padding:0.45rem 0.5rem; font-weight:600; color:#0F172A;">{html.escape(str(r["label"]))}</td>'
            f'<td style="padding:0.45rem 0.45rem; color:#334155;">{html.escape(str(r["value"]))}</td>'
            f'<td style="padding:0.45rem 0.5rem; font-weight:700; text-align:right; color:{c_color}; white-space:nowrap;">{c:+.3f}</td>'
            '</tr>'
        )
    return (
        '<div style="overflow-x:auto; border:1px solid #E2E8F0; border-radius:10px;">'
        '<table style="width:100%; border-collapse:collapse; font-size:0.8rem;">'
        '<thead><tr style="background:#F1F5F9; border-bottom:1.5px solid #CBD5E1;">'
        '<th style="padding:0.5rem; text-align:left; color:#0F172A; font-weight:700;">Fitur</th>'
        '<th style="padding:0.5rem 0.45rem; text-align:left; color:#0F172A; font-weight:700;">Nilai</th>'
        '<th style="padding:0.5rem; text-align:right; color:#0F172A; font-weight:700;">SHAP</th>'
        '</tr></thead><tbody>'
        + "".join(rows_html)
        + '</tbody></table></div>'
    )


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

    # High-Contrast Header Bar
    h1, h2 = st.columns([3, 1.1])
    with h1:
        st.markdown(
            f"""
            <h2 class="sc-page-title">AI Risk Assessment</h2>
            <p class="sc-page-desc">
                Hasil analisis real-time untuk <strong>{cart_count} produk</strong> di keranjang
                (Total <strong>{format_idr(cart_total)}</strong> · Mode: <strong>{html.escape(mode_label)}</strong>).
            </p>
            """,
            unsafe_allow_html=True,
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
            '<div style="font-size:0.8rem; font-weight:800; text-transform:uppercase; '
            'letter-spacing:0.06em; color:#475569;">Probabilitas Impulse Buying</div>'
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
            pill_bg = "#FFE4E6" if is_up else "#DEF7EC"
            pill_fg = "#9F1239" if is_up else "#03543F"
            arrow = "▲ Menaikkan risiko" if is_up else "▼ Menurunkan risiko"
            desc = (
                PLAIN_POSITIVE.get(feat, f"{r['label']} berkontribusi menaikkan risiko.")
                if is_up
                else PLAIN_PROTECTIVE.get(feat, f"{r['label']} membantu menjaga keputusan tetap rasional.")
            )
            rows.append(
                f'<div class="sc-factor-row {cls}">'
                f'<div><div style="font-weight:700; font-size:0.9rem; color:#0F172A;">{html.escape(str(r["label"]))} '
                f'<span style="font-weight:600; color:#475569; font-size:0.8rem;">({html.escape(str(r["value"]))})</span></div>'
                f'<div style="font-size:0.84rem; color:#334155; margin-top:0.12rem; line-height:1.45;">{html.escape(desc)}</div></div>'
                f'<span style="background:{pill_bg}; color:{pill_fg}; font-size:0.74rem; font-weight:700; '
                f'padding:0.28rem 0.65rem; border-radius:999px; white-space:nowrap;">{arrow}</span>'
                '</div>'
            )
        factors_card = (
            '<div class="sc-card">'
            '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.08rem; '
            'color:#0F172A; margin-bottom:0.2rem;">Faktor Utama di Balik Skor Ini</div>'
            '<div style="font-size:0.86rem; color:#475569; margin-bottom:0.9rem; line-height:1.45;">'
            'Ringkasan dalam bahasa sehari-hari agar mudah dipahami sebelum Anda memutuskan checkout.</div>'
            + "".join(rows)
            + '</div>'
        )
        st.markdown(factors_card, unsafe_allow_html=True)

    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)

    # Middle Section: Personalized Recommendations & Interactive Cooling-off Nudge
    rec_col, shap_col = st.columns([1.15, 1.35], gap="large")

    with rec_col:
        accent_bg = {"Low": "#DEF7EC", "Medium": "#FEF3C7", "High": "#FFE4E6"}[level_en]
        accent_fg = {"Low": "#03543F", "Medium": "#92400E", "High": "#9F1239"}[level_en]

        with st.container(border=True):
            actions_html = "".join(f"<li>{_md_inline_to_html(act)}</li>" for act in actions)
            tips_block = ""
            if tips:
                tips_items = "".join(f"<li>{_md_inline_to_html(tip)}</li>" for tip in tips)
                tips_block = (
                    '<div style="font-weight:700; font-size:0.9rem; color:#0F172A; margin:0.75rem 0 0.35rem 0;">'
                    'Pesan Personal Berdasarkan Pemicu:</div>'
                    f'<ul class="sc-rec-list">{tips_items}</ul>'
                )

            st.markdown(
                f'<div style="display:inline-block; background:{accent_bg}; color:{accent_fg}; '
                f'font-size:0.74rem; font-weight:800; padding:0.28rem 0.7rem; border-radius:8px; margin-bottom:0.55rem;">'
                f'PERSONALIZED INTERVENTION · {level_en.upper()} RISK</div>'
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; '
                'font-size:1.08rem; color:#0F172A; margin-bottom:0.55rem;">Rekomendasi Tindakan Sistem</div>'
                f'<ul class="sc-rec-list">{actions_html}</ul>'
                f'{tips_block}',
                unsafe_allow_html=True,
            )

            # Interactive Cooling-off / Work-hours perspective for High Risk
            if level_en == "High":
                hourly_wage = 50000
                work_hours = max(0.5, cart_total / hourly_wage)
                st.markdown(
                    '<div style="background:#FFF1F2; border:1.5px solid #FDA4AF; border-radius:12px; '
                    'padding:0.9rem 1rem; margin:0.75rem 0;">'
                    '<div style="font-weight:800; font-size:0.9rem; color:#9F1239;">Cooling-Off Period Aktif (15 Menit)</div>'
                    f'<div style="font-size:0.85rem; color:#881337; margin-top:0.25rem; line-height:1.55;">'
                    f'Total keranjang <strong style="color:#881337;">{format_idr(cart_total)}</strong> setara dengan sekitar '
                    f'<strong style="color:#881337;">{work_hours:.1f} jam kerja</strong> (estimasi Rp 50.000/jam). '
                    'Simpan ke wishlist dulu atau tetap lanjutkan secara sadar.</div></div>',
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                with b1:
                    if st.button("Simpan ke Wishlist (24 Jam)", type="primary", use_container_width=True):
                        st.markdown(
                            '<div style="background:#ECFDF5; border:1px solid #6EE7B7; border-radius:10px; '
                            'padding:0.65rem 0.85rem; color:#065F46; font-size:0.85rem; font-weight:600; margin-top:0.4rem;">'
                            '✓ Tersimpan! Smart Cart Guard akan mengingatkan Anda 24 jam lagi.</div>',
                            unsafe_allow_html=True,
                        )
                with b2:
                    if st.button("Tetap Lanjut Checkout", type="secondary", use_container_width=True):
                        st.markdown(
                            '<div style="background:#EFF6FF; border:1px solid #BFDBFE; border-radius:10px; '
                            'padding:0.65rem 0.85rem; color:#1E3A8A; font-size:0.85rem; font-weight:600; margin-top:0.4rem;">'
                            'Pilihan dihormati (opt-out). Anda tetap memegang kendali penuh atas transaksi.</div>',
                            unsafe_allow_html=True,
                        )
            elif level_en == "Medium":
                if st.button("Simpan ke Wishlist & Pertimbangkan Nanti", type="primary", use_container_width=True):
                    st.markdown(
                        '<div style="background:#ECFDF5; border:1px solid #6EE7B7; border-radius:10px; '
                        'padding:0.65rem 0.85rem; color:#065F46; font-size:0.85rem; font-weight:600; margin-top:0.4rem;">'
                        '✓ Barang disimpan ke wishlist untuk membantu keputusan lebih tenang.</div>',
                        unsafe_allow_html=True,
                    )

    # SHAP Technical Visualization Card
    with shap_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; '
                'font-size:1.08rem; color:#0F172A; margin-bottom:0.2rem;">Penjelasan Model (SHAP Contribution)</div>'
                '<div style="font-size:0.85rem; color:#475569; margin-bottom:0.65rem; line-height:1.45;">'
                'Nilai positif (merah) mendorong prediksi ke arah <em>Impulsif</em>; nilai negatif (hijau) menekan risiko.</div>',
                unsafe_allow_html=True,
            )
            top8 = expl.head(8).copy()
            top8["Arah"] = top8["contribution"].apply(lambda v: "Menaikkan risiko" if v > 0 else "Menurunkan risiko")
            chart = (
                alt.Chart(top8)
                .mark_bar(cornerRadiusEnd=6, height=22)
                .encode(
                    x=alt.X("contribution:Q", title="SHAP (log-odds)"),
                    y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=145, labelOverlap=False)),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Menaikkan risiko", "Menurunkan risiko"],
                            range=["#E11D48", "#059669"],
                        ),
                        legend=alt.Legend(orient="bottom", direction="horizontal", title=None, labelColor="#1E293B", labelFontWeight="bold"),
                    ),
                    tooltip=[
                        alt.Tooltip("label:N", title="Fitur"),
                        alt.Tooltip("value:N", title="Nilai Sesi"),
                        alt.Tooltip("contribution:Q", title="Kontribusi", format="+.3f"),
                    ],
                )
                .properties(height=310)
                .configure(background="#FFFFFF")
                .configure_view(strokeWidth=0, fill="#FFFFFF")
                .configure_axis(gridColor="#E2E8F0", labelColor="#1E293B", titleColor="#334155")
            )
            st.altair_chart(chart, width="stretch")

            with st.expander(f"Lihat tabel kontribusi SHAP lengkap ({len(expl)} fitur)"):
                st.markdown(_render_shap_html_table(expl), unsafe_allow_html=True)
