import re
# -*- coding: utf-8 -*-
import os, re, json, hashlib, html as H
from urllib.parse import quote
from content import *
import fx as FX
import tools as TLS
from blog import POSTS
from blog_i18n import POSTS_L
from cities_i18n import CITIES_L
from cities import CITIES
from ui2 import TX, GS

BASE = "https://www.hobbywerkstatt-oestrich-winkel.de/"
OUT = "site"
ENDPOINT = open("endpoint.txt").read().strip() if os.path.exists("endpoint.txt") else ""
e = lambda s: H.escape(str(s), quote=True)
def up(c): return "" if c == "de" else "../"
def pre(c): return "" if c == "de" else c + "/"
def url(c, page): return BASE + pre(c) + ("" if page == "index.html" else (page[:-5] if page.endswith(".html") else page))
def wal(c, txt=None): return "https://wa.me/" + WA + "?text=" + quote(txt or T["wa_hello"][c])

def _mincss(c):
    c = re.sub(r"/\*.*?\*/", "", c, flags=re.S); c = re.sub(r"\s+", " ", c); c = re.sub(r"\s*([{};,>])\s*", r"\1", c); c = c.replace(";}", "}")
    c = re.sub(r"(?<![-\w])backdrop-filter:([^;}]+)", r"-webkit-backdrop-filter:\1;backdrop-filter:\1", c)
    return c.replace("url(../fonts/", "url(/fonts/").strip()

