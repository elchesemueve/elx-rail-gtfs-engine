#!/usr/bin/env python3
"""Generador estatico SSR + JS para /alta-velocidad/ firmado y con iconos SVG monocromos."""
from __future__ import annotations

import html
import json
import os
import shutil
from pathlib import Path

from site_meta_icons import (
    enhance_page_design,
    render_r4_guide_details,
    AUTH_BANNER_CSS_JS,
    AUTH_HTML_COMMENT,
    AUTH_META_TAGS,
    FOOTER_SIGNATURE_HTML,
    ICONS,
    JS_ICONS_CONST,
    OWNER_PERSON_SCHEMA,
)

BASE_URL = "https://renfe.elchesemueve.com"

AV_STATIONS = {
    "elche-av": {
        "id": "03410",
        "code": "ELX-AV",
        "name": "Elche AV (Matola)",
        "short": "Elche AV",
        "services": "AVE · Avlo · Avant",
        "icon": "hsr",
        "lat": 38.2455100,
        "lon": -0.7667500,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.2455100,-0.7667500",
        "note": "Estación de Alta Velocidad en Matola (conectada con el casco urbano por autobús R4 y taxi). Aquí paran todos los trenes AVE, Avlo y Avant.",
    },
    "elx-parc": {
        "id": "62103",
        "code": "ELX-P",
        "name": "Elx Parc",
        "short": "Elx Parc",
        "services": "Intercity · Regional MD",
        "icon": "train",
        "lat": 38.2717809,
        "lon": -0.6952193,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.2717809,-0.6952193",
        "note": "Estación céntrica junto al Parque Municipal. Paran los trenes Intercity y Regionales de Media Distancia hacia València Nord, Alicante, Murcia, Cartagena y Lorca.",
    },
    "elx-carrus": {
        "id": "62102",
        "code": "ELX-C",
        "name": "Elx Carrús",
        "short": "Elx Carrús",
        "services": "Regional MD",
        "icon": "train",
        "lat": 38.2689783,
        "lon": -0.7063992,
        "maps": "https://www.google.com/maps/search/?api=1&query=38.2689783,-0.7063992",
        "note": "Estación urbana en Carrús. Paran trenes Regionales de Media Distancia (los Intercity efectúan parada únicamente en Elx Parc).",
    },
}

AV_LD_CSS = """
.c1-badge.av-badge {
  background: #0284c7;
}
.sticky-link-c1 {
  text-decoration: none;
}
.av-controls {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.step-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.step-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.76rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--muted);
}
.av-station-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 680px) {
  .av-station-grid {
    grid-template-columns: 1fr;
  }
}
.av-st-btn {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 12px 14px;
  border-radius: 12px;
  border: 1.5px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  cursor: pointer;
  text-align: left;
  transition: border-color 0.15s, background 0.15s;
}
.av-st-btn:hover {
  border-color: #94a3b8;
}
.av-st-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  width: 100%;
}
.av-st-btn strong {
  font-size: 0.95rem;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.av-st-count {
  font-size: 0.72rem;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 999px;
  background: rgba(100, 116, 139, 0.16);
  color: var(--text);
  white-space: nowrap;
}
.av-st-btn small {
  font-size: 0.78rem;
  color: var(--muted);
}
.av-st-btn.active {
  border-color: #0284c7;
  background: rgba(2, 132, 199, 0.1);
  box-shadow: 0 0 0 1px rgba(2, 132, 199, 0.25);
}
.av-st-btn.active .av-st-count {
  background: #0284c7;
  color: #fff;
}
.flow-date-row {
  display: grid;
  grid-template-columns: 1.15fr 1fr;
  gap: 12px;
  align-items: end;
}
@media (max-width: 780px) {
  .flow-date-row {
    grid-template-columns: 1fr;
  }
}
.flow-bar {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 4px;
  padding: 4px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.flow-btn {
  justify-content: center;
  border: 0;
  background: transparent;
  color: var(--text);
  font-weight: 700;
  font-size: 0.85rem;
  padding: 9px 8px;
  border-radius: 9px;
  cursor: pointer;
  transition: background 0.15s, color 0.15s;
  white-space: nowrap;
}
.flow-btn.active {
  background: #0f172a;
  color: #fff;
}
[data-theme="dark"] .flow-btn.active {
  background: #0284c7;
  color: #fff;
}
.date-inline {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.date-inline .date-input {
  flex: 1;
  min-width: 138px;
}
.corridor-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.corridor-chips .chip-btn.active {
  background: #0284c7;
  border-color: #0284c7;
  color: #fff;
}
.prod-pill {
  display: inline-flex;
  align-items: center;
  padding: 2px 7px;
  border-radius: 6px;
  font-size: 0.72rem;
  font-weight: 800;
  letter-spacing: 0.03em;
  text-transform: uppercase;
}
.prod-ave { background: #be123c; color: #fff; }
.prod-avlo { background: #6d28d9; color: #fff; }
.prod-avant { background: #0369a1; color: #fff; }
.prod-intercity { background: #b45309; color: #fff; }
.prod-regional { background: #047857; color: #fff; }
.t-dest-name {
  font-size: 0.92rem;
  font-weight: 700;
}
.stop-item.is-elche-stop {
  font-weight: 700;
  color: #0284c7;
}
.smart-switch-box {
  padding: 16px;
  border-radius: 12px;
  border: 1px dashed #0284c7;
  background: rgba(2, 132, 199, 0.07);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.smart-switch-sub {
  margin-top: 4px;
}
.smart-switch-btn {
  border: 0;
  border-radius: 9px;
  padding: 9px 14px;
  background: #0284c7;
  color: #fff;
  font-weight: 700;
  font-size: 0.86rem;
  cursor: pointer;
}
.access-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
@media (max-width: 760px) {
  .access-grid {
    grid-template-columns: 1fr;
  }
}
.access-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 10px;
  padding: 14px;
  border-radius: 12px;
  border: 1px solid var(--border);
  background: var(--surface-2);
}
.access-card h3 {
  margin: 0 0 5px;
  font-size: 0.95rem;
  display: flex;
  align-items: center;
  gap: 7px;
}
.access-card p {
  margin: 0;
  font-size: 0.83rem;
  line-height: 1.45;
  color: var(--muted);
}
.access-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.access-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 11px;
  border-radius: 8px;
  font-size: 0.8rem;
  font-weight: 700;
  text-decoration: none;
  background: #0284c7;
  color: #fff;
}
.access-btn.secondary {
  background: transparent;
  color: var(--text);
  border: 1px solid var(--border);
}
.st-services-sub {
  font-size: 0.82rem;
  color: var(--muted);
  margin: 3px 0 6px;
}
"""

