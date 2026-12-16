# Visual extras: region map, trust strip, review carousel, price cards, reveal/parallax script
from html import escape as e

# approximate lat/lon of towns we serve
GEO = {"wiesbaden": (50.082, 8.240), "eltville": (50.028, 8.117), "geisenheim": (49.985, 7.967), "ruedesheim": (49.979, 7.923),
       "mainz": (49.993, 8.247), "frankfurt": (50.110, 8.682), "ingelheim": (49.972, 8.060), "bingen": (49.967, 7.899),
       "bad-schwalbach": (50.140, 8.070), "taunusstein": (50.143, 8.152), "hochheim": (50.012, 8.353), "idstein": (50.220, 8.268),
       "walluf": (50.040, 8.160), "kiedrich": (50.040, 8.083), "schlangenbad": (50.093, 8.103), "lorch": (50.043, 7.803),
       "hofheim": (50.090, 8.447)}
HOME = (50.006, 8.020)  # Oestrich-Winkel, Rheingaustraße 19
LON0, LON1, LAT0, LAT1 = 7.74, 8.74, 49.93, 50.25
W, H = 1000, 520

def xy(lat, lon):
    return round((lon - LON0) / (LON1 - LON0) * W, 1), round((LAT1 - lat) / (LAT1 - LAT0) * H, 1)

# Rhine (Lorch -> Bingen -> along Rheingau -> Mainz -> south) and Main (Mainz -> Frankfurt)
RHINE = [(50.10, 7.74), (50.06, 7.78), (50.043, 7.803), (50.00, 7.86), (49.972, 7.905), (49.978, 7.94), (49.990, 7.99), (50.004, 8.03),
         (50.020, 8.09), (50.030, 8.13), (50.035, 8.17), (50.030, 8.21), (50.020, 8.24), (50.003, 8.27), (49.985, 8.29), (49.955, 8.33), (49.93, 8.36)]
MAIN = [(50.001, 8.288), (50.010, 8.33), (50.005, 8.38), (50.030, 8.43), (50.080, 8.50), (50.095, 8.58), (50.105, 8.65), (50.110, 8.74)]

def _path(pts):
    p = [xy(a, b) for a, b in pts]
    d = f"M{p[0][0]},{p[0][1]}"
    for i in range(1, len(p)):
        x0, y0 = p[i - 1]; x1, y1 = p[i]
        d += f" Q{x0},{y0} {(x0 + x1) / 2},{(y0 + y1) / 2}"
    return d + f" T{p[-1][0]},{p[-1][1]}"

MAP_T = {
 "de": ("So nah sind wir", "Fahrzeit zur KFZ Werkstatt am Rhein in Oestrich-Winkel – direkt an der B42 im Rheingau.", "Min.", "Unsere Werkstatt", "Rhein", "Main"),
 "en": ("This close to you", "Driving time to KFZ Werkstatt am Rhein in Oestrich-Winkel – right on the B42 in the Rheingau.", "min", "Our garage", "Rhine", "Main"),
 "uk": ("Ми зовсім поруч", "Час їзди до KFZ Werkstatt am Rhein в Острих-Вінкелі – прямо на трасі B42 у Райнгау.", "хв", "Наша майстерня", "Рейн", "Майн"),
 "ru": ("Мы совсем рядом", "Время в пути до KFZ Werkstatt am Rhein в Острих-Винкеле – прямо на трассе B42 в Райнгау.", "мин", "Наша мастерская", "Рейн", "Майн"),
 "pl": ("Jesteśmy blisko", "Czas dojazdu do KFZ Werkstatt am Rhein w Oestrich-Winkel – przy drodze B42 w Rheingau.", "min", "Nasz warsztat", "Ren", "Men"),
}
SMALL = {"hofheim", "hochheim", "bad-schwalbach", "lorch", "ingelheim", "taunusstein"}
BIG = {"wiesbaden", "mainz", "frankfurt", "ruedesheim", "bingen", "eltville", "idstein", "ingelheim", "taunusstein", "hofheim", "lorch", "hochheim", "bad-schwalbach"}

OFF = {"bingen": (-14, 26, "end"), "ruedesheim": (-16, -16, "end"), "ingelheim": (16, 34, "start"), "eltville": (12, 30, "start"),
       "frankfurt": (-14, -18, "end"), "bad-schwalbach": (-14, -8, "end"), "lorch": (14, -10, "start")}
def _lab(slug, lab, mins, u):
    dx, dy, an = OFF.get(slug, (12, -8, "start"))
    return f'<text x="{dx}" y="{dy}" text-anchor="{an}">{e(lab)}</text><text class="mn" x="{dx}" y="{dy + 20}" text-anchor="{an}">~{mins} {u}</text>'
def region_map(L, cities, cname, hl=None, intro=True):
    c = L["code"]; T = MAP_T[c]; hx, hy = xy(*HOME)
    lines, dots = [], []
    for slug, name, mins in cities:
        if slug not in GEO: continue
        x, y = xy(*GEO[slug]); on = (slug == hl)
        lab = cname(c, slug, name).replace(" am Rhein", "").replace(" am Main", "").replace(" am Taunus", "")
        show = on or slug in BIG or hl is None and slug in BIG
        if slug in BIG or on:
            lines.append(f'<path class="rl{" on" if on else ""}" d="M{hx},{hy} Q{(hx + x) / 2},{min(hy, y) - 40} {x},{y}"/>')
        dots.append(f'<g class="ct{" on" if on else ""}{" sm" if slug in SMALL and not on else ""}" transform="translate({x},{y})"><circle r="{9 if on else 6}"/>'
                    + (_lab(slug, lab, mins, T[2]) if show else "")
                    + '</g>')
    svg = f'''<svg class="rmap" viewBox="0 0 {W} {H}" role="img" aria-label="{e(T[0])}">
<defs><linearGradient id="rmg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b2552"/><stop offset="1" stop-color="#0f3a66"/></linearGradient>
<pattern id="rmd" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#fff" opacity=".08"/></pattern>
<radialGradient id="rmh"><stop offset="0" stop-color="#f8b703" stop-opacity=".45"/><stop offset="1" stop-color="#f8b703" stop-opacity="0"/></radialGradient></defs>
<rect width="{W}" height="{H}" rx="26" fill="url(#rmg)"/><rect width="{W}" height="{H}" rx="26" fill="url(#rmd)"/>
<path d="{_path(RHINE)}" class="rv1"/><path d="{_path(MAIN)}" class="rv2"/>
<text class="rvl" x="{xy(49.99, 8.15)[0]}" y="{xy(49.99, 8.15)[1] + 26}">{e(T[4])}</text><text class="rvl" x="{xy(50.07, 8.53)[0]}" y="{xy(50.07, 8.53)[1] + 26}">{e(T[5])}</text>
{"".join(lines)}{"".join(dots)}
<g transform="translate({hx},{hy})"><circle r="60" fill="url(#rmh)"/><circle class="pulse" r="14"/><circle r="11" fill="#f8b703" stroke="#fff" stroke-width="3"/>
<g transform="translate(-70,-62)"><rect width="140" height="30" rx="15" fill="#f8b703"/><text x="70" y="20" text-anchor="middle" class="hl">{e(T[3])}</text></g></g>
</svg>'''
    head = f'<h2>{e(T[0])}</h2><p>{e(T[1])}</p>' if intro else ""
    return head + f'<div class="rmapw">{svg}</div>'

def trust_strip(L, stats, svg):
    ic = ["star", "shield", "lift", "lang"]
    it = "".join(f'<div><span class="ti">{svg(ic[i % 4], 20)}</span><b>{e(a)}</b><span>{e(b)}</span></div>' for i, (a, b) in enumerate(stats))
    return f'<section class="tstrip"><div class="wrap">{it}</div></section>'

