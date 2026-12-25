# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan

- **Nama:** Sahrul Firdaus
- **Email:** sahr23114ti@student.nurulfikri.ac.id
- **Id Dicoding:** sahrul_firdaus

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni dengan reputasi baik. Namun, institusi menghadapi masalah serius: banyak mahasiswa yang tidak menyelesaikan studi (*dropout*). Pada data yang dianalisis, **1.421 dari 4.424 mahasiswa (32,1%) berstatus Dropout**. Di antara mahasiswa yang hasil akhirnya sudah jelas (Dropout atau Graduate), proporsi dropout mencapai **39,1%**, atau hampir 4 dari 10 mahasiswa.

**Mengapa ini penting bagi perguruan tinggi:**

- **Akreditasi dan mutu:** angka kelulusan tepat waktu, retensi, dan dropout termasuk indikator yang dinilai dalam akreditasi program studi. Dropout tinggi menekan capaian indikator tersebut.
- **Reputasi:** angka dropout yang tinggi memberi kesan proses pembelajaran dan pendampingan kurang efektif, sehingga memengaruhi minat calon mahasiswa baru dan kepercayaan orang tua.
- **Operasional:** dosen, kelas, dan fasilitas disiapkan untuk satu angkatan penuh. Ketika banyak mahasiswa berhenti di tengah jalan, sumber daya itu terpakai tidak optimal.
- **Finansial:** setiap mahasiswa yang keluar berarti hilangnya pemasukan SPP untuk semester-semester berikutnya, sementara biaya promosi dan penerimaan mahasiswa baru sudah dikeluarkan.

**Tantangan penanganannya:** dropout biasanya diketahui setelah mahasiswa sudah berhenti, ketika sudah terlambat untuk membantu. Penyebabnya beragam (capaian akademik, kondisi keuangan, usia, program studi), dan staf akademik tidak dapat memantau ratusan mahasiswa satu per satu. Karena itu institusi mendesak membutuhkan cara untuk **mengenali mahasiswa berisiko lebih awal**, sebaiknya sejak semester pertama.

**Peran proyek machine learning:** model klasifikasi dalam proyek ini memberi *skor risiko dropout* untuk tiap mahasiswa berdasarkan data pendaftaran dan capaian semester. Skor itu menjadi alat deteksi dini, sehingga dosen wali dan bagian kemahasiswaan dapat memprioritaskan bimbingan, bantuan keuangan, atau konseling pada mahasiswa yang paling membutuhkan, dan intervensi lebih tepat sasaran. Dashboard melengkapinya dengan gambaran faktor-faktor yang berkaitan dengan dropout dan pemantauan berkelanjutan.

**Kerangka pemodelan:** pertanyaan yang dijawab model adalah *apakah mahasiswa akan Dropout atau Graduate*. Maka hanya mahasiswa berstatus Dropout dan Graduate yang dipakai untuk training (target biner: 1 = Dropout, 0 = Graduate). Mahasiswa **Enrolled** (794 orang) belum memiliki hasil akhir, sehingga dikeluarkan dari training dan disimpan terpisah (`data/data_enrolled.csv`) untuk diprediksi risikonya.

### Permasalahan Bisnis

1. Faktor apa saja yang berkaitan dengan dropout mahasiswa?
2. Bagaimana mengenali mahasiswa berisiko dropout sedini mungkin (sebelum terlambat untuk intervensi)?
3. Bagaimana pihak institusi memantau performa mahasiswa secara berkelanjutan?

### Cakupan Proyek

- Analisis data (EDA) untuk menemukan faktor yang berkaitan dengan dropout.
- Membangun model klasifikasi biner Dropout vs Graduate (mahasiswa Enrolled tidak dipakai untuk training) dengan fokus pada **recall dan F1 kelas Dropout**, serta model *peringatan dini* yang hanya memakai data pendaftaran dan semester 1.
- Dashboard pemantauan performa mahasiswa.
- Prototype aplikasi Streamlit (prediksi satu mahasiswa, prediksi massal lewat CSV, dan dashboard).
- Rekomendasi *action items* untuk institusi.

