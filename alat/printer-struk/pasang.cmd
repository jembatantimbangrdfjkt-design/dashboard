@echo off
rem Cukup file ini saja: programnya diunduh dari situs dashboard jika tidak ada di folder yang sama.
setlocal
set "PROGRAM=%~dp0printer-struk.ps1"
set "UNDUH="
if not exist "%PROGRAM%" set "UNDUH=1"
if defined UNDUH set "PROGRAM=%TEMP%\printer-struk.ps1"
if defined UNDUH powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; [Net.ServicePointManager]::SecurityProtocol='Tls12'; Invoke-WebRequest -UseBasicParsing 'https://jembatantimbangrdfjkt-design.github.io/dashboard/alat/printer-struk/printer-struk.ps1' -OutFile $env:PROGRAM"
if errorlevel 1 (
  echo GAGAL. Program tidak bisa diunduh. Periksa internet.
  pause
  exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PROGRAM%" -Pasang
pause
