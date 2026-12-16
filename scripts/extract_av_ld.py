#!/usr/bin/env python3
"""Extractor GTFS de Alta Velocidad, Larga y Media Distancia para Elche."""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import urllib.request
import zipfile

AV_LD_URL = "https://ssl.renfe.com/gtransit/Fichero_AV_LD/google_transit.zip"
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")

ELCHE_STATIONS = {
    "03410": "elche-av",
    "62103": "elx-parc",
    "62102": "elx-carrus",
}

WEEKDAY_COLS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def clean_row(row: dict) -> dict[str, str]:
    return {(k or "").strip(): (v or "").strip() for k, v in row.items()}


def parse_gtfs_date(s: str) -> date:
    return date(int(s[0:4]), int(s[4:6]), int(s[6:8]))


def parse_gtfs_time(raw: str) -> tuple[str, int, bool]:
    parts = (raw or "00:00:00").strip().split(":")
    h = int(parts[0]) if len(parts) > 0 and parts[0].isdigit() else 0
    m = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
    return f"{h % 24:02d}:{m:02d}", h * 60 + m, h >= 24


def build_active_services(zf: zipfile.ZipFile, d_from: date, d_to: date) -> dict[str, set[str]]:
    names = set(zf.namelist())
    active: dict[str, set[str]] = {}

    if "calendar.txt" in names:
        with zf.open("calendar.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                r = clean_row(raw)
                sid = r.get("service_id", "")
                if not sid or len(r.get("start_date", "")) != 8 or len(r.get("end_date", "")) != 8:
                    continue
                start = max(parse_gtfs_date(r["start_date"]), d_from)
                end = min(parse_gtfs_date(r["end_date"]), d_to)
                if start > end:
                    continue
                allowed_wd = {idx for idx, col in enumerate(WEEKDAY_COLS) if r.get(col) == "1"}
                if not allowed_wd:
                    continue
                cur = start
                dates_set = active.setdefault(sid, set())
                while cur <= end:
                    if cur.weekday() in allowed_wd:
                        dates_set.add(cur.isoformat())
                    cur += timedelta(days=1)

    if "calendar_dates.txt" in names:
        with zf.open("calendar_dates.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                r = clean_row(raw)
                sid = r.get("service_id", "")
                d_str = r.get("date", "")
                exc = r.get("exception_type", "")
                if not sid or len(d_str) != 8:
                    continue
                d_obj = parse_gtfs_date(d_str)
                if d_obj < d_from or d_obj > d_to:
                    continue
                iso = d_obj.isoformat()
                if exc == "1":
                    active.setdefault(sid, set()).add(iso)
                elif exc == "2" and sid in active:
                    active[sid].discard(iso)

    return {sid: ds for sid, ds in active.items() if ds}


def extract(zip_path: Path, out_path: Path, horizon_days: int) -> None:
    now_madrid = datetime.now(TZ)
    d_from = now_madrid.date()
    d_to = d_from + timedelta(days=horizon_days - 1)

    with zipfile.ZipFile(zip_path) as zf:
        service_dates = build_active_services(zf, d_from, d_to)

        stops_meta: dict[str, dict] = {}
        with zf.open("stops.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                r = clean_row(raw)
                sid = r.get("stop_id", "")
                if not sid:
                    continue
                lat = float(r["stop_lat"]) if r.get("stop_lat") else None
                lon = float(r["stop_lon"]) if r.get("stop_lon") else None
                stops_meta[sid] = {"name": r.get("stop_name", sid), "lat": lat, "lon": lon}

        routes: dict[str, dict[str, str]] = {}
        with zf.open("routes.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                r = clean_row(raw)
                if r.get("route_id"):
                    routes[r["route_id"]] = r

        trips: dict[str, dict[str, str]] = {}
        with zf.open("trips.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                r = clean_row(raw)
                tid = r.get("trip_id", "")
                svid = r.get("service_id", "")
                if tid and svid in service_dates:
                    trips[tid] = r

        # Pasada 1: detectar trip_id activos que paran en alguna estacion de Elche
        candidate_trips: set[str] = set()
        with zf.open("stop_times.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                tid = (raw.get("trip_id") or "").strip()
                sid = (raw.get("stop_id") or "").strip()
                if sid in ELCHE_STATIONS and tid in trips:
                    candidate_trips.add(tid)

        # Pasada 2: cargar secuencia completa solo de los trips candidatos
        trip_stops: dict[str, list[tuple[int, str, str, str]]] = {}
        with zf.open("stop_times.txt") as f:
            for raw in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")):
                tid = (raw.get("trip_id") or "").strip()
                if tid not in candidate_trips:
                    continue
                seq = int((raw.get("stop_sequence") or "0").strip() or 0)
                sid = (raw.get("stop_id") or "").strip()
                arr = (raw.get("arrival_time") or "").strip()
                dep = (raw.get("departure_time") or "").strip()
                trip_stops.setdefault(tid, []).append((seq, sid, arr, dep))

    # Construir trenes por estacion y fecha deduplicando ramas del mismo tren comercial
    per_station_day: dict[str, dict[str, dict[tuple, dict]]] = {
        slug: {} for slug in ELCHE_STATIONS.values()
    }
    used_stop_ids: set[str] = set()
    all_active_dates: set[str] = set()

    for tid, seq_list in trip_stops.items():
        seq_list.sort(key=lambda x: x[0])
        if len(seq_list) < 2:
            continue

        tr = trips[tid]
        rt = routes.get(tr.get("route_id", ""), {})
        product = rt.get("route_short_name", "") or "LD"
        train_no = tr.get("trip_short_name", "")
        dates = service_dates.get(tr["service_id"], set())
        if not dates:
            continue

        orig_sid = seq_list[0][1]
        dest_sid = seq_list[-1][1]
        orig_dep_hm, orig_dep_min, _ = parse_gtfs_time(seq_list[0][3] or seq_list[0][2])
        dest_arr_hm, dest_arr_min, dest_nd = parse_gtfs_time(seq_list[-1][2] or seq_list[-1][3])

        path = []
        for idx, (_, sid, arr_r, dep_r) in enumerate(seq_list):
            t_raw = arr_r if idx == len(seq_list) - 1 else (dep_r or arr_r)
            hm, _, _ = parse_gtfs_time(t_raw)
            path.append([sid, hm])
            used_stop_ids.add(sid)

        for idx, (_, sid, arr_r, dep_r) in enumerate(seq_list):
            st_slug = ELCHE_STATIONS.get(sid)
            if not st_slug:
                continue

            arr_hm, arr_min, _ = parse_gtfs_time(arr_r or dep_r)
            dep_hm, dep_min, dep_nd = parse_gtfs_time(dep_r or arr_r)
            is_origin = idx == 0
            is_terminal = idx == len(seq_list) - 1
            sort_min = arr_min if is_terminal else dep_min

            entry = {
                "num": train_no,
                "prod": product,
                "arr": arr_hm,
                "dep": dep_hm,
                "sort_min": sort_min,
                "orig_id": orig_sid,
                "orig_dep": orig_dep_hm,
                "dest_id": dest_sid,
                "dest_arr": dest_arr_hm,
                "dur_from_orig": max(0, arr_min - orig_dep_min) if not is_origin else 0,
                "dur_to_dest": max(0, dest_arr_min - dep_min) if not is_terminal else 0,
                "is_orig": is_origin,
                "is_term": is_terminal,
                "next_day": bool(dep_nd or dest_nd),
                "elche_idx": idx,
                "path": path,
            }

            dedup_key = (
                product.upper(),
                train_no or tid,
                arr_hm if is_terminal else dep_hm,
            )

            st_days = per_station_day[st_slug]
            for d_iso in dates:
                all_active_dates.add(d_iso)
                day_bucket = st_days.setdefault(d_iso, {})
                existing = day_bucket.get(dedup_key)
                if not existing:
                    day_bucket[dedup_key] = dict(entry)
                else:
                    # Fusionar ramas alternativas y conservar el recorrido mas completo
                    alt_orig = set(existing.get("alt_orig", [existing["orig_id"]])) | {orig_sid}
                    alt_dest = set(existing.get("alt_dest", [existing["dest_id"]])) | {dest_sid}
                    if len(path) > len(existing["path"]):
                        merged = dict(entry)
                    else:
                        merged = existing
                    if len(alt_orig) > 1:
                        merged["alt_orig"] = sorted(alt_orig)
                    if len(alt_dest) > 1:
                        merged["alt_dest"] = sorted(alt_dest)
                    day_bucket[dedup_key] = merged

    if not per_station_day["elche-av"]:
        raise RuntimeError("Validacion fallida: no se extrajeron trenes para Elche AV (03410).")

    # Comprimir por patrones identicos igual que en Cercanias
    stations_out: dict[str, dict] = {}
    cur_day = d_from
    iso_range = []
    while cur_day <= d_to:
        iso_range.append(cur_day.isoformat())
        cur_day += timedelta(days=1)

    for st_slug, st_days in per_station_day.items():
        patterns: dict[str, list[dict]] = {}
        sig_to_pid: dict[str, str] = {}
        by_date: dict[str, str] = {}

        for d_iso in iso_range:
            trains_list = sorted(
                st_days.get(d_iso, {}).values(),
                key=lambda x: (x["sort_min"], x["prod"], x["num"]),
            )
            if not trains_list:
                continue
            sig = json.dumps(trains_list, ensure_ascii=False, separators=(",", ":"))
            pid = sig_to_pid.get(sig)
            if not pid:
                pid = f"P{len(patterns) + 1}"
                sig_to_pid[sig] = pid
                patterns[pid] = trains_list
            by_date[d_iso] = pid

        stations_out[st_slug] = {"patterns": patterns, "by_date": by_date}

    payload = {
        "meta": {
            "generated_at": now_madrid.isoformat(timespec="seconds"),
            "valid_from": min(all_active_dates) if all_active_dates else d_from.isoformat(),
            "valid_to": max(all_active_dates) if all_active_dates else d_to.isoformat(),
            "elche_stations": {
                "elche-av": {"id": "03410", "name": "Elche AV (Matola)"},
                "elx-parc": {"id": "62103", "name": "Elx Parc"},
                "elx-carrus": {"id": "62102", "name": "Elx Carrús"},
            },
            "all_stops": {sid: stops_meta[sid] for sid in sorted(used_stop_ids) if sid in stops_meta},
        },
        "stations": stations_out,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = out_path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp_path, out_path)
    print(f"OK: {out_path} generado ({out_path.stat().st_size / 1024:.1f} KB)")



def download_zip(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".zip.tmp")
    req = urllib.request.Request(url, headers={"User-Agent": "RenfeElcheBot/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp, open(tmp, "wb") as out:
            out.write(resp.read())
        if not zipfile.is_zipfile(tmp):
            raise RuntimeError("El archivo descargado no es un ZIP valido")
        os.replace(tmp, dest)
        print(f"OK: GTFS AV/LD descargado ({dest.stat().st_size / 1024:.1f} KB)")
    except Exception as exc:
        if tmp.exists():
            tmp.unlink(missing_ok=True)
        if dest.exists():
            print(f"AVISO: Fallo descarga AV/LD ({exc}); usando copia local {dest}")
        else:
            raise


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--days", default=90, type=int)
    ap.add_argument("--download", action="store_true")
    args = ap.parse_args()
    if args.download:
        download_zip(AV_LD_URL, args.zip)
    extract(args.zip, args.out, args.days)


if __name__ == "__main__":
    main()
