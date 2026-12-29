#!/usr/bin/env python3
"""Perantara struk baller: antrean di Firebase -> program ini -> printer Epson TM-U220 lewat LAN.

Dipasang di SATU PC yang menyala 24 jam di jaringan 192.168.40.x. Program hanya membuka koneksi keluar.
Alur status di antreanCetak/<id>: menunggu -> mencetak -> tercetak | gagal   (menunggu -> batal oleh aplikasi)
"""
import argparse
import base64
import getpass
import json
import os
import re
import socket
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime

PRINTER = ["192.168.40.8", "192.168.40.9", "192.168.40.10", "192.168.40.11"]  # Timbangan 1-4
KUNCI_API = "AIzaSyDRYhjdzD6QrPHBTSoyKS7T9DqmON7lkK0"  # kunci web publik, sama dengan di index.html
DB = "https://dashboard-bc1d8-default-rtdb.asia-southeast1.firebasedatabase.app"
AUTH = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword"
TOKEN = "https://securetoken.googleapis.com/v1/token"
BERKAS_AKUN = os.path.expanduser("~/.config/perantara-struk/akun.json")
KEDALUWARSA = 120   # detik; struk yang lebih lama tidak dicetak lagi
SIMPAN = 600        # detik; setelah itu catatan antrean dihapus
DETAK = 30          # detik; tanda bahwa perantara aktif


class Galat(Exception):
    pass


class PrinterGagal(Exception):
    pass


def catat(pesan):
    print(time.strftime("%Y-%m-%d %H:%M:%S ") + pesan, flush=True)


# ----- Printer -----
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
        return {"status": "tercetak"}
    except (PrinterGagal, OSError) as e:
        pesan = "printer tidak memberi konfirmasi selesai" if terkirim else str(e)
        return {"status": "gagal", "pesan": pesan, "mungkinTercetak": terkirim}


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


def struk_valid(kerja, jumlah_printer):
    no, baris = kerja.get("printer"), kerja.get("baris")
    return (
        type(no) is int and 1 <= no <= jumlah_printer
        and isinstance(baris, list) and 1 <= len(baris) <= 500
        and all(baris_valid(r) for r in baris)
    )