AV_LD_JS = r"""
(() => {
  const TZ = "Europe/Madrid";
  const STORAGE_THEME = "c1_theme";
  const STORAGE_AV_STATION = "av_elche_station";
  const STORAGE_AV_OFFLINE = "av_offline_v1";
  const BASE_URL = "https://renfe.elchesemueve.com";

  const STATIONS = {
    "elche-av": {
      name: "Elche AV (Matola)",
      short: "Elche AV",
      code: "ELX-AV",
      lat: 38.24551,
      lon: -0.76675,
      note: "Estación de Alta Velocidad en Matola. Aquí paran todos los trenes AVE, Avlo y Avant.",
    },
    "elx-parc": {
      name: "Elx Parc",
      short: "Elx Parc",
      code: "ELX-P",
      lat: 38.2717809,
      lon: -0.6952193,
      note: "Estación céntrica junto al Parque Municipal. Paran trenes Intercity y Regionales de Media Distancia.",
    },
    "elx-carrus": {
      name: "Elx Carrús",
      short: "Elx Carrús",
      code: "ELX-C",
      lat: 38.2689783,
      lon: -0.7063992,
      note: "Estación urbana en Carrús. Paran trenes Regionales de Media Distancia (los Intercity efectúan parada en Elx Parc).",
    },
  };

  const PRESETS = {
    "av-all": { station: "elche-av", flow: "dep", corridor: "all" },
    "mad-dep": { station: "elche-av", flow: "dep", corridor: "madrid" },
    "vlc-dep": { station: "elx-parc", flow: "dep", corridor: "valencia" },
    "mur-dep": { station: "elche-av", flow: "dep", corridor: "murcia" },
    "ctg-dep": { station: "elx-parc", flow: "dep", corridor: "cartagena" },
    "alc-dep": { station: "elche-av", flow: "dep", corridor: "alicante" },
  };

  const CORRIDOR_WEATHER_KEY = {
    madrid: "madrid",
    valencia: "valencia",
    alicante: "alicante",
    murcia: "murcia",
    cartagena: "cartagena",
    lorca: "lorca",
  };

  const root = document.getElementById("av-root");
  if (!root) return;

  const DATA_URL = root.dataset.jsonUrl || "/data/horarios_av_ld.json";
  const DEFAULT_ST = root.dataset.defaultStation || "";
  const DEFAULT_CORR = root.dataset.defaultCorridor || "all";
  const DEFAULT_FLOW = root.dataset.defaultFlow || "dep";
  const STATE = {
    station: (DEFAULT_CORR !== "all" && DEFAULT_ST) ? DEFAULT_ST : (localStorage.getItem(STORAGE_AV_STATION) || "elche-av"),
    flow: DEFAULT_FLOW,
    corridor: DEFAULT_CORR,
    dateIso: "",
    arriveBy: "",
    showPast: false,
    data: null,
    alerts: [],
    alertsOpen: false,
    alertsDismissed: false,
    alertsUpdatedAt: "",
    isOffline: false,
    cachedAt: "",
    weather: null,
    sharePayload: null,
    openTrains: new Set(),
    focusedCity: null,
    autoPeerCity: "madrid",
  };

  if (!STATIONS[STATE.station]) STATE.station = "elche-av";

  const q = new URLSearchParams(window.location.search);
  if (q.get("estacion") && STATIONS[q.get("estacion")]) STATE.station = q.get("estacion");
  if (["madrid", "valencia", "alicante", "murcia", "cartagena", "norte", "lorca", "all"].includes(q.get("destino"))) {
    STATE.corridor = q.get("destino");
  }
  if (["dep", "arr", "all"].includes(q.get("sentido"))) {
    STATE.flow = q.get("sentido");
  }

  function madridNow() {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: TZ,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).formatToParts(new Date());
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

  function addDays(iso, days) {
    const [y, m, d] = iso.split("-").map(Number);
    return new Date(Date.UTC(y, m - 1, d + days)).toISOString().slice(0, 10);
  }

  function formatDateEs(iso) {
    const [y, m, d] = iso.split("-").map(Number);
    return new Intl.DateTimeFormat("es-ES", {
      timeZone: "UTC",
      weekday: "long",
      day: "numeric",
      month: "long",
    }).format(new Date(Date.UTC(y, m - 1, d, 12, 0, 0)));
  }

  function formatDur(mins) {
    if (!mins || mins <= 0) return "";
    if (mins < 60) return `${mins} min`;
    const h = Math.floor(mins / 60);
    const m = mins % 60;
    return m ? `${h} h ${m} min` : `${h} h`;
  }

  function formatCountdown(diffMin, isArr) {
    if (diffMin <= 0) return isArr ? "Llegando / En estación" : "En andén / Saliendo";
    if (diffMin < 60) return `${isArr ? "Llega" : "Sale"} en ${diffMin} min`;
    const h = Math.floor(diffMin / 60);
    const m = diffMin % 60;
    return m ? `En ${h} h ${m} min` : `En ${h} h`;
  }

  function norm(s) {
    return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  }

  function esc(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function prodClass(prod) {
    const p = norm(prod);
    if (p.includes("avlo")) return "prod-avlo";
    if (p.includes("avant")) return "prod-avant";
    if (p.includes("ave")) return "prod-ave";
    if (p.includes("intercity")) return "prod-intercity";
    return "prod-regional";
  }

  function cityKeyFromStop(stopName) {
    const s = norm(stopName);
    if (s.includes("cartagena") || s.includes("balsicas") || s.includes("torre-pacheco")) return "cartagena";
    if (s.includes("lorca") || s.includes("totana") || s.includes("alhama")) return "lorca";
    if (s.includes("murcia") || s.includes("orihuela") || s.includes("beniel")) return "murcia";
    if (s.includes("valencia") || s.includes("estacio del nord") || s.includes("sorolla") || s.includes("xativa")) return "valencia";
    if (s.includes("burgos")) return "burgos";
    if (s.includes("valladolid") || s.includes("palencia") || s.includes("leon") || s.includes("zamora") || s.includes("segovia")) return "valladolid";
    if (s.includes("madrid") || s.includes("chamartin") || s.includes("atocha") || s.includes("cuenca") || s.includes("albacete")) return "madrid";
    if (s.includes("alicante") || s.includes("alacant")) return "alicante";
    return "madrid";
  }

  function stopMatchesCorridor(stopNameNorm, corridor) {
    if (corridor === "madrid") return /(madrid|chamartin|atocha|cuenca|albacete|villena av)/.test(stopNameNorm);
    if (corridor === "norte") return /(valladolid|burgos|palencia|leon|zamora|segovia)/.test(stopNameNorm);
    if (corridor === "valencia") return /(valencia|estacio del nord|joaquin sorolla|xativa)/.test(stopNameNorm);
    if (corridor === "alicante") return /(alicante|alacant|sant gabriel)/.test(stopNameNorm);
    if (corridor === "murcia") return /(murcia|orihuela|beniel|callosa)/.test(stopNameNorm);
    if (corridor === "cartagena") return /(cartagena|balsicas|torre-pacheco)/.test(stopNameNorm);
    if (corridor === "lorca") return /(lorca|totana|alhama)/.test(stopNameNorm);
    return true;
  }

  function matchTrain(t, flow, corridor, allStops) {
    if (flow === "dep" && t.is_term) return null;
    if (flow === "arr" && t.is_orig) return null;

    const path = Array.isArray(t.path) ? t.path : [];
    const idx = typeof t.elche_idx === "number" ? t.elche_idx : 0;
    let slice = [];
    if (flow === "dep") slice = path.slice(idx + 1);
    else if (flow === "arr") slice = path.slice(0, idx);
    else slice = path.filter((_, i) => i !== idx);

    if (corridor === "all") return { matchedStop: null };

    for (const [sid, hm] of slice) {
      const sName = (allStops[sid] && allStops[sid].name) || sid;
      if (stopMatchesCorridor(norm(sName), corridor)) {
        return { matchedStop: { sid, name: sName, hm } };
      }
    }
    return null;
  }

  function getStationTrains(stSlug, dateIso) {
    const stBucket = (STATE.data && STATE.data.stations && STATE.data.stations[stSlug]) || { patterns: {}, by_date: {} };
    const pid = stBucket.by_date[dateIso];
    return pid ? (stBucket.patterns[pid] || []) : [];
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

  function haversineKm(lat1, lon1, lat2, lon2) {
    const toRad = (d) => (d * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return 2 * 6371 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  function parseHmToMin(hm) {
    if (!hm || !/^\d{2}:\d{2}$/.test(hm)) return null;
    const [h, m] = hm.split(":").map(Number);
    return h * 60 + m;
  }

  function escAttr(s) {
    return esc(s).replace(/"/g, "&quot;");
  }

  function getTargetArrivalMin(t, matchedStop, flow) {
    const isArr = flow === "arr" || (flow === "all" && t.is_term);
    if (isArr) return parseHmToMin(t.arr);
    const hm = matchedStop ? matchedStop.hm : t.dest_arr;
    let m = parseHmToMin(hm);
    const depM = parseHmToMin(t.dep);
    if (m !== null && depM !== null && m < depM) m += 1440;
    return m;
  }

  function buildCalInfo(title, dateIso, depHm, arrHm, origName, destName, details, pageUrl) {
    const depM = parseHmToMin(depHm) || 0;
    let arrM = parseHmToMin(arrHm);
    if (arrM === null) arrM = depM + 60;
    if (arrM < depM) arrM += 1440;
    const endDateIso = arrM >= 1440 ? addDays(dateIso, Math.floor(arrM / 1440)) : dateIso;
    const endMod = arrM % 1440;
    const endHm = `${String(Math.floor(endMod / 60)).padStart(2, "0")}:${String(endMod % 60).padStart(2, "0")}`;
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
    a.download = `tren-elche-${cal.dtStart.slice(0, 8)}-${cal.dtStart.slice(9, 13)}.ics`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  function fmtModHm(totalMin) {
    const m = ((totalMin % 1440) + 1440) % 1440;
    return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
  }

  function buildR4Html(t, isArrMode, dateIso, mode) {
    const parts = (dateIso || "").split("-").map(Number);
    const dow = parts.length === 3 ? new Date(Date.UTC(parts[0], parts[1] - 1, parts[2])).getUTCDay() : 1;
    const isWeekend = dow === 0 || dow === 6;

    if (!isArrMode) {
      const depM = parseHmToMin(t.dep);
      if (depM === null) return "";
      const gateHm = fmtModHm(depM - 20);
      const busCentroHm = fmtModHm(depM - 50);
      const busCarrusHm = fmtModHm(depM - 42);
      const taxiHm = fmtModHm(depM - 32);
      const minBusDep = isWeekend ? 510 : 465;
      const maxBusDep = isWeekend ? 1305 : 1335;
      const hasBus = depM >= minBusDep && depM <= maxBusDep;

      if (mode === "board") {
        if (!hasBus) {
          return `<div class="r4-board-tip is-warn">${RENFE_UI_ICO.taxi}<span>Franja sin margen en Bus R4 · Sal en Taxi o coche hacia las <strong>${taxiHm}</strong> (control Adif ${gateHm}).</span></div>`;
        }
        return `<div class="r4-board-tip">${RENFE_UI_ICO.bus}<span>Enlace Bus R4: sube en Centro/Parc antes de <strong>${busCentroHm}</strong> o Carrús <strong>${busCarrusHm}</strong> (control Adif ${gateHm}).</span></div>`;
      }

      if (!hasBus) {
        return `<div class="r4-drawer-box is-warn">
          <div class="r4-drawer-head"><span>${RENFE_UI_ICO.taxi} Acceso recomendado a Elche AV (Matola)</span><span>Control Adif: ${gateHm}</span></div>
          <div>Salida temprana/nocturna sin combinación previa segura en Autobús R4. Se recomienda salir desde Elche en <strong>Taxi o coche hacia las ${taxiHm}</strong> (~12–15 min de trayecto).</div>
          <div class="r4-drawer-links">
            <a href="tel:+34965427777">${RENFE_UI_ICO.phone} Radio Taxi 965 42 77 77</a>
            <a href="https://elchesemueve.com/linea-r4-autobuses-urbanos-elche" target="_blank" rel="noopener">${RENFE_UI_ICO.bus} Ver horarios R4</a>
          </div>
        </div>`;
      }

      return `<div class="r4-drawer-box">
        <div class="r4-drawer-head"><span>${RENFE_UI_ICO.bus} Enlace Autobús R4 hacia Elche AV</span><span>Control Adif: ${gateHm}</span></div>
        <div>Para llegar con +20 min de margen al escáner de equipajes, toma la Línea R4 en <strong>Centro / Renfe Parc antes de las ${busCentroHm}</strong> o en <strong>Renfe Carrús antes de las ${busCarrusHm}</strong> (en Taxi: salir ~${taxiHm}).</div>
        <div class="r4-drawer-links">
          <a href="https://elchesemueve.com/linea-r4-autobuses-urbanos-elche" target="_blank" rel="noopener">${RENFE_UI_ICO.route} Horarios Línea R4</a>
          <a href="tel:+34965427777">${RENFE_UI_ICO.phone} Taxi 965 42 77 77</a>
        </div>
      </div>`;
    }

    const arrM = parseHmToMin(t.arr);
    if (arrM === null) return "";
    const minBusArr = isWeekend ? 490 : 445;
    const maxBusArr = isWeekend ? 1295 : 1325;
    const hasBusArr = arrM >= minBusArr && arrM <= maxBusArr;

    if (mode === "board") {
      return hasBusArr
        ? `<div class="r4-board-tip">${RENFE_UI_ICO.bus}<span>Llegada ${esc(t.arr)} · Enlace exterior en Bus R4 hacia Carrús (~18m) y Centro (~25m) o Taxi 24h.</span></div>`
        : `<div class="r4-board-tip is-warn">${RENFE_UI_ICO.taxi}<span>Llegada ${esc(t.arr)} fuera del horario habitual de Bus R4 · Parada de Taxi 24h frente al vestíbulo.</span></div>`;
    }

    return `<div class="r4-drawer-box${hasBusArr ? "" : " is-warn"}">
      <div class="r4-drawer-head"><span>${hasBusArr ? RENFE_UI_ICO.bus : RENFE_UI_ICO.taxi} Conexión desde Elche AV al casco urbano (${esc(t.arr)})</span></div>
      <div>${
        hasBusArr
          ? "Al salir del vestíbulo dispones de parada de la <strong>Línea R4</strong> hacia CC Carrefour (~12 min), Renfe Carrús (~18 min) y Centro / Renfe Parc (~25 min), además de parada de taxis."
          : "Esta llegada queda fuera de la franja habitual del Autobús R4. Dispones de parada oficial de <strong>Radio Taxi Elche 24 h</strong> justo a la salida del vestíbulo (~15 min al centro)."
      }</div>
      <div class="r4-drawer-links">
        <a href="https://elchesemueve.com/linea-r4-autobuses-urbanos-elche" target="_blank" rel="noopener">${RENFE_UI_ICO.route} Horarios Línea R4</a>
        <a href="tel:+34965427777">${RENFE_UI_ICO.phone} Radio Taxi 965 42 77 77</a>
      </div>
    </div>`;
  }

  function renderAlertsBanner() {
    const box = document.getElementById("alerts-box");
    const btn = document.getElementById("alerts-toggle-btn");
    const txt = document.getElementById("alerts-btn-txt");
    const e = (v) => String(v || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const relevant = STATE.alerts.filter((a) => a.scope === "all" || a.scope === "av");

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
        rows.push(`<div class="alert-item is-info">${RENFE_UI_ICO.bell}<div class="alert-body"><span class="alert-src">Adif · Renfe</span>Servicio operando con normalidad en AVE, Avlo, Avant y Media Distancia · Comprobado a las ${e(hm)}.<div class="alert-links"><a href="https://www.renfe.com/es/es/grupo-renfe/comunicacion/renfe-al-dia/avisos" target="_blank" rel="noopener">Avisos oficiales Renfe</a><a href="https://x.com/InfoAdif" target="_blank" rel="noopener">Estado red @InfoAdif</a></div></div></div>`);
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
    if (!grid || !wrap || !STATE.weather || !STATE.weather.cities) return;

    let peerKey = STATE.focusedCity || CORRIDOR_WEATHER_KEY[STATE.corridor] || STATE.autoPeerCity;
    if (!STATE.weather.cities[peerKey]) peerKey = "madrid";
    if (peerKey === "elche") peerKey = "alicante";

    const cElche = STATE.weather.cities.elche;
    const cPeer = STATE.weather.cities[peerKey];
    if (!cElche || !cPeer) return;

    wrap.hidden = false;
    if (upd && STATE.weather.updated_at) {
      upd.textContent = `Act. ${STATE.weather.updated_at.slice(11, 16)}`;
    }

    const isArr = STATE.flow === "arr";
    const stShort = STATIONS[STATE.station].short;
    const first = isArr
      ? { c: cPeer, cls: "w-card is-origin", role: "Origen" }
      : { c: cElche, cls: "w-card is-origin", role: `Salida · ${stShort}` };
    const second = isArr
      ? { c: cElche, cls: "w-card is-dest", role: `Llegada · ${stShort}` }
      : { c: cPeer, cls: "w-card is-dest", role: "Llegada" };

    if (titleEl) {
      const prefix = STATE.corridor === "all" && !STATE.focusedCity ? "Tiempo en próximo destino" : "Tiempo en tu viaje";
      titleEl.textContent = `${prefix} · ${first.c.name} → ${second.c.name}`;
    }

    grid.innerHTML = [first, second]
      .map(({ c, cls, role }) => {
        let extra = `${c.tmax}° / ${c.tmin}°`;
        if (c.rain >= 35) extra += ` · <span class="w-alert">☔ ${c.rain}%</span>`;
        else if (c.wind >= 32) extra += ` · 💨 ${c.wind} km/h`;
        return `<div class="${cls}">
          <div class="w-top"><span class="w-city">${esc(c.name)}</span><span class="w-role">${esc(role)}</span></div>
          <div class="w-main"><span class="w-icon" aria-hidden="true">${c.icon}</span><span class="w-temp">${c.temp}°</span></div>
          <div class="w-desc">${esc(c.desc)}</div>
          <div class="w-sub">${extra}</div>
        </div>`;
      })
      .join("");
  }

  function render() {
    updateClock();
    if (!STATE.data) return;

    const now = madridNow();
    const tomorrowIso = addDays(now.dateIso, 1);
    const meta = STATE.data.meta;
    const allStops = meta.all_stops || {};

    if (!STATE.dateIso) STATE.dateIso = now.dateIso;

    const noticeBox = document.getElementById("notice-box");
    if (STATE.dateIso < meta.valid_from || STATE.dateIso > meta.valid_to) {
      if (noticeBox) {
        noticeBox.hidden = false;
        noticeBox.textContent = `La fecha seleccionada (${STATE.dateIso}) está fuera del rango publicado (${meta.valid_from} a ${meta.valid_to}). Mostrando hoy.`;
      }
      STATE.dateIso = now.dateIso >= meta.valid_from && now.dateIso <= meta.valid_to ? now.dateIso : meta.valid_from;
    } else if (noticeBox) {
      noticeBox.hidden = true;
    }

    Object.keys(STATIONS).forEach((slug) => {
      const stTrains = getStationTrains(slug, STATE.dateIso);
      const stMatched = stTrains.filter((t) => matchTrain(t, STATE.flow, "all", allStops)).length;
      const badgeEl = document.querySelector(`[data-st-count="${slug}"]`);
      if (badgeEl) badgeEl.textContent = `${stMatched} tren${stMatched === 1 ? "" : "es"}`;
    });

    document.querySelectorAll("[data-av-station]").forEach((b) => {
      b.classList.toggle("active", b.dataset.avStation === STATE.station);
    });
    document.querySelectorAll("[data-av-flow]").forEach((b) => {
      b.classList.toggle("active", b.dataset.avFlow === STATE.flow);
    });
    document.querySelectorAll("[data-day-btn]").forEach((b) => {
      const target = b.dataset.dayBtn === "today" ? now.dateIso : tomorrowIso;
      b.classList.toggle("active", STATE.dateIso === target);
    });
    document.querySelectorAll("[data-av-preset]").forEach((b) => {
      const p = PRESETS[b.dataset.avPreset];
      const isAct = p && p.station === STATE.station && p.flow === STATE.flow && p.corridor === STATE.corridor;
      b.classList.toggle("active", Boolean(isAct));
    });

    const dateInput = document.getElementById("date-picker");
    if (dateInput) {
      dateInput.min = meta.valid_from;
      dateInput.max = meta.valid_to;
      dateInput.value = STATE.dateIso;
    }

    const stObj = STATIONS[STATE.station];
    const noteEl = document.getElementById("route-note");
    if (noteEl) noteEl.textContent = stObj.note;

    const rawTrains = getStationTrains(STATE.station, STATE.dateIso);

    const corridorKeys = ["all", "madrid", "valencia", "alicante", "murcia", "cartagena", "norte", "lorca"];
    const corridorLabels = {
      all: "Todos",
      madrid: "Madrid",
      valencia: "València",
      alicante: "Alicante",
      murcia: "Murcia",
      cartagena: "Cartagena",
      norte: "Burgos / Valladolid",
      lorca: "Lorca",
    };
    corridorKeys.forEach((ck) => {
      const cnt = rawTrains.filter((t) => matchTrain(t, STATE.flow, ck, allStops)).length;
      const btn = document.querySelector(`[data-av-corridor="${ck}"]`);
      if (btn) {
        btn.textContent = `${corridorLabels[ck]} (${cnt})`;
        btn.classList.toggle("active", ck === STATE.corridor);
      }
    });

    const arriveInput = document.getElementById("av-arrive-by");
    const arriveClear = document.getElementById("av-arrive-clear");
    if (arriveInput && arriveInput.value !== STATE.arriveBy) arriveInput.value = STATE.arriveBy;
    if (arriveClear) arriveClear.hidden = !STATE.arriveBy;
    document.querySelectorAll("[data-av-arrive-preset]").forEach((b) => {
      b.classList.toggle("active", b.dataset.avArrivePreset === STATE.arriveBy);
    });
    const arriveByMin = parseHmToMin(STATE.arriveBy);

    const filtered = [];
    for (const t of rawTrains) {
      const m = matchTrain(t, STATE.flow, STATE.corridor, allStops);
      if (!m) continue;
      if (arriveByMin !== null) {
        const arrM = getTargetArrivalMin(t, m.matchedStop, STATE.flow);
        if (arrM === null || arrM > arriveByMin) continue;
      }
      filtered.push({ t, matchedStop: m.matchedStop });
    }

    let recIdx = -1;
    if (arriveByMin !== null) {
      let fb = -1;
      for (let i = 0; i < filtered.length; i++) {
        if (STATE.dateIso === now.dateIso && filtered[i].t.sort_min < now.minutes) continue;
        const arrM = getTargetArrivalMin(filtered[i].t, filtered[i].matchedStop, STATE.flow);
        if (arrM !== null && arrM <= arriveByMin) {
          fb = i;
          if (arrM <= arriveByMin - 15) recIdx = i;
        }
      }
      if (recIdx === -1) recIdx = fb;
    }

    const isToday = STATE.dateIso === now.dateIso;
    let nextIdx = -1;
    let pastCount = 0;
    if (isToday) {
      for (let i = 0; i < filtered.length; i++) {
        if (filtered[i].t.sort_min >= now.minutes) {
          nextIdx = i;
          break;
        }
        pastCount++;
      }
    }

    const refEntry = nextIdx !== -1 ? filtered[nextIdx] : (filtered[0] || null);
    if (refEntry) {
      const rt = refEntry.t;
      const peerStopId = STATE.flow === "arr" ? rt.orig_id : rt.dest_id;
      const peerStopName = (allStops[peerStopId] && allStops[peerStopId].name) || peerStopId;
      STATE.autoPeerCity = cityKeyFromStop(peerStopName);
    } else {
      STATE.autoPeerCity = STATE.station === "elche-av" ? "madrid" : "valencia";
    }

    const stickyRoute = document.getElementById("sticky-route");
    const stickyNext = document.getElementById("sticky-next");
    if (stickyRoute) stickyRoute.textContent = `${stObj.short} · ${corridorLabels[STATE.corridor]}`;

    const nextBox = document.getElementById("next-train-box");
    if (nextBox) {
      if (isToday && nextIdx !== -1) {
        const { t, matchedStop } = filtered[nextIdx];
        const isArrMode = STATE.flow === "arr" || t.is_term;
        const mainTime = isArrMode ? t.arr : t.dep;
        const endTime = isArrMode ? t.orig_dep : (matchedStop ? matchedStop.hm : t.dest_arr);
        const origName = (allStops[t.orig_id] && allStops[t.orig_id].name) || t.orig_id;
        const destName = matchedStop && !isArrMode ? matchedStop.name : ((allStops[t.dest_id] && allStops[t.dest_id].name) || t.dest_id);
        const durTxt = formatDur(isArrMode ? t.dur_from_orig : t.dur_to_dest);
        const diff = t.sort_min - now.minutes;
        const cdText = formatCountdown(diff, isArrMode);
        const soonCls = diff <= 15 ? " is-soon" : "";
        if (stickyNext) stickyNext.textContent = `${t.prod} ${mainTime} · ${cdText}`;
        STATE.sharePayload = {
          title: `${t.prod} ${t.num} en ${stObj.name}`,
          text: `${t.prod} ${t.num} hoy en ${stObj.name}: ${isArrMode ? "llega" : "sale"} a las ${mainTime} (${origName} → ${destName}).`,
          url: `${BASE_URL}/alta-velocidad/?estacion=${STATE.station}&destino=${STATE.corridor}&sentido=${STATE.flow}`,
        };
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker"><span class="pulse-dot"></span>Próximo tren en ${esc(stObj.name)}</div>
            <div class="board-times">
              <span class="board-dep">${esc(mainTime)}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${esc(isArrMode ? origName : `${endTime} ${destName}`)}</span>
            </div>
            <div class="board-meta"><span class="prod-pill ${prodClass(t.prod)}">${esc(t.prod)}</span> Tren ${esc(t.num)}${durTxt ? ` · ${esc(durTxt)}` : ""} · ${esc(origName)} → ${esc((allStops[t.dest_id] && allStops[t.dest_id].name) || t.dest_id)}</div>
            ${STATE.station === "elche-av" ? buildR4Html(t, isArrMode, STATE.dateIso, "board") : ""}
          </div>
          <div class="board-actions">
            <div class="board-countdown${soonCls}">${esc(cdText)}</div>
            <div class="board-btn-row"><button type="button" class="share-btn" id="av-share-btn">${RENFE_UI_ICO.share} Compartir</button><a class="share-btn cal-link-btn" href="${buildCalInfo(`${t.prod} ${t.num} · ${stObj.short}`, STATE.dateIso, isArrMode ? t.orig_dep : t.dep, isArrMode ? t.arr : endTime, isArrMode ? origName : stObj.name, isArrMode ? stObj.name : destName, `${t.prod} ${t.num} (${origName} → ${destName})`, `${BASE_URL}/alta-velocidad/`).gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Calendario</a></div>
          </div>
        `;
      } else if (filtered.length > 0) {
        const { t: t0 } = filtered[0];
        const dayStr = isToday ? "Servicio de hoy finalizado" : `Primer tren · ${formatDateEs(STATE.dateIso)}`;
        const dest0 = (allStops[t0.dest_id] && allStops[t0.dest_id].name) || t0.dest_id;
        if (stickyNext) stickyNext.textContent = `${filtered.length} circulaciones`;
        STATE.sharePayload = null;
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker">${esc(dayStr)} · ${esc(stObj.name)}</div>
            <div class="board-times">
              <span class="board-dep">${esc(t0.dep)}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${esc(`${t0.dest_arr} ${dest0}`)}</span>
            </div>
            <div class="board-meta">${filtered.length} trenes programados con este filtro</div>
            ${STATE.station === "elche-av" ? buildR4Html(t0, STATE.flow === "arr" || t0.is_term, STATE.dateIso, "board") : ""}
          </div>
          <div class="board-actions">
            <div class="board-countdown">${filtered.length} trenes</div>
          </div>
        `;
      } else {
        if (stickyNext) stickyNext.textContent = "Sin trenes en esta estación";
        STATE.sharePayload = null;
        nextBox.innerHTML = `<div><div class="board-kicker">Sin circulaciones en ${esc(stObj.name)} para este filtro</div><div class="board-meta">Revisa la sugerencia inferior para cambiar de estación en un clic.</div></div>`;
      }
      const shareBtn = document.getElementById("av-share-btn");
      if (shareBtn) {
        shareBtn.addEventListener("click", async () => {
          if (!STATE.sharePayload) return;
          const { title, text, url } = STATE.sharePayload;
          if (navigator.share) {
            try { await navigator.share({ title, text, url }); return; } catch (_) { return; }
          }
          try {
            await navigator.clipboard.writeText(`${text}\n${url}`);
            shareBtn.innerHTML = `${RENFE_UI_ICO.check} Copiado`;
          } catch (_) {}
        });
      }
    }

    const flowNames = { dep: "Salidas", arr: "Llegadas", all: "Circulaciones" };
    const titleEl = document.getElementById("list-title");
    if (titleEl) {
      const dLabel = isToday ? "hoy" : STATE.dateIso === tomorrowIso ? "mañana" : formatDateEs(STATE.dateIso);
      titleEl.innerHTML = `${RENFE_UI_ICO.clock} <span>${esc(flowNames[STATE.flow])} ${esc(dLabel)} en ${esc(stObj.short)} · ${filtered.length} tren${filtered.length === 1 ? "" : "es"}</span>`;
    }

    const togglePast = document.getElementById("toggle-past");
    if (togglePast) {
      if (isToday && pastCount > 0 && nextIdx !== -1) {
        togglePast.hidden = false;
        togglePast.textContent = STATE.showPast ? "Ocultar pasados" : `Mostrar ${pastCount} anteriores`;
      } else {
        togglePast.hidden = true;
      }
    }

    const listEl = document.getElementById("av-schedule-list");
    if (listEl) {
      if (!filtered.length) {
        let altSlug = null;
        let altCount = 0;
        for (const cand of Object.keys(STATIONS)) {
          if (cand === STATE.station) continue;
          const cnt = getStationTrains(cand, STATE.dateIso).filter((t) => matchTrain(t, STATE.flow, STATE.corridor, allStops)).length;
          if (cnt > altCount) {
            altCount = cnt;
            altSlug = cand;
          }
        }
        if (altSlug && altCount > 0) {
          listEl.innerHTML = `
            <div class="smart-switch-box">
              <div>
                <strong>En ${esc(stObj.name)} no paran trenes hacia ${esc(corridorLabels[STATE.corridor])}.</strong>
                <div class="list-meta smart-switch-sub">Tienes <strong>${altCount} tren${altCount === 1 ? "" : "es"}</strong> disponibles en <strong>${esc(STATIONS[altSlug].name)}</strong>.</div>
              </div>
              <button type="button" class="smart-switch-btn" data-jump-station="${altSlug}">Ver ${altCount} tren${altCount === 1 ? "" : "es"} en ${esc(STATIONS[altSlug].short)}</button>
            </div>
          `;
        } else {
          listEl.innerHTML = `<p class="list-meta">No hay circulaciones programadas para esta combinación de estación, sentido y fecha.</p>`;
        }
      } else {
        listEl.innerHTML = filtered
          .map(({ t, matchedStop }, idx) => {
            const isPast = isToday && t.sort_min < now.minutes;
            const isNext = isToday && idx === nextIdx;
            const isFollowing = isToday && nextIdx !== -1 && idx === nextIdx + 1;
            const hidePast = isPast && !STATE.showPast && nextIdx !== -1;

            const trainKey = `${STATE.station}|${STATE.dateIso}|${t.prod}|${t.num}|${t.dep}`;
            const isOpen = STATE.openTrains.has(trainKey);
            const cls = [
              "train-row",
              (arriveByMin !== null && idx === recIdx) ? "is-recommended" : "",
              (arriveByMin === null && isNext) ? "is-next" : "",
              isFollowing ? "is-following" : "",
              isPast ? "is-past" : "",
              hidePast ? "is-hidden" : "",
              isOpen ? "is-open" : "",
            ].filter(Boolean).join(" ");

            const origName = (allStops[t.orig_id] && allStops[t.orig_id].name) || t.orig_id;
            const destName = (allStops[t.dest_id] && allStops[t.dest_id].name) || t.dest_id;
            const isArrView = STATE.flow === "arr" || (STATE.flow === "all" && t.is_term);
            const peerCity = cityKeyFromStop(isArrView ? origName : destName);

            const leftTime = isArrView ? t.arr : t.dep;
            const rightTime = isArrView ? t.orig_dep : t.dest_arr;
            const headline = isArrView
              ? `Procede de ${origName} (${rightTime})`
              : `→ ${rightTime} ${destName}`;

            let viaNote = "";
            if (matchedStop && ((isArrView && matchedStop.sid !== t.orig_id) || (!isArrView && matchedStop.sid !== t.dest_id))) {
              viaNote = ` · Paso por ${matchedStop.name}: ${matchedStop.hm}`;
            }

            const isRec = arriveByMin !== null && idx === recIdx;
            const durTxt = formatDur(isArrView ? t.dur_from_orig : t.dur_to_dest);
            let badge = durTxt ? `<span class="t-badge dur">${esc(durTxt)}</span>` : "";
            if (isRec) {
              const arrM = getTargetArrivalMin(t, matchedStop, STATE.flow) || arriveByMin;
              badge = `<span class="t-badge rec">Ideal · +${Math.max(0, arriveByMin - arrM)}m</span>`;
            } else if (isNext) badge = `<span class="t-badge next">Próximo</span>`;
            else if (isFollowing) badge = `<span class="t-badge following">Siguiente</span>`;

            const pathArr = Array.isArray(t.path) ? t.path : [];
            const stopsHtml = pathArr
              .map(([sid, hm], sIdx) => {
                const st = allStops[sid] || { name: sid };
                const isEnd = sIdx === 0 || sIdx === pathArr.length - 1;
                const isElche = sIdx === t.elche_idx;
                const mapLink = st.lat && st.lon
                  ? `<a class="stop-map" href="https://www.google.com/maps/search/?api=1&query=${st.lat},${st.lon}" target="_blank" rel="noopener">${RENFE_UI_ICO.pin} Maps</a>`
                  : "";
                return `<li class="stop-item${isEnd ? " is-endpoint" : ""}${isElche ? " is-elche-stop" : ""}">
                  <span class="stop-time">${esc(hm)}</span>
                  <span class="stop-dot" aria-hidden="true"></span>
                  <span class="stop-name">${esc(st.name || sid)}${isElche ? " · Tu estación" : ""}</span>
                  ${mapLink}
                </li>`;
              })
              .join("");

            return `
              <div class="${cls}">
                <button type="button" class="t-main" data-train-key="${esc(trainKey)}" data-peer-city="${esc(peerCity)}" aria-expanded="${isOpen ? "true" : "false"}">
                  <div class="t-journey">
                    <div class="t-times">
                      <span class="t-dep">${esc(leftTime)}</span>
                      <span class="prod-pill ${prodClass(t.prod)}">${esc(t.prod)}</span>
                      <span class="t-dest-name">${esc(headline)}</span>
                    </div>
                    <div class="t-sub">Tren ${esc(t.num)}${durTxt ? ` · ${esc(durTxt)}` : ""}${esc(viaNote)} · Parada Elche: ${esc(t.arr)} / ${esc(t.dep)}</div>
                  </div>
                  <div class="t-right">
                    ${badge}
                    <span class="t-exp-hint"><span>Paradas</span><span class="t-chev" aria-hidden="true">${RENFE_UI_ICO.chevron}</span></span>
                  </div>
                </button>
                <div class="t-drawer"${isOpen ? "" : " hidden"}>
                  <ol class="stop-timeline">${stopsHtml}</ol>
                  ${STATE.station === "elche-av" ? buildR4Html(t, isArrView, STATE.dateIso, "drawer") : ""}
                  <div class="drawer-actions">
                    <a class="drawer-act-btn" href="${buildCalInfo(`${t.prod} ${t.num} (${isArrView ? origName : stObj.short} → ${isArrView ? stObj.short : destName})`, STATE.dateIso, isArrView ? t.orig_dep : t.dep, isArrView ? t.arr : t.dest_arr, isArrView ? origName : stObj.name, isArrView ? stObj.name : destName, `${t.prod} ${t.num} · Parada Elche: ${t.arr}/${t.dep}`, `${BASE_URL}/alta-velocidad/`).gcalUrl}" target="_blank" rel="noopener">${RENFE_UI_ICO.cal_plus} Google Calendar</a>
                    <button type="button" class="drawer-act-btn" data-ics-payload="${escAttr(JSON.stringify(buildCalInfo(`${t.prod} ${t.num} (${isArrView ? origName : stObj.short} → ${isArrView ? stObj.short : destName})`, STATE.dateIso, isArrView ? t.orig_dep : t.dep, isArrView ? t.arr : t.dest_arr, isArrView ? origName : stObj.name, isArrView ? stObj.name : destName, `${t.prod} ${t.num} · Parada Elche: ${t.arr}/${t.dep}`, `${BASE_URL}/alta-velocidad/`)))}">${RENFE_UI_ICO.calendar} Archivo .ics (Apple/Outlook)</button>
                  </div>
                </div>
              </div>
            `;
          })
          .join("");
      }
    }
    renderWeather();
    renderAlertsBanner();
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
        let best = "elche-av";
        let minKm = Infinity;
        for (const [slug, info] of Object.entries(STATIONS)) {
          const d = haversineKm(latitude, longitude, info.lat, info.lon);
          if (d < minKm) {
            minKm = d;
            best = slug;
          }
        }
        STATE.station = best;
        localStorage.setItem(STORAGE_AV_STATION, best);
        const distStr = minKm < 1 ? `${Math.round(minKm * 1000)} m` : `${minKm.toFixed(1).replace(".", ",")} km`;
        if (statusEl) statusEl.textContent = `${STATIONS[best].short} (${distStr})`;
        STATE.focusedCity = null;
        STATE.openTrains.clear();
        render();
      },
      () => {
        if (statusEl) statusEl.textContent = "GPS sin permiso";
      },
      { enableHighAccuracy: false, timeout: 7000, maximumAge: 120000 }
    );
  }

  function bindEvents() {
    const listEl = document.getElementById("av-schedule-list");
    if (listEl) {
      listEl.addEventListener("click", (e) => {
        const target = e.target instanceof Element ? e.target : e.target && e.target.parentElement;
        if (!target || target.closest("a")) return;

        const icsBtn = target.closest("[data-ics-payload]");
        if (icsBtn) {
          try { downloadIcs(JSON.parse(icsBtn.dataset.icsPayload)); } catch (_) {}
          return;
        }
        const jumpBtn = target.closest("[data-jump-station]");
        if (jumpBtn) {
          STATE.station = jumpBtn.dataset.jumpStation;
          localStorage.setItem(STORAGE_AV_STATION, STATE.station);
          STATE.focusedCity = null;
          STATE.openTrains.clear();
          render();
          return;
        }

        const btn = target.closest("[data-train-key]");
        if (!btn) return;
        const key = btn.dataset.trainKey || "";
        const row = btn.closest(".train-row");
        const drawer = row ? row.querySelector(".t-drawer") : null;
        if (!drawer) return;
        const openNow = drawer.hasAttribute("hidden");
        if (openNow) {
          STATE.openTrains.add(key);
          if (btn.dataset.peerCity) STATE.focusedCity = btn.dataset.peerCity;
        } else {
          STATE.openTrains.delete(key);
          if (STATE.openTrains.size === 0) STATE.focusedCity = null;
        }
        btn.setAttribute("aria-expanded", openNow ? "true" : "false");
        if (row) row.classList.toggle("is-open", openNow);
        if (openNow) drawer.removeAttribute("hidden");
        else drawer.setAttribute("hidden", "");
        renderWeather();
      });
    }

    document.querySelectorAll("[data-av-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = PRESETS[btn.dataset.avPreset];
        if (!p) return;
        STATE.station = p.station;
        STATE.flow = p.flow;
        STATE.corridor = p.corridor;
        STATE.focusedCity = null;
        localStorage.setItem(STORAGE_AV_STATION, STATE.station);
        STATE.showPast = false;
        STATE.openTrains.clear();
        render();
      });
    });

    document.querySelectorAll("[data-av-station]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.station = btn.dataset.avStation;
        STATE.focusedCity = null;
        localStorage.setItem(STORAGE_AV_STATION, STATE.station);
        STATE.showPast = false;
        STATE.openTrains.clear();
        render();
      });
    });

    document.querySelectorAll("[data-av-flow]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.flow = btn.dataset.avFlow;
        STATE.focusedCity = null;
        STATE.showPast = false;
        STATE.openTrains.clear();
        render();
      });
    });

    document.querySelectorAll("[data-av-corridor]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.corridor = btn.dataset.avCorridor;
        STATE.focusedCity = null;
        STATE.showPast = false;
        STATE.openTrains.clear();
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

    const arriveInput = document.getElementById("av-arrive-by");
    if (arriveInput) {
      arriveInput.addEventListener("change", () => {
        STATE.arriveBy = arriveInput.value || "";
        render();
      });
    }
    document.querySelectorAll("[data-av-arrive-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const v = btn.dataset.avArrivePreset;
        STATE.arriveBy = STATE.arriveBy === v ? "" : v;
        render();
      });
    });
    const arriveClear = document.getElementById("av-arrive-clear");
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
    if (backTop) backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  updateClock();
  bindEvents();

  fetch("/data/weather_c1.json", { cache: "no-cache" })
    .then((r) => (r.ok ? r.json() : null))
    .then((w) => {
      if (w && w.cities) {
        STATE.weather = w;
        renderWeather();
      }
    })
    .catch(() => {});
  setInterval(() => {
    fetch("/data/weather_c1.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((w) => {
        if (w && w.cities) {
          STATE.weather = w;
          renderWeather();
        }
      })
      .catch(() => {});
  }, 900000);

  function loadAlerts() {
    fetch("/data/alerts.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((a) => {
        if (a && Array.isArray(a.alerts)) {
          STATE.alerts = a.alerts;
          STATE.alertsUpdatedAt = a.updated_at || "";
          const hasRel = a.alerts.some((x) => x.scope === "all" || x.scope === "av");
          if (hasRel && !STATE.alertsDismissed) STATE.alertsOpen = true;
          renderAlertsBanner();
        }
      })
      .catch(() => {});
  }
  loadAlerts();
  setInterval(loadAlerts, 300000);

  let avTimer = null;
  function loadAvSchedule() {
    fetch(DATA_URL, { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then((json) => {
        STATE.data = json;
        STATE.isOffline = false;
        try {
          localStorage.setItem(STORAGE_AV_OFFLINE, JSON.stringify({ savedAt: new Date().toISOString(), data: json }));
        } catch (_) {}
        render();
        if (!avTimer) avTimer = setInterval(() => render(), 20000);
      })
      .catch(() => {
        try {
          const raw = localStorage.getItem(STORAGE_AV_OFFLINE);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && parsed.data) {
              STATE.data = parsed.data;
              STATE.isOffline = true;
              STATE.cachedAt = parsed.savedAt || "";
              render();
              if (!avTimer) avTimer = setInterval(() => render(), 20000);
            }
          }
        } catch (_) {}
      });
  }
  loadAvSchedule();
  window.addEventListener("online", () => { loadAvSchedule(); loadAlerts(); });
  window.addEventListener("offline", () => { if (STATE.data) { STATE.isOffline = true; renderAlertsBanner(); } });
})();
"""


