#!/usr/bin/env python3
"""Identidad diferenciada C-1 vs AVE/LD, tarjetas de estaciones Pro y tarifas oficiales Renfe."""
from __future__ import annotations

import json
import re
from pathlib import Path

FARES_JSON_PATH = Path("/srv/renfe/data/tarifas_c1.json")

PRO_ENHANCER_CSS = r"""
/* === 1. CONMUTADOR SUPERIOR DE ALTO IMPACTO (IMPOSIBLE DE IGNORAR) === */
.service-switch {
  gap: 10px !important;
  padding: 6px !important;
  background: rgba(15, 23, 42, 0.55) !important;
  border: 1px solid rgba(148, 163, 184, 0.28) !important;
}
.svc-pill-cta {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-top: 5px;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.69rem;
  font-weight: 800;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  width: fit-content;
}
body.page-mode-c1 .service-switch .svc-tab:not(.active-c1) {
  background: linear-gradient(135deg, #0c4a6e 0%, #0284c7 58%, #4338ca 100%) !important;
  border: 1.5px solid #38bdf8 !important;
  color: #ffffff !important;
  box-shadow: 0 6px 18px rgba(2, 132, 199, 0.34);
  opacity: 1 !important;
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}
body.page-mode-c1 .service-switch .svc-tab:not(.active-c1):hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 24px rgba(56, 189, 248, 0.45);
}
body.page-mode-c1 .service-switch .svc-tab:not(.active-c1) .svc-sub {
  color: #e0f2fe !important;
  opacity: 0.96 !important;
}
body.page-mode-c1 .svc-pill-cta {
  background: rgba(255, 255, 255, 0.18);
  color: #bae6fd;
  border: 1px solid rgba(186, 230, 253, 0.4);
}

/* === 2. FRANJA DESTACADA AVE / LARGA DISTANCIA EN PORTADA CERCANIAS === */
.av-spotlight-strip {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 14px;
  padding: 11px 15px;
  border-radius: 14px;
  background: linear-gradient(125deg, #082046 0%, #0369a1 55%, #4338ca 100%);
  color: #ffffff;
  border: 1px solid rgba(56, 189, 248, 0.45);
  box-shadow: 0 8px 22px rgba(3, 105, 161, 0.16);
}
.av-spot-left {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.84rem;
}
.av-spot-badge {
  padding: 3px 9px;
  border-radius: 7px;
  background: #38bdf8;
  color: #082046;
  font-size: 0.71rem;
  font-weight: 900;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  white-space: nowrap;
}
.av-spot-links {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.av-spot-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 11px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: #ffffff !important;
  font-size: 0.77rem;
  font-weight: 750;
  text-decoration: none;
  transition: background 0.15s ease, transform 0.15s ease;
}
.av-spot-chip:hover {
  background: rgba(255, 255, 255, 0.26);
  transform: translateY(-1px);
}

/* === 3. TEMA EXCLUSIVO PARA ALTA VELOCIDAD, LARGA Y MEDIA DISTANCIA === */
body.page-mode-av {
  background: #eef6ff;
}
[data-theme="dark"] body.page-mode-av,
html[data-theme="dark"] body.page-mode-av {
  background: #061022;
}
body.page-mode-av .topbar {
  background:
    repeating-linear-gradient(
      -45deg,
      rgba(56, 189, 248, 0.04) 0px,
      rgba(56, 189, 248, 0.04) 2px,
      transparent 2px,
      transparent 16px
    ),
    linear-gradient(132deg, #061531 0%, #0b376e 48%, #0284c7 85%, #4f46e5 100%) !important;
  border-bottom: 4px solid #38bdf8 !important;
}
body.page-mode-av .av-badge {
  background: linear-gradient(135deg, #7c3aed, #0284c7) !important;
  color: #fff !important;
  border: 1px solid rgba(196, 181, 253, 0.45);
}
body.page-mode-av .service-switch .active-av {
  background: linear-gradient(135deg, #0284c7, #4f46e5) !important;
  box-shadow: 0 6px 18px rgba(56, 189, 248, 0.35);
}
body.page-mode-av .service-switch .svc-tab:not(.active-av) {
  background: rgba(225, 29, 72, 0.22) !important;
  border: 1.5px solid rgba(251, 113, 133, 0.65) !important;
  color: #fff !important;
  opacity: 1 !important;
}
body.page-mode-av .service-switch .svc-tab:not(.active-av) .svc-sub {
  color: #ffe4e6 !important;
}
body.page-mode-av .svc-pill-cta.is-c1 {
  background: rgba(225, 29, 72, 0.35);
  color: #fecdd3;
  border: 1px solid rgba(253, 164, 175, 0.45);
}
body.page-mode-av .qnav-link.active {
  background: #38bdf8 !important;
  color: #061531 !important;
  border-color: #38bdf8 !important;
  font-weight: 800;
}
body.page-mode-av .next-board {
  background: linear-gradient(135deg, #071d42 0%, #0c3b78 58%, #1e3a8a 100%) !important;
  border: 1px solid rgba(56, 189, 248, 0.42) !important;
  box-shadow: 0 14px 30px rgba(7, 29, 66, 0.24) !important;
}
body.page-mode-av .next-board .board-kicker {
  color: #7dd3fc !important;
}
body.page-mode-av .next-board .pulse-dot {
  background: #38bdf8 !important;
  box-shadow: 0 0 0 5px rgba(56, 189, 248, 0.24) !important;
}
body.page-mode-av .next-board .board-arrow {
  color: #38bdf8 !important;
}
body.page-mode-av .next-board .board-countdown {
  background: linear-gradient(135deg, #0ea5e9, #2563eb) !important;
  color: #ffffff !important;
}
body.page-mode-av .panel {
  border-color: rgba(2, 132, 199, 0.18);
}

/* === 4. TARJETAS PRO DE LAS ESTACIONES DE ELCHE === */
.stations-grid.is-pro-stations {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(255px, 1fr));
  gap: 14px;
}
.st-pro-card {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 12px;
  padding: 15px 16px;
  border-radius: 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 4px solid #e11d48;
  box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
  transition: transform 0.16s ease, box-shadow 0.16s ease;
}
.st-pro-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.1);
}
.st-pro-card.tone-av {
  border-top-color: #0284c7;
  background: linear-gradient(180deg, rgba(2, 132, 199, 0.05), var(--surface) 46%);
}
.st-pro-card.tone-parc {
  border-top-color: #e11d48;
  background: linear-gradient(180deg, rgba(225, 29, 72, 0.045), var(--surface) 46%);
}
.st-pro-card.tone-carrus {
  border-top-color: #059669;
  background: linear-gradient(180deg, rgba(5, 150, 105, 0.045), var(--surface) 46%);
}
.st-pro-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}
.st-pro-title-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
}
.st-pro-ico {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: rgba(225, 29, 72, 0.12);
  color: #be123c;
}
.st-pro-card.tone-av .st-pro-ico {
  background: rgba(2, 132, 199, 0.14);
  color: #0284c7;
}
.st-pro-card.tone-carrus .st-pro-ico {
  background: rgba(5, 150, 105, 0.14);
  color: #059669;
}
[data-theme="dark"] .st-pro-ico { color: #fda4af; background: rgba(244, 63, 94, 0.2); }
[data-theme="dark"] .st-pro-card.tone-av .st-pro-ico { color: #7dd3fc; background: rgba(56, 189, 248, 0.2); }
[data-theme="dark"] .st-pro-card.tone-carrus .st-pro-ico { color: #6ee7b7; background: rgba(16, 185, 129, 0.2); }
.st-pro-name {
  font-size: 0.96rem;
  font-weight: 800;
  color: var(--text);
  line-height: 1.25;
}
.st-pro-zone {
  font-size: 0.74rem;
  font-weight: 600;
  color: var(--muted);
  margin-top: 2px;
}
.st-adif-code {
  padding: 3px 8px;
  border-radius: 7px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  font-size: 0.7rem;
  font-weight: 800;
  color: var(--muted);
  white-space: nowrap;
}
.st-pro-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.st-svc-pill {
  padding: 3px 8px;
  border-radius: 6px;
  font-size: 0.71rem;
  font-weight: 800;
  letter-spacing: 0.02em;
}
.st-svc-pill.p-ave { background: rgba(124, 58, 237, 0.13); color: #6d28d9; }
.st-svc-pill.p-avlo { background: rgba(2, 132, 199, 0.13); color: #0369a1; }
.st-svc-pill.p-md { background: rgba(5, 150, 105, 0.13); color: #047857; }
.st-svc-pill.p-c1 { background: rgba(225, 29, 72, 0.13); color: #be123c; }
[data-theme="dark"] .st-svc-pill.p-ave { background: rgba(167, 139, 250, 0.22); color: #ddd6fe; }
[data-theme="dark"] .st-svc-pill.p-avlo { background: rgba(56, 189, 248, 0.22); color: #bae6fd; }
[data-theme="dark"] .st-svc-pill.p-md { background: rgba(16, 185, 129, 0.22); color: #a7f3d0; }
[data-theme="dark"] .st-svc-pill.p-c1 { background: rgba(244, 63, 94, 0.22); color: #fecdd3; }
.st-pro-desc {
  font-size: 0.8rem;
  line-height: 1.48;
  color: var(--muted);
}
.st-pro-map-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 12px;
  border-radius: 9px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text) !important;
  font-size: 0.8rem;
  font-weight: 750;
  text-decoration: none !important;
  transition: background 0.15s ease, border-color 0.15s ease;
}
.st-pro-map-btn:hover {
  border-color: #0284c7;
  color: #0284c7 !important;
}
/* === 5. PANELES PLEGABLES CON BOTON LEER MAS / OCULTAR === */
.panel.has-sec-collapse {
  padding: 0 !important;
  overflow: hidden;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.panel.has-sec-collapse:hover {
  border-color: #94a3b8;
}
details.sec-collapse {
  width: 100%;
}
details.sec-collapse > summary.sec-collapse-summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 15px 18px;
  cursor: pointer;
  user-select: none;
  transition: background 0.16s ease;
}
details.sec-collapse > summary.sec-collapse-summary::-webkit-details-marker {
  display: none;
}
details.sec-collapse > summary.sec-collapse-summary:hover {
  background: rgba(148, 163, 184, 0.06);
}
.sec-sum-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
  flex: 1;
}
.sec-sum-titles {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.sec-sum-h2 {
  margin: 0 !important;
  padding: 0 !important;
  border: 0 !important;
  font-size: 1.03rem;
  font-weight: 800;
  letter-spacing: -0.01em;
  color: var(--text);
  line-height: 1.28;
}
.sec-sum-sub {
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--muted);
  line-height: 1.35;
}
.sec-more-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 13px;
  border-radius: 999px;
  font-size: 0.79rem;
  font-weight: 800;
  white-space: nowrap;
  flex-shrink: 0;
  background: rgba(225, 29, 72, 0.1);
  color: #be123c;
  border: 1px solid rgba(225, 29, 72, 0.26);
  transition: background 0.16s ease, color 0.16s ease, border-color 0.16s ease, transform 0.16s ease;
}
details.sec-collapse.is-av > summary .sec-more-btn {
  background: rgba(2, 132, 199, 0.11);
  color: #0284c7;
  border-color: rgba(2, 132, 199, 0.28);
}
[data-theme="dark"] .sec-more-btn {
  background: rgba(244, 63, 94, 0.18);
  color: #fda4af;
  border-color: rgba(244, 63, 94, 0.35);
}
[data-theme="dark"] details.sec-collapse.is-av > summary .sec-more-btn {
  background: rgba(56, 189, 248, 0.18);
  color: #7dd3fc;
  border-color: rgba(56, 189, 248, 0.35);
}
details.sec-collapse > summary.sec-collapse-summary:hover .sec-more-btn {
  transform: translateY(-1px);
}
.sec-more-btn .lbl-close {
  display: none;
}
.sec-more-chev {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.22s ease;
}
.sec-more-chev .ui-ico {
  width: 16px;
  height: 16px;
  opacity: 1;
}
details.sec-collapse[open] > summary.sec-collapse-summary {
  border-bottom: 1.5px solid var(--border);
  background: linear-gradient(90deg, rgba(225, 29, 72, 0.05), transparent);
}
details.sec-collapse.is-av[open] > summary.sec-collapse-summary {
  background: linear-gradient(90deg, rgba(2, 132, 199, 0.06), transparent);
}
details.sec-collapse[open] > summary .sec-more-btn {
  background: #e11d48;
  border-color: #e11d48;
  color: #ffffff;
}
details.sec-collapse.is-av[open] > summary .sec-more-btn {
  background: #0284c7;
  border-color: #0284c7;
  color: #ffffff;
}
details.sec-collapse[open] > summary .sec-more-btn .lbl-open {
  display: none;
}
details.sec-collapse[open] > summary .sec-more-btn .lbl-close {
  display: inline;
}
details.sec-collapse[open] > summary .sec-more-chev {
  transform: rotate(180deg);
}
.sec-collapse-body {
  padding: 16px 18px 18px;
}
@media (max-width: 560px) {
  details.sec-collapse > summary.sec-collapse-summary {
    padding: 13px 14px;
    gap: 10px;
  }
  .sec-sum-h2 {
    font-size: 0.94rem;
  }
  .sec-sum-sub {
    font-size: 0.74rem;
  }
  .sec-more-btn {
    padding: 6px 10px;
    font-size: 0.75rem;
  }
  .sec-collapse-body {
    padding: 14px;
  }
}
/* === 6. PUENTE CULTURAL PRO: A PIE DESDE ELX PARC (ELCHESEMUEVE.ES) === */
.cultura-bridge-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 13px;
}
@media (max-width: 700px) {
  .cultura-bridge-grid {
    grid-template-columns: 1fr;
  }
}
.cultura-card {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 11px;
  padding: 14px 16px;
  border-radius: 14px;
  background: linear-gradient(180deg, rgba(225, 29, 72, 0.035), var(--surface) 52%);
  border: 1px solid var(--border);
  border-top: 3.5px solid #e11d48;
  text-decoration: none !important;
  color: var(--text) !important;
  box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
  transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
}
.cultura-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 24px rgba(15, 23, 42, 0.09);
}
.cultura-card.tone-blue {
  border-top-color: #2563eb;
  background: linear-gradient(180deg, rgba(37, 99, 235, 0.045), var(--surface) 52%);
}
.cultura-card.tone-emerald {
  border-top-color: #059669;
  background: linear-gradient(180deg, rgba(5, 150, 105, 0.045), var(--surface) 52%);
}
.cultura-card.tone-amber {
  border-top-color: #d97706;
  background: linear-gradient(180deg, rgba(217, 119, 6, 0.05), var(--surface) 52%);
}
.cultura-card.tone-violet {
  border-top-color: #7c3aed;
  background: linear-gradient(180deg, rgba(124, 58, 237, 0.05), var(--surface) 52%);
}
.cultura-card.tone-cyan {
  border-top-color: #0891b2;
  background: linear-gradient(180deg, rgba(8, 145, 178, 0.05), var(--surface) 52%);
}

.cultura-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  min-height: 34px;
}
.cultura-venue-wrap {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}
.cultura-ico-box {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: rgba(225, 29, 72, 0.12);
  color: #be123c;
}
.cultura-ico-box svg,
.cultura-when svg,
.cultura-walk svg,
.cultura-cta svg,
.cultura-pill-link svg {
  width: 17px;
  height: 17px;
  stroke: currentColor;
  fill: none;
  stroke-width: 1.9;
  stroke-linecap: round;
  stroke-linejoin: round;
  flex-shrink: 0;
}
.cultura-card.tone-blue .cultura-ico-box { background: rgba(37, 99, 235, 0.12); color: #1d4ed8; }
.cultura-card.tone-emerald .cultura-ico-box { background: rgba(5, 150, 105, 0.12); color: #047857; }
.cultura-card.tone-amber .cultura-ico-box { background: rgba(217, 119, 6, 0.14); color: #b45309; }
.cultura-card.tone-violet .cultura-ico-box { background: rgba(124, 58, 237, 0.13); color: #6d28d9; }
.cultura-card.tone-cyan .cultura-ico-box { background: rgba(8, 145, 178, 0.13); color: #0e7490; }

[data-theme="dark"] .cultura-ico-box { background: rgba(244, 63, 94, 0.2); color: #fda4af; }
[data-theme="dark"] .cultura-card.tone-blue .cultura-ico-box { background: rgba(59, 130, 246, 0.22); color: #93c5fd; }
[data-theme="dark"] .cultura-card.tone-emerald .cultura-ico-box { background: rgba(16, 185, 129, 0.22); color: #6ee7b7; }
[data-theme="dark"] .cultura-card.tone-amber .cultura-ico-box { background: rgba(245, 158, 11, 0.22); color: #fcd34d; }
[data-theme="dark"] .cultura-card.tone-violet .cultura-ico-box { background: rgba(167, 139, 250, 0.22); color: #ddd6fe; }
[data-theme="dark"] .cultura-card.tone-cyan .cultura-ico-box { background: rgba(34, 211, 238, 0.2); color: #a5f3fc; }

.cultura-venue-name {
  font-size: 0.76rem;
  font-weight: 850;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: #be123c;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cultura-card.tone-blue .cultura-venue-name { color: #1d4ed8; }
.cultura-card.tone-emerald .cultura-venue-name { color: #047857; }
.cultura-card.tone-amber .cultura-venue-name { color: #b45309; }
.cultura-card.tone-violet .cultura-venue-name { color: #6d28d9; }
.cultura-card.tone-cyan .cultura-venue-name { color: #0e7490; }
[data-theme="dark"] .cultura-venue-name { color: #fda4af; }
[data-theme="dark"] .cultura-card.tone-blue .cultura-venue-name { color: #93c5fd; }
[data-theme="dark"] .cultura-card.tone-emerald .cultura-venue-name { color: #6ee7b7; }
[data-theme="dark"] .cultura-card.tone-amber .cultura-venue-name { color: #fcd34d; }
[data-theme="dark"] .cultura-card.tone-violet .cultura-venue-name { color: #ddd6fe; }
[data-theme="dark"] .cultura-card.tone-cyan .cultura-venue-name { color: #a5f3fc; }

.cultura-cat-pill {
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  font-size: 0.7rem;
  font-weight: 750;
  color: var(--muted);
  white-space: nowrap;
  flex-shrink: 0;
}
.cultura-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.cultura-title {
  margin: 0;
  font-size: 0.95rem;
  font-weight: 800;
  line-height: 1.34;
  color: var(--text);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.68em;
}
.cultura-when {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 0.78rem;
  font-weight: 650;
  color: var(--muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cultura-when svg {
  width: 14px;
  height: 14px;
  opacity: 0.85;
}
.cultura-foot-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-top: 9px;
  border-top: 1px solid var(--border);
}
.cultura-walk {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 9px;
  border-radius: 999px;
  background: var(--surface-2);
  font-size: 0.73rem;
  font-weight: 700;
  color: var(--muted);
}
.cultura-walk svg {
  width: 13.5px;
  height: 13.5px;
}
.cultura-cta {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 0.77rem;
  font-weight: 800;
  color: #0284c7;
  white-space: nowrap;
  transition: transform 0.15s ease;
}
.cultura-card:hover .cultura-cta {
  transform: translateX(2px);
}
[data-theme="dark"] .cultura-cta {
  color: #38bdf8;
}

.cultura-pills-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px dashed var(--border);
}
.cultura-pill-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 999px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  font-size: 0.77rem;
  font-weight: 750;
  color: var(--text) !important;
  text-decoration: none !important;
  transition: border-color 0.15s ease, transform 0.15s ease, color 0.15s ease;
}
.cultura-pill-link svg {
  width: 14.5px;
  height: 14.5px;
  color: #0284c7;
}
.cultura-pill-link.p-rose svg { color: #e11d48; }
.cultura-pill-link.p-amber svg { color: #d97706; }
.cultura-pill-link.p-emerald svg { color: #059669; }
.cultura-pill-link:hover {
  border-color: #0284c7;
  color: #0284c7 !important;
  transform: translateY(-1px);
}

/* === 7. PUNTUALIDAD GTFS-RT, PILDORA JUNTO AL SELECTOR Y #TREN-HHMM === */
.rt-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 0.71rem;
  font-weight: 800;
  white-space: nowrap;
  vertical-align: middle;
}
.rt-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}
.rt-ontime {
  background: rgba(5, 150, 105, 0.14);
  color: #047857;
  border: 1px solid rgba(5, 150, 105, 0.28);
}
.rt-delay {
  background: rgba(217, 119, 6, 0.16);
  color: #b45309;
  border: 1px solid rgba(217, 119, 6, 0.38);
}
.rt-severe,
.rt-canceled {
  background: rgba(225, 29, 72, 0.16);
  color: #be123c;
  border: 1px solid rgba(225, 29, 72, 0.38);
}
[data-theme="dark"] .rt-ontime { background: rgba(16, 185, 129, 0.2); color: #6ee7b7; }
[data-theme="dark"] .rt-delay { background: rgba(245, 158, 11, 0.22); color: #fcd34d; }
[data-theme="dark"] .rt-severe,
[data-theme="dark"] .rt-canceled { background: rgba(244, 63, 94, 0.24); color: #fda4af; }
.next-board .rt-badge {
  margin-left: 6px;
  background: rgba(16, 185, 129, 0.24);
  color: #a7f3d0;
  border-color: rgba(110, 231, 183, 0.42);
}
.next-board .rt-badge.rt-delay {
  background: rgba(245, 158, 11, 0.28);
  color: #fde68a;
  border-color: rgba(252, 211, 77, 0.48);
}
.next-board .rt-badge.rt-severe,
.next-board .rt-badge.rt-canceled {
  background: rgba(244, 63, 94, 0.32);
  color: #fecdd3;
  border-color: rgba(253, 164, 175, 0.52);
}

/* Pildora compacta fija integrada dentro del panel selector */
.selector-return-wrap {
  margin-top: 11px;
  padding-top: 10px;
  border-top: 1px dashed var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
}
.selector-return-wrap[hidden] { display: none !important; }
.selector-return-pill {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  padding: 5px 11px;
  border-radius: 999px;
  background: rgba(2, 132, 199, 0.09);
  border: 1px solid rgba(2, 132, 199, 0.25);
  color: var(--text);
  font-size: 0.78rem;
  line-height: 1.3;
}
.selector-return-pill svg {
  width: 14px;
  height: 14px;
  color: #0284c7;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  flex-shrink: 0;
}
.selector-return-pill strong {
  font-weight: 850;
  color: #0369a1;
  font-variant-numeric: tabular-nums;
}
[data-theme="dark"] .selector-return-pill {
  background: rgba(56, 189, 248, 0.13);
  border-color: rgba(56, 189, 248, 0.3);
}
[data-theme="dark"] .selector-return-pill strong,
[data-theme="dark"] .selector-return-pill svg {
  color: #7dd3fc;
}
.selector-return-pill.is-urgent {
  background: rgba(245, 158, 11, 0.15);
  border-color: rgba(245, 158, 11, 0.42);
}
.selector-return-pill.is-urgent strong,
.selector-return-pill.is-urgent svg {
  color: #b45309;
}
[data-theme="dark"] .selector-return-pill.is-urgent strong,
[data-theme="dark"] .selector-return-pill.is-urgent svg {
  color: #fcd34d;
}
.selector-return-pill.is-ended {
  background: var(--surface-2);
  border-color: var(--border);
  opacity: 0.85;
}
.lr-jump-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font: 750 0.75rem/1.2 inherit;
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease;
}
.lr-jump-btn:hover {
  border-color: #0284c7;
  color: #0284c7;
}

/* Resaltado y boton Compartir #tren-HHMM */
.train-row.is-shared-target {
  border: 2px solid #0284c7 !important;
  box-shadow: 0 0 0 4px rgba(2, 132, 199, 0.2) !important;
  border-radius: 12px;
  scroll-margin-top: 84px;
}
.share-train-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font: 750 0.76rem/1.2 inherit;
  cursor: pointer;
  text-decoration: none;
}
.share-train-btn:hover {
  border-color: #0284c7;
  color: #0284c7;
}
.next-board .share-train-btn {
  background: rgba(255, 255, 255, 0.14);
  border-color: rgba(255, 255, 255, 0.28);
  color: #ffffff;
}
.next-board .share-train-btn:hover {
  background: rgba(255, 255, 255, 0.24);
  color: #ffffff;
}
.share-train-btn svg {
  width: 14.5px;
  height: 14.5px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.share-train-wrap {
  margin-top: 9px;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
  display: flex;
  justify-content: flex-end;
}

.pwa-install-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 999px;
  border: 1px solid rgba(56, 189, 248, 0.48);
  background: rgba(2, 132, 199, 0.28);
  color: #ffffff;
  font: 750 0.75rem/1 inherit;
  cursor: pointer;
  white-space: nowrap;
}
.pwa-install-btn[hidden] { display: none !important; }
.pwa-install-btn:hover { background: rgba(2, 132, 199, 0.45); }
.pwa-install-btn svg {
  width: 14px;
  height: 14px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* === 8. RADAR LINEAL EN VIVO ESTILO METRO (GTFS-RT VEHICLE_POSITIONS) === */
.metro-radar-card {
  margin: 0 0 16px;
  border-radius: 16px;
  background: var(--surface);
  border: 1.5px solid var(--border);
  box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
  overflow: hidden;
}
body.page-mode-av .metro-radar-card {
  border-color: rgba(2, 132, 199, 0.34);
}
.metro-radar-card > details > summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 12px 16px;
  cursor: pointer;
  user-select: none;
  background: linear-gradient(90deg, rgba(225, 29, 72, 0.06), transparent 70%);
}
body.page-mode-av .metro-radar-card > details > summary {
  background: linear-gradient(90deg, rgba(2, 132, 199, 0.09), transparent 70%);
}
.metro-radar-card > details > summary::-webkit-details-marker { display: none; }
.radar-head-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}
.radar-live-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.22);
  animation: radarPulse 1.9s infinite ease-in-out;
  flex-shrink: 0;
}
.radar-live-dot.is-idle {
  background: #94a3b8;
  box-shadow: none;
  animation: none;
}
@keyframes radarPulse {
  0%, 100% { box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.26); }
  50% { box-shadow: 0 0 0 7px rgba(16, 185, 129, 0.06); }
}
.radar-title-txt {
  font-size: 0.92rem;
  font-weight: 850;
  color: var(--text);
  letter-spacing: -0.01em;
}
.radar-sub-meta {
  font-size: 0.74rem;
  font-weight: 650;
  color: var(--muted);
}
.radar-head-right {
  display: flex;
  align-items: center;
  gap: 8px;
}
.radar-src-pill {
  padding: 3px 9px;
  border-radius: 999px;
  font-size: 0.7rem;
  font-weight: 800;
  background: rgba(16, 185, 129, 0.13);
  color: #047857;
  border: 1px solid rgba(16, 185, 129, 0.3);
}
.radar-src-pill.is-est {
  background: rgba(2, 132, 199, 0.11);
  color: #0369a1;
  border-color: rgba(2, 132, 199, 0.28);
}
[data-theme="dark"] .radar-src-pill { color: #6ee7b7; background: rgba(16, 185, 129, 0.2); }
[data-theme="dark"] .radar-src-pill.is-est { color: #7dd3fc; background: rgba(56, 189, 248, 0.18); }
.radar-toggle-lbl {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  font-size: 0.73rem;
  font-weight: 750;
  color: var(--text);
}
.metro-radar-card details[open] .radar-toggle-lbl .r-open { display: none; }
.metro-radar-card details:not([open]) .radar-toggle-lbl .r-close { display: none; }

.radar-body {
  padding: 10px 14px 14px;
  border-top: 1px solid var(--border);
}
.radar-legend-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 6px;
  font-size: 0.73rem;
  font-weight: 700;
  color: var(--muted);
}
.radar-leg-items {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}
.radar-leg-dot {
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  margin-right: 4px;
  vertical-align: middle;
}
.radar-leg-alc { background: #e11d48; }
body.page-mode-av .radar-leg-alc { background: #0284c7; }
.radar-leg-mur { background: #0d9488; }

.radar-svg-scroll {
  width: 100%;
  overflow-x: auto;
  padding-bottom: 4px;
  -webkit-overflow-scrolling: touch;
}
.radar-svg {
  display: block;
  width: 100%;
  min-width: 680px;
  height: auto;
}
.radar-rail-bg {
  stroke: var(--border);
  stroke-width: 4;
  stroke-linecap: round;
}
.radar-rail-dir-mur {
  stroke: rgba(13, 148, 136, 0.35);
  stroke-width: 3.5;
  stroke-dasharray: 6 5;
}
.radar-rail-dir-alc {
  stroke: rgba(225, 29, 72, 0.38);
  stroke-width: 3.5;
}
body.page-mode-av .radar-rail-dir-alc {
  stroke: rgba(2, 132, 199, 0.45);
}
.radar-st-tick {
  stroke: var(--border);
  stroke-width: 2;
}
.radar-st-node {
  fill: var(--surface);
  stroke: #64748b;
  stroke-width: 2.4;
}
.radar-st-node.is-elche {
  stroke: #e11d48;
  stroke-width: 3.2;
}
body.page-mode-av .radar-st-node.is-elche {
  stroke: #0284c7;
}
.radar-st-lbl {
  font-size: 11px;
  font-weight: 700;
  fill: var(--muted);
  font-family: system-ui, -apple-system, sans-serif;
}
.radar-st-lbl.is-elche {
  font-weight: 900;
  fill: var(--text);
}
.radar-train-g {
  cursor: pointer;
  transition: opacity 0.2s ease;
}
.radar-train-halo {
  fill: rgba(225, 29, 72, 0.22);
}
body.page-mode-av .radar-train-halo {
  fill: rgba(2, 132, 199, 0.24);
}
.radar-train-g.is-mur .radar-train-halo {
  fill: rgba(13, 148, 136, 0.24);
}
.radar-train-pill {
  fill: #e11d48;
  stroke: #ffffff;
  stroke-width: 1.8;
}
body.page-mode-av .radar-train-pill {
  fill: #0284c7;
}
.radar-train-g.is-mur .radar-train-pill {
  fill: #0d9488;
}
.radar-train-g.is-delayed .radar-train-pill {
  fill: #d97706;
}
.radar-train-g.is-selected .radar-train-pill {
  stroke: #0f172a;
  stroke-width: 2.8;
}
[data-theme="dark"] .radar-train-g.is-selected .radar-train-pill {
  stroke: #f8fafc;
}
.radar-train-txt {
  font-size: 9.5px;
  font-weight: 850;
  fill: #ffffff;
  font-family: system-ui, -apple-system, sans-serif;
  pointer-events: none;
}

.radar-chips-list {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 9px;
}
.radar-unit-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text);
  font: 700 0.75rem/1.25 inherit;
  cursor: pointer;
  text-align: left;
}
.radar-unit-chip.is-selected {
  border-color: #0284c7;
  box-shadow: 0 0 0 2px rgba(2, 132, 199, 0.18);
}
.radar-chip-dir {
  padding: 2px 6px;
  border-radius: 5px;
  font-size: 0.68rem;
  font-weight: 850;
  color: #ffffff;
  background: #e11d48;
}
body.page-mode-av .radar-chip-dir { background: #0284c7; }
.radar-chip-dir.is-mur { background: #0d9488; }
.radar-chip-delay {
  font-weight: 800;
  color: #b45309;
}
[data-theme="dark"] .radar-chip-delay { color: #fcd34d; }
.radar-empty-msg {
  margin: 6px 0 0;
  font-size: 0.78rem;
  color: var(--muted);
}

/* === 9. COPILOTO GPS: ESTACION MAS CERCANA Y CALCULO DE LLEGADA A PIE === */
.gps-top-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 11px;
  border-radius: 999px;
  border: 1px solid rgba(16, 185, 129, 0.45);
  background: rgba(5, 150, 105, 0.24);
  color: #ffffff;
  font: 750 0.75rem/1 inherit;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.15s ease, transform 0.15s ease;
}
.gps-top-btn:hover {
  background: rgba(5, 150, 105, 0.4);
  transform: translateY(-1px);
}
.gps-top-btn.is-locating {
  opacity: 0.78;
  cursor: wait;
}
.gps-top-btn svg,
.gps-inline-btn svg,
.gps-act-btn svg {
  width: 14px;
  height: 14px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
  flex-shrink: 0;
}
.gps-inline-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid rgba(5, 150, 105, 0.34);
  background: rgba(5, 150, 105, 0.1);
  color: #047857;
  font: 800 0.75rem/1.2 inherit;
  cursor: pointer;
  transition: background 0.15s ease, transform 0.15s ease;
}
.gps-inline-btn:hover {
  background: rgba(5, 150, 105, 0.18);
  transform: translateY(-1px);
}
[data-theme="dark"] .gps-inline-btn {
  background: rgba(16, 185, 129, 0.18);
  border-color: rgba(52, 211, 153, 0.38);
  color: #6ee7b7;
}

.gps-copilot-card {
  margin: 0 0 15px;
  padding: 14px 16px;
  border-radius: 15px;
  background: linear-gradient(135deg, rgba(5, 150, 105, 0.08), var(--surface) 62%);
  border: 1.5px solid rgba(5, 150, 105, 0.34);
  box-shadow: 0 6px 20px rgba(15, 23, 42, 0.06);
}
.gps-copilot-card[hidden] { display: none !important; }
.gps-copilot-card.is-warn {
  background: linear-gradient(135deg, rgba(217, 119, 6, 0.1), var(--surface) 62%);
  border-color: rgba(217, 119, 6, 0.4);
}
.gps-copilot-card.is-error {
  background: linear-gradient(135deg, rgba(225, 29, 72, 0.08), var(--surface) 62%);
  border-color: rgba(225, 29, 72, 0.36);
}
.gps-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
}
.gps-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 0.72rem;
  font-weight: 850;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: #047857;
}
.gps-copilot-card.is-warn .gps-kicker { color: #b45309; }
.gps-copilot-card.is-error .gps-kicker { color: #be123c; }
[data-theme="dark"] .gps-kicker { color: #6ee7b7; }
[data-theme="dark"] .gps-copilot-card.is-warn .gps-kicker { color: #fcd34d; }
[data-theme="dark"] .gps-copilot-card.is-error .gps-kicker { color: #fda4af; }

.gps-main-title {
  margin: 4px 0 2px;
  font-size: 0.98rem;
  font-weight: 850;
  color: var(--text);
  line-height: 1.3;
}
.gps-sub-detail {
  margin: 0;
  font-size: 0.81rem;
  color: var(--muted);
  line-height: 1.4;
}
.gps-verdict-box {
  margin-top: 10px;
  padding: 9px 12px;
  border-radius: 10px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.83rem;
  color: var(--text);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.gps-verdict-ok {
  font-weight: 800;
  color: #047857;
}
.gps-verdict-tight {
  font-size: 0.77rem;
  font-weight: 700;
  color: #b45309;
}
[data-theme="dark"] .gps-verdict-ok { color: #6ee7b7; }
[data-theme="dark"] .gps-verdict-tight { color: #fcd34d; }

.gps-actions-row {
  margin-top: 11px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.gps-act-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--text) !important;
  font: 750 0.76rem/1.2 inherit;
  text-decoration: none !important;
  cursor: pointer;
}
.gps-act-btn.is-primary {
  background: #059669;
  border-color: #059669;
  color: #ffffff !important;
}
.gps-act-btn:hover {
  border-color: #059669;
}
.gps-close-x {
  padding: 4px 8px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  color: var(--muted);
  font: 750 0.74rem/1 inherit;
  cursor: pointer;
}
@media (max-width: 520px) {
  .gps-top-btn span { display: none; }
  .gps-top-btn { padding: 6px 8px; }
}

/* === 10. DETECTOR DE FESTIVOS, PUENTE DE DICIEMBRE Y NAVIDAD === */
.special-days-card {
  margin: 0 0 14px;
  border-radius: 15px;
  background: linear-gradient(95deg, rgba(217, 119, 6, 0.1), var(--surface) 68%);
  border: 1.5px solid rgba(217, 119, 6, 0.36);
  box-shadow: 0 5px 16px rgba(15, 23, 42, 0.05);
  overflow: hidden;
}
.special-days-card[hidden] { display: none !important; }
.special-days-card.is-selected-fest {
  border-color: #e11d48;
  background: linear-gradient(95deg, rgba(225, 29, 72, 0.1), var(--surface) 68%);
}
.special-days-card > details > summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 11px 15px;
  cursor: pointer;
  user-select: none;
}
.special-days-card > details > summary::-webkit-details-marker { display: none; }
.sp-sum-left {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
  flex: 1;
}
.sp-ico-box {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background: rgba(217, 119, 6, 0.16);
  color: #b45309;
}
.special-days-card.is-selected-fest .sp-ico-box {
  background: rgba(225, 29, 72, 0.16);
  color: #be123c;
}
[data-theme="dark"] .sp-ico-box {
  background: rgba(245, 158, 11, 0.22);
  color: #fcd34d;
}
[data-theme="dark"] .special-days-card.is-selected-fest .sp-ico-box {
  background: rgba(244, 63, 94, 0.22);
  color: #fda4af;
}
.sp-ico-box svg {
  width: 17px;
  height: 17px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.sp-headline {
  font-size: 0.87rem;
  font-weight: 850;
  color: var(--text);
  line-height: 1.28;
}
.sp-subline {
  font-size: 0.76rem;
  font-weight: 600;
  color: var(--muted);
  line-height: 1.32;
}
.sp-sum-actions {
  display: flex;
  align-items: center;
  gap: 7px;
  flex-shrink: 0;
}
.sp-toggle-pill {
  padding: 5px 11px;
  border-radius: 999px;
  border: 1px solid rgba(217, 119, 6, 0.38);
  background: var(--surface);
  font-size: 0.74rem;
  font-weight: 800;
  color: #b45309;
  white-space: nowrap;
}
[data-theme="dark"] .sp-toggle-pill {
  color: #fcd34d;
  border-color: rgba(252, 211, 77, 0.35);
}
.special-days-card details[open] .sp-toggle-pill .sp-lbl-open { display: none; }
.special-days-card details:not([open]) .sp-toggle-pill .sp-lbl-close { display: none; }

.sp-drawer-body {
  padding: 12px 15px 15px;
  border-top: 1px solid var(--border);
  background: var(--surface);
}
.sp-base-note {
  margin: 0 0 10px;
  font-size: 0.76rem;
  color: var(--muted);
}
.sp-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(235px, 1fr));
  gap: 10px;
}
.sp-day-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 8px;
  padding: 11px 13px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-left: 4px solid #d97706;
}
.sp-day-card.tag-navidad { border-left-color: #e11d48; }
.sp-day-card.tag-local { border-left-color: #0284c7; }
.sp-day-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.sp-day-date {
  font-size: 0.75rem;
  font-weight: 850;
  text-transform: uppercase;
  letter-spacing: 0.02em;
  color: #b45309;
}
.sp-day-card.tag-navidad .sp-day-date { color: #be123c; }
.sp-day-card.tag-local .sp-day-date { color: #0369a1; }
[data-theme="dark"] .sp-day-date { color: #fcd34d; }
[data-theme="dark"] .sp-day-card.tag-navidad .sp-day-date { color: #fda4af; }
[data-theme="dark"] .sp-day-card.tag-local .sp-day-date { color: #7dd3fc; }

.sp-count-badge {
  padding: 2px 7px;
  border-radius: 999px;
  font-size: 0.69rem;
  font-weight: 800;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text);
}
.sp-day-name {
  font-size: 0.88rem;
  font-weight: 850;
  color: var(--text);
  line-height: 1.25;
}
.sp-day-times {
  font-size: 0.75rem;
  color: var(--muted);
  line-height: 1.38;
  font-variant-numeric: tabular-nums;
}
.sp-day-times strong {
  color: var(--text);
}
.sp-badges-row {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.sp-mini-pill {
  padding: 2px 7px;
  border-radius: 6px;
  font-size: 0.69rem;
  font-weight: 750;
  background: rgba(217, 119, 6, 0.13);
  color: #b45309;
}
[data-theme="dark"] .sp-mini-pill {
  background: rgba(245, 158, 11, 0.2);
  color: #fcd34d;
}
.sp-pick-btn {
  align-self: flex-start;
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font: 750 0.74rem/1.2 inherit;
  cursor: pointer;
  transition: border-color 0.15s ease, color 0.15s ease;
}
.sp-pick-btn:hover {
  border-color: #0284c7;
  color: #0284c7;
}

.tv-mode-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 10px;
  border-radius: 999px;
  border: 1px solid rgba(251, 191, 36, 0.42);
  background: rgba(251, 191, 36, 0.14);
  color: #fde68a !important;
  font: 750 0.74rem/1 inherit;
  text-decoration: none !important;
  white-space: nowrap;
}
.tv-mode-link:hover { background: rgba(251, 191, 36, 0.26); }
.tv-mode-link svg {
  width: 14px;
  height: 14px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
}
@media (max-width: 640px) {
  .tv-mode-link span { display: none; }
  .tv-mode-link { padding: 6px 8px; }
}

/* === 11. BARRA COMPACTA DE TARIFAS POR ZONA EN UNA SOLA LINEA === */
.fare-compact-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px 14px;
  padding: 12px 15px;
  margin: 0 0 14px;
  border-radius: 13px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.fare-compact-left {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
  flex: 0 1 auto;
}
.fare-compact-lbl {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.72rem;
  font-weight: 850;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--muted);
  white-space: nowrap;
}
.fare-compact-lbl svg,
.fare-t-badge svg {
  width: 14px;
  height: 14px;
  stroke: currentColor;
  fill: none;
  stroke-width: 2;
  flex-shrink: 0;
}
.fare-compact-select {
  padding: 7px 12px;
  border-radius: 9px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font: 800 0.84rem/1.2 inherit;
  max-width: 290px;
  width: 100%;
  cursor: pointer;
}
.fare-compact-right {
  display: inline-flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 7px 10px;
  font-size: 0.84rem;
  color: var(--text);
}
.fare-z-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 11px;
  border-radius: 999px;
  background: rgba(225, 29, 72, 0.12);
  color: #be123c;
  font-size: 0.76rem;
  font-weight: 850;
  white-space: nowrap;
  flex-shrink: 0;
}
[data-theme="dark"] .fare-z-badge {
  background: rgba(244, 63, 94, 0.22);
  color: #fda4af;
}
.fare-p-inline {
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.fare-p-inline strong {
  font-weight: 850;
  color: var(--text);
}
.fare-dot {
  color: var(--muted);
  margin: 0 2px;
}
.fare-t-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(2, 132, 199, 0.12);
  color: #0369a1;
  font-size: 0.76rem;
  font-weight: 800;
  white-space: nowrap;
  flex-shrink: 0;
}
[data-theme="dark"] .fare-t-badge {
  background: rgba(56, 189, 248, 0.2);
  color: #7dd3fc;
}
@media (max-width: 680px) {
  .fare-compact-left,
  .fare-compact-select {
    width: 100%;
    max-width: none;
  }
  .fare-p-inline {
    white-space: normal;
  }
}

/* === 12. ICONOS ACCESIBILIDAD PMR, PARKING BICI (P+BICI) Y CONEXIONES C-1 === */
.c1-st-badges {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-left: 6px;
  vertical-align: middle;
  line-height: 1;
}
.c1-ico-pmr {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 5px;
  background: #1d68d8;
  color: #ffffff;
  flex-shrink: 0;
}
.c1-ico-pmr svg {
  width: 13px;
  height: 13px;
  stroke: #ffffff;
  fill: none;
  stroke-width: 2.1;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.c1-ico-pbike {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  height: 20px;
  padding: 0 5px;
  border-radius: 5px;
  background: #2eb85c;
  color: #052e16;
  font-size: 0.68rem;
  font-weight: 900;
  letter-spacing: -0.02em;
  flex-shrink: 0;
}
.c1-pb-sep {
  width: 1px;
  height: 11px;
  background: rgba(5, 46, 22, 0.42);
}
.c1-ico-pbike svg {
  width: 14px;
  height: 14px;
  stroke: #052e16;
  fill: none;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.c1-ico-conn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 20px;
  padding: 0 5px;
  border-radius: 5px;
  font-size: 0.65rem;
  font-weight: 900;
  color: #ffffff;
  flex-shrink: 0;
}
.c1-ico-conn.is-c2 { background: #15803d; }
.c1-ico-conn.is-c3 { background: #7e22ce; }

.c1-stations-line-details {
  margin-top: 11px;
  border-top: 1px dashed var(--border);
  padding-top: 9px;
}
.c1-stations-line-details > summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  cursor: pointer;
  font-size: 0.78rem;
  font-weight: 800;
  color: var(--text);
  user-select: none;
}
.c1-stations-line-details > summary::-webkit-details-marker { display: none; }
.c1-st-sum-pill {
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface-2);
  font-size: 0.72rem;
  font-weight: 750;
  color: var(--muted);
}
.c1-stations-line-details[open] .c1-st-sum-pill .s-open { display: none; }
.c1-stations-line-details:not([open]) .c1-st-sum-pill .s-close { display: none; }

.c1-line-guide-wrap {
  margin-top: 10px;
  padding: 11px 13px;
  border-radius: 12px;
  background: var(--surface-2);
  border: 1px solid var(--border);
}
.c1-line-guide-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
  font-size: 0.74rem;
  color: var(--muted);
}
.c1-line-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.c1-line-legend span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-weight: 700;
}
.c1-flip-dir-btn {
  padding: 4px 10px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  font: 750 0.73rem/1.2 inherit;
  cursor: pointer;
}
.c1-flip-dir-btn:hover { border-color: #e11d48; }

.c1-vtrack-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(225px, 1fr));
  gap: 6px 14px;
}
.c1-vtrack-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 9px;
  border-radius: 8px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: 0.8rem;
  font-weight: 750;
  color: var(--text);
}
.c1-vtrack-item.is-elche {
  border-color: rgba(225, 29, 72, 0.42);
  background: rgba(225, 29, 72, 0.05);
}
.c1-vtrack-name {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
}
.c1-vtrack-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #64748b;
  flex-shrink: 0;
}
.c1-vtrack-item.is-elche .c1-vtrack-dot {
  background: #e11d48;
  box-shadow: 0 0 0 3px rgba(225, 29, 72, 0.18);
}
.c1-no-serv {
  font-size: 0.69rem;
  font-weight: 650;
  color: var(--muted);
}
"""


