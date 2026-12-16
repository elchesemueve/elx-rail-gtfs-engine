#!/usr/bin/env python3
"""Sistema centralizado de firma de propiedad intelectual e iconografia SVG monocroma."""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
import re
from pathlib import Path

from ga_consent_module import COOKIE_BAR_CSS

OWNER_NAME = os.getenv("OWNER_NAME", "Alberto D.")
OWNER_DNI = os.getenv("OWNER_ID", "REDACTED")
OWNER_DOMAIN = "renfe.elchesemueve.com"
BASE_URL = f"https://{OWNER_DOMAIN}"


def _svg(inner: str, cls: str = "ui-ico") -> str:
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" width="16" height="16" '
        f'fill="none" stroke="currentColor" stroke-width="1.85" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
    )


ICONS: dict[str, str] = {
    "train": _svg('<rect x="5" y="3" width="14" height="15" rx="3"/><path d="M5 11h14M9 3v8M15 3v8M8 21l2-3M16 21l-2-3"/><circle cx="8.5" cy="14.5" r="1"/><circle cx="15.5" cy="14.5" r="1"/>'),
    "hsr": _svg('<path d="M4 15h13.5a2.5 2.5 0 0 0 2-4l-3.2-4.2A4 4 0 0 0 13.1 5H4m0 6h15M4 19h16"/><circle cx="8" cy="15" r="0.8"/>'),
    "clock": _svg('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 1.8"/>', "ui-ico ico-sm"),
    "moon": _svg('<path d="M20.5 14.2A8.5 8.5 0 0 1 9.8 3.5a8.5 8.5 0 1 0 10.7 10.7z"/>'),
    "sun": _svg('<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.2M12 19.3v2.2M4.2 4.2l1.6 1.6M18.2 18.2l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.2 19.8l1.6-1.6M18.2 5.8l1.6-1.6"/>'),
    "swap": _svg('<path d="M16 4l4 4-4 4M20 8H4M8 20l-4-4 4-4M4 16h16"/>'),
    "crosshair": _svg('<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>', "ui-ico ico-sm"),
    "pin": _svg('<path d="M12 21s-6.5-5.4-6.5-10.5a6.5 6.5 0 1 1 13 0C18.5 15.6 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.2"/>', "ui-ico ico-sm"),
    "share": _svg('<path d="M4 13v6a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-6M16 7l-4-4-4 4M12 3v12"/>', "ui-ico ico-sm"),
    "check": _svg('<path d="M20 6L9 17l-5-5"/>', "ui-ico ico-sm"),
    "chevron": _svg('<path d="M6 9l6 6 6-6"/>', "ui-ico ico-sm"),
    "arrow_up": _svg('<path d="M12 19V5M6 11l6-6 6 6"/>'),
    "dep": _svg('<path d="M7 17L17 7M9 7h8v8"/>', "ui-ico ico-sm"),
    "arr": _svg('<path d="M17 7L7 17M15 17H7V9"/>', "ui-ico ico-sm"),
    "calendar": _svg('<rect x="3.5" y="4.5" width="17" height="16" rx="2.5"/><path d="M8 2.5v4M16 2.5v4M3.5 9.5h17"/>', "ui-ico ico-sm"),
    "station": _svg('<path d="M4 21h16M6 21V7l6-4 6 4v14M10 21v-5h4v5M9 10h6"/>'),
    "route": _svg('<circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="6" r="2.5"/><path d="M8.5 18h4a3.5 3.5 0 0 0 0-7h-1a3.5 3.5 0 0 1 0-7h4"/>'),
    "bus": _svg('<rect x="4" y="3.5" width="16" height="14" rx="2.5"/><path d="M4 11h16M7.5 17.5v2.5M16.5 17.5v2.5"/><circle cx="8" cy="14.5" r="0.8"/><circle cx="16" cy="14.5" r="0.8"/>'),
    "taxi": _svg('<path d="M5 11l1.8-5h10.4L19 11M3.5 11h17v6a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 17v-6zM9.5 6V3.5h5V6M6.5 18.5v2M17.5 18.5v2"/><circle cx="7.5" cy="14.5" r="1"/><circle cx="16.5" cy="14.5" r="1"/>'),
    "car": _svg('<path d="M5 11l2-5h10l2 5M3.5 11h17v6a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 17v-6zM6.5 18.5v2M17.5 18.5v2"/><circle cx="7.5" cy="14.5" r="1"/><circle cx="16.5" cy="14.5" r="1"/>'),
    "phone": _svg('<path d="M21 16.4v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 1.1 3.6 2 2 0 0 1 3.1 1.5h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.4 2.1L7.1 9.4a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7A2 2 0 0 1 21 16.4z"/>', "ui-ico ico-sm"),
    "help": _svg('<circle cx="12" cy="12" r="9"/><path d="M9.4 9a2.8 2.8 0 0 1 5.2 1c0 1.8-2.6 2.3-2.6 4M12 17.2h.01"/>'),
    "shield": _svg('<path d="M12 2.8l7.5 3.2v5.4c0 5-3.2 8.9-7.5 10.3-4.3-1.4-7.5-5.3-7.5-10.3V6L12 2.8z"/><path d="M9 12.2l2 2 4-4.2"/>', "ui-ico ico-sm"),
    "bell": _svg('<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/>', "ui-ico ico-sm"),
    "alert": _svg('<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01"/>'),
    "wifi_off": _svg('<path d="M2 2l20 20M8.5 16.5a5 5 0 0 1 7 0M5 12.8a10 10 0 0 1 5.2-2.7M19 12.8a10 10 0 0 0-2.5-1.8M2 8.8a15 15 0 0 1 4.2-2.8M22 8.8a15 15 0 0 0-9.6-4.3M12 20h.01"/>', "ui-ico ico-sm"),
    "cal_plus": _svg('<rect x="3.5" y="4.5" width="17" height="16" rx="2.5"/><path d="M8 2.5v4M16 2.5v4M3.5 9.5h17M12 12.5v5M9.5 15h5"/>', "ui-ico ico-sm"),
    "close": _svg('<path d="M18 6L6 18M6 6l12 12"/>', "ui-ico ico-sm"),
    "ticket": _svg('<path d="M3 7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2.5a2 2 0 0 0 0 5V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2.5a2 2 0 0 0 0-5V7z"/><path d="M9 5v14"/>'),
    "ext_link": _svg('<path d="M14 4h6v6"/><path d="M10 14L20 4"/><path d="M18 13v5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h5"/>', "ui-ico ico-sm"),
    "card_rfid": _svg('<rect x="2.5" y="5" width="19" height="14" rx="2.5"/><path d="M2.5 10h19"/><path d="M7 15h4"/><path d="M16.5 13.5a2.5 2.5 0 0 1 0 3"/>'),
    "gate_pass": _svg('<path d="M6 3v18M18 3v18"/><path d="M6 12h12"/><path d="M10 8l4 4-4 4"/>'),
    "spark_help": _svg('<circle cx="12" cy="12" r="9"/><path d="M9.5 9.2a2.6 2.6 0 0 1 5 .8c0 1.7-2.5 2.1-2.5 3.6"/><path d="M12 17h.01"/>'),
    "compass": _svg('<circle cx="12" cy="12" r="8.5"/><polygon points="15.5 8.5 13.5 13.5 8.5 15.5 10.5 10.5 15.5 8.5"/>', "ui-ico ico-sm"),
}