def _write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _prod_cls(prod: str) -> str:
    p = prod.lower()
    if "avlo" in p:
        return "prod-avlo"
    if "avant" in p:
        return "prod-avant"
    if "ave" in p:
        return "prod-ave"
    if "intercity" in p:
        return "prod-intercity"
    return "prod-regional"


from av_seo_pages import AV_SEO_PAGES, ssr_match_corridor


def _render_ssr_trains(trains: list[dict], all_stops: dict) -> str:
    rows = []
    for t in trains:
        if t.get("is_term"):
            continue
        dest_name = all_stops.get(t["dest_id"], {}).get("name", t["dest_id"])
        key = f"ssr-av-{t['prod']}-{t['num']}-{t['dep']}"
        stops_li = []
        for idx, (sid, hm) in enumerate(t.get("path", [])):
            st = all_stops.get(sid, {"name": sid})
            is_end = idx == 0 or idx == len(t["path"]) - 1
            is_elx = idx == t.get("elche_idx", -1)
            map_a = (
                f'<a class="stop-map" href="https://www.google.com/maps/search/?api=1&query={st["lat"]},{st["lon"]}" target="_blank" rel="noopener">{ICONS["pin"]} Maps</a>'
                if st.get("lat") and st.get("lon")
                else ""
            )
            cls_li = "stop-item" + (" is-endpoint" if is_end else "") + (" is-elche-stop" if is_elx else "")
            label = f"{html.escape(st.get('name', sid))}{' · Tu estación' if is_elx else ''}"
            stops_li.append(
                f'<li class="{cls_li}"><span class="stop-time">{html.escape(hm)}</span>'
                f'<span class="stop-dot" aria-hidden="true"></span><span class="stop-name">{label}</span>{map_a}</li>'
            )
        rows.append(
            f'<div class="train-row">'
            f'<button type="button" class="t-main" data-train-key="{html.escape(key)}" aria-expanded="false">'
            f'<div class="t-journey"><div class="t-times">'
            f'<span class="t-dep">{html.escape(t["dep"])}</span>'
            f'<span class="prod-pill {_prod_cls(t["prod"])}">{html.escape(t["prod"])}</span>'
            f'<span class="t-dest-name">→ {html.escape(t["dest_arr"])} {html.escape(dest_name)}</span>'
            f'</div><div class="t-sub">Tren {html.escape(t["num"])} · Parada Elche: {html.escape(t["arr"])} / {html.escape(t["dep"])}</div></div>'
            f'<div class="t-right"><span class="t-exp-hint"><span>Paradas</span><span class="t-chev" aria-hidden="true">{ICONS["chevron"]}</span></span></div>'
            f'</button><div class="t-drawer" hidden><ol class="stop-timeline">{"".join(stops_li)}</ol></div></div>'
        )
    return "\n".join(rows) if rows else '<p class="list-meta">Consultando circulaciones programadas…</p>'


