#!/usr/bin/env python3
"""Genera Service Worker (/sw.js) offline-capable y manifest.webmanifest con atajos."""
from __future__ import annotations

import json
import os
from pathlib import Path

SW_TEMPLATE = r"""/* Renfe Elche PWA Service Worker · Build __BUILD_VER__ · Autor: Alberto D. */
const CACHE_STATIC = "renfe-shell-v__BUILD_VER__";
const CACHE_DATA = "renfe-data-v1";

const PRECACHE_URLS = [
  "/",
  "/elche-alicante/",
  "/alicante-elche/",
  "/elche-murcia/",
  "/murcia-elche/",
  "/alta-velocidad/",
  "/ave-elche-madrid/",
  "/tren-elche-valencia/",
  "/tren-elche-cartagena/",
  "/tren-elche-aeropuerto/",
  "/ave-elche-albacete-cuenca/",
  "/tren-elche-orihuela/",
  "/pantalla/",
  "/img/qr-renfe.png",
  "/manifest.webmanifest",
  "/img/logo/logo_movil_64.png",
  "/img/logo/logo_192.png",
  "/assets/style.css?v=__BUILD_VER__",
  "/assets/av_ld.css?v=__BUILD_VER__",
  "/assets/ga.js?v=__BUILD_VER__",
  "/assets/app.js?v=__BUILD_VER__",
  "/assets/av_ld.js?v=__BUILD_VER__",
  "/assets/seo_landings.js?v=__BUILD_VER__",
  "/assets/live_ux.js?v=__BUILD_VER__",
  "/assets/pantalla.css?v=__BUILD_VER__",
  "/assets/pantalla.js?v=__BUILD_VER__",
  "/data/horarios_c1.json",
  "/data/horarios_av_ld.json",
  "/data/tarifas_c1.json",
  "/data/special_days.json"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_STATIC).then((cache) =>
      Promise.allSettled(PRECACHE_URLS.map((u) => cache.add(u)))
    ).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((k) => k.startsWith("renfe-shell-") && k !== CACHE_STATIC)
          .map((k) => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

function fetchWithTimeout(req, ms) {
  const ctrl = new AbortController();
  const id = setTimeout(() => ctrl.abort(), ms);
  return fetch(req, { signal: ctrl.signal }).finally(() => clearTimeout(id));
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // 1. JSON de datos y tiempo real: Red primero (timeout 2.2s para tunel) -> Cache de respaldo
  if (url.pathname.startsWith("/data/")) {
    event.respondWith(
      fetchWithTimeout(req, 2200)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_DATA).then((c) => c.put(url.pathname, copy));
          }
          return res;
        })
        .catch(() => caches.open(CACHE_DATA).then((c) => c.match(url.pathname)).then((m) => m || caches.match(url.pathname)))
    );
    return;
  }

  // 2. Navegacion HTML: Red rapida (2.5s) -> Cache exacta de la ruta -> Portada C-1
  if (req.mode === "navigate" || (req.headers.get("accept") || "").includes("text/html")) {
    const cleanPath = url.pathname.endsWith("/") ? url.pathname : `${url.pathname}/`;
    event.respondWith(
      fetchWithTimeout(req, 2500)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_STATIC).then((c) => c.put(cleanPath, copy));
          }
          return res;
        })
        .catch(() =>
          caches.match(cleanPath).then((hit) => hit || caches.match(req) || caches.match("/"))
        )
    );
    return;
  }

  // 3. Assets estaticos (/assets/, /img/): Cache instantanea (<50 ms) + refresco en segundo plano
  event.respondWith(
    caches.match(req).then((cached) => {
      const net = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE_STATIC).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || net;
    })
  );
});
"""


def _write_atomic(path: Path, text: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)
    os.chmod(path, mode)


def build_pwa_files(out_dir: Path, build_ver: str) -> None:
    sw_code = SW_TEMPLATE.replace("__BUILD_VER__", build_ver).lstrip()
    _write_atomic(out_dir / "sw.js", sw_code, 0o644)

    manifest = {
        "id": "/",
        "name": "Renfe Elche · Cercanías C-1, AVE y Media Distancia",
        "short_name": "Renfe Elche",
        "description": "Horarios oficiales, puntualidad en vivo y acceso sin cobertura en Elx Parc, Elx Carrús y Elche AV.",
        "start_url": "/?utm_source=pwa",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait",
        "background_color": "#0b1120",
        "theme_color": "#0b1120",
        "lang": "es-ES",
        "icons": [
            {"src": "/img/logo/logo_movil_64.png", "sizes": "64x64", "type": "image/png"},
            {"src": "/img/logo/logo_192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/img/logo/logo_large.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        ],
        "shortcuts": [
            {"name": "Elche → Alicante (C-1)", "short_name": "Alicante", "url": "/elche-alicante/", "icons": [{"src": "/img/logo/logo_192.png", "sizes": "192x192"}]},
            {"name": "Elche → Murcia (C-1)", "short_name": "Murcia", "url": "/elche-murcia/", "icons": [{"src": "/img/logo/logo_192.png", "sizes": "192x192"}]},
            {"name": "AVE y Media Distancia", "short_name": "AVE / MD", "url": "/alta-velocidad/", "icons": [{"src": "/img/logo/logo_192.png", "sizes": "192x192"}]},
        ],
    }
    _write_atomic(out_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", 0o644)
