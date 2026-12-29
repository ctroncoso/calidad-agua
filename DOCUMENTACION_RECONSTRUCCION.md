# Documento de Reconstrucción: Puntos Georeferenciados y Lab Measurements

## Propósito

Este documento sirve como hoja de ruta para reconstruir los archivos `puntos_georeferenciados_final.csv` y `lab_measurements_tidy.csv` desde cero, y para compararlos contra `datos_mapa.json` detectando inconsistencias.

**⚠️ Advertencia:** Los archivos fuente originales fueron eliminados accidentalmente el 2026-12-28 durante una limpieza de la carpeta `agua-mapa/`. Este documento recopila todo el contexto acumulado para permitir su reconstrucción.

---

## 1. Arquitectura General del Proyecto

```
agua-mapa/
├── prototipo_index.html          # HTML principal (Leaflet, mapa full-page, sidebar, topbar)
├── datos_mapa.json               # Datos dinámicos (cargados por fetch())
├── datos_mapa.js                 # Fallback window.MAPA_DATA para file://
├── serve.py                      # Servidor local python (puerto 8000)
├── make_mapa_html.py             # Genera datos_mapa.json/js desde CSV fuentes
├── integrar_snifa.py             # Integra puntos SNIFA en datos_mapa.json
├── puntos_georeferenciados_final.csv  # [PERDIDO] Puntos con coordenadas geográficas
├── lab_measurements_tidy.csv     # [PERDIDO] Mediciones tidy SNIAQA
└── snifa_data/                   # [PERDIDO] Datos fuente SNIFA (536 fichas)
```

**Flujo de generación:**
```
puntos_georeferenciados_final.csv + lab_measurements_tidy.csv
    → make_mapa_html.py → datos_mapa.json + datos_mapa.js + mapa_puntos_muestreo.html
snifa_data/sma_puntos.json + snifa_data/sma_mediciones.csv
    → integrar_snifa.py → datos_mapa.json (merge con puntos SNIFA)
```

---

## 2. Estructura de `puntos_georeferenciados_final.csv`

### Columnas (11, exactas)

| # | Columna | Descripción | Ejemplo |
|---|---------|-------------|---------|
| 1 | `punto_normalizado` | Nombre normalizado del punto (sin coma inicial, comienza con letra) | `rio san francisco antes estero yerba loca` |
| 2 | `estacion_oficial` | Nombre de estación oficial (DGA/SMA) | `P3 - Río San Francisco en FRA NSCA Obs. (antes junta estero Yerba Loca)` |
| 3 | `cauce` | Tipo de cauce: `Río` o `Canal` | `Río` |
| 4 | `bna_final` | Código BNA oficial o ficticio | `05721002-8` |
| 5 | `bna_tipo` | Tipo de BNA: `asignado_explicito`, `ficticio_bidon`, `snifa`, `sin bna` | `asignado_explicito` |
| 6 | `dga_nombre` | Nombre oficial DGA | `RIO SAN FRANCISCO ANTES ESTERO YERBA LOCA` |
| 7 | `este_84` | Coordenada UTM Este (WGS84) | `371069` |
| 8 | `norte_84` | Coordenada UTM Norte (WGS84) | `6310474` |
| 9 | `latitud` | Latitud decimal (WGS84) | `-33.344307871018785` |
| 10 | `longitud` | Longitud decimal (WGS84) | `-70.36451608097994` |
| 11 | `fuente` | Fuente de la coordenada | `Coordenada usuario (ref. terreno)` |

### Reglas de construcción

1. **`punto_normalizado`**: Comienza con letra `[A-Za-z]`, sin coma ni espacio inicial. Ejemplo: `", rio angostura en valdivia paine"` → `rio angostura en valdivia paine`.

2. **Cauce**: `Río` para puntos de río, `Canal` para canales de riego. Los canales son bidones con BNA 99XXX.

3. **BNA ficticio**: Para canales sin BNA oficial, usar formato `99XXX-0` donde `XXX` es el número del bidón con cero inicial (ej. `99005-0` para Bidón 5).

