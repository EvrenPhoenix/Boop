// Boop's service worker: keeps the app shell available offline. Scope: the site's base (/Boop/).
// Model weights are cached separately by the engine, verified by SHA-256 ('boop-models-v1'), so
// this worker never touches /models/ files except the small registry. Nothing is sent anywhere.
const SHELL = 'boop-shell-v1';

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('boop-shell-') && k !== SHELL) await caches.delete(k);
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  const scope = new URL(self.registration.scope).pathname;
  if (!url.pathname.startsWith(scope)) return;
  const rel = url.pathname.slice(scope.length);
  const isModelFile = rel.startsWith('models/') && !rel.endsWith('registry.json') && !rel.endsWith('manifest.json');
  if (isModelFile) return; // the engine's own verified cache handles weights
  const hashed = rel.startsWith('assets/');
  event.respondWith((async () => {
    const cache = await caches.open(SHELL);
    if (hashed) {
      // content-hashed file names never change: cache first
      const hit = await cache.match(req);
      if (hit) return hit;
      const res = await fetch(req);
      if (res.ok) cache.put(req, res.clone());
      return res;
    }
    // pages, registry and manifests: network first so versions never mix, cache when offline
    try {
      const res = await fetch(req, { cache: 'no-cache' });
      if (res.ok) cache.put(req, res.clone());
      return res;
    } catch (err) {
      const hit = await cache.match(req, { ignoreSearch: rel === '' || rel === 'index.html' });
      if (hit) return hit;
      throw err;
    }
  })());
});
