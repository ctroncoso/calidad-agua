# Documentación del Pipeline de Calidad de Agua

## Resumen general

Este pipeline integra datos de calidad de agua de dos fuentes oficiales chilenas:

- **SNIFA** (SMA): Reportes diarios MUT de la mina Los Bronces (Anglo American) — medida 3 (ríos y esteros).
- **SNIAQA** (MOP/DGA): Informes de ensayo de laboratorio ambiental de la Red NSCA (calidad de aguas DGA).

El flujo es: **descarga → extracción → unificación → mapeo de nombres/coordenadas → tabla de parámetros → CSV final → JSON para el mapa**.

## Estructura de directorios

```
agua-mapa/
├── scripts/           # 11 scripts del pipeline (ejecutables)
├── assets/            # Datos persistentes del pipeline (csv, json, tablas)
│   ├── csv/           # CSVs intermedios y finales
│   ├── snifa/         # Trabajo SNIFA: HTML ficha, ZIPs, PDF/TXT por informe
│   ├── sniaqa/        # Trabajo SNIAQA: PDF/TXT temporales
│   ├── tabla_conversion_parametros.csv
│   ├── tabla_puntos_coordenadas.csv
│   ├── mapeo_nombres_puntos.csv
│   ├── puntos_georeferenciados_final.csv
│   ├── dga_estaciones.json
│   └── sniaqa_informes.json
├── doc/               # Documentación y reportes
├── tmp/               # Trabajo/investigación (gitignorado)
├── index.html         # Mapa Leaflet (GitHub Pages)
├── datos_mapa.json    # JSON final consumido por index.html
└── serve.py           # Servidor local para desarrollo
```

## Ejecución

```bash
# Ejecución completa del pipeline
python3 scripts/pipeline.py

# Servidor local para probar el mapa
python3 serve.py
# -> http://localhost:8000
```

---

## Scripts del pipeline (orden de ejecución)

### 1. `pipeline.py` — Orquestador principal

**Función:** Ejecuta todos los pasos secuencialmente. Verifica existencia de archivos antes de regenerar (idempotencia parcial).

```python
# Pasos (en orden):
1. lane_snifa.py         # Descarga y extrae SNIFA
2. lane_sniaqa.py        # Descarga y extrae SNIAQA
3. unificar.py           # Une CSV de ambos carriles
4. mapear_nombres.py     # Normaliza nombres de puntos (tabla canónica)
5. mapear_coordenadas.py # Asigna coordenadas (tabla + fallback DGA/original)
6. mapear_bna_coords.py  # Enriquece con catálogo DGA (BNA → UTM → lat/lon)
7. csv_final.py          # CSV consolidado con todas las columnas finales
8. csv_a_json.py         # Genera datos_mapa.json para el mapa
```

**Uso:** `python3 scripts/pipeline.py`

---

### 2. `lane_snifa.py` — Carril SNIFA (Los Bronces)

**Función:** Descarga la ficha SNIFA 536, detecta informes nuevos, descarga ZIPs, extrae PDFs, convierte a TXT con `pdftotext`, parsea "Reporte Diario MUT" (medida 3), y genera `assets/csv/snifa_lane.csv`.

**Entradas:**
- URL ficha: `https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536`
- Caché HTML: `assets/snifa/snifa_536.html` (siempre se re-consulta)
- ZIPs: `assets/snifa/zips/anexo_<doc_id>.zip` (se eliminan tras extraer)

**Salida:** `assets/csv/snifa_lane.csv` (columnas: punto, fecha, hora, parametro, nombre, grupo, valor, indicador, unidad, informe, documento, archivo, conflicto, fuente)

**Idempotencia:** Re-descarga siempre la ficha HTML; salta ZIP si ya existe; re-procesa PDFs/TXTs cada vez (para capturar correcciones).

**Parámetros mapeados:** pH, Mn total/disuelto, As, Cd, Fe, Cu, Mo (+ medida 2: PLS afluente / Efluente neutralizado).

---

### 3. `lane_sniaqa.py` — Carril SNIAQA (DGA/MOP)

**Función:** Consulta la API SNIAQA `https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/datos/informes.json`, detecta informes nuevos (vs `assets/sniaqa_informes.json`), descarga PDF, extrae texto con `pdftotext`, parsea tabla de resultados, y genera `assets/csv/sniaqa_lane.csv`.

**Entradas:**
- API JSON: lista de informes con metadatos (número, fecha, estado, URL PDF)
- Caché informes: `assets/sniaqa_informes.json` (actualizado en cada corrida)
- PDFs temporales: `assets/sniaqa/_tmp_sniaqa.pdf` / `_tmp_sniaqa.txt` (se eliminan tras extraer)

**Salida:** `assets/csv/sniaqa_lane.csv` (misma estructura que SNIFA lane)

**Idempotencia:** Saltos si informe ya está en `sniaqa_informes.json` con `procesado=true`. Si hay informe nuevo, descarga PDF → extrae → elimina PDF → actualiza caché.