HOBBY_CSS = """
.logo img{height:40px;width:auto}.logo span{display:flex;flex-direction:column}.logo span b{font-size:23px}
.hero .phero{transform:rotate(-1deg)}
.lifts{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:24px}
.lift{position:relative;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px 22px 18px;box-shadow:0 8px 24px -16px rgba(20,30,60,.3)}
.lift .num{font:700 34px/1 "Barlow Condensed",sans-serif;color:var(--accent);letter-spacing:.02em}
.lift h3{margin:8px 0 2px}.lift .spec{font-size:14px;color:var(--mute);margin-bottom:8px}.lift p{font-size:16px;margin:0}
.lift .when{position:absolute;top:18px;right:18px;font-size:13px;font-weight:600;padding:4px 10px;border-radius:20px;background:rgba(2,159,226,.12);color:var(--blue2)}
.lift.big{border-color:rgba(248,183,3,.6);background:linear-gradient(160deg,rgba(248,183,3,.09),transparent 60%),var(--card)}
.jobs{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;padding:0;list-style:none}.jobs li{padding:10px 16px;border-radius:30px;border:1px solid var(--line);background:var(--card);font-weight:500}
.helpband{background:linear-gradient(120deg,#1a2442,#232f55 60%,#1d3b6b);color:#fff}.helpband p{color:#dbe5fb}
.ptab{width:100%;border-collapse:collapse;font-size:16px}.ptab td{padding:10px 4px;border-bottom:1px solid var(--line);vertical-align:top}.ptab td:last-child{text-align:right;white-space:nowrap;font-weight:600;padding-left:14px}
.pblock{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px 22px}.pblock h2{font-size:26px;margin-bottom:6px}
.pcards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin-top:22px}
.pc{position:relative;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;display:flex;flex-direction:column}
.pc.pop{border:2px solid var(--accent);box-shadow:0 18px 40px -24px rgba(248,183,3,.7)}.pc .pbadge{position:absolute;top:-12px;left:20px;background:var(--accent);color:#1b2546;font-weight:700;font-size:13px;padding:3px 12px;border-radius:20px}
.pc h3{font-size:22px;margin:0 0 6px}.pc .amt{font:700 44px/1 "Barlow Condensed",sans-serif}.pc .per{color:var(--mute);font-size:14px;margin:4px 0 12px}
.pc ul{list-style:none;padding:0;margin:0 0 16px;display:grid;gap:6px;font-size:15px}.pc li::before{content:"✓ ";color:var(--accent);font-weight:700}.pc .btn{margin-top:auto;justify-content:center}
.rules{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px;margin-top:22px}.rules .pblock ul{margin:0;padding-left:20px;display:grid;gap:6px}
.revbox{display:flex;align-items:center;gap:22px;flex-wrap:wrap}.revbox .big{font:700 64px/1 "Barlow Condensed",sans-serif;color:var(--accent)}.revbox .stars{font-size:26px;color:var(--accent);letter-spacing:4px}
/* booking */
.bk{max-width:860px}.bk fieldset{border:0;margin:0 0 26px;padding:0}.bk legend{font:700 24px "Barlow Condensed",sans-serif;margin-bottom:12px}
.bt{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.bt label{display:block;border:2px solid var(--line);border-radius:14px;padding:14px 16px;cursor:pointer;background:var(--card);transition:all .15s}
.bt input{position:absolute;opacity:0;pointer-events:none}.bt b{display:block;font-size:17px}.bt small{color:var(--mute)}
.bt label:has(input:checked){border-color:var(--accent);background:linear-gradient(150deg,rgba(248,183,3,.12),transparent 70%),var(--card)}
.cartsw{display:flex;align-items:center;gap:10px;margin-top:12px;font-weight:500;cursor:pointer}.cartsw input{width:22px;height:22px;accent-color:#f8b703}
.days{display:flex;gap:8px;overflow-x:auto;padding:4px 2px 10px;scrollbar-width:thin}
.days button{flex:0 0 auto;min-width:64px;border:2px solid var(--line);background:var(--card);color:var(--ink);border-radius:12px;padding:8px 6px;font:600 14px "Barlow",sans-serif;cursor:pointer;text-align:center;line-height:1.25}
.days button b{display:block;font:700 22px "Barlow Condensed",sans-serif}.days button[aria-pressed=true]{border-color:var(--accent);background:rgba(248,183,3,.14)}
.days button:disabled{opacity:.38;cursor:not-allowed}
.slots{display:grid;grid-template-columns:repeat(auto-fill,minmax(86px,1fr));gap:8px;margin-top:10px}
.slots button{border:2px solid var(--line);background:var(--card);color:var(--ink);border-radius:10px;padding:9px 4px;font:600 16px "Barlow",sans-serif;cursor:pointer}
.slots button small{display:block;font-size:12px;font-weight:500;color:#16a34a}.slots button:disabled{opacity:.4;cursor:not-allowed}.slots button:disabled small{color:var(--mute)}
.slots button[aria-pressed=true]{border-color:var(--accent);background:rgba(248,183,3,.14)}
.durs{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.durs button{border:2px solid var(--line);background:var(--card);color:var(--ink);border-radius:30px;padding:8px 16px;font:600 15px "Barlow",sans-serif;cursor:pointer}
.durs button[aria-pressed=true]{border-color:var(--accent);background:rgba(248,183,3,.14)}.durs button:disabled{opacity:.35;cursor:not-allowed}
.bkgrid{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:640px){.bkgrid{grid-template-columns:1fr}}
.bk .f input,.bk .f textarea{border:1px solid var(--line);border-radius:10px;padding:12px;font:inherit;background:var(--bg);color:var(--ink)}
.bksum{position:sticky;bottom:12px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;background:#1b2546;color:#fff;border-radius:16px;padding:14px 18px;box-shadow:0 18px 40px -20px rgba(0,0,0,.6)}
.bksum .info{font-size:15px;color:#cdd7ef}.bksum .info b{color:#fff;font-size:18px}.bksum .btn{min-width:210px;justify-content:center}
.bkmsg{margin-top:12px;font-weight:600;color:#e11d48}.agree{display:flex;gap:10px;align-items:flex-start;font-size:15px;margin:10px 0}.agree input{width:20px;height:20px;margin-top:2px;accent-color:#f8b703}
.okbox{background:var(--card);border:2px solid #16a34a;border-radius:18px;padding:26px;max-width:640px}.okbox h2{color:#16a34a}.okbox dl{display:grid;grid-template-columns:auto 1fr;gap:6px 14px;margin:14px 0}.okbox dt{color:var(--mute)}.okbox dd{margin:0;font-weight:600}
.okbox .row{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}.hp{position:absolute!important;left:-9999px;width:1px;height:1px;overflow:hidden}
@media(max-width:760px){.bksum{bottom:76px}}
/* catalog */
.catbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:18px 0 6px}.catbar button,.pjobs button{border:2px solid var(--line);background:var(--card);color:var(--ink);border-radius:30px;padding:8px 14px;font:600 15px "Barlow",sans-serif;cursor:pointer}
.catbar button[aria-pressed=true],.pjobs button[aria-pressed=true]{border-color:var(--accent);background:rgba(248,183,3,.16)}
.catq{flex:1 1 220px;max-width:340px;border:1px solid var(--line);border-radius:30px;padding:10px 16px;font:inherit;background:var(--card);color:var(--ink)}
.catsec{margin-top:26px}.catsec h2{font-size:26px;margin-bottom:10px}.tgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.tc{display:flex;flex-direction:column;gap:6px;background:var(--card);border:2px solid var(--line);border-radius:16px;padding:16px 16px 14px;transition:border-color .15s}
.tc.on{border-color:var(--accent);background:linear-gradient(150deg,rgba(248,183,3,.10),transparent 70%),var(--card)}
.tc h3{font-size:18px;margin:0;line-height:1.25}.tc .tp{font:700 28px/1 "Barlow Condensed",sans-serif}.tc .tu{color:var(--mute);font-size:13px}.tc button{margin-top:auto;align-self:flex-start;border:0;border-radius:30px;padding:7px 14px;font:600 14px "Barlow",sans-serif;cursor:pointer;background:rgba(2,159,226,.12);color:var(--blue2)}
.tc.on button{background:var(--accent);color:#1b2546}
.catfoot{position:sticky;bottom:12px;z-index:5;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;background:#1b2546;color:#fff;border-radius:16px;padding:12px 16px;margin-top:22px;box-shadow:0 18px 40px -20px rgba(0,0,0,.6)}
.catfoot:has(#catgo[hidden]){display:none}@media(max-width:760px){.catfoot{bottom:76px}}
/* planner */
.plan{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px;margin-top:18px}.pjobs{display:flex;flex-wrap:wrap;gap:8px}
.pout{margin-top:18px;border-top:1px solid var(--line);padding-top:16px}.prow{display:flex;align-items:center;gap:12px;justify-content:space-between;padding:8px 0;border-bottom:1px dashed var(--line);flex-wrap:wrap}.prow>span{color:var(--mute);min-width:120px}.prow.col{display:block}
.pctl{display:flex;gap:12px;align-items:center;flex:1;flex-wrap:wrap}.pctl select{border:1px solid var(--line);border-radius:10px;padding:8px;font:inherit;background:var(--bg);color:var(--ink)}.pcart{display:flex;gap:6px;align-items:center}
.pstep button{width:36px;height:36px;border-radius:50%;border:2px solid var(--line);background:var(--bg);color:var(--ink);font-size:20px;cursor:pointer}.pstep strong{min-width:70px;text-align:center;font-size:18px}
.pxl{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:6px}.pxl li{display:flex;justify-content:space-between;gap:10px}.pxl input{accent-color:#f8b703}
.ptot{display:flex;justify-content:space-between;align-items:center;margin:14px 0 6px;font-size:18px}.ptot b{font:700 36px/1 "Barlow Condensed",sans-serif;color:var(--accent)}
.plan .btn{margin-top:10px}
.vachint{background:rgba(248,183,3,.14);border-radius:12px;padding:10px 14px;color:var(--ink)}.vachint .linkbtn{padding:0}
.wl{margin-top:16px;border:2px dashed rgba(35,47,85,.25);border-radius:16px;padding:16px 18px;background:#fff}.wl h3{margin:0 0 4px}.wl .bkgrid{margin:10px 0}.wl select{width:100%;padding:10px;border-radius:10px;border:1px solid #d5dae6;font:inherit}
.gsk{grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}.gsk label{display:flex;align-items:center;gap:10px}.gsk b{font-weight:600}
.giftband h2{margin-bottom:6px}.xmas{background:rgba(248,183,3,.14);border-radius:12px;padding:8px 12px;display:inline-block}
.why{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin-top:20px}.why div{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}.why b{display:block;font:700 22px/1.1 "Barlow Condensed",sans-serif;margin-bottom:6px}.why b::before{content:"✓ ";color:var(--accent)}.why p{margin:0;font-size:15px;color:var(--mute)}
.bring{list-style:none;padding:0;margin:14px 0;display:grid;gap:8px}.bring li{display:flex;gap:10px;align-items:flex-start}.bring li::before{content:"☐";font-size:20px;line-height:1;color:var(--accent)}
.live small{font-weight:500;opacity:.85}
@media(max-width:760px){.top .wrap{flex-wrap:wrap}.nav{justify-content:space-between}.nav>a:not(.btn){font-size:14px}.nav>a.btn{display:none}.logo span b{font-size:19px}}
@media(max-width:420px){.nav>a[href*='regeln']{display:none}}
.artwrap{align-items:start}.artwrap article picture img,.artwrap article img{width:100%;height:auto;border-radius:16px;margin-bottom:10px}.jobbox{position:sticky;top:90px}.jobbox .btn{margin-top:10px}
/* booking extras */
.xg h4{margin:14px 0 8px;font-size:15px;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}.xchips{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
.xc{display:flex;align-items:center;gap:10px;border:2px solid var(--line);border-radius:12px;padding:10px 12px;cursor:pointer;background:var(--card)}.xc input{width:20px;height:20px;accent-color:#f8b703;flex:0 0 auto}.xc span{flex:1;font-size:15px;line-height:1.25}.xc b{white-space:nowrap;font-size:15px}.xc b small{font-weight:500;color:var(--mute)}
.xc:has(input:checked){border-color:var(--accent);background:rgba(248,183,3,.10)}.linkbtn{background:none;border:0;color:var(--blue2);font:600 15px "Barlow",sans-serif;cursor:pointer;padding:10px 0;text-decoration:underline}
/* live */
.live{display:inline-flex;align-items:center;gap:10px;border-radius:30px;padding:8px 16px;font-weight:600;margin-bottom:16px;background:rgba(22,163,74,.14);color:#15803d;text-decoration:none}.live::before{content:"";width:10px;height:10px;border-radius:50%;background:#16a34a;box-shadow:0 0 0 0 rgba(22,163,74,.6);animation:lvp 1.8s infinite}
.live.off{background:rgba(148,163,184,.18);color:var(--mute)}.live.off::before{background:#94a3b8;animation:none}@keyframes lvp{0%{box-shadow:0 0 0 0 rgba(22,163,74,.55)}70%{box-shadow:0 0 0 10px rgba(22,163,74,0)}100%{box-shadow:0 0 0 0 rgba(22,163,74,0)}}
@media (prefers-color-scheme:dark){.live{color:#4ade80}}

/* ===== Rebrand 12/2026: Halle als Leitmotiv ===== */
:root{--blue:#15223f;--deep:#0e1830;--cyan:#2ea3db;--hall:#0e1830;--free:#2fbf71}
.rv{opacity:1!important;transform:none!important}
body{font-size:17px}
h2{font-size:clamp(30px,3.6vw,42px);letter-spacing:-.005em}
.band{padding-top:clamp(56px,7vw,96px);padding-bottom:clamp(56px,7vw,96px)}
.hero.hhome{background:var(--blue);padding-bottom:clamp(56px,7vw,88px)}
.hero.hhome::before{display:none}
.hhome .wrap{grid-template-columns:minmax(0,.95fr) minmax(0,1.25fr);align-items:center}.hhome h1::after{display:none}
.hhome h1{font-size:clamp(38px,4.4vw,60px);line-height:1;max-width:17ch}
.hhome .lead{margin-top:14px}
.trust{list-style:none;padding:0;margin:20px 0 0;display:flex;flex-wrap:wrap;gap:8px 22px;font-size:15px;color:#cfd8ea}
.trust li{display:flex;align-items:center;gap:6px}
.trust li+li::before{content:"";width:16px;height:16px;flex:none;background:no-repeat center/16px url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M3 8.5l3 3 7-7' fill='none' stroke='%23f8b703' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")}
.trust .stars{color:var(--accent);letter-spacing:1px;font-size:14px}
.trust b{color:#fff}
.hall{background:var(--hall);border-radius:20px;padding:18px 18px 14px;border:1px solid rgba(255,255,255,.08);box-shadow:0 30px 60px -30px rgba(0,0,0,.6)}
.hallhd{display:flex;align-items:center;gap:10px;color:#cfd8ea;font-size:14px;font-weight:600;margin-bottom:14px}
.hallhd .dot{width:9px;height:9px;border-radius:50%;background:var(--free);box-shadow:0 0 0 0 rgba(47,191,113,.6);animation:hdot 2s infinite}
@keyframes hdot{70%{box-shadow:0 0 0 9px rgba(47,191,113,0)}100%{box-shadow:0 0 0 0 rgba(47,191,113,0)}}
@media (prefers-reduced-motion:reduce){.hallhd .dot{animation:none}}
.bays{display:grid;grid-template-columns:repeat(6,1fr) 1.45fr;gap:8px;padding:10px;border-radius:12px;border:2px dashed rgba(248,183,3,.35)}
.bay{position:relative;display:flex;flex-direction:column;justify-content:space-between;min-height:168px;padding:10px 8px;border-radius:10px;background:#16244a;color:#fff;text-decoration:none;border:2px solid transparent;transition:border-color .15s,transform .15s}
.bay b{font:700 clamp(44px,4.6vw,64px)/.9 "Barlow Condensed",sans-serif;color:var(--accent);letter-spacing:-.02em}
.bay .k{font-size:12px;line-height:1.25;color:#aab6cf}
.bay .s{font-size:12.5px;font-weight:600;line-height:1.3;min-height:2.6em}
.bay.mech,.bay.off{background:transparent;border:2px solid rgba(255,255,255,.08)}
.bay.mech b,.bay.off b{color:#5a6888}
.hall.ready .bay.free{border-color:var(--free)}
.bay.free .s{color:#7be0a6}
.bay.free .s::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--free);margin-right:5px;vertical-align:1px}
.bay.soon .s{color:#ffd76a}
.bay.full{opacity:.55}.bay.full .s{color:#aab6cf}
a.bay.free:hover,a.bay.soon:hover{transform:translateY(-3px);border-color:var(--accent)}
a.bay:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.halltip{margin:12px 2px 0;font-size:13px;color:#8f9cb8}
.whyw{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(28px,5vw,72px);align-items:start}
.whyimg img{width:100%;height:auto;border-radius:18px;display:block}
.whyimg .facts{margin-top:16px}
dl.whyl{display:grid;grid-template-columns:1fr 1fr;gap:22px 32px;margin:18px 0 0}
dl.whyl dt{font:700 22px/1.1 "Barlow Condensed",sans-serif;padding-left:14px;border-left:3px solid var(--accent)}
dl.whyl dd{margin:6px 0 0;padding-left:17px;color:var(--mute);font-size:15.5px;line-height:1.5}
@media (max-width:900px){.hhome .wrap,.whyw{grid-template-columns:1fr}dl.whyl{grid-template-columns:1fr}.bays{grid-template-columns:repeat(4,1fr)}.bay.big{grid-column:span 1}.bay{min-height:128px}}
@media (max-width:420px){.bays{grid-template-columns:repeat(3,1fr)}.bay.big{grid-column:span 2;min-height:128px}.hhome h1{font-size:36px}}
"""
CSS = _mincss(open("site/assets/style.css", encoding="utf-8").read() + FX.FX_CSS + HOBBY_CSS) + "picture{display:contents}source{display:none}"
CSS_H = hashlib.md5(CSS.encode()).hexdigest()[:10]
HW_H = hashlib.md5(open("site/assets/hw.js","rb").read()).hexdigest()[:8]
BK_H = hashlib.md5(open("site/assets/book.js","rb").read()).hexdigest()[:8]
os.makedirs(OUT + "/assets/css", exist_ok=True)
for f in os.listdir(OUT + "/assets/css"):
    if f != f"s.{CSS_H}.css": os.remove(OUT + "/assets/css/" + f)
