# KopiKita: Aplikasi Kasir Kafe (Tugas Akhir PBO)

Aplikasi kasir kafe berbasis **Python + Streamlit** yang dibangun dengan paradigma
Pemrograman Berorientasi Objek.

| | |
|---|---|
| Mata kuliah | Pemrograman Berorientasi Objek |
| Dosen | Mirza Surisno, M.Kom |
| Mahasiswa | Mohammad Hafizh Ayatillah (24040700063) |
| Program studi | Teknik Informatika, Fakultas Teknik, Universitas Muhammadiyah Jakarta |

## Fitur
- **Beranda**: ringkasan pendapatan, transaksi, stok menipis, dan peta materi PBO.
- **Daftar Menu**: katalog kartu menu dengan pencarian, filter kategori, dan pengurutan.
- **Kasir**: keranjang, opsi porsi/ukuran, diskon member, PB1 10%, kembalian beserta rincian pecahan, struk yang bisa diunduh.
- **Riwayat Transaksi**: statistik dan menu terlaris, dibaca dari `data/transaksi.csv`.
- **Kelola Menu**: tambah menu baru, ubah harga dan stok (ditulis ke `data/menu.csv`).

## Struktur
```
app.py              # UI Streamlit & routing halaman
kasir/config.py     # konstanta & tipe data (Sesi 3)
kasir/models.py     # class Menu, Makanan, Minuman, ItemPesanan, Pesanan (Sesi 4, 5, 9)
kasir/utils.py      # fungsi bantu & I/O file CSV (Sesi 6, 10, 11, 12, 13)
kasir/ui.py         # CSS, komponen HTML, loading screen
data/menu.csv       # data menu (input)
data/transaksi.csv  # riwayat transaksi (output)
docs/               # laporan & screenshot
```

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
```
```bash
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Push repo ini ke GitHub.
2. Buka share.streamlit.io, pilih **Create app**, lalu pilih repo, branch, dan `app.py` sebagai main file.
3. Deploy.

> Catatan: filesystem Streamlit Cloud bersifat sementara. Perubahan pada `menu.csv` dan
> `transaksi.csv` akan kembali ke versi di GitHub setiap kali app di-reboot atau di-redeploy.
> Ini cukup untuk demo tugas. Untuk penggunaan nyata, data perlu dipindah ke database
> (mis. SQLite di volume persisten, Supabase, atau Google Sheets).
