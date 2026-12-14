// Generator laporan proyek akhir PBO (docx). Dua tahap: build -> render PDF ->
// baca nomor halaman -> build ulang dengan daftar isi/gambar/tabel terisi.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell,
  AlignmentType, HeadingLevel, WidthType, ExternalHyperlink, ShadingType, BorderStyle, Footer,
  PageNumber, NumberFormat, LevelFormat, PageBreak, PositionalTab,
  PositionalTabAlignment, PositionalTabRelativeTo, PositionalTabLeader, TabStopType, LineRuleType, TabStopPosition,
} = require("docx");

const ROOT = "/home/user/tugas-akhir-pbo";
const IMG = path.join(ROOT, "docs/laporan/gambar");
const OUT = process.argv[2];
const HALAMAN = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], "utf8")) : {};

const FONT = "Times New Roman";
const MONO = "Courier New";
const TEXT_W = 7938; // 14 cm area tulis (A4, margin kiri 4 cm, kanan 3 cm)

// ---------------------------------------------------------------------------
// Helper teks
// ---------------------------------------------------------------------------
// Teks dengan *miring* dan `kode` sederhana
function runs(teks, opts = {}) {
  const hasil = [];
  const re = /(`[^`]+`|\*[^*]+\*|\*\*[^*]+\*\*)/g;
  let last = 0, m;
  while ((m = re.exec(teks))) {
    if (m.index > last) hasil.push(new TextRun({ text: teks.slice(last, m.index), ...opts }));
    const t = m[0];
    if (t.startsWith("`")) hasil.push(new TextRun({ text: t.slice(1, -1), font: MONO, size: 21, ...opts }));
    else if (t.startsWith("**")) hasil.push(new TextRun({ text: t.slice(2, -2), bold: true, ...opts }));
    else hasil.push(new TextRun({ text: t.slice(1, -1), italics: true, ...opts }));
    last = m.index + t.length;
  }
  if (last < teks.length) hasil.push(new TextRun({ text: teks.slice(last), ...opts }));
  return hasil;
}

const p = (teks, o = {}) => new Paragraph({
  children: runs(teks),
  alignment: o.align || AlignmentType.JUSTIFIED,
  indent: o.noIndent ? undefined : { firstLine: 567 },
  spacing: { after: 120 },
  ...o.extra,
});
const pNo = (teks, o = {}) => p(teks, { ...o, noIndent: true });

const bullet = (teks, ref = "bullet", level = 0) => new Paragraph({
  children: runs(teks), numbering: { reference: ref, level },
  alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 },
});
let numInstance = 0;
const numbered = (items) => { numInstance++; return items.map((t) => new Paragraph({
  children: runs(t), numbering: { reference: "angka", level: 0, instance: numInstance },
  alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 },
})); };

const bab = (teks) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun(teks)] });
const sub = (teks) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(teks)] });
const sub3 = (teks) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(teks)] });
const kosong = () => new Paragraph({ children: [] });
const REPO = "https://github.com/hafizhayatillah-bit/tugas-akhir-pbo";
const APP = "https://kopikita-pbo.streamlit.app/";
const tautan = (url, o = {}) => new ExternalHyperlink({ link: url,
  children: [new TextRun({ text: url, style: "Hyperlink", color: "1F4E9A", underline: {}, ...o })] });
const pTautan = (label, url) => new Paragraph({ spacing: { after: 120 },
  children: [new TextRun({ text: label, bold: true }), tautan(url)] });

// ---------------------------------------------------------------------------
// Gambar, tabel, kode
// ---------------------------------------------------------------------------
const daftarGambar = [];
const daftarTabel = [];
const daftarIsi = [];

function gambar(file, label, judul, lebar = 520) {
  const data = fs.readFileSync(path.join(IMG, file));
  // ukuran asli dari header JPEG/PNG
  const { w, h } = ukuranGambar(data);
  daftarGambar.push({ label, judul });
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60, line: 240, lineRule: LineRuleType.AUTO }, keepNext: true,
      children: [new ImageRun({ type: file.endsWith(".png") ? "png" : "jpg", data,
        transformation: { width: lebar, height: Math.round(lebar * h / w) },
        altText: { title: label, description: judul, name: label } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 },
      children: [new TextRun({ text: `${label} `, bold: true, size: 22 }), new TextRun({ text: judul, size: 22 })] }),
  ];
}

function ukuranGambar(buf) {
  if (buf[0] === 0x89) return { w: buf.readUInt32BE(16), h: buf.readUInt32BE(20) };
  let i = 2;
  while (i < buf.length) {
    const marker = buf[i + 1];
    const len = buf.readUInt16BE(i + 2);
    if (marker >= 0xc0 && marker <= 0xc3) return { h: buf.readUInt16BE(i + 5), w: buf.readUInt16BE(i + 7) };
    i += 2 + len;
  }
  throw new Error("ukuran gambar tidak terbaca");
}

const garis = { style: BorderStyle.SINGLE, size: 4, color: "8C8C8C" };
const borders = { top: garis, bottom: garis, left: garis, right: garis };

function tabel(label, judul, kolom, baris, lebar) {
  daftarTabel.push({ label, judul });
  const total = lebar.reduce((a, b) => a + b, 0);
  const sel = (teks, i, kepala) => new TableCell({
    borders, width: { size: lebar[i], type: WidthType.DXA },
    shading: kepala ? { fill: "E5D7C4", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(teks).split("\n").map((t) => new Paragraph({
      children: runs(t, { size: 21, bold: kepala || undefined }),
      alignment: kepala ? AlignmentType.CENTER : AlignmentType.LEFT, spacing: { line: 260 } })),
  });
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 80 },
      children: [new TextRun({ text: `${label} `, bold: true, size: 22 }), new TextRun({ text: judul, size: 22 })] }),
    new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: lebar,
      rows: [new TableRow({ tableHeader: true, children: kolom.map((k, i) => sel(k, i, true)) }),
        ...baris.map((b) => new TableRow({ cantSplit: true, children: b.map((t, i) => sel(t, i, false)) }))] }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}

// Potongan kode diambil langsung dari file sumber beserta nomor barisnya
function ambilKode(file, mulai, akhir) {
  const baris = fs.readFileSync(path.join(ROOT, file), "utf8").split("\n");
  const a = baris.findIndex((l) => l.includes(mulai));
  if (a < 0) throw new Error(`pola awal tidak ada: ${file} :: ${mulai}`);
  let b = a;
  if (typeof akhir === "number") b = a + akhir - 1;
  else { b = baris.findIndex((l, i) => i >= a && l.includes(akhir)); if (b < 0) throw new Error(`pola akhir tidak ada: ${akhir}`); }
  return { file, dari: a + 1, sampai: b + 1, isi: baris.slice(a, b + 1) };
}

let nomorKode = 0;
function kode(file, mulai, akhir) {
  const k = ambilKode(file, mulai, akhir);
  nomorKode++;
  const paragraf = k.isi.map((l, i) => new Paragraph({
    keepLines: true,
    shading: { fill: "F5F1E8", type: ShadingType.CLEAR, color: "auto" },
    spacing: { before: 0, after: 0, line: 240 },
    border: i === 0 ? { top: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 },
      left: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 },
      right: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 } }
      : i === k.isi.length - 1 ? { bottom: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 },
        left: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 },
        right: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 } }
        : { left: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 },
          right: { style: BorderStyle.SINGLE, size: 4, color: "B9AE96", space: 4 } },
    indent: { left: 120 + 380, right: 120, hanging: 380 },
    children: [
      new TextRun({ text: String(k.dari + i).padStart(3, " ") + " ", font: MONO, size: 14, color: "8C8C8C" }),
      new TextRun({ text: l.length ? l : " ", font: MONO, size: 15 }),
    ],
  }));
  return [
    new Paragraph({ keepNext: true, spacing: { before: 160, after: 60 },
      children: [new TextRun({ text: `Kode ${nomorKode} `, bold: true, size: 21 }),
        new TextRun({ text: `${k.file} (baris ${k.dari}–${k.sampai})`, size: 21, font: MONO })] }),
    ...paragraf,
    new Paragraph({ spacing: { after: 160 }, children: [] }),
  ];
}

