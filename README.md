# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan

- **Nama:** Sahrul Firdaus
- **Email:** sahr23114ti@student.nurulfikri.ac.id
- **Id Dicoding:** sahrul_firdaus

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni. Namun, tingginya jumlah mahasiswa yang tidak menyelesaikan studi (*dropout*) menjadi masalah serius. Institusi ingin mendeteksi mahasiswa yang berisiko dropout sedini mungkin agar bisa diberi bimbingan khusus.

### Permasalahan Bisnis

1. Faktor apa saja yang berkaitan dengan dropout mahasiswa?
2. Bagaimana mengenali mahasiswa berisiko dropout sedini mungkin (sebelum terlambat untuk intervensi)?
3. Bagaimana pihak institusi memantau performa mahasiswa secara berkelanjutan?

### Cakupan Proyek

- Analisis data (EDA) untuk menemukan faktor yang berkaitan dengan dropout.
- Membangun model klasifikasi `Status` (Dropout / Enrolled / Graduate) dengan fokus pada **recall dan F1 kelas Dropout**, serta model *peringatan dini* yang hanya memakai data pendaftaran dan semester 1.
- Dashboard pemantauan performa mahasiswa.
- Prototype aplikasi Streamlit (prediksi satu mahasiswa, prediksi massal lewat CSV, dan dashboard).
- Rekomendasi *action items* untuk institusi.

### Persiapan

**Sumber data:** dataset *students' performance* (Realinho et al., 2021, UCI Machine Learning Repository) yang disediakan Dicoding: <https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/data.csv>. Salinannya ada di `data/data.csv`; deskripsi kolom ada di `data/README_dataset.md`.

**Setup environment:**

```bash
# Opsi 1: virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Opsi 2: conda
conda create -n dropout python=3.10 -y
conda activate dropout
pip install -r requirements.txt
```

> Model disimpan dengan `scikit-learn==1.7.2`. Gunakan versi yang sama (sudah dipin di `requirements.txt`) agar model dapat dimuat.

Untuk menjalankan ulang notebook: `pip install jupyter` lalu buka `notebook.ipynb` dan jalankan semua sel (menghasilkan ulang folder `model/`, `images/`, dan `data/data_dashboard.csv`).

## Business Dashboard

Dashboard dibuat untuk memantau performa mahasiswa dan faktor yang berkaitan dengan dropout. Isinya: KPI (jumlah mahasiswa, rasio dropout, rasio lulus, jumlah mahasiswa berisiko tinggi), rasio dropout per program studi, komposisi status, dropout menurut status SPP, jumlah mata kuliah lulus semester 1, dan usia, serta daftar 20 mahasiswa dengan risiko tertinggi. Tersedia filter program studi dan gender.

- **Dashboard interaktif:** tab *Dashboard* pada aplikasi Streamlit (`app.py`).
- **Screenshot:** `sahrul_firdaus_dicoding-dashboard.png` (di root folder).
- **Metabase:** langkah membuat dashboard yang sama di Metabase, termasuk query SQL tiap kartu, ada di [`METABASE.md`](METABASE.md). Akun Metabase: email `root@mail.com`, password `root123`.

Temuan utama dari dashboard/EDA:

| Faktor | Temuan |
|---|---|
| Performa semester 1 dan 2 | Mahasiswa yang lulus 0 mata kuliah punya rasio dropout jauh lebih tinggi; sinyal sudah terlihat di semester 1 |
| Keuangan | SPP menunggak dan status debitur berkaitan dengan dropout tinggi; penerima beasiswa jauh lebih rendah |
| Usia saat mendaftar | Pendaftar yang lebih tua cenderung lebih sering dropout |
| Program studi | Rasio dropout sangat bervariasi antarprogram |

## Menjalankan Sistem Machine Learning

Prototype Streamlit dapat dijalankan lokal:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Lalu buka <http://localhost:8501>. Fitur:

