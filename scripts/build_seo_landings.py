#!/usr/bin/env python3
"""Generador SSR de las 3 landings SEO transaccionales/intermodales."""
from __future__ import annotations

import html
import json
import os
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from seo_landings_js import SEO_LANDINGS_JS
from site_meta_icons import (
    AUTH_BANNER_CSS_JS,
    AUTH_HTML_COMMENT,
    AUTH_META_TAGS,
    BASE_URL,
    FOOTER_SIGNATURE_HTML,
    ICONS,
    JS_ICONS_CONST,
    OWNER_PERSON_SCHEMA,
    enhance_page_design,
    render_r4_guide_details,
)


def _norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def _parse_hm(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def _fmt_hm(mins: int) -> str:
    m = ((mins % 1440) + 1440) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def _write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content, encoding="utf-8")
    os.replace(tmp, path)


def _extract_c1_stops(t: dict) -> list[tuple[str, str]]:
    for k in ("stops_detail", "timeline", "stop_times", "path", "stops_list", "paradas"):
        val = t.get(k)
        if isinstance(val, list) and val:
            out = []
            for item in val:
                if isinstance(item, (list, tuple)) and len(item) >= 2:
                    out.append((str(item[0]), str(item[1])))
                elif isinstance(item, dict):
                    nm = str(item.get("name") or item.get("stop_name") or item.get("stop") or "")
                    hm = str(item.get("time") or item.get("hm") or item.get("dep") or item.get("arr") or "")
                    if nm and hm:
                        out.append((nm, hm))
            if out:
                return out
    return []


def _c1_day_trains(c1_data: dict, route_key: str, d_iso: str) -> list[dict]:
    r = c1_data.get("routes", {}).get(route_key, {})
    by_date = r.get("by_date", {})
    pid = by_date.get(d_iso) or (next(iter(by_date.values())) if by_date else None)
    return r.get("patterns", {}).get(pid, []) if pid else []


def _av_day_trains(av_data: dict, st_slug: str, d_iso: str) -> list[dict]:
    st = av_data.get("stations", {}).get(st_slug, {})
    by_date = st.get("by_date", {})
    pid = by_date.get(d_iso) or (next(iter(by_date.values())) if by_date else None)
    return st.get("patterns", {}).get(pid, []) if pid else []


def _build_aeropuerto_dataset(c1_data: dict, days: list[str]) -> dict:
    out_days = {}
    for d_iso in days:
        dep_list = []
        for t in _c1_day_trains(c1_data, "elx-parc_alicante", d_iso):
            dep_m = _parse_hm(t["dep"])
            raw_stops = _extract_c1_stops(t)
            tor_hm = next((hm for nm, hm in raw_stops if "torrellano" in _norm(nm)), _fmt_hm(dep_m + 9))
            stops_fmt = [{"name": nm, "hm": hm, "hl": any(x in _norm(nm) for x in ("elx", "torrellano", "alacant"))} for nm, hm in raw_stops]
            if not stops_fmt:
                stops_fmt = [
                    {"name": "Elx Parc", "hm": t["dep"], "hl": True},
                    {"name": "Torrellano (Taxi 5 km a Terminal ALC)", "hm": tor_hm, "hl": True},
                    {"name": "Alacant Terminal (Enlace Bus C-6 24h)", "hm": t["arr"], "hl": True},
                ]
            dep_list.append({
                "key": f"alc-air-dep-{t['dep']}",
                "dep": t["dep"],
                "arr": t["arr"],
                "prod": "Cercanías C-1",
                "dest_label": f"Alacant Terminal (Torrellano {tor_hm})",
                "route_label": "Elx Parc → Torrellano / Alacant + C-6",
                "meta": f"Paso por Torrellano: {tor_hm} (2,00 €) · Llegada Alicante + Bus C-6: {t['arr']} (2,70 €)",
                "st_slug": "both",
                "tags": ["all", "torrellano", "alicante"],
                "stops": stops_fmt,
            })

        arr_list = []
        for t in _c1_day_trains(c1_data, "alicante_elx-parc", d_iso):
            dep_m = _parse_hm(t["dep"])
            raw_stops = _extract_c1_stops(t)
            tor_hm = next((hm for nm, hm in raw_stops if "torrellano" in _norm(nm)), _fmt_hm(dep_m + 22))
            stops_fmt = [{"name": nm, "hm": hm, "hl": any(x in _norm(nm) for x in ("elx", "torrellano", "alacant"))} for nm, hm in raw_stops]
            if not stops_fmt:
                stops_fmt = [
                    {"name": "Alacant Terminal (Llegada Bus C-6)", "hm": t["dep"], "hl": True},
                    {"name": "Torrellano", "hm": tor_hm, "hl": True},
                    {"name": "Elx Parc", "hm": t["arr"], "hl": True},
                ]
            arr_list.append({
                "key": f"alc-air-arr-{t['dep']}",
                "dep": t["dep"],
                "arr": t["arr"],
                "prod": "Cercanías C-1",
                "dest_label": "Elx Parc y Elx Carrús",
                "route_label": "Alacant Terminal / Torrellano → Elche",
                "meta": f"Sale de Alacant: {t['dep']} · Paso por Torrellano: {tor_hm} · Llega a Elx Parc: {t['arr']}",
                "st_slug": "both",
                "tags": ["all", "torrellano", "alicante"],
                "stops": stops_fmt,
            })
        out_days[d_iso] = {"dep": dep_list, "arr": arr_list}
    return {"today": days[0], "tomorrow": days[1], "days": out_days}


