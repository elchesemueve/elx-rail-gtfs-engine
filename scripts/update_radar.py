#!/usr/bin/env python3
"""Genera /srv/renfe/public/data/radar_live.json proyectando GPS GTFS-RT sobre C-1 y AV/LD."""
from __future__ import annotations

import csv, io, json, math, os, re, unicodedata, urllib.request, zipfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
C1_ZIP = Path("/srv/renfe/gtfs/fomento_transit.zip")
AV_ZIP = Path("/srv/renfe/gtfs/av_ld_transit.zip")
C1_SCHED = Path("/srv/renfe/data/horarios_c1.json")
LIVE_C1 = Path("/srv/renfe/public/data/live_c1.json")
IDX_CACHE = Path("/srv/renfe/data/gtfs_radar_index.json")
PREV_STATE = Path("/srv/renfe/data/radar_prev_state.json")
OUT_RADAR = Path("/srv/renfe/public/data/radar_live.json")

VP_C1_URL = "https://gtfsrt.renfe.com/vehicle_positions.json"
VP_LD_URL = "https://gtfsrt.renfe.com/vehicle_positions_LD.json"

C1_STATIONS_SPEC = [
    ("murcia", "Murcia", ("61200",), ("murcia del carmen",), 37.9745, -1.1297),
    ("beniel", "Beniel", ("61201",), ("beniel",), 38.0436, -1.0021),
    ("orihuela", "Orihuela", ("61202", "03404"), ("orihuela",), 38.0792, -0.9458),
    ("callosa", "Callosa", ("61203",), ("callosa",), 38.1206, -0.8808),
    ("san-isidro", "S. Isidro", ("61204",), ("albatera", "san isidro"), 38.1695, -0.8385),
    ("crevillent", "Crevillent", ("62101",), ("crevillent",), 38.2219, -0.8034),
    ("elx-carrus", "Elx Carrús", ("62102",), ("carrus",), 38.2764, -0.7082),
    ("elx-parc", "Elx Parc", ("62103",), ("elx-parc", "elx parc", "elche-parque"), 38.2715, -0.6953),
    ("torrellano", "Torrellano", ("62104",), ("torrellano",), 38.2932, -0.5861),
    ("sant-gabriel", "S. Gabriel", ("60912", "62109"), ("gabriel",), 38.3311, -0.5023),
    ("alicante", "Alicante", ("60911",), ("alacant", "alicante-terminal"), 38.3444, -0.4952),
]

AV_NODES = [
    ("murcia-ctg", "Murcia · Ctg", 37.9745, -1.1297),
    ("orihuela-av", "Orihuela", 38.0792, -0.9458),
    ("elche-hub", "Elche AV / Parc", 38.2580, -0.7310),
    ("alicante-av", "Alicante", 38.3444, -0.4952),
    ("villena-av", "Villena AV", 38.6061, -0.8967),
    ("albacete", "Albacete", 38.9997, -1.8494),
    ("cuenca-xat", "Cuenca · Xàtiva", 40.0389, -2.1436),
    ("mad-vlc", "Madrid · València", 40.4722, -3.6824),
]

STATUS_ES = {
    "STOPPED_AT": "En estación",
    "INCOMING_AT": "Entrando en",
    "IN_TRANSIT_TO": "Hacia",
}


def _norm(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def _parse_hm(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)


def _project_on_polyline(lat: float, lon: float, pts: list[tuple[float, float]]) -> tuple[float, float]:
    cos_lat = math.cos(math.radians(38.25))
    px, py = lon * cos_lat * 111.32, lat * 110.57
    best_pos = 0.0
    best_dist = 9999.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i][1] * cos_lat * 111.32, pts[i][0] * 110.57
        bx, by = pts[i + 1][1] * cos_lat * 111.32, pts[i + 1][0] * 110.57
        dx, dy = bx - ax, by - ay
        seg_len2 = dx * dx + dy * dy
        t = 0.0 if seg_len2 < 1e-9 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg_len2))
        qx, qy = ax + t * dx, ay + t * dy
        dist = math.hypot(px - qx, py - qy)
        if dist < best_dist:
            best_dist = dist
            best_pos = i + t
    return round(best_pos, 3), round(best_dist, 2)


