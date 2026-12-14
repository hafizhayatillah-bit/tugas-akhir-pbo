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
    waktu_sekarang,
    ALAMAT_TOKO,
    BATAS_BELANJA_BESAR,
    DISKON_MEMBER,
    DISKON_MEMBER_PLUS,
    DISKON_UMUM,
    NAMA_TOKO,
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

    def __init__(self, kode: str, nama: str, harga: int, stok: int,
                 stok_minimum: int = STOK_MENIPIS, aktif: bool = True) -> None:
        """Constructor: dipanggil otomatis saat object dibuat."""
        # Atribut instance (milik masing-masing object)
        self.kode = kode
        self.nama = nama
        self.__harga = 0          # atribut private (enkapsulasi), diawali __
        self.harga = harga        # lewat setter supaya tervalidasi
        self.stok = stok
        self.stok_minimum = stok_minimum    # batas peringatan restock per menu
        self.aktif = aktif                  # False = tidak dijual di kasir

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
        return 0 < self.stok and self.stok <= self.stok_minimum

    def status_stok(self) -> str:
        """[Sesi 9] Percabangan menentukan status persediaan."""
        if not self.aktif:
            return "Nonaktif"
        elif self.stok == 0:
            return "Habis"
        elif self.stok_menipis():
            return "Menipis"
        return "Aman"

    def kurangi_stok(self, jumlah: int) -> None:
        if not self.tersedia(jumlah):
            raise ValueError(f"Stok {self.nama} tidak cukup")
        self.stok -= jumlah       # operator penugasan majemuk

    def tambah_stok(self, jumlah: int) -> None:
        if jumlah <= 0:
            raise ValueError("Jumlah restock harus lebih dari 0")
        self.stok += jumlah

    def nilai_persediaan(self) -> int:
        return self.harga * self.stok

    def to_dict(self) -> dict:
        """Mengubah object menjadi dict, untuk disimpan ke file CSV."""
        return {
            "kode": self.kode,
            "kategori": self.kategori(),
            "nama": self.nama,
            "harga": self.harga,
            "stok": self.stok,
            "atribut": self.atribut_mentah(),
            "stok_minimum": self.stok_minimum,
            "aktif": "ya" if self.aktif else "tidak",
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
                 pedas: bool = False, **kwargs) -> None:
        super().__init__(kode, nama, harga, stok, **kwargs)   # constructor induk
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
                 dingin: bool = True, **kwargs) -> None:
        super().__init__(kode, nama, harga, stok, **kwargs)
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
# [Sesi 4] Pengaturan toko (bisa diubah dari halaman Pengaturan)
# ===========================================================================
class Pengaturan:
    """Setelan toko: profil, pajak, dan aturan diskon."""

    def __init__(self, nama_toko: str = NAMA_TOKO, alamat: str = ALAMAT_TOKO,
                 pajak: float = PAJAK_RESTORAN, diskon_member: float = DISKON_MEMBER,
                 diskon_member_plus: float = DISKON_MEMBER_PLUS,
                 diskon_umum: float = DISKON_UMUM,
                 batas_belanja: int = BATAS_BELANJA_BESAR) -> None:
        self.nama_toko = nama_toko
        self.alamat = alamat
        self.pajak = pajak
        self.diskon_member = diskon_member
        self.diskon_member_plus = diskon_member_plus
        self.diskon_umum = diskon_umum
        self.batas_belanja = batas_belanja

    def validasi(self) -> list:
        """Mengembalikan list pesan kesalahan (kosong = valid)."""
        salah: list = []
        for label, nilai in (("Pajak", self.pajak), ("Diskon member", self.diskon_member),
                             ("Diskon member plus", self.diskon_member_plus),
                             ("Diskon umum", self.diskon_umum)):
            if not 0 <= nilai <= 0.5:
                salah.append(f"{label} harus di antara 0% dan 50%.")
        if self.diskon_member_plus < self.diskon_member:
            salah.append("Diskon member plus tidak boleh lebih kecil dari diskon member.")
        if self.batas_belanja <= 0:
            salah.append("Batas belanja harus lebih dari 0.")
        if not self.nama_toko.strip():
            salah.append("Nama toko wajib diisi.")
        return salah

    def to_dict(self) -> dict:
        return dict(vars(self))

    @classmethod
    def from_dict(cls, data: dict) -> "Pengaturan":
        """Membuat object dari dict; key yang tidak dikenal diabaikan."""
        bawaan = cls().to_dict()
        return cls(**{k: data.get(k, v) for k, v in bawaan.items()})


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
                 member: bool = False, pengaturan: Pengaturan | None = None) -> None:
        self.nama_pelanggan = nama_pelanggan
        self.member = member
        self.atur = pengaturan or Pengaturan()        # aturan pajak & diskon
        self.items: list[ItemPesanan] = []          # [Sesi 11] array/list
        self.waktu = waktu_sekarang()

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

    def ubah_jumlah(self, index: int, selisih: int) -> None:
        """Tambah/kurangi jumlah item; item dihapus bila jumlahnya menjadi 0."""
        if not 0 <= index < len(self.items):
            return
        item = self.items[index]
        if selisih > 0 and self.jumlah_menu(item.menu.kode) + selisih > item.menu.stok:
            raise ValueError(f"Stok {item.menu.nama} hanya {item.menu.stok}")
        item.jumlah += selisih
        if item.jumlah <= 0:
            self.hapus_item(index)

    def jumlah_menu(self, kode: str) -> int:
        """Total porsi satu menu di keranjang (semua opsi digabung)."""
        return sum(i.jumlah for i in self.items if i.menu.kode == kode)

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
        belanja_besar = subtotal >= self.atur.batas_belanja
        if self.member and belanja_besar:
            return self.atur.diskon_member_plus
        elif self.member:
            return self.atur.diskon_member
        elif belanja_besar:
            return self.atur.diskon_umum
        else:
            return 0.0

    def keterangan_diskon(self) -> str:
        batas = f"≥ Rp{self.atur.batas_belanja // 1000}rb"
        belanja_besar = self.subtotal() >= self.atur.batas_belanja
        if self.persen_diskon() == 0:
            return "Tidak ada diskon"
        elif self.member and belanja_besar:
            return f"Member + belanja {batas}"
        elif self.member:
            return "Diskon member"
        return f"Belanja {batas}"

    @staticmethod
    def bulatkan_ratusan(nilai: float) -> int:
        """Dibulatkan ke Rp100 terdekat agar kembalian selalu bisa dipecah."""
        return int(round(nilai / 100) * 100)

    def nilai_diskon(self) -> int:
        return self.bulatkan_ratusan(self.subtotal() * self.persen_diskon())

    def nilai_pajak(self) -> int:
        dasar_pajak = self.subtotal() - self.nilai_diskon()
        return self.bulatkan_ratusan(dasar_pajak * self.atur.pajak)

    def total(self) -> int:
        return self.subtotal() - self.nilai_diskon() + self.nilai_pajak()

    def kosong(self) -> bool:
        return len(self.items) == 0
