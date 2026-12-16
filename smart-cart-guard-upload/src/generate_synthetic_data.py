"""
generate_synthetic_data.py
==========================
Membuat dataset SIMULASI sesi checkout e-commerce untuk menguji pipeline.

!!! PENTING (integritas akademik) !!!
Data ini BUKAN data nyata. Aturan pembentuk label disusun dari hipotesis
literatur psikologi konsumen (lihat docs/DESIGN.md) dengan sinyal korelasi
antar pemicu perilaku dan noise terbatas agar pola realistis.
Akurasi model pada data ini hanya membuktikan bahwa PIPELINE berjalan benar
dan model mampu "menemukan kembali" pola yang kita tanam - BUKAN bukti bahwa
model akurat untuk perilaku manusia sebenarnya. Untuk klaim akurasi di laporan,
latih ulang dengan data nyata (kuesioner / log) menggunakan:
    python src/train.py --data data/data_nyata.csv
dan laporkan secara jujur bahwa data sintetis dipakai untuk prototipe.

Pemakaian:
    python src/generate_synthetic_data.py --n 8000 --noise 0.03 --seed 42
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from features import CATEGORICAL_FEATURES, ESSENTIAL_CATEGORIES, HEDONIC_CATEGORIES, TARGET


def generate(n: int = 8000, noise: float = 0.03, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    # ---------------- Konteks waktu ----------------
    # Jam akses: campuran pola siang, sore-malam, dan larut malam ("begadang")
    hour = np.concatenate([
        rng.normal(13, 3.0, n // 3),
        rng.normal(19.5, 2.0, n // 3),
        rng.normal(0.0, 1.8, n - 2 * (n // 3)),
    ])
    hour = np.mod(np.round(hour), 24).astype(int)
    rng.shuffle(hour)
    late_night = ((hour >= 22) | (hour <= 3)).astype(float)
    days_since_payday = rng.integers(0, 31, n)

    # ---------------- Produk & konteks ----------------
    category = rng.choice(
        CATEGORICAL_FEATURES["category"],
        n,
        p=[0.18, 0.13, 0.12, 0.10, 0.09, 0.10, 0.08, 0.12, 0.08],
    )
    is_hedonic = np.isin(category, list(HEDONIC_CATEGORIES)).astype(float)
    is_essential = np.isin(category, list(ESSENTIAL_CATEGORIES)).astype(float)

    # Proporsi barang non-esensial di keranjang (berkorelasi realistis dgn kategori dominan)
    non_essential_ratio = np.where(
        is_essential == 1,
        rng.beta(1.1, 6.0, n),
        np.where(
            is_hedonic == 1,
            rng.beta(5.5, 1.3, n),
            rng.beta(2.8, 2.2, n),
        ),
    )
    non_essential_ratio = np.round(np.clip(non_essential_ratio, 0.0, 1.0), 2)

    # ---------------- Stimulus pemasaran ----------------
    # Barang esensial lebih jarang kena flash sale agresif dibanding barang hedonis
    disc_choices = CATEGORICAL_FEATURES["discount_type"]
    discount_type = np.empty(n, dtype=object)
    for idx in range(n):
        if is_essential[idx] == 1:
            p_disc = [0.55, 0.25, 0.10, 0.05, 0.03, 0.02]
        elif is_hedonic[idx] == 1:
            p_disc = [0.15, 0.12, 0.18, 0.12, 0.13, 0.30]
        else:
            p_disc = [0.25, 0.20, 0.18, 0.15, 0.10, 0.12]
        discount_type[idx] = rng.choice(disc_choices, p=p_disc)

    discount_pct = np.where(
        discount_type == "none",
        0,
        np.where(
            discount_type == "flash_sale",
            rng.integers(35, 86, n),
            np.where(
                discount_type == "regular",
                rng.integers(5, 25, n),
                rng.integers(15, 55, n),
            ),
        ),
    )
    promo_item_ratio = np.where(
        discount_type == "none",
        0.0,
        np.where(
            discount_type == "flash_sale",
            rng.beta(6.0, 1.2, n),
            np.where(
                discount_type == "regular",
                rng.beta(2.0, 4.0, n),
                rng.beta(4.0, 2.0, n),
            ),
        ),
    )
    promo_item_ratio = np.round(np.clip(promo_item_ratio, 0.0, 1.0), 2)

    countdown_timer = np.where(
        discount_type == "flash_sale",
        rng.binomial(1, 0.88, n),
        rng.binomial(1, 0.10, n),
    )

    # ---------------- Pembayaran & sumber trafik ----------------
    traffic_source = rng.choice(
        CATEGORICAL_FEATURES["traffic_source"],
        n,
        p=[0.30, 0.15, 0.15, 0.22, 0.18],
    )
    payment_method = rng.choice(
        CATEGORICAL_FEATURES["payment_method"],
        n,
        p=[0.22, 0.10, 0.30, 0.12, 0.26],
    )

    # ---------------- Perilaku sesi ----------------
    products_viewed = rng.poisson(7, n) + 1
    product_view_sec = np.round(rng.gamma(1.8, 50.0, n) + 5, 0)
    # Waktu ke keranjang: campuran keputusan cepat (detik) & deliberatif (menit)
    fast_mask = rng.random(n) < 0.45
    time_to_cart_sec = np.where(
        fast_mask,
        np.round(rng.gamma(1.5, 25.0, n) + 5, 0),
        np.round(rng.gamma(2.2, 220.0, n) + 60, 0),
    )
    from_wishlist = rng.binomial(1, 0.28, n)
    read_reviews = rng.binomial(1, 0.52, n)

    # ---------------- Histori pengguna & nilai keranjang ----------------
    promo_purchase_ratio = np.round(rng.beta(2.0, 2.8, n), 2)
    return_rate = np.round(rng.beta(1.2, 8.5, n), 2)
    cart_value_ratio = np.round(np.clip(rng.lognormal(0.05, 0.58, n), 0.2, 8.0), 2)

    # ---------------- Skor laten (hipotesis literatur + interaksi psikologis) ----------------
    is_flash = (discount_type == "flash_sale").astype(float)
    is_mid_promo = np.isin(discount_type, ["voucher", "cashback", "bundle"]).astype(float)
    is_fast_add = (time_to_cart_sec <= 75).astype(float)
    is_frictionless_pay = np.isin(payment_method, ["paylater", "e_wallet"]).astype(float)
    is_high_cart = (cart_value_ratio >= 1.6).astype(float)

    z = (
        -2.6
        # 1. Konteks waktu & ego depletion
        + 1.55 * late_night
        + 0.55 * (days_since_payday <= 3)
        # 2. Stimulus promo & urgensi
        + 1.35 * is_flash
        + 0.45 * is_mid_promo
        + 1.20 * promo_item_ratio
        + 0.016 * discount_pct
        + 0.85 * countdown_timer
        # 3. Sifat barang (non-esensial vs esensial)
        + 1.50 * non_essential_ratio
        + 0.65 * is_hedonic
        - 0.90 * is_essential
        # 4. Sumber trafik
        + 0.80 * (traffic_source == "live_shopping")
        + 0.45 * (traffic_source == "social_media")
        + 0.35 * (traffic_source == "push_notification")
        - 0.45 * (traffic_source == "search")
        # 5. Pain of paying (metode pembayaran)
        + 1.45 * (payment_method == "paylater")
        + 0.65 * (payment_method == "e_wallet")
        + 0.35 * (payment_method == "credit_card")
        - 0.75 * (payment_method == "bank_transfer")
        - 0.30 * (payment_method == "cod")
        # 6. Kecepatan keputusan & deliberasi
        - 1.35 * np.log1p(time_to_cart_sec / 60.0)
        - 0.005 * np.minimum(product_view_sec, 400.0)
        - 0.055 * np.minimum(products_viewed, 25.0)
        - 1.60 * from_wishlist
        - 0.70 * read_reviews
        # 7. Nilai keranjang & histori
        + 0.90 * np.log(cart_value_ratio)
        + 0.95 * promo_purchase_ratio
        + 1.15 * return_rate
        # 8. Interaksi non-linear realistis antar pemicu utama
        + 0.85 * late_night * (payment_method == "paylater")
        + 0.80 * late_night * (non_essential_ratio >= 0.5) * (promo_item_ratio >= 0.4)
        + 0.90 * (non_essential_ratio >= 0.5) * (1.0 - from_wishlist) * is_fast_add
        + 0.70 * is_flash * countdown_timer
        + 0.70 * is_high_cart * is_frictionless_pay * (1.0 - from_wishlist)
    )

    # Normalisasi ke skala logit tajam yang tetap realistis (bukan deterministik 100%)
    z = (z - z.mean()) / z.std() * 4.2
    p = 1.0 / (1.0 + np.exp(-z))
    y = rng.binomial(1, p)

    # Label noise ringan untuk meniru ketidakpastian self-report
    flip = rng.random(n) < noise
    y = np.where(flip, 1 - y, y)

    df = pd.DataFrame({
        "hour_of_day": hour,
        "days_since_payday": days_since_payday,
        "product_view_sec": product_view_sec,
        "time_to_cart_sec": time_to_cart_sec,
        "products_viewed": products_viewed,
        "discount_pct": discount_pct,
        "cart_value_ratio": cart_value_ratio,
        "non_essential_ratio": non_essential_ratio,
        "promo_item_ratio": promo_item_ratio,
        "promo_purchase_ratio": promo_purchase_ratio,
        "return_rate": return_rate,
        "countdown_timer": countdown_timer,
        "from_wishlist": from_wishlist,
        "read_reviews": read_reviews,
        "discount_type": discount_type,
        "category": category,
        "payment_method": payment_method,
        "traffic_source": traffic_source,
        TARGET: y,
    })

    # Sisipkan sedikit missing value agar langkah imputasi di pipeline teruji
    for col in ["product_view_sec", "return_rate", "traffic_source"]:
        df.loc[rng.random(n) < 0.015, col] = np.nan
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=8000)
    ap.add_argument("--noise", type=float, default=0.03)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--out",
        default=str(Path(__file__).resolve().parents[1] / "data" / "synthetic_sessions.csv"),
    )
    a = ap.parse_args()

    df = generate(a.n, a.noise, a.seed)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.out, index=False)
    print(f"Saved {len(df)} rows -> {a.out}")
    print(f"Proporsi impulse buying: {df[TARGET].mean():.2%}")