def _load_or_build_index() -> dict:
    sig = f"{C1_ZIP.stat().st_mtime_ns if C1_ZIP.exists() else 0}:{AV_ZIP.stat().st_mtime_ns if AV_ZIP.exists() else 0}"
    if IDX_CACHE.exists():
        try:
            d = json.loads(IDX_CACHE.read_text(encoding="utf-8"))
            if d.get("sig") == sig:
                return d
        except Exception:
            pass

    stations = [
        {"slug": sl, "label": lb, "lat": lat, "lon": lon, "sids": list(sids)}
        for sl, lb, sids, _, lat, lon in C1_STATIONS_SPEC
    ]
    sid_to_idx: dict[str, int] = {}
    for idx_i, st in enumerate(stations):
        for sid in st["sids"]:
            sid_to_idx[sid] = idx_i

    c1_trip_dir: dict[str, str] = {}
    c1_num_dir: dict[str, str] = {}

    if C1_ZIP.exists():
        with zipfile.ZipFile(C1_ZIP) as zf:
            if "stops.txt" in zf.namelist():
                with zf.open("stops.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (r.get("stop_id") or "").strip()
                        nm = _norm(r.get("stop_name") or "")
                        try:
                            lat = float(r.get("stop_lat") or 0)
                            lon = float(r.get("stop_lon") or 0)
                        except ValueError:
                            continue
                        if not (37.8 <= lat <= 38.5 and -1.3 <= lon <= -0.35):
                            continue
                        for idx_i, (_, _, sids, keys, _, _) in enumerate(C1_STATIONS_SPEC):
                            if sid in sids or any(k in nm for k in keys):
                                sid_to_idx[sid] = idx_i
                                if sid not in stations[idx_i]["sids"]:
                                    stations[idx_i]["sids"].append(sid)
                                stations[idx_i]["lat"] = lat
                                stations[idx_i]["lon"] = lon
                                break

            if "stop_times.txt" in zf.namelist():
                trip_bounds: dict[str, list[tuple[int, int]]] = {}
                with zf.open("stop_times.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        sid = (r.get("stop_id") or "").strip()
                        if sid not in sid_to_idx:
                            continue
                        tid = (r.get("trip_id") or "").strip()
                        seq = int(r.get("stop_sequence") or 0)
                        trip_bounds.setdefault(tid, []).append((seq, sid_to_idx[sid]))
                for tid, seq_list in trip_bounds.items():
                    if len(seq_list) < 2:
                        continue
                    seq_list.sort()
                    d_code = "alc" if seq_list[-1][1] > seq_list[0][1] else "mur"
                    c1_trip_dir[tid] = d_code
                    m_num = re.search(r"(\d{5})", tid)
                    if m_num and tid.startswith("41"):
                        c1_num_dir[m_num.group(1)] = d_code

    av_stop_names: dict[str, str] = {}
    av_elche_nums: dict[str, dict] = {}
    elche_av_sids = {"03410", "62103", "62102"}
    if AV_ZIP.exists():
        with zipfile.ZipFile(AV_ZIP) as zf:
            if "stops.txt" in zf.namelist():
                with zf.open("stops.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        av_stop_names[(r.get("stop_id") or "").strip()] = (r.get("stop_name") or "").strip()
            if "stop_times.txt" in zf.namelist():
                av_trips: dict[str, list[tuple[int, str]]] = {}
                with zf.open("stop_times.txt") as fp:
                    for r in csv.DictReader(io.TextIOWrapper(fp, encoding="utf-8-sig", errors="replace")):
                        tid = (r.get("trip_id") or "").strip()
                        sid = (r.get("stop_id") or "").strip()
                        seq = int(r.get("stop_sequence") or 0)
                        av_trips.setdefault(tid, []).append((seq, sid))
                for tid, slist in av_trips.items():
                    sids_only = [s for _, s in slist]
                    if not (elche_av_sids & set(sids_only)):
                        continue
                    slist.sort()
                    m_num = re.search(r"(\d{4,5})", tid)
                    if m_num:
                        num5 = m_num.group(1).zfill(5)
                        dest_nm = av_stop_names.get(slist[-1][1], slist[-1][1])
                        orig_nm = av_stop_names.get(slist[0][1], slist[0][1])
                        d_norm = _norm(dest_nm)
                        dir_av = "out" if any(k in d_norm for k in ("madrid", "valencia", "cuenca", "albacete", "alicante", "alacant", "chamartin", "atocha")) else "in"
                        av_elche_nums[num5] = {"orig": orig_nm, "dest": dest_nm, "dir": dir_av}

    data = {
        "sig": sig,
        "stations": stations,
        "sid_to_idx": sid_to_idx,
        "c1_trip_dir": c1_trip_dir,
        "c1_num_dir": c1_num_dir,
        "av_stop_names": av_stop_names,
        "av_elche_nums": av_elche_nums,
    }
    IDX_CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = IDX_CACHE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, IDX_CACHE)
    os.chmod(IDX_CACHE, 0o640)
    return data


def _fetch_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "RenfeElche-Radar/1.0"})
        with urllib.request.urlopen(req, timeout=7) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _scheduled_c1_fallback(now: datetime, stations: list[dict], live_delays: dict) -> list[dict]:
    if not C1_SCHED.exists():
        return []
    c1 = json.loads(C1_SCHED.read_text(encoding="utf-8"))
    today_iso = now.date().isoformat()
    now_m = now.hour * 60 + now.minute + now.second / 60.0
    out = []

    pairs = [
        ("alicante_elx-parc", "murcia_elx-parc", "mur", 10.0, 7.0, 0.0),
        ("elx-parc_alicante", "murcia_elx-parc", "alc", 0.0, 7.0, 10.0),
    ]
    # Evaluamos rutas troncales elx-parc <-> cabeceras para trenes actualmente en transito
    route_Configs = [
        ("elx-parc_alicante", "alc", 7.0, 10.0, "Alacant Terminal", "elx-parc"),
        ("alicante_elx-parc", "mur", 10.0, 7.0, "Elche / Murcia", "alicante"),
        ("elx-parc_murcia", "mur", 7.0, 0.0, "Murcia del Carmen", "elx-parc"),
        ("murcia_elx-parc", "alc", 0.0, 7.0, "Elche / Alicante", "murcia"),
    ]
    seen = set()
    for rkey, d_code, p_start, p_end, dest_lbl, dep_slug in route_Configs:
        r_obj = c1.get("routes", {}).get(rkey, {})
        pid = r_obj.get("by_date", {}).get(today_iso)
        trains = r_obj.get("patterns", {}).get(pid, []) if pid else []
        stop_rt = (live_delays.get("stops") or {}).get(dep_slug, {})
        for t in trains:
            rt = stop_rt.get(t["dep"], {})
            if rt.get("s") == "canceled":
                continue
            d_min = int(rt.get("d") or 0)
            dep_m = _parse_hm(t["dep"]) + d_min
            arr_m = _parse_hm(t["arr"]) + d_min
            if arr_m < dep_m:
                arr_m += 1440
            if dep_m <= now_m <= arr_m and (arr_m - dep_m) > 0:
                frac = (now_m - dep_m) / (arr_m - dep_m)
                pos = round(p_start + (p_end - p_start) * frac, 2)
                near_idx = max(0, min(10, int(round(pos))))
                uid = f"{d_code}-{ near_idx }"
                if uid in seen:
                    continue
                seen.add(uid)
                out.append({
                    "id": f"est-{rkey[:3]}-{t['dep'].replace(':','')}",
                    "pos": pos,
                    "dir": d_code,
                    "dest": dest_lbl,
                    "where": f"Tramo próximo a {stations[near_idx]['label']}",
                    "delay": d_min,
                    "src": "est",
                })
    return out[:6]


