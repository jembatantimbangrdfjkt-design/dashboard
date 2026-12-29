#!/usr/bin/env python3
"""Penerus struk baller versi Linux: dashboard (browser) -> program ini -> printer Epson TM-U220 lewat LAN.

Perilakunya sama dengan printer-struk.ps1 (Windows). Hanya bisa diakses dari komputer ini, hanya oleh
situs dashboard, dan hanya mengirim teks ke printer di bawah.
"""
import argparse
import base64
import json
import re
import socket
import struct
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PRINTER = ["192.168.40.8", "192.168.40.9", "192.168.40.10", "192.168.40.11"]  # Timbangan 1-4
ASAL = ["https://jembatantimbangrdfjkt-design.github.io"]
kunci = threading.Lock()  # satu struk pada satu waktu


class PrinterGagal(Exception):
    pass


def kirim_struk(ip, port, baris):
    """Tidak pernah mengirim ulang sendiri agar struk tidak tercetak dobel."""
    terkirim = False
    try:
        try:
            s = socket.create_connection((ip, port), timeout=4)
        except OSError:
            raise PrinterGagal("printer tidak bisa dihubungi. Periksa printer dan kabel jaringan")
        with s:
            st = {}
            for n in range(1, 5):
                try:
                    s.sendall(bytes([0x10, 4, n]))
                    jawab = s.recv(1)
                except OSError:
                    jawab = b""
                if not jawab:
                    raise PrinterGagal("printer tidak menjawab. Mungkin sedang dipakai program lain")
                st[n] = jawab[0]
            if st[2] & 0x20 or st[4] & 0x60:
                raise PrinterGagal("kertas printer habis")
            if st[2] & 4:
                raise PrinterGagal("tutup printer terbuka")
            if st[1] & 8 or st[2] & 0x40 or st[3] & 0x68:
                raise PrinterGagal("printer offline atau error")

            b = bytearray(b"\x1b\x40")
            for r in baris:
                b += bytes([0x1B, 0x61, 1 if r.get("tengah") else 0])
                if "gambar" in r:  # logo label: bitmap 1 bit (printer thermal)
                    g = base64.b64decode(r["gambar"])
                    b += b"\x1d\x76\x30\x00" + struct.pack("<HH", r["lebar"], len(g) // r["lebar"]) + g
                    continue
                if "besar" in r:  # label: 1-8 kali ukuran normal (printer thermal); struk baller tidak memakainya
                    b += bytes([0x1D, 0x21, (r["besar"] - 1) * 17])
                # karakter kendali tidak boleh sampai ke printer
                b += re.sub(r"[^\x20-\x7e]", "?", r["teks"]).encode("ascii") + b"\n"
            b += b"\x1d\x56\x42\x00"  # majukan lalu potong kertas
            s.settimeout(8)
            terkirim = True
            s.sendall(b)
            s.settimeout(20)
            s.sendall(b"\x1d\x72\x01")  # dijawab setelah semua baris diproses
            if not s.recv(1):
                raise PrinterGagal("koneksi terputus")
        return {"ok": True}
    except (PrinterGagal, OSError) as e:
        pesan = "printer tidak memberi konfirmasi selesai" if terkirim else str(e)
        return {"ok": False, "pesan": pesan, "mungkinTercetak": terkirim}


def baris_valid(r):
    if not (isinstance(r, dict) and isinstance(r.get("teks"), str) and len(r["teks"]) <= 40):
        return False
    besar = r.get("besar", 1)
    if type(besar) is not int or not 1 <= besar <= 8:
        return False
    if "gambar" not in r:
        return True
    lebar = r.get("lebar")
    if type(lebar) is not int or not 1 <= lebar <= 72 or not isinstance(r["gambar"], str):
        return False
    try:
        n = len(base64.b64decode(r["gambar"], validate=True))
    except ValueError:
        return False
    return n > 0 and n % lebar == 0 and n // lebar <= 400


def baca_permintaan(isi, jumlah_printer):
    """Kembalikan (nomor printer, baris) atau None jika tidak valid."""
    try:
        data = json.loads(isi)
        no, baris = int(data["printer"]), data["baris"]
        valid = (
            1 <= no <= jumlah_printer
            and isinstance(baris, list)
            and 1 <= len(baris) <= 500
            and all(baris_valid(r) for r in baris)
        )
    except (ValueError, KeyError, TypeError):
        return None
    return (no, baris) if valid else None


class Penerus(BaseHTTPRequestHandler):
    timeout = 10

    def jawab(self, kode, isi=None, tambahan=()):
        d = b"" if isi is None else json.dumps(isi).encode()
        self.send_response(kode)
        if self.asal_diizinkan():
            self.send_header("Access-Control-Allow-Origin", self.headers["Origin"])
            self.send_header("Vary", "Origin")
        for nama, nilai in tambahan:
            self.send_header(nama, nilai)
        if isi is not None:
            self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(d)))
        self.end_headers()
        self.wfile.write(d)

    def asal_diizinkan(self):
        return self.headers.get("Origin") in self.server.asal

    def tolak(self):
        # Host diperiksa agar situs lain tidak bisa menyamar lewat nama domain yang diarahkan ke komputer ini.
        if self.headers.get("Host") != "localhost:%d" % self.server.server_port:
            self.jawab(400, {"ok": False, "pesan": "alamat tidak dikenal"})
            return True
        if self.path != "/status" and not self.asal_diizinkan():
            self.jawab(403, {"ok": False, "pesan": "situs ini tidak diizinkan"})
            return True
        return False

    def do_GET(self):
        if self.tolak():
            return
        if self.path == "/status":
            self.jawab(200, {"program": "printer-struk", "versi": 3})
        else:
            self.jawab(404, {"ok": False, "pesan": "alamat tidak dikenal"})

    def do_OPTIONS(self):
        if self.tolak():
            return
        self.jawab(204, None, [
            ("Access-Control-Allow-Methods", "POST"),
            ("Access-Control-Allow-Headers", "Content-Type"),
            ("Access-Control-Allow-Private-Network", "true"),
        ])

    def do_POST(self):
        try:
            panjang = int(self.headers.get("Content-Length", 0))
        except ValueError:
            panjang = 0
        isi = self.rfile.read(panjang) if 0 < panjang <= 65536 else b""
        if self.tolak():
            return
        if self.path != "/cetak":
            self.jawab(404, {"ok": False, "pesan": "alamat tidak dikenal"})
            return
        permintaan = baca_permintaan(isi, len(self.server.printer))
        if not permintaan:
            self.jawab(400, {"ok": False, "pesan": "data struk tidak valid", "mungkinTercetak": False})
            return
        no, baris = permintaan
        with kunci:
            hasil = kirim_struk(self.server.printer[no - 1], self.server.printer_port, baris)
        self.jawab(200, hasil)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8124)
    p.add_argument("--printer", nargs="+", default=PRINTER)
    p.add_argument("--printer-port", type=int, default=9100)
    p.add_argument("--asal", nargs="+", default=ASAL)
    a = p.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), Penerus)
    server.daemon_threads = True
    server.printer, server.printer_port, server.asal = a.printer, a.printer_port, a.asal
    print("Printer struk siap di http://localhost:%d/" % a.port, flush=True)
    server.serve_forever()