4. **BNA tipo**:
   - `asignado_explicito`: BNA asignado manualmente por Carlos (ej. 05721002-8)
   - `ficticio_bidon`: BNA ficticio para canales
   - `snifa`: Código de estación SNIFA
   - `sin bna`: Puntos sin BNA (requiere geocodificación)

5. **11 columnas por fila**: Validar con módulo `csv` de Python. Si hay desalineo, corregir y validar que todas las filas tengan 11 columnas.

---

## 3. Estructura de `lab_measurements_tidy.csv`

### Columnas

| # | Columna | Descripción | Ejemplo |
|---|---------|-------------|---------|
| 1 | `numero_ingreso` | Número de ingreso del reporte | `66968` |
| 2 | `numero_reporte` | Número de reporte | `10` |
| 3 | `tipo_muestra` | Tipo de muestra | `laboratorio` |
| 4 | `procedencia` | Procedencia de la muestra | `RM- SEG. DERRAME LOS BRONCES` |
| 5 | `fecha_ingreso` | Fecha de ingreso | `2026-12-03` |
| 6 | `fecha_emision` | Fecha de emisión del reporte | `2026-12-03` |
| 7 | `numero_muestra` | Número de muestra | `3.2 Calidad Agua Superficial PLS.xlsx` |
| 8 | `estacion` | Estación completa | `Agua Neutralizada` |
| 9 | `estacion_corta` | Estación corta | `AN` |
| 10 | `codigo_bna` | Código BNA | `05721002-8` |
| 11 | `bna_final` | BNA final | `05721002-8` |
| 12 | `estacion_oficial` | Estación oficial | `P3 - Río San Francisco...` |
| 13 | `bna_tipo` | Tipo de BNA | `asignado_explicito` |
| 14 | `cauce` | Cauce: Río/Canal | `Río` |
| 15 | `punto_normalizado` | Nombre normalizado (llave de join) | `rio san francisco antes estero yerba loca` |
| 16 | `fecha_muestreo` | Fecha de muestreo (DD-MM-YYYY) | `26-11-2026` |
| 17 | `hora_muestreo` | Hora de muestreo | `08:45` |
| 18 | `grupo_parametro` | Grupo del parámetro | `laboratorio` |
| 19 | `parametro` | Nombre del parámetro | `Arsénico Total` |
| 20 | `parametro_clave` | Clave interna del parámetro | `as` |
| 21 | `unidad` | Unidad de medida | `mg/L` |
| 22 | `valor` | Valor numérico (coma decimal convertida a punto) | `0.227` |
| 23 | `valor_original` | Valor original del PDF | `0,227` |

### Reglas de construcción

1. **`fecha_muestreo`**: Formato `DD-MM-YYYY` (ej. `26-11-2026`). Al cargar en `make_mapa_html.py` se convierte a `YYYY-MM-DD`.

2. **`valor`**: Coma decimal → punto decimal. Valores `<` se mantienen como string con `<`.

3. **`parametro_clave`**: Clave normalizada usada para join con `datos_mapa.json` params (ej. `ph`, `mn`, `mn-d`, `as`, `cd`, `cu`, `fe`, `mo`).

4. **`punto_normalizado`**: Debe coincidir exactamente con `punto_normalizado` en `puntos_georeferenciados_final.csv` para el join en `make_mapa_html.py`.

---

## 4. Estructura de `datos_mapa.json`

### Secciones principales

