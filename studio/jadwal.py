"""Jadwalkan / terbitkan hasil konten ke media sosial lewat Tebar (MCP).

Alur: cek sambungan -> pilih akun -> waktu -> caption -> konfirmasi -> upload slide -> buat post.
Pilihan dan konfirmasi terjadi di sini; mesin hanya meneruskan ke Tebar, dan pagar_jadwal.py
menolak post yang berbeda dari yang dikonfirmasi.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.text import Text

from engine import ROOT, SESI, MesinError, _bin, jalankan

URL = "https://api.tebar.app/mcp"
DASHBOARD = "https://publish.tebar.app"
WIB = timezone(timedelta(hours=7), "WIB")
JEDA_MIN = timedelta(minutes=10)  # cadangan waktu untuk upload slide
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

# platform -> (nama, batas karakter caption, batas foto). Sumber: docs.tebar.app/batasan
# YouTube (wajib video) dan Pinterest (1 foto per pin) tidak cocok untuk carousel.
ATURAN = {
    "instagram": ("Instagram", 2200, 20),
    "facebook": ("Facebook Page", 63206, 10),
    "threads": ("Threads", 500, 20),
    "tiktok": ("TikTok", 2200, 35),
    "linkedin": ("LinkedIn", 3000, 20),
    "x": ("X", 280, 4),
    "telegram": ("Telegram", 1024, 10),
    "discord": ("Discord", 2000, 10),
}


# ---------- sambungan ----------
def _mcp(*args):
    flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
    r = subprocess.run([_bin(), "mcp", *args], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=90, creationflags=flags,
                       stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout + r.stderr


def _status():
    """'ok', 'login', 'belum' (belum terdaftar), atau 'gagal' (server tidak terjangkau)."""
    kode, teks = _mcp("get", "tebar")
    if kode != 0:
        return "belum"
    if "Needs authentication" in teks:
        return "login"
    return "ok" if "Connected" in teks else "gagal"


def sambungkan(ui):
    with ui.con.status("[#C8FF2E]Mengecek sambungan Tebar..."):
        st = _status()
        if st == "belum":
            _mcp("add", "--transport", "http", "tebar", URL)
            st = _status()
    if st == "login":
        ui.con.print(Panel(
            "Platform belum tersambung ke [bold]Tebar[/] (layanan jadwal posting).\n"
            "Halaman login akan terbuka di browser. Masuk ke akun Tebar, lalu pilih akses "
            "[bold]baca dan tulis[/].\nCukup sekali per perangkat.",
            title="[bold]Sambungkan media sosial", border_style="#C8FF2E"))
        if not Confirm.ask("Login sekarang?", default=True):
            return False
        cmd = [_bin(), "mcp", "login", "tebar"]
        if os.name != "nt" and sys.platform != "darwin" and not os.environ.get("DISPLAY"):
            cmd.append("--no-browser")
        subprocess.call(cmd, cwd=ROOT)
        st = _status()
    if st != "ok":
        ui.con.print("[red]Tebar belum tersambung.[/] Coba lagi, atau upload manual dari folder hasil.")
        return False
    return True


# ---------- mesin ----------
def _json(teks):
    m = re.search(r"\{.*\}", teks or "", re.S)
    try:
        return json.loads(m.group(0))
    except (AttributeError, ValueError):
        raise MesinError("Jawaban Tebar tidak terbaca. Cek dulu di "
                         f"{DASHBOARD} sebelum mencoba lagi.") from None


def _tanya_tebar(ui, status, perintah, izin, **opsi):
    with ui.con.status(f"[#C8FF2E]{status}..."):
        teks, _ = jalankan(perintah + "\nBalas HANYA satu objek JSON tanpa teks lain.", izin=izin, **opsi)
    data = _json(teks)
    if data.get("error"):
        raise MesinError(f"Tebar menolak: {data['error']}")
    return data


def daftar_akun(ui):
    data = _tanya_tebar(
        ui, "Mengambil daftar akun",
        "Panggil tool Tebar `list_accounts` lalu salin SEMUA akun apa adanya ke format:\n"
        '{"akun":[{"id":"...","platform":"instagram","nama":"username/nama","aktif":true}]}\n'
        "`platform` salah satu: instagram, facebook, threads, tiktok, linkedin, x, telegram, discord, "
        "youtube, pinterest. `aktif` false bila akun kedaluwarsa/nonaktif. "
        'Kalau tool gagal: {"error":"kode dan pesannya"}.',
        ["mcp__tebar__list_accounts"])
    return data.get("akun", [])


def upload(ui, files):
    rel = [f.relative_to(ROOT).as_posix() for f in files]
    data = _tanya_tebar(
        ui, f"Mengupload {len(files)} slide ke Tebar",
        "Upload file berikut ke Tebar: panggil `create_upload_link`, lalu jalankan perintah curl yang "
        "diberikan untuk tiap file. Satu perintah curl per file, diawali `curl`, tanpa loop/variabel/pipa, "
        "path relatif seperti di bawah. Jangan membuat post.\n" + "\n".join(rel) +
        '\nFormat: {"media":{"<path file>":"<id media>"}}. Kalau ada yang gagal: {"error":"penyebabnya"}.',
        ["mcp__tebar__create_upload_link", "Bash(curl *)"])
    media = data.get("media", {})
    ids = [media.get(r) for r in rel]
    if not all(ids) or len(set(ids)) != len(ids):
        raise MesinError("Sebagian slide gagal terupload. Belum ada yang diposting; silakan coba lagi.")
    return ids


def kirim(ui, seri, rencana):
    berkas = SESI / seri / "rencana-post.json"
    berkas.parent.mkdir(parents=True, exist_ok=True)
    berkas.write_text(json.dumps(rencana, indent=2, ensure_ascii=False), encoding="utf-8")
    pagar = f'"{Path(sys.executable).as_posix()}" "{(ROOT / "studio" / "pagar_jadwal.py").as_posix()}"'
    hook = {"hooks": {"PreToolUse": [{"matcher": "mcp__tebar__create_post",
                                      "hooks": [{"type": "command", "command": pagar}]}]}}
    # create_post sengaja tidak ada di izin: hanya pagar_jadwal.py yang bisa meloloskannya
    return _tanya_tebar(
        ui, "Mengirim ke Tebar",
        "User SUDAH mengonfirmasi post ini di menu. Panggil `create_post` SATU kali dengan data persis "
        "berikut (sesuaikan hanya nama/struktur parameter dengan skema tool; teks, id, urutan media, "
        "dan waktu tidak boleh berubah; `scheduled_at` null = jangan diisi). Kalau ditolak karena "
        "struktur, perbaiki strukturnya. Jangan memanggil tool tulis lain.\n"
        f"{json.dumps(rencana, indent=1, ensure_ascii=False)}\n"
        'Format: {"id":"<id post>","status":"<status>"}. Kalau gagal: {"error":"kode dan pesannya"}.',
        ["mcp__tebar__get_platform_rules", "mcp__tebar__get_tiktok_creator_info", "mcp__tebar__get_post"],
        settings=hook, env={"TALENTALAB_RENCANA": str(berkas)})


# ---------- caption ----------
def panjang(teks, platform):
    """Panjang menurut platform; sengaja sedikit dilebihkan untuk emoji."""
    if platform == "threads":
        return sum(len(c.encode("utf-8")) if ord(c) >= 0x2000 else 1 for c in teks)
    if platform == "x":
        return sum(2 if ord(c) >= 0x2000 else 1 for c in teks)
    return len(teks.encode("utf-16-le")) // 2


def pendekkan(teks, platform, batas):
    """Buang hashtag dari belakang, lalu paragraf dari belakang. None bila tetap tidak muat."""
    teks = teks.strip()
    while panjang(teks, platform) > batas:
        baru = re.sub(r"\s*#\w+\s*$", "", teks)
        if baru == teks:
            baru = teks.rpartition("\n\n")[0].strip()
        if not baru:
            return None
        teks = baru
    return teks


def caption_untuk(ui, akun, caption):
    nama, batas, _ = ATURAN[akun["platform"]]
    while panjang(caption, akun["platform"]) > batas:
        ui.con.print(f"\n[yellow]Caption terlalu panjang untuk {nama}[/] "
                     f"({panjang(caption, akun['platform'])} dari maks {batas} karakter).")
        pendek = pendekkan(caption, akun["platform"], batas)
        opsi = ["Tulis versi khusus"]
        if pendek:
            ui.con.print(Panel(Text(pendek), title=f"Versi pendek {nama}", border_style="dim"))
            opsi.insert(0, "Pakai versi pendek di atas")
        if ui.pilih(f"Caption {nama}", opsi) == 0 and pendek:
            return pendek
        caption = ui.tanya_teks(f"Caption {nama} (maks {batas} karakter)")
    return caption


# ---------- pilihan user ----------
def slide_feed(folder):
    """Slide feed berurutan; story 9:16 tidak ikut."""
    hasil = []
    for f in sorted(folder.glob("*.png")):
        with Image.open(f) as im:
            if im.width / im.height >= 0.75:
                hasil.append(f)
    return hasil


def pilih_akun(ui, akun):
    cocok = [a for a in akun if a.get("aktif", True) and a.get("platform") in ATURAN]
    if not cocok:
        ui.con.print(f"[yellow]Belum ada akun yang bisa dipakai untuk carousel.[/] Hubungkan di {DASHBOARD}/accounts")
        return []
    for i, a in enumerate(cocok, 1):
        ui.con.print(f"  [bold #C8FF2E]{i}[/]  {ATURAN[a['platform']][0]}  [dim]{a['nama']}[/]"
                     + ("  [yellow](berbayar, memotong saldo Tebar)[/]" if a["platform"] == "x" else ""))
    while True:
        j = Prompt.ask("\nPilih akun (boleh lebih dari satu, mis. 1,3)")
        nomor = [int(x) for x in re.findall(r"\d+", j)]
        if nomor and all(1 <= n <= len(cocok) for n in nomor):
            return [cocok[n - 1] for n in dict.fromkeys(nomor)]
        ui.con.print("[red]Isi nomor yang ada di daftar.[/]")


def baca_waktu(tanggal, jam, kini):
    """(datetime, None) atau (None, pesan)."""
    try:
        t = datetime.strptime(f"{tanggal.strip()} {jam.strip().replace('.', ':')}", "%d-%m-%Y %H:%M")
    except ValueError:
        return None, "Format salah. Contoh tanggal 25-12-2026, jam 19:00."
    t = t.replace(tzinfo=WIB)
    if t < kini + JEDA_MIN:
        return None, "Waktunya sudah lewat atau terlalu dekat (minimal 10 menit dari sekarang)."
    return t, None


def tampil_waktu(t):
    return f"{HARI[t.weekday()]}, {t:%d-%m-%Y} pukul {t:%H:%M} WIB" if t else "SEKARANG (langsung terbit)"


def pilih_waktu(ui):
    """Mengembalikan datetime, atau None untuk terbit sekarang."""
    if ui.pilih("Kapan diposting?", ["Jadwalkan", "Terbitkan sekarang"]) == 1:
        return None
    while True:
        kini = datetime.now(WIB)
        i = ui.pilih("Tanggal", [f"Hari ini  [dim]{kini:%d-%m-%Y}[/]",
                                 f"Besok  [dim]{kini + timedelta(days=1):%d-%m-%Y}[/]", "Tanggal lain"])
        tgl = Prompt.ask("Tanggal (HH-BB-TTTT, mis. 25-12-2026)") if i == 2 else f"{kini + timedelta(days=i):%d-%m-%Y}"
        t, salah = baca_waktu(tgl, Prompt.ask("Jam (WIB)", default="19:00"), datetime.now(WIB))
        if t:
            return t
        ui.con.print(f"[red]{salah}[/]")


def opsi_tiktok(ui, akun):
    i = ui.pilih(f"TikTok {akun['nama']}: kirim sebagai apa?", [
        "Draf  [dim]masuk ke aplikasi TikTok, kamu selesaikan di sana[/]",
        "Posting langsung, terlihat semua orang"])
    return {"post_mode": "draft"} if i == 0 else {"post_mode": "direct", "privacy_level": "PUBLIC_TO_EVERYONE"}


def susun_rencana(caption, ids, pilihan, waktu):
    """pilihan: [(akun, caption, opsi)]. Hanya perbedaan per akun yang ditulis di target."""
    targets = []
    for akun, teks, opsi in pilihan:
        t = {"account_id": akun["id"]}
        if teks != caption:
            t["content"] = teks
        maks = ATURAN[akun["platform"]][2]
        if len(ids) > maks:
            t["media_ids"] = ids[:maks]
        if opsi:
            t["options"] = opsi
        targets.append(t)
    return {"content": caption, "media_ids": ids, "targets": targets,
            "scheduled_at": waktu.isoformat(timespec="seconds") if waktu else None}


# ---------- alur ----------
def jadwalkan(seri, folder, ui):
    ui.judul(f"Upload ke media sosial: {seri}")
    slide = slide_feed(folder)
    if not slide:
        ui.con.print("[yellow]Tidak ada slide PNG di folder hasil ini.[/]")
        return
    catatan = SESI / seri / "jadwal.json"
    riwayat = json.loads(catatan.read_text(encoding="utf-8")) if catatan.exists() else []
    if riwayat:
        r = riwayat[-1]
        ui.con.print(f"[yellow]Konten ini sudah pernah dikirim[/] ke {', '.join(r['akun'])}: {r['waktu']}.")
        if not Confirm.ask("Tetap kirim lagi?", default=False):
            return
    if not sambungkan(ui):
        return

    akun = pilih_akun(ui, daftar_akun(ui))
    if not akun:
        return
    waktu = pilih_waktu(ui)
    f = folder / "caption.txt"
    caption = f.read_text(encoding="utf-8-sig").strip() if f.exists() else ""
    if not caption:
        caption = ui.tanya_teks("caption.txt belum ada. Tulis caption-nya:")
    pilihan = [(a, caption_untuk(ui, a, caption), opsi_tiktok(ui, a) if a["platform"] == "tiktok" else None)
               for a in akun]

    ui.judul("Cek sebelum dikirim")
    ui.con.print(Panel(Text(caption), title="Caption", border_style="dim"))
    t = Table(show_header=False, box=None, padding=(0, 2))
    for a, teks, opsi in pilihan:
        nama, _, maks = ATURAN[a["platform"]]
        ket = f"{len(slide)} slide" if len(slide) <= maks else f"[yellow]hanya {maks} slide pertama dari {len(slide)}[/]"
        ket += ", caption versi khusus" if teks != caption else ""
        ket += ", sebagai draf" if (opsi or {}).get("post_mode") == "draft" else ""
        t.add_row("[#C8FF2E]•[/]", nama, a["nama"], ket)
    ui.con.print(t)
    ui.con.print(f"  Waktu: [bold]{tampil_waktu(waktu)}[/]")
    if not Confirm.ask("\nKirim sesuai data di atas?", default=False):
        ui.con.print("[dim]Dibatalkan, tidak ada yang dikirim.[/]")
        return

    ids = upload(ui, slide)
    if waktu and waktu <= datetime.now(WIB) + timedelta(minutes=1):
        raise MesinError("Jam yang dipilih terlewat saat upload. Belum ada yang diposting; pilih jam baru.")
    hasil = kirim(ui, seri, susun_rencana(caption, ids, pilihan, waktu))
    if not hasil.get("id"):
        raise MesinError(f"Tebar tidak memberi nomor post. Cek {DASHBOARD} sebelum mencoba lagi.")
    riwayat.append(dict(id=hasil["id"], waktu=tampil_waktu(waktu),
                        akun=[f"{ATURAN[a['platform']][0]} {a['nama']}" for a in akun],
                        dikirim=datetime.now(WIB).isoformat(timespec="seconds")))
    catatan.write_text(json.dumps(riwayat, indent=2, ensure_ascii=False), encoding="utf-8")
    ui.con.print(Panel(
        (f"Terjadwal: [bold]{tampil_waktu(waktu)}[/]" if waktu else "Post sedang diterbitkan.") +
        f"\nUbah, batalkan, atau cek statusnya di {DASHBOARD}",
        title="[bold]Terkirim ke Tebar", border_style="#C8FF2E"))
