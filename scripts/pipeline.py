#!/usr/bin/env python3
"""
Pipeline maestro: ejecuta todos los pasos de reconstrucción secuencialmente.

Flujo:
  1. lane_snifa.py        -> assets/csv/snifa_lane.csv        (Carril SNIFA: URL ficha 536)
  2. lane_sniaqa.py       -> assets/csv/sniaqa_lane.csv       (Carril SNIAQA: URL informes DGA)
  3. unificar.py          -> assets/csv/datos_unificados.csv  (Unificar ambos carriles)
  4. mapear_nombres.py    -> assets/csv/datos_mapeados.csv    (Aplicar mapeo de nombres)
  5. mapear_coordenadas.py-> assets/csv/datos_con_coords.csv  (Agregar coordenadas)
  6. mapear_bna_coords.py -> assets/csv/datos_con_coords.csv  (Asignar coordenadas desde catálogo DGA por BNA)
  7. csv_final.py         -> assets/csv/datos_final.csv       (CSV final consolidado)
  8. csv_a_json.py        -> datos_mapa.json           (Convertir a JSON para index.html)

Salida final:
  - agua-mapa/assets/csv/datos_final.csv (CSV equivalente)
  - agua-mapa/datos_mapa.json (JSON para index.html)

Uso: python3 pipeline.py
"""
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
MAPAFOLDER = os.path.dirname(BASE)  # agua-mapa/
ASSETS = os.path.join(MAPAFOLDER, "assets")  # agua-mapa/assets/

STEPS = [
    ("lane_snifa.py", "Carril SNIFA (URL ficha 536)"),
    ("lane_sniaqa.py", "Carril SNIAQA (URL informes DGA)"),
    ("unificar.py", "Unificar carriles SNIFA + SNIAQA"),
    ("mapear_nombres.py", "Mapear nombres de puntos a oficiales"),
    ("mapear_coordenadas.py", "Agregar coordenadas a los puntos"),
    ("mapear_bna_coords.py", "Asignar coordenadas desde catálogo DGA por BNA"),
    ("csv_final.py", "Generar CSV final consolidado"),
    ("csv_a_json.py", "Convertir CSV final a datos_mapa.json"),
]


def run_step(script, descripcion):
    print(f"\n{'='*60}")
    print(f"PASO: {descripcion}")
    print(f"Script: {script}")
    print(f"{'='*60}")
    result = subprocess.run([sys.executable, script], cwd=BASE,
                            capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr, file=sys.stderr)
    if result.returncode != 0:
        print(f"\n❌ FALLO en paso: {script} (código {result.returncode})")
        return False
    print(f"✅ OK: {script}")
    return True


def main():
    print("Pipeline de reconstrucción datos_mapa.json")
    print("=" * 60)

    fallos = []
    for script, desc in STEPS:
        ok = run_step(script, desc)
        if not ok:
            fallos.append(script)

    print("\n" + "=" * 60)
    if fallos:
        print(f"⚠️  Pipeline completado con {len(fallos)} fallo(s):")
        for f in fallos:
            print(f"   - {f}")
        sys.exit(1)
    else:
        print("✅ Pipeline completado exitosamente")
        print("\nSalidas:")
        print(f"  CSV final: {os.path.join(ASSETS, 'csv', 'datos_final.csv')}")
        print(f"  JSON mapa: {os.path.join(os.path.dirname(BASE), 'datos_mapa.json')}")


if __name__ == "__main__":
    main()
