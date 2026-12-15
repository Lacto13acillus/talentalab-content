# Isi seri Mata Scout. Satu dict = satu slide PNG 1080x1350.
# Grafis 1080x800 dari aset-foto/<folder>/ buatan sendiri, jadi tanpa kredit di footer.
#
# Markup:
#   headline: *frasa* = lime (di latar lime: tetap ink, digaris bawah)
#   text:     **frasa** = ditonjolkan
# crop = (y_atas, y_bawah) bagian grafis yang dipakai, dalam piksel grafis asli.

# Satu seri = name (label seri), title (judul seri di cover), slides, dan story (opsional, 1080x1920).

SERIES = {
    "m2-d04": dict(name="Mata Scout #1", title="Apa yang dicatat scout saat kamu main?", slides=[
        dict(file="m2d04-s01-cover", cover=True, img="m2-h4/h4_s01_cover.jpg", crop=(128, 752),
             headline="Scout tidak menonton *semua* pemain.",
             text="Di lapangan ada 22 pemain, tapi scout biasanya hanya fokus ke **1–3 orang per laga.** "
                  "Kalau kamu salah satunya, ini hal-hal yang dia catat."),
        dict(file="m2d04-s02-4-sudut", img="m2-h4/h4_s02_4sudut.jpg", topic="Empat sudut penilaian",
             headline="Bukan cuma soal *skill*.",
             text="Akademi di Inggris memakai **FA 4 Corner Model**: teknik dan taktik, fisik, psikologis, dan sosial. "
                  "Dua yang pertama terlihat saat kamu pegang bola. **Dua yang terakhir dicatat tanpa kamu sadari.**"),
        dict(file="m2d04-s03-atribut", img="m2-h4/h4_s03_atribut.jpg", topic="Atribut nomor 1",
             headline="*First touch* nomor satu.",
             text="Sebuah studi bertanya kepada 20 pelatih dan perekrut pemain U-13 tentang atribut yang paling penting. "
                  "**First touch** ada di posisi teratas dengan skor **8,50 dari 9.** Di bawahnya ada 1 lawan 1, "
                  "menendang bola, mengambil keputusan, dan mau dilatih."),
        dict(file="m2d04-s04-fisik", img="m2-h4/h4_s04_fisik.jpg", topic="Fisik belum prioritas",
             headline="Cepat dan kuat? *Belum wajib.*",
             text="Kecepatan, kekuatan, kelincahan, keseimbangan, dan postur **dicoret dari daftar prioritas sejak ronde "
                  "pertama.** Alasannya, fisik bisa menyusul setelah masa pertumbuhan, sedangkan **teknik jauh lebih "
                  "sulit diajarkan belakangan.**"),
        dict(file="m2d04-s05-tanpa-bola", img="m2-h4/h4_s05_tanpabola.jpg", topic="Gerak tanpa bola",
             headline="Saat tidak pegang bola, kamu *tetap dinilai.*",
             text="Perekrut menilai pemain lewat **laga dan small-sided game**, bukan tes drill. Yang diperhatikan: "
                  "cara kamu menghadapi tekanan, apakah bola tetap di kakimu, dan **ke mana kamu bergerak saat tidak "
                  "pegang bola.**"),
        dict(file="m2d04-s06-sikap", img="m2-h4/h4_s06_sikap.jpg", topic="Sikap", crop=(128, 772),
             headline="Penilaian dimulai *sebelum kick-off.*",
             text="Kepala Talent ID FA menyebut scout memperhatikan cara pemain datang, pemanasan, berinteraksi dengan "
                  "rekan, menghadapi wasit, dan bereaksi saat keadaan tidak berjalan baik. **\"Sikap positif\" dinilai "
                  "dari cara pemain merespons kesalahannya.**"),
        dict(file="m2d04-s07-potensi", img="m2-h4/h4_s07_potensi.jpg", topic="Performa vs potensi",
             headline="Ada *dua nilai*, bukan satu.",
             text="Scout memberi **nilai performa** yang dibaca dengan konteks: kualitas lawan, posisi, lawan langsung, "
                  "dan seberapa cepat pemain itu matang. Scout juga memberi **nilai potensi**, yaitu arah perkembangan "
                  "pemain: naik, stagnan, atau sedang \"dip\". FA sengaja memakai kata \"dip\" karena **performa pemain "
                  "muda memang naik-turun.**"),
        dict(file="m2d04-s08-penutup", last=True, img="m2-h4/h4_s08_checklist.jpg", topic="Penutup",
             headline="Bawa ini ke *latihan berikutnya.*",
             text="Latih first touch, terus bergerak tanpa bola, lakukan pemanasan dengan serius, dan **bangkit "
                  "setelah salah.**",
             teaser=("Mata Scout #2", "Sekarang giliran kamu jadi scout.")),
    ]),
    "m2-d05": dict(name="Mata Scout #2", title="Jadi scout sehari", slides=[
        dict(file="m2d05-s01-cover", cover=True, img="m2-d5/h5_s01_cover.jpg", crop=(128, 752),
             headline="Slot akademi tinggal satu. *Kamu scout-nya.*",
             text="Dua pemain, satu tempat. **Geser, baca catatannya, lalu putuskan.**"),
        dict(file="m2d05-s02-aturan", img="m2-d5/h5_s02_aturan.jpg", topic="Aturan main",
             headline="*Aturan* main.",
             text="Kamu menonton satu laga U-14 dan dua gelandang menarik perhatianmu. **Akademi hanya punya satu "
                  "slot.** Pakai catatan scout di samping sebagai panduan."),
        dict(file="m2d05-s03-pemain-a", img="m2-d5/h5_s03_pemainA.jpg", topic="Profil pemain",
             headline="Pemain *A*.",
             text="Lahir bulan **Januari**, tingginya **172 cm**, dan mencetak **2 gol.** Ia paling besar dan paling "
                  "cepat di lapangan. Dari lembar pertandingan, dialah bintang hari ini."),
        dict(file="m2d05-s04-pemain-b", img="m2-d5/h5_s04_pemainB.jpg", topic="Profil pemain",
             headline="Pemain *B*.",
             text="Lahir bulan **November**, tingginya **156 cm**, tanpa gol dan dengan **1 assist.** Sekilas, ia "
                  "jarang terlihat menonjol."),
        dict(file="m2d05-s05-momen-1", img="m2-d5/h5_s05_momen1.jpg", topic="Momen 1",
             headline="Saat *ditekan* lawan.",
             text="Dari enam kali menerima bola di bawah tekanan, A **kehilangan bola tiga kali.** "
                  "B **mengontrol bola dengan bersih lima kali.**"),
        dict(file="m2d05-s06-momen-2", img="m2-d5/h5_s06_momen2.jpg", topic="Momen 2",
             headline="Saat *tidak pegang* bola.",
             text="Saat tim menyerang, A **menunggu bola** di satu area. B **terus bergerak** mencari ruang kosong."),
        dict(file="m2d05-s07-momen-3", img="m2-d5/h5_s07_momen3.jpg", topic="Momen 3",
             headline="Menit 60, sama-sama *kehilangan bola.*",
             text="A **protes ke wasit** lalu menunduk. B **langsung pressing balik** dan meminta bola lagi."),
        # grafis slide 8 disunting (hasil/assets/): baris "menyusul di story" diganti ajakan geser ke slide 9
        dict(file="m2d05-s08-giliranmu", img="../hasil/assets/m2d05-s08-giliranmu-jawaban.jpg", topic="Giliranmu",
             headline="*A* atau *B*?",
             text="Tulis pilihanmu di kolom komentar, ditambah **satu alasan seperti laporan scout.** "
                  "Sudah memutuskan? Geser untuk lihat jawaban versi scout."),
        dict(file="m2d05-s09-jawaban", last=True, img="m2-d5/h5_s09_pembahasan.jpg", topic="Jawaban",
             headline="Ini jawaban versi *scout.*",
             text="A unggul di **performa hari ini**, tapi ia hampir 10 bulan lebih tua dan lebih cepat matang. "
                  "B unggul di **potensi.** Banyak scout akan memilih B, tapi **tidak mencoret A**: "
                  "A tetap dicatat untuk dipantau lagi."),
    ]),
    "m2-d06": dict(name="Mata Scout #3", title="Bakat bukan satu-satunya", slides=[
        dict(file="m2d06-s01-cover", cover=True, img="m2-h6/h6_s01_cover.jpg", crop=(150, 760),
             headline="Skill bintang lima, tapi tetap *tidak dipilih.*",
             text="Teknik dan kecepatanmu bagus. Tapi di laporan scout **masih ada kolom yang kosong.** "
                  "Ini yang sering dilupakan."),
        dict(file="m2d06-s02-5c", img="m2-h6/h6_s02_5c.jpg", topic="Kerangka 5C",
             headline="Lima *\"C\"* yang dicatat scout.",
             text="Lima C itu adalah **komitmen, komunikasi, konsentrasi, kontrol emosi, dan percaya diri.** "
                  "FA memasukkan 5C ke strategi nasional pengembangan pemain untuk tim-tim Inggris pada **2014.** "
                  "5C juga menjadi dasar modul psikologi FA Level 4 untuk pelatih."),
        dict(file="m2d06-s03-komitmen", img="m2-h6/h6_s03_komitmen.jpg", topic="C1 · Komitmen",
             headline="Siapa yang mau *berusaha lebih?*",
             text="Satu studi meneliti pemain muda elite (159 orang) dan non-elite (285 orang) berusia 11–17 tahun. "
                  "Hasilnya, **pemain elite lebih mau berusaha keras** di latihan maupun pertandingan. Pada studi "
                  "lanjutan dengan 256 pemain elite, pemain dengan skor refleksi tinggi **lebih mungkin masuk kelompok "
                  "level internasional (OR = 1,69).**"),
        dict(file="m2d06-s04-komunikasi", img="m2-h6/h6_s04_komunikasi.jpg", topic="C2 · Komunikasi",
             headline="*Perekat* kerja sama tim.",
             text="Para peneliti 5C menyebut komunikasi sebagai keterampilan sosial yang berfungsi seperti **lem perekat "
                  "kerja sama tim.** Contoh yang dicatat positif: memanggil bola, memberi informasi ke rekan, dan "
                  "menyemangati tim. Contoh yang dicatat negatif: diam sepanjang laga dan menyalahkan rekan."),
        dict(file="m2d06-s05-konsentrasi", img="m2-h6/h6_s05_konsentrasi.jpg", topic="C3 · Konsentrasi",
             headline="Fokus pada hal yang tepat, di *waktu yang tepat.*",
             text="Konsentrasi adalah kemampuan fokus pada hal yang tepat di waktu yang tepat. Pemain dengan "
                  "konsentrasi baik **cepat fokus lagi setelah terganggu**, dan **posisinya tetap rapi sampai menit akhir.**"),
        dict(file="m2d06-s06-kontrol", img="m2-h6/h6_s06_kontrol.jpg", topic="C4 · Kontrol emosi",
             headline="Tenang saat keadaan *tidak berpihak.*",
             text="Contohnya **menerima keputusan wasit** dan **tetap tenang saat tim tertinggal.** Yang dicatat "
                  "negatif adalah protes berlebihan dan kartu yang didapat karena emosi."),
        dict(file="m2d06-s07-percaya-diri", img="m2-h6/h6_s07_percayadiri.jpg", topic="C5 · Percaya diri",
             headline="Berani *minta bola.*",
             text="Contohnya **berani meminta bola saat ditekan** dan **mencoba lagi setelah gagal.** Yang dicatat "
                  "negatif adalah bersembunyi dari bola dan selalu bermain aman."),
        dict(file="m2d06-s08-penutup", last=True, img="m2-h6/h6_s08_penutup.jpg", scale=0.74, crop=(128, 770),
             topic="Penutup",
             headline="Apa kata *penelitian?*",
             # dipadatkan dari naskah supaya muat; angka 14.977 partisipan dan detail bias ada di caption/sumber
             text="Sebuah tinjauan menemukan **48 faktor psikososial** yang terkait dengan perkembangan bakat sepak bola. "
                  "Tapi menurut sebuah meta-analisis, pengaruh faktor psikologis pada performa masa depan **kecil dan "
                  "buktinya belum pasti.** Kesimpulannya, **mental bukan pengganti skill, tapi bisa menjadi pembeda.**",
             ask="Nilai dirimu 1–5 di setiap C. Mana yang paling perlu kamu latih?"),
    ]),
    "m3-d01": dict(name="Mata Scout #4", title="Posisi beda, kacamata beda", slides=[
        dict(file="m3d01-s01-cover", cover=True, img="m3-h1/m3h1_s01_cover.jpg", crop=(166, 730),
             headline="Scout nggak pakai kacamata yang sama untuk *semua posisi.*",
             text="Kiper, bek, gelandang, dan penyerang **dinilai dari hal yang beda.** Ini yang dicari di tiap posisi."),
        dict(file="m3d01-s02-ringkasan", img="m3-h1/m3h1_s02_ringkasan.jpg", topic="Ringkasan",
             headline="Satu posisi, *satu fokus.*",
             text="**Kiper:** kakinya, bukan cuma tangannya.\n"
                  "**Bek:** caranya membaca situasi dan bereaksi cepat.\n"
                  "**Gelandang:** scanning dan stamina.\n"
                  "**Penyerang:** sprint tanpa bola."),
        dict(file="m3d01-s03-kiper", img="m3-h1/m3h1_s03_kiper.jpg", topic="Kiper",
             headline="Kiper lebih sering pakai *kaki.*",
             text="Sebuah analisis 92 laga tim League Two Inggris selama dua musim menemukan bahwa **69–70% aksi kiper "
                  "dilakukan dengan kaki** dan 30–31% dengan tangan. Artinya, kiper memakai kaki lebih dari dua kali "
                  "lebih sering dibanding tangan. Studi lain yang memakai 14.671 data laga di liga top Eropa menemukan "
                  "bahwa yang membedakan kiper elite dari kiper sub-elite adalah **kemampuan kakinya, bukan semata "
                  "tangannya.**"),
        dict(file="m3d01-s04-bek", img="m3-h1/m3h1_s04_bek.jpg", topic="Bek",
             headline="Larinya paling sedikit, tapi reaksinya harus *paling cepat.*",
             text="Bek tengah menempuh **jarak paling pendek** dan paling sedikit berlari dengan intensitas tinggi. "
                  "Tapi mereka **melakukan akselerasi lebih banyak** daripada penyerang, gelandang sayap, dan bek sayap. "
                  "Bek bagus bukan yang paling banyak lari, melainkan **yang paling cepat membaca bahaya.**"),
        dict(file="m3d01-s05-gelandang", img="m3-h1/m3h1_s05_gelandang.jpg", topic="Gelandang", crop=(130, 762),
             headline="Lari paling jauh, *nengok paling sering.*",
             # "profesional" ditambahkan sesuai catatan brief: data dari pemain dewasa, bukan pemain muda
             text="Gelandang menempuh **jarak total yang jauh lebih besar** dibanding bek dan penyerang. Studi terhadap "
                  "27 pemain profesional sebuah klub Premier League juga menemukan bahwa gelandang tengah dan bek tengah "
                  "**paling sering scanning**, sedangkan penyerang paling jarang. Jadi yang dinilai bukan cuma kakinya, "
                  "**tapi juga matanya.**"),
        dict(file="m3d01-s06-penyerang", img="m3-h1/m3h1_s06_penyerang.jpg", topic="Penyerang",
             headline="Gol dimulai dari *sprint.*",
             text="Para peneliti menganalisis 360 gol di Bundesliga. Aksi yang paling sering dilakukan pencetak gol "
                  "sebelum mencetak gol adalah **sprint lurus (45%)**, disusul lompat (16%), lalu berputar dan sprint "
                  "ganti arah (masing-masing 6%). Sebagian besar sprint itu dilakukan **tanpa lawan dan tanpa bola.**"),
        dict(file="m3d01-s07-penutup", last=True, img="m3-h1/m3h1_s07_penutup.jpg", topic="Penutup",
             scale=0.74, crop=(128, 700),
             headline="Bandingkan dirimu dengan *tuntutan posisimu.*",
             text="Bek nggak perlu minder karena golnya lebih sedikit dari striker. Pertanyaan yang lebih tepat: "
                  "**sudah cukupkah aku memenuhi tuntutan posisiku sendiri?**",
             ask="Kamu main di posisi apa? Tulis di komentar."),
    ]),
}
