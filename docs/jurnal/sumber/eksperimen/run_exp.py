"""Functional, property-based and scalability experiments on KopiKita core."""
import sys, time, random, statistics, json, tempfile, shutil, platform
from pathlib import Path
REPO = Path(sys.argv[1]); sys.path.insert(0, str(REPO))
from kasir.models import Menu, Makanan, Minuman, Pesanan, Pengaturan
from kasir import utils as U
from kasir.config import PECAHAN_UANG

out = {}
menus = U.baca_menu(REPO / "data/menu.csv")
M = {m.nama: m for m in menus}

# ---------- black-box scenarios 1-11 ----------
res = []
def chk(name, cond, detail): res.append((name, bool(cond), detail))
p = Pesanan("A", member=True)
p.tambah_item(M["Nasi Goreng Spesial"], 2, "Jumbo"); p.tambah_item(M["Kopi Susu Gula Aren"], 3, "Large"); p.tambah_item(M["Roti Bakar Coklat Keju"], 1, "Normal")
k, r = U.hitung_kembalian(p.total(), 200_000)
chk("S1", (p.subtotal(), p.nilai_diskon(), p.nilai_pajak(), p.total(), k, r) == (153000, 23000, 13000, 143000, 57000, {50000:1,5000:1,2000:1}), (p.subtotal(), p.nilai_diskon(), p.nilai_pajak(), p.total(), k, r))
p = Pesanan(); p.tambah_item(M["Es Lemon Tea"], 1, "Regular"); chk("S2", p.persen_diskon()==0 and p.total()==11000, p.total())
p = Pesanan(); p.tambah_item(M["Nasi Goreng Spesial"], 6, "Normal"); chk("S3", p.nilai_diskon()==7500 and p.total()==156700, (p.nilai_diskon(), p.total()))
p = Pesanan(member=True); p.tambah_item(M["Nasi Goreng Spesial"], 1, "Normal"); chk("S4", p.persen_diskon()==0.10 and p.total()==24700, p.total())
try: Menu("X","x",0,1); ok=False
except ValueError as e: ok = "Harga harus lebih dari 0" in str(e)
chk("S5", ok, "ValueError")
p = Pesanan(); p.tambah_item(M["Ayam Geprek Sambal Matah"], 6, "Normal")
try: p.ubah_jumlah(0, 1); ok=False
except ValueError as e: ok = "hanya 6" in str(e)
chk("S6", ok, "stock guard")
chk("S7", U.buat_kode_menu(menus,"Makanan")=="MKN06" and U.buat_kode_menu(menus,"Minuman")=="MNM06", "codes")
p = Pesanan(); a=M["Americano"]; p.tambah_item(a,1,"Regular"); p.tambah_item(a,2,"Regular"); p.tambah_item(a,1,"Large")
chk("S8", len(p.items)==2 and p.items[0].jumlah==3, [(i.opsi,i.jumlah) for i in p.items])
chk("S9", U.angka_dari_teks("Rp1.250.000")==1250000, U.angka_dari_teks("Rp1.250.000"))
f = U.cari_menu(menus,"kopi"); s=[m.harga for m in U.urutkan_menu(menus,"Harga termurah")]
chk("S10", [m.nama for m in f]==["Kopi Susu Gula Aren"] and s==sorted(s), s[:3])
low = sorted(m.nama for m in menus if m.stok_menipis()); chk("S11", low==["Ayam Geprek Sambal Matah","Matcha Latte"], low)
out["blackbox"] = [(n, ok, str(d)) for n, ok, d in res]

# ---------- randomized property test ----------
rng = random.Random(2026); N = 100_000; viol = {"identity":0,"tier":0,"round":0,"change_sum":0,"change_min":0}
atur = Pengaturan(); tiers = {}
t0 = time.perf_counter()
for _ in range(N):
    p = Pesanan(member=rng.random()<0.4)
    for _ in range(rng.randint(1,6)):
        m = rng.choice(menus); p.tambah_item(m, rng.randint(1,5), rng.choice(list(m.daftar_opsi())))
    st, d, tx, tot = p.subtotal(), p.nilai_diskon(), p.nilai_pajak(), p.total()
    if tot != st - d + tx: viol["identity"] += 1
    big = st >= atur.batas_belanja
    exp = (0.15 if big else 0.10) if p.member else (0.05 if big else 0.0)
    tiers[exp] = tiers.get(exp,0)+1
    if p.persen_diskon() != exp: viol["tier"] += 1
    if d % 100 or tx % 100: viol["round"] += 1
    paid = tot + rng.randint(0, 200_000)//100*100
    k, r = U.hitung_kembalian(tot, paid)
    if sum(a*b for a,b in r.items()) != k: viol["change_sum"] += 1
    # greedy optimality for canonical rupiah system: compare with DP on small cases
    if k <= 20_000:
        units=[x//100 for x in PECAHAN_UANG]; K=k//100; INF=10**9; dp=[0]+[INF]*K
        for v in range(1,K+1):
            dp[v]=min(dp[v-u]+1 for u in units if u<=v)
        if dp[K] != sum(r.values()): viol["change_min"] += 1
el = time.perf_counter()-t0
out["property"] = {"n": N, "violations": viol, "tiers": {str(k):v for k,v in sorted(tiers.items())}, "sec": el, "us_per_order": el/N*1e6}

# ---------- micro latency of checkout core ----------
p = Pesanan(member=True)
for m in menus[:5]: p.tambah_item(m, 2, list(m.daftar_opsi())[0])
def timeit(fn, rep=20000):
    t=time.perf_counter()
    for _ in range(rep): fn()
    return (time.perf_counter()-t)/rep*1e6
out["latency_us"] = {"total()": timeit(p.total), "hitung_kembalian": timeit(lambda: U.hitung_kembalian(p.total(), 500_000)),
                     "buat_struk": timeit(lambda: U.buat_struk(p, "TRX", "Tunai", 500_000), 5000)}

# ---------- scalability of CSV persistence ----------
tmp = Path(tempfile.mkdtemp()); base = U.baca_transaksi(REPO/"data/transaksi.csv")
scal = []
for n in (1_000, 10_000, 100_000, 500_000):
    rows = [dict(base[i % len(base)], kode=f"T{i:08d}") for i in range(n)]
    path = tmp/f"t{n}.csv"; U.tulis_semua_transaksi(rows, path)
    size = path.stat().st_size
    rd=[];stt=[];ap=[]
    for _ in range(5):
        t=time.perf_counter(); tr=U.baca_transaksi(path); rd.append(time.perf_counter()-t)
        t=time.perf_counter(); U.hitung_statistik(tr); stt.append(time.perf_counter()-t)
    q = Pesanan(); q.tambah_item(menus[0],1,"Normal")
    for _ in range(50):
        t=time.perf_counter(); U.simpan_transaksi(q,"Tunai",path); ap.append(time.perf_counter()-t)
    scal.append({"n":n,"mb":size/1e6,"read_ms":statistics.median(rd)*1e3,"stats_ms":statistics.median(stt)*1e3,"append_ms":statistics.median(ap)*1e3})
    del rows, tr
shutil.rmtree(tmp)
out["scal"] = scal
out["env"] = {"python": platform.python_version(), "machine": platform.machine(), "processor": platform.processor()}
print(json.dumps(out, indent=1))
