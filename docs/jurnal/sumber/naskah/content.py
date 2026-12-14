# Manuscript content. Markup: *italic*, **bold**, `mono`, {c:key1,key2} = IEEE citation.
G = "/home/user/tugas-akhir-pbo/docs/laporan/gambar/"
F = "/tmp/claude-0/s/996183689874/scratchpad/fig/"
C2 = F + "crop/"

TITLE = "Object-Oriented Web Point-of-Sale for Small Cafés Using Python and Streamlit"
SHORT_TITLE = "Object-oriented web point-of-sale for small cafés … (Mohammad Hafizh Ayatillah)"
AUTHOR = "Mohammad Hafizh Ayatillah"
AFFIL = "Department of Informatics, Faculty of Engineering, Universitas Muhammadiyah Jakarta, Jakarta, Indonesia"
CORR = ["Mohammad Hafizh Ayatillah",
        "Department of Informatics, Faculty of Engineering, Universitas Muhammadiyah Jakarta",
        "Jl. Cempaka Putih Tengah No. 27, Cempaka Putih, Central Jakarta 10510, Indonesia",
        "Email: [corresponding author e-mail]"]
KEYWORDS = ["Object-oriented programming", "Point of sale", "Python", "Streamlit",
            "Inheritance and polymorphism", "Property-based testing"]

ABSTRACT = ("Small cafés often record orders manually, which makes member discounts, the 10% regional restaurant tax and "
 "cash change error-prone and leaves stock unmonitored. This study designs, implements and evaluates KopiKita, a web-based "
 "point-of-sale (POS) application built with Python and Streamlit around an explicit object-oriented domain model. "
 "Following design science research, the system is organised into presentation, domain, service and persistence layers; "
 "six domain classes encapsulate pricing, discount tiers, tax, stock and order composition, while food and beverage "
 "subclasses override option lists to provide polymorphic portion and size choices. Evaluation combined 14 black-box "
 "scenarios, a property-based test of 100,000 random orders against five invariants, and a scalability benchmark of the "
 "CSV persistence layer. All scenarios passed, no invariant was violated, and checkout calculation took about 6 µs. "
 "Appending a transaction stayed constant at about 0.03 ms, whereas re-reading the history grew linearly from 2.5 ms at "
 "1,000 rows to 1.65 s at 500,000 rows. Python’s default banker’s rounding was also found to change 19.6% of order totals "
 "by Rp100 relative to commercial half-up rounding. A compact object-oriented design therefore yields a correct, deployable "
 "POS for small businesses, with incremental aggregation and an embedded database as the next steps for growth.")

B = []   # body blocks
def h1(t): B.append(("h1", t))
def h2(t): B.append(("h2", t))
def p(t): B.append(("p", t))
def fig(path, w, cap): B.append(("fig", path, w, cap))
def fig2(a, b, w, cap): B.append(("fig2", a, b, w, cap))
def tab(cap, widths, rows, align=None): B.append(("table", cap, widths, rows, align))
def code(cap, lines): B.append(("code", cap, lines))
def eq(t, n): B.append(("eq", t, n))

# ---------------------------------------------------------------- 1
h1("INTRODUCTION")
p("Micro, small and medium-sized food and beverage businesses are a large part of the Indonesian economy, yet many small "
  "cafés still take orders on paper and settle bills with a calculator. Manual cashiering becomes fragile as soon as the "
  "business rules multiply: member and large-purchase discounts have to be chosen correctly, the regional restaurant tax "
  "(*Pajak Barang dan Jasa Tertentu*, commonly called PB1, capped at 10%) must be computed from the discounted amount "
  "{c:uu2022}, cash change has to be broken down into banknotes that are actually in circulation, and stock is often found "
  "to be exhausted only after a customer has ordered. Recent studies report that even simple web-based POS systems markedly "
  "reduce stock and sales-recording discrepancies in small retail settings {c:ramadhani2025,hasbi2023}.")
