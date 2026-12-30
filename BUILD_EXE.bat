@echo off
setlocal
title IVX // FACEIT READY - BUILD
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo [IVX] Python launcher not found. Install Python 3.10+ first.
  pause
  exit /b 1
)
py -3 -m pip install --upgrade pyinstaller
if errorlevel 1 goto failed
py -3 -m PyInstaller --noconfirm --clean --onedir --windowed --name IVX-FACEIT-READY --add-data "scanner;scanner" app.py
if errorlevel 1 goto failed
echo.
echo Build complete: dist\IVX-FACEIT-READY\
echo Keep the scanner folder beside the executable.
pause
exit /b 0
:failed
echo.
echo [IVX] Build failed. Review the error above.
pause
exit /b 1
