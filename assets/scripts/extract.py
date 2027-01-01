#!/usr/bin/env python3
"""Parser de mediciones de calidad de agua de reportes MUT - procesa cualquier directorio de PDFs/txts."""
import re, json, os, sys, subprocess, tempfile, shutil

PARAMS = ["pH", "Manganeso total", "Manganeso disuelto", "Arsénico", "Cadmio", "Hierro", "Cobre", "Molibdeno"]
PARAM_SINGLE = ["pH", "Arsénico", "Cadmio", "Hierro", "Cobre", "Molibdeno"]
PARAM_DOUBLE = ["Manganeso total", "Manganeso disuelto"]
RIO_PUNTOS = ["SF-VTO", "SF-PMS", "SF-AYL", "YL-ASF", "RM-LA"]

COMMON_WORDS = {
    'Tabla', 'Resultados', 'aguas', 'superficiales', 'puntos', 'adicionales',
    'Acta', 'diciembre', 'RCA', 'N', 'Fuente', 'Informes', 'ETFA', 'Laboratorio',
    'CEA', 'Respaldos', 'Anexo', 'Calidad', 'Superficial', 'MUT', 'Res', 'SMA',
    'Diario', 'Reporte', 'de', 'y', 'en', 'la', 'los', 'para', 'con', 'por',
    'un', 'una', 'se', 'que', 'ha', 'han', 'más', 'menos', 'del', 'Al',
    'Parámetro', 'Unidad', 'Fecha', 'hora', 'muestreo', 'informe', 'PLS',
    'Efluente', 'neutralizado', 'afuente', 'SF', 'Medición', 'Caracterización',
    'Río', 'Estero', 'San', 'Francisco', 'Yerba', 'Loca', 'Mapocho', 'Almendros',
    'Piedra', 'Túnel', 'Ortiga', 'Paso', 'Marchant', 'antes', 'junta', 'con'
}

def to_num(s):
    if s is None:
        return None
    s = s.strip()
    if s == "" or s == "-":
        return None
    neg = s.startswith("<")
    s2 = s[1:] if neg else s
    try:
        v = float(s2.replace(",", "."))
        s_out = f"{v:.6f}".rstrip("0").rstrip(".")
        return ("<" + s_out) if neg else s_out
    except ValueError:
        return None

def numeric_values(tokens):
    return [v for t in tokens if (v := to_num(t)) is not None]

def starts_with_param(cells):
    if not cells:
        return None
    if cells[0] in PARAM_SINGLE:
        return cells[0]
    if len(cells) >= 2 and (cells[0] + " " + cells[1]) in PARAM_DOUBLE:
        return cells[0] + " " + cells[1]
    return None

def find_point_names(block_text):
    candidates = re.findall(r'\b[A-Za-z][A-Za-z0-9-]+\b', block_text)
    puntos = []
    seen = set()
    for n in candidates:
        if n in COMMON_WORDS or n in seen:
            continue
        if '-' in n or any(c.isdigit() for c in n):
            seen.add(n)
            puntos.append(n)
    return puntos

def find_table_blocks(lines):
    blocks = []
    starts = []
    for i, line in enumerate(lines):
        if re.match(r"\s*Tabla\s+\d+\.", line):
            starts.append(i)
    for idx, start_i in enumerate(starts):
        end_i = len(lines)
        for j in range(start_i + 1, len(lines)):
            if (re.match(r"\s*Tabla\s+\d+\.", lines[j]) or
                lines[j].strip().startswith("Fuente:") or
                "\x0c" in lines[j]):
                end_i = j
                break
        blocks.append((start_i, end_i))
    return blocks

