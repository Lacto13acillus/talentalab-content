"""Render seri Trivia (foto di atas, cerita di bawah) ke hasil/export/<seri>/.

Jalankan:  python hasil/src/build_trivia.py [filter]
Isi teks dan pilihan foto ada di content_trivia.py. Butuh Chrome + playwright, sama seperti build.py.
"""
import html
import re
import sys
import time

from browser_util import buka_browser  # noqa: E402
from playwright.sync_api import sync_playwright

from build import ASSETS, EXPORT, HASIL, HTML_DIR, INK, LIME, ROOT, rel
from content_trivia import CIES, PAKAI_FOTO_BELUM_BERLISENSI, PHOTOS, SERIES

FOTO = ROOT / "aset-foto"
W, H, TOP = 1080, 1350, 620

CSS = """
@font-face{font-family:Anton;src:url(%(anton)s)}
@font-face{font-family:Inter;src:url(%(inter)s);font-weight:100 900}
:root{--ink:#0A0D0B;--ink2:#0F1411;--ink3:#151B17;--lime:#C8FF2E;--white:#FFFFFF;--soft:#C3CBC5;--mut:#8C968F;
--line:rgba(255,255,255,.09);--onlime:#1C2410}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000}
.slide{position:relative;overflow:hidden;width:1080px;height:1350px;background:var(--ink);color:var(--white);
  font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide.L{background:var(--lime);color:var(--ink)}
.top{position:absolute;left:0;right:0;top:0;height:620px;overflow:hidden;background:var(--ink3)}
.L .top{background:var(--ink)}
.top img.ph{width:100%;height:100%;object-fit:cover;display:block}
.scrim{position:absolute;left:0;right:0;top:0;height:200px;background:linear-gradient(180deg,rgba(10,13,11,.72),rgba(10,13,11,0))}
.lockup{position:absolute;left:72px;top:60px;height:52px;display:block}
.pg{position:absolute;right:72px;top:74px;font:600 24px/1 Inter;color:rgba(255,255,255,.85);letter-spacing:.06em}
.notop .pg{color:var(--mut)}
.L.notop .pg{color:var(--onlime)}
.txt{position:absolute;left:72px;right:72px;top:676px;bottom:150px;display:flex;flex-direction:column}
.notop .txt{top:200px;justify-content:center}
.kicker{display:flex;align-items:center;gap:16px;font:700 22px/1 Inter;letter-spacing:.22em;text-transform:uppercase;color:var(--lime);margin-bottom:26px}
.kicker:before{content:"";width:28px;height:2px;background:currentColor;flex:none}
.L .kicker{color:var(--ink)}
.p{font:500 38px/1.42 Inter;color:var(--soft);white-space:pre-line}
.L .p{color:var(--onlime)}
.notop .p{font-size:46px;line-height:1.38}
.notop .q{font-size:52px}
.p b{font-weight:700;color:var(--lime)}
.L .p b{font-weight:800;color:var(--ink)}
.q{font:800 44px/1.2 Inter;margin-top:40px}
.h{font-family:Anton;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:.005em}
.h .lw{color:var(--lime)}
.foot{position:absolute;left:72px;right:72px;bottom:52px;display:flex;align-items:center;gap:32px}
.brand{font:700 20px/1.25 Inter;color:var(--white);flex:none}
.brand span{display:block;font-weight:500;color:var(--mut)}
.L .brand{color:var(--ink)}.L .brand span{color:var(--onlime)}
.src{flex:1;text-align:center;font:500 18px/1.3 Inter;color:var(--mut)}
.L .src{color:var(--onlime)}
.swipe{flex:none;display:flex;align-items:center;gap:10px;border:2px solid var(--line);border-radius:999px;padding:12px 22px;
  font:700 20px/1 Inter;color:var(--white)}
.swipe i{width:30px;height:30px;border-radius:50%;background:var(--lime);color:var(--ink);display:flex;align-items:center;justify-content:center;font-style:normal;font-size:20px}
.L .swipe{border-color:rgba(10,13,11,.25);color:var(--ink)}.L .swipe i{background:var(--ink);color:var(--lime)}
"""

FIT_JS = """
() => {
  const warn = [];
  const box = document.querySelector('.txt');
  const over = () => box.scrollHeight > box.clientHeight + 1;
  const p = document.querySelector('.p');
  let fs = p ? parseFloat(getComputedStyle(p).fontSize) : 0;
  while (p && over() && fs > 30) { fs -= 1; p.style.fontSize = fs + 'px'; }
  const h = document.querySelector('.h.fit');
  let hs = h ? +h.dataset.fs : 0;
  while (h && (over() || h.scrollWidth > h.clientWidth + 1) && hs > 70) { hs -= 2; h.style.fontSize = hs + 'px'; }
  if (over()) warn.push('teks melebihi area, perlu dipangkas');
  return {warn, fs, hs};
}
"""


