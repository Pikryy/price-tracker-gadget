# 📱 Asisten Rekomendasi Gadget

Aplikasi web berbasis **Streamlit** untuk membantu memilih HP dari ribuan model: cari dan filter, bandingkan, lihat dashboard, dapatkan rekomendasi berdasarkan kebutuhan, dan tanya langsung ke **chatbot thematic**.

> Tugas Akhir mata kuliah Aplikasi Web.

## ✨ Fitur

| Halaman | Fungsi |
|---|---|
| **Beranda** | Ringkasan dataset dan pratinjau data |
| **Cari Gadget** | Filter merek, segmen, chipset, harga, RAM, storage, kamera, baterai, fast charging. Detail produk dan download hasil (CSV) |
| **Dashboard** | Grafik harga per merek, distribusi segmen, RAM vs harga, harga vs AnTuTu |
| **Bandingkan** | Bandingkan 2-3 HP: tabel spesifikasi dan grafik relatif |
| **Rekomendasi** | Top 10 HP sesuai kebutuhan (gaming, kamera, baterai, serbaguna, value) dan budget |
| **Chatbot** | Tanya jawab seputar HP: rekomendasi, harga, perbandingan, arti istilah. Menolak topik di luar tema |

## 🗂️ Dataset

- **Sumber:** [isi nama dataset dan link Kaggle]
- **Lisensi:** [isi lisensi, mis. CC0 / CC BY]
- **Isi:** [3.540] baris mentah, ±[3.4xx] baris setelah cleaning
- **Catatan penting:**
  - Harga asli dalam **Rupee (₹)**, dikonversi ke Rupiah dengan asumsi **₹1 = Rp195**
  - Harga adalah **snapshot** dari dataset, bukan harga pasar terkini
  - Skor AnTuTu kosong di ±51% data, sehingga skor gaming sebagian merupakan estimasi

## 🧹 Cleaning data

- Rename kolom dan perbaiki typo (`is_fast_chargig` → `is_fast_charging`)
- Buang HP jadul dan outlier (RAM < 1 GB, storage < 8 GB, baterai > 10.000 mAh)
- Nilai AnTuTu 0 dianggap kosong, nilai kosong lain diisi (median / "Unknown" / 0)
- Konversi harga ₹ ke Rp, buat kolom nama tampilan, contoh `vivo S2 5G (8/128GB)`

## 📊 Rumus skor

Semua skor berupa peringkat persentil 0-100.

| Skor | Rumus |
|---|---|
| Gaming | 70% AnTuTu + 30% RAM. Jika AnTuTu kosong: 50% RAM + 50% segmen harga |
| Kamera | 60% kamera belakang + 20% kamera depan + 20% jumlah kamera |
| Baterai | 70% kapasitas mAh + 30% watt charging |
| Serbaguna | Rata-rata skor gaming, kamera, baterai |
| Value | Skor serbaguna dibagi akar harga (juta), lalu diperingkat |

## 🤖 Cara kerja chatbot

Chatbot **rule-based** (tanpa API), jawabannya selalu berasal dari dataset.

1. Deteksi topik (di luar HP/gadget ditolak sopan)
2. Ekstrak parameter: budget, RAM, storage, baterai, merek, chipset, kebutuhan, nama model
3. Query pandas dan urutkan berdasarkan skor
4. Susun jawaban dan tabel

**Contoh pertanyaan:**
- `HP gaming di bawah 4 juta`
- `Kamera terbaik budget 5 juta`
- `Harga [nama model]`
- `Bandingkan [model A] dan [model B]`
- `Apa itu AnTuTu?`

**Keterbatasan:** hanya memahami pola kalimat tertentu dan hanya mengenal model yang ada di dataset.

## 🛠️ Teknologi

Python, Streamlit, Pandas, NumPy, Plotly, Pytest

## 🚀 Cara menjalankan

```bash
git clone https://github.com/Pikryy/price-tracker-gadget.git
cd price-tracker-gadget

python -m venv env
env\Scripts\activate          # Windows
# source env/bin/activate     # macOS/Linux

python -m pip install -r requirements.txt
python -m utils.cleaning      # membuat data/clean_gadget.csv
python -m streamlit run app.py
```

Menjalankan tes: `python -m pytest`

## 📁 Struktur folder

```
price-tracker-gadget/
├── data/
│   ├── raw/                # dataset mentah
│   └── clean_gadget.csv    # hasil cleaning
├── pages/
│   ├── 1_Cari_Gadget.py
│   ├── 2_Dashboard.py
│   ├── 3_Bandingkan.py
│   ├── 4_Chatbot.py
│   └── 5_Rekomendasi.py
├── utils/
│   ├── cleaning.py         # pembersihan data
│   ├── scoring.py          # skor kebutuhan
│   ├── loader.py           # load data + helper
│   └── chatbot.py          # logika chatbot
├── tests/
│   └── test_chatbot.py
├── app.py                  # halaman beranda
├── requirements.txt
└── README.md
```

## 📸 Screenshot

| Cari Gadget | Dashboard |
|---|---|
| ![Cari](screenshots/cari.png) | ![Dashboard](screenshots/dashboard.png) |
| **Bandingkan** | **Chatbot** |
| ![Bandingkan](screenshots/bandingkan.png) | ![Chatbot](screenshots/chatbot.png) |

## 👥 Tim

| Nama | NIM | Tugas |
|---|---|---|
| [Nama] | [NIM] | [mis. cleaning dan scoring] |
| [Nama] | [NIM] | [mis. halaman Streamlit] |
| [Nama] | [NIM] | [mis. chatbot] |

## ⚠️ Disclaimer

Proyek untuk keperluan pembelajaran. Harga dan spesifikasi berasal dari dataset publik dan dapat berbeda dengan kondisi pasar saat ini.
