/* bk v2 */(function(){
var C=window.BKCFG;if(!C)return;var B=C.B,f=document.getElementById('bk');if(!f)return;
var daysEl=document.getElementById('days'),slotsEl=document.getElementById('slots'),dursEl=document.getElementById('durs'),info=document.getElementById('slotsinfo'),sum=document.getElementById('sum'),msg=document.getElementById('msg'),send=document.getElementById('send'),ok=document.getElementById('ok');
var st={t:'lift',cart:true,d:null,s:null,h:null,av:null,x:{},wantH:null};var TL=C.TL||{tools:[]},X=C.X||{},TM={};TL.tools.forEach(function(t){TM[t.id]=t});
var LOC={de:'de-DE',en:'en-GB',uk:'uk-UA',ru:'ru-RU',pl:'pl-PL'}[C.lang]||'de-DE';
function iso(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function closedDay(d){var s=iso(d);if(d.getDay()===0)return true;if(C.hol.indexOf(s)>=0)return true;for(var i=0;i<C.closed.length;i++){if(s>=C.closed[i][0]&&s<=C.closed[i][1])return true}return false}
function CL(d){d=d||st.dObj;return d&&d.getDay()===6?(C.closeSat||C.close):C.close}
function liftsFor(d){if(st.t==='big')return C.lifts.big;return d.getDay()===6?C.lifts.sat:C.lifts.wk}
function rate(){var r=st.t==='floor'?(st.cart?13:10):(st.cart?17.5:14.5);return r}
function price(h){if(!h)return 0;if(st.t!=='floor'&&st.cart&&h>=8)return 125+(h-8)*17.5;return rate()*h}
function fmt(n){return n.toLocaleString(LOC,{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' €'}
// read hash preselect
try{var hs=location.hash.slice(1),m=hs.match(/(?:^|&)t=(lift|big|floor)/);if(m){st.t=m[1];var r=f.querySelector('input[name=t][value='+m[1]+']');if(r)r.checked=true}
 m=hs.match(/(?:^|&)x=([\w,]+)/);if(m)m[1].split(',').forEach(function(id){if(TM[id])st.x[id]=1});
 m=hs.match(/(?:^|&)h=(\d+)/);if(m)st.wantH=+m[1];m=hs.match(/(?:^|&)cart=(0|1)/);if(m){st.cart=m[1]==='1';f.cart.checked=st.cart}
 m=hs.match(/(?:^|&)d=(\d{4}-\d\d-\d\d)/);if(m)st.wantD=m[1];m=hs.match(/(?:^|&)job=([^&]+)/);if(m&&f.job)f.job.value=decodeURIComponent(m[1])}catch(e){}
function xqty(t){return t.u==='wheel'?4:(t.u==='h'?(st.h||1):1)}
function xsum(){var s=0;Object.keys(st.x).forEach(function(id){var t=TM[id];if(t&&t.p)s+=t.p*xqty(t)});return s}
function xlist(){return Object.keys(st.x).filter(function(id){return TM[id]}).map(function(id){var t=TM[id],q=xqty(t);return (q>1?q+'× ':'')+t.n})}
function xfmt(t){return t.p===null?X.on_req:(t.p===0?X.free:fmt(t.p))}
var xel=document.getElementById('xtr');
function renderX(){if(!xel)return;var showAll=xel.dataset.all==='1';var pick=['p_brems','p_fahrw','reifenm','diag','motorkran','altoel','oelf','posit','berat'];
 var html='';var cats=TL.cats;var groups={};TL.tools.forEach(function(t){if(showAll||pick.indexOf(t.id)>=0||st.x[t.id]){(groups[t.cat]=groups[t.cat]||[]).push(t)}});
 Object.keys(cats).forEach(function(k){if(!groups[k])return;html+='<div class="xg"><h4>'+cats[k]+'</h4><div class="xchips">';groups[k].forEach(function(t){html+='<label class="xc"><input type="checkbox" data-x="'+t.id+'"'+(st.x[t.id]?' checked':'')+'><span>'+t.n+'</span><b>'+xfmt(t)+(t.p&&t.u!=='use'&&t.u!=='once'?' <small>'+TL.units[t.u]+'</small>':'')+'</b></label>'});html+='</div></div>'});
 html+='<button type="button" class="linkbtn" id="xmore">'+(showAll?X.bk_less:X.bk_more)+'</button>';xel.innerHTML=html;
 xel.querySelector('#xmore').onclick=function(){xel.dataset.all=showAll?'0':'1';renderX()};
 [].forEach.call(xel.querySelectorAll('input[data-x]'),function(i){i.onchange=function(){if(i.checked)st.x[i.dataset.x]=1;else delete st.x[i.dataset.x];renderSum()}})}
function renderDays(){daysEl.innerHTML='';var now=new Date();var first=null;for(var i=0;i<C.days;i++){var d=new Date(now.getFullYear(),now.getMonth(),now.getDate()+i);var b=document.createElement('button');b.type='button';var cl=closedDay(d);if(i===0&&now.getHours()>=CL(d)-1)cl=true;b.disabled=cl;b.dataset.d=iso(d);b.innerHTML='<span></span><b></b><small></small>';b.querySelector('span').textContent=C.wd[(d.getDay()+6)%7];b.querySelector('b').textContent=d.getDate();b.querySelector('small').textContent=d.toLocaleDateString(LOC,{month:'short'});b.setAttribute('aria-pressed','false');b.onclick=(function(dd){return function(){pickDay(dd)}})(d);daysEl.appendChild(b);if(!cl&&!first)first=d}
if(st.wantD&&!st.d){var wd=new Date(st.wantD+'T12:00:00');if(!closedDay(wd)&&(wd-now)/864e5<C.days){first=new Date(wd.getFullYear(),wd.getMonth(),wd.getDate())}}if(!first){info.textContent=B.note_vac}else if(!st.d)pickDay(first);vacHint()}
function vacHint(){var vh=document.getElementById('vachint');if(!vh)return;var now=new Date(),lim=new Date(now.getFullYear(),now.getMonth(),now.getDate()+C.days),tg=null;
 for(var i=0;i<C.closed.length&&!tg;i++){var a=new Date(C.closed[i][0]+'T12:00:00'),b=new Date(C.closed[i][1]+'T12:00:00');if(b<now||a>lim)continue;var u=new Date(b.getFullYear(),b.getMonth(),b.getDate()+1);for(var k=0;k<30;k++){if(!closedDay(u)){tg=u;break}u.setDate(u.getDate()+1)}}
 vh.hidden=!tg;if(!tg)return;var g=document.getElementById('vacgo');g.textContent=tg.toLocaleDateString(LOC,{weekday:'long',day:'numeric',month:'long'})+' →';g.onclick=function(){pickDay(tg);var bt=daysEl.querySelector('[data-d="'+iso(tg)+'"]');if(bt)bt.scrollIntoView({behavior:'smooth',inline:'center',block:'nearest'})}}
function busyCount(hr){// returns number of free units at hour
 var av=st.av||{};var dObj=st.dObj;if(st.t==='floor'){var used=(av.floor&&av.floor[hr])||0;return C.floorCap-used}
 var L=liftsFor(dObj),free=0;for(var i=0;i<L.length;i++){var b=(av.lifts&&av.lifts[L[i]])||[];if(b.indexOf(hr)<0)free++}
 if(st.t!=='big'){free-=((av.any&&av.any[hr])||0)}return free}
function maxDur(s){var n=0;var now=new Date();for(var h=s;h<CL();h++){if(busyCount(h)<=0)break;n++}return n}
function pastHour(hr){var now=new Date();return st.d===iso(now)&&hr<=now.getHours()}
function renderSlots(){slotsEl.innerHTML='';dursEl.innerHTML='';var any=false;for(var hr=C.open;hr<CL();hr++){var b=document.createElement('button');b.type='button';var fr=busyCount(hr);var dis=fr<=0||pastHour(hr);b.disabled=dis;b.innerHTML=String(hr).padStart(2,'0')+':00<small></small>';b.querySelector('small').textContent=dis?(pastHour(hr)?'–':B.full):(st.t==='floor'?fr+' '+B.free:B.free);b.setAttribute('aria-pressed',String(st.s===hr));b.onclick=(function(h){return function(){st.s=h;st.h=Math.min(st.h||st.wantH||2,maxDur(h));renderSlots()}})(hr);slotsEl.appendChild(b);if(!dis)any=true}
 info.textContent=any?'':B.nofree;wlShow(!any&&st.av&&!st.av.closed);if(st.s!==null){if(busyCount(st.s)<=0||pastHour(st.s)){st.s=null;st.h=null}}
 if(st.s!==null){var mx=maxDur(st.s);for(var h=1;h<=Math.min(10,CL()-st.s);h++){var d=document.createElement('button');d.type='button';d.textContent=h===1?B.h1:h+' '+B.hn;d.disabled=h>mx;d.setAttribute('aria-pressed',String(st.h===h));d.onclick=(function(x){return function(){st.h=x;renderSlots()}})(h);dursEl.appendChild(d)}}
 renderSum()}
var wlEl=document.getElementById('wl');
function wlShow(on){if(!wlEl)return;wlEl.hidden=!on;var m=document.getElementById('wl_msg');if(on&&m&&m.dataset.d!==st.d){m.textContent='';m.dataset.d=st.d;document.getElementById('wl_go').disabled=false}}
if(wlEl){document.getElementById('wl_go').onclick=function(){var X2=C.X,m=document.getElementById('wl_msg'),nm=document.getElementById('wl_name').value.trim(),ph=document.getElementById('wl_phone').value.trim();
 if(!nm||!ph){m.textContent=X2.wl_err;return}if(!C.ep){location.href='https://wa.me/'+C.wa+'?text='+encodeURIComponent(X2.wl_h+': '+st.d+' · '+nm+' · '+ph);return}
 var bt=this;bt.disabled=true;fetch(C.ep,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify({a:'wait',d:st.d,t:st.t,h:+document.getElementById('wl_h').value,name:nm,phone:ph,email:document.getElementById('wl_mail').value.trim(),lang:C.lang,website:f.website.value})}).then(function(r){return r.json()}).then(function(j){m.textContent=j&&j.ok?X2.wl_ok:B.err;m.style.color=j&&j.ok?'#1a7f37':'';if(!(j&&j.ok))bt.disabled=false;try{window.hwEv&&hwEv('waitlist')}catch(e){}}).catch(function(){m.textContent=B.err;bt.disabled=false})}}
function renderSum(){if(st.s===null||!st.h){sum.textContent='–';return}var dd=st.dObj.toLocaleDateString(LOC,{weekday:'short',day:'numeric',month:'short'});sum.innerHTML='<b></b><br><span></span>';sum.querySelector('b').textContent=dd+' · '+String(st.s).padStart(2,'0')+':00–'+String(st.s+st.h).padStart(2,'0')+':00';var xs=xsum(),base=price(st.h);sum.querySelector('span').textContent=xs?(X.bk_place+' '+fmt(base)+' + '+X.bk_extras+' '+fmt(xs)+' = '+X.bk_total+' '+fmt(base+xs)):(B.price+': '+fmt(base))}
function loadAvail(){st.av=null;if(!C.ep){st.av={};renderSlots();return}slotsEl.innerHTML='';info.textContent=B.loading;var ds=st.d;fetch(C.ep+'?a=avail&d='+ds).then(function(r){return r.json()}).then(function(j){if(ds!==st.d)return;st.av=j&&j.ok?j:{};renderSlots()}).catch(function(){st.av={};renderSlots()})}
function pickDay(d){st.d=iso(d);st.dObj=d;st.s=null;st.h=null;[].forEach.call(daysEl.children,function(b){b.setAttribute('aria-pressed',String(b.dataset.d===st.d))});loadAvail()}
f.addEventListener('change',function(ev){if(ev.target.name==='t'){st.t=ev.target.value;st.s=null;st.h=null;renderSlots()}if(ev.target.name==='cart'){st.cart=ev.target.checked;renderSum()}});
function waText(res){var L=[B.wa_txt+':',st.t==='floor'?B.type_floor:(B.lift+' '+(res&&res.lift?res.lift:(st.t==='big'?'7':''))),sum.querySelector('b')?sum.querySelector('b').textContent:'',(st.cart?B.cart:''),xlist().join(', '),f.name.value+' · '+f.phone.value,f.car.value];if(res&&res.code)L.push('#'+res.code);return L.filter(Boolean).join('\n')}
var T0=Date.now();
// Message the client can actually see: next to the sticky button (the old #msg sat far below the screen,
// so a missing time or field looked like "nothing happens") + scroll to what is missing.
function say(t,el){msg.textContent=t;var tb=document.getElementById('bktoast');if(!tb){tb=document.createElement('div');tb.id='bktoast';tb.setAttribute('role','alert');tb.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:92px;z-index:60;max-width:min(92vw,560px);background:#b3261e;color:#fff;padding:12px 16px;border-radius:12px;font:600 15px/1.4 inherit;box-shadow:0 8px 24px rgba(0,0,0,.25)';document.body.appendChild(tb)}tb.textContent=t;tb.hidden=false;clearTimeout(tb._t);tb._t=setTimeout(function(){tb.hidden=true},7000);if(el){try{el.scrollIntoView({behavior:'smooth',block:'center'});if(el.focus)el.focus({preventScroll:true})}catch(e){}}}
function hideSay(){var tb=document.getElementById('bktoast');if(tb)tb.hidden=true}
function waLink(){return 'https://wa.me/'+C.wa+'?text='+encodeURIComponent(waText(null))}
f.addEventListener('submit',function(ev){ev.preventDefault();msg.textContent='';hideSay();
 // Honeypot: browsers and password managers sometimes autofill it; only a form filled within seconds is a bot.
 if(f.website.value){if(Date.now()-T0<4000)return;f.website.value=''}
 if(!st.d||st.s===null||!st.h){say(B.need_slot||B.need,st.d?(st.s===null?slotsEl:dursEl):daysEl);return}
 var miss=[['name',B.name],['phone',B.phone],['car',B.car]].filter(function(p){return !f[p[0]].value.trim()});
 if(miss.length){say((B.need_f||B.need+' ')+miss.map(function(p){return p[1]}).join(', '),f[miss[0][0]]);return}
 if(!f.agree.checked){say(B.need_agree||B.need,f.agree);return}
 var data={a:'book',t:st.t,cart:st.cart,d:st.d,s:st.s,h:st.h,name:f.name.value.trim(),phone:f.phone.value.trim(),car:f.car.value.trim(),job:f.job.value.trim(),email:(f.email?f.email.value.trim():''),rv:!!(f.rv&&f.rv.checked),lang:C.lang,price:price(st.h)+xsum(),x:Object.keys(st.x)};
 if(!C.ep){location.href=waLink();return}
 send.disabled=true;send.textContent=B.sending;
 var ac=window.AbortController?new AbortController():null,tm=setTimeout(function(){if(ac)ac.abort()},30000);
 var fail=function(t){send.disabled=false;send.textContent=B.send;say(t+' ',null);var a=document.createElement('a');a.href=waLink();a.target='_blank';a.rel='noopener';a.textContent='WhatsApp';a.style.color='#fff';a.style.textDecoration='underline';var tb=document.getElementById('bktoast');if(tb)tb.appendChild(a);try{window.kfzEv&&window.kfzEv('book_fail')}catch(e){}};
 fetch(C.ep,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(data),signal:ac?ac.signal:undefined}).then(function(r){return r.json()}).then(function(j){clearTimeout(tm);send.disabled=false;send.textContent=B.send;
  if(j&&j.ok){hideSay();try{window.kfzEv&&window.kfzEv('book_send')}catch(e){}showOk(j)}
  else if(j&&j.err==='taken'){say(B.err_taken,slotsEl);loadAvail()}
  else if(j&&(j.err==='closed'||j.err==='past'||j.err==='far')){say(B['err_'+j.err]||B.err,slotsEl);loadAvail()}
  else fail(j&&j.err==='rate'?(B.err_rate||B.err):B.err)}).catch(function(e){clearTimeout(tm);fail(e&&e.name==='AbortError'?(B.err_slow||B.err):B.err)})});
function showOk(j){var when=sum.querySelector('b').textContent;f.hidden=true;ok.hidden=false;ok.innerHTML='<div class="okbox"><h2></h2><p></p><dl></dl><div class="row"><a class="btn btn-main wa-ok" target="_blank" rel="noopener"></a><a class="btn btn-ghost cancel" target="_blank" rel="noopener"></a></div></div>';
 ok.querySelector('h2').textContent=B.ok_h;ok.querySelector('p').textContent=B.ok_p;var dl=ok.querySelector('dl');[[st.t==='floor'?B.type_floor:B.lift,st.t==='floor'?'':String(j.lift||'')],[B.day,when],[B.price,fmt(price(st.h)+xsum())],[X.bk_extras,xlist().join(', ')],['#',j.code||'']].forEach(function(p){var dt=document.createElement('dt'),dd=document.createElement('dd');if(!p[1])return;dt.textContent=p[0];dd.textContent=p[1];dl.appendChild(dt);dl.appendChild(dd)});
 var w=ok.querySelector('.wa-ok');w.textContent=B.ok_wa;w.href='https://wa.me/'+C.wa+'?text='+encodeURIComponent(waText(j));var ic=document.createElement('a');ic.className='btn btn-ghost';ic.textContent=X.ics;ic.download='hobbywerkstatt.ics';var pd=function(n){return String(n).padStart(2,'0')},dc=st.d.replace(/-/g,'');ic.href='data:text/calendar;charset=utf-8,'+encodeURIComponent(['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Hobbywerkstatt am Rhein//DE','BEGIN:VEVENT','UID:'+(j.code||Date.now())+'@hobbywerkstatt','DTSTAMP:'+new Date().toISOString().replace(/[-:]/g,'').slice(0,15)+'Z','DTSTART;TZID=Europe/Berlin:'+dc+'T'+pd(st.s)+'0000','DTEND;TZID=Europe/Berlin:'+dc+'T'+pd(st.s+st.h)+'0000','SUMMARY:Hobbywerkstatt am Rhein – '+(st.t==='floor'?B.type_floor:B.lift+' '+(j.lift||'')),'LOCATION:Rheingaustraße 19\\, 65375 Oestrich-Winkel','DESCRIPTION:#'+(j.code||'')+' '+xlist().join('\\, '),'END:VEVENT','END:VCALENDAR'].join('\r\n'));ok.querySelector('.row').appendChild(ic);
 var c=ok.querySelector('.cancel');if(j.cancel){c.textContent=B.ok_cancel;c.href=j.cancel}else c.remove();ok.scrollIntoView({behavior:'smooth',block:'start'})}
renderX();renderDays();
})();
