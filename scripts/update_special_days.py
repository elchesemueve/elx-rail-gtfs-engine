#!/usr/bin/env python3
"""Detecta festivos, recortes de frecuencia y adelantos de ultimo tren en los proximos 40 dias."""
from __future__ import annotations

import json
import os
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
C1_JSON = Path("/srv/renfe/data/horarios_c1.json")
AV_JSON = Path("/srv/renfe/data/horarios_av_ld.json")
DATA_OUT = Path("/srv/renfe/data/special_days.json")
PUBLIC_OUT = Path("/srv/renfe/public/data/special_days.json")

DOW_NAMES = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
MONTH_NAMES = ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

KNOWN_DATES = {
    "01-01": ("Año Nuevo", "festivo", "Posible inicio tardío de servicio matinal"),
    "01-06": ("Día de Reyes", "festivo", "Cuadro festivo en Cercanías C-1"),
    "03-19": ("San José", "festivo", "Festivo autonómico C. Valenciana y Murcia"),
    "05-01": ("Fiesta del Trabajo", "festivo", "Cuadro festivo nacional"),
    "08-15": ("Asunción · Misteri d'Elx", "festivo", "Festivo nacional y fiestas patronales de Elche"),
    "10-09": ("Día de la Comunitat Valenciana", "local", "Festivo autonómico en Elche y Alicante"),
    "10-12": ("Fiesta Nacional de España", "festivo", "Cuadro festivo nacional"),
    "11-01": ("Todos los Santos", "festivo", "Cuadro festivo nacional"),
    "12-06": ("Día de la Constitución", "puente", "Puente de Diciembre · Cuadro festivo"),
    "12-08": ("Inmaculada Concepción", "puente", "Puente de Diciembre · Festivo nacional"),
    "12-24": ("Nochebuena", "navidad", "Renfe adelanta la finalización nocturna (~21:00 h)"),
    "12-25": ("Día de Navidad", "navidad", "Frecuencia reducida e inicio matinal más tardío"),
    "12-29": ("Venida de la Virgen (Elche)", "local", "Festivo local oficial en Elche"),
    "12-31": ("Nochevieja", "navidad", "Renfe adelanta la finalización nocturna (~21:00 h)"),
}


