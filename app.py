"""
app.py
======
Titik masuk aplikasi Kasir KopiKita (Streamlit).
Jalankan dengan:  streamlit run app.py

Tugas Akhir Pemrograman Berorientasi Objek (PBO)
Mohammad Hafizh Ayatillah - 24040700063
Teknik Informatika, Fakultas Teknik, Universitas Muhammadiyah Jakarta
"""

from datetime import timedelta

import streamlit as st

from kasir.config import (
    FILE_MENU,
    FILE_PENGATURAN,
    FILE_TRANSAKSI,
    KATEGORI_MENU,
    MAKS_JUMLAH_PER_ITEM,
    METODE_PEMBAYARAN,
    waktu_sekarang,
)
from kasir.demo import PREFIX_DEMO, buat_data_demo, perbarui_jika_basi
from kasir.grafik import grafik_jam, grafik_metode, grafik_pendapatan
from kasir.models import Makanan, Minuman, Pengaturan, Pesanan
from kasir.ui import (
    _e,
    baris_harga,
    baris_transaksi,
    grafik_terlaris,
    judul_halaman,
    kartu_menu,
    kartu_statistik,
    kepala_grafik,
    layar_loading,
    pasang_css,
    seni_dialog,
    struk_html,
    tabel_transaksi,
)
from kasir.utils import (
    bandingkan_periode,
    baca_menu,
    baca_pengaturan,
    baca_transaksi,
    buat_kode_menu,
    buat_struk,
    cari_menu,
    format_rupiah,
    format_tanggal,
    hapus_riwayat,
    hitung_kembalian,
    hitung_statistik,
    pendapatan_harian,
    ringkas_metode,
    simpan_menu,
    simpan_pengaturan,
    simpan_transaksi,
    transaksi_per_jam,
    urutkan_menu,
    angka_dari_teks,
)

st.set_page_config(page_title="KopiKita · Kasir", page_icon="☕",
                   layout="wide", initial_sidebar_state="expanded")
pasang_css()

IKON_OK = ":material/check_circle:"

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

notif = st.session_state.pop("notif", None)          # toast dari aksi sebelum rerun
if notif:
    st.toast(notif, icon=IKON_OK)


# ---------------------------------------------------------------------------
# CACHING
# File hanya dibaca ulang jika isinya berubah. Kuncinya adalah waktu
# modifikasi file (mtime): selama file tidak ditulis, hasil diambil dari
# cache sehingga pindah halaman / klik tombol tidak membaca disk lagi.
# ---------------------------------------------------------------------------
def _mtime(path) -> int:
    return path.stat().st_mtime_ns if path.exists() else 0


@st.cache_resource(show_spinner=False)
def segarkan_data_demo(tanggal: str) -> bool:
    """Sekali per hari per server: geser data demo agar berakhir di hari ini."""
    return perbarui_jika_basi()


@st.cache_data(show_spinner=False)
def muat_menu(versi: int) -> list:
    return baca_menu()                               # [Sesi 13] input file


@st.cache_data(show_spinner=False)
def muat_transaksi(versi: int) -> tuple:
    transaksi = baca_transaksi()
    return transaksi, hitung_statistik(transaksi)


@st.cache_data(show_spinner=False)
def muat_pengaturan(versi: int) -> Pengaturan:
    return baca_pengaturan()


segarkan_data_demo(waktu_sekarang().strftime("%Y-%m-%d"))
pengaturan: Pengaturan = muat_pengaturan(_mtime(FILE_PENGATURAN))
daftar_menu: list = muat_menu(_mtime(FILE_MENU))
peta_menu: dict = {m.kode: m for m in daftar_menu}   # dict comprehension
st.session_state.pesanan.atur = pengaturan


def simpan_dan_muat_ulang(pesan: str) -> None:
    simpan_menu(daftar_menu)                         # [Sesi 13] output file
    st.session_state.notif = pesan
    st.rerun()


def tombol_pilihan(label: str, opsi: list, key: str, **kwargs):
    """Segmented control yang selalu punya nilai (tampil sebagai tombol select)."""
    return st.segmented_control(label, opsi, key=key, required=True,
                                default=kwargs.pop("default", opsi[0]), width="stretch", **kwargs)


# ===========================================================================
# SIDEBAR / NAVIGASI
# ===========================================================================
HALAMAN = ("Beranda", "Daftar Menu", "Kasir", "Riwayat Transaksi", "Inventori", "Pengaturan")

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
        '<div class="rw"><span>Dosen</span><b>Mirza Sutrisno, M.Kom</b></div>'
        '<div class="rw"><span>Kampus</span><b>FT · UMJ</b></div></div>',
        unsafe_allow_html=True,
    )


