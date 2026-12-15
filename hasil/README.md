# hasil/: Aset Konten Minggu 1

Hasil produksi dari `ASSET-BRIEF.md` dengan tampilan sesuai `DESIGN.md` (tema gelap Dark Pitch).

```
hasil/
├── assets/
│   ├── fonts/        Anton, Inter (Google Fonts, OFL)
│   ├── icons/        Phosphor Icons, weight Bold (MIT)
│   ├── licenses/     teks lisensi font dan ikon
│   ├── logo-cropped.png, logo-white-cropped.png   logo di-crop ke batas isi
│   └── motif-swoosh-*.png                         garis gerak dari logo.png (ink3 = cover, lime2 = penutup)
├── src/
│   ├── content.py    semua teks slide (edit teks di sini)
│   ├── build.py      template T1-T7 + render ke PNG
│   └── html/         sumber HTML tiap slide (hasil build)
└── export/
    ├── bersama/      foto-profil-1080.png
    └── d01 ... d07/  PNG per hari + caption.txt (+ pin Pinterest di d03 dan d05)
```

**Render ulang:** `python3 hasil/src/build.py` (semua) atau `python3 hasil/src/build.py d03` (hanya file yang namanya mengandung `d03`). Butuh Google Chrome dan paket Python `playwright`. Skrip mengecilkan headline sampai muat, lalu mencetak peringatan bila ada teks keluar margin atau area aman.

## Isi export

| Hari | File | Catatan |
|---|---|---|
| 1 | 6 slide | |
| 2 | 6 slide | Slide 03 dan 05 menunggu cek C2.2 dan C2.4 di `SOURCES.md` |
| 3 | 7 slide + `pin-d03-lima-aspek.png` (1000x1500) | |
| 4 | 8 slide | |
| 5 | 6 slide + `pin-d05-posisi.png` (1000x1500) | Kalimat posisi memakai "biasanya" (C5.3) |
| 6 | 6 slide | |
| 7 | 7 slide + 3 Story (1080x1920) | Pita lime satu kali, di slide 04 |

Total 49 aset sesuai brief, ditambah 2 pin Pinterest dan foto profil. Cover X dan Reels (opsional) belum dibuat.

## Keputusan ikon (ASSET-BRIEF bagian 4)

- Set ikon: **Phosphor Icons**
- Weight: **Bold**
- Alasan: garisnya tebal dan berujung bulat, jadi tetap terbaca di kotak ikon kecil di layar HP.

## Register aset

| Berkas | Dipakai di | Sumber | Lisensi | Atribusi diperlukan? | Tanggal unduh |
|---|---|---|---|---|---|
| `fonts/Anton-Regular.ttf` | semua slide | github.com/google/fonts (ofl/anton) | SIL OFL 1.1 | Tidak | 1 Des 2026 |
| `fonts/Inter-Variable.ttf` | semua slide | github.com/google/fonts (ofl/inter) | SIL OFL 1.1 | Tidak | 1 Des 2026 |
| `icons/*.svg` (33 ikon) | slide berikon | github.com/phosphor-icons/core (assets/bold) | MIT | Tidak | 1 Des 2026 |
| `logo-*-cropped.png`, `motif-swoosh-*.png` | semua slide | turunan `logo.png` / `logo-white.png` milik TalentaLab (crop dan warna saja, bentuk tidak diubah) | Milik TalentaLab | - | - |
| Lockup SVG | semua slide | `logo-lockup-white.svg`, `logo-lockup-ink.svg` di root proyek | Milik TalentaLab | - | - |

Diagram (lapangan, batang, garis, tangga, grafik) dibuat sendiri di `build.py`. Proporsi lapangan mengikuti Laws of the Game IFAB (105 x 68 m). Diagram yang bukan data nyata diberi label "contoh". Tidak ada foto dan tidak ada gambar buatan AI.

## Catatan yang perlu dicek

1. **Teks isi ditulis ulang dari `ASSET-BRIEF.md`.** `naskah-konten-7-hari.md` ikut terhapus bersama folder `konten/` (sekarang di Trash). Headline mengikuti kolom Teks di brief. Kalimat isi kartu ditulis baru dengan versi aman dari `SOURCES.md`. Cocokkan dengan naskah bila file itu dikembalikan, lalu edit `src/content.py` dan render ulang.
2. **Peluit tidak ada di Phosphor.** Sesuai DESIGN.md bagian 7 ("kalau tidak ada ikon yang pas, tidak pakai ikon"), `d04-s03` tanpa ikon dan cover Hari 4 tanpa kotak peluit.
3. **Ikon bintang diganti.** Brief Hari 1 slide 05 minta bintang untuk "percaya diri", tapi DESIGN.md bagian 12 melarang ikon bintang. Diganti `hand-heart`.
4. **Lockup 56 px** mengikuti spesifikasi. Pada ukuran ini tulisan "TALENTA LAB" di lockup cukup kecil. Bila perlu lebih terbaca, ubah `.lockup{height:56px}` di `build.py`.
5. **Story T7:** bingkai putus-putus di bawah adalah tempat stiker polling atau kotak pertanyaan. Tambahkan stikernya di Instagram saat posting.
