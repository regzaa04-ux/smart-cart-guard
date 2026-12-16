"""
catalog.py - Mock e-commerce product catalog, custom item helpers, shopping scenarios,
and dynamic cart-to-ML-feature bridge for Smart Cart Guard.
"""
from pathlib import Path

from features import ESSENTIAL_CATEGORIES

PRODUCTS = [
    {
        "id": "sneakers",
        "name": "AeroRun Emerald Knit Sneakers",
        "category": "fashion",
        "category_label": "Fashion",
        "price": 1299000,
        "discount_pct": 55,
        "discount_type": "flash_sale",
        "is_essential": False,
        "is_promo": True,
        "badge": "Flash Sale",
        "rating": 4.8,
        "sold": "1,4rb terjual",
        "desc": "Sepatu lari ringan edisi terbatas dengan midsole responsif.",
        "image_stem": "sneakers",
    },
    {
        "id": "serum",
        "name": "GlowLab Vitamin C 15% Brightening Serum",
        "category": "beauty",
        "category_label": "Beauty",
        "price": 320000,
        "discount_pct": 65,
        "discount_type": "flash_sale",
        "is_essential": False,
        "is_promo": True,
        "badge": "Live Promo",
        "rating": 4.9,
        "sold": "3,2rb terjual",
        "desc": "Serum pencerah wajah viral dengan formula antioksidan harian.",
        "image_stem": "serum",
    },
    {
        "id": "earbuds",
        "name": "SoundPulse ANC True Wireless Earbuds",
        "category": "gadget_accessories",
        "category_label": "Gadget Acc.",
        "price": 649000,
        "discount_pct": 40,
        "discount_type": "voucher",
        "is_essential": False,
        "is_promo": True,
        "badge": "Voucher 40%",
        "rating": 4.7,
        "sold": "920 terjual",
        "desc": "Active Noise Cancelling dengan baterai tahan hingga 32 jam.",
        "image_stem": "earbuds",
    },
    {
        "id": "figure",
        "name": "MechaBot Collector Vinyl Figure (Limited)",
        "category": "hobby_toys",
        "category_label": "Hobby & Toys",
        "price": 480000,
        "discount_pct": 25,
        "discount_type": "bundle",
        "is_essential": False,
        "is_promo": True,
        "badge": "Stok Tipis",
        "rating": 4.9,
        "sold": "210 terjual",
        "desc": "Figur koleksi desainer edisi terbatas untuk pajangan meja kerja.",
        "image_stem": "figure",
    },
    {
        "id": "lamp",
        "name": "NordicOak Minimalist Desk Lamp",
        "category": "home_living",
        "category_label": "Home & Living",
        "price": 389000,
        "discount_pct": 15,
        "discount_type": "regular",
        "is_essential": False,
        "is_promo": False,
        "badge": "Hemat 15%",
        "rating": 4.8,
        "sold": "640 terjual",
        "desc": "Lampu meja kayu oak dengan 3 mode suhu cahaya nyaman di mata.",
        "image_stem": "lamp",
    },
    {
        "id": "smartwatch",
        "name": "PulsePro AMOLED Fitness Smartwatch",
        "category": "electronics",
        "category_label": "Electronics",
        "price": 1850000,
        "discount_pct": 30,
        "discount_type": "cashback",
        "is_essential": False,
        "is_promo": True,
        "badge": "Cashback 30%",
        "rating": 4.8,
        "sold": "780 terjual",
        "desc": "Layar AMOLED 1.43 inci, GPS bawaan, dan pemantau detak jantung.",
        "image_stem": "smartwatch",
    },
    {
        "id": "groceries",
        "name": "Paket Sembako Harian (Beras 5kg + Minyak + Telur)",
        "category": "groceries",
        "category_label": "Groceries",
        "price": 175000,
        "discount_pct": 0,
        "discount_type": "none",
        "is_essential": True,
        "is_promo": False,
        "badge": "Kebutuhan Pokok",
        "rating": 4.9,
        "sold": "5,1rb terjual",
        "desc": "Kebutuhan dapur mingguan dengan harga stabil tanpa promo agresif.",
        "image_stem": "groceries",
    },
    {
        "id": "vitamins",
        "name": "DailyCore Multivitamin & Omega-3 (60 Kapsul)",
        "category": "health",
        "category_label": "Health",
        "price": 215000,
        "discount_pct": 10,
        "discount_type": "regular",
        "is_essential": True,
        "is_promo": False,
        "badge": "Rutin",
        "rating": 4.8,
        "sold": "1,9rb terjual",
        "desc": "Suplemen daya tahan tubuh harian untuk aktivitas padat.",
        "image_stem": "vitamins",
    },
]

