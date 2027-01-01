# Reporte de Inconsistencias: CSV Corregido vs datos_mapa.json

## Resumen
- Puntos en CSV: 49
- Puntos en mapa (geojson): 66
- Puntos en CSV con coordenadas: 36
- Puntos en CSV sin coordenadas: 13

## Puntos en CSV pero NO en mapa geojson
- estero plomito: SIN COORDENADAS, cauce=Río, fuente=SIN BNA - requiere geocodificación
- rio san francisco en .: lat=-33.337193, lon=-70.385424, cauce=Río, fuente=BNA/DGA (calidad agua)

## Puntos en mapa geojson pero NO en CSV (probablemente puntos SNIFA)
- Agua Neutralizada: lat=-33.17429, lon=-70.33665, cauce=Canal, fuente=SNIFA/SMA (ficha 536)
- Aguas abajo quebrada Los Piches: lat=-33.21087, lon=-70.34324, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Aguas arriba planta San Enrique: lat=-33.36263, lon=-70.4735, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Estero Dolores antes Estero Plomo: lat=-33.16442, lon=-70.3332, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Estero El Plomo antes Estero Dolores: lat=-33.16427, lon=-70.33322, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Estero San Francisco En Vertedero 2950: lat=-33.17853, lon=-70.3367, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Estero San Francisco en Ventana 1 (Entrada Tunel): lat=-33.19804, lon=-70.341, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Estero San Francisco en Ventana 4 (Salida Tunel): lat=-33.22723, lon=-70.34627, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- PLS Afluente Planta Neutralización: lat=-33.17652, lon=-70.3358, cauce=Canal, fuente=SNIFA/SMA (ficha 536)
- Punto 2 Quebrada Valenzuela: lat=-33.19272, lon=-70.34118, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Quebrada Los Piches antes Estero San Francisco: lat=-33.21222, lon=-70.33646, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Quebrada Valenzuela antes Estero San Francisco: lat=-33.19251, lon=-70.33735, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- RM-LA: lat=-33.37389, lon=-70.39812, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- SF-AYL: lat=-33.3409, lon=-70.36411, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- SF-FPN: lat=-33.1754, lon=-70.3375, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- SF-PMS: lat=-33.2492, lon=-70.34492, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- SF-VTO: lat=-33.18258, lon=-70.33665, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- Vega Dolores Km 42: lat=-33.15103, lon=-70.31596, cauce=Río, fuente=SNIFA/SMA (ficha 536)
- YL-ASF: lat=-33.34459, lon=-70.36407, cauce=Río, fuente=SNIFA/SMA (ficha 536)

## Diferencias de coordenadas (CSV vs Mapa)
- **plomito/dolores**: ~51.1 km de diferencia
  - CSV:    lat=-33.16474, lon=-70.33203, fuente=Coordenada usuario (ref. terreno)
  - MAPA:   lat=-33.4629723, lon=-70.6826093, fuente=Nominatim (OpenStreetMap)

Total diferencias: 1

## Puntos en CSV sin coordenadas (requieren geocodificación)
- canal chinihue: fuente=BNA ficticio (sin coordenadas)
- canal lo aguirre: fuente=BNA ficticio (sin coordenadas)
- canal manresa: fuente=BNA ficticio (sin coordenadas)
- canal romero: fuente=BNA ficticio (sin coordenadas)
- canal san miguel: fuente=BNA ficticio (sin coordenadas)
- canal tuc castillo santa cruz: fuente=BNA ficticio (sin coordenadas)
- confluencia disputada: fuente=BNA ficticio (sin coordenadas)
- confluencia estero disputada aguas abajo del derrame: fuente=BNA ficticio (sin coordenadas)
- confluencia/ disputada: fuente=BNA ficticio (sin coordenadas)
- estero dolores: fuente=SIN BNA - requiere geocodificación
- estero plomito: fuente=SIN BNA - requiere geocodificación
- estero plomito dolores, afluente rio san francisco, aguas arriba del derrame: fuente=BNA ficticio (sin coordenadas)
- estero puangue antes curacavi: fuente=SIN BNA - requiere geocodificación

## Corregcciones aplicadas al CSV
- canal bombilla: -33.59749, -70.80906 (Punto 1 plano JVTRM)
- canal paico: -33.66667, -71.11667 (GeoNames)
- canal las mercedes: -33.47184, -71.26432 (GeoNames)
- canal san jose: -33.61667, -71.25 (GeoNames)
- canal esperanza alto: -33.58333, -70.91667 (GeoNames/OSM)
- canal esperanza bajo: -33.58333, -70.91667 (GeoNames/OSM)
- rio san francisco antes estero yerba loca: -33.344307871018785, -70.36451608097994 (Coordenada usuario)
- plomito/dolores: -33.16474, -70.33203 (Coordenada usuario)
