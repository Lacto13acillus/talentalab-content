# DESIGN.md: Sistem Desain Konten Sosmed TalentaLab

Panduan visual untuk konten edukasi sepak bola usia dini (Instagram, Facebook, Threads, X, Pinterest, TikTok cover).

**Referensi utama: https://talentalab.biz.id/** Konten sosmed harus terasa satu keluarga dengan situs itu. Nilai warna, font, dan bentuk di bawah diambil langsung dari kode situs (diperiksa 1 Des 2026), bukan ditebak.

Gaya: **Dark Pitch**. Latar hampir hitam kehijauan, satu warna lime sebagai penanda, huruf kapital tebal yang sempit, kartu tipis berbingkai, dan sudut membulat. **Tanpa foto**: situs referensi juga tidak memakai foto, jadi visual utamanya tipografi, ikon, dan diagram.

Dipakai bersama `naskah-konten-7-hari.md`. Naskah menentukan isi, dokumen ini menentukan tampilan.

---

## 1. Konsep

| Aspek | Arah |
|---|---|
| **Mood** | Atletis, tajam, modern, tapi tetap hangat untuk orang tua |
| **Kepribadian** | Seperti papan taktik di ruang pelatih: gelap, rapi, satu warna menyala |
| **Pendekatan** | Edukasi dulu. Tidak ada harga, badge promo, atau ajakan beli |
| **Prinsip** | 1 pesan = 1 slide. Headline besar, 1 visual utama, ruang kosong cukup |

**Apa yang diambil dari situs:** latar `ink`, lime `#C8FF2E` sebagai satu-satunya aksen, huruf Anton kapital untuk headline, label kecil dengan garis lime di depannya (*kicker*), kartu berbingkai tipis, teks kata kunci berkontur, pita lime miring berisi teks, lapangan bergaris dua tone hijau.

**Apa yang sengaja tidak diambil:** animasi, splash, kursor bercahaya, mockup HP berisi UI aplikasi, dan tombol "Download". Itu bagian produk, belum boleh muncul di fase edukasi.

---

## 2. Warna

Diambil dari variabel CSS situs (`--lime`, `--ink`, `--mut`, dan seterusnya).

### Inti
| Token | Hex | Pemakaian |
|---|---|---|
| `ink` | `#0A0D0B` | Background utama, teks di atas lime |
| `ink-2` | `#0F1411` | Background panel/slide kedua |
| `ink-3` | `#151B17` | Kartu, lingkaran dalam |
| `lime` | `#C8FF2E` | **Satu-satunya aksen.** Kata kunci, nomor, garis, pita, ikon |
| `lime-2` | `#A6E01A` | Variasi lime yang lebih gelap (hover, gradient tipis) |
| `white` | `#FFFFFF` | Headline dan teks utama di atas `ink` |

### Teks dan garis
| Token | Nilai | Pemakaian |
|---|---|---|
| `text-soft` | `#C3CBC5` | Teks isi di atas `ink` |
| `mut` | `#8C968F` | Teks sekunder, watermark, keterangan |
| `line` | `rgba(255,255,255,.09)` | Bingkai kartu 1 px |
| `card` | `rgba(255,255,255,.04)` | Isi kartu |
| `on-lime-soft` | `#1C2410` | Teks isi di atas panel lime |

### Hijau lapangan (hanya untuk diagram lapangan)
| Token | Hex | Pemakaian |
|---|---|---|
| `pitch-a` | `#13361F` | Garis rumput gelap |
| `pitch-b` | `#164026` | Garis rumput terang |

Lapangan dibuat dari dua hijau ini bergantian per 12,5% tinggi, garis putih di atasnya (sama seperti panel lapangan di situs).

### Aksen tambahan (maksimal 5% area)
| Token | Hex | Pemakaian |
|---|---|---|
| `red-pop` | `#E53935` | Tanda silang pada slide MITOS saja |

### Latar
- **Gelap (default):** `ink` rata. Boleh gradient sangat halus `ink` → `ink-2`. Tidak ada gradient warna.
- **Lime (selingan):** `lime` rata dengan teks `ink`. Dipakai untuk slide yang perlu "berteriak" (fakta penting, pertanyaan penutup), sama seperti kotak CTA di situs.

