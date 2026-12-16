#!/usr/bin/env python3
"""Genera /srv/renfe/public/data/live_c1.json (~2 KB) desde GTFS-RT TripUpdates de Renfe."""
from __future__ import annotations

import csv, io, json, os, re, shutil, urllib.request, zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
C1_ZIP = Path("/srv/renfe/gtfs/fomento_transit.zip")
AV_ZIP = Path("/srv/renfe/gtfs/av_ld_transit.zip")
INDEX_CACHE = Path("/srv/renfe/data/gtfs_rt_c1_index.json")
OUT_C1 = Path("/srv/renfe/public/data/live_c1.json")
OUT_ALIAS = Path("/srv/renfe/public/data/live_trains.json")

RT_URLS = [
    ("c1", "https://gtfsrt.renfe.com/trip_updates.json"),
    ("ld", "https://gtfsrt.renfe.com/trip_updates_LD.json"),
]

TARGET_STOPS = {
    "62103": "elx-parc",
    "62102": "elx-carrus",
    "60911": "alicante",
    "61200": "murcia",
    "03410": "elche-av",
}


def _norm_hm(val: str) -> str:
    p = (val or "").strip().split(":")
    return f"{int(p[0]) % 24:02d}:{int(p[1]):02d}" if len(p) >= 2 else ""


def _add_mins(hm: str, delta: int) -> str:
    h, m = map(int, hm.split(":"))
    tot = ((h * 60 + m + delta) % 1440 + 1440) % 1440
    return f"{tot // 60:02d}:{tot % 60:02d}"


def _load_or_build_index() -> dict:
    sig = f"{C1_ZIP.stat().st_mtime_ns if C1_ZIP.exists() else 0}:{AV_ZIP.stat().st_mtime_ns if AV_ZIP.exists() else 0}"
    if INDEX_CACHE.exists():
        try:
            d = json.loads(INDEX_CACHE.read_text(encoding="utf-8"))
            if d.get("sig") == sig:
                return d
        except Exception:
            pass

    stop_map = dict(TARGET_STOPS)
    trips: dict[str, dict[str, str]] = {}
    c1_nums: dict[str, dict[str, str]] = {}
    ld_nums: dict[str, dict[str, str]] = {}

    for kind, zpath in (("c1", C1_ZIP), ("ld", AV_ZIP)):
        if not zpath.exists():
            continue
        with zipfile.ZipFile(zpath) as zf:
            if "stops.txt" in zf.namelist():
                with zf.open("stops.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (r.get("stop_id") or "").strip()
                        if sid and "orihuela" in (r.get("stop_name") or "").lower():
                            stop_map[sid] = "orihuela"
            if "stop_times.txt" in zf.namelist():
                with zf.open("stop_times.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (r.get("stop_id") or "").strip()
                        if sid not in stop_map:
                            continue
                        tid = (r.get("trip_id") or "").strip()
                        hm = _norm_hm(r.get("departure_time") or r.get("arrival_time") or "")
                        if not tid or not hm:
                            continue
                        trips.setdefault(tid, {})[sid] = hm
                        m_num = re.search(r"(\d{5})", tid)
                        if m_num:
                            if kind == "c1" and tid.startswith("41"):
                                c1_nums.setdefault(m_num.group(1), {})[sid] = hm
                            elif kind == "ld":
                                ld_nums.setdefault(m_num.group(1), {})[sid] = hm

    idx = {"sig": sig, "stop_map": stop_map, "trips": trips, "c1_nums": c1_nums, "ld_nums": ld_nums}
    INDEX_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = INDEX_CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(idx, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, INDEX_CACHE)
    os.chmod(INDEX_CACHE, 0o640)
    return idx


def _fetch(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "RenfeElche-LiveC1/1.0"})
        with urllib.request.urlopen(req, timeout=7) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def main() -> None:
    idx = _load_or_build_index()
    stop_map = idx["stop_map"]
    by_stop_hm: dict[str, dict[str, dict]] = {}
    by_train_num: dict[str, dict] = {}
    feed_ok = False

    for kind, url in RT_URLS:
        data = _fetch(url)
        if not data or not isinstance(data.get("entity"), list):
            continue
        if kind == "c1":
            feed_ok = True

        for ent in data["entity"]:
            tu = ent.get("tripUpdate") or ent.get("trip_update") or {}
            trip = tu.get("trip") or {}
            tid = str(trip.get("tripId") or trip.get("trip_id") or "").strip()
            if kind == "c1" and tid and not tid.startswith("41"):
                continue

            t_rel = str(trip.get("scheduleRelationship") or trip.get("schedule_relationship") or "").upper()
            m_num = re.search(r"(\d{5})", tid)
            num5 = m_num.group(1) if m_num else ""
            known = idx["trips"].get(tid) or (idx["c1_nums"].get(num5) if kind == "c1" else idx["ld_nums"].get(num5)) or {}

            st_updates = tu.get("stopTimeUpdate") or tu.get("stop_time_update") or []
            stu_map = {}
            fallback_delay = tu.get("delay")
            for stu in st_updates:
                sid = str(stu.get("stopId") or stu.get("stop_id") or "").strip()
                ev = stu.get("departure") or stu.get("arrival") or {}
                if fallback_delay is None and ev.get("delay") is not None:
                    fallback_delay = ev.get("delay")
                if sid in stop_map:
                    stu_map[sid] = stu

            sids = set(known.keys()) | set(stu_map.keys())
            if not sids:
                continue

            for sid in sids:
                slug = stop_map.get(sid)
                if not slug:
                    continue
                stu = stu_map.get(sid, {})
                s_rel = str(stu.get("scheduleRelationship") or stu.get("schedule_relationship") or "").upper()
                ev = stu.get("departure") or stu.get("arrival") or {}
                d_sec = ev.get("delay") if ev.get("delay") is not None else (fallback_delay or 0)
                d_min = int(round(int(d_sec) / 60.0))

                sched_hm = known.get(sid, "")
                if not sched_hm and ev.get("time"):
                    sched_hm = datetime.fromtimestamp(int(ev["time"]) - int(d_sec), TZ).strftime("%H:%M")
                if not sched_hm:
                    continue

                is_canc = "CANCEL" in t_rel or "SKIP" in s_rel
                status = "canceled" if is_canc else ("delayed" if d_min >= 2 else "on_time")
                rec = {"d": max(0, d_min), "s": status, "est": _add_mins(sched_hm, max(0, d_min))}
                by_stop_hm.setdefault(slug, {})[sched_hm] = rec
                if num5:
                    by_train_num[num5] = rec

    payload = {
        "updated_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "feed_ok": feed_ok,
        "stops": by_stop_hm,
        "nums": by_train_num,
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    OUT_C1.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT_C1.with_suffix(".tmp")
    tmp.write_text(raw, encoding="utf-8")
    os.replace(tmp, OUT_C1)
    os.chmod(OUT_C1, 0o644)
    shutil.copy2(OUT_C1, OUT_ALIAS)
    os.chmod(OUT_ALIAS, 0o644)
    print(f"OK live_c1.json ({len(raw)} bytes) | feed_ok={feed_ok} | paradas={ {k: len(v) for k, v in by_stop_hm.items()} }")


if __name__ == "__main__":
    main()
