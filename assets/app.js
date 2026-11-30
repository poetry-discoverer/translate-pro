const SITE={ls:'tp_state',cn:'translate-pro-offline',sets:['all']};
// Translate Pro: progress + gamification (local only, no accounts, no server)
const LS_KEY = SITE.ls;
function state(){ try{return JSON.parse(localStorage.getItem(LS_KEY))||{done:{},xp:0,answers:{}}}catch(e){return{done:{},xp:0,answers:{}}} }
function dayKey(d){ d=d||new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
function touchStreak(s){ const t=dayKey(), y=dayKey(new Date(Date.now()-864e5)); const k=s.streak||(s.streak={n:0,last:'',best:0});
  if(k.last===t) return; k.n=(k.last===y)?k.n+1:1; k.last=t; k.best=Math.max(k.best||0,k.n); }
function levelOf(xp){ const L=Math.floor(Math.sqrt(Math.max(0,xp)/200))+1, lo=200*(L-1)*(L-1), hi=200*L*L; return {L,lo,hi,pct:Math.round((xp-lo)/(hi-lo)*100)}; }
const BADGES=[
 {id:'st3',e:'🔥',t:'٣ أيام ورا بعض',f:s=>(s.streak&&s.streak.best||0)>=3},
 {id:'st7',e:'🔥',t:'أسبوع كامل',f:s=>(s.streak&&s.streak.best||0)>=7},
 {id:'st30',e:'🔥',t:'٣٠ يوم متواصل',f:s=>(s.streak&&s.streak.best||0)>=30},
 {id:'xp100',e:'⭐',t:'١٠٠ نقطة',f:s=>(s.xp||0)>=100},
 {id:'xp500',e:'⭐',t:'٥٠٠ نقطة',f:s=>(s.xp||0)>=500},
 {id:'xp1000',e:'🌟',t:'١٠٠٠ نقطة',f:s=>(s.xp||0)>=1000},
 {id:'xp5000',e:'🏆',t:'٥٠٠٠ نقطة',f:s=>(s.xp||0)>=5000},
 {id:'ls1',e:'📘',t:'أول درس',f:s=>Object.keys(s.done||{}).length>=1},
 {id:'ls5',e:'📚',t:'٥ دروس',f:s=>Object.keys(s.done||{}).length>=5},
 {id:'ls10',e:'🎓',t:'١٠ دروس',f:s=>Object.keys(s.done||{}).length>=10},
 {id:'ls25',e:'🏅',t:'٢٥ درس',f:s=>Object.keys(s.done||{}).length>=25},
 {id:'lv5',e:'🚀',t:'مستوى ٥',f:s=>levelOf(s.xp||0).L>=5},
 {id:'lv10',e:'👑',t:'مستوى ١٠',f:s=>levelOf(s.xp||0).L>=10},
 {id:'goal',e:'🎯',t:'أول هدف يومي',f:s=>!!(s.daily&&s.daily.hit)||!!s.goalHit},
 {id:'exam',e:'🧪',t:'أول امتحان',f:s=>Object.keys(s.exams||{}).length>=1}
];
window.__toasts=window.__toasts||[];
function dailyAdd(s,d){ const t=dayKey(); if(!s.daily||s.daily.d!==t) s.daily={d:t,xp:0,hit:false}; s.daily.xp+=d; if(!s.daily.hit&&s.daily.xp>=(s.goal||200)){ s.daily.hit=true; s.goalHit=true; window.__toasts.push('🎯 خلصت هدف النهارده!'); } }
function awardBadges(s){ s.badges=s.badges||{}; BADGES.forEach(b=>{ if(!s.badges[b.id]&&b.f(s)){ s.badges[b.id]=Date.now(); window.__toasts.push(b.e+' وسام جديد: '+b.t); } }); }
function flushToasts(){ const q=window.__toasts.splice(0); if(!q.length) return; let box=document.getElementById('toasts'); if(!box){ box=document.createElement('div'); box.id='toasts'; box.setAttribute('role','status'); box.setAttribute('aria-live','polite'); document.body.appendChild(box); }
  q.forEach((m,i)=>setTimeout(()=>{ const d=document.createElement('div'); d.className='toast'; d.textContent=m; box.appendChild(d); setTimeout(()=>d.remove(),3800); },i*900)); }
function renderBadges(){ const el=document.getElementById('badges-list'); if(!el) return; const got=state().badges||{};
  el.innerHTML=BADGES.map(b=>'<div class="badge'+(got[b.id]?' on':'')+'" role="img" aria-label="'+b.t+(got[b.id]?'':' (لسه)')+'"><span class="be">'+b.e+'</span><span class="bt">'+b.t+'</span></div>').join(''); }
function a11y(){ try{bidiFix()}catch(e){}
  document.querySelectorAll('.bar:not([role]),.pl-bar:not([role])').forEach(b=>{ const i=b.querySelector('i'); b.setAttribute('role','progressbar'); b.setAttribute('aria-valuemin','0'); b.setAttribute('aria-valuemax','100'); b.setAttribute('aria-label','التقدم'); b.dataset.a11y='1'; });
  document.querySelectorAll('[role=progressbar][data-a11y]').forEach(b=>{ const i=b.querySelector('i'); if(i&&i.style.width) b.setAttribute('aria-valuenow',parseInt(i.style.width)||0); });
  document.querySelectorAll('.pill.xp:not([aria-label])').forEach(e=>e.setAttribute('aria-label','نقاط الخبرة'));
  const LAT=/[A-Za-z]/g, ARB=/[\u0600-\u06FF]/g;
  document.querySelectorAll('main div,main p,main li,main button,main span,main td,main h2,main h3').forEach(e=>{
    if(e.hasAttribute('lang')||e.children.length>0&&!/^(DIV|P|LI|BUTTON)$/.test(e.tagName)) return;
    if(e.children.length>0) return;
    const t=e.textContent||''; const l=(t.match(LAT)||[]).length, a=(t.match(ARB)||[]).length;
    if(l>=3&&a===0){ e.setAttribute('lang','en'); if(e.tagName!=='BUTTON'&&e.tagName!=='SPAN') e.setAttribute('dir','ltr'); }
  });
}

function bidiFix(){
  const T="[A-Za-z0-9'\u2019\\-\\.\\/]*", RUN=new RegExp("[A-Za-z]"+T+"(?:\\s+[A-Za-z0-9]"+T+")*(?:\\s*[\u060c,]\\s*[A-Za-z]"+T+"(?:\\s+[A-Za-z0-9]"+T+")*)*","g");
  const root=document.querySelector('main')||document.body; if(!root) return;
  const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:n=>{ const p=n.parentElement; if(!p||!/[A-Za-z]/.test(n.nodeValue)||!/[\u0600-\u06FF]/.test(n.nodeValue)) return NodeFilter.FILTER_REJECT; if(p.closest('script,style,textarea,input,#player,.en,bdi,[dir=ltr],[lang=en],code,pre')) return NodeFilter.FILTER_REJECT; return NodeFilter.FILTER_ACCEPT; }});
  const L=[]; while(w.nextNode()) L.push(w.currentNode);
  L.forEach(n=>{ const t=n.nodeValue; let last=0, m, any=false; const f=document.createDocumentFragment(); RUN.lastIndex=0;
    while((m=RUN.exec(t))){ if(!/[\s\u060c,]/.test(m[0])) continue; any=true; if(m.index>last) f.appendChild(document.createTextNode(t.slice(last,m.index))); const b=document.createElement('bdi'); b.setAttribute('dir','ltr'); b.textContent=m[0].replace(/\s*\u060c\s*/g,', '); f.appendChild(b); last=m.index+m[0].length; }
    if(!any) return; if(last<t.length) f.appendChild(document.createTextNode(t.slice(last))); n.parentNode.replaceChild(f,n); });
}
let __a11yT=0; function a11yLater(){ clearTimeout(__a11yT); __a11yT=setTimeout(a11y,60); }
if(typeof MutationObserver!=='undefined') addEventListener('DOMContentLoaded',()=>{ a11y(); new MutationObserver(a11yLater).observe(document.body,{childList:true,subtree:true}); });