def initials(n):
    p = [x for x in n.replace(".", " ").split() if x]
    return (p[0][0] + (p[1][0] if len(p) > 1 else "")).upper()

AV = ["#029fe2", "#f8b703", "#7c5cff", "#16a34a", "#e11d48", "#0ea5a4"]

def quotes_carousel(quotes, h, maps_url):
    cards = "".join(f'<figure class="quote qc"><div class="qtop"><span class="av" style="background:{AV[i % len(AV)]}">{e(initials(n))}</span><span class="qn"><b>{e(n)}</b><small>Google · ★★★★★</small></span><span class="gg" aria-hidden="true">G</span></div><blockquote lang="de">„{e(t)}“</blockquote></figure>' for i, (n, t) in enumerate(quotes))
    return (f'<section class="band soft"><div class="wrap"><div class="qhead"><div><h2>{e(h[0])}</h2><p class="sub">{e(h[1])}</p></div>'
            f'<div class="qnav"><button type="button" class="qb" data-d="-1" aria-label="←">←</button><button type="button" class="qb" data-d="1" aria-label="→">→</button></div></div>'
            f'<div class="qtrack" tabindex="0">{cards}</div><p style="margin-top:18px"><a class="lnk" href="{maps_url}" rel="noopener">{e(h[2])} →</a></p></div></section>'
            '<script>document.querySelectorAll(".qhead").forEach(function(h){var t=h.parentNode.querySelector(".qtrack");h.querySelectorAll(".qb").forEach(function(b){b.addEventListener("click",function(){var c=t.querySelector(".qc");t.scrollBy({left:(c?c.offsetWidth+16:320)*+b.dataset.d,behavior:"smooth"})})})});</script>')

POP = {"de": "Beliebt", "en": "Popular", "uk": "Популярне", "ru": "Популярное", "pl": "Popularne"}

def price_cards(L, S, prows, svc, icon, featured="hu-tuev"):
    c = L["code"]; out = ""
    for k in svc:
        lab, pr = prows(c, k)[0]
        f = k == featured
        out += (f'<a class="tcard{" feat" if f else ""}" href="{k}.html">' + (f'<span class="pop">{e(POP[c])}</span>' if f else "")
                + f'<span class="ic">{icon(k)}</span><b>{e(S[k]["t"])}</b><small>{e(lab)}</small><span class="tp">{e(pr)}</span>'
                + f'<span class="tgo">{e(L["more"])} →</span></a>')
    return f'<div class="tcards">{out}</div>'

FX_JS = """<script>(function(){var R=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(!R&&'IntersectionObserver' in window){var seen=new WeakSet(),io=new IntersectionObserver(function(es){es.forEach(function(x){var t=x.target;if(!seen.has(t)){seen.add(t);if(x.isIntersecting){io.unobserve(t)}else{t.classList.add('rv')}return}if(x.isIntersecting){t.classList.add('in');io.unobserve(t)}})},{rootMargin:'0px 0px -8% 0px'});
document.querySelectorAll('.band h2,.card,.acard,.quote,.titem,.step,.pi,.tcard,.rmapw,.pcard,.tstrip>.wrap>div,.form,.art>h2').forEach(function(el){io.observe(el)});}
var cn=document.querySelectorAll('[data-count]');if(cn.length&&'IntersectionObserver' in window){var co=new IntersectionObserver(function(es){es.forEach(function(x){if(!x.isIntersecting)return;co.unobserve(x.target);var el=x.target,to=parseFloat(el.dataset.count),dec=(el.dataset.count.split('.')[1]||'').length,suf=el.dataset.suf||'',sep=el.dataset.sep||'.',t0=null;if(R){return}
function f(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/1200),v=to*(1-Math.pow(1-p,3));el.textContent=v.toFixed(dec).replace('.',sep)+suf;if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)})},{threshold:.4});cn.forEach(function(el){co.observe(el)})}
var ph=document.querySelector('.phero img');if(ph&&!R){var tk=0;addEventListener('scroll',function(){if(tk)return;tk=requestAnimationFrame(function(){tk=0;var y=Math.min(scrollY,600);ph.style.transform='scale(1.08) translateY('+(y*0.06)+'px)'})},{passive:true})}
})();</script>"""

FX_CSS = """
/* fx: reveal */
.rv{opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1)}.rv.in{opacity:1;transform:none}
/* fx: region map */
.rmapw{margin-top:22px;border-radius:26px;box-shadow:0 30px 70px -35px rgba(10,20,50,.7);overflow:hidden}
.rmap{display:block;width:100%;height:auto}
.rmap .rv1,.rmap .rv2{fill:none;stroke:#2aa8f0;stroke-width:16;stroke-linecap:round;opacity:.55}
.rmap .rv2{stroke-width:9;opacity:.45}
.rmap .rvl{fill:#7fd0ff;font:italic 600 18px "Barlow",sans-serif;opacity:.75;letter-spacing:3px}
.rmap .rl{fill:none;stroke:#f8b703;stroke-width:1.4;stroke-dasharray:3 7;opacity:.3}.rmap .rl.on{opacity:1;stroke-width:2.6}
.rmap .ct circle{fill:#fff;stroke:#1b2552;stroke-width:3}.rmap .ct.on circle{fill:#f8b703}
.rmap .ct text{fill:#fff;font:600 19px "Barlow",sans-serif;paint-order:stroke;stroke:#14204a;stroke-width:4px}
.rmap .ct text.mn{fill:#ffd24a;font-size:16px;font-weight:500}
.rmap .hl{fill:#1b2546;font:700 16px "Barlow",sans-serif}
.rmap .pulse{fill:none;stroke:#f8b703;stroke-width:3;transform-origin:center;animation:rmp 2.2s ease-out infinite}
@keyframes rmp{0%{r:12;opacity:.9}100%{r:46;opacity:0}}
@media (prefers-reduced-motion:reduce){.rmap .pulse{animation:none}}
@media (max-width:640px){.rmap .ct text{font-size:30px}.rmap .ct text.mn{display:none}.rmap .ct.sm text{display:none}.rmapw{border-radius:18px;margin-inline:-6px}}
/* fx: trust strip */
.tstrip{padding:0 max(5vw,16px)}
.tstrip .wrap{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;transform:translateY(-26px)}
.tstrip .wrap>div{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;column-gap:12px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 16px;box-shadow:0 16px 34px -22px rgba(10,20,50,.55)}
.tstrip .ti{grid-row:1/3;width:40px;height:40px;border-radius:12px;display:grid;place-items:center;color:var(--accent);background:linear-gradient(150deg,rgba(248,183,3,.18),rgba(2,159,226,.10));border:1px solid rgba(248,183,3,.3)}
.tstrip b{font-family:"Barlow Condensed",sans-serif;font-size:24px;line-height:1.05}.tstrip span:not(.ti){font-size:14px;color:var(--mute);line-height:1.3}
@media (max-width:760px){.tstrip .wrap{grid-template-columns:repeat(2,minmax(0,1fr));transform:translateY(-18px)}.tstrip b{font-size:20px}}
/* fx: reviews carousel */
.qhead{display:flex;align-items:end;justify-content:space-between;gap:16px;flex-wrap:wrap}
.qnav{display:flex;gap:8px}.qb{width:46px;height:46px;border-radius:50%;border:1px solid var(--line);background:var(--card);color:var(--ink);font-size:18px;cursor:pointer;transition:all .2s}
.qb:hover{background:var(--accent);color:#1b2546;border-color:var(--accent)}
.qtrack{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(300px,calc((100% - 32px)/3));gap:16px;overflow-x:auto;scroll-snap-type:x mandatory;padding:18px 2px 10px;scrollbar-width:none}
.qtrack::-webkit-scrollbar{display:none}
.qc{scroll-snap-align:start;position:relative;padding:24px;border-radius:20px}
.qc::before{content:"\\201C";position:absolute;right:18px;top:2px;font:700 90px/1 Georgia,serif;color:var(--accent);opacity:.18}
.qtop{display:flex;align-items:center;gap:12px}
.qtop .av{width:46px;height:46px;border-radius:50%;display:grid;place-items:center;color:#fff;font:700 17px "Barlow",sans-serif;box-shadow:0 6px 16px -6px rgba(0,0,0,.4)}
.qtop .qn{display:flex;flex-direction:column;line-height:1.25}.qtop .qn small{color:var(--accent);font-size:13px;letter-spacing:1px}
.qtop .gg{margin-left:auto;width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font:700 16px Arial,sans-serif;color:#fff;background:conic-gradient(#ea4335 0 25%,#fbbc05 0 50%,#34a853 0 75%,#4285f4 0)}
@media (max-width:760px){.qtrack{grid-auto-columns:86%}}
/* fx: price cards */
.tcards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:18px}
@media (max-width:900px){.tcards{grid-template-columns:repeat(2,minmax(0,1fr))}}@media (max-width:480px){.tcards{gap:10px}.tcard{padding:16px}.tcard .tp{font-size:24px}.tcard b{font-size:18px}}
.whybox{margin-top:48px;padding:clamp(20px,3vw,34px);border-radius:24px;background:var(--soft);border:1px solid var(--line)}
.list.cols2{columns:2;column-gap:40px}.list.cols2 li{break-inside:avoid}@media (max-width:760px){.list.cols2{columns:1}}
.tcard{position:relative;display:flex;flex-direction:column;gap:6px;padding:20px;border-radius:20px;background:var(--card);border:1px solid var(--line);text-decoration:none;color:var(--ink);transition:transform .25s ease,box-shadow .25s ease,border-color .25s}
.tcard:hover{transform:translateY(-4px);border-color:rgba(248,183,3,.5);box-shadow:0 22px 40px -24px rgba(248,183,3,.6)}
.tcard .ic{width:44px;height:44px;border-radius:13px;display:grid;place-items:center;color:var(--accent);background:linear-gradient(150deg,rgba(248,183,3,.18),rgba(2,159,226,.10));border:1px solid rgba(248,183,3,.3)}
.tcard b{font-family:"Barlow Condensed",sans-serif;font-size:21px;line-height:1.15;margin-top:6px}
.tcard small{color:var(--mute);font-size:14px;line-height:1.35}
.tcard .tp{margin-top:auto;padding-top:10px;font-family:"Barlow Condensed",sans-serif;font-size:30px;font-weight:700;color:var(--ink)}
.tcard .tgo{font-size:14px;font-weight:600;color:var(--blue2)}
.tcard.feat{background:linear-gradient(160deg,#26346a,#1b2546);color:#fff;border-color:rgba(248,183,3,.6);box-shadow:0 26px 50px -26px rgba(248,183,3,.55)}
.tcard.feat small{color:#c9d6f2}.tcard.feat .tp{color:var(--accent)}.tcard.feat .tgo{color:#ffd24a}
.tcard .pop{position:absolute;top:14px;right:14px;background:var(--accent);color:#1b2546;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;padding:4px 10px;border-radius:999px}
"""

