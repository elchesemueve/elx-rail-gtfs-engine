#!/usr/bin/env python3
import argparse
import csv
import hashlib
import io
import json
import os
import sys
import urllib.request
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ_MADRID = ZoneInfo("Europe/Madrid")
GTFS_URL = "https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip"

STATIONS = {
    "62103": {"slug": "elx-parc", "name": "Elx Parc"},
    "62102": {"slug": "elx-carrus", "name": "Elx Carrús"},
    "60911": {"slug": "alicante", "name": "Alacant Terminal"},
    "61200": {"slug": "murcia", "name": "Murcia del Carmen"},
}

PAIRS = [
    ("elx-parc_alicante", "62103", "60911"),
    ("elx-carrus_alicante", "62102", "60911"),
    ("alicante_elx-parc", "60911", "62103"),
    ("alicante_elx-carrus", "60911", "62102"),
    ("elx-parc_murcia", "62103", "61200"),
    ("elx-carrus_murcia", "62102", "61200"),
    ("murcia_elx-parc", "61200", "62103"),
    ("murcia_elx-carrus", "61200", "62102"),
]

TARGET_STOP_IDS = set(STATIONS.keys())
WEEKDAY_COLS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def parse_gtfs_time(raw: str) -> tuple[int, str, bool]:
    parts = raw.strip().split(":")
    h, m = int(parts[0]), int(parts[1])
    total_min = h * 60 + m
    next_day = h >= 24
    display = f"{h % 24:02d}:{m:02d}"
    return total_min, display, next_day


def parse_ymd(raw: str) -> date:
    return date(int(raw[0:4]), int(raw[4:6]), int(raw[6:8]))


def open_csv_in_zip(zf: zipfile.ZipFile, filename: str):
    names = {Path(n).name: n for n in zf.namelist()}
    if filename not in names:
        return None
    raw = zf.open(names[filename])
    return io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")


