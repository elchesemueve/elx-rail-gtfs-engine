#!/usr/bin/env python3
import argparse
import html
import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from build_av_ld import build_av_section
from build_pwa import build_pwa_files
from generate_og_cards import build_og_cards
from build_seo_landings import build_extra_seo_landings
from build_pantalla import build_pantalla_page
from build_cartel import build_cartel_page
from ga_consent_module import GA_CONSENT_JS
from live_ux_module import LIVE_UX_JS
from site_meta_icons import (
    ensure_full_sitemap,
    C1_FARES_DATA,
    enhance_page_design,
    render_c1_fares_section,
    AUTH_BANNER_CSS_JS,
    AUTH_HTML_COMMENT,
    AUTH_META_TAGS,
    FOOTER_SIGNATURE_HTML,
    ICONS,
    JS_ICONS_CONST,
    OWNER_PERSON_SCHEMA,
    SVG_ICON_CSS,
    write_ownership_and_signature_files,
)

TZ_MADRID = ZoneInfo("Europe/Madrid")
BASE_URL = "https://renfe.elchesemueve.com"

STATION_META = {
    "elx-parc": {
        "id": "62103",
        "code": "ELX-P",
        "name": "Elx Parc",
        "full": "Elche / Elx-Parc",
        "lat": 38.2717809,
        "lon": -0.6952193,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.2717809,-0.6952193",
    },
    "elx-carrus": {
        "id": "62102",
        "code": "ELX-C",
        "name": "Elx Carrús",
        "full": "Elche / Elx-Carrús",
        "lat": 38.2689783,
        "lon": -0.7063992,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.2689783,-0.7063992",
    },
    "alicante": {
        "id": "60911",
        "code": "ALC",
        "name": "Alacant Terminal",
        "full": "Alicante / Alacant-Terminal",
        "lat": 38.3447127,
        "lon": -0.4955241,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.3447127,-0.4955241",
    },
    "murcia": {
        "id": "61200",
        "code": "MUR",
        "name": "Murcia del Carmen",
        "full": "Murcia del Carmen",
        "lat": 37.9748243,
        "lon": -1.1315080,
        "maps": "https://www.google.com/maps/search/?api=1&query=37.9748243,-1.1315080",
    },
}

PAGES = [
    {
        "slug": "",
        "route_key": "elche-alicante",
        "corridor": "alicante",
        "dir": "out",
        "nav_label": "Inicio",
        "h1": "Horarios Cercanías Renfe Elche",
        "subtitle": "Línea C-1 en tiempo real · Elx Parc y Elx Carrús ↔ Alicante y Murcia",
        "title": "Horarios Cercanías Renfe Elche (C-1) | Alicante y Murcia hoy",
        "desc": "Consulta al instante el próximo tren de Cercanías Renfe C-1 desde Elche (Elx Parc y Elx Carrús) a Alicante y Murcia del Carmen, ida y vuelta. Horarios oficiales GTFS actualizados.",
        "origin_label": "Elche",
        "dest_label": "Alicante",
        "pair_parc": "elx-parc_alicante",
        "pair_carrus": "elx-carrus_alicante",
        "elche_note": "Dirección Alicante, los trenes pasan por Elx Carrús 3 minutos antes que por Elx Parc.",
    },
    {
        "slug": "elche-alicante",
        "route_key": "elche-alicante",
        "corridor": "alicante",
        "dir": "out",
        "nav_label": "Elche → Alicante",
        "h1": "Tren Cercanías Elche a Alicante",
        "subtitle": "Línea C-1 directa desde Elx Parc y Elx Carrús hasta Alacant Terminal",
        "title": "Horarios Cercanías Elche - Alicante (C-1) | Elx Parc y Carrús hoy",
        "desc": "Todos los horarios de tren Cercanías Renfe C-1 de Elche a Alicante hoy y próximos 30 días. Salidas desde Elx Parc y Elx Carrús hasta Alacant Terminal con próximo tren en vivo.",
        "origin_label": "Elche",
        "dest_label": "Alicante",
        "pair_parc": "elx-parc_alicante",
        "pair_carrus": "elx-carrus_alicante",
        "elche_note": "Dirección Alacant Terminal, los trenes salen de Elx Carrús 3 minutos antes que de Elx Parc.",
    },
    {
        "slug": "alicante-elche",
        "route_key": "alicante-elche",
        "corridor": "alicante",
        "dir": "in",
        "nav_label": "Alicante → Elche",
        "h1": "Tren Cercanías Alicante a Elche",
        "subtitle": "Línea C-1 directa desde Alacant Terminal hasta Elx Parc y Elx Carrús",
        "title": "Horarios Cercanías Alicante - Elche (C-1) | Alacant Terminal hoy",
        "desc": "Consulta los horarios de Cercanías Renfe C-1 de Alicante a Elche (Elx Parc y Elx Carrús) hoy. Duración del trayecto, paradas y cuenta atrás para el próximo tren.",
        "origin_label": "Alicante",
        "dest_label": "Elche",
        "pair_parc": "alicante_elx-parc",
        "pair_carrus": "alicante_elx-carrus",
        "elche_note": "Desde Alacant Terminal, los trenes llegan primero a Elx Parc y 3 minutos después a Elx Carrús.",
    },
    {
        "slug": "elche-murcia",
        "route_key": "elche-murcia",
        "corridor": "murcia",
        "dir": "out",
        "nav_label": "Elche → Murcia",
        "h1": "Tren Cercanías Elche a Murcia del Carmen",
        "subtitle": "Línea C-1 directa desde Elx Parc y Elx Carrús hasta Murcia del Carmen",
        "title": "Horarios Cercanías Elche - Murcia del Carmen (C-1) hoy",
        "desc": "Horarios actualizados de tren Cercanías Renfe C-1 de Elche (Elx Parc y Elx Carrús) a Murcia del Carmen. Consulta salidas de hoy, mañana y próximo tren en directo.",
        "origin_label": "Elche",
        "dest_label": "Murcia del Carmen",
        "pair_parc": "elx-parc_murcia",
        "pair_carrus": "elx-carrus_murcia",
        "elche_note": "Dirección Murcia del Carmen, los trenes salen de Elx Carrús 3 minutos después que de Elx Parc.",
    },
    {
        "slug": "murcia-elche",
        "route_key": "murcia-elche",
        "corridor": "murcia",
        "dir": "in",
        "nav_label": "Murcia → Elche",
        "h1": "Tren Cercanías Murcia del Carmen a Elche",
        "subtitle": "Línea C-1 directa desde Murcia del Carmen hasta Elx Carrús y Elx Parc",
        "title": "Horarios Cercanías Murcia del Carmen - Elche (C-1) hoy",
        "desc": "Horarios de Cercanías Renfe C-1 de Murcia del Carmen a Elche (Elx Carrús y Elx Parc). Salidas de hoy, duración del viaje y próximo tren actualizado con GTFS oficial.",
        "origin_label": "Murcia del Carmen",
        "dest_label": "Elche",
        "pair_parc": "murcia_elx-parc",
        "pair_carrus": "murcia_elx-carrus",
        "elche_note": "Procedentes de Murcia del Carmen, los trenes paran primero en Elx Carrús y 3 minutos después en Elx Parc.",
    },
]

