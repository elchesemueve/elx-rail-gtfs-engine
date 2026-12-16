#!/usr/bin/env python3
import csv
import io
import sys
import unicodedata
import zipfile
from pathlib import Path

ZIP_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("gtfs/fomento_transit.zip")


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).lower().strip()


def read_csv_from_zip(zf: zipfile.ZipFile, filename: str):
    names = {Path(n).name: n for n in zf.namelist()}
    if filename not in names:
        return None
    with zf.open(names[filename]) as raw:
        text = io.TextIOWrapper(raw, encoding="utf-8-sig", newline="")
        reader = csv.DictReader(text)
        return [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in reader]


def main():
    if not ZIP_PATH.exists():
        print(f"ERROR: No existe {ZIP_PATH}", file=sys.stderr)
        sys.exit(1)

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        print("=== ARCHIVOS EN EL ZIP ===")
        for info in zf.infolist():
            print(f"  {info.filename:30s} {info.file_size / 1024:8.1f} KB")

        routes = read_csv_from_zip(zf, "routes.txt") or []
        print(f"\n=== RUTAS COINCIDENTES (total: {len(routes)}) ===")
        for r in routes:
            blob = norm(" ".join(r.values()))
            if any(k in blob for k in ("c1", "c-1", "murcia", "alicante", "alacant", "elx", "elche")):
                print(
                    f"  route_id={r.get('route_id')} | short={r.get('route_short_name')} "
                    f"| long={r.get('route_long_name')}"
                )

        stops = read_csv_from_zip(zf, "stops.txt") or []
        print(f"\n=== PARADAS ELCHE / ALICANTE / MURCIA (total: {len(stops)}) ===")
        for s in stops:
            name_n = norm(s.get("stop_name", ""))
            if any(k in name_n for k in ("elx", "elche", "alacant", "alicante", "murcia")):
                print(
                    f"  stop_id={s.get('stop_id')} | name={s.get('stop_name')} "
                    f"| lat={s.get('stop_lat')} | lon={s.get('stop_lon')}"
                )

        for cal_file in ("calendar.txt", "calendar_dates.txt"):
            rows = read_csv_from_zip(zf, cal_file)
            if rows is None:
                print(f"\n=== {cal_file}: NO PRESENTE ===")
                continue
            print(f"\n=== {cal_file} (filas: {len(rows)}) ===")
            if rows:
                for col in ("start_date", "end_date", "date"):
                    if col in rows[0]:
                        vals = sorted(r[col] for r in rows if r.get(col))
                        if vals:
                            print(f"  rango {col}: {vals[0]} -> {vals[-1]}")
                for sample in rows[:3]:
                    print(f"  muestra: {sample}")


if __name__ == "__main__":
    main()
