# Smart Cart Guard 🛒🛡️

MVP untuk memprediksi probabilitas *impulse buying* sebelum checkout, lalu memberi rekomendasi intervensi (mis. cooling-off period).
Proyek mata kuliah Artificial Intelligence (COMP6065001), topik Digital Psychology: Impulse Buying.

## Struktur
```
smart-cart-guard/
├── app.py                         # Antarmuka Streamlit
├── requirements.txt
├── data/                          # dataset (sintetis / nyata)
├── models/                        # model.joblib, metrics.json, feature_importance.csv
├── docs/DESIGN.md                 # Rancangan fitur, pipeline, dan analisis Ethical AI
└── src/
    ├── features.py                # definisi fitur & ambang risiko
    ├── generate_synthetic_data.py # generator data SIMULASI
    ├── train.py                   # preprocessing → split → tuning → evaluasi
    └── explain.py                 # penjelasan lokal (SHAP/occlusion) + intervensi
```

## Cara menjalankan (manual instruksi)
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

python src/generate_synthetic_data.py      # 1. buat data simulasi (lewati jika punya data nyata)
python src/train.py                        # 2. latih & evaluasi model
streamlit run app.py                       # 3. buka http://localhost:8501
```
Pakai data sendiri: siapkan CSV dengan kolom yang sama seperti `src/features.py` + kolom `is_impulse` (0/1), lalu
`python src/train.py --data data/nama_file.csv --n-iter 40`.

> ⚠️ **Catatan integritas akademik**: data bawaan adalah data **sintetis** yang dibangkitkan dari hipotesis literatur.
> Laporkan hal ini secara terbuka di laporan. Akurasi pada data sintetis tidak boleh diklaim sebagai akurasi terhadap perilaku manusia nyata.
