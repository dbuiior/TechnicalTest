# Tugas Teknis: Ringkasan Kinerja Marketing per Cabang

**Waktu pengerjaan:** maksimal 4 jam kerja, dikumpulkan dalam 3 hari.
**Tools:** wajib memakai Cursor atau Antigravity (versi gratis cukup). Bahasa dan framework bebas.

## Konteks

Kamu menerima dua file CSV berisi data dummy:

| File | Isi |
|---|---|
| `effort_marketing.csv` | Aktivitas marketing ke prospek: tanggal, nama marketing, cabang, prospek, jenis aktivitas, status prospek |
| `produksi_polis.csv` | Transaksi polis dari sistem produksi: nomor polis, tanggal, nama marketing, cabang, produk, premi (Rupiah) |

Kedua file tidak punya ID yang sama. Penghubungnya hanya nama marketing.

## Yang harus dibuat

1. Gabungkan kedua data per marketing.
2. Buat ringkasan per cabang yang berisi:
   - jumlah marketing aktif
   - jumlah aktivitas
   - jumlah prospek
   - jumlah polis
   - total premi
   - rasio konversi
3. Tampilkan hasilnya dalam bentuk apa saja yang bisa dijalankan: halaman web sederhana, API, atau script yang menghasilkan file.
4. Pastikan prosesnya aman dijalankan ulang tanpa menghasilkan data dobel.

## Yang harus dikumpulkan

1. **Repo git lengkap** dengan folder `.git` (zip atau link GitHub private). Commit bertahap, jangan satu commit besar di akhir.
2. **README.md**: cara menjalankan, dan asumsi yang kamu ambil.
3. **AI_LOG.md** yang berisi:
   - 5 prompt paling penting yang kamu pakai, dan alasannya.
   - Minimal 2 kejadian saat AI memberi jawaban salah atau kurang tepat, cara kamu menemukannya, dan apa yang kamu lakukan.
   - Bagian mana yang kamu tulis atau ubah sendiri tanpa AI.
4. **Bukti riwayat agent**: export chat Cursor, atau artifact Antigravity (task list, implementation plan, walkthrough). Tidak perlu dirapikan.

## Catatan

- Kalau ada bagian spesifikasi yang ambigu, tulis asumsimu di README. Tidak perlu bertanya.
- Data ini dummy, tapi perlakukan seolah-olah data nasabah asli.
- Setelah tugas dikumpulkan, ada sesi 45 menit untuk membahas hasilnya dan mengerjakan satu perubahan kecil secara live dengan tools yang sama.
