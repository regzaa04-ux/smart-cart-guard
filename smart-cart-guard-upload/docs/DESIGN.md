# Smart Cart Guard: Rancangan Sistem

> Dokumen ini adalah **kerangka awal** untuk didiskusikan kelompok. Sesuai kebijakan GenAI di form AoL, kelompok tetap wajib
> meninjau, memodifikasi, dan memutuskan sendiri desain akhirnya. Semua referensi di bawah juga harus dicek ulang ke sumber aslinya.

---

## 1. Fitur (input variables) & dasar psikologi digital

Definisi kerja: *impulse buying* adalah pembelian yang **tidak direncanakan, terjadi cepat, dipicu stimulus, dan disertai dorongan emosional** (Rook, 1987; Beatty & Ferrell, 1998).
Semua fitur dikelompokkan berdasarkan mekanisme psikologisnya:

| Kelompok | Fitur (`features.py`) | Mekanisme psikologis | Arah hipotesis |
|---|---|---|---|
| **A. Konteks waktu** | `hour_of_day` | *Ego depletion*: kontrol diri melemah saat lelah/larut malam (Baumeister, 2002; Vohs & Faber, 2007) | 22.00–03.00 ↑ |
| | `is_weekend` | Belanja sebagai rekreasi | ↑ |
| | `days_since_payday` | *Payday effect* / mental accounting: uang terasa "melimpah" | 0–3 hari ↑ |
| **B. Stimulus pemasaran** | `discount_type`, `discount_pct` | *Urgency* & persepsi "untung" (flash sale, voucher) | flash sale ↑↑ |
| | `countdown_timer` | Tekanan waktu → pemrosesan heuristik (dark pattern "countdown", Mathur dkk., 2019) | ↑ |
| | `low_stock_alert` | *Scarcity principle* (Cialdini) | ↑ |
| | `traffic_source` | Live shopping/media sosial: *social proof* + parasocial; push notification = pemicu eksternal | live/sosmed ↑, search ↓ |
| **C. Produk** | `category` | Barang **hedonis** (fashion, beauty, hobi) lebih rawan impulsif dibanding utilitarian (Hirschman & Holbrook, 1982) | hedonis ↑ |
| **D. Perilaku sesi** *(sinyal terkuat)* | `time_to_cart_sec` | Keputusan cepat = sedikit deliberasi ("feeling, no thinking", Verplanken & Herabadi, 2001) | singkat ↑ |
| | `product_view_sec`, `products_viewed` | Waktu lihat & jumlah perbandingan = proksi deliberasi | sedikit ↑ |
| | `read_reviews` | Pencarian informasi = perilaku terencana | membaca ↓ |
| | `from_wishlist` | Barang sudah direncanakan → **bukan** impulsif | ↓↓ |
| | `session_duration_min`, `device` | *Decision fatigue*; belanja mobile lebih spontan | ↑ |
| **E. Pembayaran** | `payment_method` | *Pain of paying*: PayLater/e-wallet menurunkan rasa sakit membayar (Prelec & Loewenstein, 1998) | paylater ↑ |
| **F. Histori** | `cart_value_ratio` | Nilai keranjang jauh di atas kebiasaan | ↑ |
| | `promo_purchase_ratio`, `purchase_freq_30d` | Kebiasaan "berburu promo" / *impulse buying tendency* sebagai trait | ↑ |
| | `return_rate` | Proksi penyesalan pasca-beli (*post-purchase regret*) | ↑ |

**Fitur yang sengaja TIDAK dipakai**: nama, usia, gender, lokasi, penghasilan, agama. Alasannya ada di poin Ethical AI (minimisasi data & fairness).

### ⚠️ Strategi data dan label (bagian paling kritis untuk sesi tanya jawab)
Belum ada dataset publik yang berisi label "impulse buying" per transaksi. Ada 3 opsi, dan ketiganya bisa dikombinasikan:

1. **Data sintetis (sudah tersedia di repo)**: dibangkitkan dari hipotesis tabel di atas, plus noise. Cocok untuk membangun dan menguji pipeline, tapi **akurasinya tidak membuktikan apa pun tentang manusia nyata**. Wajib disebut terbuka di laporan.
2. **Kuesioner (direkomendasikan)**: responden mengingat 3–5 pembelian online terakhir, lalu mengisi konteks (jam, promo, kategori, metode bayar, sumber kunjungan, apakah sempat membandingkan/baca ulasan). Label `is_impulse = 1` jika pembelian *tidak direncanakan* **dan** diputuskan < ±10 menit, atau gunakan skala *Impulse Buying Tendency* (Verplanken & Herabadi, 2001). Target ≥300 baris.
3. **Dataset publik proksi**: UCI *Online Shoppers Purchasing Intention* (Sakar dkk., 2019) berisi data sesi nyata, tapi labelnya "membeli/tidak", **bukan** impulsif. Hanya cocok sebagai studi pembanding.

