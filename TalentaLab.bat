@echo off
setlocal EnableExtensions
chcp 65001 >nul
title TalentaLab Konten Platform - Setup Perangkat
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set "PATH=%USERPROFILE%\.local\bin;%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%PATH%"

echo ============================================================
echo   TALENTALAB KONTEN PLATFORM - pemeriksaan perangkat
echo ============================================================
echo.

rem ---------- 1. Python ----------
python -c "import sys" >nul 2>&1
if errorlevel 1 (
    echo [..] Python belum ada. Memasang Python 3.12...
    winget install -e --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements
    python -c "import sys" >nul 2>&1
    if errorlevel 1 (
        echo [X] Python gagal dipasang. Pasang manual dari https://www.python.org/downloads/
        echo     centang "Add python.exe to PATH", lalu jalankan file ini lagi.
        goto :gagal
    )
)
echo [OK] Python

rem ---------- 2. Library Python ----------
python -c "import rich, PIL, playwright, numpy, scipy" >nul 2>&1
if errorlevel 1 (
    echo [..] Memasang library pendukung, tunggu sebentar...
    python -m pip install --user --upgrade rich pillow playwright numpy scipy
    python -c "import rich, PIL, playwright, numpy, scipy" >nul 2>&1
    if errorlevel 1 (
        echo [X] Library gagal dipasang. Cek koneksi internet lalu coba lagi.
        goto :gagal
    )
)
echo [OK] Library pendukung

rem ---------- 3. Google Chrome (dipakai untuk render slide) ----------
set CHROME=0
if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" set CHROME=1
if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set CHROME=1
if exist "%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe" set CHROME=1
if "%CHROME%"=="0" (
    echo [..] Google Chrome belum ada. Memasang...
    winget install -e --id Google.Chrome --accept-package-agreements --accept-source-agreements
)
echo [OK] Google Chrome

rem ---------- 4. Git (dibutuhkan mesin konten di Windows) ----------
where git >nul 2>&1
if errorlevel 1 (
    echo [..] Git belum ada. Memasang...
    winget install -e --id Git.Git --accept-package-agreements --accept-source-agreements
    set "PATH=%ProgramFiles%\Git\cmd;%ProgramFiles%\Git\bin;%PATH%"
)
echo [OK] Git

rem ---------- 5. Mesin konten (Claude Code) ----------
where claude >nul 2>&1
if errorlevel 1 (
    echo [..] Mesin konten belum terpasang. Memasang...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://claude.ai/install.ps1 | iex"
    where claude >nul 2>&1
    if errorlevel 1 (
        echo [X] Mesin konten gagal dipasang. Hubungi admin.
        goto :gagal
    )
)
echo [OK] Mesin konten

rem ---------- 6. Wajib login dengan akun sendiri ----------
call :ceklogin
if "%LOGIN%"=="1" goto :sudahlogin

echo.
echo ------------------------------------------------------------
echo   Perangkat ini belum terhubung ke akun Claude.
echo   Kamu harus login dengan AKUN CLAUDE MILIKMU SENDIRI
echo   (butuh langganan Claude Pro/Max) sebelum bisa memakai platform.
echo   Browser akan terbuka. Login, izinkan akses, lalu kembali ke sini.
echo ------------------------------------------------------------
echo.
pause
claude auth login
call :ceklogin
if not "%LOGIN%"=="1" (
    echo.
    echo [X] Login belum berhasil. Platform tidak bisa dipakai sebelum login.
    echo     Jalankan file ini lagi untuk mencoba ulang.
    goto :gagal
)

:sudahlogin
for /f "tokens=2 delims=:," %%A in ('claude auth status 2^>nul ^| findstr /c:"\"email\""') do set "AKUN=%%~A"
set "AKUN=%AKUN:"=%"
echo [OK] Login sebagai:%AKUN%
echo.
echo     (Mau ganti akun? Jalankan:  TalentaLab.bat ganti-akun)
if /i "%~1"=="ganti-akun" (
    claude auth logout
    claude auth login
    call :ceklogin
    if not "%LOGIN%"=="1" goto :gagal
)

echo.
timeout /t 2 >nul
cls
title TalentaLab Konten Platform
python studio\cli.py
echo.
pause
exit /b 0

rem ---------- subrutin ----------
:ceklogin
set LOGIN=0
claude auth status 2>nul | findstr /r /c:"loggedIn.: *true" >nul && set LOGIN=1
exit /b 0

:gagal
echo.
pause
exit /b 1
