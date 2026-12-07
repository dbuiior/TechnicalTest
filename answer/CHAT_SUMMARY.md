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

## 7. Audit Duplikasi pada Skrip Awal (`1.200` Baris)

- **Pertanyaan:** Apakah kedua skrip Python yang dibuat dapat menimbulkan duplikasi data, dan bagaimana dampaknya terhadap hasil?
- **Kesimpulan:**
  - **Antar-eksekusi (idempotensi):** Aman. `to_csv(...)` menimpa file (*overwrite*), sehingga menjalankan ulang skrip berkali-kali tidak menambah baris baru.
  - **Di dalam satu kali eksekusi:** Terjadi duplikasi dari 3 titik:
    1. `effort_marketing.csv` memiliki 460 baris namun `id_aktivitas` uniknya 453 (7 baris duplikat), serta variasi `nama_marketing` (`'budi santoso'` vs `'budi santoso, s.e.'`, `'maria  simanjuntak'` vs `'maria simanjuntak'`).
    2. `pd.merge` baris mentah di `CombinedData.py` menghasilkan `1.200` baris akibat perkalian silang *many-to-many*.
    3. Agregasi `"count"` dan `"sum"` di `SummaryData.py` pada data `1.200` baris membuat `total_premi` membengkak menjadi `Rp 13.664.650.000` (padahal di `produksi_polis.csv` `Rp 477.550.000`), `jumlah_polis` tercatat `1.120` (aslinya 41 baris / 38 nomor polis unik), dan `rasio_konversi` Makassar menjadi `1.024` (> 100%).

---

## 8. Pembersihan Duplikasi & Pemisahan Tanggung Jawab Skrip

- **Permintaan:** Membersihkan duplikasi dan anomali data, lalu memastikan `CombinedData.py` tetap melakukan penggabungan detail tanpa agregasi sementara proses agregasi dilakukan di `SummaryData.py`.
- **Perubahan yang diterapkan:**
  - **[scripts/CombinedData.py](./scripts/CombinedData.py):**
    - Menambahkan `normalize_marketing_name` (merapikan spasi, menghapus gelar `, S.E.`, menyeragamkan ke `.title()`), sehingga menjadi 14 marketing unik (`Budi Santoso` Jakarta Sudirman dan `Budi Santosa` Surabaya tetap terpisah).
    - Membaca `nik_prospek` dengan `dtype={"nik_prospek": str}` agar 16 digit NIK tidak terpotong menjadi float.
    - Melakukan deduplikasi `id_aktivitas` pada `effort_marketing.csv`.
    - Tetap melakukan `full outer join` level detail tanpa agregasi awal, menyatukan `cabang` dengan `.combine_first(...)`, dan menggunakan `Path(__file__).resolve().parent` agar aman dijalankan dari direktori mana saja.
  - **[scripts/SummaryData.py](./scripts/SummaryData.py):**
    - Membaca [data/Joined_Data_By_Marketing.csv](./data/Joined_Data_By_Marketing.csv) (`dtype={"nik_prospek": str}`).
    - Memisahkan agregasi per komponen sebelum digabung per `cabang`:
      - Marketing aktif: `nunique("nama_marketing")`.
      - Effort: deduplikasi berdasarkan `id_aktivitas`, lalu hitung `jumlah_aktivitas` dan `jumlah_prospek` (`nunique("nik_prospek")`).
      - Polis: deduplikasi berdasarkan `["no_polis", "tanggal_transaksi", "produk", "premi"]` (terverifikasi `0` duplikat pada 4 kolom tersebut di `produksi_polis.csv`), lalu hitung `net_premi = sum(premi)` per `no_polis` untuk menangani 3 polis batal (`POL-2026-00002`, `POL-2026-00005`, `POL-2026-00037`) dan 1 polis premi `0` (`POL-2026-00004`). `jumlah_polis` menghitung polis aktif (`net_premi > 0`, total 34), dan `total_premi` menjumlahkan premi net.

---

## 9. Penjelasan Duplikasi `ACT-0002` di `Joined_Data_By_Marketing.csv`

- **Pertanyaan:** Apakah munculnya `ACT-0002` lebih dari sekali di hasil join terjadi karena `outer join`?
- **Kesimpulan:** Bukan karena `outer`-nya, melainkan karena kunci join hanya `nama_marketing` pada relasi *many-to-many* (pakai `inner`, `left`, atau `right` join pun tetap berulang). `Agus Pratama` memiliki 2 polis (`POL-2026-00012` dan `POL-2026-00011`) dan 31 aktivitas ($2 \times 31 = 62$ baris), sehingga `ACT-0002` muncul 2 kali karena dipasangkan dengan kedua polis tersebut.