# ----- Firebase -----
def kirim_json(url, isi):
    p = urllib.request.Request(url, json.dumps(isi).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(p, timeout=20) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            kode = json.loads(e.read().decode())["error"]["message"]
        except Exception:
            kode = "HTTP %d" % e.code
        raise Galat(kode)


class Firebase:
    def __init__(self, db, token_url, refresh):
        self.db, self.token_url, self.refresh = db, token_url, refresh
        self.token, self.habis = None, 0
        self.kunci = threading.Lock()

    def ambil_token(self):
        with self.kunci:
            if time.time() > self.habis - 300:
                d = kirim_json(self.token_url + "?key=" + KUNCI_API,
                               {"grant_type": "refresh_token", "refresh_token": self.refresh})
                self.token, self.habis = d["id_token"], time.time() + int(d["expires_in"])
            return self.token

    def minta(self, metode, jalur, isi=None, header=None, timeout=20):
        url = "%s/%s.json?auth=%s" % (self.db, jalur, urllib.parse.quote(self.ambil_token()))
        data = None if metode in ("GET", "DELETE") else json.dumps(isi).encode()
        return urllib.request.urlopen(
            urllib.request.Request(url, data, dict(header or {}), method=metode), timeout=timeout)

    def tulis(self, metode, jalur, isi=None):
        with self.minta(metode, jalur, isi) as r:
            r.read()

    def ganti_status(self, jalur, lama, baru):
        """Ubah status hanya jika masih `lama`. False = sudah diubah pihak lain."""
        with self.minta("GET", jalur, header={"X-Firebase-ETag": "true"}) as r:
            if json.loads(r.read().decode()) != lama:
                return False
            etag = r.headers["ETag"]
        try:
            with self.minta("PUT", jalur, baru, {"if-match": etag}) as r:
                r.read()
            return True
        except urllib.error.HTTPError as e:
            if e.code == 412:
                return False
            raise


class Perantara:
    def __init__(self, fb, printer, port):
        self.fb, self.printer, self.port = fb, printer, port
        self.terhubung = threading.Event()

    def laporkan(self, jalur, hasil):
        for coba in range(5):
            try:
                self.fb.tulis("PATCH", jalur, hasil)
                return
            except (OSError, Galat) as e:
                catat("Hasil belum terkirim (%s), dicoba lagi" % ringkas(e))
                time.sleep(2 * (coba + 1))

    def proses(self):
        with self.fb.minta("GET", "antreanCetak") as r:
            antrean = json.loads(r.read().decode()) or {}
            jam = parsedate_to_datetime(r.headers["Date"]).timestamp()  # jam server, bukan jam PC ini
        mulai = time.monotonic()

        def waktu(k):
            w = k.get("waktu") if isinstance(k, dict) else None
            return w / 1000 if type(w) in (int, float) else 0

        for id_, kerja in sorted(antrean.items(), key=lambda x: waktu(x[1])):
            jalur = "antreanCetak/" + urllib.parse.quote(id_, safe="")
            umur = jam + time.monotonic() - mulai - waktu(kerja)
            status = kerja.get("status") if isinstance(kerja, dict) else None
            if umur > SIMPAN:
                self.fb.tulis("DELETE", jalur)
            elif status == "mencetak" and umur > KEDALUWARSA:
                # program sempat mati saat mencetak: jangan dicetak ulang
                self.laporkan(jalur, {"status": "gagal", "pesan": "perantara terhenti saat mencetak", "mungkinTercetak": True})
            elif status == "menunggu":
                if umur > KEDALUWARSA or not struk_valid(kerja, len(self.printer)):
                    if self.fb.ganti_status(jalur + "/status", "menunggu", "batal"):
                        catat("Dilewati (kedaluwarsa atau tidak valid): " + id_)
                elif self.fb.ganti_status(jalur + "/status", "menunggu", "mencetak"):
                    hasil = kirim_struk(self.printer[kerja["printer"] - 1], self.port, kerja["baris"])
                    catat("Timbangan %d, %s: %s %s" % (kerja["printer"], id_, hasil["status"], hasil.get("pesan", "")))
                    self.laporkan(jalur, hasil)

    def detak(self):
        while True:
            if self.terhubung.is_set():
                try:
                    self.fb.tulis("PUT", "perantaraStruk/terlihat", {".sv": "timestamp"})
                except Exception as e:
                    catat("Tanda aktif gagal dikirim: " + ringkas(e))
            time.sleep(DETAK)

    def pantau(self):
        """Aliran Firebase hanya dipakai sebagai pemberitahuan; isi antrean selalu dibaca ulang."""
        with self.fb.minta("GET", "antreanCetak", header={"Accept": "text/event-stream"}, timeout=75) as aliran:
            for mentah in aliran:
                baris = mentah.decode("utf-8", "replace").strip()
                if not baris.startswith("event:"):
                    continue
                jenis = baris[6:].strip()
                if jenis in ("cancel", "auth_revoked"):
                    return
                self.proses()  # put, patch, atau keep-alive (tiap 30 detik)
                if not self.terhubung.is_set():
                    self.terhubung.set()
                    catat("Tersambung, menunggu struk")

    def jalankan(self):
        threading.Thread(target=self.detak, daemon=True).start()
        while True:
            jeda = 1
            try:
                self.pantau()
            except Exception as e:
                catat("Terputus: " + ringkas(e))
                jeda = 5
            self.terhubung.clear()
            time.sleep(jeda)


def ringkas(e):
    # URL permintaan memuat token, jadi hanya jenis galatnya yang dicatat
    if isinstance(e, urllib.error.HTTPError):
        return "akses ditolak server (periksa peran akun dan Security Rules)" if e.code in (401, 403) else "HTTP %d" % e.code
    if isinstance(e, urllib.error.URLError):
        return "tidak ada koneksi (%s)" % e.reason
    return "%s: %s" % (type(e).__name__, e)


# ----- Akun -----
PESAN_LOGIN = {
    "CONFIGURATION_NOT_FOUND": "Authentication belum diaktifkan di Firebase Console.",
    "OPERATION_NOT_ALLOWED": "Login Email/Password belum diaktifkan di Firebase Console.",
    "INVALID_LOGIN_CREDENTIALS": "Email atau password salah.",
    "EMAIL_NOT_FOUND": "Email atau password salah.",
    "INVALID_PASSWORD": "Email atau password salah.",
    "INVALID_EMAIL": "Email tidak valid.",
    "USER_DISABLED": "Akun ini dinonaktifkan.",
}


def login(a):
    print("Login akun perantara (peran: printer)")
    sys.stdout.flush()
    email = input("Email   : ").strip()
    sandi = getpass.getpass("Password: ")
    try:
        d = kirim_json(a.auth_url + "?key=" + KUNCI_API, {"email": email, "password": sandi, "returnSecureToken": True})
        fb = Firebase(a.db, a.token_url, d["refreshToken"])
        with fb.minta("GET", "peran/" + d["localId"]) as r:
            peran = json.loads(r.read().decode())
    except Galat as e:
        kode = str(e).split(" ")[0]
        sys.exit("GAGAL. " + PESAN_LOGIN.get(kode, str(e)))
    except OSError as e:
        sys.exit("GAGAL. " + ringkas(e))
    if peran != "printer":
        sys.exit("GAGAL. Akun ini belum diberi peran 'printer'. Di Realtime Database, isi peran/%s = printer" % d["localId"])
    os.makedirs(os.path.dirname(a.akun), mode=0o700, exist_ok=True)
    fd = os.open(a.akun, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"refresh": d["refreshToken"]}, f)  # password tidak disimpan
    print("Login berhasil.")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--login", action="store_true")
    p.add_argument("--printer", nargs="+", default=PRINTER)
    p.add_argument("--printer-port", type=int, default=9100)
    p.add_argument("--akun", default=BERKAS_AKUN)
    p.add_argument("--db", default=DB)
    p.add_argument("--auth-url", default=AUTH)
    p.add_argument("--token-url", default=TOKEN)
    a = p.parse_args()
    if a.login:
        return login(a)
    try:
        with open(a.akun) as f:
            refresh = json.load(f)["refresh"]
    except (OSError, ValueError, KeyError):
        sys.exit("Belum login. Jalankan pasang.sh lagi.")
    Perantara(Firebase(a.db, a.token_url, refresh), a.printer, a.printer_port).jalankan()


if __name__ == "__main__":
    main()
