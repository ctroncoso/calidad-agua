#!/usr/bin/env python3
"""
Carril SNIFA (URL: https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536).

Descarga y parsea reportes diarios MUT nuevos desde la ficha 536 de SNIFA.
Genera su propio CSV: reconstruccion/csv/snifa_lane.csv

Idempotente: salta zip/PDF/txt/CSV si ya existen.
"""
import csv
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime
from bs4 import BeautifulSoup

BASE = os.path.dirname(os.path.abspath(__file__))  # reconstruccion/
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
COORD = os.path.dirname(MAPAFOLDER)  # coordinator/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/
WORK = os.path.join(ASSETS, "snifa")  # trabajo SNIFA: html, zip, pdf/txt por informe
HTML_PATH = os.path.join(WORK, "snifa_536.html")  # caché de la ficha SNIFA 536
ZIP_DIR = os.path.join(WORK, "zips")  # zips descargados (se eliminan tras extraer)
CSV_DIR = os.path.join(ASSETS, "csv")
OUT_CSV = os.path.join(CSV_DIR, "snifa_lane.csv")

FICHA_URL = "https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536"
CORTE = "2026-12-22"   # último día ya presente en sma_mediciones.csv
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

PARAM_MAP = {
    "pH": "ph",
    "Manganeso total": "mn",
    "Manganeso disuelto": "mn-d",
    "Arsénico": "as",
    "Cadmio": "cd",
    "Hierro": "fe",
    "Cobre": "cu",
    "Molibdeno": "mo",
}
PARAM_NOMBRE = {
    "ph": "Potencial de Hidrógeno",
    "mn": "Manganeso Total",
    "mn-d": "Manganeso Disuelto",
    "as": "Arsénico Total",
    "cd": "Cadmio Total",
    "fe": "Hierro Total",
    "cu": "Cobre Total",
    "mo": "Molibdeno Total",
}
PARAM_UNIDAD = {
    "ph": "Unidad de pH", "mn": "mg/L", "mn-d": "mg/L", "as": "mg/L",
    "cd": "mg/L", "fe": "mg/L", "cu": "mg/L", "mo": "mg/L",
}


def get_html():
    out = HTML_PATH
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print("  Descargando ficha (siempre se consulta la URL):", FICHA_URL)
    import urllib.request
    req = urllib.request.Request(FICHA_URL, headers={"User-Agent": UA})
    html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    open(out, "w", encoding="utf-8").write(html)
    return html


def docs_nuevos(html):
    s = BeautifulSoup(html, "html.parser")
    out = []
    for tr in s.find_all("tr"):
        tds = tr.find_all("td")
        if not tds:
            continue
        txt = " | ".join(" ".join(td.get_text(" ", strip=True).split()) for td in tds)
        m = re.search(r"(\d{2})-(\d{2})-(\d{4})", txt)
        if not m:
            continue
        fecha = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
        if fecha <= CORTE:
            continue
        links = [a.get("href") for a in tr.find_all("a", href=True)]
        link = [l for l in links if "/General/Descargar/" in (l or "")]
        if not link:
            continue
        doc_id = link[0].split("/")[-1]
        title = " ".join(tds[1].get_text(" ", strip=True).split()) if len(tds) > 1 else txt
        low = title.lower()
        if ("anexo" in low) or low.startswith("reporte"):
            out.append((fecha, title, doc_id))
    return out


def descargar(doc_id):
    path = os.path.join(ZIP_DIR, f"anexo_{doc_id}.zip")
    # Siempre se consulta la URL: no se saltea por existencia de archivo
    os.makedirs(ZIP_DIR, exist_ok=True)
    url = f"https://snifa.sma.gob.cl/General/Descargar/{doc_id}"
    print(f"    descargando {doc_id} -> {path}")
    try:
        r = subprocess.run(["curl", "-sL", "--connect-timeout", "15", "--max-time", "120",
                            "-A", UA, "-o", path,
                            "-w", "%{http_code}", url],
                           capture_output=True, text=True, timeout=150)
    except subprocess.TimeoutExpired:
        print(f"      timeout descargando {doc_id}")
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
        return None
    code = r.stdout.strip()
    sz = os.path.getsize(path) if os.path.exists(path) else 0
    print(f"      HTTP {code}, {sz} bytes")
    if code != "200" or sz < 10000:
        print(f"      fallo descarga {doc_id} (HTTP {code}, {sz} bytes)")
        return None
    return path


def es_zip(path):
    try:
        return zipfile.is_zipfile(path)
    except Exception:
        return False


def extraer(doc_id, zip_path):
    d = os.path.join(WORK, doc_id)
    # Siempre se reprocesa: no se saltea por existencia de directorio
    os.makedirs(d, exist_ok=True)
    if es_zip(zip_path):
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(d)
    else:
        print("    no es zip:", zip_path)
    for root, _, files in os.walk(d):
        for f in files:
            if f.lower().endswith(".zip"):
                p = os.path.join(root, f)
                sub = p + "_x"
                if not os.path.isdir(sub):
                    try:
                        with zipfile.ZipFile(p) as z:
                            z.extractall(sub)
                    except Exception as e:
                        print("    nest zip fallo:", e)
    # Devolver el .txt si ya existe; si no, el .pdf a convertir
    docs = []
    for root, _, files in os.walk(d):
        for f in files:
            low = f.lower()
            if "reporte diario" not in low:
                continue
            p = os.path.join(root, f)
            if low.endswith(".txt"):
                docs.append(p)
            elif low.endswith(".pdf") and not os.path.exists(os.path.splitext(p)[0] + ".txt"):
                docs.append(p)
    return docs


