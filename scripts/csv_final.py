#!/usr/bin/env python3
"""
Genera el CSV final consolidado desde datos_con_coords.csv.

Entrada:
  reconstruccion/csv/datos_con_coords.csv

Salida:
  reconstruccion/csv/datos_final.csv

El CSV final tiene una fila por medición (punto + fecha + parametro + valor),
con columnas para punto, fecha, hora, parametro, nombre, grupo, valor,
indicador, unidad, bna, cauce, latitud, longitud, fuente, informe, archivo.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parametros_tabla import GRUPOS, GROUP_LABELS, LABELS, normalizar

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
IN_CSV = os.path.join(CSV_DIR, "datos_con_coords.csv")
OUT_CSV = os.path.join(CSV_DIR, "datos_final.csv")

FIELDNAMES = ["punto", "fecha", "hora", "parametro", "nombre", "grupo", "valor",
              "indicador", "unidad", "bna", "bna_tipo", "cauce", "latitud", "longitud",
              "fuente", "informe", "archivo"]


def main():
    os.makedirs(CSV_DIR, exist_ok=True)

    if not os.path.exists(IN_CSV):
        print(f"  [error] no existe: {IN_CSV}")
        return None

    with open(IN_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Filas leídas: {len(rows)}")

    # Ordenar por punto, fecha, parametro
    rows.sort(key=lambda r: (r.get("punto", ""), r.get("fecha", ""),
                              r.get("parametro", ""), r.get("hora", "")))

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        for r in rows:
            canon = normalizar(r.get("parametro", ""))
            out = {k: r.get(k, "") for k in FIELDNAMES}
            out["parametro"] = canon
            if canon in LABELS:
                out["nombre"], out["unidad"] = LABELS[canon]
            for g, keys in GRUPOS.items():
                if canon in keys:
                    out["grupo"] = GROUP_LABELS.get(g, g)
                    break
            w.writerow(out)

    puntos = sorted({r["punto"] for r in rows if r.get("punto")})
    fechas = sorted({r["fecha"] for r in rows if r.get("fecha")})
    parametros = sorted({r["parametro"] for r in rows if r.get("parametro")})
    print(f"CSV final escrito: {OUT_CSV} ({len(rows)} filas)")
    print(f"  Puntos únicos: {len(puntos)}")
    print(f"  Fechas: {fechas[0] if fechas else '-'} -> {fechas[-1] if fechas else '-'}")
    print(f"  Parámetros únicos: {len(parametros)}")
    return OUT_CSV


if __name__ == "__main__":
    main()
