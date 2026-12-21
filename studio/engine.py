"""Penghubung ke mesin produksi konten.

Mesin dijalankan tanpa tampilan; semua keluarannya dicatat ke studio/sesi/mesin.log (untuk admin)
dan hanya status ramah yang diteruskan ke layar pengguna.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = ROOT / "studio"
SESI = STUDIO / "sesi"
LOG = SESI / "mesin.log"
PANDUAN = STUDIO / "PANDUAN.md"

IZIN = [
    "Read", "Write", "Edit", "Glob", "Grep", "WebSearch", "WebFetch", "Skill",
    "Bash(python *)", "Bash(python3 *)", "Bash(py *)", "Bash(ls *)", "Bash(mkdir *)", "Bash(cp *)", "Bash(mv *)",
]

_MEREK = re.compile(r"claude[\s-]*code|claude|anthropic", re.I)


IZIN_BACA = ["Read", "Glob", "Grep", "WebSearch", "WebFetch"]
LARANG_TULIS = ["Write", "Edit", "NotebookEdit", "Bash", "PowerShell"]


class MesinError(Exception):
    pass


def bersihkan(teks):
    """Jaring pengaman: buang nama mesin dari teks yang tampil ke pengguna."""
    return _MEREK.sub("TalentaLab", teks or "").strip()


_CATATAN_PERANGKAT = (
    "\n\n## Perangkat ini\n"
    f"- Sistem: {'Windows' if os.name == 'nt' else 'Linux/Unix'}. Jalankan skrip render dengan "
    "`python hasil/src/<build>.py <filter>` (perintah `python` sudah mengarah ke Python platform).\n"
)


def _bin():
    nama = "claude.exe" if os.name == "nt" else "claude"
    exe = shutil.which("claude") or str(Path.home() / ".local" / "bin" / nama)
    if not Path(exe).exists() and not shutil.which(exe):
        raise MesinError("Komponen inti platform belum terpasang di komputer ini. Hubungi admin.")
    return exe


def _status(nama, inp):
    path = inp.get("file_path") or inp.get("path") or ""
    base = Path(path).name if path else ""
    if nama == "Read":
        if base.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            return f"Melihat gambar {base}"
        return f"Membaca {base}" if base else "Membaca berkas"
    if nama in ("Write", "Edit"):
        if base == "draf.md":
            return "Menulis draf konten"
        if base == "caption.txt":
            return "Menulis caption"
        return f"Menyusun {base}" if base else "Menyusun konten"
    if nama in ("Glob", "Grep"):
        return "Mencari berkas"
    if nama in ("WebSearch", "WebFetch"):
        return "Mengecek sumber fakta"
    if nama in ("Bash", "PowerShell"):
        cmd = inp.get("command", "")
        if "build" in cmd:
            return "Merender slide (bisa 1-2 menit)"
        return "Memproses berkas"
    return "Memproses"


def jalankan(perintah, sesi_id=None, on_status=None, baca_saja=False, izin=None, settings=None, env=None):
    """Kirim perintah ke mesin. Mengembalikan (pesan_ringkasan, sesi_id).
    baca_saja=True (brainstorming): mesin hanya boleh membaca/mencari, tidak bisa menulis atau render.
    izin (jadwal posting): ganti daftar izin dengan ini saja, tanpa panduan konten."""
    SESI.mkdir(parents=True, exist_ok=True)
    cmd = [_bin(), "-p", "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits",
           "--append-system-prompt", PANDUAN.read_text(encoding="utf-8") + _CATATAN_PERANGKAT,
           "--allowedTools", *(IZIN_BACA if baca_saja else IZIN)]
    if baca_saja:
        cmd[cmd.index("acceptEdits")] = "default"
        cmd += ["--disallowedTools", *LARANG_TULIS]
    if izin is not None:
        cmd = [_bin(), "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "default",
               "--allowedTools", *izin, "--disallowedTools", "Write", "Edit", "NotebookEdit", "PowerShell"]
    if settings:
        cmd += ["--settings", json.dumps(settings)]
    if sesi_id:
        cmd[2:2] = ["--resume", sesi_id]

    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} sesi={sesi_id or 'baru'} =====\n")
        log.write(perintah + "\n-----\n")
        log.flush()
        proc = subprocess.Popen(cmd, cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=log, text=True, encoding="utf-8", errors="replace",
                                creationflags=flags, env={**os.environ, **(env or {})})
        proc.stdin.write(perintah)
        proc.stdin.close()

        hasil, galat, sid = None, False, sesi_id
        for baris in proc.stdout:
            log.write(baris)
            try:
                ev = json.loads(baris)
            except ValueError:
                continue
            sid = ev.get("session_id") or sid
            if ev.get("type") == "assistant" and on_status:
                for blok in ev.get("message", {}).get("content", []):
                    if blok.get("type") == "tool_use":
                        on_status(_status(blok.get("name", ""), blok.get("input") or {}))
            elif ev.get("type") == "result":
                hasil = ev.get("result", "")
                galat = ev.get("is_error", False) or ev.get("subtype") != "success"
        proc.wait()

    if hasil is None or galat:
        raise MesinError("Mesin konten gagal menyelesaikan tugas. Coba lagi sebentar lagi; "
                         "kalau tetap gagal, kirim file studio/sesi/mesin.log ke admin.")
    return bersihkan(hasil), sid