// ---------------------------------------------------------------------------
// Daftar isi / gambar / tabel (nomor halaman dari tahap pertama)
// ---------------------------------------------------------------------------
function barisDaftar(teks, halaman, indent = 0, tebal = false, hanging = false) {
  return new Paragraph({
    indent: { left: indent + (hanging ? 1300 : 0), hanging: hanging ? 1300 : 0, right: 500 },
    spacing: { after: 60, line: 276, lineRule: LineRuleType.AUTO },
    tabStops: [{ type: TabStopType.RIGHT, position: TEXT_W, leader: "dot" }],
    children: [new TextRun({ text: teks, bold: tebal }),
      new TextRun({ text: "\t" + String(halaman ?? "00"), bold: tebal })],
  });
}
const judulDepan = (teks) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 360 },
  children: [new TextRun({ text: teks, bold: true, size: 28 })] });

// ===========================================================================
// ISI LAPORAN
// ===========================================================================
const isi = [];
const H1 = (t) => { daftarIsi.push({ teks: t, level: 1 }); return bab(t); };
const H2 = (t) => { daftarIsi.push({ teks: t, level: 2 }); return sub(t); };
const H3 = (t) => sub3(t);

// ----------------------------- BAB I ---------------------------------------
isi.push(H1("BAB I PENDAHULUAN"));
isi.push(H2("1.1 Latar Belakang"));
isi.push(p("Banyak kafe skala kecil masih mencatat pesanan secara manual atau dengan kalkulator. Cara ini rawan kesalahan, terutama ketika ada aturan diskon yang berbeda untuk pelanggan member, pajak restoran (PB1) yang harus dihitung dari harga setelah diskon, serta kembalian yang perlu dipecah ke dalam pecahan uang. Selain itu, stok menu sering tidak terpantau sehingga pemilik baru mengetahui sebuah menu habis ketika pelanggan sudah memesan."));
isi.push(p("Pemrograman Berorientasi Objek (PBO) memodelkan benda di dunia nyata sebagai objek yang memiliki atribut dan perilaku. Dalam konteks kafe, menu, item pesanan, dan pesanan adalah entitas yang secara alami dapat dimodelkan sebagai *class*. Makanan dan minuman memiliki sifat yang sama (kode, nama, harga, stok) tetapi juga perbedaan (pilihan porsi dan ukuran), sehingga cocok untuk menerapkan konsep pewarisan (*inheritance*) dan polimorfisme."));
isi.push(p("Bahasa Python dipilih karena sintaksnya ringkas dan mendukung PBO secara penuh, sedangkan Streamlit dipakai untuk membangun antarmuka web langsung dari kode Python tanpa perlu menulis aplikasi *front-end* terpisah. Aplikasi yang dibangun dengan Streamlit juga dapat dipublikasikan melalui Streamlit Community Cloud sehingga dapat diakses melalui peramban web."));
isi.push(p("Berdasarkan hal tersebut, penulis membangun **KopiKita**, sebuah aplikasi kasir (*point of sale*) kafe berbasis Python dan Streamlit. Aplikasi ini sekaligus menjadi sarana penerapan seluruh materi mata kuliah Pemrograman Berorientasi Objek, yaitu komentar, identifier dan tipe data; class dan object; pewarisan; operator; percabangan; pengulangan; array; fungsi; serta input/output."));
isi.push(H2("1.2 Rumusan Masalah"));
isi.push(...numbered([
  "Bagaimana merancang aplikasi kasir kafe dengan menerapkan konsep Pemrograman Berorientasi Objek menggunakan bahasa Python?",
  "Bagaimana menerapkan materi Sesi 3 sampai Sesi 13 (komentar, identifier, tipe data, class dan object, pewarisan, operator, percabangan, pengulangan, array, fungsi, dan input/output) ke dalam fitur aplikasi yang nyata?",
  "Bagaimana menyajikan aplikasi tersebut agar dapat dijalankan dan diakses melalui peramban web?",
]));
isi.push(H2("1.3 Tujuan"));
isi.push(...numbered([
  "Membangun aplikasi kasir kafe yang mencatat pesanan serta menghitung diskon, pajak, total, dan kembalian secara otomatis.",
  "Menunjukkan penerapan setiap materi perkuliahan PBO pada bagian kode dan fitur aplikasi yang jelas.",
  "Mempublikasikan aplikasi melalui Streamlit Community Cloud agar dapat diakses secara daring.",
]));
isi.push(H2("1.4 Manfaat"));
isi.push(bullet("**Bagi penulis:** memperdalam pemahaman konsep PBO melalui pembuatan aplikasi yang utuh, mulai dari perancangan class hingga publikasi."));
isi.push(bullet("**Bagi pembaca:** memberikan contoh konkret bagaimana materi PBO diterjemahkan menjadi kode program yang bekerja."));
isi.push(bullet("**Bagi pengguna (kafe kecil):** menyediakan alat bantu kasir sederhana yang mengurangi kesalahan hitung dan membantu memantau stok."));
isi.push(H2("1.5 Batasan Masalah"));
isi.push(...numbered([
  "Data menu, transaksi, dan pengaturan disimpan dalam file CSV dan JSON, bukan pada sistem basis data.",
  "Aplikasi digunakan oleh satu kasir tanpa fitur login atau pembagian hak akses.",
  "Pada Streamlit Community Cloud, perubahan data tidak bersifat permanen dan kembali ke data awal ketika aplikasi dimulai ulang.",
  "Metode pembayaran QRIS dan kartu debit hanya dicatat sebagai metode, tidak terhubung dengan layanan pembayaran.",
  "Data transaksi 30 hari yang ditampilkan pada grafik Beranda adalah data demo yang dibangkitkan oleh program (kode transaksi berawalan `DMO`) untuk keperluan demonstrasi.",
]));

