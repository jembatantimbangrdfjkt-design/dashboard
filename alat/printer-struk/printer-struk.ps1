# Penerus struk baller: dashboard (browser) -> program ini -> printer Epson TM-U220 lewat LAN.
# Hanya bisa diakses dari komputer ini, hanya oleh situs dashboard, dan hanya mengirim teks ke printer di bawah.
param(
  [switch]$Pasang,
  [switch]$Hapus,
  [string[]]$Printer = @('192.168.40.8', '192.168.40.9', '192.168.40.10', '192.168.40.11'), # Timbangan 1-4
  [int]$PrinterPort = 9100,
  [int]$Port = 8124,
  [string[]]$Asal = @('https://jembatantimbangrdfjkt-design.github.io')
)
$ErrorActionPreference = 'Stop'
$folder = Join-Path $env:LOCALAPPDATA 'StrukBallerRDF'
$tujuan = Join-Path $folder 'printer-struk.ps1'
$pintasan = Join-Path ([Environment]::GetFolderPath('Startup')) 'Printer Struk Baller.lnk'

function Stop-Lama {
  Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
    Where-Object { $_.ProcessId -ne $PID -and $_.CommandLine -like "*$tujuan*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
}

if ($Hapus) {
  Stop-Lama
  foreach ($f in $pintasan, $tujuan) { if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f } }
  'Program printer struk sudah dihapus dari komputer ini.'
  return
}
if ($Pasang) {
  Stop-Lama
  New-Item -ItemType Directory -Force $folder | Out-Null
  Copy-Item -LiteralPath $PSCommandPath -Destination $tujuan -Force
  $s = (New-Object -ComObject WScript.Shell).CreateShortcut($pintasan)
  $s.TargetPath = "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
  $s.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$tujuan`""
  $s.WindowStyle = 7
  $s.Save()
  Start-Process -FilePath $pintasan
  foreach ($i in 1..20) {
    Start-Sleep -Milliseconds 500
    try {
      if ((Invoke-RestMethod "http://localhost:$Port/status" -TimeoutSec 2).program -eq 'printer-struk') {
        'BERHASIL. Program aktif dan akan berjalan otomatis setiap kali Windows login.'
        return
      }
    } catch { }
  }
  "GAGAL. Program tidak menjawab. Mungkin port $Port dipakai program lain."
  exit 1
}

# Kirim ke printer. Tidak pernah mengirim ulang sendiri agar struk tidak tercetak dobel.
function Send-Struk([string]$ip, $baris) {
  $c = New-Object Net.Sockets.TcpClient
  $terkirim = $false
  try {
    try { $ok = $c.ConnectAsync($ip, $PrinterPort).Wait(4000) } catch { $ok = $false }
    if (-not $ok) { throw 'printer tidak bisa dihubungi. Periksa printer dan kabel jaringan' }
    $s = $c.GetStream(); $s.ReadTimeout = 4000; $s.WriteTimeout = 8000
    $st = @{}
    foreach ($n in 1..4) {
      try { $s.Write([byte[]](0x10, 4, $n), 0, 3); $st[$n] = $s.ReadByte() } catch { $st[$n] = -1 }
      if ($st[$n] -lt 0) { throw 'printer tidak menjawab. Mungkin sedang dipakai program lain' }
    }
    if (($st[2] -band 0x20) -or ($st[4] -band 0x60)) { throw 'kertas printer habis' }
    if ($st[2] -band 4) { throw 'tutup printer terbuka' }
    if (($st[1] -band 8) -or ($st[2] -band 0x40) -or ($st[3] -band 0x68)) { throw 'printer offline atau error' }

    $b = New-Object Collections.Generic.List[byte]
    $b.AddRange([byte[]](0x1B, 0x40))
    foreach ($r in $baris) {
      $b.AddRange([byte[]](0x1B, 0x61, [int][bool]$r.tengah))
      if ($r.gambar) {                                       # logo label: bitmap 1 bit (printer thermal)
        $g = [Convert]::FromBase64String($r.gambar); $t = $g.Length / $r.lebar
        $b.AddRange([byte[]](0x1D, 0x76, 0x30, 0, $r.lebar, 0, ($t % 256), [Math]::Floor($t / 256)))
        $b.AddRange($g)
        continue
      }
      if ($r.besar) { $b.AddRange([byte[]](0x1D, 0x21, (($r.besar - 1) * 17))) }  # label: 1-8 kali ukuran normal (printer thermal)
      $teks = [string]$r.teks -replace '[^\x20-\x7E]', '?'   # karakter kendali tidak boleh sampai ke printer
      $b.AddRange([Text.Encoding]::ASCII.GetBytes($teks + "`n"))
    }
    $b.AddRange([byte[]](0x1D, 0x56, 66, 0))                 # majukan lalu potong kertas
    $terkirim = $true
    $s.Write($b.ToArray(), 0, $b.Count)
    $s.ReadTimeout = 20000
    $s.Write([byte[]](0x1D, 0x72, 1), 0, 3)                  # dijawab setelah semua baris diproses
    if ($s.ReadByte() -lt 0) { throw 'koneksi terputus sebelum printer selesai' }
    return @{ ok = $true }
  } catch {
    $e = $_.Exception; while ($e.InnerException) { $e = $e.InnerException }
    $pesan = if ($terkirim) { 'printer tidak memberi konfirmasi selesai' } else { $e.Message }
    return @{ ok = $false; pesan = $pesan; mungkinTercetak = $terkirim }
  } finally { $c.Close() }
}

