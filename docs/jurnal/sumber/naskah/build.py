import re, sys, shutil, os, zipfile
from xml.sax.saxutils import escape
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import content as C
from refs import REFS

SP = "/tmp/claude-0/s/996183689874/scratchpad"
SRC = SP + "/tpl/unpacked"
OUT = SP + "/build/out"
DOCX = sys.argv[1] if len(sys.argv) > 1 else SP + "/build/journal.docx"
shutil.rmtree(OUT, ignore_errors=True); shutil.copytree(SRC, OUT)
W = OUT + "/word/"
doc = open(W + "document.xml", encoding="utf8").read()

# ------------------------------------------------------------ citations
order = []
def scan(t):
    for m in re.finditer(r"\{c:([^}]+)\}", t):
        for k in m.group(1).split(","):
            k = k.strip(); assert k in REFS, k
            if k not in order: order.append(k)
for b in C.B:
    for x in b[1:]:
        if isinstance(x, str): scan(x)
unused = [k for k in REFS if k not in order]
assert not unused, unused
NUM = {k: i + 1 for i, k in enumerate(order)}
def cite(m):
    ns = sorted(NUM[k.strip()] for k in m.group(1).split(","))
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
        out.append(f"[{ns[i]}]–[{ns[j]}]" if j - i >= 2 else ", ".join(f"[{n}]" for n in ns[i:j + 1]))
        i = j + 1
    return ", ".join(out)

# ------------------------------------------------------------ xml helpers
def rpr(b=False, i=False, mono=False, sz=None, sup=False, color=None):
    s = ""
    if mono: s += '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
    if b: s += "<w:b/><w:bCs/>"
    if i: s += "<w:i/><w:iCs/>"
    if color: s += f'<w:color w:val="{color}"/>'
    if sz: s += f'<w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/>'
    if sup: s += '<w:vertAlign w:val="superscript"/>'
    return f"<w:rPr>{s}</w:rPr>" if s else ""
def run(t, **k):
    parts = t.split("\t"); x = ""
    for n, s in enumerate(parts):
        if n: x += f"<w:r>{rpr(**k)}<w:tab/></w:r>"
        if s: x += f'<w:r>{rpr(**k)}<w:t xml:space="preserve">{escape(s)}</w:t></w:r>'
    return x
def rich(t, sz=None, mono_sz=None):
    t = re.sub(r"\{c:([^}]+)\}", cite, t)
    x = ""
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)", t):
        if not tok: continue
        if tok.startswith("**"): x += run(tok[2:-2], b=True, sz=sz)
        elif tok.startswith("*"): x += run(tok[1:-1], i=True, sz=sz)
        elif tok.startswith("`"): x += run(tok[1:-1], mono=True, sz=mono_sz or (sz - 2 if sz else 18))
        else: x += run(tok, sz=sz)
    return x
def para(inner, ppr=""):
    return f"<w:p>{'<w:pPr>' + ppr + '</w:pPr>' if ppr else ''}{inner}</w:p>"

