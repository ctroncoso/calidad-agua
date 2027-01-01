#!/usr/bin/env python3
"""
Convierte datos_final.csv a datos_mapa.json (formato que index.html espera).

Entrada:
  reconstruccion/csv/datos_final.csv

Salida:
  agua-mapa/datos_mapa.json

Estructura de salida:
  meta, params, groups, points, geojson, sin_coord
"""
import csv
import json
import os
from collections import defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
COORD = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(COORD, "assets")  # agua-mapa/assets/
CSV_DIR = os.path.join(ASSETS, "csv")
IN_CSV = os.path.join(CSV_DIR, "datos_final.csv")
OUT_JSON = os.path.join(COORD, "datos_mapa.json")

# Centro del mapa (mismo que el original)
CENTER = [-33.537207, -70.673488]

# Etiquetas de parámetros (nombre completo + abreviatura + unidad)
PARAM_LABELS = {
    "temperatura": ("Temperatura", "°C"),
    "ph": ("pH", "a 25 °C"),
    "conductividad": ("Conductividad", "µS/cm a 25 °C"),
    "od": ("Oxígeno disuelto (mg/L)", "mg/L"),
    "od-sat": ("Oxígeno disuelto (% Sat)", "% Sat"),
    "turbiedad": ("Turbiedad", "NTU"),
    "alcalinidad": ("Alcalinidad total", "mg/L CaCO3"),
    "sdt": ("Sólidos disueltos totales (SDT)", "mg/L"),
    "cl-": ("Cloruro (Cl⁻)", "mg/L"),
    "cl": ("Cloruro (Cl⁻)", "mg/L"),
    "so4-2": ("Sulfato (SO₄²⁻)", "mg/L"),
    "so4": ("Sulfato (SO₄²⁻)", "mg/L"),
    "n-(no3-)": ("Nitrato como nitrógeno (N-NO₃⁻)", "mg/L"),
    "n-no3": ("Nitrato como nitrógeno (N-NO₃⁻)", "mg/L"),
    "p-po4-3": ("Fosfato como fósforo (P-PO₄³⁻)", "mg/L"),
    "p-po4": ("Fosfato como fósforo (P-PO₄³⁻)", "mg/L"),
    "cr": ("Cromo (Cr)", "mg/L"),
    "cr-d": ("Cromo disuelto (Cr)", "mg/L"),
    "ni": ("Níquel (Ni)", "mg/L"),
    "ni-d": ("Níquel disuelto (Ni)", "mg/L"),
    "pb": ("Plomo (Pb)", "mg/L"),
    "pb-d": ("Plomo disuelto (Pb)", "mg/L"),
    "zn": ("Zinc (Zn)", "mg/L"),
    "zn-d": ("Zinc disuelto (Zn)", "mg/L"),
    "ca+2": ("Calcio (Ca²⁺)", "mg/L"),
    "mg+2": ("Magnesio (Mg²⁺)", "mg/L"),
    "cu": ("Cobre (Cu)", "mg/L"),
    "cu-d": ("Cobre disuelto (Cu)", "mg/L"),
    "as": ("Arsénico (As)", "mg/L"),
    "as-d": ("Arsénico disuelto (As)", "mg/L"),
    "fe": ("Hierro (Fe)", "mg/L"),
    "fe-d": ("Hierro disuelto (Fe)", "mg/L"),
    "k+": ("Potasio (K⁺)", "mg/L"),
    "na+": ("Sodio (Na⁺)", "mg/L"),
    "al": ("Aluminio (Al)", "mg/L"),
    "al-d": ("Aluminio disuelto (Al)", "mg/L"),
    "cd": ("Cadmio (Cd)", "mg/L"),
    "cd-d": ("Cadmio disuelto (Cd)", "mg/L"),
    "co": ("Cobalto (Co)", "mg/L"),
    "co-d": ("Cobalto disuelto (Co)", "mg/L"),
    "mn": ("Manganeso (Mn)", "mg/L"),
    "mn-d": ("Manganeso disuelto (Mn)", "mg/L"),
    "mo": ("Molibdeno (Mo)", "mg/L"),
    "mo-d": ("Molibdeno disuelto (Mo)", "mg/L"),
    "se": ("Selenio (Se)", "mg/L"),
    "b": ("Boro (B)", "mg/L"),
    "b-d": ("Boro disuelto (B)", "mg/L"),
    "ag": ("Plata (Ag)", "mg/L"),
    "ag-d": ("Plata disuelta (Ag)", "mg/L"),
}