**Rasio warna:** 80% `ink`, 12% putih/abu (teks), 8% lime. Saat satu slide memakai latar lime, lime-nya jadi latar dan elemen lain hanya `ink`.

**Aturan kontras:**
- Teks putih dan `text-soft` hanya di atas `ink` atau `ink-2`.
- Teks `ink` hanya di atas `lime`. Teks lime hanya di atas `ink`.
- `mut` hanya untuk teks kecil non-kritis di atas `ink`.
- **Jangan** taruh lime sebagai teks di atas putih atau abu terang.

---

## 3. Tipografi

Dua font, sama dengan situs. Keduanya gratis di Google Fonts.

| Peran | Font | Weight | Ukuran (kanvas 1080 px) | Gaya |
|---|---|---|---|---|
| **Headline** | **Anton** | 400 (satu-satunya) | 110-180 px | KAPITAL, line-height 0,95, letter-spacing +0,5% |
| **Nomor besar** | Anton | 400 | 220-320 px | Lime atau berkontur |
| **Sub-headline** | Inter | 800 | 44-56 px | Huruf biasa |
| **Isi** | Inter | 400-500 | 30-34 px | Line-height 1,45 |
| **Kicker/label** | Inter | 700 | 22-26 px | KAPITAL, letter-spacing +24% |
| **Watermark** | Inter | 600 | 20-22 px | Warna `mut` |

**Aturan:**
- Headline selalu **kapital** karena Anton memang dirancang begitu. Sub-headline dan isi memakai huruf biasa supaya mudah dibaca.
- Headline maksimal 3 baris dan 8 kata.
- **Kata kunci:** 1 kata berwarna `lime`, dan boleh 1 kata lain berkontur (lihat 6.4). Jangan lebih.
- Isi minimal 30 px supaya terbaca di HP.
- Jangan pakai Inter untuk headline, jangan pakai Anton untuk kalimat panjang.

---

## 4. Kanvas & Grid

| Format | Ukuran | Catatan |
|---|---|---|
| Carousel & infografik | **1080 x 1350** (4:5) | Format utama |
| Pinterest | 1000 x 1500 (2:3) | Hanya Hari 3 dan 5 |
| Reels cover & Story | 1080 x 1920 | Kosongkan 250 px atas dan 300 px bawah dari teks |

- Margin 72 px, grid 6 kolom, gutter 24 px.
- **Zona tetap:**
  - Kiri atas: logo lockup (tinggi 56 px)
  - Kanan atas: nomor slide (misal `2/6`)
  - Atas/tengah: kicker lalu headline
  - Tengah/bawah: visual utama (40-55% area)
  - Bawah tengah: watermark TalentaLab, kecil
- Sisakan ruang kosong minimal 30%.
- **Ritme carousel:** cover gelap, isi gelap, **satu slide lime** di tengah atau menjelang akhir sebagai titik tekan, penutup gelap. Jangan lebih dari 2 slide lime dalam satu carousel.

---

## 5. Template per Jenis Slide

Kode T1-T7 dipakai di `ASSET-BRIEF.md`. Kode ini tidak boleh tampil di desain.

### T1: Cover (gelap)
Slide pertama semua carousel.
```
┌─────────────────────────┐
│ [lockup]           1/6  │
│                         │
│ ── KICKER               │
│ HEADLINE ANTON          │
│ BESAR DENGAN            │
│ KATA ◖LIME◗             │
│                         │
│   [ VISUAL / DIAGRAM ]  │
│ geser →     TalentaLab  │
└─────────────────────────┘
```
Cover tidak butuh gambar: headline Anton besar sudah jadi visualnya. Garis gerak dari logo muncul besar dan terpotong di tepi, warna `ink-3`.