# ===========================================================================
# POPUP: pilih opsi & jumlah, lalu tambah ke keranjang
# ===========================================================================
@st.dialog("Tambah pesanan", width="small")
def dialog_menu(kode: str) -> None:
    menu = peta_menu[kode]
    pesanan: Pesanan = st.session_state.pesanan
    st.markdown(seni_dialog(menu), unsafe_allow_html=True)
    st.markdown(
        f'<div class="kk-dlg-meta"><div><div class="kk-eyebrow">{_e(menu.kategori())} · '
        f'{_e(menu.label_atribut())}</div><div class="kk-title" style="font-size:1.55rem;margin:.15rem 0 0">'
        f'{_e(menu.nama)}</div></div><div class="price">{format_rupiah(menu.harga)}</div></div>',
        unsafe_allow_html=True,
    )
    # Polimorfisme: Makanan -> pilihan porsi, Minuman -> pilihan ukuran
    opsi_dict = menu.daftar_opsi()
    opsi = tombol_pilihan(
        "Porsi" if isinstance(menu, Makanan) else "Ukuran", list(opsi_dict), key=f"dlg_opsi_{kode}",
        format_func=lambda o: f"{o} +{format_rupiah(opsi_dict[o])}" if opsi_dict[o] else o,
    )
    sisa = menu.stok - pesanan.jumlah_menu(kode)
    if sisa <= 0:
        st.info("Seluruh stok menu ini sudah ada di keranjang.")
        return
    jumlah = st.number_input("Jumlah", min_value=1, max_value=min(sisa, MAKS_JUMLAH_PER_ITEM),
                             value=1, step=1, key=f"dlg_jml_{kode}")
    total_item = menu.harga_satuan(opsi) * jumlah
    st.markdown(baris_harga("Harga satuan", format_rupiah(menu.harga_satuan(opsi)), "muted")
                + baris_harga(f"Sisa stok {sisa}", "", "muted"), unsafe_allow_html=True)
    if st.button(f"Tambah ke keranjang · {format_rupiah(total_item)}", type="primary", width="stretch"):
        pesanan.tambah_item(menu, int(jumlah), opsi)
        st.session_state.notif = f"{menu.nama} ×{jumlah} masuk keranjang"
        st.rerun()


def grid_produk(daftar: list, kolom: int, prefix: str, ringkas: bool = False) -> None:
    """[Sesi 10] Looping grid kartu; setiap kartu bisa diklik untuk membuka popup."""
    for i in range(0, len(daftar), kolom):
        cols = st.columns(kolom, gap="medium")
        for col, menu in zip(cols, daftar[i:i + kolom]):
            with col, st.container(key=f"pcard-{prefix}-{menu.kode}"):
                st.markdown(kartu_menu(menu, ringkas=ringkas, bisa_klik=True), unsafe_allow_html=True)
                if st.button(f"Pilih {menu.nama}", key=f"pilih-{prefix}-{menu.kode}",
                             disabled=menu.stok == 0):
                    dialog_menu(menu.kode)


def saring_menu(kata: str, kategori: str) -> list:
    hasil = cari_menu([m for m in daftar_menu if m.aktif], kata)
    # [Sesi 9] percabangan filter kategori
    if kategori == "Makanan":
        hasil = [m for m in hasil if isinstance(m, Makanan)]
    elif kategori == "Minuman":
        hasil = [m for m in hasil if isinstance(m, Minuman)]
    return hasil


# ===========================================================================
# HALAMAN: BERANDA
# ===========================================================================
def halaman_beranda() -> None:
    transaksi, statistik = muat_transaksi(_mtime(FILE_TRANSAKSI))
    sekarang = waktu_sekarang()
    hari_ini = sekarang.strftime("%Y-%m-%d")
    trx_hari_ini = [t for t in transaksi if t["waktu"].startswith(hari_ini)]
    menipis = [m for m in daftar_menu if m.aktif and (m.stok_menipis() or m.stok == 0)]
    ada_demo = any(t["kode"].startswith(PREFIX_DEMO) for t in transaksi)

    harian = pendapatan_harian(transaksi, 30, sekarang)
    tujuh_hari, _, delta = bandingkan_periode(harian, 7)
    trx_30 = [t for t in transaksi if t["waktu"][:10] >= harian[0]["tanggal"]]
    rata = sum(int(t["total"]) for t in trx_30) / len(trx_30) if trx_30 else 0

    st.markdown(
        '<div class="kk-hero"><div class="kk-hero-ring"></div><div class="kk-hero-ring two"></div>'
        f'<div class="kk-eyebrow">Selamat datang di {_e(pengaturan.nama_toko)}</div>'
        '<h1>Racikan kopi,<br><em>dihitung rapi.</em></h1>'
        '<div style="margin-top:1.6rem">'
        f'<span class="kk-pill">● Buka · {format_tanggal(sekarang)}</span>'
        f'<span class="kk-pill">PB1 {pengaturan.pajak:.0%}</span>'
        f'<span class="kk-pill">Member hemat hingga {pengaturan.diskon_member_plus:.0%}</span></div></div>',
        unsafe_allow_html=True,
    )
    st.write("")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        panah = "▲" if delta >= 0 else "▼"
        kartu_statistik("Pendapatan 7 hari", format_rupiah(tujuh_hari),
                        f"{panah} {abs(delta):.0%} vs 7 hari sebelumnya", gelap=True)
    with c2:
        kartu_statistik("Transaksi hari ini", str(len(trx_hari_ini)),
                        format_rupiah(sum(int(t["total"]) for t in trx_hari_ini)))
    with c3:
        kartu_statistik("Rata-rata transaksi", format_rupiah(rata), "30 hari terakhir")
    with c4:
        kartu_statistik("Perlu restock", str(len(menipis)),
                        ", ".join(m.nama.split()[0] for m in menipis[:3]) or "Semua aman")

    st.write("")
    kiri, kanan = st.columns([2, 1], gap="medium")
    with kiri, st.container(key="panel-pendapatan"):
        total_30 = sum(h["pendapatan"] for h in harian)
        st.markdown(kepala_grafik("Pendapatan 30 hari terakhir", format_rupiah(total_30),
                                  demo=ada_demo), unsafe_allow_html=True)
        st.altair_chart(grafik_pendapatan(harian), width="stretch", theme=None)
    with kanan, st.container(key="panel-terlaris-beranda"):
        st.markdown(kepala_grafik("Menu terlaris"), unsafe_allow_html=True)
        st.markdown(grafik_terlaris(statistik["terlaris"][:6]) or
                    '<div class="kk-empty">Belum ada penjualan.</div>', unsafe_allow_html=True)

    kiri, kanan = st.columns([1.5, 1], gap="medium")
    with kiri, st.container(key="panel-jam"):
        per_jam = transaksi_per_jam(trx_30)
        ramai = max(per_jam, key=lambda x: x["transaksi"]) if trx_30 else None
        st.markdown(kepala_grafik("Jam paling ramai", f"Pukul {ramai['jam']}" if ramai else "-"),
                    unsafe_allow_html=True)
        st.altair_chart(grafik_jam(per_jam), width="stretch", theme=None)
    with kanan, st.container(key="panel-metode"):
        per_metode = ringkas_metode(trx_30)
        st.markdown(kepala_grafik("Metode pembayaran", per_metode[0]["metode"] if per_metode else "-"),
                    unsafe_allow_html=True)
        if per_metode:
            st.altair_chart(grafik_metode(per_metode), width="stretch", theme=None)

    with st.container(key="panel-terbaru"):
        st.markdown(kepala_grafik("Transaksi terbaru"), unsafe_allow_html=True)
        if not transaksi:
            st.markdown('<div class="kk-empty">Belum ada transaksi.</div>', unsafe_allow_html=True)
        # [Sesi 10] looping 6 transaksi terakhir (slicing + reversed)
        st.markdown("".join(baris_transaksi(t) for t in reversed(transaksi[-6:])),
                    unsafe_allow_html=True)