```json
{
  "meta": {
    "n_total": 67,
    "n_con_coord": 66,
    "n_sin_coord": 1,
    "n_mediciones": 2475,
    "n_fechas": 23,
    "center": [-33.514758, -70.675895],
    "n_snifa": 19
  },
  "params": {
    "ph": {"label": "pH", "unit": "Unidad de pH"},
    "mn": {"label": "Manganeso total", "unit": "mg/L"},
    ...
  },
  "groups": [
    {"id": "generales", "label": "Parametros generales", "keys": [...]},
    {"id": "iones", "label": "Iones y nutrientes", "keys": [...]},
    {"id": "metales", "label": "Metales totales", "keys": [...]},
    {"id": "disueltos", "label": "Metales disueltos", "keys": [...]},
    {"id": "otros", "label": "Otros", "keys": [...]}
  ],
  "points": {
    "nombre_punto": {
      "d": ["2026-04-27", "2026-11-26", ...],  // fechas ordenadas
      "v": {
        "ph": [7.5, 7.2, ...],  // valores por fecha (null si no hay)
        "mn": [3.5, null, ...],
        ...
      },
      "properties": { ... }  // solo para puntos SNIFA
    }
  },
  "geojson": {
    "type": "FeatureCollection",
    "features": [
      {
        "type": "Feature",
        "properties": {
          "nombre": "...",
          "punto": "...",
          "cauce": "Río|Canal",
          "bna": "...",
          "bna_tipo": "...",
          "latitud": -33.5,
          "longitud": -70.7,
          "fuente": "...",
          "color": "#1e90ff|#e63946|#28a745"
        },
        "geometry": {"type": "Point", "coordinates": [lon, lat]}
      }
    ]
  },
  "sin_coord": [
    {"punto": "estero plomito", "cauce": "Río", "bna": "Sin BNA", "fuente": "..."}
  ]
}
```

### Color por fuente en GeoJSON

| Fuente | Color | Uso |
|--------|-------|-----|
| SNIAQA / Río | `#1e90ff` | Puntos de río SNIAQA |
| SNIAQA / Canal | `#28a745` | Puntos de canal SNIAQA |
| SNIFA/SMA | `#e63946` | Puntos SNIFA (rojo) |

---

## 5. Scripts Python

### `make_mapa_html.py`

Función principal:
1. Lee `puntos_georeferenciados_final.csv` y `lab_measurements_tidy.csv`
2. Construye `params` (metadatos de parámetros con label y unidad)
3. Construye `groups` (agrupaciones de parámetros)
4. Construye `points` (datos por punto: fechas y valores)
5. Construye `geojson` (features para marcadores Leaflet)
6. Escribe `datos_mapa.json`, `datos_mapa.js`, `mapa_puntos_muestreo.html`

**Puntos clave del código:**
- `clean_val(s)`: Parsea valores, maneja `<` (no detectado), coma decimal
- `agg(vals)`: Agrega múltiples valores por fecha (promedio si numérico, primero `<` si todos no detectados)
- Join por `punto_normalizado` entre CSV de geo y CSV de mediciones

### `integrar_snifa.py`

Función principal:
1. Lee `snifa_data/sma_puntos.json` (19 estaciones con lat/lon)
2. Lee `snifa_data/sma_mediciones.csv` (mediciones por estación/parametro/fecha)
3. Resuelve siglas de puntos a nombres oficiales vía `SIGLA_TO_OFICIAL`
4. Mapea parámetros SNIFA a claves internas vía `PARAM_ALIAS`
5. Merge en `datos_mapa.json` existente

**SIGLA_TO_OFICIAL (siglas del reporte MUT → nombre oficial):**

| Sigla en CSV | Nombre oficial en mapa |
|-------------|----------------------|
| QV-ASF | Quebrada Valenzuela antes Estero San Francisco |
| SF-V2950 | Estero San Francisco En Vertedero 2950 |
| ED-AEP | Estero Dolores antes Estero Plomo |
| ED-Km42 | Vega Dolores Km 42 |
| SF-VT1 | Estero San Francisco en Ventana 1 (Entrada Tunel) |
| Q-Los Piches | Quebrada Los Piches antes Estero San Francisco |
| RM-PSE | Aguas arriba planta San Enrique |
| P2-QV | Punto 2 Quebrada Valenzuela |
| AA-QLP | Aguas abajo quebrada Los Piches |
| PLS afluente (99-113) | PLS Afluente Planta Neutralización |

**PARAM_ALIAS (código SNIFA → clave interna):**

