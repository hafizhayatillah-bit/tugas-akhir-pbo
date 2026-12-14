"""
app.py
======
Titik masuk aplikasi Kasir KopiKita (Streamlit).
Jalankan dengan:  streamlit run app.py

Tugas Akhir Pemrograman Berorientasi Objek (PBO)
Mohammad Hafizh Ayatillah - 24040700063
Teknik Informatika, Fakultas Teknik, Universitas Muhammadiyah Jakarta
"""

from datetime import datetime

import streamlit as st

from kasir.config import (
    BATAS_BELANJA_BESAR,
    FILE_MENU,
    FILE_TRANSAKSI,
    KATEGORI_MENU,
    MAKS_JUMLAH_PER_ITEM,
    METODE_PEMBAYARAN,
    NAMA_TOKO,
    PAJAK_RESTORAN,
)
from kasir.models import Makanan, Minuman, Pesanan
from kasir.ui import (
    _e,
    baris_harga,
    judul_halaman,
    kartu_menu,
    kartu_sesi,
    kartu_statistik,
    layar_loading,
    pasang_css,
    struk_html,
)
from kasir.utils import (
    baca_menu,
    baca_transaksi,
    buat_kode_menu,
    buat_struk,
    cari_menu,
    format_rupiah,
    format_tanggal,
    hitung_kembalian,
    hitung_statistik,
    simpan_menu,
    simpan_transaksi,
    urutkan_menu,
)

st.set_page_config(page_title=f"{NAMA_TOKO} · Kasir", page_icon="☕",
                   layout="wide", initial_sidebar_state="expanded")
pasang_css()

# ---------------------------------------------------------------------------
# State aplikasi. Object Pesanan disimpan di session_state agar keranjang
# tidak hilang ketika Streamlit menjalankan ulang script.
# ---------------------------------------------------------------------------
if "pesanan" not in st.session_state:
    st.session_state.pesanan = Pesanan()
if "struk" not in st.session_state:
    st.session_state.struk = None

if "intro_tampil" not in st.session_state:          # loading screen sekali per sesi
    st.session_state.intro_tampil = True
    layar_loading()


# ---------------------------------------------------------------------------
# CACHING
# File CSV hanya dibaca ulang jika isinya berubah. Kuncinya adalah waktu
# modifikasi file (mtime): selama file tidak ditulis, hasil diambil dari
# cache sehingga pindah halaman / klik tombol tidak membaca disk lagi.
# ---------------------------------------------------------------------------
def _mtime(path) -> int:
    return path.stat().st_mtime_ns if path.exists() else 0


@st.cache_data(show_spinner=False)
def muat_menu(versi: int) -> list:
    return baca_menu()                               # [Sesi 13] input file


@st.cache_data(show_spinner=False)
def muat_transaksi(versi: int) -> tuple:
    transaksi = baca_transaksi()
    return transaksi, hitung_statistik(transaksi)


daftar_menu: list = muat_menu(_mtime(FILE_MENU))
peta_menu: dict = {m.kode: m for m in daftar_menu}   # dict comprehension


# ===========================================================================
# SIDEBAR / NAVIGASI
# ===========================================================================
HALAMAN = ("Beranda", "Daftar Menu", "Kasir", "Riwayat Transaksi", "Kelola Menu")

with st.sidebar:
    st.markdown(
        '<div class="kk-brand"><div class="logo">Kopi<em>Kita</em></div>'
        '<div class="tag">Point of Sale · Est. 2026</div></div>',
        unsafe_allow_html=True,
    )
    pilihan = st.radio("Navigasi", HALAMAN, label_visibility="collapsed", key="halaman")
    st.markdown(
        '<div class="kk-id"><div class="eb">Tugas Akhir</div>'
        '<div class="mk">Pemrograman Berorientasi Objek</div>'
        '<div class="nm">Mohammad Hafizh Ayatillah</div>'
        '<div class="rw"><span>NIM</span><b>24040700063</b></div>'
        '<div class="rw"><span>Prodi</span><b>Teknik Informatika</b></div>'
        '<div class="rw"><span>Dosen</span><b>Mirza Surisno, M.Kom</b></div>'
        '<div class="rw"><span>Kampus</span><b>FT · UMJ</b></div></div>',
        unsafe_allow_html=True,
    )