### T2: Isi satu poin (gelap)
Satu ide per slide. Dipakai Hari 1, 3, 4, 6.
```
┌─────────────────────────┐
│ [lockup]           3/6  │
│ 03                      │  ← nomor Anton lime
│ HEADLINE POIN           │
│ ┌───────────────────┐   │
│ │ isi singkat 1-2   │   │  ← kartu: card + line, radius 26
│ │ kalimat           │   │
│ └───────────────────┘   │
│  [ikon di kotak lime]   │
│             TalentaLab  │
└─────────────────────────┘
```

### T3: Mitos vs Fakta
Hari 2. Satu slide, satu pasang.
```
┌─────────────────────────┐
│ [lockup]           2/6  │
│ ┌─ MITOS ───────────┐   │
│ │ "kalimat mitos"   │ ✕ │  ← kartu gelap, ✕ red-pop
│ └───────────────────┘   │
│ ┌─ FAKTA ───────────┐   │
│ │ penjelasan fakta  │ ✓ │  ← panel lime, teks ink
│ └───────────────────┘   │
│             TalentaLab  │
└─────────────────────────┘
```
MITOS: kartu `card` berbingkai `line`, teks putih, tanda silang `red-pop`. FAKTA: panel **lime** dengan teks `ink`, centang `ink`. Kontras antara dua panel itulah penandanya, tidak perlu hiasan lain.

### T4: Infografik lapangan
Hari 5. Lapangan tampak atas, radius 18, dua hijau `pitch-a`/`pitch-b` bergaris, marka putih. Empat zona posisi ditandai dengan **lime penuh** (zona yang dibahas) dan putih 20% (zona lain). Keterangan di bawah dalam kartu.

### T5: Daftar 5 aspek
Hari 3. Satu aspek per slide, nomor Anton `01`-`05` sebagai elemen utama. Daftar bullet memakai penanda lingkaran lime 14% berisi centang lime, seperti daftar fitur di situs.

### T6: Penutup & interaksi
Slide terakhir dan Hari 7. **Latar lime**, headline Anton `ink` berupa pertanyaan ke audiens, tanpa tombol. Ini setara kotak CTA di situs, tapi isinya pertanyaan, bukan ajakan unduh.

### T7: Story polling (1080 x 1920)
Latar `ink`, pertanyaan Anton di tengah atas, area stiker polling dibiarkan kosong di tengah bawah.

---

## 6. Komponen

### 6.1 Logo & Watermark
Situs memakai **lockup resmi**: ikon pelari + tulisan TalentaLab dalam satu gambar vektor. Itu yang dipakai di konten, tidak lagi menulis TalentaLab dengan font sendiri.

| Berkas | Pemakaian |
|---|---|
| `logo-lockup-white.svg` | Di atas `ink` (default semua slide gelap) |
| `logo-lockup-ink.svg` | Di atas panel lime |
| `logo.png` / `logo-white.png` | Hanya ikon, untuk foto profil bulat dan ruang sempit |

- Dua berkas SVG di atas diambil dari simbol `#runner` dan `#wordmark` di kode situs, tanpa diubah selain warna isian.
- Tinggi lockup 56 px di slide, posisi kiri atas, sama di semua slide.
- Watermark bawah tengah: tulisan **TalentaLab**, Inter 600, 20-22 px, warna `mut`. Nama pengguna platform tidak pernah ditulis di slide.
- Ini satu-satunya "branding" di fase edukasi.

### 6.2 Kartu
- Isi `card` (putih 4%), bingkai 1 px `line`, **radius 26 px**. Itu nilai `--r` di situs.
- Kartu besar (kartu pemain di situs) radius 32 px.
- Tanpa bayangan. Pemisahnya bingkai tipis.

### 6.3 Nomor poin
- Angka besar `01`, `02`, dst. Anton, 220-320 px, lime di atas `ink`, atau `ink` di atas lime.
- Boleh dibuat berkontur (6.4) bila di belakang headline.

### 6.4 Teks berkontur
- Satu kata saja per slide, ukuran minimal 110 px.
- Kontur 2 px putih 85%, isi transparan. Sama seperti kata berkontur di headline situs.
- Jangan dipakai di teks kecil dan jangan di atas foto ramai.