def load_official_fares() -> dict:
    if FARES_JSON_PATH.exists():
        try:
            d = json.loads(FARES_JSON_PATH.read_text(encoding="utf-8"))
            if isinstance(d.get("zones"), dict) and "3" in d["zones"]:
                return d
        except Exception:
            pass
    return {
        "source_url": "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/tarifas/billetes",
        "bonotren_url": "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/tarifas/abonos/bonotren",
        "rules_note": "Máximo 2 horas para iniciar viaje tras la compra. En Ida y Regreso, la vuelta debe realizarse el mismo día.",
        "zones": {
            "1": {"label": "1 Zona", "single": "1,80 €", "round": "3,60 €", "bono10": "11,90 €"},
            "2": {"label": "2 Zonas", "single": "2,00 €", "round": "4,00 €", "bono10": "13,70 €"},
            "3": {"label": "3 Zonas", "single": "2,70 €", "round": "5,40 €", "bono10": "18,40 €"},
            "4": {"label": "4 Zonas", "single": "3,70 €", "round": "7,40 €", "bono10": "24,90 €"},
            "5": {"label": "5 Zonas", "single": "4,20 €", "round": "8,40 €", "bono10": "28,85 €"},
            "6": {"label": "6 Zonas", "single": "5,75 €", "round": "11,50 €", "bono10": "38,30 €"},
            "7": {"label": "7 Zonas", "single": "7,95 €", "round": "15,90 €", "bono10": "56,35 €"},
        },
    }