# ---------- price calculator ----------
import json as _json, re as _re
CALC_T = {
 "de": dict(h="Preisrechner: Was kostet mein Auftrag?", p="Wählen Sie die gewünschten Arbeiten – Sie sehen sofort einen Richtpreis. Den genauen Preis für Ihr Auto nennen wir vor der Reparatur.",
            sum="Richtpreis ab", none="Wählen Sie eine oder mehrere Arbeiten", sel="Ausgewählt", clr="Zurücksetzen", wa="Per WhatsApp anfragen",
            msg="Hallo! Ich möchte einen Preis anfragen für:", car="Mein Auto:", trust=["Preis vor der Reparatur", "Keine versteckten Kosten", "Beratung auf DE · EN · UA · RU · PL"], cta="Preis berechnen"),
 "en": dict(h="Price calculator: what will it cost?", p="Tick the jobs you need – you'll see a guide price straight away. We confirm the exact price for your car before any work.",
            sum="Guide price from", none="Choose one or more jobs", sel="Selected", clr="Reset", wa="Ask via WhatsApp",
            msg="Hello! I'd like a price for:", car="My car:", trust=["Price before the repair", "No hidden costs", "We speak DE · EN · UA · RU · PL"], cta="Calculate price"),
 "uk": dict(h="Калькулятор: скільки це коштуватиме?", p="Позначте потрібні роботи – одразу побачите орієнтовну ціну. Точну ціну для вашого авто назвемо ще до ремонту.",
            sum="Орієнтовно від", none="Оберіть одну або кілька робіт", sel="Обрано", clr="Очистити", wa="Запитати ціну у WhatsApp",
            msg="Добрий день! Хочу дізнатися ціну на:", car="Моє авто:", trust=["Ціна до початку ремонту", "Без прихованих доплат", "Говоримо DE · EN · UA · RU · PL"], cta="Розрахувати вартість"),
 "ru": dict(h="Калькулятор: сколько это будет стоить?", p="Отметьте нужные работы – сразу увидите ориентировочную цену. Точную цену для вашего авто назовём ещё до ремонта.",
            sum="Ориентировочно от", none="Выберите одну или несколько работ", sel="Выбрано", clr="Очистить", wa="Узнать цену в WhatsApp",
            msg="Здравствуйте! Хочу узнать цену на:", car="Моё авто:", trust=["Цена до начала ремонта", "Без скрытых доплат", "Говорим DE · EN · UA · RU · PL"], cta="Рассчитать стоимость"),
 "pl": dict(h="Kalkulator: ile to będzie kosztować?", p="Zaznacz potrzebne prace – od razu zobaczysz orientacyjną cenę. Dokładną cenę dla Twojego auta podamy przed naprawą.",
            sum="Orientacyjnie od", none="Wybierz jedną lub kilka prac", sel="Wybrano", clr="Wyczyść", wa="Zapytaj o cenę na WhatsApp",
            msg="Dzień dobry! Chcę zapytać o cenę:", car="Moje auto:", trust=["Cena przed naprawą", "Bez ukrytych dopłat", "Mówimy DE · EN · UA · RU · PL"], cta="Oblicz koszt"),
}

def _num(v):
    m = _re.search(r"(\d{1,3}(?:\.\d{3})*(?:,\d+)?)", v)
    if not m: return None
    return float(m.group(1).replace(".", "").replace(",", "."))