### 6.5 Kicker dan chip
- **Kicker:** garis lime 28 x 2 px lalu teks Inter 700 kapital, letter-spacing 24%, warna lime. Contoh: `── MITOS`, `── TIPS`. Satu per slide, di atas headline.
- **Chip:** pill kecil, bingkai `line`, isi putih 3%, teks `text-soft`, tinggi 44-52 px. Maksimal 3 per slide.
- **Dilarang:** chip atau kicker berisi nomor hari atau judul kerja (lihat bagian 8).
- Hindari lencana "NEW" seperti di situs. Itu penanda produk.

### 6.6 Kotak ikon
- Kotak lime radius 16 px, ikon `ink` di tengah, garis 2 px, ujung membulat.
- Ukuran kotak 88-120 px. Satu per slide, bukan satu per baris teks.
- Satu set ikon saja (lihat bagian 12). Garis ikon di situs bergaya outline berujung bulat, jadi pilih set yang cocok, bukan sebaliknya.

### 6.7 Pita lime miring
- Pita lime penuh lebar dengan teks Anton kapital `ink` dan penanda belah ketupat `ink`, dimiringkan -2°.
- Dipakai **paling banyak sekali per carousel**, di slide yang berisi daftar kata pendek. Contoh Hari 7: "TEKNIK · TAKTIK · FISIK · MENTAL · SIKAP".
- Isi pita hanya kata dari naskah. Tidak ada slogan tambahan.

### 6.8 Indikator geser
- Teks `geser →` kecil di slide cover, nomor `1/6` di kanan atas.

### 6.9 Dekorasi (sengaja minim)
Satu motif identitas: **garis gerak dari logo**, diambil dari `logo.png`, bukan digambar ulang. Dipakai besar dan terpotong di tepi cover dan penutup, warna `ink-3` di atas `ink`.

Selain itu:
- Marka lapangan asli hanya di slide yang membahas lapangan (Hari 5).
- **Glow lime maksimal satu per slide** dan hanya di belakang elemen yang memang jadi fokus (misal nomor besar). Situs memakai glow di beberapa tempat; di konten sosmed kita batasi supaya tidak menjadi tanda desain buatan AI (aturan R-13).
- Tidak ada dot grid, grain, bola 3D, atau bentuk blob.

---

## 7. Visual (tanpa foto: tipografi, ikon satu set, diagram buatan sendiri)

**Aturan utama: tidak ada foto dan tidak ada gambar buatan AI.** Tidak ada render 3D, ilustrasi generik (unDraw, Storyset, karakter 3D blob), ilustrasi orang atau siluet anak yang digambar, dan tidak ada gambar dari skrip atau generator. Alasan: situs TalentaLab tidak memakai foto, tampilan jadi konsisten, dan tidak ada urusan izin wajah anak.

| Jenis | Arah |
|---|---|
| **Tipografi** | Visual utama. Headline Anton besar, nomor raksasa, satu kata berkontur. |
| **Ikon** | Satu set open-source, satu weight, di dalam kotak lime (6.6). Kalau tidak ada ikon yang pas, **tidak pakai ikon**. |
| **Diagram buatan sendiri** | Lapangan (Hari 5), diagram batang, garis, dan tangga. Digambar manual di Figma/Canva atau SVG, dari data nyata atau diberi label "contoh". Warna lime, putih, dan `ink-3`. |
| **Garis gerak logo** | Motif identitas di cover dan penutup (6.9). |

Ilustrasi orang, siluet anak, dan gambar karakter **tidak dipakai**. Kalau suatu ide butuh orang, ganti dengan diagram atau ikon.

**Kalau nanti ingin memakai foto:** hanya foto asli dengan izin tertulis orang tua, atau foto dari belakang/tanpa wajah. Perlakuan: kecerahan turun sedikit, kontras +10, desaturasi 10-20%, overlay gradient `ink` dari bawah, radius 26. Catat di register `ASSET-BRIEF.md` bagian 4.

**Visual per hari:**

