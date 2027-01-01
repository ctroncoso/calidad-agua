# Reporte — Revalidación de BNA y coordenadas contra la ficha oficial DGA (Detalle de Estación)

**Proyecto:** agua-mapa (`/home/ctroncoso/.openclaw/workspace/coordinator/agua-mapa`)
**Fecha:** 2027-01-01
**Objetivo:** Revalidar, contra el sitio/ficha oficial de la Dirección General de Aguas (DGA), los códigos BNA y coordenadas de los puntos de muestreo del mapa de calidad de agua. Solo reporte: no se modificó `datos_mapa.json` ni la tabla de mapeo.

---

## (a) Sitio/ficha oficial DGA y cómo consultar un BNA

**Sitio público:** Banco Nacional de Aguas (BNA) — Consulta de estaciones de la DGA:
- https://snia.mop.gob.cl/BNAConsultas/reportes  (verificado reachable, origen MOP)
- http://snia.dga.cl/BNAConsultas/reportes     (host alternativo citado por Carlos; mismo aplicativo)

**Ficha:** ventana emergente **"Detalle de Estación"** (panel `detalleEstacionPanel`), que se abre al seleccionar una estación desde el buscador "Búsqueda de Estación" (por Código BNA, nombre o cuenca hidrográfica).

**Campos de la ficha Detalle de Estación:** Código BNA, Nombre Estación, UTM Este, UTM Norte, Altitud, Latitud, Longitud, Vigencia (Vigente/Suspendida), Fecha Inicio, Código Cuenca, Código Subcuenca, Código SubSubcuenca, Región, Provincia, Comuna.

**Catálogo oficial descargable (corroboración primaria):**
- https://dga.mop.gob.cl/uploads/sites/13/2024/07/EstacionesCalidadAguas.zip
- Shapefile `Calidad_de_Aguas`, datum WGS84, huso UTM 19S (EPSG:32719), 1.435 estaciones con campos `COD_BNA`, `NOMBRE`, `ESTADO`, `Latitud`, `Longitud`. Fuente: DGA (dga.mop.gob.cl), catálogo de estaciones de calidad de aguas.

**Cómo consultar un BNA:** en el buscador de estaciones se ingresa el Código BNA (o nombre de estación/cuenca); se selecciona la fila de resultados y se abre el panel "Detalle de Estación" para leer la coordenada oficial y los datos administrativos (comuna, provincia, cuenca).

> Nota: el catálogo shapefile público incluye coordenadas (lat/lon) y estado, pero no incluye comuna/provincia/UTM/altitud; esos datos administrativos se leen exclusivamente en la ficha interactiva "Detalle de Estación" del sitio BNA. En la tabla siguiente la comuna solo se consigna donde fue verificada explícitamente en ficha (05737020-3); el resto se deja pendiente de consulta en ficha DGA.

---

## (b) Tabla BNA → nombre oficial → coordenadas DGA

Coordenadas oficiales extraídas del catálogo shapefile DGA (`Calidad_de_Aguas`) y expresadas en decimal y DMS. Comuna solo donde verificada en ficha.

| BNA | Nombre oficial (DGA) | Estado | Latitud DMS | Longitud DMS | Latitud decimal | Longitud decimal | Comuna (ficha) |
|---|---|---|---|---|---|---|---|
| 05720001-4 | RIO MOLINA ANTES JUNTA SAN FRANCISCO | Vigente | 33°22'25.11"S | 70°23'47.33"W | -33.373641 | -70.396482 | — |
| 05721002-8 | RIO SAN FRANCISCO ANTES ESTERO YERBA LOCA | Vigente | 33°20'27.08"S | 70°21'49.62"W | -33.340856 | -70.363784 | — |
| 05722002-3 | RIO MAPOCHO EN LOS ALMENDROS | Vigente | 33°22'14.41"S | 70°27'03.50"W | -33.370671 | -70.450973 | — |
| 05737005-K | RIO MAPOCHO EN EL MONTE | Vigente | 33°40'53.86"S | 70°58'28.69"W | -33.681627 | -70.974637 | — |
| 05737020-3 | RIO MAPOCHO D/JUNTA CON ZANJON DE LA AGUADA | Vigente | 33°29'33.04"S | 70°48'10.30"W | -33.492512 | -70.802861 | EL MONTE (Prov. Talagante) |
| 05748001-7 | RIO MAIPO EN CABIMBAO | Vigente | 33°46'03.23"S | 71°31'49.76"W | -33.767564 | -71.530488 | — |
| 05742002-2 | (no existe en catálogo oficial DGA) | — | — | — | — | — | — |

**BNA revisados:** 05720001-4, 05721002-8, 05722002-3, 05737005-K, 05737020-3, 05742002-2, 05748001-7 (6 de 7 encontrados en el catálogo oficial).

---

## (c) Resolución de los dos conflictos

### Conflicto 1 — BNA 05721002-8 aparece en dos puntos con coordenadas distintas