JS_ICONS_CONST = "const RENFE_UI_ICO = " + json.dumps(ICONS, ensure_ascii=False) + ";"

PUBLIC_AUTHOR = "Alberto D."

AUTH_HTML_COMMENT = (
    f"<!--\n"
    f"  Software, diseño y arquitectura web: {PUBLIC_AUTHOR} ({OWNER_DOMAIN})\n"
    f"  Todos los derechos reservados · Verificación de integridad: {BASE_URL}/signature.txt\n"
    f"-->"
)

AUTH_BANNER_CSS_JS = (
    f"/*!\n"
    f" * Software y sitio web: {PUBLIC_AUTHOR} ({OWNER_DOMAIN})\n"
    f" * Todos los derechos reservados · {BASE_URL}/signature.txt\n"
    f" */\n"
)

AUTH_META_TAGS = (
    f'  <meta name="author" content="{PUBLIC_AUTHOR}">\n'
    f'  <meta name="copyright" content="© 2026 {PUBLIC_AUTHOR} · {OWNER_DOMAIN}">'
)

OWNER_PERSON_SCHEMA = {
    "@type": "Person",
    "@id": f"{BASE_URL}/#owner",
    "name": PUBLIC_AUTHOR,
    "url": "https://elchesemueve.com",
}

FOOTER_SIGNATURE_HTML = (
    f'<div class="owner-signature">'
    f'{ICONS["shield"]} '
    f'<span>Software y web: <strong>{PUBLIC_AUTHOR}</strong></span>'
    f' · <a href="/signature.txt" rel="nofollow">Firma SHA-256</a> · <button type="button" class="cookie-manage-link" data-open-cookies="1">Cookies</button>'
    f'</div>'
)

