#!/usr/bin/env python3
"""Modulo de Google Analytics 4 (G-CCS6KJNC7J) + Consent Mode v2 para renfe.elchesemueve.com."""

COOKIE_BAR_CSS = r"""
.cookie-manage-link {
  border: 0;
  background: transparent;
  padding: 0;
  font: inherit;
  color: inherit;
  text-decoration: underline;
  text-underline-offset: 2px;
  opacity: 0.88;
  cursor: pointer;
}
.cookie-bar {
  position: fixed;
  left: 50%;
  bottom: 14px;
  transform: translateX(-50%);
  width: calc(100% - 24px);
  max-width: 760px;
  z-index: 95;
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 13px 16px;
  box-shadow: 0 14px 34px rgba(15, 23, 42, 0.24);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}
.cookie-bar[hidden] {
  display: none !important;
}
.cookie-text {
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: 0.8rem;
  line-height: 1.42;
  color: var(--muted);
}
.cookie-text strong {
  color: var(--text);
  font-size: 0.84rem;
}
.cookie-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.cookie-btn {
  padding: 8px 13px;
  border-radius: 9px;
  font-family: inherit;
  font-size: 0.8rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.cookie-btn.secondary {
  background: var(--surface-2);
  color: var(--text);
  border: 1px solid var(--border);
}
.cookie-btn.primary {
  background: #0f172a;
  color: #fff;
  border: 1px solid #0f172a;
}
[data-theme="dark"] .cookie-btn.primary {
  background: #0284c7;
  border-color: #0284c7;
  color: #fff;
}
@media (max-width: 620px) {
  .cookie-bar {
    flex-direction: column;
    align-items: stretch;
    bottom: 10px;
    padding: 12px 14px;
  }
  .cookie-actions {
    width: 100%;
  }
  .cookie-btn {
    flex: 1;
    text-align: center;
  }
}
"""

GA_CONSENT_JS = r"""
(() => {
  const GA_ID = "G-CCS6KJNC7J";
  const CONSENT_KEY = "esm_cookie_consent_v1";
  let gaLoaded = false;
  let lastTrackedPath = window.location.pathname;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;

  gtag("consent", "default", {
    ad_storage: "denied",
    ad_user_data: "denied",
    ad_personalization: "denied",
    analytics_storage: "denied",
    wait_for_update: 500
  });

  function clearGaCookies() {
    const names = ["_ga", "_ga_CCS6KJNC7J", "_gid", "_gat"];
    const domains = ["", "; domain=.elchesemueve.com", "; domain=" + window.location.hostname];
    names.forEach((n) => {
      domains.forEach((d) => {
        document.cookie = `${n}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/${d}; SameSite=Lax`;
      });
    });
  }

  function loadGaScript() {
    if (gaLoaded) {
      gtag("consent", "update", { analytics_storage: "granted" });
      return;
    }
    gaLoaded = true;
    lastTrackedPath = window.location.pathname;
    gtag("consent", "update", { analytics_storage: "granted" });
    gtag("js", new Date());
    gtag("config", GA_ID, {
      cookie_domain: "auto",
      cookie_flags: "SameSite=Lax;Secure",
      anonymize_ip: true
    });
    const s = document.createElement("script");
    s.async = true;
    s.src = `https://www.googletagmanager.com/gtag/js?id=${GA_ID}`;
    document.head.appendChild(s);
  }

  function trackDynamicRoute() {
    setTimeout(() => {
      if (gaLoaded && window.location.pathname !== lastTrackedPath) {
        lastTrackedPath = window.location.pathname;
        gtag("event", "page_view", {
          page_title: document.title,
          page_location: window.location.href,
          page_path: window.location.pathname
        });
      }
    }, 60);
  }

  const origPush = history.pushState;
  history.pushState = function () {
    const res = origPush.apply(this, arguments);
    trackDynamicRoute();
    return res;
  };
  const origReplace = history.replaceState;
  history.replaceState = function () {
    const res = origReplace.apply(this, arguments);
    trackDynamicRoute();
    return res;
  };
  window.addEventListener("popstate", trackDynamicRoute);

  function injectBanner() {
    let bar = document.getElementById("esm-cookie-bar");
    if (bar) return bar;
    bar = document.createElement("aside");
    bar.id = "esm-cookie-bar";
    bar.className = "cookie-bar";
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-label", "Preferencias de cookies");
    bar.hidden = true;
    bar.innerHTML =
      '<div class="cookie-text">' +
      '<strong>Privacidad y cookies</strong>' +
      '<span>Usamos almacenamiento técnico propio (estación y tema) y, si lo autorizas, cookies analíticas de Google compartidas con <strong>elchesemueve.com</strong> para medir las consultas de horarios.</span>' +
      '</div>' +
      '<div class="cookie-actions">' +
      '<button type="button" class="cookie-btn secondary" data-cookie-act="reject">Solo necesarias</button>' +
      '<button type="button" class="cookie-btn primary" data-cookie-act="accept">Aceptar</button>' +
      '</div>';
    document.body.appendChild(bar);

    bar.addEventListener("click", (e) => {
      const btn = e.target instanceof Element ? e.target.closest("[data-cookie-act]") : null;
      if (!btn) return;
      if (btn.getAttribute("data-cookie-act") === "accept") {
        try { localStorage.setItem(CONSENT_KEY, "accepted"); } catch (_) {}
        bar.hidden = true;
        loadGaScript();
      } else {
        try { localStorage.setItem(CONSENT_KEY, "rejected"); } catch (_) {}
        gtag("consent", "update", { analytics_storage: "denied" });
        clearGaCookies();
        bar.hidden = true;
      }
    });
    return bar;
  }

  function initConsent() {
    const bar = injectBanner();
    let saved = null;
    try { saved = localStorage.getItem(CONSENT_KEY); } catch (_) {}
    if (saved === "accepted") {
      loadGaScript();
    } else if (saved !== "rejected") {
      bar.hidden = false;
    }
    document.addEventListener("click", (e) => {
      const trg = e.target instanceof Element ? e.target.closest("[data-open-cookies]") : null;
      if (!trg) return;
      e.preventDefault();
      bar.hidden = false;
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initConsent);
  } else {
    initConsent();
  }
})();
"""
