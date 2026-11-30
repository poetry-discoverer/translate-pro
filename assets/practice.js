(function(){
 var P=window.PR||{pass:70,id:'p'}; var LS=window.localStorage;
 function g(k){ try{ return LS.getItem(k); }catch(e){ return null; } }
 function s(k,v){ try{ LS.setItem(k,v); }catch(e){} }
 var cur=null,curBtn=null;
 function stopA(){ if(cur){ try{ cur.pause(); }catch(e){} cur=null; } if(curBtn){ curBtn.classList.remove('on'); curBtn=null; } }
 document.addEventListener('click',function(e){ var b=e.target.closest&&e.target.closest('.pr-aud'); if(!b) return; e.preventDefault();
  if(curBtn===b){ stopA(); return; } stopA(); var a=new Audio('audio/'+b.getAttribute('data-a')+'.mp3'); cur=a; curBtn=b; b.classList.add('on');
  a.onended=stopA; a.onerror=function(){ b.hidden=true; stopA(); }; var p=a.play(); if(p&&p.catch) p.catch(function(){ stopA(); }); });
 var cards=[].slice.call(document.querySelectorAll('.pr-card'));
 function mainCards(){ return cards.filter(function(c){ return !c.closest('details'); }); }
 function paint(){ var m=mainCards(), ok=0; m.forEach(function(c){ var o=JSON.parse(g(c.dataset.key+'_score')||'null'); if(o&&o.s>=P.pass&&!o.c) ok++; });
  var el=document.getElementById('prprog'); if(el) el.innerHTML='<b>نجحت في '+ok+' من '+m.length+' نصوص</b> <span class="en" dir="ltr">Passed '+ok+' of '+m.length+'</span>'+(ok===m.length?' <span class="pr-ok">جاهز للاختبار</span>':''); }
 cards.forEach(function(c){ var key=c.dataset.key, ta=c.querySelector('.pr-in'), rv=c.querySelector('.pr-reveal'), sc=c.querySelector('.pr-sc'), cr=c.querySelector('.pr-cr'), res=c.querySelector('.pr-res');
  ta.value=g(key)||''; var t; ta.addEventListener('input',function(){ clearTimeout(t); t=setTimeout(function(){ s(key,ta.value); },250); });
  c.querySelector('.pr-show').addEventListener('click',function(){ s(key,ta.value); rv.hidden=!rv.hidden; this.textContent=rv.hidden?'اعرض النموذج والمقارنة':'خبّي النموذج'; });
  function calc(){ var v=sc.value===''?null:Math.max(0,Math.min(100,+sc.value)); if(v===null){ res.textContent=''; return; } s(key+'_score',JSON.stringify({s:v,c:!!cr.checked}));
   var ok=v>=P.pass&&!cr.checked; res.className='pr-res '+(ok?'ok':'no'); res.textContent=ok?'ناجح. ممتاز!':(cr.checked?'فيه خطأ حرج. صلّحه وجرّب تاني.':'أقل من '+P.pass+'. راجع النموذج وجرّب النص التاني.'); paint(); }
  var o=JSON.parse(g(key+'_score')||'null'); if(o){ sc.value=o.s; cr.checked=!!o.c; calc(); }
  sc.addEventListener('input',calc); cr.addEventListener('change',calc); });
 [].forEach.call(document.querySelectorAll('[data-ck]'),function(i){ var k='tp_practice_ck_'+P.id+'_'+i.dataset.ck; i.checked=g(k)==='1'; i.addEventListener('change',function(){ s(k,i.checked?'1':'0'); }); });
 paint();
})();