// ----------------------------- BAB II --------------------------------------
isi.push(H1("BAB II LANDASAN TEORI"));
isi.push(H2("2.1 Python dan Streamlit"));
isi.push(p("Python adalah bahasa pemrograman tingkat tinggi yang bersifat *interpreted* dan mendukung beberapa paradigma, termasuk pemrograman berorientasi objek. Seluruh nilai di Python adalah objek, dan class didefinisikan dengan kata kunci `class` (Python Software Foundation, 2026)."));
isi.push(p("Streamlit adalah pustaka Python sumber terbuka untuk membuat aplikasi web interaktif. Setiap kali pengguna berinteraksi dengan sebuah komponen, Streamlit menjalankan ulang skrip dari atas ke bawah. Untuk menjaga data antar-eksekusi disediakan `st.session_state`, untuk mempercepat pembacaan data disediakan `st.cache_data`, dan untuk membatasi eksekusi ulang hanya pada sebagian halaman disediakan `st.fragment` (Snowflake Inc., 2026)."));
isi.push(H2("2.2 Komentar, Identifier, dan Tipe Data"));
isi.push(p("Komentar adalah teks yang diabaikan interpreter dan berfungsi sebagai dokumentasi. Python mengenal komentar satu baris yang diawali tanda `#` serta *docstring* yang ditulis di antara tiga tanda kutip. Identifier adalah nama yang diberikan pada variabel, fungsi, atau class; konvensi PEP 8 menganjurkan `snake_case` untuk variabel dan fungsi, `PascalCase` untuk class, dan `HURUF_KAPITAL` untuk konstanta (van Rossum dkk., 2001). Tipe data dasar Python meliputi `int`, `float`, `str`, dan `bool`, sedangkan tipe koleksi meliputi `list`, `tuple`, `dict`, dan `set`."));
isi.push(H2("2.3 Class dan Object"));
isi.push(p("Class adalah cetak biru yang mendefinisikan atribut (data) dan method (perilaku), sedangkan object adalah wujud nyata (*instance*) dari class. Method khusus `__init__` berperan sebagai *constructor* yang dijalankan saat object dibuat. Atribut yang diawali dua garis bawah (misalnya `__harga`) menjadi atribut privat yang hanya dapat diakses dari dalam class, dan aksesnya dapat dikendalikan melalui *getter* dan *setter* dengan dekorator `@property`. Konsep ini disebut enkapsulasi."));
isi.push(H2("2.4 Pewarisan (Inheritance) dan Polimorfisme"));
isi.push(p("Pewarisan memungkinkan sebuah class anak (*subclass*) mewarisi atribut dan method class induk (*superclass*). Class anak dapat menambah atribut baru, memanggil constructor induk dengan `super().__init__()`, dan menimpa (*override*) method induk. Polimorfisme adalah kemampuan pemanggilan method yang sama menghasilkan perilaku berbeda sesuai jenis object yang menerimanya."));
isi.push(H2("2.5 Operator"));
isi.push(p("Operator adalah simbol untuk melakukan operasi terhadap nilai. Python menyediakan operator aritmatika (`+`, `-`, `*`, `/`, `//`, `%`), operator perbandingan (`==`, `!=`, `<`, `<=`, `>`, `>=`), operator logika (`and`, `or`, `not`), operator penugasan majemuk (`+=`, `-=`), serta operator keanggotaan (`in`)."));
isi.push(H2("2.6 Percabangan"));
isi.push(p("Percabangan digunakan untuk menjalankan blok kode berdasarkan kondisi. Bentuk yang digunakan dalam proyek ini adalah `if`, `if-else`, `if-elif-else`, ekspresi kondisional satu baris (`a if kondisi else b`), dan `match-case` yang tersedia sejak Python 3.10."));
isi.push(H2("2.7 Pengulangan"));
isi.push(p("Pengulangan menjalankan blok kode berulang kali. Perulangan `for` digunakan untuk menelusuri elemen sebuah koleksi, sedangkan `while` berjalan selama kondisinya bernilai benar. Python juga menyediakan *list comprehension* untuk membentuk list baru dari hasil perulangan secara ringkas."));
isi.push(H2("2.8 Array (List, Tuple, dan Dictionary)"));
isi.push(p("Python tidak memiliki tipe array bawaan seperti bahasa C, tetapi struktur `list` berfungsi sebagai array dinamis yang elemennya diakses melalui indeks mulai dari 0. `tuple` adalah array yang tidak dapat diubah (*immutable*), sedangkan `dict` menyimpan pasangan kunci dan nilai. Elemen dapat diakses dengan indeks, potongan (*slicing*) `[awal:akhir]`, maupun indeks negatif dari belakang."));
isi.push(H2("2.9 Fungsi"));
isi.push(p("Fungsi adalah blok kode bernama yang dapat dipanggil berulang kali, didefinisikan dengan `def`. Fungsi dapat menerima parameter, memiliki nilai *default* pada parameter, mengembalikan nilai dengan `return` (termasuk beberapa nilai sekaligus dalam bentuk tuple), serta dapat didefinisikan di dalam fungsi lain. Fungsi anonim satu baris ditulis dengan `lambda`."));
isi.push(H2("2.10 Input dan Output"));
isi.push(p("Input/output adalah proses menerima data dan menghasilkan keluaran. Pada aplikasi web, input berasal dari komponen seperti kotak teks dan tombol, sedangkan output berupa tampilan di layar. Input/output file dilakukan dengan fungsi `open()` dengan mode `r` (baca), `w` (tulis ulang), atau `a` (tambah di akhir). Modul `csv` digunakan untuk membaca dan menulis data tabel, sedangkan modul `json` untuk menyimpan data terstruktur (Python Software Foundation, 2026)."));

