"""
Descarga la producción mensual por pozo de la formación Vaca Muerta
desde el portal de datos abiertos de la Secretaría de Energía (Argentina).

Fuente: "Producción de petróleo y gas por pozo (Capítulo IV)"
        http://datos.energia.gob.ar/dataset/produccion-de-petroleo-y-gas-por-pozo

Uso:
    python src/descargar_datos.py            # descarga a data/vaca_muerta.csv
    python src/descargar_datos.py --completo # incluye todas las columnas
"""

import sys

# La consola de Windows usa cp1252 y rompe con acentos y flechas
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import requests

API = "http://datos.energia.gob.ar/api/3/action/datastore_search"
RESOURCE_ID = "b5b58cdc-9e07-41f9-b392-fb9ec68b0725"
FILTROS = {"formacion": "vaca muerta"}
PAGINA = 20_000

# Columnas necesarias para el análisis (el dataset completo tiene ~40)
CAMPOS = [
    "idpozo", "anio", "mes", "fecha_data",
    "empresa", "idempresa", "areayacimiento", "provincia", "cuenca",
    "prod_pet", "prod_gas", "prod_agua", "tef",
    "tipopozo", "tipoestado", "sub_tipo_recurso", "clasificacion",
    "coordenadax", "coordenaday", "profundidad",
]


def descargar(salida: str, todos_los_campos: bool = False) -> None:
    Path(salida).parent.mkdir(parents=True, exist_ok=True)

    offset, total, filas = 0, None, 0
    params_base = {
        "resource_id": RESOURCE_ID,
        "filters": json.dumps(FILTROS),
        "limit": PAGINA,
    }
    if not todos_los_campos:
        params_base["fields"] = ",".join(CAMPOS)

    with open(salida, "w", newline="", encoding="utf-8") as f:
        writer = None
        while total is None or offset < total:
            params = dict(params_base, offset=offset)
            for intento in range(3):
                try:
                    r = requests.get(API, params=params, timeout=120)
                    r.raise_for_status()
                    resultado = r.json()["result"]
                    break
                except (requests.RequestException, KeyError) as exc:
                    if intento == 2:
                        raise
                    print(f"  reintento {intento + 1}: {exc}", file=sys.stderr)
                    time.sleep(5)

            if total is None:
                total = resultado["total"]
                print(f"Total de registros a descargar: {total:,}")

            registros = resultado["records"]
            if not registros:
                break
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(registros[0].keys()))
                writer.writeheader()
            writer.writerows(registros)
            filas += len(registros)
            offset += PAGINA
            print(f"  {filas:,} / {total:,} registros")

    print(f"Listo: {salida} ({filas:,} filas)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", default="data/vaca_muerta.csv")
    parser.add_argument("--completo", action="store_true",
                        help="descarga todas las columnas del dataset")
    args = parser.parse_args()
    descargar(args.salida, todos_los_campos=args.completo)
