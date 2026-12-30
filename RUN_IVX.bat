@echo off
title IVX // FACEIT READY
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 app.py) else (python app.py)
if errorlevel 1 (
 echo.
 echo [IVX] Could not launch. Install Python 3.10+ from https://www.python.org/downloads/
 pause
)
