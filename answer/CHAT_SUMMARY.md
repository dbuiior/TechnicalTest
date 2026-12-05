# Ringkasan Percakapan: Tugas Teknis Ringkasan Kinerja Marketing per Cabang

Ringkasan kronologis diskusi pengerjaan tugas dari [BRIEF.md](../BRIEF.md) menggunakan Python (`pandas`) terhadap data sumber [effort_marketing.csv](../effort_marketing.csv) dan [produksi_polis.csv](../produksi_polis.csv).

---

## 1. Struktur DataFrame & Cara Mengisi Ringkasan per Cabang (Nomor 2)

- **Pertanyaan:** Apakah untuk membuat ringkasan per cabang perlu membuat DataFrame baru lalu memakai query untuk mengisi atributnya?
- **Kesimpulan:**
  - Benar, output nomor 2 berupa **DataFrame baru** (1 baris per `cabang`).
  - Di `pandas`, pengisiannya tidak perlu menggunakan loop `.query(...)` per cabang, melainkan menggunakan `groupby("cabang").agg(...)` lalu menggabungkan hasilnya (`pd.merge(..., on="cabang", how="outer")`).
  - **Peringatan penting:** Jangan langsung menghitung `sum(premi)` atau `count` aktivitas dari hasil join baris mentah `on="nama_marketing"` karena relasi *many-to-many* menyebabkan perkalian silang baris ($M \text{ polis} \times N \text{ aktivitas}$).
  - **Temuan awal pada CSV:**
    - Variasi penulisan `nama_marketing` (huruf besar/kecil seperti `Budi Santoso`/`BUDI SANTOSO`, `Rina Wulandari`/`rina wulandari`, gelar `"Budi Santoso, S.E."`, dan spasi ganda `Maria  Simanjuntak`).
    - Satu prospek dapat muncul di beberapa baris aktivitas (sehingga `jumlah_prospek` perlu dihitung unik, mis. dengan `nunique`).
    - Terdapat transaksi premi negatif/pembatalan pada `produksi_polis.csv` (`POL-2026-00005` bernilai `21800000` dan `-21800000`).

---

## 2. `full outer join` vs `inner join` & Pengaruhnya pada Agregasi

- **Pertanyaan:** Apakah *best practice* penggabungan data memakai `full outer join`, dan apakah jika memakai `inner join` skrip hasil join bisa langsung dipakai ulang untuk agregasi?
- **Hasil pengecekan data (`effort_marketing.csv`: 460 baris, `produksi_polis.csv`: 41 baris):**
  - Kedua file memiliki 5 cabang yang sama: `Bandung`, `Jakarta Sudirman`, `Makassar`, `Medan`, `Surabaya`.
  - Ada marketing yang hanya muncul di satu file (misalnya `Dewi Lestari` hanya di `produksi_polis.csv`; `Maria  Simanjuntak` dan `Yudi Permana` hanya di `effort_marketing.csv`).
- **Kesimpulan:**
  - **`full outer join` lebih tepat** daripada `inner join`, karena `inner join` membuang aktivitas marketing yang belum memiliki polis atau transaksi polis dari marketing yang tidak memiliki catatan aktivitas.
  - Memakai `inner join` **tetap tidak** membuat hasil join baris mentah aman untuk diagregasi langsung, karena duplikasi baris berasal dari relasi *many-to-many* per `nama_marketing`, bukan dari jenis join-nya.

---

## 3. Alur Pipeline: Membaca Hasil Join Nomor 1 vs Membaca CSV Awal

- **Pertanyaan:** Karena instruksi meminta menggabungkan data dulu baru membuat ringkasan, apakah Nomor 2 harus memakai hasil dari skrip Nomor 1 atau dari CSV awal?
- **Kesimpulan (dua pilihan arsitektur yang valid):**
  1. **Pilihan A (Direkomendasikan):** Pada skrip Nomor 1 (`CombinedData.py`), rangkum dulu masing-masing CSV per `nama_marketing` (`1 baris = 1 marketing`), lalu lakukan `full outer join`. Dengan begitu, hasil `Joined_Data_By_Marketing.csv` bersih dan bisa langsung di-`groupby("cabang")` oleh skrip Nomor 2.
  2. **Pilihan B:** Jika skrip Nomor 1 dibiarkan berupa join baris mentah, skrip Nomor 2 sebaiknya membaca langsung dari `effort_marketing.csv` dan `produksi_polis.csv` secara terpisah agar `total_premi` dan `jumlah_aktivitas` tidak terhitung ganda.

