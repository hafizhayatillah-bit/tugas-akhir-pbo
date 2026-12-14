"""
ui.py
=====
Komponen tampilan (CSS + potongan HTML) supaya UI tidak terlihat seperti
template bawaan Streamlit.

Palet warna:
    Café Noir  #4C3D19   Kombu Green #354024   Moss Green #889063
    Tan        #CFBB99   Bone        #E5D7C4
"""

import calendar
import html
from datetime import datetime

import streamlit as st

from kasir.utils import NAMA_BULAN, format_rupiah

# Palet disimpan dalam dict -> satu sumber kebenaran untuk semua warna
WARNA: dict = {
    "noir": "#4C3D19",
    "kombu": "#354024",
    "moss": "#889063",
    "tan": "#CFBB99",
    "bone": "#E5D7C4",
    "paper": "#F3ECE1",
    "card": "#FBF7F0",
    "ink": "#2B2312",
    "muted": "#7A6E55",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&family=Silkscreen&display=swap');

html, body, [class*="css"], .stMarkdown, p, label, input, textarea, button {{
  font-family: 'Manrope', sans-serif;
}}
h1, h2, h3, .serif {{ font-family: 'DM Serif Display', serif !important; letter-spacing: -0.01em; }}

/* --- chrome bawaan Streamlit dirapikan --------------------------------- */
#MainMenu, footer, [data-testid="stStatusWidget"] {{ visibility: hidden; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1240px; }}
[data-testid="stAppViewContainer"] {{
  background:
    radial-gradient(1200px 500px at 100% -10%, rgba(136,144,99,.18), transparent 60%),
    radial-gradient(900px 400px at -10% 110%, rgba(207,187,153,.35), transparent 60%),
    {WARNA['paper']};
}}

/* --- sidebar ------------------------------------------------------------ */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {WARNA['kombu']} 0%, #2A331C 100%);
  border-right: 1px solid rgba(229,215,196,.08);
}}
[data-testid="stSidebar"] [role="radiogroup"] {{ gap: 4px; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
  padding: 11px 16px; border-radius: 12px; width: 100%; box-sizing: border-box;
  transition: background .2s ease;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(229,215,196,.08); }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{
  background: rgba(207,187,153,.16);
  box-shadow: inset 3px 0 0 {WARNA['tan']};
}}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div {{ width: 100%; }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] p {{ color: {WARNA['bone']}; }}
[data-testid="stSidebar"] [role="radiogroup"] label:not([data-selected="true"]) p {{ color: rgba(229,215,196,.68); }}
[data-testid="stSidebar"] [role="radiogroup"] p {{ font-weight: 600; font-size: .95rem; }}

/* --- tombol --------------------------------------------------------------- */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {{
  border-radius: 999px; font-weight: 700; padding: .55rem 1.3rem;
  transition: transform .15s ease, box-shadow .15s ease;
}}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"] {{
  background: {WARNA['kombu']}; border-color: {WARNA['kombu']}; color: {WARNA['bone']};
  box-shadow: 0 6px 18px -8px rgba(53,64,36,.7);
}}
.stButton > button:hover {{ transform: translateY(-1px); }}

/* --- input -------------------------------------------------------------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {{
  background: {WARNA['card']} !important;
}}
[data-testid="stForm"] {{ background: {WARNA['card']}; border: 1px solid {WARNA['tan']}; border-radius: 20px; padding: 1.6rem; }}
[data-testid="stVerticalBlockBorderWrapper"] > div {{ border-radius: 20px; }}
[class*="st-key-panel"] {{
  background: {WARNA['card']}; border: 1px solid {WARNA['tan']}; border-radius: 22px; padding: 1.4rem 1.4rem 1.2rem;
  box-shadow: 0 24px 48px -32px rgba(76,61,25,.45);
}}
[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; border: 1px solid {WARNA['tan']}; }}

/* --- komponen custom (kk-*) ------------------------------------------- */
.kk-eyebrow {{ text-transform: uppercase; letter-spacing: .18em; font-size: .72rem; font-weight: 700; color: {WARNA['moss']}; }}
.kk-title {{ font-family: 'DM Serif Display', serif; font-size: 2.6rem; line-height: 1.05; color: {WARNA['noir']}; margin: .2rem 0 .4rem; }}
.kk-sub {{ color: {WARNA['muted']}; font-size: 1rem; max-width: 640px; }}
.kk-head {{ margin-bottom: 1.6rem; }}

.kk-hero {{
  position: relative; overflow: hidden; border-radius: 28px; padding: 3rem 3rem 2.6rem;
  background:
    radial-gradient(600px 300px at 90% 10%, rgba(136,144,99,.55), transparent 70%),
    radial-gradient(500px 260px at 0% 100%, rgba(76,61,25,.85), transparent 70%),
    {WARNA['kombu']};
  color: {WARNA['bone']}; box-shadow: 0 40px 80px -40px rgba(53,64,36,.8);
}}
.kk-hero h1 {{ font-size: 3.6rem; line-height: 1; margin: .6rem 0 1rem; color: {WARNA['bone']} !important; }}
.kk-hero h1 em {{ color: {WARNA['tan']}; font-style: italic; }}
.kk-hero p {{ color: rgba(229,215,196,.82); max-width: 560px; font-size: 1.05rem; }}
.kk-hero .kk-eyebrow {{ color: {WARNA['tan']}; }}
.kk-hero-ring {{ position:absolute; right:-80px; top:-80px; width:360px; height:360px; border-radius:50%;
  border: 1px solid rgba(229,215,196,.18); }}
.kk-hero-ring.two {{ right:-20px; top:-20px; width:240px; height:240px; }}
.kk-pill {{ display:inline-flex; align-items:center; gap:.45rem; padding:.35rem .85rem; border-radius:999px;
  background: rgba(229,215,196,.12); border:1px solid rgba(229,215,196,.2); font-size:.8rem; font-weight:600; margin-right:.5rem; }}

.kk-stat {{ background:{WARNA['card']}; border:1px solid {WARNA['tan']}; border-radius:20px; padding:1.25rem 1.4rem; height:100%; }}
.kk-stat .lbl {{ font-size:.78rem; font-weight:700; color:{WARNA['muted']}; text-transform:uppercase; letter-spacing:.12em; }}
.kk-stat .val {{ font-family:'DM Serif Display',serif; font-size:2rem; color:{WARNA['noir']}; margin-top:.35rem; line-height:1.1; }}
.kk-stat .note {{ font-size:.82rem; color:{WARNA['moss']}; font-weight:600; margin-top:.25rem; }}
.kk-stat.dark {{ background:{WARNA['noir']}; border-color:{WARNA['noir']}; }}
.kk-stat.dark .lbl {{ color:{WARNA['tan']}; }} .kk-stat.dark .val {{ color:{WARNA['bone']}; }} .kk-stat.dark .note {{ color:{WARNA['tan']}; }}

.kk-card {{ background:{WARNA['card']}; border:1px solid {WARNA['tan']}; border-radius:22px; padding:1.3rem 1.3rem 1.1rem;
  height:100%; transition: transform .2s ease, box-shadow .2s ease; position:relative; overflow:hidden; }}
.kk-card:hover {{ transform: translateY(-3px); box-shadow: 0 24px 40px -28px rgba(76,61,25,.6); }}
.kk-card .art {{ height:118px; border-radius:16px; display:flex; align-items:center; justify-content:center;
  margin-bottom:1rem; position:relative; overflow:hidden; }}