def pro_render_c1_fares(corridor: str, icons: dict) -> str:
    fdata = load_official_fares()
    zones = fdata["zones"]
    default_slug = "murcia" if corridor == "murcia" else "alicante"
    active_zk = "4" if default_slug == "murcia" else "3"
    active_travel = "~51 min" if default_slug == "murcia" else "~33 min"
    z_act = zones[active_zk]

    dests = [
        ("alicante", "Alacant Terminal", "3", "~33 min"),
        ("sant-gabriel", "Sant Gabriel (Alicante)", "3", "~26 min"),
        ("torrellano", "Torrellano", "2", "~9 min"),
        ("elche-interno", "Elx Parc ↔ Elx Carrús", "1", "3 min"),
        ("crevillent", "Crevillent", "2", "~9 min"),
        ("albatera", "San Isidro - Albatera - Catral", "2", "~16 min"),
        ("callosa", "Callosa de Segura - Cox", "3", "~22 min"),
        ("orihuela", "Orihuela - Miguel Hernández", "3", "~29 min"),
        ("beniel", "Beniel", "4", "~39 min"),
        ("murcia", "Murcia del Carmen", "4", "~51 min"),
        ("c1-completa", "Alacant Terminal ↔ Murcia (línea completa)", "6", "~1 h 25 min"),
    ]
    opts = []
    for slug, name, zk, trv in dests:
        sel = " selected" if slug == default_slug else ""
        opts.append(f'<option value="{slug}" data-zk="{zk}" data-travel="{trv}"{sel}>Elche ↔ {name}</option>' if slug != "c1-completa" else f'<option value="{slug}" data-zk="{zk}" data-travel="{trv}">{name}</option>')

    rows_desc = [
        ("1", "Urbano Elx Parc ↔ Elx Carrús (misma zona)"),
        ("2", "Torrellano · Crevillent · San Isidro-Albatera-Catral"),
        ("3", "Alacant Terminal · Sant Gabriel · Callosa de Segura · Orihuela"),
        ("4", "Beniel · Murcia del Carmen"),
        ("5", "Trayectos de 5 zonas del núcleo Murcia/Alicante"),
        ("6", "Línea C-1 completa (Alacant Terminal ↔ Murcia del Carmen)"),
        ("7", "Recorridos combinados de 7 zonas (red C-1 / C-2 / C-3)"),
    ]
    trs = []
    for zk, desc in rows_desc:
        z = zones[zk]
        cls = ' class="is-active-zone"' if zk == active_zk else ""
        trs.append(
            f'<tr data-zone-row="{zk}"{cls}>'
            f'<td><span class="zone-pill">{z["label"]}</span></td>'
            f"<td>{desc}</td>"
            f'<td><strong>{z["single"]}</strong></td>'
            f'<td>{z["round"]}</td>'
            f'<td>{z["bono10"]}</td>'
            f"</tr>"
        )

    return f"""<section class="panel" id="fares-panel" aria-label="Tarifas oficiales Cercanías Murcia-Alicante">
      <h2 class="section-title">{icons["ticket"]} Tarifas oficiales Renfe Cercanías desde Elche (C-1)</h2>
      <div class="fares-calc-bar">
        <div class="fares-select-wrap">
          <label class="field-label" for="fare-dest-select">{icons["route"]} Trayecto:</label>
          <select id="fare-dest-select" class="fares-select" aria-label="Calcular zonas y precio oficial desde Elche">
            {"".join(opts)}
          </select>
        </div>
        <div class="fares-quick-result" id="fare-quick-result" aria-live="polite">
          <span class="zone-pill" id="fare-res-zone">{z_act["label"]}</span>
          <span>Sencillo: <strong class="fares-price-tag" id="fare-res-single">{z_act["single"]}</strong></span>
          <span>· Ida y regreso: <strong id="fare-res-round">{z_act["round"]}</strong></span>
          <span>· Bonotren: <strong id="fare-res-bono">{z_act["bono10"]}</strong></span>
          <span class="travel-pill" id="fare-res-time">{icons["clock"]} {active_travel}</span>
        </div>
      </div>

      <div class="fares-table-wrap">
        <table class="fares-table">
          <thead>
            <tr>
              <th>Zonas</th>
              <th>Estaciones de referencia desde Elx Parc / Elx Carrús</th>
              <th>Billete sencillo</th>
              <th>Ida y regreso</th>
              <th>Bonotren (10)</th>
            </tr>
          </thead>
          <tbody>
            {"".join(trs)}
          </tbody>
        </table>
      </div>

      <div class="abonos-grid">
        <div class="abono-card">
          <div class="abono-card-head"><span class="abono-card-ico">{icons["ticket"]}</span><span>Condiciones del Billete</span></div>
          <small>Dispones de un <strong>máximo de 2 horas</strong> tras la compra para iniciar tu viaje. En el billete de <strong>Ida y regreso</strong>, la vuelta debe realizarse dentro del mismo día.</small>
          <a class="abono-card-link" href="{fdata['source_url']}" target="_blank" rel="noopener">Fuente oficial Renfe Billetes {icons["ext_link"]}</a>
        </div>
        <div class="abono-card is-blue">
          <div class="abono-card-head"><span class="abono-card-ico">{icons["card_rfid"]}</span><span>Bonotren (10 viajes) y +Renfe &amp; Tú</span></div>
          <small>10 viajes realizables durante un mes para el número de zonas adquirido, cargados sobre tarjeta sin contacto recargable <strong>+Renfe &amp; Tú</strong> en taquillas y máquinas autoventa.</small>
          <a class="abono-card-link" href="{fdata['bonotren_url']}" target="_blank" rel="noopener">Tarifas Bonotren y Abonos {icons["ext_link"]}</a>
        </div>
        <div class="abono-card is-emerald">
          <div class="abono-card-head"><span class="abono-card-ico">{icons["gate_pass"]}</span><span>Validación obligatoria</span></div>
          <small>Valida tu título antes de acceder al andén en <strong>Elx Parc</strong> o <strong>Elx Carrús</strong> y consérvalo hasta pasar por los tornos de salida en destino.</small>
        </div>
      </div>
    </section>"""


