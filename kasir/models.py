"""
models.py
=========
Berisi seluruh class (cetak biru objek) yang dipakai aplikasi.

[Sesi 4 - Class & Object]
    Menu, ItemPesanan, dan Pesanan adalah class. Setiap menu di file CSV
    dibuat menjadi object (instance) dari class tersebut.

[Sesi 5 - Pewarisan Sifat Objek (Inheritance)]
    Makanan dan Minuman mewarisi (extends) class Menu. Keduanya memakai
    atribut & method milik Menu, lalu menambah atribut sendiri dan
    meng-override (menimpa) method tertentu -> polimorfisme.
"""

from datetime import datetime

from kasir.config import (
    BATAS_BELANJA_BESAR,
    DISKON_MEMBER,
    DISKON_MEMBER_PLUS,
    DISKON_UMUM,
    OPSI_PORSI,
    OPSI_UKURAN,
    PAJAK_RESTORAN,
    STOK_MENIPIS,
)


# ===========================================================================
# [Sesi 4] CLASS INDUK (Parent / Superclass)
# ===========================================================================
class Menu:
    """Class induk yang merepresentasikan satu menu di kafe."""

    # Atribut class (dimiliki bersama oleh semua object, bukan per object)
    MATA_UANG: str = "Rp"

    def __init__(self, kode: str, nama: str, harga: int, stok: int) -> None:
        """Constructor: dipanggil otomatis saat object dibuat."""
        # Atribut instance (milik masing-masing object)
        self.kode = kode
        self.nama = nama
        self.__harga = 0          # atribut private (enkapsulasi), diawali __
        self.harga = harga        # lewat setter supaya tervalidasi
        self.stok = stok

    # ----- Getter & Setter (enkapsulasi) ------------------------------------
    @property
    def harga(self) -> int:
        """Getter: membaca nilai atribut private __harga."""
        return self.__harga

    @harga.setter
    def harga(self, nilai: int) -> None:
        """Setter: harga wajib bilangan positif."""
        if nilai <= 0:
            raise ValueError("Harga harus lebih dari 0")
        self.__harga = int(nilai)

    # ----- Method yang akan di-override oleh class anak ---------------------
    def kategori(self) -> str:
        return "Umum"

    def daftar_opsi(self) -> dict:
        """Opsi tambahan (porsi/ukuran). Class induk tidak punya opsi."""
        return {"Standar": 0}

    def label_atribut(self) -> str:
        return "-"

    def ikon(self) -> str:
        return "umum"

    # ----- Method umum (diwarisi apa adanya oleh class anak) ----------------
    def harga_satuan(self, opsi: str) -> int:
        """Harga dasar + biaya tambahan opsi yang dipilih."""
        biaya_tambahan = self.daftar_opsi().get(opsi, 0)
        return self.harga + biaya_tambahan

    def tersedia(self, jumlah: int = 1) -> bool:
        # Operator perbandingan >= menghasilkan bool
        return self.stok >= jumlah

    def stok_menipis(self) -> bool:
        # Operator logika 'and'
        return 0 < self.stok and self.stok <= STOK_MENIPIS

    def kurangi_stok(self, jumlah: int) -> None:
        if not self.tersedia(jumlah):
            raise ValueError(f"Stok {self.nama} tidak cukup")
        self.stok -= jumlah       # operator penugasan majemuk

    def to_dict(self) -> dict:
        """Mengubah object menjadi dict, untuk disimpan ke file CSV."""
        return {
            "kode": self.kode,
            "kategori": self.kategori(),
            "nama": self.nama,
            "harga": self.harga,
            "stok": self.stok,
            "atribut": self.atribut_mentah(),
        }

    def atribut_mentah(self) -> str:
        return ""

    def __str__(self) -> str:
        """Representasi teks object, dipanggil oleh print() / str()."""
        return f"[{self.kode}] {self.nama} - {Menu.MATA_UANG}{self.harga:,}"


# ===========================================================================
# [Sesi 5] CLASS ANAK (Child / Subclass) - INHERITANCE
# ===========================================================================
class Makanan(Menu):
    """Makanan mewarisi Menu dan menambah atribut 'pedas'."""

    def __init__(self, kode: str, nama: str, harga: int, stok: int,
                 pedas: bool = False) -> None:
        super().__init__(kode, nama, harga, stok)   # panggil constructor induk
        self.pedas = pedas                          # atribut khusus Makanan

    # Override method milik class induk
    def kategori(self) -> str:
        return "Makanan"

    def daftar_opsi(self) -> dict:
        return OPSI_PORSI

    def label_atribut(self) -> str:
        return "Pedas" if self.pedas else "Tidak pedas"

    def ikon(self) -> str:
        return "makanan"

    def atribut_mentah(self) -> str:
        return "pedas" if self.pedas else "tidak_pedas"