| Hari | Visual utama | Jalur |
|---|---|---|
| 1 | Headline besar, angka skor berkontur, kartu kutipan, diagram tangga | Tipografi + diagram |
| 2 | Panel MITOS/FAKTA, diagram batang dan garis ("contoh") | Tipografi + diagram |
| 3 | Lima ikon aspek dari satu set yang sama di kotak lime | Ikon |
| 4 | Headline besar, ikon, diagram dua tangga | Tipografi + ikon |
| 5 | Lapangan tampak atas dengan zona posisi | Diagram buatan sendiri |
| 6 | Grafik naik sederhana, ikon buku catatan | Diagram + ikon |
| 7 | Pita lime berisi lima aspek, rangkuman bertipografi | Tipografi |

---

## 8. Pola Penulisan di Desain

- Headline maksimal 8 kata. Isi maksimal 25 kata per slide.
- Slide pertama = hook (pertanyaan atau pernyataan mengejutkan).
- Slide terakhir = pertanyaan ke audiens, bukan ajakan beli.
- Satu slide, satu ide.
- Tidak mencantumkan URL, nomor WhatsApp, atau harga selama fase edukasi.

**Label internal: tidak boleh tampil di desain.**
Judul seperti "HARI 1: Pembinaan Usia Dini Bukan Cuma Soal Menang", "Hari 3", atau "Minggu 1" hanya nama kerja untuk jadwal dan penamaan file. Jangan ditulis di banner, cover, kicker, chip, atau slide mana pun.

| Boleh tampil di desain | Tidak boleh tampil |
|---|---|
| Hanya isi baris **Teks:** di naskah (hook di cover, poin di slide isi, pertanyaan di penutup) | Heading `HARI N: ...` dari naskah |
| Nomor slide (`2/6`) | Nomor hari atau minggu |
| Lockup TalentaLab | Nama file, kode template (T1-T7), catatan produksi |
| Kicker `MITOS`, `FAKTA`, `TIPS` | Kata "Carousel", "Slide 1", "Cover", "Subteks", "Visual" |

Cover cukup berisi **hook dari naskah** (contoh Hari 1: *"Anak usia 8-12 tahun main bola. Yang dikejar seharusnya apa?"*), bukan judul tema hari itu.

---

## 9. Efek

| Efek | Nilai |
|---|---|
| Radius kartu | 26 px (besar: 32 px) |
| Radius kotak ikon | 16 px |
| Radius foto | 26 px |
| Radius chip dan tombol | 999 px |
| Bingkai | 1 px `line` |
| Bayangan | Tidak dipakai di kartu. Foto boleh bayangan lembut `rgba(0,0,0,.5)` |
| Overlay foto | Gradient `ink` 0% → 85% |
| Glow lime | Maksimal satu per slide (6.9) |
| Rotasi | Hanya pita lime, -2° |

---

## 10. Do & Don't

**Do**
- Satu visual utama per slide.
- Satu warna menyala (lime) per slide. Sisanya putih, abu, dan `ink`.
- Ulangi posisi lockup, nomor slide, dan watermark di semua slide.
- Tes di layar HP. Headline harus terbaca dalam 2 detik.
- Jadikan headline dan diagram sebagai visual utama.
- Catat sumber dan lisensi setiap aset.

**Don't**
- Jangan pakai font selain Anton dan Inter.
- Jangan isi slide penuh teks.
- Jangan pakai hijau lain di luar palet (`#00FF00`, hijau tua lama `#0F3D2A`, dan sebagainya) dan jangan hitam murni.
- Jangan campur template dalam satu slide.
- Jangan taruh teks penting di area tertutup UI Story.
- Jangan pasang CTA jualan, badge harga, URL, atau mockup aplikasi di fase edukasi.
- Jangan pakai gambar buatan AI, render 3D, atau ilustrasi generik.
- Jangan pakai lebih dari satu kata berkontur atau satu pita lime per carousel.

---

## 11. Elemen Promo (disimpan untuk nanti)

Pakai **hanya setelah** akun punya audiens yang percaya dan topik produk mulai dibuka (fase 3).

