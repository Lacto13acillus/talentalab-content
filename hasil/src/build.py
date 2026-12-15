"""Render semua aset minggu 1 ke hasil/export/.

Jalankan dari folder mana saja:  python3 hasil/src/build.py [filter]
Butuh Google Chrome terpasang (dipakai lewat Playwright, channel="chrome").
Sumber HTML tiap slide ikut disimpan di hasil/src/html/ untuk dicek atau diedit.
"""
import html
import os
import re
import sys
from pathlib import Path

from browser_util import buka_browser  # noqa: E402
from playwright.sync_api import sync_playwright

from content import DAYS, EXTRAS

SRC = Path(__file__).resolve().parent
HASIL = SRC.parent
ROOT = HASIL.parent
ASSETS = HASIL / "assets"
HTML_DIR = SRC / "html"
EXPORT = HASIL / "export"

INK, INK3, LIME, LIME2 = "#0A0D0B", "#151B17", "#C8FF2E", "#A6E01A"
PITCH_A, PITCH_B, RED = "#13361F", "#164026", "#E53935"


def rel(p):
    return Path(os.path.relpath(p, HTML_DIR)).as_posix()


ICON_CACHE = {}


def icon(name, size, color="currentColor"):
    if name not in ICON_CACHE:
        ICON_CACHE[name] = (ASSETS / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    svg = ICON_CACHE[name]
    return svg.replace("<svg ", f'<svg width="{size}" height="{size}" style="color:{color};display:block" ', 1)


def esc(t):
    return html.escape(t, quote=False)


def mark(t):
    t = esc(t)
    t = re.sub(r"\*(.+?)\*", r'<span class="lw">\1</span>', t)
    return re.sub(r"~(.+?)~", r'<span class="ow">\1</span>', t)


CSS = """
@font-face{font-family:Anton;src:url(%(anton)s)}
@font-face{font-family:Inter;src:url(%(inter)s);font-weight:100 900}
:root{--ink:#0A0D0B;--ink2:#0F1411;--ink3:#151B17;--lime:#C8FF2E;--lime2:#A6E01A;--white:#FFFFFF;
--soft:#C3CBC5;--mut:#8C968F;--line:rgba(255,255,255,.09);--card:rgba(255,255,255,.04);--onlime:#1C2410}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#000}
.slide{position:relative;overflow:hidden;background:linear-gradient(180deg,var(--ink) 0%,var(--ink2) 100%);color:var(--white);
  font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide.L{background:var(--lime);color:var(--ink)}
.motif{position:absolute;object-fit:contain;pointer-events:none}
.L .motif{opacity:.6}
.lockup{position:absolute;left:72px;top:72px;height:56px;display:block}
.pg{position:absolute;right:72px;top:86px;font:600 24px/1 Inter;color:var(--mut);letter-spacing:.06em}
.L .pg{color:var(--onlime)}
.wm{position:absolute;left:0;right:0;bottom:52px;text-align:center;font:600 22px/1 Inter;color:var(--mut)}
.L .wm{color:var(--onlime)}
.swipe{position:absolute;left:72px;bottom:52px;font:600 22px/1 Inter;color:var(--soft)}
.content{position:absolute;left:72px;right:72px;top:176px;bottom:128px;display:flex;flex-direction:column}
.kicker{display:flex;align-items:center;gap:16px;font:700 24px/1 Inter;letter-spacing:.24em;text-transform:uppercase;color:var(--lime)}
.kicker:before{content:"";width:28px;height:2px;background:currentColor;flex:none}
.L .kicker{color:var(--ink)}
.h{font-family:Anton;font-weight:400;text-transform:uppercase;line-height:.95;letter-spacing:.005em;overflow-wrap:normal}
.lw{color:var(--lime)}
.L .lw{color:var(--ink)}
.ow{color:transparent;-webkit-text-stroke:2px rgba(255,255,255,.85)}
.sub{font:800 48px/1.15 Inter;color:var(--white)}
.L .sub{color:var(--ink)}
.body{font:500 32px/1.45 Inter;color:var(--soft)}
.card{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:36px 40px}
.ibox{background:var(--lime);color:var(--ink);border-radius:16px;display:flex;align-items:center;justify-content:center;flex:none}
.L .ibox{background:var(--ink);color:var(--lime)}
.num{font-family:Anton;color:var(--lime);line-height:.86;letter-spacing:.01em}
.grow{flex:1 1 auto;min-height:0;display:flex;align-items:center;justify-content:center}
.tag{font:600 22px/1 Inter;color:var(--mut);letter-spacing:.04em}
.lab{font:700 22px/1.2 Inter;letter-spacing:.16em;text-transform:uppercase;color:var(--soft)}
.L .lab{color:var(--ink)}
.bul{display:flex;flex-direction:column;gap:22px}
.bul div{display:flex;align-items:center;gap:20px;font:500 32px/1.3 Inter;color:var(--white)}
.dot{width:48px;height:48px;border-radius:50%;background:rgba(200,255,46,.14);color:var(--lime);display:flex;align-items:center;justify-content:center;flex:none}
"""

FIT_JS = """
() => {
  const warn = [];
  const content = document.querySelector('.content');
  const over = () => (content && content.scrollHeight > content.clientHeight + 1) ||
    [...document.querySelectorAll('.grow')].some(g => g.scrollHeight > g.clientHeight + 1 ||
      [...g.children].some(c => c.getBoundingClientRect().top < g.getBoundingClientRect().top - 1));
  for (const el of document.querySelectorAll('.fit')) {
    let fs = +el.dataset.fs; const min = +el.dataset.min, lines = +el.dataset.lines;
    const bad = () => el.scrollWidth > el.clientWidth + 1 ||
      el.getBoundingClientRect().height > lines * fs * 0.95 + 8 || over();
    el.style.fontSize = fs + 'px';
    while (bad() && fs > min) { fs -= 2; el.style.fontSize = fs + 'px'; }
    if (bad()) warn.push('headline tidak muat pada ukuran minimum ' + min + 'px');
    el.dataset.final = fs;
  }
  if (over()) warn.push('konten melebihi area aman');
  const slide = document.querySelector('.slide').getBoundingClientRect();
  for (const t of document.querySelectorAll('.content *, .pg')) {
    const r = t.getBoundingClientRect();
    if (r.width && (r.left < slide.left + 71 || r.right > slide.right - 71) && !t.closest('.bleed'))
      warn.push('elemen keluar margin: ' + (t.className || t.tagName) + ' ' + Math.round(r.left) + '-' + Math.round(r.right));
  }
  return {warn: [...new Set(warn)], sizes: [...document.querySelectorAll('.fit')].map(e => +e.dataset.final)};
}
"""


def headline(text, fs, mn, lines=3, extra=""):
    return f'<div class="h fit" data-fs="{fs}" data-min="{mn}" data-lines="{lines}" style="font-size:{fs}px;{extra}">{mark(text)}</div>'


def ibox(name, size=112, isize=None):
    return f'<div class="ibox" style="width:{size}px;height:{size}px">{icon(name, isize or int(size * .56))}</div>'


# ---------- visual ----------

def v_icons(names, size=120):
    return f'<div style="display:flex;gap:24px">{"".join(ibox(n, size) for n in names)}</div>'


def v_score():
    return ('<div style="display:flex;align-items:center;gap:36px;font-family:Anton;font-size:300px;line-height:1">'
            '<span class="ow" style="-webkit-text-stroke:3px rgba(255,255,255,.85)">3-2</span>'
            '<span style="color:var(--lime)">?</span></div>')


def v_quote(text, ic):
    return (f'<div class="card" style="width:100%;position:relative;padding:44px 48px 48px">'
            f'<div style="font-family:Anton;font-size:140px;line-height:.7;color:var(--lime);height:64px">“</div>'
            f'<div style="font:600 38px/1.4 Inter;color:var(--white);margin-top:12px;padding-right:130px">{esc(text)}</div>'
            f'<div style="position:absolute;right:40px;bottom:40px">{ibox(ic, 104)}</div></div>')


def v_icon_cards(items):
    cards = "".join(
        f'<div class="card" style="flex:1;padding:36px 24px;display:flex;flex-direction:column;align-items:center;gap:24px;text-align:center">'
        f'{icon(n, 76, LIME)}<div style="font:700 30px/1.25 Inter">{esc(t)}</div></div>' for n, t in items)
    return f'<div style="display:flex;gap:20px;width:100%;align-items:stretch">{cards}</div>'


def v_stairs():
    w, h, n = 640, 300, 5
    sw = w / n
    rects = "".join(
        f'<rect x="{i * sw + 4:.0f}" y="{h - (i + 1) * h / n:.0f}" width="{sw - 8:.0f}" height="{(i + 1) * h / n:.0f}" rx="10" fill="{INK}" opacity="{.35 + .65 * (i + 1) / n:.2f}"/>'
        for i in range(n))
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{rects}</svg>'


def v_two_stairs():
    def stairs(n, total, color, label, w=360, h=260):
        sw = w / total
        r = "".join(
            f'<rect x="{i * sw + 4:.0f}" y="{h - (i + 1) * h / total:.0f}" width="{sw - 8:.0f}" height="{(i + 1) * h / total:.0f}" rx="10" '
            f'fill="{color if i < n else "none"}" stroke="{"none" if i < n else "rgba(255,255,255,.18)"}" stroke-width="2" stroke-dasharray="8 8"/>'
            for i in range(total))
        return (f'<div style="display:flex;flex-direction:column;gap:20px;align-items:flex-start">'
                f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{r}</svg><div class="lab">{label}</div></div>')
    return (f'<div style="display:flex;gap:72px;align-items:flex-end">{stairs(2, 4, "rgba(255,255,255,.35)", "Bulan lalu")}'
            f'{stairs(3, 4, LIME, "Sekarang")}</div>')


def v_bars(items, axis, h=240):
    bars = ""
    for label, frac, kind in items:
        style = {"lime": "background:var(--lime)", "white": "background:rgba(255,255,255,.85)",
                 "ghost": "border:3px dashed rgba(255,255,255,.4)"}[kind]
        q = ('<div style="font-family:Anton;font-size:120px;line-height:1;color:var(--lime);text-align:center;margin-bottom:12px">?</div>'
             if kind == "ghost" else "")
        bars += (f'<div style="display:flex;flex-direction:column;align-items:center;gap:18px;width:200px">'
                 f'<div style="width:100%">{q}'
                 f'<div style="height:{int(h * frac)}px;border-radius:14px 14px 6px 6px;{style}"></div></div>'
                 f'<div class="lab" style="text-align:center">{esc(label)}</div></div>')
    foot = (f'<div style="display:flex;justify-content:space-between;width:100%;margin-top:20px">'
            f'<span class="tag">{esc(axis)}</span><span class="tag">contoh</span></div>') if axis else ""
    return f'<div style="display:flex;flex-direction:column;align-items:center"><div style="display:flex;gap:64px;align-items:flex-end">{bars}</div>{foot}</div>'


def v_lines():
    w, h = 900, 300
    fast = "M20,270 C140,150 220,70 360,60 S700,58 880,56"
    slow = "M20,270 C260,262 420,230 560,150 S780,48 880,40"
    return (f'<div style="width:100%"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<line x1="20" y1="280" x2="880" y2="280" stroke="rgba(255,255,255,.18)" stroke-width="2"/>'
            f'<path d="{fast}" fill="none" stroke="rgba(255,255,255,.7)" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="{slow}" fill="none" stroke="{LIME}" stroke-width="8" stroke-linecap="round"/></svg>'
            f'<div style="display:flex;gap:40px;margin-top:16px;align-items:center">'
            f'<span class="lab" style="display:flex;align-items:center;gap:12px"><i style="width:32px;height:6px;border-radius:3px;background:rgba(255,255,255,.7)"></i>Cepat di awal</span>'
            f'<span class="lab" style="display:flex;align-items:center;gap:12px"><i style="width:32px;height:8px;border-radius:4px;background:var(--lime)"></i>Pelan, lalu menyusul</span>'
            f'<span class="tag" style="margin-left:auto">usia → · contoh</span></div></div>')


def v_trend():
    w, h = 900, 300
    pts = [(40, 250), (200, 222), (360, 200), (520, 150), (680, 118), (860, 60)]
    path = "M" + " L".join(f"{x},{y}" for x, y in pts)
    grid = "".join(f'<line x1="20" y1="{y}" x2="880" y2="{y}" stroke="rgba(255,255,255,.07)" stroke-width="2"/>' for y in (60, 130, 200, 270))
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="{INK}" stroke="{LIME}" stroke-width="5"/>' for x, y in pts)
    return (f'<div style="width:100%"><svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">{grid}'
            f'<path d="{path}" fill="none" stroke="{LIME}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>{dots}</svg>'
            f'<div style="display:flex;justify-content:space-between;margin-top:14px"><span class="tag">catatan tiap bulan →</span><span class="tag">contoh</span></div></div>')


def v_checklist(ic, items):
    rows = "".join(f'<div><span class="dot">{icon("check", 26)}</span>{esc(t)}</div>' for t in items)
    return (f'<div class="card" style="width:100%;display:flex;gap:40px;align-items:flex-start">'
            f'<div class="bul" style="flex:1">{rows}</div>{ibox(ic, 112)}</div>')


def v_myth_fact_cols():
    return ('<div style="display:flex;gap:20px;width:100%">'
            f'<div class="card" style="flex:1;display:flex;justify-content:space-between;align-items:center;padding:32px 36px">'
            f'<span class="h" style="font-size:64px">Mitos</span>{icon("x", 56, RED)}</div>'
            f'<div style="flex:1;background:var(--lime);color:var(--ink);border-radius:26px;display:flex;justify-content:space-between;align-items:center;padding:32px 36px">'
            f'<span class="h" style="font-size:64px">Fakta</span>{icon("check", 56, INK)}</div></div>')


ASPECTS = [("Teknik", "soccer-ball"), ("Taktik", "strategy"), ("Fisik", "timer"), ("Mental", "brain"), ("Sikap", "handshake")]


def v_aspect_row():
    cells = "".join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:16px">{ibox(ic, 112)}'
                    f'<div class="lab">{n}</div></div>' for n, ic in ASPECTS)
    return f'<div style="display:flex;justify-content:space-between;width:100%">{cells}</div>'


def v_check_row():
    cells = "".join(f'<div class="card" style="width:152px;height:152px;padding:0;display:flex;align-items:center;justify-content:center">'
                    f'{icon("check-circle", 72, LIME)}</div>' for _ in range(5))
    return f'<div style="display:flex;justify-content:space-between;width:100%">{cells}</div>'


def v_aspect_ring():
    import math
    r, c, s = 190, 250, 116
    nodes = ""
    for i, (n, ic) in enumerate(ASPECTS):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        x, y = c + r * math.cos(a) - s / 2, c + r * math.sin(a) - s / 2
        nodes += (f'<div style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{s}px;height:{s}px;border-radius:50%;'
                  f'background:var(--ink);color:var(--lime);display:flex;align-items:center;justify-content:center">{icon(ic, 56)}</div>')
    return (f'<div style="position:relative;width:{2 * c}px;height:{2 * c}px">'
            f'<svg width="{2 * c}" height="{2 * c}" style="position:absolute;inset:0"><circle cx="{c}" cy="{c}" r="{r}" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="4 12" stroke-linecap="round"/></svg>{nodes}</div>')


def v_position_cycle():
    labels = [("Kiper", 0, 210), ("Bek", 210, 0), ("Gelandang", 420, 210), ("Penyerang", 210, 420)]
    pills = "".join(f'<div style="position:absolute;left:{x + 90}px;top:{y + 36}px;transform:translate(-50%,-50%);border:3px solid var(--ink);'
                    f'border-radius:999px;padding:14px 28px;font:800 30px/1 Inter;white-space:nowrap;background:var(--lime)">{n}</div>'
                    for n, x, y in labels)
    return (f'<div style="position:relative;width:600px;height:500px">'
            f'<svg width="600" height="500" style="position:absolute;inset:0"><defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>'
            f'<path d="M300,60 A190,190 0 0 1 494,236" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/>'
            f'<path d="M490,280 A190,190 0 0 1 306,440" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/>'
            f'<path d="M260,440 A190,190 0 0 1 106,282" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/>'
            f'<path d="M106,236 A190,190 0 0 1 260,60" fill="none" stroke="{INK}" stroke-width="5" marker-end="url(#ah)"/></svg>{pills}</div>')


def v_ribbon(words):
    txt = '<span style="font-size:.5em;vertical-align:.32em;margin:0 22px">◆</span>'.join(words)
    return (f'<div class="bleed" style="width:1200px;margin-left:-132px;transform:rotate(-2deg);background:var(--lime);color:var(--ink);'
            f'padding:30px 0;text-align:center;font-family:Anton;font-size:54px;line-height:1;text-transform:uppercase;white-space:nowrap">{txt}</div>')


# Lapangan 105 x 68 m (Laws of the Game, IFAB), tampak atas, serangan ke kanan.
ZONES = {"kiper": (0.6, 13.84, 16.5, 54.16), "bek": (18, 1.2, 37, 66.8),
         "gelandang": (38.5, 1.2, 67, 66.8), "penyerang": (68.5, 1.2, 104.4, 66.8)}
ZONE_LABEL = {"kiper": "Kiper", "bek": "Bek", "gelandang": "Gelandang", "penyerang": "Penyerang"}


def v_pitch(active, width=936, labels=True):
    k = width / 105
    H = 68 * k
    m = lambda v: f"{v * k:.1f}"
    stripes = "".join(f'<rect x="{m(i * 105 / 8)}" y="0" width="{m(105 / 8 + .05)}" height="{H:.1f}" fill="{PITCH_A if i % 2 else PITCH_B}"/>' for i in range(8))
    ln = 'fill="none" stroke="rgba(255,255,255,.8)" stroke-width="3"'
    marks = (f'<rect x="{m(0)}" y="{m(0)}" width="{m(105)}" height="{m(68)}" {ln}/>'
             f'<line x1="{m(52.5)}" y1="0" x2="{m(52.5)}" y2="{m(68)}" {ln}/>'
             f'<circle cx="{m(52.5)}" cy="{m(34)}" r="{m(9.15)}" {ln}/><circle cx="{m(52.5)}" cy="{m(34)}" r="4" fill="#fff"/>')
    for side in (0, 1):
        x = (lambda v: 105 - v) if side else (lambda v: v)
        pa = (min(x(0), x(16.5)), 13.84, 16.5, 40.32)
        ga = (min(x(0), x(5.5)), 24.84, 5.5, 18.32)
        marks += (f'<rect x="{m(pa[0])}" y="{m(pa[1])}" width="{m(pa[2])}" height="{m(pa[3])}" {ln}/>'
                  f'<rect x="{m(ga[0])}" y="{m(ga[1])}" width="{m(ga[2])}" height="{m(ga[3])}" {ln}/>'
                  f'<circle cx="{m(x(11))}" cy="{m(34)}" r="4" fill="#fff"/>')
        sweep = 0 if side else 1
        marks += f'<path d="M{m(x(16.5))},{m(34 - 7.31)} A{m(9.15)},{m(9.15)} 0 0 {sweep} {m(x(16.5))},{m(34 + 7.31)}" {ln}/>'
    zones = texts = ""
    for z, (x1, y1, x2, y2) in ZONES.items():
        on = z == active
        fill = LIME if on else "rgba(255,255,255,.2)"
        op = ".88" if on else "1"
        zones += f'<rect x="{m(x1)}" y="{m(y1)}" width="{m(x2 - x1)}" height="{m(y2 - y1)}" rx="12" fill="{fill}" opacity="{op}"/>'
        if labels:
            tx, ty = (x1 + x2) / 2, y2 - 4
            col = INK if on else "#FFFFFF"
            texts += (f'<text x="{m(tx)}" y="{m(ty)}" text-anchor="middle" dominant-baseline="middle" font-family="Inter" font-weight="800" '
                      f'font-size="{max(18, width / 40):.0f}" letter-spacing="2" fill="{col}">{ZONE_LABEL[z].upper()}</text>')
    return (f'<svg width="{width}" height="{H:.0f}" viewBox="0 0 {width} {H:.1f}" style="border-radius:18px;display:block">'
            f'<clipPath id="pc"><rect width="{width}" height="{H:.1f}" rx="18"/></clipPath><g clip-path="url(#pc)">{stripes}'
            f'{zones}{marks}{texts}</g></svg>')


VISUALS = dict(icons=v_icons, score=v_score, quote=v_quote, icon_cards=v_icon_cards, stairs=v_stairs,
               two_stairs=v_two_stairs, bars=v_bars, lines=v_lines, trend=v_trend, checklist=v_checklist,
               myth_fact_cols=v_myth_fact_cols, aspect_row=v_aspect_row, check_row=v_check_row,
               aspect_ring=v_aspect_ring, position_cycle=v_position_cycle, ribbon=v_ribbon, pitch=v_pitch)


def visual(spec, **kw):
    if not spec:
        return ""
    return VISUALS[spec[0]](*spec[1:], **kw)


# ---------- template ----------

def frame(bg, w, h, inner, page=None, motif=None, swipe=False, lockup_top=72):
    lock = ROOT / ("logo-lockup-ink.svg" if bg == "L" else "logo-lockup-white.svg")
    css = (CSS.replace("%(anton)s", rel(ASSETS / "fonts/Anton-Regular.ttf"))
           .replace("%(inter)s", rel(ASSETS / "fonts/Inter-Variable.ttf")))
    mot_src = rel(ASSETS / ("motif-swoosh-lime2.png" if bg == "L" else "motif-swoosh-ink3.png"))
    mot = f'<img class="motif" src="{mot_src}" style="{motif}" alt="">' if motif else ""
    pg = f'<div class="pg">{page}</div>' if page else ""
    sw = '<div class="swipe">geser →</div>' if swipe else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>'
            f'<div class="slide {bg}" style="width:{w}px;height:{h}px">{mot}'
            f'<img class="lockup" src="{rel(lock)}" style="top:{lockup_top}px" alt="TalentaLab">{pg}{inner}{sw}'
            f'<div class="wm">TalentaLab</div></div></body></html>')


