"""TalentaLab Konten Platform: menu CLI pembuatan konten carousel."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from rich.console import Console
try:
    from rich.markdown import Markdown
except ImportError:  # pygments belum terpasang: tampilkan teks biasa
    from rich.text import Text as Markdown
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview  # noqa: E402
import jadwal  # noqa: E402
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


def tanya_teks(label, wajib=True, petunjuk=True):
    """Input banyak baris, selesai dengan Enter 2x. Bila tidak wajib, Enter 2x di awal = lewati."""
    if label:
        con.print(f"\n[bold]{label}[/]")
    if petunjuk:
        con.print("[dim]Boleh beberapa baris atau tempel teks panjang. Tekan Enter 2x (dua baris kosong) untuk selesai.[/]")
    elif not wajib:
        con.print("[dim]Enter 2x untuk selesai / lewati.[/]")
    baris, kosong = [], 0
    while True:
        b = con.input("[#C8FF2E]> [/]")
        if not b.strip():
            kosong += 1
            if (baris or not wajib) and kosong >= 2:
                break
            if baris:
                baris.append("")
            continue
        kosong = 0
        baris.append(b)
    return "\n".join(baris).strip()


def slug(teks):
    return re.sub(r"[^a-z0-9]+", "-", teks.lower()).strip("-")


def jalankan_mesin(perintah, sesi_id=None, baca_saja=False):
    with con.status("[#C8FF2E]Berpikir..." if baca_saja else "[#C8FF2E]Menyiapkan...", spinner="dots") as st:
        def on_status(s):
            st.update(f"[#C8FF2E]{s}...")
        return jalankan(perintah, sesi_id, on_status, baca_saja=baca_saja)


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


# ---------- langkah 3: isi konten ----------
LEWAT = "(bebas, sesuaikan sendiri)"
LAINNYA = "Lainnya (tulis sendiri)"
SERAHKAN = "Serahkan ke platform"

PERTANYAAN = [
    dict(k="ide", label="Ide / topik konten", jenis="panjang", wajib=True,
         tanya="Apa ide atau topik kontennya?",
         contoh="mis. 5 tanda anak punya bakat jadi kiper, atau kenapa latihan dasar lebih penting dari taktik"),
    dict(k="tujuan", label="Tujuan", jenis="pilih",
         tanya="Apa tujuan utama konten ini?",
         opsi=["Edukasi (penonton jadi paham sesuatu)", "Inspirasi / motivasi",
               "Engagement (memancing komentar, kuis, relate)", "Mengenalkan TalentaLab / fitur",
               "Pengumuman / informasi"]),
    dict(k="audiens", label="Audiens", jenis="pilih",
         tanya="Konten ini ditujukan ke siapa?",
         opsi=["Pelatih & trainer SSB", "Orang tua pemain", "Pengurus / manajer akademi",
               "Pemain muda", "Umum (pecinta sepak bola)"]),
    dict(k="slide", label="Jumlah slide", jenis="slide",
         tanya="Mau berapa slide? (1-20, atau Enter = otomatis)"),
    dict(k="pesan", label="Pesan utama", jenis="pendek",
         tanya="Satu hal yang HARUS diingat penonton setelah selesai baca?",
         contoh="mis. bakat tanpa data cuma tebakan"),
    dict(k="hook", label="Hook slide pertama", jenis="pilih",
         tanya="Slide pertama mau membuka dengan cara apa?",
         opsi=["Pertanyaan yang bikin penasaran", "Fakta / angka mengejutkan",
               "Masalah yang relate (\"Pernah ngalamin...?\")", "Janji manfaat (\"Setelah ini kamu bisa...\")",
               "Pernyataan berani / kontroversial ringan"]),
    dict(k="alur", label="Alur isi", jenis="pilih",
         tanya="Isi slide disusun seperti apa?",
         opsi=["Daftar tips / poin", "Langkah demi langkah", "Cerita / studi kasus",
               "Mitos vs fakta", "Salah vs benar / sebelum-sesudah", "Kuis / tebak-tebakan"]),
    dict(k="gaya", label="Gaya bahasa", jenis="pilih",
         tanya="Nada bahasanya mau seperti apa?",
         opsi=["Santai & akrab", "Semi-formal (edukatif, tetap ramah)", "Tegas & berwibawa (gaya pelatih)",
               "Lucu / ringan", "Emosional / menyentuh"]),
    dict(k="isi", label="Poin / teks slide", jenis="panjang",
         tanya="Ada poin yang wajib masuk, atau teks slide yang sudah jadi? (tempel di sini)",
         contoh="Teks slide yang sudah jadi akan dipakai apa adanya. Kosongkan kalau mau dibuatkan."),
    dict(k="foto", label="Arahan foto", jenis="pendek",
         tanya="Ada foto tertentu yang wajib dipakai / ditaruh di slide tertentu?",
         contoh="mis. foto1 untuk cover, foto tim di slide terakhir"),
    dict(k="cta", label="Ajakan (CTA)", jenis="pilih",
         tanya="Di akhir, penonton diajak melakukan apa?",
         opsi=["Komentar (jawab pertanyaan / tebakan)", "Simpan (save) untuk nanti",
               "Bagikan ke pelatih / orang tua lain", "Follow untuk seri berikutnya",
               "Cek link di bio / DM"]),
    dict(k="caption", label="Caption", jenis="pilih",
         tanya="Caption-nya mau seperti apa?",
         opsi=["Standar TalentaLab (hook + isi singkat + CTA + +/-25 hashtag)",
               "Pendek & to the point (2-3 kalimat + hashtag)",
               "Panjang / storytelling (cerita + pelajaran + CTA + hashtag)",
               "Sudah punya caption sendiri (tempel)"]),
    dict(k="catatan", label="Catatan tambahan", jenis="panjang",
         tanya="Ada catatan lain? (warna, istilah yang dihindari, referensi, dll.)", contoh=""),
]


def tampil_mesin(pesan):
    con.print(Panel(Markdown(pesan or "-"), title="[bold #C8FF2E]TalentaLab", title_align="left",
                    border_style="#C8FF2E", padding=(1, 2)))


def tanya_satu(q):
    nomor = PERTANYAAN.index(q) + 1
    con.print(f"\n[bold #C8FF2E]{nomor}/{len(PERTANYAAN)}[/] [bold]{q['tanya']}[/]")
    if q.get("contoh"):
        con.print(f"[dim]{q['contoh']}[/]")
    jenis = q["jenis"]
    if jenis == "panjang":
        return tanya_teks("", wajib=q.get("wajib", False), petunjuk=False) or LEWAT
    if jenis == "pendek":
        return Prompt.ask("[dim](Enter = lewati)[/]", default="", show_default=False).strip() or LEWAT
    if jenis == "slide":
        while True:
            j = Prompt.ask("Jumlah slide", default="otomatis").strip().lower()
            if j in ("", "otomatis", "auto"):
                return "otomatis, sesuaikan dengan isi (biasanya 5-8)"
            if j.isdigit() and 1 <= int(j) <= 20:
                return f"{int(j)} slide"
            con.print("[red]Isi angka 1-20, atau Enter untuk otomatis.[/]")
    # pilih
    opsi = q["opsi"] + [LAINNYA, SERAHKAN]
    i = pilih("Pilih nomor", opsi)
    if opsi[i] == SERAHKAN:
        return LEWAT
    if opsi[i] == LAINNYA:
        return Prompt.ask("Tulis jawabanmu").strip() or LEWAT
    if q["k"] == "caption" and i == len(q["opsi"]) - 1:
        return "PAKAI CAPTION INI APA ADANYA:\n" + (tanya_teks("Tempel caption-nya:") or "")
    return q["opsi"][i]


def susun_brief(jawaban, judul_brief):
    baris = [judul_brief]
    for q in PERTANYAAN:
        v = jawaban.get(q["k"], LEWAT)
        baris.append(f"- {q['label']}:" + (f"\n{v}" if "\n" in v else f" {v}"))
    return "\n".join(baris)


def tentukan_ide():
    """Pilihan 2: pertanyaan terpandu, lalu ringkasan bisa diubah sebelum diproses."""
    con.print("[dim]Jawab pertanyaan berikut. Yang tidak penting boleh dilewati, nanti platform yang menyesuaikan.[/]")
    jawaban = {q["k"]: tanya_satu(q) for q in PERTANYAAN}
    while True:
        judul("Ringkasan ide konten")
        t = Table(show_header=False, box=None, padding=(0, 1))
        for n, q in enumerate(PERTANYAAN, 1):
            v = jawaban[q["k"]]
            pendek = v if len(v) <= 90 and "\n" not in v else v.replace("\n", " ")[:87] + "..."
            t.add_row(f"[#C8FF2E]{n}[/]", f"[bold]{q['label']}[/]", f"[dim]{pendek}[/]" if v == LEWAT else pendek)
        con.print(t)
        i = pilih("Lanjut?", ["Proses sekarang", "Ubah salah satu jawaban", "Batal"])
        if i == 0:
            return susun_brief(jawaban, "Brief dari pertanyaan terpandu (jawaban user):")
        if i == 2:
            return None
        n = int(Prompt.ask("Nomor jawaban yang mau diubah",
                           choices=[str(x) for x in range(1, len(PERTANYAAN) + 1)], show_choices=False))
        q = PERTANYAAN[n - 1]
        jawaban[q["k"]] = tanya_satu(q)


def konteks_seri(folder, m, h, seg):
    ref = f", referensi gaya `{seg['referensi']}/`" if seg.get("referensi") else ""
    return (f"Segmen: {seg['nama']} (template `hasil/src/{seg['build']}`{ref}). "
            f"Seri m{m}-d{h:02d} (Minggu {m}, Hari {h}). "
            f"Foto bahan: aset-foto/{folder.name}/ ({jml_gambar(folder)} foto).")


def brainstorming(folder, m, h, seg):
    """Pilihan 1: diskusi bebas sampai user memutuskan. Mengembalikan (brief, sesi_id) atau (None, None)."""
    con.print(Panel(
        "Ngobrol bebas soal ide, inspirasi, sudut pandang, judul, atau apa pun.\n"
        "Ketik [bold #C8FF2E]buat[/] kalau isi konten sudah diputuskan, "
        "atau [bold #C8FF2E]batal[/] untuk kembali.\n"
        "[dim]Setiap pesan diakhiri Enter 2x.[/]",
        title="[bold]Brainstorming", border_style="#C8FF2E"))
    con.print("[dim]Belum ada ide? Langsung Enter 2x, nanti dikasih ide dari foto & kalender konten.[/]")
    pesan = tanya_teks("Apa yang ada di pikiranmu?", wajib=False, petunjuk=False)
    if pesan.strip().lower() == "batal":
        return None, None
    awal = f"""MODE BRAINSTORMING (diskusi ide, BELUM produksi). JANGAN membuat atau mengubah file apa pun dan JANGAN render.
{konteks_seri(folder, m, h, seg)}
Peranmu: partner diskusi ide konten TalentaLab. Boleh membaca BRAND.md, CONTENT-CALENDAR.md, PANDUAN segmen,
contoh seri lama, dan melihat foto bahan untuk mencari ide. Boleh cari inspirasi/fakta di web.
Cara membalas: bahasa Indonesia santai, ringkas (maks +/-15 baris), tanpa heading besar.
Tawarkan ide yang konkret (judul hook + sudut pandang + kenapa cocok untuk audiens), tantang ide yang lemah dengan sopan,
dan akhiri dengan SATU pertanyaan untuk mengerucutkan pilihan.

