# Registro: puntos sin coordenada (40 entradas en datos_mapa.json)

> Origen: `datos_mapa.json` -> `sin_coord` (40 entradas, clave `punto`). El registro original listaba 49; las 4 de abajo ya se aplicaron y el resto se revisó en la búsqueda del 2027-01-01.
> Reglas de asignación:
> - Solo se asigna coordenada si se confirma que es un **curso de agua / canal** (no una calle ni una localidad).
> - Coordenadas del MEMORY (sesiones previas, validadas por Carlos): Bombilla, Plomito-Dolores, R. San Francisco antes E. Yerba Loca.
> - Coordenadas de Nominatim/OSM (class=waterway): Esperanza Alto, Las Mercedes, Yerba Loca.
> - Fuentes priorizadas en la búsqueda 2027-01-01: DGA BNA (ArcGIS SMA IDE `Monitoreo_ambiental` capas 0 y 6), resolución SMA red de control NSCA Río Maipo, OSM/Nominatim, informes SNIAQA/SNIFA.

## Coordenadas asignadas (alta confianza — aplicadas)

| Punto (sin_coord) | Lat | Lon | Fuente | Observación |
|---|---|---|---|---|
| Bombilla | -33.59749 | -70.80906 | MEMORY (Carlos) | Canal Bombilla, 3ra sección río Mapocho |
| Estero Plomito / Estero Plomito-Dolores | -33.16474 | -70.33203 | MEMORY (Carlos) | Estero Plomito Dolores |
| Río San Francisco antes de Estero Yerba Loca (y variantes "antes de Yerba Loca") | -33.344307871018785 | -70.36451608097994 | MEMORY (Carlos) | Ref. terreno |
| Río Maipo en Naltahua (MA-4) | -33.72903 | -70.91975 | Informe técnico SNIAQA (snifa.sma.gob.cl), UTM 32719 E=322141 N=6266233 | Puente Naltahua, cuenca Maipo |

## Candidatos OSM (Nominatim waterway confirmado — POR CONFIRMAR, NO asignados aún)

| Punto | Lat | Lon | Fuente | Observación / duda |
|---|---|---|---|---|
| Canal Esperanza Alto | -33.5845183 | -70.8995668 | OSM/Nominatim (waterway=canal) | Punta Porvenir, Padre Hurtado — tramo del canal, verificar que calce con punto de muestreo |
| Canal Las Mercedes | -33.5361921 | -70.8401012 | OSM/Nominatim (waterway=canal) | Padre Hurtado, Talagante — varias entradas OSM, elegir tramo representativo |
| Estero Yerba Loca antes de Junta Río San Francisco | -33.2746283 | -70.3015407 | OSM/Nominatim (waterway=river) | Tramo alto del estero; punto de muestreo está "antes de junta con Río San Francisco" (más abajo). Verificar con Carlos. |

## Dudas pendientes — resultado de búsqueda de coordenadas (2027-01-01)

### 1. Encontradas — propuestas para asignar

