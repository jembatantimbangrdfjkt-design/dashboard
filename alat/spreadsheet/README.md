# SPJ otomatis ke Google Sheets

Setiap SPJ produk yang disimpan, diedit, atau dihapus di dashboard ikut berubah di tab **SPJ Dashboard** pada Google Sheets.
Pemasangan cukup sekali, dari satu komputer. Tab lain di spreadsheet tidak disentuh.

## Memasang

1. Di dashboard, buka **Menu Admin > Pengaturan > Google Sheets**, lalu klik **Salin Skrip**.
2. Di Google Sheets, buka **Ekstensi > Apps Script**. Hapus isi yang ada, tempel skrip, lalu simpan.
3. Klik **Terapkan > Deployment baru**, pilih jenis **Aplikasi web**.
   Isi **Jalankan sebagai: Saya** dan **Yang memiliki akses: Siapa saja**, lalu klik **Terapkan** dan izinkan aksesnya.
4. Salin **URL aplikasi web** (berakhiran `/exec`), tempel di dashboard, lalu klik **Simpan & Tes**.
5. Klik **Kirim Semua SPJ** untuk memasukkan data yang sudah ada, termasuk arsip.

"Siapa saja" diperlukan agar komputer petugas bisa mengirim tanpa login Google. Kiriman tanpa kunci rahasia di dalam skrip ditolak,
dan alamat itu tidak bisa dipakai untuk membaca data. Jangan membagikan skrip yang sudah berisi kunci.

## Isi kolom

| Kolom | Sumber |
| --- | --- |
| Date | Tanggal SPJ |
| Shift | Pilihan Shift di form SPJ |
| Jenis_Produk | RDF atau RESIDU, dari Keterangan |
| Wilayah Kota, Kecamatan | JAKARTA UTARA, CILINCING (lokasi RDF). Koreksi di spreadsheet tidak ditimpa |
| Nama TPS / TPS 3R | Lokasi / Tujuan |
| Jam Masuk, Jam Keluar | Jam truk berangkat, jam truk kembali. Jam Keluar kosong sampai SPJ diperbarui saat truk kembali |
| Berat Isi, Berat Kosong, Netto | Brutto, Tarre, selisihnya |
| Keterangan | Keterangan SPJ |
| Petugas | Petugas yang membuat SPJ |
| Log Edit | Setiap edit: nama petugas dan waktunya |

Selain kolom wilayah, koreksi harus dilakukan di dashboard: isi baris ditimpa saat SPJ-nya diedit.
Kolom P (tersembunyi) berisi ID SPJ, jangan dihapus.

## Memperbarui skrip

Klik **Salin Skrip** di dashboard, ganti seluruh isi Apps Script, simpan, lalu terapkan lewat
**Terapkan > Kelola deployment > Edit > Versi baru** agar URL-nya tetap sama. Setelah itu klik **Simpan & Tes** dan **Kirim Semua SPJ**.
