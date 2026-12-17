(function(){
var C=window.HWCFG;if(!C)return;var X=C.X,TL=C.TL,TM={};TL.tools.forEach(function(t){TM[t.id]=t});
var LOC={de:'de-DE',en:'en-GB',uk:'uk-UA',ru:'ru-RU',pl:'pl-PL'}[C.lang]||'de-DE';
function fmt(n){return n.toLocaleString(LOC,{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' €'}
function el(t,c,txt){var e=document.createElement(t);if(c)e.className=c;if(txt!=null)e.textContent=txt;return e}
function rate(t,cart){return t==='floor'?(cart?13:10):(cart?17.5:14.5)}
function place(t,cart,h){if(t!=='floor'&&cart&&h>=8)return 125+(h-8)*17.5;return rate(t,cart)*h}
function q(t,h){return t.u==='wheel'?4:(t.u==='h'?h:1)}

/* ---------- Werkzeug-Katalog ---------- */
var cat=document.getElementById('cat');
if(cat){var sel={},filter='all',term='';var bar=document.getElementById('catbar'),tot=document.getElementById('catsum'),go=document.getElementById('catgo'),inp=document.getElementById('catq');
 try{(JSON.parse(localStorage.getItem('hw_x')||'[]')).forEach(function(id){if(TM[id])sel[id]=1})}catch(e){}
 function save(){try{localStorage.setItem('hw_x',JSON.stringify(Object.keys(sel)))}catch(e){}}
 function upd(){var ids=Object.keys(sel),s=0;ids.forEach(function(id){var t=TM[id];if(t.p)s+=t.p*q(t,1)});tot.textContent=ids.length?(X.sel_sum+': '+ids.length+' · '+fmt(s)):'';go.hidden=!ids.length;go.href='buchen.html#x='+ids.join(',');[].forEach.call(cat.querySelectorAll('[data-id]'),function(c){var on=!!sel[c.dataset.id];c.classList.toggle('on',on);var b=c.querySelector('button');b.textContent=on?'✓ '+X.added:'+ '+X.add;b.setAttribute('aria-pressed',on)});save()}
 function show(){var t=term.toLowerCase();[].forEach.call(cat.querySelectorAll('[data-id]'),function(c){var ok=(filter==='all'||c.dataset.cat===filter)&&(!t||c.dataset.s.indexOf(t)>=0);c.hidden=!ok});[].forEach.call(cat.querySelectorAll('.catsec'),function(s){s.hidden=!s.querySelector('[data-id]:not([hidden])')});[].forEach.call(bar.querySelectorAll('button'),function(b){b.setAttribute('aria-pressed',b.dataset.f===filter)})}
 bar.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;filter=b.dataset.f;show()});
 inp.addEventListener('input',function(){term=inp.value.trim();show()});
 cat.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var id=b.closest('[data-id]').dataset.id;if(sel[id])delete sel[id];else sel[id]=1;upd();try{window.kfzEv&&window.kfzEv('tool_add')}catch(_){}} );
 upd();show()}