PRODUCT_BY_ID = {p["id"]: p for p in PRODUCTS}

CUSTOM_CATEGORY_OPTIONS = {
    "Esensial / Kebutuhan Pokok": {
        "category": "groceries",
        "category_label": "Kebutuhan Pokok",
        "is_essential": True,
    },
    "Esensial / Kesehatan": {
        "category": "health",
        "category_label": "Kesehatan",
        "is_essential": True,
    },
    "Non-Esensial / Elektronik": {
        "category": "electronics",
        "category_label": "Elektronik",
        "is_essential": False,
    },
    "Non-Esensial / Fashion": {
        "category": "fashion",
        "category_label": "Fashion",
        "is_essential": False,
    },
    "Non-Esensial / Hobi & Koleksi": {
        "category": "hobby_toys",
        "category_label": "Hobi",
        "is_essential": False,
    },
    "Non-Esensial / Makanan & Jajanan": {
        "category": "food_snacks",
        "category_label": "Makanan",
        "is_essential": False,
    },
    "Non-Esensial / Beauty & Skincare": {
        "category": "beauty",
        "category_label": "Beauty",
        "is_essential": False,
    },
    "Non-Esensial / Gadget & Aksesoris": {
        "category": "gadget_accessories",
        "category_label": "Gadget Acc.",
        "is_essential": False,
    },
}

# Shopping scenarios (human-friendly presets for live demo)
SCENARIOS = {
    "planned": {
        "name": "Belanja Terencana",
        "subtitle": "Kebutuhan pokok dari wishlist, baca ulasan, bayar transfer bank.",
        "tag": "Low Risk Pattern",
        "default_cart": ["groceries", "vitamins"],
        "default_wishlist": True,
        "context": dict(
            hour_of_day=14,
            days_since_payday=15,
            product_view_sec=180,
            time_to_cart_sec=1400,
            products_viewed=14,
            countdown_timer=0,
            traffic_source="search",
            payment_method="bank_transfer",
            from_wishlist=1,
            read_reviews=1,
            promo_purchase_ratio=0.15,
            return_rate=0.02,
        ),
    },
    "weekend_browse": {
        "name": "Voucher Akhir Pekan",
        "subtitle": "Scrolling media sosial di akhir pekan, tergiur voucher diskon.",
        "tag": "Medium Risk Pattern",
        "default_cart": ["lamp", "earbuds"],
        "default_wishlist": False,
        "context": dict(
            hour_of_day=19,
            days_since_payday=12,
            product_view_sec=95,
            time_to_cart_sec=240,
            products_viewed=7,
            countdown_timer=0,
            traffic_source="social_media",
            payment_method="e_wallet",
            from_wishlist=0,
            read_reviews=1,
            promo_purchase_ratio=0.45,
            return_rate=0.08,
        ),
    },
    "midnight_flash": {
        "name": "Flash Sale Tengah Malam",
        "subtitle": "Baru gajian, nonton live shopping jam 23:00, timer aktif, bayar PayLater.",
        "tag": "High Risk Pattern",
        "default_cart": ["serum", "sneakers", "figure"],
        "default_wishlist": False,
        "context": dict(
            hour_of_day=23,
            days_since_payday=1,
            product_view_sec=20,
            time_to_cart_sec=22,
            products_viewed=2,
            countdown_timer=1,
            traffic_source="live_shopping",
            payment_method="paylater",
            from_wishlist=0,
            read_reviews=0,
            promo_purchase_ratio=0.82,
            return_rate=0.22,
        ),
    },
}


def sale_price(product: dict) -> int:
    if "final_price" in product:
        return int(product["final_price"])
    return int(round(product["price"] * (1 - product["discount_pct"] / 100.0)))


def make_catalog_cart_item(product_id: str, from_wishlist: bool = False) -> dict:
    """Bangun item keranjang dari katalog bawaan dengan metadata lengkap."""
    p = PRODUCT_BY_ID[product_id]
    fp = int(round(p["price"] * (1 - p["discount_pct"] / 100.0)))
    return {
        "id": p["id"],
        "name": p["name"],
        "category": p["category"],
        "category_label": p["category_label"],
        "price": int(p["price"]),
        "final_price": fp,
        "discount_pct": int(p["discount_pct"]),
        "discount_type": p["discount_type"],
        "is_essential": bool(p.get("is_essential", p["category"] in ESSENTIAL_CATEGORIES)),
        "is_promo": bool(p.get("is_promo", p["discount_pct"] >= 20)),
        "from_wishlist": bool(from_wishlist),
        "is_custom": False,
    }