def _render_3_elche_stations(icons: dict, include_terminals: bool = False) -> str:
    cards = [
        {
            "tone": "tone-parc",
            "ico": icons["train"],
            "name": "Elx Parc",
            "zone": "Centro urbano · Av. Alcalde Vicente Quiles",
            "adif": "Adif 62103",
            "pills": [("Cercanías C-1", "p-c1"), ("Intercity", "p-avlo"), ("Regional MD", "p-md")],
            "desc": "Estación soterrada junto al Parque Municipal. Parada central para Cercanías Alicante/Murcia y trenes directos a València y Cartagena.",
            "maps": "https://www.google.com/maps/search/?api=1&query=38.2717809,-0.6952193",
        },
        {
            "tone": "tone-carrus",
            "ico": icons["train"],
            "name": "Elx Carrús",
            "zone": "Barrio Carrús · Av. de la Libertad",
            "adif": "Adif 62102",
            "pills": [("Cercanías C-1", "p-c1"), ("Regional MD", "p-md"), ("Enlace Bus R4", "p-avlo")],
            "desc": "Estación urbana soterrada con acceso directo al eje occidental de Elche, Regionales de Media Distancia y parada exterior de Autobús R4.",
            "maps": "https://www.google.com/maps/search/?api=1&query=38.2689783,-0.7063992",
        },
        {
            "tone": "tone-av",
            "ico": icons["hsr"],
            "name": "Elche AV (Matola)",
            "zone": "Pedanía de Matola · CV-875 / A-7",
            "adif": "Adif 03410",
            "pills": [("AVE", "p-ave"), ("Avlo", "p-avlo"), ("Avant", "p-avlo")],
            "desc": "Terminal exclusiva de Alta Velocidad con control de seguridad Adif, parking, parada de Taxi 24 h y conexión urbana mediante Autobús R4.",
            "maps": "https://www.google.com/maps/search/?api=1&query=38.2455100,-0.7667500",
        },
    ]
    if include_terminals:
        cards.extend([
            {
                "tone": "tone-av",
                "ico": icons["station"],
                "name": "Alacant Terminal",
                "zone": "Cabecera norte C-1 · Av. Salamanca",
                "adif": "Adif 60911",
                "pills": [("Cabecera C-1", "p-c1"), ("AVE · Euromed", "p-ave"), ("TRAM / Bus C-6", "p-avlo")],
                "desc": "Terminal principal de Alicante a ~33 min directos desde Elx Parc. Enlace con bus C-6 al Aeropuerto y trenes Euromed.",
                "maps": "https://www.google.com/maps/search/?api=1&query=38.3447127,-0.4955241",
            },
            {
                "tone": "tone-carrus",
                "ico": icons["station"],
                "name": "Murcia del Carmen",
                "zone": "Cabecera sur C-1 · Barrio del Carmen",
                "adif": "Adif 61200",
                "pills": [("Cabecera C-1", "p-c1"), ("AVE · Avant", "p-ave"), ("Intercity · MD", "p-md")],
                "desc": "Estación intermodal soterrada de Murcia a ~51 min directos desde Elche en Línea C-1 y Regionales.",
                "maps": "https://www.google.com/maps/search/?api=1&query=37.9748243,-1.1315080",
            },
        ])

    out = ['<div class="stations-grid is-pro-stations">']
    for c in cards:
        pills_html = "".join(f'<span class="st-svc-pill {cls}">{lbl}</span>' for lbl, cls in c["pills"])
        out.append(
            f'<article class="st-pro-card {c["tone"]}">'
            f'<div>'
            f'<div class="st-pro-head">'
            f'<div class="st-pro-title-wrap"><span class="st-pro-ico">{c["ico"]}</span>'
            f'<div><div class="st-pro-name">{c["name"]}</div><div class="st-pro-zone">{c["zone"]}</div></div></div>'
            f'<span class="st-adif-code">{c["adif"]}</span>'
            f'</div>'
            f'<div class="st-pro-badges" style="margin-top:10px">{pills_html}</div>'
            f'<p class="st-pro-desc" style="margin:10px 0 0">{c["desc"]}</p>'
            f'</div>'
            f'<a class="st-pro-map-btn" href="{c["maps"]}" target="_blank" rel="noopener">{icons["pin"]} Cómo llegar en Google Maps</a>'
            f'</article>'
        )
    out.append("</div>")
    return "\n".join(out)


