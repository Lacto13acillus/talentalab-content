"""Naskah visual episode komik Talentaboys.

Tiap panel adalah fungsi (w, h) -> isi SVG. Panel yang sama digambar dua kali:
versi lebar (strip di slide 1, 960x340) dan versi besar (slide 2-4, 960x1000).
"""
from komik_art import (OUT, alent, ball, bubble, caption, gendut, p, place, scout, sfx)

WALL, GRASS, GRASS2, TRIB, TRIB2 = "#F3ECDC", "#A8CF8C", "#97C17A", "#DCD5C3", "#C9C0AA"


def bench(x, y, w):
    return (f'<rect x="{x + 14}" y="{y}" width="8" height="{w * .2:.0f}" fill="{OUT}"/>'
            f'<rect x="{x + w - 22}" y="{y}" width="8" height="{w * .2:.0f}" fill="{OUT}"/>'
            f'<rect x="{x}" y="{y - 12}" width="{w}" height="18" rx="5" fill="#5577A6" stroke="{OUT}" stroke-width="4"/>')


# ---------------- Ep. 1: Ada Scout di Tribun ----------------
def ep1_p1(w, h):
    wide = h < 500
    if wide:
        g0, line = 222, 268
        g = [f'<rect width="{w}" height="{h}" fill="{WALL}"/>',
             f'<rect y="{g0}" width="{w}" height="{h - g0}" fill="{GRASS}"/>',
             f'<path d="M 0 {line} L {w} {line - 10}" stroke="#fff" stroke-width="5"/>',
             f'<path d="M 0 {g0} L {w} {g0}" stroke="{OUT}" stroke-width="4"/>',
             place(scout, 846, 140, .2, sit=True), bench(800, 190, 96),
             place(gendut, 330, 226, .6, expr="side", whisper=True),
             place(alent, 612, 230, .6, expr="yawnshock", arms=(160, 14), arm_len=(112, 88)),
             bubble(150, 20, 400, 98, ["Katanya ada SCOUT", "nonton hari ini..."], (360, 200), fs=32, tw=26),
             caption(20, 20, "15.40\nPEMANASAN", fs=21, pad=14),
             f'<text x="690" y="150" font-family="Bangers" font-size="74" fill="{OUT}" transform="rotate(10 690 150)">!!</text>',
             f'<text x="668" y="300" font-family="Patrick Hand" font-size="26" fill="#6B6B6B" transform="rotate(-6 668 300)">hoaam&#8212;</text>']
        return "".join(g)
    g0, line = 640, 760
    g = [f'<rect width="{w}" height="{h}" fill="{WALL}"/>',
         f'<rect y="{g0}" width="{w}" height="{h - g0}" fill="{GRASS}"/>',
         f'<path d="M 0 {line} L {w} {line - 30}" stroke="#fff" stroke-width="8"/>',
         f'<path d="M 0 {g0} L {w} {g0}" stroke="{OUT}" stroke-width="5"/>',
         place(scout, 520, 510, .34, sit=True), bench(440, 596, 160),
         place(gendut, 300, 690, 1.0, expr="side", whisper=True),
         place(alent, 650, 700, 1.0, expr="yawnshock", arms=(160, 14), arm_len=(116, 88)),
         bubble(60, 150, 600, 200, ["Katanya ada SCOUT", "nonton hari ini..."], (330, 650), fs=54),
         caption(30, 30, "15.40 · PEMANASAN", fs=34),
         f'<text x="770" y="680" font-family="Bangers" font-size="120" fill="{OUT}" transform="rotate(10 770 680)">!!</text>',
         f'<text x="770" y="930" font-family="Patrick Hand" font-size="44" fill="#6B6B6B" transform="rotate(-6 770 930)">hoaam&#8212;</text>']
    return "".join(g)


def stripes(w, h, sw):
    return "".join(f'<rect x="{i * sw}" width="{sw}" height="{h}" fill="{GRASS2}"/>' for i in range(1, int(w / sw) + 1, 2))


def arcs(cx, cy, r0, n=3, gap=34):
    return "".join(f'<path d="M {cx - r0 - i * gap} {cy} A {r0 + i * gap} {r0 + i * gap} 0 0 1 {cx + (r0 + i * gap) * .7:.0f} {cy - (r0 + i * gap) * .7:.0f}" '
                   f'fill="none" stroke="#fff" stroke-width="{7 - i * 1.5}" stroke-linecap="round" opacity="{.95 - i * .25:.2f}"/>'
                   for i in range(n))


