"""
views/simulation.py - Page 2: Shopping Simulation
Full-width cheerful e-commerce storefront (3 columns on desktop),
interactive Cart & Checkout popup modal (@st.dialog), custom item form,
dynamic preset-to-custom mode switching, and toast micro-interactions.
"""
from pathlib import Path

import streamlit as st

from catalog import (
    CUSTOM_CATEGORY_OPTIONS,
    PRODUCTS,
    SCENARIOS,
    build_scenario_cart,
    cart_to_feature_row,
    compute_cart_composition,
    make_catalog_cart_item,
    make_custom_cart_item,
    normalize_cart_items,
    product_image_path,
    sale_price,
    sync_custom_context,
)
from ui_theme import format_idr, img_to_data_uri, queue_toast

WIDGET_FIELD_MAP = [
    ("payment_method", "sim_w_payment_method", str),
    ("traffic_source", "sim_w_traffic_source", str),
    ("hour_of_day", "sim_w_hour_of_day", int),
    ("time_to_cart_sec", "sim_w_time_to_cart_sec", int),
    ("days_since_payday", "sim_w_days_since_payday", int),
    ("product_view_sec", "sim_w_product_view_sec", int),
    ("products_viewed", "sim_w_products_viewed", int),
    ("countdown_timer", "sim_w_countdown_timer", bool),
    ("from_wishlist", "sim_w_from_wishlist", bool),
    ("read_reviews", "sim_w_read_reviews", bool),
    ("promo_purchase_ratio", "sim_w_promo_purchase_ratio", float),
    ("return_rate", "sim_w_return_rate", float),
]

SCENARIO_TAG_STYLES = {
    "planned": ("#CCFBF1", "#115E59", "#5EEAD4"),
    "weekend_browse": ("#FEF9C3", "#713F12", "#FACC15"),
    "midnight_flash": ("#FFE4E6", "#9F1239", "#FDA4AF"),
}


def _sync_widgets_from_ctx():
    ctx = st.session_state["sim_ctx"]
    for field, wkey, cast in WIDGET_FIELD_MAP:
        st.session_state[wkey] = cast(ctx[field])


def _init_sim_state():
    if "sim_scenario" not in st.session_state:
        st.session_state["sim_scenario"] = "midnight_flash"
    if "sim_cart" not in st.session_state:
        st.session_state["sim_cart"] = build_scenario_cart("midnight_flash")
    else:
        st.session_state["sim_cart"] = normalize_cart_items(st.session_state["sim_cart"])
    if "sim_ctx" not in st.session_state:
        st.session_state["sim_ctx"] = dict(SCENARIOS["midnight_flash"]["context"])
    else:
        base = SCENARIOS["midnight_flash"]["context"]
        for k, v in base.items():
            st.session_state["sim_ctx"].setdefault(k, v)
    if "sim_overrides" not in st.session_state:
        st.session_state["sim_overrides"] = set()
    if "custom_item_counter" not in st.session_state:
        st.session_state["custom_item_counter"] = 0

    if any(wkey not in st.session_state for _, wkey, _ in WIDGET_FIELD_MAP):
        _sync_widgets_from_ctx()


def _apply_scenario(key: str):
    st.session_state["sim_scenario"] = key
    st.session_state["sim_cart"] = build_scenario_cart(key)
    st.session_state["sim_ctx"] = dict(SCENARIOS[key]["context"])
    st.session_state["sim_overrides"] = set()
    _sync_widgets_from_ctx()


def _switch_to_custom_and_sync():
    """Aktifkan mode Custom / Manual dan perbarui fitur turunan secara dinamis."""
    st.session_state["sim_scenario"] = "custom"
    st.session_state["sim_ctx"] = sync_custom_context(
        st.session_state["sim_cart"],
        st.session_state["sim_ctx"],
        st.session_state["sim_overrides"],
    )
    _sync_widgets_from_ctx()


