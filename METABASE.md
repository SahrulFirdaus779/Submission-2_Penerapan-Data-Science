# Dashboard Metabase

Akun: email `root@mail.com`, password `root123`.

## Menjalankan Metabase

```bash
docker run -d -p 3001:3000 --name metabase-dropout metabase/metabase
# buka http://localhost:3001 lalu buat akun admin dengan email/password di atas
```

## Menyiapkan data

Impor `data/data_dashboard.csv` (sudah berisi nama program studi dan skor risiko) ke database, misalnya PostgreSQL atau SQLite, dengan nama tabel `students`. Hubungkan database tersebut di Metabase (Admin > Databases). Lalu buat kartu (Question > Native query) berikut dan susun dalam satu dashboard bernama **Jaya Jaya Institut: Pemantauan Mahasiswa**.

```sql
-- KPI: rasio dropout
SELECT ROUND(100.0*SUM(CASE WHEN "Status"='Dropout' THEN 1 ELSE 0 END)/COUNT(*),1) AS rasio_dropout FROM students;

-- Dropout per program studi
SELECT "Course_name", ROUND(100.0*AVG(CASE WHEN "Status"='Dropout' THEN 1 ELSE 0 END),1) AS rasio_dropout, COUNT(*) AS jumlah
FROM students GROUP BY 1 ORDER BY 2 DESC;

-- Komposisi status
SELECT "Status", COUNT(*) AS jumlah FROM students GROUP BY 1;

-- Dropout menurut status SPP
SELECT CASE WHEN "Tuition_fees_up_to_date"=1 THEN 'Lunas' ELSE 'Menunggak' END AS spp,
       ROUND(100.0*AVG(CASE WHEN "Status"='Dropout' THEN 1 ELSE 0 END),1) AS rasio_dropout
FROM students GROUP BY 1;

-- Dropout menurut MK lulus semester 1
SELECT "Curricular_units_1st_sem_approved" AS mk_lulus_sem1,
       ROUND(100.0*AVG(CASE WHEN "Status"='Dropout' THEN 1 ELSE 0 END),1) AS rasio_dropout, COUNT(*) AS jumlah
FROM students GROUP BY 1 ORDER BY 1;

-- Mahasiswa berisiko tertinggi
SELECT "Course_name","Age_at_enrollment","Curricular_units_1st_sem_approved","risk_early"
FROM students ORDER BY risk_early DESC LIMIT 20;
```

## Ekspor database Metabase

```bash
docker cp metabase-dropout:/metabase.db/metabase.db.mv.db ./
```

Letakkan `metabase.db.mv.db` di root folder pengiriman.

> Catatan: pada penyusunan proyek ini Docker tidak tersedia, sehingga file `metabase.db.mv.db` belum dibuat. Alternatifnya, dashboard interaktif tersedia di aplikasi Streamlit.

## Cara tercepat (SQLite siap pakai)

Folder ini sudah menyertakan `docker-compose.yml` dan `data/students.sqlite` (tabel `students`).

```bash
docker compose up -d
# buka http://localhost:3001, buat akun root@mail.com / root123
# Add database > SQLite > Filename: /data/students.sqlite
# buat kartu dari query SQL di atas, susun jadi dashboard
docker cp metabase-dropout:/metabase.db/metabase.db.mv.db ./
```