def _pick_faq_icon_and_tone(q_text: str, icons: dict) -> tuple[str, str]:
    low = q_text.lower()
    if any(w in low for w in ("autobús", "autobus", "r4", "taxi", "ir desde", "acceso", "recorrido, paradas")):
        return icons["bus"], "tone-amber"
    if any(w in low for w in ("tarda", "cuánto", "cuanto", "antelación", "horario", "frecuencia", "regreso")):
        return icons["clock"], "tone-blue"
    if any(w in low for w in ("tarifa", "precio", "billete", "abono", "renfe &")):
        return icons["ticket"], ""
    if any(w in low for w in ("estación", "estacion", "paran", "dónde", "donde", "llega")):
        return icons["station"], "tone-emerald"
    if any(w in low for w in ("filtrar", "alternativa", "cómo", "como")):
        return icons["spark_help"], "tone-blue"
    return icons["train"], ""


def _norm_plain(text: str) -> str:
    import unicodedata as _ud
    clean = re.sub(r"<[^>]+>", " ", text or "")
    return "".join(c for c in _ud.normalize("NFD", clean) if _ud.category(c) != "Mn").lower().strip()


def _collapse_subtitle_for(norm_title: str) -> str | None:
    if any(k in norm_title for k in ("tarifas oficiales", "zonas desde elche")):
        return "Precios por zonas desde 1,80 €, Ida y regreso, Bonotren y condiciones de uso"
    if any(k in norm_title for k in ("conexiones directas", "rutas directas", "cercanias linea c-1")):
        return "Accesos directos a rutas de Cercanías C-1, AVE Madrid, València y Cartagena"
    if any(k in norm_title for k in ("estaciones", "como llegar a la estacion elche av")):
        return "Ubicación en Google Maps, accesos, Autobús R4, Taxi y servicios por estación"
    if "llegas en tren a elche" in norm_title:
        return "Teatro, cine en Odeón, Navidad y conciertos hoy a 8–12 min andando de la estación"
    return None


