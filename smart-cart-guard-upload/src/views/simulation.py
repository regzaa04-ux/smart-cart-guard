"""
views/simulation.py - Page 2: Shopping Simulation
Mock e-commerce storefront with product cards, custom item form, dynamic
preset-to-custom mode switching, shopping cart, and Analyze My Cart CTA.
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
        # Pastikan key baru lengkap jika session lama masih aktif
        base = SCENARIOS["midnight_flash"]["context"]
        for k, v in base.items():
            st.session_state["sim_ctx"].setdefault(k, v)
    if "sim_overrides" not in st.session_state:
        st.session_state["sim_overrides"] = set()
    if "custom_item_counter" not in st.session_state:
        st.session_state["custom_item_counter"] = 0

    # Sinkronisasi awal widget jika belum ada di session_state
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

    # Header + Mode Indicator Badge
    h_left, h_right = st.columns([2.6, 1.4])
    with h_left:
        st.markdown("## Shopping Simulation")
        st.caption(
            "Simulasikan pengalaman belanja e-commerce: pilih skenario preset, ubah keranjang secara manual, "
            "atau tambahkan barang incaran custom Anda, lalu klik **Analyze My Cart**."
        )
    with h_right:
        if is_custom_mode:
            mode_badge = (
                '<div style="display:flex; justify-content:flex-end; align-items:center; height:100%; padding-top:0.6rem;">'
                '<span style="display:inline-flex; align-items:center; gap:0.45rem; background:#FFFBEB; '
                'color:#B45309; border:1px solid #FDE68A; padding:0.4rem 0.9rem; border-radius:999px; '
                'font-size:0.8rem; font-weight:700;">✎ Mode Aktif: Custom / Manual</span></div>'
            )
        else:
            sc_name = SCENARIOS[st.session_state["sim_scenario"]]["name"]
            mode_badge = (
                '<div style="display:flex; justify-content:flex-end; align-items:center; height:100%; padding-top:0.6rem;">'
                f'<span class="sc-pill-badge">✓ Preset Aktif: {sc_name}</span></div>'
            )
        st.markdown(mode_badge, unsafe_allow_html=True)

    # 1. Scenario Quick-Switch Strip
    st.markdown(
        "<div style='font-size:0.8rem; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; "
        "color:#64748B; margin-bottom:0.5rem;'>Skenario Belanja Cepat (Demo Preset)</div>",
        unsafe_allow_html=True,
    )
    sc_cols = st.columns(3)
    for col, (skey, sdata) in zip(sc_cols, SCENARIOS.items()):
        active = st.session_state["sim_scenario"] == skey
        border = "#059669" if active else "#E2E8F0"
        bg = "#F0FDF4" if active else "#FFFFFF"
        with col:
            st.markdown(
                f"""
                <div style="background:{bg}; border:1.5px solid {border}; border-radius:14px;
                            padding:0.9rem 1rem; margin-bottom:0.45rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                        <span style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:0.95rem; color:#0F172A;">
                            {sdata['name']}
                        </span>
                        <span style="font-size:0.7rem; font-weight:600; color:#047857; background:#DCFCE7;
                                     padding:0.15rem 0.5rem; border-radius:999px;">
                            {sdata['tag']}
                        </span>
                    </div>
                    <div style="font-size:0.8rem; color:#475569; line-height:1.45; min-height:2.3rem;">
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
        st.info(
            "**Mode Custom / Manual aktif:** Perubahan keranjang atau konteks belanja Anda secara otomatis "
            "menonaktifkan preset dan menghitung ulang fitur perilaku (rasio non-esensial, rasio promo, status wishlist, "
            "dan kecepatan add-to-cart) secara dinamis."
        )

    st.markdown("<div class='sc-divider'></div>", unsafe_allow_html=True)

    # 2. Main Storefront + Sticky-style Cart Column
    store_col, cart_col = st.columns([2.25, 1.2], gap="large")

    with store_col:
        # 2A. Form Tambah Barang Custom
        with st.expander("➕ Tambah Barang Custom (Uji Barang Incaran Sendiri)", expanded=False):
            st.caption(
                "Masukkan barang incaran di luar katalog bawaan. Barang akan langsung masuk keranjang, "
                "mengaktifkan mode Custom / Manual, dan atributnya dihitung langsung oleh model XGBoost & TreeSHAP."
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
                        st.warning("Silakan isi Nama Barang terlebih dahulu.")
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
                            f"Barang custom **{new_item['name']}** ({format_idr(new_item['final_price'])}) "
                            "ditambahkan ke keranjang · Mode **Custom / Manual** aktif."
                        )
                        st.rerun()

        if st.session_state.get("sim_flash_msg"):
            st.success(st.session_state.pop("sim_flash_msg"))

        # 2B. Category filter + Catalog Grid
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
                        f'<div style="font-size:0.78rem; color:#64748B; margin-bottom:0.5rem;">★ {prod["rating"]} · {prod["sold"]}</div>'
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
                            # Barang yang ditambahkan manual dari katalog promo tidak dianggap from_wishlist=True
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
                st.info("Keranjang masih kosong. Pilih produk di katalog atau tambahkan Barang Custom.")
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
                            '<div style="padding:0.35rem 0; border-bottom:1px solid #F1F5F9;">'
                            f'<div style="font-weight:600; font-size:0.84rem; color:#0F172A; line-height:1.3;">{item["name"]}</div>'
                            f'<div style="font-size:0.71rem; color:#64748B; margin-top:0.1rem;">{tag_line}</div>'
                            f'<div style="font-weight:700; font-size:0.84rem; color:#059669; margin-top:0.15rem;">{format_idr(fp)}</div>'
                            '</div>',
                            unsafe_allow_html=True,
                        )
                    with ic2:
                        if st.button("✕", key=f"cart_del_{item['id']}_{idx}", help="Hapus item ini"):
                            st.session_state["sim_cart"].pop(idx)
                            _switch_to_custom_and_sync()
                            st.rerun()

                # Live Cart Signal Pills
                ne_pct = int(round(comp["non_essential_ratio"] * 100))
                pr_pct = int(round(comp["promo_item_ratio"] * 100))
                summary_html = (
                    '<div style="display:flex; gap:0.4rem; flex-wrap:wrap; margin-top:0.65rem;">'
                    f'<span style="font-size:0.71rem; font-weight:600; background:#FFF1F2; color:#BE123C; '
                    f'padding:0.2rem 0.55rem; border-radius:999px;">Non-Esensial: {ne_pct}%</span>'
                    f'<span style="font-size:0.71rem; font-weight:600; background:#FFFBEB; color:#B45309; '
                    f'padding:0.2rem 0.55rem; border-radius:999px;">Promo/Flash Sale: {pr_pct}%</span>'
                    '</div>'
                    '<div style="margin-top:0.75rem; padding-top:0.65rem; border-top:1.5px dashed #E2E8F0;">'
                    f'<div style="display:flex; justify-content:space-between; font-size:0.82rem; color:#64748B;"><span>Harga normal</span><span>{format_idr(subtotal_orig)}</span></div>'
                    f'<div style="display:flex; justify-content:space-between; font-size:0.82rem; color:#E11D48; margin-top:0.2rem;"><span>Potongan promo</span><span>- {format_idr(total_saved)}</span></div>'
                    '<div style="display:flex; justify-content:space-between; font-family:\'Plus Jakarta Sans\',sans-serif; font-weight:800; font-size:1.08rem; color:#0F172A; margin-top:0.55rem;">'
                    f'<span>Total Checkout</span><span>{format_idr(subtotal_now)}</span></div>'
                    '</div>'
                )
                st.markdown(summary_html, unsafe_allow_html=True)

        # User-friendly Checkout Context Controls (reactive with on_change)
        st.markdown(
            "<div style='font-size:0.8rem; font-weight:700; text-transform:uppercase; letter-spacing:0.05em; "
            "color:#64748B; margin:0.45rem 0 0.35rem 0;'>Konteks Checkout</div>",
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
            st.caption(
                "Parameter otomatis menyesuaikan di mode Custom / Manual, dan dapat diubah manual untuk pengujian mendalam."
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