MOTIF_COVER = "width:1100px;height:940px;right:-300px;bottom:-230px"
MOTIF_END = "width:980px;height:838px;right:-320px;bottom:-260px"


def t1(s, page):
    sub = f'<div class="sub" style="margin-top:40px">{esc(s["sub"])}</div>' if s.get("sub") else ""
    after = f'<div class="sub" style="margin-top:28px;color:var(--soft)">{esc(s["sub_after"])}</div>' if s.get("sub_after") else ""
    mt = "24px" if sub else "40px"
    inner = (f'<div class="content"><div class="kicker">{esc(s["kicker"])}</div>{sub}'
             f'{headline(s["headline"], 160, 110, extra="margin-top:" + mt)}{after}'
             f'<div class="grow" style="align-items:flex-end;padding:40px 0 24px">{visual(s.get("visual"))}</div></div>')
    return frame("G", 1080, 1350, inner, page, MOTIF_COVER, swipe=True)


def t2(s, page):
    num = f'<div class="num" style="font-size:220px">{s["num"]}</div>' if s.get("num") else ""
    kick = f'<div class="kicker" style="margin-bottom:28px">{esc(s["kicker"])}</div>' if s.get("kicker") else ""
    body = f'<div class="card body" style="margin-top:40px">{esc(s["body"])}</div>' if s.get("body") else ""
    vis = visual(s.get("visual"))
    inner = (f'<div class="content">{kick}{num}{headline(s["headline"], 120, 84, extra="margin-top:" + ("28px" if num else "0"))}'
             f'{body}<div class="grow" style="padding-top:36px">{vis}</div></div>')
    return frame("G", 1080, 1350, inner, page)


