"""Galeri web untuk melihat hasil konten langsung dari browser, tanpa memindahkan file dari server.

Dijalankan lewat launcher:
    python3 talentalab.py preview [port] [lokal]   # nyalakan di latar belakang
    python3 talentalab.py preview-stop             # matikan

Hanya membaca hasil/export, aset-foto, dan referensi*, dan selalu meminta kode akses.
"""
import hmac
import html
import io
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import zipfile
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, unquote, urlsplit

import galeri

ROOT = Path(__file__).resolve().parent.parent
EXPORT = ROOT / "hasil" / "export"
SESI = ROOT / "studio" / "sesi"
CATATAN = SESI / "preview.json"
LOG = SESI / "preview.log"
PORT = 8080
GAMBAR = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
TEKS = {".txt": "text/plain; charset=utf-8"}
KUE = "talentalab_preview"


# ---------- data hasil ----------
def daftar_file(d):
    return sorted((f for f in d.iterdir() if f.is_file() and not f.is_symlink()
                   and f.suffix.lower() in {**GAMBAR, **TEKS}), key=lambda f: f.name)


def daftar_seri():
    """{nama: [file]} untuk folder yang punya gambar, terbaru lebih dulu."""
    if not EXPORT.exists():
        return {}
    isi = {d.name: daftar_file(d) for d in EXPORT.iterdir() if d.is_dir() and not d.is_symlink()}
    isi = {n: f for n, f in isi.items() if gambar(f)}
    return dict(sorted(isi.items(), key=lambda x: max(f.stat().st_mtime for f in x[1]), reverse=True))


def gambar(files):
    return [f for f in files if f.suffix.lower() in GAMBAR]


def versi(files):
    return "-".join(f"{f.name}:{f.stat().st_mtime_ns}" for f in files)


def nama_seri(s):
    m = re.fullmatch(r"m(\d+)-d(\d+)", s)
    return f"Minggu {int(m[1])} · Hari {int(m[2])}" if m else s


# ---------- tampilan ----------
GAYA = """*{box-sizing:border-box;margin:0}body{background:#0f1216;color:#eef0f2;font:16px/1.55 system-ui,'Segoe UI',Roboto,sans-serif}
a{color:inherit;text-decoration:none}header{padding:16px 20px;border-bottom:1px solid #262c35;display:flex;gap:14px;align-items:center}
header nav{display:flex;flex-wrap:wrap;gap:6px 18px;margin-left:auto}header nav a{text-decoration:underline;text-underline-offset:3px}header b{color:#C8FF2E;letter-spacing:.04em}main{max-width:1080px;margin:auto;padding:24px 20px 60px}h1{font-size:24px;margin-bottom:4px}
.r{color:#9aa4b0;font-size:14px}.k{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:18px;margin-top:20px}
.k img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:10px;display:block;margin-bottom:8px;background:#1c222b}
.t{display:inline-block;background:#C8FF2E;color:#0f1216;border:0;border-radius:8px;padding:10px 16px;font:600 15px/1.3 inherit;font-family:inherit;cursor:pointer}
.t.s{background:#262c35;color:#eef0f2}.d{display:grid;grid-template-columns:minmax(0,480px) minmax(0,1fr);gap:32px;margin-top:20px;align-items:start}
.g{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;border-radius:12px;background:#1c222b}.g img{flex:0 0 100%;width:100%;scroll-snap-align:center;object-fit:contain}
.n{display:flex;justify-content:space-between;align-items:center;margin:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;background:#171c23;border-radius:10px;padding:16px;margin:10px 0 24px}
h2{font-size:17px}.b{display:flex;justify-content:space-between;align-items:center;gap:10px}input{font:inherit;padding:10px;border-radius:8px;border:1px solid #3a424d;background:#171c23;color:#fff;width:100%;margin:14px 0}
@media(max-width:760px){.d{grid-template-columns:minmax(0,1fr)}}"""

SEGAR = """const V=%s;setInterval(async()=>{try{const r=await fetch(%s);if(r.ok&&await r.text()!==V)location.reload()}catch(e){}},5000);"""

