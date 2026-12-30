# PC perantara printer

Satu PC Linux yang menyala 24 jam meneruskan cetakan dari semua komputer dan HP ke printer thermal Timbangan 1-4.
Komputer lain cukup membuka dashboard, tanpa memasang program.

Yang lewat perantara: struk penimbangan dan struk baller dengan pilihan **Thermal Timbangan 1-4**.
Struk baller ke **TM-U220 (USB komputer ini)** tetap memerlukan program di PC timbangan masing-masing:
[panduannya di sini](https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/).

## 1. Buat akun perantara (sekali, oleh pemilik Firebase)

Buka [Firebase Console](https://console.firebase.google.com/project/dashboard-bc1d8), project **dashboard-bc1d8**.

1. **Authentication > Get started > Sign-in method**: aktifkan **Email/Password**.
2. **Authentication > Users > Add user**: buat akun untuk perantara. Catat passwordnya, lalu salin **User UID**-nya.
3. **Realtime Database > Data**: tambahkan `peran`, dan di dalamnya `<User UID tadi>` dengan isi `printer`.

## 2. Pasang di PC perantara

PC harus tersambung ke jaringan 192.168.40.x dan internet. Buka Terminal di PC Server (192.168.40.3), tanpa `sudo`,
tempel perintah ini, lalu tekan Enter:

```bash
curl -fsSL https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/perantara-struk/pasang.sh | bash
```

Masukkan email dan password akun perantara. Password tidak terlihat saat diketik.

- Keempat printer harus tertulis **terjangkau**.
- Tunggu tulisan **BERHASIL**. Jika diminta menjalankan perintah `sudo loginctl enable-linger ...`, jalankan juga.

## 3. Coba

Dari komputer atau HP yang belum dipasangi program, buka dashboard > **Cetak Struk**, pilih printer, lalu cetak satu struk.
Jika muncul layar "Aktifkan Komputer Ini", pilih **Lewati sementara**.
Perantara terbaca aktif paling lambat satu menit setelah dipasang.

## 4. Nanti: tutup database

Tidak wajib untuk mencetak, tetapi disarankan karena database saat ini bisa dibaca tanpa login. Kerjakan berurutan:

1. **Authentication > Users**: buat akun petugas, lalu isi `peran/<User UID>` dengan `petugas`.
2. Buka dashboard di tiap komputer. Di layar "Aktifkan Komputer Ini", masuk dengan akun petugas (cukup sekali).
3. Setelah semua komputer aktif: **Realtime Database > Rules**. Simpan salinan aturan lama, ganti dengan isi
   `firebase-rules.json`, lalu **Publish**. Coba simpan dan cetak. Jika ada masalah, pasang lagi aturan lama.

Komputer yang belum diaktifkan akan ditolak server setelah aturan ini dipasang.

## Jika bermasalah

- "Authentication belum diaktifkan": langkah 1 nomor 1 belum dikerjakan.
- "Akun ini belum diberi peran 'printer'": periksa langkah 1 nomor 3.
- Lihat catatan: `journalctl --user -u perantara-struk -n 50`
- Memperbarui: jalankan lagi perintah pemasangan.
- Melepas: tambahkan ` -s -- --hapus` di akhir perintah pemasangan.
- Cetakan yang menunggu lebih dari 2 menit dibatalkan, agar tidak keluar tiba-tiba.
- Selama perantara mati, komputer yang punya program printer sendiri tetap bisa mencetak.