def t3(s, page):
    vis = visual(s.get("visual"))
    inner = (f'<div class="content" style="gap:28px">'
             f'<div class="card" style="padding:40px 44px"><div style="display:flex;justify-content:space-between;align-items:center">'
             f'<div class="kicker" style="color:var(--soft)">Mitos {s["n"]}</div>{icon("x", 64, RED)}</div>'
             f'<div style="font:800 46px/1.2 Inter;margin-top:28px">“{esc(s["myth"])}”</div></div>'
             f'<div style="background:var(--lime);color:var(--ink);border-radius:26px;padding:40px 44px">'
             f'<div style="display:flex;justify-content:space-between;align-items:center"><div class="kicker" style="color:var(--ink)">Fakta</div>{icon("check", 64, INK)}</div>'
             f'<div style="font:600 36px/1.4 Inter;margin-top:24px;color:var(--ink)">{esc(s["fact"])}</div></div>'
             f'<div class="grow">{vis}</div></div>')
    return frame("G", 1080, 1350, inner, page)


def t4(s, page):
    inner = (f'<div class="content"><div class="kicker">Posisi</div>'
             f'{headline("*" + s["name"] + "*", 140, 110, lines=1, extra="margin-top:20px")}'
             f'<div style="margin-top:32px;align-self:center">{v_pitch(s["zone"], width=840)}</div>'
             f'<div class="card" style="margin-top:32px"><div style="font:800 38px/1.25 Inter">{esc(s["role"])}</div>'
             f'<div class="body" style="margin-top:16px">{esc(s["fit_text"])}</div></div></div>')
    return frame("G", 1080, 1350, inner, page)