| SNIFA | Clave interna |
|-------|--------------|
| ph | ph |
| temperatura | temperatura |
| ce | conductividad |
| od | od |
| as | as |
| cu | cu |
| mn | mn |
| mo | mo |
| ni | ni |
| pb | pb |
| zn | zn |
| cd | cd |
| cr | cr |
| al | al |
| cl | cl- |
| so4 | so4 |
| sdt | sdt |
| al_dis | al-d |
| cu_dis | cu-d |
| mn_dis | mn-d |
| zn_dis | zn-d |

---

## 6. Comandos de Regeneración

```bash
cd /home/ctroncoso/.openclaw/workspace/coordinator/agua-mapa

# Regenerar todo desde CSV fuentes
python3 make_mapa_html.py

# Integrar puntos SNIFA (requiere snifa_data/)
python3 integrar_snifa.py

# Servidor local para pruebas
python3 serve.py
# Luego: http://localhost:8000/prototipo_index.html
```

---

## 7. Inconsistencias Conocidas

### 7.1. Meta `n_total` acumulativo (BUG)

**Síntoma:** Al reejecutar `integrar_snifa.py`, el campo `meta.n_total` aumenta en lugar de mantenerse estable.

**Causa:** El script hace `data['meta']['n_total'] = data['meta'].get('n_total', 0) + added` en lugar de asignar el valor absoluto.

**Estado:** Cosmético, no afecta los datos. `n_total` mostraba 87 en lugar de 67.

### 7.2. Punto duplicado "rio san francisco en ."

**Síntoma:** Dos puntos con mismo BNA 05721002-8 pero nombres diferentes:
- `rio san francisco en .` (1 fecha: 2026-11-26, 38 mediciones)
- `rio san francisco antes estero yerba loca` (5 fechas, 199 mediciones)

**Resolución:** Unificarlos en `rio san francisco antes estero yerba loca` con coordenada de usuario (-33.344307871018785, -70.36451608097994). Se eliminó la fila duplicada del CSV de puntos y se renombraron las 38 mediciones en `lab_measurements_tidy.csv`.

### 7.3. Puntos SNIFA sin aparecer en el mapa

**Síntoma:** 10 puntos de Medida 3 tenían mediciones en `sma_mediciones.csv` pero no aparecían en `datos_mapa.json` porque los nombres en el CSV usan siglas (QV-ASF, SF-V2950, etc.) que no hacen match con `sma_puntos.json`.

**Resolución:** Agregar mapeo `SIGLA_TO_OFICIAL` en `integrar_snifa.py`.

### 7.4. Estero Plomito sin coordenadas

**Síntoma:** Único punto sin coordenadas en `datos_mapa.json`.

**Estado:** Pendiente de geocodificación. Fuente: "SIN BNA - requiere geocodificación (sin coordenadas)".

---

## 8. Puntos con Coordenadas Dudosas (pendiente verificación)

Estos 5 canales tienen coordenadas de GeoNames/OSM aproximadas (no verificadas en terreno):

| Punto | Lat | Lon | Fuente | Precisión estimada |
|-------|-----|-----|--------|-------------------|
| canal tuc castillo santa cruz | ? | ? | GeoNames | ~200-500 m |
| canal chinihue | ? | ? | GeoNames | ~200-500 m |
| canal romero | ? | ? | GeoNames | ~200-500 m |
| canal san miguel | ? | ? | GeoNames | ~200-500 m |
| canal manresa | -33.7102 | -71.0045 | GeoNames | Plausible, sin confirmar |
| canal lo aguirre | -33.4644 | -70.7597 | GeoNames | Plausible, sin confirmar |

---

## 9. Puntos Georeferenciados Reparados (Completados)

Estos puntos fueron corregidos de coordenadas calle→cauce correcto:

| Punto | Lat | Lon | Fuente |
|-------|-----|-----|--------|
| canal paico | -33.66667 | -71.11667 | GeoNames |
| canal las mercedes | -33.47184 | -71.26432 | GeoNames |
| canal san jose | -33.61667 | -71.25 | GeoNames |
| canal esperanza alto/bajo | -33.58333 | -70.91667 | GeoNames (OSM confirma traza) |
| estero plomito dolores | -33.16474 | -70.33203 | Coordenada usuario (ref. terreno) |
| canal bombilla | -33.59749 | -70.80906 | Punto 1 plano JVTRM (georreferenciado) |