---

## 10. Pemeriksaan Tipe Data & Penyeragaman Tanggal

- **Pertanyaan:** Apakah tipe data setiap kolom sudah sesuai (termasuk pada CSV mentah) dan penyeragaman format tanggal ke tipe `date`?
- **Hasil pengecekan & perbaikan:**
  - `Branch_Summary.csv` sudah sesuai (`str`, `int64`, `float64`).
  - CSV mentah tidak diubah manual; pembersihan dilakukan di kode Python.
  - Di `effort_marketing.csv`, format `tanggal` bawaan bercampur antara `YYYY-MM-DD` dan `DD/MM/YYYY`. Ditambahkan fungsi `parse_mixed_date` di `CombinedData.py` yang mem-parsing `%Y-%m-%d` lalu `%d/%m/%Y` ke `datetime.date` (menghindari kesalahan tertukarnya hari dan bulan bila memakai `format="mixed", dayfirst=True`).
  - Di `Joined_Data_By_Marketing.csv`, `premi` terbaca sebagai `float64` (`22450000.0`) karena `NaN` dari `outer join` pada marketing yang belum memiliki polis (`Yudi Permana`), dan `nik_prospek` harus tetap dibaca sebagai `str` (hindari *save* lewat Excel agar 16 digit NIK tidak terpotong).
  - Sempat terjadi `PermissionError` saat menulis `Joined_Data_By_Marketing.csv` karena file sedang terbuka/terkunci di Excel.

---

## 11. Audit Akhir Tipe Data, Duplikasi, Anomali, Asumsi, & Agregasi

- **Hasil audit menyeluruh:**
  - Data sumber bersih dari nilai null (`0` null), seluruh `nik_prospek` valid 16 digit angka, dan seluruh kategori (`cabang`, `jenis_aktivitas`, `status_prospek`, `produk`) konsisten.
  - Teridentifikasi sempat digunakannya `keep=False` pada `drop_duplicates(subset=["id_aktivitas"])` (`446` aktivitas) dan kondisi `Branch_Summary.csv` yang belum ter-update pasca-kunci Excel.
  - User kemudian memperbarui baris deduplikasi `id_aktivitas` di `CombinedData.py` menjadi `keep="first"` (`453` aktivitas unik) dan menjalankan ulang kedua skrip.
  - **Catatan kelengkapan dokumentasi:** [README.md](./README.md) baru mencatat 1 asumsi (`full outer join`) dan masih menyebut `group by sum` pada langkah 2; disarankan melengkapi seluruh asumsi (normalisasi nama, penyeragaman tanggal, `keep="first"`, definisi polis aktif `net_premi > 0`, definisi marketing aktif, dan rumus rasio konversi).

---

## 12. Status File Workspace Terakhir

- [scripts/CombinedData.py](./scripts/CombinedData.py): Menormalisasi `nama_marketing`, `cabang`, dan tanggal (`parse_mixed_date`), melakukan deduplikasi `id_aktivitas` (`keep="first"`), serta menggabungkan kedua CSV dengan `full outer join` tanpa agregasi awal menjadi [data/Joined_Data_By_Marketing.csv](./data/Joined_Data_By_Marketing.csv) (`1.372` baris data, seluruh tanggal berformat `YYYY-MM-DD`, `nik_prospek` utuh 16 digit).
- [scripts/SummaryData.py](./scripts/SummaryData.py): Membaca `data/Joined_Data_By_Marketing.csv`, melakukan deduplikasi baris effort & transaksi polis hasil join, menghitung metrik per `cabang` dan `rasio_konversi`, lalu menyimpan ke [data/Branch_Summary.csv](./data/Branch_Summary.csv) (`Bandung`, `Jakarta Sudirman`, `Makassar`, `Medan`, `Surabaya` dengan total `453` aktivitas, `161` prospek unik, `34` polis aktif, dan `Rp 477.550.000` total premi).
- [README.md](./README.md): Berisi asumsi `full outer join`, langkah menjalankan `CombinedData.py` & `SummaryData.py`, serta referensi ke `CHAT_SUMMARY.md`.
