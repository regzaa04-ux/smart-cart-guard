"""
explain.py - Prediksi, penjelasan lokal (alasan), dan rekomendasi intervensi.

Penjelasan lokal:
  * Jika model XGBoost -> TreeSHAP bawaan XGBoost (pred_contribs=True),
    kontribusi kolom one-hot dijumlahkan kembali ke fitur aslinya.
  * Model lain        -> occlusion: ganti satu fitur dengan nilai "tipikal"
    (median/modus data latih) dan ukur perubahan probabilitas.
"""
import numpy as np
import pandas as pd
import xgboost as xgb

from features import ALL_FEATURES, FEATURE_LABELS, RISK_THRESHOLDS


def risk_level(p: float) -> str:
    if p >= RISK_THRESHOLDS["high"]:
        return "Tinggi"
    if p >= RISK_THRESHOLDS["low"]:
        return "Sedang"
    return "Rendah"


def predict(bundle: dict, row: dict) -> float:
    X = pd.DataFrame([row])[ALL_FEATURES]
    return float(bundle["model"].predict_proba(X)[0, 1])


def _map_to_original(encoded_names):
    """'cat__category_fashion' -> 'category', 'num__hour_of_day' -> 'hour_of_day'"""
    ordered = sorted(ALL_FEATURES, key=len, reverse=True)
    mapping = []
    for name in encoded_names:
        rest = name.split("__", 1)[-1]
        mapping.append(next(f for f in ordered if rest == f or rest.startswith(f + "_")))
    return mapping


def explain(bundle: dict, row: dict) -> pd.DataFrame:
    """Kembalikan DataFrame kontribusi per fitur (positif = menaikkan risiko)."""
    model = bundle["model"]
    X = pd.DataFrame([row])[ALL_FEATURES]
    pre, clf = model.named_steps["pre"], model.named_steps["clf"]

    if bundle["model_name"] == "XGBoost":
        Xt = pre.transform(X)
        contribs = clf.get_booster().predict(xgb.DMatrix(Xt), pred_contribs=True)[0][:-1]
        s = pd.Series(contribs, index=_map_to_original(pre.get_feature_names_out()))
        contrib = s.groupby(level=0).sum()
        unit = "log-odds (SHAP)"
    else:
        base_p = model.predict_proba(X)[0, 1]
        contrib = {}
        for f in ALL_FEATURES:
            Xm = X.copy()
            Xm[f] = bundle["background"][f]
            contrib[f] = base_p - model.predict_proba(Xm)[0, 1]
        contrib = pd.Series(contrib)
        unit = "Δ probabilitas (occlusion)"

    out = pd.DataFrame({
        "feature": contrib.index,
        "label": [FEATURE_LABELS[f] for f in contrib.index],
        "value": [str(row[f]) for f in contrib.index],
        "contribution": contrib.values,
    })
    out["abs"] = out["contribution"].abs()
    out = out.sort_values("abs", ascending=False).drop(columns="abs").reset_index(drop=True)
    out.attrs["unit"] = unit
    return out