def make_custom_cart_item(
    item_id: str,
    name: str,
    price_idr: int,
    category_option: str,
    is_promo: bool,
    from_wishlist: bool,
) -> dict:
    """Bangun item keranjang dari input Barang Custom oleh pengguna."""
    meta = CUSTOM_CATEGORY_OPTIONS[category_option]
    final_price = max(1000, int(price_idr))
    if is_promo:
        discount_pct = 45
        discount_type = "flash_sale"
        orig_price = int(round(final_price / (1 - discount_pct / 100.0)))
    else:
        discount_pct = 0
        discount_type = "none"
        orig_price = final_price

    return {
        "id": item_id,
        "name": name.strip(),
        "category": meta["category"],
        "category_label": meta["category_label"],
        "price": orig_price,
        "final_price": final_price,
        "discount_pct": discount_pct,
        "discount_type": discount_type,
        "is_essential": bool(meta["is_essential"]),
        "is_promo": bool(is_promo),
        "from_wishlist": bool(from_wishlist),
        "is_custom": True,
    }


def build_scenario_cart(scenario_key: str) -> list[dict]:
    sc = SCENARIOS[scenario_key]
    wl = bool(sc.get("default_wishlist", False))
    return [make_catalog_cart_item(pid, from_wishlist=wl) for pid in sc["default_cart"]]


def normalize_cart_items(cart_entries: list) -> list[dict]:
    """Pastikan daftar keranjang selalu berupa list[dict] (kompatibel dgn ID string lama)."""
    items = []
    for entry in cart_entries:
        if isinstance(entry, dict):
            items.append(entry)
        elif isinstance(entry, str) and entry in PRODUCT_BY_ID:
            items.append(make_catalog_cart_item(entry, from_wishlist=False))
    return items


def compute_cart_composition(cart_items: list[dict]) -> dict:
    """Hitung metrik komposisi keranjang secara dinamis (total, rasio non-esensial, rasio promo, dll.)."""
    items = normalize_cart_items(cart_items)
    if not items:
        return {
            "total_now": 0,
            "total_orig": 0,
            "non_essential_ratio": 0.0,
            "promo_item_ratio": 0.0,
            "wishlist_ratio": 0.0,
            "has_flash_sale": False,
            "all_from_wishlist": False,
            "any_not_from_wishlist": False,
            "dominant": None,
            "max_discount_pct": 0,
            "discount_type": "none",
        }

    total_now = sum(sale_price(x) for x in items)
    total_orig = sum(int(x["price"]) for x in items)
    denom = max(total_now, 1)

    non_ess_val = sum(sale_price(x) for x in items if not x.get("is_essential", False))
    promo_val = sum(sale_price(x) for x in items if x.get("is_promo", False))
    wl_val = sum(sale_price(x) for x in items if x.get("from_wishlist", False))

    # Item dominan memprioritaskan barang non-esensial / flash sale / diskon tertinggi / nilai terbesar
    dominant = max(
        items,
        key=lambda x: (
            not x.get("is_essential", False),
            x.get("discount_type") == "flash_sale",
            x.get("is_promo", False),
            int(x.get("discount_pct", 0)),
            sale_price(x),
        ),
    )

    return {
        "total_now": total_now,
        "total_orig": total_orig,
        "non_essential_ratio": round(min(1.0, max(0.0, non_ess_val / denom)), 2),
        "promo_item_ratio": round(min(1.0, max(0.0, promo_val / denom)), 2),
        "wishlist_ratio": round(min(1.0, max(0.0, wl_val / denom)), 2),
        "has_flash_sale": any(x.get("discount_type") == "flash_sale" for x in items),
        "all_from_wishlist": all(x.get("from_wishlist", False) for x in items),
        "any_not_from_wishlist": any(not x.get("from_wishlist", False) for x in items),
        "dominant": dominant,
        "max_discount_pct": max(int(x.get("discount_pct", 0)) for x in items),
        "discount_type": dominant.get("discount_type", "none"),
    }