def _build_albacete_cuenca_dataset(av_data: dict, days: list[str]) -> dict:
    all_stops = av_data.get("meta", {}).get("all_stops", {})
    out_days = {}
    for d_iso in days:
        dow = date.fromisoformat(d_iso).weekday()
        min_r4, max_r4 = (510, 1305) if dow >= 5 else (465, 1335)
        dep_list, arr_list = [], []

        for t in _av_day_trains(av_data, "elche-av", d_iso):
            idx = t.get("elche_idx", 0)
            path = t.get("path") or []
            stops_named = [
                (all_stops.get(sid, {}).get("name", sid), hm, i == idx)
                for i, (sid, hm) in enumerate(path)
            ]
            # Salidas desde Elche AV hacia Albacete / Cuenca
            if not t.get("is_term"):
                after = stops_named[idx + 1 :]
                alb = next(((nm, hm) for nm, hm, _ in after if "albacete" in _norm(nm)), None)
                cue = next(((nm, hm) for nm, hm, _ in after if "cuenca" in _norm(nm)), None)
                if alb or cue:
                    tags = ["all"] + (["albacete"] if alb else []) + (["cuenca"] if cue else [])
                    target_hm = alb[1] if alb else cue[1]
                    parts_lbl = []
                    if alb:
                        parts_lbl.append(f"Albacete {alb[1]}")
                    if cue:
                        parts_lbl.append(f"Cuenca {cue[1]}")
                    dep_m = _parse_hm(t["dep"])
                    has_r4 = min_r4 <= dep_m <= max_r4
                    r4_tip = (
                        f"Enlace Bus R4 hacia Elche AV: subir en Centro/Parc ≤ {_fmt_hm(dep_m - 50)} o Carrús ≤ {_fmt_hm(dep_m - 42)} (control Adif {_fmt_hm(dep_m - 20)})."
                        if has_r4 else
                        f"Franja sin margen en Bus R4 · Salir en Taxi (965 42 77 77) o coche hacia las {_fmt_hm(dep_m - 32)}."
                    )
                    dep_list.append({
                        "key": f"alb-dep-{t['num']}-{t['dep']}",
                        "dep": t["dep"],
                        "arr": target_hm,
                        "prod": t["prod"],
                        "dest_label": " · ".join(parts_lbl),
                        "route_label": "Elche AV (Matola) → Albacete · Cuenca",
                        "meta": f"Tren {t['num']} · {' · '.join(parts_lbl)} (destino final {all_stops.get(t['dest_id'], {}).get('name', '')} {t['dest_arr']})",
                        "st_slug": "elche-av",
                        "tags": tags,
                        "r4_tip": r4_tip,
                        "stops": [{"name": nm, "hm": hm, "hl": hl or ("albacete" in _norm(nm)) or ("cuenca" in _norm(nm))} for nm, hm, hl in stops_named],
                    })

            # Llegadas a Elche AV procedentes de Cuenca / Albacete
            if idx > 0:
                before = stops_named[:idx]
                alb_b = next(((nm, hm) for nm, hm, _ in before if "albacete" in _norm(nm)), None)
                cue_b = next(((nm, hm) for nm, hm, _ in before if "cuenca" in _norm(nm)), None)
                if alb_b or cue_b:
                    tags = ["all"] + (["albacete"] if alb_b else []) + (["cuenca"] if cue_b else [])
                    orig_hm = alb_b[1] if alb_b else cue_b[1]
                    parts_b = []
                    if cue_b:
                        parts_b.append(f"Sale de Cuenca {cue_b[1]}")
                    if alb_b:
                        parts_b.append(f"Sale de Albacete {alb_b[1]}")
                    arr_list.append({
                        "key": f"alb-arr-{t['num']}-{t['arr']}",
                        "dep": orig_hm,
                        "arr": t["arr"],
                        "prod": t["prod"],
                        "dest_label": "Elche AV (Matola)",
                        "route_label": "Cuenca / Albacete → Elche AV",
                        "meta": f"Tren {t['num']} · {' · '.join(parts_b)} · Llegada a Elche AV: {t['arr']}",
                        "st_slug": "elche-av",
                        "tags": tags,
                        "stops": [{"name": nm, "hm": hm, "hl": hl or ("albacete" in _norm(nm)) or ("cuenca" in _norm(nm))} for nm, hm, hl in stops_named],
                    })
        arr_list.sort(key=lambda x: x["dep"])
        out_days[d_iso] = {"dep": dep_list, "arr": arr_list}
    return {"today": days[0], "tomorrow": days[1], "days": out_days}


