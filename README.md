# KopiKita: Aplikasi Kasir Kafe (Tugas Akhir PBO)

Aplikasi kasir kafe berbasis **Python + Streamlit** yang dibangun dengan paradigma
Pemrograman Berorientasi Objek.

**Coba aplikasinya:** https://kopikita-pbo.streamlit.app/

| | |
|---|---|
| Mata kuliah | Pemrograman Berorientasi Objek |
| Dosen | Mirza Sutrisno, M.Kom |
| Mahasiswa | Mohammad Hafizh Ayatillah (24040700063) |
| Program studi | Teknik Informatika, Fakultas Teknik, Universitas Muhammadiyah Jakarta |

## Fitur
- **Beranda**: pendapatan 7 hari dan perbandingannya, grafik pendapatan 30 hari, jam ramai, metode pembayaran, menu terlaris, transaksi terbaru.
- **Daftar Menu**: katalog kartu menu dengan pencarian, filter kategori, dan pengurutan; klik kartu untuk membuka popup pesanan.
- **Kasir**: klik menu, pilih porsi/ukuran dan jumlah di popup, lalu atur keranjang, diskon member, PB1, uang cepat, kembalian dengan rincian pecahan, dan struk yang bisa diunduh.
- **Riwayat Transaksi**: filter periode/metode, pencarian pelanggan, statistik, tabel dengan halaman, unduh CSV.
- **Inventori**: tabel stok yang bisa diedit (stok, stok minimum, status dijual), restock cepat dan massal, tambah/edit/hapus menu.
- **Pengaturan**: profil toko, pajak dan aturan diskon (disimpan di `data/pengaturan.json`), cadangan data, data demo, hapus riwayat.

Data transaksi berawalan `DMO` adalah data demo 30 hari yang dibuat otomatis (`kasir/demo.py`).

## Struktur
```
app.py              # UI Streamlit & routing halaman
kasir/config.py     # konstanta & tipe data (Sesi 3)
kasir/models.py     # class Menu, Makanan, Minuman, Pengaturan, ItemPesanan, Pesanan (Sesi 4, 5, 9)
kasir/utils.py      # fungsi bantu & I/O file CSV (Sesi 6, 10, 11, 12, 13)
kasir/ui.py         # CSS, komponen HTML, loading screen
kasir/grafik.py     # grafik penjualan (Altair)
kasir/demo.py       # pembuat data transaksi demo
data/menu.csv       # data menu (input)
data/transaksi.csv  # riwayat transaksi (output)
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
