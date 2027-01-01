# Reporte: Resolución Exenta N° 03606/2026 del MMA — BNA 05742002-2 y red de monitoreo cuenca Río Maipo

**Fecha del reporte:** 2027-01-01
**Fuente primaria:** PDF de la Resolución Exenta N° 03606/2026 del Ministerio del Medio Ambiente (MMA), descargado de https://transparencia.mma.gob.cl/transparencia/Lobby/2026/Resoluci%C3%B3n%20Exenta%2003606-2026.pdf (guardado en /tmp/res_3606_2026.pdf, 98 páginas, convertido a texto con `pdftotext -layout`).
**Fecha del documento:** Santiago, jueves 2 de julio de 2026.
**Materia:** Aprueba bases administrativas, técnicas y documentos anexos para la licitación pública "CONSULTORÍA RED DE OBSERVACIÓN DE LA NORMA SECUNDARIA DE CALIDAD AMBIENTAL (NSCA) DE LA CUENCA RÍO MAIPO 2026-2027". También revoca la Res. Exenta N° 271/2018 (rectificada por N° 354/2018).
**Sistema de referencia de coordenadas:** Datum WGS-84, proyección UTM, Huso 19 (sur). Las estaciones de muestreo de peces se describen con "coordenadas proyectadas: UTM - WGS 84 19S".

---

## (a) ¿El PDF menciona 05742002-2? ¿Qué dice?

**SÍ. El código 05742002-2 aparece en el documento**, en la Tabla 1 ("Áreas de vigilancia y estaciones de monitoreo de la Red de Observación y la Red de Control de la NSCA Cuenca río Maipo"), fuente citada: "Elaboración propia a partir de la Resolución Exenta N° 354/2018 SMA".

| Campo | Valor |
|---|---|
| Código de área de vigilancia | PU-1 |
| Estación de monitoreo | Estero Puangue antes Puente Curacaví |
| Tramo | De Naciente Estero Puangue Hasta Puangue en Curacaví |
| **Código BNA** | **05742002-2** |
| Coordenada UTM E (m) | 299.385 |
| Coordenada UTM N (m) | 6.302.738 |
| Datum / Huso | WGS-84 / Huso 19 H (sur) |
| Tipo de estación | Control* (Red de Control) |

**Conversión UTM → Lat/Lon (verificación, EPSG:32719 → EPSG:4326):**
- Latitud: -33.395945
- Longitud: -71.157033

Esto coincide prácticamente exactamente con la coordenada citada en el contexto del proyecto para la Res. SMA 1799/2020 ('Estero Puangue antes de Curacaví', -33.39595, -71.15703), por lo que **05742002-2 es un código BNA real del sistema de la DGA/SMA**, simplemente ausente del shapefile catálogo oficial `EstacionesCalidadAguas.zip` revisado con anterioridad.

Además, en el mismo subcuenca del Estero Puangue figuran dos estaciones más:

| Código área | Estación | Código BNA | E (m) | N (m) | Latitud (aprox.) | Longitud (aprox.) | Tipo |
|---|---|---|---|---|---|---|---|
| PU-1 | Estero Puangue antes Puente Curacaví | 05742002-2 | 299.385 | 6.302.738 | -33.395945 | -71.157033 | Control* |
| PU-1 Obs | Estero Puangue antes de junta con Quebrada Las Lajas | 05741003-5 | 299.624 | 6.318.119 | -33.257353 | -71.151054 | Observación |
| PU-2 | Estero Puangue en Ruta 78 | 05746001-6 | 283.311 | 6.272.919 | -33.661553 | -71.336964 | Control* |

Todas aparecen también en Tabla 6 (estaciones de muestreo para biomonitoreo de peces, cauce PUANGUE) de la misma resolución.

---

## (b) Tabla de puntos de muestreo, código BNA y coordenadas halladas (Tabla 1 del documento)

Red de Control (11 estaciones) + Red de Observación (22 estaciones). Coordenadas UTM, Datum WGS-84, Huso 19 H. Lat/lon convertidos desde UTM (aprox.).

