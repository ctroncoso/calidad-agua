#!/usr/bin/env python3
"""
Unifica los CSV de ambos carriles (SNIFA y SNIAQA) en uno solo.

Entradas:
  reconstruccion/csv/snifa_lane.csv
  reconstruccion/csv/sniaqa_lane.csv

Salida:
  reconstruccion/csv/datos_unificados.csv

Es idempotente y deduplica por (punto, fecha, parametro, valor, informe).
"""
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
SNIFA = os.path.join(CSV_DIR, "snifa_lane.csv")
SNIAQA = os.path.join(CSV_DIR, "sniaqa_lane.csv")
OUT = os.path.join(CSV_DIR, "datos_unificados.csv")

FIELDNAMES = ["punto", "fecha", "hora", "parametro", "nombre", "grupo", "valor",
              "indicador", "unidad", "bna", "bna_tipo", "cauce",
              "informe", "documento", "archivo", "conflicto", "fuente"]


def leer_csv(path):
    if not os.path.exists(path):
        print(f"  [skip] no existe: {path}")
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    os.makedirs(CSV_DIR, exist_ok=True)

    rows_snifa = leer_csv(SNIFA)
    rows_sniaqa = leer_csv(SNIAQA)
    print(f"SNIFA lane: {len(rows_snifa)} filas")
    print(f"SNIAQA lane: {len(rows_sniaqa)} filas")

    todas = rows_snifa + rows_sniaqa

    # Deduplicar exacto
    seen = set()
    uniq = []
    for r in todas:
        # Normalizar punto (quitar prefijos de código tipo "P1 ", "P2 ")
        punto = (r.get("punto") or "").strip()
        k = (punto, r.get("fecha", ""), r.get("parametro", ""),
             str(r.get("valor", "")), r.get("informe", ""))
        if k in seen:
            continue
        seen.add(k)
        r["punto"] = punto
        uniq.append(r)

    # Ordenar por fecha, punto, parametro
    uniq.sort(key=lambda r: (r.get("fecha", ""), r.get("punto", ""), r.get("parametro", "")))

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDNAMES)
        w.writeheader()
        w.writerows(uniq)

    print(f"\nCSV unificado escrito: {OUT} ({len(uniq)} filas)")
    fuentes = {}
    for r in uniq:
        fuentes[r.get("fuente", "?")] = fuentes.get(r.get("fuente", "?"), 0) + 1
    print("Por fuente:", fuentes)
    fechas = sorted({r["fecha"] for r in uniq if r.get("fecha")})
    if fechas:
        print("Rango de fechas:", fechas[0], "->", fechas[-1])
    puntos = sorted({r["punto"] for r in uniq if r.get("punto")})
    print(f"Puntos únicos: {len(puntos)}")
    return OUT


if __name__ == "__main__":
    main()
