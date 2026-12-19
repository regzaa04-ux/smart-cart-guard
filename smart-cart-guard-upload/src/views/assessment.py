"""
views/assessment.py - Page 3: AI Risk Assessment
Circular probability gauge, friendly factor breakdown, interactive Cooling-Off
celebration with st.balloons(), and white-background TreeSHAP explanation chart.
"""
import html
import re

import altair as alt
import streamlit as st

from catalog import SCENARIOS, build_scenario_cart, cart_to_feature_row, sale_price
from explain import explain, interventions, predict, risk_level
from ui_theme import format_idr, render_circular_gauge

PLAIN_POSITIVE = {
    "hour_of_day": "Belanja di jam larut bikin kontrol diri gampang goyah.",
    "days_since_payday": "Baru gajian sering bikin tangan gatal mau checkout!",
    "discount_type": "Promo mendesak (seperti Flash Sale) mendorong keputusan buru-buru.",
    "discount_pct": "Diskon besar bikin kita fokus ke potongannya, bukan kebutuhannya.",
    "countdown_timer": "Timer hitung mundur menciptakan tekanan biar cepat bayar.",
    "time_to_cart_sec": "Produk masuk keranjang super cepat tanpa pikir panjang.",
    "product_view_sec": "Waktu membaca detail produk masih cukup singkat.",
    "products_viewed": "Baru sedikit membandingkan produk alternatif sebelum memilih.",
    "read_reviews": "Belum sempat cek ulasan dari pembeli lain.",
    "from_wishlist": "Barang belum ada di wishlist sebelumnya (pembelian spontan).",
    "payment_method": "Pembayaran 1-klik (PayLater/e-wallet) mengurangi 'rasa sakit membayar'.",
    "traffic_source": "Datang dari live shopping, media sosial, atau notifikasi promo.",
    "category": "Kategori ini bersifat hedonis (fashion, beauty, hobi, jajanan).",
    "cart_value_ratio": "Total keranjang lebih tinggi dari rata-rata belanjamu biasanya.",
    "non_essential_ratio": "Mayoritas isi keranjangmu berupa barang non-esensial.",
    "promo_item_ratio": "Keranjang didominasi barang promo/flash sale yang memicu FOMO.",
    "promo_purchase_ratio": "Riwayatmu menunjukkan sering tergiur transaksi saat promo.",
    "return_rate": "Ada riwayat retur/pembatalan — tanda pernah menyesal setelah beli.",
}

PLAIN_PROTECTIVE = {
    "from_wishlist": "Barang sudah masuk wishlist — tanda belanja yang terencana!",
    "read_reviews": "Keren! Kamu meluangkan waktu baca ulasan sebelum beli.",
    "time_to_cart_sec": "Kamu nggak buru-buru memasukkan barang ke keranjang.",
    "product_view_sec": "Kamu teliti membaca detail produk terlebih dulu.",
    "products_viewed": "Kamu membandingkan beberapa alternatif sebelum memilih.",
    "category": "Kategori kebutuhan pokok/kesehatan cenderung lebih rasional.",
    "non_essential_ratio": "Sebagian besar keranjangmu adalah kebutuhan pokok.",
    "promo_item_ratio": "Keranjangmu tidak didominasi promo agresif.",
    "payment_method": "Transfer bank/COD bikin pengeluaran terasa lebih nyata & terukur.",
    "traffic_source": "Kamu datang lewat pencarian sendiri, bukan godaan promo.",
    "hour_of_day": "Waktu belanjamu di jam produktif dengan fokus lebih baik.",
    "discount_type": "Tidak terdorong oleh promo berbatas waktu.",
    "countdown_timer": "Tidak ada tekanan timer hitung mundur.",
    "cart_value_ratio": "Total belanja masih dalam rentang wajar kebiasaanmu.",
}


