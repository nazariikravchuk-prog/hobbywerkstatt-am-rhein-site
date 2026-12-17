
document.querySelector('.menu')&&document.querySelector('.menu').addEventListener('click',function(){var n=document.querySelector('nav.main');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))});
document.querySelectorAll('form.inq').forEach(function(f){f.addEventListener('submit',function(ev){ev.preventDefault();var g=function(n){return(f.elements[n]&&f.elements[n].value||'').trim()};
var en=f.dataset.lang==='en';var L=en?['Company','Name','Phone / e-mail','Project location','Period','Scope','Message']:['Firma','Name','Telefon / E-Mail','Projektort','Zeitraum','Umfang','Nachricht'];
var body=[[L[0],g('firma')],[L[1],g('name')],[L[2],g('kontakt')],[L[3],g('ort')],[L[4],g('zeit')],[L[5],g('umfang')],[L[6],g('msg')]].filter(function(x){return x[1]}).map(function(x){return x[0]+': '+x[1]}).join('\n');
var subj=(en?'Enquiry installation team':'Anfrage Montageteam')+(g('ort')?' – '+g('ort'):'');
location.href='mailto:lembergmontage@gmail.com?subject='+encodeURIComponent(subj)+'&body='+encodeURIComponent(body)})});
