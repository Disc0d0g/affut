/* Affût : cache de l'appli, des spots de la zone test et des fonds de carte déjà vus */
const APP = 'affut-app-v52';
const TILES = 'affut-tiles-v1';
const MAX_TILES = 3000;
// Réponses des services (espèces, zones, rivières, météo) : une fiche déjà ouverte reste complète hors ligne
const DATA = 'affut-data-v1';
const MAX_DATA = 700, MAX_QUIET = 30;
// Photos d'espèces déjà affichées (vignettes de Wikimedia Commons)
const PHOTOS = 'affut-photos-v1', MAX_PHOTOS = 300;
const isPhoto = h => h === 'thumb.wikimedia.org' || h === 'upload.wikimedia.org';
const DATA_HOSTS = ['api.gbif.org', 'data.geopf.fr', 'api3.geo.admin.ch', 'hubeau.eaufrance.fr', 'fr.wikipedia.org', 'taxref.mnhn.fr', 'biodiv-sports.fr', 'api.open-meteo.com'];
// les demandes par cadre de carte (bbox) changent à chaque déplacement : pas gardées, sauf les zones de quiétude
const isData = u => DATA_HOSTS.includes(u.hostname) && !/[?&]bbox=/.test(u.search);
const SHELL = ['./', './manifest.webmanifest', './spots-leman.json', './especes.json', './agenda.json', './guide.json', './jardin.json', './jour.json', './photos.json', './index-especes.json', './lexique.json', './exclus.json', './ajouts.json', './morts.json', './spots/index.json', './voir/index.json', './icon-192.png', './icon-512.png',
  'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css', 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js'];
const TILE_HOSTS = ['tile.opentopomap.org', 'data.geopf.fr', 'wmts.geo.admin.ch', 'wms.geo.admin.ch', 'server.arcgisonline.com'];
const isTileHost = h => TILE_HOSTS.some(t => h === t || h.endsWith('.' + t));
const SHELL_URLS = new Set(SHELL.map(s => new URL(s, self.location).href));
const SCOPE = new URL('./', self.location).href;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(APP).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('affut-') && k !== APP && k !== TILES && k !== DATA && k !== PHOTOS).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

let puts = 0;
async function trimTiles() {
  const c = await caches.open(TILES), keys = await c.keys();
  for (let i = 0; i < keys.length - MAX_TILES; i++) await c.delete(keys[i]);
}

let nd = 0, np = 0;
async function trimPhotos() { const c = await caches.open(PHOTOS), keys = await c.keys(); for (let i = 0; i < keys.length - MAX_PHOTOS; i++) await c.delete(keys[i]); }
async function trimData() {
  const c = await caches.open(DATA), keys = await c.keys(), q = keys.filter(k => k.url.includes('//biodiv-sports.fr/'));
  for (const k of q.slice(0, Math.max(0, q.length - MAX_QUIET))) await c.delete(k);
  for (let i = 0; i < keys.length - MAX_DATA; i++) await c.delete(keys[i]);
}
async function garderData(c, url, r) {
  const b = await r.clone().blob();
  if (b.size > 3e6) return;
  await c.put(url, new Response(b, { headers: { 'content-type': r.headers.get('content-type') || 'application/json' } }));
  if (++nd % 40 === 0) await trimData();
}

// Première visite : ce fichier arrive après les premières demandes de la page. Elle en envoie la liste, on les garde aussi.
self.addEventListener('message', e => { const l = e.data && e.data.garde; if (Array.isArray(l)) e.waitUntil(rattrape([...new Set(l)].slice(0, 600))); });
async function rattrape(l) {
  const app = await caches.open(APP), tiles = await caches.open(TILES), data = await caches.open(DATA), photos = await caches.open(PHOTOS);
  const un = async x => {
    try {
      const u = new URL(x), ici = x.startsWith(SCOPE) && u.pathname.endsWith('.json');
      const tuile = isTileHost(u.hostname) && /GetTile|GetMap|\/\d+\/\d+\/\d+/i.test(u.pathname + u.search);
      const c = ici ? app : tuile ? tiles : isData(u) ? data : isPhoto(u.hostname) ? photos : null, k = ici && u.pathname.includes('/spots/') ? u.origin + u.pathname : x;
      if (!c || await c.match(k)) return;
      const r = await fetch(x, { mode: 'cors', credentials: 'omit', cache: 'force-cache' });
      if (r.ok) { if (c === data) await garderData(c, k, r); else await c.put(k, r); }
    } catch (err) { /* sera gardé à la prochaine ouverture */ }
  };
  for (let i = 0; i < l.length; i += 6) await Promise.all(l.slice(i, i + 6).map(un));
}