def sync_custom_context(cart_items: list[dict], ctx: dict, overrides: set[str] | None = None) -> dict:
    """
    Saat user berada di mode Custom / Manual (mengubah item, jam, pembayaran, atau
    menambah barang custom), perbarui fitur perilaku turunan secara dinamis agar
    fitur tersembunyi dari preset sebelumnya tidak lagi mendominasi prediksi.
    Field yang ada di `overrides` (diubah manual oleh user) tidak ditimpa.
    """
    overrides = overrides or set()
    updated = dict(ctx)
    comp = compute_cart_composition(cart_items)

    ne_ratio = comp["non_essential_ratio"]
    pr_ratio = comp["promo_item_ratio"]
    has_flash = comp["has_flash_sale"]
    all_wl = comp["all_from_wishlist"]
    any_non_wl = comp["any_not_from_wishlist"]

    if "from_wishlist" not in overrides:
        updated["from_wishlist"] = 1 if all_wl else 0

    if "countdown_timer" not in overrides:
        updated["countdown_timer"] = 1 if has_flash else 0

    if "time_to_cart_sec" not in overrides:
        if has_flash or (pr_ratio >= 0.5 and any_non_wl):
            updated["time_to_cart_sec"] = 30
        elif ne_ratio >= 0.5 and any_non_wl:
            updated["time_to_cart_sec"] = 55
        elif pr_ratio > 0 or ne_ratio > 0:
            updated["time_to_cart_sec"] = 120
        else:
            updated["time_to_cart_sec"] = 480

    if "product_view_sec" not in overrides:
        if has_flash or (pr_ratio >= 0.5 and ne_ratio >= 0.5):
            updated["product_view_sec"] = 30
        elif ne_ratio >= 0.5:
            updated["product_view_sec"] = 60
        else:
            updated["product_view_sec"] = 150

    if "products_viewed" not in overrides:
        if has_flash or pr_ratio >= 0.5:
            updated["products_viewed"] = 3
        elif ne_ratio >= 0.5:
            updated["products_viewed"] = 5
        else:
            updated["products_viewed"] = 11

    if "read_reviews" not in overrides:
        updated["read_reviews"] = 0 if (has_flash or (pr_ratio >= 0.5 and any_non_wl)) else 1

    if "promo_purchase_ratio" not in overrides:
        updated["promo_purchase_ratio"] = round(0.20 + 0.55 * pr_ratio, 2)

    if "return_rate" not in overrides:
        updated["return_rate"] = 0.10

    if "days_since_payday" not in overrides:
        updated["days_since_payday"] = 10

    return updated


def product_image_path(root: Path, stem: str) -> Path:
    """Prefer real studio JPG/PNG if available; fall back to clean studio SVG."""
    base = root / "assets" / "products"
    for ext in (".jpg", ".jpeg", ".png", ".svg"):
        p = base / f"{stem}{ext}"
        if p.exists():
            return p
    return base / f"{stem}.svg"


def cart_to_feature_row(cart_entries: list, ctx: dict, avg_monthly_basket: int = 500000) -> dict:
    """
    Combine items currently in the shopping cart (catalog + custom) with behavioral
    session context into a single feature dict compatible with ALL_FEATURES in src/features.py.
    """
    items = normalize_cart_items(cart_entries)
    comp = compute_cart_composition(items)
    dominant = comp["dominant"]

    if dominant is None:
        dominant = make_catalog_cart_item(PRODUCTS[0]["id"], from_wishlist=False)
        total_now = dominant["final_price"]
        max_disc = dominant["discount_pct"]
        dtype = dominant["discount_type"]
        non_ess_ratio = 0.0 if dominant["is_essential"] else 1.0
        promo_ratio = 1.0 if dominant["is_promo"] else 0.0
    else:
        total_now = comp["total_now"]
        max_disc = comp["max_discount_pct"]
        dtype = comp["discount_type"]
        non_ess_ratio = comp["non_essential_ratio"]
        promo_ratio = comp["promo_item_ratio"]

    computed_ratio = round(max(0.2, min(8.0, total_now / max(avg_monthly_basket, 1))), 2)
    ratio = ctx.get("cart_value_ratio_override") or computed_ratio

    return dict(
        hour_of_day=int(ctx["hour_of_day"]),
        days_since_payday=int(ctx["days_since_payday"]),
        product_view_sec=int(ctx["product_view_sec"]),
        time_to_cart_sec=int(ctx["time_to_cart_sec"]),
        products_viewed=int(ctx["products_viewed"]),
        discount_pct=int(max_disc),
        cart_value_ratio=float(ratio),
        non_essential_ratio=float(non_ess_ratio),
        promo_item_ratio=float(promo_ratio),
        promo_purchase_ratio=float(ctx["promo_purchase_ratio"]),
        return_rate=float(ctx["return_rate"]),
        countdown_timer=int(ctx["countdown_timer"]),
        from_wishlist=int(ctx["from_wishlist"]),
        read_reviews=int(ctx["read_reviews"]),
        discount_type=dtype,
        category=dominant["category"],
        payment_method=ctx["payment_method"],
        traffic_source=ctx["traffic_source"],
    )