p("Commercial POS subscriptions address these needs but are frequently oversized and costly for a single-outlet café, "
  "and their internal rules are opaque to the owner. At the other extreme, many academic POS prototypes are built as "
  "procedural CRUD applications on PHP frameworks and evaluated only with functional black-box tests "
  "{c:ramadhani2025,hasbi2023}; their business rules are scattered across views and controllers, which makes them hard to "
  "verify and to extend. Python with the Streamlit framework offers a different trade-off: an interactive web interface "
  "can be produced directly from Python code and deployed at no cost, so that the developer can concentrate on the domain "
  "logic {c:khorasani2022}.")
p("Object-oriented design provides well-established tools for keeping such logic coherent. Information hiding and "
  "modular decomposition localise design decisions behind stable interfaces {c:parnas1972}, contracts and validated "
  "setters protect object invariants {c:meyer1992}, and subtyping allows a client to treat specialised objects uniformly "
  "as long as they honour the behaviour of their supertype {c:liskov1994}. Design patterns such as the factory method "
  "describe how objects of the correct subclass are created from external data {c:gamma1994}. Previous work by the "
  "course lecturer and colleagues applied structured development models to educational applications "
  "{c:sari2023} and decision-tree classification to student department selection {c:sutrisno2023}, showing the value of "
  "a disciplined, method-driven approach to building information systems; the present study applies the same discipline "
  "to transaction processing.")
p("The gap addressed here is therefore twofold. First, there are few reports of small-business POS systems in which the "
  "pricing, discount, tax and stock rules are captured in an explicit class model rather than in user-interface code. "
  "Second, evaluations of such systems rarely go beyond a handful of manual test cases, and the scalability of the simple "
  "file-based storage they rely on is seldom measured. This paper presents KopiKita, an object-oriented web POS for a "
  "small café built with Python and Streamlit, and evaluates it with black-box, property-based and scalability tests.")
p("The contributions of this study are: (i) a layered object-oriented design in which six domain classes encapsulate all "
  "monetary and stock rules, with inheritance and polymorphism used for product-specific options; (ii) an open-source "
  "implementation deployed on Streamlit Community Cloud; (iii) a quantitative verification of the checkout logic over "
  "100,000 randomly generated orders, including the discovery that Python’s default rounding rule alters one order total "
  "in five by Rp100; and (iv) measurements that show where the CSV persistence layer stops being adequate. The rest of the "
  "paper describes the method in Section 2, the results and discussion in Section 3 and the conclusions in Section 4.")

# ---------------------------------------------------------------- 2
h1("METHOD")
h2("2.1. Research design")
p("The study follows the design science research methodology (DSRM), which treats a purposeful IT artefact as the "
  "outcome of research and requires that it be rigorously evaluated {c:hevner2004,peffers2007}. The six DSRM activities "
  "were instantiated as shown in Figure 1. Stages 3 to 6 were repeated in short iterations recorded as Git commits, "
  "similar in spirit to the agile research-and-development cycle used in {c:sari2023}.")
fig(F + "f_method.png", 5.7, "Figure 1. Research stages adapted from the design science research methodology")
p("The problem was identified from the typical workflow of a small café with ten menu items, three payment methods "
  "(cash, QRIS and debit card) and a member programme. From this workflow, nine functional requirements were derived: a "
  "dashboard of revenue and best-selling items, a searchable menu catalogue, an order dialog for choosing portion or size, "
  "cart editing, automatic computation of discount, tax, total and change, transaction storage with stock reduction and a "
  "printable receipt, a filterable transaction history with CSV export, inventory management, and configurable store "
  "settings. Four non-functional requirements were added: browser access without installation, responsive interaction, "
  "consistent Western Indonesian Time (WIB) timestamps on a UTC server, and thousand-separated rupiah amounts.")

h2("2.2. Object-oriented design")
p("The application is organised in four layers (Figure 2), a separation that follows the model–view principle "
  "{c:krasner1988} and the layering advice for enterprise applications {c:fowler2002}. The presentation layer (`app.py`, "
  "`ui.py`, `grafik.py`) contains only Streamlit widgets and charts; the domain layer (`models.py`, `config.py`) holds every "
  "business rule; the service layer (`utils.py`) provides object construction, formatting, statistics and file I/O; and "
  "the persistence layer consists of two CSV files and one JSON file. Because the user interface never computes prices "
  "itself, the domain layer can be tested without a browser.")