JS_SERI = """const g=document.querySelector('.g'),n=document.querySelector('#no'),j=g.children.length;
const ke=()=>Math.round(g.scrollLeft/g.clientWidth);const geser=a=>g.scrollTo({left:(ke()+a)*g.clientWidth,behavior:'smooth'});
g.onscroll=()=>n.textContent=(ke()+1)+' / '+j;document.querySelector('#kiri').onclick=()=>geser(-1);document.querySelector('#kanan').onclick=()=>geser(1);
onkeydown=e=>{if(e.key=='ArrowLeft')geser(-1);if(e.key=='ArrowRight')geser(1)};
document.querySelectorAll('[data-salin]').forEach(b=>b.onclick=async()=>{const p=document.getElementById(b.dataset.salin);let ok=true;
try{await navigator.clipboard.writeText(p.textContent)}catch(e){const a=document.createElement('textarea');a.value=p.textContent;document.body.append(a);a.select();ok=document.execCommand('copy');a.remove()}
b.textContent=ok?'Tersalin':'Gagal, salin manual';setTimeout(()=>b.textContent='Salin',1800)});"""


def js(teks):
    return json.dumps(teks).replace("<", "\\u003c")


MENU = "<nav><a href='/'>Hasil konten</a><a href='/aset'>Aset foto</a><a href='/aset#referensi'>Referensi</a></nav>"
HAL_ASET = galeri.HALAMAN.replace("<!--menu-->", '<a class="menu" href="/">Hasil konten</a>')


def halaman(judul, isi, skrip="", menu=True):
    return (f"<!doctype html><html lang=id><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(judul)}</title><style>{GAYA}</style><header><a href='/'><b>TALENTALAB</b> Preview</a>{MENU if menu else ''}</header>"
            f"<main>{isi}</main><script>{skrip}</script></html>")


def alamat_file(seri, f):
    return f"/file/{quote(seri)}/{quote(f.name)}?v={f.stat().st_mtime_ns}"


def hal_utama():
    semua = daftar_seri()
    kartu = "".join(
        f"<a href='/seri/{quote(s)}'><img loading=lazy alt='' src='{alamat_file(s, gambar(f)[0])}'>"
        f"<b>{html.escape(nama_seri(s))}</b><div class=r>{html.escape(s)} · {len(gambar(f))} gambar</div></a>"
        for s, f in semua.items())
    isi = "<h1>Hasil konten</h1><p class=r>Terbaru di atas. Halaman ini diperbarui sendiri.</p>"
    isi += f"<div class=k>{kartu}</div>" if kartu else "<p style='margin-top:20px'>Belum ada hasil. Buat konten dulu lewat menu platform.</p>"
    return halaman("TalentaLab Preview", isi, SEGAR % (js(versi_semua()), js("/versi")))


def versi_semua():
    return "|".join(f"{s}={versi(f)}" for s, f in daftar_seri().items())


def hal_seri(seri, files):
    slide = "".join(f"<img alt='{html.escape(f.stem, quote=True)}' src='{alamat_file(seri, f)}'>" for f in gambar(files))
    teks = "".join(
        f"<div class=b><h2>{html.escape(f.name)}</h2><button class='t s' data-salin=t{i}>Salin</button></div>"
        f"<pre id=t{i}>{html.escape(f.read_text(encoding='utf-8', errors='replace'))}</pre>"
        for i, f in enumerate(files) if f.suffix.lower() in TEKS)
    isi = (f"<div class=b><div><h1>{html.escape(nama_seri(seri))}</h1><p class=r>{html.escape(seri)}</p></div>"
           f"<a class=t href='/zip/{quote(seri)}'>Unduh semua</a></div><div class=d><div><div class=g>{slide}</div>"
           f"<div class=n><button class='t s' id=kiri aria-label=Sebelumnya>&larr;</button><span id=no>1 / {len(gambar(files))}</span>"
           f"<button class='t s' id=kanan aria-label=Berikutnya>&rarr;</button></div></div><div>{teks}</div></div>")
    return halaman(nama_seri(seri), isi, JS_SERI + SEGAR % (js(versi(files)), js(f"/versi/{quote(seri)}")))


def hal_masuk(salah):
    pesan = "<p style='color:#ff8d8d'>Kode salah.</p>" if salah else ""
    return halaman("Masuk", "<form style='max-width:360px;margin:auto' action='/'><h1>Masukkan kode akses</h1>"
                   "<p class=r>Kode tampil di terminal saat preview dinyalakan.</p>"
                   f"<input name=kode type=password autofocus aria-label='Kode akses'>{pesan}<button class=t>Masuk</button></form>", menu=False)