def calc_html(L, S, prows, order, icon, wa, book_label):
    c = L["code"]; T = CALC_T[c]; data = []
    for k in order:
        rows = []
        for lab, val in prows(c, k):
            n = _num(val)
            if not n or val.strip().startswith("0"): continue
            rows.append([lab, val, n])
        if rows: data.append({"k": k, "t": S[k]["t"], "r": rows})
    tabs = "".join(f'<button type="button" class="ctab{" on" if i == 0 else ""}" data-i="{i}"><span class="ic">{icon(d["k"])}</span><span>{e(d["t"])}</span></button>' for i, d in enumerate(data))
    trust = "".join(f'<li>{e(x)}</li>' for x in T["trust"])
    cur = "€"
    js = ("<script>(function(){var D=" + _json.dumps(data, ensure_ascii=False) + ",T=" + _json.dumps(T, ensure_ascii=False) + ",WA='" + wa + "',LOC='" + {"de":"de-DE","en":"en-GB","uk":"uk-UA","ru":"ru-RU","pl":"pl-PL"}[c] + "';"
          "var root=document.getElementById('rechner');if(!root)return;var list=root.querySelector('.crows'),sel=new Map(),fmt=function(n){return n.toLocaleString(LOC,{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' " + cur + "'};"
          "function show(i){root.querySelectorAll('.ctab').forEach(function(b){b.classList.toggle('on',+b.dataset.i===i)});list.innerHTML='';D[i].r.forEach(function(r,j){var id=D[i].k+':'+j,b=document.createElement('button');b.type='button';b.className='crow'+(sel.has(id)?' on':'');b.innerHTML='<span class=\"ck\"></span><span class=\"cl\"></span><span class=\"cp\"></span>';b.querySelector('.cl').textContent=r[0];b.querySelector('.cp').textContent=r[1];b.onclick=function(){if(sel.has(id))sel.delete(id);else sel.set(id,{t:D[i].t,l:r[0],v:r[1],n:r[2],k:D[i].k});b.classList.toggle('on');upd()};list.appendChild(b)})}"
          "function upd(){var s=0,items=[];sel.forEach(function(x){s+=x.n;items.push(x)});var o=root.querySelector('.csum b'),ul=root.querySelector('.csel');o.textContent=items.length?fmt(s):'–';root.querySelector('.cnone').hidden=!!items.length;ul.innerHTML='';items.forEach(function(x){var li=document.createElement('li');li.textContent=x.l+' – '+x.v;ul.appendChild(li)});"
          "var msg=T.msg+'\\n'+items.map(function(x){return '• '+x.l+' ('+x.v+')'}).join('\\n')+'\\n'+T.car+' ';var w=root.querySelector('.cwa');w.href='https://wa.me/'+WA+'?text='+encodeURIComponent(msg);w.classList.toggle('dis',!items.length);"
          "var bk=root.querySelector('.cbook');bk.href='termin.html'+(items.length?'#'+items[0].k:'');root.querySelector('.ccount').textContent=items.length;var cb=root.querySelector('.cbar');cb.hidden=!items.length;cb.querySelector('b').textContent=fmt(s);cb.querySelector('i').textContent=items.length+' ✓  →';o.classList.remove('pop');void o.offsetWidth;o.classList.add('pop')}"
          "root.querySelectorAll('.ctab').forEach(function(b){b.onclick=function(){show(+b.dataset.i)}});root.querySelector('.cclr').onclick=function(){sel.clear();show(+root.querySelector('.ctab.on').dataset.i);upd()};"
          "var h=location.hash.match(/rechner-([a-z-]+)/),st=0;if(h){D.forEach(function(d,i){if(d.k===h[1])st=i})}show(st);upd()})();</script>")
    return (f'<section class="band calcband" id="rechner"><div class="wrap"><div class="chead"><h2>{e(T["h"])}</h2><p>{e(T["p"])}</p></div>'
            f'<div class="calc"><div class="cleft"><div class="ctabs">{tabs}</div><div class="crows"></div><button type="button" class="cbar" hidden onclick="document.querySelector(\'.cright\').scrollIntoView({{behavior:\'smooth\',block:\'center\'}})"><span>{e(T["sum"])} <b></b></span><i></i></button></div>'
            f'<aside class="cright"><div class="csum"><span>{e(T["sum"])}</span><b>–</b></div><p class="cnone">{e(T["none"])}</p>'
            f'<p class="csl">{e(T["sel"])}: <span class="ccount">0</span> <button type="button" class="cclr">{e(T["clr"])}</button></p><ul class="csel"></ul>'
            f'<a class="btn btn-main cwa" href="#">{e(T["wa"])}</a><a class="btn btn-ghost dark cbook" href="termin.html">{e(book_label)}</a><ul class="ctrust">{trust}</ul></aside></div></div></section>' + js)

CALC_CSS = """
.calcband{background:radial-gradient(800px 400px at 0% 0%,rgba(2,159,226,.10),transparent),radial-gradient(700px 400px at 100% 100%,rgba(248,183,3,.10),transparent)}
.chead{max-width:760px}
.calc{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(280px,1fr);gap:22px;margin-top:22px;align-items:start}
.ctabs{display:flex;gap:8px;flex-wrap:wrap;padding-bottom:6px}
.ctab{flex:none;display:flex;align-items:center;gap:8px;padding:9px 14px 9px 9px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 15px "Barlow",sans-serif;cursor:pointer;transition:all .2s}
.ctab .ic{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;color:var(--accent);background:rgba(248,183,3,.12)}.ctab .ic svg{width:18px;height:18px}
.ctab.on{background:linear-gradient(150deg,#26346a,#1b2546);color:#fff;border-color:rgba(248,183,3,.6)}
.crows{display:grid;gap:8px;margin-top:12px}
.crow{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:14px;text-align:left;padding:14px 16px;border-radius:14px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:500 16px "Barlow",sans-serif;cursor:pointer;transition:all .18s}
.crow:hover{border-color:rgba(248,183,3,.5);transform:translateX(3px)}
.crow .ck{width:24px;height:24px;border-radius:8px;border:2px solid var(--line);display:grid;place-items:center;transition:all .18s}
.crow.on{border-color:var(--accent);background:linear-gradient(90deg,rgba(248,183,3,.12),transparent 60%),var(--card)}
.crow.on .ck{background:var(--accent);border-color:var(--accent)}.crow.on .ck::after{content:"";width:6px;height:11px;border:solid #1b2546;border-width:0 3px 3px 0;transform:rotate(45deg) translate(-1px,-1px)}
.crow .cp{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:19px;white-space:nowrap}
.cright{position:sticky;top:90px;padding:24px;border-radius:22px;background:linear-gradient(160deg,#26346a,#1b2546);color:#fff;box-shadow:0 30px 60px -30px rgba(10,20,50,.7);display:flex;flex-direction:column;gap:12px}
.csum span{display:block;color:#c9d6f2;font-size:15px}.csum b{display:block;font:700 46px/1.05 "Barlow Condensed",sans-serif;color:var(--accent)}
.csum b.pop{animation:cpop .35s ease}@keyframes cpop{50%{transform:scale(1.08)}}
.cnone{margin:0;color:#c9d6f2;font-size:15px}.csl{margin:0;font-size:14px;color:#c9d6f2;display:flex;align-items:center;gap:8px}
.cclr{margin-left:auto;background:none;border:0;color:#ffd24a;font:600 14px "Barlow",sans-serif;cursor:pointer;text-decoration:underline}
.csel{margin:0;padding:0;list-style:none;display:grid;gap:6px;max-height:220px;overflow:auto}.csel li{font-size:14px;line-height:1.35;padding:8px 10px;border-radius:10px;background:rgba(255,255,255,.07)}
.cright .btn{text-align:center;justify-content:center}.cwa.dis{opacity:.45;pointer-events:none}
.cright .btn-ghost.dark{color:#fff;border-color:rgba(255,255,255,.5)}
.ctrust{margin:6px 0 0;padding:0;list-style:none;display:grid;gap:6px;font-size:14px;color:#c9d6f2}.ctrust li::before{content:"✓ ";color:var(--accent);font-weight:700}
.cbar{display:none}
@media (max-width:860px){.calc{grid-template-columns:1fr}.cright{position:static}
.ctabs{flex-wrap:nowrap;overflow-x:auto;margin-inline:-16px;padding:0 16px 8px;scrollbar-width:none;-webkit-mask:linear-gradient(90deg,transparent,#000 16px,#000 calc(100% - 24px),transparent)}.ctabs::-webkit-scrollbar{display:none}
.cbar:not([hidden]){display:flex;position:sticky;bottom:84px;z-index:5;width:100%;margin-top:12px;align-items:center;justify-content:space-between;gap:10px;padding:14px 18px;border:0;border-radius:16px;background:linear-gradient(150deg,#26346a,#1b2546);color:#fff;font:600 15px "Barlow",sans-serif;box-shadow:0 16px 30px -12px rgba(0,0,0,.6);cursor:pointer}
.cbar b{font:700 24px "Barlow Condensed",sans-serif;color:var(--accent);margin-left:6px}.cbar i{font-style:normal;color:#ffd24a}}
.calcta{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-top:18px;padding:18px 20px;border-radius:18px;border:1px dashed rgba(248,183,3,.55);background:rgba(248,183,3,.06)}
.calcta b{font-family:"Barlow Condensed",sans-serif;font-size:22px}.calcta .btn{margin-left:auto}
"""
FX_CSS += CALC_CSS

