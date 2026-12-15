"""Cetakan karakter komik Talentaboys (SVG vektor).

Semua karakter digambar dengan koordinat lokal: titik (0,0) = pusat kepala,
satuan = piksel pada skala 1 (tinggi badan ~430). Dipakai lewat place().
Garis tebal, kepala bulat, warna rata. Satu ciri khas Alent: kaus kaki kiri melorot.
"""
import math

OUT = "#1B1B1B"
SKIN = "#E6A97A"
JERSEY = "#C8F52A"   # lime jersey Alent (sesuai brief)
LIME = "#C8FF2E"
ORANGE = "#F07C2C"
BROWN = "#8B6646"
BROWN_D = "#4A3626"
NAVY = "#24345A"
TEAL = "#5E9478"
PINK = "#C9696B"
MOUTH = "#8E2323"
SW = 5  # tebal garis


def capsule(x1, y1, x2, y2, w, fill):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{OUT}" '
            f'stroke-width="{w + 2 * SW}" stroke-linecap="round"/>'
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{fill}" '
            f'stroke-width="{w}" stroke-linecap="round"/>')


def limb(sx, sy, ang, length, w, fill, side):
    """ang = derajat dari arah bawah, positif = menjauh dari badan. side -1 kiri layar, +1 kanan."""
    a = math.radians(ang)
    ex, ey = sx + side * length * math.sin(a), sy + length * math.cos(a)
    return capsule(sx, sy, ex, ey, w, fill), (ex, ey)


def place(fn, x, y, s=1.0, rot=0, flip=False, **kw):
    fx = -s if flip else s
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({fx} {s})">{fn(**kw)}</g>'