DAYS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MONTHS_ES = [
    "", "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]

SW_KILL_JS = """// Autolimpieza de Service Workers antiguos en renfe.elchesemueve.com
self.addEventListener('install', () => {
  self.skipWaiting();
});
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    try {
      const keys = await caches.keys();
      await Promise.all(keys.map((k) => caches.delete(k)));
      await self.registration.unregister();
      const clientsList = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
      for (const client of clientsList) {
        client.navigate(client.url);
      }
    } catch (e) {}
  })());
});
"""

INLINE_HEAD_BOOT = (
    "<script>(function(){try{"
    "var t=localStorage.getItem('c1_theme');"
    "if(t==='dark'||t==='light')document.documentElement.setAttribute('data-theme',t);"
    "if('serviceWorker' in navigator){"
    "navigator.serviceWorker.getRegistrations().then(function(rs){"
    "if(!rs.length)return;"
    "Promise.all(rs.map(function(r){return r.unregister();})).then(function(){"
    "if(window.caches){caches.keys().then(function(ks){ks.forEach(function(k){caches.delete(k);});});}"
    "if(!sessionStorage.getItem('c1_sw_purged')){sessionStorage.setItem('c1_sw_purged','1');location.reload();}"
    "});});}"
    "}catch(e){}})();</script>"
)

STYLE_CSS = r"""
:root {
  --bg: #eef2f6;
  --surface: #ffffff;
  --surface-2: #f4f7fb;
  --text: #0b1120;
  --muted: #475569;
  --border: #cbd5e1;
  --border-strong: #94a3b8;
  --hero-bg: #0b1120;
  --hero-bg-2: #162033;
  --brand: #e11d48;
  --brand-hover: #be123c;
  --brand-soft: #ffe4e6;
  --brand-text: #be123c;
  --live: #10b981;
  --live-dark: #059669;
  --live-soft: #ecfdf5;
  --amber: #f59e0b;
  --next2: #2563eb;
  --next2-soft: #dbeafe;
  --board-bg: #0f172a;
  --board-text: #f8fafc;
  --board-muted: #94a3b8;
  --board-border: #1e293b;
  --warn-bg: #fffbeb;
  --warn-border: #f59e0b;
  --warn-text: #92400e;
  --radius: 16px;
  --shadow: 0 8px 24px rgba(11, 17, 32, 0.08);
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #070b14;
    --surface: #111827;
    --surface-2: #1b2436;
    --text: #f8fafc;
    --muted: #94a3b8;
    --border: #263248;
    --border-strong: #3b4c6b;
    --hero-bg: #050811;
    --hero-bg-2: #0f172a;
    --brand: #f43f5e;
    --brand-hover: #e11d48;
    --brand-soft: #3b1222;
    --brand-text: #fda4af;
    --live: #10b981;
    --live-dark: #059669;
    --live-soft: #0c2922;
    --amber: #fbbf24;
    --next2: #60a5fa;
    --next2-soft: #172554;
    --board-bg: #0b1324;
    --board-text: #ffffff;
    --board-muted: #94a3b8;
    --board-border: #10b981;
    --warn-bg: #2e1f0a;
    --warn-border: #d97706;
    --warn-text: #fcd34d;
    --shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  }
}

:root[data-theme="dark"] {
  --bg: #070b14;
  --surface: #111827;
  --surface-2: #1b2436;
  --text: #f8fafc;
  --muted: #94a3b8;
  --border: #263248;
  --border-strong: #3b4c6b;
  --hero-bg: #050811;
  --hero-bg-2: #0f172a;
  --brand: #f43f5e;
  --brand-hover: #e11d48;
  --brand-soft: #3b1222;
  --brand-text: #fda4af;
  --live: #10b981;
  --live-dark: #059669;
  --live-soft: #0c2922;
  --amber: #fbbf24;
  --next2: #60a5fa;
  --next2-soft: #172554;
  --board-bg: #0b1324;
  --board-text: #ffffff;
  --board-muted: #94a3b8;
  --board-border: #10b981;
  --warn-bg: #2e1f0a;
  --warn-border: #d97706;
  --warn-text: #fcd34d;
  --shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.45;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--brand-text); text-decoration: none; font-weight: 600; }
a:hover { text-decoration: underline; }

/* Sticky top bar */
.sticky-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  background: rgba(11, 17, 32, 0.96);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid #1e293b;
  color: #fff;
  transform: translateY(-110%);
  transition: transform 0.2s ease;
}
.sticky-bar.is-visible { transform: translateY(0); }
.sticky-inner {
  max-width: 780px;
  margin: 0 auto;
  padding: 9px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.sticky-info { display: flex; flex-direction: column; min-width: 0; }
.sticky-route {
  font-weight: 800;
  font-size: 0.9rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.sticky-next {
  font-size: 0.77rem;
  color: #34d399;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.sticky-swap {
  appearance: none;
  border: 1px solid #334155;
  background: var(--brand);
  color: #fff;
  font: inherit;
  font-weight: 800;
  font-size: 0.8rem;
  padding: 7px 12px;
  border-radius: 999px;
  cursor: pointer;
  white-space: nowrap;
}

/* Dark Cockpit Hero */
.topbar {
  background: radial-gradient(circle at 85% 15%, #1e293b 0%, var(--hero-bg) 70%);
  color: #fff;
  padding: 14px 14px 32px;
  border-bottom: 3px solid var(--brand);
}
.topbar-inner, .wrap {
  max-width: 780px;
  margin: 0 auto;
}
.brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 12px;
}
.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  color: #fff;
  font-weight: 800;
  font-size: 0.98rem;
  letter-spacing: -0.01em;
}
.brand-link:hover { text-decoration: none; opacity: 0.92; }
.brand-logo {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: #fff;
  padding: 2px;
  object-fit: contain;
}
.c1-badge {
  background: var(--brand);
  color: #fff;
  font-weight: 900;
  font-size: 0.78rem;
  padding: 3px 8px;
  border-radius: 6px;
  letter-spacing: 0.03em;
}
.top-actions {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.live-clock {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.82rem;
  font-weight: 700;
  color: #e2e8f0;
  background: rgba(255, 255, 255, 0.09);
  border: 1px solid rgba(255, 255, 255, 0.16);
  padding: 5px 9px;
  border-radius: 8px;
}
.icon-btn {
  appearance: none;
  border: 1px solid rgba(255, 255, 255, 0.22);
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  font-size: 1rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
.icon-btn:hover { background: rgba(255, 255, 255, 0.2); }

h1 {
  margin: 0;
  font-size: 1.45rem;
  font-weight: 900;
  line-height: 1.18;
  letter-spacing: -0.02em;
}
.subtitle {
  margin: 5px 0 0;
  font-size: 0.88rem;
  color: #cbd5e1;
}

.quick-nav {
  display: flex;
  gap: 7px;
  overflow-x: auto;
  padding: 12px 0 2px;
  scrollbar-width: none;
}
.quick-nav::-webkit-scrollbar { display: none; }
.qnav-link {
  color: #cbd5e1;
  background: rgba(255, 255, 255, 0.07);
  border: 1px solid rgba(255, 255, 255, 0.15);
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 700;
  white-space: nowrap;
  text-decoration: none;
}
.qnav-link:hover { background: rgba(255, 255, 255, 0.16); color: #fff; text-decoration: none; }
.qnav-link.active {
  background: var(--brand);
  color: #fff;
  border-color: var(--brand);
}

/* Main container overlapping hero */
.wrap {
  padding: 0 14px 52px;
  margin-top: -20px;
}

.panel {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 14px;
  margin-bottom: 14px;
}

/* Ticket / Route Selector */
.controls-grid { display: grid; gap: 11px; }
.route-bar {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  background: var(--surface-2);
  padding: 5px;
  border-radius: 12px;
  border: 1px solid var(--border);
}
.seg-btn {
  appearance: none;
  border: 0;
  background: transparent;
  color: var(--muted);
  font: inherit;
  font-weight: 800;
  font-size: 0.9rem;
  padding: 9px 10px;
  border-radius: 9px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.seg-btn.active {
  background: var(--text);
  color: var(--surface);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18);
}

.trip-box {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 10px;
  background: var(--surface-2);
  border: 1.5px solid var(--border);
  border-radius: 13px;
  padding: 10px 13px;
}
.endpoint { display: flex; flex-direction: column; min-width: 0; gap: 2px; }
.endpoint.end-right { text-align: right; align-items: flex-end; }
.ep-top {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.ep-role {
  font-size: 0.68rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
}
.ep-code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.68rem;
  font-weight: 800;
  padding: 1px 5px;
  border-radius: 4px;
  background: var(--brand-soft);
  color: var(--brand-text);
}
.ep-name {
  font-weight: 900;
  font-size: 1.02rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100%;
}
.swap-circle {
  appearance: none;
  width: 42px;
  height: 42px;
  border-radius: 12px;
  border: 1.5px solid var(--border-strong);
  background: var(--surface);
  color: var(--text);
  font-size: 1.15rem;
  font-weight: 900;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.08);
  transition: transform 0.18s ease, border-color 0.15s, background 0.15s;
}
.swap-circle:hover {
  border-color: var(--brand);
  background: var(--brand);
  color: #fff;
  transform: rotate(180deg);
}

.subcontrols {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: space-between;
}
.group-inline {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.field-label {
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
}
.chip-btn {
  appearance: none;
  border: 1.5px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font: inherit;
  font-size: 0.82rem;
  font-weight: 700;
  padding: 6px 11px;
  border-radius: 9px;
  cursor: pointer;
}
.chip-btn.active {
  background: var(--brand);
  border-color: var(--brand);
  color: #fff;
}
.gps-btn {
  border-style: dashed;
  border-color: var(--live-dark);
  color: var(--live-dark);
}
:root[data-theme="dark"] .gps-btn { color: #34d399; border-color: #34d399; }
.gps-status {
  font-size: 0.76rem;
  color: var(--live-dark);
  font-weight: 800;
}
:root[data-theme="dark"] .gps-status { color: #34d399; }
.date-input {
  border: 1.5px solid var(--border);
  border-radius: 9px;
  padding: 5px 9px;
  font: inherit;
  font-size: 0.82rem;
  font-weight: 700;
  background: var(--surface);
  color: var(--text);
}

/* Digital LED Departure Board */
.next-board {
  background: var(--board-bg);
  color: var(--board-text);
  border: 2px solid var(--board-border);
  border-radius: var(--radius);
  padding: 16px;
  margin-bottom: 14px;
  box-shadow: 0 10px 26px rgba(11, 17, 32, 0.18);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
}
.board-kicker {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 0.75rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #34d399;
}
.pulse-dot {
  width: 9px;
  height: 9px;
  border-radius: 999px;
  background: #10b981;
  box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
  animation: pulseLive 1.8s infinite;
}
@keyframes pulseLive {
  0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
  70% { box-shadow: 0 0 0 9px rgba(16, 185, 129, 0); }
  100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
}
.board-times {
  display: flex;
  align-items: baseline;
  gap: 11px;
  margin-top: 5px;
  flex-wrap: wrap;
}
.board-dep {
  font-size: 2.35rem;
  font-weight: 900;
  letter-spacing: -0.03em;
  line-height: 1;
  font-variant-numeric: tabular-nums;
  color: #ffffff;
}
.board-arrow {
  color: #34d399;
  font-weight: 900;
  font-size: 1.2rem;
}
.board-arr {
  font-size: 1.25rem;
  font-weight: 800;
  color: #e2e8f0;
  font-variant-numeric: tabular-nums;
}
.board-meta {
  font-size: 0.82rem;
  color: var(--board-muted);
  margin-top: 4px;
  font-weight: 600;
}
.board-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.board-countdown {
  background: var(--live);
  color: #042f2e;
  font-weight: 900;
  font-size: 0.95rem;
  padding: 10px 15px;
  border-radius: 11px;
  text-align: center;
  min-width: 134px;
  font-variant-numeric: tabular-nums;
}
.board-countdown.is-soon {
  background: var(--amber);
  color: #451a03;
}
.share-btn {
  appearance: none;
  border: 1px solid #334155;
  background: rgba(255, 255, 255, 0.08);
  color: #f8fafc;
  font: inherit;
  font-size: 0.83rem;
  font-weight: 700;
  padding: 10px 13px;
  border-radius: 11px;
  cursor: pointer;
}
.share-btn:hover { background: rgba(255, 255, 255, 0.16); }
.next-empty-btn {
  appearance: none;
  border: 0;
  background: var(--brand);
  color: #fff;
  font: inherit;
  font-weight: 800;
  font-size: 0.86rem;
  padding: 10px 15px;
  border-radius: 10px;
  cursor: pointer;
}

/* Schedule header & period tabs */
.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.list-title {
  font-size: 1rem;
  font-weight: 900;
  margin: 0;
}
.list-meta { font-size: 0.85rem; color: var(--muted); }
.past-toggle {
  appearance: none;
  border: 1.5px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font: inherit;
  font-size: 0.78rem;
  font-weight: 700;
  padding: 5px 11px;
  border-radius: 8px;
  cursor: pointer;
}

.period-bar {
  display: flex;
  gap: 6px;
  overflow-x: auto;
  padding-bottom: 12px;
  scrollbar-width: none;
}
.period-bar::-webkit-scrollbar { display: none; }
.period-btn {
  appearance: none;
  border: 1.5px solid var(--border);
  background: var(--surface-2);
  color: var(--muted);
  font: inherit;
  font-size: 0.79rem;
  font-weight: 700;
  padding: 6px 11px;
  border-radius: 9px;
  cursor: pointer;
  white-space: nowrap;
}
.period-btn.active {
  background: var(--text);
  color: var(--surface);
  border-color: var(--text);
}

/* High-contrast Timeline Train Rows */
.train-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.train-row {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 10px;
  padding: 11px 13px;
  border: 1.5px solid var(--border);
  border-left: 5px solid var(--border-strong);
  border-radius: 12px;
  background: var(--surface);
}
.train-row.is-next {
  border-color: var(--live);
  border-left-width: 6px;
  background: var(--live-soft);
}
.train-row.is-following {
  border-left-color: var(--next2);
}
.train-row.is-past {
  opacity: 0.48;
  background: var(--surface-2);
}
.train-row.is-hidden { display: none; }

.t-journey { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
.t-times {
  display: flex;
  align-items: center;
  gap: 9px;
  font-variant-numeric: tabular-nums;
}
.t-dep {
  font-size: 1.3rem;
  font-weight: 900;
  line-height: 1.05;
}
.t-rail {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  color: var(--muted);
  font-size: 0.75rem;
  font-weight: 700;
}
.t-rail-line {
  width: 30px;
  height: 2px;
  background: var(--border-strong);
  position: relative;
}
.train-row.is-next .t-rail-line { background: var(--live); }
.t-arr {
  font-size: 1.08rem;
  font-weight: 800;
  color: var(--text);
}
.t-sub {
  font-size: 0.78rem;
  color: var(--muted);
  font-weight: 600;
}
.t-right {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}
.t-badge {
  font-size: 0.73rem;
  font-weight: 800;
  padding: 4px 9px;
  border-radius: 8px;
  white-space: nowrap;
  letter-spacing: 0.02em;
}
.t-badge.next { background: var(--live); color: #042f2e; text-transform: uppercase; }
.t-badge.following { background: var(--next2-soft); color: var(--next2); }
.t-badge.dur { background: var(--surface-2); color: var(--text); border: 1px solid var(--border); }
.t-badge.plus1 { background: var(--brand-soft); color: var(--brand-text); margin-left: 4px; }

.train-row {
  display: block;
  padding: 0;
  overflow: hidden;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.t-main {
  appearance: none;
  border: 0;
  background: transparent;
  color: inherit;
  font: inherit;
  text-align: left;
  width: 100%;
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 10px;
  padding: 11px 13px;
  cursor: pointer;
}
.t-main:hover { background: rgba(148, 163, 184, 0.08); }
.t-exp-hint {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 0.74rem;
  font-weight: 800;
  color: var(--muted);
  margin-top: 2px;
}
.t-chev {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text);
  font-size: 0.78rem;
  transition: transform 0.2s ease, background 0.15s ease, color 0.15s ease;
}
.train-row.is-open .t-chev {
  transform: rotate(180deg);
  background: var(--brand);
  border-color: var(--brand);
  color: #fff;
}
.t-main > * { pointer-events: none; }
.t-sub { display: block; }
.t-drawer[hidden] { display: none !important; }
.t-drawer {
  border-top: 1px dashed var(--border);
  background: var(--surface-2);
  padding: 11px 14px 12px;
}
.stop-timeline {
  list-style: none;
  margin: 0;
  padding: 0;
}
.stop-item {
  display: grid;
  grid-template-columns: 48px 18px 1fr auto;
  align-items: center;
  gap: 8px;
  padding: 5px 0;
  position: relative;
  font-size: 0.84rem;
}
.stop-item:not(:last-child)::after {
  content: "";
  position: absolute;
  left: 56px;
  top: 19px;
  bottom: -7px;
  width: 2px;
  background: var(--border-strong);
}
.train-row.is-next .stop-item:not(:last-child)::after {
  background: var(--live);
}
.stop-time {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-weight: 800;
  font-size: 0.83rem;
  font-variant-numeric: tabular-nums;
  color: var(--text);
}
.stop-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  border: 2px solid var(--border-strong);
  background: var(--surface);
  justify-self: center;
  z-index: 1;
}
.stop-item.is-endpoint .stop-dot {
  width: 12px;
  height: 12px;
  border-color: var(--brand);
  background: var(--brand);
}
.train-row.is-next .stop-item.is-endpoint .stop-dot {
  border-color: var(--live);
  background: var(--live);
}
.stop-name {
  font-weight: 600;
  color: var(--muted);
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.stop-item.is-endpoint .stop-name {
  font-weight: 800;
  color: var(--text);
}
.stop-map {
  font-size: 0.74rem;
  font-weight: 700;
  color: var(--brand-text);
  padding: 2px 6px;
  border-radius: 6px;
  background: var(--surface);
  border: 1px solid var(--border);
  white-space: nowrap;
}
.stop-map:hover { text-decoration: none; border-color: var(--brand); }

.note-box {
  margin-top: 12px;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--surface-2);
  border-left: 4px solid var(--brand);
  font-size: 0.84rem;
  color: var(--muted);
  font-weight: 600;
}
.notice-banner {
  margin-bottom: 12px;
  padding: 10px 13px;
  border-radius: 11px;
  background: var(--warn-bg);
  border: 1.5px solid var(--warn-border);
  color: var(--warn-text);
  font-size: 0.84rem;
  font-weight: 700;
}

.section-title {
  margin: 0 0 11px;
  font-size: 1.04rem;
  font-weight: 900;
}
.route-links {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(168px, 1fr));
  gap: 8px;
}
.route-card {
  display: block;
  padding: 11px 13px;
  border: 1.5px solid var(--border);
  border-radius: 11px;
  background: var(--surface-2);
  color: var(--text);
  font-weight: 800;
  font-size: 0.88rem;
}
.route-card:hover { border-color: var(--brand); text-decoration: none; }
.route-card.current {
  border-color: var(--brand);
  background: var(--brand-soft);
  color: var(--brand-text);
}
.route-card small {
  display: block;
  font-weight: 600;
  font-size: 0.76rem;
  color: var(--muted);
  margin-top: 3px;
}

.stations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 8px;
}
.station-card {
  border: 1.5px solid var(--border);
  border-radius: 11px;
  padding: 11px 12px;
  font-size: 0.85rem;
  background: var(--surface-2);
}
.station-card strong { display: block; margin-bottom: 3px; font-weight: 800; }

.faq-item { border-top: 1px solid var(--border); padding: 11px 0; }
.faq-item:first-of-type { border-top: 0; padding-top: 0; }
.faq-item summary { font-weight: 800; cursor: pointer; font-size: 0.91rem; }
.faq-item p { margin: 6px 0 0; font-size: 0.86rem; color: var(--muted); }

.back-top {
  position: fixed;
  right: 16px;
  bottom: 18px;
  z-index: 90;
  width: 44px;
  height: 44px;
  border-radius: 12px;
  border: 1.5px solid rgba(255, 255, 255, 0.2);
  background: var(--hero-bg);
  color: #fff;
  font-size: 1.15rem;
  font-weight: 900;
  box-shadow: var(--shadow);
  cursor: pointer;
  opacity: 0;
  pointer-events: none;
  transform: translateY(10px);
  transition: opacity 0.2s, transform 0.2s;
}

.topbar-inner, .wrap, .sticky-inner {
  max-width: 920px !important;
}
.service-switch {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
  margin: 12px 0 14px;
  padding: 5px;
  border-radius: 14px;
  background: rgba(15, 23, 42, 0.72);
  border: 1px solid rgba(148, 163, 184, 0.22);
}
@media (max-width: 560px) {
  .service-switch {
    grid-template-columns: 1fr;
    gap: 6px;
  }
}
.svc-tab {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 9px 14px;
  border-radius: 10px;
  text-decoration: none;
  color: #cbd5e1;
  transition: background 0.15s, color 0.15s;
}
.svc-tab:hover {
  background: rgba(255, 255, 255, 0.07);
  color: #fff;
}
.svc-title {
  font-size: 0.93rem;
  font-weight: 800;
  letter-spacing: -0.01em;
}
.svc-sub {
  font-size: 0.75rem;
  opacity: 0.82;
}
.svc-tab.active-c1 {
  background: #e11d48;
  color: #fff;
  box-shadow: 0 4px 14px rgba(225, 29, 72, 0.35);
}
.svc-tab.active-av {
  background: #0284c7;
  color: #fff;
  box-shadow: 0 4px 14px rgba(2, 132, 199, 0.35);
}
.quick-nav {
  display: flex;
  flex-wrap: wrap !important;
  gap: 7px !important;
  overflow-x: visible !important;
  padding-bottom: 2px !important;
}
button.qnav-link {
  font-family: inherit;
  cursor: pointer;
}

.weather-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  gap: 10px !important;
}

.back-top.is-visible {
  opacity: 1;
  pointer-events: auto;
  transform: translateY(0);
}

footer {
  text-align: center;
  font-size: 0.8rem;
  color: var(--muted);
  padding: 6px 14px 36px;
  max-width: 780px;
  margin: 0 auto;
}
.footer-links {
  display: flex;
  justify-content: center;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

/* Weather 3-city module */
.weather-strip {
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  padding: 11px 12px 12px;
  margin-bottom: 14px;
}
.weather-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}
.weather-title {
  font-size: 0.76rem;
  font-weight: 900;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
}
.weather-updated {
  font-size: 0.72rem;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}
.weather-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}
.w-card {
  appearance: none;
  font: inherit;
  text-align: left;
  width: 100%;
  border: 1.5px solid var(--border);
  border-radius: 12px;
  background: var(--surface-2);
  color: var(--text);
  padding: 9px 10px;
  display: flex;
  flex-direction: column;
  gap: 3px;
  cursor: pointer;
  opacity: 0.76;
  transition: transform 0.15s ease, border-color 0.15s ease, opacity 0.15s ease, background 0.15s ease;
}
.w-card:hover { opacity: 1; transform: translateY(-1px); }
.w-card.is-origin {
  opacity: 1;
  border-color: var(--brand);
  background: var(--surface);
}
.w-card.is-dest {
  opacity: 1;
  border-color: var(--live);
  background: var(--live-soft);
}
.w-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 4px;
}
.w-city {
  font-weight: 900;
  font-size: 0.85rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.w-role {
  font-size: 0.64rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  padding: 2px 6px;
  border-radius: 999px;
  background: var(--border);
  color: var(--text);
  white-space: nowrap;
}
.w-card.is-origin .w-role { background: var(--brand); color: #fff; }
.w-card.is-dest .w-role { background: var(--live); color: #042f2e; }
.w-main {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-top: 1px;
}
.w-icon { font-size: 1.2rem; line-height: 1; }
.w-temp {
  font-size: 1.32rem;
  font-weight: 900;
  line-height: 1.05;
  font-variant-numeric: tabular-nums;
}
.w-desc {
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.w-sub {
  font-size: 0.71rem;
  font-weight: 600;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.w-alert {
  color: var(--brand-text);
  font-weight: 800;
}

@media (max-width: 560px) {
  .weather-grid { gap: 6px; }
  .w-card { padding: 8px 8px; }
  .w-city { font-size: 0.79rem; }
  .w-role { font-size: 0.58rem; padding: 1px 5px; }
  .w-temp { font-size: 1.16rem; }
}

@media (max-width: 520px) {
  h1 { font-size: 1.26rem; }
  .board-dep { font-size: 2.05rem; }
  .board-actions { width: 100%; }
  .board-countdown { flex: 1; }
  .ep-name { font-size: 0.92rem; }
}
"""

APP_JS = r"""
(() => {
  const TZ = "Europe/Madrid";
  const STORAGE_STATION = "c1_elche_station";
  const STORAGE_THEME = "c1_theme";
  const BASE_URL = "https://renfe.elchesemueve.com";

  const STATION_INFO = {
    "elx-parc": { name: "Elx Parc", code: "ELX-P", lat: 38.2717809, lon: -0.6952193 },
    "elx-carrus": { name: "Elx Carrús", code: "ELX-C", lat: 38.2689783, lon: -0.7063992 },
    alicante: { name: "Alacant Terminal", code: "ALC", lat: 38.3447127, lon: -0.4955241 },
    murcia: { name: "Murcia del Carmen", code: "MUR", lat: 37.9748243, lon: -1.1315080 },
  };

  const ROUTE_META = {
    "elche-alicante": {
      slug: "elche-alicante",
      corridor: "alicante",
      dir: "out",
      h1: "Tren Cercanías Elche a Alicante",
      subtitle: "Línea C-1 directa desde Elx Parc y Elx Carrús hasta Alacant Terminal",
      title: "Horarios Cercanías Elche - Alicante (C-1) | Elx Parc y Carrús hoy",
      note: "Dirección Alacant Terminal, los trenes salen de Elx Carrús 3 minutos antes que de Elx Parc.",
    },
    "alicante-elche": {
      slug: "alicante-elche",
      corridor: "alicante",
      dir: "in",
      h1: "Tren Cercanías Alicante a Elche",
      subtitle: "Línea C-1 directa desde Alacant Terminal hasta Elx Parc y Elx Carrús",
      title: "Horarios Cercanías Alicante - Elche (C-1) | Alacant Terminal hoy",
      note: "Desde Alacant Terminal, los trenes llegan primero a Elx Parc y 3 minutos después a Elx Carrús.",
    },
    "elche-murcia": {
      slug: "elche-murcia",
      corridor: "murcia",
      dir: "out",
      h1: "Tren Cercanías Elche a Murcia del Carmen",
      subtitle: "Línea C-1 directa desde Elx Parc y Elx Carrús hasta Murcia del Carmen",
      title: "Horarios Cercanías Elche - Murcia del Carmen (C-1) hoy",
      note: "Dirección Murcia del Carmen, los trenes salen de Elx Carrús 3 minutos después que de Elx Parc.",
    },
    "murcia-elche": {
      slug: "murcia-elche",
      corridor: "murcia",
      dir: "in",
      h1: "Tren Cercanías Murcia del Carmen a Elche",
      subtitle: "Línea C-1 directa desde Murcia del Carmen hasta Elx Carrús y Elx Parc",
      title: "Horarios Cercanías Murcia del Carmen - Elche (C-1) hoy",
      note: "Procedentes de Murcia del Carmen, los trenes paran primero en Elx Carrús y 3 minutos después en Elx Parc.",
    },
  };

  const root = document.getElementById("app-root");
  if (!root) return;

  const DATA_URL = root.dataset.jsonUrl || "/data/horarios_c1.json";
  const STORAGE_OFFLINE = "c1_offline_v1";
  const STATE = {
    corridor: root.dataset.corridor || "alicante",
    weather: null,
    dir: root.dataset.dir || "out",
    elcheStation: localStorage.getItem(STORAGE_STATION) || "elx-parc",
    dateIso: "",
    period: "all",
    arriveBy: "",
    showPast: false,
    data: null,
    alerts: [],
    alertsOpen: false,
    alertsDismissed: false,
    alertsUpdatedAt: "",
    isOffline: false,
    cachedAt: "",
    sharePayload: null,
    openTrains: new Set(),
  };

  if (STATE.elcheStation !== "elx-parc" && STATE.elcheStation !== "elx-carrus") {
    STATE.elcheStation = "elx-parc";
  }

  function madridNow() {
    const now = new Date();
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: TZ,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).formatToParts(now);
    const map = {};
    for (const p of parts) map[p.type] = p.value;
    const hStr = map.hour === "24" ? "00" : map.hour;
    return {
      dateIso: `${map.year}-${map.month}-${map.day}`,
      minutes: Number(hStr) * 60 + Number(map.minute),
      hm: `${hStr}:${map.minute}`,
    };
  }

  function updateClock() {
    const el = document.getElementById("live-clock");
    if (el) el.textContent = madridNow().hm;
  }

  function currentRouteKey() {
    if (STATE.corridor === "alicante") {
      return STATE.dir === "out" ? "elche-alicante" : "alicante-elche";
    }
    return STATE.dir === "out" ? "elche-murcia" : "murcia-elche";
  }

  function syncUrlAndHeadings(pushHistoryMode) {
    const rKey = currentRouteKey();
    const isHomeTarget = pushHistoryMode === "push-home";
    const meta = isHomeTarget
      ? {
          slug: "",
          h1: "Horarios Cercanías Renfe Elche",
          subtitle: "Línea C-1 en tiempo real · Elx Parc y Elx Carrús ↔ Alicante y Murcia",
          title: "Horarios Cercanías Renfe Elche (C-1) | Alicante y Murcia hoy",
          note: ROUTE_META[rKey].note,
        }
      : ROUTE_META[rKey];
    if (!meta) return;

    if (pushHistoryMode) {
      const targetPath = isHomeTarget ? "/" : `/${meta.slug}/`;
      if (window.location.pathname !== targetPath) {
        if (pushHistoryMode === "push" || isHomeTarget) {
          window.history.pushState({ corridor: STATE.corridor, dir: STATE.dir, home: isHomeTarget }, "", targetPath);
        } else {
          window.history.replaceState({ corridor: STATE.corridor, dir: STATE.dir, home: false }, "", targetPath);
        }
      }
      document.title = meta.title;
      const h1 = document.getElementById("page-h1");
      const sub = document.getElementById("page-subtitle");
      const canon = document.querySelector('link[rel="canonical"]');
      if (h1) h1.textContent = meta.h1;
      if (sub) sub.textContent = meta.subtitle;
      if (canon) canon.setAttribute("href", `${BASE_URL}${targetPath}`);
    }

    const noteEl = document.getElementById("route-note");
    if (noteEl) noteEl.textContent = meta.note;

    const activePath = window.location.pathname;
    document.querySelectorAll("[data-route-slug]").forEach((el) => {
      const slug = el.dataset.routeSlug;
      const isHome = slug === "" && activePath === "/";
      const isRoute = slug !== "" && (activePath === `/${slug}/` || (activePath !== "/" && slug === rKey));
      el.classList.toggle("active", isHome || isRoute);
      el.classList.toggle("current", slug === rKey);
    });
  }

  function effectiveTheme() {
    const explicit = document.documentElement.getAttribute("data-theme");
    if (explicit === "dark" || explicit === "light") return explicit;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function updateThemeBtn() {
    const btn = document.getElementById("theme-toggle");
    if (!btn) return;
    const isDark = effectiveTheme() === "dark";
    btn.innerHTML = isDark ? RENFE_UI_ICO.sun : RENFE_UI_ICO.moon;
    btn.setAttribute("aria-label", isDark ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
  }

  function addDays(iso, days) {
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d + days));
    return dt.toISOString().slice(0, 10);
  }

  function formatDateEs(iso) {
    const [y, m, d] = iso.split("-").map(Number);
    const dt = new Date(Date.UTC(y, m - 1, d, 12, 0, 0));
    return new Intl.DateTimeFormat("es-ES", {
      timeZone: "UTC",
      weekday: "long",
      day: "numeric",
      month: "long",
    }).format(dt);
  }

  function formatCountdown(diffMin) {
    if (diffMin <= 0) return "En andén / Saliendo";
    if (diffMin < 60) return `Sale en ${diffMin} min`;
    const h = Math.floor(diffMin / 60);
    const m = diffMin % 60;
    return m ? `En ${h} h ${m} min` : `En ${h} h`;
  }

  function normStr(s) {
    return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  }

  function parseLegacyQuery() {
    const q = new URLSearchParams(window.location.search);
    const orig = normStr(q.get("origen"));
    const dest = normStr(q.get("destino"));
    const fecha = (q.get("fecha") || "").trim();

    if (orig && dest && !orig.includes("{")) {
      const origElche = orig.includes("elx") || orig.includes("elche");
      const destElche = dest.includes("elx") || dest.includes("elche");
      if (orig.includes("carrus") || dest.includes("carrus")) STATE.elcheStation = "elx-carrus";
      else if (orig.includes("parc") || dest.includes("parc")) STATE.elcheStation = "elx-parc";

      if (origElche && (dest.includes("alicant") || dest.includes("alacant"))) {
        STATE.corridor = "alicante";
        STATE.dir = "out";
      } else if ((orig.includes("alicant") || orig.includes("alacant")) && destElche) {
        STATE.corridor = "alicante";
        STATE.dir = "in";
      } else if (origElche && dest.includes("murcia")) {
        STATE.corridor = "murcia";
        STATE.dir = "out";
      } else if (orig.includes("murcia") && destElche) {
        STATE.corridor = "murcia";
        STATE.dir = "in";
      }
    }
    if (/^\d{4}-\d{2}-\d{2}$/.test(fecha)) STATE.dateIso = fecha;
  }

  function currentPairKey() {
    const elche = STATE.elcheStation;
    const other = STATE.corridor;
    return STATE.dir === "out" ? `${elche}_${other}` : `${other}_${elche}`;
  }

  function showNotice(msg) {
    const box = document.getElementById("notice-box");
    if (!box) return;
    box.hidden = !msg;
    box.textContent = msg || "";
  }

  function getTrains(pairKey, dateIso) {
    const r = STATE.data.routes[pairKey];
    if (!r) return [];
    const pid = r.by_date[dateIso];
    return pid ? (r.patterns[pid] || []) : [];
  }

  function matchPeriod(depMin, period) {
    if (period === "morning") return depMin < 840;
    if (period === "afternoon") return depMin >= 840 && depMin < 1200;
    if (period === "night") return depMin >= 1200;
    return true;
  }

  function haversineKm(lat1, lon1, lat2, lon2) {
    const toRad = (deg) => (deg * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a =
      Math.sin(dLat / 2) ** 2 +
      Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return 2 * 6371 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  async function shareCurrentTrain(btn) {
    if (!STATE.sharePayload) return;
    const { title, text, url } = STATE.sharePayload;
    if (navigator.share) {
      try {
        await navigator.share({ title, text, url });
        return;
      } catch (_) {
        return;
      }
    }
    try {
      await navigator.clipboard.writeText(`${text}\n${url}`);
      const prev = btn.innerHTML;
      btn.innerHTML = RENFE_UI_ICO.check + " Copiado";
      setTimeout(() => { btn.innerHTML = prev; }, 1800);
    } catch (_) {
      window.prompt("Copia este horario:", `${text} ${url}`);
    }
  }

  function parseHmToMin(hm) {
    if (!hm || !/^\d{2}:\d{2}$/.test(hm)) return null;
    const [h, m] = hm.split(":").map(Number);
    return h * 60 + m;
  }

  function escHtml(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function buildCalInfo(title, dateIso, depHm, durMin, origName, destName, details, pageUrl) {
    const depM = parseHmToMin(depHm) || 0;
    const endTotal = depM + Math.max(5, durMin || 30);
    const endDateIso = endTotal >= 1440 ? addDays(dateIso, Math.floor(endTotal / 1440)) : dateIso;
    const endM = endTotal % 1440;
    const endHm = `${String(Math.floor(endM / 60)).padStart(2, "0")}:${String(endM % 60).padStart(2, "0")}`;
    const dtStart = `${dateIso.replace(/-/g, "")}T${depHm.replace(":", "")}00`;
    const dtEnd = `${endDateIso.replace(/-/g, "")}T${endHm.replace(":", "")}00`;
    const gcalUrl =
      `https://calendar.google.com/calendar/render?action=TEMPLATE` +
      `&text=${encodeURIComponent(title)}` +
      `&dates=${dtStart}/${dtEnd}&ctz=Europe%2FMadrid` +
      `&location=${encodeURIComponent(origName)}` +
      `&details=${encodeURIComponent(details + "\n" + pageUrl)}`;
    return { title, dtStart, dtEnd, origName, destName, details: `${details} (${pageUrl})`, gcalUrl };
  }

  function downloadIcs(cal) {
    const stamp = new Date().toISOString().replace(/[-:]/g, "").slice(0, 15) + "Z";
    const clean = (v) => String(v || "").replace(/[\r\n]+/g, " ");
    const ics = [
      "BEGIN:VCALENDAR",
      "VERSION:2.0",
      "PRODID:-//Renfe Elche//renfe.elchesemueve.com//ES",
      "BEGIN:VEVENT",
      `UID:${cal.dtStart}-${Math.random().toString(36).slice(2, 8)}@renfe.elchesemueve.com`,
      `DTSTAMP:${stamp}`,
      `DTSTART;TZID=Europe/Madrid:${cal.dtStart}`,
      `DTEND;TZID=Europe/Madrid:${cal.dtEnd}`,
      `SUMMARY:${clean(cal.title)}`,
      `LOCATION:${clean(cal.origName)}`,
      `DESCRIPTION:${clean(cal.details)}`,
      "END:VEVENT",
      "END:VCALENDAR",
    ].join("\r\n");
    const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `tren-c1-${cal.dtStart.slice(0, 8)}-${cal.dtStart.slice(9, 13)}.ics`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  const C1_ZONES_TARIFF = {
    "1": { label: "1 Zona", single: "1,80 €", round: "3,60 €", bono10: "11,90 €" },
    "2": { label: "2 Zonas", single: "2,00 €", round: "4,00 €", bono10: "13,70 €" },
    "3": { label: "3 Zonas", single: "2,70 €", round: "5,40 €", bono10: "18,40 €" },
    "4": { label: "4 Zonas", single: "3,70 €", round: "7,40 €", bono10: "24,90 €" },
    "5": { label: "5 Zonas", single: "4,20 €", round: "8,40 €", bono10: "28,85 €" },
    "6": { label: "6 Zonas", single: "5,75 €", round: "11,50 €", bono10: "38,30 €" },
    "7": { label: "7 Zonas", single: "7,95 €", round: "15,90 €", bono10: "56,35 €" },
  };
  let fareManualOverride = false;

  function applyFareSelection() {
    const sel = document.getElementById("fare-dest-select");
    if (!sel) return;
    const opt = sel.options[sel.selectedIndex];
    const zk = (opt && opt.dataset.zk) || "3";
    const travel = (opt && opt.dataset.travel) || "~33 min";
    const info = C1_ZONES_TARIFF[zk] || C1_ZONES_TARIFF["3"];
    const zEl = document.getElementById("fare-res-zone");
    const sEl = document.getElementById("fare-res-single");
    const rEl = document.getElementById("fare-res-round");
    const bEl = document.getElementById("fare-res-bono");
    const tEl = document.getElementById("fare-res-time");
    if (zEl) zEl.textContent = info.label;
    if (sEl) sEl.textContent = info.single;
    if (rEl) rEl.textContent = info.round;
    if (bEl) bEl.textContent = info.bono10;
    if (tEl) tEl.innerHTML = `${RENFE_UI_ICO.clock} ${travel}`;
    document.querySelectorAll("[data-zone-row]").forEach((tr) => {
      tr.classList.toggle("is-active-zone", tr.dataset.zoneRow === zk);
    });
  }

  function syncFaresUI() {
    const sel = document.getElementById("fare-dest-select");
    if (!sel) return;
    if (!fareManualOverride) {
      sel.value = STATE.corridor === "murcia" ? "murcia" : "alicante";
    }
    applyFareSelection();
  }

  function bindFaresEvents() {
    const sel = document.getElementById("fare-dest-select");
    if (sel) {
      sel.addEventListener("change", () => {
        fareManualOverride = true;
        applyFareSelection();
      });
    }
    fetch("/data/tarifas_c1.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d && d.zones) {
          Object.assign(C1_ZONES_TARIFF, d.zones);
          applyFareSelection();
        }
      })
      .catch(() => {});
  }
  function renderAlertsBanner() {
    const box = document.getElementById("alerts-box");
    const btn = document.getElementById("alerts-toggle-btn");
    const txt = document.getElementById("alerts-btn-txt");
    const e = (v) => String(v || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const relevant = STATE.alerts.filter((a) => a.scope === "all" || a.scope === "c1");

    if (btn) {
      btn.classList.toggle("has-alerts", relevant.length > 0);
      btn.setAttribute("aria-expanded", STATE.alertsOpen ? "true" : "false");
    }
    if (txt) {
      txt.textContent = relevant.length > 0 ? `Avisos (${relevant.length})` : "Avisos";
    }
    if (!box) return;

    const rows = [];
    if (STATE.isOffline) {
      const when = STATE.cachedAt ? ` (${STATE.cachedAt.slice(0, 16).replace("T", " ")})` : "";
      rows.push(`<div class="alert-item is-offline">${RENFE_UI_ICO.wifi_off}<div class="alert-body"><span class="alert-src">Sin conexión</span>Mostrando horarios guardados en tu dispositivo${e(when)}.</div></div>`);
    }

    if (STATE.alertsOpen) {
      if (relevant.length > 0) {
        relevant.forEach((a) => {
          const cls = a.level === "info" ? "alert-item is-info" : "alert-item";
          rows.push(`<div class="${cls}">${RENFE_UI_ICO.alert}<div class="alert-body"><span class="alert-src">${e(a.source || "Aviso")}</span>${e(a.text)}</div></div>`);
        });
      } else {
        const hm = STATE.alertsUpdatedAt ? STATE.alertsUpdatedAt.slice(11, 16) : "--:--";
        rows.push(`<div class="alert-item is-info">${RENFE_UI_ICO.bell}<div class="alert-body"><span class="alert-src">Adif · Renfe</span>Servicio operando con normalidad en Cercanías C-1 (Elche, Alicante y Murcia) · Comprobado a las ${e(hm)}.<div class="alert-links"><a href="https://www.renfe.com/es/es/grupo-renfe/comunicacion/renfe-al-dia/avisos" target="_blank" rel="noopener">Avisos oficiales Renfe</a><a href="https://x.com/InfoAdif" target="_blank" rel="noopener">Estado red @InfoAdif</a></div></div></div>`);
      }
    }

    const showPanel = rows.length > 0;
    root.classList.toggle("has-alerts-panel", showPanel);
    if (!showPanel) {
      box.innerHTML = "";
      box.hidden = true;
      return;
    }

    const calmCls = relevant.length === 0 && !STATE.isOffline ? " is-calm" : "";
    const headTitle = relevant.length > 0 ? `Avisos ferroviarios activos (${relevant.length})` : "Estado del servicio Adif · Renfe";
    const closeBtn = STATE.alertsOpen
      ? `<button type="button" class="alerts-close-btn" data-close-alerts="1" aria-label="Cerrar panel de avisos">${RENFE_UI_ICO.close} Cerrar</button>`
      : "";

    box.innerHTML = `<div class="alerts-panel-card${calmCls}"><div class="alerts-panel-head"><span class="alerts-panel-title">${RENFE_UI_ICO.bell} ${headTitle}</span>${closeBtn}</div>${rows.join("")}</div>`;
    box.hidden = false;
  }
  function renderWeather() {
    const grid = document.getElementById("weather-grid");
    const upd = document.getElementById("weather-updated");
    const titleEl = document.getElementById("weather-title");
    const wrap = document.getElementById("weather-strip");
    if (!grid || !wrap) return;
    if (!STATE.weather || !STATE.weather.cities) return;

    const origCity = STATE.dir === "out" ? "elche" : STATE.corridor;
    const destCity = STATE.dir === "out" ? STATE.corridor : "elche";
    const cOrig = STATE.weather.cities[origCity];
    const cDest = STATE.weather.cities[destCity];
    if (!cOrig || !cDest) return;

    wrap.hidden = false;
    if (titleEl) {
      titleEl.textContent = `Tiempo en tu trayecto · ${cOrig.name} → ${cDest.name}`;
    }
    if (upd && STATE.weather.updated_at) {
      upd.textContent = `Act. ${STATE.weather.updated_at.slice(11, 16)}`;
    }

    const pair = [
      { key: origCity, c: cOrig, cls: "w-card is-origin", role: "Salida" },
      { key: destCity, c: cDest, cls: "w-card is-dest", role: "Llegada" },
    ];

    grid.innerHTML = pair
      .map(({ c, cls, role }) => {
        let extra = `${c.tmax}° / ${c.tmin}°`;
        if (c.rain >= 35) {
          extra += ` · <span class="w-alert">☔ ${c.rain}%</span>`;
        } else if (c.wind >= 32) {
          extra += ` · 💨 ${c.wind} km/h`;
        }
        return `
          <div class="${cls}">
            <div class="w-top">
              <span class="w-city">${c.name}</span>
              <span class="w-role">${role}</span>
            </div>
            <div class="w-main">
              <span class="w-icon" aria-hidden="true">${c.icon}</span>
              <span class="w-temp">${c.temp}°</span>
            </div>
            <div class="w-desc">${c.desc}</div>
            <div class="w-sub">${extra}</div>
          </div>
        `;
      })
      .join("");
  }

  function render(historyMode) {
    updateClock();
    if (!STATE.data) return;
    syncUrlAndHeadings(historyMode);

    const now = madridNow();
    const tomorrowIso = addDays(now.dateIso, 1);
    const meta = STATE.data.meta;

    if (!STATE.dateIso) STATE.dateIso = now.dateIso;

    let notice = "";
    if (STATE.dateIso < meta.valid_from || STATE.dateIso > meta.valid_to) {
      notice = `La fecha solicitada (${STATE.dateIso}) está fuera del calendario GTFS publicado (${meta.valid_from} a ${meta.valid_to}). Mostrando hoy.`;
      STATE.dateIso = now.dateIso >= meta.valid_from && now.dateIso <= meta.valid_to ? now.dateIso : meta.valid_from;
    }
    showNotice(notice);

    document.querySelectorAll("[data-corridor-btn]").forEach((b) => {
      b.classList.toggle("active", b.dataset.corridorBtn === STATE.corridor);
    });
    document.querySelectorAll("[data-station-btn]").forEach((b) => {
      b.classList.toggle("active", b.dataset.stationBtn === STATE.elcheStation);
    });
    document.querySelectorAll("[data-day-btn]").forEach((b) => {
      const target = b.dataset.dayBtn === "today" ? now.dateIso : tomorrowIso;
      b.classList.toggle("active", STATE.dateIso === target);
    });

    const dateInput = document.getElementById("date-picker");
    if (dateInput) {
      dateInput.min = meta.valid_from;
      dateInput.max = meta.valid_to;
      dateInput.value = STATE.dateIso;
    }

    const origSlug = STATE.dir === "out" ? STATE.elcheStation : STATE.corridor;
    const destSlug = STATE.dir === "out" ? STATE.corridor : STATE.elcheStation;
    const origObj = STATION_INFO[origSlug];
    const destObj = STATION_INFO[destSlug];

    const origEl = document.getElementById("dir-origin");
    const destEl = document.getElementById("dir-dest");
    const origCode = document.getElementById("code-origin");
    const destCode = document.getElementById("code-dest");
    if (origEl) origEl.textContent = origObj.name;
    if (destEl) destEl.textContent = destObj.name;
    if (origCode) origCode.textContent = origObj.code;
    if (destCode) destCode.textContent = destObj.code;

    const stickyRoute = document.getElementById("sticky-route");
    if (stickyRoute) stickyRoute.textContent = `${origObj.name} → ${destObj.name}`;
    renderWeather();

    const pairKey = currentPairKey();
    const trains = getTrains(pairKey, STATE.dateIso);
    const isToday = STATE.dateIso === now.dateIso;

    // Actualizar contadores de franjas
    const counts = {
      all: trains.length,
      morning: trains.filter((t) => matchPeriod(t.dep_min, "morning")).length,
      afternoon: trains.filter((t) => matchPeriod(t.dep_min, "afternoon")).length,
      night: trains.filter((t) => matchPeriod(t.dep_min, "night")).length,
    };
    const labels = {
      all: `Todos (${counts.all})`,
      morning: `Mañana (${counts.morning})`,
      afternoon: `Tarde (${counts.afternoon})`,
      night: `Noche (${counts.night})`,
    };
    document.querySelectorAll("[data-period-btn]").forEach((b) => {
      const k = b.dataset.periodBtn;
      b.textContent = labels[k] || b.textContent;
      b.classList.toggle("active", k === STATE.period);
    });

    const arriveInput = document.getElementById("arrive-by-input");
    const arriveClear = document.getElementById("arrive-clear");
    if (arriveInput && arriveInput.value !== STATE.arriveBy) arriveInput.value = STATE.arriveBy;
    if (arriveClear) arriveClear.hidden = !STATE.arriveBy;
    document.querySelectorAll("[data-arrive-preset]").forEach((b) => {
      b.classList.toggle("active", b.dataset.arrivePreset === STATE.arriveBy);
    });

    const arriveByMin = parseHmToMin(STATE.arriveBy);
    let recIdx = -1;
    if (arriveByMin !== null) {
      let fallbackIdx = -1;
      for (let i = 0; i < trains.length; i++) {
        if (isToday && trains[i].dep_min < now.minutes) continue;
        const arrM = trains[i].dep_min + trains[i].dur;
        if (arrM <= arriveByMin) {
          fallbackIdx = i;
          if (arrM <= arriveByMin - 10) recIdx = i;
        }
      }
      if (recIdx === -1) recIdx = fallbackIdx;
    }

    let nextIdx = -1;
    let pastCount = 0;
    if (isToday) {
      for (let i = 0; i < trains.length; i++) {
        if (trains[i].dep_min >= now.minutes) {
          nextIdx = i;
          break;
        }
        pastCount++;
      }
    }

    const stickyNext = document.getElementById("sticky-next");
    const nextBox = document.getElementById("next-train-box");
    const shareUrl = `${BASE_URL}/${currentRouteKey()}/`;

    if (nextBox) {
      if (arriveByMin !== null && recIdx !== -1) {
        const t = trains[recIdx];
        const margin = arriveByMin - (t.dep_min + t.dur);
        const stopsTxt = t.stops === 0 ? "Directo" : `${t.stops} parada${t.stops > 1 ? "s" : ""}`;
        const cal = buildCalInfo(
          `Tren C-1 ${origObj.name} → ${destObj.name}`,
          STATE.dateIso,
          t.dep,
          t.dur,
          origObj.name,
          destObj.name,
          `Cercanías C-1 · Salida ${t.dep} (${origObj.name}) → Llegada ${t.arr} (${destObj.name}). Meta: llegar antes de las ${STATE.arriveBy}.`,
          shareUrl
        );
        if (stickyNext) stickyNext.textContent = `Ideal ${t.dep} → ${t.arr} (+${margin}m)`;
        STATE.sharePayload = {
          title: `Cercanías C-1: ${origObj.name} → ${destObj.name}`,
          text: `Tren recomendado para llegar antes de las ${STATE.arriveBy}: sale ${t.dep} de ${origObj.name} y llega ${t.arr} a ${destObj.name} (+${margin} min de margen).`,
          url: shareUrl,
        };
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker"><span class="pulse-dot"></span>Tren ideal para llegar antes de las ${escHtml(STATE.arriveBy)}</div>
            <div class="board-times">
              <span class="board-dep">${t.dep}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${t.arr}</span>
            </div>
            <div class="board-meta">Margen +${margin} min · Duración ${t.dur} min · ${stopsTxt}</div>
          </div>
          <div class="board-actions">
            <div class="board-countdown">+${margin} min margen</div>
            <div class="board-btn-row">
              <button type="button" class="share-btn" id="share-train-btn">${RENFE_UI_ICO.share} Compartir</button>
              <a class="share-btn cal-link-btn" href="${cal.gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Calendario</a>
            </div>
          </div>
        `;
      } else if (arriveByMin !== null && recIdx === -1) {
        if (stickyNext) stickyNext.textContent = `Sin tren antes de ${STATE.arriveBy}`;
        STATE.sharePayload = null;
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker">Sin combinación para llegar antes de las ${escHtml(STATE.arriveBy)}</div>
            <div class="board-meta">Prueba ampliando la hora límite o consultando las salidas del día siguiente.</div>
          </div>
        `;
      } else if (isToday && nextIdx !== -1) {
        const t = trains[nextIdx];
        const diff = t.dep_min - now.minutes;
        const cdText = formatCountdown(diff);
        const soonCls = diff <= 10 ? " is-soon" : "";
        const stopsTxt = t.stops === 0 ? "Directo" : `${t.stops} parada${t.stops > 1 ? "s" : ""}`;
        const cal = buildCalInfo(
          `Tren C-1 ${origObj.name} → ${destObj.name}`,
          STATE.dateIso,
          t.dep,
          t.dur,
          origObj.name,
          destObj.name,
          `Cercanías Línea C-1 · Salida ${t.dep} (${origObj.name}) → Llegada ${t.arr} (${destObj.name}).`,
          shareUrl
        );
        if (stickyNext) stickyNext.textContent = `Próximo ${t.dep} · ${cdText}`;
        STATE.sharePayload = {
          title: `Cercanías C-1: ${origObj.name} → ${destObj.name}`,
          text: `Cercanías C-1 hoy: sale ${t.dep} de ${origObj.name} y llega ${t.arr} a ${destObj.name} (${t.dur} min).`,
          url: shareUrl,
        };
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker"><span class="pulse-dot"></span>Próxima salida · ${origObj.name} → ${destObj.name}</div>
            <div class="board-times">
              <span class="board-dep">${t.dep}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${t.arr}</span>
            </div>
            <div class="board-meta">Duración ${t.dur} min · ${stopsTxt} · Línea C-1</div>
          </div>
          <div class="board-actions">
            <div class="board-countdown${soonCls}">${cdText}</div>
            <div class="board-btn-row">
              <button type="button" class="share-btn" id="share-train-btn" aria-label="Compartir horario">${RENFE_UI_ICO.share} Compartir</button>
              <a class="share-btn cal-link-btn" href="${cal.gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Calendario</a>
            </div>
          </div>
        `;
      } else if (isToday && trains.length > 0) {
        const tomTrains = getTrains(pairKey, tomorrowIso);
        const firstTom = tomTrains.length ? `Primer tren mañana a las <strong>${tomTrains[0].dep}</strong> desde ${origObj.name}.` : "";
        if (stickyNext) stickyNext.textContent = "Servicio de hoy finalizado";
        STATE.sharePayload = null;
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker">Servicio de hoy finalizado</div>
            <div class="board-meta">${firstTom}</div>
          </div>
          <button type="button" class="next-empty-btn" id="jump-tomorrow">Ver salidas de mañana →</button>
        `;
        const btn = document.getElementById("jump-tomorrow");
        if (btn) {
          btn.addEventListener("click", () => {
            STATE.dateIso = tomorrowIso;
            STATE.showPast = false;
            render();
          });
        }
      } else if (trains.length > 0) {
        const t0 = trains[0];
        const dayStr = formatDateEs(STATE.dateIso);
        const cal0 = buildCalInfo(
          `Tren C-1 ${origObj.name} → ${destObj.name}`,
          STATE.dateIso,
          t0.dep,
          t0.dur,
          origObj.name,
          destObj.name,
          `Cercanías Línea C-1 (${dayStr}) · Salida ${t0.dep} → Llegada ${t0.arr}.`,
          shareUrl
        );
        if (stickyNext) stickyNext.textContent = `${dayStr} · 1.º ${t0.dep}`;
        STATE.sharePayload = {
          title: `Cercanías C-1: ${origObj.name} → ${destObj.name}`,
          text: `Cercanías C-1 (${dayStr}): primer tren ${t0.dep} desde ${origObj.name} → ${destObj.name} (${trains.length} salidas).`,
          url: shareUrl,
        };
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker">Primer tren · ${dayStr}</div>
            <div class="board-times">
              <span class="board-dep">${t0.dep}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${t0.arr}</span>
            </div>
            <div class="board-meta">Última salida a las ${trains[trains.length - 1].dep} · ${trains.length} trenes programados</div>
          </div>
          <div class="board-actions">
            <div class="board-countdown">${trains.length} salidas</div>
            <div class="board-btn-row">
              <button type="button" class="share-btn" id="share-train-btn">${RENFE_UI_ICO.share} Compartir</button>
              <a class="share-btn cal-link-btn" href="${cal0.gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Calendario</a>
            </div>
          </div>
        `;
      } else {
        if (stickyNext) stickyNext.textContent = "Sin servicios";
        STATE.sharePayload = null;
        nextBox.innerHTML = `<div><div class="board-kicker">Sin servicios programados</div><div class="board-meta">No constan trenes para esta fecha en el GTFS.</div></div>`;
      }

      const shareBtn = document.getElementById("share-train-btn");
      if (shareBtn) shareBtn.addEventListener("click", () => shareCurrentTrain(shareBtn));
    }

    const visibleIndices = [];
    for (let i = 0; i < trains.length; i++) {
      const t = trains[i];
      if (arriveByMin !== null) {
        if (t.dep_min + t.dur <= arriveByMin) visibleIndices.push(i);
      } else if (matchPeriod(t.dep_min, STATE.period)) {
        visibleIndices.push(i);
      }
    }

    const filteredCount = visibleIndices.length;
    const titleEl = document.getElementById("list-title");
    if (titleEl) {
      const labelDay = STATE.dateIso === now.dateIso ? "Salidas de hoy" : STATE.dateIso === tomorrowIso ? "Salidas de mañana" : formatDateEs(STATE.dateIso);
      const suffix = arriveByMin !== null ? ` (llegada ≤ ${STATE.arriveBy})` : "";
      titleEl.innerHTML = `${RENFE_UI_ICO.clock} <span>${escHtml(labelDay)}${escHtml(suffix)} · ${filteredCount} tren${filteredCount === 1 ? "" : "es"}</span>`;
    }

    const togglePast = document.getElementById("toggle-past");
    if (togglePast) {
      if (isToday && arriveByMin === null && STATE.period === "all" && pastCount > 0 && nextIdx !== -1) {
        togglePast.hidden = false;
        togglePast.textContent = STATE.showPast ? "Ocultar pasados" : `Mostrar ${pastCount} anteriores`;
      } else {
        togglePast.hidden = true;
      }
    }

    const listEl = document.getElementById("schedule-list");
    if (listEl) {
      if (!trains.length || filteredCount === 0) {
        listEl.innerHTML = arriveByMin !== null
          ? `<p class="list-meta">Ningún tren llega antes de las <strong>${escHtml(STATE.arriveBy)}</strong> en esta fecha.</p>`
          : `<p class="list-meta">No hay salidas programadas en esta franja horaria.</p>`;
      } else {
        const visibleSet = new Set(visibleIndices);
        listEl.innerHTML = trains
          .map((t, idx) => {
            if (!visibleSet.has(idx)) return "";
            const isPast = isToday && t.dep_min < now.minutes;
            const isRec = arriveByMin !== null && idx === recIdx;
            const isNext = arriveByMin === null && isToday && idx === nextIdx;
            const isFollowing = arriveByMin === null && isToday && nextIdx !== -1 && idx === nextIdx + 1;
            const hidePast = isPast && arriveByMin === null && STATE.period === "all" && !STATE.showPast && nextIdx !== -1;

            const cls = [
              "train-row",
              isRec ? "is-recommended" : "",
              isNext ? "is-next" : "",
              isFollowing ? "is-following" : "",
              isPast ? "is-past" : "",
              hidePast ? "is-hidden" : "",
            ].filter(Boolean).join(" ");

            const trainKey = `${pairKey}|${STATE.dateIso}|${t.dep}`;
            const isOpen = STATE.openTrains.has(trainKey);
            const rowCls = isOpen ? `${cls} is-open` : cls;
            const stopsTxt = t.stops === 0 ? "Directo" : `${t.stops} parada${t.stops > 1 ? "s" : ""}`;
            const plus1 = t.next_day ? `<span class="t-badge plus1">+1d</span>` : "";
            let badge = `<span class="t-badge dur">${t.dur} min</span>`;
            if (isRec) {
              const mrg = arriveByMin - (t.dep_min + t.dur);
              badge = `<span class="t-badge rec">Ideal · +${mrg}m</span>`;
            } else if (isNext) badge = `<span class="t-badge next">Próximo</span>`;
            else if (isFollowing) badge = `<span class="t-badge following">Siguiente</span>`;

            const rowCal = buildCalInfo(
              `Tren C-1 ${origObj.name} → ${destObj.name}`,
              STATE.dateIso,
              t.dep,
              t.dur,
              origObj.name,
              destObj.name,
              `Cercanías Línea C-1 · Salida ${t.dep} (${origObj.name}) → Llegada ${t.arr} (${destObj.name}).`,
              shareUrl
            );
            const icsJson = escHtml(JSON.stringify(rowCal));

            const allStops = meta.all_stops || {};
            const pathArr = Array.isArray(t.path) ? t.path : [];
            const stopsHtml = pathArr
              .map(([sid, hm], sIdx) => {
                const st = allStops[sid] || { name: sid };
                const isEnd = sIdx === 0 || sIdx === pathArr.length - 1;
                const sName = escHtml(st.name || sid);
                const mapLink =
                  st.lat && st.lon
                    ? `<a class="stop-map" href="https://www.google.com/maps/search/?api=1&query=${st.lat},${st.lon}" target="_blank" rel="noopener" title="Ver estación en Maps">${RENFE_UI_ICO.pin} Maps</a>`
                    : "";
                return `<li class="stop-item${isEnd ? " is-endpoint" : ""}">
                  <span class="stop-time">${hm}</span>
                  <span class="stop-dot" aria-hidden="true"></span>
                  <span class="stop-name">${sName}</span>
                  ${mapLink}
                </li>`;
              })
              .join("");

            return `
              <div class="${rowCls}">
                <button type="button" class="t-main" data-train-key="${trainKey}" aria-expanded="${isOpen ? "true" : "false"}">
                  <div class="t-journey">
                    <div class="t-times">
                      <span class="t-dep">${t.dep}</span>
                      <span class="t-rail" aria-hidden="true"><span class="t-rail-line"></span>▸</span>
                      <span class="t-arr">${t.arr}</span>
                      ${plus1}
                    </div>
                    <div class="t-sub">${t.dur} min · ${stopsTxt} · ${origObj.code} → ${destObj.code}</div>
                  </div>
                  <div class="t-right">
                    ${badge}
                    <span class="t-exp-hint"><span>Recorrido</span><span class="t-chev" aria-hidden="true">${RENFE_UI_ICO.chevron}</span></span>
                  </div>
                </button>
                <div class="t-drawer"${isOpen ? "" : " hidden"}>
                  <ol class="stop-timeline">${stopsHtml}</ol>
                  <div class="drawer-actions">
                    <a class="drawer-act-btn" href="${rowCal.gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Google Calendar</a>
                    <button type="button" class="drawer-act-btn" data-ics-payload="${icsJson}">${RENFE_UI_ICO.calendar} Archivo .ics (Apple/Outlook)</button>
                  </div>
                </div>
              </div>
            `;
          })
          .join("");
      }
    }
    renderAlertsBanner();
    syncFaresUI();
  }

  function handleSwap() {
    STATE.dir = STATE.dir === "out" ? "in" : "out";
    STATE.showPast = false;
    STATE.openTrains.clear();
    render("replace");
  }

  function detectNearestStation() {
    const statusEl = document.getElementById("gps-status");
    if (!navigator.geolocation) {
      if (statusEl) statusEl.textContent = "GPS no disponible";
      return;
    }
    if (statusEl) statusEl.textContent = "Localizando…";
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const { latitude, longitude } = pos.coords;
        const dParc = haversineKm(latitude, longitude, STATION_INFO["elx-parc"].lat, STATION_INFO["elx-parc"].lon);
        const dCarrus = haversineKm(latitude, longitude, STATION_INFO["elx-carrus"].lat, STATION_INFO["elx-carrus"].lon);
        const best = dParc <= dCarrus ? "elx-parc" : "elx-carrus";
        const distKm = Math.min(dParc, dCarrus);
        const distStr = distKm < 1 ? `${Math.round(distKm * 1000)} m` : `${distKm.toFixed(1).replace(".", ",")} km`;
        STATE.elcheStation = best;
        localStorage.setItem(STORAGE_STATION, best);
        if (statusEl) statusEl.textContent = `${STATION_INFO[best].name} (${distStr})`;
        render();
      },
      () => {
        if (statusEl) statusEl.textContent = "GPS sin permiso";
      },
      { enableHighAccuracy: false, timeout: 7000, maximumAge: 120000 }
    );
  }

  function bindEvents() {
    const scheduleList = document.getElementById("schedule-list");
    if (scheduleList) {
      scheduleList.addEventListener("click", (e) => {
        const target = e.target instanceof Element ? e.target : e.target && e.target.parentElement;
        if (!target || target.closest("a")) return;
        const icsBtn = target.closest("[data-ics-payload]");
        if (icsBtn) {
          try { downloadIcs(JSON.parse(icsBtn.dataset.icsPayload)); } catch (_) {}
          return;
        }
        const btn = target.closest("[data-train-key]");
        if (!btn) return;
        const key = btn.dataset.trainKey || "";
        const row = btn.closest(".train-row");
        const drawer = row ? row.querySelector(".t-drawer") : null;
        if (!drawer) return;
        const openNow = drawer.hasAttribute("hidden");
        if (openNow) STATE.openTrains.add(key);
        else STATE.openTrains.delete(key);
        btn.setAttribute("aria-expanded", openNow ? "true" : "false");
        if (row) row.classList.toggle("is-open", openNow);
        if (openNow) drawer.removeAttribute("hidden");
        else drawer.setAttribute("hidden", "");
      });
    }

    const weatherGrid = document.getElementById("weather-grid");
    if (weatherGrid) {
      weatherGrid.addEventListener("click", (e) => {
        const card = e.target.closest("[data-weather-city]");
        if (!card) return;
        const city = card.dataset.weatherCity;
        if ((city === "alicante" || city === "murcia") && STATE.corridor !== city) {
          STATE.corridor = city;
          STATE.showPast = false;
          render("replace");
        }
      });
    }

    document.querySelectorAll("[data-corridor-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.corridor = btn.dataset.corridorBtn;
        fareManualOverride = false;
        STATE.showPast = false;
        STATE.openTrains.clear();
        render("replace");
      });
    });

    const swapBtn = document.getElementById("swap-dir");
    if (swapBtn) swapBtn.addEventListener("click", handleSwap);
    const stickySwap = document.getElementById("sticky-swap");
    if (stickySwap) stickySwap.addEventListener("click", handleSwap);

    document.querySelectorAll("[data-route-nav]").forEach((link) => {
      link.addEventListener("click", (e) => {
        const slug = link.dataset.routeSlug ?? "";
        if (slug !== "" && !ROUTE_META[slug]) return;
        e.preventDefault();
        const targetMeta = slug === "" ? { corridor: "alicante", dir: "out" } : ROUTE_META[slug];
        STATE.corridor = targetMeta.corridor;
        fareManualOverride = false;
        STATE.dir = targetMeta.dir;
        STATE.showPast = false;
        STATE.openTrains.clear();
        render(slug === "" ? "push-home" : "push");
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    window.addEventListener("popstate", (e) => {
      if (e.state && e.state.corridor && e.state.dir) {
        STATE.corridor = e.state.corridor;
        STATE.dir = e.state.dir;
      } else {
        const clean = window.location.pathname.replace(/^\/|\/$/g, "");
        if (ROUTE_META[clean]) {
          STATE.corridor = ROUTE_META[clean].corridor;
          STATE.dir = ROUTE_META[clean].dir;
        }
      }
      render();
    });

    document.querySelectorAll("[data-station-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.elcheStation = btn.dataset.stationBtn;
        localStorage.setItem(STORAGE_STATION, STATE.elcheStation);
        render();
      });
    });

    const gpsBtn = document.getElementById("gps-btn");
    if (gpsBtn) gpsBtn.addEventListener("click", detectNearestStation);

    document.querySelectorAll("[data-day-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const now = madridNow();
        STATE.dateIso = btn.dataset.dayBtn === "today" ? now.dateIso : addDays(now.dateIso, 1);
        STATE.showPast = false;
        render();
      });
    });

    const dateInput = document.getElementById("date-picker");
    if (dateInput) {
      dateInput.addEventListener("change", () => {
        if (dateInput.value) {
          STATE.dateIso = dateInput.value;
          STATE.showPast = false;
          render();
        }
      });
    }

    document.querySelectorAll("[data-period-btn]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.period = btn.dataset.periodBtn;
        render();
      });
    });

    const arriveInput = document.getElementById("arrive-by-input");
    if (arriveInput) {
      arriveInput.addEventListener("change", () => {
        STATE.arriveBy = arriveInput.value || "";
        render();
      });
    }
    document.querySelectorAll("[data-arrive-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const val = btn.dataset.arrivePreset;
        STATE.arriveBy = STATE.arriveBy === val ? "" : val;
        render();
      });
    });
    const arriveClear = document.getElementById("arrive-clear");
    if (arriveClear) {
      arriveClear.addEventListener("click", () => {
        STATE.arriveBy = "";
        render();
      });
    }

    const togglePast = document.getElementById("toggle-past");
    if (togglePast) {
      togglePast.addEventListener("click", () => {
        STATE.showPast = !STATE.showPast;
        render();
      });
    }

    bindFaresEvents();
    const alertsBtn = document.getElementById("alerts-toggle-btn");
    if (alertsBtn) {
      alertsBtn.addEventListener("click", () => {
        STATE.alertsOpen = !STATE.alertsOpen;
        STATE.alertsDismissed = !STATE.alertsOpen;
        renderAlertsBanner();
      });
    }
    const alertsBox = document.getElementById("alerts-box");
    if (alertsBox) {
      alertsBox.addEventListener("click", (e) => {
        const el = e.target instanceof Element ? e.target : (e.target && e.target.parentElement);
        if (el && el.closest("[data-close-alerts]")) {
          STATE.alertsOpen = false;
          STATE.alertsDismissed = true;
          renderAlertsBanner();
        }
      });
    }

    const themeBtn = document.getElementById("theme-toggle");
    if (themeBtn) {
      updateThemeBtn();
      themeBtn.addEventListener("click", () => {
        const next = effectiveTheme() === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem(STORAGE_THEME, next);
        updateThemeBtn();
      });
    }

    const stickyBar = document.getElementById("sticky-bar");
    const backTop = document.getElementById("back-to-top");
    window.addEventListener(
      "scroll",
      () => {
        const y = window.scrollY || 0;
        if (stickyBar) stickyBar.classList.toggle("is-visible", y > 230);
        if (backTop) backTop.classList.toggle("is-visible", y > 380);
      },
      { passive: true }
    );
    if (backTop) {
      backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
    }
  }

  updateClock();
  parseLegacyQuery();
  bindEvents();

  function loadWeather() {
    fetch("/data/weather_c1.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((w) => {
        if (w && w.cities) {
          STATE.weather = w;
          renderWeather();
        }
      })
      .catch(() => {});
  }
  loadWeather();
  setInterval(loadWeather, 900000);

  function loadAlerts() {
    fetch("/data/alerts.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((a) => {
        if (a && Array.isArray(a.alerts)) {
          STATE.alerts = a.alerts;
          STATE.alertsUpdatedAt = a.updated_at || "";
          const hasRel = a.alerts.some((x) => x.scope === "all" || x.scope === "c1");
          if (hasRel && !STATE.alertsDismissed) STATE.alertsOpen = true;
          renderAlertsBanner();
        }
      })
      .catch(() => {});
  }
  loadAlerts();
  setInterval(loadAlerts, 300000);

  let renderTimer = null;
  function startRenderLoop() {
    if (!renderTimer) renderTimer = setInterval(() => render(), 20000);
  }

  function loadScheduleData() {
    fetch(DATA_URL, { cache: "no-cache" })
      .then((r) => {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then((json) => {
        STATE.data = json;
        STATE.isOffline = false;
        try {
          localStorage.setItem(
            STORAGE_OFFLINE,
            JSON.stringify({ savedAt: new Date().toISOString(), data: json })
          );
        } catch (_) {}
        render();
        startRenderLoop();
      })
      .catch(() => {
        try {
          const raw = localStorage.getItem(STORAGE_OFFLINE);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && parsed.data) {
              STATE.data = parsed.data;
              STATE.isOffline = true;
              STATE.cachedAt = parsed.savedAt || "";
              render();
              startRenderLoop();
            }
          }
        } catch (_) {}
      });
  }

  loadScheduleData();
  window.addEventListener("online", () => {
    loadScheduleData();
    loadAlerts();
    loadWeather();
  });
  window.addEventListener("offline", () => {
    if (STATE.data) {
      STATE.isOffline = true;
      renderAlertsBanner();
    }
  });
})();
"""


def write_atomic(dest: Path, content: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, dest)


def format_date_es(iso: str) -> str:
    dt = datetime.strptime(iso, "%Y-%m-%d").date()
    return f"{DAYS_ES[dt.weekday()]} {dt.day} de {MONTHS_ES[dt.month]} de {dt.year}"


def render_static_trains(trains: list[dict], orig_code: str, dest_code: str, all_stops: dict) -> str:
    if not trains:
        return '<p class="list-meta">Consulta una fecha activa en el calendario.</p>'
    rows = []
    for t in trains:
        stops_txt = "Directo" if t["stops"] == 0 else f"{t['stops']} parada{'s' if t['stops'] > 1 else ''}"
        plus1 = '<span class="t-badge plus1">+1d</span>' if t.get("next_day") else ""
        path_arr = t.get("path", [])
        li_items = []
        for idx, (sid, hm) in enumerate(path_arr):
            st = all_stops.get(sid, {"name": sid})
            end_cls = " is-endpoint" if (idx == 0 or idx == len(path_arr) - 1) else ""
            li_items.append(
                f'<li class="stop-item{end_cls}">'
                f'<span class="stop-time">{html.escape(hm)}</span>'
                f'<span class="stop-dot" aria-hidden="true"></span>'
                f'<span class="stop-name">{html.escape(str(st.get("name", sid)))}</span>'
                f'</li>'
            )
        rows.append(
            f'<div class="train-row">'
            f'<button type="button" class="t-main" data-train-key="ssr-{html.escape(t["dep"])}" aria-expanded="false">'
            f'<div class="t-journey">'
            f'<div class="t-times">'
            f'<span class="t-dep">{html.escape(t["dep"])}</span>'
            f'<span class="t-rail" aria-hidden="true"><span class="t-rail-line"></span>▸</span>'
            f'<span class="t-arr">{html.escape(t["arr"])}</span>'
            f'{plus1}'
            f'</div>'
            f'<div class="t-sub">{t["dur"]} min · {stops_txt} · {orig_code} → {dest_code}</div>'
            f'</div>'
            f'<div class="t-right">'
            f'<span class="t-badge dur">{t["dur"]} min</span>'
            f'<span class="t-exp-hint"><span>Recorrido</span><span class="t-chev" aria-hidden="true">{ICONS["chevron"]}</span></span>'
            f'</div>'
            f'</button>'
            f'<div class="t-drawer" hidden><ol class="stop-timeline">{"".join(li_items)}</ol></div>'
            f'</div>'
        )
    return "\n".join(rows)


def render_page(page: dict, data: dict, today_iso: str, build_ver: str) -> str:
    meta = data["meta"]
    pair_key = page["pair_parc"]
    r_data = data["routes"][pair_key]
    active_date = today_iso if today_iso in r_data["by_date"] else meta["valid_from"]
    trains_today = r_data["patterns"].get(r_data["by_date"].get(active_date, ""), [])

    first_dep = trains_today[0]["dep"] if trains_today else "--:--"
    first_arr = trains_today[0]["arr"] if trains_today else "--:--"
    last_dep = trains_today[-1]["dep"] if trains_today else "--:--"
    avg_dur = round(sum(t["dur"] for t in trains_today) / len(trains_today)) if trains_today else 0

    canonical = f"{BASE_URL}/" if not page["slug"] else f"{BASE_URL}/{page['slug']}/"
    orig_slug = "elx-parc" if page["dir"] == "out" else page["corridor"]
    dest_slug = page["corridor"] if page["dir"] == "out" else "elx-parc"
    orig_meta = STATION_META[orig_slug]
    dest_meta = STATION_META[dest_slug]

    qnav_items = []
    for p in PAGES:
        href = "/" if not p["slug"] else f"/{p['slug']}/"
        is_act = " active" if p["slug"] == page["slug"] else ""
        spa_attr = ' data-route-nav="1"'
        qnav_items.append(
            f'<a class="qnav-link{is_act}" href="{href}" data-route-slug="{p["slug"]}"{spa_attr}>'
            f'{html.escape(p["nav_label"])}</a>'
        )

    route_cards = []
    for p in PAGES[1:]:
        is_curr = " current" if p["slug"] == page["slug"] else ""
        r_p = data["routes"][p["pair_parc"]]
        n_p = len(r_p["patterns"].get(r_p["by_date"].get(active_date, ""), []))
        route_cards.append(
            f'<a class="route-card{is_curr}" href="/{p["slug"]}/" data-route-slug="{p["slug"]}" data-route-nav="1">'
            f'{html.escape(p["origin_label"])} → {html.escape(p["dest_label"])}'
            f'<small>{n_p} salidas hoy · Línea C-1</small></a>'
        )

    crumbs = [{"@type": "ListItem", "position": 1, "name": "Cercanías Elche", "item": f"{BASE_URL}/"}]
    if page["slug"]:
        crumbs.append({"@type": "ListItem", "position": 2, "name": page["h1"], "item": canonical})

    faq_items = [
        (
            f"¿A qué hora sale el primer y último tren de {page['origin_label']} a {page['dest_label']} hoy?",
            f"Hoy ({format_date_es(active_date)}) circulan {len(trains_today)} trenes en este sentido. "
            f"El primero sale a las {first_dep} y el último a las {last_dep} desde {orig_meta['name']}.",
        ),
        (
            f"¿Cuánto tarda el Cercanías C-1 de {page['origin_label']} a {page['dest_label']}?",
            f"El tiempo medio de viaje entre {orig_meta['name']} y {dest_meta['name']} es de {avg_dur} minutos.",
        ),
        (
            "¿Qué diferencia hay entre Elx Parc y Elx Carrús?",
            f"{page['elche_note']} Puedes alternar de estación arriba o pulsar Cerca para elegir por GPS.",
        ),
    ]

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            OWNER_PERSON_SCHEMA,
            {"@type": "WebSite", "name": "Cercanías Elche · Elche Se Mueve", "url": f"{BASE_URL}/", "inLanguage": "es-ES", "author": {"@id": f"{BASE_URL}/#owner"}, "copyrightHolder": {"@id": f"{BASE_URL}/#owner"}},
            {"@type": "WebPage", "name": page["title"], "description": page["desc"], "url": canonical, "dateModified": meta["updated_at"], "inLanguage": "es-ES", "author": {"@id": f"{BASE_URL}/#owner"}, "copyrightHolder": {"@id": f"{BASE_URL}/#owner"}},
            {"@type": "BreadcrumbList", "itemListElement": crumbs},
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faq_items
                ],
            },
        ],
    }

    faq_html = "\n".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in faq_items
    )

    stations_html = "\n".join(
        f'<div class="station-card"><strong>{html.escape(st["name"])} ({st["code"]})</strong>'
        f'<a href="{st["maps"]}" target="_blank" rel="noopener">{ICONS["pin"]} Abrir ubicación en Maps</a></div>'
        for st in STATION_META.values()
    )

    updated_human = meta["updated_at"].replace("T", " ")[:16]
    alc_active = " active" if page["corridor"] == "alicante" else ""
    mur_active = " active" if page["corridor"] == "murcia" else ""

    return f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(page["title"])}</title>
  <meta name="description" content="{html.escape(page["desc"])}">
  <meta name="theme-color" content="#0b1120">
{AUTH_META_TAGS}
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  <link rel="apple-touch-icon" href="/img/logo/logo_192.png">
  <link rel="manifest" href="/manifest.webmanifest">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_ES">
  <meta property="og:title" content="{html.escape(page["title"])}">
  <meta property="og:description" content="{html.escape(page["desc"])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/img/logo/logo_large.png">
  <meta name="twitter:card" content="summary">
  {INLINE_HEAD_BOOT}
  <link rel="stylesheet" href="/assets/style.css?v={build_ver}">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
  <div class="sticky-bar" id="sticky-bar" aria-hidden="true">
    <div class="sticky-inner">
      <div class="sticky-info">
        <span class="sticky-route" id="sticky-route">{html.escape(orig_meta["name"])} → {html.escape(dest_meta["name"])}</span>
        <span class="sticky-next" id="sticky-next">{len(trains_today)} salidas hoy</span>
      </div>
      <button type="button" class="sticky-swap" id="sticky-swap">{ICONS["swap"]} Invertir</button>
    </div>
  </div>

  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-row">
        <a class="brand-link" href="/">
          <img class="brand-logo" src="/img/logo/logo_movil_64.png" alt="Elche Se Mueve" width="34" height="34">
          <span>Renfe Elche</span>
          <span class="c1-badge">C-1</span>
        </a>
        <div class="top-actions">
          <button type="button" class="alerts-btn" id="alerts-toggle-btn" aria-expanded="false" aria-controls="alerts-box" title="Ver estado y avisos Adif / Renfe"><span class="alerts-dot"></span>{ICONS["bell"]}<span id="alerts-btn-txt">Avisos</span></button>
          <span class="live-clock" title="Hora oficial Madrid">{ICONS["clock"]} <span id="live-clock">--:--</span></span>
          <button type="button" class="icon-btn" id="theme-toggle" aria-label="Cambiar tema">{ICONS["moon"]}</button>
        </div>
      </div>

      <div class="service-switch" role="navigation" aria-label="Cambiar tipo de tren">
        <a class="svc-tab active-c1" href="/" aria-current="page">
          <span class="svc-title">{ICONS["train"]} Cercanías C-1</span>
          <span class="svc-sub">Elx Parc y Carrús ↔ Alicante · Murcia</span>
        </a>
        <a class="svc-tab" href="/alta-velocidad/">
          <span class="svc-title">{ICONS["hsr"]} AVE · Avlo · Media Distancia</span>
          <span class="svc-sub">Elche AV y Centro ↔ Madrid · València</span>
        </a>
      </div>

      <h1 id="page-h1">{html.escape(page["h1"])}</h1>
      <p class="subtitle" id="page-subtitle">{html.escape(page["subtitle"])}</p>
      <nav class="quick-nav" aria-label="Rutas directas Línea C-1">
        {"".join(qnav_items)}
      </nav>
    </div>
  </header>

  <main class="wrap" id="app-root" data-corridor="{page['corridor']}" data-dir="{page['dir']}" data-json-url="/data/horarios_c1.json?v={build_ver}">
    <div id="alerts-box" class="alerts-stack" hidden></div>
    <div id="notice-box" class="notice-banner" hidden></div>

    <section class="panel" aria-label="Selector de trayecto">
      <div class="controls-grid">
        <div class="route-bar" role="tablist" aria-label="Corredor C-1">
          <button type="button" class="seg-btn{alc_active}" data-corridor-btn="alicante">Elche ↔ Alicante</button>
          <button type="button" class="seg-btn{mur_active}" data-corridor-btn="murcia">Elche ↔ Murcia</button>
        </div>

        <div class="trip-box">
          <div class="endpoint">
            <span class="ep-top"><span class="ep-role">Origen</span><span class="ep-code" id="code-origin">{orig_meta["code"]}</span></span>
            <span class="ep-name" id="dir-origin">{html.escape(orig_meta["name"])}</span>
          </div>
          <button type="button" class="swap-circle" id="swap-dir" aria-label="Invertir sentido" title="Invertir sentido">{ICONS["swap"]}</button>
          <div class="endpoint end-right">
            <span class="ep-top"><span class="ep-code" id="code-dest">{dest_meta["code"]}</span><span class="ep-role">Destino</span></span>
            <span class="ep-name" id="dir-dest">{html.escape(dest_meta["name"])}</span>
          </div>
        </div>

        <div class="subcontrols">
          <div class="group-inline" aria-label="Estación en Elche">
            <span class="field-label">{ICONS["station"]} Parada Elche:</span>
            <button type="button" class="chip-btn active" data-station-btn="elx-parc">Elx Parc</button>
            <button type="button" class="chip-btn" data-station-btn="elx-carrus">Elx Carrús</button>
            <button type="button" class="chip-btn gps-btn" id="gps-btn" title="Estación más cercana por GPS">{ICONS["crosshair"]} Cerca</button>
            <span class="gps-status" id="gps-status" aria-live="polite"></span>
          </div>

          <div class="group-inline" aria-label="Fecha">
            <span class="field-label">{ICONS["calendar"]}</span>
            <button type="button" class="chip-btn active" data-day-btn="today">Hoy</button>
            <button type="button" class="chip-btn" data-day-btn="tomorrow">Mañana</button>
            <input type="date" id="date-picker" class="date-input" value="{active_date}" min="{meta['valid_from']}" max="{meta['valid_to']}" aria-label="Elegir fecha">
          </div>
        </div>
      </div>
    </section>

    <section class="next-board" id="next-train-box" aria-live="polite">
      <div>
        <div class="board-kicker"><span class="pulse-dot"></span>Resumen de hoy · {html.escape(orig_meta["name"])} → {html.escape(dest_meta["name"])}</div>
        <div class="board-times">
          <span class="board-dep">{html.escape(first_dep)}</span>
          <span class="board-arrow">━━●</span>
          <span class="board-arr">{html.escape(first_arr)}</span>
        </div>
        <div class="board-meta">Último tren {html.escape(last_dep)} · Media {avg_dur} min · Línea C-1</div>
      </div>
      <div class="board-actions">
        <div class="board-countdown">{len(trains_today)} salidas hoy</div>
      </div>
    </section>

    <section class="weather-strip" id="weather-strip" aria-label="El tiempo en tu trayecto" hidden>
      <div class="weather-head">
        <span class="weather-title" id="weather-title">Tiempo en tu trayecto</span>
        <span class="weather-updated" id="weather-updated"></span>
      </div>
      <div class="weather-grid" id="weather-grid"></div>
    </section>

    <section class="panel" aria-label="Lista de horarios">
      <div class="list-header">
        <h2 class="list-title" id="list-title">{ICONS["clock"]} Salidas de hoy ({html.escape(format_date_es(active_date))}) · {len(trains_today)} trenes</h2>
        <button type="button" class="past-toggle" id="toggle-past" hidden>Mostrar anteriores</button>
      </div>

      <div class="period-bar" role="tablist" aria-label="Filtrar por franja horaria">
        <button type="button" class="period-btn active" data-period-btn="all">Todos ({len(trains_today)})</button>
        <button type="button" class="period-btn" data-period-btn="morning">Mañana</button>
        <button type="button" class="period-btn" data-period-btn="afternoon">Tarde</button>
        <button type="button" class="period-btn" data-period-btn="night">Noche</button>
      </div>

      <div class="arrive-bar" aria-label="Planificar hora límite de llegada">
        <span class="arrive-label">{ICONS["clock"]} Llegar antes de:</span>
        <input type="time" id="arrive-by-input" class="time-input" step="300" aria-label="Hora límite de llegada">
        <button type="button" class="chip-btn chip-sm" data-arrive-preset="08:00">08:00</button>
        <button type="button" class="chip-btn chip-sm" data-arrive-preset="09:00">09:00</button>
        <button type="button" class="chip-btn chip-sm" data-arrive-preset="15:00">15:00</button>
        <button type="button" class="chip-btn chip-sm arrive-clear" id="arrive-clear" hidden>{ICONS["close"]} Quitar</button>
      </div>

      <div class="train-list" id="schedule-list">
        {render_static_trains(trains_today, orig_meta["code"], dest_meta["code"], meta.get("all_stops", {}))}
      </div>
      <div class="note-box" id="route-note">{html.escape(page["elche_note"])}</div>
    </section>

    {render_c1_fares_section(page["corridor"])}

    <section class="panel" aria-label="Todos los trayectos">
      <h2 class="section-title">{ICONS["route"]} Conexiones directas Línea C-1</h2>
      <div class="route-links">
        {"".join(route_cards)}
        <a class="route-card" href="/alta-velocidad/">{ICONS["hsr"]} AVE, Avlo, Avant y Media Distancia<small>Elche AV (Matola) · Elx Parc · Madrid y València</small></a>
        <a class="route-card" href="/ave-elche-madrid/">{ICONS["hsr"]} AVE y Avlo Elche → Madrid<small>Directos desde Elche AV (Matola)</small></a>
        <a class="route-card" href="/tren-elche-valencia/">{ICONS["train"]} Tren Elche → València<small>Intercity y Regional MD · Elx Parc y Carrús</small></a>
        <a class="route-card" href="/tren-elche-cartagena/">{ICONS["train"]} Tren Elche → Cartagena<small>Directo Mar Menor y Cartagena · Elx Parc</small></a>
        <a class="route-card" href="/tren-elche-aeropuerto/">{ICONS["compass"]} Elche ↔ Aeropuerto Alicante<small>Guía Bus R10/R11 y Tren + C-6</small></a>
        <a class="route-card" href="/tren-elche-orihuela/">{ICONS["train"]} Tren Elche ↔ Orihuela<small>C-1 (2,70 €) + Media Distancia</small></a>
        <a class="route-card" href="/ave-elche-albacete-cuenca/">{ICONS["hsr"]} AVE Elche → Albacete y Cuenca<small>Directos desde Elche AV (Matola)</small></a>
      </div>
    </section>

    <section class="panel" aria-label="Estaciones">
      <h2 class="section-title">{ICONS["station"]} Estaciones y acceso</h2>
      <div class="stations-grid">
        {stations_html}
      </div>
    </section>

    <section class="panel" aria-label="Preguntas frecuentes">
      <h2 class="section-title">{ICONS["help"]} Preguntas frecuentes</h2>
      {faq_html}
    </section>
  </main>

  <button type="button" class="back-top" id="back-to-top" aria-label="Volver arriba" title="Volver arriba">{ICONS["arrow_up"]}</button>

  <footer>
    <div class="footer-links">
      <a href="https://elchesemueve.com" target="_blank" rel="noopener">Elche Se Mueve</a>
      <a href="https://elchesemueve.es" target="_blank" rel="noopener">Agenda Cultural Elche</a>
      <a href="https://elchesemueve.es/autobuses" target="_blank" rel="noopener">Autobuses Urbanos Elche</a>
    </div>
    <div>Datos oficiales GTFS Renfe Cercanías · Vigencia {meta['valid_from']} a {meta['valid_to']} · Actualizado {updated_human}</div>
    {FOOTER_SIGNATURE_HTML}
  </footer>

  <script src="/assets/ga.js?v={build_ver}" defer></script>
  <script src="/assets/app.js?v={build_ver}" defer></script>
  <script src="/assets/live_ux.js?v={build_ver}" defer></script>