# ---------- seasonal banner ----------
SEAS = {
 "winter": {"m": [12, 1, 2], "ic": "❄️", "href": "wintercheck-auto.html", "svc": "inspektion", "noprice": True,
   "de": ("Wintercheck: sicher durch Frost und Schnee", "Batterie, Frostschutz, Reifen und Licht – bevor das Auto morgens nicht anspringt."),
   "en": ("Winter check: safe through frost and snow", "Battery, antifreeze, tyres and lights – before the car refuses to start one morning."),
   "uk": ("Зимова перевірка: без сюрпризів у мороз", "Акумулятор, антифриз, шини й світло – поки авто одного ранку не відмовилося заводитися."),
   "ru": ("Зимняя проверка: без сюрпризов в мороз", "Аккумулятор, антифриз, шины и свет – пока машина однажды утром не отказалась заводиться."),
   "pl": ("Przegląd zimowy: bez niespodzianek w mróz", "Akumulator, płyn chłodniczy, opony i światła – zanim auto pewnego ranka nie odpali.")},
 "spring": {"m": [3, 4, 5], "ic": "🌷", "href": "reifenservice.html", "svc": "reifenservice",
   "de": ("Zeit für Sommerreifen", "Reifenwechsel auf neuer Technik – Termin jetzt sichern, bevor die Saison voll ist."),
   "en": ("Time for summer tyres", "Tyre change on brand-new equipment – book now before the season fills up."),
   "uk": ("Час перевзуватися на літні шини", "Шиномонтаж на новому обладнанні – запишіться зараз, поки сезон не розібрали."),
   "ru": ("Пора переобуваться на летние шины", "Шиномонтаж на новом оборудовании – запишитесь сейчас, пока сезон не разобрали."),
   "pl": ("Czas na opony letnie", "Wymiana opon na nowym sprzęcie – zarezerwuj teraz, zanim sezon się zapełni.")},
 "summer": {"m": [6, 7, 8], "ic": "☀️", "href": "klimaservice.html", "svc": "klimaservice",
   "de": ("Klimaanlage kühlt nicht richtig?", "Klimaservice mit Befüllung und Desinfektion – damit es im Sommer wieder angenehm kühl ist."),
   "en": ("Air-con not cooling properly?", "Air-con service with refill and disinfection – so the summer drive is cool again."),
   "uk": ("Кондиціонер погано холодить?", "Заправка й дезінфекція кондиціонера – щоб улітку в авто знову було прохолодно."),
   "ru": ("Кондиционер плохо холодит?", "Заправка и дезинфекция кондиционера – чтобы летом в машине снова было прохладно."),
   "pl": ("Klimatyzacja słabo chłodzi?", "Serwis klimatyzacji z napełnieniem i dezynfekcją – żeby latem znów było chłodno.")},
 "autumn": {"m": [9, 10, 11], "ic": "🍂", "href": "reifenservice.html", "svc": "reifenservice",
   "de": ("Winterreifen-Saison: jetzt Termin sichern", "Reifenwechsel auf neuer Technik, Einlagerung möglich – ohne lange Wartezeit."),
   "en": ("Winter-tyre season: book your slot now", "Tyre change on brand-new equipment, storage available – no long waits."),
   "uk": ("Сезон зимових шин: займіть свій час", "Шиномонтаж на новому обладнанні, можна залишити шини на зберігання – без довгих черг."),
   "ru": ("Сезон зимней резины: займите своё время", "Шиномонтаж на новом оборудовании, можно оставить шины на хранение – без долгих очередей."),
   "pl": ("Sezon na opony zimowe: zarezerwuj termin", "Wymiana opon na nowym sprzęcie, możliwe przechowywanie – bez długiego czekania.")},
}
SEAS_BTN = {"de": "Mehr erfahren", "en": "Learn more", "uk": "Детальніше", "ru": "Подробнее", "pl": "Więcej"}

def seasonal(L, prows, book_label, month):
    c = L["code"]; out = ""
    for key, d in SEAS.items():
        h, p = d[c]; pr = prows(c, d["svc"])[0][1]
        cur = month in d["m"]
        out += (f'<div class="seas s-{key}" data-m="{",".join(map(str, d["m"]))}"{"" if cur else " hidden"}><span class="sx" aria-hidden="true">{d["ic"]}</span>'
                f'<div class="st"><b>{e(h)}</b><span>{e(p)}</span></div>{"" if d.get("noprice") else f'<span class="spr">{e(pr)}</span>'}'
                f'<span class="sb"><a class="btn btn-main" href="termin.html#{d["svc"]}">{e(book_label)}</a><a class="lnk" href="{d["href"]}">{e(SEAS_BTN[c])} →</a></span></div>')
    js = "<script>(function(){var m=new Date().getMonth()+1;document.querySelectorAll('.seas').forEach(function(s){s.hidden=s.dataset.m.split(',').indexOf(String(m))<0})})();</script>"
    return f'<section class="seasw"><div class="wrap">{out}</div></section>{js}'

FX_CSS += """
.seasw{padding:0 max(5vw,16px);margin-top:6px}
.seas{display:grid;grid-template-columns:auto 1fr auto auto;}.seas:not(:has(.spr)){grid-template-columns:auto 1fr auto}.seas{align-items:center;gap:20px;padding:22px 26px;border-radius:24px;position:relative;overflow:hidden;color:#fff;box-shadow:0 26px 50px -30px rgba(10,20,50,.7)}
.seas::after{content:"";position:absolute;inset:0;background:radial-gradient(500px 200px at 100% 0%,rgba(255,255,255,.18),transparent);pointer-events:none}
.s-winter{background:linear-gradient(120deg,#16306b,#1f5fa8 60%,#5aa9e6)}.s-spring{background:linear-gradient(120deg,#14532d,#1f8a4c 60%,#7ccf8b)}
.s-summer{background:linear-gradient(120deg,#7a2d00,#d9630f 55%,#f8b703)}.s-autumn{background:linear-gradient(120deg,#4a1d0d,#9a3d12 55%,#d9822b)}
.seas .sx{font-size:46px;line-height:1;filter:drop-shadow(0 6px 12px rgba(0,0,0,.3))}
.seas .st b{display:block;font:700 clamp(22px,2.4vw,30px)/1.1 "Barlow Condensed",sans-serif}.seas .st span{display:block;margin-top:4px;color:rgba(255,255,255,.88);font-size:16px}
.seas .spr{font:700 30px "Barlow Condensed",sans-serif;white-space:nowrap;padding:6px 14px;border-radius:14px;background:rgba(0,0,0,.18)}
.seas .sb{display:flex;flex-direction:column;align-items:center;gap:6px;position:relative;z-index:1}.seas .lnk{color:#fff;font-weight:600;font-size:15px}
@media (max-width:860px){.seas{grid-template-columns:auto 1fr;gap:12px 16px}.seas .spr{grid-column:2;justify-self:start;font-size:24px}.seas .sb{grid-column:1/-1;flex-direction:row;justify-content:flex-start;gap:18px}.seas .sb .btn{white-space:nowrap;padding-inline:18px}.seas .sx{font-size:36px}}
"""