SVG_ICON_CSS = """
/* === REDISENO PRO SECCIONES INFERIORES Y FAQS === */
.section-title.is-pro-c1,
.section-title.is-pro-av {
  display: flex;
  align-items: center;
  gap: 11px;
  font-size: 1.08rem;
  font-weight: 800;
  letter-spacing: -0.01em;
  padding-bottom: 12px;
  margin-bottom: 15px;
  border-bottom: 1.5px solid var(--border);
  position: relative;
}
.section-title.is-pro-c1::after,
.section-title.is-pro-av::after {
  content: "";
  position: absolute;
  left: 0;
  bottom: -1.5px;
  width: 68px;
  height: 3px;
  border-radius: 3px;
  background: linear-gradient(90deg, #e11d48, #fb7185);
}
.section-title.is-pro-av::after {
  background: linear-gradient(90deg, #0284c7, #38bdf8);
}
.sec-ico-badge {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: linear-gradient(135deg, rgba(225, 29, 72, 0.15), rgba(225, 29, 72, 0.06));
  color: #be123c;
  border: 1px solid rgba(225, 29, 72, 0.24);
}
.section-title.is-pro-av .sec-ico-badge {
  background: linear-gradient(135deg, rgba(2, 132, 199, 0.16), rgba(2, 132, 199, 0.06));
  color: #0284c7;
  border-color: rgba(2, 132, 199, 0.26);
}
[data-theme="dark"] .sec-ico-badge {
  background: rgba(244, 63, 94, 0.18);
  color: #fda4af;
  border-color: rgba(244, 63, 94, 0.32);
}
[data-theme="dark"] .section-title.is-pro-av .sec-ico-badge {
  background: rgba(56, 189, 248, 0.16);
  color: #7dd3fc;
  border-color: rgba(56, 189, 248, 0.3);
}
.sec-ico-badge .ui-ico {
  width: 18px;
  height: 18px;
  opacity: 1;
}

/* Barra interactiva de zonas C-1 */
.fares-calc-bar {
  background: linear-gradient(135deg, rgba(225, 29, 72, 0.06), rgba(2, 132, 199, 0.05));
  border: 1px solid rgba(225, 29, 72, 0.22);
  padding: 12px 14px;
  border-radius: 13px;
}
[data-theme="dark"] .fares-calc-bar {
  background: linear-gradient(135deg, rgba(244, 63, 94, 0.12), rgba(2, 132, 199, 0.1));
  border-color: rgba(244, 63, 94, 0.28);
}
.travel-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.77rem;
  font-weight: 700;
  background: rgba(2, 132, 199, 0.12);
  color: #0369a1;
}
[data-theme="dark"] .travel-pill {
  background: rgba(56, 189, 248, 0.18);
  color: #7dd3fc;
}
.official-fare-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 9px;
  background: #be123c;
  color: #fff !important;
  font-size: 0.79rem;
  font-weight: 700;
  text-decoration: none;
  transition: transform 0.15s ease, background 0.15s ease;
}
.official-fare-btn:hover {
  background: #9f1239;
  transform: translateY(-1px);
}
.fares-table th {
  background: linear-gradient(180deg, var(--surface-2), var(--surface));
  color: var(--text);
  font-size: 0.75rem;
  border-bottom: 2px solid var(--border);
}
.fares-table tr.is-active-zone {
  background: rgba(225, 29, 72, 0.08);
}
.fares-table tr.is-active-zone td:first-child {
  box-shadow: inset 3px 0 0 #e11d48;
}

/* Tarjetas inferiores con acento de color */
.abono-card {
  position: relative;
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 3px solid #e11d48;
  padding: 13px 14px;
  box-shadow: 0 3px 10px rgba(15, 23, 42, 0.04);
}
.abono-card.is-blue {
  border-top-color: #0284c7;
}
.abono-card.is-emerald {
  border-top-color: #059669;
}
.abono-card-head {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.88rem;
  font-weight: 800;
  color: var(--text);
  margin-bottom: 4px;
}
.abono-card-ico {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(225, 29, 72, 0.12);
  color: #be123c;
  flex-shrink: 0;
}
.abono-card.is-blue .abono-card-ico {
  background: rgba(2, 132, 199, 0.13);
  color: #0284c7;
}
.abono-card.is-emerald .abono-card-ico {
  background: rgba(5, 150, 105, 0.13);
  color: #059669;
}
[data-theme="dark"] .abono-card-ico { color: #fda4af; background: rgba(244, 63, 94, 0.2); }
[data-theme="dark"] .abono-card.is-blue .abono-card-ico { color: #7dd3fc; background: rgba(56, 189, 248, 0.2); }
[data-theme="dark"] .abono-card.is-emerald .abono-card-ico { color: #6ee7b7; background: rgba(16, 185, 129, 0.2); }
.abono-card-link {
  margin-top: 6px;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.78rem;
  font-weight: 800;
  color: #0284c7;
  text-decoration: none;
}
.abono-card-link:hover {
  text-decoration: underline;
}

/* Tarjetas de rutas Conexiones Directas */
.route-card.rc-c1,
.route-card.rc-av,
.route-card.rc-md {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-left: 4px solid #e11d48;
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}
.route-card.rc-av {
  border-left-color: #0284c7;
  background: linear-gradient(180deg, rgba(2, 132, 199, 0.04), var(--surface));
}
.route-card.rc-md {
  border-left-color: #059669;
  background: linear-gradient(180deg, rgba(5, 150, 105, 0.04), var(--surface));
}
.route-card.rc-c1:hover,
.route-card.rc-av:hover,
.route-card.rc-md:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
}
.route-card.rc-c1 .ui-ico { color: #e11d48; opacity: 0.95; }
.route-card.rc-av .ui-ico { color: #0284c7; opacity: 0.95; }
.route-card.rc-md .ui-ico { color: #059669; opacity: 0.95; }
.route-card.active {
  background: linear-gradient(135deg, rgba(225, 29, 72, 0.1), rgba(225, 29, 72, 0.03)) !important;
  border-color: #e11d48 !important;
}

/* Preguntas Frecuentes (FAQ) Pro */
details.faq-item.is-pro {
  border: 1px solid var(--border);
  border-radius: 13px;
  background: var(--surface);
  margin-bottom: 10px;
  padding: 0;
  overflow: hidden;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
details.faq-item.is-pro:hover {
  border-color: #94a3b8;
}
details.faq-item.is-pro > summary {
  list-style: none;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 13px 15px;
  cursor: pointer;
  font-weight: 750;
  font-size: 0.92rem;
  color: var(--text);
  user-select: none;
}
details.faq-item.is-pro > summary::-webkit-details-marker {
  display: none;
}
.faq-q-ico {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: rgba(225, 29, 72, 0.1);
  color: #be123c;
  border: 1px solid rgba(225, 29, 72, 0.2);
}
details.faq-item.is-pro.is-av .faq-q-ico {
  background: rgba(2, 132, 199, 0.11);
  color: #0284c7;
  border-color: rgba(2, 132, 199, 0.22);
}
.faq-q-ico.tone-blue {
  background: rgba(2, 132, 199, 0.11) !important;
  color: #0284c7 !important;
  border-color: rgba(2, 132, 199, 0.22) !important;
}
.faq-q-ico.tone-emerald {
  background: rgba(5, 150, 105, 0.11) !important;
  color: #059669 !important;
  border-color: rgba(5, 150, 105, 0.22) !important;
}
.faq-q-ico.tone-amber {
  background: rgba(217, 119, 6, 0.12) !important;
  color: #b45309 !important;
  border-color: rgba(217, 119, 6, 0.25) !important;
}
[data-theme="dark"] .faq-q-ico { background: rgba(244, 63, 94, 0.18); color: #fda4af; }
[data-theme="dark"] .faq-q-ico.tone-blue { background: rgba(56, 189, 248, 0.18) !important; color: #7dd3fc !important; }
[data-theme="dark"] .faq-q-ico.tone-emerald { background: rgba(16, 185, 129, 0.18) !important; color: #6ee7b7 !important; }
[data-theme="dark"] .faq-q-ico.tone-amber { background: rgba(245, 158, 11, 0.2) !important; color: #fcd34d !important; }
.faq-q-ico .ui-ico {
  width: 17px;
  height: 17px;
  opacity: 1;
}
.faq-q-txt {
  flex: 1;
  line-height: 1.38;
}
.faq-chev-box {
  width: 26px;
  height: 26px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: var(--muted);
  transition: transform 0.22s ease, background 0.18s ease, color 0.18s ease;
}
details.faq-item.is-pro[open] {
  border-color: rgba(225, 29, 72, 0.45);
  box-shadow: 0 6px 18px rgba(225, 29, 72, 0.07);
}
details.faq-item.is-pro.is-av[open] {
  border-color: rgba(2, 132, 199, 0.48);
  box-shadow: 0 6px 18px rgba(2, 132, 199, 0.08);
}
details.faq-item.is-pro[open] > summary {
  background: linear-gradient(90deg, rgba(225, 29, 72, 0.06), transparent);
  border-bottom: 1px solid var(--border);
}
details.faq-item.is-pro.is-av[open] > summary {
  background: linear-gradient(90deg, rgba(2, 132, 199, 0.07), transparent);
}
details.faq-item.is-pro[open] .faq-chev-box {
  transform: rotate(180deg);
  background: #e11d48;
  border-color: #e11d48;
  color: #fff;
}
details.faq-item.is-pro.is-av[open] .faq-chev-box {
  background: #0284c7;
  border-color: #0284c7;
  color: #fff;
}
.faq-ans {
  padding: 12px 16px 14px 18px;
  font-size: 0.87rem;
  line-height: 1.58;
  color: var(--muted);
  background: var(--surface);
  border-left: 3px solid #e11d48;
  margin: 10px 14px 12px 15px;
  border-radius: 0 8px 8px 0;
}
details.faq-item.is-pro.is-av .faq-ans {
  border-left-color: #0284c7;
}
.faq-ans p {
  margin: 0;
}
.r4-board-tip {
  margin-top: 8px;
  padding: 6px 10px;
  border-radius: 8px;
  background: rgba(148, 163, 184, 0.14);
  border: 1px solid rgba(148, 163, 184, 0.24);
  font-size: 0.79rem;
  line-height: 1.4;
  color: #e2e8f0;
  display: flex;
  align-items: flex-start;
  gap: 7px;
}
.r4-board-tip.is-warn {
  background: rgba(245, 158, 11, 0.16);
  border-color: rgba(245, 158, 11, 0.4);
  color: #fef3c7;
}
.r4-drawer-box {
  margin-top: 10px;
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.81rem;
  line-height: 1.45;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.r4-drawer-box.is-warn {
  border-color: rgba(245, 158, 11, 0.55);
}
.r4-drawer-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
  font-weight: 800;
  color: var(--text);
}
.r4-drawer-links {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  font-size: 0.77rem;
}
.r4-drawer-links a {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: #0284c7;
  font-weight: 700;
  text-decoration: none;
}
.r4-drawer-links a:hover {
  text-decoration: underline;
}
.r4-stops-guide {
  margin-top: 12px;
}
.r4-stops-pills {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-top: 8px;
}
.r4-stop-pill {
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.77rem;
  font-weight: 600;
}
.r4-stop-pill.is-ave {
  border-color: #0284c7;
  color: #0284c7;
  font-weight: 800;
}
.fares-calc-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 11px 13px;
  margin-bottom: 12px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.fares-select-wrap {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.fares-select {
  padding: 7px 10px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 700;
}
.fares-quick-result {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 0.84rem;
}
.zone-pill {
  display: inline-flex;
  align-items: center;
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 0.74rem;
  font-weight: 800;
  background: rgba(225, 29, 72, 0.12);
  color: #be123c;
}
[data-theme="dark"] .zone-pill {
  background: rgba(244, 63, 94, 0.22);
  color: #fda4af;
}
.fares-price-tag {
  font-weight: 800;
  color: var(--text);
}
.fares-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--border);
  border-radius: 12px;
}
.fares-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.83rem;
  text-align: left;
}
.fares-table th,
.fares-table td {
  padding: 9px 11px;
  border-bottom: 1px solid var(--border);
}
.fares-table th {
  background: var(--surface-2);
  font-size: 0.74rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
}
.fares-table tr:last-child td {
  border-bottom: 0;
}
.fares-table tr.is-active-zone {
  background: rgba(225, 29, 72, 0.07);
}
[data-theme="dark"] .fares-table tr.is-active-zone {
  background: rgba(244, 63, 94, 0.13);
}
.abonos-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-top: 12px;
}
@media (max-width: 720px) {
  .abonos-grid {
    grid-template-columns: 1fr;
  }
}
.abono-card {
  padding: 11px 13px;
  border-radius: 11px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.abono-top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}
.abono-top strong {
  font-size: 0.87rem;
}
.abono-price {
  font-size: 0.96rem;
  font-weight: 800;
  color: #be123c;
}
[data-theme="dark"] .abono-price {
  color: #fb7185;
}
.abono-card small {
  font-size: 0.78rem;
  line-height: 1.4;
  color: var(--muted);
}
.fares-footnote {
  margin-top: 10px;
  font-size: 0.76rem;
  line-height: 1.45;
  color: var(--muted);
}
.wrap.has-alerts-panel {
  margin-top: 0 !important;
  padding-top: 18px !important;
}
.alerts-panel-card {
  position: relative;
  z-index: 30;
  background: var(--surface);
  border: 1.5px solid #f59e0b;
  border-radius: 14px;
  padding: 12px 14px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.10);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.alerts-panel-card.is-calm {
  border-color: rgba(2, 132, 199, 0.45);
}
.alerts-panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.alerts-panel-title {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 0.78rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--muted);
}
.alerts-close-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font-family: inherit;
  font-size: 0.78rem;
  font-weight: 700;
  cursor: pointer;
}
.alerts-close-btn:hover {
  border-color: #94a3b8;
}
.alerts-panel-card .alert-item {
  background: #fffbeb;
  border: 1px solid #fcd34d;
  color: #1e293b;
}
.alerts-panel-card .alert-item.is-info {
  background: #f0f9ff;
  border-color: #7dd3fc;
  color: #0f172a;
}
.alerts-panel-card .alert-item.is-offline {
  background: #f1f5f9;
  border-color: #cbd5e1;
  color: #0f172a;
}
[data-theme="dark"] .alerts-panel-card .alert-item {
  background: #292011;
  border-color: #b45309;
  color: #fef3c7;
}
[data-theme="dark"] .alerts-panel-card .alert-item.is-info {
  background: #0f2438;
  border-color: #0369a1;
  color: #e0f2fe;
}
[data-theme="dark"] .alerts-panel-card .alert-item.is-offline {
  background: #1e293b;
  border-color: #475569;
  color: #e2e8f0;
}
.alerts-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 34px;
  padding: 0 11px;
  border-radius: 999px;
  border: 1px solid rgba(148, 163, 184, 0.38);
  background: rgba(148, 163, 184, 0.14);
  color: inherit;
  font-family: inherit;
  font-size: 0.79rem;
  font-weight: 700;
  cursor: pointer;
  white-space: nowrap;
}
.alerts-btn:hover {
  background: rgba(148, 163, 184, 0.24);
}
.alerts-btn.has-alerts {
  background: #f59e0b;
  border-color: #d97706;
  color: #0f172a;
}
.alerts-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10b981;
  flex-shrink: 0;
}
.alerts-btn.has-alerts .alerts-dot {
  background: #991b1b;
  box-shadow: 0 0 0 3px rgba(153, 27, 27, 0.22);
}
.alert-body {
  flex: 1;
  min-width: 0;
}
.alert-links {
  margin-top: 6px;
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 0.77rem;
}
.alert-links a {
  color: inherit;
  font-weight: 700;
  text-decoration: underline;
}
.alert-close {
  border: 0;
  background: transparent;
  color: inherit;
  opacity: 0.75;
  cursor: pointer;
  padding: 2px 6px;
  font-size: 0.85rem;
  font-weight: 800;
}
@media (max-width: 460px) {
  .brand-row { flex-wrap: wrap; gap: 8px; }
  .alerts-btn { padding: 0 9px; font-size: 0.75rem; height: 32px; }
}
.alerts-stack {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 14px;
}
.alerts-stack[hidden] {
  display: none !important;
}
.alert-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 11px 14px;
  border-radius: 12px;
  font-size: 0.84rem;
  line-height: 1.45;
  border: 1px solid rgba(245, 158, 11, 0.45);
  background: rgba(245, 158, 11, 0.12);
  color: var(--text);
}
.alert-item.is-info {
  border-color: rgba(2, 132, 199, 0.4);
  background: rgba(2, 132, 199, 0.1);
}
.alert-item.is-offline {
  border-color: rgba(100, 116, 139, 0.45);
  background: rgba(100, 116, 139, 0.13);
}
.alert-src {
  display: inline-block;
  font-weight: 800;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  margin-right: 6px;
  opacity: 0.88;
}
.arrive-bar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px;
  padding: 9px 11px;
  margin-bottom: 12px;
  border-radius: 11px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.arrive-label {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--muted);
}
.time-input {
  padding: 5px 9px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 700;
}
.chip-btn.chip-sm {
  padding: 5px 9px;
  font-size: 0.77rem;
}
.arrive-clear[hidden] {
  display: none !important;
}
.train-row.is-recommended {
  border-color: #0284c7 !important;
  box-shadow: 0 0 0 1px rgba(2, 132, 199, 0.28);
}
.t-badge.rec {
  background: #0284c7;
  color: #fff;
  font-weight: 800;
}
.board-btn-row {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.cal-link-btn {
  text-decoration: none;
}
.drawer-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed var(--border);
}
.drawer-act-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font-family: inherit;
  font-size: 0.77rem;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
}
.drawer-act-btn:hover {
  border-color: #94a3b8;
}
.ui-ico {
  width: 1.05em;
  height: 1.05em;
  vertical-align: -0.17em;
  flex-shrink: 0;
  stroke: currentColor;
  fill: none;
  stroke-width: 1.85;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: 0.82;
  pointer-events: none;
}
.ui-ico.ico-sm {
  width: 0.94em;
  height: 0.94em;
  opacity: 0.76;
}
.section-title, .list-title {
  display: flex;
  align-items: center;
  gap: 8px;
}
.section-title .ui-ico, .list-title .ui-ico {
  opacity: 0.68;
}
.svc-title, .live-clock, .chip-btn, .share-btn, .sticky-swap, .stop-map, .qnav-link, .flow-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.svc-tab .svc-title {
  display: flex;
}
.station-card a {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.t-chev {
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.owner-signature {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid rgba(148, 163, 184, 0.18);
  font-size: 0.77rem;
  color: var(--muted);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px;
}
.owner-signature a {
  color: inherit;
  text-decoration: underline;
  text-underline-offset: 2px;
  opacity: 0.88;
}
"""


