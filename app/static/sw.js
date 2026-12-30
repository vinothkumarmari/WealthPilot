const CACHE_NAME = 'mywealthpilot-v4';
const OFFLINE_URL = '/static/offline.html';
const CACHEABLE_ORIGINS = ['https://cdn.jsdelivr.net', 'https://fonts.googleapis.com', 'https://fonts.gstatic.com'];

// Static assets to cache for offline use
const STATIC_ASSETS = [
  '/static/css/style.css',
  '/static/js/offline.js',
  OFFLINE_URL,
  '/static/favicon.svg',
  '/static/icons/icon-192x192.png',
  '/static/icons/icon-512x512.png',
  'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap',
  'https://fonts.googleapis.com/icon?family=Material+Icons+Outlined',
  'https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css',
  'https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js'
];

// Install — cache static assets. Same-origin files are required; CDN files are
// best-effort so one slow or blocked CDN can't stop the worker from installing.
self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => {
      const local = STATIC_ASSETS.filter(u => u.startsWith('/'));
      const remote = STATIC_ASSETS.filter(u => !u.startsWith('/'));
      return cache.addAll(local).then(() =>
        Promise.allSettled(remote.map(u => cache.add(u))));
    })
  );
  self.skipWaiting();
});

// Activate — clean up old caches
self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => {
      return Promise.all(
        keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))
      );
    })
  );
  self.clients.claim();
});

// Fetch — network first, fallback to cache
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);

  // Skip non-GET requests
  if (event.request.method !== 'GET') return;

  // Only handle our own pages and the CDNs we cache; let the browser handle the rest (e.g. Razorpay)
  if (url.origin !== self.location.origin && !CACHEABLE_ORIGINS.includes(url.origin)) return;

  // For API/dynamic pages — network first, cache fallback
  if (url.origin === self.location.origin && !url.pathname.startsWith('/static/')) {
    event.respondWith(
      fetch(event.request)
        .then(response => {
          // Cache successful page responses
          if (response.ok) {
            const clone = response.clone();
            caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          }
          return response;
        })
        // ignoreVary: pages carry 'Vary: Cookie', which would otherwise never match offline
        .catch(() => caches.match(event.request, { ignoreVary: true }).then(cached =>
          cached || (event.request.mode === 'navigate' ? caches.match(OFFLINE_URL) : undefined)))
    );
    return;
  }

  // For static assets — cache first, network fallback
  event.respondWith(
    caches.match(event.request).then(cached => {
      return cached || fetch(event.request).then(response => {
        if (response.ok) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      });
    })
  );
});
