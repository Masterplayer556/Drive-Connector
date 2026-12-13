// Service Worker: App startet aus dem Speicher.
// - Dateien mit Hash im Namen (assets/) ändern sich nie → direkt aus dem Cache
// - Startseite: kurz übers Netz versuchen, sonst die zuletzt geladene Version
//   (immer unter "./" gespeichert – früher konnte eine uralte Kopie von der Installation erscheinen)
const CACHE = "drive-pool-v7";
const SHELL = ["./", "./manifest.webmanifest", "./icons/icon-192.png"];
const SHELL_KEY = new URL("./", self.location).toString();
// Dateien dieser App-Version unter assets/ – wird beim Bauen eingesetzt (vite.config.ts). Ohne Bauen: null.
// Dadurch ändert sich diese Datei mit jeder Version, der Browser bemerkt das Update und räumt auf.
const ASSETS = /*__ASSETS__*/ null;

/** Programmteile früherer Versionen löschen – sonst kommt mit jedem Update ein weiterer Satz dazu und nichts geht je weg. */
function pruneOldAssets() {
  if (!ASSETS) return Promise.resolve();
  const keep = new Set(ASSETS.map((a) => new URL(a, self.location).toString()));
  return caches
    .open(CACHE)
    .then((c) =>
      c.keys().then((reqs) =>
        Promise.all(
          reqs
            .filter((r) => {
              const u = new URL(r.url);
              return u.pathname.includes("/assets/") && !keep.has(u.origin + u.pathname);
            })
            .map((r) => c.delete(r)),
        ),
      ),
    )
    .catch(() => undefined);
}

/**
 * Alle Programmteile dieser Version vorab speichern (ausser der grossen KI-Laufzeit .wasm). Sonst kämen
 * nachgeladene Teile (Foto-Ansicht, Papierkorb …) erst in den Speicher, wenn man sie online einmal öffnet –
 * und weil beim Update die alten Teile gelöscht werden, fehlte die Foto-Ansicht danach offline.
 * Einzeln statt addAll: ein Teil, der nicht kommt, verhindert nicht alle anderen.
 */
function precacheAssets(c) {
  if (!ASSETS) return Promise.resolve();
  const wanted = ASSETS.filter((a) => !a.endsWith(".wasm"));
  return Promise.all(
    wanted.map((a) => {
      const url = new URL(a, self.location).toString();
      return c.match(url).then((hit) => hit || c.add(url).catch(() => undefined));
    }),
  );
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(CACHE)
      .then((c) => c.addAll(SHELL).then(() => precacheAssets(c)))
      .catch(() => undefined)
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      // Nur alte App-Caches löschen – Vorschaubilder (drivepool-thumbs-…) und offline gesicherte Ordner
      // (drivepool-offline-…, siehe src/lib/offlineStore.ts) bleiben
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("drive-pool-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(pruneOldAssets)
      .then(() => self.clients.claim()),
  );
});

function cacheFirst(req) {
  return caches.match(req).then(
    (hit) =>
      hit ||
      fetch(req).then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy));
        }
        return res;
      }),
  );
}

function networkFirst(req, timeoutMs) {
  return new Promise((resolve) => {
    let settled = false;
    const fallback = () =>
      caches.match(SHELL_KEY).then((hit) => {
        if (!settled && hit) {
          settled = true;
          resolve(hit);
        }
        return hit;
      });
    const timer = setTimeout(fallback, timeoutMs);
    fetch(req)
      .then((res) => {
        clearTimeout(timer);
        if (res.ok && !res.redirected) {
          // Jede Seite der App ist dieselbe Startseite → immer unter einem Schlüssel, die neueste gewinnt
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(SHELL_KEY, copy));
        }
        if (!settled) {
          settled = true;
          resolve(res);
        }
      })
      .catch(() => {
        clearTimeout(timer);
        fallback().then((hit) => {
          if (!settled) {
            settled = true;
            resolve(hit || Response.error());
          }
        });
      });
  });
}

// Videos stückweise abspielen: der Player fragt Bereiche (Range) an, der Service Worker
// holt genau diese Stücke mit dem Zugangs-Token direkt bei Google (kein Komplett-Download).
const videoTokens = new Map();
self.addEventListener("message", (event) => {
  const d = event.data;
  if (d && d.type === "video-token" && d.accountId && d.token) videoTokens.set(d.accountId, d.token);
});

/**
 * Frisches Token bei der offenen Seite holen. Nötig, weil das Token hier nur im Arbeitsspeicher liegt:
 * beendet iOS den Service Worker mitten im Video, ist es weg – und nach rund einer Stunde läuft es ohnehin ab.
 */