def main() -> None:
    now = datetime.now(TZ)
    idx = _load_or_build_index()
    stations = idx["stations"]
    sid_to_idx = idx["sid_to_idx"]
    c1_pts = [(s["lat"], s["lon"]) for s in stations]
    av_pts = [(n[2], n[3]) for n in AV_NODES]

    prev_pos: dict[str, float] = {}
    if PREV_STATE.exists():
        try:
            prev_pos = json.loads(PREV_STATE.read_text(encoding="utf-8"))
        except Exception:
            prev_pos = {}

    live_delays = {}
    if LIVE_C1.exists():
        try:
            live_delays = json.loads(LIVE_C1.read_text(encoding="utf-8"))
        except Exception:
            live_delays = {}
    nums_rt = live_delays.get("nums") or {}

    new_prev: dict[str, float] = {}
    c1_trains: list[dict] = []
    vp_c1 = _fetch_json(VP_C1_URL)
    c1_feed_ok = bool(vp_c1 and isinstance(vp_c1.get("entity"), list))

    if c1_feed_ok:
        for ent in vp_c1["entity"]:
            v = ent.get("vehicle") or {}
            trip = v.get("trip") or {}
            tid = str(trip.get("tripId") or trip.get("trip_id") or "").strip()
            v_info = v.get("vehicle") or {}
            v_id = str(v_info.get("id") or ent.get("id") or tid)
            v_lbl = str(v_info.get("label") or "")
            sid = str(v.get("stopId") or v.get("stop_id") or "").strip()
            status_raw = str(v.get("currentStatus") or v.get("current_status") or "IN_TRANSIT_TO").upper()
            pos_obj = v.get("position") or {}
            lat = pos_obj.get("latitude")
            lon = pos_obj.get("longitude")
            if lat is None or lon is None:
                continue
            lat, lon = float(lat), float(lon)

            in_bbox = (37.90 <= lat <= 38.40) and (-1.20 <= lon <= -0.43)
            m_num = re.search(r"(\d{5})", tid or v_lbl)
            num5 = m_num.group(1) if m_num else ""

            is_known_c1 = (sid in sid_to_idx) or (tid in idx["c1_trip_dir"]) or (tid.startswith("41") and in_bbox) or ("C1" in v_lbl.upper() and in_bbox)
            if not is_known_c1 and not in_bbox:
                continue

            pos_val, dist_km = _project_on_polyline(lat, lon, c1_pts)
            if not is_known_c1 and dist_km > 2.2:
                continue
            if dist_km > 9.0:
                continue

            d_code = idx["c1_trip_dir"].get(tid) or idx["c1_num_dir"].get(num5)
            if not d_code:
                old_p = prev_pos.get(v_id)
                if old_p is not None and abs(pos_val - old_p) >= 0.03:
                    d_code = "alc" if pos_val > old_p else "mur"
                else:
                    st_i = sid_to_idx.get(sid)
                    d_code = "alc" if (st_i is not None and st_i >= pos_val) else "mur"

            new_prev[v_id] = pos_val
            st_idx = sid_to_idx.get(sid, max(0, min(10, int(round(pos_val)))))
            st_name = stations[st_idx]["label"]
            st_verb = STATUS_ES.get(status_raw, "Hacia")
            where_txt = f"{st_verb} {st_name}" if st_verb != "En estación" else f"Parado en {st_name}"
            d_min = int((nums_rt.get(num5) or {}).get("d") or 0)

            c1_trains.append({
                "id": num5 or v_id[-5:],
                "pos": pos_val,
                "dir": d_code,
                "dest": "Alacant Terminal" if d_code == "alc" else "Murcia del Carmen",
                "where": where_txt,
                "delay": d_min,
                "src": "gps",
            })

    if not c1_trains:
        c1_trains = _scheduled_c1_fallback(now, stations, live_delays)

    # Radar AV / LD / MD (corredor de Elche)
    av_trains: list[dict] = []
    vp_ld = _fetch_json(VP_LD_URL)
    if vp_ld and isinstance(vp_ld.get("entity"), list):
        for ent in vp_ld["entity"]:
            v = ent.get("vehicle") or {}
            trip = v.get("trip") or {}
            tid = str(trip.get("tripId") or trip.get("trip_id") or "").strip()
            v_info = v.get("vehicle") or {}
            v_lbl = str(v_info.get("label") or "")
            sid = str(v.get("stopId") or v.get("stop_id") or "").strip()
            status_raw = str(v.get("currentStatus") or v.get("current_status") or "IN_TRANSIT_TO").upper()
            pos_obj = v.get("position") or {}
            lat, lon = pos_obj.get("latitude"), pos_obj.get("longitude")
            if lat is None or lon is None:
                continue
            m_num = re.search(r"(\d{4,5})", f"{tid} {v_lbl}")
            num5 = m_num.group(1).zfill(5) if m_num else ""
            meta_av = idx["av_elche_nums"].get(num5)
            if not meta_av:
                continue
            pos_val, dist_km = _project_on_polyline(float(lat), float(lon), av_pts)
            if dist_km > 55.0:
                continue
            stop_nm = idx["av_stop_names"].get(sid) or AV_NODES[max(0, min(7, int(round(pos_val))))][1]
            st_verb = STATUS_ES.get(status_raw, "Hacia")
            d_min = int((nums_rt.get(num5) or {}).get("d") or 0)
            av_trains.append({
                "id": num5.lstrip("0") or num5,
                "pos": pos_val,
                "dir": "alc" if meta_av["dir"] == "out" else "mur",
                "dest": meta_av["dest"],
                "where": f"{st_verb} {stop_nm}",
                "delay": d_min,
                "src": "gps",
            })

    if new_prev:
        tmp_p = PREV_STATE.with_suffix(".tmp")
        tmp_p.write_text(json.dumps(new_prev), encoding="utf-8")
        os.replace(tmp_p, PREV_STATE)
        os.chmod(PREV_STATE, 0o640)

    c1_trains.sort(key=lambda x: x["pos"])
    av_trains.sort(key=lambda x: x["pos"])

    payload = {
        "updated_at": now.isoformat(timespec="seconds"),
        "hm": now.strftime("%H:%M:%S"),
        "c1": {
            "stations": [s["label"] for s in stations],
            "trains": c1_trains,
        },
        "av": {
            "stations": [n[1] for n in AV_NODES],
            "trains": av_trains,
        },
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
    OUT_RADAR.parent.mkdir(parents=True, exist_ok=True)
    tmp_o = OUT_RADAR.with_suffix(".tmp")
    tmp_o.write_text(raw, encoding="utf-8")
    os.replace(tmp_o, OUT_RADAR)
    os.chmod(OUT_RADAR, 0o644)
    print(f"OK radar_live.json ({len(raw)} bytes) | C-1 activos={len(c1_trains)} | AV/LD activos={len(av_trains)}")


if __name__ == "__main__":
    main()