fig(F + "f_arch.png", 5.5, "Figure 2. Layered architecture of KopiKita and the responsibility of each module")
p("The domain model is shown in Figure 3. The base class `Menu` stores the code, name, stock, minimum stock and active "
  "flag of an item; its price is kept in the private attribute `__harga` and exposed through a property whose setter rejects "
  "non-positive values, so that an invalid price can never exist in memory {c:meyer1992}. The subclasses `Makanan` (food) "
  "and `Minuman` (beverage) inherit this behaviour, add a *spicy* or *cold* attribute and override `daftar_opsi()` to return "
  "either portion options (Normal, Jumbo +Rp8,000) or size options (Regular, Large +Rp5,000). An `ItemPesanan` links one "
  "menu object to a quantity and an option, and a `Pesanan` (order) is composed of one or more items and refers to a "
  "`Pengaturan` (settings) object that supplies the tax rate and discount parameters. Identifiers are kept in Indonesian, "
  "as in the source code, and follow the PEP 8 naming conventions {c:pep8}.")
fig(F + "f_class.png", 5.8, "Figure 3. Class diagram of the domain layer")
p("The monetary rules are defined as follows. For an order with items *i* = 1, …, *n*, each with base price *p*ᵢ, option "
  "surcharge *a*(*o*ᵢ) and quantity *q*ᵢ, the subtotal is")
eq("*S* = Σᵢ (*p*ᵢ + *a*(*o*ᵢ)) · *q*ᵢ", 1)
p("The discount rate *d* depends on membership *m* and on whether *S* reaches the large-purchase threshold *B* = Rp150,000, "
  "as listed in Table 1. The discount *D*, the tax *P* at rate *t* = 10% and the total *T* are then")
eq("*D* = *R*(*S* · *d*),     *P* = *R*((*S* − *D*) · *t*),     *T* = *S* − *D* + *P*", 2)
p("where *R*(*x*) = 100 · round(*x*/100) rounds to the nearest Rp100 so that every total can be paid with circulating "
  "denominations. Change *K* = *paid* − *T* is decomposed greedily over the denominations Rp100,000 down to Rp100; for "
  "canonical currency systems such as the rupiah the greedy algorithm yields the minimum number of pieces {c:kozen1994}. "
  "All amounts are handled as integers of rupiah, which avoids accumulating binary floating-point error {c:goldberg1991}.")
tab("Table 1. Default discount tiers (editable on the Settings page)", [4400, 2200, 2188], [
    ["Condition", "Rate d", "Example (S)"],
    ["Member and S ≥ Rp150,000", "15%", "Rp153,000 → D = Rp23,000"],
    ["Member and S < Rp150,000", "10%", "Rp25,000 → D = Rp2,500"],
    ["Non-member and S ≥ Rp150,000", "5%", "Rp150,000 → D = Rp7,500"],
    ["Non-member and S < Rp150,000", "0%", "Rp10,000 → D = Rp0"],
])

h2("2.3. Implementation environment")
p("The system was implemented in Python 3.13 with Streamlit 1.x for the user interface and Vega-Altair for the sales "
  "charts {c:vanderplas2018}; only the standard `csv`, `json`, `datetime`, `zoneinfo` and `pathlib` modules are used for the "
  "remaining functions {c:pythoncsv}. The source code is managed with Git on GitHub and deployed on Streamlit Community "
  "Cloud. In total the code base comprises seven modules and 2,581 physical lines.")

h2("2.4. Evaluation design")
p("Three complementary evaluations were carried out, mapped to the functional-suitability and performance-efficiency "
  "characteristics of ISO/IEC 25010 {c:iso25010}. (i) *Black-box testing* {c:myers2011}: 14 scenarios derived from the "
  "requirements; scenarios 1–11 were executed by calling the domain classes and service functions directly, and scenarios "
  "12–14 through the deployed user interface. (ii) *Property-based testing* {c:claessen2000,maciver2019}: 100,000 orders were "
  "generated with a fixed random seed (2026); each order contained one to six lines of random menu items, options and "
  "quantities (1–5), and the customer was a member with probability 0.4. Every order was checked against five invariants: "
  "the identity *T* = *S* − *D* + *P*; the correct discount tier; *D* and *P* being multiples of Rp100; the change breakdown "
  "summing exactly to *K*; and, for *K* ≤ Rp20,000, the breakdown using the minimum number of pieces as computed by dynamic "
  "programming. (iii) *Scalability benchmark*: transaction files of 1,000 to 500,000 rows were synthesised by replicating "
  "the 352 demonstration transactions, and the median time of a full read, of the statistics aggregation and of appending one "
  "transaction was measured over 5 (read, aggregation) and 50 (append) repetitions. All measurements were taken on a Linux "
  "machine with four vCPUs of an Intel Xeon processor at 2.10 GHz, 15 GB of RAM and Python 3.13.18.")

