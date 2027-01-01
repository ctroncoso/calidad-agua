#!/usr/bin/env python3
"""
Asigna coordenadas a puntos con BNA real usando el catálogo DGA.

Entradas:
  reconstruccion/csv/datos_con_coords.csv  (puntos con o sin lat/lon)
  assets/dga_estaciones.json  (catálogo local: COD_BNA, ESTE_84, NORTE_84)
  Servicio ArcGIS REMOTO (fallback para BNAs no en el local):
    https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0

Salida:
  reconstruccion/csv/datos_con_coords.csv  (actualizado con lat/lon para puntos con BNA real)

Proceso:
  1. Carga el catálogo DGA local y crea índice por COD_BNA
  2. Para cada fila del CSV que tenga bna pero no lat/lon, busca el BNA en el catálogo local
  3. Si no está en el local, consulta el servicio ArcGIS remoto por ese BNA
  4. Convierte UTM zona 19S (ESTE_84, NORTE_84) a lat/lon (WGS84) con pyproj
  5. Asigna latitud/longitud a las filas que hacen match

Idempotente: si una fila ya tiene lat/lon, no se sobrescribe.
Los resultados del servicio remoto se guardan en caché para no repetir consultas.
"""
import csv
import json
import os
import subprocess
import sys
from urllib.parse import quote
from pyproj import Proj

BASE = os.path.dirname(os.path.abspath(__file__))  # reconstruccion/
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
COORD = os.path.dirname(MAPAFOLDER)  # coordinator/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
IN_CSV = os.path.join(CSV_DIR, "datos_con_coords.csv")
DGA_JSON = os.path.join(ASSETS, "dga_estaciones.json")  # catálogo DGA (recurso del script)
OUT_CSV = os.path.join(CSV_DIR, "datos_con_coords.csv")
CACHE_FILE = os.path.join(CSV_DIR, "dga_bna_cache.json")

# Proyección UTM zona 19S (wkid 32719) -> WGS84
PROJ_UTM = Proj(proj='utm', zone=19, south=True, datum='WGS84')

# Servicio ArcGIS remoto
ARCGIS_URL = "https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0/query"


def cargar_catalogo_dga_local(path):
    """Carga el dump DGA local y devuelve dict: COD_BNA -> {este, norte, nombre}"""
    if not os.path.exists(path):
        print(f"  [warn] catálogo DGA local no encontrado: {path}")
        return {}
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    indice = {}
    for feat in data.get("features", []):
        attrs = feat.get("attributes", {})
        bna = (attrs.get("COD_BNA") or "").strip()
        este = attrs.get("ESTE_84")
        norte = attrs.get("NORTE_84")
        nombre = attrs.get("NOMBRE", "")
        if bna and este is not None and norte is not None:
            indice[bna] = {"este": float(este), "norte": float(norte), "nombre": nombre,
                           "fuente": "dga_local"}
    print(f"  Catálogo DGA local cargado: {len(indice)} estaciones con BNA y coordenadas")
    return indice


def cargar_cache_remoto(path):
    """Carga caché de BNAs consultados al servicio remoto."""
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def guardar_cache_remoto(path, cache):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def consultar_arcgis_remoto(bna):
    """Consulta el servicio ArcGIS remoto para un BNA específico."""
    where = f"COD_BNA = '{bna}'"
    url = (f"{ARCGIS_URL}?where={quote(where)}"
           f"&outFields=COD_BNA,NOMBRE,ESTE_84,NORTE_84&f=json")
    try:
        r = subprocess.run(["curl", "-sL", "-A",
                            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
                            "-m", "30", url],
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            return None
        data = json.loads(r.stdout)
        if "error" in data:
            return None
        features = data.get("features", [])
        if not features:
            return None
        attrs = features[0].get("attributes", {})
        este = attrs.get("ESTE_84")
        norte = attrs.get("NORTE_84")
        nombre = attrs.get("NOMBRE", "")
        if este is not None and norte is not None:
            return {"este": float(este), "norte": float(norte), "nombre": nombre,
                    "fuente": "arcgis_remoto"}
        return None
    except (json.JSONDecodeError, Exception) as e:
        print(f"    [error] consulta ArcGIS falló para {bna}: {e}")
        return None


def utm_a_latlon(este, norte):
    """Convierte UTM zona 19S a latitud/longitud (WGS84)."""
    lon, lat = PROJ_UTM(este, norte, inverse=True)
    return lat, lon


def main():
    if not os.path.exists(IN_CSV):
        print(f"  [error] no existe: {IN_CSV}")
        return None

    indice_dga = cargar_catalogo_dga_local(DGA_JSON)
    cache_remoto = cargar_cache_remoto(CACHE_FILE)

    with open(IN_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Filas leídas: {len(rows)}")

    asignados = 0
    ya_tienen = 0
    sin_bna = 0
    bna_no_encontrado = set()
    bna_consultados_remoto = set()

    for r in rows:
        lat = (r.get("latitud") or "").strip()
        lon = (r.get("longitud") or "").strip()
        bna = (r.get("bna") or "").strip()

        # Si ya tiene coordenadas, no tocar
        if lat and lon:
            ya_tienen += 1
            continue

        # Si no tiene BNA, no se puede geo-referenciar por esta fuente
        if not bna:
            sin_bna += 1
            continue

        # 1. Buscar en catálogo local
        info = indice_dga.get(bna)
        fuente = "dga_local"

        # 2. Si no está en local, consultar servicio remoto (con caché)
        if info is None:
            if bna in cache_remoto:
                info = cache_remoto[bna]
                fuente = "dga_remoto_cache"
            else:
                info = consultar_arcgis_remoto(bna)
                if info:
                    cache_remoto[bna] = info
                    bna_consultados_remoto.add(bna)
                else:
                    bna_no_encontrado.add(bna)

        if info:
            lat, lon = utm_a_latlon(info["este"], info["norte"])
            r["latitud"] = f"{lat:.6f}"
            r["longitud"] = f"{lon:.6f}"
            r["bna_fuente"] = info.get("fuente", fuente)
            asignados += 1

    # Guardar caché actualizado
    if bna_consultados_remoto:
        guardar_cache_remoto(CACHE_FILE, cache_remoto)
        print(f"  Caché remoto actualizado: {len(bna_consultados_remoto)} BNAs nuevos consultados")

    # Fieldnames fijos para incluir bna_fuente
    base_fieldnames = list(rows[0].keys()) if rows else []
    if "bna_fuente" not in base_fieldnames:
        base_fieldnames.append("bna_fuente")
    fieldnames = base_fieldnames
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"\nResultado:")
    print(f"  Ya tenían coordenadas: {ya_tienen}")
    print(f"  Asignadas desde catálogo DGA (local + remoto): {asignados}")
    print(f"  Sin BNA (no se puede): {sin_bna}")
    if bna_no_encontrado:
        print(f"  BNAs no encontrados en ninguna fuente ({len(bna_no_encontrado)}):")
        for b in sorted(bna_no_encontrado):
            print(f"    - {b}")
    print(f"  CSV actualizado: {OUT_CSV}")
    return OUT_CSV


if __name__ == "__main__":
    main()
