#!/usr/bin/env python3
"""Genera mapa_puntos_muestreo.html: mapa Leaflet + graficos por punto."""
import csv, json, html
from collections import defaultdict
from datetime import datetime

BASE = 'puntos_georeferenciados_final.csv'
MEDS = 'lab_measurements_tidy.csv'
OUT = 'mapa_puntos_muestreo.html'
DATOS_JSON = 'datos_mapa.json'
DATOS_JS = 'datos_mapa.js'

PARAM_GROUPS = [
    ("generales", "Parametros generales",
     ["ph", "temperatura", "conductividad", "od", "od-sat", "turbiedad", "alcalinidad"]),
    ("iones", "Iones y nutrientes",
     ["ca+2", "mg+2", "na+", "k+", "cl-", "so4", "n-no3", "p-po4"]),
    ("metales", "Metales totales",
     ["al", "as", "cd", "co", "cr", "cu", "fe", "mn", "mo", "ni", "pb", "se", "zn"]),
    ("disueltos", "Metales disueltos",
     ["al-d", "as-d", "cd-d", "co-d", "cr-d", "cu-d", "fe-d", "mn-d", "mo-d", "ni-d", "pb-d", "zn-d"]),
]


def clean_val(s):
    """Devuelve float, string '<x' si es no detectado, o None."""
    if s is None:
        return None
    t = str(s).strip()
    if not t or set(t) <= set('*'):
        return None
    t = t.replace('°C', '').replace(' ', '')
    if t.startswith('<'):
        try:
            return '<' + str(float(t[1:].replace(',', '.')))
        except ValueError:
            return None
    try:
        return float(t.replace(',', '.'))
    except ValueError:
        return None


def agg(vals):
    nums = [v for v in vals if isinstance(v, (int, float))]
    if nums:
        return round(sum(nums) / len(nums), 8)
    nds = [v for v in vals if isinstance(v, str) and v.startswith('<')]
    if nds:
        return nds[0]
    return None


