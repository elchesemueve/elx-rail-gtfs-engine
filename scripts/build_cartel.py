#!/usr/bin/env python3
"""Genera codigos QR de alta resolucion y la lamina A4 imprimible /cartel-pantalla/."""
from __future__ import annotations

import os
from pathlib import Path
import qrcode

from site_meta_icons import (
    AUTH_BANNER_CSS_JS,
    AUTH_HTML_COMMENT,
    AUTH_META_TAGS,
    BASE_URL,
)

CARTEL_CSS = r"""
:root {
  --p-navy: #071022;
  --p-navy-2: #0f1e3a;
  --p-crimson: #e11d48;
  --p-blue: #0284c7;
  --p-amber: #fbbf24;
  --p-green: #10b981;
  --p-ink: #0f172a;
  --p-muted: #475569;
  --p-border: #cbd5e1;
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: #1e293b;
  color: var(--p-ink);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.print-toolbar {
  position: sticky;
  top: 0;
  z-index: 50;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 12px 22px;
  background: #091122;
  border-bottom: 2px solid #1e3a5f;
  color: #f8fafc;
}
.pt-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.pt-label {
  font-size: 0.76rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #94a3b8;
}
.pt-select, .pt-btn {
  padding: 8px 13px;
  border-radius: 8px;
  border: 1px solid #334155;
  background: #13203b;
  color: #f8fafc;
  font: 750 0.82rem/1.2 inherit;
  cursor: pointer;
  text-decoration: none;
}
.pt-btn.is-primary {
  background: var(--p-crimson);
  border-color: var(--p-crimson);
  color: #ffffff;
  font-weight: 850;
}
.pt-btn.is-primary:hover { background: #be123c; }

.sheet-stage {
  padding: 26px 14px 42px;
  display: flex;
  justify-content: center;
}
.a4-sheet {
  width: 210mm;
  min-height: 297mm;
  background: #ffffff;
  border-radius: 6px;
  box-shadow: 0 22px 60px rgba(0, 0, 0, 0.48);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.p-hero {
  padding: 14mm 15mm 11mm;
  background: linear-gradient(135deg, var(--p-navy) 0%, var(--p-navy-2) 68%, #172b52 100%);
  color: #ffffff;
  border-bottom: 5px solid var(--p-crimson);
}
.p-hero-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 7mm;
}
.p-brand-row {
  display: flex;
  align-items: center;
  gap: 11px;
}
.p-brand-row img {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: #ffffff;
  padding: 2px;
}
.p-brand-name {
  font-size: 0.82rem;
  font-weight: 900;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--p-amber);
}
.p-brand-sub {
  font-size: 0.76rem;
  color: #cbd5e1;
  font-weight: 600;
}
.p-live-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(16, 185, 129, 0.2);
  border: 1px solid rgba(52, 211, 153, 0.5);
  color: #6ee7b7;
  font-size: 0.74rem;
  font-weight: 850;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
.p-live-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #34d399;
}
.p-main-title {
  margin: 0;
  font-size: 2.15rem;
  font-weight: 950;
  line-height: 1.08;
  letter-spacing: -0.02em;
}
.p-main-title span {
  color: var(--p-amber);
}
.p-main-lead {
  margin: 4mm 0 0;
  font-size: 1.02rem;
  line-height: 1.42;
  color: #e2e8f0;
  font-weight: 500;
}

.p-body {
  flex: 1;
  padding: 9mm 15mm 7mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 7mm;
}

.p-mock-board {
  border-radius: 12px;
  background: #081121;
  border: 1.5px solid #1e3252;
  color: #f8fafc;
  overflow: hidden;
}
.p-mock-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 14px;
  background: #101d36;
  border-bottom: 1px solid #1e3252;
  font-size: 0.76rem;
  font-weight: 850;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: #7dd3fc;
}
.p-mock-clock {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  color: var(--p-amber);
  font-weight: 900;
}
.p-mock-rows {
  padding: 6px 14px 10px;
}
.p-mock-row {
  display: grid;
  grid-template-columns: 64px 108px 1fr auto;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
  border-bottom: 1px solid rgba(51, 65, 85, 0.55);
  font-size: 0.84rem;
}
.p-mock-row:last-child { border-bottom: none; }
.p-m-hm {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 1rem;
  font-weight: 900;
  color: var(--p-amber);
}
.p-m-line {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 5px;
  font-size: 0.7rem;
  font-weight: 850;
  text-align: center;
  background: rgba(225, 29, 72, 0.25);
  color: #fecdd3;
}
.p-m-line.is-ave {
  background: rgba(2, 132, 199, 0.28);
  color: #bae6fd;
}
.p-m-dest {
  font-weight: 800;
  color: #ffffff;
}
.p-m-ok {
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 0.7rem;
  font-weight: 850;
  background: rgba(16, 185, 129, 0.2);
  color: #6ee7b7;
}

.p-qr-showcase {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: center;
  gap: 9mm;
  padding: 7mm;
  border-radius: 16px;
  background: #f8fafc;
  border: 2px solid #0f172a;
}
.p-qr-frame {
  padding: 4mm;
  border-radius: 12px;
  background: #ffffff;
  border: 3px solid var(--p-crimson);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2mm;
}
.p-qr-frame img {
  width: 50mm;
  height: 50mm;
  display: block;
}
.p-qr-scan-tag {
  font-size: 0.72rem;
  font-weight: 900;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--p-crimson);
}
.p-qr-copy h2 {
  margin: 0 0 2.5mm;
  font-size: 1.34rem;
  font-weight: 900;
  color: var(--p-ink);
  line-height: 1.2;
}
.p-qr-copy p {
  margin: 0 0 3.5mm;
  font-size: 0.9rem;
  color: var(--p-muted);
  line-height: 1.42;
}
.p-url-pill {
  display: inline-block;
  padding: 6px 13px;
  border-radius: 8px;
  background: var(--p-navy);
  color: var(--p-amber);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.92rem;
  font-weight: 900;
}

.p-features-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 4mm;
}
.p-feat-card {
  padding: 4mm 4.5mm;
  border-radius: 10px;
  background: #f8fafc;
  border: 1px solid var(--p-border);
  border-left: 4px solid var(--p-blue);
}
.p-feat-card:nth-child(odd) {
  border-left-color: var(--p-crimson);
}
.p-feat-title {
  font-size: 0.86rem;
  font-weight: 850;
  color: var(--p-ink);
  margin-bottom: 1mm;
}
.p-feat-desc {
  font-size: 0.77rem;
  color: var(--p-muted);
  line-height: 1.35;
}

.p-footer {
  padding: 5mm 15mm;
  background: #f1f5f9;
  border-top: 1px solid var(--p-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 0.75rem;
  color: var(--p-muted);
}
.p-footer strong { color: var(--p-ink); }

@page {
  size: A4 portrait;
  margin: 0;
}
@media print {
  html, body {
    background: #ffffff;
  }
  .no-print {
    display: none !important;
  }
  .sheet-stage {
    padding: 0;
    display: block;
  }
  .a4-sheet {
    width: 210mm;
    height: 297mm;
    min-height: 297mm;
    border-radius: 0;
    box-shadow: none;
  }
}
@media (max-width: 820px) {
  .a4-sheet { width: 100%; min-height: auto; }
  .p-qr-showcase { grid-template-columns: 1fr; justify-items: center; text-align: center; }
  .p-features-grid { grid-template-columns: 1fr; }
  .p-mock-row { grid-template-columns: 56px 92px 1fr; }
  .p-m-ok { display: none; }
}
"""