1. **Prediksi satu mahasiswa:** isi formulir (program studi, usia, SPP, beasiswa, capaian semester 1/2, dsb.), pilih model *peringatan dini* atau *lengkap*, klik **Prediksi**. Keluaran: probabilitas dropout, kategori risiko (rendah/sedang/tinggi), dan saran tindak lanjut.
2. **Prediksi massal:** unggah CSV dengan kolom seperti dataset asli, unduh hasil beserta skor risiko.
3. **Dashboard** dan **Tentang model** (metrik dan fitur terpenting).

**Link prototype (Streamlit Community Cloud):** <https://dropout-jayajaya-sahrul.streamlit.app>

Cara deploy: push folder ini ke repository GitHub (publik), buka <https://share.streamlit.io>, pilih repository, branch, dan file utama `app.py`.

### Performa model (data uji 20%, stratified)

| Metrik | Model lengkap (sem 1+2) | Model dini (sem 1) |
|---|---|---|
| Akurasi | 0,735 | 0,721 |
| Macro-F1 | 0,692 | 0,679 |
| Dropout precision | 0,812 | 0,800 |
| Dropout recall | 0,697 | 0,690 |
| Dropout F1 | 0,750 | 0,741 |
| ROC-AUC (OvR) | 0,880 | 0,857 |

Algoritma terpilih lewat cross-validation: HistGradientBoosting (disetel dengan RandomizedSearchCV). Kelas `Enrolled` paling sulit diprediksi karena statusnya belum final.

### Struktur proyek

```
model/                  model_full.joblib, model_early.joblib, metadata.json
data/                   data.csv, data_dashboard.csv, README_dataset.md
images/                 grafik EDA, confusion matrix, feature importance, screenshot dashboard
notebook.ipynb          proses data science lengkap (sudah dijalankan)
app.py                  prototype Streamlit
requirements.txt
METABASE.md             panduan dashboard Metabase
```

## Conclusion

- Dropout mencapai sekitar sepertiga mahasiswa (1.421 dari 4.424). Faktor terkuat: **capaian akademik semester 1 dan 2**, **status keuangan** (SPP, utang, beasiswa), **usia saat mendaftar**, dan **program studi**.
- Model dini yang hanya memakai data pendaftaran dan semester 1 hampir setara model lengkap (recall Dropout 0,69 vs 0,70), sehingga cukup layak untuk intervensi lebih awal.
- Model ini alat bantu prioritas bimbingan, bukan keputusan otomatis. Sekitar 30 persen mahasiswa Dropout masih terlewat (recall 0,70), dan data hanya mencakup satu institusi sehingga perlu dievaluasi ulang secara berkala.
- Skor risiko pada dashboard dihitung atas seluruh data, termasuk data latih, sehingga lebih optimistis daripada metrik data uji di atas.

### Rekomendasi Action Items

1. **Pantau mahasiswa dengan 0 hingga 2 mata kuliah lulus di semester 1** dan beri bimbingan akademik (mentoring sebaya, kelas tambahan) sebelum semester 2 dimulai.
2. **Buat jalur dukungan keuangan dini:** pengingat SPP, cicilan, atau keringanan bagi mahasiswa yang menunggak atau berstatus debitur, serta perluas kuota beasiswa bagi yang berisiko.
3. **Layanan khusus mahasiswa usia lebih tua** (kelas malam fleksibel, konseling karier dan beban studi).
4. **Tinjau program studi dengan rasio dropout tinggi** (kurikulum, beban SKS, dukungan dosen wali).
5. **Jalankan model dini tiap akhir semester 1**, urutkan mahasiswa berdasarkan skor risiko, dan tetapkan dosen wali untuk menindaklanjuti kelompok risiko tinggi (skor ≥ 50%).
6. **Evaluasi rutin:** catat hasil intervensi, latih ulang model tiap tahun ajaran, dan periksa kewajaran model pada kelompok berbeda.