# ---------- header open status + footer socials ----------
HS = {"de": ("Geöffnet bis", "Geschlossen · öffnet", "heute", "morgen", "um"), "en": ("Open until", "Closed · opens", "today", "tomorrow", "at"),
      "uk": ("Відчинено до", "Зачинено · відкриємось", "сьогодні", "завтра", "о"), "ru": ("Открыто до", "Закрыто · откроемся", "сегодня", "завтра", "в"),
      "pl": ("Otwarte do", "Zamknięte · otwieramy", "dziś", "jutro", "o")}

def hstat(L, closed, loc):
    t = HS[L["code"]]
    return (f'<span class="hstat" id="hstat" hidden><i></i><span></span></span>'
            "<script>(function(){var el=document.getElementById('hstat');if(!el)return;var T=" + _json.dumps(t, ensure_ascii=False) + ",C=" + _json.dumps(closed) + ";"
            "var p=function(n){return String(n).padStart(2,'0')},iso=function(d){return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())};"
            "var off=function(s){return new Date(s+'T12:00:00').getDay()===0||C.some(function(r){var a=r.split('..');return a[1]?(s>=a[0]&&s<=a[1]):s===a[0]})};"
            "var n=new Date(new Date().toLocaleString('en-US',{timeZone:'Europe/Berlin'})),h=n.getHours()+n.getMinutes()/60,cl=n.getDay()==6?19:18,s=el.querySelector('span');"
            "if(!off(iso(n))&&h>=9&&h<cl){s.textContent=T[0]+' '+cl+':00';el.classList.add('on')}else{var d=new Date(n);if(h>=9)d.setDate(d.getDate()+1);for(var i=0;i<40&&off(iso(d));i++)d.setDate(d.getDate()+1);"
            "var k=Math.round((new Date(iso(d)+'T12:00:00')-new Date(iso(n)+'T12:00:00'))/864e5),w=k===0?T[2]:k===1?T[3]:new Intl.DateTimeFormat('" + loc + "',{weekday:'short',day:'numeric',month:'numeric'}).format(d);"
            "s.textContent=T[1]+' '+w+' '+T[4]+' 9:00'}el.hidden=false})();</script>")

SOC = [("TikTok", "https://www.tiktok.com/@werkstatt_am_rhein", '<path d="M14 3v11.5a3.5 3.5 0 1 1-3-3.46" /><path d="M14 3c.5 2.6 2.4 4.4 5 4.6"/>'),
       ("Instagram", "https://www.instagram.com/kfz_werkstatt_am_rhein/", '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9" fill="currentColor"/>'),
       ("Google", "https://g.page/r/CUln2pqRrng0EBM", '<path d="M20 12.2c0-.6-.1-1.2-.2-1.7H12v3.3h4.5a4.6 4.6 0 0 1-2 3v2.5h3.2c1.9-1.7 2.3-4.2 2.3-7.1z"/><path d="M12 20.5c2.4 0 4.4-.8 5.7-2.2l-3.2-2.5c-.7.5-1.6.8-2.5.8-2 0-3.6-1.3-4.2-3.1H4.5v2.6A8.5 8.5 0 0 0 12 20.5z"/><path d="M7.8 13.5a5 5 0 0 1 0-3.1V7.8H4.5a8.5 8.5 0 0 0 0 7.6z"/><path d="M12 6.9c1.3 0 2.4.4 3.3 1.3l2.5-2.5A8.5 8.5 0 0 0 4.5 7.8l3.3 2.6C8.4 8.3 10 6.9 12 6.9z"/>')]

def socials(wa_url, maps_rev):
    it = "".join(f'<a href="{u}" rel="noopener" aria-label="{n}" title="{n}"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{s}</svg></a>' for n, u, s in SOC)
    it += f'<a href="{wa_url}" aria-label="WhatsApp" title="WhatsApp"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 1c-1-.5-2-1.5-2.5-2.5l1-1-1-2z"/></svg></a>'
    return f'<div class="soc">{it}</div><a class="fstars" href="{maps_rev}" rel="noopener"><span>★★★★★</span> <b>5,0</b> · 57 Google</a>'

FX_CSS += """
.hstat{display:inline-flex;align-items:center;gap:7px;margin-left:10px;font-size:13px;font-weight:600;color:#fff;padding:3px 11px;border-radius:999px;background:#1b2546;white-space:nowrap;vertical-align:middle}
.hstat i{width:8px;height:8px;border-radius:50%;background:#ef4444;box-shadow:0 0 0 3px rgba(239,68,68,.2)}
.hstat.on i{background:#22c55e;box-shadow:0 0 0 3px rgba(34,197,94,.25);animation:hsp 2s infinite}@keyframes hsp{50%{box-shadow:0 0 0 6px rgba(34,197,94,0)}}
@media (max-width:700px){.hstat{margin:4px 0 0;font-size:12px}}
.soc{display:flex;gap:10px;margin-top:14px}.soc a{width:42px;height:42px;border-radius:12px;display:grid;place-items:center;color:inherit;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.05);transition:all .2s}
.soc a:hover{background:var(--accent);color:#1b2546;border-color:var(--accent);transform:translateY(-2px)}
.fstars{display:inline-flex;gap:6px;align-items:center;margin-top:12px;font-size:14px;text-decoration:none;color:inherit;opacity:.9}.fstars span{color:var(--accent);letter-spacing:1px}
"""
FX_CSS += """
footer ul a,footer .legal a{text-decoration:none;opacity:.88;transition:color .2s,opacity .2s}footer ul a:hover,footer .legal a:hover{color:var(--accent);opacity:1}
footer h3{position:relative;padding-bottom:10px}footer h3::after{content:"";position:absolute;left:0;bottom:0;width:28px;height:3px;border-radius:2px;background:var(--accent)}
"""

# ---------- booking assurance, FAQ search, 404 ----------
BOOK_TR = {"de": ["Kostenlos & unverbindlich", "Keine Vorkasse – Zahlung nach der Reparatur", "Preis vor der Reparatur"],
           "en": ["Free & no obligation", "No prepayment – pay after the repair", "Price before the repair"],
           "uk": ["Безкоштовно й ні до чого не зобов'язує", "Без передоплати – оплата після ремонту", "Ціна до початку ремонту"],
           "ru": ["Бесплатно и ни к чему не обязывает", "Без предоплаты – оплата после ремонта", "Цена до начала ремонта"],
           "pl": ["Bezpłatnie i bez zobowiązań", "Bez przedpłaty – płatność po naprawie", "Cena przed naprawą"]}
def book_trust(L):
    return '<ul class="btr">' + "".join(f"<li>{e(x)}</li>" for x in BOOK_TR[L["code"]]) + "</ul>"

FAQ_S = {"de": "Frage suchen …", "en": "Search questions …", "uk": "Пошук питання …", "ru": "Поиск вопроса …", "pl": "Szukaj pytania …"}
def faq_search(L):
    return (f'<label class="fqs"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
            f'<input type="search" placeholder="{e(FAQ_S[L["code"]])}" aria-label="{e(FAQ_S[L["code"]])}" oninput="var q=this.value.toLowerCase();this.closest(\'.wrap\').querySelectorAll(\'details\').forEach(function(d){{d.hidden=q&&d.textContent.toLowerCase().indexOf(q)<0}})"></label>')

