@echo off
chcp 65001 >nul
title TalentaLab Galeri Aset
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python studio\galeri.py
echo.
pause
