import sys, random
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0, sys.argv[1])
from kasir.models import Pesanan
from kasir import utils as U
menus = U.baca_menu(__import__('pathlib').Path(sys.argv[1])/"data/menu.csv")
def r_up(x): return int((Decimal(x)/100).quantize(Decimal(1), rounding=ROUND_HALF_UP)*100)
rng = random.Random(2026); N=100000; dd=dp=anyd=0; maxdiff=0
for _ in range(N):
    p = Pesanan(member=rng.random()<0.4)
    for _ in range(rng.randint(1,6)):
        m = rng.choice(menus); p.tambah_item(m, rng.randint(1,5), rng.choice(list(m.daftar_opsi())))
    S=p.subtotal(); pct={0.15:Decimal('0.15'),0.10:Decimal('0.10'),0.05:Decimal('0.05'),0.0:Decimal(0)}[p.persen_diskon()]
    D=r_up(Decimal(S)*pct); P=r_up((Decimal(S)-D)*Decimal('0.10')); T=S-D+P
    a = D!=p.nilai_diskon(); b = P!=p.nilai_pajak()
    dd+=a; dp+=b; anyd += (T!=p.total()); maxdiff=max(maxdiff,abs(T-p.total()))
print(dict(n=N, disc_diff=dd, tax_diff=dp, total_diff=anyd, max_abs_diff=maxdiff))
print(Pesanan.bulatkan_ratusan(7650), Pesanan.bulatkan_ratusan(7550), Pesanan.bulatkan_ratusan(153000*0.15))
