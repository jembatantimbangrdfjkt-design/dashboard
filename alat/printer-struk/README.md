# Printer struk baller lewat LAN

Mencetak struk baller langsung ke Epson TM-U220 di jembatan timbang 1-4, tanpa driver dan tanpa jendela cetak.

## Memasang (sekali di tiap komputer yang mencetak struk)

1. Salin folder `printer-struk` ini ke komputer tersebut.
2. Klik dua kali `pasang.cmd` dan tunggu tulisan BERHASIL. Tidak perlu akun administrator.
3. Buka dashboard, tab Penimbangan Baller, lalu pilih printer di kolom **Printer Struk**. Pilihan ini diingat.
4. Jika browser meminta izin mengakses perangkat atau jaringan lokal, pilih **Izinkan**.

Komputer harus tersambung ke jaringan 192.168.40.x. Program berjalan otomatis setiap kali Windows login.
Untuk melepasnya, klik dua kali `hapus.cmd`.

## Jika tidak mencetak

- "Program printer tidak aktif": jalankan `pasang.cmd` lagi, atau periksa izin jaringan lokal di browser.
- "Printer tidak memberi konfirmasi selesai": periksa kertasnya dulu sebelum mencetak ulang, agar tidak dobel.
- Selama ada masalah, struk tetap bisa dicetak lewat jendela cetak Windows.

Alamat printer dan situs yang diizinkan ada di bagian atas `printer-struk.ps1`. Jalankan `pasang.cmd` lagi setelah mengubahnya.