// ----------------------------- BAB III -------------------------------------
isi.push(H1("BAB III ANALISIS DAN PERANCANGAN"));
isi.push(H2("3.1 Gambaran Umum Aplikasi"));
isi.push(p("KopiKita adalah aplikasi kasir kafe berbasis web yang terdiri atas enam halaman yang dapat dipilih melalui menu navigasi di sisi kiri: Beranda, Daftar Menu, Kasir, Riwayat Transaksi, Inventori, dan Pengaturan. Kasir memilih menu dengan mengklik kartu menu, menentukan porsi atau ukuran beserta jumlahnya pada jendela *popup*, lalu menyelesaikan pembayaran. Setiap transaksi yang selesai akan mengurangi stok, tersimpan ke file, dan menghasilkan struk."));
isi.push(H2("3.2 Kebutuhan Fungsional"));
isi.push(...tabel("Tabel 3.1", "Kebutuhan fungsional aplikasi", ["No", "Kebutuhan", "Halaman"], [
  ["1", "Menampilkan ringkasan pendapatan, grafik penjualan 30 hari, jam ramai, metode pembayaran, menu terlaris, dan transaksi terbaru", "Beranda"],
  ["2", "Menampilkan katalog menu dengan pencarian, filter kategori, dan pengurutan", "Daftar Menu"],
  ["3", "Memilih menu melalui popup: porsi/ukuran dan jumlah, lalu menambahkannya ke keranjang", "Daftar Menu, Kasir"],
  ["4", "Mengubah jumlah dan menghapus item di keranjang", "Kasir"],
  ["5", "Menghitung subtotal, diskon, pajak PB1, total, dan kembalian beserta rincian pecahan", "Kasir"],
  ["6", "Menyimpan transaksi, mengurangi stok, serta menampilkan dan mengunduh struk", "Kasir"],
  ["7", "Menampilkan riwayat transaksi dengan filter periode, metode, dan pencarian pelanggan, serta mengunduh laporan CSV", "Riwayat Transaksi"],
  ["8", "Mengubah stok, stok minimum, dan status dijual; restock cepat dan massal; menambah, mengubah, dan menghapus menu", "Inventori"],
  ["9", "Mengubah profil toko, pajak, dan aturan diskon; mencadangkan data dan menghapus riwayat", "Pengaturan"],
], [600, 5538, 1800]));
isi.push(H2("3.3 Kebutuhan Non-Fungsional"));
isi.push(bullet("Dapat diakses melalui peramban web tanpa instalasi di sisi pengguna."));
isi.push(bullet("Responsif: perubahan keranjang hanya memperbarui bagian halaman Kasir (`st.fragment`), dan file data hanya dibaca ulang ketika isinya berubah (`st.cache_data` dengan kunci waktu modifikasi file)."));
isi.push(bullet("Seluruh waktu transaksi memakai zona waktu WIB (Asia/Jakarta), meskipun server berjalan dalam UTC."));
isi.push(bullet("Nominal uang selalu ditampilkan dengan pemisah ribuan titik, termasuk ketika pengguna sedang mengetik."));
isi.push(H2("3.4 Struktur Proyek"));
isi.push(p("Kode program dipisahkan ke dalam beberapa modul agar setiap file memiliki tanggung jawab yang jelas. Struktur foldernya ditunjukkan pada Tabel 3.2."));
isi.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { firstLine: 567 }, spacing: { after: 120 }, children: [...runs("Seluruh kode sumber, data contoh, dan laporan ini tersimpan di repositori GitHub "), tautan(REPO), new TextRun(".")] }));
isi.push(...tabel("Tabel 3.2", "Struktur file proyek", ["File", "Isi dan tanggung jawab"], [
  ["`app.py`", "Titik masuk aplikasi: navigasi, keenam halaman, popup pesanan, dan proses pembayaran"],
  ["`kasir/config.py`", "Konstanta dan tipe data: nama toko, pajak, diskon, pecahan uang, lokasi file, zona waktu"],
  ["`kasir/models.py`", "Class `Menu`, `Makanan`, `Minuman`, `Pengaturan`, `ItemPesanan`, dan `Pesanan`"],
  ["`kasir/utils.py`", "Fungsi bantu (format rupiah, kembalian, pencarian, pengurutan, statistik, struk) dan input/output file"],
  ["`kasir/grafik.py`", "Pembuatan grafik penjualan dengan pustaka Altair"],
  ["`kasir/demo.py`", "Pembangkit data transaksi demo 30 hari"],
  ["`kasir/ui.py`", "Tampilan: CSS, komponen HTML, dan layar *loading*"],
  ["`data/menu.csv`", "Data menu (input dan output)"],
  ["`data/transaksi.csv`", "Riwayat transaksi (output)"],
  ["`data/pengaturan.json`", "Pengaturan toko (dibuat ketika pengaturan disimpan)"],
], [2600, 5338]));
isi.push(H2("3.5 Diagram Class"));
isi.push(p("Gambar 3.1 menunjukkan hubungan antar-class. `Makanan` dan `Minuman` mewarisi `Menu`. `ItemPesanan` menyimpan referensi ke sebuah object `Menu`, sedangkan `Pesanan` tersusun atas banyak `ItemPesanan` (komposisi) dan memakai object `Pengaturan` sebagai acuan pajak dan diskon."));
isi.push(...gambar("19_diagram_kelas.jpg", "Gambar 3.1", "Diagram class aplikasi KopiKita", 560));
isi.push(H2("3.6 Alur Transaksi"));
isi.push(p("Alur proses transaksi di halaman Kasir, dari pemilihan menu hingga struk ditampilkan, digambarkan pada Gambar 3.2. Nama fungsi yang menangani setiap langkah dicantumkan di bawah keterangan langkahnya."));
isi.push(...gambar("20_diagram_alur.jpg", "Gambar 3.2", "Diagram alur transaksi di halaman Kasir", 360));
isi.push(H2("3.7 Rancangan Data"));
isi.push(p("Data menu disimpan pada `data/menu.csv` dengan struktur seperti pada Tabel 3.3. Setiap baris dibaca menjadi object `Makanan` atau `Minuman` sesuai kolom `kategori`."));
isi.push(...tabel("Tabel 3.3", "Struktur file menu.csv", ["Kolom", "Tipe", "Keterangan"], [
  ["kode", "str", "Kode unik, mis. MKN01 (makanan) atau MNM01 (minuman)"],
  ["kategori", "str", "Makanan atau Minuman"],
  ["nama", "str", "Nama menu"],
  ["harga", "int", "Harga dasar dalam rupiah"],
  ["stok", "int", "Jumlah porsi/cup yang tersedia"],
  ["atribut", "str", "pedas/tidak_pedas untuk makanan, dingin/panas untuk minuman"],
  ["stok_minimum", "int", "Batas peringatan stok menipis"],
  ["aktif", "str", "ya jika dijual di kasir, tidak jika disembunyikan"],
], [1900, 1000, 5038]));
isi.push(p("Setiap transaksi ditambahkan sebagai satu baris baru pada `data/transaksi.csv` dengan kolom `kode`, `waktu`, `pelanggan`, `member`, `metode`, `jumlah_barang`, `item`, `subtotal`, `diskon`, `pajak`, dan `total`. Pengaturan toko disimpan dalam format JSON pada `data/pengaturan.json`."));
isi.push(H2("3.8 Aturan Perhitungan"));
isi.push(p("Diskon ditentukan dari status member dan besar belanja seperti pada Tabel 3.4. Nilai bawaannya dapat diubah dari halaman Pengaturan. Pajak restoran (PB1) sebesar 10% dihitung dari subtotal setelah dikurangi diskon. Nilai diskon dan pajak dibulatkan ke Rp100 terdekat agar kembalian selalu dapat dipecah ke pecahan uang yang beredar."));
isi.push(...tabel("Tabel 3.4", "Aturan diskon bawaan", ["Kondisi", "Diskon"], [
  ["Member dan subtotal ≥ Rp150.000", "15%"],
  ["Member dan subtotal < Rp150.000", "10%"],
  ["Bukan member dan subtotal ≥ Rp150.000", "5%"],
  ["Bukan member dan subtotal < Rp150.000", "0%"],
], [5938, 2000]));

// ----------------------------- BAB IV --------------------------------------
isi.push(H1("BAB IV IMPLEMENTASI DAN PEMBAHASAN"));
isi.push(H2("4.1 Lingkungan Pengembangan"));
isi.push(...tabel("Tabel 4.1", "Perangkat lunak yang digunakan", ["Komponen", "Keterangan"], [
  ["Bahasa pemrograman", "Python 3.13"],
  ["Kerangka antarmuka", "Streamlit 1.68"],
  ["Pustaka grafik", "Altair (terpasang bersama Streamlit)"],
  ["Pustaka standar", "csv, json, datetime, zoneinfo, pathlib"],
  ["Penyimpanan kode", "Git dan GitHub (repositori hafizhayatillah-bit/tugas-akhir-pbo)"],
  ["Publikasi", "Streamlit Community Cloud"],
], [2600, 5338]));
isi.push(H2("4.2 Peta Implementasi Materi"));
isi.push(p("Tabel 4.2 merangkum di mana setiap materi perkuliahan diterapkan. Di dalam kode program, bagian-bagian tersebut juga diberi komentar penanda seperti `# [Sesi 9]` agar mudah ditelusuri. Pembahasan rinci setiap materi disajikan pada subbab 4.3 sampai 4.11."));
isi.push(...tabel("Tabel 4.2", "Peta implementasi materi PBO", ["Sesi", "Materi", "Lokasi utama dalam kode", "Fitur yang memakai"], [
  ["3", "Komentar, identifier, tipe data", "`config.py` (seluruh konstanta), docstring di setiap modul", "Nilai pajak, diskon, opsi porsi/ukuran"],
  ["4", "Class & object", "`models.py`: `Menu`, `Pengaturan`, `ItemPesanan`, `Pesanan`; `utils.buat_object_menu()`", "Kartu menu, keranjang"],
  ["5", "Pewarisan", "`models.py`: `Makanan(Menu)`, `Minuman(Menu)`", "Pilihan porsi vs ukuran di popup"],
  ["6", "Operator", "`utils.hitung_kembalian()`, `Pesanan.total()`, `Menu.stok_menipis()`", "Total, kembalian, peringatan stok"],
  ["9", "Percabangan", "`Pesanan.persen_diskon()`, `Menu.status_stok()`, `proses_pembayaran()`, routing `match-case`", "Diskon, validasi bayar, navigasi"],
  ["10", "Pengulangan", "`Pesanan.tambah_item()`, `utils.buat_kode_menu()` (while), `hitung_statistik()`", "Keranjang, kode menu, statistik"],
  ["11", "Array", "`PECAHAN_UANG` (tuple), `Pesanan.items` (list), `NAMA_BULAN`, slicing `transaksi[-6:]`", "Kembalian, keranjang, transaksi terbaru"],
  ["12", "Fungsi", "`format_rupiah()`, `urutkan_menu()` (lambda), `buat_struk()` (fungsi di dalam fungsi)", "Format harga, pengurutan, struk"],
  ["13", "Input/Output", "`baca_menu()`, `simpan_menu()`, `simpan_transaksi()`, pengaturan JSON, input nominal", "Data menu, riwayat, struk, unduhan"],
], [600, 1700, 3638, 2000]));