**Formato PDF esperado:** `https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20{NNN}-{AA}.pdf`

---

### 4. `unificar.py` — Unión de carriles

**Función:** Lee `snifa_lane.csv` y `sniaqa_lane.csv`, concatena, deduplica (clave: punto+fecha+parametro+valor+documento), y escribe `assets/csv/datos_unificados.csv`.

**Salida:** CSV unificado sin duplicados.

---

### 5. `mapear_nombres.py` — Normalización de nombres de puntos

**Función:** Aplica la tabla canónica `assets/mapeo_nombres_puntos.csv` (80 mapeos: `nombre_actual → nombre_original`) para unificar variantes de escritura entre SNIFA/SNIAQA y el JSON original.

**Entradas:**
- `assets/csv/datos_unificados.csv`
- `assets/mapeo_nombres_puntos.csv` (columna: nombre_actual, nombre_original)

**Salida:** `assets/csv/datos_mapeados.csv` con columna `punto` normalizada.

**Nota:** La tabla se construyó comparando el JSON original (commit 98b6628) contra los nombres crudos de las fuentes.

---

### 6. `mapear_coordenadas.py` — Asignación de coordenadas

**Función:** Asigna lat/lon a cada punto usando tres fuentes en orden de prioridad:
1. `assets/tabla_puntos_coordenadas.csv` (punto → lat, lon, bna, cauce) — coordenadas validadas manualmente.
2. `assets/puntos_georeferenciados_final.csv` (fallback: punto → lat, lon).
3. `assets/datos_mapa_original_commit.json` (fallback final: lat/lon del JSON original).

**Entradas:**
- `assets/csv/datos_mapeados.csv`
- `assets/tabla_puntos_coordenadas.csv`
- `assets/puntos_georeferenciados_final.csv`
- `assets/datos_mapa_original_commit.json`

**Salida:** `assets/csv/datos_con_coords.csv` (agrega columnas latitud, longitud, bna, cauce).

---

### 7. `mapear_bna_coords.py` — Enriquecimiento con catálogo DGA oficial

**Función:** Para puntos con BNA real (no ficticios 99XXX-0), consulta el catálogo oficial DGA:
- Local: `assets/dga_estaciones.json` (543 estaciones, dump del servicio ArcGIS)
- Remoto: `https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0` (capas 0/6, campos COD_BNA, NOMBRE, ESTE_84, NORTE_84 — UTM zona 19S, wkid 32719)

Convierte UTM → lat/lon con `pyproj` (EPSG:32719 → EPSG:4326), guarda caché en `assets/csv/dga_bna_cache.json`, y actualiza `datos_con_coords.csv` con las coordenadas oficiales.

**Entradas:**
- `assets/csv/datos_con_coords.csv`
- `assets/dga_estaciones.json`
- `assets/csv/dga_bna_cache.json` (caché persistente)

**Salida:** `assets/csv/datos_con_coords.csv` actualizado (coordenadas DGA oficiales).

**BNAs ficticios (99XXX-0):** No se consultan; se mantienen coordenadas de `tabla_puntos_coordenadas.csv` (asignación manual para canales/bidones).

---

### 8. `csv_final.py` — CSV final consolidado

**Función:** Lee `datos_con_coords.csv`, aplica la tabla de conversión de parámetros (`parametros_tabla.py`), normaliza unidades, agrupa y escribe `assets/csv/datos_final.csv`.

**Entradas:**
- `assets/csv/datos_con_coords.csv`
- `assets/tabla_conversion_parametros.csv` (claves canónicas: al, as, ca+2, mg+2, na+, k+, cl-, so4, n-no3, p-po4, etc.)

**Salida:** `assets/csv/datos_final.csv` (columnas finales: punto, fecha, hora, parametro_canonico, nombre_completo, grupo, valor, indicador, unidad, fuente, bna, latitud, longitud, cauce, informe, documento).

---

### 9. `parametros_tabla.py` — Módulo de conversión de parámetros

**Función:** Módulo compartido (no ejecutable directo) que carga `tabla_conversion_parametros.csv` y expone:
- `PARAM_TABLE`: dict `clave_cruda → {canonico, nombre_completo, grupo, unidad}`
- `canon_param(key)`: normaliza clave a forma canónica (lowercase, sin espacios)
- `get_param_info(canon)`: retorna dict con nombre_completo, grupo, unidad

**Tabla:** 44 parámetros, 4 grupos (generales, iones, metales, disueltos). Labels tipo "Arsénico (As)", "Manganeso disuelto (Mn)" con abreviatura entre paréntesis.

---

### 10. `csv_a_json.py` — Generación de datos_mapa.json

**Función:** Convierte `datos_final.csv` al formato JSON consumido por `index.html`.