# ---------------------------------------------------------------- 3
h1("RESULTS AND DISCUSSION")
h2("3.1. Encapsulation, inheritance and polymorphism")
p("Listing 1 shows how encapsulation is enforced in the base class. The constructor assigns the price through the "
  "property setter rather than directly, so the same validation applies when an object is created from the CSV file and "
  "when the price is edited on the Inventory page. In the listings, comments have been translated into English; code "
  "identifiers are unchanged.")
code("Listing 1. Encapsulated price attribute of the Menu class (kasir/models.py)", [
 "class Menu:",
 "    MATA_UANG: str = \"Rp\"                  # class attribute shared by all objects",
 "",
 "    def __init__(self, kode: str, nama: str, harga: int, stok: int,",
 "                 stok_minimum: int = STOK_MENIPIS, aktif: bool = True) -> None:",
 "        self.kode = kode",
 "        self.nama = nama",
 "        self.__harga = 0                     # private attribute (name mangling)",
 "        self.harga = harga                   # assigned through the validating setter",
 "        self.stok = stok",
 "        self.stok_minimum = stok_minimum",
 "        self.aktif = aktif",
 "",
 "    @property",
 "    def harga(self) -> int:",
 "        return self.__harga",
 "",
 "    @harga.setter",
 "    def harga(self, nilai: int) -> None:",
 "        if nilai <= 0:",
 "            raise ValueError(\"Harga harus lebih dari 0\")   # \"price must be > 0\"",
 "        self.__harga = int(nilai)",
 "",
 "    def harga_satuan(self, opsi: str) -> int:",
 "        return self.harga + self.daftar_opsi().get(opsi, 0)",
])
p("Listing 2 shows the two subclasses. Both delegate to the parent constructor with `super().__init__()` and override "
  "the same four methods. Because `harga_satuan()` in the base class calls `self.daftar_opsi()`, the unit price of a Jumbo "
  "fried rice and of a Large iced coffee is computed by the same inherited method while the surcharge comes from the "
  "subclass. The subclasses only extend the parent’s behaviour and never strengthen its preconditions, which satisfies "
  "the behavioural subtyping requirement {c:liskov1994}. Menu objects are created from CSV rows by a small factory function "
  "that selects the subclass from the `kategori` column {c:gamma1994}.")
code("Listing 2. Subclasses overriding the option list (kasir/models.py)", [
 "class Makanan(Menu):                          # food",
 "    def __init__(self, kode, nama, harga, stok, pedas: bool = False, **kwargs):",
 "        super().__init__(kode, nama, harga, stok, **kwargs)",
 "        self.pedas = pedas                    # spicy",
 "    def kategori(self) -> str:     return \"Makanan\"",
 "    def daftar_opsi(self) -> dict: return OPSI_PORSI     # {\"Normal\": 0, \"Jumbo\": 8_000}",
 "",
 "class Minuman(Menu):                          # beverage",
 "    def __init__(self, kode, nama, harga, stok, dingin: bool = True, **kwargs):",
 "        super().__init__(kode, nama, harga, stok, **kwargs)",
 "        self.dingin = dingin                  # cold",
 "    def kategori(self) -> str:     return \"Minuman\"",
 "    def daftar_opsi(self) -> dict: return OPSI_UKURAN    # {\"Regular\": 0, \"Large\": 5_000}",
 "",
 "# app.py - the order dialog does not need to know the concrete type",
 "opsi_dict = menu.daftar_opsi()",
])
p("Figure 4(a) shows the resulting order dialog for a food item: the portion buttons, the Rp8,000 Jumbo surcharge and the "
  "unit price of Rp33,000 are all obtained from the object. Figure 4(b) shows the cashier page with a member cart of "
  "Rp153,000, to which the 15% tier of Table 1 is applied. The user interface is in Indonesian, the language of the "
  "intended users.")