def rich(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


BOX_W = 720  # lebar bingkai foto mode "box", sama untuk semua slide


def photo_top(key, th=TOP):
    ph = PHOTOS[key]
    src = rel(FOTO / ph["file"])
    if "top" not in ph:
        return f'<img class="ph" src="{src}" style="object-position:{ph["pos"]}" alt="">', ph["credit"]
    # Mode box: foto di bingkai tengah selebar BOX_W, sisi kiri-kanan diisi versi blur foto yang sama.
    # ph["top"] = posisi (0-1 dari tinggi foto) yang jadi tepi atas bingkai, supaya kepala selalu
    # di tempat yang sama dan seragam terlihat di bawahnya.
    from PIL import Image
    w, h = Image.open(FOTO / ph["file"]).size
    hs = h * BOX_W / w
    if hs > th:
        y = min(max(ph["top"] * hs / (hs - th), 0), 1) * 100
        pos = f'50% {y:.1f}%'
    else:
        pos = ph.get("pos", "50% 50%")
    return (f'<img class="ph" src="{src}" style="object-position:{pos};filter:blur(28px) brightness(.45);transform:scale(1.15)" alt="">'
            f'<img src="{src}" alt="" style="position:absolute;top:0;left:{(W - BOX_W) // 2}px;width:{BOX_W}px;height:{th}px;'
            f'object-fit:cover;object-position:{pos};-webkit-mask-image:linear-gradient(90deg,transparent,#000 70px,#000 {BOX_W - 70}px,transparent)">'
            ), ph["credit"]


def big_top(num, label):
    return (f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;justify-content:flex-end;padding:0 72px 64px">'
            f'<div class="h" style="font-size:330px;line-height:.82;color:var(--lime)">{html.escape(num)}</div>'
            f'<div style="font:700 26px/1.3 Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--soft);margin-top:28px">'
            f'{html.escape(label)}</div></div>')


def chart_top(hi):
    mx = max(n for *_, n in CIES)
    rows = ""
    for i, (club, akademi, n) in enumerate(CIES):
        on = i == hi
        col = LIME if on else "rgba(255,255,255,.28)"
        rows += (f'<div style="display:grid;grid-template-columns:300px 1fr 120px;align-items:center;gap:24px">'
                 f'<div><div style="font:800 30px/1.1 Inter;color:{"#fff" if on else "var(--soft)"}">{akademi}</div>'
                 f'<div style="font:500 22px/1.3 Inter;color:var(--mut);margin-top:4px">{club}</div></div>'
                 f'<div style="height:44px;border-radius:10px;background:rgba(255,255,255,.06)">'
                 f'<div style="height:100%;width:{n / mx * 100:.1f}%;border-radius:10px;background:{col}"></div></div>'
                 f'<div class="h" style="font-size:84px;text-align:right;color:{LIME if on else "var(--soft)"}">{n}</div></div>')
    return (f'<div style="position:absolute;inset:0;padding:170px 72px 56px;display:flex;flex-direction:column;justify-content:space-between">'
            f'<div style="font:700 24px/1.3 Inter;letter-spacing:.14em;text-transform:uppercase;color:var(--soft)">'
            f'Lulusan akademi yang main di 5 liga top Eropa</div>'
            f'<div style="display:flex;flex-direction:column;gap:30px">{rows}</div></div>')


def napkin_top():
    lines = "".join(f'<div style="height:5px;border-radius:3px;background:rgba(10,13,11,.22);width:{w}%;margin-top:22px"></div>'
                    for w in (88, 72, 80, 54))
    return (f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding-top:60px">'
            f'<div style="width:560px;height:430px;background:#F2EFE6;transform:rotate(-4deg);border-radius:6px;padding:48px 52px;'
            f'box-shadow:0 30px 60px rgba(0,0,0,.45);background-image:linear-gradient(90deg,transparent 49.6%,rgba(0,0,0,.06) 50%,transparent 50.4%),'
            f'linear-gradient(0deg,transparent 49.6%,rgba(0,0,0,.06) 50%,transparent 50.4%);color:{INK}">'
            f'<div style="font:700 20px/1 Inter;letter-spacing:.2em;text-transform:uppercase;opacity:.6">Barcelona</div>'
            f'<div class="h" style="font-size:112px;margin-top:18px">14·12·2000</div>{lines}</div>'
            f'<div style="position:absolute;right:72px;bottom:40px;font:600 20px/1 Inter;color:var(--mut)">ilustrasi</div></div>')


def slide(s, page, total):
    top = s.get("top")
    credit = s.get("source", "")
    if s.get("alt") and PAKAI_FOTO_BELUM_BERLISENSI:
        top = ("photo", s["alt"])
    if top and top[0] in ("photo", "graphic") and PHOTOS[top[1]]["lisensi"] != "ok" and not PAKAI_FOTO_BELUM_BERLISENSI:
        raise SystemExit(f"{s['file']}: foto {top[1]} belum berlisensi")
    panel = ""
    if top:
        kind = top[0]
        if kind == "photo":
            panel, credit = photo_top(top[1], s.get("top_h", TOP))
        elif kind == "big":
            panel = big_top(*top[1:])
        elif kind == "chart":
            panel = chart_top(top[1])
        elif kind == "napkin":
            panel = napkin_top()
        elif kind == "collage":
            # Kolase PNG transparan (cover, dibuat make_cover_m2d02.py), diberi bayangan.
            # Lebar dan posisi atas diatur per slide supaya tidak menabrak logo.
            _, fname, cw, cy = top
            panel = (f'<img src="{rel(ASSETS / fname)}" alt="" style="position:absolute;left:{(W - cw) // 2}px;top:{cy}px;'
                     f'width:{cw}px;filter:drop-shadow(0 18px 28px rgba(0,0,0,.6))">')
        elif kind == "graphic":
            # Grafis jadi 1080x800 berlatar gelap (seri m2-d03). Di latar gelap dipakai "lighten" supaya latar
            # grafis larut ke warna slide tanpa sambungan. "shift" menurunkan grafis bila isinya menabrak logo.
            ph = PHOTOS[top[1]]
            blend = ";mix-blend-mode:lighten" if s["bg"] == "G" else ""
            panel = (f'<img src="{rel(FOTO / ph["file"])}" alt="" style="position:absolute;left:0;'
                     f'top:{ph.get("shift", 0)}px;width:{W}px{blend}">')
            credit = ph["credit"] or credit
        th = s.get("top_h", TOP)
        bare = kind == "collage" or (kind == "graphic" and s["bg"] == "G")
        panel = (f'<div class="top" style="height:{th}px;background:none">{panel}</div>' if bare else
                 f'<div class="top" style="height:{th}px">{panel}<div class="scrim"></div></div>')
    bg = s["bg"]
    lock = ROOT / ("logo-lockup-ink.svg" if bg == "L" and not top else "logo-lockup-white.svg")
    if s.get("cover"):
        hl = re.sub(r"\*(.+?)\*", r'<span class="lw">\1</span>', html.escape(s["headline"], quote=False))
        body = (f'<div class="kicker">{html.escape(s["kicker"])}</div>'
                f'<div class="h fit" data-fs="{s.get("hfs", 104)}" style="font-size:{s.get("hfs", 104)}px">{hl}</div>'
                + (f'<div style="font:700 34px/1.3 Inter;color:var(--soft);margin-top:26px">{html.escape(s["sub"])}</div>'
                 if s.get("sub") else ""))
    else:
        q = f'<div class="q">{html.escape(s["question"])}</div>' if s.get("question") else ""
        body = f'<div class="kicker">{html.escape(s["kicker"])}</div><div class="p">{rich(s["text"])}</div>{q}'
    swipe = "" if s.get("last") else '<div class="swipe">Geser <i>→</i></div>'
    foot = (f'<div class="foot"><div class="brand">TalentaLab<span>Trivia</span></div>'
            f'<div class="src">{html.escape(credit)}</div>{swipe}</div>')
    css = (CSS.replace("%(anton)s", rel(ASSETS / "fonts/Anton-Regular.ttf"))
           .replace("%(inter)s", rel(ASSETS / "fonts/Inter-Variable.ttf")))
    txt_style = f' style="top:{s["top_h"] + 50}px"' if s.get("top_h") else ""
    # clean_top: gambar sudah punya judul sendiri di pojok atas, jadi logo dan nomor halaman tidak ditumpuk
    head = "" if s.get("clean_top") else (f'<img class="lockup" src="{rel(lock)}" alt="TalentaLab">'
                                          f'<div class="pg">{page}/{total}</div>')
    cls = f"slide {bg}" + ("" if top else " notop")
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="{cls}">{panel}{head}'
            f'<div class="txt"{txt_style}>{body}</div>{foot}</div></body></html>')