**Estructura JSON de salida:**
```json
{
  "meta": { "n_total": 100, "n_con_coord": 64, "n_sin_coord": 36,
            "n_mediciones": 4679, "n_muestras": 248, "n_fechas": 38,
            "fuentes": {"SNIFA": 774, "SNIAQA": 3905},
            "center": [-33.537207, -70.673488] },
  "params": { "canonico": {"label": "Arsénico (As)", "unit": "mg/L", "grupo": "metales"}, ... },
  "groups": [ {"name": "generales", "params": [...]}, ... ],
  "points": { "NOMBRE_PUNTO": { "lat": ..., "lon": ..., "fuente": "SNIFA|SNIAQA", "bna": "...", "cauce": "Río|Canal", "pdata": { "d": ["2026-12-10", ...], "v": { "param": [val, ...] } } }, ... },
  "geojson": { "type": "FeatureCollection", "features": [ { "type": "Feature", "properties": {...}, "geometry": { "type": "Point", "coordinates": [lon, lat] } }, ... ] },
  "sin_coord": [ {"punto": "...", "bna": "...", "cauce": "...", "fuente": "...", "nota": "..."} , ... ]
}
```

**Color de marcadores:** Derivado de `fuente` (SNIFA → `#e63946`, SNIAQA → `#1e90ff`).

**Salida:** `datos_mapa.json` (raíz del proyecto, consumido por `index.html` via `fetch()`).

---

### 11. `extract.py` — Módulo de extracción de PDF (SNIFA)

**Función:** Parser especializado para "Reporte Diario MUT" (medida 3 y medida 2). Extrae: punto, fecha/hora muestreo, parámetros con valores/indicadores/unidades, informe ETFA. Usado exclusivamente por `lane_snifa.py`.

---

## Archivos de datos clave en `assets/`

| Archivo | Descripción |
|---------|-------------|
| `tabla_conversion_parametros.csv` | 44 parámetros: clave_cruda, canonico, nombre_completo, grupo, unidad |
| `tabla_puntos_coordenadas.csv` | Puntos con coordenadas validadas manualmente (punto, latitud, longitud, bna, cauce) |
| `mapeo_nombres_puntos.csv` | 80 mapeos: nombre_actual → nombre_original (JSON original) |
| `puntos_georeferenciados_final.csv` | Fallback de coordenadas (punto, lat, lon) |
| `dga_estaciones.json` | Catálogo DGA 543 estaciones (GeoJSON: COD_BNA, NOMBRE, ESTE_84, NORTE_84) |
| `sniaqa_informes.json` | Caché de informes SNIAQA procesados (número, fecha, procesado=true/false) |

---

## Flujo de datos (resumen visual)

```
SNIFA (Ficha 536)          SNIAQA (API informes)
      │                          │
      ▼                          ▼
lane_snifa.py              lane_sniaqa.py
      │                          │
      ▼                          ▼
snifa_lane.csv           sniaqa_lane.csv
      └──────────┬─────────────┘
                 ▼
          unificar.py
                 │
                 ▼
          datos_unificados.csv
                 │
                 ▼
        mapear_nombres.py  (tabla mapeo_nombres_puntos.csv)
                 │
                 ▼
          datos_mapeados.csv
                 │
                 ▼
       mapear_coordenadas.py (tabla_puntos_coordenadas.csv + fallbacks)
                 │
                 ▼
          datos_con_coords.csv
                 │
                 ▼
      mapear_bna_coords.py (DGA catálogo local/remoto + pyproj)
                 │
                 ▼
          datos_con_coords.csv (actualizado)
                 │
                 ▼
           csv_final.py (tabla_conversion_parametros.csv)
                 │
                 ▼
           datos_final.csv
                 │
                 ▼
          csv_a_json.py
                 │
                 ▼
         datos_mapa.json  ← index.html (Leaflet)
```

---

## Notas operativas

- **Idempotencia:** `lane_snifa.py` siempre re-consulta la ficha HTML; `lane_sniaqa.py` salta si informe ya procesado. PDFs/ZIPs se eliminan tras extraer para ahorrar espacio.
- **BNA ficticios (99XXX-0):** Canales/bidones sin BNA oficial. Coordenadas solo via `tabla_puntos_coordenadas.csv` (asignación manual).
- **Puntos sin coordenada:** 36 en JSON actual → listados en `sin_coord` y `PUNTOS_SIN_COORDENADA_REGISTRO.md`.
- **Actualización de datos:** Ejecutar `python3 scripts/pipeline.py` tras nuevos informes en SNIFA/SNIAQA. El JSON se regenera completo.
- **Visualización:** `python3 serve.py` → `http://localhost:8000` (requiere servidor por `fetch()` del JSON).

---

## Historial de versiones

Ver commits en rama `dev` para trazabilidad completa de decisiones:
- Fusión de variantes NSCA / Incidencia Ambiental (Yerba Loca, Mapocho en el Monte)
- Corrección coordenadas DGA oficiales (BNA 05721002-8, 05737020-3, etc.)
- Validación BNA 05742002-2 con Res. Exenta 3606/2026
- Reorganización proyecto: `scripts/`, `assets/`, `doc/`, `tmp/`, `old/`