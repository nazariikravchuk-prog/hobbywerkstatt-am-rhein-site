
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