fig2(C2 + "07_popup_pesanan.jpg", C2 + "08_kasir_keranjang.jpg", 2.95,
     "Figure 4. Cashier workflow: (a) order dialog with polymorphic portion options and (b) cart with a 15% member discount, PB1 tax and total")

h2("3.2. Checkout logic")
p("The discount, tax and total of Equations (1) and (2) are implemented as methods of `Pesanan` (Listing 3). The "
  "discount tiers are evaluated from the most specific condition to the most general one, so the member-and-large-purchase "
  "case cannot be shadowed by the plain member case. Since all rates are read from the `Pengaturan` object, the owner can "
  "change them on the Settings page without touching the code.")
code("Listing 3. Discount tiers, rounding and total of an order (kasir/models.py)", [
 "def persen_diskon(self) -> float:",
 "    subtotal = self.subtotal()",
 "    belanja_besar = subtotal >= self.atur.batas_belanja     # large purchase?",
 "    if self.member and belanja_besar:",
 "        return self.atur.diskon_member_plus                  # 15%",
 "    elif self.member:",
 "        return self.atur.diskon_member                       # 10%",
 "    elif belanja_besar:",
 "        return self.atur.diskon_umum                         # 5%",
 "    else:",
 "        return 0.0",
 "",
 "@staticmethod",
 "def bulatkan_ratusan(nilai: float) -> int:                  # R(x) in Eq. (2)",
 "    return int(round(nilai / 100) * 100)",
 "",
 "def nilai_diskon(self) -> int:",
 "    return self.bulatkan_ratusan(self.subtotal() * self.persen_diskon())",
 "def nilai_pajak(self) -> int:",
 "    return self.bulatkan_ratusan((self.subtotal() - self.nilai_diskon()) * self.atur.pajak)",
 "def total(self) -> int:",
 "    return self.subtotal() - self.nilai_diskon() + self.nilai_pajak()",
])
p("Change is computed by the function in Listing 4, which returns both the amount and its breakdown as a tuple. Integer "
  "division gives the number of pieces of each denomination and the modulo operator carries the remainder to the next one.")
code("Listing 4. Greedy change breakdown (kasir/utils.py)", [
 "PECAHAN_UANG: tuple = (100_000, 50_000, 20_000, 10_000, 5_000,",
 "                       2_000, 1_000, 500, 200, 100)",
 "",
 "def hitung_kembalian(total: int, dibayar: int) -> tuple[int, dict]:",
 "    kembalian = dibayar - total              # change",
 "    sisa = kembalian",
 "    rincian: dict = {}",
 "    for pecahan in PECAHAN_UANG:",
 "        lembar = sisa // pecahan             # number of pieces",
 "        if lembar > 0:",
 "            rincian[pecahan] = lembar",
 "        sisa = sisa % pecahan                # remainder",
 "    return kembalian, rincian",
])
p("Before a transaction is stored, `proses_pembayaran()` performs layered validation (Listing 5): an empty cart, "
  "insufficient cash and insufficient stock are rejected with an early return. Stock is re-checked against the latest "
  "file contents rather than the cart’s own copy, so an item sold out in the meantime cannot be oversold. Only then is "
  "stock reduced, the menu file rewritten, the transaction appended and the receipt produced.")