def download_gtfs(dest: Path) -> None:
    tmp = dest.with_suffix(".zip.tmp")
    req = urllib.request.Request(GTFS_URL, headers={"User-Agent": "ElcheSeMueve-GTFS/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as out:
        while chunk := resp.read(1024 * 256):
            out.write(chunk)
    if not zipfile.is_zipfile(tmp):
        tmp.unlink(missing_ok=True)
        raise RuntimeError("El archivo descargado no es un ZIP válido.")
    os.replace(tmp, dest)


def extract(zip_path: Path, out_path: Path) -> dict:
    with zipfile.ZipFile(zip_path, "r") as zf:
        # 1. Rutas C-1 del núcleo 41 (Murcia/Alicante)
        c1_route_ids = set()
        with open_csv_in_zip(zf, "routes.txt") as f:
            for row in csv.DictReader(f):
                clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                rid = clean.get("route_id", "")
                short = clean.get("route_short_name", "").upper()
                if rid.startswith("41T") and short == "C1":
                    c1_route_ids.add(rid)

        if not c1_route_ids:
            raise RuntimeError("No se encontraron rutas C1 (núcleo 41) en routes.txt")

        # 2. Viajes (trips) de la C-1
        trip_to_service = {}
        with open_csv_in_zip(zf, "trips.txt") as f:
            for row in csv.DictReader(f):
                clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                if clean.get("route_id") in c1_route_ids:
                    trip_to_service[clean["trip_id"]] = clean["service_id"]

        if not trip_to_service:
            raise RuntimeError("No se encontraron viajes para la C-1 en trips.txt")

        used_services = set(trip_to_service.values())

        # 3. Calendarios activos por fecha (calendar.txt + soporte opcional calendar_dates.txt)
        service_dates: dict[str, set[str]] = defaultdict(set)
        cal_stream = open_csv_in_zip(zf, "calendar.txt")
        if cal_stream is not None:
            with cal_stream as f:
                for row in csv.DictReader(f):
                    clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                    sid = clean.get("service_id", "")
                    if sid not in used_services:
                        continue
                    d_cur = parse_ymd(clean["start_date"])
                    d_end = parse_ymd(clean["end_date"])
                    active_wd = {i for i, col in enumerate(WEEKDAY_COLS) if clean.get(col) == "1"}
                    while d_cur <= d_end:
                        if d_cur.weekday() in active_wd:
                            service_dates[sid].add(d_cur.isoformat())
                        d_cur += timedelta(days=1)

        cal_dates_stream = open_csv_in_zip(zf, "calendar_dates.txt")
        if cal_dates_stream is not None:
            with cal_dates_stream as f:
                for row in csv.DictReader(f):
                    clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                    sid = clean.get("service_id", "")
                    if sid not in used_services:
                        continue
                    d_iso = parse_ymd(clean["date"]).isoformat()
                    exc = clean.get("exception_type")
                    if exc == "1":
                        service_dates[sid].add(d_iso)
                    elif exc == "2":
                        service_dates[sid].discard(d_iso)

        # 4. Streaming de stop_times.txt (todas las paradas de los viajes C-1)
        trip_target_stops: dict[str, dict[str, tuple[int, str, str]]] = defaultdict(dict)
        trip_stops_ordered: dict[str, list[tuple[int, str, str, str]]] = defaultdict(list)
        c1_stop_ids: set[str] = set()

        with open_csv_in_zip(zf, "stop_times.txt") as f:
            reader = csv.reader(f)
            headers = [h.strip() for h in next(reader)]
            i_trip = headers.index("trip_id")
            i_arr = headers.index("arrival_time")
            i_dep = headers.index("departure_time")
            i_stop = headers.index("stop_id")
            i_seq = headers.index("stop_sequence")

            for row in reader:
                if not row:
                    continue
                tid = row[i_trip].strip()
                if tid not in trip_to_service:
                    continue
                seq = int(row[i_seq].strip())
                sid = row[i_stop].strip()
                arr_raw = row[i_arr].strip()
                dep_raw = row[i_dep].strip()
                trip_stops_ordered[tid].append((seq, sid, arr_raw, dep_raw))
                c1_stop_ids.add(sid)
                if sid in TARGET_STOP_IDS:
                    trip_target_stops[tid][sid] = (seq, arr_raw, dep_raw)

        # Catálogo de estaciones de la C-1 desde stops.txt
        all_stops: dict[str, dict] = {}
        with open_csv_in_zip(zf, "stops.txt") as f:
            for row in csv.DictReader(f):
                clean = {(k or "").strip(): (v or "").strip() for k, v in row.items()}
                sid = clean.get("stop_id", "")
                if sid not in c1_stop_ids:
                    continue
                raw_name = " ".join(clean.get("stop_name", "").split())
                name = STATIONS[sid]["name"] if sid in STATIONS else raw_name
                entry: dict[str, object] = {"name": name}
                if clean.get("stop_lat") and clean.get("stop_lon"):
                    entry["lat"] = round(float(clean["stop_lat"]), 6)
                    entry["lon"] = round(float(clean["stop_lon"]), 6)
                all_stops[sid] = entry

    for tid in trip_stops_ordered:
        trip_stops_ordered[tid].sort(key=lambda x: x[0])

    # 5. Construir horarios por par origen -> destino y fecha
    all_dates = sorted({d for ds in service_dates.values() for d in ds})
    if not all_dates:
        raise RuntimeError("No hay fechas activas para los servicios de la C-1.")

    routes_out = {}
    for pair_key, orig_id, dest_id in PAIRS:
        trains_by_date: dict[str, dict[tuple[int, int], dict]] = defaultdict(dict)

        for tid, stops_map in trip_target_stops.items():
            if orig_id not in stops_map or dest_id not in stops_map:
                continue
            orig_seq, _, orig_dep_raw = stops_map[orig_id]
            dest_seq, dest_arr_raw, _ = stops_map[dest_id]
            if orig_seq >= dest_seq:
                continue

            dep_min, dep_str, next_day = parse_gtfs_time(orig_dep_raw)
            arr_min, arr_str, _ = parse_gtfs_time(dest_arr_raw)
            dur = arr_min - dep_min
            if dur <= 0:
                continue

            path_list = []
            for seq, s_id, s_arr, s_dep in trip_stops_ordered[tid]:
                if orig_seq <= seq <= dest_seq:
                    raw_t = s_arr if seq == dest_seq else (s_dep or s_arr)
                    _, t_disp, _ = parse_gtfs_time(raw_t)
                    path_list.append([s_id, t_disp])

            inter_stops = max(0, len(path_list) - 2)

            train_obj = {
                "dep": dep_str,
                "arr": arr_str,
                "dur": dur,
                "dep_min": dep_min,
                "stops": inter_stops,
                "path": path_list,
            }
            if next_day:
                train_obj["next_day"] = True

            sid = trip_to_service[tid]
            for d_iso in service_dates.get(sid, ()):
                trains_by_date[d_iso][(dep_min, arr_min)] = train_obj

        if not trains_by_date:
            raise RuntimeError(f"0 trenes extraídos para el trayecto {pair_key}. Abortando.")

        # Deduplicar días con el mismo horario en patrones compactos
        hash_to_pid = {}
        patterns = {}
        by_date = {}

        for d_iso in all_dates:
            day_trains = sorted(
                trains_by_date.get(d_iso, {}).values(),
                key=lambda x: (x["dep_min"], x["dur"]),
            )
            sig = hashlib.sha1(json.dumps(day_trains, separators=(",", ":")).encode()).hexdigest()[:8]
            if sig not in hash_to_pid:
                pid = f"p{len(patterns) + 1}"
                hash_to_pid[sig] = pid
                patterns[pid] = day_trains
            by_date[d_iso] = hash_to_pid[sig]

        routes_out[pair_key] = {
            "origin": orig_id,
            "destination": dest_id,
            "by_date": by_date,
            "patterns": patterns,
        }

    payload = {
        "meta": {
            "updated_at": datetime.now(TZ_MADRID).isoformat(timespec="seconds"),
            "timezone": "Europe/Madrid",
            "line": "C-1",
            "route_ids": sorted(c1_route_ids),
            "valid_from": all_dates[0],
            "valid_to": all_dates[-1],
            "stations": STATIONS,
            "all_stops": all_stops,
        },
        "routes": routes_out,
    }

    # Escritura atómica
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_out = out_path.with_suffix(".json.tmp")
    with open(tmp_out, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp_out, out_path)
    return payload


def main():
    parser = argparse.ArgumentParser(description="Extractor GTFS Cercanías Elche (Línea C-1)")
    parser.add_argument("--zip", type=Path, required=True, help="Ruta al archivo fomento_transit.zip")
    parser.add_argument("--out", type=Path, required=True, help="Ruta del JSON de salida")
    parser.add_argument("--download", action="store_true", help="Descargar ZIP actualizado desde Renfe antes de extraer")
    args = parser.parse_args()

    if args.download:
        download_gtfs(args.zip)

    payload = extract(args.zip, args.out)
    today_iso = datetime.now(TZ_MADRID).date().isoformat()

    print(
        f"OK | Vigencia: {payload['meta']['valid_from']} a {payload['meta']['valid_to']} "
        f"| Archivo: {args.out} ({args.out.stat().st_size / 1024:.1f} KB)"
    )
    for pair_key, rdata in payload["routes"].items():
        pid = rdata["by_date"].get(today_iso)
        trains_today = rdata["patterns"].get(pid, []) if pid else []
        first_t = trains_today[0]["dep"] if trains_today else "-"
        last_t = trains_today[-1]["dep"] if trains_today else "-"
        print(
            f"  {pair_key:22s} | hoy ({today_iso}): {len(trains_today):2d} trenes "
            f"({first_t} - {last_t}) | patrones: {len(rdata['patterns'])}"
        )


if __name__ == "__main__":
    main()