# ---------- server ----------
class Penangan(BaseHTTPRequestHandler):
    kode = ""
    timeout = 30
    server_version, sys_version = "TalentaLab", ""

    def log_message(self, *a):  # URL bisa memuat kode akses, jadi tidak dicatat
        pass

    def kirim(self, isi, tipe="text/html; charset=utf-8", status=200, **kepala):
        data = isi.encode("utf-8") if isinstance(isi, str) else isi
        self.send_response(status)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", kepala.pop("cache", "no-store"))
        for k, v in kepala.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        self.wfile.write(data)

    def cocok(self, teks):
        return hmac.compare_digest((teks or "").encode(), self.kode.encode())

    def punya_akses(self):
        try:
            kue = SimpleCookie(self.headers.get("Cookie", "")).get(KUE)
        except CookieError:
            return False
        return bool(kue) and self.cocok(kue.value)

    def do_GET(self):
        url = urlsplit(self.path)
        bagian = [unquote(b) for b in url.path.split("/") if b]
        kode = parse_qs(url.query).get("kode", [None])[0]
        if kode is not None and self.cocok(kode.strip()):
            # simpan di cookie lalu hilangkan kode dari alamat
            self.send_response(303)
            self.send_header("Set-Cookie", f"{KUE}={self.kode}; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000")
            self.send_header("Location", "/" + "/".join(quote(b, safe="") for b in bagian))
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if not self.punya_akses():
            return self.kirim(hal_masuk(kode is not None), status=401)
        try:
            self.layani(bagian)
        except FileNotFoundError:  # file sedang ditimpa oleh proses render
            self.kirim("Hasil sedang diperbarui, muat ulang sebentar lagi.", "text/plain; charset=utf-8", 503)

    def layani(self, bagian):
        if not bagian:
            return self.kirim(hal_utama())
        if bagian == ["versi"]:
            return self.kirim(versi_semua(), "text/plain; charset=utf-8")
        if bagian == ["aset"]:
            return self.kirim(HAL_ASET)
        if bagian[0] in ("data", "foto", "font"):
            hasil = galeri.ambil("/" + "/".join(bagian))
            if hasil:
                return self.kirim(hasil[0], hasil[1], cache=hasil[2])
        # nama seri & file hanya dicocokkan dengan daftar, tidak pernah dirangkai jadi path
        files = daftar_seri().get(bagian[1]) if len(bagian) > 1 else None
        if files:
            jenis, seri = bagian[0], bagian[1]
            if jenis == "seri" and len(bagian) == 2:
                return self.kirim(hal_seri(seri, files))
            if jenis == "versi" and len(bagian) == 2:
                return self.kirim(versi(files), "text/plain; charset=utf-8")
            if jenis == "zip" and len(bagian) == 2:
                wadah = io.BytesIO()
                with zipfile.ZipFile(wadah, "w") as z:
                    for f in files:
                        z.write(f, f.name)
                return self.kirim(wadah.getvalue(), "application/zip",
                                  Content_Disposition=f"attachment; filename*=UTF-8''{quote(seri)}.zip")
            if jenis == "file" and len(bagian) == 3:
                for f in files:
                    if f.name == bagian[2]:
                        return self.kirim(f.read_bytes(), {**GAMBAR, **TEKS}[f.suffix.lower()],
                                          cache="private, max-age=86400")
        self.kirim(halaman("Tidak ditemukan", "<h1>Tidak ditemukan</h1><p><a href='/'>Kembali ke daftar hasil</a></p>"), status=404)

    def do_POST(self):
        if self.path == "/berhenti" and self.client_address[0] == "127.0.0.1" and self.cocok(self.headers.get("X-Kode")):
            self.kirim("ok", "text/plain")
            import threading
            threading.Thread(target=self.server.shutdown).start()
            return
        self.kirim("Ditolak", "text/plain", 403)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # di Windows opsi ini membolehkan dua server di port yang sama