// Certains hébergeurs renvoient /index.html vers / : le navigateur refuse alors la réponse telle quelle pour ouvrir une page
const propre = r => r.redirected ? new Response(r.body, { status: r.status, statusText: r.statusText, headers: r.headers }) : r;

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);

  // Page de l'appli : réseau d'abord en revalidant (GitHub Pages met 10 min en cache), cache si hors ligne
  if (req.mode === 'navigate') {
    if (!req.url.startsWith(SCOPE)) return;
    // les autres pages du site (presentation.html) ne remplacent pas l'appli dans le cache
    if (u.pathname !== new URL(SCOPE).pathname && !u.pathname.endsWith('/index.html')) return;
    e.respondWith(fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then(propre).then(r => { if (r.ok) { const cp = r.clone(); caches.open(APP).then(c => c.put('./', cp)); } return r; })
      .catch(() => caches.match('./')));
    return;
  }

  // Données de l'appli (spots, fiches espèces, agenda) : réseau d'abord, cache hors ligne
  if (['./spots-leman.json', './especes.json', './agenda.json', './guide.json', './jardin.json', './jour.json', './index-especes.json', './lexique.json', './exclus.json', './ajouts.json', './photos.json', './morts.json', './index-nature.json', './photos-nature.json'].some(f => u.href === new URL(f, self.location).href)) {
    e.respondWith(fetch(req.url, { cache: 'no-cache' }).then(r => { if (r.ok) { const cp = r.clone(); caches.open(APP).then(c => c.put(req, cp)); } return r; })
      .catch(() => caches.match(req)));
    return;
  }

  // Listes « À voir ici » et sentiers balisés (dossiers voir/ et rando/, refaits chaque mois) : réseau d'abord, cache hors ligne
  if ((u.href.startsWith(SCOPE + 'voir/') || u.href.startsWith(SCOPE + 'rando/')) && u.pathname.endsWith('.json')) {
    e.respondWith(fetch(req.url, { cache: 'no-cache' }).then(r => { if (r.ok) { const cp = r.clone(); caches.open(APP).then(c => c.put(req, cp)); } return r; })
      .catch(() => caches.match(req).then(h => h || new Response('null', { status: 504 }))));
    return;
  }

  // Spots préparés par carreaux (dossier spots/) : cache d'abord, mise à jour en arrière-plan
  if (u.href.startsWith(SCOPE + 'spots/') && u.pathname.endsWith('.json')) {
    e.respondWith(caches.open(APP).then(async c => {
      const key = u.origin + u.pathname, hit = await c.match(key);
      const net = fetch(u.pathname.endsWith('/index.json') ? req.url : key, { cache: 'no-cache' }).then(r => { if (r.ok) c.put(key, r.clone()); return r; }).catch(() => hit || new Response('[]', { status: 504 }));
      if (u.pathname.endsWith('/index.json')) return net.then(r => r.ok ? r : (hit || r)).catch(() => hit);
      return hit || net;
    }));
    return;
  }

  // Fonds de carte et couches : cache d'abord, puis réseau
  if (isTileHost(u.hostname) && /GetTile|GetMap|\/\d+\/\d+\/\d+/i.test(u.pathname + u.search)) {
    e.respondWith((async () => {
      const c = await caches.open(TILES);
      const hit = await c.match(req.url);
      if (hit) return hit;
      try {
        const r = await fetch(req.url, { mode: 'cors', credentials: 'omit' });
        if (r.ok) { c.put(req.url, r.clone()); if (++puts % 100 === 0) trimTiles(); }
        return r;
      } catch (err) {
        try { return await fetch(req); } catch (e2) { return new Response('', { status: 504 }); }
      }
    })());
    return;
  }

  // Services : réseau d'abord ; la réponse gardée sert hors ligne, si le service est en panne, ou s'il met plus de 8 secondes
  if (isData(u)) {
    e.respondWith((async () => {
      const c = await caches.open(DATA), hit = await c.match(req.url);
      const net = fetch(req).then(async r => { if (r.ok) await garderData(c, req.url, r).catch(() => {}); return r; });
      if (!hit) return net;
      return Promise.race([net.then(r => r.ok ? r : hit, () => hit), new Promise(z => setTimeout(() => z(hit), 8000))]);
    })());
    return;
  }

  // Photos : cache d'abord, elles ne changent pas
  if (isPhoto(u.hostname)) {
    e.respondWith((async () => {
      const c = await caches.open(PHOTOS), hit = await c.match(req.url);
      if (hit) return hit;
      try {
        const r = await fetch(req.url, { mode: 'cors', credentials: 'omit' });
        if (r.ok) { c.put(req.url, r.clone()); if (++np % 40 === 0) trimPhotos(); }
        return r;
      } catch (err) { return fetch(req); }
    })());
    return;
  }

  // Bibliothèque, polices, icônes : cache puis mise à jour en arrière-plan
  if (SHELL_URLS.has(req.url) || u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(APP).then(async c => {
      const hit = await c.match(req);
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r; }).catch(() => hit);
      return hit || net;
    }));
  }
  // Le reste (OpenStreetMap, sentiers, mesure d'audience) passe par le réseau.
});