# ===========================================================================
# HALAMAN: DAFTAR MENU
# ===========================================================================
def halaman_menu() -> None:
    judul_halaman("Katalog", "Daftar Menu",
                  "Klik menu untuk memilih porsi atau ukuran, lalu tambahkan ke keranjang.")

    with st.container(key="toolbar"):
        f1, f2, f3 = st.columns([2.1, 1.75, 1.15], vertical_alignment="bottom")
        kata = f1.text_input("Cari menu", placeholder="Cari nama menu, mis. latte",
                             icon=":material/search:")
        with f2:
            kategori = tombol_pilihan("Kategori", ["Semua"] + KATEGORI_MENU, key="dm_kategori")
        urutan = f3.selectbox("Urutkan", ["Default", "Harga termurah",
                                          "Harga termahal", "Nama A-Z"])

    hasil = urutkan_menu(saring_menu(kata, kategori), urutan)
    jumlah_aktif = sum(1 for m in daftar_menu if m.aktif)
    chip = ""
    if kata.strip():
        chip += f'<span class="kk-chip">“{_e(kata.strip())}”</span>'
    if kategori != "Semua":
        chip += f'<span class="kk-chip">{_e(kategori)}</span>'
    if urutan != "Default":
        chip += f'<span class="kk-chip">{_e(urutan)}</span>'
    keranjang = st.session_state.pesanan.jumlah_barang()
    if keranjang:
        chip += f'<span class="kk-chip" style="margin-left:auto">Keranjang · {keranjang} item</span>'
    st.markdown(f'<div class="kk-result">Menampilkan <b>{len(hasil)}</b> dari '
                f'<b>{jumlah_aktif}</b> menu {chip}</div>', unsafe_allow_html=True)
    if not hasil:
        st.markdown('<div class="kk-empty"><div class="big">Menu tidak ditemukan</div>'
                    'Coba kata kunci lain.</div>', unsafe_allow_html=True)
        return
    grid_produk(hasil, 4, "dm")


# ===========================================================================
# HALAMAN: KASIR
# ===========================================================================
def tampilkan_struk(data: dict) -> None:
    judul_halaman("Transaksi berhasil", f"Terima kasih, {_e(data['pelanggan'])}.",
                  f"Pembayaran berhasil · {data['kode']}")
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
        if menu_terkini is None or not menu_terkini.tersedia(pesanan.jumlah_menu(item.menu.kode)):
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
    st.session_state.pesanan = Pesanan(pengaturan=pengaturan)
    st.session_state.reset_bayar = True
    st.rerun()


def isi_uang(nominal: int) -> None:
    st.session_state.uang_bayar = format_rupiah(nominal, dengan_simbol=False)


def rapikan_nominal(key: str) -> None:
    """Dipanggil saat input berubah: '200000' ditampilkan ulang menjadi '200.000'."""
    nilai = angka_dari_teks(st.session_state[key])
    st.session_state[key] = format_rupiah(nilai, dengan_simbol=False) if nilai else ""


def input_rupiah(label: str, key: str, wadah=st, awal: int | None = None, **kwargs) -> int:
    """Input nominal dengan pemisah ribuan titik; mengembalikan nilai int."""
    if awal is not None and key not in st.session_state:
        st.session_state[key] = format_rupiah(awal, dengan_simbol=False)
    teks = wadah.text_input(label, key=key, placeholder="0", icon=":material/payments:",
                            on_change=rapikan_nominal, args=(key,), **kwargs)
    return angka_dari_teks(teks)


