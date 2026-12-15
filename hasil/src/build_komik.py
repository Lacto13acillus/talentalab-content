"""Render komik akhir pekan Talentaboys (hari ke-7) ke hasil/export/.

Format: slide 1 = komik utuh 3 panel, slide 2-4 = tiap panel ukuran besar,
slide 5 (opsional, episode perkenalan) = kenalan sama geng Talentaboys.
Semua gambar vektor dari komik_art.py, naskah panel di komik_eps.py.

Jalankan:  python hasil/src/build_komik.py [filter]
"""
import sys

from browser_util import buka_browser  # noqa: E402
from playwright.sync_api import sync_playwright

from build import ASSETS, EXPORT, HASIL, HTML_DIR, ROOT, rel
from build_trivia import save
from komik_art import OUT, alent, coach, gendut, ibu, place, scout
from komik_eps import EPISODES

W, H = 1080, 1350
PW = 960

CSS = """
@font-face{font-family:Bangers;src:url(%(bangers)s)}
@font-face{font-family:Anton;src:url(%(anton)s)}
@font-face{font-family:'Patrick Hand';src:url(%(patrick)s)}
@font-face{font-family:Inter;src:url(%(inter)s);font-weight:100 900}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000}
.slide{position:relative;width:1080px;height:1350px;overflow:hidden;background:#0A0D0B;color:#fff;font-family:Inter,sans-serif}
.slide:before{content:"";position:absolute;inset:0;opacity:.07;
  background-image:radial-gradient(#C8FF2E 1.6px,transparent 1.8px);background-size:22px 22px}
.top{position:absolute;left:60px;right:60px;top:44px;display:flex;align-items:flex-end;justify-content:space-between}
.logo{font:400 84px/.9 Bangers;color:#C8FF2E;letter-spacing:2px;transform:rotate(-2deg);transform-origin:left bottom;
  text-shadow:4px 4px 0 #000,-2px -2px 0 #000,2px -2px 0 #000,-2px 2px 0 #000}
.ep{font:600 26px/1.2 Inter;color:#C3CBC5;text-align:right;padding-bottom:6px}
.ep b{display:block;color:#C8FF2E;font-weight:800;font-size:20px;letter-spacing:.22em;text-transform:uppercase;margin-bottom:6px}
.pn{position:absolute;left:60px;display:block;border-radius:6px;box-shadow:10px 10px 0 #C8FF2E}
.foot{position:absolute;left:60px;right:60px;bottom:44px;display:flex;align-items:center;justify-content:space-between}
.foot img{height:40px;display:block}
.foot span{font:600 24px/1 Inter;color:#C3CBC5}
.foot span b{color:#C8FF2E}
"""


def page(body):
    css = CSS % dict(anton=rel(ASSETS / "fonts" / "Anton-Regular.ttf"), bangers=rel(ASSETS / "fonts" / "Bangers-Regular.ttf"),
                     patrick=rel(ASSETS / "fonts" / "PatrickHand-Regular.ttf"),
                     inter=rel(ASSETS / "fonts" / "Inter-Variable.ttf"))
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="slide">{body}</div></body></html>'


