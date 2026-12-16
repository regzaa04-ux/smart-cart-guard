"""
features.py - Satu sumber kebenaran (single source of truth) untuk definisi fitur.
Dipakai oleh generator data, pipeline training, dan aplikasi Streamlit
supaya nama & tipe fitur selalu konsisten.

Catatan Feature Selection (v2):
- Menghapus 5 fitur bising / berkontribusi sangat rendah pada permutation importance:
  `device`, `session_duration_min`, `is_weekend`, `purchase_freq_30d`, `low_stock_alert`.
- Menambahkan 2 fitur komposisi keranjang dinamis berdaya pisah tinggi:
  `non_essential_ratio` dan `promo_item_ratio`.
- Menambahkan kategori `food_snacks` agar barang custom kategori Makanan terpetakan akurat.
"""

TARGET = "is_impulse"

DROPPED_LOW_SIGNAL_FEATURES = [
    "device",
    "session_duration_min",
    "is_weekend",
    "purchase_freq_30d",
    "low_stock_alert",
]

# ---------------------------------------------------------------------------
# Fitur numerik (nilai kontinu / hitungan / rasio)
# ---------------------------------------------------------------------------
NUMERIC_FEATURES = [
    "hour_of_day",          # 0-23  -> jam akses (malam hari = self-control menurun)
    "days_since_payday",    # 0-30  -> efek gajian ("payday effect")
    "product_view_sec",     # lama melihat halaman produk (dwell time)
    "time_to_cart_sec",     # jeda dari pertama lihat produk -> add to cart
    "products_viewed",      # jumlah produk yang dilihat dalam sesi (eksplorasi/perbandingan)
    "discount_pct",         # 0-90  -> besar diskon maksimum di keranjang
    "cart_value_ratio",     # nilai keranjang / rata-rata nilai belanja historis
    "non_essential_ratio",  # 0-1   -> proporsi nilai barang non-esensial di keranjang
    "promo_item_ratio",     # 0-1   -> proporsi nilai barang promo/flash sale di keranjang
    "promo_purchase_ratio", # 0-1   -> proporsi pembelian lampau yang terjadi saat promo
    "return_rate",          # 0-1   -> proporsi barang dikembalikan/dibatalkan (proksi penyesalan)
]

# ---------------------------------------------------------------------------
# Fitur biner (0/1)
# ---------------------------------------------------------------------------
BINARY_FEATURES = [
    "countdown_timer",      # ada timer hitung mundur (urgency)
    "from_wishlist",        # barang sudah lama ada di wishlist (= terencana)
    "read_reviews",         # pengguna membuka ulasan (= deliberasi)
]

# ---------------------------------------------------------------------------
# Fitur kategorikal
# ---------------------------------------------------------------------------
CATEGORICAL_FEATURES = {
    "discount_type": ["none", "regular", "voucher", "cashback", "bundle", "flash_sale"],
    "category": [
        "fashion",
        "beauty",
        "gadget_accessories",
        "hobby_toys",
        "food_snacks",
        "home_living",
        "electronics",
        "groceries",
        "health",
    ],
    "payment_method": ["bank_transfer", "cod", "e_wallet", "credit_card", "paylater"],
    "traffic_source": ["search", "direct", "push_notification", "social_media", "live_shopping"],
}

ESSENTIAL_CATEGORIES = {"groceries", "health"}
HEDONIC_CATEGORIES = {"fashion", "beauty", "gadget_accessories", "hobby_toys", "food_snacks"}

ALL_FEATURES = NUMERIC_FEATURES + BINARY_FEATURES + list(CATEGORICAL_FEATURES)

# Label yang ramah dibaca (Bahasa Indonesia) untuk UI & laporan
FEATURE_LABELS = {
    "hour_of_day": "Jam akses",
    "days_since_payday": "Hari sejak gajian",
    "product_view_sec": "Lama melihat produk (detik)",
    "time_to_cart_sec": "Waktu hingga add-to-cart (detik)",
    "products_viewed": "Jumlah produk dilihat",
    "discount_pct": "Besar diskon (%)",
    "cart_value_ratio": "Rasio nilai keranjang vs rata-rata belanja",
    "non_essential_ratio": "Rasio barang non-esensial di keranjang",
    "promo_item_ratio": "Rasio barang promo/flash sale di keranjang",
    "promo_purchase_ratio": "Proporsi belanja historis saat promo",
    "return_rate": "Tingkat retur/pembatalan",
    "countdown_timer": "Ada countdown timer",
    "from_wishlist": "Barang dari wishlist",
    "read_reviews": "Membaca ulasan",
    "discount_type": "Jenis diskon",
    "category": "Kategori barang",
    "payment_method": "Metode pembayaran",
    "traffic_source": "Sumber kunjungan",
}

# Ambang batas kategori risiko (dapat dijustifikasi/di-tuning di laporan)
RISK_THRESHOLDS = {"low": 0.40, "high": 0.70}