CULTURA_JSON_PATH = Path("/srv/renfe/data/cultura_bridge.json")

CULTURA_SVGS = {
    "film": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M7 4v16M17 4v16M2.5 9h4.5M17 9h4.5M2.5 15h4.5M17 15h4.5M2.5 12h19"/></svg>',
    "theater": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v6a8 8 0 0 1-16 0V5z"/><path d="M9 9h.01M15 9h.01"/><path d="M9.5 13a3.5 3.5 0 0 0 5 0"/></svg>',
    "music": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg>',
    "palette": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2.5"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/></svg>',
    "sparkles": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9L12 3z"/><path d="M19 16l.9 2.1L22 19l-2.1.9L19 22l-.9-2.1L16 19l2.1-.9L19 16z"/></svg>',
    "walk": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="13" cy="4.5" r="1.8"/><path d="M10 21l2-7-2-2.5V8.5l4-1.5 2.5 3.5h2.5"/><path d="M14 14l2.5 7"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
}


def _render_cultura_bridge_html(mode: str, icons: dict) -> str:
    import html as _h
    items = []
    if CULTURA_JSON_PATH.exists():
        try:
            items = json.loads(CULTURA_JSON_PATH.read_text(encoding="utf-8")).get("items", [])
        except Exception:
            items = []
    if not items:
        return ""
    cards = []
    for it in items[:4]:
        tone = f" tone-{it.get('tone', 'rose')}" if it.get("tone") else ""
        ico_svg = CULTURA_SVGS.get(it.get("icon", "sparkles"), CULTURA_SVGS["sparkles"])
        cat_txt = it.get("category") or "Agenda"
        cards.append(
            f'<a class="cultura-card{tone}" href="{_h.escape(it["url"])}">'
            f'<div class="cultura-body">'
            f'<div class="cultura-head-row">'
            f'<div class="cultura-venue-wrap">'
            f'<span class="cultura-ico-box">{ico_svg}</span>'
            f'<span class="cultura-venue-name">{_h.escape(it["venue"])}</span>'
            f'</div>'
            f'<span class="cultura-cat-pill">{_h.escape(cat_txt)}</span>'
            f'</div>'
            f'<h3 class="cultura-title">{_h.escape(it["title"])}</h3>'
            f'<div class="cultura-when">{icons["calendar"]} <span>{_h.escape(it["date"])}</span></div>'
            f'</div>'
            f'<div class="cultura-foot-row">'
            f'<span class="cultura-walk">{CULTURA_SVGS["walk"]} <span>{_h.escape(it["walk"])}</span></span>'
            f'<span class="cultura-cta">Ver ficha {CULTURA_SVGS["arrow"]}</span>'
            f'</div>'
            f'</a>'
        )
    return (
        f'<section class="panel" aria-label="Agenda cultural a pie desde Elx Parc">'
        f'<h2 class="section-title is-pro-{mode}"><span class="sec-ico-badge">{icons["compass"]}</span>'
        f'<span class="sec-title-txt">¿Llegas en tren a Elche? Agenda Cultural a 10 min de Elx Parc</span></h2>'
        f'<div class="cultura-bridge-grid">{"".join(cards)}</div>'
        f'<div class="cultura-pills-bar">'
        f'<a class="cultura-pill-link p-emerald" href="https://elchesemueve.es/hoy">{icons["calendar"]} Qué hacer hoy en Elche</a>'
        f'<a class="cultura-pill-link p-amber" href="https://elchesemueve.es/navidad">{CULTURA_SVGS["sparkles"]} Especial Navidad en Elche</a>'
        f'<a class="cultura-pill-link p-rose" href="https://elchesemueve.es/gran-teatro">{CULTURA_SVGS["theater"]} Gran Teatro (8 min a pie)</a>'
        f'<a class="cultura-pill-link" href="https://elchesemueve.es/odeon">{CULTURA_SVGS["film"]} Cines Odeón (9 min a pie)</a>'
        f'<a class="cultura-pill-link p-emerald" href="https://elchesemueve.es/autobuses">{icons["bus"]} Autobuses urbanos Elche</a>'
        f'</div></section>\n\n    '
    )