open(f"{OUT}/assets/css/s.{CSS_H}.css", "w", encoding="utf-8").write(CSS)

def pic(c, key, alt="", cls="", big=False, lazy=True):
    s = f"{up(c)}assets/photo/{key}"
    if big:
        return (f'<figure class="phero {cls}"><picture><source type="image/avif" srcset="{s}-s.avif 640w, {s}.avif 1200w" sizes="(max-width:860px) 92vw, 560px">'
                f'<img src="{s}.webp" srcset="{s}-s.webp 640w, {s}.webp 1200w" sizes="(max-width:860px) 92vw, 560px" width="1200" height="800" alt="{e(alt)}" fetchpriority="high" decoding="async"></picture></figure>')
    return f'<picture><source type="image/avif" srcset="{s}-s.avif"><img src="{s}-s.webp" width="640" height="400" alt="{e(alt)}"{" loading=\"lazy\"" if lazy else ""} decoding="async" class="{cls}"></picture>'

def head(c, page, title, desc, alt=True, base=False, extra=None, hl=None):
    alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{url(l, page)}">' for l in LANGS) + f'<link rel="alternate" hreflang="x-default" href="{url("de", page)}">'
    if not alt: alts = ""
    if hl: alts = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{u}">' for l, u in hl) + f'<link rel="alternate" hreflang="x-default" href="{hl[0][1]}">'
    ld = {"@context": "https://schema.org", "@type": "AutoRepair", "name": "Hobbywerkstatt am Rhein", "url": BASE, "telephone": PHONE_H, "email": MAIL,
          "image": BASE + "assets/photo/about.webp", "priceRange": "€", "logo": BASE + "assets/mark.webp",
          "areaServed": [{"@type": "City", "name": n} for n in ("Wiesbaden", "Mainz", "Oestrich-Winkel", "Eltville am Rhein", "Geisenheim", "Rüdesheim am Rhein", "Frankfurt am Main")],
          "sameAs": ["https://www.facebook.com/61570493396051", "https://www.werkstatt-am-rhein.de/"],
          "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Hebebühne mieten"}, "price": "14.50", "priceCurrency": "EUR", "unitText": "Stunde"}, {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Hebebühne mit Werkzeugwagen"}, "price": "17.50", "priceCurrency": "EUR", "unitText": "Stunde"}, {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Tagespaket 8 Stunden"}, "price": "125", "priceCurrency": "EUR"}],
          "address": {"@type": "PostalAddress", "streetAddress": "Rheingaustraße 19", "postalCode": "65375", "addressLocality": "Oestrich-Winkel", "addressCountry": "DE"},
          "geo": {"@type": "GeoCoordinates", "latitude": 50.0016, "longitude": 8.0236},
          "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"}, {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "09:00", "closes": "19:00"}],
          "aggregateRating": {"@type": "AggregateRating", "ratingValue": "4.9", "reviewCount": NREV}}
    return f"""<!DOCTYPE html><html lang="{HTML_LANG[c]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{('<base href="' + (base if isinstance(base, str) else '/') + '">') if base else ''}<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url(c, page)}">{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url(c, page)}"><meta property="og:locale" content="{LOCALE[c]}"><meta property="og:image" content="{BASE}assets/photo/about.webp">
<meta name="msvalidate.01" content="36617C4B8901CD6FF9B6D66C3C6515C0"><meta name="theme-color" content="#232f55"><link rel="icon" href="{up(c)}assets/favicon.png" type="image/png"><link rel="apple-touch-icon" href="{up(c)}assets/apple-touch-icon.png">
<link rel="preload" href="/fonts/barlow-condensed-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/s.{CSS_H}.css"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>{''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in (extra or []))}</head><body>"""

def topbar(c, page, home=False):
    n = T["nav"][c]
    links = [("preise.html", n[0]), ("index.html#buehnen", n[1]), ("werkzeug.html", TX["nav_tools"][c]), ("regeln.html", n[3]), ("#kontakt", n[4])]
    nav = "".join(f'<a href="{h}" class="{"hide-s" if i in (1, 4) else ""}">{e(t)}</a>' for i, (h, t) in enumerate(links))
    lang = "".join(f'<a href="{up(c)}{pre(l)}{"" if home else page}"{" aria-current=\"true\"" if l == c else ""} hreflang="{HTML_LANG[l]}">{LNAME[l]}</a>' for l in LANGS)
    return f"""<div class="notice">{e(UI['vacation'][c])}</div>
<header class="top"><div class="wrap"><a class="logo" href="index.html"><img src="{up(c)}assets/mark.webp" alt="" width="200" height="63"><span><b>HOBBYWERKSTATT</b><small>am Rhein</small></span></a>
<nav class="nav" aria-label="Menu">{nav}<span class="lang">{lang}</span><a class="btn btn-main" href="buchen.html">{e(T['book_s'][c])}</a></nav></div></header>"""

def contact(c):
    return f"""<section class="band soft" id="kontakt"><div class="wrap two"><div class="contact"><h2>{e(UI['contact_h'][c])}</h2><p>{e(UI['near'][c])}</p>
<dl><dt>{e(UI['addr'][c])}</dt><dd>Rheingaustraße 19, 65375 Oestrich-Winkel</dd><dt>{e(UI['hours'][c])}</dt><dd>{e(UI['hours_v'][c])}</dd>
<dt>{e(UI['phone'][c])}</dt><dd><a href="{wal(c)}">{PHONE_H}</a></dd><dt>E-Mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></dl>
<div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:18px"><a class="btn btn-main" href="buchen.html">{e(T['book'][c])}</a><a class="btn btn-ghost" href="{MAPS}" rel="noopener">{e(UI['route'][c])}</a></div></div>
<div>{FX.region_map({'code': c}, [], '', None, False) if False else pic(c, 'oil', 'Hobbywerkstatt am Rhein')}</div></div></section>"""

def footer(c):
    lg = UI["legal"][c]
    return f"""<footer class="band"><div class="wrap"><div><h3>Hobbywerkstatt am Rhein</h3><p>Rheingaustraße 19<br>65375 Oestrich-Winkel<br><a href="{wal(c)}">{PHONE_H}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p></div>
<div><h3>{e(T['tag'][c])}</h3><ul><li><a href="preise.html">{e(T['nav'][c][0])}</a></li><li><a href="buchen.html">{e(T['book'][c])}</a></li><li><a href="regeln.html">{e(T['nav'][c][3])}</a></li><li><a href="gutschein.html">🎁 {e(GS['nav'][c])}</a></li><li><a href="{KFZ}{'' if c == 'de' else c + '/'}" rel="noopener">{e(UI['kfz_link'][c])}</a></li></ul></div>
<div><h3>{e(UI['hours'][c])}</h3><p>{e(UI['hours_v'][c])}</p><h3 style="margin-top:14px">{PL[c][1] if c in PL else "Ratgeber"}</h3><ul>{BLOG_LINK.get(c, '')}{''.join(f'<li><a href="/{c}/{x["slug"]}">{e(x["h1"].split(" – ")[0])}</a></li>' for x in CITIES_L.get(c, []))}{FOOT_LINKS}</ul></div></div>
<div class="wrap legal" style="margin-top:22px"><span>© 2026 Hobbywerkstatt am Rhein · Nazarii Kravchuk</span> <span><a href="{up(c)}impressum.html">{lg[0]}</a> · <a href="{up(c)}datenschutz.html">{lg[1]}</a> · <a href="{up(c)}agb.html">{lg[2]}</a> · <a href="{up(c)}widerrufsrecht.html">{lg[3]}</a></span></div></footer>
<a class="wa-float" href="{wal(c)}" aria-label="WhatsApp"><svg viewBox="0 0 32 32" width="30" height="30"><path fill="#fff" d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm5.8 15.7c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.4 3.4 14.5 14.5 0 0 0 5.6 4.9c2 .9 2.8 1 3.8.8a3.2 3.2 0 0 0 2.1-1.5 2.6 2.6 0 0 0 .2-1.5c-.1-.2-.3-.3-.6-.4z"/></svg></a>
<nav class="mbar" aria-label="Quick actions"><a href="buchen.html">📅 {e(T['book_s'][c])}</a><a href="{wal(c)}" class="wa">WhatsApp</a><a href="tel:{PHONE_T}">📞 {PHONE_H[-8:]}</a></nav>
{FX.FX_JS.replace("'/api/ev'", "'/api/ev'")}</body></html>"""