@st.fragment
def halaman_kasir() -> None:
    """
    Dibungkus @st.fragment: ubah jumlah, hapus item, pilih metode, dsb.
    hanya menjalankan ulang fungsi ini saja, bukan seluruh aplikasi.
    """
    if st.session_state.struk:
        tampilkan_struk(st.session_state.struk)
        return
    if st.session_state.pop("reset_bayar", False) or "uang_bayar" not in st.session_state:
        st.session_state.uang_bayar = ""
        st.session_state.ks_member = False

    pesanan: Pesanan = st.session_state.pesanan
    # Status member dibaca lebih dulu agar diskon di keranjang langsung ikut berubah
    pesanan.member = st.session_state.get("ks_member", False)
    atur = pesanan.atur
    judul_halaman("Point of sale", "Kasir",
                  "Klik menu untuk menambahkan ke keranjang, lalu selesaikan pembayaran.")
    kiri, kanan = st.columns([1.7, 1], gap="medium")

    # ----- Kolom kiri: katalog produk -------------------------------------
    with kiri:
        with st.container(key="toolbar-kasir"):
            f1, f2 = st.columns([1, 1.35], vertical_alignment="bottom")
            kata = f1.text_input("Cari menu", placeholder="Cari menu…", icon=":material/search:",
                                 key="ks_cari")
            with f2:
                kategori = tombol_pilihan("Kategori", ["Semua"] + KATEGORI_MENU, key="ks_kategori")
        st.write("")
        hasil = saring_menu(kata, kategori)
        if hasil:
            grid_produk(hasil, 3, "ks", ringkas=True)
        else:
            st.markdown('<div class="kk-empty"><div class="big">Menu tidak ditemukan</div></div>',
                        unsafe_allow_html=True)

    # ----- Kolom kanan: keranjang & pembayaran ----------------------------
    with kanan:
        with st.container(key="panel-keranjang"):
            st.markdown(f'<div class="kk-eyebrow">Keranjang · {pesanan.jumlah_barang()} item</div>',
                        unsafe_allow_html=True)
            if pesanan.kosong():
                st.markdown('<div class="kk-empty"><div class="big">Keranjang kosong</div>'
                            'Klik menu di sebelah kiri untuk mulai.</div>', unsafe_allow_html=True)
            for idx, item in enumerate(pesanan.items):
                st.markdown(
                    f'<div class="kk-cart-item"><div class="n">{_e(item.menu.nama)}</div>'
                    f'<div class="p">{format_rupiah(item.subtotal)}</div></div>',
                    unsafe_allow_html=True,
                )
                with st.container(key=f"qty-{idx}"):
                    c0, c1, c2, c3, c4 = st.columns([2.3, .5, .42, .5, .5], vertical_alignment="center", gap="xxsmall")
                    c0.markdown(f'<div class="kk-cart-item"><div class="o">{_e(item.opsi)} · '
                                f'{format_rupiah(item.harga_satuan)}</div></div>', unsafe_allow_html=True)
                    if c1.button("", icon=":material/remove:", key=f"kurang_{idx}", width="stretch"):
                        pesanan.ubah_jumlah(idx, -1)
                        st.rerun(scope="fragment")
                    c2.markdown(f'<div class="kk-qty">{item.jumlah}</div>', unsafe_allow_html=True)
                    if c3.button("", icon=":material/add:", key=f"tambah_{idx}", width="stretch"):
                        try:
                            pesanan.ubah_jumlah(idx, 1)
                        except ValueError as err:
                            st.toast(str(err), icon=":material/error:")
                        st.rerun(scope="fragment")
                    if c4.button("", icon=":material/delete:", key=f"hapus_{idx}", help="Hapus item", width="stretch"):
                        pesanan.hapus_item(idx)
                        st.rerun(scope="fragment")

            persen = pesanan.persen_diskon()
            rincian = baris_harga("Subtotal", format_rupiah(pesanan.subtotal()), "muted")
            rincian += baris_harga(f"Diskon {persen:.0%}", "−" + format_rupiah(pesanan.nilai_diskon()), "muted")
            if persen > 0:
                rincian += f'<div class="kk-note">{_e(pesanan.keterangan_diskon())}</div>'
            rincian += baris_harga(f"PB1 {atur.pajak:.0%}", format_rupiah(pesanan.nilai_pajak()), "muted")
            rincian += baris_harga("Total", format_rupiah(pesanan.total()), "total")
            st.markdown(rincian, unsafe_allow_html=True)
            if not pesanan.member and 0 < pesanan.subtotal() < atur.batas_belanja and atur.diskon_umum > 0:
                kurang = atur.batas_belanja - pesanan.subtotal()
                st.caption(f"Tambah {format_rupiah(kurang)} lagi untuk diskon {atur.diskon_umum:.0%}.")
            if not pesanan.kosong() and st.button("Kosongkan keranjang", width="stretch"):
                pesanan.kosongkan()
                st.rerun(scope="fragment")

        st.write("")
        with st.container(key="panel-bayar"):
            st.markdown('<div class="kk-eyebrow">Pelanggan & pembayaran</div>', unsafe_allow_html=True)
            pesanan.nama_pelanggan = st.text_input(
                "Nama pelanggan", value=pesanan.nama_pelanggan) or "Pelanggan"
            with st.container(key="member-tile"):
                t1, t2 = st.columns([5, 1], vertical_alignment="center")
                t1.markdown(f'<div class="kk-member"><b>Member {_e(atur.nama_toko)}</b>'
                            f'<span>Diskon {atur.diskon_member:.0%}, naik jadi {atur.diskon_member_plus:.0%} '
                            f'untuk belanja ≥ {format_rupiah(atur.batas_belanja)}</span></div>',
                            unsafe_allow_html=True)
                t2.toggle("Member", key="ks_member", label_visibility="collapsed")
            metode = tombol_pilihan("Metode pembayaran", METODE_PEMBAYARAN, key="ks_metode",
                                    format_func=lambda m: m.replace("Kartu ", ""))
            dibayar = 0
            if metode == "Tunai":
                dibayar = input_rupiah("Uang diterima (Rp)", key="uang_bayar")
                with st.container(key="cepat"):
                    q = st.columns(4)
                    q[0].button("Pas", width="stretch", on_click=isi_uang, args=(pesanan.total(),))
                    for col, nominal in zip(q[1:], (50_000, 100_000, 200_000)):
                        col.button(f"{nominal // 1000}rb", width="stretch", on_click=isi_uang, args=(nominal,))
                if dibayar >= pesanan.total() > 0:
                    st.caption(f"Kembalian: {format_rupiah(dibayar - pesanan.total())}")
            st.write("")
            if st.button(f"Bayar · {format_rupiah(pesanan.total())}", type="primary", width="stretch",
                         disabled=pesanan.kosong()):
                proses_pembayaran(pesanan, metode, int(dibayar))