code("Listing 5. Validation and commit sequence of a payment (app.py)", [
 "def proses_pembayaran(pesanan: Pesanan, metode: str, dibayar: int) -> None:",
 "    total = pesanan.total()",
 "    if pesanan.kosong():",
 "        st.error(\"Keranjang masih kosong.\"); return             # empty cart",
 "    if metode == \"Tunai\" and dibayar < total:",
 "        st.error(f\"Uang kurang {format_rupiah(total - dibayar)}.\"); return",
 "    for item in pesanan.items:                                  # re-check latest stock",
 "        terkini = peta_menu.get(item.menu.kode)",
 "        if terkini is None or not terkini.tersedia(pesanan.jumlah_menu(item.menu.kode)):",
 "            st.error(f\"Stok {item.menu.nama} tidak mencukupi.\"); return",
 "    for item in pesanan.items:",
 "        peta_menu[item.menu.kode].kurangi_stok(item.jumlah)",
 "    simpan_menu(daftar_menu)                      # rewrite menu.csv   (mode \"w\")",
 "    kode = simpan_transaksi(pesanan, metode)      # append transaksi.csv (mode \"a\")",
 "    kembalian, rincian = hitung_kembalian(total, dibayar)",
])
p("Figure 5(a) shows the outcome for the cart of Figure 4(b): a subtotal of Rp153,000, a discount of Rp23,000 and a tax "
  "of Rp13,000 give a total of Rp143,000; a cash payment of Rp200,000 returns Rp57,000, broken down as one Rp50,000, one "
  "Rp5,000 and one Rp2,000 note. Figure 5(b) shows the dashboard, where the transaction history is aggregated into a "
  "30-day revenue chart, best-selling items, busy hours and payment-method shares.")
fig2(C2 + "10_struk.jpg", C2 + "03_beranda_grafik.jpg", 2.95,
     "Figure 5. Output of the system: (a) receipt with the change breakdown and (b) dashboard charts built from the transaction history")

h2("3.3. Persistence and caching")
p("Streamlit re-executes the whole script after every interaction, so naive file access would read every CSV file on each "
  "click. KopiKita therefore wraps all loaders in `st.cache_data` and passes the file’s modification time as the cache key "
  "(Listing 6) {c:streamlit}. As long as a file is not written, page changes and button clicks are served from memory; a "
  "write changes the modification time and invalidates exactly that entry. In addition, the cart and payment panel are "
  "wrapped in `st.fragment`, so editing the cart re-runs only that part of the page.")
code("Listing 6. File loaders cached on the file modification time (app.py)", [
 "def _mtime(path) -> int:",
 "    return path.stat().st_mtime_ns if path.exists() else 0",
 "",
 "@st.cache_data(show_spinner=False)",
 "def muat_transaksi(versi: int) -> tuple:     # versi = cache key",
 "    transaksi = baca_transaksi()",
 "    return transaksi, hitung_statistik(transaksi)",
 "",
 "transaksi, statistik = muat_transaksi(_mtime(FILE_TRANSAKSI))",
])
p("Figure 6 shows two pages that depend on this layer. The Inventory page (a) offers an editable stock table with "
  "status labels computed by `Menu.status_stok()`, quick and bulk restocking, and forms to add, edit and delete items. "
  "The Transaction History page (b) supports period and payment-method filters, customer search, pagination and CSV export.")
fig2(C2 + "13_inventori_stok.jpg", C2 + "12_riwayat_tabel.jpg", 2.95,
     "Figure 6. Data management pages: (a) inventory with stock status and (b) transaction history with filters and export")

h2("3.4. Functional testing")
p("Table 2 summarises the 14 black-box scenarios. All of them produced the expected output. Scenario 1 reproduces the "
  "worked example of Figure 5(a); scenarios 2–4 cover the remaining discount tiers; scenarios 5 and 6 confirm that the "
  "price setter and the stock guard reject invalid input; and scenarios 12–14 confirm the behaviour of the deployed user "
  "interface.")
tab("Table 2. Black-box test results", [500, 3700, 3888, 700], [
    ["No", "Scenario", "Expected result", "Result"],
    ["1", "Member buys 2 Jumbo fried rice, 3 Large coffee, 1 toast (S = Rp153,000), pays Rp200,000", "D = Rp23,000, P = Rp13,000, T = Rp143,000, change Rp57,000 = 50,000 + 5,000 + 2,000", "Pass"],
    ["2", "Non-member buys 1 iced lemon tea (Rp10,000)", "d = 0%, T = Rp11,000", "Pass"],
    ["3", "Non-member buys 6 fried rice (Rp150,000)", "D = Rp7,500 (5%), T = Rp156,700", "Pass"],
    ["4", "Member buys 1 fried rice (Rp25,000)", "d = 10%, T = Rp24,700", "Pass"],
    ["5", "Create a menu item priced Rp0", "Rejected: “Harga harus lebih dari 0”", "Pass"],
    ["6", "Increase quantity beyond stock (stock 6)", "Rejected with stock message", "Pass"],
    ["7", "Generate code for a new food / beverage item", "MKN06 / MNM06", "Pass"],
    ["8", "Add Americano Regular 1 + 2 and Large 1", "Regular merged to 3, Large as a separate line", "Pass"],
    ["9", "Parse “Rp1.250.000” into a number", "1250000", "Pass"],
    ["10", "Search “kopi”; sort by lowest price", "1 match; prices ascending 10,000, 12,000, 15,000, …", "Pass"],
    ["11", "Check stock status of all items", "2 items flagged as low stock", "Pass"],
    ["12", "Type 200000 in the cash field (UI)", "Displayed as 200.000 while typing; change computed", "Pass"],
    ["13", "Toggle the member switch on the cashier page (UI)", "Discount in cart changes from 5% to 15% at once", "Pass"],
    ["14", "Save a new menu item priced 35000 (UI)", "Stored in menu.csv as MKN06, price 35000", "Pass"],
], align=["c", "l", "l", "c"])

