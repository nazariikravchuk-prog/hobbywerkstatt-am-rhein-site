(function(){
var C=window.BKCFG;if(!C)return;var B=C.B,f=document.getElementById('bk');if(!f)return;
var daysEl=document.getElementById('days'),slotsEl=document.getElementById('slots'),dursEl=document.getElementById('durs'),info=document.getElementById('slotsinfo'),sum=document.getElementById('sum'),msg=document.getElementById('msg'),send=document.getElementById('send'),ok=document.getElementById('ok');
var st={t:'lift',cart:true,d:null,s:null,h:null,av:null};
var LOC={de:'de-DE',en:'en-GB',uk:'uk-UA',ru:'ru-RU',pl:'pl-PL'}[C.lang]||'de-DE';
function iso(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function closedDay(d){var s=iso(d);if(d.getDay()===0)return true;if(C.hol.indexOf(s)>=0)return true;for(var i=0;i<C.closed.length;i++){if(s>=C.closed[i][0]&&s<=C.closed[i][1])return true}return false}
function liftsFor(d){if(st.t==='big')return C.lifts.big;return d.getDay()===6?C.lifts.sat:C.lifts.wk}
function rate(){var r=st.t==='floor'?(st.cart?13:10):(st.cart?17.5:14.5);return r}
function price(h){if(!h)return 0;if(st.t!=='floor'&&st.cart&&h>=8)return 125+(h-8)*17.5;return rate()*h}
function fmt(n){return n.toLocaleString(LOC,{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' €'}
// read hash preselect
try{var m=location.hash.match(/t=(lift|big|floor)/);if(m){st.t=m[1];var r=f.querySelector('input[name=t][value='+m[1]+']');if(r)r.checked=true}}catch(e){}
function renderDays(){daysEl.innerHTML='';var now=new Date();var first=null;for(var i=0;i<C.days;i++){var d=new Date(now.getFullYear(),now.getMonth(),now.getDate()+i);var b=document.createElement('button');b.type='button';var cl=closedDay(d);if(i===0&&now.getHours()>=C.close-1)cl=true;b.disabled=cl;b.dataset.d=iso(d);b.innerHTML='<span></span><b></b><small></small>';b.querySelector('span').textContent=C.wd[(d.getDay()+6)%7];b.querySelector('b').textContent=d.getDate();b.querySelector('small').textContent=d.toLocaleDateString(LOC,{month:'short'});b.setAttribute('aria-pressed','false');b.onclick=(function(dd){return function(){pickDay(dd)}})(d);daysEl.appendChild(b);if(!cl&&!first)first=d}
if(!first){info.textContent=B.note_vac}else if(!st.d)pickDay(first)}
function busyCount(hr){// returns number of free units at hour
 var av=st.av||{};var dObj=st.dObj;if(st.t==='floor'){var used=(av.floor&&av.floor[hr])||0;return C.floorCap-used}
 var L=liftsFor(dObj),free=0;for(var i=0;i<L.length;i++){var b=(av.lifts&&av.lifts[L[i]])||[];if(b.indexOf(hr)<0)free++}
 if(st.t!=='big'){free-=((av.any&&av.any[hr])||0)}return free}
function maxDur(s){var n=0;var now=new Date();for(var h=s;h<C.close;h++){if(busyCount(h)<=0)break;n++}return n}
function pastHour(hr){var now=new Date();return st.d===iso(now)&&hr<=now.getHours()}
function renderSlots(){slotsEl.innerHTML='';dursEl.innerHTML='';var any=false;for(var hr=C.open;hr<C.close;hr++){var b=document.createElement('button');b.type='button';var fr=busyCount(hr);var dis=fr<=0||pastHour(hr);b.disabled=dis;b.innerHTML=String(hr).padStart(2,'0')+':00<small></small>';b.querySelector('small').textContent=dis?(pastHour(hr)?'–':B.full):(st.t==='floor'?fr+' '+B.free:B.free);b.setAttribute('aria-pressed',String(st.s===hr));b.onclick=(function(h){return function(){st.s=h;st.h=Math.min(st.h||2,maxDur(h));renderSlots()}})(hr);slotsEl.appendChild(b);if(!dis)any=true}
 info.textContent=any?'':B.nofree;if(st.s!==null){if(busyCount(st.s)<=0||pastHour(st.s)){st.s=null;st.h=null}}
 if(st.s!==null){var mx=maxDur(st.s);for(var h=1;h<=Math.min(10,C.close-st.s);h++){var d=document.createElement('button');d.type='button';d.textContent=h===1?B.h1:h+' '+B.hn;d.disabled=h>mx;d.setAttribute('aria-pressed',String(st.h===h));d.onclick=(function(x){return function(){st.h=x;renderSlots()}})(h);dursEl.appendChild(d)}}
 renderSum()}
function renderSum(){if(st.s===null||!st.h){sum.textContent='–';return}var dd=st.dObj.toLocaleDateString(LOC,{weekday:'short',day:'numeric',month:'short'});sum.innerHTML='<b></b><br><span></span>';sum.querySelector('b').textContent=dd+' · '+String(st.s).padStart(2,'0')+':00–'+String(st.s+st.h).padStart(2,'0')+':00';sum.querySelector('span').textContent=B.price+': '+fmt(price(st.h))}
function loadAvail(){st.av=null;if(!C.ep){st.av={};renderSlots();return}slotsEl.innerHTML='';info.textContent=B.loading;var ds=st.d;fetch(C.ep+'?a=avail&d='+ds).then(function(r){return r.json()}).then(function(j){if(ds!==st.d)return;st.av=j&&j.ok?j:{};renderSlots()}).catch(function(){st.av={};renderSlots()})}
function pickDay(d){st.d=iso(d);st.dObj=d;st.s=null;st.h=null;[].forEach.call(daysEl.children,function(b){b.setAttribute('aria-pressed',String(b.dataset.d===st.d))});loadAvail()}
f.addEventListener('change',function(ev){if(ev.target.name==='t'){st.t=ev.target.value;st.s=null;st.h=null;renderSlots()}if(ev.target.name==='cart'){st.cart=ev.target.checked;renderSum()}});
function waText(res){var L=[B.wa_txt+':',st.t==='floor'?B.type_floor:(B.lift+' '+(res&&res.lift?res.lift:(st.t==='big'?'7':''))),sum.querySelector('b')?sum.querySelector('b').textContent:'',(st.cart?B.cart:''),f.name.value+' · '+f.phone.value,f.car.value];if(res&&res.code)L.push('#'+res.code);return L.filter(Boolean).join('\n')}
f.addEventListener('submit',function(ev){ev.preventDefault();msg.textContent='';if(f.website.value)return;if(st.s===null||!st.h||!f.name.value.trim()||!f.phone.value.trim()||!f.car.value.trim()||!f.agree.checked){msg.textContent=B.need;return}
 var data={a:'book',t:st.t,cart:st.cart,d:st.d,s:st.s,h:st.h,name:f.name.value.trim(),phone:f.phone.value.trim(),car:f.car.value.trim(),job:f.job.value.trim(),lang:C.lang,price:price(st.h)};
 if(!C.ep){location.href='https://wa.me/'+C.wa+'?text='+encodeURIComponent(waText(null));return}
 send.disabled=true;send.textContent=B.sending;
 fetch(C.ep,{method:'POST',headers:{'Content-Type':'text/plain;charset=utf-8'},body:JSON.stringify(data)}).then(function(r){return r.json()}).then(function(j){send.disabled=false;send.textContent=B.send;
  if(j&&j.ok){try{window.kfzEv&&window.kfzEv('book_send')}catch(e){}showOk(j)}else if(j&&j.err==='taken'){msg.textContent=B.err_taken;loadAvail()}else{msg.textContent=B.err}}).catch(function(){send.disabled=false;send.textContent=B.send;msg.textContent=B.err})});
function showOk(j){var when=sum.querySelector('b').textContent;f.hidden=true;ok.hidden=false;ok.innerHTML='<div class="okbox"><h2></h2><p></p><dl></dl><div class="row"><a class="btn btn-main wa-ok" target="_blank" rel="noopener"></a><a class="btn btn-ghost cancel" target="_blank" rel="noopener"></a></div></div>';
 ok.querySelector('h2').textContent=B.ok_h;ok.querySelector('p').textContent=B.ok_p;var dl=ok.querySelector('dl');[[st.t==='floor'?B.type_floor:B.lift,st.t==='floor'?'':String(j.lift||'')],[B.day,when],[B.price,fmt(price(st.h))],['#',j.code||'']].forEach(function(p){var dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=p[0];dd.textContent=p[1];dl.appendChild(dt);dl.appendChild(dd)});
 var w=ok.querySelector('.wa-ok');w.textContent=B.ok_wa;w.href='https://wa.me/'+C.wa+'?text='+encodeURIComponent(waText(j));var c=ok.querySelector('.cancel');if(j.cancel){c.textContent=B.ok_cancel;c.href=j.cancel}else c.remove();ok.scrollIntoView({behavior:'smooth',block:'start'})}
renderDays();
})();
