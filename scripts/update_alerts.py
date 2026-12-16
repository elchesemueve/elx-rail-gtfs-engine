#!/usr/bin/env python3
"""Monitor ligero de avisos Renfe/Adif para Elche + gestor CLI de avisos manuales."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
GTFSRT_ALERTS_URL = "https://gtfsrt.renfe.com/alerts.json"
RENFE_AVISOS_WEB = "https://www.renfe.com/es/es/grupo-renfe/comunicacion/renfe-al-dia/avisos"

MANUAL_FILE = Path("/srv/renfe/data/manual_alerts.json")
AUTO_CACHE_FILE = Path("/srv/renfe/data/auto_alerts_cache.json")
DEFAULT_OUT = Path("/srv/renfe/public/data/alerts.json")

ELCHE_STOPS = {"03410", "62103", "62102"}
C1_STOPS = {
    "60911", "62109", "62104", "62103", "62102", "62105",
    "62106", "62107", "62108", "61201", "61200", "62101",
}
MINOR_FACILITY_RE = re.compile(r"\b(ascensor|ascensores|escalera mec[aá]nica| torno|tornos)\b", re.I)


def _norm(s: str) -> str:
    return (s or "").strip()


def _pick_es_text(field: dict | None) -> str:
    if not isinstance(field, dict):
        return ""
    trs = field.get("translation") or []
    for item in trs:
        if (item.get("language") or "").lower().startswith("es") and item.get("text"):
            return _norm(item["text"])
    for item in trs:
        if item.get("text"):
            return _norm(item["text"])
    return ""


def _classify_gtfs_alert(ent: dict, now_ts: int) -> dict | None:
    alert = ent.get("alert") or {}
    periods = alert.get("activePeriod") or []
    for p in periods:
        st = int(p["start"]) if p.get("start") else 0
        en = int(p["end"]) if p.get("end") else 0
        if st and st > now_ts + 43200:
            return None
        if en and en < now_ts:
            return None

    header = _pick_es_text(alert.get("headerText"))
    desc = _pick_es_text(alert.get("descriptionText"))
    full_text = f"{header}. {desc}".strip(". ").strip()
    if not full_text:
        return None
    low = full_text.lower()

    informed = alert.get("informedEntity") or []
    route_ids = {str(x.get("routeId") or "").strip() for x in informed if x.get("routeId")}
    stop_ids = {str(x.get("stopId") or "").strip() for x in informed if x.get("stopId")}

    # Descartar de inmediato rutas de otros nucleos de Cercanias (10T Madrid, 51T BCN, etc.)
    if route_ids and all(
        re.match(r"^\d{2}T", rid) and not rid.startswith("41T")
        for rid in route_ids
    ):
        return None

    # Evitar ruido de ascensores fuera de las 3 estaciones de Elche
    if MINOR_FACILITY_RE.search(low) and not (stop_ids & ELCHE_STOPS) and not any(
        w in low for w in ("elche", "elx")
    ):
        return None

    is_c1 = False
    is_av = False

    if any(rid.startswith("41T") and ("C1" in rid.upper() or not re.search(r"C[23]$", rid.upper())) for rid in route_ids):
        if any("C1" in rid.upper() for rid in route_ids) or (stop_ids & C1_STOPS) or any(
            w in low for w in ("c-1", "c1", "elche", "elx", "alicant", "alacant", "orihuela", "callosa", "crevillent", "torrellano")
        ):
            is_c1 = True

    if stop_ids & C1_STOPS:
        is_c1 = True
    if "03410" in stop_ids:
        is_av = True

    if not route_ids and not stop_ids:
        if any(w in low for w in ("#murciaalicante", "elx-parc", "elx-carrús", "elx carrús", "torrellano", "crevillent", "callosa de segura")):
            is_c1 = True
        if re.search(r"\b(ave|avlo|avant|intercity|alta velocidad|larga distancia|media distancia|adif)\b", low) and re.search(
            r"\b(elche|elx|alicante|alacant|murcia|cartagena|orihuela)\b", low
        ):
            is_av = True

    if re.search(r"\b(elche\s*av|matola)\b", low):
        is_av = True

    if not is_c1 and not is_av:
        return None

    scope = "all" if (is_c1 and is_av) else ("c1" if is_c1 else "av")
    clean_txt = re.sub(r"\s+", " ", full_text)
    level = "warn" if re.search(r"(suspendid|interrumpid|cort[ae]|retraso|huelga|suprimid|aver[ií]a|incidencia)", low) else "info"

    return {
        "id": str(ent.get("id") or hashlib.sha1(clean_txt.encode("utf-8")).hexdigest()[:10]),
        "source": "Renfe / Adif",
        "scope": scope,
        "level": level,
        "text": clean_txt[:360] + ("…" if len(clean_txt) > 360 else ""),
    }


def fetch_auto_alerts() -> list[dict]:
    now_ts = int(time.time())
    found: dict[str, dict] = {}

    try:
        req = urllib.request.Request(GTFSRT_ALERTS_URL, headers={"User-Agent": "RenfeElcheAlerts/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        for ent in data.get("entity") or []:
            parsed = _classify_gtfs_alert(ent, now_ts)
            if parsed:
                sig = hashlib.sha1(parsed["text"].lower().encode("utf-8")).hexdigest()[:12]
                found[sig] = parsed

        # Sondeo secundario ligero de avisos generales LD/AVE en Renfe al dia
        try:
            req_w = urllib.request.Request(RENFE_AVISOS_WEB, headers={"User-Agent": "RenfeElcheAlerts/1.0"})
            with urllib.request.urlopen(req_w, timeout=10) as rw:
                raw_html = rw.read().decode("utf-8", errors="replace")
            for m in re.finditer(r"<p[^>]*>(.*?)</p>", raw_html, re.S | re.I):
                txt = html.unescape(re.sub(r"<[^>]+>", " ", m.group(1)))
                txt = re.sub(r"\s+", " ", txt).strip()
                low = txt.lower()
                if len(txt) < 40 or len(txt) > 500:
                    continue
                if re.search(r"\b(elche|elx)\b", low) or (
                    re.search(r"\b(ave|avlo|avant|intercity|adif|alta velocidad)\b", low)
                    and re.search(r"\b(alicante|alacant|murcia|cartagena)\b", low)
                    and re.search(r"\b(incidencia|retraso|suspendid|interrumpid|obras|huelga|modific)\b", low)
                ):
                    sig = hashlib.sha1(low.encode("utf-8")).hexdigest()[:12]
                    if sig not in found:
                        found[sig] = {
                            "id": f"WEB_{sig[:8]}",
                            "source": "Renfe / Adif",
                            "scope": "av",
                            "level": "warn",
                            "text": txt[:360],
                        }
        except Exception:
            pass

        AUTO_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        AUTO_CACHE_FILE.write_text(
            json.dumps({"ts": now_ts, "alerts": list(found.values())}, ensure_ascii=False),
            encoding="utf-8",
        )
        os.chmod(AUTO_CACHE_FILE, 0o640)
        return list(found.values())
    except Exception:
        if AUTO_CACHE_FILE.exists():
            try:
                cached = json.loads(AUTO_CACHE_FILE.read_text(encoding="utf-8"))
                if now_ts - int(cached.get("ts", 0)) <= 3600:
                    return cached.get("alerts", [])
            except Exception:
                pass
        return []


def load_manual_alerts() -> list[dict]:
    if not MANUAL_FILE.exists():
        return []
    now_iso = datetime.now(TZ).isoformat(timespec="seconds")
    try:
        items = json.loads(MANUAL_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []
    active = [a for a in items if not a.get("expires_at") or a["expires_at"] > now_iso]
    if len(active) != len(items):
        save_manual_alerts(active)
    return active


def save_manual_alerts(items: list[dict]) -> None:
    MANUAL_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = MANUAL_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, MANUAL_FILE)
    os.chmod(MANUAL_FILE, 0o640)


def publish(out_path: Path, skip_remote: bool = False) -> dict:
    manual = load_manual_alerts()
    if skip_remote and AUTO_CACHE_FILE.exists():
        try:
            auto = json.loads(AUTO_CACHE_FILE.read_text(encoding="utf-8")).get("alerts", [])
        except Exception:
            auto = []
    else:
        auto = fetch_auto_alerts()

    merged = manual + auto
    payload = {
        "updated_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "alerts": merged[:6],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, out_path)
    os.chmod(out_path, 0o644)
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description="Monitor de avisos Renfe/Adif y avisos manuales")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    sub = ap.add_subparsers(dest="cmd")

    p_add = sub.add_parser("poner", help="Publicar un aviso manual inmediato")
    p_add.add_argument("texto", help="Mensaje visible en la web")
    p_add.add_argument("--ambito", choices=["all", "c1", "av"], default="all", help="Donde mostrarlo (all, c1, av)")
    p_add.add_argument("--nivel", choices=["warn", "info"], default="warn", help="Estilo visual (warn o info)")
    p_add.add_argument("--horas", type=float, default=12.0, help="Horas hasta caducar automaticamente (0 = sin caducidad)")

    p_del = sub.add_parser("borrar", help="Borrar un aviso manual por ID")
    p_del.add_argument("id", help="ID del aviso manual (ej. M1)")

    sub.add_parser("limpiar", help="Eliminar todos los avisos manuales")
    sub.add_parser("listar", help="Listar avisos manuales y automaticos activos")

    args = ap.parse_args()

    if args.cmd == "poner":
        items = load_manual_alerts()
        now = datetime.now(TZ)
        exp = (now + timedelta(hours=args.horas)).isoformat(timespec="seconds") if args.horas > 0 else ""
        new_id = f"M{int(time.time()) % 100000}"
        items.insert(0, {
            "id": new_id,
            "source": "Aviso Elche Se Mueve",
            "scope": args.ambito,
            "level": args.nivel,
            "text": args.texto.strip(),
            "expires_at": exp,
        })
        save_manual_alerts(items)
        res = publish(args.out, skip_remote=True)
        print(f"OK: Aviso manual [{new_id}] publicado (ambito={args.ambito}, expira={exp or 'manual'}). Total activos: {len(res['alerts'])}")
        return

    if args.cmd == "borrar":
        items = [x for x in load_manual_alerts() if x.get("id") != args.id]
        save_manual_alerts(items)
        res = publish(args.out, skip_remote=True)
        print(f"OK: Aviso [{args.id}] eliminado. Total activos: {len(res['alerts'])}")
        return

    if args.cmd == "limpiar":
        save_manual_alerts([])
        res = publish(args.out, skip_remote=True)
        print(f"OK: Avisos manuales limpiados. Alertas automaticas activas: {len(res['alerts'])}")
        return

    if args.cmd == "listar":
        res = publish(args.out, skip_remote=False)
        print(f"=== AVISOS ACTIVOS ({res['updated_at']}) : {len(res['alerts'])} ===")
        for a in res["alerts"]:
            exp_s = f" | expira {a['expires_at']}" if a.get("expires_at") else ""
            print(f"  [{a['id']}] ({a['scope'].upper()} / {a['level']}) {a['source']}{exp_s}: {a['text']}")
        if not res["alerts"]:
            print("  Sin incidencias activas en C-1 ni Alta Velocidad/MD.")
        return

    res = publish(args.out, skip_remote=False)
    print(f"OK: {args.out} actualizado ({len(res['alerts'])} avisos activos)")


if __name__ == "__main__":
    main()
