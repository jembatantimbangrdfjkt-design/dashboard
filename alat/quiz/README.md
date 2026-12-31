# Quiz karyawan

Popup quiz muncul setelah karyawan tap kartu dan hilang setelah jawabannya terkirim. Quiz ditutup 31 Desember 2026
pukul 23.59 WIB. Ranking tampil di Monitoring Harian untuk semua karyawan mulai 31 Desember 2026 pukul 17.00 WIB, sebelum quiz ditutup.
Mulai saat itu, tiap karyawan juga melihat popup nilainya sendiri satu kali, saat login pertama setelah nilainya keluar.
Yang tidak mengisi quiz mendapat popup ucapan tanpa nilai, juga satu kali, mulai 1 sampai 31 Januari 2027.

Kerjakan langkah 1 dulu. Selama aturan database masih terbuka untuk umum, quiz tetap berjalan, tetapi siapa pun di
internet bisa membaca dan mengubah jawaban, nilai, serta data dashboard lainnya.

## 1. Security Rules

1. **Realtime Database > Rules**: simpan dulu salinan aturan yang sedang dipakai.
2. Bandingkan dengan `alat/perantara-struk/firebase-rules.json`:
   - Jika aturan yang dipakai sudah berasal dari file itu, ganti seluruh isinya dengan isi file terbaru.
   - Jika belum, pastikan semua komputer sudah diaktifkan dengan akun petugas sebelum menggantinya. Komputer yang
     belum aktif akan ditolak server.
3. **Publish**.

## 2. Kunci jawaban

1. Buka dashboard, lalu **Menu Admin**, masukkan PIN, dan buka tab **Quiz**.
2. Pilih file `kunci-quiz-2026.json`.

Jangan menaruh file kunci di folder project: isi repository ini terbit di GitHub Pages dan bisa dibuka siapa saja.

## 3. Menilai

- Pilihan ganda dinilai otomatis. Essay dinilai PIC lewat tombol **Nilai**; kunci tampil di bawah tiap jawaban.
- Nilai langsung terlihat karyawan begitu disimpan. Karyawan yang essay-nya belum dinilai tampil sebagai
  "Menunggu penilaian", dan yang tidak mengisi tampil dengan nilai 0 setelah quiz ditutup.
- **Buka Ulang** menghapus jawaban seorang karyawan agar ia bisa mengisi dari awal. Hanya tersedia sebelum quiz ditutup.
- Siapa pun yang tahu PIN admin bisa melihat jawaban dan nilai. Ganti PIN bawaan di tab **Pengaturan** sebelum quiz dimulai.
- PIN menjaga tampilan dashboard, bukan server: orang yang paham teknis di komputer petugas masih bisa membaca datanya.