// Sesi 3
isi.push(H2("4.3 Sesi 3: Komentar, Identifier, dan Tipe Data"));
isi.push(p("Modul `kasir/config.py` menghimpun seluruh nilai tetap yang dipakai aplikasi. Setiap konstanta diberi nama `HURUF_KAPITAL` sesuai konvensi PEP 8, diberi *type hint* agar tipe datanya terlihat jelas, dan dikelompokkan dengan komentar `#` per tipe data. Bagian awal setiap modul berisi *docstring* yang menjelaskan isi modul tersebut."));
isi.push(...kode("kasir/config.py", "# Tipe data str", "OPSI_UKURAN"));
isi.push(p("Kode 1 memperlihatkan seluruh tipe data yang dipelajari: `str` untuk teks seperti nama toko, `float` untuk persentase pajak dan diskon, `int` untuk nominal dan jumlah, `bool` untuk status buka, `tuple` untuk pecahan uang yang tidak boleh berubah, `list` untuk kategori dan metode pembayaran, serta `dict` untuk biaya tambahan tiap porsi dan ukuran. Penulisan `150_000` memakai garis bawah sebagai pemisah ribuan yang diizinkan Python agar angka mudah dibaca."));
isi.push(p("Nilai-nilai ini muncul sebagai nilai bawaan di halaman Pengaturan (Gambar 4.1): PB1 10%, batas belanja Rp150.000, serta diskon 10%, 15%, dan 5%."));
isi.push(...gambar("17_pengaturan.jpg", "Gambar 4.1", "Halaman Pengaturan menampilkan nilai bawaan dari config.py"));

// Sesi 4
isi.push(H2("4.4 Sesi 4: Class dan Object"));
isi.push(p("Class `Menu` merupakan cetak biru setiap menu kafe. Constructor `__init__` mengisi atribut instance, sedangkan `MATA_UANG` adalah atribut class yang dimiliki bersama oleh semua object. Harga disimpan pada atribut privat `__harga` dan hanya dapat diubah melalui *setter* yang menolak harga nol atau negatif. Inilah penerapan enkapsulasi."));
isi.push(...kode("kasir/models.py", "class Menu:", "self.__harga = int(nilai)"));
isi.push(p("Pada baris 63–64, *setter* melempar `ValueError` jika harga tidak valid, sehingga object `Menu` tidak mungkin memiliki harga nol. Ketika pengguna menambah menu dengan harga Rp0 di halaman Inventori, pesan galat dari setter inilah yang ditampilkan."));
isi.push(p("Object dibuat ketika file `menu.csv` dibaca. Fungsi `buat_object_menu()` pada Kode 3 berperan sebagai *factory* yang memilih class yang tepat untuk setiap baris data."));
isi.push(...kode("kasir/utils.py", "def buat_object_menu", "return Menu(kode, nama, harga, stok, **tambahan)"));
isi.push(p("Setiap kartu pada halaman Daftar Menu (Gambar 4.2) adalah tampilan dari satu object. Informasi pada kartu, seperti kode, kategori, label atribut, harga, dan stok, diambil langsung dari atribut dan method object tersebut."));
isi.push(...gambar("05_daftar_menu.jpg", "Gambar 4.2", "Halaman Daftar Menu: setiap kartu adalah satu object Menu"));

// Sesi 5
isi.push(H2("4.5 Sesi 5: Pewarisan (Inheritance)"));
isi.push(p("`Makanan` dan `Minuman` adalah class anak dari `Menu`. Keduanya memanggil constructor induk melalui `super().__init__()` sehingga tidak perlu menulis ulang atribut kode, nama, harga, dan stok. Masing-masing menambah atribut sendiri (`pedas` dan `dingin`) dan menimpa method `kategori()`, `daftar_opsi()`, `label_atribut()`, serta `ikon()`."));
isi.push(...kode("kasir/models.py", "class Makanan(Menu):", "return \"dingin\" if self.dingin else \"panas\""));
isi.push(p("Polimorfisme terlihat ketika kode yang sama memanggil `menu.daftar_opsi()` tanpa perlu mengetahui jenis menunya. Untuk object `Makanan` hasilnya adalah pilihan porsi (Normal, Jumbo), sedangkan untuk object `Minuman` hasilnya pilihan ukuran (Regular, Large)."));
isi.push(...kode("app.py", "# Polimorfisme: Makanan -> pilihan porsi", "format_func=lambda o:"));
isi.push(p("Gambar 4.3 memperlihatkan popup untuk menu Nasi Goreng Spesial (object `Makanan`) yang menampilkan pilihan Normal dan Jumbo +Rp8.000. Harga satuan Rp33.000 dihitung oleh method `harga_satuan()` yang diwarisi dari `Menu`."));
isi.push(...gambar("07_popup_pesanan.jpg", "Gambar 4.3", "Popup pesanan: pilihan porsi berasal dari method daftar_opsi() milik Makanan"));

// Sesi 6
isi.push(H2("4.6 Sesi 6: Operator"));
isi.push(p("Operator aritmatika dipakai pada seluruh perhitungan uang. Fungsi `hitung_kembalian()` memakai operator pembagian bulat `//` untuk menghitung jumlah lembar setiap pecahan, dan operator modulus `%` untuk menghitung sisa yang belum dipecah."));
isi.push(...kode("kasir/utils.py", "def hitung_kembalian", "return kembalian, rincian"));
isi.push(p("Perhitungan total pada class `Pesanan` memakai operator `-`, `+`, `*`, dan `/`, sedangkan method `stok_menipis()` memakai operator perbandingan `<`, `<=` dan operator logika `and`."));
isi.push(...kode("kasir/models.py", "def bulatkan_ratusan", "return self.subtotal() - self.nilai_diskon() + self.nilai_pajak()"));
isi.push(p("Hasilnya tampak pada struk di Gambar 4.4. Untuk total Rp143.000 yang dibayar Rp200.000, kembaliannya Rp57.000 dipecah menjadi satu lembar Rp50.000, satu lembar Rp5.000, dan satu lembar Rp2.000."));
isi.push(...gambar("10_struk.jpg", "Gambar 4.4", "Struk transaksi dan rincian pecahan kembalian"));

// Sesi 9
isi.push(H2("4.7 Sesi 9: Percabangan"));
isi.push(p("Aturan diskon pada Tabel 3.4 diterapkan dengan percabangan `if-elif-else` pada method `persen_diskon()`. Urutan kondisi penting: kondisi paling khusus (member dan belanja besar) diperiksa lebih dahulu."));
isi.push(...kode("kasir/models.py", "def persen_diskon", "return 0.0"));
isi.push(p("Gambar 4.5 menunjukkan keranjang pelanggan member dengan subtotal Rp153.000. Karena kedua syarat terpenuhi, cabang pertama yang berjalan sehingga diskon yang diberikan 15% atau Rp23.000 (setelah dibulatkan ke Rp100 terdekat)."));
isi.push(...gambar("08_kasir_keranjang.jpg", "Gambar 4.5", "Keranjang dengan diskon member 15% hasil percabangan persen_diskon()"));
isi.push(p("Percabangan juga dipakai untuk memvalidasi pembayaran sebelum transaksi disimpan. Jika keranjang kosong, uang tunai kurang, atau stok tidak mencukupi, fungsi berhenti lebih awal dengan `return` dan menampilkan pesan galat."));
isi.push(...kode("app.py", "def proses_pembayaran", 14));
isi.push(p("Navigasi antarhalaman memakai percabangan `match-case`. Nilai menu yang dipilih di sidebar dicocokkan dengan setiap `case` untuk memanggil fungsi halaman yang sesuai."));
isi.push(...kode("app.py", "match pilihan:", "halaman_pengaturan()"));