def main():
    geo = list(csv.DictReader(open(BASE, encoding='utf-8')))
    meds = list(csv.DictReader(open(MEDS, encoding='utf-8')))
    valid_meds = [r for r in meds if clean_val(r['valor']) is not None]

    # Metadatos de parametros
    names = defaultdict(list)
    units = defaultdict(list)
    for r in meds:
        k = r['parametro_clave']
        if r['parametro'] not in names[k]:
            names[k].append(r['parametro'])
        if r['unidad'] not in units[k]:
            units[k].append(r['unidad'])

    params = {}
    for k, nm in names.items():
        cand = [x for x in nm if 'SM' not in x] or nm
        label = max(cand, key=len)
        params[k] = {'label': label, 'unit': units[k][0] if units[k] else ''}

    groups = []
    for gid, glabel, keys in PARAM_GROUPS:
        keys = [k for k in keys if k in params]
        groups.append({'id': gid, 'label': glabel, 'keys': keys})
    missing = set(params) - {k for g in groups for k in g['keys']}
    if missing:
        groups.append({'id': 'otros', 'label': 'Otros', 'keys': sorted(missing)})

    # Mediciones por (punto, fecha, parametro)
    bykey = defaultdict(list)
    for r in meds:
        v = clean_val(r['valor'])
        if v is None:
            continue
        iso = datetime.strptime(r['fecha_muestreo'], '%d-%m-%Y').strftime('%Y-%m-%d')
        bykey[(r['punto_normalizado'], iso, r['parametro_clave'])].append(v)

    # Fechas por punto (cualquier medicion valida)
    pdate = defaultdict(set)
    for (p, iso, k) in bykey:
        pdate[p].add(iso)

    # DATA compacta para el HTML
    points = {}
    for p, dates in pdate.items():
        dates = sorted(dates)
        vmap = {}
        for d in dates:
            for k in params:
                val = bykey.get((p, d, k))
                if val:
                    vmap.setdefault(k, {})[d] = agg(val)
        v = {k: [dm.get(d) for d in dates] for k, dm in vmap.items()}
        points[p] = {'d': dates, 'v': v}

    data = {'params': params, 'groups': groups, 'points': points}

    # GeoJSON de puntos
    con = [r for r in geo if r['latitud'] and r['longitud']]
    sin = [r for r in geo if not (r['latitud'] and r['longitud'])]

    features = []
    for r in con:
        cauce = r['cauce']
        color = '#1e90ff' if cauce == 'Río' else '#28a745'
        features.append({
            'type': 'Feature',
            'properties': {
                'nombre': r['estacion_oficial'] or r['punto_normalizado'],
                'punto': r['punto_normalizado'],
                'cauce': cauce,
                'bna': r['bna_final'] or 'Sin BNA',
                'bna_tipo': r['bna_tipo'],
                'latitud': float(r['latitud']),
                'longitud': float(r['longitud']),
                'fuente': r['fuente'],
                'color': color,
            },
            'geometry': {'type': 'Point', 'coordinates': [float(r['longitud']), float(r['latitud'])]},
        })
    geojson = {'type': 'FeatureCollection', 'features': features}

    lats = [float(r['latitud']) for r in con]
    lons = [float(r['longitud']) for r in con]
    center_lat, center_lon = sum(lats) / len(lats), sum(lons) / len(lons)

    # Payload dinamico: datos_mapa.json / datos_mapa.js
    sin_list = [{
        'punto': r['punto_normalizado'],
        'cauce': r['cauce'],
        'bna': r['bna_final'] or 'Sin BNA',
        'fuente': r['fuente'],
    } for r in sin]

    payload = {
        'meta': {
            'n_total': len(geo),
            'n_con_coord': len(con),
            'n_sin_coord': len(sin),
            'n_mediciones': len(valid_meds),
            'n_fechas': len({r['fecha_muestreo'] for r in valid_meds}),
            'center': [round(center_lat, 6), round(center_lon, 6)],
        },
        'params': params,
        'groups': groups,
        'points': points,
        'geojson': geojson,
        'sin_coord': sin_list,
    }

    datos = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
    open(DATOS_JSON, 'w', encoding='utf-8').write(datos + '\n')
    with open(DATOS_JS, 'w', encoding='utf-8') as f:
        f.write('// Datos del mapa — regenerado por make_mapa_html.py\n')
        f.write('// Se carga desde mapa_puntos_muestreo.html con <script src="datos_mapa.js">\n')
        f.write('window.MAPA_DATA = ' + datos + ';\n')

    HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Puntos de Muestreo - Calidad de Agua Los Bronces</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  #map { height: 600px; width: 100%; }
  .legend { background: white; padding: 10px; border-radius: 5px; box-shadow: 0 0 15px rgba(0,0,0,0.2); }
  .legend-item { display: flex; align-items: center; margin: 5px 0; }
  .color-dot { width: 12px; height: 12px; border-radius: 50%; margin-right: 8px; }
  .info { font-family: Arial, sans-serif; max-width: 940px; margin: 20px auto; }
  h1 { color: #2c3e50; }
  h2 { color: #344956; margin-top: 30px; }
  table { border-collapse: collapse; width: 100%; margin-top: 15px; }
  th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
  th { background-color: #f2f2f2; }
  .rio { color: #1e90ff; font-weight: bold; }
  .canal { color: #28a745; font-weight: bold; }
  .leaflet-popup-content { margin: 12px 14px; }
</style>
</head>
<body>
<h1>Puntos de Muestreo - Calidad de Agua Los Bronces</h1>
<div id="map"></div>
<div class="legend">
  <div class="legend-item"><span class="color-dot" style="background:#1e90ff;"></span>Río (SNIAQA)</div>
  <div class="legend-item"><span class="color-dot" style="background:#28a745;"></span>Canal (SNIFA)</div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
<script src="datos_mapa.js"></script>
<script>
  var DATA = window.MAPA_DATA || {};
  var map = L.map('map').setView(DATA.meta && DATA.meta.center ? DATA.meta.center : [-33.51, -70.67], 8);
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);

  var points = DATA.points || {};
  var geojson = DATA.geojson || { type: 'FeatureCollection', features: [] };

  // Agregar marcadores
  geojson.features.forEach(function(f) {
    var props = f.properties;
    var marker = L.circleMarker([props.latitud, props.longitud], {
      radius: 6,
      color: props.color || '#1e90ff',
      fillColor: props.color || '#1e90ff',
      fillOpacity: 0.8
    }).bindPopup('<b>' + props.nombre + '</b><br/>Cauce: ' + props.cauce + '<br/>BNA: ' + props.bna + '<br/>Fuente: ' + props.fuente);
    marker.addTo(map);
  });

  // Tabla de puntos
  var info = document.createElement('div');
  info.className = 'info';
  info.innerHTML = '<h2>Puntos (' + Object.keys(points).length + ')</h2>';
  document.body.appendChild(info);

  var table = document.createElement('table');
  table.innerHTML = '<tr><th>Punto</th><th>Cauce</th><th>BNA</th><th>Fuente</th><th>Fechas</th><th>Parametros</th></tr>';
  Object.keys(points).sort().forEach(function(nombre) {
    var p = points[nombre];
    var feat = geojson.features.find(function(f) { return f.properties && f.properties.punto === nombre; });
    var props = feat ? feat.properties : {};
    var paramsConDatos = Object.keys(p.v).filter(function(k) { return p.v[k].some(function(v) { return v != null; }); });
    var row = '<tr>' +
      '<td>' + nombre + '</td>' +
      '<td>' + (props.cauce || '—') + '</td>' +
      '<td>' + (props.bna || '—') + '</td>' +
      '<td>' + (props.fuente || '—') + '</td>' +
      '<td>' + p.d.length + '</td>' +
      '<td>' + paramsConDatos.length + '</td>' +
      '</tr>';
    table.innerHTML += row;
  });
  info.appendChild(table);
</script>
</body>
</html>'''

    open(OUT, 'w', encoding='utf-8').write(HTML_TEMPLATE)
    print(f'OK -> {OUT} + {DATOS_JS} + {DATOS_JSON}')
    print(f'puntos: {len(geo)} total, {len(con)} con coord, {len(sin)} sin coord')
    print(f'data points: {len(points)}, params: {len(params)}, groups: {len(groups)}')


if __name__ == '__main__':
    main()