# ---------- nyala / mati ----------
def baca_catatan():
    try:
        return json.loads(CATATAN.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _minta(c, path, post=False):
    req = urllib.request.Request(f"http://127.0.0.1:{c['port']}{path}", data=b"" if post else None,
                                 headers={"Cookie": f"{KUE}={c['kode']}", "X-Kode": c["kode"]})
    buka = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with buka.open(req, timeout=3) as r:
        return r.status == 200


def aktif():
    """Catatan server yang sedang menyala, atau None."""
    c = baca_catatan()
    try:
        return c if c.get("port") and _minta(c, "/versi") else None
    except (OSError, KeyError, ValueError):
        return None


def alamat(c):
    """Daftar (keterangan, alamat) yang bisa dibuka pengguna."""
    if c.get("lokal"):
        return [("lewat SSH tunnel", f"http://localhost:{c['port']}")]
    hasil, ada = [], set()

    def tambah(ket, ip):
        if ip and ip not in ada:
            ada.add(ip)
            hasil.append((ket, f"http://{'[' + ip + ']' if ':' in ip else ip}:{c['port']}"))
    if shutil.which("tailscale"):
        try:
            r = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=5)
            if r.returncode == 0:
                tambah("Tailscale", r.stdout.strip().split("\n")[0])
        except (OSError, subprocess.TimeoutExpired):
            pass
    ssh = os.environ.get("SSH_CONNECTION", "").split()
    if len(ssh) == 4 and ":" not in ssh[2]:
        tambah("alamat SSH", ssh[2])
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # tidak mengirim data, hanya menanyakan IP lokal
            tambah("jaringan lokal", s.getsockname()[0])
    except OSError:
        pass
    return hasil or [("di server ini", f"http://localhost:{c['port']}")]


def tautan(seri=""):
    """Tautan siap klik untuk ditampilkan di menu; None bila preview tidak menyala."""
    c = aktif()
    return f"{alamat(c)[0][1]}/{'seri/' + quote(seri) if seri else ''}?kode={c['kode']}" if c else None


def tampilkan(c):
    print("\nPreview menyala. Buka di browser HP/laptop:\n")
    for ket, a in alamat(c):
        print(f"  {a}/?kode={c['kode']}   ({ket})")
    if c.get("lokal"):
        print(f"\nDi laptop, buka dulu tunnel-nya:  ssh -L {c['port']}:localhost:{c['port']} user@ip-server")
    else:
        print(f"\nTidak terbuka? Port {c['port']} mungkin ditutup firewall. Lihat CARA-PAKAI-LINUX.txt.")
    print("Siapa pun yang punya link ini bisa melihat hasil, jadi jangan disebar.")
    print("Matikan:  python3 talentalab.py preview-stop")


def nyalakan(args):
    c = aktif()
    if c:
        if args:
            print("Preview sudah menyala. Untuk mengganti pengaturan, jalankan preview-stop dulu.")
        tampilkan(c)
        return 0
    lokal, port = "lokal" in args, PORT
    for a in args:
        if a.isdigit() and 1024 <= int(a) <= 65535:
            port = int(a)
        elif a != "lokal":
            print(f"[X] Pilihan tidak dikenal: {a}. Contoh: python3 talentalab.py preview 8090")
            return 1
    SESI.mkdir(parents=True, exist_ok=True)
    c = {"port": port, "lokal": lokal, "kode": baca_catatan().get("kode") or secrets.token_urlsafe(16)}
    CATATAN.touch(mode=0o600)
    CATATAN.write_text(json.dumps(c), encoding="utf-8")
    lepas = ({"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
             if os.name == "nt" else {"start_new_session": True})
    with open(LOG, "w", encoding="utf-8") as log:
        p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--server"],
                             stdin=subprocess.DEVNULL, stdout=log, stderr=log, **lepas)
    for _ in range(50):
        if p.poll() is not None:
            break
        if aktif():
            tampilkan(c)
            return 0
        time.sleep(0.2)
    print(f"[X] Preview gagal menyala. Port {port} mungkin sedang dipakai program lain.\n"
          f"    Coba port lain:  python3 talentalab.py preview {port + 10}\n    Rincian: {LOG}")
    return 1


def matikan():
    c = aktif()
    if not c:
        print("Preview memang tidak menyala.")
        return 0
    _minta(c, "/berhenti", post=True)
    print("Preview dimatikan.")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--server"]:
        c = baca_catatan()
        Penangan.kode = c["kode"]
        with Server(("127.0.0.1" if c["lokal"] else "0.0.0.0", c["port"]), Penangan) as s:
            s.serve_forever()
