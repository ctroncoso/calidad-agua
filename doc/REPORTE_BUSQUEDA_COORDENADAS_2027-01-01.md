# Reporte — Búsqueda de coordenadas para puntos sin coordenada (cuenca Maipo-Mapocho)

Fecha: 2027-01-01
Fuente de la lista: `agua-mapa/datos_mapa.json` -> `sin_coord` (40 puntos)
Archivo actualizado: `agua-mapa/PUNTOS_SIN_COORDENADA_REGISTRO.md` (sección "Dudas pendientes")

## Resumen

- **40** puntos sin coordenada revisados.
- **25** quedaron con coordenada propuesta (14 ubicaciones; varias variantes de nombre colapsan al mismo punto).
- **9** siguen sin coordenada (5 variantes de "Confluencia La Disputada", "Esperanza Bajo", "Canal Manresa", "TUC Castillo y Santa Cruz", "MA-06").
- **6** se descartaron por ser calles/localidades, no cursos de agua: Chinihue, Lo Aguirre, Paico, Romero, San José, San Miguel.

## Fuentes usadas y verificación

- **DGA BNA — ArcGIS REST SMA** (`Monitoreo_ambiental/MapServer` capa 0 "Estaciones de calidad de aguas química - DGA" y capa 6 "Estaciones de calidad de agua - DGA"). Consultas directas al servicio; coordenadas nativas UTM 32719 (WGS84) convertidas a lat/lon con pyproj.
  - https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0
  - https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/6
- **SMA — Res. Ex. N° 1799/2020** (red de control NSCA Río Maipo; tabla con coordenadas UTM WGS84 Huso 19). Allí aparece PU-1 "Estero Puangue antes Puente Curacaví", BNA 05742002-2, E=299.385 N=6.302.738.
  - https://transparencia.sma.gob.cl/doc/resoluciones/RESOL_EXENTA_SMA_2020/RESOL%20EXENTA%20N%201799%20SMA.PDF
- **SNIAQA (laboratorio DGA)** — informe 397-26 identifica `FRA NSCA OBS` = BNA 05721002-8; informes 433/26 identifican `P CABIMBAO` = estación DGA RIO MAIPO EN CABIMBAO y `P PUENTE` = Puente Lo Gallardo; 445/26 = APR LABRADOR - CASTILLO; 432/26 = MA-06.
  - https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20397-26.pdf
- **OSM / Nominatim**: Estero Dolores (relación 23152276, `destination=Río San Francisco`), Puente Lo Gallardo (2 puentes), Desembocadura Río Maipo (way 825818542; sitio RHRAP).
- **SNIFA**: Res. SMA 2061200091330 (menciona Bocatoma Canal Esperanza Bajo sin coordenadas).
- **Throttling**: 12 búsquedas web (Brave), una a la vez, con pausa entre ellas (límite 12). Además consultas directas a API (ArcGIS/Nominatim/Overpass) y descargas de PDF.

## Coordenadas encontradas (punto, lat, lon, fuente URL, confianza)

