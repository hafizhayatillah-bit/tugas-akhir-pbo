"""
demo.py
=======
Pembuat data transaksi contoh (dummy) untuk 30 hari terakhir, supaya grafik
di Beranda langsung terisi.

- Transaksi contoh memakai kode berawalan "DMO"; transaksi asli "TRX".
- Membuat ulang data contoh hanya mengganti baris DMO; transaksi asli tetap.
- Aplikasi memanggil perbarui_jika_basi() saat dibuka, sehingga data contoh
  selalu mengikuti tanggal hari ini walaupun di-deploy berminggu-minggu kemudian.

Jalankan manual:  python -m kasir.demo
"""

import random
from datetime import timedelta

from kasir.config import FILE_TRANSAKSI, waktu_sekarang
from kasir.models import Pesanan
from kasir.utils import (
    baca_menu,
    baca_pengaturan,
    baca_transaksi,
    ke_baris_transaksi,
    tulis_semua_transaksi,
)

PREFIX_DEMO: str = "DMO"
NAMA_PELANGGAN: tuple = (
    "Raka", "Salsa", "Dimas", "Nabila", "Fajar", "Aulia", "Bima", "Citra", "Yoga",
    "Laras", "Rizky", "Putri", "Adit", "Nadia", "Farhan", "Intan", "Gilang", "Tiara",
)
# Bobot jam kunjungan: ramai saat sarapan, makan siang, dan sore
BOBOT_JAM: dict = {7: 3, 8: 6, 9: 5, 10: 3, 11: 4, 12: 7, 13: 6, 14: 3,
                   15: 5, 16: 7, 17: 6, 18: 4, 19: 4, 20: 3, 21: 2}
BOBOT_METODE: dict = {"QRIS": 5, "Tunai": 3, "Kartu Debit": 2}


def _baris_demo(hari: int, seed: int) -> list:
    acak = random.Random(seed)
    menu = [m for m in baca_menu() if m.aktif]
    atur = baca_pengaturan()
    sekarang = waktu_sekarang().replace(second=0, microsecond=0)
    hasil: list = []

    for mundur in range(hari - 1, -1, -1):
        tanggal = sekarang - timedelta(days=mundur)
        akhir_pekan = tanggal.weekday() >= 5
        tren = 1 + (hari - mundur) / hari * 0.35          # penjualan naik perlahan
        banyak = int(acak.randint(7, 13) * tren * (1.3 if akhir_pekan else 1))
        jam_list = acak.choices(list(BOBOT_JAM), weights=list(BOBOT_JAM.values()), k=banyak)

        for urut, jam in enumerate(sorted(jam_list)):
            waktu = tanggal.replace(hour=jam, minute=acak.randint(0, 59))
            if waktu > sekarang:                          # tidak ada transaksi masa depan
                continue
            pesanan = Pesanan(acak.choice(NAMA_PELANGGAN),
                              member=acak.random() < 0.35, pengaturan=atur)
            pesanan.waktu = waktu
            for m in acak.sample(menu, k=acak.choice((1, 1, 2, 2, 3, 4))):
                pesanan.tambah_item(m, acak.choice((1, 1, 1, 2, 2, 3)),
                                    acak.choice(list(m.daftar_opsi())))
            metode = acak.choices(list(BOBOT_METODE), weights=list(BOBOT_METODE.values()))[0]
            kode = f"{PREFIX_DEMO}{waktu:%Y%m%d%H%M}{urut:02d}"
            hasil.append(ke_baris_transaksi(pesanan, metode, kode))
    return hasil


def buat_data_demo(hari: int = 30, seed: int = 24) -> int:
    """Ganti seluruh transaksi contoh; transaksi asli dipertahankan."""
    asli = [t for t in baca_transaksi() if not t["kode"].startswith(PREFIX_DEMO)]
    demo = _baris_demo(hari, seed)
    semua = sorted(demo + asli, key=lambda t: t["waktu"])
    tulis_semua_transaksi(semua)
    return len(demo)


def perbarui_jika_basi() -> bool:
    """Buat ulang data contoh bila transaksi contoh terbaru bukan dari hari ini/kemarin."""
    demo = [t for t in baca_transaksi() if t["kode"].startswith(PREFIX_DEMO)]
    if not demo:
        return False                                  # data contoh sudah dihapus pengguna
    terbaru = max(t["waktu"] for t in demo)[:10]
    kemarin = (waktu_sekarang() - timedelta(days=1)).strftime("%Y-%m-%d")
    if terbaru >= kemarin:
        return False
    buat_data_demo()
    return True


if __name__ == "__main__":
    print(f"{buat_data_demo()} transaksi contoh dibuat di {FILE_TRANSAKSI}")
