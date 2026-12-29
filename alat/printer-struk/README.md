# Printer struk baller lewat LAN

Mencetak struk baller dan label langsung ke printer Epson di jembatan timbang 1-4, tanpa driver dan tanpa jendela cetak.
Program dipasang sekali di tiap komputer yang mencetak struk. Komputer harus tersambung ke jaringan 192.168.40.x
dan, saat memasang, ke internet. Tidak perlu akun administrator.

## Windows

1. Buka <https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/pasang.cmd>, file akan terunduh.
2. Klik dua kali `pasang.cmd` dan tunggu tulisan BERHASIL.

Jika Windows menampilkan peringatan SmartScreen, pilih **More info**, lalu **Run anyway**.
Untuk melepasnya, unduh dan jalankan `hapus.cmd` dari alamat yang sama.

## Linux

Buka Terminal dengan akun yang dipakai membuka dashboard (tanpa `sudo`), tempel perintah ini, lalu tekan Enter:

```bash
curl -fsSL https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/pasang.sh | bash
```

Jika `curl` tidak ada, ganti `curl -fsSL` dengan `wget -qO-`. Program memerlukan Python 3.
Untuk melepasnya:

```bash
curl -fsSL https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/pasang.sh | bash -s -- --hapus
```

## Setelah dipasang

1. Buka dashboard dengan Chrome atau Edge (di Linux: Chrome atau Chromium), tab Penimbangan Baller, lalu pilih
   printer di kolom **Printer Struk**. Pilihan ini diingat.
2. Jika browser meminta izin mengakses perangkat atau jaringan lokal, pilih **Izinkan**.

## TM-U220 lewat USB (khusus Linux)

Pilih **TM-U220 (USB komputer ini)** di kolom Printer Struk. Printer harus sudah terdaftar di CUPS; program mencarinya sendiri
dari alamat `tmbaprn:/...` atau `usb://EPSON/TM-U220...`. Pilihan Thermal Timbangan 1-4 tetap lewat LAN.

## Jika tidak mencetak

- "Perbarui Program Printer" saat mencetak label: jalankan lagi langkah pemasangan di atas. Label memerlukan versi 3
  (huruf besar dan logo, hanya untuk printer thermal); struk baller tetap jalan di versi 1.
- "Program printer tidak aktif": pasang lagi, atau periksa izin jaringan lokal di browser.
- "Printer tidak memberi konfirmasi selesai": periksa kertasnya dulu sebelum mencetak ulang, agar tidak dobel.
- Selama ada masalah, struk tetap bisa dicetak lewat jendela cetak Windows atau Linux.

Alamat printer dan situs yang diizinkan ada di bagian atas `printer-struk.ps1` (Windows) dan `printer_struk.py`
(Linux). Ubah keduanya bersamaan, lalu pasang lagi di tiap komputer.