# ===========================================================================
# HALAMAN: BERANDA
# ===========================================================================
def halaman_beranda() -> None:
    transaksi, statistik = muat_transaksi(_mtime(FILE_TRANSAKSI))
    hari_ini = datetime.now().strftime("%Y-%m-%d")
    trx_hari_ini = [t for t in transaksi if t["waktu"].startswith(hari_ini)]
    menipis = [m for m in daftar_menu if m.stok_menipis() or m.stok == 0]

    st.markdown(
        '<div class="kk-hero"><div class="kk-hero-ring"></div><div class="kk-hero-ring two"></div>'
        '<div class="kk-eyebrow">Kasir KopiKita · Python & Streamlit</div>'
        '<h1>Racikan kopi,<br><em>dihitung rapi.</em></h1>'
        '<p>Aplikasi kasir kafe yang dibangun dengan paradigma berorientasi objek: '
        'menu, pesanan, diskon, pajak, kembalian, hingga riwayat transaksi '
        'semuanya dikelola oleh class Python.</p>'
        '<div style="margin-top:1.4rem">'
        '<span class="kk-pill">● Buka hari ini</span>'
        f'<span class="kk-pill">PB1 {PAJAK_RESTORAN:.0%}</span>'
        '<span class="kk-pill">Member hemat hingga 15%</span></div></div>',
        unsafe_allow_html=True,
    )
    st.write("")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu_statistik("Pendapatan", format_rupiah(statistik["total_pendapatan"]),
                        f"{statistik['jumlah_transaksi']} transaksi tercatat", gelap=True)
    with c2:
        kartu_statistik("Transaksi hari ini", str(len(trx_hari_ini)),
                        format_tanggal(datetime.now()))
    with c3:
        kartu_statistik("Item menu", str(len(daftar_menu)),
                        f"{len(KATEGORI_MENU)} kategori")
    with c4:
        kartu_statistik("Perlu restock", str(len(menipis)),
                        ", ".join(m.nama.split()[0] for m in menipis[:3]) or "Semua aman")

    st.write("")
    st.markdown('<div class="kk-eyebrow" style="margin:1.4rem 0 .2rem">Peta materi</div>'
                '<div class="kk-title" style="font-size:2rem">Materi PBO di balik aplikasi ini</div>',
                unsafe_allow_html=True)
    st.write("")

    # [Sesi 11] list of tuple -> data kartu materi
    materi: list = [
        ("SESI 3", "Komentar, Identifier, Tipe Data",
         "Docstring & komentar di tiap modul, konstanta <code>int</code> <code>float</code> <code>str</code> <code>bool</code> di <code>config.py</code>."),
        ("SESI 4", "Class & Object",
         "<code>Menu</code>, <code>ItemPesanan</code>, <code>Pesanan</code> dengan constructor, method, dan property."),
        ("SESI 5", "Inheritance",
         "<code>Makanan</code> & <code>Minuman</code> mewarisi <code>Menu</code>, memakai <code>super()</code> dan override."),
        ("SESI 6", "Operator",
         "Aritmatika total/pajak, <code>//</code> & <code>%</code> untuk pecahan kembalian, logika & perbandingan."),
        ("SESI 9", "Percabangan",
         "<code>if-elif-else</code> aturan diskon member, validasi stok dan pembayaran."),
        ("SESI 10", "Pengulangan",
         "<code>for</code> menghitung subtotal & render kartu, <code>while</code> pada kembalian."),
        ("SESI 11", "Array",
         "<code>list</code> keranjang & menu, <code>tuple</code> pecahan uang, <code>dict</code> opsi harga."),
        ("SESI 12", "Fungsi",
         "<code>format_rupiah()</code>, <code>hitung_kembalian()</code>, parameter default & <code>lambda</code>."),
        ("SESI 13", "Input / Output",
         "Widget input Streamlit, baca/tulis <code>menu.csv</code> & <code>transaksi.csv</code>, unduh struk."),
    ]
    for awal in range(0, len(materi), 3):            # looping per baris 3 kartu
        kolom = st.columns(3)
        for k, (no, judul, isi) in zip(kolom, materi[awal:awal + 3]):
            k.markdown(kartu_sesi(no, judul, isi), unsafe_allow_html=True)
        st.write("")


