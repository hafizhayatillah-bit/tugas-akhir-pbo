"""
config.py
=========
Konfigurasi global aplikasi Kasir KopiKita.

[Sesi 3 - Komentar, Identifier, Tipe Data]
- Komentar satu baris ditulis dengan tanda pagar (#).
- Komentar multi-baris / dokumentasi ditulis dengan docstring (tiga tanda kutip).
- Identifier konstanta ditulis HURUF_KAPITAL (konvensi PEP 8).
- Setiap konstanta diberi type hint agar tipe datanya terlihat jelas.
"""

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# ---------------------------------------------------------------------------
# Tipe data str (string / teks)
# ---------------------------------------------------------------------------
NAMA_TOKO: str = "KopiKita"
ALAMAT_TOKO: str = "Cempaka Putih, Jakarta Pusat"
MATA_UANG: str = "Rp"

# ---------------------------------------------------------------------------
# Tipe data float (bilangan pecahan)
# ---------------------------------------------------------------------------
PAJAK_RESTORAN: float = 0.10        # PB1 10%
DISKON_MEMBER: float = 0.10         # diskon member 10%
DISKON_MEMBER_PLUS: float = 0.15    # member dengan belanja besar 15%
DISKON_UMUM: float = 0.05           # non-member dengan belanja besar 5%

# ---------------------------------------------------------------------------
# Tipe data int (bilangan bulat)
# ---------------------------------------------------------------------------
BATAS_BELANJA_BESAR: int = 150_000  # ambang belanja untuk diskon tambahan
MAKS_JUMLAH_PER_ITEM: int = 20
STOK_MENIPIS: int = 10

# ---------------------------------------------------------------------------
# Tipe data bool (True / False)
# ---------------------------------------------------------------------------
TOKO_BUKA: bool = True

# ---------------------------------------------------------------------------
# Tipe data tuple (array yang tidak bisa diubah / immutable)
# Pecahan uang rupiah dari terbesar ke terkecil, dipakai menghitung kembalian.
# ---------------------------------------------------------------------------
PECAHAN_UANG: tuple = (100_000, 50_000, 20_000, 10_000, 5_000,
                       2_000, 1_000, 500, 200, 100)

# ---------------------------------------------------------------------------
# Tipe data list (array yang bisa diubah / mutable)
# ---------------------------------------------------------------------------
KATEGORI_MENU: list = ["Makanan", "Minuman"]
METODE_PEMBAYARAN: list = ["Tunai", "QRIS", "Kartu Debit"]

# ---------------------------------------------------------------------------
# Tipe data dict (pasangan key: value)
# Biaya tambahan per opsi, dipakai oleh class turunan (inheritance).
# ---------------------------------------------------------------------------
OPSI_PORSI: dict = {"Normal": 0, "Jumbo": 8_000}
OPSI_UKURAN: dict = {"Regular": 0, "Large": 5_000}

# ---------------------------------------------------------------------------
# Lokasi file data (Input/Output file)
# ---------------------------------------------------------------------------
BASE_DIR: Path = Path(__file__).resolve().parent.parent
FILE_MENU: Path = BASE_DIR / "data" / "menu.csv"
FILE_TRANSAKSI: Path = BASE_DIR / "data" / "transaksi.csv"
FILE_PENGATURAN: Path = BASE_DIR / "data" / "pengaturan.json"

# ---------------------------------------------------------------------------
# Zona waktu: server (mis. Streamlit Cloud) berjalan dalam UTC, sedangkan
# kafe beroperasi dalam WIB. Semua waktu transaksi memakai fungsi ini.
# ---------------------------------------------------------------------------
ZONA_WAKTU: ZoneInfo = ZoneInfo("Asia/Jakarta")


def waktu_sekarang() -> datetime:
    """Waktu WIB saat ini (tanpa info zona agar mudah diformat & dibandingkan)."""
    return datetime.now(ZONA_WAKTU).replace(tzinfo=None)