def panel_svg(fn, w, h, top):
    return (f'<svg class="pn" style="top:{top}px" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<defs><clipPath id="c{top}"><rect width="{w}" height="{h}"/></clipPath></defs>'
            f'<g clip-path="url(#c{top})">{fn(w, h)}</g>'
            f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="none" stroke="{OUT}" stroke-width="6"/></svg>')


def header(ep, right):
    return (f'<div class="top"><div class="logo">TALENTABOYS</div>'
            f'<div class="ep"><b>Komik akhir pekan · Ep. {ep["ep"]}</b>{right}</div></div>')


def footer(right):
    logo = rel(ROOT / "logo-lockup-white.svg")
    return f'<div class="foot"><img src="{logo}"><span>{right}</span></div>'


def full_slide(ep):
    ph, gap, top = 328, 24, 186
    panels = "".join(panel_svg(fn, PW, ph, top + i * (ph + gap)) for i, fn in enumerate(ep["panels"]))
    return page(header(ep, ep["title"]) + panels + footer("Geser untuk versi besar <b>→</b>"))


def panel_slide(ep, i, n):
    fn = ep["panels"][i]
    body = header(ep, ep["title"]) + panel_svg(fn, PW, 1000, 196)
    more = "Geser <b>→</b>" if i < n - 1 or ep.get("sheet") else "Tag temen lo <b>↓</b>"
    return page(body + footer(f"{i + 1}/{n} &nbsp;·&nbsp; {more}"))


SHEET_CSS = """
.k{position:absolute;left:60px;top:56px;font:800 24px/1 Inter;letter-spacing:.24em;color:#8C968F}
.nm{position:absolute;left:52px;top:92px;font:400 150px/.9 Bangers;color:#C8FF2E;letter-spacing:3px;transform:rotate(-2deg)}
.tg{position:absolute;right:60px;top:150px;font:400 34px/1.1 'Patrick Hand';color:#E9E4D6;text-align:right}
.card{position:absolute;left:60px;right:60px;top:240px;height:600px;background:#F3ECDC;border-radius:28px;border:5px solid #1B1B1B;
  box-shadow:10px 10px 0 #C8FF2E}
.card svg{position:absolute;left:30px;top:30px}
.facts{position:absolute;left:420px;right:40px;top:44px}
.facts div{margin-bottom:22px}
.facts b{display:block;font:800 17px/1 Inter;letter-spacing:.2em;color:#8A7F6A;margin-bottom:6px}
.facts span{white-space:nowrap;font:400 33px/1.1 'Patrick Hand';color:#1B1B1B}
.gk{position:absolute;left:60px;top:880px;font:800 22px/1 Inter;letter-spacing:.24em;color:#8C968F}
.row{position:absolute;left:60px;right:60px;top:918px;display:flex;gap:18px}
.mate{flex:1;height:340px;background:#1A1F1C;border-radius:22px;border:1px solid rgba(255,255,255,.09);text-align:center;position:relative}
.mate svg{display:block;margin:14px auto 0}
.mate b{display:block;font:400 34px/1 'Patrick Hand';color:#C8FF2E;margin-top:4px}
.mate span{display:block;font:400 22px/1.15 'Patrick Hand';color:#C3CBC5;margin-top:4px}
"""


def sheet_slide(ep, n):
    big = (f'<svg width="380" height="540" viewBox="-190 -130 380 540">'
           f'{place(alent, 0, 0, 1.0, expr="grin", arms=(150, 150), arm_len=(104, 104))}</svg>')
    facts = [("POSISI", "Gelandang, anak akademi U-14"), ("NOMOR PUNGGUNG", "7, biar kayak idolanya"),
             ("CITA-CITA", "Jadi pemain pro. Gas terus!"), ("KELEBIHAN", "Semangatnya nggak ada obat"),
             ("KEKURANGAN", "Omongan coach ditelan mentah-mentah"), ("CIRI KHAS", "Kaus kaki kiri hobi melorot")]
    fx = "".join(f"<div><b>{k}</b><span>{v}</span></div>" for k, v in facts)

    def mate(fn, name, desc, **kw):
        svg = f'<svg width="200" height="230" viewBox="-120 -120 240 276">{place(fn, 0, 0, .78, **kw)}</svg>'
        return f'<div class="mate">{svg}<b>{name}</b><span>{desc}</span></div>'

    row = (mate(gendut, "Gendut", "kiper, temen<br>paling jujur")
           + mate(coach, "Coach Bams", "galak, tapi<br>sebenarnya sayang")
           + mate(scout, "Om Scout", "misterius,<br>hobi nyatet")
           + mate(ibu, "Ibu", "jawabannya<br>nggak ketebak"))
    body = (f'<style>{SHEET_CSS}</style><div class="k">KENALIN NIH,</div><div class="nm">ALENT</div>'
            f'<div class="tg">bintang utama<br>komik Talentaboys</div>'
            f'<div class="card">{big}<div class="facts">{fx}</div></div>'
            f'<div class="gk">GENG-NYA ALENT</div><div class="row">{row}</div>')
    return page(body)


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    HTML_DIR.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = buka_browser(pw)
        pg = browser.new_page(viewport={"width": W, "height": H})
        for series, ep in EPISODES.items():
            n = len(ep["panels"])
            jobs = [("s01-komik", full_slide(ep))]
            jobs += [(f"s{i + 2:02d}-panel{i + 1}", panel_slide(ep, i, n)) for i in range(n)]
            if ep.get("sheet"):
                jobs.append((f"s{n + 2:02d}-kenalan", sheet_slide(ep, n)))
            for name, doc in jobs:
                fname = f"{ep['prefix']}-{name}"
                if flt not in fname:
                    continue
                f = HTML_DIR / f"{fname}.html"
                f.write_text(doc, encoding="utf-8")
                pg.goto(f.as_uri())
                pg.evaluate("document.fonts.ready")
                pg.wait_for_load_state("networkidle")
                out = EXPORT / series / f"{fname}.png"
                out.parent.mkdir(parents=True, exist_ok=True)
                save(out, pg.locator(".slide").screenshot())
                print(out.relative_to(HASIL))
        browser.close()


if __name__ == "__main__":
    main()
