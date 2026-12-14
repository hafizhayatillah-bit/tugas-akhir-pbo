"""
utils.py
========
Kumpulan fungsi bantu dan fungsi Input/Output file.

[Sesi 12 - Fungsi]
    Fungsi dengan parameter, parameter default, nilai kembalian (return),
    fungsi yang mengembalikan beberapa nilai, dan lambda.

[Sesi 13 - Input/Output]
    Membaca file CSV (input) menjadi object, serta menulis transaksi
    dan struk ke file (output) memakai open(), modul csv, mode 'r'/'w'/'a'.
"""

import csv
from datetime import datetime
from pathlib import Path

from kasir.config import (
    ALAMAT_TOKO,
    FILE_MENU,
    FILE_TRANSAKSI,
    NAMA_TOKO,
    PAJAK_RESTORAN,
    PECAHAN_UANG,
)
from kasir.models import Makanan, Menu, Minuman, Pesanan


# ===========================================================================
# [Sesi 12] Fungsi bantu
# ===========================================================================
def format_rupiah(angka: float, dengan_simbol: bool = True) -> str:
    """Mengubah 25000 -> 'Rp25.000'. Parameter kedua punya nilai default."""
    tanda = "-" if angka < 0 else ""             # operator perbandingan
    teks = f"{abs(int(angka)):,}".replace(",", ".")
    return f"{tanda}Rp{teks}" if dengan_simbol else f"{tanda}{teks}"


def hitung_kembalian(total: int, dibayar: int) -> tuple[int, dict]:
    """
    Menghitung kembalian sekaligus rincian pecahan uangnya.
    Fungsi ini mengembalikan DUA nilai sekaligus (tuple).

    [Sesi 6]  operator  -, //, %, >
    [Sesi 10] looping   for
    """
    kembalian = dibayar - total
    sisa = kembalian
    rincian: dict = {}

    for pecahan in PECAHAN_UANG:             # for: iterasi tiap pecahan
        lembar = sisa // pecahan             # pembagian bulat
        if lembar > 0:
            rincian[pecahan] = lembar
            sisa = sisa % pecahan            # modulus: sisa pembagian
    return kembalian, rincian


def buat_kode_menu(daftar: list, kategori: str) -> str:
    """
    Membuat kode menu unik, mis. MKN06.
    [Sesi 10] while: nomor terus dinaikkan selama kodenya sudah dipakai.
    """
    prefix = "MKN" if kategori == "Makanan" else "MNM"
    kode_terpakai = {m.kode for m in daftar}           # set
    nomor = 1
    kode = f"{prefix}{nomor:02d}"
    while kode in kode_terpakai:                       # operator keanggotaan 'in'
        nomor += 1
        kode = f"{prefix}{nomor:02d}"
    return kode


# [Sesi 11] list nama bulan; index 0 = Januari
NAMA_BULAN: list = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
                    "Agustus", "September", "Oktober", "November", "Desember"]


def format_tanggal(waktu: datetime) -> str:
    """datetime -> '14 Desember 2026' (akses elemen array dengan index)."""
    return f"{waktu.day} {NAMA_BULAN[waktu.month - 1]} {waktu.year}"


def buat_kode_transaksi(waktu: datetime) -> str:
    return "TRX" + waktu.strftime("%Y%m%d%H%M%S")


def cari_menu(daftar: list, kata_kunci: str) -> list:
    """Filter list menu berdasarkan nama (list comprehension)."""
    kata_kunci = kata_kunci.strip().lower()
    if not kata_kunci:
        return daftar
    return [m for m in daftar if kata_kunci in m.nama.lower()]


def urutkan_menu(daftar: list, berdasarkan: str) -> list:
    """Mengurutkan menu memakai fungsi lambda sebagai key."""
    if berdasarkan == "Harga termurah":
        return sorted(daftar, key=lambda m: m.harga)
    elif berdasarkan == "Harga termahal":
        return sorted(daftar, key=lambda m: m.harga, reverse=True)
    elif berdasarkan == "Nama A-Z":
        return sorted(daftar, key=lambda m: m.nama)
    return daftar


# ===========================================================================
# [Sesi 13] INPUT: membaca file CSV menjadi list of object
# ===========================================================================
def buat_object_menu(baris: dict) -> Menu:
    """Factory: memilih class anak sesuai kolom 'kategori'."""
    kode = baris["kode"]
    nama = baris["nama"]
    harga = int(baris["harga"])            # konversi tipe str -> int
    stok = int(baris["stok"])
    atribut = baris.get("atribut", "")

    if baris["kategori"] == "Makanan":
        return Makanan(kode, nama, harga, stok, pedas=(atribut == "pedas"))
    elif baris["kategori"] == "Minuman":
        return Minuman(kode, nama, harga, stok, dingin=(atribut == "dingin"))
    else:
        return Menu(kode, nama, harga, stok)


def baca_menu(path: Path = FILE_MENU) -> list:
    daftar_menu: list = []
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        pembaca = csv.DictReader(f)
        for baris in pembaca:
            daftar_menu.append(buat_object_menu(baris))
    return daftar_menu


