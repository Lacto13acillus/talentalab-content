# Isi seri Trivia (minggu 2). Satu dict = satu slide PNG 1080x1350.
# Markup teks: **frasa** = ditonjolkan (lime di latar gelap, tebal di latar lime).
#
# top = isi panel atas:
#   ("photo", key)            foto dari aset-foto/, lihat PHOTOS
#   ("big", angka, label)     angka besar Anton
#   ("chart", highlight)      grafik lulusan di 5 liga top (data CIES)
#   ("napkin",)               ilustrasi serbet kontrak Messi (bukan foto asli)
#   None                      slide teks saja
# alt = foto pengganti untuk slide yang panel atasnya bukan foto. Hanya dipakai
# kalau PAKAI_FOTO_BELUM_BERLISENSI = True (lihat bawah).

# Foto berlabel lisensi "belum" adalah pratinjau Getty / foto situs klub.
# Jangan ubah ke True sebelum lisensinya dibeli atau izinnya didapat.
PAKAI_FOTO_BELUM_BERLISENSI = True

PHOTOS = {
    "la-masia": dict(file="m2-h1/La_Masia_(Can_Planas)_(Barcelona)_-_1.jpg", pos="50% 45%",
                     credit="Foto: Maria Rosa Ferre via Wikimedia Commons, CC BY-SA 2.0 (dipotong)", lisensi="ok"),
    "de-toekomst": dict(file="m2-h1/DTK_IMG_20200730_123535648.jpg", pos="50% 55%",
                        credit="Foto: Edoderoo via Wikimedia Commons, CC BY-SA 4.0", lisensi="ok"),
    "headline": dict(file="m2-h1/headline_akademi_v2.jpg", pos="50% 0%", credit="Foto: Pinterest", lisensi="belum"),
    "rice-2014": dict(file="m2-h1/In 2014, Declan Rice was released by Chelsea after seven years at their academy_.jpg",
                      pos="50% 0%", credit="Foto: 433", lisensi="belum"),
    "ballondor-2010": dict(file="m2-h1/ballondor_2010_elegan_gelap.jpg", pos="50% 0%", credit="Foto: Pinterest", lisensi="belum"),
    "cruyff": dict(file="m2-h1/gettyimages-1502534226-612x612.jpg", pos="50% 30%",
                   credit="Foto: Getty Images", lisensi="belum"),
    "oriol-tort": dict(file="m2-h1/gettyimages-120366918-612x612.jpg", pos="50% 40%",
                       credit="Foto: Getty Images", lisensi="belum"),
    "levante-2012": dict(file="m2-h1/llevant2012_pic_alineacillevant-fcb.webp", pos="50% 40%",
                         credit="Foto: FC Barcelona", lisensi="belum"),
    "chelsea-youth": dict(file="m2-h1/gettyimages-2259760454-612x612.jpg", pos="50% 40%",
                          credit="Foto: Chelsea FC via Getty Images", lisensi="belum"),
    "chelsea-juara": dict(file="m2-h1/gettyimages-2235940770-612x612.jpg", pos="50% 50%",
                          credit="Foto: Chelsea FC via Getty Images", lisensi="belum"),
    "rice": dict(file="m2-h1/Declan-Rice-through-the-years-from-boy-to-man.webp", pos="50% 30%",
                 credit="Foto: (isi sumber)", lisensi="belum"),
    # m2-d02 (Hari 2)
    "kane-arsenal": dict(file="m2-h2/harry kane arsenal child.jpg", pos="15% 0%", top=0, credit="Foto: The Mirror", lisensi="belum"),
    "kane-inggris": dict(file="m2-h2/Harry Kane.jpg", pos="50% 12%", top=0.05, credit="Foto: Getty Images", lisensi="belum"),
    "griezmann-prancis": dict(file="m2-h2/Antoine Griezmann \u2729.jpg", pos="50% 30%", top=0.19, credit="Foto: Getty Images", lisensi="belum"),
    "griezmann-sociedad": dict(file="m2-h2/antoine griezmann real sociedad.jpg", pos="50% 15%", top=0.09, credit="Foto: Instagram Real Sociedad", lisensi="belum"),
    "vardy-fleetwood": dict(file="m2-h2/jamie vardy fleetwood.jpg", pos="50% 6%", top=0.08, credit="Foto: The Sun", lisensi="belum"),
    "vardy-leicester": dict(file="m2-h2/Juara Liga Premier 2016 Leicester City telah TERDEGRADASI \U0001F622\U0001F98A.jpg",
                            pos="50% 28%", top=0.12, credit="Foto: Getty Images", lisensi="belum"),
    "robertson-qp": dict(file="m2-h2/andy robertson queens park.jpg", pos="50% 25%", top=0, credit="Foto: SPORTbible", lisensi="belum"),
    "robertson-lfc": dict(file="m2-h2/Andrew Robertson.jpg", pos="50% 20%", top=0.13, credit="Foto: Getty Images", lisensi="belum"),
    # m2-d03 (Hari 3): grafis jadi 1080x800, dipasang dengan top=("graphic", key). credit "" = tanpa kredit
    # di footer (sumber data sudah tertulis di dalam grafis). Kredit foto pemain belum diketahui.
    "h3-cover": dict(file="m2-h3/h3_s01_cover.jpg", credit="Foto: Getty Images", lisensi="belum"),
    "h3-kane-timeline": dict(file="m2-h3/h3_s02_kane_timeline.jpg", shift=40, credit="Foto: Getty Images", lisensi="belum"),
    "h3-selisih": dict(file="m2-h3/h3_s03_selisih_usia.jpg", credit="", lisensi="ok"),
    "h3-bulan-lahir": dict(file="m2-h3/h3_s04_bulan_lahir.png", credit="", lisensi="ok"),
    "h3-u17-senior": dict(file="m2-h3/h3_s05_u17_vs_senior.jpg", credit="", lisensi="ok"),
    "h3-4x": dict(file="m2-h3/h3_s06_4x.jpg", credit="", lisensi="ok"),
    "h3-underdog": dict(file="m2-h3/h3_s07_underdog.jpg", credit="Foto: Getty Images", lisensi="belum"),
    "h3-biobanding": dict(file="m2-h3/h3_s08_biobanding.jpg", credit="", lisensi="ok"),
    "h3-pesan": dict(file="m2-h3/h3_s09_pesan.jpg", credit="Foto: Getty Images", lisensi="belum"),
    "h3-kalender": dict(file="m2-h3/h3_s10_kalender.jpg", credit="", lisensi="ok"),
}