/* ---------- Projekt-Planer ---------- */
var pl=document.getElementById('plan');
if(pl){var jobsEl=pl.querySelector('.pjobs'),out=pl.querySelector('.pout'),cur=null,ps={};
 TL.jobs.forEach(function(j,i){var b=el('button','',j.n);b.type='button';b.dataset.i=i;jobsEl.appendChild(b)});
 jobsEl.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;pick(+b.dataset.i)});
 function pick(i){cur=TL.jobs[i];ps={t:cur.t,cart:cur.t!=='floor'?true:false,h:cur.h,x:{}};cur.x.forEach(function(id){ps.x[id]=1});[].forEach.call(jobsEl.children,function(b){b.setAttribute('aria-pressed',+b.dataset.i===i)});render();try{window.kfzEv&&window.kfzEv('plan_'+cur.id)}catch(_){}}
 function render(){if(!cur){out.hidden=true;return}out.hidden=false;var h=ps.h,base=place(ps.t,ps.cart,h),xs=0;
  var rows='';Object.keys(ps.x).forEach(function(id){var t=TM[id];if(!t)return;var n=q(t,h),v=(t.p||0)*n;xs+=v;rows+='<li><label><input type="checkbox" checked data-x="'+id+'"> '+(n>1?n+'× ':'')+t.n+'</label><b>'+(t.p===null?X.on_req:fmt(v))+'</b></li>'});
  var tl={lift:X.type_lift,big:X.type_big,floor:X.type_floor}[ps.t];
  out.innerHTML='<div class="prow"><span>'+X.plan_place+'</span><div class="pctl"><select data-k="t"><option value="lift">'+X.type_lift+'</option><option value="big">'+X.type_big+'</option><option value="floor">'+X.type_floor+'</option></select><label class="pcart"><input type="checkbox" data-k="cart"'+(ps.cart?' checked':'')+'> '+X.cart+'</label></div><b>'+fmt(base)+'</b></div>'+
   '<div class="prow"><span>'+X.plan_time+'</span><div class="pctl pstep"><button type="button" data-d="-1" aria-label="-">−</button><strong>'+h+' '+X.h+'</strong><button type="button" data-d="1" aria-label="+">+</button></div><b></b></div>'+
   '<div class="prow col"><span>'+X.plan_tools+'</span><ul class="pxl">'+rows+'</ul></div>'+
   '<div class="ptot"><span>'+X.plan_total+'</span><b>'+fmt(base+xs)+'</b></div><p class="note">'+X.plan_note+'</p>'+
   '<a class="btn btn-main" href="#">'+X.plan_book+'</a>';
  out.querySelector('select').value=ps.t;
  out.querySelector('.btn').href=C.up+'buchen.html#t='+ps.t+'&cart='+(ps.cart?1:0)+'&h='+h+'&x='+Object.keys(ps.x).join(',')+'&job='+encodeURIComponent(cur.n)}
 out.addEventListener('change',function(e){var t=e.target;if(t.dataset.k==='t')ps.t=t.value;else if(t.dataset.k==='cart')ps.cart=t.checked;else if(t.dataset.x){if(!t.checked)delete ps.x[t.dataset.x]}render()});
 out.addEventListener('click',function(e){var b=e.target.closest('button[data-d]');if(!b)return;ps.h=Math.max(1,Math.min(10,ps.h+(+b.dataset.d)));render()});
 out.hidden=true}

