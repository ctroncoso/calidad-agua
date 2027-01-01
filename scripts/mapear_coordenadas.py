#!/usr/bin/env python3
"""
Agrega coordenadas (latitud/longitud) al CSV mapeado.

Entradas:
  reconstruccion/csv/datos_mapeados.csv
  reconstruccion/tabla_puntos_coordenadas.csv  (punto -> latitud, longitud)
  reconstruccion/puntos_georeferenciados_final.csv  (fallback con coordenadas)
  reconstruccion/datos_mapa_original_commit.json  (fallback del commit original)

Salida:
  reconstruccion/csv/datos_con_coords.csv

Cada punto del CSV recibe su latitud y longitud si se encuentra en alguna
fuente de coordenadas. Se usa normalización de nombres para hacer el calce
entre diferentes formatos de nomenclatura.
"""
import csv
import json
import os
import re
import unicodedata

BASE = os.path.dirname(os.path.abspath(__file__))  # reconstruccion/
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
IN_CSV = os.path.join(CSV_DIR, "datos_mapeados.csv")
TABLA_COORDS = os.path.join(ASSETS, "tabla_puntos_coordenadas.csv")
GEOREF = os.path.join(ASSETS, "puntos_georeferenciados_final.csv")
ORIG_JSON = os.path.join(ASSETS, "datos_mapa_original_commit.json")
OUT_CSV = os.path.join(CSV_DIR, "datos_con_coords.csv")

# Prefijos de estación a remover al normalizar
PREFIXOS = [
    r"\b(ea|fra|eyl|mol|mp\d*[-.]?\d*|ma\d*[-.]?\d*|clar\d*[-.]?\d*|an\d*[-.]?\d*|ol\b|yeso\b|vol\b|col\b|mz\d*[-.]?\d*|pu\d*[-.]?\d*)\b",
    r"\b(nsca|obs|c|d|e|r|p|n)\b",
]


def normalizar_nombre(nombre):
    """Normaliza un nombre de punto para calce: minúsculas, sin acentos,
    sin prefijos de estación, sin códigos, sin puntuación."""
    if not nombre:
        return ""
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    # Quitar paréntesis y contenido
    s = re.sub(r"\([^)]*\)", " ", s)
    # Quitar corchetes
    s = re.sub(r"\[[^]]*\]", " ", s)
    # Quitar prefijos de estación
    for pref in PREFIXOS:
        s = re.sub(pref, " ", s, flags=re.IGNORECASE)
    # Quitar puntuación
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    # Colapsar espacios
    s = re.sub(r"\s+", " ", s).strip()
    return s


def cargar_tabla_coords(path):
    """Devuelve dict: nombre_normalizado -> {lat, lon, bna, cauce, nombre_original}"""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            punto = (row.get("punto") or "").strip()
            lat = (row.get("latitud") or "").strip()
            lon = (row.get("longitud") or "").strip()
            bna = (row.get("bna") or "").strip()
            cauce = (row.get("cauce") or "").strip()
            if punto:
                key = normalizar_nombre(punto)
                if key and key not in out:
                    out[key] = {"lat": lat, "lon": lon, "bna": bna, "cauce": cauce,
                                "nombre_original": punto}
    return out


def cargar_georef(path):
    """puntos_georeferenciados_final.csv: punto_normalizado -> {lat, lon, ...}"""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            punto = (row.get("punto_normalizado") or "").strip()
            lat = (row.get("latitud") or "").strip()
            lon = (row.get("longitud") or "").strip()
            bna = (row.get("bna_final") or "").strip()
            cauce = (row.get("cauce") or "Río").strip()
            if punto:
                key = normalizar_nombre(punto)
                if key and key not in out:
                    out[key] = {"lat": lat, "lon": lon, "bna": bna, "cauce": cauce,
                                "nombre_original": punto}
    return out


def cargar_original_json(path):
    """datos_mapa_original_commit.json: punto -> {lat, lon, bna, cauce}"""
    out = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    for feat in data.get("geojson", {}).get("features", []):
        p = feat.get("properties", {})
        nombre = p.get("punto") or p.get("nombre")
        if nombre:
            key = normalizar_nombre(nombre)
            if key and key not in out:
                out[key] = {
                    "lat": str(p.get("latitud", "")),
                    "lon": str(p.get("longitud", "")),
                    "bna": p.get("bna", ""),
                    "cauce": p.get("cauce", "Río"),
                    "nombre_original": nombre,
                }
    for s in data.get("sin_coord", []):
        nombre = s.get("punto")
        if nombre:
            key = normalizar_nombre(nombre)
            if key and key not in out:
                out[key] = {
                    "lat": str(s.get("latitud", "")),
                    "lon": str(s.get("longitud", "")),
                    "bna": s.get("bna", ""),
                    "cauce": s.get("cauce", "Río"),
                    "nombre_original": nombre,
                }
    return out


def main():
    os.makedirs(CSV_DIR, exist_ok=True)

    fuentes = []
    fuentes.append(("tabla_puntos_coordenadas.csv", cargar_tabla_coords(TABLA_COORDS)))
    fuentes.append(("puntos_georeferenciados_final.csv", cargar_georef(GEOREF)))
    fuentes.append(("datos_mapa_original_commit.json", cargar_original_json(ORIG_JSON)))

    total_coords = {}
    for nombre, fuente in fuentes:
        print(f"  {nombre}: {len(fuente)} puntos con coordenadas")
        for k, v in fuente.items():
            if k not in total_coords:
                total_coords[k] = v
    print(f"Total fuentes de coordenadas: {len(total_coords)} puntos únicos (normalizados)")

    with open(IN_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Filas leídas: {len(rows)}")

    asignados = 0
    no_encontrados = set()
    for r in rows:
        punto = (r.get("punto") or "").strip()
        key = normalizar_nombre(punto)
        if key and key in total_coords:
            info = total_coords[key]
            r["latitud"] = info["lat"]
            r["longitud"] = info["lon"]
            if not r.get("bna") and info["bna"]:
                r["bna"] = info["bna"]
            if not r.get("cauce") and info["cauce"]:
                r["cauce"] = info["cauce"]
            asignados += 1
        else:
            r["latitud"] = r.get("latitud", "")
            r["longitud"] = r.get("longitud", "")
            r["bna"] = r.get("bna", "")
            r["cauce"] = r.get("cauce", "")
            no_encontrados.add(punto)

    fieldnames = list(rows[0].keys()) if rows else []
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"Puntos con coordenadas asignadas: {asignados}/{len(rows)}")
    if no_encontrados:
        print(f"Puntos SIN coordenadas ({len(no_encontrados)}):")
        for p in sorted(no_encontrados):
            print(f"  - {p}")
    print(f"CSV con coords escrito: {OUT_CSV}")
    return OUT_CSV


if __name__ == "__main__":
    main()
