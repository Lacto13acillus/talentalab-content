#!/usr/bin/env python3
"""TalentaLab Konten Platform - launcher untuk Linux (server/VM) dan Windows.

Cara pakai:
    python3 talentalab.py              # cek perangkat, wajib login, lalu buka menu
    python3 talentalab.py ganti-akun   # logout lalu login dengan akun lain
    python3 talentalab.py status       # cek kesiapan perangkat saja, tanpa membuka menu
    python3 talentalab.py preview      # lihat hasil dari browser (preview-stop untuk mematikan)

Langkah yang dijalankan:
  1. Python >= 3.10
  2. Lingkungan Python khusus platform (.venv) + library pendukung
  3. Browser untuk render slide (Chromium bawaan playwright)
  4. Mesin konten
  5. WAJIB login dengan akun Claude milik pengguna sendiri
  6. Membuka menu platform (studio/cli.py)
"""
import json
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
WIN = os.name == "nt"
VPY = VENV / ("Scripts/python.exe" if WIN else "bin/python")
REQ = ROOT / "requirements.txt"
LIB_IMPORT = "import rich, PIL, playwright, numpy, scipy"
GARIS = "=" * 60


def ok(t):
    print(f"[OK] {t}")


def info(t):
    print(f"[..] {t}")


def gagal(t, kode=1):
    print(f"\n[X] {t}")
    sys.exit(kode)


def jalan(cmd, **kw):
    return subprocess.run(cmd, **kw).returncode == 0


# ---------- 1. Python ----------
def cek_python():
    if sys.version_info < (3, 10):
        gagal("Butuh Python 3.10 atau lebih baru. Di Ubuntu/Debian:\n"
              "    sudo apt install python3 python3-venv python3-pip")
    ok(f"Python {sys.version.split()[0]}")


# ---------- 2. venv + library ----------
def pasang_pip():
    import tempfile
    import urllib.request
    with tempfile.TemporaryDirectory() as tmp:
        skrip = Path(tmp) / "get-pip.py"
        urllib.request.urlretrieve("https://bootstrap.pypa.io/get-pip.py", skrip)
        if not jalan([str(VPY), str(skrip), "-q"]):
            raise RuntimeError("pip gagal dipasang")


def siapkan_venv():
    """Buat .venv lalu jalankan ulang skrip ini dari dalamnya."""
    if Path(sys.prefix).resolve() == VENV.resolve():
        return
    if not VPY.exists():
        info("Menyiapkan lingkungan Python platform (.venv)...")
        try:
            venv.EnvBuilder(with_pip=True, clear=True).create(VENV)
        except (Exception, SystemExit):
            # Ubuntu/Debian tanpa paket python3-venv: buat venv tanpa pip lalu pasang pip sendiri
            info("Komponen pip bawaan tidak ada, memasang pip secara terpisah...")
            shutil.rmtree(VENV, ignore_errors=True)
            try:
                venv.EnvBuilder(with_pip=False, clear=True).create(VENV)
                pasang_pip()
            except (Exception, SystemExit) as e:
                shutil.rmtree(VENV, ignore_errors=True)
                gagal(f"Gagal menyiapkan .venv ({e}).\n"
                      "    Di Ubuntu/Debian pasang dulu:  sudo apt install python3-venv python3-pip")
    os.environ["PYTHONIOENCODING"] = "utf-8"
    args = [str(VPY), str(Path(__file__).resolve()), *sys.argv[1:]]
    if WIN:
        sys.exit(subprocess.call(args))
    os.execv(str(VPY), args)


def cek_library():
    if jalan([sys.executable, "-c", LIB_IMPORT], capture_output=True):
        ok("Library pendukung")
        return
    info("Memasang library pendukung, tunggu sebentar...")
    if not (jalan([sys.executable, "-m", "pip", "install", "--upgrade", "pip", "-q"])
            and jalan([sys.executable, "-m", "pip", "install", "--upgrade", "-r", str(REQ)])
            and jalan([sys.executable, "-c", LIB_IMPORT], capture_output=True)):
        gagal("Library gagal dipasang. Cek koneksi internet lalu coba lagi.")
    ok("Library pendukung")


# ---------- 3. Browser render ----------
def cek_browser():
    tes = ("from playwright.sync_api import sync_playwright\n"
           "with sync_playwright() as p:\n"
           "    p.chromium.launch().close()\n")
    if jalan([sys.executable, "-c", tes], capture_output=True):
        ok("Browser render slide")
        return
    info("Memasang browser untuk render slide...")
    jalan([sys.executable, "-m", "playwright", "install", "chromium"])
    if jalan([sys.executable, "-c", tes], capture_output=True):
        ok("Browser render slide")
        return
    if not WIN:
        info("Browser butuh paket sistem tambahan. Mencoba memasang (butuh sudo)...")
        if shutil.which("sudo"):
            jalan(["sudo", sys.executable, "-m", "playwright", "install-deps", "chromium"])
        elif os.geteuid() == 0:
            jalan([sys.executable, "-m", "playwright", "install-deps", "chromium"])
        if jalan([sys.executable, "-c", tes], capture_output=True):
            ok("Browser render slide")
            return
        gagal("Browser render belum bisa jalan. Minta admin server menjalankan:\n"
              f"    sudo {sys.executable} -m playwright install-deps chromium")
    gagal("Browser render gagal dipasang. Hubungi admin.")