def _build_orihuela_dataset(c1_data: dict, av_data: dict, days: list[str]) -> dict:
    all_stops = av_data.get("meta", {}).get("all_stops", {})
    out_days = {}
    for d_iso in days:
        dep_list, arr_list = [], []

        # 1. Cercanias C-1 Elche -> Orihuela
        carrus_dep_map = {t["arr"]: t["dep"] for t in _c1_day_trains(c1_data, "elx-carrus_murcia", d_iso)}
        for t in _c1_day_trains(c1_data, "elx-parc_murcia", d_iso):
            dep_m = _parse_hm(t["dep"])
            arr_mur_m = _parse_hm(t["arr"])
            raw_stops = _extract_c1_stops(t)
            ori_hm = next((hm for nm, hm in raw_stops if "orihuela" in _norm(nm)), _fmt_hm(arr_mur_m - 23))
            carrus_hm = carrus_dep_map.get(t["arr"], _fmt_hm(dep_m + 3))
            dur_ori = (_parse_hm(ori_hm) - dep_m) % 1440
            stops_fmt = [{"name": nm, "hm": hm, "hl": any(x in _norm(nm) for x in ("elx", "orihuela"))} for nm, hm in raw_stops]
            if not stops_fmt:
                stops_fmt = [
                    {"name": "Elx Parc", "hm": t["dep"], "hl": True},
                    {"name": "Elx Carrús", "hm": carrus_hm, "hl": True},
                    {"name": "Crevillent", "hm": _fmt_hm(dep_m + 10), "hl": False},
                    {"name": "San Isidro - Albatera - Catral", "hm": _fmt_hm(dep_m + 17), "hl": False},
                    {"name": "Callosa de Segura - Cox", "hm": _fmt_hm(dep_m + 23), "hl": False},
                    {"name": "Orihuela - Miguel Hernández", "hm": ori_hm, "hl": True},
                ]
            dep_list.append({
                "key": f"ori-c1-dep-{t['dep']}",
                "dep": t["dep"],
                "arr": ori_hm,
                "prod": "Cercanías C-1",
                "dest_label": "Orihuela - Miguel Hernández",
                "route_label": "Elx Parc / Carrús → Orihuela",
                "meta": f"Elx Parc {t['dep']} · Elx Carrús {carrus_hm} → Orihuela {ori_hm} ({dur_ori} min · 3 zonas: 2,70 €)",
                "st_slug": "both",
                "tags": ["all", "c1"],
                "stops": stops_fmt,
            })

        # 2. Regional MD e Intercity Elche -> Orihuela
        for t in _av_day_trains(av_data, "elx-parc", d_iso):
            if t.get("is_term"):
                continue
            idx = t.get("elche_idx", 0)
            path = t.get("path") or []
            stops_named = [(all_stops.get(sid, {}).get("name", sid), hm, i == idx) for i, (sid, hm) in enumerate(path)]
            ori = next(((nm, hm) for nm, hm, _ in stops_named[idx + 1 :] if "orihuela" in _norm(nm)), None)
            if ori:
                carrus_stop = next(((nm, hm) for nm, hm, _ in stops_named[idx + 1 :] if "carrus" in _norm(nm)), None)
                st_slug = "both" if carrus_stop else "elx-parc"
                carr_txt = f" · Elx Carrús {carrus_stop[1]}" if carrus_stop else " (solo Elx Parc)"
                dep_list.append({
                    "key": f"ori-md-dep-{t['num']}-{t['dep']}",
                    "dep": t["dep"],
                    "arr": ori[1],
                    "prod": t["prod"],
                    "dest_label": "Orihuela - Miguel Hernández",
                    "route_label": f"Elche → Orihuela ({t['prod']})",
                    "meta": f"Tren {t['num']} · Elx Parc {t['dep']}{carr_txt} → Orihuela {ori[1]}",
                    "st_slug": st_slug,
                    "tags": ["all", "md"],
                    "stops": [{"name": nm, "hm": hm, "hl": hl or ("orihuela" in _norm(nm))} for nm, hm, hl in stops_named],
                })

        # 3. Regresos Orihuela -> Elche (C-1 + MD/IC)
        for t in _c1_day_trains(c1_data, "murcia_elx-parc", d_iso):
            dep_mur_m = _parse_hm(t["dep"])
            raw_stops = _extract_c1_stops(t)
            ori_hm = next((hm for nm, hm in raw_stops if "orihuela" in _norm(nm)), _fmt_hm(dep_mur_m + 22))
            stops_fmt = [{"name": nm, "hm": hm, "hl": any(x in _norm(nm) for x in ("elx", "orihuela"))} for nm, hm in raw_stops]
            if not stops_fmt:
                stops_fmt = [
                    {"name": "Orihuela - Miguel Hernández", "hm": ori_hm, "hl": True},
                    {"name": "Elx Carrús", "hm": _fmt_hm(_parse_hm(t["arr"]) - 3), "hl": True},
                    {"name": "Elx Parc", "hm": t["arr"], "hl": True},
                ]
            arr_list.append({
                "key": f"ori-c1-arr-{ori_hm}",
                "dep": ori_hm,
                "arr": t["arr"],
                "prod": "Cercanías C-1",
                "dest_label": "Elx Carrús y Elx Parc",
                "route_label": "Orihuela → Elx Carrús / Elx Parc",
                "meta": f"Sale de Orihuela: {ori_hm} → Llega a Elx Parc: {t['arr']} (Cercanías C-1 · 2,70 €)",
                "st_slug": "both",
                "tags": ["all", "c1"],
                "stops": stops_fmt,
            })

        for t in _av_day_trains(av_data, "elx-parc", d_iso):
            idx = t.get("elche_idx", 0)
            path = t.get("path") or []
            if idx > 0:
                stops_named = [(all_stops.get(sid, {}).get("name", sid), hm, i == idx) for i, (sid, hm) in enumerate(path)]
                ori_b = next(((nm, hm) for nm, hm, _ in stops_named[:idx] if "orihuela" in _norm(nm)), None)
                if ori_b:
                    arr_list.append({
                        "key": f"ori-md-arr-{t['num']}-{ori_b[1]}",
                        "dep": ori_b[1],
                        "arr": t["arr"],
                        "prod": t["prod"],
                        "dest_label": "Elche (Elx Parc)",
                        "route_label": f"Orihuela → Elche ({t['prod']})",
                        "meta": f"Tren {t['num']} · Sale de Orihuela: {ori_b[1]} → Llega a Elche: {t['arr']}",
                        "st_slug": "both",
                        "tags": ["all", "md"],
                        "stops": [{"name": nm, "hm": hm, "hl": hl or ("orihuela" in _norm(nm))} for nm, hm, hl in stops_named],
                    })

        dep_list.sort(key=lambda x: x["dep"])
        arr_list.sort(key=lambda x: x["dep"])
        out_days[d_iso] = {"dep": dep_list, "arr": arr_list}
    return {"today": days[0], "tomorrow": days[1], "days": out_days}


