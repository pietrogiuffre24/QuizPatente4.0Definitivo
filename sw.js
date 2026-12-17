/* Quiz Patente 5.0 - offline service worker (browser moderni). */
var VERSION = 'qp5-offline-v1';
var CACHE = VERSION;
var CORE = [
  './',
  'index.html',
  'admin.html',
  'app.webmanifest',
  'admin.webmanifest',
  'icon.svg',
  'admin-icon.svg',
  'icon-192.png',
  'icon-512.png',
  'icon-maskable-512.png',
  'offline.js',
  'offline-admin.js',
  'offline-assets.json',
  'database_quiz.json'
];

function cacheOne(cache, url) {
  return fetch(url, { cache: 'reload' }).then(function (res) {
    if (res && res.ok) return cache.put(url, res.clone());
  }).catch(function () {});
}

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE).then(function (cache) {
      return Promise.all(CORE.map(function (url) { return cacheOne(cache, url); }))
        .then(function () {
          return fetch('offline-assets.json', { cache: 'no-store' })
            .then(function (res) { return res.ok ? res.json() : null; })
            .catch(function () { return null; });
        })
        .then(function (data) {
          var assets = (data && data.assets) || [];
          var chain = Promise.resolve();
          for (var i = 0; i < assets.length; i += 24) {
            (function (batch) {
              chain = chain.then(function () {
                return Promise.all(batch.map(function (url) { return cacheOne(cache, url); }));
              });
            })(assets.slice(i, i + 24));
          }
          return chain;
        });
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (key) {
        if (key.indexOf('qp5-') === 0 && key !== CACHE) return caches.delete(key);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('message', function (event) {
  if (event.data && event.data.type === 'SKIP_WAITING') self.skipWaiting();
});

function isImage(url) {
  return /\.(png|jpe?g|gif|svg|webp|ico)$/i.test(url.pathname);
}
function isFreshFirst(url, request) {
  return request.mode === 'navigate' || /\.(html|json|js|css|webmanifest)$/i.test(url.pathname) || url.pathname.endsWith('/');
}

self.addEventListener('fetch', function (event) {
  var request = event.request;
  if (request.method !== 'GET') return;
  var url;
  try { url = new URL(request.url); } catch (e) { return; }

  if (url.origin !== self.location.origin) {
    /* Vecchie figure Nautica esterne: solo rete, poi copia in cache se gia presente.
       Le figure nuove sono locali in img/nautica-web/. Firebase non viene mai messo in cache. */
    if (url.hostname.indexOf('ialacolreg.com') !== -1) {
      event.respondWith(
        caches.match(request).then(function (cached) {
          var network = fetch(request).then(function (res) {
            var copy = res.clone();
            caches.open(CACHE).then(function (cache) { cache.put(request, copy); });
            return res;
          }).catch(function () { return cached; });
          return cached || network;
        })
      );
    }
    return;
  }

  if (isFreshFirst(url, request)) {
    event.respondWith(
      fetch(request).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(CACHE).then(function (cache) { cache.put(request, copy); });
        }
        return res;
      }).catch(function () {
        return caches.match(request, { ignoreSearch: true }).then(function (cached) {
          if (cached) return cached;
          if (request.mode === 'navigate') {
            var fallback = url.pathname.indexOf('admin') !== -1 ? 'admin.html' : 'index.html';
            return caches.match(fallback);
          }
          return new Response('', { status: 504, statusText: 'Offline' });
        });
      })
    );
    return;
  }

  if (isImage(url)) {
    event.respondWith(
      caches.match(request, { ignoreSearch: true }).then(function (cached) {
        var network = fetch(request).then(function (res) {
          if (res && res.ok) {
            var copy = res.clone();
            caches.open(CACHE).then(function (cache) { cache.put(request, copy); });
          }
          return res;
        }).catch(function () { return cached; });
        return cached || network;
      })
    );
    return;
  }

  event.respondWith(
    caches.match(request, { ignoreSearch: true }).then(function (cached) {
      return cached || fetch(request);
    })
  );
});