def t5(s, page):
    bullets = "".join(f'<div><span class="dot">{icon("check", 26)}</span>{esc(b)}</div>' for b in s["bullets"])
    inner = (f'<div class="content"><div style="display:flex;justify-content:space-between;align-items:flex-start">'
             f'<div class="num" style="font-size:300px">{s["num"]}</div>{ibox(s["icon"], 120)}</div>'
             f'{headline(s["name"], 170, 130, lines=1, extra="margin-top:24px")}'
             f'<div class="body" style="margin-top:28px;font-size:34px">{esc(s["body"])}</div>'
             f'<div class="card bul" style="margin-top:40px">{bullets}</div></div>')
    return frame("G", 1080, 1350, inner, page)


def t6(s, page):
    inner = (f'<div class="content">{headline(s["headline"], 140, 96)}'
             f'<div class="sub" style="margin-top:36px;font-size:44px;max-width:860px">{esc(s["question"])}</div>'
             f'<div class="grow">{visual(s.get("visual"))}</div></div>')
    return frame("L", 1080, 1350, inner, page, MOTIF_END)


def t7(s, page):
    after = f'<div class="sub" style="margin-top:36px;color:var(--soft)">{esc(s["sub_after"])}</div>' if s.get("sub_after") else ""
    inner = (f'<div class="content" style="top:400px;bottom:390px">{headline(s["headline"], 150, 104)}{after}'
             f'<div class="grow" style="align-items:flex-end"><div style="width:100%;height:460px;border:3px dashed rgba(255,255,255,.14);border-radius:32px"></div></div></div>')
    page_html = frame("G", 1080, 1920, inner, None, "width:1100px;height:940px;right:-360px;top:-120px", lockup_top=270)
    return page_html.replace('<div class="wm">', '<div class="wm" style="bottom:320px">')