h2("3.5. Property-based verification")
p("Black-box scenarios check a few hand-picked points; the property-based test checks the rules over a large, varied input "
  "space {c:claessen2000}. Table 3 reports the results for 100,000 generated orders. No invariant was violated. The "
  "generator covered all four discount tiers, with 19,580 orders at 0%, 40,271 at 5%, 13,049 at 10% and 27,100 at 15%, "
  "so every branch of Listing 3 was exercised many thousands of times. The greedy change breakdown matched the "
  "dynamic-programming optimum in every case checked, which is consistent with the theory of canonical coin systems "
  "{c:kozen1994}. On the test machine one `total()` call took 5.96 µs, one change breakdown 7.02 µs and one plain-text "
  "receipt 41.9 µs, so the domain computation is negligible compared with a Streamlit re-run.")
tab("Table 3. Invariants checked on 100,000 random orders", [5600, 1800, 1388], [
    ["Invariant", "Orders checked", "Violations"],
    ["T = S − D + P", "100,000", "0"],
    ["Discount rate equals the tier of Table 1", "100,000", "0"],
    ["D and P are multiples of Rp100", "100,000", "0"],
    ["Change breakdown sums exactly to K", "100,000", "0"],
    ["Breakdown uses the minimum number of pieces (K ≤ Rp20,000)", "subset", "0"],
], align=["l", "c", "c"])
p("The same experiment revealed a subtle issue that the hand-written scenarios did not. Python’s built-in `round()` "
  "uses round-half-to-even (banker’s rounding), and because prices are multiples of Rp1,000 and rates are multiples of 5%, "
  "products such as 0.05 × Rp153,000 = Rp7,650 fall exactly on a half. In addition, a product such as 153,000 × 0.15 is not "
  "exactly representable in binary floating point {c:goldberg1991}. When the 100,000 orders were recomputed with exact "
  "decimal arithmetic and commercial half-up rounding, 16,477 discounts and 3,145 tax amounts differed, and 19,622 order "
  "totals (19.6%) changed by exactly Rp100. Neither rule is wrong, but a POS must apply one rule consistently and document "
  "it; the recommended fix is to compute *D* and *P* with `decimal.Decimal` and an explicit `ROUND_HALF_UP` mode. The case "
  "shows that property-based testing pays off even for small business applications.")

h2("3.6. Performance and scalability")
p("Table 4 and Figure 7 present the scalability benchmark. Appending a transaction takes about 0.03 ms regardless of "
  "file size, because the file is opened in append mode. Reading the complete history and aggregating it, however, grow "
  "linearly with the number of rows: on a log–log scale both lines have a slope close to one. At 500,000 rows (68 MB) "
  "a full read takes 1.65 s and the statistics a further 0.72 s.")
