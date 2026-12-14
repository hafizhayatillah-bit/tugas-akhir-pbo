# Naskah Jurnal (Nexural Intelligence)

- `Jurnal_Nexural_KopiKita_Mohammad_Hafizh_Ayatillah.docx`: naskah bahasa Inggris dalam template Nexural (11 halaman).
- `...pdf`: hasil render untuk pratinjau.
- `references.bib` / `references.ris`: 26 referensi (gaya IEEE), siap diimpor ke Mendeley.
- `gambar/`: diagram & grafik yang dibuat untuk jurnal (screenshot memakai `docs/laporan/gambar/`).
- `sumber/eksperimen/`: skrip pengujian property-based, benchmark skalabilitas, dan uji pembulatan, beserta hasilnya (`results.json`).

Menjalankan ulang eksperimen (dari root repo):
```bash
python3 docs/jurnal/sumber/eksperimen/run_exp.py .
```
```bash
python3 docs/jurnal/sumber/eksperimen/tie.py .
```
