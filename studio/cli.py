"""TalentaLab Konten Platform: menu CLI pembuatan konten carousel."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import ROOT, SESI, MesinError, jalankan  # noqa: E402

NAMA = "TALENTALAB KONTEN PLATFORM"
FOTO = ROOT / "aset-foto"
REF = ROOT / "referensi"
EXPORT = ROOT / "hasil" / "export"
SEGMEN_FILE = ROOT / "studio" / "segmen.json"
POLA = re.compile(r"^m(\d+)-[hd](\d+)$", re.I)
GAMBAR = {".jpg", ".jpeg", ".png", ".webp"}

con = Console()


# ---------- util ----------
def judul(teks):
    con.print()
    con.rule(f"[bold #C8FF2E]{teks}")


def pilih(label, opsi):
    """opsi: list teks. Mengembalikan indeks (0-based)."""
    for i, o in enumerate(opsi, 1):
        con.print(f"  [bold #C8FF2E]{i}[/]  {o}")
    angka = [str(i) for i in range(1, len(opsi) + 1)]
    return int(Prompt.ask(f"\n{label}", choices=angka, show_choices=False)) - 1


def buka(path):
    """Buka folder/file hasil. Di server tanpa layar, cukup tampilkan lokasinya."""
    try:
        if os.name == "nt":
            os.startfile(path)
            return
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
            return
        if os.environ.get("DISPLAY") and shutil.which("xdg-open"):
            subprocess.Popen(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
    except OSError:
        pass
    con.print(f"[bold]Lokasi di server (buka lewat SFTP Termius):[/]\n  [#C8FF2E]{Path(path).resolve()}[/]")


def jml_gambar(folder):
    return sum(1 for f in folder.iterdir() if f.suffix.lower() in GAMBAR) if folder.exists() else 0


def tanya_teks(label):
    con.print(f"\n[bold]{label}[/]")
    con.print("[dim]Boleh beberapa baris atau tempel teks panjang. Tekan Enter 2x (dua baris kosong) untuk selesai.[/]")
    baris, kosong = [], 0
    while True:
        b = con.input("[#C8FF2E]> [/]")
        if not b.strip():
            kosong += 1
            if baris and kosong >= 2:
                break
            if baris:
                baris.append("")
            continue
        kosong = 0
        baris.append(b)
    return "\n".join(baris).strip()


def slug(teks):
    return re.sub(r"[^a-z0-9]+", "-", teks.lower()).strip("-")


def jalankan_mesin(perintah, sesi_id=None):
    with con.status("[#C8FF2E]Menyiapkan...", spinner="dots") as st:
        def on_status(s):
            st.update(f"[#C8FF2E]{s}...")
        return jalankan(perintah, sesi_id, on_status)


def simpan_sesi(seri, data):
    d = SESI / seri
    d.mkdir(parents=True, exist_ok=True)
    (d / "sesi.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def muat_segmen():
    return json.loads(SEGMEN_FILE.read_text(encoding="utf-8"))


# ---------- langkah 1: folder foto ----------
def pilih_folder():
    judul("1/3  Folder foto")
    FOTO.mkdir(exist_ok=True)
    valid, salah = [], []
    for f in sorted(FOTO.iterdir(), key=lambda p: p.name):
        if f.is_dir():
            (valid if POLA.match(f.name) else salah).append(f)
    valid.sort(key=lambda p: tuple(int(x) for x in POLA.match(p.name).groups()))
    for f in salah:
        con.print(f"  [yellow]![/] Folder [bold]{f.name}[/] dilewati: nama harus seperti [bold]m2-h1[/] "
                  "(m = minggu, h = hari).")

    opsi = []
    for f in valid:
        m, h = POLA.match(f.name).groups()
        opsi.append(f"{f.name:<8} Minggu {int(m)} · Hari {int(h)}  [dim]({jml_gambar(f)} foto)[/]")
    opsi.append("[bold]+ Buat folder baru[/]")
    i = pilih("Pilih nomor folder", opsi)
    if i < len(valid):
        folder = valid[i]
    else:
        m = Prompt.ask("Minggu ke berapa?", default="2")
        h = Prompt.ask("Hari ke berapa?")
        if not (m.isdigit() and h.isdigit()):
            con.print("[red]Minggu dan hari harus angka.[/]")
            return pilih_folder()
        folder = FOTO / f"m{int(m)}-h{int(h)}"
        folder.mkdir(exist_ok=True)
        con.print(f"\nFolder [bold]{folder.name}[/] dibuat. Masukkan foto-fotonya ke sana.")
        buka(folder)
        con.input("[dim]Tekan Enter kalau foto sudah dimasukkan...[/]")

    n = jml_gambar(folder)
    if n == 0 and not Confirm.ask(f"[yellow]Folder {folder.name} masih kosong.[/] Lanjut tanpa foto?", default=False):
        return pilih_folder()
    m, h = (int(x) for x in POLA.match(folder.name).groups())
    return folder, m, h


# ---------- langkah 2: referensi segmen ----------
def pilih_segmen():
    judul("2/3  Referensi konten")
    segmen = muat_segmen()
    opsi = [s["nama"] for s in segmen] + ["[bold]+ Segmen baru (pakai referensi sendiri)[/]"]
    i = pilih("Pilih nomor segmen", opsi)
    if i < len(segmen):
        return segmen[i], False

    nama = Prompt.ask("Nama segmen baru (mis. Fakta Kilat)").strip()
    sid = slug(nama)
    if not sid or any(s["id"] == sid for s in segmen):
        con.print("[red]Nama kosong atau sudah dipakai.[/]")
        return pilih_segmen()
    folder = REF / sid
    folder.mkdir(parents=True, exist_ok=True)
    con.print(f"\nFolder [bold]referensi/{sid}[/] dibuat. "
              "Masukkan screenshot contoh konten yang ingin ditiru gayanya.")
    buka(folder)
    while True:
        con.input("[dim]Tekan Enter kalau screenshot sudah dimasukkan...[/]")
        if jml_gambar(folder):
            break
        con.print("[yellow]Folder referensi masih kosong.[/]")
    return dict(id=sid, nama=nama, build=f"build_{sid}.py", konten=f"content_{sid}.py",
                referensi=f"referensi/{sid}"), True


# ---------- perintah untuk mesin ----------
def perintah_buat(folder, m, h, seg, baru, brief, timpa):
    seri, fid = f"m{m}-d{h:02d}", f"m{m}d{h:02d}"
    ref = f"Referensi gaya: folder `{seg['referensi']}/`." if seg.get("referensi") else "Tidak ada folder referensi."
    if baru:
        tpl = (f"Ini SEGMEN BARU \"{seg['nama']}\" (id `{seg['id']}`). Pelajari semua screenshot di "
               f"`{seg['referensi']}/`, lalu buat template baru `hasil/src/{seg['build']}` + "
               f"`hasil/src/{seg['konten']}` yang meniru tata letaknya dalam brand TalentaLab.")
        isi = f"`hasil/src/{seg['konten']}`"
    else:
        tpl = f"Template: `hasil/src/{seg['build']}`, isi teks di `hasil/src/{seg['konten']}`. {ref}"
        isi = f"`hasil/src/{seg['konten']}` (seri `{seri}`)"
    tim = (f"\nCatatan: seri {seri} SUDAH ADA dan user setuju menimpanya." if timpa else "")
    return f"""PRODUKSI LANGSUNG (tanpa tahap persetujuan draf; user tidak mau review).
