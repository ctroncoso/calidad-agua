#!/usr/bin/env python3
"""
Aplica el mapeo de nombres de puntos sobre el CSV unificado.

Entrada:
  reconstruccion/csv/datos_unificados.csv
  reconstruccion/mapeo_nombres_puntos.csv  (80 mapeos: nombre_actual -> nombre_original)

Salida:
  reconstruccion/csv/datos_mapeados.csv

Cada fila del CSV unificado tiene su columna 'punto' reemplazada por el
nombre original si existe un mapeo; si no, se deja igual.
"""
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
IN_CSV = os.path.join(CSV_DIR, "datos_unificados.csv")
MAPEO = os.path.join(ASSETS, "mapeo_nombres_puntos.csv")
OUT_CSV = os.path.join(CSV_DIR, "datos_mapeados.csv")


def cargar_mapeo(path):
    mp = {}
    if not os.path.exists(path):
        print(f"  [warn] mapeo no encontrado: {path}")
        return mp
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            actual = (row.get("nombre_actual") or "").strip()
            original = (row.get("nombre_original") or "").strip()
            if actual and original:
                mp[actual] = original
    return mp


def main():
    os.makedirs(CSV_DIR, exist_ok=True)

    mp = cargar_mapeo(MAPEO)
    print(f"Mapeo de nombres cargado: {len(mp)} entradas")

    with open(IN_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Filas leídas: {len(rows)}")

    cambiados = 0
    for r in rows:
        punto = (r.get("punto") or "").strip()
        if punto in mp:
            r["punto"] = mp[punto]
            cambiados += 1

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        w.writeheader()
        w.writerows(rows)

    print(f"Puntos renombrados: {cambiados}/{len(rows)}")
    print(f"CSV mapeado escrito: {OUT_CSV}")
    return OUT_CSV


if __name__ == "__main__":
    main()