PARAM_GROUPS = [
    ("generales", "Parámetros generales",
     ["ph", "temperatura", "conductividad", "od", "od-sat", "turbiedad", "alcalinidad"]),
    ("iones", "Iones y nutrientes",
     ["ca+2", "mg+2", "na+", "k+", "cl-", "cl", "so4", "so4-2", "n-no3", "n-(no3-)", "p-po4", "p-po4-3"]),
    ("metales", "Metales totales",
     ["al", "as", "cd", "co", "cr", "cu", "fe", "mn", "mo", "ni", "pb", "se", "zn", "ag", "b"]),
    ("disueltos", "Metales disueltos",
     ["al-d", "as-d", "cd-d", "co-d", "cr-d", "cu-d", "fe-d", "mn-d", "mo-d", "ni-d", "pb-d", "zn-d", "ag-d", "b-d"]),
]

# Tabla de conversión de parámetros (alias -> clave canónica, label, unidad, grupo)
PARAM_TABLE_CSV = os.path.join(ASSETS, "tabla_conversion_parametros.csv")


def cargar_tabla_parametros():
    """Devuelve (alias_map, labels, grupos) desde tabla_conversion_parametros.csv.

    alias_map: clave_original (minúsculas) -> clave_canonica
    labels:    clave_canonica -> (label, unidad)
    grupos:    lista de (grupo, lista de claves canónicas en orden)
    """
    alias_map, labels, grupos = {}, {}, {}
    if not os.path.exists(PARAM_TABLE_CSV):
        return alias_map, labels, grupos
    with open(PARAM_TABLE_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            orig = (r["clave_original"] or "").strip().lower()
            canon = (r["clave_canonica"] or "").strip().lower()
            if not orig or not canon:
                continue
            alias_map[orig] = canon
            alias_map.setdefault(canon, canon)
            labels[canon] = (r["label"].strip(), r["unidad"].strip())
            grupos.setdefault(r["grupo"].strip(), [])
            if canon not in grupos[r["grupo"].strip()]:
                grupos[r["grupo"].strip()].append(canon)
    return alias_map, labels, grupos


ALIAS_PARAMS, LABELS_TABLA, GRUPOS_TABLA = cargar_tabla_parametros()


def normalizar_parametro(p):
    """Lleva un nombre de parámetro a su clave canónica (case-insensitive)."""
    if not p:
        return p
    low = p.strip().lower()
    return ALIAS_PARAMS.get(low, low)


def parse_valor(v):
    if v is None or v == "":
        return None
    s = str(v).strip()
    if s == "":
        return None
    neg = s.startswith("<")
    s2 = s[1:] if neg else s
    try:
        num = float(s2.replace(",", "."))
    except ValueError:
        return None
    if neg:
        return "<" + ("%g" % num)
    return num


def main():
    if not os.path.exists(IN_CSV):
        print(f"  [error] no existe: {IN_CSV}")
        return None

    with open(IN_CSV, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"Filas CSV leídas: {len(rows)}")

    # Agrupar por punto
    puntos_data = defaultdict(lambda: {"d": [], "v": defaultdict(list), "info": {}})
    fechas_set = set()
    parametros_set = set()
    fuente_counts = defaultdict(int)

    for r in rows:
        punto = (r.get("punto") or "").strip()
        fecha = (r.get("fecha") or "").strip()
        parametro = normalizar_parametro((r.get("parametro") or "").strip())
        valor = parse_valor(r.get("valor"))
        if not punto or not fecha or not parametro:
            continue
        if valor is None:
            continue

        pd = puntos_data[punto]
        if fecha not in pd["d"]:
            pd["d"].append(fecha)
            fechas_set.add(fecha)
        parametros_set.add(parametro)
        fuente_counts[r.get("fuente", "?")] += 1

        # Alinear array de valores con fechas
        arr = pd["v"][parametro]
        idx = pd["d"].index(fecha)
        while len(arr) <= idx:
            arr.append(None)
        arr[idx] = valor

        # Guardar info del punto (última fila gana)
        pd["info"] = {
            "bna": r.get("bna", ""),
            "cauce": r.get("cauce", "Río"),
            "latitud": r.get("latitud", ""),
            "longitud": r.get("longitud", ""),
            "fuente": r.get("fuente", ""),
        }

    # Ordenar fechas y alinear arrays
    for punto, pd in puntos_data.items():
        pd["d"].sort()
        for param, arr in pd["v"].items():
            if len(arr) < len(pd["d"]):
                arr.extend([None] * (len(pd["d"]) - len(arr)))

    # Construir points
    points_out = {}
    n_mediciones = 0
    n_muestras = 0
    for punto, pd in puntos_data.items():
        fechas_p = pd["d"]
        n_muestras += len(fechas_p)
        v_out = {}
        for param, arr in pd["v"].items():
            v_out[param] = arr
            n_mediciones += sum(1 for v in arr if v is not None)
        points_out[punto] = {"d": fechas_p, "v": v_out}

    # Construir params
    params_out = {}
    for param in sorted(parametros_set):
        if param in LABELS_TABLA:
            label, unit = LABELS_TABLA[param]
        elif param in PARAM_LABELS:
            label, unit = PARAM_LABELS[param]
        else:
            label = param.replace("-", " ").replace("_", " ").title()
            unit = ""
        params_out[param] = {"label": label, "unit": unit}

    # Construir groups
    groups_out = []
    GROUP_LABELS = {"generales": "Parámetros generales", "iones": "Iones y nutrientes",
                    "metales": "Metales totales", "disueltos": "Metales disueltos"}
    if GRUPOS_TABLA:
        for gid, keys in GRUPOS_TABLA.items():
            keys_present = [k for k in keys if k in params_out]
            if keys_present:
                groups_out.append({"id": gid, "label": GROUP_LABELS.get(gid, gid.title()),
                                   "keys": keys_present})
    else:
        for gid, glabel, keys in PARAM_GROUPS:
            keys_present = [k for k in keys if k in params_out]
            if keys_present:
                groups_out.append({"id": gid, "label": glabel, "keys": keys_present})
    # Agrupar parámetros no mapeados
    assigned = {k for g in groups_out for k in g["keys"]}
    missing = sorted(set(params_out) - assigned)
    if missing:
        groups_out.append({"id": "otros", "label": "Otros", "keys": missing})

    # Construir geojson y sin_coord
    features = []
    sin_coord = []
    puntos_con_coord = set()

    for punto, pd in puntos_data.items():
        info = pd["info"]
        lat_str = (info.get("latitud") or "").strip()
        lon_str = (info.get("longitud") or "").strip()
        bna = info.get("bna", "")
        cauce = info.get("cauce", "Río")
        fuente = info.get("fuente", "")

        try:
            lat = float(lat_str)
            lon = float(lon_str)
        except (ValueError, TypeError):
            lat = None
            lon = None

        if lat is not None and lon is not None:
            puntos_con_coord.add(punto)
            features.append({
                "type": "Feature",
                "properties": {
                    "nombre": punto,
                    "punto": punto,
                    "cauce": cauce,
                    "bna": bna,
                    "latitud": lat,
                    "longitud": lon,
                    "fuente": fuente,
                    "color": "#e63946" if fuente.startswith("SNIFA") else "#1e90ff",
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [lon, lat],
                },
            })
        else:
            sin_coord.append({"punto": punto})

    n_total = len(features) + len(sin_coord)
    n_con_coord = len(features)
    n_sin_coord = len(sin_coord)

    # Contar fuentes
    n_snifa = fuente_counts.get("SNIFA", 0)
    n_sniaqa = fuente_counts.get("SNIAQA", 0)

    meta = {
        "n_total": n_total,
        "n_con_coord": n_con_coord,
        "n_sin_coord": n_sin_coord,
        "n_mediciones": n_mediciones,
        "n_muestras": n_muestras,
        "n_fechas": len(fechas_set),
        "center": CENTER,
        "n_snifa": n_snifa,
        "n_sniaqa": n_sniaqa,
        "fuente": "pipeline (SNIFA + SNIAQA lanes -> unificar -> mapear -> coords -> labels -> CSV -> JSON)",
        "n_puntos_con_mediciones": len(points_out),
    }

    result = {
        "meta": meta,
        "params": params_out,
        "groups": groups_out,
        "points": points_out,
        "geojson": {"type": "FeatureCollection", "features": features},
        "sin_coord": sin_coord,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"\n=== JSON generado: {OUT_JSON} ===")
    print(f"  meta n_total: {meta['n_total']}, n_con_coord: {meta['n_con_coord']}, n_sin_coord: {meta['n_sin_coord']}")
    print(f"  meta n_mediciones: {meta['n_mediciones']}, n_muestras: {meta['n_muestras']}, n_fechas: {meta['n_fechas']}")
    print(f"  params: {len(params_out)}")
    print(f"  groups: {len(groups_out)}")
    print(f"  points: {len(points_out)}")
    print(f"  geojson features: {len(features)}")
    print(f"  sin_coord: {len(sin_coord)}")
    print(f"  center: {CENTER}")
    print(f"  fuente SNIFA: {n_snifa}, SNIAQA: {n_sniaqa}")
    return OUT_JSON


if __name__ == "__main__":
    main()
