"""Galeri web lokal untuk melihat aset foto dan referensi.

    python studio/galeri.py [port]     # bawaan 8090, Ctrl+C untuk mematikan
    python studio/galeri.py --tanpa-buka   # jangan buka browser otomatis

Hanya membaca file, dan hanya bisa dibuka dari komputer ini. Isi folder dibaca
ulang terus, jadi foto baru langsung muncul tanpa menyalakan ulang.
"""
import json
import re
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "hasil" / "assets" / "fonts"
PORT = 8090
GAMBAR = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
          ".webp": "image/webp", ".gif": "image/gif"}
FONT_DIPAKAI = ("Anton-Regular.ttf", "Inter-Variable.ttf")


def urut(teks):
    """Urutan alami: slide2 sebelum slide10."""
    return [(0, int(b), "") if b.isdigit() else (1, 0, b) for b in re.split(r"([0-9]+)", teks.lower()) if b]


def nama_folder(rel):
    m = re.fullmatch(r"aset-foto/m(\d+)-[dh](\d+)", rel)
    if m:
        return f"Minggu {m[1]} · Hari {m[2]}"
    return {"referensi": "Referensi utama", "aset-foto": "Aset lain"}.get(
        rel, rel.split("/")[-1].replace("-", " ").capitalize())


def kumpulkan():
    """[{jenis, folder, nama, foto}] untuk aset-foto dan semua folder referensi*."""
    hasil = []
    sumber = [("aset", ROOT / "aset-foto")]
    sumber += [("referensi", d) for d in sorted(ROOT.glob("referensi*")) if d.is_dir()]
    for jenis, dasar in sumber:
        if not dasar.is_dir():
            continue
        folder = [dasar] + [d for d in dasar.rglob("*") if d.is_dir()]
        for d in sorted(folder, key=lambda d: urut(nama_folder(d.relative_to(ROOT).as_posix()))):
            foto = []
            for f in sorted(d.iterdir(), key=lambda f: urut(f.name)):
                if f.is_file() and not f.is_symlink() and f.suffix.lower() in GAMBAR:
                    s = f.stat()
                    rel = f.relative_to(ROOT).as_posix()
                    foto.append({"nama": f.name, "path": rel, "ukuran": s.st_size,
                                 "url": f"/foto/{quote(rel)}?v={s.st_mtime_ns}"})
            if foto:
                rel = d.relative_to(ROOT).as_posix()
                hasil.append({"jenis": jenis, "folder": rel, "nama": nama_folder(rel), "foto": foto})
    return hasil