| Punto(s) en `sin_coord` | Lat | Lon | Fuente (URL) | Confianza |
|---|---|---|---|---|
| MP-1 Mapocho en Los Almendros | -33.37067 | -70.45097 | DGA BNA 05722002-3 (`RIO MAPOCHO EN LOS ALMENDROS`), capa 0: https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0 | Alta |
| MP-2 El Monte | -33.68163 | -70.97464 | DGA BNA 05737005-K (`RIO MAPOCHO EN EL MONTE`), capa 0 (ídem URL) | Alta |
| MP-2.1 Mapocho en Las Hualtatas (x2 variantes) | -33.36940 | -70.52452 | DGA BNA 05730060-4 (`RIO MAPOCHO DESP DE JUNTA CON ESTERO HUALTATAS`), capa 0 (ídem URL) | Alta |
| MP-2.2 Despues de Junta Estero Colina + `RIO MAPOCHO DESPUES DE JUNTA E. COLINA` + `... ESTERO COLINA` + `Río Mapocho después de junta estero Colina` (x4) | -33.44412 | -70.82093 | DGA BNA 05730058-2 (`RIO MAPOCHO DESPUES DE JUNTA E.COLINA`), capa 0 (ídem URL) | Alta |
| MP-2.3 Despues de junta Zanjón de la Aguada + `RIO MAPOCHO D/JUNTA CON ZANJON DE LA AGUADA` + `RIO MAPOCHO DESPUES DE JUNTA ZANJON DE LA AGUADA` + `Río Mapocho después de junta Zanjón de la Aguada` (x4) | -33.57941 | -70.84760 | DGA BNA 05737020-3 (`RIO MAPOCHO D/JUNTA CON ZANJON DE LA AGUADA`), capa 0 (ídem URL) | Alta |
| Estero Yerba Loca antes de junta Río San Francisco (x2 variantes) | -33.34451 | -70.36402 | DGA BNA 05721001-K (`ESTERO YERBA LOCA ANTES JUNTA SAN FRANCISCO`), capa 0 (ídem URL) | Alta |
| Rio/Río Molina antes de Junta Río San Francisco (x3 variantes, con y sin `San Francisco`) | -33.37364 | -70.39648 | DGA BNA 05720001-4 (`RIO MOLINA ANTES JUNTA SAN FRANCISCO`), capa 0 (ídem URL) | Alta |
| ESTERO PUANGUE ANTES DE CURACAVÍ | -33.39595 | -71.15703 | SMA Res. Ex. N° 1799/2020: punto PU-1 "Estero Puangue antes Puente Curacaví", BNA 05742002-2, UTM WGS84 Huso 19 E=299.385 N=6.302.738: https://transparencia.sma.gob.cl/doc/resoluciones/RESOL_EXENTA_SMA_2020/RESOL%20EXENTA%20N%201799%20SMA.PDF | Alta |
| FRA NSCA OBS | -33.33719 | -70.38542 | DGA BNA 05721002-8 (`RIO SAN FRANCISCO ANTES ESTERO YERBA LOCA`); identificación en SNIAQA 397-26 ("P3 – FRA NSCA OBS- Río San Francisco antes Estero Yerba Loca (Código BNA 05721002-8)"): https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20397-26.pdf | Alta |
| P CABIMBAO / P cabimbao (x2 variantes) | -33.76756 | -71.53049 | DGA BNA 05748001-7 (`RIO MAIPO EN CABIMBAO`), capa 0; SNIAQA 433/26 nombra "P CABIMBAO (ESTACION DGA RIO MAIPO EN CABIMBAO)" | Alta |
| APR LABRADOR - CASTILLO | -33.70108 | -70.87315 | DGA BNA 05717011-5 (`APR EL LABRADOR`, Talagante), capa 0: https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0 | Media (nombre similar "Labrador"; verificar que el punto muestreado sea ese APR) |
| Estero Dolores | -33.17644 | -70.33701 | OSM relación 23152276 `Estero Dolores` (waterway=stream; `destination=Río San Francisco`): https://www.openstreetmap.org/relation/23152276 | Media (curso de agua confirmado; punto de muestreo exacto sin verificar) |
| P PUENTE | -33.62636 | -71.60813 | OSM/Nominatim `Puente Lo Gallardo` (puente Ruta de la Fruta sobre Río Maipo, Llo Lleo, San Antonio): https://nominatim.openstreetmap.org/search?q=Puente+Lo+Gallardo%2C+Chile&format=json | Media (hay segundo puente OSM en -33.63002/-71.60965) |
| P desemboca | -33.61806 | -71.62832 | OSM Río Maipo, nodo final en la costa (way 825818542): https://www.openstreetmap.org/way/825818542 (coincide con "Sitio RHRAP Desembocadura y Estuario del Río Maipo", -33.62052/-71.62571) | Media-alta |

