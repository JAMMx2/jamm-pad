/* JAMM Pad offline copy. This address also serves other apps, so only caches named jamm-pad-* are ever removed. */
const CACHE = "jamm-pad-v6";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./icon-180.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES.map((f) => new Request(f, { cache: "reload" })))).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys()
    .then((names) => Promise.all(names.filter((n) => n.startsWith("jamm-pad-") && n !== CACHE).map((n) => caches.delete(n))))
    .then(() => self.clients.claim()));
});

/* The page: newest version when online, saved copy when offline or slow. Everything else: saved copy first. */
self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== self.location.origin) return;
  const fresh = () => fetch(e.request).then((res) => {
    if (res.ok) { const copy = res.clone(); e.waitUntil(caches.open(CACHE).then((c) => c.put(e.request, copy))); }
    return res;
  });
  const saved = () => caches.open(CACHE).then((c) => c.match(e.request, { ignoreSearch: true }));
  if (e.request.mode === "navigate") {
    const late = new Promise((_, no) => setTimeout(no, 3500));
    e.respondWith(Promise.race([fresh(), late]).catch(() => saved().then((hit) => hit || fetch(e.request))));
  } else {
    e.respondWith(saved().then((hit) => hit || fresh()));
  }
});