HALAMAN = r"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Galeri aset TalentaLab</title><link rel="icon" href="data:,">
<style>
@font-face{font-family:Anton;src:url(/font/Anton-Regular.ttf)}
@font-face{font-family:Inter;src:url(/font/Inter-Variable.ttf);font-weight:100 900}
:root{color-scheme:dark;--ink:#0A0D0B;--ink3:#151B17;--lime:#C8FF2E;--soft:#C3CBC5;--mut:#8C968F;--line:rgba(255,255,255,.14)}
*{box-sizing:border-box;margin:0}
body{background:var(--ink);color:#fff;font:15px/1.5 Inter,'Segoe UI',sans-serif;font-variant-ligatures:no-contextual}
button,input,select{font:inherit;color:inherit}button{cursor:pointer}
:focus-visible{outline:2px solid var(--lime);outline-offset:2px}
header{position:sticky;top:0;z-index:2;background:var(--ink);border-bottom:1px solid var(--line);padding:12px 24px;display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center}
h1{font:400 22px/1.2 Anton,Impact,sans-serif;text-transform:uppercase}
.tab{display:flex;gap:4px}.tab button{background:none;border:0;border-radius:8px;padding:9px 14px;color:var(--soft)}
.tab button[aria-pressed=true]{background:var(--lime);color:var(--ink);font-weight:600}
.menu{color:var(--soft);text-underline-offset:3px}
.alat{display:flex;gap:10px;margin-left:auto;flex:0 1 480px;min-width:0}
.alat input,.alat select{min-width:0;flex:1;background:var(--ink3);border:1px solid var(--line);border-radius:8px;padding:9px 12px}
main{padding:8px 24px 64px}section{margin-top:28px}
h2{font-size:18px;font-weight:650}.info{color:var(--mut);font-size:13px;overflow-wrap:anywhere}
.baris{display:flex;flex-wrap:wrap;gap:16px;margin-top:14px;align-items:flex-start}
.baris button{background:none;border:0;padding:0;text-align:left;max-width:100%}
.baris img{display:block;height:270px;width:auto;min-width:130px;max-width:100%;object-fit:contain;background:var(--ink3);border-radius:8px}
.baris button:hover img{outline:2px solid var(--lime)}
.baris span{display:block;width:0;min-width:100%;margin-top:6px;font-size:13px;color:var(--soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kosong{padding:64px 0;color:var(--soft)}
dialog{border:0;padding:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:var(--ink);color:#fff}
dialog[open]{display:grid;grid-template-rows:minmax(0,1fr) auto}
.kotak{overflow:auto;display:flex;padding:16px}.kotak img{margin:auto;max-width:100%;max-height:100%;cursor:zoom-in}
.kotak.asli img{max-width:none;max-height:none;cursor:zoom-out}
.bawah{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:12px 24px;border-top:1px solid var(--line)}
.bawah div{flex:1 1 260px;min-width:0;overflow-wrap:anywhere}
.bawah button{background:var(--ink3);border:1px solid var(--line);border-radius:8px;padding:9px 14px}
@media(max-width:640px){header,.bawah{padding:12px 16px}main{padding:4px 16px 48px}.alat{flex:1 1 100%;margin:0}.baris{gap:12px}.baris img{height:200px;min-width:100px}}
</style></head><body>
<header><h1>Galeri aset</h1><!--menu-->
<div class="tab"><button data-jenis="aset">Aset foto</button><button data-jenis="referensi">Referensi</button></div>
<div class="alat"><select id="folder" aria-label="Pilih folder"></select><input id="cari" type="search" placeholder="Cari nama file" aria-label="Cari nama file"></div></header>
<main id="isi"></main>
<dialog id="besar" aria-label="Foto ukuran besar"><div class="kotak"><img alt=""></div>
<div class="bawah"><div><b id="nama"></b><p class="info" id="info"></p></div>
<button id="kiri">Sebelumnya</button><button id="kanan">Berikutnya</button><button id="salin">Salin path</button><button id="tutup">Tutup</button></div></dialog>
<script>
const $=s=>document.querySelector(s),buat=(t,p={},...a)=>{const e=Object.assign(document.createElement(t),p);e.append(...a);return e};
let data=[],teksLama='',jenis=location.hash==='#referensi'?'referensi':'aset',tampil=[],ke=0;
const ukuran=b=>b>=1048576?(b/1048576).toFixed(1).replace('.',',')+' MB':Math.max(1,Math.round(b/1024))+' KB';
function isiFolder(){const lama=$('#folder').value,ada=data.filter(g=>g.jenis===jenis);
  $('#folder').replaceChildren(buat('option',{value:'',textContent:'Semua folder'}),...ada.map(g=>buat('option',{value:g.folder,textContent:`${g.nama} (${g.foto.length})`})));
  $('#folder').value=ada.some(g=>g.folder===lama)?lama:''}
function gambar(){
  document.querySelectorAll('[data-jenis]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.jenis===jenis));
  const q=$('#cari').value.trim().toLowerCase(),f=$('#folder').value;tampil=[];
  const bagian=data.filter(g=>g.jenis===jenis&&(!f||g.folder===f)).map(g=>({...g,foto:g.foto.filter(x=>x.nama.toLowerCase().includes(q))})).filter(g=>g.foto.length).map(g=>{
    const baris=buat('div',{className:'baris'});
    for(const x of g.foto){const i=tampil.push(x)-1;baris.append(buat('button',{title:x.nama,onclick:()=>buka(i)},buat('img',{loading:'lazy',alt:'',src:x.url}),buat('span',{textContent:x.nama})))}
    return buat('section',{},buat('h2',{textContent:g.nama}),buat('p',{className:'info',textContent:`${g.folder}/ · ${g.foto.length} foto`}),baris)});
  $('#isi').replaceChildren(...(bagian.length?bagian:[buat('p',{className:'kosong',textContent:q?'Tidak ada nama file yang cocok.':'Belum ada foto di sini.'})]));
}
function buka(i){ke=(i+tampil.length)%tampil.length;const x=tampil[ke],g=$('.kotak img');
  $('.kotak').classList.remove('asli');$('#nama').textContent=x.nama;
  const info=u=>$('#info').textContent=`${ke+1} dari ${tampil.length} · ${u}${ukuran(x.ukuran)} · ${x.path}`;info('');
  g.onload=()=>info(`${g.naturalWidth} × ${g.naturalHeight} px · `);g.alt=x.nama;g.src=x.url;
  if(!$('#besar').open)$('#besar').showModal()}
document.querySelectorAll('[data-jenis]').forEach(b=>b.onclick=()=>{jenis=b.dataset.jenis;history.replaceState(0,'','#'+jenis);isiFolder();gambar();scrollTo(0,0)});
$('#folder').onchange=gambar;$('#cari').oninput=gambar;
$('.kotak img').onclick=()=>$('.kotak').classList.toggle('asli');
$('#kiri').onclick=()=>buka(ke-1);$('#kanan').onclick=()=>buka(ke+1);$('#tutup').onclick=()=>$('#besar').close();
$('#besar').onkeydown=e=>{if(e.key==='ArrowLeft')buka(ke-1);if(e.key==='ArrowRight')buka(ke+1)};
$('#salin').onclick=async()=>{let t='Path tersalin';try{await navigator.clipboard.writeText(tampil[ke].path)}catch{
    // alamat http biasa tidak punya akses clipboard, jadi pakai cara lama
    const a=buat('textarea',{value:tampil[ke].path});$('#besar').append(a);a.select();if(!document.execCommand('copy'))t='Gagal menyalin';a.remove();$('#salin').focus()}
  $('#salin').textContent=t;setTimeout(()=>$('#salin').textContent='Salin path',1500)};
async function muat(){if($('#besar').open)return;
  try{const r=await fetch('/data');if(!r.ok)return;const t=await r.text();if(t===teksLama||$('#besar').open)return;
    teksLama=t;data=JSON.parse(t);isiFolder();gambar()}
  catch{if(!teksLama)$('#isi').replaceChildren(buat('p',{className:'kosong',textContent:'Server tidak merespons. Nyalakan lagi, lalu muat ulang halaman ini.'}))}}
muat();setInterval(muat,4000);
</script></body></html>"""


def ambil(path):
    """(isi, tipe, cache) untuk /data, /font/..., /foto/...; None bila tidak ada. Dipakai juga oleh preview.py."""
    if path == "/data":
        return json.dumps(kumpulkan()).encode(), "application/json", "no-store"
    if path.startswith("/font/") and path[6:] in FONT_DIPAKAI:
        return (FONT / path[6:]).read_bytes(), "font/ttf", "max-age=86400"
    # path hanya dicocokkan dengan daftar foto, jadi file lain tidak bisa diminta
    if path.startswith("/foto/") and any(x["path"] == path[6:] for g in kumpulkan() for x in g["foto"]):
        f = ROOT / path[6:]
        return f.read_bytes(), GAMBAR[f.suffix.lower()], "private, max-age=86400"
    return None


class Penangan(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def kirim(self, data, tipe, status=200, cache="no-store"):
        self.send_response(status)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        # tolak nama host lain supaya situs luar tidak bisa membaca galeri lewat browser
        if self.headers.get("Host", "").rsplit(":", 1)[0] not in ("localhost", "127.0.0.1"):
            return self.kirim(b"Ditolak", "text/plain", 403)
        path = unquote(urlsplit(self.path).path)
        try:
            if path == "/":
                return self.kirim(HALAMAN.encode(), "text/html; charset=utf-8")
            hasil = ambil(path)
            if hasil:
                return self.kirim(hasil[0], hasil[1], cache=hasil[2])
        except (FileNotFoundError, PermissionError):
            pass  # file sedang dipindah atau ditimpa
        except ConnectionError:
            return
        self.kirim(b"Tidak ditemukan", "text/plain", 404)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = sys.platform != "win32"  # di Windows membolehkan dua server di satu port


def main(args):
    port = next((int(a) for a in args if a.isdigit()), PORT)
    alamat = f"http://127.0.0.1:{port}"  # "localhost" di Windows mencoba IPv6 dulu, jadi lambat
    try:
        server = Server(("127.0.0.1", port), Penangan)
    except (OSError, OverflowError):
        print(f"Port {port} tidak bisa dipakai. Mungkin galeri sudah menyala: {alamat}")
        print(f"Atau coba port lain: python studio/galeri.py {PORT + 1}")
        return 1
    print(f"Galeri menyala: {alamat}\nTekan Ctrl+C untuk mematikan.", flush=True)
    if "--tanpa-buka" not in args:
        webbrowser.open(alamat)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