BLOG_LINK = {"uk": '<li><a href="/uk/blog/">Поради українською →</a></li>', "ru": '<li><a href="/ru/blog/">Советы на русском →</a></li>'}
FOOT_LINKS = "".join(f'<li><a href="/{x["slug"]}">{e(x["h1"].split(" – ")[0])}</a></li>' for x in CITIES) + '<li><a href="/blog/">Alle Anleitungen →</a></li>'

def bcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def secs_html(secs):
    out = ""
    for h, body in secs:
        out += f"<h2>{e(h)}</h2>"
        if isinstance(body, dict):
            tag = "ol" if "ol" in body else "ul"
            out += f"<{tag}>" + "".join(f"<li>{e(x)}</li>" for x in body[tag]) + f"</{tag}>"
        else:
            out += "".join(f"<p>{e(x)}</p>" for x in body)
    return out

JB = {
 "de": ("Das kostet es bei uns", {"lift": "Hebebühne", "big": "Bühne 7 bis 6 t", "floor": "Platz ohne Bühne"}, " mit Werkzeugwagen", "ca. {h} Std.", "Geschätzt gesamt", "Richtwert – berechnet wird die tatsächliche Zeit. Alle Preise inkl. MwSt.", "Mit diesem Plan buchen", "Alle Werkzeugpreise"),
 "uk": ("Скільки це коштує у нас", {"lift": "Підйомник", "big": "Підйомник №7 до 6 т", "floor": "Місце без підйомника"}, " з візком інструменту", "бл. {h} год", "Орієнтовно разом", "Орієнтир – рахується фактичний час. Усі ціни з ПДВ.", "Забронювати з цим планом", "Усі ціни на інструмент"),
 "ru": ("Сколько это стоит у нас", {"lift": "Подъёмник", "big": "Подъёмник №7 до 6 т", "floor": "Место без подъёмника"}, " с тележкой инструмента", "ок. {h} ч", "Ориентировочно всего", "Ориентир – считается фактическое время. Все цены с НДС.", "Забронировать с этим планом", "Все цены на инструмент"),
}

def job_box(jid, c="de"):
    j = next((x for x in TLS.JOBS if x[0] == jid), None)
    if not j: return ""
    lb = JB[c]; li = TLS.L.index(c)
    t, h, xs = j[3], j[2], j[4]
    cart = t != "floor"
    rate = (13 if cart else 10) if t == "floor" else (17.5 if cart else 14.5)
    base = 125 + (h - 8) * 17.5 if (t != "floor" and h >= 8) else rate * h
    rows, tot = "", base
    for x in xs:
        tl = next(y for y in TLS.TOOLS if y[0] == x)
        q = 4 if tl[3] == "wheel" else (h if tl[3] == "h" else 1)
        v = (tl[2] or 0) * q; tot += v
        rows += f"<tr><td>{e(tl[4][li])}</td><td>{fmt_eur(v)}</td></tr>"
    place = lb[1][t] + (lb[2] if cart else "")
    link = f"buchen.html#t={t}&cart={1 if cart else 0}&h={h}&x={','.join(xs)}&job={quote(j[1][li])}"
    return f"""<aside class="pblock jobbox"><h2>{e(lb[0])}</h2><table class="ptab"><tr><td>{e(place)}, {e(lb[3].format(h=h))}</td><td>{fmt_eur(base)}</td></tr>{rows}<tr><td><b>{e(lb[4])}</b></td><td><b>{fmt_eur(tot)}</b></td></tr></table>
<p class="note">{e(lb[5])}</p><a class="btn btn-main" href="{link}">{e(lb[6])}</a> <a class="btn btn-ghost" href="werkzeug.html">{e(lb[7])}</a></aside>"""

def fmt_eur(v):
    s = f"{v:.2f}".replace(".", ",")
    return (s[:-3] if s.endswith(",00") else s) + " €"

PL = {
 "de": ("Startseite", "Ratgeber", "Weitere Anleitungen", "Hebebühne buchen", "Hebebühne 14,50 € pro Stunde, mit Werkzeugwagen 17,50 €. Tagespaket 125 €.", "Jetzt online buchen", "Werkzeugpreise",
        "Ratgeber: Auto selber reparieren – Anleitungen | Hobbywerkstatt am Rhein", "Anleitungen zum Selberschrauben: Ölwechsel, Bremsen, Reifen, Kupplung, Zahnriemen, Auspuff, HU-Vorbereitung – mit Preisen für Hebebühne und Werkzeug in der Mietwerkstatt bei Wiesbaden und Mainz.", "Ratgeber: Auto selber reparieren", "Schritt-für-Schritt-Anleitungen aus unserer Mietwerkstatt – mit Zeitbedarf und Kosten."),
 "uk": ("Головна", "Поради", "Інші інструкції", "Забронювати підйомник", "Підйомник 14,50 € на годину, з візком інструменту 17,50 €. Пакет «День» 125 €.", "Забронювати онлайн", "Ціни на інструмент",
        "Поради: ремонт авто своїми руками – інструкції | Hobbywerkstatt am Rhein", "Інструкції українською: заміна масла, гальма, шиномонтаж, підготовка до техогляду – з цінами на підйомник та інструмент в орендованій майстерні біля Вісбадена і Майнца.", "Поради: ремонт авто своїми руками", "Покрокові інструкції з нашої майстерні самообслуговування – з часом і вартістю."),
 "ru": ("Главная", "Советы", "Другие инструкции", "Забронировать подъёмник", "Подъёмник 14,50 € в час, с тележкой инструмента 17,50 €. Пакет «День» 125 €.", "Забронировать онлайн", "Цены на инструмент",
        "Советы: ремонт машины своими руками – инструкции | Hobbywerkstatt am Rhein", "Инструкции на русском: замена масла, тормоза, шиномонтаж, подготовка к техосмотру – с ценами на подъёмник и инструмент в арендной мастерской возле Висбадена и Майнца.", "Советы: ремонт машины своими руками", "Пошаговые инструкции из нашей мастерской самообслуживания – со временем и стоимостью."),
}
def post_list(c): return POSTS if c == "de" else POSTS_L[c]
def post_hl(slug):
    hl = [("de", f"{BASE}blog/{slug}/")]
    for l in ("uk", "ru"):
        if any(x["slug"] == slug for x in POSTS_L[l]): hl.append((l, f"{BASE}{l}/blog/{slug}/"))
    return hl if len(hl) > 1 else None

def page_post(pst, c="de"):
    lb = PL[c]; path = f"blog/{pst['slug']}/"; root = BASE + pre(c)
    art = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": pst["h1"], "description": pst["desc"], "datePublished": pst["date"], "dateModified": pst["date"], "inLanguage": HTML_LANG[c],
           "author": {"@type": "Organization", "name": "Hobbywerkstatt am Rhein"}, "publisher": {"@type": "Organization", "name": "Hobbywerkstatt am Rhein", "logo": {"@type": "ImageObject", "url": BASE + "assets/mark.webp"}},
           "image": BASE + f"assets/photo/{pst['photo']}.webp", "mainEntityOfPage": root + path}
    bc = bcrumb([(lb[0], root), (lb[1], root + "blog/"), (pst["h1"], root + path)])
    rel = [x for x in post_list(c) if x["slug"] != pst["slug"]][:5]
    relh = "".join(f'<li><a href="blog/{x["slug"]}/">{e(x["h1"])}</a></li>' for x in rel)
    side = job_box(pst['job'], c) if pst['job'] else f'<aside class="pblock jobbox"><h2>{e(lb[3])}</h2><p>{e(lb[4])}</p><a class="btn btn-main" href="buchen.html">{e(lb[5])}</a> <a class="btn btn-ghost" href="werkzeug.html">{e(lb[6])}</a></aside>'
    body = f"""<main><section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(lb[0])}</a> › <a href="blog/">{e(lb[1])}</a></div><h1>{e(pst['h1'])}</h1><p>{e(pst['intro'])}</p></div></section>
<section class="band"><div class="wrap two artwrap"><article class="legal-text">{pic(c, pst['photo'], pst['h1'])}{secs_html(pst['secs'])}</article>
<div>{side}
<div class="pblock" style="margin-top:16px"><h2>{e(lb[2])}</h2><ul>{relh}</ul></div></div></div></section>
{contact(c)}</main>"""
    return head(c, path, pst["title"], pst["desc"], alt=False, base="/" + pre(c), extra=[art, bc], hl=post_hl(pst["slug"])) + topbar(c, path, home=True) + body + footer(c)

def page_blog_index(c="de"):
    lb = PL[c]; path = "blog/"; root = BASE + pre(c)
    cards = "".join(f'<a class="pc" href="blog/{x["slug"]}/" style="text-decoration:none;color:inherit">{pic(c, x["photo"], x["h1"])}<h3 style="margin-top:12px">{e(x["h1"])}</h3><p class="per">{e(x["desc"][:140])}…</p></a>' for x in post_list(c))
    hl = [("de", BASE + "blog/"), ("uk", BASE + "uk/blog/"), ("ru", BASE + "ru/blog/")]
    return head(c, path, lb[7], lb[8], alt=False, base="/" + pre(c), extra=[bcrumb([(lb[0], root), (lb[1], root + "blog/")])], hl=hl) + topbar(c, path, home=True) + f"""<main><section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(lb[0])}</a> › {e(lb[1])}</div><h1>{e(lb[9])}</h1><p>{e(lb[10])}</p></div></section>
<section class="band"><div class="wrap"><div class="pcards">{cards}</div></div></section>{contact(c)}</main>""" + footer(c)

