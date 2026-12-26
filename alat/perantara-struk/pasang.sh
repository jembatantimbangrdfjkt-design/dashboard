#!/usr/bin/env bash
# Memasang perantara struk baller di SATU PC Linux yang menyala 24 jam (tanpa sudo).
# Pasang: bash pasang.sh        Hapus: bash pasang.sh --hapus
set -euo pipefail

SITUS="https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/perantara-struk"
FOLDER="$HOME/.local/share/perantara-struk"
PROGRAM="$FOLDER/perantara_struk.py"
NAMA="perantara-struk.service"
UNIT="$HOME/.config/systemd/user/$NAMA"

gagal() { echo "GAGAL. $1" >&2; exit 1; }

utama() {
  [ "$(id -u)" -ne 0 ] || gagal "Jalankan tanpa sudo."
  # Lewat SSH variabel ini kadang kosong
  export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
  systemctl --user show-environment >/dev/null 2>&1 || gagal "systemd pengguna tidak tersedia di PC ini."

  if [ "${1:-}" = "--hapus" ]; then
    systemctl --user disable --now "$NAMA" >/dev/null 2>&1 || true
    rm -f "$UNIT" "$PROGRAM" "$HOME/.config/perantara-struk/akun.json"
    rmdir "$FOLDER" "$HOME/.config/perantara-struk" 2>/dev/null || true
    systemctl --user daemon-reload
    echo "Perantara struk sudah dihapus dari PC ini."
    return
  fi

  local python sumber
  python="$(command -v python3)" || gagal "Python 3 belum ada. Di Ubuntu/Debian: sudo apt install python3"
  "$python" -c 'import sys; sys.exit(sys.version_info < (3, 6))' || gagal "Python minimal versi 3.6."
  mkdir -p "$FOLDER" "$(dirname "$UNIT")"
  sumber="$(dirname "${BASH_SOURCE[0]:-/}")/perantara_struk.py"
  if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "$sumber" ]; then
    cp "$sumber" "$PROGRAM.baru"
  elif command -v curl >/dev/null; then
    curl -fsSL "$SITUS/perantara_struk.py" -o "$PROGRAM.baru" || gagal "Program tidak bisa diunduh. Periksa internet."
  else
    wget -qO "$PROGRAM.baru" "$SITUS/perantara_struk.py" || gagal "Program tidak bisa diunduh. Periksa internet."
  fi
  mv "$PROGRAM.baru" "$PROGRAM"

  # /dev/tty: tetap bisa mengetik walau skrip dijalankan lewat curl | bash
  "$python" "$PROGRAM" --login </dev/tty || exit 1

  cat > "$UNIT" <<UNIT_AKHIR
[Unit]
Description=Perantara struk baller RDF Jakarta

[Service]
ExecStart="$python" "$PROGRAM"
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
UNIT_AKHIR
  systemctl --user daemon-reload
  systemctl --user enable "$NAMA" >/dev/null 2>&1
  systemctl --user restart "$NAMA"

  local ip
  for ip in 192.168.40.8 192.168.40.9 192.168.40.10 192.168.40.11; do
    if timeout 3 bash -c "</dev/tcp/$ip/9100" 2>/dev/null; then echo "Printer $ip: terjangkau"; else echo "Printer $ip: TIDAK terjangkau"; fi
  done
  sleep 3
  systemctl --user is-active --quiet "$NAMA" || gagal "Layanan berhenti. Lihat: journalctl --user -u $NAMA"

  # Agar tetap berjalan setelah PC restart walau belum ada yang login
  if loginctl enable-linger "$(id -un)" >/dev/null 2>&1; then
    echo "BERHASIL. Perantara aktif dan otomatis menyala bersama PC."
  else
    echo "Perantara aktif. Satu langkah lagi agar otomatis menyala saat PC restart, jalankan:"
    echo "  sudo loginctl enable-linger $(id -un)"
  fi
}

utama "$@"
