#!/usr/bin/env python3
"""Builds the installable (GitHub Pages) version of Kotbudget.
Usage: python3 outils/build-site.py <app index.html (claude.ai version)>   -> writes index.html and sw.js at the repo root."""
import hashlib, json, os, re, sys
SRC = sys.argv[1]
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(SRC, encoding='utf-8').read()

def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)

s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
rep('<link rel="preconnect" href="https://fonts.googleapis.com">\n', '')
rep('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', '')
s = re.sub(r'<link href="https://fonts.googleapis.com/css2[^>]*>', '<link rel="stylesheet" href="fonts/fonts.css">', s)
rep('<meta name="theme-color" content="#1a0f1f">', '''<meta name="theme-color" content="#1a0f1f">
<meta name="description" content="Kotbudget : le budget des étudiants, simple et rapide. Combien tu peux dépenser aujourd'hui, en un coup d'œil.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="icon" href="icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Kotbudget">
<meta name="apple-mobile-web-app-status-bar-style" content="default">''')
rep('</body>', '''<script>
/* installable app: works offline and keeps its data */
if('serviceWorker' in navigator&&location.protocol==='https:'&&window.top===window){
  addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{})});
}
if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
</script>
</body>''')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)

files = ['./', 'index.html', 'manifest.webmanifest', 'fonts/fonts.css'] + \
    ['fonts/' + f for f in sorted(os.listdir(os.path.join(OUT, 'fonts'))) if f.endswith('.woff2')] + \
    ['icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png', 'icons/favicon-32.png']
h = hashlib.sha256()
for f in files[1:]:
    h.update(open(os.path.join(OUT, f), 'rb').read())
ver = h.hexdigest()[:10]
sw = '''/* Kotbudget service worker: the app opens without network; a new version is picked up at the next launch */
const CACHE='kotbudget-%s';
const FILES=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('kotbudget-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  if(r.mode==='navigate'){
    e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(k=>k.put('index.html',c));return res}).catch(()=>caches.match('index.html',{ignoreSearch:true})));
    return}
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(m=>m||fetch(r)));
});
''' % (ver, json.dumps(files))
open(os.path.join(OUT, 'sw.js'), 'w', encoding='utf-8').write(sw)
print('built', OUT, 'cache', ver)
