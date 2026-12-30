@echo off
rem Start GEZEITENKLINGE in WinUAE (F12 = settings / Einstellungen, End+F12 = full screen / Vollbild)
set "EXE=%~dp0tools\winuae\winuae64.exe"
if not exist "%EXE%" set "EXE=%ProgramFiles%\WinUAE\winuae64.exe"
if not exist "%EXE%" (
  echo WinUAE not found. Install it from https://www.winuae.net or put winuae64.exe into tools\winuae
  pause
  exit /b 1
)
start "" "%EXE%" -f "%~dp0tools\spielen.uae" -s "floppy0=%~dp0GEZEITENKLINGE.adf" -s use_gui=no
