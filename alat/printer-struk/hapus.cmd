@echo off
setlocal
set "PROGRAM=%~dp0printer-struk.ps1"
if not exist "%PROGRAM%" set "PROGRAM=%LOCALAPPDATA%\StrukBallerRDF\printer-struk.ps1"
if not exist "%PROGRAM%" (
  echo Program printer struk tidak terpasang di komputer ini.
  pause
  exit /b 0
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PROGRAM%" -Hapus
pause