def _render_av_page(spec: dict, av_data: dict, active_date: str, build_ver: str, inline_head_boot: str, stations_cards: str) -> str:
    meta = av_data["meta"]
    all_stops = meta.get("all_stops", {})
    st_slug = spec["station"]
    corr = spec["corridor"]

    def count_dep(slug: str) -> list[dict]:
        st_b = av_data["stations"].get(slug, {})
        pid_b = st_b.get("by_date", {}).get(active_date)
        tr_b = st_b.get("patterns", {}).get(pid_b, []) if pid_b else []
        return [x for x in tr_b if not x.get("is_term")]

    cnt_av = len(count_dep("elche-av"))
    cnt_parc = len(count_dep("elx-parc"))
    cnt_carrus = len(count_dep("elx-carrus"))
    base_st_trains = count_dep(st_slug)
    ssr_trains = [t for t in base_st_trains if ssr_match_corridor(t, corr, all_stops)]
    cnt_ssr = len(ssr_trains)

    canonical = f"{BASE_URL}/{spec['slug']}/"
    title, desc = spec["title"], spec["desc"]

    crumbs = [{"@type": "ListItem", "position": 1, "name": "Renfe Elche", "item": f"{BASE_URL}/"}]
    if spec["slug"] == "alta-velocidad":
        crumbs.append({"@type": "ListItem", "position": 2, "name": spec["breadcrumb_name"], "item": canonical})
    else:
        crumbs.append({"@type": "ListItem", "position": 2, "name": "AVE y Media Distancia", "item": f"{BASE_URL}/alta-velocidad/"})
        crumbs.append({"@type": "ListItem", "position": 3, "name": spec["breadcrumb_name"], "item": canonical})

    owner_ref = {"@id": f"{BASE_URL}/#owner"}
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            OWNER_PERSON_SCHEMA,
            {"@type": "WebPage", "name": title, "description": desc, "url": canonical, "dateModified": meta["generated_at"], "inLanguage": "es-ES", "author": owner_ref, "copyrightHolder": owner_ref},
            {"@type": "BreadcrumbList", "itemListElement": crumbs},
            {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in spec["faqs"]]},
        ],
    }

    faq_html = "\n".join(f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in spec["faqs"])
    updated_human = meta["generated_at"].replace("T", " ")[:16]
    first_dep = ssr_trains[0]["dep"] if ssr_trains else "--:--"
    last_dep = ssr_trains[-1]["dep"] if ssr_trains else "--:--"

    act_p = lambda p: " active" if spec["preset"] == p else ""
    act_s = lambda s: " active" if st_slug == s else ""
    act_c = lambda c: " active" if corr == c else ""

    av_links = [
        ("/alta-velocidad/", "Todo AVE, Avlo y Media Distancia", "Buscador completo en las 3 estaciones de Elche"),
        ("/ave-elche-madrid/", "AVE y Avlo Elche ↔ Madrid", "Directos desde Elche AV (Matola) · ~2 h 15 min"),
        ("/tren-elche-valencia/", "Tren Elche ↔ València", "Intercity y Regional MD desde Elx Parc y Carrús"),
        ("/tren-elche-cartagena/", "Tren Elche ↔ Cartagena", "Directo a Balsicas-Mar Menor, Torre-Pacheco y Cartagena"),
        ("/ave-elche-albacete-cuenca/", "AVE Elche ↔ Albacete y Cuenca", "Directos ~52 min Albacete · ~1h 25m Cuenca"),
        ("/tren-elche-orihuela/", "Tren Elche ↔ Orihuela", "Cercanías C-1 + Regional MD + Intercity"),
        ("/tren-elche-aeropuerto/", "Elche ↔ Aeropuerto ALC", "Conexión Bus R10/R11 y Cercanías + C-6"),
    ]
    av_cards_html = "\n".join(
        f'<a class="route-card" href="{href}">{ICONS["hsr" if "madrid" in href or "alta" in href else "train"]} {html.escape(lbl)}<small>{html.escape(sub)}</small></a>'
        for href, lbl, sub in av_links if href != f"/{spec['slug']}/"
    )

    return f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="theme-color" content="#0b1120">
{AUTH_META_TAGS}
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  <link rel="apple-touch-icon" href="/img/logo/logo_192.png">
  <link rel="manifest" href="/manifest.webmanifest">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_ES">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/img/logo/logo_large.png">
  {inline_head_boot}
  <link rel="stylesheet" href="/assets/style.css?v={build_ver}">
  <link rel="stylesheet" href="/assets/av_ld.css?v={build_ver}">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
  <div class="sticky-bar" id="sticky-bar" aria-hidden="true">
    <div class="sticky-inner">
      <div class="sticky-info">
        <span class="sticky-route" id="sticky-route">{html.escape(AV_STATIONS[st_slug]["short"])} · {html.escape(spec["breadcrumb_name"])}</span>
        <span class="sticky-next" id="sticky-next">{cnt_ssr} salidas hoy</span>
      </div>
      <a class="sticky-swap sticky-link-c1" href="/">{ICONS["train"]} Cercanías C-1</a>
    </div>
  </div>

  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-row">
        <a class="brand-link" href="/">
          <img class="brand-logo" src="/img/logo/logo_movil_64.png" alt="Elche Se Mueve" width="34" height="34">
          <span>Renfe Elche</span>
          <span class="c1-badge av-badge">AV · LD · MD</span>
        </a>
        <div class="top-actions">
          <button type="button" class="alerts-btn" id="alerts-toggle-btn" aria-expanded="false" aria-controls="alerts-box" title="Ver estado y avisos Adif / Renfe"><span class="alerts-dot"></span>{ICONS["bell"]}<span id="alerts-btn-txt">Avisos</span></button>
          <span class="live-clock" title="Hora oficial Madrid">{ICONS["clock"]} <span id="live-clock">--:--</span></span>
          <button type="button" class="icon-btn" id="theme-toggle" aria-label="Cambiar tema">{ICONS["moon"]}</button>
        </div>
      </div>

      <div class="service-switch" role="navigation" aria-label="Cambiar tipo de tren">
        <a class="svc-tab" href="/">
          <span class="svc-title">{ICONS["train"]} Cercanías C-1</span>
          <span class="svc-sub">Elx Parc y Carrús ↔ Alicante · Murcia</span>
        </a>
        <a class="svc-tab active-av" href="/alta-velocidad/" aria-current="page">
          <span class="svc-title">{ICONS["hsr"]} AVE · Avlo · Media Distancia</span>
          <span class="svc-sub">Elche AV y Centro ↔ Madrid · València</span>
        </a>
      </div>

      <h1>{html.escape(spec["h1"])}</h1>
      <p class="subtitle">{html.escape(spec["subtitle"])}</p>

      <nav class="quick-nav" aria-label="Accesos rápidos de Alta Velocidad y Media Distancia">
        <button type="button" class="qnav-link{act_p('av-all')}" data-av-preset="av-all">{ICONS["hsr"]} Todo Elche AV</button>
        <button type="button" class="qnav-link{act_p('mad-dep')}" data-av-preset="mad-dep">{ICONS["compass"]} Madrid</button>
        <button type="button" class="qnav-link{act_p('vlc-dep')}" data-av-preset="vlc-dep">{ICONS["train"]} València (Elx Parc)</button>
        <button type="button" class="qnav-link{act_p('mur-dep')}" data-av-preset="mur-dep">{ICONS["route"]} Murcia</button>
        <button type="button" class="qnav-link{act_p('ctg-dep')}" data-av-preset="ctg-dep">{ICONS["route"]} Cartagena (Elx Parc)</button>
        <button type="button" class="qnav-link{act_p('alc-dep')}" data-av-preset="alc-dep">{ICONS["station"]} Alicante</button>
      </nav>
    </div>
  </header>

  <main class="wrap" id="av-root" data-json-url="/data/horarios_av_ld.json?v={build_ver}" data-default-station="{st_slug}" data-default-corridor="{corr}" data-default-flow="dep">
    <div id="alerts-box" class="alerts-stack" hidden></div>
    <div id="notice-box" class="notice-banner" hidden></div>

    <section class="panel" aria-label="Buscador guiado de horarios">
      <div class="av-controls">
        <div>
          <div class="step-head">
            <span class="step-label">{ICONS["station"]} 1 · Elige estación en Elche</span>
            <div>
              <button type="button" class="chip-btn gps-btn" id="gps-btn" title="Detectar estación más cercana por GPS">{ICONS["crosshair"]} Más cercana</button>
              <span class="gps-status" id="gps-status" aria-live="polite"></span>
            </div>
          </div>
          <div class="av-station-grid" role="tablist" aria-label="Estación en Elche">
            <button type="button" class="av-st-btn{act_s('elche-av')}" data-av-station="elche-av">
              <span class="av-st-top"><strong>{ICONS["hsr"]} Elche AV (Matola)</strong><span class="av-st-count" data-st-count="elche-av">{cnt_av} trenes</span></span>
              <small>AVE · Avlo · Avant (Madrid, Alicante, Murcia)</small>
            </button>
            <button type="button" class="av-st-btn{act_s('elx-parc')}" data-av-station="elx-parc">
              <span class="av-st-top"><strong>{ICONS["train"]} Elx Parc</strong><span class="av-st-count" data-st-count="elx-parc">{cnt_parc} trenes</span></span>
              <small>Intercity · Regional MD (València, Cartagena)</small>
            </button>
            <button type="button" class="av-st-btn{act_s('elx-carrus')}" data-av-station="elx-carrus">
              <span class="av-st-top"><strong>{ICONS["train"]} Elx Carrús</strong><span class="av-st-count" data-st-count="elx-carrus">{cnt_carrus} trenes</span></span>
              <small>Regional MD (Corredor Levante - Sureste)</small>
            </button>
          </div>
        </div>

        <div class="flow-date-row">
          <div>
            <div class="step-head"><span class="step-label">{ICONS["swap"]} 2 · Sentido del viaje</span></div>
            <div class="flow-bar" role="tablist" aria-label="Sentido de consulta">
              <button type="button" class="flow-btn active" data-av-flow="dep">{ICONS["dep"]} Salidas</button>
              <button type="button" class="flow-btn" data-av-flow="arr">{ICONS["arr"]} Llegadas</button>
              <button type="button" class="flow-btn" data-av-flow="all">{ICONS["swap"]} Todos</button>
            </div>
          </div>

          <div>
            <div class="step-head"><span class="step-label">{ICONS["calendar"]} 3 · Fecha de consulta</span></div>
            <div class="date-inline" aria-label="Fecha">
              <button type="button" class="chip-btn active" data-day-btn="today">Hoy</button>
              <button type="button" class="chip-btn" data-day-btn="tomorrow">Mañana</button>
              <input type="date" id="date-picker" class="date-input" value="{active_date}" min="{meta['valid_from']}" max="{meta['valid_to']}" aria-label="Elegir fecha">
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="next-board" id="next-train-box" aria-live="polite">
      <div>
        <div class="board-kicker"><span class="pulse-dot"></span>{html.escape(spec["kicker"])}</div>
        <div class="board-times">
          <span class="board-dep">{html.escape(first_dep)}</span>
          <span class="board-arrow">━━●</span>
          <span class="board-arr">{html.escape(last_dep)}</span>
        </div>
        <div class="board-meta">{html.escape(spec["board_sub"])}</div>
      </div>
      <div class="board-actions">
        <div class="board-countdown">{cnt_ssr} salidas hoy</div>
      </div>
    </section>

    <section class="weather-strip" id="weather-strip" aria-label="El tiempo en ruta" hidden>
      <div class="weather-head">
        <span class="weather-title" id="weather-title">Tiempo en tu viaje</span>
        <span class="weather-updated" id="weather-updated"></span>
      </div>
      <div class="weather-grid" id="weather-grid"></div>
    </section>

    <section class="panel" aria-label="Horarios y filtros por destino">
      <div class="list-header">
        <h2 class="list-title" id="list-title">{ICONS["clock"]} <span>{html.escape(spec["list_label"])} · {cnt_ssr} trenes</span></h2>
        <button type="button" class="past-toggle" id="toggle-past" hidden>Mostrar anteriores</button>
      </div>

      <div class="corridor-chips" role="tablist" aria-label="Filtrar por destino o procedencia">
        <button type="button" class="chip-btn{act_c('all')}" data-av-corridor="all">Todos ({len(base_st_trains)})</button>
        <button type="button" class="chip-btn{act_c('madrid')}" data-av-corridor="madrid">Madrid</button>
        <button type="button" class="chip-btn{act_c('valencia')}" data-av-corridor="valencia">València</button>
        <button type="button" class="chip-btn{act_c('alicante')}" data-av-corridor="alicante">Alicante</button>
        <button type="button" class="chip-btn{act_c('murcia')}" data-av-corridor="murcia">Murcia</button>
        <button type="button" class="chip-btn{act_c('cartagena')}" data-av-corridor="cartagena">Cartagena</button>
        <button type="button" class="chip-btn{act_c('norte')}" data-av-corridor="norte">Burgos / Valladolid</button>
        <button type="button" class="chip-btn{act_c('lorca')}" data-av-corridor="lorca">Lorca</button>
      </div>

      <div class="arrive-bar" aria-label="Planificar hora límite de llegada">
        <span class="arrive-label">{ICONS["clock"]} Llegar antes de:</span>
        <input type="time" id="av-arrive-by" class="time-input" step="300" aria-label="Hora límite de llegada">
        <button type="button" class="chip-btn chip-sm" data-av-arrive-preset="09:00">09:00</button>
        <button type="button" class="chip-btn chip-sm" data-av-arrive-preset="11:00">11:00</button>
        <button type="button" class="chip-btn chip-sm" data-av-arrive-preset="15:00">15:00</button>
        <button type="button" class="chip-btn chip-sm" data-av-arrive-preset="20:00">20:00</button>
        <button type="button" class="chip-btn chip-sm arrive-clear" id="av-arrive-clear" hidden>{ICONS["close"]} Quitar</button>
      </div>

      <div class="train-list" id="av-schedule-list">
        {_render_ssr_trains(ssr_trains, all_stops)}
      </div>
      <div class="note-box" id="route-note">{html.escape(AV_STATIONS[st_slug]["note"])}</div>
    </section>

    <section class="panel" aria-label="Rutas directas de AVE y Media Distancia desde Elche">
      <h2 class="section-title">{ICONS["route"]} Rutas directas de AVE y Media Distancia en Elche</h2>
      <div class="route-links">
        {av_cards_html}
      </div>
    </section>

    <section class="panel" aria-label="Cómo llegar a Elche AV en Matola">
      <h2 class="section-title">{ICONS["bus"]} Cómo llegar a la estación Elche AV (Matola) desde el centro</h2>
      <div class="access-grid">
        <div class="access-card">
          <div>
            <h3>{ICONS["bus"]} Autobús Línea R4</h3>
            <p>Conecta el casco urbano (Renfe-Carrús, Barxell y CC Carrefour) con la puerta de <strong>Estación Elche AV</strong> y Algoda-Matola, con salidas coordinadas en franja diurna y nocturna.</p>
          </div>
          <div class="access-actions">
            <a class="access-btn" href="https://elchesemueve.com/linea-r4-autobuses-urbanos-elche" target="_blank" rel="noopener">{ICONS["route"]} Horarios Línea R4</a>
            <a class="access-btn secondary" href="https://elchesemueve.es/autobuses" target="_blank" rel="noopener">Mapa buses Elche</a>
          </div>
        </div>

        <div class="access-card">
          <div>
            <h3>{ICONS["taxi"]} Taxi oficial Elche (24 h)</h3>
            <p>Parada de taxis junto al vestíbulo de llegadas de Elche AV. El trayecto entre el centro de Elche y la terminal de Matola dura unos <strong>12–15 minutos</strong> (~8 km).</p>
          </div>
          <div class="access-actions">
            <a class="access-btn" href="tel:+34965427777">{ICONS["phone"]} Llamar 965 42 77 77</a>
            <a class="access-btn secondary" href="https://www.radiotaxielche.es" target="_blank" rel="noopener">Web Radio Taxi</a>
          </div>
        </div>

        <div class="access-card">
          <div>
            <h3>{ICONS["car"]} Coche y aparcamiento</h3>
            <p>Acceso rápido desde Elche por <strong>CV-875 (Camino de Castilla / Matola)</strong> o autovía A-7 (salida Elche Oeste / Crevillent). Dispone de vial de subida/bajada rápida y parking.</p>
          </div>
          <div class="access-actions">
            <a class="access-btn" href="https://www.google.com/maps/dir/?api=1&destination=38.2455100,-0.7667500" target="_blank" rel="noopener">{ICONS["pin"]} Cómo llegar en Maps</a>
          </div>
        </div>
      </div>
      {render_r4_guide_details()}
    </section>

    <section class="panel" aria-label="Cercanías Línea C-1">
      <h2 class="section-title">{ICONS["train"]} ¿Buscas el Cercanías Línea C-1 cada 30-60 min?</h2>
      <div class="route-links">
        <a class="route-card" href="/elche-alicante/">Elche → Alicante<small>Cercanías C-1 · Elx Parc y Carrús</small></a>
        <a class="route-card" href="/alicante-elche/">Alicante → Elche<small>Cercanías C-1 · Alacant Terminal</small></a>
        <a class="route-card" href="/elche-murcia/">Elche → Murcia del Carmen<small>Cercanías C-1 · Directo</small></a>
        <a class="route-card" href="/murcia-elche/">Murcia del Carmen → Elche<small>Cercanías C-1 · Directo</small></a>
      </div>
    </section>

    <section class="panel" aria-label="Estaciones en Elche">
      <h2 class="section-title">{ICONS["station"]} Las 3 estaciones ferroviarias de Elche</h2>
      <div class="stations-grid">
        {stations_cards}
      </div>
    </section>

    <section class="panel" aria-label="Preguntas frecuentes">
      <h2 class="section-title">{ICONS["help"]} Preguntas frecuentes · {html.escape(spec["breadcrumb_name"])}</h2>
      {faq_html}
    </section>
  </main>

  <button type="button" class="back-top" id="back-to-top" aria-label="Volver arriba" title="Volver arriba">{ICONS["arrow_up"]}</button>

  <footer>
    <div class="footer-links">
      <a href="/">Cercanías Elche C-1</a>
      <a href="/alta-velocidad/">AVE y Media Distancia</a>
      <a href="/ave-elche-madrid/">AVE Elche - Madrid</a>
      <a href="/tren-elche-valencia/">Tren Elche - València</a>
      <a href="/tren-elche-cartagena/">Tren Elche - Cartagena</a>
      <a href="https://elchesemueve.com" target="_blank" rel="noopener">Elche Se Mueve</a>
      <a href="https://elchesemueve.es" target="_blank" rel="noopener">Agenda Cultural Elche</a>
    </div>
    <div>Datos oficiales GTFS Renfe Operadora (AV · LD · MD) · Vigencia {meta['valid_from']} a {meta['valid_to']} · Actualizado {updated_human}</div>
    {FOOTER_SIGNATURE_HTML}
  </footer>

  <script src="/assets/ga.js?v={build_ver}" defer></script>
  <script src="/assets/av_ld.js?v={build_ver}" defer></script>
  <script src="/assets/live_ux.js?v={build_ver}" defer></script>
