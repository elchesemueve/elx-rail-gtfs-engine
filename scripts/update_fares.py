#!/usr/bin/env python3
"""Extrae precios oficiales de Cercanias Murcia/Alicante desde renfe.com con respaldo verificado."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Madrid")
URL_BILLETES = "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/tarifas/billetes"
URL_BONOTREN = "https://www.renfe.com/es/es/cercanias/cercanias-murcia-alicante/tarifas/abonos/bonotren"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

DATA_OUT = Path("/srv/renfe/data/tarifas_c1.json")
PUBLIC_OUT = Path("/srv/renfe/public/data/tarifas_c1.json")

# Base oficial verificada en renfe.com/es/es/cercanias/cercanias-murcia-alicante/tarifas/billetes
VERIFIED_BASELINE = {
    "1": {"label": "1 Zona", "single": "1,80 €", "round": "3,60 €", "bono10": "11,90 €"},
    "2": {"label": "2 Zonas", "single": "2,00 €", "round": "4,00 €", "bono10": "13,70 €"},
    "3": {"label": "3 Zonas", "single": "2,70 €", "round": "5,40 €", "bono10": "18,40 €"},
    "4": {"label": "4 Zonas", "single": "3,70 €", "round": "7,40 €", "bono10": "24,90 €"},
    "5": {"label": "5 Zonas", "single": "4,20 €", "round": "8,40 €", "bono10": "28,85 €"},
    "6": {"label": "6 Zonas", "single": "5,75 €", "round": "11,50 €", "bono10": "38,30 €"},
    "7": {"label": "7 Zonas", "single": "7,95 €", "round": "15,90 €", "bono10": "56,35 €"},
}


def fetch_html(url: str) -> str:
    try:
        res = subprocess.run(
            ["curl", "-sL", "--compressed", "--max-time", "14", "-A", UA, "-H", "Accept-Language: es-ES,es;q=0.9", url],
            capture_output=True,
            text=True,
            timeout=16,
        )
        if res.returncode == 0 and len(res.stdout) > 1000:
            return res.stdout
    except Exception:
        pass
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es-ES,es;q=0.9"})
    with urllib.request.urlopen(req, timeout=14) as r:
        return r.read().decode("utf-8", errors="replace")


def parse_zone_tables(raw_html: str) -> list[dict[str, str]]:
    tables_out: list[dict[str, str]] = []
    for tb in re.findall(r"<table\b[^>]*>([\s\S]*?)</table>", raw_html, flags=re.I):
        zmap: dict[str, str] = {}
        for tr in re.findall(r"<tr\b[^>]*>([\s\S]*?)</tr>", tb, flags=re.I):
            txt = html.unescape(re.sub(r"<[^>]+>", " ", tr))
            txt = re.sub(r"\s+", " ", txt).strip()
            m = re.search(r"\b([1-7])\s*Zonas?\b.*?(\d+,\d{2})\s*€", txt, flags=re.I)
            if m:
                zmap[m.group(1)] = f"{m.group(2)} €"
        if len(zmap) >= 5:
            tables_out.append(zmap)
    return tables_out


def write_atomic(path: Path, data: dict, mode: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    os.chmod(path, mode)


def main() -> None:
    zones = {k: dict(v) for k, v in VERIFIED_BASELINE.items()}
    live_billetes = False
    live_bonotren = False

    try:
        h_bill = fetch_html(URL_BILLETES)
        tbs = parse_zone_tables(h_bill)
        if len(tbs) >= 1:
            for zk, val in tbs[0].items():
                zones[zk]["single"] = val
            live_billetes = True
        if len(tbs) >= 2:
            for zk, val in tbs[1].items():
                zones[zk]["round"] = val
    except Exception:
        pass

    try:
        h_bono = fetch_html(URL_BONOTREN)
        tbs_b = parse_zone_tables(h_bono)
        if len(tbs_b) >= 1:
            for zk, val in tbs_b[0].items():
                zones[zk]["bono10"] = val
            live_bonotren = True
    except Exception:
        pass

    payload = {
        "updated_at": datetime.now(TZ).isoformat(timespec="seconds"),
        "live_extracted": bool(live_billetes),
        "bonotren_extracted": bool(live_bonotren),
        "source_url": URL_BILLETES,
        "bonotren_url": URL_BONOTREN,
        "rules_note": "Máximo 2 horas para iniciar viaje tras la compra. En Ida y Regreso, la vuelta debe realizarse el mismo día.",
        "zones": zones,
    }
    write_atomic(DATA_OUT, payload, 0o640)
    write_atomic(PUBLIC_OUT, payload, 0o644)
    st_lbl = "EXTRACCION EN VIVO OK" if live_billetes else "RESPALDO OFICIAL VERIFICADO"
    print(f"OK tarifas_c1.json ({st_lbl}) | 3 zonas={zones['3']['single']} | 4 zonas={zones['4']['single']} | 6 zonas={zones['6']['single']}")


if __name__ == "__main__":
    main()