Notas:
- Coordenadas BNA convertidas de UTM 32719 WGS84 a WGS84 geográficas (pyproj); código BNA en la columna Fuente.
- `(x2)/(x3)/(x4)` = variantes de escritura en `sin_coord` que apuntan al mismo punto.
- Capa 6 ("Estaciones de calidad de agua - DGA") usada para Puangue (estación 05742001-4 `ESTERO PUANGUE EN CURACAVI (CA)`, coordenada cercana -33.40369/-71.15207, suspendida; prefiero la Res. SMA 1799 para el punto exacto BNA 05742002-2).

### 2. No encontradas — siguen pendientes

| Punto(s) | Estado | Observación |
|---|---|---|
| Confluencia / La Disputada; Confluencia La Disputada; Confluencia estero La Disputada aguas abajo del derrame; Confluencia/ La Disputada; Confluencia/La Disputada (x5) | Sin coordenadas | No hay estación "DISPUTADA" en DGA BNA capas 0/6; Nominatim 0 resultados; GeoNames requiere cuenta; SNIAQA 397-26 solo confirma el nombre (P2) sin coordenadas; Wikipedia: "quebrada La Disputada, cuyas aguas confluyen en el río San Francisco". Sector mina Los Bronces ≈ -33.150/-70.287 (solo referencia, NO es el punto). |
| Esperanza Bajo | Sin coordenadas | Canal y bocatoma confirmados (SNIFA 2061200091330: https://snifa.sma.gob.cl/General/Descargar/2061200091330; minutas Achipia), pero sin coordenadas públicas; no está en DGA BNA capas 0/6; Nominatim 0. |
| Canal Manresa | Sin coordenadas | Referencia cercana: APR Santa Mariana La Manresa, BNA 05737022-K, -33.69608/-70.98788 (Talagante) — es un APR, no el canal; no usar como punto del canal. |
| TUC Castillo y Santa Cruz | Sin coordenadas | SNIAQA: "P6 Canal TUC Castillo y Santa Cruz (Bidón 6)", sin coordenadas; no está en DGA BNA. |
| MA-06 | Sin coordenadas | Código de muestra del informe 432/26 (21-12-2026, incidencia Los Bronces); no es nombre geocodificable; no está en DGA BNA. |

### 3. Descartadas — no son curso de agua (calle / localidad)

- Chinihue (highway/living_street y place/hamlet)
- Lo Aguirre (place/village "Lomas de Lo Aguirre")
- Paico / Canal Paico (highway/living_street "Pasaje Canal El Paico")
- Romero (highway/residential)
- San José (shop / place hamlet)
- San Miguel (boundary/railway/place hamlet)

### 4. Recomendación — siguiente paso

1. Pedir a DGA (Dirección Regional Metropolitana) o SMA la **tabla oficial de puntos de monitoreo del evento Los Bronces** (P1…P26 y serie MA-xx, con UTM): allí deberían estar "Confluencia estero La Disputada" (P2/B. N° 12 etc.) y "Estero Dolores".
2. Para Canal Esperanza Bajo: solicitar a DGA el expediente de la **Res. Ex. DGA N° 2569/2017** (bocatoma) o consultar a la Junta de Vigilancia/regantes por coordenadas de bocatoma.
3. Validar con Carlos antes de asignar: Estero Dolores (OSM), APR El Labrador–Castillo, Puente Lo Gallardo (2 puentes OSM) y desembocadura del Maipo.
4. Revisar que la coordenada coincida con el tramo muestreado (ej.: MP-2.1 "Las Hualtatas" = estación DGA 05730060-4).

### RÍO VOLCÁN ANTES DE RÍO MAIPO
- **BNA**: 05702006-7
- **Fuente**: SNIAQA (DGA)
- **Coordenadas DGA (erróneas)**: -33.003848, -71.002139 (Tiltil, UTM 312961/6346506)
- **Referencia real**: Confluencia con Río Maipo en San Gabriel, San José de Maipo
- **Coordenadas aproximadas San Gabriel**: -33.783, -70.32 (Mapcarta) o -33.8445, -70.0548 (Wikipedia Río Volcán desembocadura)
- **Estado**: Pendiente verificación en terreno o con DGA para corregir ficha oficial
