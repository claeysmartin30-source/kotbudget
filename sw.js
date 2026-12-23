/* Kotbudget service worker: the app opens without network; a new version is picked up at the next launch */
const CACHE='kotbudget-ab66e877f8';
const FILES=["./", "index.html", "manifest.webmanifest", "fonts/fonts.css", "fonts/Inter-latin-ext.woff2", "fonts/Inter-latin.woff2", "fonts/InterTight-latin-ext.woff2", "fonts/InterTight-latin.woff2", "icons/icon.svg", "icons/icon-192.png", "icons/icon-512.png", "icons/maskable-512.png", "icons/apple-touch-icon.png", "icons/favicon-32.png"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('kotbudget-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  if(r.mode==='navigate'){
    e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(k=>k.put('index.html',c));return res}).catch(()=>caches.match('index.html',{ignoreSearch:true})));
    return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r)));
});