# ===========================================================================
# [Sesi 13] OUTPUT: menulis file CSV
# ===========================================================================
def simpan_menu(daftar_menu: list, path: Path = FILE_MENU) -> None:
    """Menimpa (mode 'w') file menu dengan data terbaru."""
    kolom = ["kode", "kategori", "nama", "harga", "stok", "atribut"]
    with open(path, mode="w", encoding="utf-8", newline="") as f:
        penulis = csv.DictWriter(f, fieldnames=kolom)
        penulis.writeheader()
        for menu in daftar_menu:
            penulis.writerow(menu.to_dict())


KOLOM_TRANSAKSI = ["kode", "waktu", "pelanggan", "member", "metode",
                   "jumlah_barang", "item", "subtotal", "diskon", "pajak",
                   "total"]


def simpan_transaksi(pesanan: Pesanan, metode: str,
                     path: Path = FILE_TRANSAKSI) -> str:
    """Menambahkan (mode 'a' / append) satu baris transaksi ke CSV."""
    file_baru = not path.exists()
    kode = buat_kode_transaksi(pesanan.waktu)
    ringkasan_item = "; ".join(
        f"{i.menu.nama} ({i.opsi}) x{i.jumlah}" for i in pesanan.items
    )
    with open(path, mode="a", encoding="utf-8", newline="") as f:
        penulis = csv.DictWriter(f, fieldnames=KOLOM_TRANSAKSI)
        if file_baru:
            penulis.writeheader()
        penulis.writerow({
            "kode": kode,
            "waktu": pesanan.waktu.strftime("%Y-%m-%d %H:%M:%S"),
            "pelanggan": pesanan.nama_pelanggan,
            "member": "Ya" if pesanan.member else "Tidak",
            "metode": metode,
            "jumlah_barang": pesanan.jumlah_barang(),
            "item": ringkasan_item,
            "subtotal": pesanan.subtotal(),
            "diskon": pesanan.nilai_diskon(),
            "pajak": pesanan.nilai_pajak(),
            "total": pesanan.total(),
        })
    return kode


def baca_transaksi(path: Path = FILE_TRANSAKSI) -> list:
    if not path.exists():
        return []
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def hitung_statistik(transaksi: list) -> dict:
    """Agregasi riwayat transaksi dengan looping dan dict."""
    total_pendapatan = 0
    total_barang = 0
    terjual: dict = {}

    for trx in transaksi:
        total_pendapatan += int(trx["total"])
        total_barang += int(trx["jumlah_barang"])
        for potongan in trx["item"].split("; "):        # nested loop
            nama, _, jumlah = potongan.rpartition(" x")
            nama = nama.rsplit(" (", 1)[0]
            terjual[nama] = terjual.get(nama, 0) + int(jumlah or 0)

    jumlah_trx = len(transaksi)
    rata_rata = total_pendapatan / jumlah_trx if jumlah_trx > 0 else 0
    terlaris = sorted(terjual.items(), key=lambda x: x[1], reverse=True)
    return {
        "jumlah_transaksi": jumlah_trx,
        "total_pendapatan": total_pendapatan,
        "total_barang": total_barang,
        "rata_rata": rata_rata,
        "terlaris": terlaris,
    }


def buat_struk(pesanan: Pesanan, kode: str, metode: str, dibayar: int) -> str:
    """Menyusun struk belanja berbentuk teks (untuk diunduh sebagai .txt)."""
    lebar = 42
    garis = "-" * lebar                               # operator * pada string
    baris: list = [
        NAMA_TOKO.upper().center(lebar),
        ALAMAT_TOKO[:lebar].center(lebar),
        garis,
        f"No   : {kode}",
        f"Waktu: {pesanan.waktu:%d-%m-%Y %H:%M}",
        f"Nama : {pesanan.nama_pelanggan}",
        garis,
    ]
    for no, item in enumerate(pesanan.items, start=1):
        baris.append(f"{no}. {item.menu.nama} ({item.opsi})")
        kiri = f"   {item.jumlah} x {format_rupiah(item.harga_satuan, False)}"
        kanan = format_rupiah(item.subtotal, False)
        baris.append(kiri + kanan.rjust(lebar - len(kiri)))
    baris.append(garis)

    def baris_kanan(label: str, nilai: int) -> str:   # fungsi di dalam fungsi
        return label + format_rupiah(nilai).rjust(lebar - len(label))

    baris.append(baris_kanan("Subtotal", pesanan.subtotal()))
    if pesanan.nilai_diskon() > 0:
        baris.append(baris_kanan("Diskon", -pesanan.nilai_diskon()))
    baris.append(baris_kanan(f"PB1 {PAJAK_RESTORAN:.0%}", pesanan.nilai_pajak()))
    baris.append(baris_kanan("TOTAL", pesanan.total()))
    baris.append(baris_kanan(f"Bayar ({metode})", dibayar))
    if metode == "Tunai":
        baris.append(baris_kanan("Kembali", dibayar - pesanan.total()))
    baris += [garis, "Terima kasih, sampai jumpa lagi!".center(lebar)]
    return "\n".join(baris)