# ===========================================================================
# HALAMAN: DAFTAR MENU
# ===========================================================================
def halaman_menu() -> None:
    judul_halaman("Katalog", "Daftar Menu",
                  "Setiap kartu adalah object Makanan atau Minuman yang dibaca dari file menu.csv.")

    with st.container(key="toolbar"):
        f1, f2, f3 = st.columns([2.1, 1.75, 1.15], vertical_alignment="bottom")
        kata = f1.text_input("Cari menu", placeholder="Cari nama menu, mis. latte",
                             icon=":material/search:")
        kategori = f2.segmented_control("Kategori", ["Semua"] + KATEGORI_MENU,
                                        default="Semua") or "Semua"
        urutan = f3.selectbox("Urutkan", ["Default", "Harga termurah",
                                          "Harga termahal", "Nama A-Z"])

    hasil = cari_menu(daftar_menu, kata)
    # [Sesi 9] percabangan filter kategori
    if kategori == "Makanan":
        hasil = [m for m in hasil if isinstance(m, Makanan)]
    elif kategori == "Minuman":
        hasil = [m for m in hasil if isinstance(m, Minuman)]
    hasil = urutkan_menu(hasil, urutan)

    chip = ""
    if kata.strip():
        chip += f'<span class="kk-chip">“{_e(kata.strip())}”</span>'
    if kategori != "Semua":
        chip += f'<span class="kk-chip">{_e(kategori)}</span>'
    if urutan != "Default":
        chip += f'<span class="kk-chip">{_e(urutan)}</span>'
    st.markdown(f'<div class="kk-result">Menampilkan <b>{len(hasil)}</b> dari '
                f'<b>{len(daftar_menu)}</b> menu {chip}</div>', unsafe_allow_html=True)
    if not hasil:
        st.markdown('<div class="kk-empty"><div class="big">Menu tidak ditemukan</div>'
                    'Coba kata kunci lain.</div>', unsafe_allow_html=True)
        return

    # [Sesi 10] looping render grid kartu 4 kolom
    for i in range(0, len(hasil), 4):
        kolom = st.columns(4)
        for j, menu in enumerate(hasil[i:i + 4]):
            kolom[j].markdown(kartu_menu(menu), unsafe_allow_html=True)
        st.write("")


# ===========================================================================
# HALAMAN: KASIR
# ===========================================================================
def tampilkan_struk(data: dict) -> None:
    judul_halaman("Transaksi berhasil", f"Terima kasih, {_e(data['pelanggan'])}.",
                  f"Kode transaksi {data['kode']} sudah tersimpan ke transaksi.csv.")
    kiri, kanan = st.columns([1.1, 1], gap="large")
    with kiri:
        st.markdown(struk_html(data["teks"]), unsafe_allow_html=True)
    with kanan:
        kartu_statistik("Total dibayar", format_rupiah(data["total"]),
                        f"Metode {data['metode']}", gelap=True)
        st.write("")
        if data["metode"] == "Tunai":
            kartu_statistik("Kembalian", format_rupiah(data["kembalian"]),
                            "Rincian pecahan di bawah")
            st.write("")
            koin = "".join(
                f'<div class="kk-coin"><b>{format_rupiah(p)}</b><span>× {n} lembar</span></div>'
                for p, n in data["rincian"].items()
            ) or '<span class="kk-tag">Uang pas, tanpa kembalian</span>'
            st.markdown(koin, unsafe_allow_html=True)
        st.write("")
        b1, b2 = st.columns(2)
        b1.download_button("Unduh struk (.txt)", data["teks"], file_name=f"{data['kode']}.txt",
                           width="stretch")
        if b2.button("Transaksi baru", type="primary", width="stretch"):
            st.session_state.struk = None
            st.rerun()


def proses_pembayaran(pesanan: Pesanan, metode: str, dibayar: int) -> None:
    total = pesanan.total()
    # [Sesi 9] validasi berlapis
    if pesanan.kosong():
        st.error("Keranjang masih kosong.")
        return
    if metode == "Tunai" and dibayar < total:
        st.error(f"Uang kurang {format_rupiah(total - dibayar)}.")
        return
    for item in pesanan.items:                       # cek stok terbaru dari file
        menu_terkini = peta_menu.get(item.menu.kode)
        if menu_terkini is None or not menu_terkini.tersedia(item.jumlah):
            st.error(f"Stok {item.menu.nama} tidak mencukupi.")
            return

    dibayar = dibayar if metode == "Tunai" else total
    for item in pesanan.items:
        peta_menu[item.menu.kode].kurangi_stok(item.jumlah)
    simpan_menu(daftar_menu)                         # [Sesi 13] output file
    kode = simpan_transaksi(pesanan, metode)
    kembalian, rincian = hitung_kembalian(total, dibayar)

    st.session_state.struk = {
        "kode": kode, "pelanggan": pesanan.nama_pelanggan, "metode": metode,
        "total": total, "kembalian": kembalian, "rincian": rincian,
        "teks": buat_struk(pesanan, kode, metode, dibayar),
    }
    st.session_state.pesanan = Pesanan()
    st.rerun()