CL_ = {
 "de": ("Startseite", "Hebebühne online buchen", "Route planen", "Anfahrt aus {}", "Warum Schrauber aus {} zu uns kommen", "Preise", "Alle Werkzeug- und Extra-Preise", "Häufige Fragen aus {}", "Anleitungen"),
 "uk": ("Головна", "Забронювати підйомник онлайн", "Прокласти маршрут", "Як доїхати з {}", "Чому до нас їдуть з {}", "Ціни", "Усі ціни на інструмент і послуги", "Часті питання", "Поради"),
 "ru": ("Главная", "Забронировать подъёмник онлайн", "Проложить маршрут", "Как доехать из {}", "Почему к нам едут из {}", "Цены", "Все цены на инструмент и услуги", "Частые вопросы", "Советы"),
}
def city_hl(de_slug):
    hl = [("de", BASE + de_slug)]
    for l in ("uk", "ru"):
        for x in CITIES_L[l]:
            if x["de_slug"] == de_slug: hl.append((l, BASE + l + "/" + x["slug"]))
    return hl if len(hl) > 1 else None

def page_city(ct, c="de"):
    lb = CL_[c]; path = ct["slug"]; root = BASE + pre(c)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in ct["faq"])
    fld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ct["faq"]]}
    bc = bcrumb([(lb[0], root), (ct["h1"].split(" – ")[0], root + path)])
    route = "".join(f"<li>{e(x)}</li>" for x in ct["route"]); why = "".join(f"<li>{e(x)}</li>" for x in ct["why"])
    posts = post_list(c)[:6]
    return head(c, path, ct["title"], ct["desc"], alt=False, base=("/" + pre(c)) if c != "de" else False, extra=[fld, bc], hl=city_hl(ct.get("de_slug", ct["slug"]))) + topbar(c, path, home=True) + f"""<main>
<section class="hero"><div class="wrap"><div><a class="live" id="live" href="buchen.html" hidden><span></span></a><h1>{e(ct['h1'])}</h1><p class="lead">{e(ct['lead'])}</p>
<div class="cta"><a class="btn btn-main" href="buchen.html">{e(lb[1])}</a><a class="btn btn-ghost" href="{MAPS}" rel="noopener">{e(lb[2])}</a></div></div>{pic(c, ct['photo'], ct['h1'], big=True)}</div></section>
<section class="band"><div class="wrap two"><div class="pblock"><h2>{e(lb[3].format(ct['city']))}</h2><ul>{route}</ul></div><div class="pblock"><h2>{e(lb[4].format(ct['city']))}</h2><ul>{why}</ul></div></div></section>
<section class="band soft"><div class="wrap"><h2>{e(lb[5])}</h2>{pcards(c)}<p style="margin-top:14px"><a href="werkzeug.html"><b>{e(lb[6])}</b></a></p></div></section>
{planner(c)}
<section class="band"><div class="wrap"><h2>{e(lb[7].format(ct['city']))}</h2>{faq}<h2 style="margin-top:26px">{e(lb[8])}</h2><ul>{''.join(f'<li><a href="blog/{x["slug"]}/">{e(x["h1"])}</a></li>' for x in posts)}</ul></div></section>
{contact(c)}</main>""" + hwcfg(c) + footer(c)

def pcards(c):
    out = ""
    for i, (h, amt, per, pts) in enumerate(T["pcards"][c]):
        pop = i == 1
        out += f'<div class="pc{" pop" if pop else ""}">{"<span class=pbadge>" + e(T["popular"][c]) + "</span>" if pop else ""}<h3>{e(h)}</h3><div class="amt">{e(amt)}</div><div class="per">{e(per)}</div><ul>{"".join("<li>" + e(p) + "</li>" for p in pts)}</ul><a class="btn {"btn-main" if pop else "btn-ghost"}" href="buchen.html">{e(T["book_s"][c])}</a></div>'
    return f'<div class="pcards">{out}</div>'

def lifts(c):
    cards = ""
    nums = ["1·2·3", "5", "7", "–"]
    for i, (h, spec, p, when) in enumerate(T["lift_cards"][c]):
        cards += f'<div class="lift{" big" if i == 2 else ""}"><span class="when">{e(when)}</span><div class="num">{nums[i]}</div><h3>{e(h)}</h3><div class="spec">{e(spec)}</div><p>{e(p)}</p></div>'
    return cards

def hwcfg(c):
    cfg = {"lang": c, "up": up(c), "ep": ENDPOINT, "X": {k: v[c] for k, v in TX.items()}, "TL": TLS.as_js(c),
           "hol": HOLIDAYS, "closed": CLOSED_RANGES, "lifts": {"wk": [1, 2, 3], "sat": [1, 2, 3, 5], "big": [7]}, "open": 9, "close": 18, "closeSat": 19}
    return f'<script>window.HWCFG={json.dumps(cfg, ensure_ascii=False)};</script><script src="/assets/hw.js?v={HW_H}" defer></script>'

def planner(c):
    return f"""<section class="band soft" id="planer"><div class="wrap"><h2>{e(TX['plan_h'][c])}</h2><p>{e(TX['plan_p'][c])}</p>
<div class="plan" id="plan"><div class="pjobs"></div><div class="pout" hidden></div></div></div></section>"""

def tprice(t, c):
    p, u = t[2], t[3]
    if p is None: return TX["on_req"][c], ""
    if p == 0: return TX["free"][c], ""
    v = (f"{p:.2f}".replace(".", ",") if c in ("de", "uk", "ru", "pl") else f"{p:.2f}") + " €"
    if v.endswith(",00 €") or v.endswith(".00 €"): v = v[:-5] + " €"
    return v, TLS.UNITS[u][TLS.L.index(c)]

