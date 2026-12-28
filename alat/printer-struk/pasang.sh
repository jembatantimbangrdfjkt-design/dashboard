#!/usr/bin/env bash
# Memasang program printer struk baller di Linux, untuk pengguna yang sedang login (tanpa sudo).
# Pasang: curl -fsSL https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/pasang.sh | bash
# Hapus : tambahkan  -s -- --hapus  setelah kata bash.
set -euo pipefail

SITUS="https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk"
PORT=8124
FOLDER="$HOME/.local/share/struk-baller-rdf"
PROGRAM="$FOLDER/printer_struk.py"
UNIT="$HOME/.config/systemd/user/printer-struk-baller.service"
AUTOSTART="$HOME/.config/autostart/printer-struk-baller.desktop"

gagal() { echo "GAGAL. $1" >&2; exit 1; }

hentikan() {
  if [ -f "$UNIT" ]; then systemctl --user disable --now printer-struk-baller.service >/dev/null 2>&1 || true; fi
  if [ -f "$AUTOSTART" ]; then pkill -f "$PROGRAM" >/dev/null 2>&1 || true; fi
  rm -f "$UNIT" "$AUTOSTART"
}

utama() {
  [ "$(id -u)" -ne 0 ] || gagal "Jalankan tanpa sudo, dengan akun yang dipakai membuka dashboard."

  if [ "${1:-}" = "--hapus" ]; then
    hentikan
    rm -f "$PROGRAM"
    rmdir "$FOLDER" 2>/dev/null || true
    echo "Program printer struk sudah dihapus dari komputer ini."
    return
  fi

  local python sumber baru
  python="$(command -v python3)" || gagal "Python 3 belum ada. Di Ubuntu/Debian: sudo apt install python3"
  mkdir -p "$FOLDER"
  baru="$PROGRAM.baru"
  sumber="$(dirname "${BASH_SOURCE[0]:-/}")/printer_struk.py"
  if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "$sumber" ]; then
    cp "$sumber" "$baru"
  elif command -v curl >/dev/null; then
    curl -fsSL "$SITUS/printer_struk.py" -o "$baru" || gagal "Program tidak bisa diunduh. Periksa internet."
  else
    wget -qO "$baru" "$SITUS/printer_struk.py" || gagal "Program tidak bisa diunduh. Periksa internet."
  fi

  hentikan
  mv "$baru" "$PROGRAM"
  if systemctl --user show-environment >/dev/null 2>&1; then
    mkdir -p "$(dirname "$UNIT")"
    cat > "$UNIT" <<UNIT_AKHIR
[Unit]
Description=Printer struk baller RDF Jakarta

[Service]
ExecStart="$python" "$PROGRAM"
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
UNIT_AKHIR
    systemctl --user daemon-reload
    systemctl --user enable --now printer-struk-baller.service >/dev/null 2>&1 || gagal "Layanan tidak bisa dijalankan."
  else
    mkdir -p "$(dirname "$AUTOSTART")"
    cat > "$AUTOSTART" <<DESKTOP_AKHIR
[Desktop Entry]
Type=Application
Name=Printer Struk Baller
Exec="$python" "$PROGRAM"
NoDisplay=true
DESKTOP_AKHIR
    nohup "$python" "$PROGRAM" >/dev/null 2>&1 </dev/null &
  fi

  for _ in $(seq 20); do
    sleep 0.5
    if "$python" -c "import urllib.request as u; assert b'printer-struk' in u.urlopen('http://localhost:$PORT/status', timeout=2).read()" 2>/dev/null; then
      echo "BERHASIL. Program aktif dan akan berjalan otomatis setiap kali login."
      return
    fi
  done
  gagal "Program tidak menjawab. Mungkin port $PORT dipakai program lain."
}

utama "$@"