def _render_ssr_rows(items: list[dict]) -> str:
    rows = []
    for t in items:
        p_cls = "prod-c1" if "C-1" in t["prod"] else ("prod-avlo" if "Avlo" in t["prod"] else ("prod-ave" if "AVE" in t["prod"] else "prod-md"))
        stops_li = "".join(
            f'<li class="stop-item{" is-elche-stop" if s.get("hl") else ""}"><span class="stop-time">{html.escape(s["hm"])}</span>'
            f'<span class="stop-dot"></span><span class="stop-name">{html.escape(s["name"])}</span></li>'
            for s in (t.get("stops") or [])
        )
        rows.append(
            f'<div class="train-row">'
            f'<button type="button" class="t-main" data-train-key="{html.escape(t["key"])}" aria-expanded="false">'
            f'<div class="t-journey"><div class="t-times">'
            f'<span class="t-dep">{html.escape(t["dep"])}</span>'
            f'<span class="prod-pill {p_cls}">{html.escape(t["prod"])}</span>'
            f'<span class="t-dest-name">→ {html.escape(t["arr"])} {html.escape(t["dest_label"])}</span>'
            f'</div><div class="t-sub">{html.escape(t["meta"])}</div></div>'
            f'<div class="t-right"><span class="t-exp-hint"><span>Detalle</span><span class="t-chev">{ICONS["chevron"]}</span></span></div>'
            f'</button><div class="t-drawer" hidden><ol class="stop-timeline">{stops_li}</ol></div></div>'
        )
    return "\n".join(rows)


