"""Susun ulang polaroid cover Hari 2 (m2-d02) jadi lebih besar.

Memotong 4 polaroid dari aset-foto/m2-h2/cover_hari2_template.jpg (latar hitam dibuang jadi transparan),
lalu menyusunnya lagi sedikit bertumpuk dan zig-zag. Hasil: hasil/assets/m2d02-cover-polaroid.png
Jalankan: python hasil/src/make_cover_m2d02.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "aset-foto/m2-h2/cover_hari2_template.jpg"
OUT = ROOT / "hasil/assets/m2d02-cover-polaroid.png"

COLS = [(28, 278), (287, 535), (546, 792), (803, 1051)]  # batas kiri-kanan tiap polaroid di file asli
Y0, Y1, PAD = 170, 636, 6
WIDTH = 1096      # lebar hasil (sedikit lebih lebar dari slide 1080, bleed 8 px tiap sisi)
OVERLAP = 16      # tumpukan antar polaroid: hanya menutup bingkai putih, bukan nama atau cap
ZIG = [0, 22, 0, 22]  # geser vertikal tiap polaroid

im = Image.open(SRC).convert("RGB")
lum = np.array(im.convert("L"))
w_each = COLS[0][1] - COLS[0][0]
s = (WIDTH + 3 * OVERLAP) / (4 * w_each)
pieces = []
for a, b in COLS:
    box = (a - PAD, Y0, b + PAD, Y1)
    m = ndimage.binary_fill_holes(lum[Y0:Y1, a - PAD:b + PAD] > 55)
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    m = lab == (np.bincount(lab.ravel())[1:].argmax() + 1)  # hanya komponen terbesar (polaroid + selotip)
    alpha = Image.fromarray((m * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))
    pc = im.crop(box).convert("RGBA")
    pc.putalpha(alpha)
    pieces.append(pc.resize((round(pc.width * s), round(pc.height * s)), Image.LANCZOS))

pw = pieces[0].width
step = (WIDTH - pw) / 3
H = max(p.height for p in pieces) + max(ZIG)
canvas = Image.new("RGBA", (WIDTH, H), (0, 0, 0, 0))
for i, p in enumerate(pieces):  # kanan ditumpuk di atas kiri
    canvas.alpha_composite(p, (round(i * step), ZIG[i]))
canvas.save(OUT)
print(OUT.name, canvas.size, f"skala {s:.3f}")
