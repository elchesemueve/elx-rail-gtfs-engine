#!/usr/bin/env python3
"""Actualizador meteorologico multi-destino (Open-Meteo, sin API key) para Renfe Elche."""
from __future__ import annotations

import argparse
import json
import os
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")

CITIES = [
    ("elche", "Elche", 38.2669, -0.6983),
    ("alicante", "Alicante", 38.3452, -0.4810),
    ("murcia", "Murcia", 37.9838, -1.1280),
    ("cartagena", "Cartagena", 37.6057, -0.9913),
    ("madrid", "Madrid", 40.4168, -3.7038),
    ("valencia", "València", 39.4699, -0.3763),
    ("valladolid", "Valladolid", 41.6523, -4.7245),
    ("burgos", "Burgos", 42.3440, -3.6969),
    ("lorca", "Lorca", 37.6712, -1.7017),
]


def wmo_info(code: int, is_day: int) -> tuple[str, str]:
    if code == 0:
        return ("☀️" if is_day else "🌙", "Despejado")
    if code in (1, 2):
        return ("🌤️" if is_day else "☁️", "Poco nuboso")
    if code == 3:
        return ("☁️", "Cubierto")
    if code in (45, 48):
        return ("🌫️", "Niebla")
    if code in (51, 53, 55, 56, 57):
        return ("🌦️", "Llovizna")
    if code in (61, 63, 65, 66, 67):
        return ("🌧️", "Lluvia")
    if code in (71, 73, 75, 77, 85, 86):
        return ("❄️", "Nieve")
    if code in (80, 81, 82):
        return ("🌦️", "Chubascos")
    if code in (95, 96, 99):
        return ("⛈️", "Tormenta")
    return ("🌤️", "Variable")


def fetch_weather(out_path: Path) -> None:
    lats = ",".join(str(c[2]) for c in CITIES)
    lons = ",".join(str(c[3]) for c in CITIES)
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lats}&longitude={lons}"
        "&current=temperature_2m,weather_code,wind_speed_10m,is_day"
        "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
        "&timezone=Europe%2FMadrid&forecast_days=1"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "RenfeElcheWeather/2.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    items = raw if isinstance(raw, list) else [raw]
    if len(items) != len(CITIES):
        raise RuntimeError(f"Respuesta inesperada de Open-Meteo: {len(items)} items")

    cities_out: dict[str, dict] = {}
    for (slug, name, _, _), item in zip(CITIES, items):
        cur = item.get("current", {})
        daily = item.get("daily", {})
        code = int(cur.get("weather_code", 0) or 0)
        is_day = int(cur.get("is_day", 1) if cur.get("is_day") is not None else 1)
        icon, desc = wmo_info(code, is_day)

        tmax_list = daily.get("temperature_2m_max") or [cur.get("temperature_2m", 0)]
        tmin_list = daily.get("temperature_2m_min") or [cur.get("temperature_2m", 0)]
        rain_list = daily.get("precipitation_probability_max") or [0]

        cities_out[slug] = {
            "name": name,
            "temp": round(float(cur.get("temperature_2m", 0) or 0)),
            "tmax": round(float(tmax_list[0] or 0)),
            "tmin": round(float(tmin_list[0] or 0)),
            "rain": int(round(float(rain_list[0] or 0))),
            "wind": round(float(cur.get("wind_speed_10m", 0) or 0)),
            "icon": icon,
            "desc": desc,
        }

    payload = {
        "updated_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "cities": cities_out,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, out_path)
    os.chmod(out_path, 0o644)
    print(f"OK: {out_path} actualizado con {len(cities_out)} ciudades")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("/srv/renfe/public/data/weather_c1.json"))
    args = ap.parse_args()
    fetch_weather(args.out)


if __name__ == "__main__":
    main()
