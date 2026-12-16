#!/usr/bin/env python3
"""CSS y JS dedicados para el Modo Teleindicador Adif (/pantalla/) 100% compatibles con CSP."""

PANTALLA_CSS = r"""
:root {
  --k-bg: #050a14;
  --k-panel: #0b1324;
  --k-panel-2: #101b33;
  --k-border: #1e2d4a;
  --k-amber: #fbbf24;
  --k-text: #f8fafc;
  --k-muted: #94a3b8;
  --k-green: #34d399;
  --k-blue: #38bdf8;
  --k-rose: #fb7185;
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  min-height: 100vh;
  background: radial-gradient(circle at 15% 0%, #0f1d3a 0%, var(--k-bg) 60%);
  color: var(--k-text);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
body.kiosk-body {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.k-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
  padding: 14px 22px;
  background: rgba(9, 16, 32, 0.94);
  border-bottom: 2px solid var(--k-border);
}
.k-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  text-decoration: none;
  color: var(--k-text);
}
.k-brand img {
  width: 42px;
  height: 42px;
  border-radius: 10px;
}
.k-brand-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 850;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--k-green);
}
.k-live-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--k-green);
  box-shadow: 0 0 0 4px rgba(52, 211, 153, 0.22);
  animation: kPulse 1.8s infinite;
}
@keyframes kPulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.45; }
}
.k-brand-title {
  margin: 2px 0 0;
  font-size: 1.22rem;
  font-weight: 900;
  letter-spacing: -0.01em;
}
.k-top-right {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}
.k-weather-strip {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.k-wx-pill {
  padding: 5px 10px;
  border-radius: 8px;
  background: var(--k-panel-2);
  border: 1px solid var(--k-border);
  font-size: 0.78rem;
  font-weight: 750;
  color: #e2e8f0;
  font-variant-numeric: tabular-nums;
}
.k-clock-box {
  padding: 7px 14px;
  border-radius: 10px;
  background: #02060d;
  border: 1.5px solid rgba(251, 191, 36, 0.45);
  color: var(--k-amber);
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 1.45rem;
  font-weight: 900;
  letter-spacing: 0.04em;
  font-variant-numeric: tabular-nums;
}

.k-controls {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 10px 22px;
  background: rgba(11, 19, 36, 0.85);
  border-bottom: 1px solid var(--k-border);
}
.k-tabs, .k-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.k-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 13px;
  border-radius: 8px;
  border: 1px solid var(--k-border);
  background: var(--k-panel-2);
  color: var(--k-muted);
  font: 750 0.8rem/1.2 inherit;
  cursor: pointer;
  text-decoration: none;
  transition: all 0.15s ease;
}
.k-btn:hover {
  color: var(--k-text);
  border-color: var(--k-blue);
}
.k-btn.is-active {
  background: rgba(56, 189, 248, 0.18);
  border-color: var(--k-blue);
  color: #ffffff;
}
.k-btn.is-rot-active {
  background: rgba(52, 211, 153, 0.18);
  border-color: var(--k-green);
  color: var(--k-green);
}

.k-main {
  flex: 1;
  padding: 16px 22px;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}
.k-main.is-single {
  grid-template-columns: 1fr;
}
@media (max-width: 1060px) {
  .k-main { grid-template-columns: 1fr; }
}
.k-board {
  display: flex;
  flex-direction: column;
  border-radius: 14px;
  background: var(--k-panel);
  border: 1.5px solid var(--k-border);
  overflow: hidden;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
}
.k-board.is-c1 { border-top: 4px solid #e11d48; }
.k-board.is-av { border-top: 4px solid #0284c7; }
.k-board-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 12px 16px;
  background: var(--k-panel-2);
  border-bottom: 1px solid var(--k-border);
}
.k-board-title {
  margin: 0;
  font-size: 1.02rem;
  font-weight: 850;
  display: flex;
  align-items: center;
  gap: 8px;
}
.k-board-tag {
  padding: 3px 9px;
  border-radius: 6px;
  font-size: 0.72rem;
  font-weight: 850;
  text-transform: uppercase;
  background: rgba(225, 29, 72, 0.22);
  color: #fda4af;
}
.k-board.is-av .k-board-tag {
  background: rgba(2, 132, 199, 0.24);
  color: #7dd3fc;
}

.k-table-wrap {
  width: 100%;
  overflow-x: auto;
}
.k-table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}
.k-table th {
  text-align: left;
  padding: 9px 14px;
  font-size: 0.71rem;
  font-weight: 850;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--k-muted);
  background: rgba(5, 10, 20, 0.55);
  border-bottom: 1px solid var(--k-border);
}
.k-table td {
  padding: 11px 14px;
  border-bottom: 1px solid rgba(30, 45, 74, 0.7);
  font-size: 0.95rem;
  vertical-align: middle;
}
.k-table tr:nth-child(even) td {
  background: rgba(255, 255, 255, 0.015);
}
.k-table tr.is-imminent td {
  background: rgba(251, 191, 36, 0.08);
}
.k-col-time {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 1.2rem !important;
  font-weight: 900;
  color: var(--k-amber);
  white-space: nowrap;
}
.k-tom-tag {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 6px;
  border-radius: 4px;
  font-size: 0.66rem;
  font-family: system-ui, sans-serif;
  background: rgba(148, 163, 184, 0.2);
  color: #cbd5e1;
  vertical-align: middle;
}
.k-prod {
  display: inline-block;
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 0.74rem;
  font-weight: 850;
  white-space: nowrap;
  background: rgba(225, 29, 72, 0.2);
  color: #fecdd3;
}
.k-prod.p-ave { background: rgba(2, 132, 199, 0.25); color: #bae6fd; }
.k-prod.p-avlo { background: rgba(139, 92, 246, 0.26); color: #ddd6fe; }
.k-prod.p-md { background: rgba(16, 185, 129, 0.22); color: #a7f3d0; }
.k-dest {
  font-weight: 850;
  color: #ffffff;
}
.k-sub-note {
  display: block;
  margin-top: 2px;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--k-muted);
}
.k-st-pill {
  padding: 3px 8px;
  border-radius: 6px;
  background: rgba(148, 163, 184, 0.14);
  font-size: 0.78rem;
  font-weight: 750;
  color: #e2e8f0;
  white-space: nowrap;
}
.k-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.76rem;
  font-weight: 850;
  white-space: nowrap;
}
.k-st-ok { background: rgba(16, 185, 129, 0.18); color: var(--k-green); }
.k-st-now { background: rgba(251, 191, 36, 0.24); color: var(--k-amber); animation: kPulse 1.1s infinite; }
.k-st-dly { background: rgba(245, 158, 11, 0.24); color: #fcd34d; }
.k-st-canc { background: rgba(244, 63, 94, 0.26); color: var(--k-rose); }

.k-dock {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 18px;
  padding: 12px 22px;
  background: #040811;
  border-top: 2px solid var(--k-border);
}
@media (max-width: 820px) {
  .k-dock { grid-template-columns: 1fr; }
}
.k-ticker-box {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}
.k-alert-row {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 0.86rem;
  font-weight: 700;
  color: #e2e8f0;
}
.k-alert-badge {
  padding: 3px 8px;
  border-radius: 5px;
  font-size: 0.7rem;
  font-weight: 850;
  text-transform: uppercase;
  background: rgba(56, 189, 248, 0.2);
  color: var(--k-blue);
  flex-shrink: 0;
}
.k-alert-badge.is-warn {
  background: rgba(245, 158, 11, 0.25);
  color: var(--k-amber);
}
.k-cultura-line {
  font-size: 0.79rem;
  color: var(--k-muted);
}
.k-cultura-line strong { color: #f1f5f9; }

.k-qr-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 14px 8px 8px;
  border-radius: 12px;
  background: var(--k-panel-2);
  border: 1.5px solid rgba(56, 189, 248, 0.38);
}
.k-qr-img {
  width: 74px;
  height: 74px;
  border-radius: 8px;
  background: #ffffff;
  padding: 4px;
  flex-shrink: 0;
}
.k-qr-title {
  font-size: 0.86rem;
  font-weight: 850;
  color: #ffffff;
}
.k-qr-sub {
  margin-top: 2px;
  font-size: 0.74rem;
  color: var(--k-muted);
  max-width: 225px;
  line-height: 1.32;
}
.k-qr-url {
  margin-top: 3px;
  font-size: 0.74rem;
  font-weight: 850;
  color: var(--k-amber);
}
"""

