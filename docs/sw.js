const CACHE = "pre-pump-561-" + new URL(self.registration.scope).pathname;
self.addEventListener("install", (e) =>
  e.waitUntil(
    caches
      .open(CACHE)
      .then((c) =>
        c.addAll([
          "./",
          "base.js?v=561",
          "actions.js?v=561",
          "extra.js?v=561",
          "mobile43.js?v=561",
          "app5.js?v=561",
          "manifest.json",
          "icon192.png",
          "icon512.png",
        ]),
      )
      .then(() => self.skipWaiting()),
  ),
);
self.addEventListener("activate", (e) =>
  e.waitUntil(
    (async () => {
      const scope = new URL(self.registration.scope).pathname;
      for (const k of await caches.keys())
        if (
          k !== CACHE &&
          /^pre-pump-[0-9]+-/.test(k) &&
          k.replace(/^pre-pump-[0-9]+-/, "") === scope
        )
          await caches.delete(k);
      await self.clients.claim();
    })(),
  ),
);
self.addEventListener("fetch", (e) => {
  if (
    e.request.method !== "GET" ||
    !e.request.url.startsWith(self.registration.scope)
  )
    return;
  e.respondWith(
    (async () => {
      const cache = await caches.open(CACHE);
      const key =
        e.request.mode === "navigate"
          ? new URL("./", self.registration.scope).href
          : e.request;
      try {
        const r = await fetch(e.request);
        if (!r.ok) throw Error();
        if (e.request.url.endsWith("/data.json")) {
          const d = await r.clone().json();
          if (
            d.experiment?.id !== "pre-pump-5.0-zero-01" ||
            !Array.isArray(d.rows) ||
            !Array.isArray(d.history)
          )
            throw Error();
        }
        await cache.put(key, r.clone());
        return r;
      } catch {
        const r = await cache.match(key);
        if (!r) return Response.error();
        const headers = new Headers(r.headers);
        headers.set("X-Offline", "1");
        return new Response(r.body, { headers });
      }
    })(),
  );
});