Segmen: {seg['nama']}. {tpl}
Seri: {seri} (Minggu {m}, Hari {h}). Awalan nama file slide: {fid}-s01-..., {fid}-s02-..., dst.
Folder foto: aset-foto/{folder.name}/ ({jml_gambar(folder)} foto). Lihat fotonya untuk memilih foto per slide.{tim}

Brief dari user:
\"\"\"
{brief}
\"\"\"

Kerjakan sampai selesai tanpa bertanya:
1. Baca PANDUAN segmen, file brand yang relevan, dan contoh seri lama di template segmen ini.
2. Bila brief sudah berisi teks slide/caption jadi, PAKAI teks itu apa adanya (hanya rapikan agar muat).
   Bila brief cuma topik, tulis sendiri isinya.
3. Simpan naskah ke `studio/sesi/{seri}/draf.md` (judul, teks, foto per slide, caption, catatan) sebagai arsip.
4. Masukkan konten ke {isi}, render: `python hasil/src/{seg['build']} {fid}`. Perbaiki semua peringatan teks
   lalu render ulang.
5. Tulis caption ke `hasil/export/{seri}/caption.txt` (dan `sumber.txt` bila ada klaim fakta).
6. Cek visual minimal satu PNG.
7. Balas ringkasan maks 5 baris: jumlah slide, hal yang perlu dicek user."""


def perintah_render(seri, seg, baru):
    fid = seri.replace("-", "")
    if baru:
        buat = (f"Buat template baru `hasil/src/{seg['build']}` dan `hasil/src/{seg['konten']}` "
                f"meniru tata letak `{seg['referensi']}/` dalam brand TalentaLab, lalu masukkan konten draf.")
    else:
        buat = f"Masukkan konten draf ke `hasil/src/{seg['konten']}` (seri `{seri}`)."
    return f"""TAHAP 2 - PRODUKSI. Pakai naskah `studio/sesi/{seri}/draf.md`.