| Área | Estación / Tramo | Código BNA | E (m) | N (m) | Latitud | Longitud | Tipo |
|---|---|---|---|---|---|---|---|
| MA-1 | Río Maipo en las Melosas (Naciente Río Maipo → Confluencia Río Volcán) | 05701002-9 | 389.123 | 6.253.669 | -33.607116 | -70.475029 | Control* |
| MA-2 | Río Maipo en San José de Maipo (Confluencia Río Volcán → Confluencia Río Colorado) | 05704008-4 | 374.482 | 6.277.844 | -33.395064 | -70.609192 | Control* |
| MA-2 Obs. | Río Maipo después de Estero Manzanito | 05704012-2 | 379.767 | 6.265.905 | -33.503295 | -70.559039 | Observación |
| MA-3 | Río Maipo antes de junta río Clarillo (Confluencia Río Colorado → Confluencia Río Clarillo) | 05710009-5 | 349.200 | 6.276.367 | -33.408524 | -70.876327 | Control* |
| MA-3 obs | Río Maipo antes de canal San Carlos | 05710011-7 | 361.823 | 6.281.734 | -33.359560 | -70.757780 | Observación |
| MA-4 | Río Maipo en Naltahua (Confluencia Río Clarillo → Confluencia Río Mapocho) | 05717005-0 | 322.141 | 6.266.233 | -33.500781 | -71.121025 | Control* |
| MA-5 | Río Maipo en Cabimbao (Confluencia Río Mapocho → aguas arriba puerta Lo Gallardo) | 05748001-7 | 265.650 | 6.260.741 | -33.550244 | -71.632707 | Control* |
| MA-5 Obs | Río Maipo después de junta con Estero Cholqui | 05740010-2 | 289.204 | 6.265.497 | -33.507608 | -71.414884 | Observación |
| MA-6 | Río Maipo en Desembocadura (aguas arriba puerta Lo Gallardo → Desembocadura Río Maipo) | **Sin código BNA** | 258.841 | 6.275.690 | -33.414963 | -71.691919 | Observación |
| AN-1 | Río Angostura en Valdivia de Paine (Naciente Río Angostura → Confluencia Río Maipo) | 05716001-2 | 325.666 | 6.257.192 | -33.583497 | -71.088543 | Control* |
| AN-1 obs | Río Angostura aguas arriba de puente Champa | 05715006-8 | 337.181 | 6.251.722 | -33.632978 | -70.980725 | Observación |
| MP-1 | Río Mapocho en los Almendros (Confluencia Estero Arrayán → Confluencia Río Maipo) | 05722002-3 | 365.034 | 6.306.676 | -33.140226 | -70.727370 | Control* |
| MP-2 | Río Mapocho en el Monte (De Confluencia Estero Arrayán → Confluencia Río Maipo) | 05737005-k | 316.634 | 6.271.315 | -33.453449 | -71.177085 | Control* |
| MP-2.1 Obs | Río Mapocho después de junta con Estero Hualtatas | 05730060-4 | 357.994 | 6.306.341 | -33.143273 | -70.791181 | Observación |
| MP-2.2 Obs | Río Mapocho después de junta con estero Colina | 05730058-2 | 330.571 | 6.297.609 | -33.221946 | -71.042670 | Observación |
| MP-2.3 Obs | Río Mapocho después de junta con Zanjón de la Aguada | 05737020-3 | 328.280 | 6.286.259 | -33.326889 | -71.063836 | Observación |
| LA-1 | Estero Lampa antes Río Mapocho (Naciente Estero Tiltil → Confluencia Río Mapocho) | 05736001-1 | 330.082 | 6.298.707 | -33.211947 | -71.047154 | Control* |
| PU-1 | Estero Puangue antes Puente Curacaví | **05742002-2** | 299.385 | 6.302.738 | -33.395945 | -71.157033 | Control* |
| PU-1 Obs | Estero Puangue antes de junta con Quebrada Las Lajas | **05741003-5** | 299.624 | 6.318.119 | -33.257353 | -71.151054 | Observación |
| PU-2 | Estero Puangue en Ruta 78 | **05746001-6** | 283.311 | 6.272.919 | -33.661553 | -71.336964 | Control* |
| VOL Obs | Río Volcán antes río Maipo | 05702006-7 | 387.236 | 6.258.616 | -33.574355 | -70.420099 | Observación |
| YESO Obs | Río Yeso antes junta río Maipo | 05703003-8 | 386.146 | 6.260.844 | -33.553868 | -70.430208 | Observación |
| OL Obs | Río Olivares antes de junta con Río Colorado | 05706001-8 | 394.602 | 6.294.856 | -33.246762 | -70.361177 | Observación |
| COL-1 Obs | Río Colorado antes junta Río Olivares | 05707004-8 | 394.882 | 6.293.537 | -33.260845 | -70.358557 | Observación |
| COL-2 Obs | Río Colorado antes junta Río Maipo | 05707002-1 | 373.148 | 6.282.685 | -33.405263 | -70.620270 | Observación |
| CLAR-1 Obs | Río Clarillo entre quebrada La Tinaja | 05711005-8 | 363.459 | 6.267.114 | -33.492822 | -70.743031 | Observación |
| CLAR-2 Obs | Río Clarillo antes junta Río Maipo | 05711001-5 | 348.814 | 6.275.845 | -33.413198 | -70.880001 | Observación |
| MOL Obs | Río Molina antes junta río San Francisco | 05720001-4 | 370.096 | 6.306.438 | -33.142416 | -70.674628 | Observación |
| EYL Obs | Estero Yerba Loca antes junta río San Francisco | 05721001-k | 373.071 | 6.309.670 | -33.113410 | -70.621209 | Observación |
| FRA obs | Río San Francisco antes junta estero Yerba Loca | 05721002-8 | 372.977 | 6.310.343 | -33.107344 | -70.622080 | Observación |
| EA obs | Estero Arrayán en la Montosa | 05722001-5 | 364.173 | 6.311.257 | -33.099219 | -70.735472 | Observación |
| ECO obs | Estero Colina en compuerta Vargas | 05735002-4 | 347.582 | 6.327.363 | -32.954156 | -70.892213 | Observación |
| MZ-1 | Estero Manzanito en Puente (Naciente Estero Manzanito → Confluencia Río San Francisco) | 05721018-4 | 376.153 | 6.309.378 | -33.116106 | -70.592793 | Observación |