def save(out, data, tries=10):
    # Di Windows, file yang sedang dibuka viewer/Explorer kadang terkunci sesaat
    for i in range(tries):
        try:
            out.write_bytes(data)
            return
        except OSError:
            if i == tries - 1:
                raise
            time.sleep(0.5)


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    HTML_DIR.mkdir(exist_ok=True)
    problems = 0
    with sync_playwright() as p:
        browser = buka_browser(p)
        page = browser.new_page(viewport={"width": W, "height": H})
        for series, slides in SERIES.items():
            for i, s in enumerate(slides):
                if flt not in s["file"]:
                    continue
                f = HTML_DIR / f"{s['file']}.html"
                f.write_text(slide(s, i + 1, len(slides)), encoding="utf-8")
                page.goto(f.as_uri())
                page.evaluate("document.fonts.ready")
                page.wait_for_load_state("networkidle")
                res = page.evaluate(FIT_JS)
                out = EXPORT / series / f"{s['file']}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                save(out, page.locator(".slide").screenshot())
                problems += bool(res["warn"])
                flag = "  !! " + "; ".join(res["warn"]) if res["warn"] else ""
                print(f"{out.relative_to(HASIL)}  teks={res['fs']}px{flag}")
        browser.close()
    print(f"selesai, {problems} file perlu dicek" if problems else "selesai, semua teks muat")


if __name__ == "__main__":
    main()