// Sesi 10
isi.push(H2("4.8 Sesi 10: Pengulangan"));
isi.push(p("Perulangan `for` dipakai pada method `tambah_item()` untuk menelusuri keranjang. Jika menu dengan opsi yang sama sudah ada, jumlahnya cukup ditambah lalu method berhenti; jika tidak ditemukan, item baru ditambahkan ke akhir list."));
isi.push(...kode("kasir/models.py", "def tambah_item", "self.items.append(ItemPesanan(menu, jumlah, opsi))"));
isi.push(p("Perulangan `while` dipakai untuk membuat kode menu baru yang belum terpakai. Nomor dinaikkan terus selama kode yang dihasilkan sudah ada di dalam himpunan kode terpakai."));
isi.push(...kode("kasir/utils.py", "def buat_kode_menu", "return kode"));
isi.push(p("Pada Gambar 4.6, menu baru \"Croissant Butter\" akan memperoleh kode berikutnya yang kosong, yaitu MKN06, karena MKN01 sampai MKN05 sudah dipakai."));
isi.push(...gambar("15_tambah_menu.jpg", "Gambar 4.6", "Form tambah menu; kode menu dibuat otomatis dengan perulangan while"));
isi.push(p("Perulangan bersarang (*nested loop*) dipakai pada `hitung_statistik()` untuk menghitung menu terlaris: perulangan luar menelusuri setiap transaksi, sedangkan perulangan dalam menelusuri setiap item di dalam transaksi tersebut."));
isi.push(...kode("kasir/utils.py", "def hitung_statistik", "terlaris = sorted(terjual.items(), key=lambda x: x[1], reverse=True)"));
isi.push(p("Fitur restock massal di halaman Inventori (Gambar 4.7) juga memakai perulangan untuk mengisi ulang stok semua menu yang menipis atau habis hanya dengan satu klik."));
isi.push(...gambar("14_inventori_restock.jpg", "Gambar 4.7", "Tabel stok, restock cepat, dan restock massal di halaman Inventori"));

// Sesi 11
isi.push(H2("4.9 Sesi 11: Array"));
isi.push(p("Keranjang belanja disimpan dalam list `items` pada class `Pesanan` (lihat Kode 11, baris 270–276). Elemen ditambah dengan `append()`, dihapus dengan `pop(index)`, dan dikosongkan dengan `clear()`. Pecahan uang disimpan dalam tuple `PECAHAN_UANG` (Kode 1) karena nilainya tidak boleh berubah, dan biaya opsi disimpan dalam dict `OPSI_PORSI` serta `OPSI_UKURAN`."));
isi.push(p("Akses elemen dengan indeks ditunjukkan oleh fungsi `format_tanggal()`. Karena indeks list dimulai dari 0 sedangkan bulan dimulai dari 1, indeks yang dipakai adalah `waktu.month - 1`."));
isi.push(...kode("kasir/utils.py", "# [Sesi 11] list nama bulan", "return f\"{waktu.day} {NAMA_BULAN[waktu.month - 1]} {waktu.year}\""));
isi.push(p("*Slicing* dengan indeks negatif dipakai di Beranda untuk mengambil enam transaksi terakhir (`transaksi[-6:]`), lalu urutannya dibalik dengan `reversed()` agar transaksi terbaru tampil paling atas (Gambar 4.8)."));
isi.push(...kode("app.py", "# [Sesi 10] looping 6 transaksi terakhir", 3));
isi.push(...gambar("04_beranda_bawah.jpg", "Gambar 4.8", "Daftar transaksi terbaru hasil slicing list transaksi"));

// Sesi 12
isi.push(H2("4.10 Sesi 12: Fungsi"));
isi.push(p("Fungsi `format_rupiah()` memiliki parameter dengan nilai bawaan (`dengan_simbol=True`), sehingga dapat dipanggil sebagai `format_rupiah(25000)` yang menghasilkan \"Rp25.000\" maupun `format_rupiah(25000, False)` yang menghasilkan \"25.000\". Fungsi `angka_dari_teks()` melakukan kebalikannya: mengambil hanya karakter angka dari teks seperti \"Rp1.250.000\"."));
isi.push(...kode("kasir/utils.py", "def format_rupiah", "return int(digit) if digit else 0"));
isi.push(p("Fungsi `hitung_kembalian()` pada Kode 5 mengembalikan dua nilai sekaligus dalam bentuk tuple, yaitu nominal kembalian dan rincian pecahannya. Fungsi `lambda` dipakai sebagai kunci pengurutan pada `urutkan_menu()`."));
isi.push(...kode("kasir/utils.py", "def urutkan_menu", "return daftar"));
isi.push(p("Gambar 4.9 menunjukkan hasil pengurutan \"Harga termurah\" dengan filter kategori Minuman: menu tersusun dari Es Lemon Tea (Rp10.000) hingga Matcha Latte (Rp22.000)."));
isi.push(...gambar("06_daftar_menu_filter.jpg", "Gambar 4.9", "Daftar Menu dengan filter Minuman dan urutan harga termurah (lambda)"));
isi.push(p("Fungsi juga dapat didefinisikan di dalam fungsi lain. Pada `buat_struk()`, fungsi kecil `baris_kanan()` hanya dipakai di dalam pembuatan struk untuk meratakan nominal ke kanan."));
isi.push(...kode("kasir/utils.py", "def baris_kanan", "return \"\\n\".join(baris)"));

// Sesi 13
isi.push(H2("4.11 Sesi 13: Input dan Output"));
isi.push(p("Input dari pengguna diterima melalui komponen Streamlit seperti kotak teks, tombol, dan *toggle*. Untuk nominal uang, penulis membuat fungsi `input_rupiah()` yang menampilkan pemisah ribuan titik dan mengubah teks masukan kembali menjadi bilangan bulat."));
isi.push(...kode("app.py", "def rapikan_nominal", "return angka_dari_teks(teks)"));
isi.push(...gambar("09_kasir_pembayaran.jpg", "Gambar 4.10", "Input nama pelanggan, status member, metode, dan uang diterima"));
isi.push(p("Input/output file memakai fungsi `open()` dengan mode yang berbeda sesuai kebutuhan. Data menu dibaca dengan mode `r` dan ditulis ulang dengan mode `w` setiap kali stok atau data menu berubah."));
isi.push(...kode("kasir/utils.py", "def baca_menu", "penulis.writerow(menu.to_dict())"));
isi.push(p("Transaksi baru ditambahkan di akhir file dengan mode `a` (*append*) sehingga riwayat sebelumnya tidak terhapus. Baris judul kolom hanya ditulis jika file belum ada."));
isi.push(...kode("kasir/utils.py", "def simpan_transaksi", "return kode"));
isi.push(p("Pengaturan toko disimpan sebagai file JSON. Jika file belum pernah dibuat, aplikasi memakai nilai bawaan dari class `Pengaturan`."));
isi.push(...kode("kasir/utils.py", "def baca_pengaturan", "json.dump(atur.to_dict(), f, indent=2, ensure_ascii=False)"));
isi.push(p("Output aplikasi berupa tampilan di layar, struk yang dapat diunduh sebagai file .txt (Gambar 4.4), laporan riwayat transaksi yang dibaca dari CSV dan dapat diunduh kembali (Gambar 4.11), serta cadangan seluruh data di halaman Pengaturan (Gambar 4.12)."));
isi.push(...gambar("12_riwayat_tabel.jpg", "Gambar 4.11", "Riwayat transaksi yang dibaca dari transaksi.csv, dengan tombol unduh CSV"));
isi.push(...gambar("18_pengaturan_data.jpg", "Gambar 4.12", "Halaman Pengaturan bagian Data: unduh cadangan menu dan transaksi"));