**Nota:** MA-6 (Río Maipo en Desembocadura) figura explícitamente como "Sin código BNA". Las lat/long de esta tabla son conversiones desde los UTM del documento (verificación de PU-1 coincide con la cita de SMA 1799/2020).

---

## (c) Puntos del mapa (agua-mapa) que podrían complementarse

Sobre la base de esta resolución, se sugiere evaluar la incorporación/actualización en el mapa de calidad de agua del proyecto agua-mapa:

1. **PU-1 / 05742002-2 — Estero Puangue antes Puente Curacaví** (-33.395945, -71.157033): estación tipo Control de la Red de Control NSCA. Es el punto que faltaba por el código BNA no encontrado en el catálogo DGA; este documento valida su existencia y coordenada.
2. **PU-2 / 05746001-6 — Estero Puangue en Ruta 78** (-33.661553, -71.336964): estación Control adicional del Estero Puangue, útil para cubrir el tramo medio/bajo del estero.
3. **PU-1 Obs / 05741003-5 — Estero Puangue antes de junta con Quebrada Las Lajas** (-33.257353, -71.151054): estación de Observación aguas arriba de PU-1.
4. Resto de estaciones de la Red de Control y Red de Observación de la cuenca Río Maipo listadas en la tabla (b) (ríos Maipo, Mapocho, Angostura, Clarillo, Colorado, Olivares, Molina, San Francisco, Yerba Loca, Arrayán, Colina, Manzanito, Volcán, Yeso), con sus códigos BNA y coordenadas UTM WGS-84 Huso 19.
5. **MA-6 — Río Maipo en Desembocadura**: punto de monitoreo relevante (observación) que figura **sin código BNA**; si se incorpora al mapa, debería anotarse como sin código BNA asignado en esta fuente.

Coordenadas de entrega del consultor (bases técnicas, anexo cartografía): Datum WGS-84, proyección UTM, Huso 19 sur (IGM), aplicable a toda la región aunque parte esté en huso 18.

---

## (d) Conclusión sobre 05742002-2

**05742002-2 existe y es un código BNA oficial**, no un código alternativo ni erróneo. La Res. Exenta 03606/2026 del MMA (2-jul-2026), en su Tabla 1 de áreas de vigilancia y estaciones de monitoreo de la NSCA Cuenca Río Maipo, lo asigna a la estación **PU-1: Estero Puangue antes Puente Curacaví**, con coordenadas UTM Datum WGS-84 Huso 19 H (E 299.385 m, N 6.302.738 m), tipo de estación **Control*** de la Red de Control. Su conversión a geográficas da -33.395945, -71.157033, que coincide con la coordenada previamente citada del Estero Puangue antes de Curacaví de la Res. SMA 1799/2020. Su ausencia en el shapefile `EstacionesCalidadAguas.zip` del catálogo DGA se explica por que el catálogo revisado no contenía la estación, no porque el código sea inválido.

**No se modificó `datos_mapa.json` ni la tabla de mapeo**, conforme al encargo.

---

### Verificaciones realizadas
- PDF descargado (HTTP 200, 1.36 MB, 98 páginas) y convertido con `pdftotext -layout`.
- Búsquedas en el texto: `05742002`, `Puangue`, `Curacaví`, `BNA`, `coordenad`, `UTM`, `Datum`, `Huso`, `WGS`.
- Conversión de UTM a lat/lon con `pyproj` (EPSG:32719 → EPSG:4326); resultado de PU-1 coincide con la referencia SMA 1799/2020 (-33.39595, -71.15703).