1. {buat}
2. Render: `python hasil/src/{seg['build']} {fid}`. Perbaiki semua peringatan teks lalu render ulang.
3. Tulis caption dari draf ke `hasil/export/{seri}/caption.txt` (dan `sumber.txt` bila ada klaim fakta).
4. Cek visual minimal satu PNG.
5. Balas ringkasan maks 5 baris: jumlah slide, hal yang perlu dicek user."""


def perintah_revisi(seri, seg, catatan, sudah_render):
    if not sudah_render:
        return (f"REVISI DRAF dari user:\n\"\"\"\n{catatan}\n\"\"\"\n"
                f"Perbarui `studio/sesi/{seri}/draf.md` saja. Belum render. Balas satu kalimat.")
    fid = seri.replace("-", "")
    return (f"REVISI HASIL seri {seri} (segmen {seg['nama']}, template `hasil/src/{seg['build']}`) dari user:\n"
            f"\"\"\"\n{catatan}\n\"\"\"\n"
            f"Terapkan ke konten, perbarui `studio/sesi/{seri}/draf.md` agar sama, render ulang "
            f"(`python hasil/src/{seg['build']} {fid}`), perbarui caption.txt bila perlu. "
            "Balas ringkasan maks 5 baris.")


# ---------- tampilan ----------
def tampil_hasil(seri, pesan):
    con.print(Panel(pesan, title="[bold]Selesai", border_style="#C8FF2E"))
    d = EXPORT / seri
    if d.exists():
        t = Table(show_header=False, box=None, padding=(0, 2))
        for f in sorted(d.iterdir()):
            t.add_row("[#C8FF2E]•[/]", f.name)
        con.print(f"Hasil di [bold]hasil/export/{seri}/[/]")
        con.print(t)


# ---------- alur ----------
def selesai_produksi(seri, seg, baru, pesan, sid, data):
    data.update(sesi_id=sid, sudah_render=True)
    simpan_sesi(seri, data)
    if baru:
        segmen = muat_segmen()
        segmen.append(seg)
        SEGMEN_FILE.write_text(json.dumps(segmen, indent=2, ensure_ascii=False), encoding="utf-8")
        con.print(f"[#C8FF2E]Segmen \"{seg['nama']}\" disimpan dan akan muncul di menu berikutnya.[/]")
    tampil_hasil(seri, pesan)


def loop_hasil(seri, seg, sid, data):
    while True:
        i = pilih("Lanjut?", ["Buka folder hasil", "Revisi hasil", "Selesai"])
        if i == 0:
            buka(EXPORT / seri)
        elif i == 1:
            catatan = tanya_teks("Apa yang mau diubah?")
            pesan, sid = jalankan_mesin(perintah_revisi(seri, seg, catatan, True), sid)
            data["sesi_id"] = sid
            simpan_sesi(seri, data)
            tampil_hasil(seri, pesan)
        else:
            return


def buat_konten():
    folder, m, h = pilih_folder()
    seg, baru = pilih_segmen()
    seri = f"m{m}-d{h:02d}"
    timpa = (EXPORT / seri).exists()
    if timpa and not Confirm.ask(f"[yellow]Konten {seri} sudah ada.[/] Timpa dengan konten baru?", default=False):
        return

    judul("3/3  Isi konten")
    brief = tanya_teks("Ceritakan konten yang mau dibuat (topik, jumlah slide, pesan utama, gaya):")

    data = dict(seri=seri, folder=folder.name, segmen=seg, baru=baru, brief=brief, sudah_render=False)
    simpan_sesi(seri, data)
    pesan, sid = jalankan_mesin(perintah_buat(folder, m, h, seg, baru, brief, timpa))
    selesai_produksi(seri, seg, baru, pesan, sid, data)
    loop_hasil(seri, seg, sid, data)


def revisi_lama():
    daftar = sorted(p.parent.name for p in SESI.glob("*/sesi.json"))
    if not daftar:
        con.print("[yellow]Belum ada konten yang dibuat lewat platform ini.[/]")
        return
    judul("Revisi konten")
    seri = daftar[pilih("Pilih konten", daftar)]
    data = json.loads((SESI / seri / "sesi.json").read_text(encoding="utf-8"))
    seg, sid = data["segmen"], data.get("sesi_id")
    if not data.get("sudah_render"):
        # konten lama yang belum sempat dibuat: langsung produksi dari naskah yang ada
        pesan, sid = jalankan_mesin(perintah_render(seri, seg, data.get("baru", False)), sid)
        selesai_produksi(seri, seg, data.get("baru", False), pesan, sid, data)
    loop_hasil(seri, seg, sid, data)


def main():
    if os.name == "nt":
        os.system(f"title {NAMA.title()}")
    con.print(Panel.fit(f"[bold #C8FF2E]{NAMA}[/]\n[dim]Pembuat konten carousel TalentaLab[/]",
                        border_style="#C8FF2E", padding=(1, 4)))
    while True:
        judul("Menu utama")
        i = pilih("Pilih nomor", ["Buat konten baru", "Revisi konten sebelumnya", "Keluar"])
        try:
            if i == 0:
                buat_konten()
            elif i == 1:
                revisi_lama()
            else:
                break
        except MesinError as e:
            con.print(f"\n[red]✖ {e}[/]")
    con.print("[dim]Sampai jumpa![/]")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        con.print("\n[dim]Dihentikan.[/]")