@st.fragment
def halaman_kasir() -> None:
    """
    Dibungkus @st.fragment: klik 'Tambah', hapus item, ubah jumlah, dsb.
    hanya menjalankan ulang fungsi ini saja, bukan seluruh aplikasi.
    """
    if st.session_state.struk:
        tampilkan_struk(st.session_state.struk)
        return

    pesanan: Pesanan = st.session_state.pesanan
    judul_halaman("Point of sale", "Kasir",
                  "Pilih menu, atur porsi atau ukuran, lalu selesaikan pembayaran.")
    kiri, kanan = st.columns([1.35, 1], gap="large")

    # ----- Kolom kiri: input pesanan -------------------------------------
    with kiri:
        with st.container(key="panel-input"):
            st.markdown('<div class="kk-eyebrow">Tambah pesanan</div>', unsafe_allow_html=True)
            tersedia = [m.kode for m in daftar_menu if m.stok > 0]
            kode_dipilih = st.selectbox(
                "Menu", tersedia,
                format_func=lambda k: f"{peta_menu[k].nama} — {format_rupiah(peta_menu[k].harga)}",
            )
            menu = peta_menu[kode_dipilih]
            a, b = st.columns([1.4, 1])
            # Polimorfisme: opsi berbeda untuk Makanan (porsi) & Minuman (ukuran)
            label_opsi = "Porsi" if isinstance(menu, Makanan) else "Ukuran"
            opsi_dict = menu.daftar_opsi()
            opsi = a.radio(label_opsi, list(opsi_dict.keys()), horizontal=True,
                           format_func=lambda o: f"{o} (+{format_rupiah(opsi_dict[o])})"
                           if opsi_dict[o] else o)
            batas = min(menu.stok, MAKS_JUMLAH_PER_ITEM)
            jumlah = b.number_input("Jumlah", min_value=1, max_value=batas, value=1, step=1)
            st.markdown(
                baris_harga("Harga satuan", format_rupiah(menu.harga_satuan(opsi)), "muted")
                + baris_harga("Subtotal item", format_rupiah(menu.harga_satuan(opsi) * jumlah)),
                unsafe_allow_html=True,
            )
            if st.button("Tambah ke keranjang", type="primary", width="stretch"):
                sudah = sum(i.jumlah for i in pesanan.items if i.menu.kode == menu.kode)
                if sudah + jumlah > menu.stok:
                    st.warning(f"Stok {menu.nama} hanya {menu.stok}.")
                else:
                    pesanan.tambah_item(menu, int(jumlah), opsi)
                    st.toast(f"{menu.nama} ditambahkan", icon=":material/check_circle:")
                    st.rerun(scope="fragment")

        st.write("")
        with st.container(key="panel-pelanggan"):
            st.markdown('<div class="kk-eyebrow">Pelanggan & pembayaran</div>', unsafe_allow_html=True)
            pesanan.nama_pelanggan = st.text_input(
                "Nama pelanggan", value=pesanan.nama_pelanggan) or "Pelanggan"
            with st.container(key="member-tile"):
                t1, t2 = st.columns([5, 1], vertical_alignment="center")
                t1.markdown('<div class="kk-member"><b>Member KopiKita</b>'
                            '<span>Diskon 10%, naik jadi 15% untuk belanja ≥ Rp150rb</span></div>',
                            unsafe_allow_html=True)
                pesanan.member = t2.toggle("Member", value=pesanan.member,
                                           label_visibility="collapsed")
            m1, m2 = st.columns(2)
            metode = m1.selectbox("Metode pembayaran", METODE_PEMBAYARAN)
            dibayar = m2.number_input("Uang diterima (Rp)", min_value=0, step=5_000,
                                      value=0, disabled=(metode != "Tunai"))

    # ----- Kolom kanan: ringkasan keranjang ------------------------------
    with kanan:
        with st.container(key="panel-keranjang"):
            st.markdown(f'<div class="kk-eyebrow">Keranjang · {pesanan.jumlah_barang()} item</div>',
                        unsafe_allow_html=True)
            if pesanan.kosong():
                st.markdown('<div class="kk-empty"><div class="big">Keranjang kosong</div>'
                            'Tambahkan menu dari panel kiri.</div>', unsafe_allow_html=True)
            else:
                for idx, item in enumerate(pesanan.items):
                    c_info, c_del = st.columns([6, 1], vertical_alignment="center")
                    c_info.markdown(
                        f'<div class="kk-cart-item"><div><div class="n">{_e(item.menu.nama)}</div>'
                        f'<div class="o">{_e(item.opsi)} · {item.jumlah} × {format_rupiah(item.harga_satuan)}</div></div>'
                        f'<div class="p">{format_rupiah(item.subtotal)}</div></div>',
                        unsafe_allow_html=True,
                    )
                    if c_del.button("✕", key=f"hapus_{idx}", help="Hapus item"):
                        pesanan.hapus_item(idx)
                        st.rerun(scope="fragment")

            persen = pesanan.persen_diskon()
            rincian = baris_harga("Subtotal", format_rupiah(pesanan.subtotal()), "muted")
            rincian += baris_harga(f"Diskon {persen:.0%} · {pesanan.keterangan_diskon()}",
                                   "−" + format_rupiah(pesanan.nilai_diskon()), "muted")
            rincian += baris_harga(f"PB1 {PAJAK_RESTORAN:.0%}", format_rupiah(pesanan.nilai_pajak()), "muted")
            rincian += baris_harga("Total", format_rupiah(pesanan.total()), "total")
            st.markdown(rincian, unsafe_allow_html=True)

            if not pesanan.member and 0 < pesanan.subtotal() < BATAS_BELANJA_BESAR:
                kurang = BATAS_BELANJA_BESAR - pesanan.subtotal()
                st.caption(f"Tambah {format_rupiah(kurang)} lagi untuk diskon 5%.")
            if metode == "Tunai" and dibayar >= pesanan.total() > 0:
                st.caption(f"Kembalian: {format_rupiah(dibayar - pesanan.total())}")

            st.write("")
            if st.button("Bayar sekarang", type="primary", width="stretch",
                         disabled=pesanan.kosong()):
                proses_pembayaran(pesanan, metode, int(dibayar))
            if not pesanan.kosong() and st.button("Kosongkan keranjang", width="stretch"):
                pesanan.kosongkan()
                st.rerun(scope="fragment")