// Tampilan lain
isi.push(H2("4.12 Tampilan Halaman Lainnya"));
isi.push(p("Saat aplikasi pertama kali dibuka, ditampilkan layar *loading* berupa animasi cangkir kopi bergaya *pixel art* (Gambar 4.13). Halaman Beranda (Gambar 4.14 dan 4.15) merangkum kinerja penjualan: pendapatan 7 hari terakhir beserta perbandingannya dengan 7 hari sebelumnya, grafik pendapatan 30 hari, jam paling ramai, dan komposisi metode pembayaran. Grafik tersebut diberi label \"Data demo\" karena memakai data yang dibangkitkan program."));
isi.push(...gambar("01_loading.jpg", "Gambar 4.13", "Layar loading aplikasi"));
isi.push(...gambar("02_beranda.jpg", "Gambar 4.14", "Halaman Beranda"));
isi.push(...gambar("03_beranda_grafik.jpg", "Gambar 4.15", "Grafik pendapatan, menu terlaris, jam ramai, dan metode pembayaran"));
isi.push(p("Halaman Inventori (Gambar 4.16) menampilkan nilai persediaan serta tabel stok yang dapat diubah langsung, dan menyediakan tab untuk mengubah atau menghapus menu (Gambar 4.17)."));
isi.push(...gambar("13_inventori_stok.jpg", "Gambar 4.16", "Halaman Inventori, tab Stok"));
isi.push(...gambar("16_edit_menu.jpg", "Gambar 4.17", "Halaman Inventori, tab Edit & hapus"));

// Pengujian
isi.push(H2("4.13 Pengujian"));
isi.push(p("Pengujian dilakukan dengan metode *black box*, yaitu memeriksa keluaran aplikasi terhadap masukan tertentu tanpa melihat struktur internalnya. Skenario 1 sampai 11 diuji dengan memanggil class dan fungsi secara langsung, sedangkan skenario 12 sampai 14 diuji melalui antarmuka aplikasi di peramban."));
isi.push(...tabel("Tabel 4.3", "Hasil pengujian black box", ["No", "Skenario", "Hasil yang diharapkan", "Hasil"], [
  ["1", "Member membeli 2 Nasi Goreng Jumbo, 3 Kopi Susu Large, 1 Roti Bakar (subtotal Rp153.000), bayar Rp200.000", "Diskon 15% = Rp23.000, PB1 Rp13.000, total Rp143.000, kembalian Rp57.000 = 50.000 + 5.000 + 2.000", "Sesuai"],
  ["2", "Bukan member membeli 1 Es Lemon Tea (Rp10.000)", "Diskon 0%, total Rp11.000", "Sesuai"],
  ["3", "Bukan member membeli 6 Nasi Goreng (Rp150.000)", "Diskon 5% = Rp7.500, total Rp156.700", "Sesuai"],
  ["4", "Member membeli 1 Nasi Goreng (Rp25.000)", "Diskon 10%, total Rp24.700", "Sesuai"],
  ["5", "Membuat menu dengan harga 0", "Ditolak dengan pesan \"Harga harus lebih dari 0\"", "Sesuai"],
  ["6", "Menambah jumlah Ayam Geprek melebihi stok (stok 6)", "Ditolak dengan pesan \"Stok Ayam Geprek Sambal Matah hanya 6\"", "Sesuai"],
  ["7", "Membuat kode menu baru", "Makanan mendapat MKN06, minuman mendapat MNM06", "Sesuai"],
  ["8", "Menambah Americano Regular dua kali (1 lalu 2) dan Americano Large 1", "Regular digabung menjadi 3, Large menjadi baris terpisah", "Sesuai"],
  ["9", "Mengubah teks \"Rp1.250.000\" menjadi angka", "Menghasilkan 1250000", "Sesuai"],
  ["10", "Mencari \"kopi\" dan mengurutkan harga termurah", "Ditemukan Kopi Susu Gula Aren; urutan harga 10.000, 12.000, 15.000, …", "Sesuai"],
  ["11", "Memeriksa status stok", "Ayam Geprek (6, minimum 8) dan Matcha Latte (8, minimum 10) berstatus Menipis", "Sesuai"],
  ["12", "Mengetik 200000 pada kolom Uang diterima", "Tampil 200.000 saat mengetik; kembalian dihitung", "Sesuai"],
  ["13", "Menyalakan toggle Member di halaman Kasir", "Diskon di keranjang langsung berubah dari 5% menjadi 15%", "Sesuai"],
  ["14", "Menyimpan menu baru dengan harga 35000", "Tersimpan di menu.csv dengan kode MKN06 dan harga 35000", "Sesuai"],
], [500, 3000, 3438, 1000]));

// Deployment
isi.push(H2("4.14 Publikasi Aplikasi"));
isi.push(p("Kode program disimpan di repositori GitHub `hafizhayatillah-bit/tugas-akhir-pbo` dan dipublikasikan melalui Streamlit Community Cloud. Langkah publikasinya adalah sebagai berikut."));
isi.push(...numbered([
  "Menyiapkan file `requirements.txt` yang berisi pustaka yang dibutuhkan (streamlit dan altair).",
  "Mengunggah kode ke repositori GitHub.",
  "Masuk ke share.streamlit.io dengan akun GitHub, lalu memilih Create app.",
  "Mengisi repositori, branch `main`, dan file utama `app.py`, kemudian memilih Python 3.13 pada Advanced settings.",
  "Menekan Deploy dan menunggu proses instalasi selesai hingga aplikasi dapat diakses di kopikita-pbo.streamlit.app.",
]));
isi.push(pTautan("Alamat aplikasi: ", APP));
isi.push(pTautan("Repositori GitHub: ", REPO));

// ----------------------------- BAB V ---------------------------------------
isi.push(H1("BAB V PENUTUP"));
isi.push(H2("5.1 Kesimpulan"));
isi.push(...numbered([
  "Aplikasi kasir kafe KopiKita berhasil dibangun dengan Python dan Streamlit. Aplikasi mampu mencatat pesanan, menghitung diskon, pajak, total, dan kembalian secara otomatis, mengelola stok, serta menampilkan riwayat dan grafik penjualan.",
  "Seluruh materi Sesi 3 sampai Sesi 13 telah diterapkan pada bagian aplikasi yang nyata: tipe data pada konfigurasi, class dan object pada model menu dan pesanan, pewarisan dan polimorfisme pada Makanan dan Minuman, operator pada perhitungan uang, percabangan pada aturan diskon dan validasi, pengulangan pada keranjang dan statistik, array pada keranjang dan pecahan uang, fungsi pada format dan pengurutan, serta input/output pada file CSV dan JSON.",
  "Pemisahan kode ke dalam modul (konfigurasi, model, utilitas, tampilan) memudahkan penelusuran setiap materi dan pengembangan fitur baru.",
  "Aplikasi dapat dipublikasikan melalui Streamlit Community Cloud sehingga dapat diakses melalui peramban web.",
]));
isi.push(H2("5.2 Saran"));
isi.push(...numbered([
  "Mengganti penyimpanan CSV dengan basis data (misalnya SQLite atau PostgreSQL) agar data tetap tersimpan ketika aplikasi dimulai ulang dan aman diakses beberapa kasir sekaligus.",
  "Menambahkan fitur login dengan pembagian peran antara kasir dan pemilik.",
  "Menghubungkan pembayaran QRIS dengan layanan pembayaran dan mendukung pencetakan struk ke printer termal.",
  "Menambahkan pengujian otomatis (unit test) untuk class dan fungsi perhitungan.",
]));