def page_tools(c):
    i = TLS.L.index(c)
    bar = f'<button type="button" data-f="all" aria-pressed="true">{e(TX["all"][c])}</button>' + "".join(f'<button type="button" data-f="{k}">{e(v[i])}</button>' for k, v in TLS.CATS.items())
    secs = ""
    for k, v in TLS.CATS.items():
        cards = ""
        for t in TLS.TOOLS:
            if t[1] != k: continue
            pv, pu = tprice(t, c)
            cards += f'<div class="tc" data-id="{t[0]}" data-cat="{k}" data-s="{e((t[4][i] + " " + t[4][0]).lower())}"><h3>{e(t[4][i])}</h3><div><span class="tp">{e(pv)}</span> <span class="tu">{e(pu)}</span></div><button type="button" aria-pressed="false">+ {e(TX["add"][c])}</button></div>'
        note = f'<p class="note">{e(TX["pkg_note"][c])}</p>' if k == "pkg" else ""
        secs += f'<section class="catsec" id="{k}"><h2>{e(v[i])}</h2>{note}<div class="tgrid">{cards}</div></section>'
    offers = [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": t[4][i]}, "price": t[2], "priceCurrency": "EUR"} for t in TLS.TOOLS if t[2]]
    ld = json.dumps({"@context": "https://schema.org", "@type": "OfferCatalog", "name": TX["tools_h"][c], "itemListElement": offers}, ensure_ascii=False)
    terms = "".join(f"<li>{e(x)}</li>" for x in TX["terms"][c])
    return head(c, "werkzeug.html", TX["tools_title"][c], TX["tools_desc"][c]) + topbar(c, "werkzeug.html") + f"""<main>
<section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(UI['home'][c])}</a> › {e(TX['nav_tools'][c])}</div><h1>{e(TX['tools_h'][c])}</h1><p>{e(TX['tools_lead'][c])}</p></div></section>
<section class="band"><div class="wrap"><div class="catbar" id="catbar"><input class="catq" id="catq" type="search" placeholder="{e(TX['search'][c])}" aria-label="{e(TX['search'][c])}">{bar}</div>
<div id="cat">{secs}</div><div class="catfoot"><span id="catsum"></span><a class="btn btn-main" id="catgo" href="buchen.html" hidden>{e(TX['book_with'][c])}</a></div>
<div class="pblock" style="margin-top:28px"><h2>{e(TX['terms_h'][c])}</h2><ul>{terms}</ul></div></div></section>
{planner(c)}
{contact(c)}<script type="application/ld+json">{ld}</script></main>""" + hwcfg(c) + footer(c)

def hall(c):
    bays = ""
    for n in range(1, 8):
        rent = n in (1, 2, 3, 5, 7)
        k = TX["b_big"][c] if n == 7 else TX["b_pkw"][c]
        st = TX["b_sat"][c] if n == 5 else ("" if rent else TX["b_booked"][c])
        cls = "bay" + (" big" if n == 7 else "") + ("" if n in (1, 2, 3, 7) else " full")
        tag = "a" if rent else "div"
        href = f' href="buchen.html#t={"big" if n == 7 else "lift"}"' if rent else ""
        bays += f'<{tag} class="{cls}" data-n="{n}"{href}><b>{n}</b><span class="k">{e(k)}</span><span class="s">{e(st)}</span></{tag}>'
    return f'''<div class="hall" id="hall"><div class="hallhd"><span class="dot"></span><span id="hallcap">{e(TX["hall_now"][c])}</span></div><div class="bays">{bays}</div><p class="halltip">{e(TX["hall_tap"][c])}</p></div>'''

def page_index(c):
    m = META["index"][c]
    stats = "".join(f'<div><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in T["stats"][c])
    steps = "".join(f'<div class="step"><b>{e(a)}</b><p>{e(b)}</p></div>' for a, b in T["how"][c])
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in T["faq"][c])
    jobs = "".join(f"<li>{e(j)}</li>" for j in T["jobs"][c])
    faqld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in T["faq"][c]]}, ensure_ascii=False)
    return head(c, "index.html", *m) + topbar(c, "index.html") + f"""<main>
<section class="hero hhome"><div class="wrap"><div class="htext"><h1>{T['h1'][c]}</h1><p class="lead">{e(T['lead'][c])}</p>
<div class="cta"><a class="btn btn-main" href="buchen.html">{e(T['book'][c])}</a><a class="btn btn-ghost" href="{wal(c)}">{e(T['wa'][c])}</a></div>
<ul class="trust"><li><b class="stars" aria-hidden="true">★★★★★</b> <b>4,9</b> {e(TX['tr_rev'][c])}</li><li>{e(TX['tr_free'][c])}</li><li>{e(TX['tr_mail'][c])}</li></ul></div>
{hall(c)}</div></section>
<section class="band"><div class="wrap"><h2>{e(T['how_h'][c])}</h2><div class="steps">{steps}</div></div></section>
<section class="band soft"><div class="wrap whyw"><div class="whyimg">{pic(c, 'about', T['tag'][c])}</div><div><h2>{e(TX['why_h'][c])}</h2><dl class="whyl">{''.join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a, b in TX['why'][c])}</dl></div></div></section>
<section class="band" id="buehnen"><div class="wrap"><h2>{e(T['lifts_h'][c])}</h2><p>{e(T['lifts_p'][c])}</p><div class="lifts">{lifts(c)}</div></div></section>
<section class="band"><div class="wrap"><h2>{e(T['p_h1'][c])}</h2><p>{e(T['p_lead'][c])}</p>{pcards(c)}<p style="margin-top:16px"><a href="preise.html">{e(UI['all_prices'][c])} →</a></p></div></section>
<section class="band soft"><div class="wrap two"><div><h2>{e(UI['camper_h'][c])}</h2><p>{e(UI['camper_p'][c])}</p><a class="btn btn-main" href="buchen.html#t=big">{e(T['book_s'][c])}</a></div><div>{pic(c, 'camper', UI['camper_h'][c])}</div></div></section>
<section class="band"><div class="wrap two"><div><h2>{e(T['jobs_h'][c])}</h2><ul class="jobs">{jobs}</ul></div><div class="pblock"><h2>{e(TX['bring_h'][c])}</h2><ul class="bring">{''.join(f'<li>{e(x)}</li>' for x in TX['bring'][c])}</ul><p class="note">{e(TX['bring_note'][c])}</p></div></div></section>
{planner(c)}
<section class="band helpband"><div class="wrap two"><div><h2>{e(T['help_h'][c])}</h2><p>{e(T['help_p'][c])}</p><a class="btn btn-main" href="{KFZ}{'' if c == 'de' else c + '/'}" rel="noopener">{e(T['help_btn'][c])}</a></div><div>{pic(c, 'underbody', T['help_h'][c])}</div></div></section>
<section class="band soft giftband"><div class="wrap two"><div><h2>{e(GS['band_h'][c])}</h2><p>{e(GS['band_p'][c])}</p><p class="note xmas" data-until="2026-12-23">{e(GS['xmas'][c])}</p></div><div style="align-self:center"><a class="btn btn-main" href="gutschein.html">{e(GS['nav'][c])} →</a></div></div></section>
<section class="band"><div class="wrap"><h2>{e(T['rev_h'][c])}</h2><div class="revbox"><div class="big">4,9</div><div><div class="stars">★★★★★</div><p>{e(T['rev_p'][c])}</p></div><a class="btn btn-ghost" href="https://www.google.com/maps/search/?api=1&query=Hobbywerkstatt+am+Rhein+Oestrich-Winkel" rel="noopener">{e(T['rev_btn'][c])}</a></div></div></section>
<section class="band soft"><div class="wrap"><h2>{e(T['faq_h'][c])}</h2>{faq}</div></section>
<section class="band ctaband"><div class="wrap"><h2>{e(T['cta_h'][c])}</h2><p>{e(T['cta_p'][c])}</p><a class="btn btn-main" href="buchen.html">{e(T['book'][c])}</a></div></section>
{contact(c)}<script type="application/ld+json">{faqld}</script></main>""" + hwcfg(c) + footer(c)

def page_prices(c):
    m = META["preise"][c]
    blocks = ""
    for i, (h, rows) in enumerate(PT[c]):
        anchor = ' id="werkzeug"' if i == 1 else ""
        blocks += f'<div class="pblock"{anchor}><h2>{e(h)}</h2><table class="ptab">{"".join("<tr><td>" + e(a) + "</td><td>" + e(b) + "</td></tr>" for a, b in rows)}</table></div>'
    return head(c, "preise.html", *m) + topbar(c, "preise.html") + f"""<main>
<section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(UI['home'][c])}</a> › {e(T['p_h1'][c])}</div><h1>{e(T['p_h1'][c])}</h1><p>{e(T['p_lead'][c])}</p></div></section>
<section class="band"><div class="wrap">{pcards(c)}<p style="margin-top:14px"><a href="gutschein.html"><b>🎁 {e(GS['band_p'][c])} →</b></a></p></div></section>
<section class="band soft"><div class="wrap"><h2>{e(UI['tools_h'][c])}</h2><p>{e(UI['tools_p'][c])} <a href="werkzeug.html"><b>{e(TX['tools_h'][c])} →</b></a></p><div class="pgrid">{blocks}</div></div></section>
{planner(c)}
{contact(c)}</main>""" + hwcfg(c) + footer(c)

def page_rules(c):
    m = META["regeln"][c]; h, p, groups = RULES[c]
    g = "".join(f'<div class="pblock"><h2>{e(t)}</h2><ul>{"".join("<li>" + e(x) + "</li>" for x in items)}</ul></div>' for t, items in groups)
    return head(c, "regeln.html", *m) + topbar(c, "regeln.html") + f"""<main>
<section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(UI['home'][c])}</a> › {e(h)}</div><h1>{e(h)}</h1><p>{e(p)}</p></div></section>
<section class="band"><div class="wrap"><div class="rules">{g}</div><p style="margin-top:18px"><a href="{up(c)}agb.html">{e(UI['agb_link'][c])} →</a></p></div></section>
{contact(c)}</main>""" + footer(c)

HOLIDAYS = ["2026-12-25", "2026-12-26", "2027-01-01", "2027-03-26", "2027-03-29", "2027-05-01", "2027-05-06", "2027-05-17", "2027-05-27", "2027-10-03", "2027-12-25", "2027-12-26"]
CLOSED_RANGES = [["2026-12-23", "2027-01-10"]]

def page_book(c):
    m = META["buchen"][c]; B = BK[c]
    cfg = {"ep": ENDPOINT, "wa": WA, "lang": c, "B": B, "wd": WD[c], "hol": HOLIDAYS, "closed": CLOSED_RANGES,
           "lifts": {"wk": [1, 2, 3], "sat": [1, 2, 3, 5], "big": [7]}, "floorCap": 7, "open": 9, "close": 18, "closeSat": 19, "days": 42,
           "TL": TLS.as_js(c), "X": {k: v[c] for k, v in TX.items()}}
    body = f"""<main>
<section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(UI['home'][c])}</a> › {e(B['h'])}</div><h1>{e(B['h'])}</h1><p>{e(B['p'])}</p></div></section>
<section class="band"><div class="wrap"><form class="bk" id="bk" novalidate>
<fieldset><legend>{e(B['s1'])}</legend><div class="bt">
<label><input type="radio" name="t" value="lift" checked><b>{e(B['type_lift'])}</b><small>{e(B['type_lift_d'])}</small></label>
<label><input type="radio" name="t" value="big"><b>{e(B['type_big'])}</b><small>{e(B['type_big_d'])}</small></label>
<label><input type="radio" name="t" value="floor"><b>{e(B['type_floor'])}</b><small>{e(B['type_floor_d'])}</small></label></div>
<label class="cartsw"><input type="checkbox" name="cart" checked> {e(B['cart'])}</label></fieldset>
<fieldset><legend>{e(B['s2'])}</legend><p class="note vachint" id="vachint" hidden>{e(TX['vac'][c])} <button type="button" class="linkbtn" id="vacgo"></button></p><div class="days" id="days"></div><div id="slotsinfo" class="note"></div><div class="slots" id="slots"></div><div class="durs" id="durs"></div>
<div class="wl" id="wl" hidden><h3>{e(TX['wl_h'][c])}</h3><p class="note">{e(TX['wl_p'][c])}</p><div class="bkgrid">
<label class="f">{e(B['name'])} *<input id="wl_name" autocomplete="name"></label><label class="f">{e(B['phone'])} *<input id="wl_phone" type="tel" inputmode="tel" autocomplete="tel"></label>
<label class="f">{e(TX['bk_email'][c])}<input id="wl_mail" type="email" inputmode="email" autocomplete="email"></label><label class="f">{e(TX['wl_hours'][c])}<select id="wl_h">{''.join(f'<option value="{i}"{" selected" if i == 2 else ""}>{i}</option>' for i in range(1, 9))}</select></label></div>
<button type="button" class="btn btn-ghost" id="wl_go">{e(TX['wl_send'][c])}</button><div class="bkmsg" id="wl_msg" role="status"></div></div></fieldset>
<fieldset><legend>{e(TX['bk_x'][c].replace('4.', '3.'))}</legend><p class="note">{e(TX['bk_x_p'][c])}</p><div id="xtr"></div></fieldset>
<fieldset><legend>{e(B['s3'].replace('3.', '4.'))}</legend><div class="bkgrid">
<label class="f">{e(B['name'])} *<input name="name" autocomplete="name" required></label>
<label class="f">{e(B['phone'])} *<input name="phone" type="tel" autocomplete="tel" inputmode="tel" required></label>
<label class="f">{e(B['car'])} *<input name="car" required></label>
<label class="f">{e(B['job'])}<input name="job"></label>
<label class="f">{e(TX['bk_email'][c])}<input name="email" type="email" autocomplete="email" inputmode="email"></label></div>
<label class="agree"><input type="checkbox" name="rv"> <span>{e(TX['bk_rv'][c])}</span></label>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label class="agree"><input type="checkbox" name="agree" required> <span>{B['agree'] if c != 'de' else B['agree']}</span></label></fieldset>
<div class="bksum"><div class="info" id="sum">–</div><button class="btn btn-main" type="submit" id="send">{e(B['send'])}</button></div><div class="bkmsg" id="msg" role="alert"></div>
</form><div id="ok" hidden></div></div></section>
{contact(c)}</main>
<script>window.BKCFG={json.dumps(cfg, ensure_ascii=False)};</script><script src="/assets/book.js?v={BK_H}" defer></script>"""
    return head(c, "buchen.html", *m) + topbar(c, "buchen.html") + body + footer(c)