### Persiapan

**Sumber data:** dataset *students' performance* (Realinho et al., 2021, UCI Machine Learning Repository) yang disediakan Dicoding: <https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/data.csv>. Salinannya ada di `data/data.csv`; deskripsi kolom ada di `data/README_dataset.md`.

**Setup environment:** proyek ini dikembangkan dan dilatih dengan **Python 3.10.12** dan **scikit-learn 1.7.2** (Python 3.10 sampai 3.12 kompatibel).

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

### Performa model (data uji 20%, stratified; kelas positif = Dropout)

Training memakai 2.904 mahasiswa dan pengujian 726 mahasiswa (hanya Dropout dan Graduate).

| Metrik | Model lengkap (sem 1+2) | Model dini (sem 1) |
|---|---|---|
| Akurasi | 0,920 | 0,886 |
| Precision (Dropout) | 0,867 | 0,827 |
| Recall (Dropout) | 0,940 | 0,894 |
| F1 (Dropout) | 0,902 | 0,860 |
| ROC-AUC | 0,976 | 0,952 |

Algoritma terpilih lewat cross-validation: Logistic Regression (disetel dengan RandomizedSearchCV), yang hasilnya setara model berbasis pohon pada data ini dan lebih mudah dijelaskan.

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

- Dropout mencapai 32,1% dari seluruh mahasiswa (1.421 dari 4.424), atau 39,1% dari mahasiswa yang hasil akhirnya sudah jelas (Dropout vs Graduate). Faktor terkuat: **capaian akademik semester 1 dan 2** (jumlah mata kuliah lulus), **status keuangan** (SPP, utang, beasiswa), **usia saat mendaftar**, dan **program studi**.
- Model klasifikasi biner (Dropout vs Graduate) mencapai recall Dropout 0,94, precision 0,87, F1 0,90, dan ROC-AUC 0,98 pada data uji, sehingga sekitar 94 dari 100 mahasiswa yang akan dropout berhasil terdeteksi.
- Model dini yang hanya memakai data pendaftaran dan semester 1 hampir setara (recall 0,89, F1 0,86), sehingga layak untuk intervensi lebih awal.
- Model ini alat bantu prioritas bimbingan, bukan keputusan otomatis. Sekitar 6% mahasiswa dropout masih terlewat, dan sebagian mahasiswa yang ditandai berisiko sebenarnya aman. Data hanya mencakup satu institusi, sehingga model perlu dievaluasi ulang secara berkala.
- Skor risiko pada dashboard dihitung atas seluruh data, termasuk data latih (dan mahasiswa Enrolled sebagai target prediksi), sehingga lebih optimistis daripada metrik data uji di atas.

### Rekomendasi Action Items

1. **Pantau mahasiswa dengan 0 hingga 2 mata kuliah lulus di semester 1** dan beri bimbingan akademik (mentoring sebaya, kelas tambahan) sebelum semester 2 dimulai.
2. **Buat jalur dukungan keuangan dini:** pengingat SPP, cicilan, atau keringanan bagi mahasiswa yang menunggak atau berstatus debitur, serta perluas kuota beasiswa bagi yang berisiko.
3. **Layanan khusus mahasiswa usia lebih tua** (kelas malam fleksibel, konseling karier dan beban studi).
4. **Tinjau program studi dengan rasio dropout tinggi** (kurikulum, beban SKS, dukungan dosen wali).
5. **Jalankan model dini tiap akhir semester 1**, urutkan mahasiswa berdasarkan skor risiko, dan tetapkan dosen wali untuk menindaklanjuti kelompok risiko tinggi (skor ≥ 50%).
6. **Evaluasi rutin:** catat hasil intervensi, latih ulang model tiap tahun ajaran, dan periksa kewajaran model pada kelompok berbeda.