FARE_ZONE_DEFAULTS = {
    1: ("1,80 €", "3,60 €", "11,90 €"),
    2: ("2,00 €", "4,00 €", "13,70 €"),
    3: ("2,70 €", "5,40 €", "18,40 €"),
    4: ("3,70 €", "7,40 €", "24,90 €"),
    5: ("4,20 €", "8,40 €", "28,85 €"),
    6: ("5,75 €", "11,50 €", "38,30 €"),
    7: ("7,95 €", "15,90 €", "56,35 €"),
}

FARE_SELECT_ITEMS = [
    ("z1-urbano", 1, "1 Zona · Elx Parc ↔ Elx Carrús (urbano)", "~3 min"),
    ("z2-torrellano", 2, "2 Zonas · Elche ↔ Torrellano", "~9 min"),
    ("z2-crevillent", 2, "2 Zonas · Elche ↔ Crevillent", "~10 min"),
    ("z2-sanisidro", 2, "2 Zonas · Elche ↔ San Isidro-Albatera-Catral", "~17 min"),
    ("z3-alicante", 3, "3 Zonas · Elche ↔ Alacant Terminal", "~33 min"),
    ("z3-santgabriel", 3, "3 Zonas · Elche ↔ Sant Gabriel", "~27 min"),
    ("z3-callosa", 3, "3 Zonas · Elche ↔ Callosa de Segura", "~23 min"),
    ("z3-orihuela", 3, "3 Zonas · Elche ↔ Orihuela", "~29 min"),
    ("z4-beniel", 4, "4 Zonas · Elche ↔ Beniel", "~39 min"),
    ("z4-murcia", 4, "4 Zonas · Elche ↔ Murcia del Carmen", "~51 min"),
    ("z5-nucleo", 5, "5 Zonas · Trayectos de 5 zonas (Murcia/Alicante)", "5 zonas"),
    ("z6-completa", 6, "6 Zonas · Alacant Terminal ↔ Murcia (C-1 completa)", "~1h 24m"),
    ("z7-combinado", 7, "7 Zonas · Recorridos combinados (C-1 / C-2 / C-3)", "7 zonas"),
]


def _fmt_eur_val(v, fallback: str) -> str:
    if v is None or v == "":
        return fallback
    if isinstance(v, (int, float)):
        return f"{v:.2f}".replace(".", ",") + " €"
    s = str(v).strip().replace(".", ",")
    return s if "€" in s else f"{s} €"


def _resolve_fares_by_zone() -> dict[int, tuple[str, str, str]]:
    out = dict(FARE_ZONE_DEFAULTS)
    try:
        raw = load_official_fares()
        src = raw.get("zones") or raw.get("fares") or raw.get("tarifas") or raw
        if isinstance(src, dict):
            for z in range(1, 8):
                row = src.get(str(z)) or src.get(z)
                if isinstance(row, dict):
                    d1, d2, d3 = out[z]
                    senc = _fmt_eur_val(row.get("sencillo") or row.get("single") or row.get("billete_sencillo"), d1)
                    ida = _fmt_eur_val(row.get("ida_regreso") or row.get("ida_vuelta") or row.get("roundtrip"), d2)
                    bono = _fmt_eur_val(row.get("bonotren") or row.get("bono10") or row.get("bonotren_10"), d3)
                    out[z] = (senc, ida, bono)
        elif isinstance(src, list):
            for row in src:
                if isinstance(row, dict) and int(row.get("zones") or row.get("zona") or 0) in out:
                    z = int(row.get("zones") or row.get("zona"))
                    d1, d2, d3 = out[z]
                    out[z] = (
                        _fmt_eur_val(row.get("sencillo") or row.get("single"), d1),
                        _fmt_eur_val(row.get("ida_regreso") or row.get("ida_vuelta"), d2),
                        _fmt_eur_val(row.get("bonotren") or row.get("bono10"), d3),
                    )
    except Exception:
        pass
    return out


def _upgrade_compact_fares_section(html_doc: str, icons: dict) -> str:
    import html as _h
    if 'id="fare-compact-bar"' in html_doc or "Tarifas oficiales Renfe" not in html_doc:
        return html_doc

    prices_map = _resolve_fares_by_zone()
    m_can = re.search(r'<link\s+rel="canonical"\s+href="([^"]+)"', html_doc)
    is_murcia = bool(m_can and "murcia" in m_can.group(1).lower())
    default_key = "z4-murcia" if is_murcia else "z3-alicante"

    opts_html = []
    sel_meta = None
    for key, z_num, label, dur in FARE_SELECT_ITEMS:
        senc, ida, bono = prices_map[z_num]
        z_lbl = "1 Zona" if z_num == 1 else f"{z_num} Zonas"
        is_sel = key == default_key
        if is_sel:
            sel_meta = (z_lbl, senc, ida, bono, dur)
        opts_html.append(
            f'<option value="{key}"{" selected" if is_sel else ""} '
            f'data-zlabel="{z_lbl}" data-sencillo="{_h.escape(senc)}" '
            f'data-ida="{_h.escape(ida)}" data-bono="{_h.escape(bono)}" '
            f'data-dur="{_h.escape(dur)}">{_h.escape(label)}</option>'
        )

    z_lbl, senc, ida, bono, dur = sel_meta or ("3 Zonas", "2,70 €", "5,40 €", "18,40 €", "~33 min")
    bar_html = (
        f'\n      <div class="fare-compact-bar" id="fare-compact-bar">'
        f'<div class="fare-compact-left">'
        f'<label class="fare-compact-lbl" for="c1-fare-compact-select">{icons["swap"]} <span>Zona:</span></label>'
        f'<select id="c1-fare-compact-select" class="fare-compact-select" aria-label="Seleccionar zona o trayecto de Cercanías C-1">'
        f'{"".join(opts_html)}</select>'
        f'</div>'
        f'<div class="fare-compact-right" aria-live="polite">'
        f'<span class="fare-z-badge" id="fc-z-badge">{z_lbl}</span>'
        f'<span class="fare-p-inline">Sencillo: <strong id="fc-p-sencillo">{_h.escape(senc)}</strong> '
        f'<span class="fare-dot">·</span> Ida y regreso: <strong id="fc-p-ida">{_h.escape(ida)}</strong> '
        f'<span class="fare-dot">·</span> Bonotren: <strong id="fc-p-bono">{_h.escape(bono)}</strong></span>'
        f'<span class="fare-t-badge" id="fc-t-badge">{icons["clock"]} <span id="fc-t-txt">{_h.escape(dur)}</span></span>'
        f'</div></div>\n      '
    )

    sec_re = re.compile(
        r'(<section\b[^>]*>(?:(?!</section>)[\s\S])*?<h2\b[^>]*>(?:(?!</h2>)[\s\S])*?Tarifas oficiales Renfe Cercan[íi]as[\s\S]*?</h2>)'
        r'((?:(?!</section>)[\s\S])*?)'
        r'(<div\s+class="abonos-grid"|</section>)',
        re.I,
    )
    return sec_re.sub(lambda m: m.group(1) + bar_html + m.group(3), html_doc, count=1)