</body>
</html>
"""


def build_av_section(av_json_path: Path, out_dir: Path, today_iso: str, build_ver: str, inline_head_boot: str) -> bool:
    if not av_json_path.exists():
        return False

    av_data = json.loads(av_json_path.read_text(encoding="utf-8"))
    meta = av_data["meta"]

    pub_json = out_dir / "data" / "horarios_av_ld.json"
    pub_json.parent.mkdir(parents=True, exist_ok=True)
    tmp_json = pub_json.with_suffix(".json.tmp")
    shutil.copy2(av_json_path, tmp_json)
    os.replace(tmp_json, pub_json)

    _write_atomic(out_dir / "assets" / "av_ld.css", AUTH_BANNER_CSS_JS + AV_LD_CSS.strip() + "\n")
    _write_atomic(out_dir / "assets" / "av_ld.js", AUTH_BANNER_CSS_JS + JS_ICONS_CONST + "\n" + AV_LD_JS.strip() + "\n")

    active_date = today_iso if meta["valid_from"] <= today_iso <= meta["valid_to"] else meta["valid_from"]

    stations_cards = "\n".join(
        f'<div class="station-card"><strong>{ICONS[st["icon"]]} {html.escape(st["name"])} ({st["code"]})</strong>'
        f'<div class="st-services-sub">{html.escape(st["services"])}</div>'
        f'<a href="{st["maps"]}" target="_blank" rel="noopener">{ICONS["pin"]} Abrir ubicación en Maps</a></div>'
        for st in AV_STATIONS.values()
    )

    for page_spec in AV_SEO_PAGES:
        html_doc = enhance_page_design(_render_av_page(page_spec, av_data, active_date, build_ver, inline_head_boot, stations_cards), "av")
        _write_atomic(out_dir / page_spec["slug"] / "index.html", html_doc)

    return True