---

## 4. Evaluasi Hasil `CombinedData.py` (`Joined_Data_By_Marketing.csv`)

- **Pertanyaan:** Memeriksa apakah hasil `full outer join` di `CombinedData.py` sudah siap langsung diagregasi untuk Nomor 2.
- **Temuan pada `Joined_Data_By_Marketing.csv` (938 baris termasuk header):**
  - Satu nomor polis terulang pada setiap baris aktivitas marketing yang bersangkutan (contoh: `POL-2026-00012` milik `Agus Pratama` dengan `premi = 22450000.0` terulang di baris `ACT-0002`, `ACT-0014`, `ACT-0020`, dst.).
  - Pada versi awal `CombinedData.py`, terdapat spasi di awal/akhir ` Rina Wulandari ` sehingga gagal cocok dengan `rina wulandari`, dan kolom `cabang` terpecah menjadi `cabang_x` dan `cabang_y`.
  - User kemudian memperbarui [CombinedData.py](./scripts/CombinedData.py) dengan `.str.strip().str.lower()`, `suffixes=("_polis", "_effort")`, serta menggabungkan `cabang` menggunakan `.combine_first(...)`.

---

## 5. Penjelasan Kolom `cabang_x` dan `cabang_y`

- **Pertanyaan:** Apakah `cabang_x` dan `cabang_y` berasal dari hasil `full outer join` dan menandakan asal DataFrame-nya?
- **Kesimpulan:**
  - Ya. Karena kedua DataFrame sama-sama memiliki kolom `cabang` sementara `pd.merge` hanya menggunakan `on="nama_marketing"`, `pandas` otomatis menambahkan akhiran `_x` untuk DataFrame kiri (`df_production_polis`) dan `_y` untuk DataFrame kanan (`df_effort_marketing`).
  - Solusinya dengan memberi parameter `suffixes=("_polis", "_effort")` lalu menggabungkannya dengan `combine_first` / `fillna` (atau ikut menyertakan `cabang` pada key `on`).

---

## 6. Penentuan Rumus Rasio Konversi & Evaluasi `Branch_Summary.csv`

- **Pertanyaan:** Menentukan rumus untuk menghitung `rasio konversi`.
- **Kesimpulan:**
  - Rumus standar yang direkomendasikan:
    $$\text{rasio\_konversi} = \frac{\text{jumlah\_polis}}{\text{jumlah\_prospek}}$$
  - Penulisan aman di `pandas` untuk menghindari pembagian nol:
    `res["jumlah_polis"] / res["jumlah_prospek"].replace(0, pd.NA)` (ditambah `.fillna(0)` bila perlu).
- **Catatan evaluasi pada [Branch_Summary.csv](./Branch_Summary.csv) dan [SummaryData.py](./scripts/SummaryData.py):**
  - Saat ini `SummaryData.py` masih memakai agregasi `"count"` (bukan `"nunique"`) dan mengambil `total_premi=("premi", "sum")` langsung dari `Joined_Data_By_Marketing.csv` yang barisnya berlipat, sehingga angka di `Branch_Summary.csv` membengkak (contoh: Makassar tercatat `jumlah_polis = 256` dan `jumlah_prospek = 250`, menghasilkan rasio > 100%).
  - Variasi nama `'budi santoso'` vs `'budi santoso, s.e.'` (Jakarta Sudirman) dan `'maria  simanjuntak'` vs `'maria simanjuntak'` (Medan) masih terhitung sebagai entitas berbeda karena normalisasi baru mencakup `.strip().lower()`.

---

## 7. Status File Workspace Terakhir

- [scripts/CombinedData.py](./scripts/CombinedData.py): Menormalisasi spasi tepi & huruf kecil `nama_marketing`, melakukan `full outer join` mentah, dan menyatukan kolom `cabang` menjadi [Joined_Data_By_Marketing.csv](./Joined_Data_By_Marketing.csv).
- [scripts/SummaryData.py](./scripts/SummaryData.py): Membaca `Joined_Data_By_Marketing.csv`, melakukan `groupby("cabang")`, menghitung `rasio_konversi = jumlah_polis / jumlah_prospek`, dan menyimpan ke [Branch_Summary.csv](./Branch_Summary.csv) (masih menggunakan `"count"` pada kolom jumlah dan `"sum"` pada data hasil join mentah).
- [README.md](./README.md): Berisi asumsi `full outer join` dan langkah menjalankan `CombinedData.py` serta `SummaryData.py`.
