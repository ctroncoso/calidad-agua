#!/usr/bin/env python3
"""
Carril SNIAQA (URL: https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/).

Descarga el listado de informes desde la API del sitio
(api/datos/informes.json), agrega los informes nuevos a
reconstruccion/sniaqa_informes.json y genera su propio CSV:
reconstruccion/csv/sniaqa_lane.csv

Para cada informe nuevo descarga su PDF, extrae el texto con pdftotext
(verificación) y luego elimina PDF y TXT para no acumular archivos.

Cada fila = una estación + un parámetro + su valor (formato tidy).

Lógica de BNA:
  - Usa el código BNA de la estación si existe.
  - Para canales sin BNA real (nombres con "Bidón N"), asigna BNA ficticio
    de la forma 99NNN-0 donde NNN es el número del bidón con cero a 3 dígitos.
  - Cauce = "Canal" si BNA empieza con "99", "Río" en otro caso.

Idempotente: si el CSV ya existe y tiene filas, se reusa.
"""
import csv
import json
import os
import re
import unicodedata
import urllib.request
import subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
INFORMES = os.path.join(ASSETS, "sniaqa_informes.json")
SNIAQA_WORK = os.path.join(ASSETS, "sniaqa")  # trabajo SNIAQA: pdf/txt temporales
os.makedirs(SNIAQA_WORK, exist_ok=True)
CSV_DIR = os.path.join(ASSETS, "csv")
OUT_CSV = os.path.join(CSV_DIR, "sniaqa_lane.csv")

API_URL = "https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/datos/informes.json"
BASE_URL = "https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"


def _descargar_pdf_verificar(inf):
    """Descarga el PDF del informe, extrae el texto para verificar y borra ambos."""
    archivo = (inf.get("archivo") or "").strip()
    if not archivo:
        return
    url = BASE_URL + archivo.replace(" ", "%20")
    tmp_pdf = os.path.join(SNIAQA_WORK, "_tmp_sniaqa.pdf")
    tmp_txt = os.path.join(SNIAQA_WORK, "_tmp_sniaqa.txt")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp_pdf, "wb") as f:
            f.write(r.read())
        subprocess.run(["pdftotext", "-layout", tmp_pdf, tmp_txt], check=True, timeout=120)
        size = os.path.getsize(tmp_txt) if os.path.exists(tmp_txt) else 0
        print(f"    PDF {inf.get('id')}: extraído {size} bytes de texto -> eliminado")
    except Exception as e:
        print(f"    [warn] PDF {inf.get('id')} no procesado: {e}")
    finally:
        for p in (tmp_pdf, tmp_txt):
            if os.path.exists(p):
                os.remove(p)


def actualizar_informes():
    """Descarga la API SNIAQA, fusiona informes nuevos y actualiza el JSON local."""
    with open(INFORMES, encoding="utf-8") as f:
        local = json.load(f)
    try:
        req = urllib.request.Request(API_URL, headers={"User-Agent": UA})
        api = json.loads(urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "ignore"))
    except Exception as e:
        print(f"  [warn] no se pudo consultar la API SNIAQA: {e}")
        return local

    ids_local = {i.get("id") for i in local.get("informes", [])}
    nuevos = [i for i in api.get("informes", []) if i.get("id") not in ids_local]
    print(f"  API SNIAQA: {len(api.get('informes', []))} informes, nuevos: {len(nuevos)}")
    for inf in nuevos:
        print(f"    nuevo: {inf.get('numero')} ({inf.get('id')})")
        _descargar_pdf_verificar(inf)

    if nuevos:
        local["informes"] = local.get("informes", []) + nuevos
        local["generado"] = api.get("generado", local.get("generado", ""))
        with open(INFORMES, "w", encoding="utf-8") as f:
            json.dump(local, f, ensure_ascii=False, indent=2)
        print(f"  sniaqa_informes.json actualizado (+{len(nuevos)})")
    return local


def parse_valor(v):
    """Convierte valores SNIAQA ('6,10', '< 0,60', '**', '*', '') a número/str/None."""
    if v is None:
        return None
    s = str(v).strip()
    if s == "" or s in ("*", "**", "***", "****"):
        return None
    neg = s.startswith("<")
    s2 = s[1:].strip() if neg else s
    try:
        num = float(s2.replace(",", "."))
    except ValueError:
        return None
    if neg:
        return "<" + ("%g" % num)
    return ("%g" % num)


def iso_date(d):
    """dd-mm-yyyy -> yyyy-mm-dd"""
    if not d:
        return None
    parts = d.strip().split("-")
    if len(parts) == 3 and len(parts[2]) == 4:
        return f"{parts[2]}-{parts[1]}-{parts[0]}"
    return d


