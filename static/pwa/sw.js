// MDS Restaurant Manager – Service Worker
// Cache ya mwisho + offline support kwa KDS/Waiter

const CACHE_NAME = 'mds-v1';
const OFFLINE_CACHE = 'mds-offline-v1';

// Pages zenye cache (static kwa app shell)
const STATIC_URLS = [
    '/static/pwa/manifest.json',
    '/static/css/admin_custom.css',
];

self.addEventListener('install', event => {
    console.log('[SW] Installing...');
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(STATIC_URLS).catch(err => {
                console.warn('[SW] Some static URLs failed:', err);
            });
        }).then(() => self.skipWaiting())
    );
});

self.addEventListener('activate', event => {
    console.log('[SW] Activated');
    event.waitUntil(
        caches.keys().then(keys => {
            return Promise.all(
                keys.filter(k => k !== CACHE_NAME && k !== OFFLINE_CACHE)
                    .map(k => caches.delete(k))
            );
        }).then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', event => {
    const req = event.request;

    // Don't cache POST, API calls, or auth pages
    if (req.method !== 'GET') return;
    if (req.url.includes('/api/')) return;
    if (req.url.includes('/admin/')) return;

    // For HTML pages: network first, cache fallback
    if (req.headers.get('accept')?.includes('text/html')) {
        event.respondWith(
            fetch(req).then(res => {
                const copy = res.clone();
                caches.open(OFFLINE_CACHE).then(cache => cache.put(req, copy));
                return res;
            }).catch(() => {
                return caches.match(req).then(cached => {
                    return cached || new Response(
                        '<html><body style="font-family:sans-serif;padding:40px;text-align:center;">' +
                        '<h1>📴 Hakuna mtandao</h1>' +
                        '<p>Ume-Offline. Rekebisha mtandao kisha ujaribu tena.</p>' +
                        '<p style="color:#999;font-size:12px;">MDS Restaurant Manager</p>' +
                        '</body></html>',
                        { headers: { 'Content-Type': 'text/html' } }
                    );
                });
            })
        );
        return;
    }

    // For static assets: cache first
    event.respondWith(
        caches.match(req).then(cached => {
            return cached || fetch(req).then(res => {
                const copy = res.clone();
                caches.open(CACHE_NAME).then(cache => cache.put(req, copy));
                return res;
            });
        })
    );
});

// Allow app to trigger cache refresh
self.addEventListener('message', event => {
    if (event.data === 'SKIP_WAITING') self.skipWaiting();
});