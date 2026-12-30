@echo off
setlocal
title IVX // FACEIT READY - BUILD
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (echo Python 3.10+ required. & pause & exit /b 1)
py -3 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 goto failed
py -3 -m PyInstaller --noconfirm --clean --onedir --windowed --name IVX-FACEIT-READY --add-data "scanner;scanner" app.py
if errorlevel 1 goto failed
echo Build complete: dist\IVX-FACEIT-READY\
pause
exit /b 0
:failed
echo Build failed. Review the error above.
pause
exit /b 1
