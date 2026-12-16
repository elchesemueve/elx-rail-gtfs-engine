#!/usr/bin/env python3
"""Genera el QR oficial /img/qr-renfe.png y la pagina SSR /pantalla/index.html."""
from __future__ import annotations

import html
import json
import os
from pathlib import Path
import qrcode

from pantalla_assets import PANTALLA_CSS, PANTALLA_JS
from site_meta_icons import (
    AUTH_BANNER_CSS_JS,
    AUTH_HTML_COMMENT,
    AUTH_META_TAGS,
    BASE_URL,
    OWNER_PERSON_SCHEMA,
)


def _write_atomic(path: Path, content: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)
    os.chmod(path, mode)


def _generate_qr_png(out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    qr = qrcode.QRCode(
        version=2,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data("https://renfe.elchesemueve.com/?utm_source=pantalla_qr")
    qr.make(fit=True)
    img = qr.make_image(fill_color="#050a14", back_color="#ffffff")
    tmp = out_png.with_suffix(".png.tmp")
    img.save(tmp, format="PNG")
    os.replace(tmp, out_png)
    os.chmod(out_png, 0o644)


def _ssr_preview_rows(c1_data: dict, today_iso: str) -> str:
    r = c1_data.get("routes", {}).get("elx-parc_alicante", {})
    by_d = r.get("by_date") or {}
    pid = by_d.get(today_iso) or (next(iter(by_d.values())) if by_d else "")
    trains = (r.get("patterns") or {}).get(pid, [])[:6]
    trs = []
    for t in trains:
        trs.append(
            f'<tr><td class="k-col-time">{html.escape(t["dep"])}</td>'
            f'<td><span class="k-prod">Cercanías C-1</span></td>'
            f'<td><span class="k-dest">Alacant Terminal</span><span class="k-sub-note">Llegada {html.escape(t["arr"])} · {int(t["dur"])} min</span></td>'
            f'<td><span class="k-st-pill">Elx Parc</span></td>'
            f'<td><span class="k-status k-st-ok">Programado</span></td></tr>'
        )
    return "\n".join(trs)


def build_pantalla_page(c1_json: Path, av_json: Path, out_dir: Path, today_iso: str, build_ver: str, inline_head_boot: str) -> None:
    c1_data = json.loads(c1_json.read_text(encoding="utf-8"))
    av_data = json.loads(av_json.read_text(encoding="utf-8"))
    updated_iso = av_data.get("meta", {}).get("generated_at") or today_iso

    _generate_qr_png(out_dir / "img" / "qr-renfe.png")
    _write_atomic(out_dir / "assets" / "pantalla.css", AUTH_BANNER_CSS_JS + PANTALLA_CSS.strip() + "\n")
    _write_atomic(out_dir / "assets" / "pantalla.js", AUTH_BANNER_CSS_JS + PANTALLA_JS.strip() + "\n")

    canonical = f"{BASE_URL}/pantalla/"
    og_img = f"{BASE_URL}/img/og/pantalla.png?v={build_ver}"
    title = "Pantalla de Salidas en Vivo · Trenes Elche (Modo Teleindicador TV)"
    desc = "Teleindicador en tiempo real de salidas de tren en Elche (Elx Parc, Elx Carrús y Elche AV). Modo pantalla completa con código QR para hoteles, comercios y viajeros."

    schema = {
        "@context": "https://schema.org",
        "@graph": [
            OWNER_PERSON_SCHEMA,
            {
                "@type": "WebPage",
                "name": title,
                "description": desc,
                "url": canonical,
                "dateModified": updated_iso,
                "inLanguage": "es-ES",
                "author": {"@id": f"{BASE_URL}/#owner"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Renfe Elche", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": "Teleindicador en vivo", "item": canonical},
                ],
            },
        ],
    }

    doc = f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#050a14">
{AUTH_META_TAGS}
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  <link rel="apple-touch-icon" href="/img/logo/logo_192.png">
  <link rel="manifest" href="/manifest.webmanifest">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_ES">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{og_img}">
  {inline_head_boot}
  <link rel="stylesheet" href="/assets/pantalla.css?v={build_ver}">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body class="kiosk-body" id="kiosk-root">
  <header class="k-topbar">
    <a class="k-brand" href="/">
      <img src="/img/logo/logo_192.png" alt="Elche Se Mueve" width="42" height="42">
      <div>
        <div class="k-brand-kicker"><span class="k-live-dot"></span>Teleindicador Ferroviario en Vivo</div>
        <h1 class="k-brand-title">Salidas de Tren en Elche · C-1, AVE y Media Distancia</h1>
      </div>
    </a>
    <div class="k-top-right">
      <div class="k-weather-strip" id="k-wx-strip" aria-label="Clima en destino"></div>
      <div class="k-clock-box" id="k-live-clock" aria-label="Hora oficial">--:--:--</div>
    </div>
  </header>

  <nav class="k-controls" aria-label="Selector de estación y modo kiosco">
    <div class="k-tabs">
      <button type="button" class="k-btn is-active" data-k-view="todas">Todas las estaciones</button>
      <button type="button" class="k-btn" data-k-view="parc">Solo Elx Parc</button>
      <button type="button" class="k-btn" data-k-view="carrus">Solo Elx Carrús</button>
      <button type="button" class="k-btn" data-k-view="av">Solo Elche AV (AVE)</button>
    </div>
    <div class="k-actions">
      <button type="button" class="k-btn" id="k-rot-btn" title="Alterna automáticamente las estaciones cada 15 segundos">↻ Rotación TV (15s)</button>
      <button type="button" class="k-btn" id="k-fs-btn" title="Abrir a pantalla completa y mantener pantalla encendida">⛶ Pantalla completa</button>
      <a class="k-btn" href="/cartel-pantalla/" title="Imprimir o guardar en PDF el cartel A4 con código QR">🖨️ Cartel QR (A4)</a>
      <a class="k-btn" href="/">← Buscador interactivo</a>
    </div>
  </nav>

  <main class="k-main" id="k-main-grid" aria-live="polite">
    <section class="k-board is-c1">
      <div class="k-board-head">
        <h2 class="k-board-title">Estaciones Urbanas · Elx Parc y Carrús</h2>
        <span class="k-board-tag">Cercanías C-1 · MD · Intercity</span>
      </div>
      <div class="k-table-wrap">
        <table class="k-table">
          <thead><tr><th>Salida</th><th>Servicio</th><th>Destino</th><th>Estación</th><th>Estado</th></tr></thead>
          <tbody>{_ssr_preview_rows(c1_data, today_iso)}</tbody>
        </table>
      </div>
    </section>
  </main>

  <footer class="k-dock">
    <div class="k-ticker-box">
      <div class="k-alert-row" id="k-alert-row">
        <span class="k-alert-badge">Estado Red</span>
        <span>Conectando con telemetría GTFS-RT de Renfe y avisos Adif en Elche...</span>
      </div>
      <div class="k-cultura-line" id="k-cultura-line">
        Portal ferroviario impulsado por <strong>Elche Se Mueve</strong> · Datos oficiales Renfe Operadora · Autor: Alberto D.
      </div>
    </div>
    <div class="k-qr-card">
      <img class="k-qr-img" src="/img/qr-renfe.png?v={build_ver}" alt="Código QR hacia renfe.elchesemueve.com" width="74" height="74">
      <div>
        <div class="k-qr-title">Lleva los horarios en tu móvil</div>
        <div class="k-qr-sub">Escanea para ver paradas, radar de vía y calcular si llegas a pie</div>
        <div class="k-qr-url">renfe.elchesemueve.com</div>
      </div>
    </div>
  </footer>

  <script src="/assets/ga.js?v={build_ver}" defer></script>
  <script src="/assets/pantalla.js?v={build_ver}" defer></script>
</body>
</html>
"""
    _write_atomic(out_dir / "pantalla" / "index.html", doc)
