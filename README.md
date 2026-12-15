# 🏗️ Simulator Konsolidasi Tanah 1D (Streamlit)

Aplikasi web interaktif untuk mensimulasikan penurunan (settlement) tanah **lempung, pasir, lanau, dan organik**:
konsolidasi Terzaghi 1D, penurunan elastis, dan konsolidasi sekunder.

## Struktur Folder
```
simulator-konsolidasi-tanah/
├── app.py              # antarmuka Streamlit
├── data.py             # warna & parameter bawaan tanah
├── calc.py             # rumus perhitungan
├── plots.py            # grafik matplotlib
├── interpretasi.py     # penjelasan hasil & rekomendasi
├── test_calc.py        # uji (pytest)
├── requirements.txt
└── README.md
```

## Jalankan di Komputer
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
pytest                            # opsional: uji perhitungan
```

## Upload ke GitHub
```bash
git init
git add .
git commit -m "Simulator konsolidasi tanah 1D"
git branch -M main
git remote add origin https://github.com/USERNAME/simulator-konsolidasi-tanah.git
git push -u origin main
```

## Deploy ke Streamlit Community Cloud (gratis)
1. Buka https://share.streamlit.io lalu login dengan akun GitHub.
2. Klik **Create app** → pilih repository `simulator-konsolidasi-tanah`, branch `main`.
3. Main file path: `app.py` → **Deploy**.

Setiap `git push` berikutnya otomatis memperbarui aplikasi.

## Catatan Model
- Drainase: double drainage (Hdr = H/2).
- Lempung & Lanau: `Sc = H/(1+e0) · Cc · log10((σ0'+Δσ)/σ0')`, `U` dari deret Terzaghi.
- Pasir: modulus terkekang `M = Es(1-ν)/((1+ν)(1-2ν))`, `Sc = H·Δσ/M`.
- Organik: primer + sekunder `Cα·H/(1+e0)·log10(t/t90)` setelah U90%.