/* ---------- Live-Status ---------- */
var lv=document.getElementById('live');
if(lv&&C.ep){var now=new Date(),CLS=now.getDay()===6?(C.closeSat||C.close):C.close,d=now.getFullYear()+'-'+String(now.getMonth()+1).padStart(2,'0')+'-'+String(now.getDate()).padStart(2,'0'),dw=now.getDay(),hr=now.getHours();
 var closed=dw===0||(C.hol||[]).indexOf(d)>=0||(C.closed||[]).some(function(r){return d>=r[0]&&d<=r[1]})||hr>=CLS-1;
 function put(cls,txt){lv.className='live '+cls;lv.querySelector('span').textContent=txt;lv.hidden=false}
 if(!closed){fetch(C.ep+'?a=avail&d='+d).then(function(r){return r.json()}).then(function(j){if(!j||!j.ok)return;var L=(dw===6?C.lifts.sat:C.lifts.wk).concat(C.lifts.big);var h0=Math.max(hr<C.open?C.open:hr,C.open);
  function freeAt(h){var n=0;L.forEach(function(x){if(((j.lifts||{})[x]||[]).indexOf(h)<0)n++});return n-((j.any||{})[h]||0)}
  var nowFree=hr>=C.open?freeAt(hr):0,later=0;for(var h=h0;h<CLS;h++)if(freeAt(h)>0)later++;
  var nf=-1;for(var h2=Math.max(h0,hr+1);h2<CLS;h2++)if(freeAt(h2)>0){nf=h2;break}
  if(hr>=C.open&&nowFree>0)put('on',X.live_now+': '+nowFree+' '+X.live_lifts);else if(nf>=0)put('on',X.next_free+': '+X.today+' '+String(nf).padStart(2,'0')+':00');else if(later)put('on',X.live_today);else nextDay()}).catch(function(){})}
 function nextDay(){var t=new Date(now.getFullYear(),now.getMonth(),now.getDate()+1);for(var i=0;i<45;i++){var dd=t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0');if(t.getDay()!==0&&(C.hol||[]).indexOf(dd)<0&&!(C.closed||[]).some(function(r){return dd>=r[0]&&dd<=r[1]}))break;t.setDate(t.getDate()+1)}
  var lab=(t-new Date(now.getFullYear(),now.getMonth(),now.getDate()))<1.5*864e5?X.tomorrow:t.toLocaleDateString(LOC,{weekday:'short',day:'numeric',month:'short'}),dw2=t.getDay(),CL2=dw2===6?(C.closeSat||C.close):C.close;
  fetch(C.ep+'?a=avail&d='+dd).then(function(r){return r.json()}).then(function(j){var L=(dw2===6?C.lifts.sat:C.lifts.wk).concat(C.lifts.big);for(var h=C.open;h<CL2;h++){var n=0;L.forEach(function(x){if(((j.lifts||{})[x]||[]).indexOf(h)<0)n++});n-=((j.any||{})[h]||0);if(n>0){put('on',X.next_free+': '+lab+' '+String(h).padStart(2,'0')+':00');return}}}).catch(function(){})}
 if(closed)nextDay()}
})();
(function(){var t=new Date().toISOString().slice(0,10);[].forEach.call(document.querySelectorAll(".xmas[data-until]"),function(x){if(t>=x.dataset.until)x.hidden=true})})();
/* ---------- Hallenplan (Startseite) ---------- */
(function(){var C=window.HWCFG,H=document.getElementById('hall');if(!C||!H||!C.ep)return;var X=C.X,LOC={de:'de-DE',en:'en-GB',uk:'uk-UA',ru:'ru-RU',pl:'pl-PL'}[C.lang]||'de-DE';
function iso(t){return t.getFullYear()+'-'+String(t.getMonth()+1).padStart(2,'0')+'-'+String(t.getDate()).padStart(2,'0')}
function shut(t){var d=iso(t);return t.getDay()===0||(C.hol||[]).indexOf(d)>=0||(C.closed||[]).some(function(r){return d>=r[0]&&d<=r[1]})}
function cl(t){return t.getDay()===6?(C.closeSat||C.close):C.close}
var now=new Date(),day=new Date(now.getFullYear(),now.getMonth(),now.getDate()),isToday=true;
if(shut(day)||now.getHours()>=cl(day)-1){isToday=false;day.setDate(day.getDate()+1);for(var i=0;i<60&&shut(day);i++)day.setDate(day.getDate()+1)}
var h0=isToday?Math.max(C.open,now.getHours()):C.open,CL=cl(day),sat=day.getDay()===6;
function hh(h){return String(h).padStart(2,'0')+':00'}
fetch(C.ep+'?a=avail&d='+iso(day)).then(function(r){return r.json()}).then(function(j){if(!j||!j.ok)return;var L=j.lifts||{};
 if(!isToday)document.getElementById('hallcap').textContent=X.hall_day+' '+day.toLocaleDateString(LOC,{weekday:'short',day:'numeric',month:'short'});
 H.classList.add('ready');
 [].forEach.call(H.querySelectorAll('.bay'),function(b){var n=+b.dataset.n,s=b.querySelector('.s');
  var rent=n===7||n<=3||(n===5&&sat);if(!rent){b.classList.add('off');return}
  if(n===5){b.classList.remove('mech');b.querySelector('.k').textContent=X.b_pkw}
  var busy=L[n]||[];function isB(h){return busy.indexOf(h)>=0}
  if(!isB(h0)){var e=h0;while(e<CL&&!isB(e))e++;b.classList.add('free');s.textContent=(e>=CL&&h0===C.open)?X.b_freeall:X.b_free+' '+hh(e)}
  else{var f=h0;while(f<CL&&isB(f))f++;if(f<CL){b.classList.add('soon');s.textContent=X.b_busy+' '+hh(f)}else{b.classList.add('full');s.textContent=X.b_full}}
  if(b.tagName==='A')b.href=b.getAttribute('href').split('#')[0]+'#t='+(n===7?'big':'lift')+'&d='+iso(day)});
}).catch(function(){})})();