**Ficha oficial DGA para 05721002-8:** "RIO SAN FRANCISCO ANTES ESTERO YERBA LOCA", Vigente, -33.340856, -70.363784 (33°20'27.08"S, 70°21'49.62"W).

Resolución:
1. Punto **"Río San Francisco antes Estero Yerba Loca"** (-33.34431, -70.36452, validada por Carlos): el nombre coincide con la estación oficial 05721002-8 y la coordenada es próxima. Se mantiene el BNA 05721002-8, usando la coordenada oficial de la ficha (-33.340856, -70.363784).
2. Punto **"Río San Francisco en FRA NSCA Obs."** (-33.337193, -70.385424): **NO es la estación 05721002-8** (quede a ~2 km SO de la coordenada oficial). La ficha oficial de 05721002-8 está en -33.340856, -70.363784. Por tanto no son la misma estación: no se le asigna 05721002-8. No existe un BNA cercano en el catálogo oficial para esa coordenada exacta → tratar como punto sin BNA oficial (coordenada no oficial) o solicitar código a DGA.
3. Nota de diferenciación: **05721001-K = "ESTERO YERBA LOCA ANTES JUNTA SAN FRANCISCO"** (-33.344451, -70.364016) es una estación distinta (corresponde al estero Yerba Loca, no al río San Francisco), vigente en el catálogo oficial. No confundir con 05721002-8.

Conclusión: **son dos puntos distintos; solo uno corresponde a 05721002-8**. No hay evidencia de un segundo BNA (tipo 05721001-K) para el punto FRA NSCA Obs.; ese punto carece de BNA oficial.

### Conflicto 2 — BNA 99005-0 (código ficticio 99xxx) duplicado en "Río Mapocho en el Monte" y "Bombilla"

Resolución:
1. **"Río Mapocho en el Monte"**: el catálogo oficial DGA ya tiene el BNA real **05737005-K = "RIO MAPOCHO EN EL MONTE"** (Vigente, -33.681627, -70.974637). Se reemplaza el ficticio 99005-0 por **05737005-K**.
2. **"Bombilla"**: no existe estación "BOMBILLA" en el catálogo oficial DGA de calidad de aguas (es un canal). Se mantiene un código ficticio pero distinto para evitar colisión: proponer **99006-0** (o el siguiente libre de la serie 99xxx) exclusivamente para el punto Bombilla.

---

## (d) Discrepancias encontradas

| # | BNA | Punto / contexto | Hallazgo |
|---|---|---|---|
| D1 | 05737020-3 | RIO MAPOCHO D/JUNTA CON ZANJON DE LA AGUADA | **Confirmada.** Oficial: -33.492512, -70.802861 (33°29'33.04"S, 70°48'10.30"W), Vigente, nombre oficial "RIO MAPOCHO D/JUNTA CON ZANJON DE LA AGUADA". Coincide con lo validado por Carlos (-33.4925, -70.802778; UTM Este 332515, UTM Norte 6292656; Comuna EL MONTE; Provincia TALAGANTE; Cód. Cuenca 057; Subcuenca 0573; Subsubcuenca 05737; Vigente; Fecha Inicio 18/11/2016). |
| D2 | 05737020-3 | (misma) | **Discrepancia con fuente secundaria:** el caché local ArcGIS/ideserver (`assets/csv/dga_bna_cache.json`, fuente `arcgis_remoto`) reportaba este 328530 / norte 6282947 → -33.579412, -70.847602, que es erróneo (corresponde al entorno de "Después de Junta Zanjón de la Aguada", no a esta estación). La ficha oficial DGA valida el valor de Carlos. |
| D3 | 05742002-2 | ESTERO PUANGUE ANTES DE CURACAVÍ | **No existe en el catálogo oficial DGA.** La Res. Ex. SMA 1799/2020 cita BNA 05742002-2, pero no aparece en el shapefile oficial `Calidad_de_Aguas`. La coordenada del mapa (-33.39595, -71.15703) no coincide con ninguna estación Puangue oficial (05746001-6 en Ruta 78; 05741003-5 antes de jta Q. Las Lajas; 05741001-9 en Boquerón). → tratar como sin BNA oficial / verificar el código con DGA. |
| D4 | 05737005-K | Río Mapocho en el Monte | Se usaba el ficticio 99005-0; el BNA oficial es 05737005-K. Se corrige al código real. |
| D5 | 99005-0 | Bombilla + Río Mapocho en el Monte | Código ficticio duplicado en dos puntos distintos. Se resuelve dejando 05737005-K para Río Mapocho en el Monte y 99006-0 (propuesto) para Bombilla. |

**BNA ya aprobados que coinciden exactamente con el catálogo oficial (sin discrepancia):** 05722002-3 (-33.370671, -70.450973), 05737005-K (-33.681627, -70.974637), 05748001-7 (-33.767564, -71.530488), 05720001-4 (-33.373641, -70.396482).

---

## Verificación y límites

- Fuente primaria: sitio BNA DGA `https://snia.mop.gob.cl/BNAConsultas/reportes` (ficha Detalle de Estación) y catálogo shapefile oficial `EstacionesCalidadAguas.zip` (dga.mop.gob.cl).
- Las coordenadas del shapefile (WGS84 UTM 19S) se presentaron directamente en decimal y DMS sin reproyección adicional.
- Comuna/Provincia/UTM/Altitud solo constan para 05737020-3 (verificado en ficha por Carlos y consistente con las coordenadas oficiales). Para el resto, esos datos administrativos requieren consulta individual en la ficha interactiva "Detalle de Estación" (no vienen en el shapefile público).
- No se modificó `datos_mapa.json` ni la tabla de mapeo. Este reporte es solo de hallazgos y recomendaciones; los cambios de código/coordenada en el mapa quedan a criterio del solicitante tras consultar la ficha DGA.