Pesan pertama user:
\"\"\"
{pesan or "(belum punya ide; tawarkan 3 ide berbeda berdasarkan foto bahan, segmen, dan kalender konten)"}
\"\"\""""
    balas, sid = jalankan_mesin(awal, baca_saja=True)
    tampil_mesin(balas)

    while True:
        pesan = tanya_teks("Kamu:", wajib=True, petunjuk=False)
        perintah = pesan.strip().lower()
        if perintah == "batal":
            return None, None
        if perintah == "buat":
            ringkas, sid = jalankan_mesin(
                "User sudah memutuskan. Simpulkan HASIL AKHIR diskusi ini menjadi BRIEF FINAL siap produksi, "
                "tetap tanpa menulis file. Format poin (isi yang belum dibahas = pilihan terbaikmu, tandai '(usulan)'):\n"
                "- Ide / topik\n- Tujuan\n- Audiens\n- Jumlah slide\n- Pesan utama\n- Hook slide pertama\n"
                "- Gaya bahasa\n- Alur & isi per slide (draf teks singkat tiap slide)\n- Arahan foto\n"
                "- Ajakan (CTA)\n- Arah caption\n"
                "Balas HANYA brief-nya, tanpa kalimat pembuka/penutup.", sid, baca_saja=True)
            judul("Kesimpulan brainstorming")
            tampil_mesin(ringkas)
            i = pilih("Lanjut?", ["Buat konten dari kesimpulan ini", "Lanjut diskusi", "Batal"])
            if i == 0:
                return "Brief hasil brainstorming (disepakati user):\n" + ringkas, sid
            if i == 2:
                return None, None
            continue
        balas, sid = jalankan_mesin(
            f"Lanjut BRAINSTORMING (tetap tanpa membuat/mengubah file). User:\n\"\"\"\n{pesan}\n\"\"\"",
            sid, baca_saja=True)
        tampil_mesin(balas)