def pdf_a_txt(pdf):
    txt = os.path.splitext(pdf)[0] + ".txt"
    if os.path.exists(txt) and os.path.getsize(txt) > 2000:
        return txt
    subprocess.run(["pdftotext", "-layout", pdf, txt], check=True, timeout=120)
    return txt


def cargar_extract():
    import importlib.util
    p = os.path.join(ASSETS, "scripts", "extract.py")
    spec = importlib.util.spec_from_file_location("extract_mut", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def normval(v):
    if v is None:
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
    os.makedirs(CSV_DIR, exist_ok=True)
    html = get_html()
    docs = docs_nuevos(html)
    print(f"Documentos SNIFA nuevos (> {CORTE}): {len(docs)}")
    for d in docs:
        print("  ", d)

    m = cargar_extract()
    rows_out = []
    for fecha, title, doc_id in docs:
        # Siempre se consulta la URL y se reprocesa el documento
        zpath = descargar(doc_id)
        if not zpath:
            print(f"  {doc_id}: fallo descarga, se omite")
            continue
        pdfs = extraer(doc_id, zpath)
        if zpath and os.path.exists(zpath):
            os.remove(zpath)
            print(f"    zip eliminado: {zpath}")
        print(f"  {doc_id}: {len(pdfs)} reportes 'Reporte diario MUT'")
        for pdf in pdfs:
            if pdf.lower().endswith(".txt"):
                txt = pdf
            else:
                txt = pdf_a_txt(pdf)
                if os.path.exists(pdf):
                    os.remove(pdf)
            text = open(txt, encoding="utf-8", errors="ignore").read()
            res = m.extract_report(text)
            fecha_iso = res.get("fecha_reporte")

            def add_points(dict_pts):
                for pun, pd in dict_pts.items():
                    inicio = pd.get("fecha_hora_muestreo", "") or ""
                    hora = ""
                    if " " in inicio:
                        hora = inicio.split(" ")[1][:5]
                    fecha_h = inicio.split(" ")[0] if inicio else fecha_iso
                    fh = fecha_h
                    if re.match(r"\d{2}-\d{2}-\d{4}", fecha_h):
                        dd, mm, yy = fecha_h.split("-")
                        fh = f"{yy}-{mm}-{dd}"
                    for pname, pval in pd.items():
                        if pname in ("fecha_hora_muestreo", "informe_etfa"):
                            continue
                        code = PARAM_MAP.get(pname)
                        if not code:
                            continue
                        nv = normval(pval)
                        if nv is None:
                            continue
                        if isinstance(nv, str) and nv.startswith("<"):
                            indic = "<"
                            val = nv[1:]
                        else:
                            indic = "="
                            val = nv
                        rows_out.append({
                            "punto": pun,
                            "fecha": fh,
                            "hora": hora,
                            "parametro": code,
                            "nombre": PARAM_NOMBRE.get(code, pname),
                            "grupo": "laboratorio" if code not in ("ph",) else "terreno",
                            "valor": val,
                            "indicador": indic,
                            "unidad": PARAM_UNIDAD.get(code, ""),
                            "informe": pd.get("informe_etfa", ""),
                            "documento": doc_id,
                            "archivo": os.path.basename(pdf),
                            "conflicto": "0",
                            "fuente": "SNIFA",
                        })

            add_points(res.get("medida_3_rios") or {})
            for bloque in res.get("medida_3_adicionales") or []:
                add_points(bloque.get("puntos") or {})
            m2 = res.get("medida_2") or {}
            for param_name, c in PARAM_MAP.items():
                for suffix, sigla in (("_pls_afuente", "PLS afluente"),
                                      ("_efluente_neutralizado", "Efluente neutralizado")):
                    key = param_name + suffix
                    if key not in m2:
                        continue
                    nv = normval(m2[key])
                    if nv is None:
                        continue
                    if isinstance(nv, str) and nv.startswith("<"):
                        indic, val = "<", nv[1:]
                    else:
                        indic, val = "=", nv
                    inf_key = "informe_etfa_pls" if suffix == "_pls_afuente" else "informe_etfa_efluente"
                    rows_out.append({
                        "punto": sigla, "fecha": fecha_iso, "hora": "",
                        "parametro": c, "nombre": PARAM_NOMBRE.get(c, param_name),
                        "grupo": "laboratorio", "valor": val,
                        "indicador": indic, "unidad": PARAM_UNIDAD.get(c, ""),
                        "informe": m2.get(inf_key, ""),
                        "documento": doc_id, "archivo": os.path.basename(pdf),
                        "conflicto": "0", "fuente": "SNIFA",
                    })

        # Limpieza: eliminar los PDF del anexo ya extraídos/parseados
        for root, _, fs in os.walk(WORK):
            for f in fs:
                if f.lower().endswith(".pdf"):
                    try:
                        os.remove(os.path.join(root, f))
                    except OSError:
                        pass

    seen = set()
    rows = []
    for r in rows_out:
        k = (r["punto"], r["fecha"], r["parametro"], str(r["valor"]), r["documento"])
        if k in seen:
            continue
        seen.add(k)
        rows.append(r)

    fieldnames = ["punto", "fecha", "hora", "parametro", "nombre", "grupo", "valor",
                   "indicador", "unidad", "informe", "documento", "archivo",
                   "conflicto", "fuente"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print(f"\nCSV SNIFA lane escrito: {OUT_CSV} ({len(rows)} filas)")
    fechas = sorted({r["fecha"] for r in rows})
    print("fechas:", fechas)
    return OUT_CSV


if __name__ == "__main__":
    main()