def page_voucher(c):
    g = {k: v[c] for k, v in GS.items()}; B = BK[c]
    opts = [("v25", g["o_25"]), ("v50", g["o_50"]), ("v100", g["o_100"]), ("day", g["o_day"]), ("10h", g["o_10h"]), ("own", g["o_own"])]
    radios = "".join(f'<label><input type="radio" name="kind" value="{k}"{" checked" if k == "v50" else ""}><b>{e(t)}</b></label>' for k, t in opts)
    steps = "".join(f'<div class="step"><b>{e(a)}</b><p>{e(b)}</p></div>' for a, b in g["how"])
    cfg = {"ep": ENDPOINT, "lang": c, "ok": g["ok"], "need": TX["wl_err"][c], "err": B.get("err", "Fehler – bitte per WhatsApp: " + PHONE_H), "send": g["send"]}
    body = f"""<main><section class="phead slim"><div class="wrap"><div class="crumb"><a href="index.html">{e(UI['home'][c])}</a> › {e(g['h1'])}</div><h1>{e(g['h1'])}</h1><p>{e(g['lead'])}</p><p class="note xmas" data-until="2026-12-23">{e(g['xmas'])}</p></div></section>
<section class="band"><div class="wrap"><div class="steps">{steps}</div></div></section>
<section class="band soft"><div class="wrap"><form class="bk" id="gs" novalidate><fieldset><legend>{e(g['what'])}</legend><div class="bt gsk">{radios}</div>
<div class="bkgrid"><label class="f" id="gs_amt" hidden>{e(g['amount'])}<input name="amount" type="number" min="10" max="1000" step="5" value="75"></label><label class="f">{e(g['qty'])}<select name="qty">{''.join(f'<option>{i}</option>' for i in range(1, 6))}</select></label>
<label class="f">{e(g['for'])}<input name="forname"></label><label class="f">{e(g['pick'])}<input name="pick" placeholder="19.12."></label></div></fieldset>
<fieldset><legend>{e(B['s3'].replace('3. ', ''))}</legend><div class="bkgrid"><label class="f">{e(B['name'])} *<input name="name" autocomplete="name"></label><label class="f">{e(B['phone'])} *<input name="phone" type="tel" inputmode="tel" autocomplete="tel"></label>
<label class="f">{e(TX['bk_email'][c])}<input name="email" type="email" inputmode="email" autocomplete="email"></label><label class="f">{e(g['note'])}<input name="note"></label></div><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"></fieldset>
<div class="bksum" style="position:static">  <div class="info">{e(UI['hours_v'][c])}<br>Rheingaustraße 19, 65375 Oestrich-Winkel</div><button class="btn btn-main" type="submit" id="gs_send">{e(g['send'])}</button></div><div class="bkmsg" id="gs_msg" role="alert"></div></form><div id="gs_ok" class="note" hidden></div></div></section>
{contact(c)}</main>
<script>window.GSCFG={json.dumps(cfg, ensure_ascii=False)};</script><script src="/assets/gs.js?v={BK_H}" defer></script>"""
    return head(c, "gutschein.html", g["title"], g["desc"]) + topbar(c, "gutschein.html") + body + footer(c)

def legal(kind):
    c = "de"
    kfz_ds = open("../kfzsite/site/datenschutz.html", encoding="utf-8").read()
    if kind == "impressum":
        title = "Impressum – Hobbywerkstatt am Rhein"
        body = f"""<h1>Impressum</h1><h2>Angaben gemäß § 5 DDG</h2>
<p>KFZ-Technik Kravchuk – Hobbywerkstatt am Rhein und KFZ Werkstatt am Rhein<br>Inhaber: Nazarii Kravchuk (Einzelunternehmen)<br>Rheingaustraße 19<br>65375 Oestrich-Winkel<br>Deutschland</p>
<h2>Kontakt</h2><p>Telefon / WhatsApp: {PHONE_H}<br>E-Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>
<h2>Umsatzsteuer-ID</h2><p>Umsatzsteuer-Identifikationsnummer gemäß § 27a Umsatzsteuergesetz: DE361317188</p>
<h2>Handwerksrolle</h2><p>Eingetragen in die Handwerksrolle der Handwerkskammer Wiesbaden (Kraftfahrzeugtechniker), Betriebsnummer 124023.</p>
<h2>Verantwortlich für den Inhalt</h2><p>Nazarii Kravchuk, Anschrift wie oben.</p>
<h2>Verbraucherstreitbeilegung</h2><p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<h2>Haftung für Inhalte und Links</h2><p>Die Inhalte dieser Website wurden mit größter Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität können wir jedoch keine Gewähr übernehmen. Für Inhalte externer Links sind ausschließlich deren Betreiber verantwortlich.</p>
<h2>Bildnachweis</h2><p>Symbolfotos: <a href="https://unsplash.com" rel="noopener">Unsplash</a> (Unsplash-Lizenz). Die Fotos werden von unserem eigenen Server ausgeliefert.</p>"""
    elif kind == "datenschutz":
        title = "Datenschutzerklärung – Hobbywerkstatt am Rhein"
        b = re.search(r"<main[^>]*>(.*)</main>", kfz_ds, re.S).group(1)
        b = re.sub(r'<section class="band"><div class="wrap legal-text[^"]*">|</div></section>', "", b)
        b = b.replace("KFZ-Technik Kravchuk – KFZ Werkstatt am Rhein", "KFZ-Technik Kravchuk – Hobbywerkstatt am Rhein / KFZ Werkstatt am Rhein")
        b = re.sub(r"<h2>4\. Terminanfrage.*?(?=<h2>5\.)", """<h2>4. Online-Buchung einer Hebebühne</h2><p>Wenn Sie über unser Buchungsformular eine Hebebühne oder einen Arbeitsplatz reservieren, verarbeiten wir Ihren Namen, Ihre Telefonnummer, Ihr Fahrzeug, Ihre Angaben zur geplanten Arbeit, gewählte Extras sowie Datum und Uhrzeit der Buchung und – wenn Sie sie angeben – Ihre E-Mail-Adresse. An die E-Mail-Adresse senden wir die Buchungsbestätigung und eine Erinnerung etwa einen Tag vor dem Termin (Art. 6 Abs. 1 lit. b DSGVO). Nur wenn Sie im Formular ausdrücklich zustimmen, bitten wir Sie nach dem Termin einmalig per E-Mail um eine Bewertung bei Google (Art. 6 Abs. 1 lit. a DSGVO); diese Einwilligung können Sie jederzeit formlos widerrufen, z. B. per E-Mail an service@werkstatt-am-rhein.de. Die E-Mails werden über Google (Gmail) versendet. Die Daten werden über Google Apps Script direkt in den Google-Kalender unserer Werkstatt eingetragen (Google Ireland Ltd., Gordon House, Barrow Street, Dublin 4, Irland) und dienen der Durchführung der Reservierung und des Nutzungsvertrags (Art. 6 Abs. 1 lit. b DSGVO). Tragen Sie sich für einen ausgebuchten Tag auf die Warteliste ein, speichern wir Name, Telefonnummer, gewünschten Tag und Stundenzahl sowie – falls angegeben – Ihre E-Mail-Adresse, um Sie zu informieren, sobald etwas frei wird (Art. 6 Abs. 1 lit. b DSGVO); der Eintrag wird nach dem gewünschten Tag automatisch gelöscht. Bestellen Sie einen Gutschein oder eine 10-Stunden-Karte, verarbeiten wir Ihre Angaben zur Abwicklung der Bestellung (Art. 6 Abs. 1 lit. b DSGVO). Wir löschen die Buchungsdaten spätestens 12 Monate nach dem Termin, soweit keine gesetzlichen Aufbewahrungspflichten bestehen. Klicken Sie auf einen WhatsApp-Link, wird WhatsApp (WhatsApp Ireland Ltd., Merrion Road, Dublin 4, Irland) geöffnet; Ihre Nachricht wird erst gesendet, wenn Sie dort selbst auf „Senden" tippen.</p>
<h2>4a. Videoüberwachung</h2><p>Die Werkstatthalle wird zum Schutz vor Diebstahl und Sachbeschädigung sowie zur Aufklärung von Unfällen videoüberwacht (Art. 6 Abs. 1 lit. f DSGVO). Hinweisschilder befinden sich vor Ort. Aufnahmen werden gelöscht, sobald sie für diesen Zweck nicht mehr erforderlich sind.</p>""", b, flags=re.S)
        body = b
    elif kind == "agb":
        title = "AGB – Hobbywerkstatt am Rhein"
        body = open("legal_agb.html", encoding="utf-8").read()
    else:
        title = "Widerrufsrecht – Hobbywerkstatt am Rhein"
        body = open("legal_widerruf.html", encoding="utf-8").read()
    return head(c, kind + ".html", title, title) + topbar(c, kind + ".html") + f'<main><section class="band"><div class="wrap legal-text" style="max-width:820px">{body}</div></section></main>' + footer(c)