def isi_konten(folder, m, h, seg):
    """Langkah 3. Mengembalikan (brief, sesi_id) atau (None, None) bila batal."""
    judul("3/3  Isi konten")
    i = pilih("Mau mulai dari mana?", [
        "Brainstorming  [dim]diskusi bebas cari ide & inspirasi sampai kamu memutuskan[/]",
        "Tentukan ide konten  [dim]jawab pertanyaan terpandu (slide, isi, gaya, caption)[/]",
    ])
    if i == 0:
        return brainstorming(folder, m, h, seg)
    return tentukan_ide(), None


# ---------- tampilan ----------
def tampil_tautan(seri):
    """Tautan preview web. Tanpa pembungkusan baris supaya tetap bisa diklik/disalin utuh."""
    url = preview.tautan(seri)
    if url:
        con.print("[bold]Lihat di browser:[/]")
        con.print(url, style="#C8FF2E", soft_wrap=True, markup=False, highlight=False)
    elif os.name != "nt":
        con.print("[dim]Mau lihat di browser tanpa download? Buka terminal lain: python3 talentalab.py preview[/]")


def tampil_hasil(seri, pesan):
    con.print(Panel(pesan, title="[bold]Selesai", border_style="#C8FF2E"))
    d = EXPORT / seri
    if d.exists():
        t = Table(show_header=False, box=None, padding=(0, 2))
        for f in sorted(d.iterdir()):
            t.add_row("[#C8FF2E]•[/]", f.name)
        con.print(f"Hasil di [bold]hasil/export/{seri}/[/]")
        con.print(t)
        tampil_tautan(seri)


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