| Punto(s) (sin_coord) | Lat | Lon | Fuente URL | Confianza |
|---|---|---|---|---|
| MP-1 Mapocho en Los Almendros | -33.37067 | -70.45097 | BNA 05722002-3 — https://ideserver.sma.gob.cl/arcgis/rest/services/IDE/Monitoreo_ambiental/MapServer/0 | Alta |
| MP-2 El Monte | -33.68163 | -70.97464 | BNA 05737005-K — idem capa 0 | Alta |
| MP-2.1 Mapocho en Las Hualtatas (x2) | -33.36940 | -70.52452 | BNA 05730060-4 — idem capa 0 | Alta |
| MP-2.2 Después de Junta Estero Colina (x4 variantes) | -33.44412 | -70.82093 | BNA 05730058-2 — idem capa 0 | Alta |
| MP-2.3 Después de Junta Zanjón de la Aguada (x4 variantes) | -33.57941 | -70.84760 | BNA 05737020-3 — idem capa 0 | Alta |
| Estero Yerba Loca antes de junta Río San Francisco (x2) | -33.34451 | -70.36402 | BNA 05721001-K — idem capa 0 | Alta |
| Río Molina antes de Junta Río San Francisco (x3) | -33.37364 | -70.39648 | BNA 05720001-4 — idem capa 0 | Alta |
| ESTERO PUANGUE ANTES DE CURACAVÍ | -33.39595 | -71.15703 | SMA Res. Ex. N° 1799/2020 — https://transparencia.sma.gob.cl/doc/resoluciones/RESOL_EXENTA_SMA_2020/RESOL%20EXENTA%20N%201799%20SMA.PDF | Alta |
| FRA NSCA OBS | -33.33719 | -70.38542 | BNA 05721002-8 — capa 0; SNIAQA 397-26 https://sniaqa.mop.gob.cl/informes-laboratorio-ambiental/api/informes/Informe%20de%20ensayo%20397-26.pdf | Alta |
| P CABIMBAO / P cabimbao (x2) | -33.76756 | -71.53049 | BNA 05748001-7 (`RIO MAIPO EN CABIMBAO`) — capa 0; SNIAQA 433/26 | Alta |
| APR LABRADOR - CASTILLO | -33.70108 | -70.87315 | BNA 05717011-5 (`APR EL LABRADOR`, Talagante) — capa 0 | Media |
| Estero Dolores | -33.17644 | -70.33701 | OSM relación 23152276 — https://www.openstreetmap.org/relation/23152276 | Media |
| P PUENTE | -33.62636 | -71.60813 | OSM/Nominatim Puente Lo Gallardo — https://nominatim.openstreetmap.org/search?q=Puente+Lo+Gallardo%2C+Chile&format=json | Media |
| P desemboca | -33.61806 | -71.62832 | OSM way 825818542 — https://www.openstreetmap.org/way/825818542 | Media-alta |

Verificación: coordenadas UTM oficiales (BNA/SMA) fueron convertidas con pyproj EPSG:32719→EPSG:4326. Los puntos OSM/Nominatim se contrastaron con la geometría OSM (relación Estero Dolores: destination=Río San Francisco; way Río Maipo: nodo final en la costa).

## Puntos no encontrados

- **Confluencia La Disputada** (5 variantes): sin estación DGA "DISPUTADA" en capas 0/6; Nominatim 0; GeoNames requiere credencial; SNIAQA 397-26 da el nombre sin coordenada. Referencia del sector: mina Los Bronces ≈ -33.150/-70.287 (no es el punto).
- **Esperanza Bajo** (canal/bocatoma): confirmado como curso (SNIFA 2061200091330; minutas Achipia), sin coordenadas públicas.
- **Canal Manresa**: sin coordenadas; solo referencia cercana APR Santa Mariana La Manresa (05737022-K, -33.69608/-70.98788), que es un APR, no el canal.
- **TUC Castillo y Santa Cruz**: sin coordenadas; SNIAQA lo lista como "P6 Canal TUC Castillo y Santa Cruz (Bidón 6)".
- **MA-06**: código de muestra del informe 432/26, no geocodificable; ausente en DGA BNA.

## Recomendación (siguiente paso)

1. Solicitar a DGA/SMA la tabla oficial de puntos de monitoreo del evento Los Bronces (con UTM) — cubriría Confluencia La Disputada y Estero Dolores exactos.
2. Para Canal Esperanza Bajo: pedir a DGA el expediente Res. Ex. DGA N° 2569/2017 o coordenadas de bocatoma a la Junta de Vigilancia.
3. Validar con Carlos: Estero Dolores OSM, APR El Labrador–Castillo, Puente Lo Gallardo (2 puentes OSM), desembocadura Maipo.
4. Confirmar que la coordenada calce con el tramo muestreado antes de asignar (p. ej. MP-2.1 Las Hualtatas = 05730060-4).