async function askToken(accountId, clientId, force) {
  const direct = clientId ? await self.clients.get(clientId) : null;
  const pages = direct ? [direct] : await self.clients.matchAll({ type: "window" });
  for (const page of pages) {
    const token = await new Promise((resolve) => {
      const ch = new MessageChannel();
      const timer = setTimeout(() => resolve(null), 8000);
      ch.port1.onmessage = (e) => {
        clearTimeout(timer);
        resolve((e.data && e.data.token) || null);
      };
      page.postMessage({ type: "video-token-request", accountId, force }, [ch.port2]);
    });
    if (token) {
      videoTokens.set(accountId, token);
      return token;
    }
  }
  return null;
}

async function streamVideo(req, url, clientId) {
  const [accountId, id] = url.pathname.split("/__video/")[1].split("/").map(decodeURIComponent);
  const size = Number(url.searchParams.get("size")) || 0;
  // Nur als Video ausliefern – sonst liesse sich eine Drive-Datei z. B. als text/html in der App-Adresse öffnen
  const rawType = url.searchParams.get("type") || "video/mp4";
  const type = /^video\/[\w.+-]+$/.test(rawType) ? rawType : "video/mp4";
  const range = req.headers.get("range");
  // Bricht der Player einen Abruf ab (Spulen, nochmals abspielen, Ansicht zu), auch den bei Google abbrechen.
  // Sonst liefen die alten Downloads weiter, belegten die wenigen Verbindungen – und das nächste Abspielen hing.
  const abort = new AbortController();
  req.signal?.addEventListener?.("abort", () => abort.abort());
  const load = (token) => {
    const headers = { Authorization: `Bearer ${token}` };
    if (range) headers.Range = range;
    return fetch(`https://www.googleapis.com/drive/v3/files/${encodeURIComponent(id)}?alt=media`, { headers, signal: abort.signal });
  };
  let token = videoTokens.get(accountId) || (await askToken(accountId, clientId, false));
  if (!token) return new Response("Kein Zugang", { status: 401 });
  let res = await load(token);
  if (res.status === 401) {
    // Token abgelaufen → neues holen und einmal wiederholen
    token = await askToken(accountId, clientId, true);
    if (!token) return new Response("Kein Zugang", { status: 401 });
    res = await load(token);
  }
  if (res.status === 416 && size) {
    return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
  }
  if (!res.ok && res.status !== 206) return new Response(null, { status: res.status });
  const out = new Headers({ "Content-Type": type, "Accept-Ranges": "bytes", "X-Content-Type-Options": "nosniff" });
  const body = abortable(res.body, abort);
  // Content-Range selbst berechnen (Google gibt den Header nicht an Web-Apps heraus).
  // Nur wenn Google wirklich ein Stück geschickt hat (206) – sonst wäre es als Stück beschriftet, aber die ganze Datei.
  const m = range && /bytes=(\d+)-(\d*)/.exec(range);
  if (m && size && res.status === 206) {
    const start = Number(m[1]);
    const end = m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
    out.set("Content-Range", `bytes ${start}-${end}/${size}`);
    out.set("Content-Length", String(end - start + 1));
    return new Response(body, { status: 206, headers: out });
  }
  if (size) out.set("Content-Length", String(size));
  return new Response(body, { status: 200, headers: out });
}

/** Datenstrom weiterreichen; bricht der Player ihn ab, wird auch der Abruf bei Google beendet */
function abortable(src, abort) {
  if (!src) return null;
  const reader = src.getReader();
  return new ReadableStream({
    pull(c) {
      return reader.read().then(
        ({ done, value }) => (done ? c.close() : c.enqueue(value)),
        (e) => c.error(e),
      );
    },
    cancel() {
      abort.abort();
      return reader.cancel().catch(() => undefined);
    },
  });
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.includes("/__video/")) {
    // Nur für <video> der App – nie als Seite oder Rahmen öffnen (Link von aussen)
    if (req.mode === "navigate" || req.destination === "document" || req.destination === "iframe") {
      event.respondWith(new Response("Nicht erlaubt", { status: 403 }));
      return;
    }
    event.respondWith(streamVideo(req, url, event.clientId));
    return;
  }

  if (url.pathname.includes("/assets/") || url.pathname.includes("/icons/")) {
    event.respondWith(cacheFirst(req));
  } else if (req.mode === "navigate") {
    event.respondWith(networkFirst(req, 1200));
  }
});