def pin_aspek(s):
    desc = {"Teknik": "Mengontrol, mengoper, menggiring", "Taktik": "Memilih posisi, membaca permainan",
            "Fisik": "Kecepatan, koordinasi, daya tahan", "Mental": "Fokus, bangkit setelah salah",
            "Sikap": "Disiplin, menghargai teman dan lawan"}
    rows = "".join(
        f'<div class="card" style="display:flex;align-items:center;gap:28px;padding:22px 28px">{ibox(ic, 92)}'
        f'<div class="num" style="font-size:72px;width:80px">0{i + 1}</div><div><div class="h" style="font-size:52px">{n}</div>'
        f'<div style="font:500 30px/1.3 Inter;color:var(--soft);margin-top:6px">{desc[n]}</div></div></div>'
        for i, (n, ic) in enumerate(ASPECTS))
    inner = (f'<div class="content" style="right:72px"><div class="kicker">Penilaian pemain muda</div>'
             f'{headline("5 *aspek* menilai ~pemain~ muda", 120, 90, lines=2, extra="margin-top:24px")}'
             f'<div style="display:flex;flex-direction:column;gap:16px;margin-top:40px">{rows}</div></div>')
    return frame("G", 1000, 1500, inner)


def pin_posisi(s):
    roles = [("Kiper", "Menjaga gawang"), ("Bek", "Menghadang serangan"), ("Gelandang", "Menghubungkan lini"), ("Penyerang", "Mencetak gol")]
    cards = "".join(f'<div class="card" style="padding:26px 30px"><div class="h" style="font-size:52px">{n}</div>'
                    f'<div style="font:500 30px/1.3 Inter;color:var(--soft);margin-top:8px">{r}</div></div>' for n, r in roles)
    inner = (f'<div class="content"><div class="kicker">Posisi bermain</div>'
             f'{headline("Mengenal 4 *posisi* di lapangan", 110, 84, lines=2, extra="margin-top:24px")}'
             f'<div style="margin-top:36px;align-self:center">{v_pitch(None, width=780)}</div>'
             f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:32px">{cards}</div>'
             f'<div class="body" style="margin-top:28px;color:var(--soft)">Di usia dini, coba semua posisi.</div></div>')
    return frame("G", 1000, 1500, inner)