def upload_sosmed(seri):
    """Kegagalan di sini tidak menutup menu hasil, supaya bisa langsung dicoba lagi."""
    try:
        jadwal.jadwalkan(seri, EXPORT / seri, sys.modules[__name__])
    except MesinError as e:
        con.print(f"\n[red]✖ {e}[/]")


def jadwalkan_lama():
    daftar = sorted(d.name for d in EXPORT.glob("*") if d.is_dir() and (d / "caption.txt").exists())
    if not daftar:
        con.print("[yellow]Belum ada hasil konten.[/]")
        return
    judul("Jadwalkan konten")
    upload_sosmed(daftar[pilih("Pilih konten", daftar)])


def loop_hasil(seri, seg, sid, data):
    while True:
        i = pilih("Lanjut?", ["Buka folder hasil", "Revisi hasil", "Jadwalkan / upload ke media sosial", "Selesai"])
        if i == 0:
            buka(EXPORT / seri)
        elif i == 2:
            upload_sosmed(seri)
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

    brief, sid = isi_konten(folder, m, h, seg)
    if not brief:
        con.print("[dim]Dibatalkan. Kembali ke menu utama.[/]")
        return

    data = dict(seri=seri, folder=folder.name, segmen=seg, baru=baru, brief=brief, sudah_render=False)
    simpan_sesi(seri, data)
    pesan, sid = jalankan_mesin(perintah_buat(folder, m, h, seg, baru, brief, timpa), sid)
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
        i = pilih("Pilih nomor", ["Buat konten baru", "Revisi konten sebelumnya",
                                      "Jadwalkan / upload ke media sosial", "Keluar"])
        try:
            if i == 0:
                buat_konten()
            elif i == 1:
                revisi_lama()
            elif i == 2:
                jadwalkan_lama()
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