# ===========================================================================
# HALAMAN: RIWAYAT TRANSAKSI
# ===========================================================================
def halaman_riwayat() -> None:
    judul_halaman("Laporan", "Riwayat Transaksi",
                  "Ringkasan penjualan dan seluruh transaksi yang tercatat.")
    semua, _ = muat_transaksi(_mtime(FILE_TRANSAKSI))
    if not semua:
        st.markdown('<div class="kk-empty"><div class="big">Belum ada transaksi</div>'
                    'Selesaikan pembayaran di halaman Kasir.</div>', unsafe_allow_html=True)
        return

    with st.container(key="toolbar-riwayat"):
        f1, f2 = st.columns(2, vertical_alignment="bottom")
        with f1:
            periode = tombol_pilihan("Periode", ["Hari ini", "7 hari", "30 hari", "Semua"],
                                     key="rw_periode", default="7 hari")
        with f2:
            metode = tombol_pilihan("Metode", ["Semua"] + METODE_PEMBAYARAN, key="rw_metode",
                                    format_func=lambda m: m.replace("Kartu ", ""))
        cari = st.session_state.get("rw_cari", "")

    # [Sesi 9] percabangan rentang tanggal
    sekarang = waktu_sekarang()
    if periode == "Hari ini":
        mulai = sekarang.strftime("%Y-%m-%d")
    elif periode == "7 hari":
        mulai = (sekarang - timedelta(days=6)).strftime("%Y-%m-%d")
    elif periode == "30 hari":
        mulai = (sekarang - timedelta(days=29)).strftime("%Y-%m-%d")
    else:
        mulai = ""
    transaksi = [t for t in semua
                 if t["waktu"][:10] >= mulai
                 and (metode == "Semua" or t["metode"] == metode)
                 and cari.strip().lower() in t["pelanggan"].lower()]
    s = hitung_statistik(transaksi)

    st.write("")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu_statistik("Total pendapatan", format_rupiah(s["total_pendapatan"]), "Setelah diskon & pajak", True)
    with c2:
        kartu_statistik("Transaksi", str(s["jumlah_transaksi"]), periode)
    with c3:
        kartu_statistik("Rata-rata / transaksi", format_rupiah(s["rata_rata"]), "Average order value")
    with c4:
        kartu_statistik("Item terjual", str(s["total_barang"]), "Porsi & cup")

    st.write("")
    kiri, kanan = st.columns([1, 2.1], gap="medium")
    with kiri, st.container(key="panel-terlaris"):
        st.markdown(kepala_grafik("Menu terlaris"), unsafe_allow_html=True)
        st.markdown(grafik_terlaris(s["terlaris"][:6]) or '<div class="kk-empty">Tidak ada data.</div>',
                    unsafe_allow_html=True)
    with kanan, st.container(key="panel-riwayat"):
        h1, h2 = st.columns([1.3, 1], vertical_alignment="bottom")
        h1.markdown(kepala_grafik("Daftar transaksi", f"{len(transaksi)} transaksi"), unsafe_allow_html=True)
        h2.text_input("Cari pelanggan", placeholder="Cari nama pelanggan…", icon=":material/search:",
                      key="rw_cari", label_visibility="collapsed")
        if not transaksi:
            st.markdown('<div class="kk-empty">Tidak ada transaksi untuk filter ini.</div>',
                        unsafe_allow_html=True)
            return
        # Pagination: halaman kembali ke 1 setiap filter berubah
        filter_aktif = (periode, metode, cari)
        if st.session_state.get("rw_filter") != filter_aktif:
            st.session_state.rw_filter = filter_aktif
            st.session_state.rw_hal = 1
        per_hal = 8
        total_hal = -(-len(transaksi) // per_hal)            # pembulatan ke atas
        hal = min(st.session_state.get("rw_hal", 1), total_hal)
        terbaru = list(reversed(transaksi))
        st.markdown(tabel_transaksi(terbaru[(hal - 1) * per_hal: hal * per_hal]), unsafe_allow_html=True)

        with st.container(key="pager"):
            p1, p2, p3, _, p4 = st.columns([.45, 1.3, .45, .6, 1.2], vertical_alignment="center")
            if p1.button("", icon=":material/chevron_left:", help="Sebelumnya", disabled=hal <= 1, width="stretch"):
                st.session_state.rw_hal = hal - 1
                st.rerun()
            p2.markdown(f'<div class="kk-pager">Halaman {hal} dari {total_hal}</div>', unsafe_allow_html=True)
            if p3.button("", icon=":material/chevron_right:", help="Berikutnya",
                         disabled=hal >= total_hal, width="stretch"):
                st.session_state.rw_hal = hal + 1
                st.rerun()
            with open(FILE_TRANSAKSI, "rb") as f:          # [Sesi 13] output unduhan
                p4.download_button("CSV", f, help="Unduh laporan CSV", file_name="transaksi_kopikita.csv",
                                   icon=":material/download:", width="stretch")


# ===========================================================================
# HALAMAN: INVENTORI
# ===========================================================================
def tab_stok() -> None:
    aktif = [m for m in daftar_menu if m.aktif]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu_statistik("Nilai persediaan", format_rupiah(sum(m.nilai_persediaan() for m in aktif)),
                        "Harga jual × stok", gelap=True)
    with c2:
        kartu_statistik("Menu aktif", f"{len(aktif)} / {len(daftar_menu)}", "Dijual di kasir")
    with c3:
        kartu_statistik("Stok menipis", str(sum(m.status_stok() == "Menipis" for m in daftar_menu)),
                        "Di bawah stok minimum")
    with c4:
        kartu_statistik("Habis", str(sum(m.status_stok() == "Habis" for m in daftar_menu)),
                        "Tidak bisa dipesan")
    st.write("")

    with st.container(key="toolbar-stok"):
        f1, f2 = st.columns([2, 1.2], vertical_alignment="bottom")
        with f1:
            status = tombol_pilihan("Tampilkan", ["Semua", "Aman", "Menipis", "Habis", "Nonaktif"],
                                    key="inv_status")
        cari = f2.text_input("Cari", placeholder="Nama menu…", icon=":material/search:", key="inv_cari")

    tampil = [m for m in daftar_menu
              if (status == "Semua" or m.status_stok() == status)
              and cari.strip().lower() in m.nama.lower()]
    st.write("")
    with st.container(key="panel-stok"):
        data = [{"Kode": m.kode, "Nama": m.nama, "Status": m.status_stok(),
                 "Level": min(m.stok / max(m.stok_minimum * 3, 1), 1.0),
                 "Stok": m.stok, "Stok minimum": m.stok_minimum, "Aktif": m.aktif} for m in tampil]
        hasil = st.data_editor(
            data, hide_index=True, width="stretch", height=min(80 + 36 * len(data), 420),
            disabled=["Kode", "Nama", "Status", "Level"], key=f"editor_{status}_{cari}",
            column_config={
                "Level": st.column_config.ProgressColumn("Level stok", min_value=0, max_value=1, format=" "),
                "Stok": st.column_config.NumberColumn(min_value=0, max_value=999, step=1),
                "Stok minimum": st.column_config.NumberColumn(min_value=0, max_value=999, step=1),
                "Aktif": st.column_config.CheckboxColumn("Dijual"),
            },
        )
        if st.button("Simpan perubahan stok", type="primary"):
            for baris in hasil:
                menu = peta_menu[baris["Kode"]]
                menu.stok = int(baris["Stok"])
                menu.stok_minimum = int(baris["Stok minimum"])
                menu.aktif = bool(baris["Aktif"])
            simpan_dan_muat_ulang("Stok diperbarui")

    st.write("")
    kiri, kanan = st.columns(2, gap="medium")
    with kiri, st.container(key="panel-restock"):
        st.markdown(kepala_grafik("Restock cepat"), unsafe_allow_html=True)
        kode = st.selectbox("Menu", [m.kode for m in daftar_menu], key="rs_menu",
                            format_func=lambda k: f"{peta_menu[k].nama} · stok {peta_menu[k].stok}")
        jumlah = tombol_pilihan("Tambah stok", [5, 10, 20, 50], key="rs_jumlah", default=10,
                                format_func=lambda n: f"+{n}")
        if st.button(f"Tambah {jumlah} ke {peta_menu[kode].nama}", width="stretch"):
            peta_menu[kode].tambah_stok(int(jumlah))
            simpan_dan_muat_ulang(f"Stok {peta_menu[kode].nama} +{jumlah}")
    with kanan, st.container(key="panel-massal"):
        perlu = [m for m in daftar_menu if m.aktif and m.status_stok() in ("Menipis", "Habis")]
        st.markdown(kepala_grafik("Restock massal"), unsafe_allow_html=True)
        st.caption(f"{len(perlu)} menu menipis/habis: "
                   + (", ".join(m.nama for m in perlu) if perlu else "tidak ada."))
        target = tombol_pilihan("Isi hingga", [20, 30, 50, 100], key="rs_target", default=30,
                                format_func=lambda n: f"{n} pcs")
        if st.button(f"Restock {len(perlu)} menu", width="stretch", disabled=not perlu):
            for m in perlu:                               # [Sesi 10] looping massal
                m.stok = max(m.stok, int(target))
            simpan_dan_muat_ulang(f"{len(perlu)} menu di-restock hingga {target}")


def tab_tambah_menu() -> None:
    # Mengosongkan isian setelah menu berhasil disimpan
    awal = {"tm_nama": "", "tm_harga": "20.000", "tm_stok": 20, "tm_min": 10, "tm_atribut": True}
    reset = st.session_state.pop("reset_tambah", False)
    for k, v in awal.items():
        if reset or k not in st.session_state:
            st.session_state[k] = v
    kiri, _ = st.columns([1.2, 1])
    with kiri, st.container(key="panel-tambah"):
        st.markdown('<div class="kk-eyebrow">Menu baru</div>', unsafe_allow_html=True)
        kategori = tombol_pilihan("Kategori", KATEGORI_MENU, key="tm_kategori")
        nama = st.text_input("Nama menu", key="tm_nama")
        h1, h2, h3 = st.columns(3)
        harga = input_rupiah("Harga (Rp)", key="tm_harga", wadah=h1)
        stok = h2.number_input("Stok awal", min_value=0, step=1, key="tm_stok")
        minimum = h3.number_input("Stok minimum", min_value=0, step=1, key="tm_min")
        atribut = st.toggle("Pedas (makanan) / disajikan dingin (minuman)", key="tm_atribut")
        kirim = st.button("Simpan menu", type="primary", width="stretch")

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
                    baru = Makanan(kode, nama, int(harga), int(stok), pedas=atribut,
                                   stok_minimum=int(minimum))
                else:
                    baru = Minuman(kode, nama, int(harga), int(stok), dingin=atribut,
                                   stok_minimum=int(minimum))
            except ValueError as err:                   # setter harga menolak 0
                st.error(str(err))
            else:
                daftar_menu.append(baru)
                st.session_state.reset_tambah = True
                simpan_dan_muat_ulang(f"{baru.nama} tersimpan dengan kode {kode}")


def tab_edit_menu() -> None:
    kiri, kanan = st.columns([1.2, 1], gap="large")
    with kiri:
        kode = st.selectbox("Pilih menu", [m.kode for m in daftar_menu], key="ed_menu",
                            format_func=lambda k: f"{peta_menu[k].nama} ({k})")
        menu = peta_menu[kode]
        with st.container(key="panel-edit"):
            st.markdown(f'<div class="kk-eyebrow">Edit · {_e(menu.kategori())}</div>', unsafe_allow_html=True)
            nama = st.text_input("Nama menu", value=menu.nama, key=f"ed_nama_{kode}_{menu.nama}")
            # key memuat harga tersimpan: setelah disimpan, input dimulai ulang dari nilai baru
            harga = input_rupiah("Harga (Rp)", key=f"ed_harga_{kode}_{menu.harga}", awal=menu.harga)
            label = "Pedas" if isinstance(menu, Makanan) else "Disajikan dingin"
            nilai = menu.pedas if isinstance(menu, Makanan) else menu.dingin
            atribut = st.toggle(label, value=nilai, key=f"ed_atribut_{kode}_{nilai}")
            simpan = st.button("Simpan perubahan", type="primary", width="stretch")
        if simpan:
            try:
                menu.harga = int(harga)                     # setter memvalidasi harga
            except ValueError as err:
                st.error(str(err))
            else:
                menu.nama = nama.strip() or menu.nama
                if isinstance(menu, Makanan):
                    menu.pedas = atribut
                else:
                    menu.dingin = atribut
                simpan_dan_muat_ulang(f"{menu.nama} diperbarui")
    with kanan, st.container(key="panel-hapus"):
        st.markdown(kepala_grafik("Hapus menu"), unsafe_allow_html=True)
        st.markdown(kartu_menu(menu, ringkas=True), unsafe_allow_html=True)
        st.write("")
        yakin = st.checkbox(f"Saya yakin ingin menghapus {menu.nama}", key=f"yakin_{kode}")
        if st.button("Hapus menu", width="stretch", disabled=not yakin):
            daftar_menu.remove(menu)
            simpan_dan_muat_ulang(f"{menu.nama} dihapus")


def halaman_inventori() -> None:
    judul_halaman("Inventori", "Kelola Persediaan",
                  "Pantau stok, atur stok minimum, restock, dan kelola daftar menu.")
    t1, t2, t3 = st.tabs(["Stok", "Tambah menu", "Edit & hapus"])
    with t1:
        tab_stok()
    with t2:
        tab_tambah_menu()
    with t3:
        tab_edit_menu()


# ===========================================================================
# HALAMAN: PENGATURAN
# ===========================================================================
def simpan_pengaturan_valid(baru: Pengaturan) -> None:
    kesalahan = baru.validasi()
    if kesalahan:
        for pesan in kesalahan:
            st.error(pesan)
        return
    simpan_pengaturan(baru)                          # [Sesi 13] output JSON
    st.session_state.notif = "Pengaturan disimpan"
    st.rerun()


def halaman_pengaturan() -> None:
    judul_halaman("Pengaturan", "Pengaturan Toko",
                  "Profil toko, pajak, aturan diskon, dan pengelolaan data.")
    t1, t2, t3 = st.tabs(["Profil toko", "Pajak & diskon", "Data"])

    with t1:
        kiri, _ = st.columns([1.2, 1])
        with kiri, st.form("form_profil"):
            nama = st.text_input("Nama toko", value=pengaturan.nama_toko)
            alamat = st.text_input("Alamat (tampil di struk)", value=pengaturan.alamat)
            if st.form_submit_button("Simpan profil", type="primary", width="stretch"):
                baru = Pengaturan.from_dict({**pengaturan.to_dict(), "nama_toko": nama.strip(),
                                             "alamat": alamat.strip()})
                simpan_pengaturan_valid(baru)

    with t2:
        kiri, kanan = st.columns([1.2, 1], gap="large")
        with kiri, st.container(key="panel-pajak"):
            st.markdown('<div class="kk-eyebrow">Pajak</div>', unsafe_allow_html=True)
            a, b = st.columns(2)
            pajak = a.number_input("PB1 (%)", 0.0, 50.0, pengaturan.pajak * 100, 0.5, format="%.1f")
            batas = input_rupiah("Batas belanja besar (Rp)", key=f"st_batas_{pengaturan.batas_belanja}",
                                 wadah=b, awal=pengaturan.batas_belanja)
            st.markdown('<div class="kk-eyebrow" style="margin-top:.6rem">Diskon</div>', unsafe_allow_html=True)
            c, d, e = st.columns(3)
            member = c.number_input("Member (%)", 0.0, 50.0, pengaturan.diskon_member * 100, 1.0, format="%.0f")
            plus = d.number_input("Member ≥ batas (%)", 0.0, 50.0,
                                  pengaturan.diskon_member_plus * 100, 1.0, format="%.0f")
            umum = e.number_input("Umum ≥ batas (%)", 0.0, 50.0,
                                  pengaturan.diskon_umum * 100, 1.0, format="%.0f")
            st.caption("“≥ batas” berarti subtotal mencapai batas belanja besar. "
                       "“Umum” untuk pelanggan non-member.")
            if st.button("Simpan pajak & diskon", type="primary", width="stretch"):
                baru = Pengaturan.from_dict({
                    **pengaturan.to_dict(), "pajak": pajak / 100, "batas_belanja": int(batas),
                    "diskon_member": member / 100, "diskon_member_plus": plus / 100,
                    "diskon_umum": umum / 100,
                })
                simpan_pengaturan_valid(baru)
        with kanan, st.container(key="panel-aturan"):
            st.markdown(kepala_grafik("Aturan yang berlaku"), unsafe_allow_html=True)
            batas_rp = format_rupiah(pengaturan.batas_belanja)
            st.markdown(
                baris_harga("Pajak (PB1)", f"{pengaturan.pajak * 100:g}%")
                + baris_harga("Member", f"{pengaturan.diskon_member * 100:g}%")
                + baris_harga(f"Member, belanja ≥ {batas_rp}", f"{pengaturan.diskon_member_plus * 100:g}%")
                + baris_harga(f"Non-member, belanja ≥ {batas_rp}", f"{pengaturan.diskon_umum * 100:g}%"),
                unsafe_allow_html=True,
            )
            st.write("")
            if st.button("Kembalikan ke default", width="stretch"):
                simpan_pengaturan_valid(Pengaturan())

    with t3:
        transaksi, _ = muat_transaksi(_mtime(FILE_TRANSAKSI))
        jumlah_demo = sum(t["kode"].startswith(PREFIX_DEMO) for t in transaksi)
        kiri, kanan = st.columns(2, gap="large")
        with kiri, st.container(key="panel-backup"):
            st.markdown(kepala_grafik("Cadangkan data"), unsafe_allow_html=True)
            st.caption("Unduh salinan data untuk disimpan atau dipindahkan.")
            for path, label in ((FILE_MENU, "Menu (CSV)"), (FILE_TRANSAKSI, "Transaksi (CSV)"),
                                (FILE_PENGATURAN, "Pengaturan (JSON)")):
                if path.exists():
                    with open(path, "rb") as f:
                        st.download_button(f"Unduh {label}", f, file_name=path.name, width="stretch",
                                           key=f"unduh_{path.name}")
        with kanan, st.container(key="panel-reset"):
            st.markdown(kepala_grafik("Data demo & riwayat"), unsafe_allow_html=True)
            st.caption(f"{len(transaksi)} transaksi tersimpan, {jumlah_demo} di antaranya data demo.")
            if st.button("Muat ulang data demo 30 hari", width="stretch"):
                n = buat_data_demo()
                st.session_state.notif = f"{n} transaksi demo dibuat"
                st.rerun()
            konfirmasi = st.text_input("Ketik HAPUS untuk menghapus seluruh riwayat transaksi")
            if st.button("Hapus seluruh riwayat", width="stretch", disabled=konfirmasi != "HAPUS"):
                hapus_riwayat()
                st.session_state.notif = "Riwayat transaksi dihapus"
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
    case "Inventori":
        halaman_inventori()
    case "Pengaturan":
        halaman_pengaturan()