</body>
</html>
"""


def render_404(build_ver: str) -> str:
    return f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="#0b1120">
  <title>Página no encontrada · Cercanías Elche</title>
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  {INLINE_HEAD_BOOT}
  <link rel="stylesheet" href="/assets/style.css?v={build_ver}">
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-row">
        <a class="brand-link" href="/">
          <img class="brand-logo" src="/img/logo/logo_movil_64.png" alt="Elche Se Mueve" width="34" height="34">
          <span>Cercanías Elche</span>
          <span class="c1-badge">404</span>
        </a>
      </div>
      <h1>Ruta no encontrada</h1>
      <p class="subtitle">Esta dirección no existe o corresponde a un enlace antiguo.</p>
    </div>
  </header>
  <main class="wrap">
    <section class="panel">
      <h2 class="section-title">Consulta los horarios oficiales Línea C-1</h2>
      <div class="route-links">
        <a class="route-card" href="/elche-alicante/">Elche → Alicante<small>Desde Elx Parc y Elx Carrús</small></a>
        <a class="route-card" href="/alicante-elche/">Alicante → Elche<small>Desde Alacant Terminal</small></a>
        <a class="route-card" href="/elche-murcia/">Elche → Murcia del Carmen<small>Desde Elx Parc y Elx Carrús</small></a>
        <a class="route-card" href="/murcia-elche/">Murcia del Carmen → Elche<small>Llegada a Carrús y Parc</small></a>
      </div>
    </section>
  </main>
  <footer>{FOOTER_SIGNATURE_HTML}</footer>
  <script src="/assets/ga.js?v={build_ver}" defer></script>
</body>
</html>
"""