FX_CSS += """
.btr{list-style:none;margin:18px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.btr li{display:inline-flex;align-items:center;gap:8px;padding:8px 14px;border-radius:999px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16);color:#fff;font-size:15px;font-weight:500}
.btr li::before{content:"✓";display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:#22c55e;color:#fff;font-size:12px;font-weight:700}
#fragen details,.art details,.band details:not(.more){border:1px solid var(--line);border-radius:16px;padding:0;margin:10px 0;background:var(--card);transition:border-color .2s,box-shadow .2s}
#fragen details summary,.art details summary,.band details:not(.more) summary{padding:16px 18px;align-items:center}
#fragen details p,.art details p,.band details:not(.more) p{padding:0 18px 16px;margin:0}
.band details:not(.more) summary::after{content:"+";flex:none;width:30px;height:30px;border-radius:50%;display:grid;place-items:center;background:rgba(248,183,3,.14);color:var(--accent);font-weight:700;transition:transform .25s}
.band details:not(.more)[open]{border-color:rgba(248,183,3,.5);box-shadow:0 14px 30px -22px rgba(248,183,3,.6)}
.band details:not(.more)[open] summary::after{content:"+";transform:rotate(45deg)}
.fqs{display:flex;align-items:center;gap:10px;margin:14px 0 8px;padding:12px 16px;border-radius:14px;border:1px solid var(--line);background:var(--card);color:var(--mute)}
.fqs input{flex:1;border:0;background:none;color:var(--ink);font:500 17px "Barlow",sans-serif;outline:none}
.e404{min-height:62vh;display:grid;place-items:center;text-align:center;padding:60px 20px;background:radial-gradient(700px 400px at 50% 0%,rgba(2,159,226,.18),transparent),var(--blue);color:#fff}
.e404 .big{font:800 clamp(110px,22vw,220px)/.9 "Barlow Condensed",sans-serif;background:linear-gradient(180deg,#fff,#f8b703);-webkit-background-clip:text;background-clip:text;color:transparent}
.e404 .road{width:min(520px,90vw);height:6px;margin:18px auto;border-radius:3px;background:repeating-linear-gradient(90deg,#f8b703 0 40px,transparent 40px 70px);animation:road 1s linear infinite}
@keyframes road{to{background-position:70px 0}}
.e404 p{color:#dbe5fa;font-size:19px;margin-inline:auto}.e404 .bs{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:20px}
.e404 .chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:26px}.e404 .chips a{color:#fff;text-decoration:none;padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.25);font-size:15px}
.e404 .chips a:hover{background:var(--accent);color:#1b2546}
"""
FX_CSS += """
.xgrid{margin-top:14px}.xmore{text-align:center;margin:22px 0 0}.xmore .btn{min-width:280px}
"""
FX_CSS += """
@media (max-width:600px){
.agrid:has(.hasimg){grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.acard.ac2.hasimg .row{grid-template-columns:1fr;padding:10px 12px 12px;gap:0}
.acard.ac2.hasimg .row .ic,.acard.ac2.hasimg .row .go{display:none}
.acard.ac2.hasimg .row b{font-size:16px;line-height:1.2}
.acard.ac2.hasimg .cimg{aspect-ratio:4/3}
.acard.ac3 .cimg{aspect-ratio:2/1}
.xmore .btn{min-width:0;width:100%}
}
"""
FX_CSS += """
@media (max-width:600px){
.hscroll{display:grid!important;grid-auto-flow:column;grid-auto-columns:82%;grid-template-columns:none!important;gap:12px!important;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:calc(-1*max(5vw,16px));padding:4px max(5vw,16px) 12px;scrollbar-width:none}
.hscroll::-webkit-scrollbar{display:none}.hscroll>*{scroll-snap-align:center}
.hscroll .rv{opacity:1;transform:none}
.cities{display:none}
.band h2+p{font-size:16px}
}
"""
FX_CSS += """
.rlinks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:12px}
.rl2{display:flex;flex-direction:column;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:var(--card);text-decoration:none;color:var(--ink);transition:transform .2s,border-color .2s}
.rl2:hover{transform:translateY(-3px);border-color:rgba(248,183,3,.5)}.rl2 .cimg{aspect-ratio:16/9}
.rl2 b{padding:10px 12px 12px;font:600 16px/1.25 "Barlow Condensed",sans-serif}
"""
FX_CSS += """
.clim:not(.qon) .ccard:nth-child(n+9){display:none}
.fchips{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:20px}
.fchip{padding:9px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 15px "Barlow",sans-serif;cursor:pointer;transition:all .2s}
.fchip i{font-style:normal;margin-left:4px;padding:1px 7px;border-radius:999px;background:rgba(127,140,170,.18);font-size:13px}
.fchip:hover{border-color:rgba(248,183,3,.5)}.fchip.on{background:var(--accent);border-color:var(--accent);color:#1b2546}.fchip.on i{background:rgba(27,37,70,.15)}
.rlinks.r3{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
@media (max-width:600px){
.fchips{flex-wrap:nowrap;overflow-x:auto;margin-inline:-16px;padding:0 16px 6px;scrollbar-width:none}.fchips::-webkit-scrollbar{display:none}.fchip{flex:none}
.rgrid{grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px}
.rgrid .acard.ac3{padding:0 12px 12px}.rgrid .acard.ac3 .cimg{margin:0 -12px 4px;aspect-ratio:4/3}
.rgrid .acard.ac3 small,.rgrid .acard.ac3 .rd,.rgrid .acard.ac3 .ic{display:none}.rgrid .acard.ac3 b{font-size:16px;line-height:1.2}
.cgrid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.ccard{padding:12px}.ccard b{font-size:20px}.ccard span{font-size:13px}
.rlinks.r3{grid-template-columns:none}
}
"""
FX_CSS += """
@media (max-width:600px){.phcol{display:none}}
"""

# ---------- booking polish ----------
BOOK_JS = """<script>(function(){var f=document.getElementById('wiz'),nx=document.getElementById('next');if(!f||!nx)return;var base=nx.textContent,w=nx.closest('.wnav');
function u(){var n=f.querySelectorAll('input[name=svc]:checked').length;w.classList.toggle('ready',n>0);if(!nx.hidden&&document.querySelector('#prog li.on')&&document.querySelector('#prog li.on').dataset.i==='0'){nx.textContent=n?base.replace('→','')+' ('+n+') →':base}else{nx.textContent=base}}
f.addEventListener('change',u);new MutationObserver(u).observe(document.getElementById('prog'),{subtree:true,attributes:true,attributeFilter:['class']});u()})();</script>"""
FX_CSS += """
#wiz{scroll-margin-top:84px}
@media (max-width:760px){
.wnav:not(.ready){position:static!important}
.wnav.ready{box-shadow:0 -14px 24px -14px rgba(0,0,0,.6);border-radius:14px}
.btr{gap:6px}.btr li{font-size:13px;padding:6px 10px}.btr li::before{width:16px;height:16px;font-size:10px}
}
#next{transition:transform .2s}.wnav.ready #next{animation:nxp .5s ease}@keyframes nxp{50%{transform:scale(1.06)}}
"""

