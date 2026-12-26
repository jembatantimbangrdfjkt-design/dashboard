# Perantara struk baller

Satu PC Linux yang menyala 24 jam mencetak struk dari semua komputer. Komputer lain cukup membuka dashboard.
Selama perantara tidak aktif, dashboard kembali memakai program di komputer masing-masing (`alat/printer-struk`)
atau jendela cetak.

Kerjakan berurutan. Security Rules dipasang paling akhir, karena komputer yang belum diaktifkan akan ditolak server.

## 1. Akun (Firebase Console, project dashboard-bc1d8)

1. **Authentication > Get started > Sign-in method**: aktifkan **Email/Password**.
2. **Authentication > Users > Add user**: buat dua akun, satu untuk petugas dan satu untuk perantara.
3. **Realtime Database > Data**: tambahkan `peran`, lalu isi dengan User UID tiap akun:
   - `peran/<UID akun petugas>` = `petugas`
   - `peran/<UID akun perantara>` = `printer`

## 2. PC perantara

Di Terminal PC Server (192.168.40.3), tanpa `sudo`:

```bash
curl -fsSL https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/perantara-struk/pasang.sh | bash
```

Masukkan email dan password akun perantara. Tunggu tulisan BERHASIL.

## 3. Aktifkan komputer petugas

Di tiap komputer, buka dashboard dan login dengan akun petugas di layar "Aktifkan Komputer Ini". Cukup sekali.

## 4. Tutup database

Setelah semua komputer aktif: **Realtime Database > Rules**. Simpan dulu salinan aturan lama, ganti dengan isi
`firebase-rules.json`, lalu **Publish**. Coba simpan dan cetak ulang. Jika ada masalah, pasang lagi aturan lama.

## Pemeriksaan

- Catatan: `journalctl --user -u perantara-struk -n 50`
- Melepas: jalankan perintah pemasangan dengan akhiran `bash -s -- --hapus`
- Struk yang menunggu lebih dari 2 menit dibatalkan, agar tidak tercetak tiba-tiba.
