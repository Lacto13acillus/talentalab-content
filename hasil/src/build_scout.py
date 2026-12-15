"""Render seri Mata Scout ke hasil/export/<seri>/.

Jalankan:  python hasil/src/build_scout.py [filter]
Isi teks ada di content_scout.py. Butuh Chrome + playwright, sama seperti build.py.

Beda dengan Trivia: grafis dibingkai seperti jendela bidik (viewfinder) scout, tiap slide diberi
cap "CATATAN 0x" seperti lembar laporan scout, headline Anton tampil di setiap slide, dan footer
memakai bar progres 8 ruas, bukan tombol "Geser". Penutup berlatar lime dengan teaser seri berikutnya.
"""
import html
import re
import sys

from browser_util import buka_browser  # noqa: E402
from playwright.sync_api import sync_playwright

from build import ASSETS, EXPORT, HASIL, HTML_DIR, ROOT, rel
from build_trivia import save
from content_scout import SERIES

FOTO = ROOT / "aset-foto"
W, H = 1080, 1350
SCALE = 0.9          # grafis isi diperkecil sedikit supaya teks punya ruang
CROP = (118, 772)    # bagian grafis 1080x800 yang dipakai (buang ruang kosong atas-bawah)

CSS = """
@font-face{font-family:Anton;src:url(%(anton)s)}
@font-face{font-family:Inter;src:url(%(inter)s);font-weight:100 900}
:root{--ink:#0A0D0B;--ink2:#0F1411;--ink3:#151B17;--lime:#C8FF2E;--white:#FFFFFF;--soft:#C3CBC5;--mut:#8C968F;
--line:rgba(255,255,255,.09);--onlime:#1C2410;--acc:var(--lime);--fg:var(--white);--fg2:var(--soft);--fg3:var(--mut)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000}
.slide{position:relative;overflow:hidden;width:1080px;height:1350px;background:var(--ink);color:var(--fg);
  font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide.L{background:var(--lime);--acc:var(--ink);--fg:var(--ink);--fg2:var(--onlime);--fg3:rgba(28,36,16,.72);--line:rgba(10,13,11,.22)}

/* kepala: logo kiri, label seri + nomor kanan */
.lockup{position:absolute;left:72px;top:58px;height:52px;display:block}
.tag{position:absolute;right:72px;top:62px;display:flex;align-items:center;gap:14px;font:700 20px/1 Inter;
  letter-spacing:.2em;text-transform:uppercase;color:var(--fg)}
.tag svg{width:34px;height:34px;flex:none}
.tag .n{font-weight:600;letter-spacing:.06em;color:var(--fg3);padding-left:14px;border-left:2px solid var(--line)}

/* jendela bidik */
.vf{position:absolute}
.vf .g{position:absolute;inset:0;overflow:hidden}
.vf .g img{position:absolute;left:0;display:block}
.br{position:absolute;width:46px;height:46px;border:0 solid var(--acc)}
.br.tl{left:-18px;top:-18px;border-width:4px 0 0 4px}
.br.tr{right:-18px;top:-18px;border-width:4px 4px 0 0}
.br.bl{left:-18px;bottom:-18px;border-width:0 0 4px 4px}
.br.brr{right:-18px;bottom:-18px;border-width:0 4px 4px 0}
.tick{position:absolute;background:var(--acc);opacity:.55}
.tick.l{left:-18px;top:50%;width:16px;height:3px;margin-top:-1px}
.tick.r{right:-18px;top:50%;width:16px;height:3px;margin-top:-1px}
.L .vf .g{border-radius:28px;background:#0B0B0B}

/* teks */
.txt{position:absolute;left:72px;right:72px;bottom:150px;display:flex;flex-direction:column}
.txt>*{flex:none}
.stamp{align-self:flex-start;display:flex;align-items:center;border:2px solid var(--acc);border-radius:10px;
  font:700 20px/1 Inter;letter-spacing:.18em;text-transform:uppercase;margin-bottom:26px;overflow:hidden}
.stamp b{background:var(--acc);color:var(--ink);padding:11px 14px 10px;font-weight:800}
.L .stamp b{color:var(--lime)}
.stamp span{padding:11px 16px 10px;color:var(--fg)}
.h{font-family:Anton;font-weight:400;text-transform:uppercase;line-height:.98;letter-spacing:.005em;color:var(--fg)}
.h .lw{color:var(--lime)}
.L .h .lw{color:var(--ink);text-decoration:underline;text-decoration-thickness:8px;text-underline-offset:10px}
.p{font:500 32px/1.45 Inter;color:var(--fg2);margin-top:24px;white-space:pre-line}
.p b{font-weight:700;color:var(--lime)}
.L .p b{font-weight:800;color:var(--ink)}
.next{display:flex;align-items:center;gap:22px;margin-top:34px;background:var(--ink);border-radius:20px;padding:24px 28px}
.next .k{font:800 18px/1 Inter;letter-spacing:.2em;text-transform:uppercase;color:var(--lime);flex:none;
  border:2px solid var(--lime);border-radius:8px;padding:10px 12px 9px}
.next .t{font:700 28px/1.3 Inter;color:var(--white)}
.next .t em{font-style:normal;color:var(--lime)}

/* kaki: brand kiri, progres kanan */
.foot{position:absolute;left:72px;right:72px;bottom:54px;display:flex;align-items:center;justify-content:space-between}
.brand{font:700 20px/1.25 Inter;color:var(--fg)}
.brand span{display:block;font-weight:500;color:var(--fg3)}
.prog{display:flex;align-items:center;gap:8px}
.prog i{width:30px;height:6px;border-radius:3px;background:var(--line)}
.prog i.d{background:var(--fg3)}
.prog i.on{background:var(--acc);width:54px}
.prog em{font:700 20px/1 Inter;font-style:normal;color:var(--fg);margin-left:16px}
"""