SVG_ICON_CSS = SVG_ICON_CSS + "\n" + COOKIE_BAR_CSS.strip() + "\n"


def _write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_ownership_and_signature_files(out_dir: Path, scripts_dir: Path, build_ver: str, generated_iso: str) -> None:
    humans = (
        f"/* PROPIEDAD Y AUTORIA DEL SOFTWARE */\n"
        f"Autor y titular: {PUBLIC_AUTHOR}\n"
        f"Dominio oficial: {BASE_URL}\n"
        f"Ecosistema: elchesemueve.com · elchesemueve.es\n"
        f"Ubicacion: Elche (Alicante), Espana\n"
        f"Arquitectura: Python 3 Static SSR + GTFS Streaming + Nginx TLS\n"
        f"Ultima compilacion: {generated_iso} (build {build_ver})\n"
    )
    _write_atomic(out_dir / "humans.txt", humans)

    exp_utc = (datetime.now(timezone.utc) + timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    sec_txt = (
        f"# Politica de seguridad y titularidad de {OWNER_DOMAIN}\n"
        f"# Titular: {PUBLIC_AUTHOR}\n"
        f"Contact: https://elchesemueve.com\n"
        f"Preferred-Languages: es, en\n"
        f"Canonical: {BASE_URL}/.well-known/security.txt\n"
        f"Expires: {exp_utc}\n"
    )
    _write_atomic(out_dir / ".well-known" / "security.txt", sec_txt)

    tracked_public = [
        "index.html",
        "elche-alicante/index.html",
        "alicante-elche/index.html",
        "elche-murcia/index.html",
        "murcia-elche/index.html",
        "alta-velocidad/index.html",
        "img/qr-cartel-tv.png",
        "img/qr-cartel-web.png",
        "assets/cartel.js",
        "assets/cartel.css",
        "cartel-pantalla/index.html",
        "img/qr-renfe.png",
        "assets/pantalla.js",
        "assets/pantalla.css",
        "pantalla/index.html",
        "assets/seo_landings.js",
        "tren-elche-orihuela/index.html",
        "ave-elche-albacete-cuenca/index.html",
        "tren-elche-aeropuerto/index.html",
        "ave-elche-madrid/index.html",
        "tren-elche-valencia/index.html",
        "tren-elche-cartagena/index.html",
        "assets/style.css",
        "assets/app.js",
        "assets/ga.js",
        "assets/live_ux.js",
        "assets/av_ld.css",
        "assets/av_ld.js",
        "sitemap.xml",
        "sw.js",
        "data/tarifas_c1.json",
    ]
    tracked_scripts = [
        "build_site.py",
        "build_av_ld.py",
        "av_seo_pages.py",
        "site_meta_icons.py",
        "build_cartel.py",
        "build_pantalla.py",
        "pantalla_assets.py",
        "update_special_days.py",
        "update_radar.py",
        "build_pwa.py",
        "generate_og_cards.py",
        "update_live_c1.py",
        "live_ux_module.py",
        "update_live_delays.py",
        "build_widget.py",
        "build_seo_landings.py",
        "seo_landings_js.py",
        "update_cultura_bridge.py",
        "ui_pro_enhancer.py",
        "update_fares.py",
        "ga_consent_module.py",
        "extract_gtfs.py",
        "extract_av_ld.py",
        "update_weather.py",
        "update_alerts.py",
        "ping_indexnow.py",
    ]

    lines = [
        "========================================================================",
        "CERTIFICADO DE AUTORIA, PROPIEDAD INTELECTUAL E INTEGRIDAD DE SOFTWARE",
        "========================================================================",
        f"Sitio web y dominio : {BASE_URL}",
        f"Propietario titular : {OWNER_NAME}",
        f"Documento (DNI)     : {OWNER_DNI}",
        f"Version compilacion : {build_ver}",
        f"Fecha de emision    : {generated_iso}",
        "Derechos            : Todos los derechos reservados sobre codigo, diseno y estructura.",
        "",
        "--- HUELLAS CRIPTOGRAFICAS SHA-256 (ARTEFACTOS PUBLICADOS) ---",
    ]
    for rel in tracked_public:
        fp = out_dir / rel
        if fp.exists():
            lines.append(f"{_sha256_file(fp)}  public/{rel}")

    lines.append("")
    lines.append("--- HUELLAS CRIPTOGRAFICAS SHA-256 (MOTORES EN SERVIDOR) ---")
    for rel in tracked_scripts:
        fp = scripts_dir / rel
        if fp.exists():
            lines.append(f"{_sha256_file(fp)}  scripts/{rel}")

    body_for_seal = "\n".join(lines)
    master_seal = hashlib.sha256(body_for_seal.encode("utf-8")).hexdigest()
    lines.extend([
        "",
        f"SELLO MAESTRO SHA-256: {master_seal}",
        "========================================================================",
    ])
    _write_atomic(out_dir / "signature.txt", "\n".join(lines) + "\n")


C1_FARES_DATA = {
    "live_verified": False,
    "origin_zone": 4,
    "official_tariffs_url": "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/billetes-y-precios",
    "official_abonos_url": "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/abonos-y-descuentos",
    "zones": {
        "1-2": {"label": "Salto 1–2 zonas"},
        "3": {"label": "Salto 3 zonas"},
        "4": {"label": "Salto 4 zonas"},
        "6": {"label": "Línea completa (6 zonas)"},
    },
    "destinations_from_elche": [
        {"slug": "alicante", "name": "Alacant Terminal", "zone_key": "3", "travel": "~33 min directos"},
        {"slug": "sant-gabriel", "name": "Sant Gabriel (Alicante)", "zone_key": "3", "travel": "~26 min directos"},
        {"slug": "torrellano", "name": "Torrellano", "zone_key": "1-2", "travel": "~9 min directos"},
        {"slug": "elche-interno", "name": "Elx Parc ↔ Elx Carrús", "zone_key": "1-2", "travel": "3 min (1 parada)"},
        {"slug": "crevillent", "name": "Crevillent", "zone_key": "1-2", "travel": "~9 min directos"},
        {"slug": "albatera", "name": "Sant Isidre - Albatera - Catral", "zone_key": "1-2", "travel": "~16 min directos"},
        {"slug": "callosa", "name": "Callosa de Segura - Cox", "zone_key": "3", "travel": "~22 min directos"},
        {"slug": "orihuela", "name": "Orihuela - Miguel Hernández", "zone_key": "3", "travel": "~29 min directos"},
        {"slug": "beniel", "name": "Beniel", "zone_key": "4", "travel": "~39 min directos"},
        {"slug": "murcia", "name": "Murcia del Carmen", "zone_key": "4", "travel": "~51 min directos"},
    ],
}


def render_c1_fares_section(corridor: str = "alicante") -> str:
    default_slug = "murcia" if corridor == "murcia" else "alicante"
    active_zk = "4" if default_slug == "murcia" else "3"
    active_travel = "~51 min directos" if default_slug == "murcia" else "~33 min directos"
    z_label = C1_FARES_DATA["zones"][active_zk]["label"]

    opts = []
    for d in C1_FARES_DATA["destinations_from_elche"]:
        sel = " selected" if d["slug"] == default_slug else ""
        opts.append(
            f'<option value="{d["slug"]}" data-zk="{d["zone_key"]}" data-travel="{d["travel"]}"{sel}>Elche ↔ {d["name"]}</option>'
        )

    rows_spec = [
        ("1-2", "Salto 1–2 zonas", "Elx Parc ↔ Elx Carrús · Torrellano · Crevillent · Albatera-Catral", "3 a 16 min"),
        ("3", "Salto 3 zonas", "Alacant Terminal · Sant Gabriel · Callosa de Segura · Orihuela", "22 a 35 min"),
        ("4", "Salto 4 zonas", "Murcia del Carmen · Beniel", "39 a 54 min"),
        ("6", "6 zonas (eje completo)", "Recorrido íntegro Alacant Terminal ↔ Murcia del Carmen", "~1 h 25 min"),
    ]
    tr_html = []
    for zk, z_txt, desc, t_est in rows_spec:
        act_cls = ' class="is-active-zone"' if zk == active_zk else ""
        tr_html.append(
            f'<tr data-zone-row="{zk}"{act_cls}>'
            f'<td><span class="zone-pill">{z_txt}</span></td>'
            f"<td><strong>{desc}</strong></td>"
            f"<td>{t_est}</td>"
            f"</tr>"
        )

    return f"""<section class="panel" id="fares-panel" aria-label="Zonas, tarjeta +Renfe y tarifas oficiales Cercanías C-1">
      <h2 class="section-title">{ICONS["ticket"]} Zonas desde Elche, tarjeta +Renfe &amp; Tú y tarifas oficiales</h2>
      <div class="fares-calc-bar">
        <div class="fares-select-wrap">
          <label class="field-label" for="fare-dest-select">{ICONS["route"]} Calcular salto zonal:</label>
          <select id="fare-dest-select" class="fares-select" aria-label="Consultar zonas desde Elche">
            {"".join(opts)}
          </select>
        </div>
        <div class="fares-quick-result" id="fare-quick-result" aria-live="polite">
          <span class="zone-pill" id="fare-res-zone">{z_label}</span>
          <span class="travel-pill" id="fare-res-time">{ICONS["clock"]} {active_travel}</span>
          <a class="official-fare-btn" href="https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante" target="_blank" rel="noopener">Tarifas oficiales Renfe {ICONS["ext_link"]}</a>
        </div>
      </div>

      <div class="fares-table-wrap">
        <table class="fares-table">
          <thead>
            <tr>
              <th>Coronas / Zonas</th>
              <th>Estaciones conectadas con Elx Parc y Elx Carrús (Zona 4)</th>
              <th>Tiempo en tren</th>
            </tr>
          </thead>
          <tbody>
            {"".join(tr_html)}
          </tbody>
        </table>
      </div>

      <div class="abonos-grid">
        <div class="abono-card">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["ticket"]}</span><span>Billetes y Abonos Oficiales</span></div>
          <small>Renfe no publica los precios de Cercanías en su feed GTFS en tiempo real. Consulta el importe vigente para tu número de zonas y las bonificaciones activas directamente en Renfe.</small>
          <a class="abono-card-link" href="https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante" target="_blank" rel="noopener">Ver precios vigentes en Renfe.com {ICONS["ext_link"]}</a>
        </div>
        <div class="abono-card is-blue">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["card_rfid"]}</span><span>Tarjeta sin contacto +Renfe &amp; Tú</span></div>
          <small>Todos los billetes sencillos, ida y vuelta, Bonotren y abonos mensuales se cargan en la tarjeta reutilizable <strong>+Renfe &amp; Tú</strong> (disponible en máquinas autoventa y taquillas de Elx Parc y Carrús).</small>
        </div>
        <div class="abono-card is-emerald">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["gate_pass"]}</span><span>Validación en tornos y compra</span></div>
          <small>Valida siempre tu tarjeta o código QR en la app <strong>Renfe Cercanías</strong> antes de bajar al andén y consérvala hasta cruzar los tornos de salida en tu estación de destino.</small>
        </div>
      </div>
    </section>"""


def _pick_faq_icon_and_tone(q_text: str) -> tuple[str, str]:
    low = q_text.lower()
    if any(w in low for w in ("autobús", "autobus", "r4", "taxi", "ir desde", "acceso", "recorrido, paradas")):
        return ICONS["bus"], "tone-amber"
    if any(w in low for w in ("tarda", "cuánto", "cuanto", "antelación", "horario", "frecuencia", "regreso")):
        return ICONS["clock"], "tone-blue"
    if any(w in low for w in ("tarifa", "precio", "billete", "abono", "renfe &")):
        return ICONS["ticket"], ""
    if any(w in low for w in ("estación", "estacion", "paran", "dónde", "donde", "llega")):
        return ICONS["station"], "tone-emerald"
    if any(w in low for w in ("filtrar", "alternativa", "cómo", "como")):
        return ICONS["spark_help"], "tone-blue"
    return ICONS["train"], ""


def enhance_page_design(html_doc: str, mode: str = "c1") -> str:
    # 1. Cabeceras .section-title con insignia de color
    def _repl_h2(m: re.Match) -> str:
        full = m.group(0)
        if "sec-ico-badge" in full:
            return full
        svg_part, txt_part = m.group(1), m.group(2).strip()
        return f'<h2 class="section-title is-pro-{mode}"><span class="sec-ico-badge">{svg_part}</span><span class="sec-title-txt">{txt_part}</span></h2>'

    html_doc = re.sub(
        r'<h2 class="section-title">\s*(<svg\b[^>]*>.*?</svg>)\s*(.*?)</h2>',
        _repl_h2,
        html_doc,
        flags=re.S,
    )

    # 2. Tarjetas .route-card coloreadas por servicio + icono si falta
    def _repl_rc(m: re.Match) -> str:
        attrs, inner = m.group(1), m.group(2)
        if "rc-c1" in attrs or "rc-av" in attrs or "rc-md" in attrs:
            return m.group(0)
        href_m = re.search(r'href="([^"]+)"', attrs)
        href = href_m.group(1) if href_m else ""
        if "alta-velocidad" in href or "ave-" in href:
            rc_cls = "rc-av"
            default_ico = ICONS["hsr"]
        elif "tren-elche-" in href:
            rc_cls = "rc-md"
            default_ico = ICONS["train"]
        else:
            rc_cls = "rc-c1"
            default_ico = ICONS["train"]
        attrs_new = re.sub(r'class="([^"]*)"', lambda cm: f'class="{cm.group(1)} {rc_cls}"', attrs, count=1)
        if "<svg" not in inner:
            inner = f"{default_ico} {inner.lstrip()}"
        return f"<a {attrs_new}>{inner}</a>"

    html_doc = re.sub(
        r'<a\s+([^>]*class="[^"]*\broute-card\b[^"]*"[^>]*)>([\s\S]*?)</a>',
        _repl_rc,
        html_doc,
    )

    # 3. Preguntas frecuentes y desplegables .faq-item con iconos Pro y chevron giratorio
    def _repl_faq(m: re.Match) -> str:
        extra_cls, sum_html, body_html = m.group(1), m.group(2).strip(), m.group(3).strip()
        if "is-pro" in extra_cls:
            return m.group(0)
        sum_clean = re.sub(r"^\s*<svg\b[^>]*>.*?</svg>\s*", "", sum_html, flags=re.S).strip()
        ico_svg, tone_cls = _pick_faq_icon_and_tone(sum_clean)
        tone_part = f" {tone_cls}" if tone_cls else ""
        return (
            f'<details class="faq-item{extra_cls} is-pro is-{mode}">'
            f'<summary>'
            f'<span class="faq-q-ico{tone_part}">{ico_svg}</span>'
            f'<span class="faq-q-txt">{sum_clean}</span>'
            f'<span class="faq-chev-box" aria-hidden="true">{ICONS["chevron"]}</span>'
            f'</summary>'
            f'<div class="faq-ans">{body_html}</div>'
            f'</details>'
        )

    html_doc = re.sub(
        r'<details class="faq-item([^"]*)">\s*<summary>([\s\S]*?)</summary>([\s\S]*?)</details>',
        _repl_faq,
        html_doc,
    )
    return html_doc


def render_r4_guide_details() -> str:
    return f"""<details class="faq-item r4-stops-guide">
        <summary>{ICONS["route"]} Recorrido, paradas clave y margen recomendado en Autobús Línea R4</summary>
        <p>La línea periurbana <strong>R4 (Elche – Algoda – Matola – Estación AVE)</strong> enlaza las estaciones urbanas de Cercanías con la terminal de Alta Velocidad. Para pasar con calma el control de seguridad de equipajes de Adif (cierra 2 min antes de la salida), sube al autobús con al menos <strong>45–50 min de antelación</strong> desde el centro o <strong>40 min</strong> desde Carrús:</p>
        <div class="r4-stops-pills" aria-label="Paradas principales Línea R4">
          <span class="r4-stop-pill">Hospital General</span>
          <span>→</span>
          <span class="r4-stop-pill">Centro / Renfe Parc (~25 min al AVE)</span>
          <span>→</span>
          <span class="r4-stop-pill">Renfe Carrús (~18 min al AVE)</span>
          <span>→</span>
          <span class="r4-stop-pill">Barxell</span>
          <span>→</span>
          <span class="r4-stop-pill">CC Carrefour (~12 min)</span>
          <span>→</span>
          <span class="r4-stop-pill is-ave">Estación Elche AV (Matola)</span>
        </div>
        <p style="margin-top:8px;">Al desplegar cualquier tren AVE, Avlo o Avant en la lista superior verás calculada automáticamente la hora orientativa de salida desde Elche para ese tren concreto.</p>
      </details>"""


CANONICAL_PATHS_9 = [
    ("/", "1.0", "daily"),
    ("/elche-alicante/", "0.9", "daily"),
    ("/alicante-elche/", "0.9", "daily"),
    ("/elche-murcia/", "0.9", "daily"),
    ("/murcia-elche/", "0.9", "daily"),
    ("/alta-velocidad/", "0.9", "daily"),
    ("/ave-elche-madrid/", "0.9", "daily"),
    ("/tren-elche-valencia/", "0.85", "daily"),
    ("/tren-elche-cartagena/", "0.85", "daily"),
    ("/tren-elche-aeropuerto/", "0.9", "daily"),
    ("/ave-elche-albacete-cuenca/", "0.85", "daily"),
    ("/tren-elche-orihuela/", "0.85", "daily"),
    ("/pantalla/", "0.80", "daily"),
]


def ensure_full_sitemap(out_dir: Path, lastmod_date: str) -> None:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for rel_path, prio, freq in CANONICAL_PATHS_9:
        lines.append(
            f"  <url><loc>{BASE_URL}{rel_path}</loc>"
            f"<lastmod>{lastmod_date}</lastmod>"
            f"<changefreq>{freq}</changefreq>"
            f"<priority>{prio}</priority></url>"
        )
    lines.append("</urlset>")
    _write_atomic(out_dir / "sitemap.xml", "\n".join(lines) + "\n")

# === HOOK UI_PRO_ENHANCER ===
from ui_pro_enhancer import PRO_ENHANCER_CSS, pro_enhance_page, pro_render_c1_fares

SVG_ICON_CSS = SVG_ICON_CSS + "\n" + PRO_ENHANCER_CSS.strip() + "\n"


def render_c1_fares_section(corridor: str = "alicante") -> str:
    return pro_render_c1_fares(corridor, ICONS)


def enhance_page_design(html_doc: str, mode: str = "c1") -> str:
    return pro_enhance_page(html_doc, mode, ICONS)