def p(d, fill, sw=SW, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{OUT}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def circ(cx, cy, r, fill, sw=SW):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{OUT}" stroke-width="{sw}"/>'


def shoe(x, side, y=306, w=34):
    """Sepatu hitam, ujung menghadap ke luar badan."""
    d = (f"M {x - side * 16} {y} Q {x - side * 20} {y + 24} {x - side * 4} {y + 24} "
         f"L {x + side * w} {y + 24} Q {x + side * (w + 4)} {y + 10} {x + side * 14} {y} Z")
    return p(d, OUT, 3)


# ---------- wajah ----------
def face(kind):
    if kind == "shock":
        return (circ(-20, -2, 13, "#fff", 4) + circ(20, -2, 13, "#fff", 4)
                + f'<circle cx="-20" cy="-1" r="5.5" fill="{OUT}"/><circle cx="20" cy="-1" r="5.5" fill="{OUT}"/>'
                + f'<ellipse cx="0" cy="32" rx="7" ry="9" fill="{OUT}"/>')
    if kind == "yawnshock":
        return (circ(-20, -4, 13, "#fff", 4) + circ(20, -4, 13, "#fff", 4)
                + f'<circle cx="-20" cy="-3" r="5.5" fill="{OUT}"/><circle cx="20" cy="-3" r="5.5" fill="{OUT}"/>'
                + f'<ellipse cx="0" cy="34" rx="13" ry="16" fill="{MOUTH}" stroke="{OUT}" stroke-width="4"/>'
                + '<ellipse cx="0" cy="42" rx="7" ry="5" fill="#E46B6B"/>')
    if kind == "excite":
        return (p("M -31 -8 L -12 2 L -31 12", "none", 4.5) + p("M 31 -8 L 12 2 L 31 12", "none", 4.5)
                + p("M -18 22 Q 0 52 18 22 Z", MOUTH, 4))
    if kind == "grin":
        return (p("M -31 6 Q -20 -8 -9 6", "none", 4.5) + p("M 9 6 Q 20 -8 31 6", "none", 4.5)
                + p("M -22 22 Q 0 50 22 22 Z", "#fff", 4)
                + '<circle cx="-36" cy="22" r="9" fill="#E8897A" opacity=".55"/>'
                + '<circle cx="36" cy="22" r="9" fill="#E8897A" opacity=".55"/>')
    if kind == "side":  # melirik ke kanan, berbisik
        return (f'<circle cx="-12" cy="4" r="6" fill="{OUT}"/><circle cx="28" cy="4" r="6" fill="{OUT}"/>'
                + p("M 6 30 Q 18 38 30 30", "none", 4))
    if kind == "flat":
        return p("M -12 30 L 12 30", "none", 4.5)
    # normal
    return (f'<circle cx="-20" cy="4" r="6" fill="{OUT}"/><circle cx="20" cy="4" r="6" fill="{OUT}"/>'
            + p("M -14 27 Q 0 40 14 27", "none", 4.5))


def head(fill=SKIN, r=60):
    return circ(-r + 2, 8, 13, fill) + circ(r - 2, 8, 13, fill) + circ(0, 0, r, fill)


# ---------- Alent ----------
def alent(expr="normal", arms=(8, 8), arm_len=(88, 88)):
    g = []
    # kaki
    for side in (-1, 1):
        x = side * 26
        g.append(capsule(x, 232, x, 302, 26, SKIN))
    # kaus kaki: kanan layar (kaki kiri Alent) melorot
    g.append(capsule(-26, 270, -26, 306, 30, OUT))
    g.append(f'<rect x="-43" y="262" width="34" height="9" rx="3" fill="{JERSEY}" stroke="{OUT}" stroke-width="3"/>')
    g.append(capsule(26, 296, 26, 308, 30, OUT))
    g.append(f'<rect x="9" y="292" width="34" height="8" rx="3" fill="{JERSEY}" stroke="{OUT}" stroke-width="3"/>')
    g.append(p("M 14 291 Q 26 296 38 291", "none", 3))
    for side in (-1, 1):
        g.append(shoe(side * 26, side))
    # celana
    g.append(p("M -58 186 L 58 186 L 61 238 L 6 238 L 0 216 L -6 238 L -61 238 Z", OUT))
    # lengan (di belakang lengan baju)
    hands = []
    for side, ang, ln in ((-1, arms[0], arm_len[0]), (1, arms[1], arm_len[1])):
        s, end = limb(side * 60, 82, ang, ln, 22, SKIN, side)
        g.append(s)
        hands.append(end)
    # badan
    g.append(p("M -62 60 Q 0 50 62 60 L 57 192 L -57 192 Z", JERSEY))
    for side in (-1, 1):
        sx = side
        g.append(p(f"M {sx * 58} 62 L {sx * 86} 86 L {sx * 72} 112 L {sx * 54} 100 Z", JERSEY))
    g.append(p("M -16 58 L 0 76 L 16 58", "none", 4))
    g.append(f'<text x="0" y="170" text-anchor="middle" font-family="Anton" font-size="78" fill="{OUT}">7</text>')
    # kepala
    g.append(head())
    g.append(face(expr))
    g.append(p("M -61 2 C -66 -52 -30 -72 0 -72 C 30 -72 66 -52 61 2 L 52 -20 L 40 -8 L 28 -30 L 12 -14 "
               "L -2 -34 L -16 -14 L -30 -30 L -42 -10 L -52 -22 Z", OUT, 3))
    g.append(p("M -14 -66 L 4 -104 L 16 -66 Z", OUT, 3))
    return "".join(g)


# ---------- Gendut ----------
def gendut(expr="normal", arms=(10, 10), whisper=False):
    g = []
    for side in (-1, 1):
        x = side * 34
        g.append(capsule(x, 236, x, 300, 30, SKIN))
        g.append(capsule(x, 284, x, 304, 34, ORANGE))
        g.append(shoe(x, side, 304, 38))
    g.append(p("M -80 192 L 80 192 L 82 244 L 6 244 L 0 224 L -6 244 L -82 244 Z", OUT))
    gloves = []
    for side, ang in ((-1, arms[0]), (1, arms[1])):
        if whisper and side == 1:
            s = capsule(78, 84, 104, 30, 30, ORANGE)
            gloves.append((92, 6))
            g.append(s)
            continue
        s, end = limb(side * 78, 84, ang, 92, 30, ORANGE, side)
        g.append(s)
        gloves.append(end)
    g.append(p("M -82 62 Q 0 46 82 62 L 86 202 L -86 202 Z", ORANGE))
    g.append(f'<text x="0" y="176" text-anchor="middle" font-family="Anton" font-size="78" fill="{OUT}">1</text>')
    g.append(head(r=62))
    g.append(face(expr))
    g.append(p("M -61 -4 C -64 -86 64 -86 61 -4 Q 40 -26 0 -26 Q -40 -26 -61 -4 Z", OUT, 3))
    for gx, gy in gloves:
        g.append(circ(gx, gy, 21, "#fff"))
    return "".join(g)


# ---------- Om Scout ----------
def scout(expr="flat", notebook=True, sit=False):
    g = []
    if not sit:
        for side in (-1, 1):
            g.append(capsule(side * 26, 226, side * 26, 300, 30, "#3B3B3B"))
            g.append(shoe(side * 26, side, 302))
    g.append(capsule(-72, 82, -84, 176, 28, BROWN))
    g.append(p("M -72 58 Q 0 46 72 58 L 76 230 L -76 230 Z", BROWN))
    g.append(p("M -22 56 L 0 104 L 22 56 Z", "#F4F1EA", 4))
    g.append(p("M -22 56 L -10 118 M 22 56 L 10 118", "none", 4))
    g.append(capsule(72, 82, 56, 170, 28, BROWN))
    if notebook:
        g.append(f'<rect x="26" y="128" width="58" height="76" rx="4" fill="#F4F1EA" stroke="{OUT}" stroke-width="4" transform="rotate(-6 55 166)"/>')
        g.append(p("M 38 150 L 72 147 M 38 164 L 72 161 M 39 178 L 66 176", "none", 3))
    g.append(head(r=56))
    g.append(circ(-20, -2, 15, "#FBF8F1", 4) + circ(20, -2, 15, "#FBF8F1", 4))
    g.append(p("M -5 -2 L 5 -2", "none", 4))
    g.append(f'<circle cx="-20" cy="-1" r="4.5" fill="{OUT}"/><circle cx="20" cy="-1" r="4.5" fill="{OUT}"/>')
    g.append(face(expr))
    g.append(p("M -54 -34 Q -54 -102 0 -102 Q 54 -102 54 -34 Z", "#5A4330"))
    g.append(f'<rect x="-53" y="-56" width="106" height="11" fill="{LIME}" stroke="{OUT}" stroke-width="3"/>')
    g.append(f'<ellipse cx="0" cy="-34" rx="96" ry="14" fill="{BROWN_D}" stroke="{OUT}" stroke-width="{SW}"/>')
    return "".join(g)


# ---------- Coach Bams ----------
def coach(expr="stern"):
    g = []
    for side in (-1, 1):
        g.append(capsule(side * 26, 226, side * 26, 304, 30, NAVY))
        g.append(shoe(side * 26, side, 304))
    for side in (-1, 1):
        g.append(limb(side * 70, 82, 10, 96, 28, NAVY, side)[0])
    g.append(p("M -70 58 Q 0 46 70 58 L 72 234 L -72 234 Z", NAVY))
    g.append(f'<rect x="-71" y="150" width="142" height="12" fill="{LIME}" stroke="{OUT}" stroke-width="3"/>')
    g.append(p("M -18 58 Q 0 96 18 58", "none", 3))
    g.append(f'<rect x="-9" y="94" width="18" height="12" rx="3" fill="#BFC6CC" stroke="{OUT}" stroke-width="3"/>')
    g.append(head(r=58))
    g.append(p("M -32 -12 L -10 -4 M 32 -12 L 10 -4", "none", 5))
    g.append(f'<circle cx="-20" cy="6" r="5.5" fill="{OUT}"/><circle cx="20" cy="6" r="5.5" fill="{OUT}"/>')
    g.append(p("M -26 30 Q -12 18 0 26 Q 12 18 26 30 Q 12 34 0 30 Q -12 34 -26 30 Z", OUT, 2))
    g.append(p("M -10 42 L 10 42", "none", 4))
    g.append(p("M -58 -14 Q -58 -70 0 -70 Q 58 -70 58 -14 Z", NAVY))
    g.append(p("M 30 -20 L 104 -16 Q 104 -4 92 -4 L 30 -8 Z", NAVY, 4))
    return "".join(g)


# ---------- Ibu ----------
def ibu(expr="grin"):
    g = []
    g.append(p("M -62 70 Q 0 48 62 70 L 84 330 L -84 330 Z", PINK))
    for side in (-1, 1):
        g.append(limb(side * 62, 88, 8, 100, 26, PINK, side)[0])
    g.append(p("M -72 0 Q -84 116 -30 126 L 30 126 Q 84 116 72 0 Z", TEAL))
    g.append(circ(0, 0, 74, TEAL))
    g.append(f'<ellipse cx="0" cy="10" rx="50" ry="56" fill="{SKIN}" stroke="{OUT}" stroke-width="4"/>')
    g.append(f'<g transform="translate(0 6) scale(.85)">{face(expr)}</g>')
    return "".join(g)


# ---------- elemen komik ----------
FONT = "Patrick Hand"


def bubble(x, y, w, h, lines, tail, fs=44, fill="#fff", tw=34):
    """Balon kata. tail = (tx, ty) ujung ekor; pangkal ekor otomatis di sisi terdekat."""
    tx, ty = tail
    cx = min(max(tx, x + 40 + tw), x + w - 40 - tw)
    if ty > y + h:
        by = y + h - 8
        base = f"{cx - tw / 2:.0f} {by} {cx + tw / 2:.0f} {by}"
    elif ty < y:
        by = y + 8
        base = f"{cx - tw / 2:.0f} {by} {cx + tw / 2:.0f} {by}"
    else:
        cy = min(max(ty, y + 30), y + h - 30)
        bx = x + 8 if tx < x else x + w - 8
        base = f"{bx} {cy - tw / 2:.0f} {bx} {cy + tw / 2:.0f}"
    tri = f"M {base.split()[0]} {base.split()[1]} L {tx} {ty} L {base.split()[2]} {base.split()[3]} Z"
    r = min(h / 2, 60)
    lh = fs * 1.12
    t0 = y + h / 2 - lh * (len(lines) - 1) / 2 + fs * 0.34
    txt = "".join(f'<text x="{x + w / 2}" y="{t0 + i * lh:.1f}" text-anchor="middle" font-family="{FONT}" '
                  f'font-size="{fs}" fill="{OUT}">{ln}</text>' for i, ln in enumerate(lines))
    return (p(tri, fill) + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
            f'stroke="{OUT}" stroke-width="{SW}"/>' + f'<path d="{tri}" fill="{fill}"/>' + txt)


def caption(x, y, text, fs=30, pad=18):
    w = len(text) * fs * 0.58 + pad * 2
    lines = text.split("\n")
    w = max(len(l) for l in lines) * fs * 0.6 + pad * 2
    h = len(lines) * fs * 1.2 + pad * 1.3
    txt = "".join(f'<text x="{x + pad}" y="{y + pad * .65 + fs * (i + 0.92) * 1.2 - fs * .2:.1f}" font-family="{FONT}" '
                  f'font-size="{fs}" letter-spacing="2" fill="{OUT}">{l}</text>' for i, l in enumerate(lines))
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" fill="#FFF6C8" stroke="{OUT}" stroke-width="{SW}"/>' + txt)


def sfx(x, y, text, fs=120, rot=-8, fill=LIME):
    return (f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" text-anchor="middle" font-family="Bangers" '
            f'font-size="{fs}" fill="{fill}" stroke="{OUT}" stroke-width="{fs / 16:.1f}" paint-order="stroke" '
            f'letter-spacing="2">{text}</text>')


def ball(x, y, r):
    return (circ(x, y, r, "#fff", SW) +
            f'<path d="M {x} {y - r * .45} L {x + r * .43} {y - r * .14} L {x + r * .27} {y + r * .36} '
            f'L {x - r * .27} {y + r * .36} L {x - r * .43} {y - r * .14} Z" fill="{OUT}"/>')
