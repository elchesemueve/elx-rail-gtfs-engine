#!/usr/bin/env python3
"""Motor JS cliente (100% compatible con CSP estricta) para las landings SEO especializadas."""

SEO_LANDINGS_JS = r"""
(() => {
  const root = document.getElementById("seo-landing-root");
  if (!root) return;

  const DATA_URL = root.dataset.jsonUrl || "";
  const PAGE_SLUG = root.dataset.pageSlug || "";
  const ALERT_SCOPE = root.dataset.alertScope || "all";
  const CACHE_KEY = `seo_offline_v1_${PAGE_SLUG}`;

  const STATE = {
    data: null,
    day: "today",
    flow: "dep",
    subfilter: "all",
    station: "all",
    showPast: false,
    openKeys: new Set(),
    alerts: [],
    alertsOpen: false,
    alertsDismissed: false,
    alertsUpdatedAt: "",
    isOffline: false,
  };

  function esc(v) {
    return String(v || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function madridNow() {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Madrid",
      year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hour12: false
    }).formatToParts(new Date());
    const map = {};
    parts.forEach((p) => { map[p.type] = p.value; });
    const h = map.hour === "24" ? "00" : map.hour;
    return {
      iso: `${map.year}-${map.month}-${map.day}`,
      hm: `${h}:${map.minute}`,
      mins: parseInt(h, 10) * 60 + parseInt(map.minute, 10),
    };
  }

  function parseHm(hm) {
    if (!hm || hm.indexOf(":") === -1) return null;
    const [h, m] = hm.split(":").map(Number);
    return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : null;
  }

  function updateClock() {
    const el = document.getElementById("live-clock");
    if (el) el.textContent = madridNow().hm;
  }

  function renderAlertsBanner() {
    const box = document.getElementById("alerts-box");
    const btn = document.getElementById("alerts-toggle-btn");
    const txt = document.getElementById("alerts-btn-txt");
    const relevant = STATE.alerts.filter((a) => a.scope === "all" || ALERT_SCOPE === "all" || a.scope === ALERT_SCOPE);

    if (btn) {
      btn.classList.toggle("has-alerts", relevant.length > 0);
      btn.setAttribute("aria-expanded", STATE.alertsOpen ? "true" : "false");
    }
    if (txt) txt.textContent = relevant.length > 0 ? `Avisos (${relevant.length})` : "Avisos";
    if (!box) return;

    const rows = [];
    if (STATE.isOffline) {
      rows.push(`<div class="alert-item is-offline">${RENFE_UI_ICO.wifi_off}<div class="alert-body"><span class="alert-src">Sin conexión</span>Mostrando horarios guardados en tu dispositivo.</div></div>`);
    }
    if (STATE.alertsOpen) {
      if (relevant.length > 0) {
        relevant.forEach((a) => {
          const cls = a.level === "info" ? "alert-item is-info" : "alert-item";
          rows.push(`<div class="${cls}">${RENFE_UI_ICO.alert}<div class="alert-body"><span class="alert-src">${esc(a.source || "Aviso")}</span>${esc(a.text)}</div></div>`);
        });
      } else {
        const hm = STATE.alertsUpdatedAt ? STATE.alertsUpdatedAt.slice(11, 16) : "--:--";
        rows.push(`<div class="alert-item is-info">${RENFE_UI_ICO.bell}<div class="alert-body"><span class="alert-src">Adif · Renfe</span>Servicio operando con normalidad en este corredor · Comprobado a las ${esc(hm)}.</div></div>`);
      }
    }

    const show = rows.length > 0;
    root.classList.toggle("has-alerts-panel", show);
    if (!show) {
      box.innerHTML = "";
      box.hidden = true;
      return;
    }
    const closeBtn = STATE.alertsOpen
      ? `<button type="button" class="alerts-close-btn" data-close-alerts="1">${RENFE_UI_ICO.close} Cerrar</button>`
      : "";
    const calmCls = relevant.length === 0 && !STATE.isOffline ? " is-calm" : "";
    const title = relevant.length > 0 ? `Avisos ferroviarios activos (${relevant.length})` : "Estado del servicio Adif · Renfe";
    box.innerHTML = `<div class="alerts-panel-card${calmCls}"><div class="alerts-panel-head"><span class="alerts-panel-title">${RENFE_UI_ICO.bell} ${title}</span>${closeBtn}</div>${rows.join("")}</div>`;
    box.hidden = false;
  }

  function loadAlerts() {
    fetch("/data/alerts.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((a) => {
        if (a && Array.isArray(a.alerts)) {
          STATE.alerts = a.alerts;
          STATE.alertsUpdatedAt = a.updated_at || "";
          const hasRel = a.alerts.some((x) => x.scope === "all" || ALERT_SCOPE === "all" || x.scope === ALERT_SCOPE);
          if (hasRel && !STATE.alertsDismissed) STATE.alertsOpen = true;
          renderAlertsBanner();
        }
      })
      .catch(() => {});
  }

  function prodClass(prod) {
    const p = String(prod || "").toLowerCase();
    if (p.includes("avlo")) return "prod-avlo";
    if (p.includes("ave")) return "prod-ave";
    if (p.includes("avant")) return "prod-avant";
    if (p.includes("intercity")) return "prod-ic";
    if (p.includes("c-1") || p.includes("cercan")) return "prod-c1";
    return "prod-md";
  }

  function render() {
    if (!STATE.data) return;
    const now = madridNow();
    const dateIso = STATE.day === "tomorrow" ? STATE.data.tomorrow : STATE.data.today;
    const isToday = dateIso === now.iso;
    const dayObj = (STATE.data.days && STATE.data.days[dateIso]) || {};
    const rawList = Array.isArray(dayObj[STATE.flow]) ? dayObj[STATE.flow] : [];

    const filtered = rawList.filter((t) => {
      if (STATE.subfilter !== "all" && !(t.tags || []).includes(STATE.subfilter)) return false;
      if (STATE.station !== "all" && t.st_slug && t.st_slug !== STATE.station && t.st_slug !== "both") return false;
      return true;
    });

    let upcomingIdx = -1;
    if (isToday) {
      upcomingIdx = filtered.findIndex((t) => {
        const m = parseHm(t.dep);
        return m !== null && m >= now.mins - 1;
      });
    }

    const nextBox = document.getElementById("next-train-box");
    if (nextBox) {
      const heroTrain = upcomingIdx >= 0 ? filtered[upcomingIdx] : filtered[0];
      if (heroTrain) {
        const depM = parseHm(heroTrain.dep);
        let badgeTxt = `${filtered.length} circulaciones`;
        if (isToday && upcomingIdx >= 0 && depM !== null) {
          const diff = depM - now.mins;
          badgeTxt = diff <= 0 ? "Sale ahora" : diff < 60 ? `Sale en ${diff} min` : `En ${Math.floor(diff / 60)}h ${String(diff % 60).padStart(2, "0")}m`;
        } else if (isToday && upcomingIdx === -1) {
          badgeTxt = "Servicio finalizado hoy";
        } else {
          badgeTxt = "Programado mañana";
        }
        const kicker = isToday && upcomingIdx >= 0 ? `Próxima salida · ${esc(heroTrain.route_label)}` : `Referencia horaria · ${esc(heroTrain.route_label)}`;
        const extraTip = heroTrain.r4_tip ? `<div class="r4-board-tip">${RENFE_UI_ICO.bus}<span>${esc(heroTrain.r4_tip)}</span></div>` : "";
        nextBox.innerHTML = `
          <div>
            <div class="board-kicker"><span class="pulse-dot"></span>${kicker}</div>
            <div class="board-times">
              <span class="board-dep">${esc(heroTrain.dep)}</span>
              <span class="board-arrow">━━●</span>
              <span class="board-arr">${esc(heroTrain.arr)}</span>
            </div>
            <div class="board-meta"><span class="prod-pill ${prodClass(heroTrain.prod)}">${esc(heroTrain.prod)}</span> ${esc(heroTrain.meta)}</div>
            ${extraTip}
          </div>
          <div class="board-actions"><div class="board-countdown">${esc(badgeTxt)}</div></div>`;
      }
    }

    const togglePast = document.getElementById("toggle-past");
    const pastCount = isToday ? (upcomingIdx === -1 ? filtered.length : upcomingIdx) : 0;
    if (togglePast) {
      togglePast.hidden = pastCount === 0;
      togglePast.textContent = STATE.showPast ? "Ocultar anteriores" : `Mostrar anteriores (${pastCount})`;
    }

    const listEl = document.getElementById("seo-schedule-list");
    const titleEl = document.getElementById("list-title-txt");
    if (titleEl) {
      const dLbl = STATE.day === "tomorrow" ? "Mañana" : "Hoy";
      titleEl.textContent = `${STATE.flow === "arr" ? "Regresos hacia Elche" : "Salidas desde Elche"} (${dLbl}) · ${filtered.length} trenes`;
    }

    if (listEl) {
      const visible = filtered.filter((t, idx) => {
        if (!isToday || STATE.showPast) return true;
        if (upcomingIdx === -1) return false;
        return idx >= upcomingIdx;
      });

      if (visible.length === 0) {
        listEl.innerHTML = `<p class="list-meta">${
          isToday && pastCount > 0
            ? 'No quedan más salidas hoy con este filtro. Pulsa «Mañana» o «Mostrar anteriores».'
            : 'No hay circulaciones con este filtro.'
        }</p>`;
      } else {
        listEl.innerHTML = visible.map((t) => {
          const isNext = isToday && upcomingIdx >= 0 && t === filtered[upcomingIdx];
          const key = t.key;
          const isOpen = STATE.openKeys.has(key);
          const stopsHtml = (t.stops || []).map((s) =>
            `<li class="stop-item${s.hl ? " is-elche-stop" : ""}"><span class="stop-time">${esc(s.hm)}</span><span class="stop-dot"></span><span class="stop-name">${esc(s.name)}</span></li>`
          ).join("");
          const tipHtml = t.r4_tip ? `<div class="r4-drawer-box"><div>${RENFE_UI_ICO.bus} ${esc(t.r4_tip)}</div></div>` : "";
          return `<div class="train-row${isNext ? " is-next" : ""}">
            <button type="button" class="t-main" data-train-key="${esc(key)}" aria-expanded="${isOpen ? "true" : "false"}">
              <div class="t-journey">
                <div class="t-times">
                  <span class="t-dep">${esc(t.dep)}</span>
                  <span class="prod-pill ${prodClass(t.prod)}">${esc(t.prod)}</span>
                  <span class="t-dest-name">→ ${esc(t.arr)} ${esc(t.dest_label)}</span>
                </div>
                <div class="t-sub">${esc(t.meta)}</div>
              </div>
              <div class="t-right"><span class="t-exp-hint"><span>Detalle</span><span class="t-chev">${RENFE_UI_ICO.chevron}</span></span></div>
            </button>
            <div class="t-drawer"${isOpen ? "" : " hidden"}>
              ${stopsHtml ? `<ol class="stop-timeline">${stopsHtml}</ol>` : ""}
              ${tipHtml}
            </div>
          </div>`;
        }).join("");
      }
    }
  }

  function bindEvents() {
    document.querySelectorAll("[data-seo-day]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.day = btn.dataset.seoDay;
        document.querySelectorAll("[data-seo-day]").forEach((b) => b.classList.toggle("active", b === btn));
        render();
      });
    });

    document.querySelectorAll("[data-seo-flow]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.flow = btn.dataset.seoFlow;
        document.querySelectorAll("[data-seo-flow]").forEach((b) => b.classList.toggle("active", b === btn));
        render();
      });
    });

    document.querySelectorAll("[data-seo-sub]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.subfilter = btn.dataset.seoSub;
        document.querySelectorAll("[data-seo-sub]").forEach((b) => b.classList.toggle("active", b === btn));
        render();
      });
    });

    document.querySelectorAll("[data-seo-st]").forEach((btn) => {
      btn.addEventListener("click", () => {
        STATE.station = btn.dataset.seoSt;
        document.querySelectorAll("[data-seo-st]").forEach((b) => b.classList.toggle("active", b === btn));
        render();
      });
    });

    const togglePast = document.getElementById("toggle-past");
    if (togglePast) {
      togglePast.addEventListener("click", () => {
        STATE.showPast = !STATE.showPast;
        render();
      });
    }

    const listEl = document.getElementById("seo-schedule-list");
    if (listEl) {
      listEl.addEventListener("click", (e) => {
        const btn = e.target instanceof Element ? e.target.closest("[data-train-key]") : null;
        if (!btn) return;
        const key = btn.getAttribute("data-train-key");
        const drawer = btn.nextElementSibling;
        const willOpen = btn.getAttribute("aria-expanded") !== "true";
        btn.setAttribute("aria-expanded", willOpen ? "true" : "false");
        if (drawer) drawer.hidden = !willOpen;
        if (willOpen) STATE.openKeys.add(key);
        else STATE.openKeys.delete(key);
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
        if (e.target instanceof Element && e.target.closest("[data-close-alerts]")) {
          STATE.alertsOpen = false;
          STATE.alertsDismissed = true;
          renderAlertsBanner();
        }
      });
    }

    const themeBtn = document.getElementById("theme-toggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
        const next = cur === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        try {
          localStorage.setItem("renfe_theme", next);
          localStorage.setItem("theme", next);
        } catch (_) {}
      });
    }

    const backTop = document.getElementById("back-to-top");
    if (backTop) {
      window.addEventListener("scroll", () => {
        backTop.classList.toggle("visible", window.scrollY > 360);
      }, { passive: true });
      backTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
    }
  }

  updateClock();
  setInterval(updateClock, 15000);
  setInterval(() => { if (STATE.data) render(); }, 30000);
  bindEvents();
  loadAlerts();

  if (DATA_URL) {
    fetch(DATA_URL)
      .then((r) => {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then((d) => {
        STATE.data = d;
        STATE.isOffline = false;
        try { localStorage.setItem(CACHE_KEY, JSON.stringify(d)); } catch (_) {}
        render();
      })
      .catch(() => {
        try {
          const cached = JSON.parse(localStorage.getItem(CACHE_KEY) || "null");
          if (cached) {
            STATE.data = cached;
            STATE.isOffline = true;
            renderAlertsBanner();
            render();
          }
        } catch (_) {}
      });
  }
})();
"""