> Jika memakai log, **hindari label leakage**: jangan mendefinisikan label dari fitur yang juga menjadi input model (mis. label = "time_to_cart < 60 detik" sementara `time_to_cart_sec` dipakai sebagai input). Hasilnya akurasi tinggi yang semu.

---

## 2. Pipeline ML (`src/train.py`)

```mermaid
flowchart LR
    A["CSV sesi checkout"] --> B["Validasi kolom, drop duplikat"]
    B --> C["Stratified split 80:20"]
    C --> D["ColumnTransformer: median+scaler | mode | mode+one-hot"]
    D --> E["RandomizedSearchCV 5-fold, scoring F1"]
    E --> F1["Logistic Regression (baseline)"]
    E --> F2["Random Forest"]
    E --> F3["XGBoost"]
    F1 & F2 & F3 --> G["Pilih model dengan CV-F1 terbaik"]
    G --> H["Evaluasi test set: Acc, Prec, Rec, F1, AUC, CM"]
    H --> I["Permutation importance + simpan model.joblib"]
```

Keputusan desain yang perlu bisa dijelaskan ke penguji:
- **Preprocessing ada di dalam `Pipeline`**, jadi imputasi dan scaling hanya di-*fit* pada data train di setiap fold CV. Ini mencegah data leakage.
- **Stratified split/CV**: proporsi kelas impulsif tetap sama di train dan test.
- **Model dipilih berdasarkan CV-F1, bukan skor test.** Test set hanya dipakai sekali untuk laporan akhir.
- **Kenapa F1 dan bukan accuracy saja?** Jika kelas tidak seimbang, accuracy bisa menyesatkan. Recall penting supaya pengguna berisiko tidak lolos, sedangkan precision penting supaya pengguna tidak terganggu oleh intervensi yang tidak perlu.
- **Baseline Logistic Regression** dipakai untuk menunjukkan nilai tambah model non-linear seperti XGBoost.

### Hasil uji pipeline (data sintetis, 6.000 baris, seed 42, test set 1.200 baris)
| Model | CV-F1 | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|---|
| Logistic Regression | 0.740 | 0.743 | 0.734 | 0.754 | 0.744 | 0.814 |
| Random Forest | 0.718 | 0.722 | 0.722 | 0.710 | 0.716 | 0.797 |
| **XGBoost (terpilih)** | **0.746** | **0.762** | 0.750 | 0.776 | **0.763** | 0.830 |

Akurasi 76% **belum mencapai 85%**, dan itu memang wajar. Label sintetis diambil secara acak dari probabilitas (`binomial(p)`) ditambah 8% label noise, sehingga sebagian ketidakpastiannya memang tidak bisa diprediksi oleh model mana pun (*Bayes error*). Kami **sengaja tidak** mengecilkan noise demi mengejar angka 85%. Cara itu sama saja dengan merekayasa hasil, dan bertentangan dengan larangan "fabricate results" di form AoL.

Cara yang sah untuk menaikkan performa pada **data nyata**:
1. Definisi label yang tegas dan konsisten (label noise kecil). Ini faktor paling berpengaruh.
2. Feature engineering, misalnya `is_late_night`, `is_hedonic`, dan interaksi `flash_sale × paylater`.
3. Menambah `--n-iter` tuning, atau mencoba LightGBM/CatBoost dan stacking.
4. Menyesuaikan ambang keputusan berdasarkan kurva precision-recall (ditentukan di data validasi, bukan di test set).
5. Melaporkan F1 dan ROC-AUC di samping accuracy, supaya penilaian tidak bergantung pada satu angka saja.

---

## 3. Antarmuka Streamlit (`app.py`)
- **Sidebar**: input simulasi keranjang yang dikelompokkan per kategori fitur, plus 3 **skenario preset** (Rendah/Sedang/Tinggi) untuk demo cepat.
- **Tab Prediksi**: probabilitas, level risiko (Rendah < 40% ≤ Sedang < 70% ≤ Tinggi), grafik alasan, dan rekomendasi intervensi.
  - Alasan lokal dihitung dengan TreeSHAP bawaan XGBoost (`pred_contribs=True`, Lundberg & Lee, 2017). Kontribusi kolom one-hot dijumlahkan kembali ke fitur asalnya. Untuk model non-XGBoost, dipakai metode *occlusion*.
  - Intervensi berjenjang: Rendah = tanpa friksi; Sedang = *reflection prompt* + tawaran simpan ke wishlist; Tinggi = **cooling-off period** yang tetap bisa dilewati, timer disembunyikan, harga ditampilkan dalam satuan jam kerja. Selain itu ada pesan personal berdasarkan 3 pemicu teratas.
- **Tab Performa Model**: metrik, tabel perbandingan model, confusion matrix, dan global permutation importance.
- **Tab Transparansi & Etika**: ringkasan prinsip etika.

Ambang 0.40/0.70 masih asumsi awal. Idealnya ambang dijustifikasi dari kurva precision-recall pada data nyata.

---