PANTALLA_JS = r"""
(() => {
  const root = document.getElementById("kiosk-root");
  if (!root) return;

  const params = new URLSearchParams(location.search);
  const STATE = {
    view: params.get("estacion") || "todas",
    rotate: params.get("rotar") === "1",
    c1: null,
    av: null,
    live: null,
    alerts: [],
    weather: null,
    cultura: [],
    wakeLock: null,
  };

  const VIEWS_ORDER = ["todas", "parc", "carrus", "av"];

  function esc(v) {
    return String(v || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function madridNow() {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Madrid",
      year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false
    }).formatToParts(new Date());
    const m = {};
    parts.forEach((p) => { m[p.type] = p.value; });
    const h = m.hour === "24" ? "00" : m.hour;
    const todayDt = new Date(`${m.year}-${m.month}-${m.day}T12:00:00Z`);
    todayDt.setUTCDate(todayDt.getUTCDate() + 1);
    return {
      iso: `${m.year}-${m.month}-${m.day}`,
      tomIso: todayDt.toISOString().slice(0, 10),
      hms: `${h}:${m.minute}:${m.second}`,
      mins: parseInt(h, 10) * 60 + parseInt(m.minute, 10),
    };
  }

  function parseHm(hm) {
    if (!hm || hm.indexOf(":") === -1) return 0;
    const [h, m] = hm.split(":").map(Number);
    return h * 60 + m;
  }

  function fmtHm(mins) {
    const m = ((mins % 1440) + 1440) % 1440;
    return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
  }

  function prodCls(p) {
    const low = String(p || "").toLowerCase();
    if (low.includes("avlo")) return "k-prod p-avlo";
    if (low.includes("ave") || low.includes("avant")) return "k-prod p-ave";
    if (low.includes("c-1") || low.includes("cercan")) return "k-prod";
    return "k-prod p-md";
  }

  function updateClock() {
    const el = document.getElementById("k-live-clock");
    if (el) el.textContent = madridNow().hms;
  }

  function getC1Day(routeKey, dateIso) {
    if (!STATE.c1 || !STATE.c1.routes || !STATE.c1.routes[routeKey]) return [];
    const r = STATE.c1.routes[routeKey];
    const pid = (r.by_date && r.by_date[dateIso]) || (r.by_date ? Object.values(r.by_date)[0] : "");
    return (pid && r.patterns && r.patterns[pid]) || [];
  }

  function getAvDay(stSlug, dateIso) {
    if (!STATE.av || !STATE.av.stations || !STATE.av.stations[stSlug]) return [];
    const s = STATE.av.stations[stSlug];
    const pid = (s.by_date && s.by_date[dateIso]) || (s.by_date ? Object.values(s.by_date)[0] : "");
    return (pid && s.patterns && s.patterns[pid]) || [];
  }

  function statusBadge(depHm, isTom, stopSlug, num5) {
    const now = madridNow();
    const stopsMap = (STATE.live && STATE.live.stops && STATE.live.stops[stopSlug]) || {};
    const numsMap = (STATE.live && STATE.live.nums) || {};
    const rt = !isTom ? (stopsMap[depHm] || (num5 ? numsMap[num5] : null)) : null;

    if (rt && rt.s === "canceled") {
      return { html: '<span class="k-status k-st-canc">Suprimido</span>', imminent: false };
    }
    const dMin = rt ? (rt.d || 0) : 0;
    const effM = parseHm(depHm) + dMin;
    const diff = isTom ? (1440 - now.mins + effM) : (effM - now.mins);

    if (!isTom && diff <= 1 && diff >= -2) {
      return { html: '<span class="k-status k-st-now">En andén · Sale</span>', imminent: true };
    }
    if (!isTom && dMin >= 2) {
      return { html: `<span class="k-status k-st-dly">+${dMin}m · est. ${esc(rt.est || fmtHm(effM))}</span>`, imminent: diff <= 8 };
    }
    if (diff <= 15) {
      return { html: `<span class="k-status k-st-now">En ${diff} min</span>`, imminent: true };
    }
    if (!isTom && rt) {
      return { html: '<span class="k-status k-st-ok">En hora</span>', imminent: false };
    }
    if (diff < 60) {
      return { html: `<span class="k-status k-st-ok">En ${diff} min</span>`, imminent: false };
    }
    return { html: `<span class="k-status k-st-ok">${isTom ? "Programado" : "En hora"}</span>`, imminent: false };
  }

  function collectUrbanRows(filterSlug, limit) {
    const now = madridNow();
    const allStops = (STATE.av && STATE.av.meta && STATE.av.meta.all_stops) || {};
    const rows = [];

    for (const [dIso, isTom] of [[now.iso, false], [now.tomIso, true]]) {
      const pairs = filterSlug === "carrus"
        ? [["elx-carrus_alicante", "Alacant Terminal", "Elx Carrús", "elx-carrus"], ["elx-carrus_murcia", "Murcia del Carmen", "Elx Carrús", "elx-carrus"]]
        : [["elx-parc_alicante", "Alacant Terminal", "Elx Parc", "elx-parc"], ["elx-parc_murcia", "Murcia del Carmen", "Elx Parc", "elx-parc"]];

      pairs.forEach(([rKey, destName, stLabel, stSlug]) => {
        getC1Day(rKey, dIso).forEach((t) => {
          const m = parseHm(t.dep);
          if (!isTom && m < now.mins - 1) return;
          rows.push({
            sortKey: (isTom ? 1440 : 0) + m,
            dep: t.dep,
            isTom,
            prod: "Cercanías C-1",
            dest: destName,
            note: `Llegada ${t.arr} · ${t.dur} min`,
            stLabel,
            stSlug,
            num5: "",
          });
        });
      });

      const mdSlug = filterSlug === "carrus" ? "elx-carrus" : "elx-parc";
      const mdLabel = filterSlug === "carrus" ? "Elx Carrús" : "Elx Parc";
      getAvDay(mdSlug, dIso).forEach((t) => {
        if (t.is_term) return;
        const m = parseHm(t.dep);
        if (!isTom && m < now.mins - 1) return;
        const destName = (allStops[t.dest_id] && allStops[t.dest_id].name) || t.dest_id;
        rows.push({
          sortKey: (isTom ? 1440 : 0) + m,
          dep: t.dep,
          isTom,
          prod: t.prod,
          dest: destName,
          note: `Tren ${t.num} · Llegada ${t.dest_arr}`,
          stLabel: mdLabel,
          stSlug: mdSlug,
          num5: String(t.num || "").padStart(5, "0"),
        });
      });
    }

    rows.sort((a, b) => a.sortKey - b.sortKey);
    return rows.slice(0, limit);
  }

  function collectAvRows(limit) {
    const now = madridNow();
    const allStops = (STATE.av && STATE.av.meta && STATE.av.meta.all_stops) || {};
    const rows = [];

    for (const [dIso, isTom] of [[now.iso, false], [now.tomIso, true]]) {
      const dow = new Date(`${dIso}T12:00:00Z`).getUTCDay();
      const isWknd = dow === 0 || dow === 6;
      const minR4 = isWknd ? 510 : 465;
      const maxR4 = isWknd ? 1305 : 1335;

      getAvDay("elche-av", dIso).forEach((t) => {
        if (t.is_term) return;
        const m = parseHm(t.dep);
        if (!isTom && m < now.mins - 1) return;
        const destName = (allStops[t.dest_id] && allStops[t.dest_id].name) || t.dest_id;
        const hasR4 = m >= minR4 && m <= maxR4;
        const r4Txt = hasR4 ? `Bus R4 Centro ≤ ${fmtHm(m - 50)}` : `Taxi / Coche ~${fmtHm(m - 32)}`;
        rows.push({
          sortKey: (isTom ? 1440 : 0) + m,
          dep: t.dep,
          isTom,
          prod: `${t.prod} ${t.num}`,
          dest: destName,
          note: `Llegada destino ${t.dest_arr}`,
          stLabel: r4Txt,
          stSlug: "elche-av",
          num5: String(t.num || "").padStart(5, "0"),
        });
      });
    }

    rows.sort((a, b) => a.sortKey - b.sortKey);
    return rows.slice(0, limit);
  }

  function renderTableHtml(rows, col4Header) {
    if (!rows.length) {
      return `<p style="padding:16px;color:#94a3b8;margin:0">Cargando próximas circulaciones...</p>`;
    }
    const trs = rows.map((r) => {
      const st = statusBadge(r.dep, r.isTom, r.stSlug, r.num5);
      const tomHtml = r.isTom ? '<span class="k-tom-tag">Mañana</span>' : "";
      return `<tr class="${st.imminent ? "is-imminent" : ""}">
        <td class="k-col-time">${esc(r.dep)}${tomHtml}</td>
        <td><span class="${prodCls(r.prod)}">${esc(r.prod)}</span></td>
        <td><span class="k-dest">${esc(r.dest)}</span><span class="k-sub-note">${esc(r.note)}</span></td>
        <td><span class="k-st-pill">${esc(r.stLabel)}</span></td>
        <td>${st.html}</td>
      </tr>`;
    }).join("");

    return `<div class="k-table-wrap"><table class="k-table">
      <thead><tr><th>Salida</th><th>Servicio</th><th>Destino</th><th>${esc(col4Header)}</th><th>Estado</th></tr></thead>
      <tbody>${trs}</tbody>
    </table></div>`;
  }

  function renderBoards() {
    if (!STATE.c1 || !STATE.av) return;
    const main = document.getElementById("k-main-grid");
    if (!main) return;

    document.querySelectorAll("[data-k-view]").forEach((b) => {
      b.classList.toggle("is-active", b.dataset.kView === STATE.view);
    });
    const rotBtn = document.getElementById("k-rot-btn");
    if (rotBtn) rotBtn.classList.toggle("is-rot-active", STATE.rotate);

    if (STATE.view === "todas") {
      main.classList.remove("is-single");
      const urban = collectUrbanRows("parc", 7);
      const av = collectAvRows(7);
      main.innerHTML = `
        <section class="k-board is-c1">
          <div class="k-board-head">
            <h2 class="k-board-title">Estaciones Urbanas · Elx Parc y Carrús</h2>
            <span class="k-board-tag">Cercanías C-1 · MD · Intercity</span>
          </div>
          ${renderTableHtml(urban, "Estación")}
        </section>
        <section class="k-board is-av">
          <div class="k-board-head">
            <h2 class="k-board-title">Estación Alta Velocidad · Elche AV (Matola)</h2>
            <span class="k-board-tag">AVE · Avlo · Enlace Bus R4</span>
          </div>
          ${renderTableHtml(av, "Acceso Bus R4 / Taxi")}
        </section>`;
      return;
    }

    main.classList.add("is-single");
    if (STATE.view === "av") {
      const av = collectAvRows(10);
      main.innerHTML = `<section class="k-board is-av">
        <div class="k-board-head">
          <h2 class="k-board-title">Salidas Alta Velocidad · Estación Elche AV (Adif 03410)</h2>
          <span class="k-board-tag">AVE · Avlo · Avant</span>
        </div>
        ${renderTableHtml(av, "Hora recomendada Bus R4")}
      </section>`;
    } else {
      const isCarrus = STATE.view === "carrus";
      const rows = collectUrbanRows(isCarrus ? "carrus" : "parc", 10);
      const title = isCarrus
        ? "Salidas en Elx Carrús (Adif 62102 · Av. Llibertat)"
        : "Salidas en Elx Parc (Adif 62103 · Parque Municipal)";
      main.innerHTML = `<section class="k-board is-c1">
        <div class="k-board-head">
          <h2 class="k-board-title">${title}</h2>
          <span class="k-board-tag">Cercanías C-1 y Media Distancia</span>
        </div>
        ${renderTableHtml(rows, "Andén / Estación")}
      </section>`;
    }
  }

  function renderDockAndWeather() {
    const wxBox = document.getElementById("k-wx-strip");
    if (wxBox && STATE.weather && STATE.weather.cities) {
      const cities = STATE.weather.cities;
      const picks = [["elche", "Elche"], ["alicante", "Alicante"], ["murcia", "Murcia"], ["madrid", "Madrid"]];
      wxBox.innerHTML = picks
        .filter(([k]) => cities[k] && cities[k].temp !== undefined)
        .map(([k, lbl]) => `<span class="k-wx-pill">${lbl} ${Math.round(cities[k].temp)}°C</span>`)
        .join("");
    }

    const alertEl = document.getElementById("k-alert-row");
    if (alertEl) {
      if (STATE.alerts.length > 0) {
        const a = STATE.alerts[0];
        alertEl.innerHTML = `<span class="k-alert-badge is-warn">Aviso Adif/Renfe</span><span>${esc(a.text)}</span>`;
      } else {
        alertEl.innerHTML = `<span class="k-alert-badge">Estado Red</span><span>Circulación operando con normalidad en Cercanías C-1 (Elx Parc / Carrús) y Alta Velocidad Elche AV.</span>`;
      }
    }

    const cultEl = document.getElementById("k-cultura-line");
    if (cultEl && STATE.cultura.length > 0) {
      const it = STATE.cultura[Math.floor(Date.now() / 15000) % STATE.cultura.length];
      cultEl.innerHTML = `Agenda hoy cerca de estación (elchesemueve.es): <strong>${esc(it.title)}</strong> · ${esc(it.venue)} (${esc(it.walk)})`;
    }
  }

  function syncUrl() {
    const u = new URL(location.href);
    if (STATE.view === "todas") u.searchParams.delete("estacion");
    else u.searchParams.set("estacion", STATE.view);
    if (STATE.rotate) u.searchParams.set("rotar", "1");
    else u.searchParams.delete("rotar");
    history.replaceState(null, "", u.pathname + u.search);
  }

  async function requestWakeLock() {
    if ("wakeLock" in navigator && !STATE.wakeLock) {
      try { STATE.wakeLock = await navigator.wakeLock.request("screen"); } catch (_) {}
    }
  }

  function pollLiveFeeds() {
    fetch("/data/live_c1.json", { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).then((d) => {
      if (d) { STATE.live = d; renderBoards(); }
    }).catch(() => {});
    fetch("/data/alerts.json", { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).then((d) => {
      if (d && Array.isArray(d.alerts)) { STATE.alerts = d.alerts; renderDockAndWeather(); }
    }).catch(() => {});
    fetch("/data/weather_c1.json", { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).then((d) => {
      if (d) { STATE.weather = d; renderDockAndWeather(); }
    }).catch(() => {});
    fetch("/data/cultura_bridge.json", { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).then((d) => {
      if (d && Array.isArray(d.items)) { STATE.cultura = d.items; renderDockAndWeather(); }
    }).catch(() => {});
  }

  document.addEventListener("click", (e) => {
    const el = e.target instanceof Element ? e.target : null;
    if (!el) return;

    const vBtn = el.closest("[data-k-view]");
    if (vBtn) {
      STATE.view = vBtn.dataset.kView;
      syncUrl();
      renderBoards();
      return;
    }

    if (el.closest("#k-rot-btn")) {
      STATE.rotate = !STATE.rotate;
      syncUrl();
      renderBoards();
      requestWakeLock();
      return;
    }

    if (el.closest("#k-fs-btn")) {
      requestWakeLock();
      if (!document.fullscreenElement && document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen().catch(() => {});
      } else if (document.exitFullscreen) {
        document.exitFullscreen().catch(() => {});
      }
    }
  });

  updateClock();
  setInterval(updateClock, 1000);
  setInterval(() => {
    if (STATE.rotate) {
      const nxt = (VIEWS_ORDER.indexOf(STATE.view) + 1) % VIEWS_ORDER.length;
      STATE.view = VIEWS_ORDER[nxt];
    }
    renderBoards();
    renderDockAndWeather();
  }, 15000);
  setInterval(pollLiveFeeds, 30000);

  Promise.all([
    fetch("/data/horarios_c1.json").then((r) => r.json()),
    fetch("/data/horarios_av_ld.json").then((r) => r.json()),
  ]).then(([c1, av]) => {
    STATE.c1 = c1;
    STATE.av = av;
    renderBoards();
    pollLiveFeeds();
  }).catch(() => {});
})();
"""