# ikon bidikan (lingkaran + garis silang), digambar sendiri
RETICLE = ('<svg viewBox="0 0 34 34" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round">'
           '<circle cx="17" cy="17" r="10"/><circle cx="17" cy="17" r="3.2" fill="{acc}" stroke="none"/>'
           '<path d="M17 2v6M17 26v6M2 17h6M26 17h6"/></svg>')

FIT_JS = """
() => {
  const warn = [];
  const box = document.querySelector('.txt');
  const over = () => box.scrollHeight > box.clientHeight + 1;
  const p = document.querySelector('.p');
  let fs = parseFloat(getComputedStyle(p).fontSize);
  const h = document.querySelector('.h');
  let hs = +h.dataset.fs;
  while (over() && hs > +h.dataset.min) { hs -= 2; h.style.fontSize = hs + 'px'; }
  while (over() && fs > 28) { fs -= 1; p.style.fontSize = fs + 'px'; }
  if (over()) warn.push('teks melebihi area, perlu dipangkas');
  if (h.scrollWidth > h.clientWidth + 1) warn.push('headline melebar');
  return {warn, fs, hs};
}
"""


def rich(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def headline(t):
    return re.sub(r"\*(.+?)\*", r'<span class="lw">\1</span>', html.escape(t, quote=False))


def viewfinder(s):
    """Grafis dalam bingkai bidik. Cover: lebar penuh, skala 1. Isi: skala SCALE, di tengah."""
    y0, y1 = s.get("crop", CROP)
    sc = 1.0 if s.get("cover") else SCALE
    gw, gh = round(W * sc), round((y1 - y0) * sc)
    left, top = (W - gw) // 2, 132 if s.get("cover") else 140
    if s.get("last"):  # di latar lime grafis masuk kartu gelap, jadi beri sedikit ruang dalam
        sc = s.get("scale", 0.86)  # "scale" per slide bila narasi penutup panjang
        gw, gh = round(W * sc), round((y1 - y0) * sc)
        left, top = (W - gw) // 2, 150
    blend = "" if s.get("last") else "mix-blend-mode:lighten;"
    img = (f'<img src="{rel(FOTO / s["img"])}" alt="" style="{blend}width:{gw}px;top:{-round(y0 * gw / W)}px">')
    corners = "".join(f'<i class="br {c}"></i>' for c in ("tl", "tr", "bl", "brr"))
    # Cover selebar kanvas: bingkai bidik dipasang ke dalam, mengapit lapangan saja
    ins = 124 if s.get("cover") else 0
    return (f'<div class="vf" style="left:{left}px;top:{top}px;width:{gw}px;height:{gh}px">'
            f'<div class="g">{img}</div><div style="position:absolute;inset:0 {ins}px">'
            f'{corners}<i class="tick l"></i><i class="tick r"></i></div></div>'), top + gh


def slide(s, page, total, meta):
    L = bool(s.get("last"))
    acc = "#0A0D0B" if L else "#C8FF2E"
    lock = ROOT / ("logo-lockup-ink.svg" if L else "logo-lockup-white.svg")
    head = (f'<img class="lockup" src="{rel(lock)}" alt="TalentaLab">'
            f'<div class="tag">{RETICLE.format(acc=acc)}Mata Scout'
            f'<span class="n">{page:02d}/{total:02d}</span></div>')

    if s.get("cover"):
        stamp = f'<div class="stamp"><b>{html.escape(meta["name"])}</b><span>{html.escape(meta["title"])}</span></div>'
        hfs, hmin = 112, 88
    else:
        stamp = f'<div class="stamp"><b>Catatan {page:02d}</b><span>{html.escape(s["topic"])}</span></div>'
        hfs, hmin = 84, 64
    body = (f'{stamp}<div class="h" data-fs="{hfs}" data-min="{hmin}" style="font-size:{hfs}px">{headline(s["headline"])}</div>'
            f'<div class="p">{rich(s["text"])}</div>')
    if s.get("teaser"):
        name, line = s["teaser"]
        body += (f'<div class="next"><div class="k">Selanjutnya</div>'
                 f'<div class="t"><em>{html.escape(name)}:</em> {html.escape(line)}</div></div>')
    if s.get("ask"):  # strip ajakan di penutup, label "Giliranmu"
        body += (f'<div class="next" style="margin-top:26px;padding:20px 26px"><div class="k">Giliranmu</div>'
                 f'<div class="t">{html.escape(s["ask"])}</div></div>')

    segs = "".join(f'<i class="{"on" if i == page else "d" if i < page else ""}"></i>' for i in range(1, total + 1))
    swipe = "" if L else "<em>Geser →</em>"
    foot = (f'<div class="foot"><div class="brand">TalentaLab<span>{html.escape(meta["name"])}</span></div>'
            f'<div class="prog">{segs}{swipe}</div></div>')

    css = (CSS.replace("%(anton)s", rel(ASSETS / "fonts/Anton-Regular.ttf"))
           .replace("%(inter)s", rel(ASSETS / "fonts/Inter-Variable.ttf")))
    cls = "slide L" if L else "slide"
    vf, vb = viewfinder(s)  # teks mulai tepat di bawah bingkai, jadi tidak ada celah kosong di tengah
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="{cls}">{vf}{head}<div class="txt" style="top:{vb + 64}px">{body}</div>{foot}</div></body></html>')


STORY_CSS = """
.slide.st{height:1920px}
.st .lockup{top:262px}.st .tag{top:266px}
.st .txt{top:372px;bottom:auto}
.slot{position:absolute;left:72px;right:72px;top:1430px;height:180px;border:3px dashed rgba(200,255,46,.5);border-radius:28px;
  display:flex;align-items:center;justify-content:center;font:600 26px/1.3 Inter;color:var(--mut);text-align:center;padding:0 40px}
.st .foot{bottom:330px}
"""


def story(s, meta):
    """Story 1080x1920: 250 px atas dan 300 px bawah dikosongkan untuk UI Instagram.
    Kotak putus-putus = tempat komentar pilihan audiens (ditempel di Instagram saat posting)."""
    lock = ROOT / "logo-lockup-white.svg"
    head = (f'<img class="lockup" src="{rel(lock)}" alt="TalentaLab">'
            f'<div class="tag">{RETICLE.format(acc="#C8FF2E")}Mata Scout</div>')
    body = (f'<div class="stamp"><b>{html.escape(s["topic"])}</b><span>{html.escape(meta["name"])}</span></div>'
            f'<div class="h" style="font-size:104px">{headline(s["headline"])}</div>')
    y0, y1 = s.get("crop", CROP)
    vf = (f'<div class="vf" style="left:0;top:730px;width:{W}px;height:{y1 - y0}px">'
          f'<div class="g"><img src="{rel(FOTO / s["img"])}" alt="" style="mix-blend-mode:lighten;width:{W}px;top:{-y0}px"></div>'
          f'<div style="position:absolute;inset:0 54px">'
          + "".join(f'<i class="br {c}"></i>' for c in ("tl", "tr", "bl", "brr")) + '</div></div>')
    css = (CSS.replace("%(anton)s", rel(ASSETS / "fonts/Anton-Regular.ttf"))
           .replace("%(inter)s", rel(ASSETS / "fonts/Inter-Variable.ttf"))) + STORY_CSS
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="slide st">{vf}{head}<div class="txt">{body}</div>'
            f'<div class="slot">{html.escape(s["slot"])}</div></div></body></html>')


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    HTML_DIR.mkdir(exist_ok=True)
    problems = 0
    with sync_playwright() as p:
        browser = buka_browser(p)
        page = browser.new_page(viewport={"width": W, "height": H})
        for series, meta in SERIES.items():
            slides = meta["slides"]
            st = meta.get("story")
            if st and flt in st["file"]:
                f = HTML_DIR / f"{st['file']}.html"
                f.write_text(story(st, meta), encoding="utf-8")
                page.set_viewport_size({"width": W, "height": 1920})
                page.goto(f.as_uri())
                page.evaluate("document.fonts.ready")
                page.wait_for_load_state("networkidle")
                out = EXPORT / series / f"{st['file']}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                save(out, page.locator(".slide").screenshot())
                print(f"{out.relative_to(HASIL)}  (story)")
                page.set_viewport_size({"width": W, "height": H})
            for i, s in enumerate(slides):
                if flt not in s["file"]:
                    continue
                f = HTML_DIR / f"{s['file']}.html"
                f.write_text(slide(s, i + 1, len(slides), meta), encoding="utf-8")
                page.goto(f.as_uri())
                page.evaluate("document.fonts.ready")
                page.wait_for_load_state("networkidle")
                res = page.evaluate(FIT_JS)
                out = EXPORT / series / f"{s['file']}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                save(out, page.locator(".slide").screenshot())
                problems += bool(res["warn"])
                flag = "  !! " + "; ".join(res["warn"]) if res["warn"] else ""
                print(f"{out.relative_to(HASIL)}  judul={res['hs']}px teks={res['fs']}px{flag}")
        browser.close()
    print(f"selesai, {problems} file perlu dicek" if problems else "selesai, semua teks muat")


if __name__ == "__main__":
    main()