# ===========================================================================
# HALAMAN: RIWAYAT TRANSAKSI
# ===========================================================================
def halaman_riwayat() -> None:
    judul_halaman("Laporan", "Riwayat Transaksi",
                  "Dibaca langsung dari file transaksi.csv yang ditulis setiap kali pembayaran selesai.")
    transaksi, s = muat_transaksi(_mtime(FILE_TRANSAKSI))
    if not transaksi:
        st.markdown('<div class="kk-empty"><div class="big">Belum ada transaksi</div>'
                    'Selesaikan pembayaran di halaman Kasir.</div>', unsafe_allow_html=True)
        return

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu_statistik("Total pendapatan", format_rupiah(s["total_pendapatan"]), "Setelah diskon & pajak", True)
    with c2:
        kartu_statistik("Transaksi", str(s["jumlah_transaksi"]), "Seluruh periode")
    with c3:
        kartu_statistik("Rata-rata / transaksi", format_rupiah(s["rata_rata"]), "Average order value")
    with c4:
        kartu_statistik("Item terjual", str(s["total_barang"]), "Porsi & cup")

    st.write("")
    kiri, kanan = st.columns([1, 1.7], gap="large")
    with kiri:
        with st.container(key="panel-terlaris"):
            st.markdown('<div class="kk-eyebrow" style="margin-bottom:1rem">Menu terlaris</div>',
                        unsafe_allow_html=True)
            teratas = s["terlaris"][:6]
            maks = teratas[0][1] if teratas else 1
            bar = ""
            for nama, qty in teratas:
                lebar = qty / maks * 100                     # operator aritmatika
                bar += (f'<div class="kk-bar"><div class="top"><span>{_e(nama)}</span><span>{qty}</span></div>'
                        f'<div class="track"><div class="fill" style="width:{lebar:.0f}%"></div></div></div>')
            st.markdown(bar, unsafe_allow_html=True)
    with kanan:
        tabel = [
            {"Kode": t["kode"], "Waktu": t["waktu"], "Pelanggan": t["pelanggan"],
             "Member": t["member"], "Metode": t["metode"], "Item": int(t["jumlah_barang"]),
             "Total": int(t["total"])}
            for t in reversed(transaksi)
        ]
        st.dataframe(tabel, hide_index=True, width="stretch", height=360,
                     column_config={"Total": st.column_config.NumberColumn(format="Rp %d")})
        with open(FILE_TRANSAKSI, "rb") as f:          # [Sesi 13] output unduhan
            st.download_button("Unduh transaksi.csv", f, file_name="transaksi.csv")