tab("Table 4. Median time of persistence operations versus history size", [1500, 1500, 1900, 2100, 1788], [
    ["Rows", "File size", "Full read (ms)", "Statistics (ms)", "Append (ms)"],
    ["1,000", "0.14 MB", "2.54", "1.17", "0.034"],
    ["10,000", "1.36 MB", "30.36", "12.29", "0.024"],
    ["100,000", "13.61 MB", "328.43", "133.37", "0.023"],
    ["500,000", "68.04 MB", "1,650.42", "723.64", "0.030"],
], align=["c", "c", "c", "c", "c"])
fig(F + "f_scal.png", 5.0, "Figure 7. Scalability of the CSV persistence layer (log–log scale)")
p("The interaction with the caching strategy of Listing 6 matters here. Every completed sale writes the transaction "
  "file, changes its modification time and therefore forces the next page run to re-read and re-aggregate the entire "
  "history, so the cost of a sale grows as O(*N*). For a café recording around 150 transactions per day, the file reaches "
  "10,000 rows in about two months (≈43 ms per sale) and 100,000 rows in about 1.8 years (≈0.46 s per sale), at which "
  "point the delay becomes noticeable to the cashier. Two remedies follow directly from the measurements: keeping running "
  "aggregates that are updated incrementally on each append, which makes the per-sale cost O(1), and moving the data to an "
  "embedded relational database such as SQLite, which offers indexed queries and transactional writes without a separate "
  "server {c:gaffney2022}. The layered design of Figure 2 confines either change to `utils.py`.")

h2("3.7. Design quality and limitations")
p("The domain layer contains six classes with 51 methods in total; the deepest inheritance tree has a depth of one and "
  "`Menu` has two children. In terms of the Chidamber–Kemerer suite {c:chidamber1994}, this shallow hierarchy keeps the "
  "inherited complexity low while still removing the duplication between food and beverage items. All 14 functional "
  "scenarios and all five invariants passed, which supports the functional correctness and completeness of the artefact "
  "with respect to its requirements {c:iso25010}.")
p("Several limitations must be acknowledged. The evaluation did not include a field study or usability measurement with "
  "café staff, so claims about operational benefit rest on the related literature {c:ramadhani2025,hasbi2023}. The file "
  "system of Streamlit Community Cloud is ephemeral, so data written in the deployed demo are lost when the app restarts. "
  "The application assumes a single cashier: two simultaneous sessions could both pass the stock check of Listing 5 and "
  "then overwrite each other’s `menu.csv`, a race condition that a transactional database would prevent. Finally, the "
  "benchmark was run on a single machine, and absolute times will differ on the shared resources of a free cloud host.")

# ---------------------------------------------------------------- 4
h1("CONCLUSION")
p("This study set out to build a small-café POS whose business rules are explicit, verifiable and deployable at no cost. "
  "KopiKita meets this aim: a layered object-oriented design with six domain classes captures pricing, discount tiers, "
  "tax, change and stock rules, with inheritance and polymorphism providing product-specific options, and the system runs "
  "in a browser through Streamlit Community Cloud. All 14 black-box scenarios passed, 100,000 random orders produced no "
  "violation of the five invariants, and a checkout calculation takes only microseconds. The evaluation also produced two "
  "practical findings: the default rounding rule of Python changes about one total in five by Rp100 and should be replaced "
  "by explicit half-up decimal rounding, and the CSV history, while adequate for months of operation, makes every sale "
  "cost O(*N*) and should be complemented by incremental aggregates or replaced by SQLite as the history grows. Future "
  "work will address these two points and add role-based login, payment-gateway integration for QRIS, thermal receipt "
  "printing, automated unit tests in a continuous-integration pipeline, and a usability study with café staff.")
p("**Data availability.** The complete source code, the sample menu and transaction data, and the scripts used in "
  "this study are openly available in the GitHub repository at https://github.com/hafizhayatillah-bit/tugas-akhir-pbo. "
  "The deployed application can be accessed at https://kopikita-pbo.streamlit.app/.")

ACK = ("The author thanks Mirza Sutrisno, M.Kom., lecturer of the Object-Oriented Programming course in the Department of "
       "Informatics, Faculty of Engineering, Universitas Muhammadiyah Jakarta, for his guidance throughout the project.")
AI_STATEMENT = ("An AI assistant (Claude, Anthropic) was used to help draft and edit the English text of this manuscript "
                "and to prepare the diagrams. The system design, source code and experimental data are the author’s own; "
                "the author reviewed all content and takes full responsibility for it.")
CONTRIB = ("Mohammad Hafizh Ayatillah is the sole author and was responsible for the conceptualisation, design, "
           "implementation, testing, data analysis and writing of the manuscript.")