def _wrap_collapsible_sections(html_doc: str, mode: str, icons: dict) -> str:
    sec_pattern = re.compile(
        r'<section\s+([^>]*\bclass="panel"[^>]*)>\s*'
        r'<h2 class="section-title is-pro-(?:c1|av)">'
        r'<span class="sec-ico-badge">([\s\S]*?)</span>'
        r'<span class="sec-title-txt">([\s\S]*?)</span>'
        r'</h2>([\s\S]*?)</section>'
    )

    def _repl(m: re.Match) -> str:
        attrs, badge_svg, title_html, body_html = m.group(1), m.group(2), m.group(3).strip(), m.group(4).strip()
        if "has-sec-collapse" in attrs:
            return m.group(0)
        sub = _collapse_subtitle_for(_norm_plain(title_html))
        if not sub:
            return m.group(0)
        attrs_new = re.sub(r'class="panel"', 'class="panel has-sec-collapse"', attrs, count=1)
        return (
            f'<section {attrs_new}>'
            f'<details class="sec-collapse is-{mode}">'
            f'<summary class="sec-collapse-summary">'
            f'<div class="sec-sum-left">'
            f'<span class="sec-ico-badge">{badge_svg}</span>'
            f'<div class="sec-sum-titles">'
            f'<h2 class="sec-sum-h2">{title_html}</h2>'
            f'<span class="sec-sum-sub">{sub}</span>'
            f'</div>'
            f'</div>'
            f'<span class="sec-more-btn">'
            f'<span class="lbl-open">Leer más</span>'
            f'<span class="lbl-close">Ocultar</span>'
            f'<span class="sec-more-chev" aria-hidden="true">{icons["chevron"]}</span>'
            f'</span>'
            f'</summary>'
            f'<div class="sec-collapse-body">{body_html}</div>'
            f'</details>'
            f'</section>'
        )

    return sec_pattern.sub(_repl, html_doc)


def _inject_route_og_tags(html_doc: str) -> str:
    if 'og:image:width' in html_doc:
        return html_doc
    m_can = re.search(r'<link\s+rel="canonical"\s+href="https://renfe\.elchesemueve\.com/([^"]*)"', html_doc)
    raw_slug = (m_can.group(1).strip("/") if m_can else "") or "home-c1"
    m_ver = re.search(r'/assets/style\.css\?v=(\d+)', html_doc)
    ver = m_ver.group(1) if m_ver else "1"
    og_url = f"https://renfe.elchesemueve.com/img/og/{raw_slug}.png?v={ver}"
    m_title = re.search(r'<meta\s+property="og:title"\s+content="([^"]+)"', html_doc)
    m_desc = re.search(r'<meta\s+property="og:description"\s+content="([^"]+)"', html_doc)
    tw_title = m_title.group(1) if m_title else "Renfe Elche"
    tw_desc = m_desc.group(1) if m_desc else ""
    replacement = (
        f'<meta property="og:image" content="{og_url}">\n'
        f'  <meta property="og:image:width" content="1200">\n'
        f'  <meta property="og:image:height" content="630">\n'
        f'  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{tw_title}">\n'
        f'  <meta name="twitter:description" content="{tw_desc}">\n'
        f'  <meta name="twitter:image" content="{og_url}">'
    )
    return re.sub(r'<meta\s+property="og:image"\s+content="[^"]+">', lambda _: replacement, html_doc, count=1)


def pro_enhance_page(html_doc: str, mode: str, icons: dict) -> str:
    html_doc = _inject_route_og_tags(html_doc)
    # 1. Clase de modo visual en <body> (page-mode-c1 vs page-mode-av)
    html_doc = re.sub(r"<body\b[^>]*>", f'<body class="page-mode-{mode}">', html_doc, count=1)

    # 2. Destacar el conmutador cruzado C-1 <-> AVE/LD + franja de acceso directo en C-1
    if mode == "c1" and "svc-pill-cta" not in html_doc:
        html_doc = html_doc.replace(
            '<span class="svc-sub">Elche AV y Centro ↔ Madrid · València</span>',
            '<span class="svc-sub">Elche AV y Centro ↔ Madrid · València · Cartagena</span>'
            '<span class="svc-pill-cta">Alta Velocidad y Larga Distancia →</span>',
            1,
        )
        spotlight = (
            f'<div class="av-spotlight-strip" aria-label="Accesos directos a Alta Velocidad y Larga Distancia">'
            f'<div class="av-spot-left"><span class="av-spot-badge">AVE · LD · MD</span>'
            f'<span><strong>¿Viajas a Madrid, València o Cartagena?</strong> Consulta la sección de Alta Velocidad y Larga Distancia:</span></div>'
            f'<div class="av-spot-links">'
            f'<a class="av-spot-chip" href="/ave-elche-madrid/">{icons["hsr"]} AVE Madrid</a>'
            f'<a class="av-spot-chip" href="/tren-elche-valencia/">{icons["train"]} València</a>'
            f'<a class="av-spot-chip" href="/tren-elche-cartagena/">{icons["train"]} Cartagena</a>'
            f'<a class="av-spot-chip" href="/alta-velocidad/">Todos →</a>'
            f'</div></div>\n    '
        )
        html_doc = html_doc.replace('<section class="panel" aria-label="Selector de trayecto">', spotlight + '<section class="panel" aria-label="Selector de trayecto">', 1)
    elif mode == "av" and "svc-pill-cta" not in html_doc:
        html_doc = html_doc.replace(
            '<span class="svc-sub">Elx Parc y Carrús ↔ Alicante · Murcia</span>',
            '<span class="svc-sub">Elx Parc y Carrús ↔ Alicante · Murcia</span>'
            '<span class="svc-pill-cta is-c1">Línea C-1 · Cada 30–60 min →</span>',
            1,
        )

    # 3. Cabeceras .section-title Pro
    def _repl_h2(m: re.Match) -> str:
        if "sec-ico-badge" in m.group(0):
            return m.group(0)
        return f'<h2 class="section-title is-pro-{mode}"><span class="sec-ico-badge">{m.group(1)}</span><span class="sec-title-txt">{m.group(2).strip()}</span></h2>'

    html_doc = re.sub(r'<h2 class="section-title">\s*(<svg\b[^>]*>.*?</svg>)\s*(.*?)</h2>', _repl_h2, html_doc, flags=re.S)

    # 4. Tarjetas Pro de las 3 estaciones de Elche (y cabeceras C-1 en Cercanias si procede)
    def _repl_stations(m: re.Match) -> str:
        has_terminals = "Alacant Terminal" in m.group(0)
        return _render_3_elche_stations(icons, include_terminals=has_terminals)

    html_doc = re.sub(r'<div class="stations-grid">[\s\S]*?(?=\s*</section>)', _repl_stations, html_doc)

    # 5. Tarjetas de rutas .route-card coloreadas
    def _repl_rc(m: re.Match) -> str:
        attrs, inner = m.group(1), m.group(2)
        if "rc-c1" in attrs or "rc-av" in attrs or "rc-md" in attrs:
            return m.group(0)
        href_m = re.search(r'href="([^"]+)"', attrs)
        href = href_m.group(1) if href_m else ""
        if "alta-velocidad" in href or "ave-" in href:
            rc_cls, def_ico = "rc-av", icons["hsr"]
        elif "tren-elche-" in href:
            rc_cls, def_ico = "rc-md", icons["train"]
        else:
            rc_cls, def_ico = "rc-c1", icons["train"]
        attrs_new = re.sub(r'class="([^"]*)"', lambda cm: f'class="{cm.group(1)} {rc_cls}"', attrs, count=1)
        if "<svg" not in inner:
            inner = f"{def_ico} {inner.lstrip()}"
        return f"<a {attrs_new}>{inner}</a>"

    html_doc = re.sub(r'<a\s+([^>]*class="[^"]*\broute-card\b[^"]*"[^>]*)>([\s\S]*?)</a>', _repl_rc, html_doc)

    # 6. Preguntas frecuentes y desplegables Pro
    def _repl_faq(m: re.Match) -> str:
        extra_cls, sum_html, body_html = m.group(1), m.group(2).strip(), m.group(3).strip()
        if "is-pro" in extra_cls:
            return m.group(0)
        sum_clean = re.sub(r"^\s*<svg\b[^>]*>.*?</svg>\s*", "", sum_html, flags=re.S).strip()
        ico_svg, tone_cls = _pick_faq_icon_and_tone(sum_clean, icons)
        tone_part = f" {tone_cls}" if tone_cls else ""
        return (
            f'<details class="faq-item{extra_cls} is-pro is-{mode}">'
            f'<summary><span class="faq-q-ico{tone_part}">{ico_svg}</span>'
            f'<span class="faq-q-txt">{sum_clean}</span>'
            f'<span class="faq-chev-box" aria-hidden="true">{icons["chevron"]}</span></summary>'
            f'<div class="faq-ans">{body_html}</div></details>'
        )

    html_doc = re.sub(r'<details class="faq-item([^"]*)">\s*<summary>([\s\S]*?)</summary>([\s\S]*?)</details>', _repl_faq, html_doc)
    if "cultura-bridge-grid" not in html_doc:
        bridge_html = _render_cultura_bridge_html(mode, icons)
        if bridge_html:
            html_doc = re.sub(r'(<section class="panel" aria-label="Preguntas frecuentes[^>]*>)', lambda m: bridge_html + m.group(1), html_doc, count=1)
    html_doc = _upgrade_compact_fares_section(html_doc, icons)
    html_doc = _wrap_collapsible_sections(html_doc, mode, icons)
    return html_doc