def _render_landing_doc(spec: dict, dataset: dict, build_ver: str, inline_head_boot: str, updated_iso: str) -> str:
    mode = spec["mode"]
    canonical = f"{BASE_URL}/{spec['slug']}/"
    today_dep = dataset["days"][dataset["today"]]["dep"]
    cnt = len(today_dep)
    first_hm = today_dep[0]["dep"] if today_dep else "--:--"
    last_hm = today_dep[-1]["dep"] if today_dep else "--:--"

    owner_ref = {"@id": f"{BASE_URL}/#owner"}
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            OWNER_PERSON_SCHEMA,
            {
                "@type": "WebPage",
                "name": spec["title"],
                "description": spec["desc"],
                "url": canonical,
                "dateModified": updated_iso,
                "inLanguage": "es-ES",
                "author": owner_ref,
                "copyrightHolder": owner_ref,
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Renfe Elche", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": spec["crumb"], "item": canonical},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in spec["faqs"]
                ],
            },
        ],
    }

    chips_html = "".join(
        f'<button type="button" class="chip-btn{" active" if i == 0 else ""}" data-seo-sub="{val}">{html.escape(lbl)}</button>'
        for i, (val, lbl) in enumerate(spec["subfilters"])
    )
    st_chips_html = ""
    if spec.get("station_filters"):
        st_chips_html = '<div class="corridor-chips" style="margin-top:8px">' + "".join(
            f'<button type="button" class="chip-btn{" active" if i == 0 else ""}" data-seo-st="{val}">{html.escape(lbl)}</button>'
            for i, (val, lbl) in enumerate(spec["station_filters"])
        ) + "</div>"

    faq_html = "\n".join(
        f'<details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in spec["faqs"]
    )
    svc_c1_cls = "svc-tab active-c1" if mode == "c1" else "svc-tab"
    svc_av_cls = "svc-tab active-av" if mode == "av" else "svc-tab"
    badge_txt = "AV · LD · MD" if mode == "av" else "C-1 · INTERMODAL"
    badge_cls = "c1-badge av-badge" if mode == "av" else "c1-badge"

    doc = f"""<!DOCTYPE html>
{AUTH_HTML_COMMENT}
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(spec["title"])}</title>
  <meta name="description" content="{html.escape(spec["desc"])}">
  <meta name="theme-color" content="#0b1120">
{AUTH_META_TAGS}
  <link rel="canonical" href="{canonical}">
  <link rel="icon" type="image/png" href="/img/logo/logo_movil_64.png">
  <link rel="apple-touch-icon" href="/img/logo/logo_192.png">
  <link rel="manifest" href="/manifest.webmanifest">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_ES">
  <meta property="og:title" content="{html.escape(spec["title"])}">
  <meta property="og:description" content="{html.escape(spec["desc"])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE_URL}/img/logo/logo_large.png">
  {inline_head_boot}
  <link rel="stylesheet" href="/assets/style.css?v={build_ver}">
  <link rel="stylesheet" href="/assets/av_ld.css?v={build_ver}">
  <script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-row">
        <a class="brand-link" href="/">
          <img class="brand-logo" src="/img/logo/logo_movil_64.png" alt="Elche Se Mueve" width="34" height="34">
          <span>Renfe Elche</span>
          <span class="{badge_cls}">{badge_txt}</span>
        </a>
        <div class="top-actions">
          <button type="button" class="alerts-btn" id="alerts-toggle-btn" aria-expanded="false" aria-controls="alerts-box"><span class="alerts-dot"></span>{ICONS["bell"]}<span id="alerts-btn-txt">Avisos</span></button>
          <span class="live-clock" title="Hora oficial Madrid">{ICONS["clock"]} <span id="live-clock">--:--</span></span>
          <button type="button" class="icon-btn" id="theme-toggle" aria-label="Cambiar tema">{ICONS["moon"]}</button>
        </div>
      </div>

      <div class="service-switch" role="navigation" aria-label="Cambiar tipo de tren">
        <a class="{svc_c1_cls}" href="/">
          <span class="svc-title">{ICONS["train"]} Cercanías C-1</span>
          <span class="svc-sub">Elx Parc y Carrús ↔ Alicante · Murcia</span>
        </a>
        <a class="{svc_av_cls}" href="/alta-velocidad/">
          <span class="svc-title">{ICONS["hsr"]} AVE · Avlo · Media Distancia</span>
          <span class="svc-sub">Elche AV y Centro ↔ Madrid · València</span>
        </a>
      </div>

      <h1>{html.escape(spec["h1"])}</h1>
      <p class="subtitle">{html.escape(spec["subtitle"])}</p>
    </div>
  </header>

  <main class="wrap" id="seo-landing-root" data-page-slug="{spec['slug']}" data-alert-scope="{mode}" data-json-url="/data/seo_{spec['slug']}.json?v={build_ver}">
    <div id="alerts-box" class="alerts-stack" hidden></div>

    {spec["guide_html"]}

    <section class="next-board" id="next-train-box" aria-live="polite">
      <div>
        <div class="board-kicker"><span class="pulse-dot"></span>{html.escape(spec["kicker"])}</div>
        <div class="board-times">
          <span class="board-dep">{first_hm}</span>
          <span class="board-arrow">━━●</span>
          <span class="board-arr">{last_hm}</span>
        </div>
        <div class="board-meta">{html.escape(spec["board_sub"])}</div>
      </div>
      <div class="board-actions"><div class="board-countdown">{cnt} salidas hoy</div></div>
    </section>

    <section class="panel" aria-label="Horarios interactivos">
      <div class="flow-date-row" style="margin-bottom:12px">
        <div>
          <div class="step-head"><span class="step-label">{ICONS["swap"]} Sentido del trayecto</span></div>
          <div class="flow-bar">
            <button type="button" class="flow-btn active" data-seo-flow="dep">{ICONS["dep"]} {html.escape(spec["dep_btn"])}</button>
            <button type="button" class="flow-btn" data-seo-flow="arr">{ICONS["arr"]} {html.escape(spec["arr_btn"])}</button>
          </div>
        </div>
        <div>
          <div class="step-head"><span class="step-label">{ICONS["calendar"]} Día de consulta</span></div>
          <div class="date-inline">
            <button type="button" class="chip-btn active" data-seo-day="today">Hoy</button>
            <button type="button" class="chip-btn" data-seo-day="tomorrow">Mañana</button>
          </div>
        </div>
      </div>

      <div class="corridor-chips">{chips_html}</div>
      {st_chips_html}

      <div class="list-header" style="margin-top:12px">
        <h2 class="list-title">{ICONS["clock"]} <span id="list-title-txt">Salidas desde Elche (Hoy) · {cnt} trenes</span></h2>
        <button type="button" class="past-toggle" id="toggle-past" hidden>Mostrar anteriores</button>
      </div>

      <div class="train-list" id="seo-schedule-list">
        {_render_ssr_rows(today_dep)}
      </div>
    </section>

    <section class="panel" aria-label="Conexiones directas relacionadas">
      <h2 class="section-title">{ICONS["route"]} Conexiones directas en Elche</h2>
      <div class="route-links">
        <a class="route-card" href="/elche-alicante/">Elche → Alicante<small>Cercanías C-1 · Cada 30–60 min</small></a>
        <a class="route-card" href="/elche-murcia/">Elche → Murcia del Carmen<small>Cercanías C-1 · Directo</small></a>
        <a class="route-card" href="/tren-elche-orihuela/">Tren Elche ↔ Orihuela<small>C-1 + Media Distancia + Intercity</small></a>
        <a class="route-card" href="/tren-elche-aeropuerto/">Elche ↔ Aeropuerto ALC<small>Guía Bus R10/R11 y Tren + C-6</small></a>
        <a class="route-card" href="/ave-elche-madrid/">AVE y Avlo Elche ↔ Madrid<small>Alta Velocidad desde Elche AV</small></a>
        <a class="route-card" href="/ave-elche-albacete-cuenca/">AVE Elche ↔ Albacete y Cuenca<small>Directos desde Elche AV (Matola)</small></a>
        <a class="route-card" href="/tren-elche-valencia/">Tren Elche ↔ València<small>Intercity y Regional MD · Elx Parc</small></a>
        <a class="route-card" href="/tren-elche-cartagena/">Tren Elche ↔ Cartagena<small>Directo Mar Menor y Cartagena</small></a>
      </div>
    </section>

    <section class="panel" aria-label="Preguntas frecuentes">
      <h2 class="section-title">{ICONS["help"]} Preguntas frecuentes · {html.escape(spec["crumb"])}</h2>
      {faq_html}
    </section>
  </main>

  <button type="button" class="back-top" id="back-to-top" aria-label="Volver arriba">{ICONS["arrow_up"]}</button>

  <footer>
    <div class="footer-links">
      <a href="/">Cercanías Elche C-1</a>
      <a href="/alta-velocidad/">AVE y Media Distancia</a>
      <a href="/tren-elche-aeropuerto/">Elche - Aeropuerto</a>
      <a href="/ave-elche-albacete-cuenca/">AVE Albacete y Cuenca</a>
      <a href="/tren-elche-orihuela/">Tren Elche - Orihuela</a>
      <a href="https://elchesemueve.com" target="_blank" rel="noopener">Elche Se Mueve</a>
      <a href="https://elchesemueve.es" target="_blank" rel="noopener">Agenda Cultural Elche</a>
    </div>
    <div>Datos oficiales GTFS Renfe Operadora · Actualizado {updated_iso[:16].replace("T", " ")}</div>
    {FOOTER_SIGNATURE_HTML}
  </footer>

  <script src="/assets/ga.js?v={build_ver}" defer></script>
  <script src="/assets/seo_landings.js?v={build_ver}" defer></script>
  <script src="/assets/live_ux.js?v={build_ver}" defer></script>
</body>
</html>
"""
    return enhance_page_design(doc, mode)