def extract_report(text, fecha_override=None):
    lines = [l.rstrip() for l in text.split("\n")]
    resultado = {
        "fecha_reporte": None,
        "numero_reporte": None,
        "medida_2": {},
        "medida_3_rios": {},
        "medida_3_adicionales": [],
    }

    m_fecha = re.search(r"Fecha:\s*(\d{2}/\d{2}/\d{4})", text)
    if m_fecha:
        d, m, y = m_fecha.group(1).split("/")
        resultado["fecha_reporte"] = f"{y}-{m}-{d}"
    elif fecha_override:
        resultado["fecha_reporte"] = fecha_override

    m_num = re.search(r"reporte diario N[°º]\s*(\d+)", text, re.IGNORECASE)
    resultado["numero_reporte"] = m_num.group(1) if m_num else None

    blocks = find_table_blocks(lines)

    for start_i, end_i in blocks:
        block = lines[start_i:end_i]
        block_text = " ".join(block)

        is_medida2 = ("PLS afluente" in block_text or "Efluente neutralizado" in block_text)
        puntos_rios_encontrados = [p for p in RIO_PUNTOS if p in block_text]
        puntos_ad_encontrados = find_point_names(block_text)
        puntos_ad_encontrados = [p for p in puntos_ad_encontrados if p not in RIO_PUNTOS]

        if is_medida2:
            n_cols = 2
            for i, line in enumerate(block):
                cells = line.split()
                param = starts_with_param(cells)
                if not param:
                    continue
                start_idx = 1 if param in PARAM_SINGLE else 2
                tokens = cells[start_idx:]
                vals = numeric_values(tokens)
                if len(vals) < n_cols and i + 1 < len(block):
                    next_cells = block[i + 1].split()
                    next_param = starts_with_param(next_cells)
                    if next_param is None:
                        vals.extend(numeric_values(next_cells))
                if len(vals) < n_cols and i > 0:
                    prev_cells = block[i - 1].split()
                    prev_param = starts_with_param(prev_cells)
                    if prev_param is None:
                        vals = numeric_values(prev_cells) + vals
                if len(vals) >= 1:
                    resultado["medida_2"][param + "_pls_afuente"] = vals[0]
                if len(vals) >= 2:
                    resultado["medida_2"][param + "_efluente_neutralizado"] = vals[1]

            fechas = re.findall(r"(\d{2}-\d{2}-\d{4}\s+\d{2}:\d{2})", block_text)
            informes = re.findall(r"(\d{5}-\d+/2026\.\d)", block_text)
            if len(informes) < 2:
                informes2 = re.findall(r"(\d{5})\s*-\s*\n?\s*(\d+/2026\.\d)", block_text)
                if informes2:
                    informes = [a + "-" + b for a, b in informes2]
            if len(fechas) >= 2:
                resultado["medida_2"]["fecha_hora_muestreo_pls"] = fechas[0]
                resultado["medida_2"]["fecha_hora_muestreo_efluente"] = fechas[1]
            if len(informes) >= 2:
                resultado["medida_2"]["informe_etfa_pls"] = informes[0]
                resultado["medida_2"]["informe_etfa_efluente"] = informes[1]

        elif puntos_rios_encontrados:
            puntos = puntos_rios_encontrados
            n_cols = len(puntos)
            res_puntos = {p: {} for p in puntos}
            for i, line in enumerate(block):
                cells = line.split()
                param = starts_with_param(cells)
                if not param:
                    continue
                start_idx = 1 if param in PARAM_SINGLE else 2
                tokens = cells[start_idx:]
                vals = numeric_values(tokens)
                if len(vals) < n_cols and i + 1 < len(block):
                    next_cells = block[i + 1].split()
                    next_param = starts_with_param(next_cells)
                    if next_param is None:
                        vals.extend(numeric_values(next_cells))
                if len(vals) < n_cols and i > 0:
                    prev_cells = block[i - 1].split()
                    prev_param = starts_with_param(prev_cells)
                    if prev_param is None:
                        vals = numeric_values(prev_cells) + vals
                for j, p in enumerate(puntos):
                    if j < len(vals):
                        res_puntos[p][param] = vals[j]
            fechas = re.findall(r"(\d{2}-\d{2}-\d{4})", block_text)
            horas = re.findall(r"(\d{2}:\d{2})", block_text)
            informes = re.findall(r"(\d{5}-\d+/2026\.\d)", block_text)
            if len(informes) < len(puntos):
                informes2 = re.findall(r"(\d{5})\s*-\s*\n?\s*(\d+/2026\.\d)", block_text)
                if informes2:
                    informes = [a + "-" + b for a, b in informes2]
            for j, p in enumerate(puntos):
                if j < len(fechas) and j < len(horas):
                    res_puntos[p]["fecha_hora_muestreo"] = fechas[j] + " " + horas[j]
                elif j < len(fechas):
                    res_puntos[p]["fecha_hora_muestreo"] = fechas[j]
                if j < len(informes):
                    res_puntos[p]["informe_etfa"] = informes[j]
            resultado["medida_3_rios"] = res_puntos

        elif puntos_ad_encontrados:
            puntos = puntos_ad_encontrados
            n_cols = len(puntos)
            res_puntos = {p: {} for p in puntos}
            for i, line in enumerate(block):
                cells = line.split()
                param = starts_with_param(cells)
                if not param:
                    continue
                start_idx = 1 if param in PARAM_SINGLE else 2
                tokens = cells[start_idx:]
                vals = numeric_values(tokens)
                if len(vals) < n_cols and i + 1 < len(block):
                    next_cells = block[i + 1].split()
                    next_param = starts_with_param(next_cells)
                    if next_param is None:
                        vals.extend(numeric_values(next_cells))
                if len(vals) < n_cols and i > 0:
                    prev_cells = block[i - 1].split()
                    prev_param = starts_with_param(prev_cells)
                    if prev_param is None:
                        vals = numeric_values(prev_cells) + vals
                for j, p in enumerate(puntos):
                    if j < len(vals):
                        res_puntos[p][param] = vals[j]
            fechas = re.findall(r"(\d{2}-\d{2}-\d{4})", block_text)
            horas = re.findall(r"(\d{2}:\d{2})", block_text)
            informes = re.findall(r"(\d{5}-\d+/2026\.\d)", block_text)
            if len(informes) < len(puntos):
                informes2 = re.findall(r"(\d{5})\s*-\s*\n?\s*(\d+/2026\.\d)", block_text)
                if informes2:
                    informes = [a + "-" + b for a, b in informes2]
            for j, p in enumerate(puntos):
                if j < len(fechas) and j < len(horas):
                    res_puntos[p]["fecha_hora_muestreo"] = fechas[j] + " " + horas[j]
                elif j < len(fechas):
                    res_puntos[p]["fecha_hora_muestreo"] = fechas[j]
                if j < len(informes):
                    res_puntos[p]["informe_etfa"] = informes[j]
            resultado["medida_3_adicionales"].append({"puntos": res_puntos})

    return resultado