CARTEL_JS = r"""
(() => {
  const modeSel = document.getElementById("pt-mode-select");
  const stSel = document.getElementById("pt-station-select");
  const printBtn = document.getElementById("pt-print-btn");

  const els = {
    kicker: document.getElementById("p-kicker-txt"),
    title: document.getElementById("p-hero-title"),
    lead: document.getElementById("p-hero-lead"),
    qrImg: document.getElementById("p-qr-img"),
    qrTag: document.getElementById("p-qr-tag"),
    qrHeading: document.getElementById("p-qr-heading"),
    qrDesc: document.getElementById("p-qr-desc"),
    urlPill: document.getElementById("p-url-pill"),
    f1t: document.getElementById("pf-1-t"), f1d: document.getElementById("pf-1-d"),
    f2t: document.getElementById("pf-2-t"), f2d: document.getElementById("pf-2-d"),
    f3t: document.getElementById("pf-3-t"), f3d: document.getElementById("pf-3-d"),
    f4t: document.getElementById("pf-4-t"), f4d: document.getElementById("pf-4-d"),
  };

  const ST_CONFIG = {
    todas: {
      sub: "Cercanías C-1 (Elx Parc y Elx Carrús) · AVE Elche AV · Media Distancia",
      qrVisitor: "/img/qr-cartel-web.png",
      qrTv: "/img/qr-cartel-tv.png",
      urlVisitor: "renfe.elchesemueve.com",
      urlTv: "renfe.elchesemueve.com/pantalla/",
    },
    parc: {
      sub: "Salidas y llegadas en vivo · Estación Elx Parc (Parque Municipal)",
      qrVisitor: "/img/qr-cartel-parc.png",
      qrTv: "/img/qr-cartel-parc.png",
      urlVisitor: "renfe.elchesemueve.com/pantalla/?estacion=parc",
      urlTv: "renfe.elchesemueve.com/pantalla/?estacion=parc",
    },
    carrus: {
      sub: "Salidas y llegadas en vivo · Estación Elx Carrús (Av. Llibertat)",
      qrVisitor: "/img/qr-cartel-carrus.png",
      qrTv: "/img/qr-cartel-carrus.png",
      urlVisitor: "renfe.elchesemueve.com/pantalla/?estacion=carrus",
      urlTv: "renfe.elchesemueve.com/pantalla/?estacion=carrus",
    },
  };

  function applyPosterPreset() {
    const mode = (modeSel && modeSel.value) || "mostrador";
    const stKey = (stSel && stSel.value) || "todas";
    const st = ST_CONFIG[stKey] || ST_CONFIG.todas;

    if (mode === "tv") {
      els.kicker.textContent = "Modo Kiosco Gratuito para Hoteles y Comercios";
      els.title.innerHTML = "Convierte tu TV o Tablet en un <span>Teleindicador de Trenes</span>";
      els.lead.textContent = `${st.sub}. Ofrece a tus clientes y huéspedes el panel electrónico de salidas en tiempo real sin instalar programas ni pagar licencias.`;
      els.qrImg.src = st.qrTv;
      els.qrTag.textContent = "Abrir Modo TV";
      els.qrHeading.textContent = "Actívalo en 30 segundos en recepción o cafetería";
      els.qrDesc.textContent = "1) Abre el navegador de tu Smart TV, monitor o tablet · 2) Entra en la dirección inferior o escanea el QR · 3) Pulsa «Rotación TV (15s)» y «Pantalla completa».";
      els.urlPill.textContent = st.urlTv;
      els.f1t.textContent = "1. Rotación automática cada 15 s";
      els.f1d.textContent = "Alterna sin tocar nada las próximas salidas de Elx Parc, Elx Carrús y Alta Velocidad Elche AV.";
      els.f2t.textContent = "2. Puntualidad oficial GTFS-RT";
      els.f2d.textContent = "Conectado cada minuto con la telemetría de Renfe y avisos de Adif, más enlace con Autobús R4.";
      els.f3t.textContent = "3. Pantalla siempre encendida";
      els.f3d.textContent = "Incluye sistema Wake Lock y alto contraste nocturno diseñado para recepción, salas de espera y escaparates.";
      els.f4t.textContent = "4. Código QR integrado en pantalla";
      els.f4d.textContent = "Tus clientes pueden escanear la esquina de la TV para llevarse el horario y la ruta a pie en su móvil.";
    } else {
      els.kicker.textContent = "Información Ferroviaria en Tiempo Real";
      els.title.innerHTML = "Horarios y Salidas de <span>Tren en Elche</span> en Vivo";
      els.lead.textContent = `${st.sub}. Consulta al instante el próximo tren hacia Alicante, Murcia, Madrid, València o Cartagena.`;
      els.qrImg.src = st.qrVisitor;
      els.qrTag.textContent = "Escanea con tu móvil";
      els.qrHeading.textContent = "Lleva el panel de salidas en tu bolsillo";
      els.qrDesc.textContent = "Apunta con la cámara de tu teléfono para ver retrasos reales de hoy, el radar en vivo de la vía y calcular en un toque si llegas a tiempo caminando.";
      els.urlPill.textContent = st.urlVisitor;
      els.f1t.textContent = "Puntualidad y retrasos al minuto";
      els.f1d.textContent = "Avisos en directo de demoras, hora estimada de paso y alerta del último tren de regreso a Elche.";
      els.f2t.textContent = "Radar lineal estilo Metro";
      els.f2d.textContent = "Comprueba visualmente por qué estación viene circulando tu tren antes de bajar al andén.";
      els.f3t.textContent = "Copiloto GPS: ¿Llego andando?";
      els.f3d.textContent = "Calcula tus minutos reales a pie hasta Elx Parc, Elx Carrús o enlace Bus R4 a Elche AV.";
      els.f4t.textContent = "Funciona sin cobertura en túnel";
      els.f4d.textContent = "Modo offline automático para consultar paradas y horarios incluso dentro del túnel subterráneo.";
    }
  }

  if (modeSel) modeSel.addEventListener("change", applyPosterPreset);
  if (stSel) stSel.addEventListener("change", applyPosterPreset);
  if (printBtn) printBtn.addEventListener("click", () => window.print());
  applyPosterPreset();
})();
"""


