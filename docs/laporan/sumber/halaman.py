import json, re, sys, subprocess
pdf, entri_f, out = sys.argv[1:4]
pages = subprocess.run(["pdftotext", "-layout", pdf, "-"], capture_output=True, text=True).stdout.split("\f")
norm = lambda s: re.sub(r"\s+", " ", s).strip()
P = [norm(p) for p in pages]
E = json.load(open(entri_f))
first = lambda p: norm(pages[p].strip().split("\n")[0]) if pages[p].strip() else ""
idx_tabel = next(i for i in range(len(pages)) if first(i).startswith("DAFTAR TABEL"))
# daftar tabel bisa > 1 halaman: body mulai di halaman yang diawali "BAB I"
body = next(i for i in range(idx_tabel, len(pages)) if first(i).startswith("BAB I PENDAHULUAN"))
roman = ["i","ii","iii","iv","v","vi","vii","viii","ix","x","xi","xii"]
hasil, hilang = {}, []
for d in E["depan"]:
    i = next(i for i in range(1, body) if first(i).startswith(d))
    hasil[d] = roman[i - 1]
def cari(kunci):
    for i in range(body, len(pages)):
        if kunci in P[i]: return i - body + 1
    hilang.append(kunci)
for t in E["isi"]:
    hasil[t] = cari(t)
for lab, jud in E["gambar"] + E["tabel"]:
    hasil[lab] = cari(f"{lab} {norm(jud)[:22]}")
json.dump(hasil, open(out, "w"), indent=1)
print("body mulai hal pdf", body + 1, "| hilang:", hilang)