def _parse_hm(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def _fmt_date_short(d: date) -> str:
    return f"{DOW_NAMES[d.weekday()]} {d.day} {MONTH_NAMES[d.month]}"


def _route_trains(c1: dict, rkey: str, d_iso: str) -> list[dict] | None:
    r = c1.get("routes", {}).get(rkey, {})
    pid = (r.get("by_date") or {}).get(d_iso)
    if not pid:
        return None
    return (r.get("patterns") or {}).get(pid, [])


def _compute_weekday_baseline(c1: dict) -> dict:
    r_out = c1.get("routes", {}).get("elx-parc_alicante", {})
    by_date = r_out.get("by_date") or {}
    pid_counts: Counter[str] = Counter()
    sample_date_for_pid: dict[str, str] = {}

    for d_iso, pid in sorted(by_date.items()):
        d_obj = date.fromisoformat(d_iso)
        if d_obj.weekday() <= 3 and d_iso[5:] not in KNOWN_DATES:
            pid_counts[pid] += 1
            sample_date_for_pid.setdefault(pid, d_iso)

    if not pid_counts:
        for d_iso, pid in sorted(by_date.items()):
            pid_counts[pid] += 1
            sample_date_for_pid.setdefault(pid, d_iso)

    best_pid = pid_counts.most_common(1)[0][0]
    ref_iso = sample_date_for_pid[best_pid]

    out_alc = _route_trains(c1, "elx-parc_alicante", ref_iso) or []
    ret_alc = _route_trains(c1, "alicante_elx-parc", ref_iso) or []
    ret_mur = _route_trains(c1, "murcia_elx-parc", ref_iso) or []

    return {
        "ref_date": ref_iso,
        "c1_alc_count": len(out_alc),
        "first_dep": out_alc[0]["dep"] if out_alc else "06:00",
        "last_ret_alc": ret_alc[-1]["dep"] if ret_alc else "22:25",
        "last_ret_mur": ret_mur[-1]["dep"] if ret_mur else "21:55",
    }


def _write_atomic(path: Path, data: dict, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    os.chmod(path, mode)


def main() -> None:
    now = datetime.now(TZ)
    today = now.date()
    c1 = json.loads(C1_JSON.read_text(encoding="utf-8"))
    av = json.loads(AV_JSON.read_text(encoding="utf-8"))

    base = _compute_weekday_baseline(c1)
    base_cnt = max(1, base["c1_alc_count"])
    base_ret_alc_m = _parse_hm(base["last_ret_alc"])
    base_first_m = _parse_hm(base["first_dep"])

    av_dates = set((av.get("stations", {}).get("elche-av", {}).get("by_date") or {}).keys())
    c1_dates = set((c1.get("routes", {}).get("elx-parc_alicante", {}).get("by_date") or {}).keys())
    max_gtfs_iso = max(c1_dates) if c1_dates else today.isoformat()

    special_items: list[dict] = []

    for offset in range(0, 41):
        d = today + timedelta(days=offset)
        d_iso = d.isoformat()
        md = d_iso[5:]
        is_weekday = d.weekday() < 5
        known = KNOWN_DATES.get(md)

        out_alc = _route_trains(c1, "elx-parc_alicante", d_iso)
        ret_alc = _route_trains(c1, "alicante_elx-parc", d_iso)
        ret_mur = _route_trains(c1, "murcia_elx-parc", d_iso)
        in_gtfs = out_alc is not None

        cnt = len(out_alc) if out_alc is not None else None
        delta_trains = (cnt - base_cnt) if cnt is not None else None
        first_dep = out_alc[0]["dep"] if out_alc else None
        last_ret_alc = ret_alc[-1]["dep"] if ret_alc else None
        last_ret_mur = ret_mur[-1]["dep"] if ret_mur else None

        early_cut_min = (base_ret_alc_m - _parse_hm(last_ret_alc)) if last_ret_alc else 0
        late_start_min = (_parse_hm(first_dep) - base_first_m) if first_dep else 0

        # Detectar recorte automatico en laborable aunque no este en KNOWN_DATES
        auto_anomaly = (
            is_weekday
            and in_gtfs
            and (
                (delta_trains is not None and delta_trains <= -max(3, int(base_cnt * 0.15)))
                or early_cut_min >= 25
                or late_start_min >= 30
            )
        )

        if not known and not auto_anomaly:
            continue

        name = known[0] if known else "Horario especial detectado en GTFS"
        tag = known[1] if known else "especial"
        default_note = known[2] if known else "Ajuste de frecuencias respecto a un laborable habitual"

        badges: list[str] = []
        severity = "info"
        if not in_gtfs:
            note = f"{default_note} · Pendiente de publicación GTFS definitiva"
            badges.append("Pendiente cuadro Renfe")
        else:
            if delta_trains is not None and delta_trains < 0:
                badges.append(f"{delta_trains} trenes vs laborable")
                severity = "warn"
            elif is_weekday and delta_trains == 0 and md not in ("12-24", "12-31"):
                badges.append("Frecuencia habitual mantenida")

            if early_cut_min >= 20 and last_ret_alc:
                badges.append(f"Últ. vuelta Alicante {last_ret_alc}")
                severity = "warn"
            elif md in ("12-24", "12-31") and early_cut_min < 20:
                badges.append("Vigilar cierre nocturno (~21:00)")
                severity = "warn"

            if late_start_min >= 25 and first_dep:
                badges.append(f"1ª salida {first_dep}")
                severity = "warn"

            note = default_note

        special_items.append({
            "date": d_iso,
            "days_away": offset,
            "date_label": _fmt_date_short(d),
            "name": name,
            "tag": tag,
            "severity": severity,
            "in_gtfs": in_gtfs,
            "c1_count": cnt,
            "delta_trains": delta_trains,
            "first_dep": first_dep or "--:--",
            "last_ret_alc": last_ret_alc or "--:--",
            "last_ret_mur": last_ret_mur or "--:--",
            "badges": badges,
            "note": note,
            "av_in_gtfs": d_iso in av_dates,
        })

    # Seleccionar aviso activo prioritario (si hay un dia especial hoy o en los proximos 8 dias)
    upcoming_soon = [x for x in special_items if 0 <= x["days_away"] <= 8]
    headline = upcoming_soon[0] if upcoming_soon else (special_items[0] if special_items else None)

    payload = {
        "updated_at": now.isoformat(timespec="seconds"),
        "today": today.isoformat(),
        "max_gtfs_date": max_gtfs_iso,
        "baseline_weekday": base,
        "headline": headline,
        "items": special_items[:10],
    }

    _write_atomic(DATA_OUT, payload, 0o640)
    _write_atomic(PUBLIC_OUT, payload, 0o644)
    h_txt = f"{headline['date_label']} ({headline['name']})" if headline else "ninguno cercano"
    print(f"OK special_days.json | Base laborable={base_cnt} trenes | Hitos={len(payload['items'])} | Destacado={h_txt}")


if __name__ == "__main__":
    main()