def _md_inline_to_html(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def _render_shap_html_table(expl) -> str:
    rows_html = []
    for idx, r in expl.iterrows():
        c = float(r["contribution"])
        bg = "#FFFFFF" if idx % 2 == 0 else "#F8FAFC"
        c_color = "#E11D48" if c > 0 else ("#0D9488" if c < 0 else "#475569")
        rows_html.append(
            f'<tr style="background:{bg}; border-bottom:1px solid #E2E8F0;">'
            f'<td style="padding:0.45rem 0.5rem; font-weight:600; color:#0F172A;">{html.escape(str(r["label"]))}</td>'
            f'<td style="padding:0.45rem 0.45rem; color:#334155;">{html.escape(str(r["value"]))}</td>'
            f'<td style="padding:0.45rem 0.5rem; font-weight:800; text-align:right; color:{c_color}; white-space:nowrap;">{c:+.3f}</td>'
            '</tr>'
        )
    return (
        '<div style="overflow-x:auto; border:1px solid #E2E8F0; border-radius:12px;">'
        '<table style="width:100%; border-collapse:collapse; font-size:0.8rem;">'
        '<thead><tr style="background:#F0FDFA; border-bottom:1.5px solid #99F6E4;">'
        '<th style="padding:0.5rem; text-align:left; color:#0F172A; font-weight:800;">Fitur</th>'
        '<th style="padding:0.5rem 0.45rem; text-align:left; color:#0F172A; font-weight:800;">Nilai</th>'
        '<th style="padding:0.5rem; text-align:right; color:#0F172A; font-weight:800;">SHAP</th>'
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

    # Header bar
    h1, h2 = st.columns([3, 1.15])
    with h1:
        st.markdown(
            f"""
            <h2 class="sc-page-title">🛡️ AI Risk Assessment</h2>
            <p class="sc-page-desc">
                Ini hasil analisis real-time untuk <strong>{cart_count} produk</strong> di keranjangmu
                (Total <strong>{format_idr(cart_total)}</strong> · Mode: <strong>{html.escape(mode_label)}</strong>).
            </p>
            """,
            unsafe_allow_html=True,
        )
    with h2:
        st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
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
            pill_bg = "#FFE4E6" if is_up else "#CCFBF1"
            pill_fg = "#9F1239" if is_up else "#115E59"
            arrow = "▲ Naikkan risiko" if is_up else "▼ Turunkan risiko"
            desc = (
                PLAIN_POSITIVE.get(feat, f"{r['label']} berkontribusi menaikkan risiko.")
                if is_up
                else PLAIN_PROTECTIVE.get(feat, f"{r['label']} membantu menjaga keputusan tetap rasional.")
            )
            rows.append(
                f'<div class="sc-factor-row {cls}">'
                f'<div><div style="font-weight:800; font-size:0.9rem; color:#0F172A;">{html.escape(str(r["label"]))} '
                f'<span style="font-weight:600; color:#475569; font-size:0.8rem;">({html.escape(str(r["value"]))})</span></div>'
                f'<div style="font-size:0.84rem; color:#334155; margin-top:0.12rem; line-height:1.45;">{html.escape(desc)}</div></div>'
                f'<span style="background:{pill_bg}; color:{pill_fg}; font-size:0.74rem; font-weight:800; '
                f'padding:0.28rem 0.68rem; border-radius:999px; white-space:nowrap;">{arrow}</span>'
                '</div>'
            )
        factors_card = (
            '<div class="sc-card">'
            '<div style="font-family:\'Nunito\',sans-serif; font-weight:900; font-size:1.12rem; '
            'color:#0F172A; margin-bottom:0.2rem;">🔍 Kenapa Skornya Segini?</div>'
            '<div style="font-size:0.86rem; color:#475569; margin-bottom:0.9rem; line-height:1.45;">'
            'Ini 5 sinyal perilaku terkuat di keranjangmu saat ini dalam bahasa yang mudah dipahami.</div>'
            + "".join(rows)
            + '</div>'
        )
        st.markdown(factors_card, unsafe_allow_html=True)

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

    # Middle Section: Personalized Recommendations & Cooling-Off Celebration
    rec_col, shap_col = st.columns([1.15, 1.35], gap="large")

    with rec_col:
        accent_bg = {"Low": "#CCFBF1", "Medium": "#FEF9C3", "High": "#FFE4E6"}[level_en]
        accent_fg = {"Low": "#115E59", "Medium": "#713F12", "High": "#9F1239"}[level_en]

        with st.container(border=True):
            actions_html = "".join(f"<li>{_md_inline_to_html(act)}</li>" for act in actions)
            tips_block = ""
            if tips:
                tips_items = "".join(f"<li>{_md_inline_to_html(tip)}</li>" for tip in tips)
                tips_block = (
                    '<div style="font-weight:800; font-size:0.9rem; color:#0F172A; margin:0.75rem 0 0.35rem 0;">'
                    '💬 Pesan Personal untuk Kamu:</div>'
                    f'<ul class="sc-rec-list">{tips_items}</ul>'
                )

            st.markdown(
                f'<div style="display:inline-block; background:{accent_bg}; color:{accent_fg}; '
                f'font-size:0.75rem; font-weight:800; padding:0.28rem 0.72rem; border-radius:999px; margin-bottom:0.55rem;">'
                f'PERSONALIZED NUDGE · {level_en.upper()} RISK</div>'
                '<div style="font-family:\'Nunito\',sans-serif; font-weight:900; '
                'font-size:1.12rem; color:#0F172A; margin-bottom:0.55rem;">💡 Rekomendasi untuk Kamu</div>'
                f'<ul class="sc-rec-list">{actions_html}</ul>'
                f'{tips_block}',
                unsafe_allow_html=True,
            )

            # Work-hours perspective for High/Medium Risk
            if level_en in ("High", "Medium") and cart_total > 0:
                hourly_wage = 50000
                work_hours = max(0.5, cart_total / hourly_wage)
                box_bg = "#FFF1F2" if level_en == "High" else "#FFFBEB"
                box_bd = "#FDA4AF" if level_en == "High" else "#FCD34D"
                box_fg = "#9F1239" if level_en == "High" else "#92400E"
                heading_txt = (
                    "⏸️ Cooling-Off Period Disarankan (15 Menit)"
                    if level_en == "High"
                    else "🤔 Yuk, Jeda Sebentar Sebelum Bayar"
                )
                st.markdown(
                    f'<div style="background:{box_bg}; border:1.5px solid {box_bd}; border-radius:14px; '
                    f'padding:0.9rem 1rem; margin:0.75rem 0;">'
                    f'<div style="font-weight:800; font-size:0.92rem; color:{box_fg};">{heading_txt}</div>'
                    f'<div style="font-size:0.86rem; color:{box_fg}; margin-top:0.25rem; line-height:1.55;">'
                    f'Total keranjang <strong style="color:{box_fg};">{format_idr(cart_total)}</strong> setara dengan sekitar '
                    f'<strong style="color:{box_fg};">{work_hours:.1f} jam kerja</strong> (estimasi Rp 50.000/jam). '
                    'Coba tahan dulu biar dompetmu makin aman—atau tetap lanjutkan secara sadar!</div></div>',
                    unsafe_allow_html=True,
                )

            # Interactive Cooling-Off Hold Button (triggers st.balloons() + savings appreciation!)
            b1, b2 = st.columns([1.45, 1.0])
            with b1:
                if st.button(
                    "⏸️ Tahan Dulu (Simpan ke Cooling-Off)",
                    key="hold_cta",
                    use_container_width=True,
                ):
                    st.session_state["cooling_off_celebrated"] = True
                    st.session_state["saved_today_total"] = (
                        st.session_state.get("saved_today_total", 0) + cart_total
                    )
                    st.balloons()
                    st.toast(f"🎉 Hebat! Kamu baru saja menyelamatkan {format_idr(cart_total)}!", icon="💰")
            with b2:
                if st.button("Tetap Lanjut Checkout", type="secondary", use_container_width=True, key="opt_out_cta"):
                    st.session_state["cooling_off_celebrated"] = False
                    st.markdown(
                        '<div style="background:#F0FDFA; border:1px solid #99F6E4; border-radius:12px; '
                        'padding:0.65rem 0.85rem; color:#115E59; font-size:0.85rem; font-weight:600; margin-top:0.5rem;">'
                        '👍 Pilihanmu dihormati (opt-out). Keputusan akhir selalu ada di tanganmu!</div>',
                        unsafe_allow_html=True,
                    )

            if st.session_state.get("cooling_off_celebrated"):
                saved_now = format_idr(cart_total)
                saved_acc = format_idr(st.session_state.get("saved_today_total", cart_total))
                st.markdown(
                    f"""
                    <div style="background:linear-gradient(120deg, #CCFBF1 0%, #FEF9C3 100%);
                                border:1.5px solid #14B8A6; border-radius:16px; padding:1rem 1.1rem; margin-top:0.75rem;">
                        <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.05rem; color:#0F172A;">
                            🎉 Keren banget! Kamu berhasil tahan godaan!
                        </div>
                        <div style="font-size:0.88rem; color:#1E293B; margin-top:0.3rem; line-height:1.55;">
                            Barang disimpan ke daftar <strong>Cooling-Off 24 Jam</strong>. Kamu baru saja
                            menyelamatkan <strong style="color:#0F766E;">{saved_now}</strong> dari belanja impulsif!
                            <br><span style="font-size:0.8rem; color:#475569;">Total tabungan yang diselamatkan hari ini: <strong>{saved_acc}</strong> 💰</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # SHAP Technical Visualization Card
    with shap_col:
        with st.container(border=True):
            st.markdown(
                '<div style="font-family:\'Nunito\',sans-serif; font-weight:900; '
                'font-size:1.12rem; color:#0F172A; margin-bottom:0.2rem;">📊 Penjelasan Model (TreeSHAP)</div>'
                '<div style="font-size:0.85rem; color:#475569; margin-bottom:0.65rem; line-height:1.45;">'
                'Batang merah muda mendorong ke arah <em>Impulsif</em>; batang hijau mint membantu menahan risiko.</div>',
                unsafe_allow_html=True,
            )
            top8 = expl.head(8).copy()
            top8["Arah"] = top8["contribution"].apply(lambda v: "Menaikkan risiko" if v > 0 else "Menurunkan risiko")
            chart = (
                alt.Chart(top8)
                .mark_bar(cornerRadiusEnd=8, height=22)
                .encode(
                    x=alt.X("contribution:Q", title="SHAP (log-odds)"),
                    y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=150, labelOverlap=False)),
                    color=alt.Color(
                        "Arah:N",
                        scale=alt.Scale(
                            domain=["Menaikkan risiko", "Menurunkan risiko"],
                            range=["#F43F5E", "#0D9488"],
                        ),
                        legend=alt.Legend(
                            orient="bottom",
                            direction="horizontal",
                            title=None,
                            labelColor="#1E293B",
                            labelFontWeight="bold",
                        ),
                    ),
                    tooltip=[
                        alt.Tooltip("label:N", title="Fitur"),
                        alt.Tooltip("value:N", title="Nilai Sesi"),
                        alt.Tooltip("contribution:Q", title="Kontribusi", format="+.3f"),
                    ],
                )
                .properties(height=315)
                .configure(background="#FFFFFF")
                .configure_view(strokeWidth=0, fill="#FFFFFF")
                .configure_axis(gridColor="#E2E8F0", labelColor="#1E293B", titleColor="#334155")
            )
            st.altair_chart(chart, width="stretch")

            with st.expander(f"📋 Lihat tabel kontribusi SHAP lengkap ({len(expl)} fitur)"):
                st.markdown(_render_shap_html_table(expl), unsafe_allow_html=True)