function Test-Baris($r) {
  if (([string]$r.teks).Length -gt 40) { return $false }
  if ($null -ne $r.besar -and ($r.besar -isnot [int] -or $r.besar -lt 1 -or $r.besar -gt 8)) { return $false }
  if ($null -eq $r.gambar) { return $true }
  if ($r.gambar -isnot [string] -or $r.lebar -isnot [int] -or $r.lebar -lt 1 -or $r.lebar -gt 72) { return $false }
  try { $n = [Convert]::FromBase64String($r.gambar).Length } catch { return $false }
  return $n -gt 0 -and $n % $r.lebar -eq 0 -and $n / $r.lebar -le 400
}

function Send-Jawaban($k, [int]$kode, $isi) {
  $d = [Text.Encoding]::UTF8.GetBytes(($isi | ConvertTo-Json -Compress))
  $k.Response.StatusCode = $kode
  $k.Response.ContentType = 'application/json; charset=utf-8'
  $k.Response.ContentLength64 = $d.Length
  $k.Response.OutputStream.Write($d, 0, $d.Length)
}

$l = New-Object Net.HttpListener
$l.Prefixes.Add("http://localhost:$Port/")
$l.Start()
"Printer struk siap di http://localhost:$Port/"
while ($true) {
  $k = $l.GetContext()
  try {
    $q = $k.Request
    $asalnya = $q.Headers['Origin']
    $diizinkan = $asalnya -and ($Asal -ccontains $asalnya)
    if ($diizinkan) {
      $k.Response.Headers['Access-Control-Allow-Origin'] = $asalnya
      $k.Response.Headers['Vary'] = 'Origin'
    }
    $jalur = "$($q.HttpMethod) $($q.Url.AbsolutePath)"
    if ($jalur -eq 'GET /status') { Send-Jawaban $k 200 @{ program = 'printer-struk'; versi = 3 } }
    elseif (-not $diizinkan) { Send-Jawaban $k 403 @{ ok = $false; pesan = 'situs ini tidak diizinkan' } }
    elseif ($jalur -eq 'OPTIONS /cetak') {
      $k.Response.Headers['Access-Control-Allow-Methods'] = 'POST'
      $k.Response.Headers['Access-Control-Allow-Headers'] = 'Content-Type'
      $k.Response.Headers['Access-Control-Allow-Private-Network'] = 'true'
      $k.Response.StatusCode = 204
    }
    elseif ($jalur -eq 'POST /cetak') {
      $data = $null
      if ($q.ContentLength64 -gt 0 -and $q.ContentLength64 -le 65536) {
        $baca = New-Object IO.StreamReader($q.InputStream, [Text.Encoding]::UTF8)
        try { $data = $baca.ReadToEnd() | ConvertFrom-Json } catch { }
      }
      $no = 0
      $baris = @($data.baris)
      if (-not $data -or -not [int]::TryParse([string]$data.printer, [ref]$no) -or $no -lt 1 -or $no -gt $Printer.Count -or
          $baris.Count -lt 1 -or $baris.Count -gt 500 -or @($baris | Where-Object { -not (Test-Baris $_) }).Count) {
        Send-Jawaban $k 400 @{ ok = $false; pesan = 'data struk tidak valid'; mungkinTercetak = $false }
      } else {
        Send-Jawaban $k 200 (Send-Struk $Printer[$no - 1] $baris)
      }
    }
    else { Send-Jawaban $k 404 @{ ok = $false; pesan = 'alamat tidak dikenal' } }
  } catch { "GALAT: $($_.Exception.Message)" }
  finally { try { $k.Response.Close() } catch { } }
}