# ---------- 4. Mesin konten ----------
def lokasi_mesin():
    for kandidat in (shutil.which("claude"),
                     Path.home() / ".local" / "bin" / ("claude.exe" if WIN else "claude")):
        if kandidat and Path(kandidat).exists():
            return str(kandidat)
    return None


def cek_mesin():
    os.environ["PATH"] = str(Path.home() / ".local" / "bin") + os.pathsep + os.environ.get("PATH", "")
    if lokasi_mesin():
        ok("Mesin konten")
        return
    info("Mesin konten belum terpasang. Memasang...")
    if WIN:
        jalan(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command",
               "irm https://claude.ai/install.ps1 | iex"])
    else:
        if not shutil.which("curl"):
            gagal("Butuh 'curl'. Pasang dulu:  sudo apt install curl")
        jalan(["bash", "-c", "curl -fsSL https://claude.ai/install.sh | bash"])
    if not lokasi_mesin():
        gagal("Mesin konten gagal dipasang. Hubungi admin.")
    ok("Mesin konten")


# ---------- 5. Login wajib ----------
def status_login():
    try:
        r = subprocess.run([lokasi_mesin(), "auth", "status"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        data = json.loads(r.stdout or "{}")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return False, ""
    return bool(data.get("loggedIn")), data.get("email") or ""


def login():
    print("\n" + "-" * 60)
    print("  Perangkat ini belum terhubung ke akun Claude.")
    print("  Kamu harus login dengan AKUN CLAUDE MILIKMU SENDIRI")
    print("  (butuh langganan Claude Pro/Max) sebelum bisa memakai platform.")
    if not WIN and not os.environ.get("DISPLAY"):
        print("\n  Server ini tidak punya tampilan browser. Sebentar lagi muncul LINK:")
        print("  salin link itu, buka di browser HP/laptop, login & izinkan akses,")
        print("  lalu salin KODE yang muncul dan tempel di sini.")
    else:
        print("  Browser akan terbuka. Login, izinkan akses, lalu kembali ke sini.")
    print("-" * 60)
    input("\nTekan Enter untuk mulai login...")
    subprocess.call([lokasi_mesin(), "auth", "login"])


def wajib_login(ganti_akun=False):
    if ganti_akun:
        subprocess.call([lokasi_mesin(), "auth", "logout"])
    masuk, email = status_login()
    if not masuk:
        login()
        masuk, email = status_login()
    if not masuk:
        gagal("Login belum berhasil. Platform tidak bisa dipakai sebelum login.\n"
              "    Jalankan lagi:  python3 talentalab.py")
    ok(f"Login sebagai: {email or '(akun Claude)'}")
    print("     (Mau ganti akun? Jalankan:  python3 talentalab.py ganti-akun)")


# ---------- folder kerja ----------
FOLDER = {
    "aset-foto": (
        "FOTO BAHAN KONTEN\n"
        "Buat satu subfolder per hari: m<minggu>-h<hari>, contoh: m3-h2 (Minggu 3 Hari 2).\n"
        "Isi dengan foto .jpg / .jpeg / .png / .webp.\n"
        "Contoh: aset-foto/m3-h2/foto1.jpg\n"),
    "referensi": (
        "SCREENSHOT CONTOH KONTEN (gaya yang ingin ditiru)\n"
        "Untuk segmen baru, menu akan membuat subfolder referensi/<nama-segmen>/.\n"
        "Upload screenshot ke subfolder itu, format .jpg / .png / .webp.\n"),
    "hasil/export": (
        "HASIL SLIDE (PNG) + caption.txt\n"
        "Satu subfolder per konten, contoh: hasil/export/m3-d02/\n"
        "Download dari sini lewat SFTP. Jangan menaruh file lain di folder ini.\n"),
}


def siapkan_folder():
    for nama, isi in FOLDER.items():
        d = ROOT / nama
        d.mkdir(parents=True, exist_ok=True)
        baca = d / "BACA-SAYA.txt"
        if not baca.exists():
            baca.write_text(isi, encoding="utf-8")
    ok("Folder kerja (upload/download lewat SFTP):")
    for nama in FOLDER:
        print(f"     {nama:<13} -> {ROOT / nama}")


# ---------- utama ----------
def main():
    arg = sys.argv[1].lower() if len(sys.argv) > 1 else ""
    if arg in ("-h", "--help", "bantuan"):
        print(__doc__)
        return
    if arg in ("preview", "preview-stop"):  # hanya pustaka bawaan: tidak perlu .venv atau login
        sys.path.insert(0, str(ROOT / "studio"))
        import preview
        sys.exit(preview.matikan() if arg == "preview-stop" else preview.nyalakan([a.lower() for a in sys.argv[2:]]))
    print(GARIS + "\n  TALENTALAB KONTEN PLATFORM - pemeriksaan perangkat\n" + GARIS + "\n")
    cek_python()
    siapkan_venv()  # dari sini skrip berjalan di dalam .venv
    cek_library()
    cek_browser()
    cek_mesin()
    wajib_login(ganti_akun=(arg == "ganti-akun"))
    siapkan_folder()
    if arg == "status":
        print("\nPerangkat siap.")
        return
    print()
    os.chdir(ROOT)
    os.environ["PYTHONIOENCODING"] = "utf-8"
    # agar perintah `python` milik mesin konten memakai Python .venv yang sudah lengkap library-nya
    os.environ["VIRTUAL_ENV"] = str(VENV)
    os.environ["PATH"] = str(VPY.parent) + os.pathsep + os.environ["PATH"]
    sys.exit(subprocess.call([sys.executable, str(ROOT / "studio" / "cli.py")]))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nDihentikan.")
