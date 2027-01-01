# Dependencias del pipeline - agua-mapa/

Registro de scripts y archivos de datos del pipeline de reconstrucción de
`datos_mapa.json`. Los scripts viven en `scripts/` (exclusivamente `.py`) y se
ejecutan con `python3 scripts/pipeline.py` desde la carpeta `agua-mapa/`. Los
archivos de datos (CSV/JSON, entradas y generados) viven en `assets/`.

## Scripts del pipeline (en orden de ejecución)

| Paso | Script | Salida |
|------|--------|--------|
| 1 | `scripts/lane_snifa.py` | Carril SNIFA (ficha 536) → `assets/csv/snifa_lane.csv` |
| 2 | `scripts/lane_sniaqa.py` | Carril SNIAQA (API informes) → `assets/csv/sniaqa_lane.csv` |
| 3 | `scripts/unificar.py` | `assets/csv/datos_unificados.csv` |
| 4 | `scripts/mapear_nombres.py` | `assets/csv/datos_mapeados.csv` |
| 5 | `scripts/mapear_coordenadas.py` | `assets/csv/datos_con_coords.csv` |
| 6 | `scripts/mapear_bna_coords.py` | actualiza `assets/csv/datos_con_coords.csv` con BNA reales |
| 7 | `scripts/csv_final.py` | `assets/csv/datos_final.csv` |
| 8 | `scripts/csv_a_json.py` | `datos_mapa.json` |

`scripts/pipeline.py` ejecuta los 8 pasos secuencialmente. Cada script define sus
rutas con `os.path.dirname(os.path.abspath(__file__))`, por tanto son
independientes del directorio desde el que se invoquen. Los datos se leen/escriben
bajo `assets/`.

## Dependencias de archivo (entradas del pipeline)

- `scripts/parametros_tabla.py` — conversión canónica de parámetros (usado por `csv_final.py`)
- `assets/tabla_conversion_parametros.csv` — tabla de conversión (44 parámetros, 4 grupos)
- `assets/tabla_puntos_coordenadas.csv` — punto → latitud/longitud (fuente 1 de coordenadas)
- `assets/puntos_georeferenciados_final.csv` — puntos georeferenciados manualmente (fuente 2)
- `assets/datos_mapa_original_commit.json` — JSON del commit original (fuente 3 de coordenadas)
- `assets/mapeo_nombres_puntos.csv` — mapeo nombre actual → nombre oficial
- `assets/sniaqa_informes.json` — estado de informes SNIAQA ya procesados (se actualiza desde la API)
- `assets/dga_estaciones.json` — catálogo DGA local (COD_BNA, UTM 19S); usado por `mapear_bna_coords.py`, con fallback al servicio ArcGIS remoto
- `assets/snifa/` — carpeta de trabajo SNIFA (HTML caché de la ficha 536, ZIP, PDF y TXT por informe; ignorada en Git)
- `assets/sniaqa/` — carpeta de trabajo SNIAQA (PDF y TXT temporales por informe; ignorada en Git)

## Salidas

- `assets/csv/datos_final.csv` — CSV final: 1 fila por medición, con `latitud`/`longitud` cuando hay coordenada
- `datos_mapa.json` — JSON canónico (`meta`, `params`, `groups`, `points`, `geojson`, `sin_coord`) consumido por `index.html`

## Qué va en `old/`

Archivos y scripts que no son usados por el pipeline ni por `index.html` (pasos
antiguos `01_`…`09_`, `descargar_sniaqa_pdfs.py`, `integrar_snifa.py`,
`make_mapa_html.py`, prototipos, bak, CSVs de trabajo, `snifa_data/`).
Se conserva la ruta relativa original dentro de `old/`.

## `.gitignore`

Se excluyen de GitHub: `old/`, las fuentes grandes bajo
`agua-mapa-sources/data_source/{zip,extracted,pdfs,graficos}/`, `*.pdf`,
`__pycache__/`, `*.bak*` y `datos_mapa.js`. Los archivos generados bajo
`assets/csv/` y `assets/snifa_nuevos/` también se ignoran (se regeneran con el
pipeline), conservando solo los archivos de entrada base en `assets/`. El resto
del proyecto (incluido `datos_mapa.json` y `index.html`) sí se sube en la rama
`main`. La rama `dev` se mantiene local.

## Variables de entorno / redes

- `lane_snifa.py`: lee `https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536`
- `lane_sniaqa.py`: lee `https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/datos/informes.json`
- `mapear_bna_coords.py`: consulta (fallback) `https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0`

## Verificación

`python3 scripts/pipeline.py` debe terminar con "Pipeline completado
exitosamente" y regenerar `datos_mapa.json` equivalente a
`assets/csv/datos_final.csv`.