def ep1_p2(w, h):
    wide = h < 500
    if wide:
        g = [f'<rect width="{w}" height="{h}" fill="{GRASS}"/>', stripes(w, h, 70),
             arcs(470, 170, 110, gap=24),
             place(alent, 470, 230, .52, rot=196, expr="excite", arms=(130, 140)),
             sfx(720, 130, "SALTO!", fs=86),
             bubble(30, 200, 330, 104, ["LIAT AKU,", "OM SCOUT!!"], (448, 214), fs=32, tw=26),
             bubble(590, 196, 290, 76, ["Bolanya di sini, Lent!"], (w + 10, 250), fs=26, tw=22),
             ball(925, 312, 22),
             caption(20, 20, "PAS TANDING", fs=21, pad=14)]
        return "".join(g)
    g = [f'<rect width="{w}" height="{h}" fill="{GRASS}"/>', stripes(w, h, 120),
         arcs(470, 420, 200, gap=44),
         place(alent, 470, 560, 1.05, rot=196, expr="excite", arms=(130, 140)),
         sfx(750, 720, "SALTO!", fs=150),
         bubble(40, 640, 440, 180, ["LIAT AKU,", "OM SCOUT!!"], (452, 548), fs=58),
         bubble(400, 850, 420, 100, ["Bolanya di sini, Lent!"], (w + 10, 900), fs=36, tw=26),
         ball(915, 965, 40),
         caption(30, 30, "PAS TANDING", fs=34)]
    return "".join(g)


def notebook(x, y, w, h, fs, rot=-3):
    lh = fs * 1.55
    rows = [("15.40 (pemanasan)", "#7A7A7A", .78), ("No. 7:", OUT, 1), ("Pemanasan", OUT, 1), ("malas-malasan.", OUT, 1)]
    lines = "".join(f'<path d="M {x + 10} {y + fs * 1.6 + i * lh:.0f} L {x + w - 10} {y + fs * 1.6 + i * lh:.0f}" stroke="#B9C6DA" stroke-width="2.5"/>'
                    for i in range(int((h - fs) / lh)))
    txt = "".join(f'<text x="{x + w * .14:.0f}" y="{y + fs * 1.45 + i * lh:.0f}" font-family="Patrick Hand" font-size="{fs * k:.0f}" fill="{c}">{t}</text>'
                  for i, (t, c, k) in enumerate(rows))
    tick = (f'<path d="M {x + w * .72:.0f} {y + fs * 1.6 + 3.2 * lh:.0f} l {fs * .35:.0f} {fs * .35:.0f} l {fs * .7:.0f} {-fs * .8:.0f}" '
            f'fill="none" stroke="#D23B3B" stroke-width="{fs * .13:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
    return (f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="#FCFAF3" stroke="{OUT}" stroke-width="6"/>'
            f'{lines}<path d="M {x + w * .1:.0f} {y + 4} L {x + w * .1:.0f} {y + h - 4}" stroke="#E39A9A" stroke-width="3"/>'
            f'{txt}{tick}</g>')


def tribune(w, h, step):
    return f'<rect width="{w}" height="{h}" fill="{TRIB}"/>' + "".join(
        f'<rect y="{y}" width="{w}" height="{step * .22:.0f}" fill="{TRIB2}"/>' for y in range(step // 2, h, step))


def window(x, y, w, h, s):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{GRASS}" stroke="{OUT}" stroke-width="5"/>'
            + f'<g clip-path="inset(0)">{place(alent, x + w * .42, y + h * .62, s, rot=196, expr="excite", arms=(130, 140))}</g>'
            + f'<text x="{x + w * .62:.0f}" y="{y + h * .42:.0f}" font-family="Patrick Hand" font-size="{s * 120:.0f}" fill="{OUT}">liat aku!!</text>')


def ep1_p3(w, h):
    wide = h < 500
    if wide:
        g = [tribune(w, h, 70), window(24, 100, 300, 210, .22),
             notebook(350, 50, 360, 270, 30),
             place(scout, 856, 250, .6, notebook=False),
             bubble(730, 22, 210, 84, ["Oke, cukup."], (850, 200), fs=30, tw=24),
             caption(20, 20, "SEMENTARA ITU, DI TRIBUN...", fs=21, pad=14)]
        return "".join(g)
    g = [tribune(w, h, 120), window(40, 150, 420, 300, .3),
         notebook(90, 520, 580, 420, 50, rot=-4),
         place(scout, 800, 800, 1.05, notebook=False),
         bubble(560, 470, 360, 130, ["Oke, cukup."], (800, 690), fs=56),
         caption(30, 30, "SEMENTARA ITU, DI TRIBUN...", fs=34)]
    return "".join(g)


EPISODES = {
    "m2-d07": dict(
        ep=1, title="Ada Scout di Tribun", prefix="m2d07",
        panels=[ep1_p1, ep1_p2, ep1_p3],
        sheet=True,
    ),
}