TEMPLATES = dict(T1=t1, T2=t2, T3=t3, T4=t4, T5=t5, T6=t6, T7=t7)


def jobs():
    for day, slides in DAYS.items():
        carousel = [s for s in slides if s["tpl"] != "T7"]
        for i, s in enumerate(slides):
            page = f"{i + 1}/{len(carousel)}" if s["tpl"] != "T7" else None
            size = (1080, 1920) if s["tpl"] == "T7" else (1080, 1350)
            yield day, s["file"], TEMPLATES[s["tpl"]](s, page), size
    for s in EXTRAS:
        fn = pin_aspek if s["tpl"] == "PIN_ASPEK" else pin_posisi
        yield s["out"], s["file"], fn(s), (1000, 1500)


def main():
    flt = sys.argv[1] if len(sys.argv) > 1 else ""
    HTML_DIR.mkdir(exist_ok=True)
    problems = 0
    with sync_playwright() as p:
        browser = buka_browser(p)
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        for day, name, doc, (w, h) in jobs():
            if flt not in name:
                continue
            f = HTML_DIR / f"{name}.html"
            f.write_text(doc, encoding="utf-8")
            page.set_viewport_size({"width": w, "height": h})
            page.goto(f.as_uri())
            page.evaluate("document.fonts.ready")
            res = page.evaluate(FIT_JS)
            out = EXPORT / day / f"{name}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            page.locator(".slide").screenshot(path=str(out))
            flag = "  !! " + "; ".join(res["warn"]) if res["warn"] else ""
            problems += bool(res["warn"])
            print(f"{out.relative_to(HASIL)}  headline={res['sizes']}{flag}")
        browser.close()
    print(f"selesai, {problems} file perlu dicek" if problems else "selesai, semua file lolos cek margin dan muat")


if __name__ == "__main__":
    main()