def _on_ctx_widget_change(field: str, wkey: str, store_as_int: bool = False):
    raw = st.session_state[wkey]
    st.session_state["sim_ctx"][field] = int(raw) if store_as_int else raw
    st.session_state["sim_overrides"].add(field)
    _switch_to_custom_and_sync()


@st.dialog("🛒 Keranjang Belanja & Checkout", width="large")
def open_cart_checkout_dialog(on_analyze):
    _init_sim_state()
    cart_items = st.session_state["sim_cart"]
    is_custom_mode = st.session_state["sim_scenario"] == "custom"
    comp = compute_cart_composition(cart_items)
    subtotal_orig = comp["total_orig"]
    subtotal_now = comp["total_now"]
    total_saved = max(0, subtotal_orig - subtotal_now)

    mode_pill = (
        '<span class="sc-pill-custom">✎ Mode: Custom / Manual</span>'
        if is_custom_mode
        else f'<span class="sc-pill-badge">✓ Preset: {SCENARIOS[st.session_state["sim_scenario"]]["name"]}</span>'
    )
    st.markdown(
        f'<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; '
        f'gap:0.5rem; margin-bottom:0.85rem;">'
        f'<span style="font-size:0.9rem; color:#334155; font-weight:500;">'
        f'Cek isi keranjang & konteks belanjamu sebelum klik analisis AI!</span>'
        f'{mode_pill}</div>',
        unsafe_allow_html=True,
    )

    col_items, col_ctx = st.columns([1.15, 1.05], gap="large")

    # Left: Cart Items & Totals
    with col_items:
        st.markdown(
            f'<div class="sc-section-label">1. ISI KERANJANG ({len(cart_items)} ITEM)</div>',
            unsafe_allow_html=True,
        )
        if not cart_items:
            st.markdown(
                '<div style="background:#FFF7ED; border:1.5px dashed #FDBA74; border-radius:16px; '
                'padding:1rem; color:#9A3412; font-size:0.9rem; text-align:center;">'
                '🛒 Keranjangmu masih kosong nih! Tutup popup ini lalu pilih produk di katalog atau tambah barang custom.</div>',
                unsafe_allow_html=True,
            )
        else:
            for idx, item in enumerate(cart_items):
                fp = sale_price(item)
                tags = [item["category_label"]]
                if item.get("is_custom"):
                    tags.append("Custom ✨")
                if item.get("is_promo"):
                    tags.append(
                        "Flash Sale 🔥"
                        if item.get("discount_type") == "flash_sale"
                        else f"Promo -{item['discount_pct']}%"
                    )
                else:
                    tags.append("Harga Normal")
                tags.append("Wishlist 💚" if item.get("from_wishlist") else "Bukan Wishlist")
                tag_line = " · ".join(tags)

                ic1, ic2 = st.columns([4.4, 1.0])
                with ic1:
                    st.markdown(
                        '<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:14px; '
                        'padding:0.65rem 0.8rem; margin-bottom:0.45rem;">'
                        f'<div style="font-weight:800; font-size:0.88rem; color:#0F172A; line-height:1.3;">{item["name"]}</div>'
                        f'<div style="font-size:0.74rem; color:#475569; margin-top:0.15rem;">{tag_line}</div>'
                        f'<div style="font-weight:900; font-size:0.92rem; color:#EA580C; margin-top:0.2rem;">{format_idr(fp)}</div>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                with ic2:
                    if st.button("✕", key=f"dlg_del_{item['id']}_{idx}", help="Hapus item ini", use_container_width=True):
                        removed_name = item["name"]
                        st.session_state["sim_cart"].pop(idx)
                        _switch_to_custom_and_sync()
                        queue_toast(f"🗑️ {removed_name} dihapus dari keranjang.", icon="🗑️")
                        st.session_state["_reopen_cart_dialog"] = True
                        st.rerun()

            ne_pct = int(round(comp["non_essential_ratio"] * 100))
            pr_pct = int(round(comp["promo_item_ratio"] * 100))
            st.markdown(
                '<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-radius:16px; '
                'padding:0.85rem 1rem; margin-top:0.5rem;">'
                '<div style="display:flex; gap:0.4rem; flex-wrap:wrap; margin-bottom:0.65rem;">'
                f'<span style="font-size:0.75rem; font-weight:800; background:#FFE4E6; color:#9F1239; '
                f'border:1px solid #FDA4AF; padding:0.22rem 0.65rem; border-radius:999px;">Non-Esensial: {ne_pct}%</span>'
                f'<span style="font-size:0.75rem; font-weight:800; background:#FEF9C3; color:#713F12; '
                f'border:1px solid #FACC15; padding:0.22rem 0.65rem; border-radius:999px;">Promo/Flash Sale: {pr_pct}%</span>'
                '</div>'
                f'<div style="display:flex; justify-content:space-between; font-size:0.85rem; color:#475569;"><span>Harga normal</span><span>{format_idr(subtotal_orig)}</span></div>'
                f'<div style="display:flex; justify-content:space-between; font-size:0.85rem; font-weight:700; color:#EA580C; margin-top:0.2rem;"><span>Hemat promo</span><span>- {format_idr(total_saved)}</span></div>'
                '<div style="display:flex; justify-content:space-between; font-family:\'Nunito\',sans-serif; font-weight:900; font-size:1.15rem; color:#0F172A; margin-top:0.55rem; padding-top:0.5rem; border-top:1.5px dashed #CBD5E1;">'
                f'<span>Total Checkout</span><span>{format_idr(subtotal_now)}</span></div>'
                '</div>',
                unsafe_allow_html=True,
            )

    # Right: Checkout Context Controls
    with col_ctx:
        st.markdown(
            '<div class="sc-section-label">2. KONTEKS CHECKOUT</div>',
            unsafe_allow_html=True,
        )
        pay_labels = {
            "bank_transfer": "Transfer Bank",
            "cod": "Bayar di Tempat (COD)",
            "e_wallet": "E-Wallet 1-Klik Cepat (GoPay/OVO/Dana)",
            "credit_card": "Kartu Kredit",
            "paylater": "PayLater 1-Klik Cepat (Cicilan Instan)",
        }
        pay_keys = list(pay_labels.keys())
        st.selectbox(
            "Metode Pembayaran",
            pay_keys,
            format_func=lambda x: pay_labels[x],
            key="sim_w_payment_method",
            on_change=_on_ctx_widget_change,
            args=("payment_method", "sim_w_payment_method", False),
        )

        src_labels = {
            "search": "Cari Sendiri di Kolom Pencarian",
            "direct": "Langsung Buka Aplikasi",
            "push_notification": "Klik Notifikasi Promo",
            "social_media": "Tautan Media Sosial",
            "live_shopping": "Live Shopping / Flash Stream",
        }
        src_keys = list(src_labels.keys())
        st.selectbox(
            "Asal Kunjungan",
            src_keys,
            format_func=lambda x: src_labels[x],
            key="sim_w_traffic_source",
            on_change=_on_ctx_widget_change,
            args=("traffic_source", "sim_w_traffic_source", False),
        )

        st.slider(
            "Jam Belanja (00–23)",
            0,
            23,
            key="sim_w_hour_of_day",
            on_change=_on_ctx_widget_change,
            args=("hour_of_day", "sim_w_hour_of_day", True),
        )

        st.slider(
            "Waktu hingga Add-to-Cart (detik)",
            5,
            1800,
            key="sim_w_time_to_cart_sec",
            help="Otomatis menyesuaikan saat kamu menambah barang secara manual; geser untuk mengatur kecepatan keputusan.",
            on_change=_on_ctx_widget_change,
            args=("time_to_cart_sec", "sim_w_time_to_cart_sec", True),
        )

        with st.expander("⚙️ Advanced Settings (Parameter Perilaku & Histori)"):
            st.markdown(
                '<div style="font-size:0.82rem; color:#475569; margin-bottom:0.55rem; line-height:1.45;">'
                'Otomatis menyesuaikan di mode Custom / Manual, dan bisa kamu ubah manual untuk pengujian mendalam.</div>',
                unsafe_allow_html=True,
            )
            a1, a2 = st.columns(2)
            with a1:
                st.slider(
                    "Hari sejak gajian",
                    0,
                    30,
                    key="sim_w_days_since_payday",
                    on_change=_on_ctx_widget_change,
                    args=("days_since_payday", "sim_w_days_since_payday", True),
                )
                st.number_input(
                    "Lama lihat produk (detik)",
                    1,
                    1800,
                    key="sim_w_product_view_sec",
                    on_change=_on_ctx_widget_change,
                    args=("product_view_sec", "sim_w_product_view_sec", True),
                )
                st.number_input(
                    "Produk dibandingkan",
                    1,
                    100,
                    key="sim_w_products_viewed",
                    on_change=_on_ctx_widget_change,
                    args=("products_viewed", "sim_w_products_viewed", True),
                )
            with a2:
                st.checkbox(
                    "Countdown timer aktif",
                    key="sim_w_countdown_timer",
                    on_change=_on_ctx_widget_change,
                    args=("countdown_timer", "sim_w_countdown_timer", True),
                )
                st.checkbox(
                    "Semua barang dari wishlist",
                    key="sim_w_from_wishlist",
                    on_change=_on_ctx_widget_change,
                    args=("from_wishlist", "sim_w_from_wishlist", True),
                )
                st.checkbox(
                    "Membaca ulasan",
                    key="sim_w_read_reviews",
                    on_change=_on_ctx_widget_change,
                    args=("read_reviews", "sim_w_read_reviews", True),
                )

            st.slider(
                "Proporsi belanja historis saat promo",
                0.0,
                1.0,
                key="sim_w_promo_purchase_ratio",
                on_change=_on_ctx_widget_change,
                args=("promo_purchase_ratio", "sim_w_promo_purchase_ratio", False),
            )
            st.slider(
                "Tingkat retur / pembatalan",
                0.0,
                1.0,
                key="sim_w_return_rate",
                on_change=_on_ctx_widget_change,
                args=("return_rate", "sim_w_return_rate", False),
            )

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    # Primary CTA inside Dialog
    if st.button(
        "🔍 Analyze My Cart →",
        type="primary",
        use_container_width=True,
        disabled=(len(cart_items) == 0),
        key="dlg_analyze_cart_cta",
    ):
        ctx = st.session_state["sim_ctx"]
        feature_row = cart_to_feature_row(cart_items, ctx)
        st.session_state["last_feature_row"] = feature_row
        st.session_state["last_cart_total"] = subtotal_now
        st.session_state["last_cart_count"] = len(cart_items)
        st.session_state["last_mode_label"] = (
            "Custom / Manual"
            if is_custom_mode
            else f"Preset: {SCENARIOS[st.session_state['sim_scenario']]['name']}"
        )
        st.session_state["cooling_off_celebrated"] = False
        st.session_state["_reopen_cart_dialog"] = False
        queue_toast("🔍 Analisis AI selesai! Yuk lihat skor risikomu.", icon="🛡️")
        on_analyze()
        st.rerun()


def render_simulation(root: Path, on_analyze):
    _init_sim_state()

    cart_items = st.session_state["sim_cart"]
    comp = compute_cart_composition(cart_items)
    subtotal_now = comp["total_now"]
    is_custom_mode = st.session_state["sim_scenario"] == "custom"

    # Top Header (cart button lives cleanly in the global header bar — no duplicate button here)
    ne_pct = int(round(comp["non_essential_ratio"] * 100))
    pr_pct = int(round(comp["promo_item_ratio"] * 100))
    mode_badge = (
        '<span class="sc-pill-custom">✎ Mode Aktif: Custom / Manual</span>'
        if is_custom_mode
        else f'<span class="sc-pill-solid">✓ Preset Aktif: {SCENARIOS[st.session_state["sim_scenario"]]["name"]}</span>'
    )
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:0.5rem; flex-wrap:wrap; margin-bottom:0.45rem;">
            {mode_badge}
            <span style="font-size:0.76rem; font-weight:800; color:#9F1239; background:#FFE4E6;
                         border:1px solid #FDA4AF; padding:0.25rem 0.7rem; border-radius:999px;">
                Non-Esensial {ne_pct}%
            </span>
            <span style="font-size:0.76rem; font-weight:800; color:#713F12; background:#FEF9C3;
                         border:1px solid #FACC15; padding:0.25rem 0.7rem; border-radius:999px;">
                Promo {pr_pct}%
            </span>
        </div>
        <h2 class="sc-page-title">🛍️ Shopping Simulation</h2>
        <p class="sc-page-desc">
            Yuk, cek dulu sebelum khilaf! Pilih skenario cepat, masukin barang dari katalog,
            atau tambahkan barang incaranmu sendiri—lalu klik tombol <strong>🛒 Keranjang</strong> di pojok kanan atas untuk analisis AI.
        </p>
        """,
        unsafe_allow_html=True,
    )

    # 1. Scenario Quick-Switch Strip
    st.markdown(
        '<div class="sc-section-label">✨ SKENARIO BELANJA CEPAT (DEMO PRESET)</div>',
        unsafe_allow_html=True,
    )
    sc_cols = st.columns(3, gap="medium")
    for col, (skey, sdata) in zip(sc_cols, SCENARIOS.items()):
        active = st.session_state["sim_scenario"] == skey
        border = "#0D9488" if active else "#E2E8F0"
        border_w = "2px" if active else "1px"
        bg = "#F0FDFA" if active else "#FFFFFF"
        t_bg, t_fg, t_bd = SCENARIO_TAG_STYLES.get(skey, ("#CCFBF1", "#115E59", "#5EEAD4"))

        with col:
            st.markdown(
                f"""
                <div style="background:{bg}; border:{border_w} solid {border}; border-radius:18px;
                            padding:1rem 1.05rem; margin-bottom:0.5rem; box-shadow:0 6px 18px rgba(15,23,42,0.04);">
                    <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.02rem; color:#0F172A; margin-bottom:0.35rem;">
                        {sdata['name']}
                    </div>
                    <div style="margin-bottom:0.45rem;">
                        <span style="display:inline-block; font-size:0.72rem; font-weight:800; color:{t_fg}; background:{t_bg};
                                     border:1px solid {t_bd}; padding:0.16rem 0.62rem; border-radius:999px;">
                            {sdata['tag']}
                        </span>
                    </div>
                    <div style="font-size:0.84rem; color:#475569; line-height:1.5; min-height:2.6rem;">
                        {sdata['subtitle']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            btn_label = "✓ Skenario Aktif" if active else "Pakai Skenario"
            if st.button(
                btn_label,
                key=f"sc_btn_{skey}",
                use_container_width=True,
                type="primary" if active else "secondary",
            ):
                _apply_scenario(skey)
                queue_toast(f"✨ Skenario '{sdata['name']}' aktif!", icon="✨")
                st.rerun()

    if is_custom_mode:
        st.markdown(
            """
            <div style="background:#FEF9C3; border:1.5px solid #FACC15; border-radius:16px;
                        padding:0.8rem 1rem; margin-top:0.7rem; color:#713F12; font-size:0.88rem; line-height:1.55;">
                <strong style="color:#713F12;">✎ Mode Custom / Manual aktif!</strong>
                Perubahan barang atau konteks belanjamu otomatis menonaktifkan preset dan menghitung ulang rasio non-esensial,
                rasio promo, status wishlist, serta kecepatan add-to-cart secara dinamis.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div class='sc-divider'></div>", unsafe_allow_html=True)

    # 2. Custom Item Form + Category Filter Row (Full-Width Friendly)
    with st.expander("➕ Tambah Barang Custom (Uji Barang Incaran Sendiri)", expanded=False):
        st.markdown(
            """
            <div style="margin-bottom:0.65rem;">
                <div style="font-family:'Nunito',sans-serif; font-weight:900; font-size:1.05rem; color:#0F172A; margin-bottom:0.15rem;">
                    🎁 Punya Barang Incaran Sendiri? Coba Masukkan di Sini!
                </div>
                <div style="font-size:0.86rem; color:#475569; line-height:1.5;">
                    Barang akan langsung masuk keranjang, mengaktifkan mode Custom / Manual, dan atributnya
                    otomatis dihitung oleh model XGBoost & dijelaskan lewat TreeSHAP.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.form("custom_item_form", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns([1.4, 1.0, 1.3])
            with fc1:
                custom_name = st.text_input(
                    "Nama Barang",
                    placeholder="Contoh: Mechanical Keyboard RGB / Jaket Denim",
                )
            with fc2:
                custom_price = st.number_input(
                    "Harga (Rp)",
                    min_value=1000,
                    max_value=100000000,
                    value=450000,
                    step=10000,
                )
            with fc3:
                custom_cat = st.selectbox(
                    "Kategori",
                    list(CUSTOM_CATEGORY_OPTIONS.keys()),
                    index=2,  # Default: Non-Esensial / Elektronik
                )

            fr1, fr2 = st.columns(2)
            with fr1:
                custom_promo = st.radio(
                    "Sedang Promo / Flash Sale?",
                    ["Ya", "Tidak"],
                    index=0,
                    horizontal=True,
                )
            with fr2:
                custom_wishlist = st.radio(
                    "Sudah Ada di Wishlist Sebelumnya?",
                    ["Tidak", "Ya"],
                    index=0,
                    horizontal=True,
                )

            submitted = st.form_submit_button(
                "+ Tambah ke Keranjang",
                type="primary",
                use_container_width=True,
            )
            if submitted:
                if not custom_name.strip():
                    st.markdown(
                        '<div style="background:#FFF7ED; border:1px solid #FDBA74; border-radius:12px; '
                        'padding:0.6rem 0.85rem; color:#9A3412; font-size:0.86rem; font-weight:700; margin-top:0.5rem;">'
                        'Ups, isi Nama Barang-nya dulu ya!</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.session_state["custom_item_counter"] += 1
                    cid = f"custom_{st.session_state['custom_item_counter']}"
                    new_item = make_custom_cart_item(
                        item_id=cid,
                        name=custom_name,
                        price_idr=int(custom_price),
                        category_option=custom_cat,
                        is_promo=(custom_promo == "Ya"),
                        from_wishlist=(custom_wishlist == "Ya"),
                    )
                    st.session_state["sim_cart"].append(new_item)
                    _switch_to_custom_and_sync()
                    queue_toast(f"🛍️ {new_item['name']} masuk keranjang!", icon="🛒")
                    st.rerun()

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    # 3. Full-Width 3-Column E-Commerce Product Storefront
    cat_hdr_l, cat_hdr_r = st.columns([2.2, 1.1])
    with cat_hdr_l:
        st.markdown(
            '<div class="sc-section-label" style="padding-top:0.45rem;">🏪 KATALOG PRODUK PILIHAN</div>',
            unsafe_allow_html=True,
        )
    with cat_hdr_r:
        cats = ["Semua Kategori"] + sorted({p["category_label"] for p in PRODUCTS})
        selected_cat = st.selectbox("Filter Kategori Produk", cats, label_visibility="collapsed")

    filtered = (
        PRODUCTS
        if selected_cat == "Semua Kategori"
        else [p for p in PRODUCTS if p["category_label"] == selected_cat]
    )

    cart_ids_in_cart = {item["id"] for item in cart_items}

    # Show any custom items currently in cart as a neat horizontal banner above catalog
    custom_in_cart = [it for it in cart_items if it.get("is_custom")]
    if custom_in_cart:
        pills = "".join(
            f'<span style="background:#FFFFFF; border:1px solid #5EEAD4; color:#0F172A; '
            f'padding:0.25rem 0.75rem; border-radius:999px; font-size:0.8rem; font-weight:700;">'
            f'🎁 {it["name"]} ({format_idr(sale_price(it))})</span>'
            for it in custom_in_cart
        )
        st.markdown(
            f'<div style="background:#F0FDFA; border:1px solid #99F6E4; border-radius:16px; '
            f'padding:0.75rem 1rem; margin-bottom:0.9rem; display:flex; align-items:center; flex-wrap:wrap; gap:0.5rem;">'
            f'<span style="font-size:0.82rem; font-weight:800; color:#0F766E;">Barang Custom di Keranjangmu:</span>{pills}</div>',
            unsafe_allow_html=True,
        )

    for i in range(0, len(filtered), 3):
        row_cols = st.columns(3, gap="medium")
        for col, prod in zip(row_cols, filtered[i : i + 3]):
            img_path = product_image_path(root, prod["image_stem"])
            uri = img_to_data_uri(img_path)
            final_p = sale_price(prod)
            in_cart = prod["id"] in cart_ids_in_cart

            disc_html = (
                f"<div class='sc-discount-tag'>-{prod['discount_pct']}% · {prod['badge']}</div>"
                if prod["discount_pct"] > 0
                else f"<div class='sc-discount-tag' style='background:#0D9488;'>{prod['badge']}</div>"
            )
            old_price_html = (
                f"<span class='sc-price-old'>{format_idr(prod['price'])}</span>"
                if prod["discount_pct"] > 0
                else ""
            )
            incart_badge = "<div class='sc-incart-tag'>✓ Di Keranjang</div>" if in_cart else ""
            card_cls = "sc-product-card in-cart" if in_cart else "sc-product-card"

            with col:
                card_html = (
                    f'<div class="{card_cls}">'
                    '<div class="sc-product-img-wrap">'
                    f'<img src="{uri}" alt="{prod["name"]}" />'
                    f'{disc_html}'
                    f'<div class="sc-cat-tag">{prod["category_label"]}</div>'
                    f'{incart_badge}'
                    '</div>'
                    '<div class="sc-product-body">'
                    f'<div class="sc-product-name">{prod["name"]}</div>'
                    f'<div style="font-size:0.8rem; color:#475569; font-weight:600; margin-bottom:0.45rem;">★ {prod["rating"]} · {prod["sold"]}</div>'
                    f'<div><span class="sc-price-now">{format_idr(final_p)}</span>{old_price_html}</div>'
                    '</div></div>'
                )
                st.markdown(card_html, unsafe_allow_html=True)
                if in_cart:
                    if st.button(
                        "Hapus dari Keranjang",
                        key=f"rem_{prod['id']}",
                        use_container_width=True,
                        type="secondary",
                    ):
                        st.session_state["sim_cart"] = [
                            it for it in st.session_state["sim_cart"] if it["id"] != prod["id"]
                        ]
                        _switch_to_custom_and_sync()
                        queue_toast(f"🗑️ {prod['name']} dihapus dari keranjang.", icon="🗑️")
                        st.rerun()
                else:
                    if st.button(
                        "+ Tambah ke Keranjang",
                        key=f"add_{prod['id']}",
                        use_container_width=True,
                        type="primary",
                    ):
                        st.session_state["sim_cart"].append(
                            make_catalog_cart_item(prod["id"], from_wishlist=False)
                        )
                        _switch_to_custom_and_sync()
                        queue_toast(f"🛍️ {prod['name']} masuk keranjang!", icon="🛒")
                        st.rerun()

        st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
