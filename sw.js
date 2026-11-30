// Translate Pro service worker. Private to this site: registered only from /translate-pro/ with its own scope.
const V='translate-pro-v2', OFFLINE='translate-pro-offline';
const SHELL=["./", "index.html", "placement.html", "glossary.html", "settings.html", "404.html", "track-foundation.html", "track-builder.html", "track-professional.html", "track-expert.html", "assets/tokens.css", "assets/style.css", "assets/tp.css", "assets/player.css", "assets/app.js", "assets/player.js", "assets/search-data.js", "assets/icons/logo-128.png", "assets/icons/logo-192.png", "assets/fonts/arabic-400.ttf", "assets/fonts/arabic-700.ttf", "assets/fonts/arabic-900.ttf", "assets/fonts/nunito-700.ttf", "assets/fonts/nunito-800.ttf", "manifest.webmanifest"];
self.addEventListener('install',e=>{ e.waitUntil(caches.open(V).then(c=>Promise.all(SHELL.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting())); });
self.addEventListener('activate',e=>{ e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.indexOf('translate-pro-')===0&&k!==V&&k!==OFFLINE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())); });
self.addEventListener('fetch',e=>{ const r=e.request; if(r.method!=='GET') return; const u=new URL(r.url); if(u.origin!==location.origin) return;
  if(r.headers.has('range')) return;
  e.respondWith((async()=>{ const hit=await caches.match(r,{ignoreSearch:true}); 
    if(r.mode==='navigate'||/\.(html|js|css)$/.test(u.pathname)){ try{ const n=await fetch(r); if(n&&n.ok){ const c=await caches.open(V); c.put(r,n.clone()); } return n; }catch(err){ return hit||(await caches.match('index.html'))||Response.error(); } }
    if(hit) return hit; try{ const n=await fetch(r); return n; }catch(err){ return Response.error(); } })()); });
