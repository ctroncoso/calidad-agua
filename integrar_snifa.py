#!/usr/bin/env python3
"""Integra datos SNIFA (repo mapocho_sim) al mapa existente (datos_mapa.json/js).

Lee:
  snifa_data/sma_puntos.json     -> 19 estaciones con lat/lon
  snifa_data/sma_mediciones.csv  -> mediciones por estacion/parametro/fecha
Y actualiza:
  datos_mapa.json  (merge: puntos SNIAQA existentes + 19 puntos SNIFA)
  datos_mapa.js    (window.MAPA_DATA = ...)

Cada punto SNIFA se añade a 'points' con las últimas 5 fechas de medición y
valores por parametro (mapeados a las claves internas del mapa), más
'properties' con codigo, fuente 'SNIFA/SMA', cuerpo, UTM y lat/lon.
"""
import csv, json, collections

BASE = '/home/ctroncoso/.openclaw/workspace/coordinator/agua-mapa'
SNIFA_DIR = BASE + '/snifa_data'

# codigo de parametro SNIFA -> clave interna del mapa (misma que lab_measurements)
PARAM_ALIAS = {
    'ph': 'ph', 'acidez': 'ph',
    'temp': 'temperatura', 'ce': 'conductividad', 'od': 'od',
    'as': 'as', 'cu': 'cu', 'mn': 'mn', 'mo': 'mo', 'ni': 'ni',
    'pb': 'pb', 'zn': 'zn', 'cd': 'cd', 'cr': 'cr', 'al': 'al',
    'cl': 'cl-', 'so4': 'so4', 'sdt': 'sdt',
    'al_dis': 'al-d', 'cu_dis': 'cu-d', 'mn_dis': 'mn-d', 'zn_dis': 'zn-d',
}

MAIN_PARAMS = [
    'temperatura', 'ph', 'conductividad', 'od', 'od-sat', 'turbiedad', 'alcalinidad',
    'cl-', 'so4', 'n-no3', 'p-po4', 'cr', 'ni-d', 'zn-d',
    'ni', 'zn', 'ca+2', 'mg+2', 'cu', 'as', 'fe', 'pb', 'pb-d', 'k+', 'na+',
    'al', 'cd', 'co', 'mn', 'mo', 'se', 'sdt',
]

# Mapeo de siglas usadas en sma_mediciones.csv -> nombres oficiales de sma_puntos.json
SIGLA_TO_OFICIAL = {
    'QV-ASF': 'Quebrada Valenzuela antes Estero San Francisco',
    'SF-V2950': 'Estero San Francisco En Vertedero 2950',
    'ED-AEP': 'Estero Dolores antes Estero Plomo',
    'ED-Km42': 'Vega Dolores Km 42',
    'SF-VT1': 'Estero San Francisco en Ventana 1 (Entrada Tunel)',
    'Q-Los Piches': 'Quebrada Los Piches antes Estero San Francisco',
    'RM-PSE': 'Aguas arriba planta San Enrique',
    'P2-QV': 'Punto 2 Quebrada Valenzuela',
    'AA-QLP': 'Aguas abajo quebrada Los Piches',
    'PLS afluente (99-113)': 'PLS Afluente Planta Neutralización',
}


def load_snifa_points():
    with open(SNIFA_DIR + '/sma_puntos.json', encoding='utf-8') as f:
        raw = json.load(f)
    return {nombre: {
        'lat': d['lat'], 'lon': d['lon'], 'codigo': d['codigo'],
        'cuerpo': d['cuerpo'], 'este': d['este'], 'norte': d['norte'],
        'huso': d['huso'],
    } for nombre, d in raw.items()}


def load_snifa_mediciones():
    meds = collections.defaultdict(list)
    with open(SNIFA_DIR + '/sma_mediciones.csv', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            key = PARAM_ALIAS.get(row['parametro'].strip())
            if key is None:
                continue
            valor = row['valor'].strip()
            if not valor or valor == '*':
                continue
            try:
                val = float(valor)
            except ValueError:
                continue
            punto = row['punto'].strip()
            # Resolver sigla a nombre oficial si aplica
            punto_oficial = SIGLA_TO_OFICIAL.get(punto, punto)
            meds[punto_oficial].append({
                'param': key,
                'fecha': row['fecha'].strip(),
                'valor': val,
                'grupo': row['grupo'].strip() if row['grupo'] else None,
                'unidad': row['unidad'].strip() if row['unidad'] else None,
            })
    return meds


def build_combined():
    puntos_snifa = load_snifa_points()
    meds = load_snifa_mediciones()

    with open(BASE + '/datos_mapa.json', encoding='utf-8') as f:
        data = json.load(f)

    points = data['points']
    geo_features = data['geojson']['features']
    puntos_existentes = {f['properties']['punto'] for f in geo_features}
    added = 0
    for nombre_snifa, info in puntos_snifa.items():
        ms = meds.get(nombre_snifa, [])
        if not ms:
            for cand in meds:
                if nombre_snifa.lower() in cand.lower() or cand.lower() in nombre_snifa.lower():
                    ms = meds[cand]
                    break
        if not ms:
            print(f"! Sin mediciones para {nombre_snifa}")
            continue

        # fecha -> {param: medicion (ultima)}
        by_date = collections.defaultdict(dict)
        for m in ms:
            by_date[m['fecha']][m['param']] = m

        fechas = sorted(by_date.keys())[-5:]  # ultimas 5 fechas
        params_presentes = set()
        for f in fechas:
            params_presentes.update(by_date[f].keys())

        v = {p: [None] * len(fechas) for p in MAIN_PARAMS if p in params_presentes}
        for i, fecha in enumerate(fechas):
            for param, m in by_date[fecha].items():
                if param in v:
                    v[param][i] = m['valor']

        props = {
            'codigo': info['codigo'],
            'fuente': 'SNIFA/SMA',
            'cuerpo': info['cuerpo'],
            'este': info['este'],
            'norte': info['norte'],
            'huso': info['huso'],
            'lat': info['lat'],
            'lon': info['lon'],
        }
        points[nombre_snifa] = {'d': fechas, 'v': v, 'properties': props}

        # geojson feature para el marcador (color rojo: SNIFA/SMA)
        if nombre_snifa not in puntos_existentes:
            geo_features.append({
                'type': 'Feature',
                'properties': {
                    'nombre': nombre_snifa,
                    'punto': nombre_snifa,
                    'cauce': 'Río' if 'río' in info['cuerpo'].lower() else 'Canal',
                    'bna': info['codigo'],
                    'bna_tipo': 'snifa',
                    'latitud': info['lat'],
                    'longitud': info['lon'],
                    'fuente': 'SNIFA/SMA (ficha 536)',
                    'color': '#e63946',
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [info['lon'], info['lat']],
                },
            })
        added += 1
        print(f"  + {nombre_snifa}: {len(fechas)} fechas, {len(params_presentes)} params")

    data['meta']['n_total'] = len(points)
    data['meta']['n_con_coord'] = len(points)
    data['meta']['n_snifa'] = added
    return data, added


def main():
    data, added = build_combined()
    with open(BASE + '/datos_mapa.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    with open(BASE + '/datos_mapa.js', 'w', encoding='utf-8') as f:
        f.write('// Generado por integrar_snifa.py (SNIAQA + SNIFA)\n')
        f.write('window.MAPA_DATA = ' + json.dumps(data, ensure_ascii=False) + '\n')
    print(f"Puntos SNIFA añadidos: {added}; total puntos: {len(data['points'])}")


if __name__ == '__main__':
    main()