// ----------------------------- DAFTAR PUSTAKA ------------------------------
daftarIsi.push({ teks: "DAFTAR PUSTAKA", level: 1 });
isi.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun("DAFTAR PUSTAKA")] }));
const pustaka = [
  "Python Software Foundation. (2026). *The Python Tutorial: Classes*. Diakses dari https://docs.python.org/3/tutorial/classes.html",
  "Python Software Foundation. (2026). *csv: CSV File Reading and Writing*. Diakses dari https://docs.python.org/3/library/csv.html",
  "Python Software Foundation. (2026). *json: JSON encoder and decoder*. Diakses dari https://docs.python.org/3/library/json.html",
  "Snowflake Inc. (2026). *Streamlit Documentation*. Diakses dari https://docs.streamlit.io",
  "VanderPlas, J., dkk. (2026). *Vega-Altair: Declarative Visualization in Python*. Diakses dari https://altair-viz.github.io",
  "van Rossum, G., Warsaw, B., & Coghlan, N. (2001). *PEP 8: Style Guide for Python Code*. Diakses dari https://peps.python.org/pep-0008/",
];
pustaka.forEach((t) => isi.push(new Paragraph({ children: runs(t), alignment: AlignmentType.LEFT,
  indent: { left: 567, hanging: 567 }, spacing: { after: 160 } })));

// ===========================================================================
// HALAMAN DEPAN
// ===========================================================================
const tengah = (teks, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 0, line: 300 },
  children: [new TextRun({ text: teks, bold: o.bold, size: o.size || 24 })] });
const sampul = [
  tengah("LAPORAN PROYEK AKHIR", { bold: true, size: 32, after: 120 }),
  tengah("MATA KULIAH PEMROGRAMAN BERORIENTASI OBJEK", { bold: true, size: 26, after: 720 }),
  tengah("APLIKASI KASIR KAFE “KOPIKITA”", { bold: true, size: 30, after: 60 }),
  tengah("BERBASIS PYTHON DAN STREAMLIT", { bold: true, size: 30, after: 2400 }),
  tengah("Disusun oleh:", { after: 60 }),
  tengah("Mohammad Hafizh Ayatillah", { bold: true, after: 0 }),
  tengah("NIM 24040700063", { after: 600 }),
  tengah("Dosen Pengampu:", { after: 60 }),
  tengah("Mirza Sutrisno, M.Kom", { bold: true, after: 600 }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new TextRun({ text: "Aplikasi: ", size: 22 }), tautan(APP, { size: 22 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1500 }, children: [new TextRun({ text: "Repositori: ", size: 22 }), tautan(REPO, { size: 22 })] }),
  tengah("PROGRAM STUDI TEKNIK INFORMATIKA", { bold: true, size: 26 }),
  tengah("FAKULTAS TEKNIK", { bold: true, size: 26 }),
  tengah("UNIVERSITAS MUHAMMADIYAH JAKARTA", { bold: true, size: 26 }),
  tengah("2026", { bold: true, size: 26 }),
];

const kataPengantar = [
  judulDepan("KATA PENGANTAR"),
  p("Puji syukur penulis panjatkan ke hadirat Allah SWT atas rahmat dan karunia-Nya sehingga penulis dapat menyelesaikan laporan proyek akhir yang berjudul “Aplikasi Kasir Kafe KopiKita Berbasis Python dan Streamlit”. Laporan ini disusun untuk memenuhi tugas akhir mata kuliah Pemrograman Berorientasi Objek pada Program Studi Teknik Informatika, Fakultas Teknik, Universitas Muhammadiyah Jakarta."),
  p("Melalui proyek ini penulis menerapkan materi perkuliahan, mulai dari komentar, identifier, dan tipe data; class dan object; pewarisan; operator; percabangan; pengulangan; array; fungsi; hingga input/output, ke dalam sebuah aplikasi kasir yang dapat dijalankan dan diakses melalui peramban web."),
  p("Penulis mengucapkan terima kasih kepada Bapak Mirza Sutrisno, M.Kom selaku dosen pengampu mata kuliah Pemrograman Berorientasi Objek atas bimbingan dan ilmu yang telah diberikan selama perkuliahan. Penulis menyadari bahwa laporan ini masih memiliki kekurangan, sehingga kritik dan saran yang membangun sangat penulis harapkan. Semoga laporan ini bermanfaat bagi pembaca."),
  new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { before: 480, after: 960 }, children: [new TextRun("Jakarta, Desember 2026")] }),
  new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun("Mohammad Hafizh Ayatillah")] }),
];

const nomor = (k) => HALAMAN[k];
const halDaftarIsi = [
  judulDepan("DAFTAR ISI"),
  barisDaftar("KATA PENGANTAR", nomor("KATA PENGANTAR"), 0, true),
  barisDaftar("DAFTAR ISI", nomor("DAFTAR ISI"), 0, true),
  barisDaftar("DAFTAR GAMBAR", nomor("DAFTAR GAMBAR"), 0, true),
  barisDaftar("DAFTAR TABEL", nomor("DAFTAR TABEL"), 0, true),
  ...daftarIsi.map((d) => barisDaftar(d.teks, nomor(d.teks), d.level === 1 ? 0 : 567, d.level === 1)),
];
const halDaftarGambar = [judulDepan("DAFTAR GAMBAR"),
  ...daftarGambar.map((g) => barisDaftar(`${g.label} ${g.judul}`, nomor(g.label), 0, false, true))];
const halDaftarTabel = [judulDepan("DAFTAR TABEL"),
  ...daftarTabel.map((t) => barisDaftar(`${t.label} ${t.judul}`, nomor(t.label), 0, false, true))];

const brk = () => new Paragraph({ children: [new PageBreak()] });

// Ekspor daftar entri agar tahap pembacaan PDF tahu apa yang dicari
fs.writeFileSync(OUT.replace(/\.docx$/, ".entri.json"), JSON.stringify({
  depan: ["KATA PENGANTAR", "DAFTAR ISI", "DAFTAR GAMBAR", "DAFTAR TABEL"],
  isi: daftarIsi.map((d) => d.teks),
  gambar: daftarGambar.map((g) => [g.label, g.judul]),
  tabel: daftarTabel.map((t) => [t.label, t.judul]),
}, null, 1));

// ===========================================================================
// DOKUMEN
// ===========================================================================
const margin = { top: 1701, bottom: 1701, left: 2268, right: 1701 }; // 3-3-4-3 cm
const ukuran = { width: 11906, height: 16838 };
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: [PageNumber.CURRENT] })] })] });

const doc = new Document({
  creator: "Mohammad Hafizh Ayatillah",
  title: "Laporan Proyek Akhir PBO - Aplikasi Kasir KopiKita",
  styles: {
    default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 360, lineRule: LineRuleType.AUTO } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true, allCaps: true },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 0, after: 480 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true },
        paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true, italics: true },
        paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "bullet", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    { reference: "angka", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
  ] },
  sections: [
    { properties: { page: { size: ukuran, margin } }, children: sampul },
    { properties: { page: { size: ukuran, margin, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } },
      footers: { default: footer },
      children: [...kataPengantar, brk(), ...halDaftarIsi, brk(), ...halDaftarGambar, brk(), ...halDaftarTabel] },
    { properties: { page: { size: ukuran, margin, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } },
      footers: { default: footer }, children: isi },
  ],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("ok", OUT); });