CIES = [("FC Barcelona", "La Masia", 40), ("AFC Ajax", "De Toekomst", 27), ("Chelsea FC", "Cobham", 25)]
CIES_SRC = "Data: CIES Football Observatory, Weekly Post 529 (Jan 2026)"

SERIES = {
    "m2-d01": [
        dict(file="m2d01-s01-cover", bg="G", cover=True, top=("photo", "headline"), top_h=800,
             kicker="Trivia · Akademi sepak bola",
             headline="3 akademi yang *membentuk* pemain terbaik dunia",
             sub="De Toekomst, La Masia, dan Cobham"),
        dict(file="m2d01-s02-pembuka", bg="G", top=None, kicker="Sebelum mulai",
             text="Pemain hebat tidak muncul begitu saja. Di balik **Cruyff, Lamine Yamal, sampai Reece James**, ada tempat "
                  "yang membentuk mereka sejak kecil.\n\nHari ini kita bahas tiga akademi yang paling sering disebut "
                  "sebagai yang terbaik di dunia. Dan ternyata, **dua di antaranya punya \"ayah\" yang sama.**"),
        dict(file="m2d01-s03-de-toekomst-1", bg="G", top=("photo", "de-toekomst"), kicker="De Toekomst · Ajax",
             text="Kita mulai dari Amsterdam. Akademi Ajax dijuluki **De Toekomst, artinya \"Masa Depan\"**. "
                  "Kompleksnya dipakai sejak 1996. Setiap anak dinilai dengan model **TIPS: Technique, Insight, "
                  "Personality, Speed.** Ajax menganggap teknik dan pemahaman permainan paling bisa diasah, sementara "
                  "kepribadian dan kecepatan lebih banyak bawaan. Itu pandangan Ajax. Di usia dini, keempatnya tetap "
                  "berkembang lewat latihan dan pertumbuhan."),
        dict(file="m2d01-s04-de-toekomst-2", bg="G", top=("big", "10", "tahun: usia Cruyff saat masuk tim muda Ajax"),
             alt="cruyff", kicker="De Toekomst · Ajax",
             text="Lulusan paling legendarisnya, **Johan Cruyff**, diterima di tim muda Ajax tepat di hari ulang tahunnya "
                  "yang ke-10, **tanpa seleksi formal**. Di final Liga Champions 1995, **7 dari 13 pemain Ajax** yang "
                  "turun adalah lulusan akademi. Gol penentunya dicetak Patrick Kluivert di usia 18 tahun 327 hari, "
                  "**pencetak gol termuda di final Liga Champions.**"),
        dict(file="m2d01-s05-de-toekomst-3", bg="G", top=("chart", 1), kicker="De Toekomst · Ajax",
             source=CIES_SRC,
             text="Mesinnya masih jalan. Data CIES Football Observatory (Januari 2026) mencatat **27 lulusan Ajax** "
                  "bermain di lima liga top Eropa musim ini, **terbanyak untuk klub di luar lima liga itu.** Tapi "
                  "pengaruh terbesar De Toekomst justru lahir di negara lain, dibawa Cruyff ke Barcelona..."),
        dict(file="m2d01-s06-la-masia-1", bg="G", top=("big", "1702", "tahun rumah tani La Masia dibangun"),
             kicker="La Masia · Barcelona",
             text="\"La Masia\" artinya **\"rumah pertanian\"**: rumah tani Catalan dari tahun 1702, di samping Camp Nou. "
                  "Pada **20 Oktober 1979**, rumah ini diubah menjadi asrama pemain muda dari luar kota. Idenya dari "
                  "Cruyff, yang ingin membuat **\"salinan\" akademi Ajax** di Barcelona. Presiden Josep Lluís Núñez setuju."),
        dict(file="m2d01-s07-la-masia-2", bg="G", top=("napkin",), alt="oriol-tort", kicker="La Masia · Barcelona",
             text="Pencari bakat legendarisnya, Oriol Tort, ternyata **seorang sales farmasi** yang mencari talenta di "
                  "sela pekerjaannya. Lalu kisah paling terkenal: komitmen kontrak pertama Messi **ditulis di atas serbet "
                  "makan** pada 14 Desember 2000, saat ia masih 13 tahun. Serbet itu dilelang tahun 2024 dan laku "
                  "sekitar **US$968.600.**"),
        dict(file="m2d01-s08-la-masia-3", bg="G", top=("photo", "ballondor-2010"), top_h=800, clean_top=True, kicker="La Masia · Barcelona",
             source=CIES_SRC,
             text="Tahun 2010, tiga besar Ballon d'Or semuanya lulusan La Masia: **Messi, Iniesta, dan Xavi.** "
                  "Pada 25 November 2012 melawan Levante, Dani Alves cedera dan digantikan Martín Montoya. Sejak itu, "
                  "**kesebelas pemain Barça di lapangan adalah jebolan La Masia.** Barça menang 4-0. Per Januari 2026, "
                  "**40 lulusan La Masia** bermain di lima liga top Eropa, terbanyak di dunia."),
        dict(file="m2d01-s09-cobham-1", bg="G", top=("big", "±57", "hektar luas Cobham Training Centre"),
             alt="chelsea-youth", kicker="Cobham · Chelsea",
             text="Yang paling muda di antara ketiganya. Cobham Training Centre milik Chelsea mulai dipakai tim utama "
                  "tahun 2005 dan **resmi dibuka Juli 2007**, dengan biaya sekitar **£20 juta.** Luasnya sekitar 140 acre "
                  "(±57 hektar). Uniknya, **atap gedung utamanya ditanami rumput sedum** supaya menyatu dengan alam sekitarnya."),
        dict(file="m2d01-s10-cobham-2", bg="G", top=("big", "9×", "juara FA Youth Cup"),
             alt="chelsea-juara", kicker="Cobham · Chelsea",
             text="Dalam waktu singkat, Cobham jadi mesin juara di level junior. Chelsea sudah **9 kali juara FA Youth "
                  "Cup**, termasuk **5 kali beruntun dari 2014 sampai 2018.** Di Eropa, mereka 4 kali masuk final UEFA "
                  "Youth League dalam rentang 2015–2019 dan dua kali juara."),
        dict(file="m2d01-s11-cobham-3", bg="L", top=("photo", "rice-2014"), kicker="Plot twist",
             text="Cobham juga punya \"yang lolos\". **Declan Rice** masuk akademi Chelsea di umur 7 tahun dan berteman "
                  "dengan Mason Mount. **Di usia 14 tahun, ia dilepas.** Rice pindah ke akademi West Ham, merintis dari "
                  "bawah, lalu ke Arsenal, dan kini juara Premier League. **Dilepas akademi ternyata bukan akhir cerita.**"),
        dict(file="m2d01-s12-penutup", bg="L", top=None, last=True, kicker="Giliranmu",
             text="Satu akademi jadi **\"yang asli\"**, satu jadi **\"salinan\" yang melampaui gurunya**, dan satu lagi "
                  "**pendatang baru** yang dibangun dengan uang dan teknologi.",
             question="Menurutmu, akademi mana yang paling keren? Tulis di kolom komentar."),
    ],
    "m2-d02": [
        dict(file="m2d02-s01-cover", bg="G", cover=True, top=("collage", "m2d02-cover-polaroid.png", 1096, 150), top_h=745, hfs=116,
             kicker="Trivia · Ditolak akademi",
             headline="Ditolak akademi, jadi *bintang dunia*",
             sub="Kane, Griezmann, Vardy, dan Robertson"),
        dict(file="m2d02-s02-pembuka", bg="G", top=None, kicker="Sebelum mulai",
             text="Kemarin kita bahas **Declan Rice**, yang dilepas Chelsea di usia 14. Ternyata ia tidak sendirian.\n\n"
                  "Hari ini ada empat pemain lain yang pernah dianggap **\"tidak cukup bagus\"** oleh akademi. Menariknya, "
                  "alasan penolakan mereka hampir selalu sama: **bukan soal kemampuan, tapi soal fisik.**"),
        dict(file="m2d02-s03-kane-1", bg="G", top=("photo", "kane-arsenal"), kicker="Harry Kane · Arsenal",
             text="Harry Kane sempat masuk akademi Arsenal, tapi **dilepas di usia 8 tahun**, setelah hanya satu musim. "
                  "Alasannya diungkap sendiri oleh direktur akademi Arsenal saat itu, Liam Brady: Kane dianggap "
                  "**\"agak gemuk\" dan \"kurang atletis\".** Brady belakangan mengakui keputusan itu adalah sebuah kesalahan."),
        dict(file="m2d02-s04-kane-2", bg="G", top=("photo", "kane-inggris"), kicker="Harry Kane · Tottenham",
             text="Kane pindah ke Watford, lalu **mencetak hattrick ke gawang tim muda Tottenham.** Spurs langsung "
                  "merekrutnya, dan ia menandatangani kontrak pertama tepat di ulang tahunnya yang ke-16. Kini ia "
                  "**pencetak gol terbanyak sepanjang masa timnas Inggris.** Kane sendiri menyebut penolakan Arsenal "
                  "sebagai **\"hal terbaik yang pernah terjadi\"** dalam hidupnya."),
        dict(file="m2d02-s05-griezmann-1", bg="G", top=("photo", "griezmann-prancis"), kicker="Antoine Griezmann · Prancis",
             text="Sebelum jadi juara dunia, Griezmann **ditolak hampir semua akademi di Prancis**: Lyon (klub idolanya), "
                  "Saint-Étienne, Auxerre, sampai Sochaux. Metz bahkan **membatalkan jadwal trial-nya di menit terakhir** "
                  "karena ia dianggap terlalu kecil. Keluarganya mengaku sudah mengirim **ratusan surat** ke berbagai klub."),
        dict(file="m2d02-s06-griezmann-2", bg="G", top=("photo", "griezmann-sociedad"), kicker="Antoine Griezmann · Real Sociedad",
             text="Penyelamatnya datang secara kebetulan. Eric Olhats, pemandu bakat Real Sociedad, sebenarnya tidak sedang "
                  "berburu pemain. Ia hanya mampir ke sebuah turnamen di Paris, dan **10 menit menonton Griezmann sudah "
                  "cukup.** Di usia 14, Griezmann tinggal di rumah Olhats, bersekolah di Prancis dan **menyeberang "
                  "perbatasan setiap hari** untuk berlatih di Spanyol. Pemandu bakat Lyon kemudian menyebutnya "
                  "**\"kesalahan bersejarah\".**"),
        dict(file="m2d02-s07-vardy-1", bg="G", top=("photo", "vardy-fleetwood"), kicker="Jamie Vardy · Sheffield Wednesday",
             text="Jamie Vardy dilepas akademi Sheffield Wednesday, klub idolanya, karena **dianggap terlalu kecil.** "
                  "Ia sempat berhenti bermain bola. Saat kembali, ia bermain di klub non-liga Stocksbridge Park Steels "
                  "dengan bayaran **£30 per minggu**, sambil **bekerja di pabrik pembuat penyangga medis (splint).**"),
        dict(file="m2d02-s08-vardy-2", bg="G", top=("photo", "vardy-leicester"), kicker="Jamie Vardy · Leicester City",
             text="Perlahan ia naik kasta: Stocksbridge, Halifax Town, Fleetwood Town, lalu **Leicester City pada 2012.** "
                  "Di musim 2015/16, Vardy **mencetak gol di 11 laga Premier League beruntun**, sebuah rekor Premier League, dan "
                  "menjadi motor Leicester dalam **salah satu kejutan terbesar dalam sejarah sepak bola.**"),
        dict(file="m2d02-s09-robertson-1", bg="G", top=("photo", "robertson-qp"), kicker="Andy Robertson · Celtic",
             text="Andy Robertson **menangis saat dilepas Celtic di usia 15 tahun**, karena dianggap terlalu kecil dan "
                  "kurang kuat. Ia lalu bergabung dengan Queen's Park, **klub amatir yang tidak menggaji pemainnya.** "
                  "Untuk menyambung hidup, ia bekerja di kantor tiket Stadion Hampden dan sempat menjadi kasir di "
                  "Marks & Spencer. Debut seniornya **hanya ditonton 372 orang.**"),
        dict(file="m2d02-s10-robertson-2", bg="G", top=("photo", "robertson-lfc"), kicker="Andy Robertson · Liverpool",
             text="Dari Queen's Park, ia pindah ke Dundee United, lalu Hull City, dan akhirnya **Liverpool.** "
                  "Pemain yang dulu bekerja di kantor tiket Hampden itu kini **juara Eropa, juara Inggris, sekaligus "
                  "kapten timnas Skotlandia.**"),
        dict(file="m2d02-s11-penutup", bg="L", top=None, last=True, kicker="Giliranmu",
             text="Empat pemain, satu pola: mereka ditolak karena **tubuh mereka belum \"jadi\"**, bukan karena kemampuan "
                  "mereka kurang. Tinggi dan berat badan anak bisa berubah drastis dalam beberapa tahun. **Teknik, mental, "
                  "dan kemauan untuk berkembang** jauh lebih menentukan.",
             question="Menurutmu, kesalahan klub mana yang paling mahal?"),
    ],
    "m2-d03": [
        dict(file="m2d03-s01-cover", bg="G", cover=True, top=("graphic", "h3-cover"), top_h=800, hfs=100,
             kicker="Trivia · Efek usia relatif",
             headline="Bulan lahirmu bisa *menentukan kariermu* di sepak bola"),
        dict(file="m2d03-s02-pembuka", bg="G", top=("graphic", "h3-kane-timeline"), top_h=800, kicker="Sebelum mulai",
             text="Kemarin kita bahas Harry Kane, yang dilepas Arsenal di usia 8. Ternyata **Premier League sendiri** pernah "
                  "menyebut Kane sebagai contoh pemain yang kariernya hampir terhenti karena satu hal sepele: **bulan "
                  "kelahirannya.** Kane lahir 28 Juli, padahal tahun seleksi akademi di Inggris dimulai 1 September. "
                  "Artinya, ia termasuk **anak paling muda di angkatannya.**"),
        dict(file="m2d03-s03-masalah", bg="G", top=("graphic", "h3-selisih"), top_h=800, kicker="Apa masalahnya?",
             text="Anak-anak di akademi dikelompokkan per tahun kelahiran. Jadi dalam satu tim, **selisih umur pemain bisa "
                  "hampir 12 bulan.** Di usia 9 sampai 14 tahun, selisih setahun itu terasa besar: lebih tinggi, lebih kuat, "
                  "lebih matang. Pelatih yang menilai siapa yang paling bagus hari ini cenderung **memilih yang lahir lebih "
                  "dulu.** Fenomena ini disebut **relative age effect.**"),
        dict(file="m2d03-s04-data", bg="G", top=("graphic", "h3-bulan-lahir"), top_h=800, kicker="Datanya",
             text="Sebuah studi di akademi klub profesional Inggris selama **12 musim** mencatat **556 pemain.** Hasilnya, "
                  "**40% lahir di September–November**, kuartal pertama tahun seleksi. Yang lahir di Juni–Agustus, kuartal "
                  "terakhir, **hanya 14%.**"),
        dict(file="m2d03-s05-bukan-inggris", bg="G", top=("graphic", "h3-u17-senior"), top_h=800, kicker="Bukan cuma di Inggris",
             text="Di Indonesia dan sebagian besar negara, kelompok usia dihitung **per tahun kalender.** Artinya, anak yang "
                  "lahir **Januari–Maret** yang diuntungkan, sedangkan yang lahir **Oktober–Desember** tertinggal. Pola yang "
                  "sama ditemukan di **tim nasional usia muda di sepuluh negara Eropa.**"),
        dict(file="m2d03-s06-plot-twist", bg="G", top=("graphic", "h3-4x"), top_h=800, kicker="Plot twist",
             text="Tapi ada kejutan. Studi yang sama menemukan, pemain yang lahir di kuartal terakhir justru **sekitar 4 kali "
                  "lebih mungkin mendapat kontrak profesional** dibanding yang lahir di kuartal pertama. Studi lain menemukan "
                  "**nilai pasar mereka menyalip** pemain yang lahir di awal tahun begitu memasuki usia U-21 sampai U-23."),
        dict(file="m2d03-s07-underdog", bg="G", top=("graphic", "h3-underdog"), top_h=800, kicker="Kenapa bisa begitu?",
             text="Ini disebut **underdog hypothesis.** Pemain yang lebih muda dan lebih kecil tidak bisa mengandalkan fisik. "
                  "Mereka terpaksa **mengasah teknik, cara membaca permainan, dan mental** untuk bertahan. Riset di akademi "
                  "Premier League menemukan, pemain yang telat tumbuh tapi tetap dipertahankan klub punya **strategi belajar "
                  "yang lebih adaptif.**"),
        dict(file="m2d03-s08-bio-banding", bg="G", top=("graphic", "h3-biobanding"), top_h=800, kicker="Solusinya: bio-banding",
             text="Premier League mulai memperkenalkan **bio-banding** di program kompetisi akademinya pada **2016.** Pemain "
                  "dikelompokkan berdasarkan **kematangan tubuhnya, bukan tanggal lahirnya.** Dalam turnamen percobaannya, "
                  "pemain yang matang lebih cepat mengaku tertantang karena tidak bisa lagi mengandalkan fisik dan harus "
                  "mengubah gaya mainnya."),
        dict(file="m2d03-s09-pesan", bg="G", top=("graphic", "h3-pesan"), top_h=800, kicker="Pesannya",
             text="Menilai pemain muda dari ukuran tubuh hari ini bisa membuat kita **kehilangan Harry Kane berikutnya.** "
                  "Penilaian bakat yang adil melihat **teknik, cara berpikir, dan potensi jangka panjang**, sambil "
                  "memperhitungkan usia dan kematangan biologis anak."),
        dict(file="m2d03-s10-penutup", bg="L", top=("graphic", "h3-kalender"), top_h=800, last=True, kicker="Giliranmu",
             text="Cek kalender di atas: apakah kamu termasuk yang **\"diuntungkan\"**, atau justru **si underdog**?",
             question="Kamu lahir bulan apa? Tulis di komentar."),
    ],
}