---

## 10. Pasos para Reconstruir desde Cero

Si se necesitan regenerar los archivos CSV perdidos:

### Paso 1: Obtener datos SNIAQA
1. Descargar informes de laboratorio ambiental desde `https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/`
2. Extraer PDFs de la tabla multipágina
3. Parsear cada PDF para obtener: punto, fecha, parámetro, valor, unidad
4. Normalizar nombres de puntos (quitar coma inicial, estandarizar mayúsculas/minúsculas)
5. Asignar BNA a puntos sin clasificar (búsqueda semántica con puntos que ya tienen BNA)
6. Generar `lab_measurements_tidy.csv` con las 23 columnas

### Paso 2: Obtener puntos georeferenciados
1. Para cada punto único en `lab_measurements_tidy.csv`:
   - Si tiene BNA oficial, buscar coordenadas en DGA
   - Si es canal (BNA 99XXX), usar GeoNames/OSM para coordenadas aproximadas
   - Si es punto crítico, usar coordenada de usuario (ref. terreno)
2. Generar `puntos_georeferenciados_final.csv` con las 11 columnas
3. Validar que todas las filas tienen exactamente 11 columnas

### Paso 3: Generar datos_mapa.json
```bash
python3 make_mapa_html.py
python3 integrar_snifa.py
```

### Paso 4: Comparar con datos_mapa.json existente
- Verificar que `meta.n_total` coincida con número de puntos en CSV + SNIFA
- Verificar que no haya puntos duplicados con mismo BNA
- Verificar que `sin_coord` solo contenga `estero plomito`
- Verificar que todos los puntos en `geojson.features` tengan entrada en `points`

---

## 11. Fuentes Externas Utilizadas

| Fuente | URL | Uso |
|--------|-----|-----|
| SNIFA Ficha 536 | https://snifa.sma.gob.cl/MedidaProvisional/Ficha/536 | Reportes diarios MUT Los Bronces |
| SNIAQA Informes | https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/ | Informes de laboratorio ambiental |
| GeoNames | https://www.geonames.org/ | Coordenadas de canales (gazetteer) |
| Nominatim (OSM) | https://nominatim.openstreetmap.org/ | Geocodificación con User-Agent |
| Plano JVTRM | https://riomapochoterceraseccion.cl/quienes-somos/ | Canal Bombilla en Tercera Sección Mapocho |
| Repo mapocho_sim | https://raw.githubusercontent.com/mvillalobosc/mapocho_sim/master/data/sma/puntos.json | 19 estaciones SNIFA con lat/lon |

---

## 12. Pendientes (Todo)

1. [ ] **Restaurar archivos fuente perdidos:** `puntos_georeferenciados_final.csv`, `lab_measurements_tidy.csv`, `snifa_data/`, `geonames/`
2. [ ] **Geocodificar estero plomito:** Único punto sin coordenadas
3. [ ] **Verificar canales dudosos:** 5 canales con coordenadas GeoNames aproximadas
4. [ ] **Agregar 10 puntos de Medida 3:** Ya integrados pero verificar coordenadas UTM
5. [ ] **Push a GitHub:** Repositorio `ctroncoso/calidad-agua` (pendiente autenticación)
6. [ ] **GitHub Pages:** Configurar para hosting estático

---

## 13. Notas de Desarrollo

- `make_mapa_html.py` genera `datos_mapa.json` y `datos_mapa.js` (fallback para `file://` CORS)
- `prototipo_index.html` usa `fetch('datos_mapa.json')` — requiere servidor local para CORS
- Los scripts Python están en el workspace y pueden ser reejecutados cuando se tengan los CSV fuente
- No modificar archivos de configuración sin preguntar al usuario
- Responder en español de Chile