.kk-card .art svg {{ width:54px; height:54px; position:relative; }}
.kk-card .art:before {{ content:""; position:absolute; width:150px; height:150px; border-radius:50%; right:-50px; bottom:-70px;
  border:1px solid rgba(255,255,255,.35); }}
.kk-card .art.mkn {{ background: linear-gradient(135deg, {WARNA['tan']}, {WARNA['bone']}); }}
.kk-card .art.mnm {{ background: linear-gradient(135deg, {WARNA['moss']}, #B4B98F); }}
.kk-card .code {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-size:.72rem; font-weight:700; letter-spacing:.14em; color:{WARNA['moss']}; }}
.kk-card .name {{ font-family:'DM Serif Display',serif; font-size:1.35rem; color:{WARNA['noir']}; line-height:1.15; margin:.2rem 0 .6rem; min-height:3.1rem; }}
.kk-card .name {{ display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; height:3.1rem; min-height:0; }}
.kk-card .tags {{ height:1.75rem; margin-bottom:.8rem; white-space:nowrap; overflow:hidden; }}
.kk-card .art .flag {{ position:absolute; bottom:10px; left:10px; z-index:1; padding:.22rem .6rem; border-radius:999px;
  font-size:.68rem; font-weight:800; letter-spacing:.02em; backdrop-filter: blur(6px); }}
.kk-card .art .flag.warn {{ background:rgba(251,247,240,.88); color:#8A5A12; box-shadow:0 4px 12px -6px rgba(76,61,25,.5); }}
.kk-card .art .flag.off {{ background:{WARNA['noir']}; color:{WARNA['bone']}; }}
.kk-card .row {{ display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:0 .5rem; }}
.kk-card .price {{ font-weight:800; font-size:1.1rem; color:{WARNA['kombu']}; }}
.kk-card .stock {{ white-space:nowrap; font-size:.78rem; color:{WARNA['muted']}; font-weight:600; }}
.kk-tag {{ display:inline-block; font-size:.7rem; font-weight:700; padding:.22rem .6rem; border-radius:999px; margin-right:.3rem;
  background: rgba(136,144,99,.18); color:{WARNA['kombu']}; }}
.kk-tag.warn {{ background: rgba(76,61,25,.12); color:{WARNA['noir']}; }}
.kk-tag.off {{ background: {WARNA['noir']}; color:{WARNA['bone']}; }}

.kk-sesi {{ background:{WARNA['card']}; border:1px solid {WARNA['tan']}; border-radius:18px; padding:1rem 1.1rem; height:100%; }}
.kk-sesi .no {{ font-size:.7rem; font-weight:800; letter-spacing:.16em; color:{WARNA['moss']}; }}
.kk-sesi .t {{ font-family:'DM Serif Display',serif; font-size:1.15rem; color:{WARNA['noir']}; margin:.15rem 0 .35rem; }}
.kk-sesi .d {{ font-size:.82rem; color:{WARNA['muted']}; line-height:1.45; }}
.kk-sesi code {{ background: rgba(136,144,99,.16); color:{WARNA['kombu']}; padding:.05rem .35rem; border-radius:6px; font-size:.75rem; }}

.kk-tbl {{ display:flex; flex-direction:column; }}
.kk-tbl-h, .kk-tbl-r {{ display:grid; grid-template-columns: minmax(0,2.2fr) minmax(0,1.15fr) minmax(0,1fr) minmax(0,.45fr) minmax(0,1.05fr); gap:.8rem; align-items:center; padding:.62rem .7rem; }}
.kk-tbl-h {{ font-size:.7rem; font-weight:800; letter-spacing:.12em; text-transform:uppercase; color:{WARNA['moss']};
  border-bottom:1px solid {WARNA['tan']}; padding-top:.2rem; }}
.kk-tbl .r {{ text-align:right; }}
.kk-tbl-r {{ border-radius:14px; border-bottom:1px dashed #E6DCC9; animation: kkUp .5s cubic-bezier(.2,.7,.2,1) both;
  transition: background-color .25s ease, transform .25s ease; }}
.kk-tbl-r:last-child {{ border-bottom:none; }}
.kk-tbl-r:hover {{ background: rgba(136,144,99,.10); transform: translateX(3px); }}
.kk-tbl-r .who {{ display:flex; align-items:center; gap:.7rem; min-width:0; }}
.kk-tbl-r .who i {{ flex:none; width:36px; height:36px; border-radius:11px; display:flex; align-items:center; justify-content:center;
  font-style:normal; font-weight:800; background:{WARNA['bone']}; color:{WARNA['kombu']}; }}
.kk-tbl-r .who b {{ color:{WARNA['noir']}; margin-right:.35rem; }}
.kk-tbl-r .who > span {{ min-width:0; }}
.kk-tbl-r .who small {{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; display:block; font-size:.7rem; color:{WARNA['muted']}; letter-spacing:.02em; }}
.kk-tbl-r .m {{ white-space:nowrap; font-size:.85rem; color:{WARNA['muted']}; }}
.kk-tbl-r .tot {{ font-weight:800; color:{WARNA['kombu']}; white-space:nowrap; }}
.kk-mtd {{ font-style:normal; font-size:.74rem; font-weight:700; padding:.2rem .6rem; border-radius:999px;
  background:rgba(136,144,99,.16); color:{WARNA['kombu']}; white-space:nowrap; }}
[class*="st-key-pager"] [data-testid="stMarkdownContainer"] {{ margin-bottom:0 !important; }}
[class*="st-key-pager"] {{ margin-top:.6rem; }}
[data-testid="stElementContainer"]:has(.kk-js) {{ display:none; }}
.kk-note {{ font-size:.74rem; font-weight:600; color:{WARNA['moss']}; margin:-.55rem 0 .35rem; }}
.kk-pager {{ text-align:center; font-size:.85rem; font-weight:700; color:{WARNA['muted']}; line-height:38px; }}
.kk-trx {{ display:flex; align-items:center; gap:.9rem; padding:.7rem .6rem; border-radius:14px;
  border-bottom:1px dashed rgba(207,187,153,.7); transition: background .2s ease, transform .2s ease; }}
.kk-trx:last-child {{ border-bottom:none; }}
.kk-trx:hover {{ background: rgba(136,144,99,.10); transform: translateX(3px); }}
.kk-trx .av {{ width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center;
  background:{WARNA['bone']}; color:{WARNA['noir']}; font-family:'DM Serif Display',serif; font-size:1.15rem; flex:0 0 auto; }}
.kk-trx .info {{ flex:1; min-width:0; }}
.kk-trx .n {{ font-weight:700; color:{WARNA['noir']}; }}
.kk-trx .m {{ font-size:.78rem; color:{WARNA['muted']}; }}
.kk-trx .t {{ font-weight:800; color:{WARNA['kombu']}; white-space:nowrap; }}
.kk-line {{ display:flex; justify-content:space-between; padding:.45rem 0; color:{WARNA['ink']}; font-size:.95rem; }}
.kk-line.muted {{ color:{WARNA['muted']}; }}
.kk-line.total {{ border-top:1px dashed {WARNA['tan']}; margin-top:.4rem; padding-top:.8rem; font-weight:800; font-size:1.15rem; }}
.kk-line.total span:last-child {{ font-family:'DM Serif Display',serif; font-size:1.7rem; font-weight:400; color:{WARNA['kombu']}; }}
.kk-cart-item {{ display:flex; justify-content:space-between; gap:1rem; padding:.2rem 0; }}
.kk-cart-item .n {{ font-weight:700; color:{WARNA['noir']}; }}
.kk-cart-item .o {{ font-size:.8rem; color:{WARNA['muted']}; }}
.kk-cart-item .p {{ font-weight:700; color:{WARNA['kombu']}; white-space:nowrap; }}
.kk-empty {{ text-align:center; padding:2.4rem 1rem; color:{WARNA['muted']}; border:1px dashed {WARNA['tan']}; border-radius:18px; }}
.kk-empty .big {{ font-family:'DM Serif Display',serif; font-size:1.4rem; color:{WARNA['noir']}; }}

.kk-receipt {{ background:#FFFDF8; border-radius:18px; padding:1.6rem 1.6rem 1.2rem; box-shadow: 0 30px 60px -36px rgba(76,61,25,.6);
  border:1px solid {WARNA['bone']}; position:relative; }}
.kk-receipt {{ overflow-x:auto; border-top:6px solid {WARNA['kombu']}; }}
.kk-receipt .ln {{ font-family:'JetBrains Mono','Courier New',monospace; font-size:.84rem; line-height:1.55;
  color:{WARNA['ink']}; white-space:pre; }}
.kk-receipt .ln.b {{ font-weight:600; color:{WARNA['noir']}; }}

.kk-coin {{ display:inline-flex; flex-direction:column; align-items:center; justify-content:center; min-width:104px; padding:.7rem .8rem; margin:0 .5rem .5rem 0;
  border-radius:14px; background:{WARNA['bone']}; border:1px solid {WARNA['tan']}; }}
.kk-coin b {{ font-size:.95rem; color:{WARNA['noir']}; }} .kk-coin span {{ font-size:.75rem; color:{WARNA['muted']}; font-weight:600; }}

.kk-bar {{ margin-bottom:.85rem; }}
.kk-bar .top {{ display:flex; justify-content:space-between; gap:.75rem; font-size:.88rem; font-weight:600; color:{WARNA['ink']}; margin-bottom:.3rem; }}
.kk-bar .track {{ height:10px; border-radius:999px; background:{WARNA['bone']}; overflow:hidden; }}
.kk-bar .fill {{ height:100%; border-radius:999px; background: linear-gradient(90deg, {WARNA['kombu']}, {WARNA['moss']}); }}

.kk-brand {{ padding:.4rem .2rem 1.4rem; border-bottom:1px solid rgba(229,215,196,.12); margin-bottom:1.2rem; }}
.kk-brand .logo {{ font-family:'DM Serif Display',serif; font-size:1.9rem; color:{WARNA['bone']}; line-height:1; }}
.kk-brand .logo em {{ color:{WARNA['tan']}; }}
.kk-brand .tag {{ font-size:.72rem; letter-spacing:.18em; text-transform:uppercase; color:{WARNA['moss']}; font-weight:700; margin-top:.4rem; }}
/* --- kartu identitas mahasiswa di sidebar --- */
/* sidebar dibuat flex-column agar kartu identitas menempel di dasar */
[data-testid="stSidebarContent"] {{ display:flex; flex-direction:column; }}
[data-testid="stSidebarUserContent"] {{ flex:1; display:flex; flex-direction:column; padding-bottom:3.4rem !important; }}
[data-testid="stSidebarUserContent"] > div {{ flex:1; display:flex; flex-direction:column; }}
[data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] {{ flex:1; }}
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.kk-cal) {{ margin-top:auto; }}
.kk-cal {{ margin-top:1.5rem; padding:1rem 1rem .9rem; border-radius:16px;
  background: rgba(229,215,196,.06); border:1px solid rgba(229,215,196,.14); }}
.kk-cal .hd {{ display:flex; align-items:baseline; justify-content:space-between; gap:.6rem; margin-bottom:.75rem; }}
.kk-cal .bln {{ font-family:'DM Serif Display',serif; font-size:1.12rem; color:{WARNA['bone']}; line-height:1.1; }}
.kk-cal .hr {{ font-size:.68rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; color:{WARNA['moss']}; white-space:nowrap; }}
.kk-cal .gr {{ display:grid; grid-template-columns:repeat(7, 1fr); gap:3px; text-align:center; }}
.kk-cal .nm {{ font-size:.62rem; font-weight:800; letter-spacing:.06em; color:rgba(229,215,196,.45); padding-bottom:.3rem; }}
.kk-cal .tg {{ font-size:.76rem; font-weight:600; color:rgba(229,215,196,.78); line-height:1; padding:.42rem 0; border-radius:8px;
  transition: background .2s ease, color .2s ease; }}
.kk-cal .tg:hover {{ background:rgba(229,215,196,.1); }}
.kk-cal .tg.min {{ color:rgba(207,187,153,.55); }}
.kk-cal .tg.kosong {{ visibility:hidden; }}
.kk-cal .tg.ini {{ background:{WARNA['tan']}; color:{WARNA['kombu']}; font-weight:800;
  box-shadow:0 0 0 3px rgba(207,187,153,.22); animation: kkHari 2.4s ease-in-out infinite; }}
@keyframes kkHari {{ 0%,100% {{ box-shadow:0 0 0 3px rgba(207,187,153,.22); }} 50% {{ box-shadow:0 0 0 6px rgba(207,187,153,.08); }} }}

/* --- toolbar filter (Daftar Menu) --- */
[class*="st-key-toolbar"] {{ background:{WARNA['card']}; border:1px solid {WARNA['tan']}; border-radius:20px;
  padding:1rem 1.2rem 1.1rem; box-shadow: 0 18px 36px -30px rgba(76,61,25,.55); }}
[class*="st-key-toolbar"] [data-testid="stWidgetLabel"] p {{ font-size:.68rem; font-weight:800; letter-spacing:.16em;
  text-transform:uppercase; color:{WARNA['moss']}; }}
[class*="st-key-toolbar"] [data-baseweb="input"], [class*="st-key-toolbar"] [data-baseweb="select"] > div {{
  background:{WARNA['paper']} !important; border-radius:999px !important; min-height:46px; }}
[class*="st-key-toolbar"] [data-baseweb="input"]:focus-within {{ box-shadow: 0 0 0 3px rgba(136,144,99,.25); }}
.kk-result {{ display:flex; align-items:center; gap:.6rem; margin:1.1rem 0 1rem; font-size:.85rem; color:{WARNA['muted']}; }}
.kk-result b {{ color:{WARNA['noir']}; }}
.kk-chip {{ display:inline-flex; align-items:center; gap:.35rem; font-size:.75rem; font-weight:700; padding:.25rem .7rem;
  border-radius:999px; background:rgba(136,144,99,.16); color:{WARNA['kombu']}; }}
/* ======================================================================
   ANIMASI, TRANSISI & HOVER
   ====================================================================== */
@keyframes kkUp {{ from {{ opacity:0; transform: translateY(14px); }} to {{ opacity:1; transform:none; }} }}
@keyframes kkFade {{ from {{ opacity:0; }} to {{ opacity:1; }} }}
@keyframes kkGrow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes kkPop {{ 0% {{ transform: scale(.96); opacity:0; }} 100% {{ transform: scale(1); opacity:1; }} }}

/* rerun Streamlit tidak lagi membuat konten 'pudar' (stale) */
[data-stale="true"], .stale-element {{ opacity: 1 !important; transition: none !important; }}

/* masuk halaman: konten muncul berurutan (stagger) */
.kk-head, .kk-hero {{ animation: kkUp .6s cubic-bezier(.2,.7,.2,1) both; }}
.kk-stat, .kk-sesi, .kk-card, .kk-receipt {{ animation: kkUp .55s cubic-bezier(.2,.7,.2,1) both; }}
[data-testid="stColumn"]:nth-child(1) .kk-stat, [data-testid="stColumn"]:nth-child(1) .kk-card, [data-testid="stColumn"]:nth-child(1) .kk-sesi {{ animation-delay: .06s; }}
[data-testid="stColumn"]:nth-child(2) .kk-stat, [data-testid="stColumn"]:nth-child(2) .kk-card, [data-testid="stColumn"]:nth-child(2) .kk-sesi {{ animation-delay: .12s; }}
[data-testid="stColumn"]:nth-child(3) .kk-stat, [data-testid="stColumn"]:nth-child(3) .kk-card, [data-testid="stColumn"]:nth-child(3) .kk-sesi {{ animation-delay: .18s; }}
[data-testid="stColumn"]:nth-child(4) .kk-stat, [data-testid="stColumn"]:nth-child(4) .kk-card {{ animation-delay: .24s; }}
[class*="st-key-panel"], [class*="st-key-toolbar"], [data-testid="stForm"] {{ animation: kkUp .6s .08s cubic-bezier(.2,.7,.2,1) both; }}
[data-testid="stDataFrame"] {{ animation: kkFade .6s .15s both; }}
.kk-bar .fill {{ transform-origin: left; animation: kkGrow .9s .2s cubic-bezier(.2,.7,.2,1) both; }}
.kk-coin {{ animation: kkPop .4s cubic-bezier(.2,.7,.2,1) both; }}
.kk-cart-item {{ animation: kkFade .35s ease both; }}

/* hover */
.kk-stat, .kk-sesi, .kk-coin {{ transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease; }}
.kk-stat:hover, .kk-sesi:hover {{ transform: translateY(-3px); border-color:{WARNA['moss']};
  box-shadow: 0 22px 40px -30px rgba(76,61,25,.7); }}
.kk-coin:hover {{ transform: translateY(-2px) rotate(-1deg); border-color:{WARNA['moss']}; }}
.kk-card:hover {{ border-color:{WARNA['moss']}; }}
.kk-card .art svg {{ transition: transform .45s cubic-bezier(.2,.7,.2,1); }}
.kk-card:hover .art svg {{ transform: translateY(-4px) scale(1.08) rotate(-4deg); }}
.kk-card .art:before {{ transition: transform .6s cubic-bezier(.2,.7,.2,1); }}
.kk-card:hover .art:before {{ transform: scale(1.25); }}
.kk-pill {{ transition: background .25s ease; }} .kk-pill:hover {{ background: rgba(229,215,196,.22); }}
.kk-tag, .kk-chip {{ transition: background .2s ease; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ box-shadow: 0 10px 22px -12px rgba(53,64,36,.8); }}
.stButton > button:active {{ transform: translateY(0) scale(.98); }}
[data-baseweb="input"], [data-baseweb="select"] > div {{ transition: box-shadow .2s ease, border-color .2s ease; }}
[data-baseweb="input"]:hover, [data-baseweb="select"] > div:hover {{ border-color:{WARNA['moss']} !important; }}

/* navigasi sidebar: transisi halus saat berpindah */
[data-testid="stSidebar"] [role="radiogroup"] label {{
  transition: background .35s cubic-bezier(.2,.7,.2,1), box-shadow .35s cubic-bezier(.2,.7,.2,1),
              padding .35s cubic-bezier(.2,.7,.2,1); }}
[data-testid="stSidebar"] [role="radiogroup"] label p {{ transition: color .3s ease; }}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ padding-left: 20px; }}
[data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {{ padding-left: 22px; }}

/* tile member di panel pelanggan */
[class*="st-key-member-tile"] {{ background:{WARNA['paper']}; border:1px solid {WARNA['tan']}; border-radius:16px;
  padding:.7rem .9rem .7rem 1rem; transition: border-color .25s ease, background .25s ease; }}
[class*="st-key-member-tile"]:hover {{ border-color:{WARNA['moss']}; }}
[class*="st-key-member-tile"]:has(input:checked) {{ background: rgba(136,144,99,.14); border-color:{WARNA['moss']}; }}
.kk-member {{ padding:.15rem 0; line-height:1.35; }}
.kk-member b {{ display:block; color:{WARNA['noir']}; font-size:.95rem; margin-bottom:.15rem; }}
.kk-member span {{ display:block; font-size:.78rem; color:{WARNA['muted']}; }}
[class*="st-key-member-tile"] {{ padding:.85rem 1rem .85rem 1.1rem !important; }}
[class*="st-key-member-tile"] [data-testid="stMarkdownContainer"] {{ margin-bottom:0 !important; }}
[class*="st-key-member-tile"] [data-testid="stHorizontalBlock"] {{ align-items:center; }}
[class*="st-key-member-tile"] [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] {{ align-items:flex-end; }}
[class*="st-key-member-tile"] [data-testid="stCheckbox"] label {{ margin:0; transform: scale(1.15); transform-origin:right center; }}

/* ======================================================================
   TOMBOL SELECT (segmented control) + pill aktif yang bergeser
   ====================================================================== */
[data-testid="stButtonGroup"] [role="radiogroup"] {{
  --n:3; --gap:6px; position:relative; display:grid !important; width:100%;
  grid-template-columns: repeat(var(--n), minmax(0, 1fr)); gap:var(--gap); padding:5px;
  background:{WARNA['paper']}; border:1px solid {WARNA['tan']}; border-radius:16px; }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(2):last-of-type) {{ --n:2; }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(4)) {{ --n:4; }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(5)) {{ --n:5; }}
[data-testid="stButtonGroup"] [role="radiogroup"]::before {{
  content:""; position:absolute; top:5px; bottom:5px; left:5px; z-index:0; border-radius:11px;
  width: calc((100% - 10px - (var(--n) - 1) * var(--gap)) / var(--n));
  background:{WARNA['kombu']}; box-shadow: 0 8px 18px -10px rgba(53,64,36,.9);
  opacity:0; transition: transform .5s cubic-bezier(.65,0,.35,1), opacity .25s ease; }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button[aria-checked="true"])::before {{ opacity:1; }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(2)[aria-checked="true"])::before {{ transform: translateX(calc(100% + var(--gap))); }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(3)[aria-checked="true"])::before {{ transform: translateX(calc(200% + 2 * var(--gap))); }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(4)[aria-checked="true"])::before {{ transform: translateX(calc(300% + 3 * var(--gap))); }}
[data-testid="stButtonGroup"] [role="radiogroup"]:has(> button:nth-of-type(5)[aria-checked="true"])::before {{ transform: translateX(calc(400% + 4 * var(--gap))); }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button {{
  position:relative; z-index:1; width:100%; min-height:40px; min-width:0; padding:0 .7rem; margin:0; overflow:hidden;
  background:transparent !important; border:1px solid transparent !important; border-radius:11px !important;
  color:{WARNA['ink']}; font-weight:600; box-shadow:none;
  transition: color .3s ease, background-color .3s ease, border-color .3s ease, transform .15s ease; }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button p {{ font-weight:600; white-space:nowrap; transition: color .3s ease;
  overflow:hidden; text-overflow:ellipsis; max-width:100%; }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button > div {{ min-width:0; max-width:100%; }}
@media (max-width: 1360px) {{
  [data-testid="stButtonGroup"] [role="radiogroup"] > button {{ padding:0 .4rem; }}
  [data-testid="stButtonGroup"] [role="radiogroup"] > button p {{ font-size:.86rem; }} }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button:not([aria-checked="true"]):hover {{ background:rgba(207,187,153,.32) !important; }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button:active {{ transform: scale(.97); }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button[aria-checked="true"] {{
  background:transparent !important; border-color:transparent !important; color:{WARNA['bone']} !important; transform:none; }}
[data-testid="stButtonGroup"] [role="radiogroup"] > button[aria-checked="true"] p {{ color:{WARNA['bone']} !important; }}

/* ======================================================================
   KARTU PRODUK YANG BISA DIKLIK (tombol transparan menutupi kartu)
   ====================================================================== */
[class*="st-key-pcard-"] {{ position:relative; gap:0 !important; height:100%; margin-bottom:1.25rem; }}
[class*="st-key-pcard-"] [data-testid="stMarkdownContainer"],
[class*="st-key-pcard-"] [data-testid="stMarkdown"] {{ margin-bottom:0 !important; }}
[class*="st-key-pcard-"] [data-testid="stElementContainer"]:has(.stButton) {{
  position:absolute !important; inset:0; z-index:3; width:100% !important; margin:0; }}
[class*="st-key-pcard-"] .stButton, [class*="st-key-pcard-"] .stButton > button {{ width:100%; height:100%; }}
[class*="st-key-pcard-"] .stButton > button {{ opacity:0; cursor:pointer; border-radius:22px !important; }}
[class*="st-key-pcard-"]:hover .kk-card {{ transform: translateY(-4px); border-color:{WARNA['moss']};
  box-shadow: 0 26px 44px -28px rgba(76,61,25,.65); }}
[class*="st-key-pcard-"]:hover .kk-card .art svg {{ transform: translateY(-4px) scale(1.08) rotate(-4deg); }}
[class*="st-key-pcard-"]:hover .kk-card .art:before {{ transform: scale(1.25); }}
[class*="st-key-pcard-"]:active .kk-card {{ transform: translateY(-1px) scale(.985); }}
[class*="st-key-pcard-"]:has(button:focus-visible) .kk-card {{ outline: 2px solid {WARNA['moss']}; outline-offset:3px; }}
.kk-card .add {{ position:absolute; top:12px; right:12px; z-index:2; display:flex; align-items:center; gap:.3rem;
  padding:.32rem .7rem; border-radius:999px; background:{WARNA['kombu']}; color:{WARNA['bone']}; font-size:.75rem; font-weight:700;
  opacity:0; transform: translateY(-4px) scale(.9); transition: opacity .25s ease, transform .3s cubic-bezier(.2,.7,.2,1); }}
[class*="st-key-pcard-"]:hover .kk-card .add {{ opacity:1; transform:none; }}
.kk-card.habis {{ opacity:.55; filter: grayscale(.4); }}
.kk-card.compact {{ padding:1rem 1rem .9rem; border-radius:20px; }}
.kk-card.compact .art {{ height:84px; margin-bottom:.8rem; border-radius:14px; }}
.kk-card.compact .art svg {{ width:42px; height:42px; }}
.kk-card.compact .name {{ font-size:1.12rem; height:2.6rem; margin-bottom:.45rem; }}
.kk-card.compact .price {{ font-size:1rem; }}
.kk-card.compact .row {{ flex-direction:column; align-items:flex-start; gap:.1rem; }}

/* ======================================================================
   POPUP / DIALOG
   ====================================================================== */
@keyframes kkDialog {{ from {{ opacity:0; transform: translateY(18px) scale(.97); }} to {{ opacity:1; transform:none; }} }}
[data-testid="stDialog"] [role="dialog"] {{ background:{WARNA['card']} !important; border:1px solid {WARNA['tan']};
  border-radius:26px !important; box-shadow: 0 50px 100px -40px rgba(43,35,18,.7) !important;
  animation: kkDialog .38s cubic-bezier(.2,.8,.2,1) both; }}
[data-testid="stDialog"] [role="dialog"] h2, [data-testid="stDialog"] [role="dialog"] h2 * {{
  font-family:'DM Serif Display',serif !important; font-weight:400 !important; color:{WARNA['noir']}; font-size:1.6rem; }}
.kk-dlg-art {{ height:150px; border-radius:18px; display:flex; align-items:center; justify-content:center; margin-bottom:1rem;
  position:relative; overflow:hidden; }}
.kk-dlg-art svg {{ width:70px; height:70px; animation: kkFloat 3s ease-in-out infinite; }}
@keyframes kkFloat {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-6px); }} }}
.kk-dlg-art.mkn {{ background: linear-gradient(135deg, {WARNA['tan']}, {WARNA['bone']}); }}
.kk-dlg-art.mnm {{ background: linear-gradient(135deg, {WARNA['moss']}, #B4B98F); }}
.kk-dlg-meta {{ display:flex; justify-content:space-between; align-items:center; margin-bottom:.9rem; }}
.kk-dlg-meta .price {{ font-family:'DM Serif Display',serif; font-size:1.5rem; color:{WARNA['kombu']}; }}

/* ======================================================================
   TABS
   ====================================================================== */
[data-testid="stTabs"] [role="tablist"] {{ display:inline-flex; gap:4px; padding:5px; width:fit-content !important; max-width:100%;
  background:{WARNA['paper']}; border:1px solid {WARNA['tan']}; border-radius:16px; margin-bottom:1.1rem; }}
[data-testid="stTab"] {{ position:relative; height:auto; padding:.55rem 1.15rem; border-radius:11px; cursor:pointer;
  background:transparent; transition: background-color .25s ease; }}
[data-testid="stTab"] [data-testid="stMarkdownContainer"] {{ position:relative; z-index:1; }}
[data-testid="stTab"] p {{ font-weight:700; color:{WARNA['muted']}; transition: color .35s ease; }}
[data-testid="stTab"]:not([aria-selected="true"]):hover {{ background: rgba(207,187,153,.32); }}
[data-testid="stTab"][aria-selected="true"] p {{ color:{WARNA['bone']}; }}
[data-testid="stTab"] .react-aria-SelectionIndicator {{ top:0; left:0; bottom:auto; width:100% !important; height:100% !important;
  z-index:0; border-radius:11px; background:{WARNA['kombu']} !important; box-shadow: 0 8px 18px -10px rgba(53,64,36,.9);
  transition: translate .5s cubic-bezier(.65,0,.35,1), width .5s cubic-bezier(.65,0,.35,1) !important; }}
[data-testid="stTabs"] [role="tablist"] + *, [data-testid="stTabs"] [data-baseweb="tab-border"] {{ }}
[data-testid="stTabPanel"] {{ animation: kkUp .45s cubic-bezier(.2,.7,.2,1) both; }}

/* ======================================================================
   KERANJANG: kontrol jumlah & uang cepat
   ====================================================================== */
[class*="st-key-qty-"] .stButton > button {{ min-height:30px; height:30px; min-width:0; width:100%; padding:0; border-radius:9px;
  background:{WARNA['paper']}; border:1px solid {WARNA['tan']}; font-weight:800; color:{WARNA['kombu']}; }}
[class*="st-key-qty-"] .stButton > button:hover {{ border-color:{WARNA['moss']}; background:#FFFDF8; }}
[class*="st-key-qty-"] .stButton > button p {{ font-size:.95rem; line-height:1; }}
[class*="st-key-qty-"] {{ margin-top:-.35rem; }}
.kk-qty {{ text-align:center; font-weight:800; color:{WARNA['noir']}; font-size:1rem; line-height:30px; }}
[class*="st-key-qty-"] [data-testid="stMarkdownContainer"] {{ margin-bottom:0 !important; }}
[class*="st-key-qty-"] [data-testid="stElementContainer"]:has(.kk-qty) {{ display:flex; align-items:center; }}
[class*="st-key-qty-"] [data-testid="stColumn"]:last-child .stButton > button:hover {{ border-color:#B4533A; color:#B4533A; }}
[class*="st-key-cepat"] .stButton > button {{ min-height:34px; min-width:0; padding:0 .15rem; border-radius:10px; font-size:.82rem;
  background:{WARNA['paper']}; border:1px solid {WARNA['tan']}; color:{WARNA['ink']}; font-weight:700; }}
[class*="st-key-cepat"] [data-testid="stHorizontalBlock"] {{ gap:.4rem; }}
[class*="st-key-cepat"] .stButton > button:hover {{ border-color:{WARNA['moss']}; background:#FFFDF8; }}

/* ======================================================================
   GRAFIK: panel & tooltip
   ====================================================================== */
.kk-chart-head {{ display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; margin-bottom:.4rem; }}
.kk-chart-head .big {{ font-family:'DM Serif Display',serif; font-size:1.7rem; color:{WARNA['noir']}; line-height:1.1; margin-top:.2rem; }}
.kk-delta {{ display:inline-flex; align-items:center; gap:.25rem; font-size:.78rem; font-weight:800; padding:.25rem .6rem; border-radius:999px; }}
.kk-delta.up {{ background: rgba(136,144,99,.2); color:{WARNA['kombu']}; }}
.kk-delta.down {{ background: rgba(76,61,25,.12); color:{WARNA['noir']}; }}
.kk-tag.demo {{ background: transparent; border:1px dashed {WARNA['tan']}; color:{WARNA['muted']}; }}
[data-testid="stVegaLiteChart"] {{ animation: kkFade .7s .15s both; }}
#vg-tooltip-element.vg-tooltip {{ font-family:'Manrope',sans-serif !important; background:{WARNA['ink']} !important; border:none !important;
  border-radius:12px !important; padding:10px 12px !important; box-shadow: 0 18px 36px -16px rgba(43,35,18,.7) !important; }}
#vg-tooltip-element.vg-tooltip td.key {{ color:{WARNA['tan']} !important; font-weight:600; padding-right:10px; }}
#vg-tooltip-element.vg-tooltip td.value {{ color:{WARNA['bone']} !important; font-weight:700; }}

/* ======================================================================
   ANIMASI SAAT SCROLL (scroll-driven, browser yang mendukung)
   ====================================================================== */
@keyframes kkReveal {{ from {{ opacity:0; translate: 0 42px; scale: .98; }} to {{ opacity:1; translate: none; scale: none; }} }}
@supports (animation-timeline: view()) {{
  [data-testid="stMainBlockContainer"] [data-testid="stLayoutWrapper"],
  [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:not(:has(.kk-loader)) {{
    animation: kkReveal linear both; animation-timeline: view(); animation-range: entry 0% entry 90%; }}
}}

/* ======================================================================
   DROPDOWN (selectbox popover)
   ====================================================================== */
@keyframes kkDrop {{ from {{ opacity:0; transform: translateY(-6px) scale(.98); }} to {{ opacity:1; transform:none; }} }}
[data-testid="stSelectboxVirtualDropdown"] {{
  background:{WARNA['card']} !important; border:1px solid {WARNA['tan']}; border-radius:16px !important;
  box-shadow: 0 28px 56px -24px rgba(76,61,25,.55), 0 2px 6px rgba(76,61,25,.08) !important;
  padding:6px !important; }}
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"] {{ animation: kkDrop .22s cubic-bezier(.2,.7,.2,1) both; }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"] {{
  border-radius:10px; margin:2px 0; padding-left:14px !important; padding-right:36px !important; position:relative;
  color:{WARNA['ink']}; font-weight:500; cursor:pointer;
  transition: background .18s ease, color .18s ease, padding .2s cubic-bezier(.2,.7,.2,1); }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover {{
  background: rgba(136,144,99,.16) !important; color:{WARNA['kombu']}; padding-left:18px !important; }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] {{
  background:{WARNA['kombu']} !important; color:{WARNA['bone']} !important; font-weight:700; }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"]:after {{
  content:""; position:absolute; right:14px; top:50%; width:6px; height:11px; margin-top:-7px;
  border: solid {WARNA['tan']}; border-width:0 2px 2px 0; transform: rotate(45deg); }}
[data-testid="stSelectboxVirtualDropdown"] [role="option"] [data-item-hl] {{ color: inherit; background: transparent !important; padding-left:0 !important; padding-right:0 !important; box-shadow:none !important; }}
[data-testid="stSelectboxVirtualDropdown"] ::-webkit-scrollbar {{ width:8px; }}
[data-testid="stSelectboxVirtualDropdown"] ::-webkit-scrollbar-thumb {{ background:{WARNA['tan']}; border-radius:8px; }}
/* panah dropdown berputar saat dibuka */
[data-baseweb="select"] svg, [data-testid="stSelectbox"] svg {{ transition: transform .25s cubic-bezier(.2,.7,.2,1); color:{WARNA['moss']}; }}
[data-testid="stSelectbox"] [aria-expanded="true"] svg {{ transform: rotate(180deg); }}

/* ======================================================================
   LOADING SCREEN (pixel coffee)
   ====================================================================== */
.kk-loader {{ position:fixed; inset:0; z-index:999999; display:flex; flex-direction:column; align-items:center;
  justify-content:center; gap:22px; background:
  radial-gradient(700px 420px at 50% 45%, {WARNA['bone']}, {WARNA['paper']} 70%);
  animation: kkLoaderOut .7s cubic-bezier(.4,0,.2,1) 2.9s forwards; }}
@keyframes kkLoaderOut {{ to {{ opacity:0; visibility:hidden; transform: scale(1.02); }} }}
.kk-loader svg {{ width:176px; height:176px; image-rendering: pixelated; }}
.kk-loader .liquid {{ animation: kkFill 2.8s steps(13, end) infinite; }}
@keyframes kkFill {{ 0% {{ transform: translateY(13px); }} 70%, 100% {{ transform: translateY(0); }} }}
.kk-loader .wave {{ animation: kkWave .6s steps(4) infinite; }}
@keyframes kkWave {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-4px); }} }}
.kk-loader .steam rect {{ animation: kkSteam 1.6s steps(6) infinite; opacity:0; }}
.kk-loader .steam rect:nth-child(2) {{ animation-delay:.5s; }} .kk-loader .steam rect:nth-child(3) {{ animation-delay:1s; }}
@keyframes kkSteam {{ 0% {{ opacity:0; transform: translateY(0); }} 30% {{ opacity:1; }} 100% {{ opacity:0; transform: translateY(-6px); }} }}
.kk-loader .txt {{ font-family:'Silkscreen', monospace; font-size:1.25rem; color:{WARNA['noir']}; letter-spacing:.06em;
  display:flex; align-items:center; gap:10px; }}
.kk-loader .dots span {{ display:inline-block; width:8px; height:8px; background:{WARNA['noir']}; margin-left:6px;
  animation: kkDot 1.2s steps(1) infinite; }}
.kk-loader .dots span:nth-child(2) {{ animation-delay:.2s; }} .kk-loader .dots span:nth-child(3) {{ animation-delay:.4s; }}
@keyframes kkDot {{ 0%, 60% {{ opacity:.2; }} 30% {{ opacity:1; }} }}
.kk-loader .sub {{ font-size:.75rem; letter-spacing:.24em; text-transform:uppercase; color:{WARNA['moss']}; font-weight:700; }}

@media (prefers-reduced-motion: reduce) {{
  *, *:before, *:after {{ animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition: none !important; }}
}}
</style>
"""


# Ikon garis (SVG) per jenis menu. Key-nya berasal dari method ikon()
# yang di-override oleh class Makanan dan Minuman (polimorfisme).
_GARIS = 'fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"'
IKON_SVG: dict = {
    "makanan": (f'<svg viewBox="0 0 48 48" style="color:{WARNA["noir"]}" {_GARIS}>'
                '<path d="M6 24h36a18 18 0 0 1-36 0z"/><path d="M14 42h20"/>'
                '<path d="M17 17c0-3 3-3 3-6M24 17c0-3 3-3 3-6M31 17c0-3 3-3 3-6"/></svg>'),
    "minuman": (f'<svg viewBox="0 0 48 48" style="color:{WARNA["kombu"]}" {_GARIS}>'
                '<path d="M9 18h26v12a10 10 0 0 1-10 10h-6A10 10 0 0 1 9 30z"/>'
                '<path d="M35 21h3a5 5 0 0 1 0 10h-3"/><path d="M6 44h32"/>'
                '<path d="M16 6c0 3-3 3-3 6M23 6c0 3-3 3-3 6M30 6c0 3-3 3-3 6"/></svg>'),
    "umum": f'<svg viewBox="0 0 48 48" {_GARIS}><circle cx="24" cy="24" r="14"/></svg>',
}


# Format ribuan saat mengetik (sisi browser). Berlaku untuk semua input yang
# labelnya berakhiran "(Rp)". Python tetap membaca nilainya lewat angka_dari_teks().
JS_RUPIAH = """
<div class="kk-js"></div>
<script>
(() => {
  if (window.__kkRupiah) return;
  window.__kkRupiah = true;
  const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set;
  document.addEventListener("input", (ev) => {
    const el = ev.target;
    if (!(el instanceof HTMLInputElement) || ev.kkFormat) return;
    if (!(el.getAttribute("aria-label") || "").trim().endsWith("(Rp)")) return;
    const lama = el.value;
    const caret = el.selectionStart ?? lama.length;
    const digitKiri = lama.slice(0, caret).replace(/\\D/g, "").length;
    const angka = lama.replace(/\\D/g, "").replace(/^0+(?=\\d)/, "");
    const baru = angka.replace(/\\B(?=(\\d{3})+(?!\\d))/g, ".");
    if (baru === lama) return;
    setter.call(el, baru);
    let pos = 0, hitung = 0;
    while (pos < baru.length && hitung < digitKiri) { if (/\\d/.test(baru[pos])) hitung++; pos++; }
    el.setSelectionRange(pos, pos);
    const e2 = new Event("input", { bubbles: true });
    e2.kkFormat = true;
    el.dispatchEvent(e2);
  }, true);
})();
</script>
"""


def pasang_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    st.html(JS_RUPIAH, unsafe_allow_javascript=True)


def _e(teks) -> str:
    """Escape teks agar aman disisipkan ke HTML."""
    return html.escape(str(teks))


def judul_halaman(eyebrow: str, judul: str, sub: str = "") -> None:
    st.markdown(
        f'<div class="kk-head"><div class="kk-eyebrow">{_e(eyebrow)}</div>'
        f'<div class="kk-title">{judul}</div>'
        f'<div class="kk-sub">{_e(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def kartu_statistik(label: str, nilai: str, catatan: str = "", gelap: bool = False) -> None:
    kelas = "kk-stat dark" if gelap else "kk-stat"
    st.markdown(
        f'<div class="{kelas}"><div class="lbl">{_e(label)}</div>'
        f'<div class="val">{_e(nilai)}</div><div class="note">{_e(catatan)}</div></div>',
        unsafe_allow_html=True,
    )


def kartu_menu(menu, ringkas: bool = False, bisa_klik: bool = False) -> str:
    """Menghasilkan HTML kartu menu. Isi kartu ditentukan oleh polimorfisme:
    ikon(), kategori(), label_atribut() berbeda untuk Makanan & Minuman."""
    kelas_art = "mkn" if menu.kategori() == "Makanan" else "mnm"
    if menu.stok == 0:
        tag_stok = '<span class="flag off">Habis</span>'
    elif menu.stok_menipis():
        tag_stok = '<span class="flag warn">Stok menipis</span>'
    else:
        tag_stok = ""
    kelas = "kk-card" + (" compact" if ringkas else "") + (" habis" if menu.stok == 0 else "")
    badge = '<div class="add">+ Tambah</div>' if bisa_klik and menu.stok > 0 else ""
    return (
        f'<div class="{kelas}">{badge}<div class="art {kelas_art}">{tag_stok}{IKON_SVG[menu.ikon()]}</div>'
        f'<div class="code">{_e(menu.kode)} · {_e(menu.kategori().upper())}</div>'
        f'<div class="name">{_e(menu.nama)}</div>'
        f'<div class="tags"><span class="kk-tag">{_e(menu.label_atribut())}</span></div>'
        f'<div class="row"><div class="price">{format_rupiah(menu.harga)}</div>'
        f'<div class="stock">Stok {menu.stok}</div></div></div>'
    )


def seni_dialog(menu) -> str:
    kelas_art = "mkn" if menu.kategori() == "Makanan" else "mnm"
    return f'<div class="kk-dlg-art {kelas_art}">{IKON_SVG[menu.ikon()]}</div>'


def kepala_grafik(eyebrow: str, angka: str = "", delta: float | None = None,
                  ket_delta: str = "", demo: bool = False) -> str:
    """Judul panel grafik: label kecil, angka besar, badge perubahan, tag data demo."""
    kanan = ""
    if delta is not None:
        naik = delta >= 0
        panah = "▲" if naik else "▼"
        kanan += (f'<span class="kk-delta {"up" if naik else "down"}">{panah} {abs(delta):.0%}'
                  f' <span style="font-weight:600">{_e(ket_delta)}</span></span>')
    if demo:
        kanan += ' <span class="kk-tag demo">Data demo</span>'
    besar = f'<div class="big">{_e(angka)}</div>' if angka else ""
    return (f'<div class="kk-chart-head"><div><div class="kk-eyebrow">{_e(eyebrow)}</div>{besar}</div>'
            f'<div style="text-align:right">{kanan}</div></div>')


def struk_html(teks: str) -> str:
    """Struk teks -> HTML per baris (agar spasi & baris baru tidak hilang)."""
    baris_html = []
    for baris in teks.split("\n"):
        tebal = " b" if baris.startswith(("TOTAL", "KOPIKITA")) else ""
        baris_html.append(f'<div class="ln{tebal}">{_e(baris) or "&nbsp;"}</div>')
    return '<div class="kk-receipt">' + "".join(baris_html) + "</div>"


def grafik_terlaris(data: list) -> str:
    """Bar chart sederhana dari list (nama, jumlah) yang sudah terurut."""
    if not data:
        return ""
    maks = data[0][1] or 1
    html_bar = ""
    for nama, qty in data:
        lebar = qty / maks * 100                         # operator aritmatika
        html_bar += (f'<div class="kk-bar"><div class="top"><span>{_e(nama)}</span><span>{qty}</span></div>'
                     f'<div class="track"><div class="fill" style="width:{lebar:.0f}%"></div></div></div>')
    return html_bar


def baris_transaksi(trx: dict) -> str:
    inisial = (trx["pelanggan"][:1] or "?").upper()
    member = '<span class="kk-tag">Member</span>' if trx["member"] == "Ya" else ""
    return (f'<div class="kk-trx"><div class="av">{_e(inisial)}</div>'
            f'<div class="info"><div class="n">{_e(trx["pelanggan"])} {member}</div>'
            f'<div class="m">{_e(trx["waktu"][:16])} · {_e(trx["metode"])} · {_e(trx["jumlah_barang"])} item</div></div>'
            f'<div class="t">{format_rupiah(int(trx["total"]))}</div></div>')


def tabel_transaksi(daftar: list) -> str:
    """Tabel riwayat dalam HTML: ikut scroll halaman dan tiap baris punya animasi masuk."""
    kepala = ('<div class="kk-tbl-h"><span>Pelanggan</span><span>Waktu</span><span>Metode</span>'
              '<span class="r">Item</span><span class="r">Total</span></div>')
    baris = ""
    for i, t in enumerate(daftar):                          # [Sesi 10] looping baris tabel
        inisial = (t["pelanggan"][:1] or "?").upper()
        member = '<span class="kk-tag">Member</span>' if t["member"] == "Ya" else ""
        baris += (
            f'<div class="kk-tbl-r" style="animation-delay:{i * 35}ms">'
            f'<span class="who"><i>{_e(inisial)}</i><span><b>{_e(t["pelanggan"])}</b>{member}'
            f'<small>{_e(t["kode"])}</small></span></span>'
            f'<span class="m">{_e(t["waktu"][8:10])}/{_e(t["waktu"][5:7])} · {_e(t["waktu"][11:16])}</span>'
            f'<span><em class="kk-mtd">{_e(t["metode"])}</em></span>'
            f'<span class="r">{_e(t["jumlah_barang"])}</span>'
            f'<span class="r tot">{format_rupiah(int(t["total"]))}</span></div>'
        )
    return f'<div class="kk-tbl">{kepala}{baris}</div>'


def baris_harga(label: str, nilai: str, kelas: str = "") -> str:
    return f'<div class="kk-line {kelas}"><span>{_e(label)}</span><span>{_e(nilai)}</span></div>'


def _px(x: int, y: int, w: int, h: int, warna: str) -> str:
    """Satu 'pixel' (persegi) untuk gambar pixel-art SVG."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{warna}"/>'


def layar_loading() -> None:
    """Loading screen: cangkir kopi pixel-art yang terisi + uap mengepul."""
    garis, kopi, crema, tatak = "#2B2312", WARNA["noir"], WARNA["tan"], WARNA["kombu"]
    # Kontur cangkir (dibangun dari list persegi -> looping + array)
    kontur = [(7, 10, 15, 1), (6, 11, 1, 12), (22, 11, 1, 12), (7, 23, 1, 1), (21, 23, 1, 1),
              (8, 24, 1, 1), (20, 24, 1, 1), (9, 25, 11, 1),
              (23, 13, 3, 1), (26, 14, 1, 4), (23, 18, 3, 1)]
    svg_kontur = "".join(_px(*k, garis) for k in kontur)
    gelombang = "".join(_px(x, 12, 2, 1, crema) for x in range(-4, 34, 4))
    cairan = (f'<g class="liquid"><g class="wave">{gelombang}</g>'
              f'{_px(-4, 13, 40, 1, crema)}{_px(-4, 14, 40, 14, kopi)}</g>')
    uap = ('<g class="steam">' + _px(10, 6, 1, 2, WARNA["moss"]) + _px(14, 4, 1, 3, WARNA["moss"])
           + _px(18, 6, 1, 2, WARNA["moss"]) + "</g>")
    svg = (
        '<svg viewBox="0 0 32 32" shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">'
        '<defs><clipPath id="kk-cup"><path d="M7 11H22V23H21V24H20V25H9V24H8V23H7Z"/></clipPath></defs>'
        f'{uap}<g clip-path="url(#kk-cup)">{_px(0, 0, 32, 32, "#FBF7F0")}{cairan}</g>'
        f'{svg_kontur}{_px(4, 26, 24, 1, tatak)}{_px(6, 27, 20, 1, tatak)}</svg>'
    )
    st.markdown(
        f'<div class="kk-loader">{svg}<div class="txt">Loading'
        '<span class="dots"><span></span><span></span><span></span></span></div>'
        '<div class="sub">KopiKita · Point of Sale</div></div>',
        unsafe_allow_html=True,
    )


NAMA_HARI_PENDEK: tuple = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")
NAMA_HARI: tuple = ("Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu")


def kalender_mini(hari_ini: datetime) -> str:
    """Kalender bulan berjalan untuk sidebar; tanggal hari ini ditandai."""
    # [Sesi 11] monthdayscalendar() mengembalikan list 2 dimensi: minggu x 7 hari
    minggu_minggu = calendar.Calendar(firstweekday=0).monthdayscalendar(hari_ini.year, hari_ini.month)
    sel = [f'<div class="nm">{n}</div>' for n in NAMA_HARI_PENDEK]
    # [Sesi 10] nested loop: tiap minggu, lalu tiap hari dalam minggu itu
    for minggu in minggu_minggu:
        for i, tgl in enumerate(minggu):
            if tgl == 0:                                  # [Sesi 9] sel kosong di luar bulan ini
                sel.append('<div class="tg kosong">0</div>')
            else:
                kelas = "tg ini" if tgl == hari_ini.day else ("tg min" if i == 6 else "tg")
                sel.append(f'<div class="{kelas}">{tgl}</div>')
    judul = f"{NAMA_BULAN[hari_ini.month - 1]} {hari_ini.year}"
    hari = f"{NAMA_HARI[hari_ini.weekday()]}, {hari_ini.day}"
    return (f'<div class="kk-cal"><div class="hd"><div class="bln">{judul}</div>'
            f'<div class="hr">{hari}</div></div><div class="gr">{"".join(sel)}</div></div>')