def build(json_path: Path, out_dir: Path, av_json_path: Path = Path("/srv/renfe/data/horarios_av_ld.json")) -> None:
    data = json.loads(json_path.read_text(encoding="utf-8"))
    now = datetime.now(TZ_MADRID)
    today_iso = now.date().isoformat()
    build_ver = now.strftime("%Y%m%d%H%M%S")

    # 1. Copiar JSON atómicamente
    public_json = out_dir / "data" / "horarios_c1.json"
    public_json.parent.mkdir(parents=True, exist_ok=True)
    tmp_json = public_json.with_suffix(".json.tmp")
    shutil.copy2(json_path, tmp_json)
    os.replace(tmp_json, public_json)

    # 2. CSS, JS y Service Workers autodestructivos (purga de PWAs antiguas)
    write_atomic(out_dir / "assets" / "style.css", AUTH_BANNER_CSS_JS + STYLE_CSS.strip() + "\n" + SVG_ICON_CSS.strip() + "\n")
    write_atomic(out_dir / "assets" / "app.js", AUTH_BANNER_CSS_JS + JS_ICONS_CONST + "\n" + APP_JS.strip() + "\n")
    write_atomic(out_dir / "assets" / "ga.js", AUTH_BANNER_CSS_JS + GA_CONSENT_JS.strip() + "\n")
    write_atomic(out_dir / "assets" / "live_ux.js", AUTH_BANNER_CSS_JS + LIVE_UX_JS.strip() + "\n")
    write_atomic(out_dir / "sw.js", SW_KILL_JS)
    write_atomic(out_dir / "service-worker.js", SW_KILL_JS)

    # 3. 5 páginas HTML + 404.html
    sitemap_urls = []
    for page in PAGES:
        html_doc = render_page(page, data, today_iso, build_ver)
        html_doc = enhance_page_design(html_doc, "c1")
        target = out_dir / "index.html" if not page["slug"] else out_dir / page["slug"] / "index.html"
        write_atomic(target, html_doc)
        loc = f"{BASE_URL}/" if not page["slug"] else f"{BASE_URL}/{page['slug']}/"
        prio = "1.0" if not page["slug"] else "0.9"
        sitemap_urls.append(
            f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{today_iso}</lastmod>\n"
            f"    <changefreq>daily</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        )

    write_atomic(out_dir / "404.html", render_404(build_ver))
    if build_av_section(av_json_path, out_dir, today_iso, build_ver, INLINE_HEAD_BOOT):
        build_extra_seo_landings(json_path, av_json_path, out_dir, today_iso, build_ver, INLINE_HEAD_BOOT)
        build_pantalla_page(json_path, av_json_path, out_dir, today_iso, build_ver, INLINE_HEAD_BOOT)
        build_cartel_page(out_dir, build_ver, INLINE_HEAD_BOOT)
        sitemap_urls.append(
            f"  <url>\n    <loc>{BASE_URL}/alta-velocidad/</loc>\n    <lastmod>{today_iso}</lastmod>\n"
            f"    <changefreq>daily</changefreq>\n    <priority>0.9</priority>\n  </url>"
        )

    # 4. sitemap.xml, robots.txt y manifest.webmanifest
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(sitemap_urls)
        + "\n</urlset>\n"
    )
    write_atomic(out_dir / "sitemap.xml", sitemap)
    write_atomic(out_dir / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n")

    manifest = {
        "name": "Cercanías Elche (Línea C-1)",
        "short_name": "Renfe Elche",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b1120",
        "theme_color": "#0b1120",
        "icons": [
            {"src": "/img/logo/logo_192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/img/logo/logo_512.png", "sizes": "512x512", "type": "image/png"},
        ],
    }
    write_atomic(out_dir / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    ensure_full_sitemap(out_dir, now.isoformat()[:10])
    build_og_cards(out_dir)
    build_pwa_files(out_dir, build_ver)
    write_ownership_and_signature_files(out_dir, Path(__file__).resolve().parent, build_ver, now.isoformat(timespec="seconds"))
    print(f"OK | Rediseño compilado ({build_ver}): {len(PAGES)} páginas, 404.html, purga SW, CSS/JS y JSON en {out_dir}")


def main():
    parser = argparse.ArgumentParser(description="Generador estático HTML+JSON Cercanías Elche")
    parser.add_argument("--json", type=Path, required=True, help="JSON generado por extract_gtfs.py")
    parser.add_argument("--out", type=Path, required=True, help="Directorio de publicación (/srv/renfe/public)")
    parser.add_argument("--av-json", type=Path, default=Path("/srv/renfe/data/horarios_av_ld.json"), help="JSON AV/LD/MD")
    args = parser.parse_args()
    build(args.json, args.out, args.av_json)


if __name__ == "__main__":
    main()