## 4. Analisis Ethical AI

| Isu | Risiko pada Smart Cart Guard | Mitigasi di desain |
|---|---|---|
| **Privasi data transaksi** | Histori belanja bisa mengungkap kesehatan, kondisi finansial, dan kebiasaan pribadi | Minimisasi data (hanya agregat perilaku, tanpa identitas); pseudonimisasi; retensi terbatas; idealnya inferensi *on-device*; dasar hukum UU PDP No. 27/2022 |
| **Persetujuan & kontrol** | Pengguna dipantau tanpa sadar | Fitur **opt-in**, bisa dimatikan kapan saja, ada hak akses dan hapus data |
| **Transparansi / explainability** | Pengguna bingung kenapa checkout "dihambat" | Alasan per prediksi (SHAP), metrik dipublikasikan, bahasa yang mudah dipahami |
| **Otonomi vs paternalisme** | AI "mengatur" keputusan belanja orang dewasa | Intervensi berupa *nudge* yang **selalu bisa dilewati**; sistem tidak pernah memblokir permanen (Thaler & Sunstein, 2008) |
| **Dual-use / manipulasi terbalik** | Model yang sama bisa dipakai platform untuk **menargetkan** pengguna paling impulsif dengan flash sale (dark pattern) | Batasan tujuan (*purpose limitation*) secara tertulis, skor risiko tidak dibagikan ke modul marketing, audit penggunaan. EU AI Act Pasal 5 melarang AI yang mengeksploitasi kerentanan |
| **Fairness & bias** | Fitur seperti PayLater dan hari gajian bisa menjadi proksi status sosial-ekonomi, sehingga kelompok tertentu lebih sering kena friksi | Atribut sensitif tidak dipakai; audit performa per segmen (mis. FPR per metode bayar); dokumentasi keterbatasan |
| **Akurasi & biaya kesalahan** | FP membuat pengguna kesal (friksi tak perlu); FN membuat pengguna rentan tidak terlindungi | Laporkan precision dan recall, bukan hanya accuracy; pilih ambang sesuai biaya kesalahan |
| **Validitas data & kejujuran ilmiah** | Akurasi ≥85% dari data sintetis bisa memberi kesan palsu | Labeli data sintetis dengan jelas; validasi dengan data nyata; jangan memalsukan hasil (sesuai larangan di form AoL) |
| **Label & stigma psikologis** | Pengguna merasa dicap "boros/impulsif" | Bahasa netral dan suportif, bukan diagnosis; fokus pada konteks ("sudah larut malam"), bukan pada karakter orang |
| **Akuntabilitas & keamanan** | Siapa yang bertanggung jawab jika model salah? Data bisa bocor | Model card, log versi model, enkripsi data, review manusia saat model diperbarui |

Kerangka acuan: Surat Edaran Menkominfo No. 9/2023 tentang Etika Kecerdasan Artifisial, UNESCO *Recommendation on the Ethics of AI* (2021), dan UU PDP No. 27/2022.

---

## Referensi awal (cek ulang ke sumber asli sebelum dikutip)
1. Rook, D. W. (1987). The buying impulse. *Journal of Consumer Research, 14*(2), 189–199.
2. Beatty, S. E., & Ferrell, M. E. (1998). Impulse buying: Modeling its precursors. *Journal of Retailing, 74*(2), 169–191.
3. Verplanken, B., & Herabadi, A. (2001). Individual differences in impulse buying tendency: Feeling and no thinking. *European Journal of Personality, 15*(S1), S71–S83.
4. Baumeister, R. F. (2002). Yielding to temptation: Self-control failure, impulsive purchasing, and consumer behavior. *Journal of Consumer Research, 28*(4), 670–676.
5. Vohs, K. D., & Faber, R. J. (2007). Spent resources: Self-regulatory resource availability affects impulse buying. *Journal of Consumer Research, 33*(4), 537–547.
6. Hirschman, E. C., & Holbrook, M. B. (1982). Hedonic consumption: Emerging concepts, methods and propositions. *Journal of Marketing, 46*(3), 92–101.
7. Prelec, D., & Loewenstein, G. (1998). The red and the black: Mental accounting of savings and debt. *Marketing Science, 17*(1), 4–28.
8. Mathur, A., dkk. (2019). Dark patterns at scale: Findings from a crawl of 11K shopping websites. *Proc. ACM Hum.-Comput. Interact., 3*(CSCW).
9. Chan, T. K. H., Cheung, C. M. K., & Lee, Z. W. Y. (2017). The state of online impulse-buying research: A literature analysis. *Information & Management, 54*(2), 204–217.
10. Sakar, C. O., dkk. (2019). Real-time prediction of online shoppers' purchasing intention using MLP and LSTM recurrent neural networks. *Neural Computing and Applications, 31*, 6893–6908.
11. Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proc. KDD*.
12. Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.
13. Thaler, R. H., & Sunstein, C. R. (2008). *Nudge*. Yale University Press.
