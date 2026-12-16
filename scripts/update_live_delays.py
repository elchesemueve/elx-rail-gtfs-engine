#!/usr/bin/env python3
"""Cruza GTFS estatico con GTFS-RT TripUpdates de Renfe para Elche (C-1 y LD)."""
from __future__ import annotations

import csv, io, json, os, re, urllib.request, zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
C1_ZIP = Path("/srv/renfe/gtfs/fomento_transit.zip")
AV_ZIP = Path("/srv/renfe/gtfs/av_ld_transit.zip")
INDEX_CACHE = Path("/srv/renfe/data/gtfs_rt_index.json")
OUT_JSON = Path("/srv/renfe/public/data/live_trains.json")
RT_URLS = [
    "https://gtfsrt.renfe.com/trip_updates.json",
    "https://gtfsrt.renfe.com/trip_updates_LD.json",
]

BASE_STOPS = {
    "62103": "elx-parc",
    "62102": "elx-carrus",
    "60911": "alicante",
    "61200": "murcia",
    "03410": "elche-av",
}


def _norm_hm(raw_t: str) -> str:
    parts = (raw_t or "").strip().split(":")
    if len(parts) < 2:
        return ""
    return f"{int(parts[0]) % 24:02d}:{int(parts[1]):02d}"


def _add_mins(hm: str, delta: int) -> str:
    h, m = map(int, hm.split(":"))
    tot = ((h * 60 + m + delta) % 1440 + 1440) % 1440
    return f"{tot // 60:02d}:{tot % 60:02d}"


def _build_or_load_index() -> dict:
    sig = f"{C1_ZIP.stat().st_mtime_ns if C1_ZIP.exists() else 0}:{AV_ZIP.stat().st_mtime_ns if AV_ZIP.exists() else 0}"
    if INDEX_CACHE.exists():
        try:
            cached = json.loads(INDEX_CACHE.read_text(encoding="utf-8"))
            if cached.get("sig") == sig:
                return cached
        except Exception:
            pass

    stop_map = dict(BASE_STOPS)
    trips_map: dict[str, dict[str, str]] = {}
    num_map: dict[str, dict[str, str]] = {}

    for zpath in (C1_ZIP, AV_ZIP):
        if not zpath.exists():
            continue
        with zipfile.ZipFile(zpath) as zf:
            if "stops.txt" in zf.namelist():
                with zf.open("stops.txt") as fp:
                    for row in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (row.get("stop_id") or "").strip()
                        sname = (row.get("stop_name") or "").lower()
                        if "orihuela" in sname and sid:
                            stop_map[sid] = "orihuela"
            if "stop_times.txt" in zf.namelist():
                with zf.open("stop_times.txt") as fp:
                    for row in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (row.get("stop_id") or "").strip()
                        if sid not in stop_map:
                            continue
                        tid = (row.get("trip_id") or "").strip()
                        hm = _norm_hm(row.get("departure_time") or row.get("arrival_time") or "")
                        if not tid or not hm:
                            continue
                        trips_map.setdefault(tid, {})[sid] = hm
                        m_num = re.search(r"(\d{5})", tid)
                        if m_num and (tid.startswith("41") or zpath == AV_ZIP):
                            num_map.setdefault(m_num.group(1), {})[sid] = hm

    idx = {"sig": sig, "stop_map": stop_map, "trips": trips_map, "nums": num_map}
    INDEX_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = INDEX_CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(idx, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, INDEX_CACHE)
    os.chmod(INDEX_CACHE, 0o640)
    return idx


def _fetch_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "RenfeElche-RT/1.0"})
        with urllib.request.urlopen(req, timeout=7) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def main() -> None:
    idx = _build_or_load_index()
    stop_map: dict[str, str] = idx["stop_map"]
    trips_map: dict[str, dict[str, str]] = idx["trips"]
    num_map: dict[str, dict[str, str]] = idx["nums"]

    by_stop_hm: dict[str, dict[str, dict]] = {}
    by_train_num: dict[str, dict] = {}
    feed_ts = 0
    feed_ok = False

    for url in RT_URLS:
        data = _fetch_json(url)
        if not data or not isinstance(data.get("entity"), list):
            continue
        feed_ok = True
        hdr_ts = int((data.get("header") or {}).get("timestamp") or 0)
        feed_ts = max(feed_ts, hdr_ts)

        for ent in data["entity"]:
            tu = ent.get("tripUpdate") or ent.get("trip_update") or {}
            trip = tu.get("trip") or {}
            tid = str(trip.get("tripId") or trip.get("trip_id") or "").strip()
            t_rel = str(trip.get("scheduleRelationship") or trip.get("schedule_relationship") or "").upper()
            g_delay = tu.get("delay")
            m_num = re.search(r"(\d{5})", tid)
            num5 = m_num.group(1) if m_num else ""

            known_stops = trips_map.get(tid) or (num_map.get(num5) if (tid.startswith("41") or "LD" in url) else None) or {}
            st_updates = tu.get("stopTimeUpdate") or tu.get("stop_time_update") or []

            stu_by_sid = {}
            for stu in st_updates:
                sid = str(stu.get("stopId") or stu.get("stop_id") or "").strip()
                if sid in stop_map:
                    stu_by_sid[sid] = stu

            target_sids = set(known_stops.keys()) | set(stu_by_sid.keys())
            if not target_sids:
                continue

            for sid in target_sids:
                slug = stop_map.get(sid)
                if not slug:
                    continue
                stu = stu_by_sid.get(sid, {})
                s_rel = str(stu.get("scheduleRelationship") or stu.get("schedule_relationship") or "").upper()
                dep_obj = stu.get("departure") or stu.get("arrival") or {}
                d_sec = dep_obj.get("delay")
                if d_sec is None:
                    d_sec = g_delay if g_delay is not None else 0
                d_min = int(round(int(d_sec) / 60.0))

                sched_hm = known_stops.get(sid, "")
                if not sched_hm and dep_obj.get("time"):
                    sched_dt = datetime.fromtimestamp(int(dep_obj["time"]) - int(d_sec), TZ)
                    sched_hm = sched_dt.strftime("%H:%M")
                if not sched_hm:
                    continue

                is_canc = "CANCEL" in t_rel or "SKIP" in s_rel
                status = "canceled" if is_canc else ("delayed" if d_min >= 2 else "on_time")
                rec = {
                    "delay_min": max(0, d_min),
                    "status": status,
                    "est_hm": _add_mins(sched_hm, max(0, d_min)),
                }
                by_stop_hm.setdefault(slug, {})[sched_hm] = rec
                if num5:
                    by_train_num[num5] = rec

    now = datetime.now(TZ)
    payload = {
        "updated_at": now.isoformat(timespec="seconds"),
        "feed_ok": feed_ok,
        "feed_ts": feed_ts,
        "tracked_stops": {k: len(v) for k, v in by_stop_hm.items()},
        "by_stop_hm": by_stop_hm,
        "by_train_num": by_train_num,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT_JSON.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    os.replace(tmp, OUT_JSON)
    os.chmod(OUT_JSON, 0o644)
    total = sum(len(v) for v in by_stop_hm.values())
    print(f"OK live_trains.json | feed_ok={feed_ok} | registros_en_vivo={total} | {payload['tracked_stops']}")


if __name__ == "__main__":
    main()