**Tombol lime**
- Tinggi 58 px, radius penuh, latar `lime`, teks `ink` Inter 700.
- Bayangan situs: `0 10px 40px rgba(200,255,46,.25)`.
- Tombol sekunder: isi putih 6%, bingkai `line`, teks putih.

**Mockup aplikasi**
- Kartu pemain, jadwal, dan lineup seperti di situs, memakai tampilan aplikasi nyata (tangkapan layar asli), bukan buatan ulang.
- Cincin progres lime (conic) dan batang progres lime boleh dipakai bila datanya dari produk.

**Pola copy promo:** pertanyaan pemicu, benefit langsung, ajakan personal. Selalu cantumkan URL.

**Template tambahan:** Promo (gelap, tangkapan layar aplikasi asli), Bold Announcement (satu kata Anton raksasa untuk event).

---

## 12. Sumber Aset (bukan AI)

### Prioritas sumber
1. **Aset resmi TalentaLab**: logo, lockup SVG dari situs, tangkapan layar aplikasi (fase 3).
2. **Ikon dari satu set open-source.**
3. **Diagram dan tipografi buatan sendiri.**
4. **Foto** hanya bila kelak dibutuhkan (lihat bagian 7), dengan izin atau lisensi tercatat.

### Daftar sumber yang disarankan
| Kebutuhan | Sumber | Catatan |
|---|---|---|
| Ikon | Phosphor Icons, Tabler Icons, atau Material Symbols | Pilih **satu** set dan satu weight. Cocok dengan gaya outline berujung bulat di situs. Cek lisensi di repositori resminya. |
| Font | Google Fonts: Anton, Inter | Lisensi terbuka. |
| Marka lapangan | Laws of the Game (IFAB) | Acuan proporsi diagram. |
| Logo dan lockup | `logo.png`, `logo-white.png`, `logo-lockup-white.svg`, `logo-lockup-ink.svg` | Milik TalentaLab. Tidak digambar ulang dan tidak dibuatkan varian. |

### Aturan
- **Satu set ikon per proyek.** Jangan campur dua gaya.
- **Catat setiap aset** di tabel register `ASSET-BRIEF.md` bagian 4.
- **Simpan bukti lisensi** (tangkapan layar halaman lisensi) untuk foto yang dipakai.
- **Atribusi** dicantumkan di caption bila lisensinya mensyaratkan.
- **Dilarang:** gambar buatan AI, render 3D, unDraw/Storyset/blob generik, ikon sparkle/bintang/petir, foto anak tanpa izin, logo klub atau liga asli, foto pemain profesional dari mesin pencari tanpa lisensi.
- **Aset hasil skrip** (misalnya `konten/generate_assets.py`) tidak dipakai sebagai aset final. Folder `konten/` masih memakai palet hijau lama dan dianggap draf.

---

## 13. Checklist Sebelum Posting

- [ ] Tidak ada tulisan "Hari N", judul kerja, atau label internal di desain
- [ ] Semua ikon (dan foto, bila ada) punya sumber dan lisensi tercatat; tidak ada gambar buatan AI
- [ ] Hanya satu set ikon yang dipakai
- [ ] Tidak ada foto atau ilustrasi orang (kecuali sudah ada izin tertulis)
- [ ] Lockup TalentaLab di kiri atas (versi putih di gelap, versi ink di lime), watermark di bawah
- [ ] Nomor slide di kanan atas
- [ ] Font hanya Anton dan Inter
- [ ] Headline kapital, maksimal 3 baris, terbaca dalam 2 detik di HP
- [ ] Satu kata lime, paling banyak satu kata berkontur
- [ ] Ukuran isi minimal 30 px
- [ ] Warna sesuai palet (cek hex)
- [ ] Paling banyak 2 slide lime dan 1 pita lime per carousel
- [ ] Teks di dalam margin dan safe area
- [ ] Kontras teks cukup (lime hanya di atas `ink`, `ink` hanya di atas lime)
- [ ] Tidak ada harga, URL, mockup aplikasi, atau ajakan beli
- [ ] Ritme gelap/lime antar slide sudah pas