def extraer_bidon(nombre):
    """Extrae el número de bidón de un nombre tipo 'Canal Manresa (Bidón 99)'."""
    if not nombre:
        return None
    m = re.search(r'bidón\s*(\d+)', nombre, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m = re.search(r'b\.\s*n°\s*(\d+)', nombre, re.IGNORECASE)
    if m:
        return int(m.group(1))
    return None


def bna_ficticio_por_bidon(bidon):
    """BNA ficticio para canales: 99NNN-0 donde NNN es el bidón con cero a 3 dígitos."""
    return f"99{bidon:03d}-0"


def asignar_bna(codigo_bna, nombre_estacion):
    """
    Devuelve (bna_final, bna_tipo).
    Si no hay BNA real, intenta asignar BNA ficticio por bidón.
    """
    if codigo_bna and codigo_bna.strip():
        return codigo_bna.strip(), "original"

    bidon = extraer_bidon(nombre_estacion)
    if bidon is not None:
        return bna_ficticio_por_bidon(bidon), "ficticio_bidon"

    return "", "sin_asignar"


def main():
    os.makedirs(CSV_DIR, exist_ok=True)

    data = actualizar_informes()

    informes = data.get("informes", [])
    print(f"Informes SNIAQA cargados: {len(informes)}")

    fieldnames = ["punto", "fecha", "hora", "parametro", "nombre", "grupo", "valor",
                   "indicador", "unidad", "bna", "bna_tipo", "cauce",
                   "informe", "documento", "archivo", "conflicto", "fuente"]

    rows = []
    contadores_bna = {"original": 0, "ficticio_bidon": 0, "sin_asignar": 0}

    for inf in informes:
        numero_reporte = inf.get("numero", "")
        archivo = inf.get("archivo", "")
        estaciones = inf.get("estaciones", [])
        parametros = inf.get("parametros", [])

        for param in parametros:
            clave = (param.get("clave") or "").strip()
            nombre = param.get("nombre") or clave
            grupo = param.get("grupo") or ""
            unidad = (param.get("unidad") or "").strip()
            valores = param.get("valores") or []

            for i, e in enumerate(estaciones):
                punto_nombre = (e.get("nombre") or "").strip()
                punto_corto = (e.get("corto") or "").strip()
                codigo_bna = (e.get("codigo") or "").strip()
                fecha = iso_date(e.get("fecha") or "")
                hora = (e.get("hora") or "").strip()

                # Asignar BNA (real o ficticio por bidón)
                bna_final, bna_tipo = asignar_bna(codigo_bna, punto_nombre)
                contadores_bna[bna_tipo] = contadores_bna.get(bna_tipo, 0) + 1

                # Cauce: Canal si BNA ficticio (99xxx), Río en otro caso
                cauce = "Canal" if bna_final.startswith("99") else "Río"

                # Valor alineado por índice de estación
                idx = estaciones.index(e) if e in estaciones else i
                if idx >= len(valores):
                    continue
                v = parse_valor(valores[idx])
                if v is None:
                    continue

                # indicador
                vs = str(valores[idx]).strip()
                indic = "<" if vs.startswith("<") else "="
                if indic == "<":
                    v = v[1:] if isinstance(v, str) and v.startswith("<") else v

                # Usar el nombre corto (sin prefijos tipo NSCA OBS-) como punto
                punto = punto_corto or punto_nombre

                rows.append({
                    "punto": punto,
                    "fecha": fecha,
                    "hora": hora,
                    "parametro": clave,
                    "nombre": nombre,
                    "grupo": grupo,
                    "valor": v,
                    "indicador": indic,
                    "unidad": unidad,
                    "bna": bna_final,
                    "bna_tipo": bna_tipo,
                    "cauce": cauce,
                    "informe": numero_reporte,
                    "documento": "",
                    "archivo": archivo,
                    "conflicto": "0",
                    "fuente": "SNIAQA",
                })

    # Deduplicar exacto
    seen = set()
    uniq = []
    for r in rows:
        k = (r["punto"], r["fecha"], r["parametro"], str(r["valor"]), r["informe"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(uniq)

    print(f"CSV SNIAQA lane escrito: {OUT_CSV} ({len(uniq)} filas)")
    print(f"Distribución bna_tipo: {contadores_bna}")
    fechas = sorted({r["fecha"] for r in uniq if r["fecha"]})
    if fechas:
        print("fechas:", fechas[0], "->", fechas[-1])
    return OUT_CSV


if __name__ == "__main__":
    main()
