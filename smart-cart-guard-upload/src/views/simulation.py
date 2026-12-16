"""
views/simulation.py - Page 2: Shopping Simulation
Mock e-commerce storefront with product cards, custom item form, dynamic
preset-to-custom mode switching, shopping cart, and Analyze My Cart CTA.
Designed for high contrast and readability across both desktop and mobile.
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
from ui_theme import format_idr, img_to_data_uri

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
    "planned": ("#DEF7EC", "#03543F", "#84E1BC"),
    "weekend_browse": ("#FEF3C7", "#92400E", "#FCD34D"),
    "midnight_flash": ("#FFE4E6", "#9F1239", "#FDA4AF"),
}


def _sync_widgets_from_ctx():
    ctx = st.session_state["sim_ctx"]
    for field, wkey, cast in WIDGET_FIELD_MAP:
        val = ctx[field]
        st.session_state[wkey] = cast(val)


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


def render_simulation(root: Path, on_analyze):
    _init_sim_state()

    is_custom_mode = st.session_state["sim_scenario"] == "custom"

    # Header + High-Contrast Mode Badge
    if is_custom_mode:
        badge_html = '<span class="sc-pill-custom">✎ Mode Aktif: Custom / Manual</span>'
    else:
        sc_name = SCENARIOS[st.session_state["sim_scenario"]]["name"]
        badge_html = f'<span class="sc-pill-solid">✓ Preset Aktif: {sc_name}</span>'

    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.75rem; margin-bottom:0.85rem;">
            <div style="flex:1 1 320px;">
                <h2 class="sc-page-title">Shopping Simulation</h2>
                <p class="sc-page-desc">
                    Simulasikan pengalaman belanja e-commerce: pilih skenario preset, ubah keranjang secara manual,
                    atau tambahkan barang incaran custom Anda, lalu klik <strong>Analyze My Cart</strong>.
                </p>
            </div>
            <div style="padding-top:0.25rem;">{badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. Scenario Quick-Switch Strip
    st.markdown(
        '<div class="sc-section-label">SKENARIO BELANJA CEPAT (DEMO PRESET)</div>',
        unsafe_allow_html=True,
    )
    sc_cols = st.columns(3)
    for col, (skey, sdata) in zip(sc_cols, SCENARIOS.items()):
        active = st.session_state["sim_scenario"] == skey
        border = "#059669" if active else "#CBD5E1"
        border_w = "2px" if active else "1px"
        bg = "#F0FDF4" if active else "#FFFFFF"
        t_bg, t_fg, t_bd = SCENARIO_TAG_STYLES.get(skey, ("#DEF7EC", "#03543F", "#84E1BC"))

        with col:
            st.markdown(
                f"""
                <div style="background:{bg}; border:{border_w} solid {border}; border-radius:14px;
                            padding:0.95rem 1.05rem; margin-bottom:0.5rem; box-shadow:0 2px 6px rgba(15,23,42,0.03);">
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:0.4rem; flex-wrap:wrap; margin-bottom:0.35rem;">
                        <span style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:0.98rem; color:#0F172A;">
                            {sdata['name']}
                        </span>
                        <span style="font-size:0.72rem; font-weight:700; color:{t_fg}; background:{t_bg};
                                     border:1px solid {t_bd}; padding:0.16rem 0.55rem; border-radius:999px;">
                            {sdata['tag']}
                        </span>
                    </div>
                    <div style="font-size:0.84rem; color:#475569; line-height:1.5; min-height:2.4rem;">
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
                st.rerun()

    if is_custom_mode:
        st.markdown(
            """
            <div style="background:#FFFBEB; border:1.5px solid #FCD34D; border-radius:12px;
                        padding:0.8rem 1rem; margin-top:0.65rem; color:#78350F; font-size:0.88rem; line-height:1.55;">
                <strong style="color:#92400E;">Mode Custom / Manual aktif:</strong>
                Perubahan keranjang atau konteks belanja Anda secara otomatis menonaktifkan preset dan menghitung ulang
                fitur perilaku (rasio non-esensial, rasio promo, status wishlist, dan kecepatan add-to-cart) secara dinamis.
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div class='sc-divider'></div>", unsafe_allow_html=True)

    # 2. Main Storefront + Sticky-style Cart Column
    store_col, cart_col = st.columns([2.25, 1.2], gap="large")

    with store_col:
        # 2A. Form Tambah Barang Custom (High-Contrast Card & Inputs)
        with st.expander("➕ Tambah Barang Custom (Uji Barang Incaran Sendiri)", expanded=False):
            st.markdown(
                """
                <div style="margin-bottom:0.65rem;">
                    <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:1rem; color:#1E293B; margin-bottom:0.2rem;">
                        + Tambah Barang Custom (Uji Barang Incaran Sendiri)
                    </div>
                    <div style="font-size:0.86rem; color:#475569; line-height:1.5;">
                        Masukkan barang incaran di luar katalog bawaan. Barang akan langsung masuk keranjang,
                        mengaktifkan mode Custom / Manual, dan atributnya dihitung otomatis oleh XGBoost & TreeSHAP.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.form("custom_item_form", clear_on_submit=True):
                fc1, fc2 = st.columns([1.4, 1.0])
                with fc1:
                    custom_name = st.text_input(
                        "Nama Barang",
                        placeholder="Contoh: Mechanical Keyboard RGB / Kopi Kekinian",
                    )
                with fc2:
                    custom_price = st.number_input(
                        "Harga (Rp)",
                        min_value=1000,
                        max_value=100000000,
                        value=450000,
                        step=10000,
                    )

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
                            '<div style="background:#FFFBEB; border:1px solid #FCD34D; border-radius:10px; '
                            'padding:0.6rem 0.85rem; color:#92400E; font-size:0.86rem; font-weight:600; margin-top:0.5rem;">'
                            'Silakan isi Nama Barang terlebih dahulu.</div>',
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
                        st.session_state["sim_flash_msg"] = (
                            f"Barang custom <strong>{new_item['name']}</strong> ({format_idr(new_item['final_price'])}) "
                            "ditambahkan ke keranjang · Mode <strong>Custom / Manual</strong> aktif."
                        )
                        st.rerun()

        if st.session_state.get("sim_flash_msg"):
            msg = st.session_state.pop("sim_flash_msg")
            st.markdown(
                f"""
                <div style="background:#ECFDF5; border:1.5px solid #6EE7B7; border-radius:12px;
                            padding:0.75rem 1rem; margin:0.55rem 0 0.75rem 0; color:#065F46; font-size:0.88rem; line-height:1.5;">
                    ✓ {msg}
                </div>
                """,
                unsafe_allow_html=True,
            )

        # 2B. Category filter + Catalog Grid
        st.markdown(
            '<div class="sc-section-label" style="margin-top:0.65rem;">KATALOG PRODUK SIMULASI</div>',
            unsafe_allow_html=True,
        )
        cats = ["Semua Kategori"] + sorted({p["category_label"] for p in PRODUCTS})
        selected_cat = st.selectbox("Filter Kategori Produk", cats, label_visibility="collapsed")
        filtered = (
            PRODUCTS
            if selected_cat == "Semua Kategori"
            else [p for p in PRODUCTS if p["category_label"] == selected_cat]
        )

        cart_ids_in_cart = {item["id"] for item in st.session_state["sim_cart"]}

        for i in range(0, len(filtered), 2):
            row_cols = st.columns(2, gap="medium")
            for col, prod in zip(row_cols, filtered[i : i + 2]):
                img_path = product_image_path(root, prod["image_stem"])
                uri = img_to_data_uri(img_path)
                final_p = sale_price(prod)
                in_cart = prod["id"] in cart_ids_in_cart

                disc_html = (
                    f"<div class='sc-discount-tag'>-{prod['discount_pct']}% · {prod['badge']}</div>"
                    if prod["discount_pct"] > 0
                    else f"<div class='sc-discount-tag' style='background:#0F172A;'>{prod['badge']}</div>"
                )
                old_price_html = (
                    f"<span class='sc-price-old'>{format_idr(prod['price'])}</span>"
                    if prod["discount_pct"] > 0
                    else ""
                )

                with col:
                    card_html = (
                        '<div class="sc-product-card">'
                        '<div class="sc-product-img-wrap">'
                        f'<img src="{uri}" alt="{prod["name"]}" />'
                        f'{disc_html}'
                        f'<div class="sc-cat-tag">{prod["category_label"]}</div>'
                        '</div>'
                        '<div class="sc-product-body">'
                        f'<div class="sc-product-name">{prod["name"]}</div>'
                        f'<div style="font-size:0.8rem; color:#475569; font-weight:500; margin-bottom:0.5rem;">★ {prod["rating"]} · {prod["sold"]}</div>'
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
                            st.rerun()

    # Right column: Shopping Cart & Checkout Guard
    with cart_col:
        cart_items = st.session_state["sim_cart"]
        comp = compute_cart_composition(cart_items)
        subtotal_orig = comp["total_orig"]
        subtotal_now = comp["total_now"]
        total_saved = max(0, subtotal_orig - subtotal_now)

        with st.container(border=True):
            st.markdown(
                f'<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.65rem;">'
                f'<div style="font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.08rem; color:#0F172A;">Keranjang Belanja</div>'
                f'<span class="sc-pill-badge">{len(cart_items)} Item</span>'
                f'</div>',
                unsafe_allow_html=True,
            )

            if not cart_items:
                st.markdown(
                    '<div style="background:#F8FAFC; border:1px solid #CBD5E1; border-radius:10px; '
                    'padding:0.75rem; color:#334155; font-size:0.86rem;">'
                    'Keranjang masih kosong. Pilih produk di katalog atau tambahkan Barang Custom.</div>',
                    unsafe_allow_html=True,
                )
            else:
                for idx, item in enumerate(cart_items):
                    fp = sale_price(item)
                    tags = [item["category_label"]]
                    if item.get("is_custom"):
                        tags.append("Custom")
                    if item.get("is_promo"):
                        tags.append(
                            "Flash Sale" if item.get("discount_type") == "flash_sale" else f"Promo -{item['discount_pct']}%"
                        )
                    else:
                        tags.append("Non-Promo")
                    tags.append("Wishlist" if item.get("from_wishlist") else "Bukan Wishlist")
                    tag_line = " · ".join(tags)

                    ic1, ic2 = st.columns([4.2, 1.0])
                    with ic1:
                        st.markdown(
                            '<div style="padding:0.35rem 0; border-bottom:1px solid #E2E8F0;">'
                            f'<div style="font-weight:700; font-size:0.86rem; color:#0F172A; line-height:1.3;">{item["name"]}</div>'
                            f'<div style="font-size:0.74rem; color:#475569; margin-top:0.12rem;">{tag_line}</div>'
                            f'<div style="font-weight:800; font-size:0.86rem; color:#047857; margin-top:0.15rem;">{format_idr(fp)}</div>'
                            '</div>',
                            unsafe_allow_html=True,
                        )
                    with ic2:
                        if st.button("✕", key=f"cart_del_{item['id']}_{idx}", help="Hapus item ini"):
                            st.session_state["sim_cart"].pop(idx)
                            _switch_to_custom_and_sync()
                            st.rerun()

                ne_pct = int(round(comp["non_essential_ratio"] * 100))
                pr_pct = int(round(comp["promo_item_ratio"] * 100))
                summary_html = (
                    '<div style="display:flex; gap:0.4rem; flex-wrap:wrap; margin-top:0.65rem;">'
                    f'<span style="font-size:0.74rem; font-weight:700; background:#FFE4E6; color:#9F1239; '
                    f'border:1px solid #FDA4AF; padding:0.2rem 0.6rem; border-radius:999px;">Non-Esensial: {ne_pct}%</span>'
                    f'<span style="font-size:0.74rem; font-weight:700; background:#FEF3C7; color:#92400E; '
                    f'border:1px solid #FCD34D; padding:0.2rem 0.6rem; border-radius:999px;">Promo/Flash Sale: {pr_pct}%</span>'
                    '</div>'
                    '<div style="margin-top:0.75rem; padding-top:0.65rem; border-top:1.5px dashed #CBD5E1;">'
                    f'<div style="display:flex; justify-content:space-between; font-size:0.84rem; color:#475569;"><span>Harga normal</span><span>{format_idr(subtotal_orig)}</span></div>'
                    f'<div style="display:flex; justify-content:space-between; font-size:0.84rem; font-weight:600; color:#BE123C; margin-top:0.2rem;"><span>Potongan promo</span><span>- {format_idr(total_saved)}</span></div>'
                    '<div style="display:flex; justify-content:space-between; font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.1rem; color:#0F172A; margin-top:0.55rem;">'
                    f'<span>Total Checkout</span><span>{format_idr(subtotal_now)}</span></div>'
                    '</div>'
                )
                st.markdown(summary_html, unsafe_allow_html=True)

        # User-friendly Checkout Context Controls
        st.markdown(
            '<div class="sc-section-label" style="margin-top:0.85rem;">KONTEKS CHECKOUT</div>',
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
            help="Otomatis menyesuaikan saat Anda menambah barang secara manual; geser untuk mengatur kecepatan keputusan.",
            on_change=_on_ctx_widget_change,
            args=("time_to_cart_sec", "sim_w_time_to_cart_sec", True),
        )

        # Hidden Technical Parameters in Advanced Settings
        with st.expander("Advanced Settings (Parameter Perilaku & Histori)"):
            st.markdown(
                '<div style="font-size:0.84rem; color:#475569; margin-bottom:0.6rem; line-height:1.45;">'
                'Parameter otomatis menyesuaikan di mode Custom / Manual, dan dapat diubah manual untuk pengujian mendalam.</div>',
                unsafe_allow_html=True,
            )
            c1, c2 = st.columns(2)
            with c1:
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
            with c2:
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

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        # Primary CTA: Analyze My Cart
        analyze_disabled = len(cart_items) == 0
        if st.button(
            "Analyze My Cart →",
            type="primary",
            use_container_width=True,
            disabled=analyze_disabled,
            key="analyze_cart_cta",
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
            st.session_state["cooling_off_skipped"] = False
            on_analyze()
            st.rerun()