class Minuman(Menu):
    """Minuman mewarisi Menu dan menambah atribut 'dingin'."""

    def __init__(self, kode: str, nama: str, harga: int, stok: int,
                 dingin: bool = True) -> None:
        super().__init__(kode, nama, harga, stok)
        self.dingin = dingin                        # atribut khusus Minuman

    def kategori(self) -> str:
        return "Minuman"

    def daftar_opsi(self) -> dict:
        return OPSI_UKURAN

    def label_atribut(self) -> str:
        return "Dingin" if self.dingin else "Panas"

    def ikon(self) -> str:
        return "minuman"

    def atribut_mentah(self) -> str:
        return "dingin" if self.dingin else "panas"


# ===========================================================================
# [Sesi 4] Class pendukung transaksi
# ===========================================================================
class ItemPesanan:
    """Satu baris di keranjang: menu apa, opsi apa, berapa banyak."""

    def __init__(self, menu: Menu, jumlah: int, opsi: str) -> None:
        self.menu = menu
        self.jumlah = jumlah
        self.opsi = opsi

    @property
    def harga_satuan(self) -> int:
        # Polimorfisme: harga_satuan() memakai daftar_opsi() milik
        # Makanan atau Minuman, tergantung jenis object-nya.
        return self.menu.harga_satuan(self.opsi)

    @property
    def subtotal(self) -> int:
        return self.harga_satuan * self.jumlah      # operator aritmatika *


class Pesanan:
    """Keranjang belanja + logika diskon, pajak, dan total."""

    def __init__(self, nama_pelanggan: str = "Pelanggan",
                 member: bool = False) -> None:
        self.nama_pelanggan = nama_pelanggan
        self.member = member
        self.items: list[ItemPesanan] = []          # [Sesi 11] array/list
        self.waktu = datetime.now()

    # ----- Manipulasi array items ------------------------------------------
    def tambah_item(self, menu: Menu, jumlah: int, opsi: str) -> None:
        """Jika menu + opsi sudah ada, jumlahnya ditambah; jika belum, append."""
        for item in self.items:                     # [Sesi 10] looping
            if item.menu.kode == menu.kode and item.opsi == opsi:
                item.jumlah += jumlah
                return
        self.items.append(ItemPesanan(menu, jumlah, opsi))

    def hapus_item(self, index: int) -> None:
        if 0 <= index < len(self.items):
            self.items.pop(index)

    def kosongkan(self) -> None:
        self.items.clear()

    def jumlah_barang(self) -> int:
        return sum(item.jumlah for item in self.items)

    # ----- Perhitungan (operator + percabangan) ----------------------------
    def subtotal(self) -> int:
        total = 0
        for item in self.items:
            total += item.subtotal
        return total

    def persen_diskon(self) -> float:
        """[Sesi 9] Percabangan if - elif - else untuk aturan diskon."""
        subtotal = self.subtotal()
        if self.member and subtotal >= BATAS_BELANJA_BESAR:
            return DISKON_MEMBER_PLUS
        elif self.member:
            return DISKON_MEMBER
        elif subtotal >= BATAS_BELANJA_BESAR:
            return DISKON_UMUM
        else:
            return 0.0

    def keterangan_diskon(self) -> str:
        persen = self.persen_diskon()
        if persen == DISKON_MEMBER_PLUS:
            return "Member + belanja ≥ Rp150rb"
        elif persen == DISKON_MEMBER:
            return "Diskon member"
        elif persen == DISKON_UMUM:
            return "Belanja ≥ Rp150rb"
        return "Tidak ada diskon"

    @staticmethod
    def bulatkan_ratusan(nilai: float) -> int:
        """Dibulatkan ke Rp100 terdekat agar kembalian selalu bisa dipecah."""
        return int(round(nilai / 100) * 100)

    def nilai_diskon(self) -> int:
        return self.bulatkan_ratusan(self.subtotal() * self.persen_diskon())

    def nilai_pajak(self) -> int:
        dasar_pajak = self.subtotal() - self.nilai_diskon()
        return self.bulatkan_ratusan(dasar_pajak * PAJAK_RESTORAN)

    def total(self) -> int:
        return self.subtotal() - self.nilai_diskon() + self.nilai_pajak()

    def kosong(self) -> bool:
        return len(self.items) == 0