# ------------------------------------------------------------ images
rels = open(W + "_rels/document.xml.rels", encoding="utf8").read()
os.makedirs(W + "media", exist_ok=True)
img_n = [0]
def image(path, width_in):
    img_n[0] += 1; n = img_n[0]
    ext = path.rsplit(".", 1)[1].lower(); ext = "jpeg" if ext == "jpg" else ext
    name = f"fig{n}.{ext}"; shutil.copy(path, W + "media/" + name)
    rid = f"rIdFig{n}"
    global rels
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{name}"/></Relationships>')
    w, h = Image.open(path).size
    cx = int(width_in * 914400); cy = int(cx * h / w)
    pid = 500 + n
    return (f'<w:r><w:rPr><w:noProof/></w:rPr><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{pid}" name="Figure {n}"/>'
            f'<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{pid}" name="{name}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
            f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')

CENTER = '<w:jc w:val="center"/>'
def caption(t, before=60, after=120, keep=False):
    return para(rich(t), f'{"<w:keepNext/>" if keep else ""}<w:spacing w:before="{before}" w:after="{after}"/>{CENTER}')
TW = 8788
def bdr(top=True, bottom=True, sz=4):
    s = ""
    if top: s += f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
    if bottom: s += f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
    return f"<w:tcBorders>{s}</w:tcBorders>" if s else ""
def table(widths, rows, align=None, header=True):
    tw = sum(widths)
    x = (f'<w:tbl><w:tblPr><w:tblW w:w="{tw}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
         f'<w:tblCellMar><w:left w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>'
         + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>")
    for r, row in enumerate(rows):
        x += '<w:tr><w:trPr><w:cantSplit/>' + ('<w:tblHeader/>' if r == 0 and header else '') + '</w:trPr>'
        for c, (cell, w) in enumerate(zip(row, widths)):
            a = (align[c] if align else "c") if r else "c"
            jc = {"c": "center", "l": "left", "r": "right"}[a]
            b = bdr(top=(r <= 1), bottom=(r == 0 or r == len(rows) - 1))
            x += (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{b}<w:vAlign w:val="center"/></w:tcPr>'
                  + para(run(cell, sz=16, b=(r == 0 and header)), f'{"<w:keepNext/>" if r < len(rows) - 1 else ""}<w:spacing w:before="20" w:after="20"/><w:jc w:val="{jc}"/>') + "</w:tc>")
        x += "</w:tr>"
    return x + "</w:tbl>"

# ------------------------------------------------------------ body blocks
fign = [0]
body = []
NUMPR = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:tabs><w:tab w:val="left" w:pos="426"/></w:tabs><w:spacing w:before="240" w:after="60"/><w:ind w:left="426" w:hanging="426"/>'
BODY_PPR = '<w:ind w:firstLine="567"/>'
for b in C.B:
    k = b[0]
    if k == "h1":
        body.append(para(run(b[1], b=True), f'<w:keepNext/>{NUMPR}'))
    elif k == "h2":
        body.append(para(run(b[1], b=True), '<w:keepNext/><w:spacing w:before="120" w:after="40"/>'))
    elif k == "p":
        body.append(para(rich(b[1]), BODY_PPR))
    elif k == "eq":
        body.append(para(rich("\t" + b[1] + f"\t({b[2]})"),
                         '<w:tabs><w:tab w:val="center" w:pos="4394"/><w:tab w:val="right" w:pos="8788"/></w:tabs><w:spacing w:before="60" w:after="60"/>'))
    elif k == "fig":
        body.append(para(image(b[1], b[2]), f'<w:keepNext/><w:spacing w:before="120" w:after="0"/>{CENTER}'))
        body.append(caption(b[3]))
    elif k == "fig2":
        _, a, bb, w, cap = b
        cw = TW // 2
        cells = ""
        for path, lab in ((a, "(a)"), (bb, "(b)")):
            cells += (f'<w:tc><w:tcPr><w:tcW w:w="{cw}" w:type="dxa"/></w:tcPr>'
                      + para(image(path, w), f'<w:keepNext/>{CENTER}') + para(run(lab), f'<w:keepNext/>{CENTER}') + "</w:tc>")
        body.append(f'<w:tbl><w:tblPr><w:tblW w:w="{TW}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
                    f'<w:tblCellMar><w:left w:w="40" w:type="dxa"/><w:right w:w="40" w:type="dxa"/></w:tblCellMar></w:tblPr>'
                    f'<w:tblGrid><w:gridCol w:w="{cw}"/><w:gridCol w:w="{cw}"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>{cells}</w:tr></w:tbl>')
        body.append(caption(cap))
    elif k == "table":
        _, cap, widths, rows, align = b
        body.append(caption(cap, before=120, after=60, keep=True))
        body.append(table(widths, rows, align))
        body.append(para("", '<w:spacing w:after="0"/><w:rPr><w:sz w:val="12"/></w:rPr>'))
    elif k == "code":
        _, cap, lines = b
        body.append(caption(cap, before=120, after=60, keep=True))
        ps = "".join(para(run(l, mono=True, sz=15), f'{"<w:keepNext/>" if i < 3 else ""}<w:spacing w:before="0" w:after="0" w:line="216" w:lineRule="auto"/><w:jc w:val="left"/>')
                     for i, l in enumerate(lines))
        body.append(f'<w:tbl><w:tblPr><w:tblW w:w="{TW}" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
                    f'<w:tblCellMar><w:top w:w="50" w:type="dxa"/><w:left w:w="110" w:type="dxa"/><w:bottom w:w="50" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tblCellMar></w:tblPr>'
                    f'<w:tblGrid><w:gridCol w:w="{TW}"/></w:tblGrid><w:tr><w:tc><w:tcPr><w:tcW w:w="{TW}" w:type="dxa"/>{bdr(sz=6)}'
                    f'<w:shd w:val="clear" w:color="auto" w:fill="F4F4F4"/></w:tcPr>{ps}</w:tc></w:tr></w:tbl>')
        body.append(para("", '<w:spacing w:after="0"/><w:rPr><w:sz w:val="12"/></w:rPr>'))

# back matter
def bold_lead(lead, text):
    return para(run(lead, b=True) + rich(" " + text), '<w:spacing w:after="60"/>')
body.append(para(run("ACKNOWLEDGMENTS", b=True), '<w:keepNext/><w:spacing w:before="240" w:after="60"/>'))
body.append(para(rich(C.ACK), BODY_PPR))
body.append(para(run("DECLARATIONS", b=True), '<w:keepNext/><w:spacing w:before="240" w:after="60"/>'))
body.append(bold_lead("Statement on the Use of Artificial Intelligence.", C.AI_STATEMENT))
body.append(bold_lead("Author contribution statement.", C.CONTRIB))
body.append(para(run("REFERENCES", b=True), '<w:keepNext/><w:spacing w:before="240" w:after="60"/>'))
for k in order:
    body.append(para(run(f"[{NUM[k]}]", sz=16, color="000000") + run("\t", sz=16) + rich(REFS[k]["text"], sz=16),
                     '<w:tabs><w:tab w:val="left" w:pos="425"/></w:tabs><w:spacing w:after="20"/><w:ind w:left="425" w:hanging="425"/>'))

# ------------------------------------------------------------ header part edits
bstart = doc.index("<w:body>") + len("<w:body>")
intro = doc.index("INTRODUCTION (10 PT)")
cut = doc.rfind("<w:p ", 0, intro)
cut = doc.rfind("<w:p ", 0, cut - 1)   # drop one of the two blank paragraphs
head = doc[bstart:cut]
sect = doc[doc.rindex("<w:sectPr"):doc.index("</w:body>")]

paras = list(re.finditer(r"<w:p [^>]*>.*?</w:p>|<w:p [^>]*/>", head, re.S))
def ptext(s): return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", s))
def ppr_of(s):
    m = re.search(r"<w:pPr>.*?</w:pPr>", s, re.S); return m.group(0) if m else ""
def first_rpr(s):
    m = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)", s, re.S); return m.group(1) if m else ""
def retext(s, inner):
    return re.sub(r"(<w:p [^>]*>).*", lambda m: m.group(1) + ppr_of(s) + inner + "</w:p>", s, count=1, flags=re.S)
def plain(s, text):
    rp = first_rpr(s)
    return retext(s, f'<w:r>{rp}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>')

kw_i = 0
new = []
last = 0
for m in paras:
    s = m.group(0); t = ptext(s); r = s
    if t.startswith("The paper title"): r = plain(s, C.TITLE)
    elif t.startswith("Abdul Mirza"):
        r = retext(s, run(C.AUTHOR, b=True))
    elif t.startswith("1Department"):
        r = retext(s, run(C.AFFIL, sz=16))
    elif re.match(r"[234](Department|Division|Informatics)", t): r = ""
    elif t.startswith("ABSTRACT"): r = retext(s, run("ABSTRACT", b=True))
    elif t.startswith("The abstract should"): r = retext(s, rich(C.ABSTRACT, sz=18))
    elif t in ("First keyword", "Second keyword", "Third keyword", "Fourth keyword", "Fifth keyword"):
        r = plain(s, C.KEYWORDS[kw_i]); kw_i += 1
        if kw_i == 5: r += "".join(plain(s, k) for k in C.KEYWORDS[5:])
    elif t == "Destiarini": r = plain(s, C.CORR[0])
    elif t.startswith("Faculty of Engineering and Computer Science"): r = plain(s, C.CORR[1])
    elif t.startswith("Ki Ratu"): r = plain(s, C.CORR[2])
    elif t.startswith("Email:"): r = plain(s, C.CORR[3])
    new.append(head[last:m.start()]); new.append(r); last = m.end()
new.append(head[last:])
head = "".join(new)
assert kw_i == 5

doc = doc[:bstart] + head + "".join(body) + sect + doc[doc.index("</w:body>"):]
open(W + "document.xml", "w", encoding="utf8").write(doc)
open(W + "_rels/document.xml.rels", "w", encoding="utf8").write(rels)

# footer with short title / author; content types for jpeg
for f in os.listdir(W):
    if f.startswith("footer"):
        x = open(W + f, encoding="utf8").read()
        if "The paper title should be short" in x:
            x = re.sub(r"(<w:t[^>]*>)The paper title should be short, informative, and relevant … \(First Author\)(</w:t>)",
                       lambda m: m.group(1) + escape(C.SHORT_TITLE) + m.group(2), x)
            assert C.SHORT_TITLE.split()[0] in x, "footer"
            open(W + f, "w", encoding="utf8").write(x)
ct = open(OUT + "/[Content_Types].xml", encoding="utf8").read()
if 'Extension="jpeg"' not in ct:
    ct = ct.replace("<Default ", '<Default Extension="jpeg" ContentType="image/jpeg"/><Default ', 1)
open(OUT + "/[Content_Types].xml", "w", encoding="utf8").write(ct)
# core properties title
cp = OUT + "/docProps/core.xml"; x = open(cp, encoding="utf8").read()
x = re.sub(r"<dc:title>.*?</dc:title>", f"<dc:title>{escape(C.TITLE)}</dc:title>", x)
x = re.sub(r"<dc:creator>.*?</dc:creator>", f"<dc:creator>{escape(C.AUTHOR)}</dc:creator>", x)
open(cp, "w", encoding="utf8").write(x)

if os.path.exists(DOCX): os.remove(DOCX)
with zipfile.ZipFile(DOCX, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            full = os.path.join(root, f); z.write(full, os.path.relpath(full, OUT))
print("refs", len(order), "figs", img_n[0], "abstract words", len(C.ABSTRACT.split()))
print([f"{NUM[k]}:{k}" for k in order])