# ===========================================================================
# HALAMAN: KELOLA MENU
# ===========================================================================
def halaman_kelola() -> None:
    judul_halaman("Inventori", "Kelola Menu",
                  "Tambah menu baru atau restock. Perubahan langsung ditulis ke menu.csv.")
    kiri, kanan = st.columns([1, 1.4], gap="large")

    with kiri:
        with st.form("form_tambah", clear_on_submit=True):
            st.markdown('<div class="kk-eyebrow">Menu baru</div>', unsafe_allow_html=True)
            kategori = st.radio("Kategori", KATEGORI_MENU, horizontal=True)
            nama = st.text_input("Nama menu")
            h1, h2 = st.columns(2)
            harga = h1.number_input("Harga (Rp)", min_value=0, step=1_000, value=20_000)
            stok = h2.number_input("Stok awal", min_value=0, step=1, value=20)
            atribut = st.toggle("Pedas / Dingin", value=True,
                                help="Makanan → pedas, Minuman → disajikan dingin")
            kirim = st.form_submit_button("Simpan menu", type="primary", width="stretch")

        if kirim:
            nama = nama.strip()
            if not nama:
                st.error("Nama menu wajib diisi.")
            elif any(m.nama.lower() == nama.lower() for m in daftar_menu):
                st.error("Nama menu sudah ada.")
            else:
                kode = buat_kode_menu(daftar_menu, kategori)
                try:
                    # Object dibuat dari class anak yang sesuai
                    if kategori == "Makanan":
                        baru = Makanan(kode, nama, int(harga), int(stok), pedas=atribut)
                    else:
                        baru = Minuman(kode, nama, int(harga), int(stok), dingin=atribut)
                except ValueError as err:                   # setter harga menolak 0
                    st.error(str(err))
                else:
                    daftar_menu.append(baru)
                    simpan_menu(daftar_menu)
                    st.toast(f"{baru.nama} tersimpan dengan kode {kode}", icon=":material/check_circle:")
                    st.rerun()

    with kanan:
        with st.container(key="panel-stok"):
            st.markdown('<div class="kk-eyebrow" style="margin-bottom:.6rem">Stok & harga</div>',
                        unsafe_allow_html=True)
            data = [{"Kode": m.kode, "Nama": m.nama, "Kategori": m.kategori(),
                     "Harga": m.harga, "Stok": m.stok} for m in daftar_menu]
            hasil = st.data_editor(
                data, hide_index=True, width="stretch", height=400,
                disabled=["Kode", "Nama", "Kategori"],
                column_config={
                    "Harga": st.column_config.NumberColumn(min_value=1000, step=500, format="Rp %d"),
                    "Stok": st.column_config.NumberColumn(min_value=0, step=1),
                },
            )
            if st.button("Simpan perubahan", type="primary"):
                for baris in hasil:
                    menu = peta_menu[baris["Kode"]]
                    menu.harga = int(baris["Harga"])        # lewat setter (validasi)
                    menu.stok = int(baris["Stok"])
                simpan_menu(daftar_menu)
                st.toast("Stok & harga diperbarui", icon=":material/check_circle:")
                st.rerun()


# ===========================================================================
# ROUTING HALAMAN  [Sesi 9 - percabangan match-case]
# ===========================================================================
match pilihan:
    case "Beranda":
        halaman_beranda()
    case "Daftar Menu":
        halaman_menu()
    case "Kasir":
        halaman_kasir()
    case "Riwayat Transaksi":
        halaman_riwayat()
    case "Kelola Menu":
        halaman_kelola()
