@echo off
setlocal
title IVX // FACEIT READY
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (echo Install Python 3.10+ from https://www.python.org/downloads/ & pause & exit /b 1)
py -3 -m pip install -r requirements.txt
if errorlevel 1 (echo Dependency installation failed. & pause & exit /b 1)
py -3 app.py
if errorlevel 1 pause
