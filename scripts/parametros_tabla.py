#!/usr/bin/env python3
"""
Tabla de conversión de parámetros: alias (clave original) -> clave canónica,
con label (nombre coloquial + símbolo químico), unidad y grupo.

Fuente: csv/tabla? -> tabla_conversion_parametros.csv (en este directorio).
"""
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
TABLE_CSV = os.path.join(ASSETS, "tabla_conversion_parametros.csv")

GROUP_LABELS = {
    "generales": "Parámetros generales",
    "iones": "Iones y nutrientes",
    "metales": "Metales totales",
    "disueltos": "Metales disueltos",
}


def cargar_tabla():
    alias_map, labels, grupos = {}, {}, {}
    if not os.path.exists(TABLE_CSV):
        return alias_map, labels, grupos
    with open(TABLE_CSV, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            orig = (r.get("clave_original") or "").strip().lower()
            canon = (r.get("clave_canonica") or "").strip().lower()
            if not orig or not canon:
                continue
            alias_map[orig] = canon
            alias_map.setdefault(canon, canon)
            labels[canon] = (r.get("label", "").strip(), r.get("unidad", "").strip())
            g = (r.get("grupo") or "").strip()
            if g:
                grupos.setdefault(g, [])
                if canon not in grupos[g]:
                    grupos[g].append(canon)
    return alias_map, labels, grupos


ALIAS, LABELS, GRUPOS = cargar_tabla()


def normalizar(p):
    """Devuelve la clave canónica de un parámetro (case-insensitive)."""
    if not p:
        return p
    return ALIAS.get(p.strip().lower(), p.strip().lower())