function save(s){ let prev=0,pst=null; try{ pst=JSON.parse(localStorage.getItem(LS_KEY))||{}; prev=pst.xp||0 }catch(e){} try{ window.PRAISE&&window.PRAISE(pst||{},s) }catch(e){} if((s.xp||0)>prev){ touchStreak(s); dailyAdd(s,(s.xp||0)-prev); } awardBadges(s); try{ localStorage.setItem(LS_KEY, JSON.stringify(s)); }catch(e){ console.warn("progress not saved (storage unavailable or full)",e); } }
function isDone(id){ return !!state().done[id]; }

function refreshHeader(){
  const s = state();
  document.querySelectorAll('.xp-val').forEach(el=>el.textContent = s.xp);
  { const k=s.streak||{n:0,last:''}, t=dayKey(), y=dayKey(new Date(Date.now()-864e5)); const live=(k.last===t||k.last===y)?k.n:0;
    document.querySelectorAll('.pill.streak').forEach(el=>{ el.innerHTML='<span class="em">🔥</span> '+(live?'<b>'+live+'</b> '+(live===1?'يوم':'أيام'):'ابدأ سلسلتك'); el.title=live?'سلسلة أيام متتالية. أفضل سلسلة: '+(k.best||live):'ذاكر النهارده وابدأ سلسلة أيام'; });
    const lv=levelOf(s.xp||0); let st=document.getElementById('lvstrip');
    if(!st){ const h=document.querySelector('header.topbar'); if(h){ st=document.createElement('div'); st.id='lvstrip'; st.className='lvstrip'; h.appendChild(st); } }
    if(st){ const g=s.goal||200, dx=(s.daily&&s.daily.d===dayKey())?s.daily.xp:0, dp=Math.min(1,dx/g), C=2*Math.PI*11, bp=(location.pathname.indexOf('/lessons/')>-1?'../':'')+'settings.html#badges', nb=Object.keys(s.badges||{}).length;
      const ring='<svg class="ring" width="30" height="30" viewBox="0 0 28 28" role="img" aria-label="الهدف اليومي: '+Math.min(dx,g)+' من '+g+' نقطة"><circle cx="14" cy="14" r="11" fill="none" stroke="#d8e6ea" stroke-width="4"/><circle cx="14" cy="14" r="11" fill="none" stroke="'+(dp>=1?'#0e9aa7':'#4a6fd0')+'" stroke-width="4" stroke-linecap="round" stroke-dasharray="'+(C*dp).toFixed(1)+' '+C.toFixed(1)+'" transform="rotate(-90 14 14)"/>'+(dp>=1?'<text x="14" y="18.5" text-anchor="middle" font-size="12" fill="#0e9aa7" font-weight="900">✓</text>':'')+'</svg>';
      st.innerHTML='<div class="wrap">'+ring+'<span class="lvn">مستوى '+lv.L+'</span><span class="lvbar" role="progressbar" aria-label="التقدم للمستوى التالي" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+lv.pct+'"><i style="width:'+lv.pct+'%"></i></span><span class="lvx">'+(s.xp||0)+' / '+lv.hi+'</span><a class="lvb" href="'+bp+'" aria-label="أوسمتي: '+nb+'">🏅 '+nb+'</a></div>'; } }
  flushToasts(); renderBadges(); a11y();
  document.querySelectorAll('[data-overall]').forEach(el=>{
    const ids = (el.getAttribute('data-overall')||'').split(',').filter(Boolean);
    const done = ids.filter(id=>s.done[id]).length;
    const pct = ids.length ? Math.round(done/ids.length*100) : 0;
    const bar = el.querySelector('.bar>i'); if(bar) bar.style.width = pct+'%';
    const lab = el.querySelector('[data-pct]'); if(lab) lab.textContent = pct+'%';
    const cnt = el.querySelector('[data-count]'); if(cnt) cnt.textContent = done+' من '+ids.length;
  });
}

function setupPath(){
  document.querySelectorAll('.node[data-id]').forEach(n=>{
    const id = n.dataset.id;
    if(isDone(id)){ n.classList.add('done'); n.innerHTML = '✓'; }
    try{ const S0=state(), np=(S0.np||{})[id]; if(np>1){ if(isDone(id)){ n.title='خلصت الدرس · '+np+' أجزاء'; n.setAttribute('aria-label','خلصت الدرس · '+np+' أجزاء'); } else { const pp=(S0.pp||{})[id]; if(pp>1&&n.getAttribute('href')&&!/part=/.test(n.getAttribute('href'))){ n.setAttribute('href',n.getAttribute('href')+'?part='+pp); n.title='كمّل من الجزء '+pp; } } } }catch(e){}
  });
  // first not-done node becomes "current"
  const nodes = [...document.querySelectorAll('.node[data-id]')];
  const cur = nodes.find(n=>!isDone(n.dataset.id));
  if(cur && !cur.classList.contains('locked')) cur.classList.add('current');
}

function setupComplete(){
  const btn = document.querySelector('[data-complete]');
  if(!btn) return;
  const id = btn.getAttribute('data-complete');
  if(isDone(id)){ btn.textContent='✅ الدرس متكمل — برافو!'; btn.classList.add('ghost'); }
  btn.addEventListener('click', ()=>{
    const s = state();
    if(!s.done[id]){ s.done[id]=Date.now(); s.xp += 10; save(s); }
    btn.textContent='✅ الدرس متكمل — برافو!'; btn.classList.add('ghost');
    refreshHeader(); confetti();
  });
}

function setupAnswers(){
  document.querySelectorAll('textarea[data-answer]').forEach(t=>{
    const id = t.getAttribute('data-answer');
    const s = state(); if(s.answers[id]) t.value = s.answers[id];
    t.addEventListener('input', ()=>{ const s2=state(); s2.answers[id]=t.value; save(s2); });
  });
}

function confetti(){
  const c = document.getElementById('confetti'); if(!c) return;
  const ctx = c.getContext('2d');
  c.width = innerWidth; c.height = innerHeight;
  const colors = ['#0e9aa7','#4a6fd0','#f5b82e','#e8913a','#e5595f'];
  const parts = Array.from({length:140},()=>({
    x: innerWidth/2 + (Math.random()-.5)*260, y: innerHeight*0.35,
    vx:(Math.random()-.5)*12, vy:-Math.random()*11-4, g:.32,
    s: Math.random()*8+4, col: colors[Math.floor(Math.random()*colors.length)],
    rot: Math.random()*6.28, vr:(Math.random()-.5)*.3, life: 110+Math.random()*40
  }));
  let frame=0;
  (function tick(){
    ctx.clearRect(0,0,c.width,c.height); frame++;
    let alive=false;
    for(const p of parts){ if(frame>p.life) continue; alive=true;
      p.x+=p.vx; p.y+=p.vy; p.vy+=p.g; p.rot+=p.vr;
      ctx.save(); ctx.translate(p.x,p.y); ctx.rotate(p.rot);
      ctx.fillStyle=p.col; ctx.fillRect(-p.s/2,-p.s/2,p.s,p.s*0.62); ctx.restore();
    }
    if(alive) requestAnimationFrame(tick); else ctx.clearRect(0,0,c.width,c.height);
  })();
}
// ---- fade reveal
(function(){
  try{ const io=new IntersectionObserver(es=>es.forEach(e=>{ if(e.isIntersecting){e.target.classList.add('in'); io.unobserve(e.target);} }),{threshold:.08});
    document.querySelectorAll('.fade').forEach(el=>io.observe(el)); }catch(e){}
  setTimeout(function(){ document.querySelectorAll('.fade:not(.in)').forEach(function(el){ el.classList.add('in'); }); },700);
})();
refreshHeader(); setupPath(); setupComplete(); setupAnswers();

// ---- site zoom / font size (tp_zoom)
(function(){ try{ var z=Math.min(1.4,Math.max(.85,parseFloat(localStorage.getItem('tp_zoom'))||1)); if(z!==1) document.documentElement.style.fontSize=(z*100)+'%'; }catch(e){} })();
function tpSetZoom(z){ try{ localStorage.setItem('tp_zoom',String(z)); }catch(e){} document.documentElement.style.fontSize=(z*100)+'%'; }

// ---- progress code (backup / restore), prefix TP1-
function tpExport(){ try{ var j=JSON.stringify(state()); return 'TP1-'+btoa(unescape(encodeURIComponent(j))); }catch(e){ return ''; } }
function tpImport(code){ try{ code=(code||'').trim(); if(code.indexOf('TP1-')!==0) return false; var j=JSON.parse(decodeURIComponent(escape(atob(code.slice(4))))); if(!j||typeof j!=='object'||typeof j.xp!=='number') return false; localStorage.setItem(LS_KEY,JSON.stringify(j)); return true; }catch(e){ return false; } }

// ---- welcome screen (first visit only, tp_welcomed)
(function(){
  var home=document.body&&document.body.hasAttribute('data-home'); if(!home) return;
  try{ if(localStorage.getItem('tp_welcomed')) return; }catch(e){}
  var d=document.createElement('div'); d.id='tpwelcome'; d.setAttribute('role','dialog'); d.setAttribute('aria-label','Welcome');
  d.innerHTML='<div class="tpw-card"><div class="tpw-orb"><i></i><i></i><i></i><span>ع ⇄ A</span></div><h2>أهلًا بيك في رحلة الترجمة</h2><p class="en" dir="ltr">Welcome to your translation journey</p><p class="tpw-s">من الصفر لحد مترجم محترف. عربي ← إنجليزي وإنجليزي ← عربي.</p><p class="en tpw-s" dir="ltr">From zero to professional. Arabic to English and English to Arabic.</p><button type="button" class="btn big" id="tpwgo">يلا نبدأ · Start</button></div>';
  document.body.appendChild(d);
  document.getElementById('tpwgo').onclick=function(){ try{ localStorage.setItem('tp_welcomed','1'); }catch(e){} d.classList.add('out'); setTimeout(function(){ d.remove(); },450); try{ confetti(); }catch(e){} };
})();

// ---- search over window.TP_INDEX (assets/search-data.js)
(function(){
  var box=document.getElementById('tpsearch'); if(!box) return;
  var out=document.getElementById('tpresults'); var idx=window.TP_INDEX||[];
  function norm(s){ return (s||'').toLowerCase().replace(/[\u064B-\u065F\u0670]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه'); }
  box.addEventListener('input',function(){ var q=norm(box.value.trim()); out.innerHTML=''; if(q.length<2){ out.hidden=true; return; }
    var hits=idx.filter(function(e){ return norm(e.t+' '+(e.a||'')+' '+(e.d||'')).indexOf(q)>-1; }).slice(0,12);
    out.hidden=false;
    if(!hits.length){ out.innerHTML='<div class="tpr-empty">مفيش نتيجة. جرّب كلمة تانية.<br><span class="en" dir="ltr">No results. Try another word.</span></div>'; return; }
    hits.forEach(function(e){ var a=document.createElement('a'); a.className='tpr'; a.href=e.u; a.innerHTML='<b class="en" dir="ltr"></b><span></span><small></small>'; a.children[0].textContent=e.t; a.children[1].textContent=e.a||''; a.children[2].textContent=e.k||''; out.appendChild(a); });
  });
})();

// ---- glossary filter
(function(){ var f=document.getElementById('glfilter'); if(!f) return; var items=[].slice.call(document.querySelectorAll('.gl-item'));
  function n(s){ return (s||'').toLowerCase().replace(/[\u064B-\u065F]/g,'').replace(/[أإآ]/g,'ا'); }
  f.addEventListener('input',function(){ var q=n(f.value.trim()); items.forEach(function(i){ i.hidden=q&&n(i.textContent).indexOf(q)<0; }); }); })();

// ---- service worker: own scope only (/translate-pro/)
if('serviceWorker' in navigator){ addEventListener('load',function(){ try{ var base=document.documentElement.getAttribute('data-base')||''; navigator.serviceWorker.register(base+'sw.js').catch(function(){}); }catch(e){} }); }