# ---------------------------------------------------------------------------
# Rekomendasi intervensi (rule-based, dipicu oleh level risiko + pemicu utama)
# ---------------------------------------------------------------------------
TRIGGER_TIPS = {
    "hour_of_day": "🌙 Sudah larut malam - kemampuan kontrol diri cenderung menurun. Simpan dulu, putuskan besok pagi.",
    "discount_type": "⚡ Flash sale/voucher menciptakan rasa urgensi. Promo serupa biasanya muncul lagi (mis. tanggal kembar).",
    "discount_pct": "🏷️ Fokus pada harga akhir, bukan persentase diskon. Apakah Anda akan membeli di harga normal?",
    "countdown_timer": "⏳ Timer hitung mundur sengaja dibuat untuk menekan waktu berpikir. Kami sembunyikan timer untuk Anda.",
    "low_stock_alert": "📦 Label 'stok menipis' memicu scarcity bias. Cek apakah ada penjual lain dengan barang serupa.",
    "time_to_cart_sec": "⏱️ Barang dimasukkan ke keranjang sangat cepat. Coba baca spesifikasi & ulasan dulu.",
    "product_view_sec": "👀 Waktu melihat produk singkat. Bandingkan minimal 2 produk alternatif.",
    "products_viewed": "🔍 Sedikit produk yang dibandingkan. Bandingkan alternatif sebelum checkout.",
    "read_reviews": "⭐ Anda belum membaca ulasan. Luangkan 1 menit untuk membaca ulasan bintang 1-3.",
    "from_wishlist": "📝 Barang ini tidak ada di wishlist/rencana Anda sebelumnya. Tambahkan ke wishlist dulu?",
    "payment_method": "💳 PayLater/e-wallet mengurangi 'rasa sakit membayar'. Lihat total cicilan + bunga sebelum lanjut.",
    "traffic_source": "📱 Anda datang dari live shopping/media sosial/notifikasi - konteks yang sering memicu pembelian spontan.",
    "category": "🛍️ Kategori ini bersifat hedonis (fashion/beauty/hobi/jajanan) dan rawan pembelian emosional.",
    "cart_value_ratio": "💰 Nilai keranjang jauh di atas kebiasaan belanja Anda. Cek kembali anggaran bulan ini.",
    "non_essential_ratio": "🎯 Sebagian besar isi keranjang adalah barang non-esensial. Pisahkan keinginan sesaat dari kebutuhan.",
    "promo_item_ratio": "🔥 Keranjang didominasi barang promo/flash sale. Pastikan Anda memang butuh barangnya, bukan sekadar diskonnya.",
    "promo_purchase_ratio": "🎯 Riwayat Anda menunjukkan sering belanja karena promo. Pastikan ini kebutuhan, bukan sekadar diskon.",
    "return_rate": "↩️ Tingkat retur/pembatalan Anda cukup tinggi - tanda pernah menyesal setelah membeli.",
    "days_since_payday": "💵 Baru gajian - periode ini rawan belanja berlebih. Sisihkan tabungan terlebih dahulu.",
    "is_weekend": "📅 Akhir pekan sering identik dengan belanja rekreasional.",
    "purchase_freq_30d": "🔁 Frekuensi belanja Anda bulan ini tinggi.",
    "session_duration_min": "🕒 Sesi belanja panjang dapat menyebabkan kelelahan keputusan (decision fatigue).",
    "device": "📱 Belanja via ponsel cenderung lebih spontan.",
}

LEVEL_ACTIONS = {
    "Rendah": [
        "✅ Tidak ada intervensi - checkout berjalan normal (tanpa friksi).",
    ],
    "Sedang": [
        "🤔 Tampilkan *reflection prompt*: \"Apakah barang ini sudah Anda rencanakan sebelumnya?\"",
        "📊 Tampilkan sisa anggaran belanja bulanan (jika pengguna mengatur budget).",
        "💡 Tawarkan opsi \"Simpan ke Wishlist & ingatkan saya 24 jam lagi\".",
    ],
    "Tinggi": [
        "🧊 **Cooling-off period**: tombol checkout dikunci 10-30 menit (atau tawarkan pengingat 24 jam).",
        "⏳ Sembunyikan countdown timer & label scarcity selama jeda.",
        "🧮 Tampilkan harga dalam satuan \"jam kerja\" (harga ÷ upah per jam pengguna).",
        "🔓 Pengguna **tetap bisa** melewati jeda (opt-out) - keputusan akhir milik pengguna.",
    ],
}


def interventions(level: str, expl: pd.DataFrame, top_k: int = 3):
    triggers = expl[expl["contribution"] > 0].head(top_k)["feature"].tolist()
    tips = [TRIGGER_TIPS[f] for f in triggers if f in TRIGGER_TIPS]
    return LEVEL_ACTIONS[level], (tips if level != "Rendah" else [])