# ---------- anonymous click tracking ----------
TRACK_JS = """<script>(function(){if(/bot|crawl|spider|lighthouse|headless/i.test(navigator.userAgent))return;var P=location.pathname.replace(/\\.html$/,'')||'/';
function ev(t){try{var b=JSON.stringify({t:t,p:P});if(navigator.sendBeacon)navigator.sendBeacon('/api/ev',new Blob([b],{type:'application/json'}));else fetch('/api/ev',{method:'POST',body:b,keepalive:true,headers:{'content-type':'application/json'}})}catch(e){}}
window.kfzEv=ev;var cu=0;
document.addEventListener('click',function(e){var a=e.target.closest('a,button');if(!a)return;var h=a.getAttribute('href')||'';
if(a.classList.contains('crow')){if(!cu){cu=1;ev('calc_use')}return}
if(a.classList.contains('cwa'))return ev('calc_wa');
if(a.closest('#wiz')&&/wa\\.me/.test(h))return ev('book_send');
if(a.hasAttribute('data-wam'))return ev('wa_menu');
if(/wa\\.me|whatsapp/.test(h))return ev('wa');
if(/^tel:/.test(h))return ev('tel');
if(/^mailto:/.test(h))return ev('mail');
if(/termin(\\.html)?(#|$)/.test(h))return ev('book');
if(/maps\\.google|google\\.[a-z.]+\\/maps|goo\\.gl\\/maps|maps\\.app/.test(h))return ev('route');
if(/g\\.page|writereview|search\\.google\\.com\\/local/.test(h))return ev('review');
},true)})();</script>"""
FX_JS = FX_JS + TRACK_JS


# ---------- WhatsApp quick-topic menu ----------
WAM_T = {
 "de": dict(h="Worum geht es?", s="Wählen Sie ein Thema – die Nachricht ist schon vorbereitet.", any="Einfach schreiben", car="Auto (Marke, Modell, Baujahr):", hello="Hallo! Ich komme von Ihrer Website.", topic="Thema",
   o=["Inspektion / Ölwechsel","Kontrollleuchte / Diagnose","HU / TÜV","Reifen","Bremsen","Klimaanlage","Autoglas","Elektrik / Codierung"]),
 "en": dict(h="What is it about?", s="Pick a topic – the message is pre-filled.", any="Just write", car="Car (make, model, year):", hello="Hello! I'm writing from your website.", topic="Topic",
   o=["Service / oil change","Warning light / diagnostics","MOT (HU/TÜV)","Tyres","Brakes","Air conditioning","Windscreen","Electrics / coding"]),
 "uk": dict(h="З чим допомогти?", s="Оберіть тему – повідомлення вже підготовлене.", any="Просто написати", car="Авто (марка, модель, рік):", hello="Добрий день! Пишу з вашого сайту.", topic="Тема",
   o=["ТО / заміна мастила","Горить лампочка / діагностика","Техогляд (TÜV)","Шини","Гальма","Кондиціонер","Автоскло","Електрика / кодування"]),
 "ru": dict(h="С чем помочь?", s="Выберите тему – сообщение уже подготовлено.", any="Просто написать", car="Авто (марка, модель, год):", hello="Здравствуйте! Пишу с вашего сайта.", topic="Тема",
   o=["ТО / замена масла","Горит лампочка / диагностика","Техосмотр (TÜV)","Шины","Тормоза","Кондиционер","Автостекло","Электрика / кодирование"]),
 "pl": dict(h="W czym pomóc?", s="Wybierz temat – wiadomość jest już przygotowana.", any="Po prostu napisz", car="Auto (marka, model, rok):", hello="Dzień dobry! Piszę z Waszej strony.", topic="Temat",
   o=["Przegląd / wymiana oleju","Kontrolka / diagnostyka","Przegląd HU / TÜV","Opony","Hamulce","Klimatyzacja","Szyby samochodowe","Elektryka / kodowanie"]),
}
WAM_ICO = ["🛠️","⚠️","✅","🛞","🛑","❄️","🪟","⚡"]
def wa_menu(code, wa):
    import json as _j
    T = WAM_T.get(code, WAM_T["de"])
    return ("<script>(function(){var T=" + _j.dumps(dict(T, ico=WAM_ICO, wa=wa), ensure_ascii=False) + ";"
     "var m,trig=document.querySelectorAll('.wa-float,.mbar a.wa');if(!trig.length)return;"
     "function u(t){return 'https://wa.me/'+T.wa+'?text='+encodeURIComponent(t)}"
     "function build(){m=document.createElement('div');m.className='wam-wrap';m.innerHTML='<div class=\"wam\" role=\"dialog\" aria-modal=\"true\" aria-labelledby=\"wamh\"><button type=\"button\" class=\"wam-x\" aria-label=\"×\">×</button><b id=\"wamh\"></b><p></p><div class=\"wam-g\"></div><a class=\"wam-any\" target=\"_blank\" rel=\"noopener\"></a></div>';"
     "m.querySelector('#wamh').textContent=T.h;m.querySelector('p').textContent=T.s;var g=m.querySelector('.wam-g');"
     "T.o.forEach(function(o,i){var a=document.createElement('a');a.className='wam-o';a.target='_blank';a.rel='noopener';a.href=u(T.hello+'\\n'+T.topic+': '+o+'\\n'+T.car+' ');a.innerHTML='<i></i><span></span>';a.querySelector('i').textContent=T.ico[i];a.querySelector('span').textContent=o;g.appendChild(a)});"
     "var an=m.querySelector('.wam-any');an.textContent=T.any+' →';an.href=u(T.hello);"
     "m.addEventListener('click',function(e){if(e.target===m||e.target.closest('.wam-x')||e.target.closest('a'))close()});document.body.appendChild(m)}"
     "function open(e){e.preventDefault();if(!m)build();m.classList.add('on');document.documentElement.classList.add('wam-lock');setTimeout(function(){var f=m.querySelector('.wam-o');f&&f.focus()},60)}"
     "function close(){m&&m.classList.remove('on');document.documentElement.classList.remove('wam-lock')}"
     "document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});"
     "trig.forEach(function(t){t.setAttribute('data-wam','');t.addEventListener('click',open)})})();</script>")
WAM_CSS = """
.wam-wrap{position:fixed;inset:0;z-index:90;background:rgba(8,12,26,.55);backdrop-filter:blur(3px);display:flex;align-items:flex-end;justify-content:flex-end;padding:16px;opacity:0;pointer-events:none;transition:opacity .2s}
.wam-wrap.on{opacity:1;pointer-events:auto}
.wam{position:relative;width:min(380px,100%);background:var(--card,#141c36);color:var(--ink,#fff);border:1px solid var(--line,rgba(255,255,255,.12));border-radius:20px;padding:20px 18px 16px;box-shadow:0 30px 60px -20px rgba(0,0,0,.7);transform:translateY(16px);transition:transform .22s;margin-bottom:76px}
.wam-wrap.on .wam{transform:none}
.wam b{display:block;font:700 22px "Barlow Condensed",sans-serif;padding-right:30px}.wam p{margin:4px 0 12px;font-size:14px;opacity:.75}
.wam-x{position:absolute;top:10px;right:12px;width:32px;height:32px;border-radius:50%;border:0;background:rgba(127,127,127,.15);color:inherit;font-size:20px;line-height:1;cursor:pointer}
.wam-g{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.wam-o{display:flex;align-items:center;gap:8px;padding:11px 10px;border-radius:12px;border:1px solid var(--line,rgba(255,255,255,.12));color:inherit;text-decoration:none;font:500 14px/1.2 "Barlow",sans-serif;transition:all .15s}
.wam-o:hover,.wam-o:focus{border-color:#25d366;background:rgba(37,211,102,.1);outline:none}.wam-o i{font-style:normal;font-size:18px}
.wam-any{display:block;margin-top:12px;text-align:center;padding:12px;border-radius:12px;background:#25d366;color:#06281a;font-weight:700;text-decoration:none}
html.wam-lock{overflow:hidden}
@media(max-width:720px){.wam-wrap{align-items:flex-end;justify-content:center;padding:0}.wam{width:100%;border-radius:20px 20px 0 0;margin:0;padding-bottom:calc(16px + env(safe-area-inset-bottom))}}
@media(prefers-reduced-motion:reduce){.wam-wrap,.wam{transition:none}}
"""
FX_CSS = FX_CSS + WAM_CSS