def pdfs_to_text(pdf_dir, out_dir):
    """Convierte todos los PDFs en pdf_dir a archivos .txt en out_dir usando pdftotext."""
    os.makedirs(out_dir, exist_ok=True)
    results = {}
    for fname in sorted(os.listdir(pdf_dir)):
        if not fname.lower().endswith(".pdf"):
            continue
        pdf_path = os.path.join(pdf_dir, fname)
        txt_path = os.path.join(out_dir, fname[:-4] + ".txt")
        try:
            subprocess.run(["pdftotext", "-layout", pdf_path, txt_path],
                         check=True, capture_output=True, timeout=30)
            results[fname] = txt_path
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, FileNotFoundError) as e:
            print(f"ADVERTENCIA: no se pudo convertir {fname}: {e}", file=sys.stderr)
    return results

def main():
    input_dir = sys.argv[1] if len(sys.argv) > 1 else None
    output_file = sys.argv[2] if len(sys.argv) > 2 else None

    if not input_dir:
        print("Uso: extract.py <directorio_con_pdfs_o_texts> [archivo_salida.json]", file=sys.stderr)
        sys.exit(1)

    # Si no existe output_file, crear uno vacío
    if output_file and os.path.exists(output_file):
        with open(output_file, encoding="utf-8") as f:
            all_data = json.load(f)
    else:
        all_data = {}

    # Determinar si el directorio tiene PDFs o ya tiene TXTs
    has_pdfs = any(f.lower().endswith(".pdf") for f in os.listdir(input_dir))

    if has_pdfs:
        tmpdir = tempfile.mkdtemp(prefix="water_reports_txt_")
        try:
            txt_files = pdfs_to_text(input_dir, tmpdir)
            process_dir = tmpdir
        except Exception as e:
            print(f"Error convirtiendo PDFs: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        process_dir = input_dir
        txt_files = {}
        for f in sorted(os.listdir(process_dir)):
            if f.lower().endswith(".txt"):
                txt_files[f] = os.path.join(process_dir, f)

    for fname, fpath in sorted(txt_files.items()):
        with open(fpath, encoding="utf-8", errors="replace") as f:
            text = f.read()
        resultado = extract_report(text)

        # Usar la fecha detectada como clave
        fecha = resultado.get("fecha_reporte")
        if not fecha:
            # Intentar extraer fecha del nombre de archivo
            m = re.search(r"(\d{4}-\d{2}-\d{2})", fname)
            fecha = m.group(1) if m else fname

        if fecha in all_data:
            # Merge: no sobrescribir datos existentes, solo agregar lo que falte
            existing = all_data[fecha]
            for key in ["medida_2", "medida_3_rios", "medida_3_adicionales"]:
                if key == "medida_2" and resultado[key]:
                    for k, v in resultado[key].items():
                        if k not in existing[key]:
                            existing[key][k] = v
                elif key == "medida_3_rios" and resultado[key]:
                    for k, v in resultado[key].items():
                        if k not in existing[key]:
                            existing[key][k] = v
                elif key == "medida_3_adicionales" and resultado[key]:
                    existing[key].extend(resultado[key])
            if not existing.get("numero_reporte") and resultado.get("numero_reporte"):
                existing["numero_reporte"] = resultado["numero_reporte"]
        else:
            all_data[fecha] = resultado

    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
        print(f"Guardado: {output_file} ({len(all_data)} fechas)")
    else:
        print(json.dumps(all_data, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()