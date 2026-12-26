# Quiz karyawan

Popup quiz muncul setelah karyawan tap kartu dan hilang setelah jawabannya terkirim. Quiz ditutup 31 Desember 2026
pukul 23.59 WIB. Ranking tampil di Monitoring Harian untuk semua karyawan mulai 1 Januari 2027.

Selama langkah 2 belum dikerjakan, popup quiz tidak muncul dan bagian lain dashboard berjalan seperti biasa.

## 1. Akun PIC (Firebase Console, project dashboard-bc1d8)

1. **Authentication > Users > Add user**: buat akun baru khusus PIC. Jangan pakai akun petugas.
2. Salin **User UID** akun itu.
3. **Realtime Database > Data**: tambahkan `peran/<UID akun PIC>` = `pic`.

## 2. Security Rules

1. **Realtime Database > Rules**: simpan dulu salinan aturan yang sedang dipakai.
2. Bandingkan dengan `alat/perantara-struk/firebase-rules.json`:
   - Jika aturan yang dipakai sudah berasal dari file itu, ganti seluruh isinya dengan isi file terbaru.
   - Jika belum, pastikan semua komputer sudah diaktifkan dengan akun petugas sebelum menggantinya. Komputer yang
     belum aktif akan ditolak server.
3. **Publish**.

## 3. Kunci jawaban

1. Buka dashboard, lalu **Menu Admin > Quiz**, dan login dengan akun PIC.
2. Pilih file `kunci-quiz-2026.json`.

Jangan menaruh file kunci di folder project: isi repository ini terbit di GitHub Pages dan bisa dibuka siapa saja.

## 4. Menilai

- Pilihan ganda dinilai otomatis. Essay dinilai PIC lewat tombol **Nilai**; kunci tampil di bawah tiap jawaban.
- Selesaikan penilaian sebelum 1 Januari 2027. Karyawan yang essay-nya belum dinilai tampil sebagai
  "Menunggu penilaian", dan yang tidak mengisi tampil dengan nilai 0.
- **Buka Ulang** menghapus jawaban seorang karyawan agar ia bisa mengisi dari awal. Hanya tersedia sebelum quiz ditutup.
- Keluar dari Menu Admin sekaligus mengeluarkan akun PIC dari komputer itu.