def build_extra_seo_landings(c1_json: Path, av_json: Path, out_dir: Path, today_iso: str, build_ver: str, inline_head_boot: str) -> list[str]:
    c1_data = json.loads(c1_json.read_text(encoding="utf-8"))
    av_data = json.loads(av_json.read_text(encoding="utf-8"))
    tomorrow_iso = (date.fromisoformat(today_iso) + timedelta(days=1)).isoformat()
    days = [today_iso, tomorrow_iso]
    updated_iso = av_data.get("meta", {}).get("generated_at") or c1_data.get("meta", {}).get("generated_at") or today_iso

    _write_atomic(out_dir / "assets" / "seo_landings.js", AUTH_BANNER_CSS_JS + JS_ICONS_CONST + "\n" + SEO_LANDINGS_JS.strip() + "\n")

    aeropuerto_guide = f"""<section class="panel" aria-label="Comparativa real para ir de Elche al Aeropuerto">
      <h2 class="section-title">{ICONS["compass"]} Las 3 formas reales de ir de Elche al Aeropuerto (ALC)</h2>
      <div class="abonos-grid" style="margin-top:0">
        <div class="abono-card is-emerald">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["bus"]}</span><span>1 · Bus directo R10 / R11 (Recomendado)</span></div>
          <small>Mientras se construye el ramal ferroviario al aeropuerto, las líneas <strong>R10 y R11</strong> conectan directamente el casco urbano de Elche y Torrellano con la <strong>Terminal de Salidas ALC</strong> en ~30–35 min sin transbordos.</small>
          <a class="abono-card-link" href="https://elchesemueve.es/autobuses">Ver paradas R10 y R11 en Elche {ICONS["ext_link"]}</a>
        </div>
        <div class="abono-card is-blue">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["train"]}</span><span>2 · Tren C-1 a Alicante + Bus C-6 (24 h)</span></div>
          <small>Toma el <strong>Cercanías C-1</strong> en Elx Parc o Carrús hasta <strong>Alacant Terminal</strong> (~33 min, <strong>2,70 €</strong>) y sube en la misma puerta al autobús lanzadera <strong>C-6</strong> (salidas cada 20 min día y noche).</small>
        </div>
        <div class="abono-card">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["taxi"]}</span><span>3 · Tren a Torrellano (9 min) + Taxi</span></div>
          <small>El Cercanías C-1 tarda solo <strong>9 minutos</strong> desde Elx Parc hasta <strong>Torrellano</strong> (2,00 €), situada a 5 km de las pistas, o pide Radio Taxi Elche directo puerta a puerta (~15 min).</small>
          <a class="abono-card-link" href="tel:+34965427777">Radio Taxi Elche: 965 42 77 77</a>
        </div>
      </div>
    </section>"""

    albacete_guide = f"""<section class="panel" aria-label="Información AVE Albacete y Cuenca">
      <h2 class="section-title">{ICONS["hsr"]} Alta Velocidad directa al corredor de La Mancha</h2>
      <div class="abonos-grid" style="margin-top:0">
        <div class="abono-card is-blue">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["clock"]}</span><span>Albacete en ~52 min · Cuenca en ~1 h 25 m</span></div>
          <small>Los trenes <strong>AVE y Avlo</strong> que salen de <strong>Elche AV (Matola)</strong> conectan sin transbordo con Villena AV, <strong>Albacete-Los Llanos</strong> y <strong>Cuenca-Fernando Zóbel</strong>.</small>
        </div>
        <div class="abono-card is-emerald">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["bus"]}</span><span>Enlace urbano en Autobús Línea R4</span></div>
          <small>Calculamos en cada tren la hora recomendada de subida a la <strong>Línea R4</strong> en Centro/Parc y Carrús para llegar con +20 min al control de equipajes de Adif.</small>
        </div>
        <div class="abono-card">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["station"]}</span><span>Salida exclusiva desde Matola</span></div>
          <small>Recuerda que los trenes AVE y Avlo hacia Albacete y Cuenca operan en <strong>Elche AV (Adif 03410)</strong>, no en las estaciones subterráneas de Elx Parc ni Carrús.</small>
        </div>
      </div>
      {render_r4_guide_details()}
    </section>"""

    orihuela_guide = f"""<section class="panel" aria-label="Resumen conexión Elche - Orihuela">
      <h2 class="section-title">{ICONS["ticket"]} Cercanías C-1 + Media Distancia en una sola tabla</h2>
      <div class="abonos-grid" style="margin-top:0">
        <div class="abono-card">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["ticket"]}</span><span>Tarifa Cercanías C-1 (3 Zonas)</span></div>
          <small>Billete sencillo: <strong>2,70 €</strong> · Ida y regreso en el día: <strong>5,40 €</strong> · Bonotren 10 viajes: <strong>18,40 €</strong>. Tiempo de viaje: <strong>~28–31 minutos</strong> directos.</small>
        </div>
        <div class="abono-card is-emerald">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["train"]}</span><span>Doble opción: C-1 + Regionales MD</span></div>
          <small>Además del Cercanías C-1, paran en <strong>Orihuela - Miguel Hernández</strong> los trenes <strong>Regionales MD e Intercity</strong> del eje València–Alicante–Murcia–Cartagena.</small>
        </div>
        <div class="abono-card is-blue">
          <div class="abono-card-head"><span class="abono-card-ico">{ICONS["station"]}</span><span>Campus UMH e Intermodal Orihuela</span></div>
          <small>Llegada directa a la estación intermodal de Orihuela (conexión con autobuses Vega Baja, campus UMH Desamparados/Las Salesas y servicios AVE).</small>
        </div>
      </div>
    </section>"""

    specs = [
        (
            {
                "slug": "tren-elche-aeropuerto",
                "mode": "c1",
                "crumb": "Elche ↔ Aeropuerto Alicante-Elche",
                "title": "Cómo ir de Elche al Aeropuerto de Alicante (Tren y Bus R10/R11)",
                "desc": "Guía actualizada y horarios en vivo para ir de Elche al Aeropuerto de Alicante-Elche (ALC): autobús directo R10/R11, tren Cercanías C-1 a Torrellano o Alicante + C-6 y taxi.",
                "h1": "Cómo ir de Elche al Aeropuerto de Alicante-Elche",
                "subtitle": "Comparativa real en autobús directo (R10/R11), Cercanías C-1 + lanzadera C-6 y horarios de hoy",
                "kicker": "Combinación ferroviaria hoy · Elche → Torrellano / Alicante + C-6",
                "board_sub": "Salidas Cercanías C-1 desde Elx Parc hacia Torrellano (9 min) y Alacant Terminal (+ Bus C-6 24h)",
                "dep_btn": "Ir hacia Aeropuerto",
                "arr_btn": "Volver a Elche",
                "subfilters": [("all", "Todos los C-1"), ("torrellano", "Vía Torrellano (9 min)"), ("alicante", "Vía Alicante + Bus C-6")],
                "guide_html": aeropuerto_guide,
                "faqs": [
                    ("¿Tiene estación de tren operativa dentro del Aeropuerto de Alicante-Elche hoy?", "Todavía no. El ramal ferroviario de Cercanías hacia la terminal (Fase 1 de la Variante de Torrellano) se encuentra en tramitación y obras, por lo que actualmente la conexión directa desde Elche se realiza con las líneas de autobús R10 y R11 o combinando Cercanías C-1 con autobús/taxi."),
                    ("¿Cuál es la opción más directa en transporte público desde el centro de Elche al Aeropuerto?", "Las líneas periurbanas R10 y R11 enlazan directamente el casco urbano de Elche y Torrellano con la planta de Salidas del Aeropuerto de Alicante-Elche en unos 30–35 minutos sin necesidad de transbordo."),
                    ("¿Cómo ir en tren desde Elche al Aeropuerto si viajo de madrugada o con mucho equipaje?", "Toma el Cercanías C-1 desde Elx Parc o Elx Carrús hasta Alacant Terminal (~33 min, 2,70 €) y sube justo frente a la estación a la línea C-6 de Alicante, que funciona las 24 horas del día con salidas cada 20 minutos hacia el aeropuerto."),
                    ("¿Cómo llegar del Aeropuerto a la estación de AVE Elche AV (Matola)?", "En taxi oficial desde la terminal de llegadas tardas unos 18–20 minutos por la A-7/EL-20. En transporte público puedes tomar el bus R10/R11 hasta Elche y enlazar en el casco urbano o Carrús con la Línea R4 hasta Estación Elche AV."),
                ],
            },
            _build_aeropuerto_dataset(c1_data, days),
        ),
        (
            {
                "slug": "ave-elche-albacete-cuenca",
                "mode": "av",
                "crumb": "AVE Elche ↔ Albacete y Cuenca",
                "title": "AVE y Avlo Elche - Albacete y Cuenca | Horarios directos hoy",
                "desc": "Horarios oficiales de trenes AVE y Avlo directos desde Elche AV (Matola) a Albacete-Los Llanos (~52 min) y Cuenca-Fernando Zóbel (~1h 25m), paradas y enlace en Autobús R4.",
                "h1": "AVE y Avlo Elche a Albacete y Cuenca",
                "subtitle": "Salidas y regresos directos de Alta Velocidad desde Elche AV (Matola) con hora exacta de llegada",
                "kicker": "Alta Velocidad hoy · Elche AV → Albacete · Cuenca",
                "board_sub": "AVE y Avlo directos sin transbordo hacia Villena AV, Albacete-Los Llanos y Cuenca-Fernando Zóbel",
                "dep_btn": "Salidas desde Elche AV",
                "arr_btn": "Regresos a Elche AV",
                "subfilters": [("all", "Albacete y Cuenca"), ("albacete", "Parada en Albacete-Los Llanos"), ("cuenca", "Parada en Cuenca-Fernando Zóbel")],
                "guide_html": albacete_guide,
                "faqs": [
                    ("¿Cuánto tarda el AVE o Avlo directo de Elche a Albacete y a Cuenca?", "Desde la estación de Elche AV (Matola), los trenes directos de Alta Velocidad tardan entre 50 y 58 minutos hasta Albacete-Los Llanos y alrededor de 1 hora y 25 minutos hasta Cuenca-Fernando Zóbel."),
                    ("¿De qué estación de Elche salen los trenes AVE y Avlo hacia Albacete y Cuenca?", "Todos los trenes AVE y Avlo hacia Albacete y Cuenca salen exclusivamente de la estación Elche AV, situada en Matola. Puedes llegar desde el centro y Carrús mediante el Autobús Línea R4 o en taxi (12–15 min)."),
                    ("¿Todos los AVE de Elche a Madrid paran en Albacete y Cuenca?", "No todas las frecuencias efectúan ambas paradas; algunos servicios semidirectos pasan sin parada por una de ellas. En la tabla superior solo se muestran los trenes con parada comercial real en Albacete o Cuenca indicando la hora exacta de llegada."),
                    ("¿Cómo ver los trenes de vuelta desde Cuenca o Albacete hacia Elche?", "Pulsa el botón «Regresos a Elche AV» encima del listado horario para consultar la hora exacta de salida desde Cuenca-Fernando Zóbel y Albacete-Los Llanos y su llegada a Elche AV."),
                ],
            },
            _build_albacete_cuenca_dataset(av_data, days),
        ),
        (
            {
                "slug": "tren-elche-orihuela",
                "mode": "c1",
                "crumb": "Tren Elche ↔ Orihuela",
                "title": "Tren Elche - Orihuela | Horarios Cercanías C-1 y Media Distancia hoy",
                "desc": "Todos los horarios de tren directo entre Elche (Elx Parc y Elx Carrús) y Orihuela - Miguel Hernández hoy: Cercanías C-1 (2,70 €, ~29 min), Regional MD e Intercity.",
                "h1": "Tren directo Elche a Orihuela",
                "subtitle": "Horario unificado de Cercanías C-1, Regional Media Distancia e Intercity desde Elx Parc y Elx Carrús",
                "kicker": "Próximos trenes hoy · Elche → Orihuela - Miguel Hernández",
                "board_sub": "Cercanías C-1 (3 zonas · 2,70 €) + trenes Regionales MD e Intercity directos",
                "dep_btn": "Elche → Orihuela",
                "arr_btn": "Orihuela → Elche",
                "subfilters": [("all", "Todos (C-1 + MD)"), ("c1", "Solo Cercanías C-1 (2,70 €)"), ("md", "Media Distancia / Intercity")],
                "station_filters": [("all", "Elx Parc y Carrús"), ("elx-parc", "Saliendo de Elx Parc"), ("both", "Con parada en Elx Carrús")],
                "guide_html": orihuela_guide,
                "faqs": [
                    ("¿Cuánto tarda el tren directo de Elche a Orihuela - Miguel Hernández?", "En Cercanías Línea C-1 el trayecto dura unos 28–31 minutos desde Elx Parc (25–28 min desde Elx Carrús). En trenes Intercity y Regionales de Media Distancia sin paradas intermedias menores puede bajar a 20–24 minutos."),
                    ("¿Cuánto cuesta el billete de tren de Elche a Orihuela?", "En Cercanías C-1 el trayecto entre Elche (Zona 4) y Orihuela corresponde a un salto de 3 zonas: 2,70 € el billete sencillo, 5,40 € ida y regreso en el mismo día y 18,40 € el Bonotren de 10 viajes."),
                    ("¿Paran en Elx Carrús todos los trenes hacia Orihuela?", "Todos los trenes de Cercanías C-1 y los Regionales de Media Distancia paran tanto en Elx Parc como en Elx Carrús. Únicamente los trenes Intercity efectúan parada exclusiva en Elx Parc."),
                    ("¿Puedo usar esta ruta para ir al campus de la UMH en Orihuela o enlazar con otros trenes?", "Sí. La estación intermodal Orihuela - Miguel Hernández conecta con los autobuses urbanos hacia los campus de Desamparados y Las Salesas (UMH), el centro histórico de Orihuela y servicios ferroviarios hacia Murcia y la Vega Baja."),
                ],
            },
            _build_orihuela_dataset(c1_data, av_data, days),
        ),
    ]

    built = []
    for spec, ds in specs:
        slug = spec["slug"]
        _write_atomic(out_dir / "data" / f"seo_{slug}.json", json.dumps(ds, ensure_ascii=False, separators=(",", ":")) + "\n")
        html_doc = _render_landing_doc(spec, ds, build_ver, inline_head_boot, updated_iso)
        _write_atomic(out_dir / slug / "index.html", html_doc)
        built.append(slug)
    return built
