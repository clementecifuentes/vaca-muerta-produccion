"""
Download monthly per-well production for the Vaca Muerta formation from the
Argentine Secretariat of Energy open data portal.

Source: "Produccion de petroleo y gas por pozo (Capitulo IV)"
        http://datos.energia.gob.ar/dataset/produccion-de-petroleo-y-gas-por-pozo

The portal runs CKAN, so the data is paged through its datastore_search API
rather than downloaded as a single file. The formation filter is applied
server side and only the columns used by the analysis are requested.

Usage:
    python src/download_data.py             # writes data/vaca_muerta.csv
    python src/download_data.py --full      # keeps every column
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import requests

API = "http://datos.energia.gob.ar/api/3/action/datastore_search"
RESOURCE_ID = "b5b58cdc-9e07-41f9-b392-fb9ec68b0725"
FILTERS = {"formacion": "vaca muerta"}
PAGE_SIZE = 20_000
RETRIES = 3
RETRY_WAIT = 5

FIELDS = [
    "idpozo", "anio", "mes", "fecha_data",
    "empresa", "idempresa", "areayacimiento", "provincia", "cuenca",
    "prod_pet", "prod_gas", "prod_agua", "tef",
    "tipopozo", "tipoestado", "sub_tipo_recurso", "clasificacion",
    "coordenadax", "coordenaday", "profundidad",
]


def fetch_page(params: dict) -> dict:
    """Request one page, retrying on transient failures."""
    for attempt in range(RETRIES):
        try:
            response = requests.get(API, params=params, timeout=120)
            response.raise_for_status()
            return response.json()["result"]
        except (requests.RequestException, KeyError) as exc:
            if attempt == RETRIES - 1:
                raise
            print(f"  retry {attempt + 1}: {exc}", file=sys.stderr)
            time.sleep(RETRY_WAIT)
    raise RuntimeError("unreachable")


def download(output: str, all_fields: bool = False) -> None:
    """Page through the resource and stream every record into a CSV file."""
    Path(output).parent.mkdir(parents=True, exist_ok=True)

    offset, total, rows = 0, None, 0
    base_params = {
        "resource_id": RESOURCE_ID,
        "filters": json.dumps(FILTERS),
        "limit": PAGE_SIZE,
    }
    if not all_fields:
        base_params["fields"] = ",".join(FIELDS)

    with open(output, "w", newline="", encoding="utf-8") as handle:
        writer = None
        while total is None or offset < total:
            result = fetch_page(dict(base_params, offset=offset))

            if total is None:
                total = result["total"]
                print(f"Records to download: {total:,}")

            records = result["records"]
            if not records:
                break
            if writer is None:
                writer = csv.DictWriter(handle, fieldnames=list(records[0].keys()))
                writer.writeheader()
            writer.writerows(records)
            rows += len(records)
            offset += PAGE_SIZE
            print(f"  {rows:,} / {total:,} records")

    print(f"Done: {output} ({rows:,} rows)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="data/vaca_muerta.csv")
    parser.add_argument("--full", action="store_true",
                        help="download every column in the dataset")
    args = parser.parse_args()
    download(args.output, all_fields=args.full)