def _write_atomic(path: Path, content: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)
    os.chmod(path, mode)


def _make_hd_qr(url: str, out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    qr = qrcode.QRCode(
        version=3,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=14,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#071022", back_color="#ffffff")
    tmp = out_png.with_suffix(".png.tmp")
    img.save(tmp, format="PNG")
    os.replace(tmp, out_png)
    os.chmod(out_png, 0o644)


def build_cartel_page(out_dir: Path, build_ver: str, inline_head_boot: str) -> None:
    _make_hd_qr(f"{BASE_URL}/?utm_source=cartel_a4", out_dir / "img" / "qr-cartel-web.png")
    _make_hd_qr(f"{BASE_URL}/pantalla/?rotar=1&utm_source=cartel_tv", out_dir / "img" / "qr-cartel-tv.png")
    _make_hd_qr(f"{BASE_URL}/pantalla/?estacion=parc&utm_source=cartel_parc", out_dir / "img" / "qr-cartel-parc.png")
    _make_hd_qr(f"{BASE_URL}/pantalla/?estacion=carrus&utm_source=cartel_carrus", out_dir / "img" / "qr-cartel-carrus.png")

    _write_atomic(out_dir / "assets" / "cartel.css", AUTH_BANNER_CSS_JS + CARTEL_CSS.strip() + "\n")
    _write_atomic(out_dir / "assets" / "cartel.js", AUTH_BANNER_CSS_JS + CARTEL_JS.strip() + "\n")

    title = "Cartel Imprimible QR (A4) · Teleindicador Trenes Elche"
    desc = "Lámina DIN A4 lista para imprimir o guardar en PDF con código QR oficial hacia los horarios en tiempo real y el Modo Teleindicador /pantalla/ de Elche."

    doc = f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="noindex, follow">
{AUTH_META_TAGS}
  <link rel="canonical" href="{BASE_URL}/cartel-pantalla/">
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  {inline_head_boot}
  <link rel="stylesheet" href="/assets/cartel.css?v={build_ver}">
</head>
<body>
  <header class="print-toolbar no-print" aria-label="Configuración de impresión del cartel A4">
    <div class="pt-group">
      <label class="pt-label" for="pt-mode-select">Versión del cartel:</label>
      <select id="pt-mode-select" class="pt-select">
        <option value="mostrador">1. Cartel Mostrador / Viajeros (Escanear con el móvil)</option>
        <option value="tv">2. Ficha Hoteles y Comercios (Activar Modo TV /pantalla/)</option>
      </select>
      <label class="pt-label" for="pt-station-select">Estación:</label>
      <select id="pt-station-select" class="pt-select">
        <option value="todas">Todas (Elx Parc · Carrús · Elche AV)</option>
        <option value="parc">Especial entorno Elx Parc / Centro</option>
        <option value="carrus">Especial entorno Elx Carrús</option>
      </select>
    </div>
    <div class="pt-group">
      <button type="button" id="pt-print-btn" class="pt-btn is-primary">🖨️ Imprimir / Guardar PDF (A4)</button>
      <a class="pt-btn" href="/pantalla/">← Volver a /pantalla/</a>
    </div>
  </header>

  <main class="sheet-stage">
    <article class="a4-sheet" aria-label="Cartel A4 promocional">
      <header class="p-hero">
        <div class="p-hero-top">
          <div class="p-brand-row">
            <img src="/img/logo/logo_192.png" alt="Elche Se Mueve" width="44" height="44">
            <div>
              <div class="p-brand-name">Elche Se Mueve · Portal Ferroviario</div>
              <div class="p-brand-sub">Cercanías C-1 · AVE · Avlo · Media Distancia</div>
            </div>
          </div>
          <div class="p-live-pill"><span class="p-live-dot"></span><span id="p-kicker-txt">Información en Tiempo Real</span></div>
        </div>
        <h1 class="p-main-title" id="p-hero-title">Horarios y Salidas de <span>Tren en Elche</span> en Vivo</h1>
        <p class="p-main-lead" id="p-hero-lead">Cercanías C-1 (Elx Parc y Elx Carrús) · AVE Elche AV · Media Distancia. Consulta al instante el próximo tren hacia Alicante, Murcia, Madrid o València.</p>
      </header>

      <div class="p-body">
        <section class="p-mock-board" aria-label="Vista previa del teleindicador electrónico">
          <div class="p-mock-head">
            <span>Vista Teleindicador en Directo · renfe.elchesemueve.com/pantalla/</span>
            <span class="p-mock-clock">EN VIVO 24H</span>
          </div>
          <div class="p-mock-rows">
            <div class="p-mock-row">
              <span class="p-m-hm">PRÓX.</span>
              <span class="p-m-line">Cercanías C-1</span>
              <span class="p-m-dest">Alacant Terminal · desde Elx Parc / Carrús</span>
              <span class="p-m-ok">En hora · GPS</span>
            </div>
            <div class="p-mock-row">
              <span class="p-m-hm">PRÓX.</span>
              <span class="p-m-line">Cercanías C-1</span>
              <span class="p-m-dest">Murcia del Carmen · vía Orihuela</span>
              <span class="p-m-ok">En hora · GPS</span>
            </div>
            <div class="p-mock-row">
              <span class="p-m-hm">ALTA VEL.</span>
              <span class="p-m-line is-ave">AVE / Avlo</span>
              <span class="p-m-dest">Madrid Chamartín · Cuenca · Albacete (Enlace Bus R4)</span>
              <span class="p-m-ok">Control + R4</span>
            </div>
          </div>
        </section>

        <section class="p-qr-showcase" aria-label="Código QR de acceso inmediato">
          <div class="p-qr-frame">
            <img id="p-qr-img" src="/img/qr-cartel-web.png?v={build_ver}" alt="Código QR hacia renfe.elchesemueve.com" width="220" height="220">
            <span class="p-qr-scan-tag" id="p-qr-tag">Escanea con tu móvil</span>
          </div>
          <div class="p-qr-copy">
            <h2 id="p-qr-heading">Lleva el panel de salidas en tu bolsillo</h2>
            <p id="p-qr-desc">Apunta con la cámara de tu teléfono para ver retrasos reales de hoy, el radar en vivo de la vía y calcular en un toque si llegas a tiempo caminando.</p>
            <span class="p-url-pill" id="p-url-pill">renfe.elchesemueve.com</span>
          </div>
        </section>

        <section class="p-features-grid" aria-label="Ventajas del servicio">
          <div class="p-feat-card">
            <div class="p-feat-title" id="pf-1-t">Puntualidad y retrasos al minuto</div>
            <div class="p-feat-desc" id="pf-1-d">Avisos en directo de demoras, hora estimada de paso y alerta del último tren de regreso a Elche.</div>
          </div>
          <div class="p-feat-card">
            <div class="p-feat-title" id="pf-2-t">Radar lineal estilo Metro</div>
            <div class="p-feat-desc" id="pf-2-d">Comprueba visualmente por qué estación viene circulando tu tren antes de bajar al andén.</div>
          </div>
          <div class="p-feat-card">
            <div class="p-feat-title" id="pf-3-t">Copiloto GPS: ¿Llego andando?</div>
            <div class="p-feat-desc" id="pf-3-d">Calcula tus minutos reales a pie hasta Elx Parc, Elx Carrús o enlace Bus R4 a Elche AV.</div>
          </div>
          <div class="p-feat-card">
            <div class="p-feat-title" id="pf-4-t">Funciona sin cobertura en túnel</div>
            <div class="p-feat-desc" id="pf-4-d">Modo offline automático para consultar paradas y horarios incluso dentro del túnel subterráneo.</div>
          </div>
        </section>
      </div>

      <footer class="p-footer">
        <span>Servicio público digital gratuito impulsado por <strong>Elche Se Mueve</strong> (elchesemueve.com · elchesemueve.es)</span>
        <span>Modo TV para recepciones: <strong>renfe.elchesemueve.com/pantalla/</strong></span>
      </footer>
    </article>
  </main>

  <script src="/assets/ga.js?v={build_ver}" defer></script>
  <script src="/assets/cartel.js?v={build_ver}" defer></script>
</body>
</html>
"""
    _write_atomic(out_dir / "cartel-pantalla" / "index.html", doc)
