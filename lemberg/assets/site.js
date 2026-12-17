
var LABV="e9966249";
(function(){var st=document.getElementById('lab3d');if(!st)return;var wrap=st.closest('.lab3d'),btns=[].slice.call(wrap.querySelectorAll('.steps3d button')),cap=st.querySelector('.cap');var api=null,cur=0,timer=null,resume=null,started=false;
function bars(){btns.forEach(function(b){var x=b.querySelector('.bar');if(x){x.style.display='none';void x.offsetWidth;x.style.display=''}})}
function mark(s){cur=s;btns.forEach(function(b,i){b.setAttribute('aria-pressed',i===s?'true':'false')});var b=btns[s];if(b)cap.textContent=(s+1)+' / '+btns.length+' · '+(b.getAttribute('data-t')||b.querySelector('b').textContent);bars()}
function go(s){mark(s);if(api)api.go(s)}
function dur(){return cur===btns.length-1?9000:cur===2?5200:4200}
function play(){clearTimeout(timer);clearTimeout(resume);wrap.classList.add('auto');wrap.style.setProperty('--dur',dur()+'ms');bars();timer=setTimeout(function(){go((cur+1)%btns.length);play()},dur())}
function pause(){clearTimeout(timer);clearTimeout(resume);wrap.classList.remove('auto');resume=setTimeout(play,6000)}
btns.forEach(function(b,i){b.addEventListener('click',function(){go(i);pause()})});
st.addEventListener('pointerdown',function(){if(started)pause()});
function start(){if(started)return;started=true;import('/assets/lab3d.js?v='+LABV).then(function(m){api=m.initLab(st);if(!api)return;setTimeout(function(){st.classList.add('ready')},250);go(0);play()}).catch(function(){st.classList.add('nogl')})}
document.addEventListener('visibilitychange',function(){if(!started)return;if(document.hidden){clearTimeout(timer)}else if(wrap.classList.contains('auto'))play()});
mark(0);if(wrap.getAttribute('data-hero')){var go2=function(){setTimeout(function(){(window.requestIdleCallback||setTimeout)(start,{timeout:1500})},400)};if(document.readyState==='complete')go2();else addEventListener('load',go2)}else if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){if(es[0].isIntersecting){start();io.disconnect()}},{rootMargin:'300px'});io.observe(st)}else start();})();

document.documentElement.classList.add('js');
(function(){var ms=document.querySelectorAll('.map');if(!ms.length)return;if(!('IntersectionObserver' in window)){ms.forEach(function(m){m.classList.add('on')});return}var io=new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){x.target.classList.add('on');io.unobserve(x.target)}})},{threshold:.3});ms.forEach(function(m){io.observe(m)})})();

var m=document.querySelector('.menu');m&&m.addEventListener('click',function(){var n=document.querySelector('nav.main');n.classList.toggle('open');m.setAttribute('aria-expanded',n.classList.contains('open'))});
document.querySelectorAll('[role=tablist]').forEach(function(tl){var tabs=tl.querySelectorAll('[role=tab]');tabs.forEach(function(t,i){t.addEventListener('click',function(){sel(i)});t.addEventListener('keydown',function(ev){if(ev.key==='ArrowRight'||ev.key==='ArrowLeft'){ev.preventDefault();var j=(i+(ev.key==='ArrowRight'?1:-1)+tabs.length)%tabs.length;sel(j);tabs[j].focus()}})});
function sel(i){tabs.forEach(function(t,k){t.setAttribute('aria-selected',k===i);t.tabIndex=k===i?0:-1;document.getElementById(t.getAttribute('aria-controls')).hidden=k!==i});var f=document.querySelector('form.inq select[name=rolle]');if(f&&f.options[i+1])f.selectedIndex=i+1}});
document.querySelectorAll('form.inq').forEach(function(f){f.addEventListener('submit',function(ev){ev.preventDefault();var g=function(n){return(f.elements[n]&&f.elements[n].value||'').trim()};
var en=f.dataset.lang==='en';var L=en?['I am','Company','Name','Phone / e-mail','Project location','Period','Scope','Message']:['Ich bin','Firma','Name','Telefon / E-Mail','Projektort','Zeitraum','Umfang','Nachricht'];
var k=['rolle','firma','name','kontakt','ort','zeit','umfang','msg'];var body=k.map(function(x,i){return[L[i],g(x)]}).filter(function(x){return x[1]}).map(function(x){return x[0]+': '+x[1]}).join('\n');
var subj=(en?'Enquiry installation team':'Anfrage Montageteam')+(g('ort')?' – '+g('ort'):'');
location.href='mailto:lembergmontage@gmail.com?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(body)})});
