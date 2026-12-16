#!/usr/bin/env python3
"""Cliente JS: /data/live_c1.json, pildora de ultimo regreso junto al selector y #tren-HHMM."""

LIVE_UX_JS = r"""
(() => {
  const SHARE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>';
  const CLOCK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>';

  let liveData = null;
  let c1Cache = null;
  let avCache = null;
  let seoCache = null;
  let handledHash = "";

  function madridNow() {
    const parts = new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Madrid",
      year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hour12: false
    }).formatToParts(new Date());
    const m = {};
    parts.forEach((p) => { m[p.type] = p.value; });
    const h = m.hour === "24" ? "00" : m.hour;
    return { iso: `${m.year}-${m.month}-${m.day}`, mins: parseInt(h, 10) * 60 + parseInt(m.minute, 10) };
  }

  function parseHm(hm) {
    if (!hm || hm.indexOf(":") === -1) return null;
    const [h, m] = hm.split(":").map(Number);
    return Number.isFinite(h) && Number.isFinite(m) ? h * 60 + m : null;
  }

  function isViewingToday() {
    const nowIso = madridNow().iso;
    const dp = document.getElementById("date-picker");
    if (dp && dp.value) return dp.value === nowIso;
    return !document.querySelector('[data-seo-day="tomorrow"].active, [data-day-btn="tomorrow"].active');
  }

  function detectContext() {
    const avRoot = document.getElementById("av-root");
    const seoRoot = document.getElementById("seo-landing-root");
    if (avRoot) {
      const stBtn = document.querySelector("[data-av-station].active");
      const flBtn = document.querySelector("[data-av-flow].active");
      return {
        type: "av",
        stopSlug: (stBtn && stBtn.dataset.avStation) || avRoot.dataset.defaultStation || "elche-av",
        flow: (flBtn && flBtn.dataset.avFlow) || "dep",
      };
    }
    if (seoRoot) {
      const slug = seoRoot.dataset.pageSlug || "";
      const flBtn = document.querySelector("[data-seo-flow].active");
      const flow = (flBtn && flBtn.dataset.seoFlow) || "dep";
      let stopSlug = "elx-parc";
      if (slug.includes("albacete")) stopSlug = "elche-av";
      else if (flow === "arr" && slug.includes("aeropuerto")) stopSlug = "alicante";
      else if (flow === "arr" && slug.includes("orihuela")) stopSlug = "orihuela";
      return { type: "seo", slug, stopSlug, flow, jsonUrl: seoRoot.dataset.jsonUrl };
    }
    const sticky = ((document.getElementById("sticky-route") || {}).textContent || "").toLowerCase();
    let stopSlug = "elx-parc";
    if (sticky.startsWith("alacant") || sticky.startsWith("alicante")) stopSlug = "alicante";
    else if (sticky.startsWith("murcia")) stopSlug = "murcia";
    else if (sticky.startsWith("elx carr") || sticky.startsWith("elche carr")) stopSlug = "elx-carrus";
    const isMurcia = sticky.includes("murcia") || location.pathname.includes("murcia");
    const isInbound = stopSlug === "alicante" || stopSlug === "murcia";
    return { type: "c1", stopSlug, corridor: isMurcia ? "murcia" : "alicante", isInbound };
  }

  function buildRtBadge(rec) {
    if (!rec) return "";
    const st = rec.s || rec.status;
    const dMin = rec.d !== undefined ? rec.d : (rec.delay_min || 0);
    const est = rec.est || rec.est_hm || "";
    if (st === "canceled") {
      return '<span class="rt-badge rt-canceled"><span class="rt-dot"></span>Suprimido</span>';
    }
    if (dMin >= 2) {
      const cls = dMin >= 10 ? "rt-severe" : "rt-delay";
      return `<span class="rt-badge ${cls}"><span class="rt-dot"></span>+${dMin} min${est ? ` · est. ${est}` : ""}</span>`;
    }
    return '<span class="rt-badge rt-ontime"><span class="rt-dot"></span>En hora</span>';
  }

  function decorateTrains() {
    const ctx = detectContext();
    const todayActive = isViewingToday();
    const stopsDict = (liveData && (liveData.stops || liveData.by_stop_hm)) || {};
    const numsDict = (liveData && (liveData.nums || liveData.by_train_num)) || {};
    const stopMap = stopsDict[ctx.stopSlug] || {};

    const usedSlugs = new Set();
    document.querySelectorAll(".train-row").forEach((row) => {
      const depEl = row.querySelector(".t-dep") || row.querySelector("[class*='dep']");
      const mHm = ((depEl && depEl.textContent) || row.textContent || "").match(/\b([0-2]\d:[0-5]\d)\b/);
      if (!mHm) return;
      const hm = mHm[1];
      const baseSlug = `tren-${hm.replace(":", "")}`;
      let slug = baseSlug;
      let idx = 2;
      while (usedSlugs.has(slug)) { slug = `${baseSlug}-${idx++}`; }
      usedSlugs.add(slug);
      row.id = slug;
      row.dataset.shareSlug = slug;

      const oldBadge = row.querySelector(".rt-badge");
      if (oldBadge) oldBadge.remove();
      if (todayActive && liveData && liveData.feed_ok) {
        const mNum = row.textContent.match(/\bTren\s+(\d{4,5})\b/i);
        const num5 = mNum ? mNum[1].padStart(5, "0") : "";
        const rec = stopMap[hm] || (num5 ? numsDict[num5] : null);
        if (rec && depEl && depEl.parentElement) {
          depEl.insertAdjacentHTML("afterend", buildRtBadge(rec));
        }
      }

      const drawer = row.querySelector(".t-drawer");
      if (drawer && !drawer.querySelector("[data-share-slug-btn]")) {
        const destTxt = ((row.querySelector(".t-dest-name, .t-arr") || {}).textContent || "").trim().replace(/"/g, "");
        const btnHtml = `<button type="button" class="share-train-btn" data-share-slug-btn="${slug}" data-share-hm="${hm}" data-share-dest="${destTxt}">${SHARE_SVG}<span>Compartir #${slug}</span></button>`;
        const actionsBox = drawer.querySelector(".drawer-actions");
        if (actionsBox) {
          actionsBox.insertAdjacentHTML("beforeend", btnHtml);
        } else {
          drawer.insertAdjacentHTML("beforeend", `<div class="share-train-wrap">${btnHtml}</div>`);
        }
      }
    });

    // Tablero proximo tren (#next-train-box): etiqueta RT + boton Compartir directo al proximo tren
    const nextBox = document.getElementById("next-train-box");
    if (nextBox) {
      const oldNb = nextBox.querySelector(".rt-badge");
      if (oldNb) oldNb.remove();
      const oldShare = nextBox.querySelector("[data-share-slug-btn]");
      if (oldShare) oldShare.remove();

      const bDep = nextBox.querySelector(".board-dep");
      const hm = bDep ? bDep.textContent.trim() : "";
      if (/^[0-2]\d:[0-5]\d$/.test(hm)) {
        const slug = `tren-${hm.replace(":", "")}`;
        if (todayActive && liveData && liveData.feed_ok) {
          const mNum = nextBox.textContent.match(/\bTren\s+(\d{4,5})\b/i);
          const num5 = mNum ? mNum[1].padStart(5, "0") : "";
          const rec = stopMap[hm] || (num5 ? numsDict[num5] : null);
          const kicker = nextBox.querySelector(".board-kicker");
          if (rec && kicker) kicker.insertAdjacentHTML("beforeend", buildRtBadge(rec));
        }
        const bActions = nextBox.querySelector(".board-actions");
        if (bActions) {
          bActions.insertAdjacentHTML("beforeend", `<button type="button" class="share-train-btn" data-share-slug-btn="${slug}" data-share-hm="${hm}" data-share-dest="">${SHARE_SVG}<span>Compartir</span></button>`);
        }
      }
    }
  }

  function ensureSelectorPillBox() {
    const legacy = document.getElementById("last-return-strip");
    if (legacy) legacy.remove();

    let box = document.getElementById("selector-return-wrap");
    if (box) return box;

    const selectorPanel =
      document.querySelector('section[aria-label="Selector de trayecto"]') ||
      document.querySelector('section[aria-label="Buscador guiado de horarios"]') ||
      document.querySelector("#seo-landing-root .flow-date-row");

    if (!selectorPanel) return null;
    box = document.createElement("div");
    box.id = "selector-return-wrap";
    box.className = "selector-return-wrap";
    box.hidden = true;
    selectorPanel.appendChild(box);
    return box;
  }

  function renderSelectorReturnPill() {
    const box = ensureSelectorPillBox();
    if (!box) return;
    if (!isViewingToday()) {
      box.hidden = true;
      return;
    }

    const now = madridNow();
    const ctx = detectContext();

    if (ctx.type === "c1") {
      if (!c1Cache) {
        fetch("/data/horarios_c1.json").then((r) => (r.ok ? r.json() : null)).then((d) => {
          if (d) { c1Cache = d; renderSelectorReturnPill(); }
        }).catch(() => {});
        return;
      }
      const elcheStop = ctx.stopSlug === "elx-carrus" ? "elx-carrus" : "elx-parc";
      const remote = ctx.corridor === "murcia" ? "murcia" : "alicante";
      const remoteShort = remote === "murcia" ? "Murcia" : "Alicante";
      const routeKey = `${remote}_${elcheStop}`;
      const rObj = (c1Cache.routes && c1Cache.routes[routeKey]) || {};
      const pid = (rObj.by_date && rObj.by_date[now.iso]) || "";
      const list = (pid && rObj.patterns && rObj.patterns[pid]) || [];
      if (!list.length) { box.hidden = true; return; }

      const last = list[list.length - 1];
      const diff = (parseHm(last.dep) || 0) - now.mins;
      const stateCls = diff < 0 ? " is-ended" : (diff <= 60 ? " is-urgent" : "");
      const label = diff < 0
        ? `Último regreso hoy desde ${remoteShort} finalizado:`
        : diff <= 60
          ? `¡Último regreso desde ${remoteShort} en ${diff} min!:`
          : `Último regreso hoy desde ${remoteShort}:`;
      const slug = `tren-${last.dep.replace(":", "")}`;
      const actionBtn = ctx.isInbound
        ? `<button type="button" class="lr-jump-btn" data-lr-scroll="${slug}">Ir al tren ↓</button>`
        : `<button type="button" class="lr-jump-btn" data-lr-goto="/${remote}-elche/#${slug}">Ver vuelta ⇄</button>`;

      box.innerHTML = `<span class="selector-return-pill${stateCls}">${CLOCK_SVG}<span>${label}</span><strong>${last.dep}</strong><span>(llega ${last.arr})</span></span>${actionBtn}`;
      box.hidden = false;
      return;
    }

    if (ctx.type === "seo") {
      if (!seoCache && ctx.jsonUrl) {
        fetch(ctx.jsonUrl).then((r) => (r.ok ? r.json() : null)).then((d) => {
          if (d) { seoCache = d; renderSelectorReturnPill(); }
        }).catch(() => {});
        return;
      }
      const arrList = (seoCache && seoCache.days && seoCache.days[now.iso] && seoCache.days[now.iso].arr) || [];
      if (!arrList.length) { box.hidden = true; return; }
      const last = arrList[arrList.length - 1];
      const diff = (parseHm(last.dep) || 0) - now.mins;
      const stateCls = diff < 0 ? " is-ended" : (diff <= 60 ? " is-urgent" : "");
      const btn = ctx.flow === "arr" ? "" : '<button type="button" class="lr-jump-btn" data-lr-seoflow="arr">Ver regresos ⇄</button>';
      box.innerHTML = `<span class="selector-return-pill${stateCls}">${CLOCK_SVG}<span>Último regreso hoy hacia Elche:</span><strong>${last.dep}</strong><span>(llega ${last.arr})</span></span>${btn}`;
      box.hidden = false;
      return;
    }

    if (ctx.type === "av") {
      if (!avCache) {
        fetch("/data/horarios_av_ld.json").then((r) => (r.ok ? r.json() : null)).then((d) => {
          if (d) { avCache = d; renderSelectorReturnPill(); }
        }).catch(() => {});
        return;
      }
      const stObj = (avCache.stations && avCache.stations[ctx.stopSlug]) || {};
      const pid = (stObj.by_date && stObj.by_date[now.iso]) || "";
      const arrivals = ((pid && stObj.patterns && stObj.patterns[pid]) || []).filter((t) => (t.elche_idx || 0) > 0);
      if (!arrivals.length) { box.hidden = true; return; }
      const last = arrivals[arrivals.length - 1];
      const diff = (parseHm(last.arr) || 0) - now.mins;
      const stateCls = diff < 0 ? " is-ended" : (diff <= 60 ? " is-urgent" : "");
      const btn = ctx.flow === "arr" ? "" : '<button type="button" class="lr-jump-btn" data-lr-avflow="arr">Ver llegadas ⇄</button>';
      box.innerHTML = `<span class="selector-return-pill${stateCls}">${CLOCK_SVG}<span>Último regreso hoy a esta estación:</span><strong>${last.arr}</strong><span>(${last.prod} ${last.num})</span></span>${btn}`;
      box.hidden = false;
    }
  }

  function focusSharedTrain(forceScroll) {
    const rawHash = (location.hash || "").replace(/^#/, "").trim();
    if (!rawHash.startsWith("tren-")) return;
    if (!forceScroll && handledHash === rawHash) return;

    let row = document.querySelector(`.train-row[data-share-slug="${rawHash}"]`) || document.getElementById(rawHash);
    if (!row) {
      const togglePast = document.getElementById("toggle-past");
      if (togglePast && !togglePast.hidden && /mostrar/i.test(togglePast.textContent)) {
        togglePast.click();
        decorateTrains();
        row = document.querySelector(`.train-row[data-share-slug="${rawHash}"]`) || document.getElementById(rawHash);
      }
    }
    if (!row) return;

    handledHash = rawHash;
    document.querySelectorAll(".train-row.is-shared-target").forEach((el) => el.classList.remove("is-shared-target"));
    row.classList.add("is-shared-target");

    const mainBtn = row.querySelector(".t-main");
    const drawer = row.querySelector(".t-drawer");
    if (mainBtn && drawer && drawer.hidden) {
      mainBtn.click();
    }
    setTimeout(() => row.scrollIntoView({ behavior: "smooth", block: "center" }), 80);
  }

  function refreshAll() {
    decorateTrains();
    renderSelectorReturnPill();
    decorateC1StationBadges();
    ensureGpsButtons();
    const fSel = document.getElementById("c1-fare-compact-select");
    if (fSel && !fSel.dataset.userPicked) {
      const c = detectContext();
      if (c.type === "c1") { fSel.value = c.corridor === "murcia" ? "z4-murcia" : "z3-alicante"; syncCompactFareBar(fSel); }
    }
    if (specialDaysData) renderSpecialDaysBanner();
    if (gpsState.active) renderGpsCard();
    focusSharedTrain(false);
  }

  function pollLiveC1() {
    fetch("/data/live_c1.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) {
          liveData = d;
          decorateTrains();
        }
      })
      .catch(() => {});
  }

  document.addEventListener("click", (e) => {
    const el = e.target instanceof Element ? e.target : null;
    if (!el) return;
    if (el.closest("[data-c1-dir-flip]")) {
      e.preventDefault();
      c1GuideReverse = !c1GuideReverse;
      c1GuideOpen = true;
      renderMetroRadar();
      return;
    }
    requestAnimationFrame(decorateC1StationBadges);
    const spPick = el.closest("[data-sp-pick]");
    if (spPick) {
      e.preventDefault();
      spDrawerOpen = false;
      applyDateToPicker(spPick.getAttribute("data-sp-pick") || "");
      return;
    }
    if (el.closest("[data-gps-trigger]")) {
      e.preventDefault();
      triggerGpsLocate();
      return;
    }
    if (el.closest("[data-gps-close]")) {
      gpsState.active = false;
      renderGpsCard();
      return;
    }
    const gpsSw = el.closest("[data-gps-switch]");
    if (gpsSw) {
      const targetHref = gpsSw.getAttribute("data-gps-switch") || "";
      const rc = document.querySelector(`.route-card[href="${targetHref}"]`);
      if (rc) { rc.click(); setTimeout(renderGpsCard, 80); }
      else if (targetHref) { location.href = targetHref; }
      return;
    }
    const rUnit = el.closest("[data-radar-unit]");
    if (rUnit) {
      const uid = rUnit.getAttribute("data-radar-unit") || "";
      selectedRadarId = selectedRadarId === uid ? "" : uid;
      renderMetroRadar();
      return;
    }

    const shareBtn = el.closest("[data-share-slug-btn]");
    if (shareBtn) {
      e.preventDefault();
      e.stopPropagation();
      const slug = shareBtn.getAttribute("data-share-slug-btn");
      const hm = shareBtn.getAttribute("data-share-hm") || "";
      const dest = shareBtn.getAttribute("data-share-dest") || "";
      const shareUrl = `${location.origin}${location.pathname}#${slug}`;
      const shareText = `Tren ${hm}${dest ? " " + dest : ""} · Horario y paradas en directo:`;
      history.replaceState(null, "", `#${slug}`);
      focusSharedTrain(true);

      if (navigator.share) {
        navigator.share({ title: document.title, text: shareText, url: shareUrl }).catch(() => {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(shareUrl).then(() => {
          const sp = shareBtn.querySelector("span");
          if (sp) {
            const prev = sp.textContent;
            sp.textContent = "¡Enlace copiado!";
            setTimeout(() => { sp.textContent = prev; }, 2200);
          }
        }).catch(() => {});
      }
      return;
    }

    const scrollBtn = el.closest("[data-lr-scroll]");
    if (scrollBtn) {
      const slug = scrollBtn.getAttribute("data-lr-scroll");
      history.replaceState(null, "", `#${slug}`);
      focusSharedTrain(true);
      return;
    }

    const gotoBtn = el.closest("[data-lr-goto]");
    if (gotoBtn) {
      const targetUrl = gotoBtn.getAttribute("data-lr-goto");
      const [pathPart, hashPart] = targetUrl.split("#");
      const rc = document.querySelector(`.route-card[href="${pathPart}"]`);
      if (rc) {
        rc.click();
        if (hashPart) {
          setTimeout(() => {
            history.replaceState(null, "", `#${hashPart}`);
            handledHash = "";
            refreshAll();
    if (document.body) stObserver.observe(document.body, { childList: true, subtree: true });
          }, 80);
        }
      } else {
        location.href = targetUrl;
      }
      return;
    }

    if (el.closest("[data-lr-avflow]")) {
      const b = document.querySelector('[data-av-flow="arr"]');
      if (b) b.click();
      return;
    }

    if (el.closest("[data-lr-seoflow]")) {
      const b = document.querySelector('[data-seo-flow="arr"]');
      if (b) b.click();
    }
  });

  window.addEventListener("hashchange", () => {
    handledHash = "";
    focusSharedTrain(true);
  });

  // Registro PWA Service Worker (acceso sin cobertura en tunel Elx Parc / Carrus) + Instalar App
  let deferredPwaPrompt = null;
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("/sw.js").catch(() => {});
    });
  }
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPwaPrompt = e;
    if (window.matchMedia("(display-mode: standalone)").matches) return;
    let btn = document.getElementById("pwa-install-btn");
    if (!btn) {
      const actions = document.querySelector(".top-actions");
      if (!actions) return;
      btn = document.createElement("button");
      btn.type = "button";
      btn.id = "pwa-install-btn";
      btn.className = "pwa-install-btn";
      btn.title = "Instalar aplicación Renfe Elche (funciona sin cobertura)";
      btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12m0 0l-4-4m4 4l4-4"/><path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/></svg><span>App</span>';
      actions.insertBefore(btn, actions.firstChild);
      btn.addEventListener("click", () => {
        if (!deferredPwaPrompt) return;
        deferredPwaPrompt.prompt();
        deferredPwaPrompt.userChoice.finally(() => {
          deferredPwaPrompt = null;
          btn.hidden = true;
        });
      });
    }
    btn.hidden = false;
  });
  window.addEventListener("appinstalled", () => {
    const btn = document.getElementById("pwa-install-btn");
    if (btn) btn.hidden = true;
  });

  // === RADAR LINEAL EN VIVO ESTILO METRO (C-1 Y AV/LD) ===
  let radarData = null;
  let selectedRadarId = "";
  let radarAutoCentered = false;
  let radarUserToggled = false;
  let radarIsOpen = true;
  let radarHashFocused = false;

  function escXml(s) {
    return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function ensureRadarCard() {
    let card = document.getElementById("metro-radar-card");
    if (card) return card;
    const nextBox = document.getElementById("next-train-box");
    if (!nextBox || !nextBox.parentElement) return null;
    card = document.createElement("section");
    card.id = "metro-radar-card";
    card.className = "metro-radar-card";
    card.setAttribute("aria-label", "Radar en vivo de trenes en la línea");
    card.hidden = true;
    nextBox.insertAdjacentElement("afterend", card);
    return card;
  }

  function renderMetroRadar() {
    const card = ensureRadarCard();
    if (!card || !radarData) return;

    const isAvPage = document.body.classList.contains("page-mode-av");
    const block = isAvPage ? radarData.av : radarData.c1;
    if (!block || !Array.isArray(block.stations) || !block.stations.length) return;

    const stations = block.stations;
    const trains = Array.isArray(block.trains) ? block.trains : [];
    const nSt = stations.length;
    const xStart = 52;
    const xEnd = 948;
    const span = xEnd - xStart;
    const step = nSt > 1 ? span / (nSt - 1) : span;

    const hasGps = trains.some((t) => t.src === "gps");
    const srcLabel = trains.length === 0
      ? "Sin circulaciones en vía"
      : (hasGps ? "GPS Renfe en directo" : "Posición estimada GTFS");
    const srcCls = hasGps ? "radar-src-pill" : "radar-src-pill is-est";

    const wantsRadar = location.hash === "#radar" || location.hash === "#metro-radar-card";
    if (wantsRadar) {
      radarUserToggled = true;
      radarIsOpen = true;
    } else if (!radarUserToggled) {
      radarIsOpen = trains.length > 0;
    }

    const lineTitle = isAvPage
      ? "Radar Corredor Alta Velocidad y Larga Distancia"
      : "Radar en vivo Línea C-1 · Murcia ↔ Elche ↔ Alicante";
    const subTxt = trains.length > 0
      ? `${trains.length} ${trains.length === 1 ? "tren circulando ahora" : "trenes circulando ahora"} · Act. ${escXml((radarData.hm || "").slice(0, 5))}`
      : `Sin trenes en tránsito ahora mismo · Act. ${escXml((radarData.hm || "").slice(0, 5))}`;

    const legMur = isAvPage ? "← Hacia Elche / Murcia" : "← Hacia Elche / Murcia";
    const legAlc = isAvPage ? "→ Hacia Alicante / Madrid / València" : "→ Hacia Elche / Alicante";

    // Nodos de estaciones en SVG (sin inline style para respetar CSP estricta)
    const stSvg = stations.map((lbl, i) => {
      const x = (xStart + i * step).toFixed(1);
      const isElche = /elx|elche/i.test(lbl);
      const r = isElche ? "6.5" : "4.6";
      const cls = isElche ? " is-elche" : "";
      const yLbl = i % 2 === 0 ? "118" : "134";
      return (
        `<line class="radar-st-tick" x1="${x}" y1="40" x2="${x}" y2="86"/>` +
        `<circle class="radar-st-node${cls}" cx="${x}" cy="40" r="${r}"/>` +
        `<circle class="radar-st-node${cls}" cx="${x}" cy="86" r="${r}"/>` +
        `<text class="radar-st-lbl${cls}" x="${x}" y="${yLbl}" text-anchor="middle">${escXml(lbl)}</text>`
      );
    }).join("");

    // Evitar solape si dos trenes coinciden en el mismo punto y sentido
    const laneCount = {};
    const trainsSvg = trains.map((t) => {
      const clamped = Math.max(0, Math.min(nSt - 1, Number(t.pos) || 0));
      const xNum = xStart + clamped * step;
      const isMur = t.dir === "mur";
      const bucketKey = `${isMur ? "m" : "a"}-${Math.round(clamped * 2)}`;
      const stackIdx = laneCount[bucketKey] || 0;
      laneCount[bucketKey] = stackIdx + 1;
      const yBase = isMur ? 40 : 86;
      const yOff = stackIdx > 0 ? (isMur ? -16 : 16) : 0;
      const yNum = yBase + yOff;

      const selCls = selectedRadarId === t.id ? " is-selected" : "";
      const dirCls = isMur ? " is-mur" : " is-alc";
      const dlyCls = (t.delay || 0) >= 3 ? " is-delayed" : "";
      const arrowTxt = isMur ? "◀" : "▶";
      const tagTxt = (t.delay || 0) >= 2 ? `${arrowTxt} +${t.delay}m` : `${arrowTxt} C1`;
      const lblFinal = isAvPage ? `${arrowTxt} ${(t.id || "").slice(-4)}` : tagTxt;

      return (
        `<g class="radar-train-g${dirCls}${dlyCls}${selCls}" data-radar-unit="${escXml(t.id)}" transform="translate(${xNum.toFixed(1)}, ${yNum})">` +
        `<circle class="radar-train-halo" cx="0" cy="0" r="15"/>` +
        `<rect class="radar-train-pill" x="-22" y="-9.5" width="44" height="19" rx="9.5"/>` +
        `<text class="radar-train-txt" x="0" y="3.3" text-anchor="middle">${escXml(lblFinal)}</text>` +
        `</g>`
      );
    }).join("");

    const chipsHtml = trains.length > 0
      ? `<div class="radar-chips-list">` + trains.map((t) => {
          const isMur = t.dir === "mur";
          const sel = selectedRadarId === t.id ? " is-selected" : "";
          const arrow = isMur ? "←" : "→";
          const dly = (t.delay || 0) >= 2
            ? `<span class="radar-chip-delay">+${t.delay} min</span>`
            : `<span>En hora</span>`;
          return (
            `<button type="button" class="radar-unit-chip${sel}" data-radar-unit="${escXml(t.id)}">` +
            `<span class="radar-chip-dir${isMur ? " is-mur" : ""}">${arrow} ${escXml(t.dest)}</span>` +
            `<span>${escXml(t.where)}</span> · ${dly}` +
            `</button>`
          );
        }).join("") + `</div>`
      : `<p class="radar-empty-msg">No hay trenes en marcha en este momento sobre el tramo monitorizado.</p>`;

    card.innerHTML = `
      <details id="metro-radar-details"${radarIsOpen ? " open" : ""}>
        <summary>
          <div class="radar-head-left">
            <span class="radar-live-dot${trains.length === 0 ? " is-idle" : ""}"></span>
            <div>
              <div class="radar-title-txt">${lineTitle}</div>
              <div class="radar-sub-meta">${subTxt}</div>
            </div>
          </div>
          <div class="radar-head-right">
            <span class="${srcCls}">${srcLabel}</span>
            <span class="radar-toggle-lbl"><span class="r-open">Ver mapa ▾</span><span class="r-close">Ocultar ▴</span></span>
          </div>
        </summary>
        <div class="radar-body">
          <div class="radar-legend-row">
            <div class="radar-leg-items">
              <span><span class="radar-leg-dot radar-leg-mur"></span>${legMur} (vía sup.)</span>
              <span><span class="radar-leg-dot radar-leg-alc"></span>${legAlc} (vía inf.)</span>
            </div>
            <span>Pulsa un tren para resaltar su tramo</span>
          </div>
          <div class="radar-svg-scroll" id="radar-svg-scroll">
            <svg class="radar-svg" viewBox="0 0 1000 146" role="img" aria-label="${lineTitle}">
              <line class="radar-rail-bg" x1="${xStart}" y1="40" x2="${xEnd}" y2="40"/>
              <line class="radar-rail-dir-mur" x1="${xStart}" y1="40" x2="${xEnd}" y2="40"/>
              <line class="radar-rail-bg" x1="${xStart}" y1="86" x2="${xEnd}" y2="86"/>
              <line class="radar-rail-dir-alc" x1="${xStart}" y1="86" x2="${xEnd}" y2="86"/>
              ${stSvg}
              ${trainsSvg}
            </svg>
          </div>
          ${chipsHtml}
          ${!isAvPage ? renderC1StationsLineBlock() : ""}
        </div>
      </details>`;
    card.hidden = false;
    if (wantsRadar && !radarHashFocused) {
      radarHashFocused = true;
      setTimeout(() => card.scrollIntoView({ behavior: "smooth", block: "center" }), 90);
    }

    const stDet = document.getElementById("c1-stations-line-details");
    if (stDet) { stDet.addEventListener("toggle", () => { c1GuideOpen = stDet.open; }); }
    const det = document.getElementById("metro-radar-details");
    if (det) {
      det.addEventListener("toggle", () => {
        radarUserToggled = true;
        radarIsOpen = det.open;
      });
    }

    const scroller = document.getElementById("radar-svg-scroll");
    if (scroller && !radarAutoCentered && scroller.scrollWidth > scroller.clientWidth) {
      const focusRatio = isAvPage ? 0.28 : 0.66; // Centra en Elx Carrus / Elx Parc en pantallas moviles
      scroller.scrollLeft = Math.max(0, scroller.scrollWidth * focusRatio - scroller.clientWidth / 2);
      radarAutoCentered = true;
    }
  }

  function pollRadar() {
    fetch("/data/radar_live.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) {
          radarData = d;
          renderMetroRadar();
        }
      })
      .catch(() => {});
  }

  // === MEJORA 2: COPILOTO GPS (ESTACION MAS CERCANA + CALCULO A PIE) ===
  const GPS_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>';
  const WALK_MAP_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6-5.2-6-10a6 6 0 1 1 12 0c0 4.8-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/></svg>';

  const CORRIDOR_STATIONS = [
    { slug: "elx-parc", name: "Elx Parc", lat: 38.2715, lon: -0.6953, buffer: 2, zone: "elche", c1Out: "/elche-alicante/" },
    { slug: "elx-carrus", name: "Elx Carrús", lat: 38.2764, lon: -0.7082, buffer: 2, zone: "elche", c1Out: "/elche-alicante/" },
    { slug: "elche-av", name: "Elche AV (Matola)", lat: 38.2298, lon: -0.7518, buffer: 15, zone: "matola", c1Out: "/alta-velocidad/" },
    { slug: "alicante", name: "Alacant Terminal", lat: 38.3444, lon: -0.4952, buffer: 3, zone: "alc", toElche: "/alicante-elche/" },
    { slug: "sant-gabriel", name: "Sant Gabriel (Alicante)", lat: 38.3311, lon: -0.5023, buffer: 2, zone: "alc", toElche: "/alicante-elche/" },
    { slug: "torrellano", name: "Torrellano", lat: 38.2932, lon: -0.5861, buffer: 2, zone: "alc", toElche: "/alicante-elche/" },
    { slug: "crevillent", name: "Crevillent", lat: 38.2219, lon: -0.8034, buffer: 2, zone: "mur", toElche: "/murcia-elche/" },
    { slug: "san-isidro", name: "San Isidro-Albatera-Catral", lat: 38.1695, lon: -0.8385, buffer: 2, zone: "mur", toElche: "/murcia-elche/" },
    { slug: "callosa", name: "Callosa de Segura", lat: 38.1206, lon: -0.8808, buffer: 2, zone: "mur", toElche: "/murcia-elche/" },
    { slug: "orihuela", name: "Orihuela - Miguel Hernández", lat: 38.0792, lon: -0.9458, buffer: 3, zone: "ori", toElche: "/tren-elche-orihuela/#vuelta" },
    { slug: "murcia", name: "Murcia del Carmen", lat: 37.9745, lon: -1.1297, buffer: 3, zone: "mur", toElche: "/murcia-elche/" },
  ];

  const gpsState = {
    active: false,
    loading: false,
    error: "",
    lat: 0,
    lon: 0,
    acc: 0,
  };

  function haversineMeters(lat1, lon1, lat2, lon2) {
    const R = 6371000;
    const toRad = (d) => (d * Math.PI) / 180;
    const dLat = toRad(lat2 - lat1);
    const dLon = toRad(lon2 - lon1);
    const a = Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
    return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  function ensureGpsButtons() {
    const topActions = document.querySelector(".top-actions");
    if (topActions && !document.getElementById("tv-mode-link")) {
      const tvA = document.createElement("a");
      tvA.id = "tv-mode-link";
      tvA.className = "tv-mode-link";
      tvA.href = "/pantalla/";
      tvA.title = "Abrir Modo Teleindicador Adif a pantalla completa";
      tvA.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/></svg><span>Pantalla</span>';
      topActions.insertBefore(tvA, topActions.firstChild);
    }
    if (topActions && !document.getElementById("gps-top-btn")) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.id = "gps-top-btn";
      btn.className = "gps-top-btn";
      btn.setAttribute("data-gps-trigger", "1");
      btn.title = "Detectar mi estación más cercana y calcular si llego a tiempo andando";
      btn.innerHTML = `${GPS_SVG}<span>Mi estación</span>`;
      topActions.insertBefore(btn, topActions.firstChild);
    }

    const selWrap = document.getElementById("selector-return-wrap");
    if (selWrap && !selWrap.querySelector("[data-gps-trigger]")) {
      const inlineBtn = document.createElement("button");
      inlineBtn.type = "button";
      inlineBtn.className = "gps-inline-btn";
      inlineBtn.setAttribute("data-gps-trigger", "1");
      inlineBtn.innerHTML = `${GPS_SVG}<span>¿Llego andando?</span>`;
      selWrap.appendChild(inlineBtn);
    }
  }

  function ensureGpsCard() {
    let card = document.getElementById("gps-copilot-card");
    if (card) return card;
    const nextBox = document.getElementById("next-train-box");
    if (!nextBox || !nextBox.parentElement) return null;
    card = document.createElement("section");
    card.id = "gps-copilot-card";
    card.className = "gps-copilot-card";
    card.setAttribute("aria-live", "polite");
    card.hidden = true;
    nextBox.insertAdjacentElement("beforebegin", card);
    return card;
  }

  function findCatchableTrains(totalNeededMins, targetStopSlug) {
    const now = madridNow();
    const stopsDict = (liveData && (liveData.stops || liveData.by_stop_hm)) || {};
    const stopRt = stopsDict[targetStopSlug] || {};
    let tightTrain = null;
    let safeTrain = null;

    document.querySelectorAll(".train-row").forEach((row) => {
      if (safeTrain) return;
      const depEl = row.querySelector(".t-dep") || row.querySelector("[class*='dep']");
      const mHm = ((depEl && depEl.textContent) || "").match(/\b([0-2]\d:[0-5]\d)\b/);
      if (!mHm) return;
      const hm = mHm[1];
      const baseM = parseHm(hm);
      if (baseM === null) return;
      const rt = stopRt[hm];
      if (rt && (rt.s === "canceled" || rt.status === "canceled")) return;
      const delayM = rt ? (rt.d || rt.delay_min || 0) : 0;
      const effM = baseM + delayM;
      const minsLeft = effM - now.mins;
      if (minsLeft < 0) return;

      const margin = minsLeft - totalNeededMins;
      const destTxt = ((row.querySelector(".t-dest-name, .t-arr") || {}).textContent || "").trim();
      const slug = row.dataset.shareSlug || `tren-${hm.replace(":", "")}`;
      const info = { hm, effHm: rt && delayM >= 2 ? (rt.est || hm) : hm, delayM, minsLeft, margin, destTxt, slug };

      if (margin >= 2 && !safeTrain) {
        safeTrain = info;
      } else if (margin >= -2 && margin < 2 && !tightTrain) {
        tightTrain = info;
      }
    });
    return { safeTrain, tightTrain };
  }

  function renderGpsCard() {
    const card = ensureGpsCard();
    if (!card) return;
    if (!gpsState.active) {
      card.hidden = true;
      return;
    }

    if (gpsState.error) {
      card.className = "gps-copilot-card is-error";
      card.innerHTML = `
        <div class="gps-head">
          <div>
            <div class="gps-kicker">${GPS_SVG} Ubicación no disponible</div>
            <div class="gps-main-title">No hemos podido leer el GPS de tu dispositivo</div>
            <p class="gps-sub-detail">${escXml(gpsState.error)}</p>
          </div>
          <button type="button" class="gps-close-x" data-gps-close="1">Cerrar ✕</button>
        </div>`;
      card.hidden = false;
      return;
    }

    const ctx = detectContext();
    const isAvPage = ctx.type === "av" || (ctx.type === "seo" && ctx.slug.includes("albacete"));

    const ranked = CORRIDOR_STATIONS.map((s) => {
      const airM = haversineMeters(gpsState.lat, gpsState.lon, s.lat, s.lon);
      const streetM = Math.round(airM * 1.28);
      const walkMin = Math.max(1, Math.ceil(streetM / 78));
      return { ...s, airM, streetM, walkMin, totalMin: walkMin + s.buffer };
    }).sort((a, b) => a.airM - b.airM);

    // Si estamos en pagina AVE con Elche AV activa, evaluamos Elche AV aunque este en Matola
    let nearest = ranked[0];
    if (isAvPage && ctx.stopSlug === "elche-av") {
      nearest = ranked.find((x) => x.slug === "elche-av") || ranked[0];
    }

    const distFmt = nearest.streetM < 1000
      ? `${nearest.streetM} m`
      : `${(nearest.streetM / 1000).toFixed(1).replace(".", ",")} km`;
    const mapsWalkUrl = `https://www.google.com/maps/dir/?api=1&destination=${nearest.lat},${nearest.lon}&travelmode=walking`;
    const mapsDriveUrl = `https://www.google.com/maps/dir/?api=1&destination=${nearest.lat},${nearest.lon}&travelmode=driving`;

    const tooFarToWalk = nearest.walkMin > 38;
    card.className = `gps-copilot-card${tooFarToWalk ? " is-warn" : ""}`;

    // Detectar si el usuario esta fuera de Elche (Alicante / Murcia / Orihuela) viendo salidas desde Elche
    let switchBtnHtml = "";
    if (!isAvPage && (nearest.zone === "alc" || nearest.zone === "mur") && !ctx.isInbound) {
      const lbl = nearest.zone === "alc" ? "Cambiar a vuelta Alicante → Elche ⇄" : "Cambiar a vuelta Murcia → Elche ⇄";
      switchBtnHtml = `<button type="button" class="gps-act-btn is-primary" data-gps-switch="${nearest.toElche}">${lbl}</button>`;
    } else if (!isAvPage && nearest.zone === "ori" && !location.pathname.includes("orihuela")) {
      switchBtnHtml = `<a class="gps-act-btn is-primary" href="/tren-elche-orihuela/">Ver regresos Orihuela → Elche ⇄</a>`;
    } else if (nearest.zone === "elche" && ctx.type === "c1" && ctx.stopSlug !== nearest.slug && !ctx.isInbound) {
      // Sugerir entre Elx Parc y Elx Carrus si la otra queda mas cerca
      const otherElche = ranked.find((s) => s.zone === "elche" && s.slug !== nearest.slug);
      const diffWalk = otherElche ? otherElche.walkMin - nearest.walkMin : 0;
      if (diffWalk >= 2) {
        switchBtnHtml = `<span class="gps-act-btn">${escXml(nearest.name)} te queda ${diffWalk} min más cerca que ${escXml(otherElche.name)}</span>`;
      }
    }

    let verdictHtml = "";
    let focusTrainBtn = "";
    if (tooFarToWalk) {
      const driveMin = Math.max(6, Math.round((nearest.streetM / 1000) * 1.45 + 4));
      verdictHtml = `<div class="gps-verdict-box">
        <span class="gps-verdict-tight">Demasiado lejos para ir a pie (${nearest.walkMin} min andando · ${distFmt}).</span>
        <span>${nearest.slug === "elche-av"
          ? `Tiempo estimado en coche o Radio Taxi Elche hasta Matola: ~${driveMin} min (+15 min control Adif). También dispones de la Línea R4.`
          : `Te recomendamos acercarte en autobús urbano o vehículo (~${driveMin} min) hasta ${escXml(nearest.name)}.`}</span>
      </div>`;
    } else if (switchBtnHtml && !ctx.isInbound && (nearest.zone === "alc" || nearest.zone === "mur" || nearest.zone === "ori")) {
      verdictHtml = `<div class="gps-verdict-box">
        <span class="gps-verdict-ok">Detectamos que estás junto a ${escXml(nearest.name)} (${nearest.walkMin} min a pie).</span>
        <span>Pulsa el botón inferior para cargar los trenes de regreso hacia Elche y calcular a cuál llegas.</span>
      </div>`;
    } else if (isViewingToday()) {
      const { safeTrain, tightTrain } = findCatchableTrains(nearest.totalMin, nearest.slug);
      if (safeTrain) {
        const delayNote = safeTrain.delayM >= 2 ? ` (estimado ${safeTrain.effHm} por +${safeTrain.delayM} min)` : "";
        verdictHtml = `<div class="gps-verdict-box">
          <span class="gps-verdict-ok">✓ Llegas a tiempo al tren de las ${escXml(safeTrain.hm)}${escXml(delayNote)} con +${safeTrain.margin} min de margen en andén.</span>
          ${tightTrain ? `<span class="gps-verdict-tight">⚡ Anterior a las ${escXml(tightTrain.hm)} (sale en ${tightTrain.minsLeft} min): irías muy justo salvo paso ligero.</span>` : ""}
        </div>`;
        focusTrainBtn = `<button type="button" class="gps-act-btn is-primary" data-lr-scroll="${escXml(safeTrain.slug)}">Ver tren ${escXml(safeTrain.hm)} ↓</button>`;
      } else {
        verdictHtml = `<div class="gps-verdict-box">
          <span>No quedan salidas hoy en esta vista con margen suficiente a pie (${nearest.totalMin} min con acceso a andén).</span>
        </div>`;
      }
    }

    const bufNote = nearest.slug === "elche-av"
      ? `+ 15 min control equipajes Adif`
      : `+ ${nearest.buffer} min acceso a andén`;

    card.innerHTML = `
      <div class="gps-head">
        <div>
          <div class="gps-kicker">${GPS_SVG} Estación más cercana · Precisión ±${Math.round(gpsState.acc || 15)} m</div>
          <div class="gps-main-title">${escXml(nearest.name)} · a ${nearest.walkMin} min a pie (${distFmt})</div>
          <p class="gps-sub-detail">Cálculo callejeando (${nearest.walkMin} min ${bufNote} = <strong>${nearest.totalMin} min totales</strong>)</p>
        </div>
        <button type="button" class="gps-close-x" data-gps-close="1" aria-label="Cerrar asistente GPS">Cerrar ✕</button>
      </div>
      ${verdictHtml}
      <div class="gps-actions-row">
        ${switchBtnHtml}
        ${focusTrainBtn}
        <a class="gps-act-btn" href="${tooFarToWalk ? mapsDriveUrl : mapsWalkUrl}" target="_blank" rel="noopener">${WALK_MAP_SVG}<span>${tooFarToWalk ? "Ruta en coche / Taxi" : "Ruta a pie en Google Maps"}</span></a>
        <button type="button" class="gps-act-btn" data-gps-trigger="1">Actualizar GPS</button>
      </div>`;
    card.hidden = false;
  }

  function triggerGpsLocate() {
    const topBtn = document.getElementById("gps-top-btn");
    if (!("geolocation" in navigator)) {
      gpsState.active = true;
      gpsState.error = "Tu navegador no soporta geolocalización.";
      renderGpsCard();
      return;
    }
    gpsState.loading = true;
    if (topBtn) topBtn.classList.add("is-locating");

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        gpsState.loading = false;
        gpsState.active = true;
        gpsState.error = "";
        gpsState.lat = pos.coords.latitude;
        gpsState.lon = pos.coords.longitude;
        gpsState.acc = pos.coords.accuracy || 20;
        if (topBtn) topBtn.classList.remove("is-locating");

        // Si esta en Alicante o Murcia viendo la portada C-1, invertimos automaticamente hacia Elche
        const dAlc = haversineMeters(gpsState.lat, gpsState.lon, 38.3444, -0.4952);
        const dMur = haversineMeters(gpsState.lat, gpsState.lon, 37.9745, -1.1297);
        const ctx = detectContext();
        if (ctx.type === "c1" && !ctx.isInbound) {
          if (dAlc < 4500) {
            const rc = document.querySelector('.route-card[href="/alicante-elche/"]');
            if (rc) rc.click();
          } else if (dMur < 5000) {
            const rc = document.querySelector('.route-card[href="/murcia-elche/"]');
            if (rc) rc.click();
          }
        }
        setTimeout(renderGpsCard, 60);
      },
      (err) => {
        gpsState.loading = false;
        gpsState.active = true;
        if (topBtn) topBtn.classList.remove("is-locating");
        gpsState.error = err && err.code === 1
          ? "Permiso de ubicación denegado. Actívalo en el icono del candado del navegador y vuelve a pulsar «Mi estación»."
          : "No se pudo obtener señal GPS en este momento (comprueba si estás en interior o túnel).";
        renderGpsCard();
      },
      { enableHighAccuracy: true, timeout: 9000, maximumAge: 45000 }
    );
  }

  // === MEJORA 3: AVISOS PREVENTIVOS DE FESTIVOS, PUENTE Y NAVIDAD ===
  const CAL_ALERT_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2.5"/><path d="M16 2v4M8 2v4M3 10h18M12 14v3M12 19h.01"/></svg>';
  let specialDaysData = null;
  let spDrawerOpen = false;
  let urlDateApplied = false;

  function escFest(v) {
    return String(v || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function applyDateToPicker(isoDate) {
    if (!isoDate) return;
    const dp = document.getElementById("date-picker");
    if (dp) {
      dp.value = isoDate;
      dp.dispatchEvent(new Event("input", { bubbles: true }));
      dp.dispatchEvent(new Event("change", { bubbles: true }));
      const list = document.getElementById("next-train-box") || dp;
      setTimeout(() => list.scrollIntoView({ behavior: "smooth", block: "start" }), 70);
      return;
    }
    location.href = `/?fecha=${encodeURIComponent(isoDate)}`;
  }

  function checkInitialUrlDate() {
    if (urlDateApplied) return;
    urlDateApplied = true;
    const q = new URLSearchParams(location.search).get("fecha");
    if (q && /^\d{4}-\d{2}-\d{2}$/.test(q)) {
      setTimeout(() => applyDateToPicker(q), 120);
    }
  }

  function ensureSpecialCard() {
    let box = document.getElementById("special-days-card");
    if (box) return box;
    const anchor = document.getElementById("next-train-box");
    if (!anchor || !anchor.parentElement) return null;
    box = document.createElement("section");
    box.id = "special-days-card";
    box.className = "special-days-card";
    box.setAttribute("aria-label", "Horarios especiales en festivos, Puente y Navidad");
    box.hidden = true;
    anchor.insertAdjacentElement("beforebegin", box);
    return box;
  }

  function renderSpecialDaysBanner() {
    const box = ensureSpecialCard();
    if (!box || !specialDaysData || !Array.isArray(specialDaysData.items) || !specialDaysData.items.length) {
      if (box) box.hidden = true;
      return;
    }

    const dp = document.getElementById("date-picker");
    const pickedIso = dp && dp.value ? dp.value : madridNow().iso;
    const items = specialDaysData.items;
    const base = specialDaysData.baseline_weekday || {};

    const activeSelected = items.find((x) => x.date === pickedIso);
    const headItem = activeSelected || specialDaysData.headline || items[0];
    if (!headItem) {
      box.hidden = true;
      return;
    }

    box.classList.toggle("is-selected-fest", Boolean(activeSelected));

    let headTitle = "";
    let headSub = "";
    if (activeSelected) {
      headTitle = `Estás consultando ${escFest(activeSelected.date_label)} · ${escFest(activeSelected.name)}`;
      headSub = activeSelected.in_gtfs
        ? `Cercanías C-1: ${activeSelected.c1_count} salidas · Último regreso desde Alicante ${escFest(activeSelected.last_ret_alc)} · Murcia ${escFest(activeSelected.last_ret_mur)}`
        : escFest(activeSelected.note);
    } else if (headItem.days_away === 0) {
      headTitle = `Hoy es ${escFest(headItem.name)} · Revisa horarios y últimos trenes`;
      headSub = `Último regreso hoy desde Alicante: ${escFest(headItem.last_ret_alc)} · desde Murcia: ${escFest(headItem.last_ret_mur)}`;
    } else if (headItem.days_away <= 9) {
      const whenTxt = headItem.days_away === 1 ? "mañana" : `en ${headItem.days_away} días (${headItem.date_label})`;
      headTitle = `Aviso próximo festivo ${escFest(whenTxt)}: ${escFest(headItem.name)}`;
      const deltaTxt = headItem.delta_trains && headItem.delta_trains < 0 ? ` (${headItem.delta_trains} trenes vs laborable)` : "";
      headSub = headItem.in_gtfs
        ? `Circulan ${headItem.c1_count} trenes C-1${escFest(deltaTxt)} · Últ. vuelta Alicante ${escFest(headItem.last_ret_alc)} · Pulsa para ver Puente y Navidad`
        : `${escFest(headItem.note)} · Consulta el calendario especial de diciembre y Navidad`;
    } else {
      headTitle = `Calendario especial Puente y Navidad · Próximo hito: ${escFest(headItem.date_label)} (${escFest(headItem.name)})`;
      headSub = `Consulta de un vistazo los recortes horarios de Nochebuena, Navidad, Año Nuevo y Reyes`;
    }

    const cardsHtml = items.map((it) => {
      const cntLbl = it.in_gtfs ? `${it.c1_count} trenes C-1` : "Por publicar";
      const badgesHtml = (it.badges || []).map((b) => `<span class="sp-mini-pill">${escFest(b)}</span>`).join("");
      const timesHtml = it.in_gtfs
        ? `1ª salida Elche: <strong>${escFest(it.first_dep)}</strong><br>Últ. regreso Alicante: <strong>${escFest(it.last_ret_alc)}</strong> · Murcia: <strong>${escFest(it.last_ret_mur)}</strong>`
        : escFest(it.note);
      const btnHtml = it.in_gtfs
        ? `<button type="button" class="sp-pick-btn" data-sp-pick="${escFest(it.date)}">Cargar horarios del ${escFest(it.date_label)} →</button>`
        : "";
      return `
        <article class="sp-day-card tag-${escFest(it.tag)}">
          <div>
            <div class="sp-day-top">
              <span class="sp-day-date">${escFest(it.date_label)}</span>
              <span class="sp-count-badge">${escFest(cntLbl)}</span>
            </div>
            <div class="sp-day-name" style="margin-top:4px">${escFest(it.name)}</div>
            <div class="sp-day-times" style="margin-top:5px">${timesHtml}</div>
          </div>
          ${badgesHtml ? `<div class="sp-badges-row">${badgesHtml}</div>` : ""}
          ${btnHtml}
        </article>`;
    }).join("");

    box.innerHTML = `
      <details id="sp-days-details"${spDrawerOpen ? " open" : ""}>
        <summary>
          <div class="sp-sum-left">
            <span class="sp-ico-box">${CAL_ALERT_SVG}</span>
            <div>
              <div class="sp-headline">${headTitle}</div>
              <div class="sp-subline">${headSub}</div>
            </div>
          </div>
          <div class="sp-sum-actions">
            <span class="sp-toggle-pill"><span class="sp-lbl-open">Festivos y Navidad ▾</span><span class="sp-lbl-close">Ocultar ▴</span></span>
          </div>
        </summary>
        <div class="sp-drawer-body">
          <p class="sp-base-note">Comparativa calculada automáticamente frente a un día laborable habitual en Elche (${base.c1_alc_count || "--"} trenes por sentido · último regreso habitual desde Alicante a las ${escFest(base.last_ret_alc || "--:--")} y desde Murcia a las ${escFest(base.last_ret_mur || "--:--")}).</p>
          <div class="sp-grid">${cardsHtml}</div>
        </div>
      </details>`;
    box.hidden = false;

    const det = document.getElementById("sp-days-details");
    if (det) {
      det.addEventListener("toggle", () => { spDrawerOpen = det.open; });
    }
  }

  function pollSpecialDays() {
    fetch("/data/special_days.json", { cache: "no-cache" })
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (d) {
          specialDaysData = d;
          renderSpecialDaysBanner();
        }
      })
      .catch(() => {});
  }

  // Selector compacto de tarifas C-1 en una sola linea
  function syncCompactFareBar(sel) {
    if (!sel) return;
    const opt = sel.options[sel.selectedIndex];
    if (!opt) return;
    const zb = document.getElementById("fc-z-badge");
    const ps = document.getElementById("fc-p-sencillo");
    const pi = document.getElementById("fc-p-ida");
    const pb = document.getElementById("fc-p-bono");
    const tt = document.getElementById("fc-t-txt");
    if (zb) zb.textContent = opt.dataset.zlabel || "";
    if (ps) ps.textContent = opt.dataset.sencillo || "";
    if (pi) pi.textContent = opt.dataset.ida || "";
    if (pb) pb.textContent = opt.dataset.bono || "";
    if (tt) tt.textContent = opt.dataset.dur || "";
  }

  document.addEventListener("change", (e) => {
    const t = e.target;
    if (t && t.id === "c1-fare-compact-select") {
      t.dataset.userPicked = "1";
      syncCompactFareBar(t);
    }
  });

  // === ICONOS OFICIALES DE ESTACIONES C-1 (PMR, PARKING BICI P+BICI Y C2/C3) ===
  const PMR_ICO_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="4.5" r="2"/><path d="M11 8v6h5l2 4.5"/><path d="M14.2 17.8a4.5 4.5 0 1 1-5.7-5.3"/></svg>';
  const BIKE_ICO_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5.5" cy="16.5" r="3.4"/><circle cx="18.5" cy="16.5" r="3.4"/><path d="M5.5 16.5L9.5 9h5l-2.5 7.5M9.5 9l3 7.5M14.5 9h2.3l1.7 7.5M8 9h3"/></svg>';

  const C1_STATIONS_META = [
    { key: "murcia", label: "Murcia del Carmen", aliases: ["murcia del carmen", "murcia"], pmr: true, pbike: true, conn: "C2" },
    { key: "beniel", label: "Beniel", aliases: ["beniel"], pmr: true, pbike: true, conn: "" },
    { key: "orihuela", label: "Orihuela Miguel Hernández", aliases: ["orihuela miguel hernandez", "orihuela miguel hdez", "orihuela"], pmr: true, pbike: true, conn: "" },
    { key: "callosa", label: "Callosa de Segura", aliases: ["callosa de segura", "callosa"], pmr: false, pbike: true, conn: "" },
    { key: "san-isidro", label: "San Isidro - Albatera - Catral", aliases: ["san isidro albatera catral", "albatera catral", "san isidro"], pmr: true, pbike: true, conn: "" },
    { key: "crevillent", label: "Crevillent", aliases: ["crevillent", "crevillente"], pmr: false, pbike: false, conn: "" },
    { key: "elx-carrus", label: "Elx Carrús", aliases: ["elx carrus", "elche carrus"], pmr: true, pbike: true, conn: "", elche: true },
    { key: "elx-parc", label: "Elx Parc", aliases: ["elx parc", "elche parque"], pmr: true, pbike: true, conn: "", elche: true },
    { key: "torrellano", label: "Torrellano", aliases: ["torrellano"], pmr: false, pbike: true, conn: "" },
    { key: "sant-gabriel", label: "Sant Gabriel", aliases: ["sant gabriel", "san gabriel", "s gabriel"], pmr: false, pbike: true, conn: "" },
    { key: "alicante", label: "Alacant Terminal", aliases: ["alacant terminal", "alicante terminal", "alacant", "alicante"], pmr: true, pbike: true, conn: "C3" },
  ];

  let c1GuideReverse = null;
  let c1GuideOpen = false;

  function normStationTxt(str) {
    return String(str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/\b[0-2]?\d:[0-5]\d\b/g, " ")
      .replace(/\([^)]*\)/g, " ")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  }

  function matchC1StationMeta(rawText) {
    const clean = normStationTxt(rawText);
    if (!clean || clean.length > 36) return null;
    for (const st of C1_STATIONS_META) {
      if (st.aliases.includes(clean)) return st;
    }
    return null;
  }

  function buildStationBadgesHtml(st) {
    if (!st) return "";
    let out = "";
    if (st.pmr) {
      out += `<span class="c1-ico-pmr" title="Estación accesible para personas con movilidad reducida (PMR)" aria-label="Accesible PMR">${PMR_ICO_SVG}</span>`;
    }
    if (st.pbike) {
      out += `<span class="c1-ico-pbike" title="Parking de bicicletas en la estación (P + Bici)" aria-label="Parking de bicicletas"><span>P</span><span class="c1-pb-sep" aria-hidden="true"></span>${BIKE_ICO_SVG}</span>`;
    }
    if (st.conn) {
      const cCls = st.conn.toLowerCase();
      out += `<span class="c1-ico-conn is-${cCls}" title="Correspondencia con Cercanías Línea ${st.conn}">${st.conn}</span>`;
    }
    return out ? `<span class="c1-st-badges">${out}</span>` : "";
  }

  function renderC1StationsLineBlock() {
    const ctx = detectContext();
    if (c1GuideReverse === null) {
      // Si el sentido activo va de Alicante hacia Elche/Murcia, mostramos Alacant -> Murcia; si no, Murcia -> Alacant
      c1GuideReverse = (ctx.corridor === "alicante" && ctx.isInbound) || (ctx.corridor === "murcia" && !ctx.isInbound);
    }
    const ordered = c1GuideReverse ? [...C1_STATIONS_META].reverse() : C1_STATIONS_META;
    const dirLabel = c1GuideReverse ? "Alacant Terminal → Elche → Murcia del Carmen" : "Murcia del Carmen → Elche → Alacant Terminal";

    const itemsHtml = ordered.map((st) => {
      const bHtml = buildStationBadgesHtml(st) || `<span class="c1-no-serv">Apeadero</span>`;
      return `<li class="c1-vtrack-item${st.elche ? " is-elche" : ""}">
        <span class="c1-vtrack-name"><span class="c1-vtrack-dot"></span><span>${escXml(st.label)}</span></span>
        ${bHtml}
      </li>`;
    }).join("");

    return `<details class="c1-stations-line-details" id="c1-stations-line-details"${c1GuideOpen ? " open" : ""}>
      <summary>
        <span>Servicios en estaciones C-1 (${dirLabel})</span>
        <span class="c1-st-sum-pill"><span class="s-open">Ver accesibilidad y P+Bici ▾</span><span class="s-close">Ocultar ▴</span></span>
      </summary>
      <div class="c1-line-guide-wrap">
        <div class="c1-line-guide-top">
          <div class="c1-line-legend">
            <span><span class="c1-ico-pmr">${PMR_ICO_SVG}</span> Accesible PMR</span>
            <span><span class="c1-ico-pbike"><span>P</span><span class="c1-pb-sep"></span>${BIKE_ICO_SVG}</span> Parking de bicicletas</span>
            <span><span class="c1-ico-conn is-c2">C2</span><span class="c1-ico-conn is-c3">C3</span> Correspondencia</span>
          </div>
          <button type="button" class="c1-flip-dir-btn" data-c1-dir-flip="1">⇄ Invertir Alicante ↔ Murcia</button>
        </div>
        <ul class="c1-vtrack-list">${itemsHtml}</ul>
      </div>
    </details>`;
  }

  function decorateC1StationBadges() {
    if (document.body.classList.contains("page-mode-av")) return;

    // 1. Titulos de tarjetas de estacion (.st-pro-card h3)
    document.querySelectorAll(".st-pro-card h3").forEach((h3) => {
      if (h3.dataset.c1IcoDone) return;
      const txt = h3.textContent || "";
      let matched = null;
      if (/elx\s*parc|elche\s*parque/i.test(txt)) matched = C1_STATIONS_META[7];
      else if (/carr[uú]s/i.test(txt)) matched = C1_STATIONS_META[6];
      if (matched) {
        h3.dataset.c1IcoDone = "1";
        h3.insertAdjacentHTML("beforeend", buildStationBadgesHtml(matched));
      }
    });

    // 2. Paradas dentro de los cajones desplegables de cada tren (ida y vuelta)
    const stopNodes = document.querySelectorAll(
      '[class*="stop"] span, [class*="stop"] strong, [class*="stop"] li, [class*="parada"] span, [class*="parada"] li, [class*="drawer"] li, .train-row details li'
    );
    stopNodes.forEach((node) => {
      if (node.dataset.c1IcoDone) return;
      if (node.closest("summary, a, button, select, option, #next-train-box, #metro-radar-card, nav, footer")) return;
      if (node.querySelector(".c1-st-badges, li, ul, table")) return;
      if (node.parentElement && node.parentElement.closest("[data-c1-ico-done='1']")) return;

      // Si el contenedor padre tiene un hijo especifico con el nombre, dejamos que actue sobre el hijo
      if (node.children.length > 0 && node.tagName !== "LI") return;

      const meta = matchC1StationMeta(node.textContent || "");
      if (!meta) return;
      node.dataset.c1IcoDone = "1";
      const html = buildStationBadgesHtml(meta);
      if (html) node.insertAdjacentHTML("beforeend", html);
    });
  }

  let stMutScheduled = false;
  const stObserver = new MutationObserver(() => {
    if (stMutScheduled) return;
    stMutScheduled = true;
    requestAnimationFrame(() => {
      stMutScheduled = false;
      decorateC1StationBadges();
    });
  });

  function boot() {
    refreshAll();
    checkInitialUrlDate();
    pollLiveC1();
    pollSpecialDays();
    pollRadar();
    setInterval(pollLiveC1, 60000);
    setInterval(pollRadar, 30000);
    setInterval(renderSelectorReturnPill, 30000);

    let debounce = null;
    const obs = new MutationObserver(() => {
      clearTimeout(debounce);
      debounce = setTimeout(refreshAll, 45);
    });
    ["schedule-list", "av-schedule-list", "seo-schedule-list"].forEach((id) => {
      const n = document.getElementById(id);
      if (n) obs.observe(n, { childList: true });
    });
    const listFallback = document.querySelector(".train-list");
    if (listFallback) obs.observe(listFallback, { childList: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
"""