K = "https://www.werkstatt-am-rhein.de/"
REDIRECTS = [
 ("/leistungen/", "/", 301), ("/leistungen/reifenwechsel-und-auswuchten/*", K + "reifenservice", 301), ("/leistungen/partikelfilter-reinigung/*", K + "dpf-reinigen-statt-tauschen", 301),
 ("/leistungen/multimedia-und-rueckfahrkamera-nachruesten/*", K + "multimedia", 301),
 ("/preisliste/", "/preise", 301), ("/preisliste/platz-ohne-buehne/", "/preise", 301), ("/preisliste/hebebuehnen/", "/preise", 301),
 ("/preisliste/service-und-parken/", "/werkzeug", 301), ("/preisliste/werkzeug-und-preise/", "/werkzeug", 301),
 ("/kontakt/", "/", 301), ("/online-buchen/", "/buchen", 301), ("/dom-na-kolesah-do-6-t/", "/ru/", 301), ("/arenda-podemnika/", "/ru/buchen", 301),
 ("/nashi-uslugi/", "/ru/", 301), ("/nashi-poslugi/", "/uk/", 301), ("/nashi-poslugi/orenda-pidyomnika/", "/uk/buchen", 301), ("/nashi-poslugi/budinok-na-kolesah-do-6-t/", "/uk/", 301),
 ("/our-services/", "/en/", 301), ("/werkstattordnung/", "/regeln", 301), ("/werkstattordnung/werkstattordnung-l-de/", "/regeln", 301),
 ("/werkstattordnung/workshop-rules-l-en/", "/en/regeln", 301), ("/werkstattordnung/pravila-masterskoy-l-ru/", "/ru/regeln", 301), ("/werkstattordnung/pravila-maysterni-l-ua/", "/uk/regeln", 301),
 ("/portfolio/", "/", 301),
]

def write(path, s):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(s)

n = 0
for c in LANGS:
    d = pre(c)
    for name, fn in (("index.html", page_index), ("preise.html", page_prices), ("werkzeug.html", page_tools), ("regeln.html", page_rules), ("buchen.html", page_book), ("gutschein.html", page_voucher)):
        write(d + name, fn(c)); n += 1
for pst in POSTS:
    write(f"blog/{pst['slug']}/index.html", page_post(pst)); n += 1
write("blog/index.html", page_blog_index()); n += 1
for l in ("uk", "ru"):
    for pst in POSTS_L[l]:
        write(f"{l}/blog/{pst['slug']}/index.html", page_post(pst, l)); n += 1
    write(f"{l}/blog/index.html", page_blog_index(l)); n += 1
for ct in CITIES:
    write(ct["slug"] + ".html", page_city(ct)); n += 1
for l in ("uk", "ru"):
    for ct in CITIES_L[l]:
        write(l + "/" + ct["slug"] + ".html", page_city(ct, l)); n += 1
for k in ("impressum", "datenschutz", "agb", "widerrufsrecht"):
    write(k + ".html", legal(k)); n += 1
    for c in LANGS[1:]:
        write(c + "/" + k + ".html", f'<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=../{k}.html"><link rel="canonical" href="{BASE}{k}">'); n += 1
sm = "".join(f"<url><loc>{url(c, p)}</loc></url>" for c in LANGS for p in ("index.html", "preise.html", "werkzeug.html", "buchen.html", "regeln.html", "gutschein.html")) + "".join(f"<url><loc>{BASE}{k}</loc></url>" for k in ("impressum", "datenschutz", "agb", "widerrufsrecht")) + f"<url><loc>{BASE}blog/</loc></url>" + "".join(f"<url><loc>{BASE}blog/{x['slug']}/</loc><lastmod>{x['date']}</lastmod></url>" for x in POSTS) + "".join(f"<url><loc>{BASE}{x['slug']}</loc></url>" for x in CITIES) + "".join(f"<url><loc>{BASE}{l}/{x['slug']}</loc></url>" for l in ("uk", "ru") for x in CITIES_L[l]) + "".join(f"<url><loc>{BASE}{l}/blog/</loc></url>" + "".join(f"<url><loc>{BASE}{l}/blog/{x['slug']}/</loc><lastmod>{x['date']}</lastmod></url>" for x in POSTS_L[l]) for l in ("uk", "ru"))
write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
_rl = []
for a, b, c in REDIRECTS:
    _rl.append(f"{a} {b} {c}")
    if a.endswith("/") and a != "/" and not a.endswith("*"):
        _rl.append(f"{a[:-1]} {b} {c}")
write("_redirects", "\n".join(_rl) + "\n")
write("404.html", re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', head("de", "404.html", "Seite nicht gefunden | Hobbywerkstatt am Rhein", "Diese Seite gibt es nicht mehr.", alt=False, base=True)) + topbar("de", "404.html", home=True) + """<main><section class="phead slim"><div class="wrap"><h1>Seite nicht gefunden</h1><p>Diese Seite gibt es nicht mehr. Hier geht es weiter:</p><p><a class="btn btn-main" href="buchen.html">Hebebühne buchen</a> <a class="btn btn-ghost" href="preise.html">Preise</a> <a class="btn btn-ghost" href="index.html">Startseite</a></p></div></section></main>""" + footer("de"))
_L = ["# Hobbywerkstatt am Rhein", "",
 "> Selbsthilfe- und Mietwerkstatt in Oestrich-Winkel (Rheingau), ca. 15 Minuten von Wiesbaden, 30 Minuten von Mainz und Frankfurt. Hebebühne mieten und das eigene Auto selbst reparieren – ab 14,50 € pro Stunde, mit Werkzeug, Diagnose-Tablet und Hilfe vom Mechaniker auf Wunsch. Wir sprechen Deutsch, Englisch, Ukrainisch, Russisch und Polnisch.", "",
 "## Kontakt",
 "- Adresse: Rheingaustraße 19, 65375 Oestrich-Winkel, Deutschland",
 f"- Telefon/WhatsApp: {PHONE_H} (https://wa.me/{WA})",
 f"- E-Mail: {MAIL}",
 "- Öffnungszeiten: Mo–Fr 09:00–18:00, Sa 09:00–19:00, So geschlossen",
 f"- Online buchen: {BASE}buchen.html",
 f"- Google-Bewertung: {NREV}+ Bewertungen, Ø 4,9 Sterne", "",
 "## Besonderheiten",
 "- Hebebühnen von Twin Busch (4,2 t), Mo–Fr 4 und samstags 5 zur Miete, eine davon bis 6 t – passend für Transporter, Wohnmobile und Autos mit hohen Schwellern",
 "- Werkzeugwagen, Werkzeugpakete (Bremsen, Fahrwerk, Zahnriemen, Kupplung, Motorausbau), Reifenmontier- und Wuchtmaschine, Diagnose-Tablet",
 "- Fachgerechte Entsorgung von Altöl, Filtern, Flüssigkeiten und Reifen vor Ort",
 "- Unter der Woche fast immer freie Plätze; samstags früh buchen",
 "- Im gleichen Gebäude: KFZ Werkstatt am Rhein (Reparatur durch Mechaniker, HU/AU durch TÜV SÜD) – https://www.werkstatt-am-rhein.de", "",
 "## Preise (inkl. MwSt.)"]
for _g, _items in PT["de"]:
    _L.append(f"### {_g}")
    _L += [f"- {a}: {b}" for a, b in _items]
_L += ["", "## Seiten", f"- [Preise]({BASE}preise.html)", f"- [Online buchen]({BASE}buchen.html)", f"- [Regeln]({BASE}regeln.html)", f"- [Gutschein]({BASE}gutschein.html)",
 f"- [Mietwerkstatt Wiesbaden]({BASE}mietwerkstatt-wiesbaden.html)", f"- [Mietwerkstatt Mainz]({BASE}mietwerkstatt-mainz.html)", f"- [Selbsthilfewerkstatt Frankfurt]({BASE}selbsthilfewerkstatt-frankfurt.html)",
 f"- English: {BASE}en/ · Українська: {BASE}uk/ · Русский: {BASE}ru/ · Polski: {BASE}pl/"]
write("llms.txt", "\n".join(_L) + "\n")
INDEXNOW="738f0f4149ad4106d3dca8405f7578fb"
write(INDEXNOW+".txt", INDEXNOW)
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/assets/*\n  Cache-Control: public, max-age=604800\n/assets/css/*\n  ! Cache-Control\n  Cache-Control: public, max-age=31536000, immutable\n")
print("ok", n)
