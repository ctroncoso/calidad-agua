# Calidad de Agua — Los Bronces / Cuenca Maipo-Mapocho

Mapa interactivo de calidad de agua que integra datos de dos fuentes oficiales chilenas:

- **SNIFA** (SMA): Reportes diarios MUT de la mina Los Bronces (Anglo American), medida 3 (ríos y esteros).
- **SNIAQA** (MOP/DGA): Informes de ensayo de laboratorio ambiental de la Red NSCA (calidad de aguas DGA).

Los datos se extraen directamente desde las URLs oficiales, se unifican, se georreferencian con el catálogo de la DGA (BNA → UTM → lat/lon) y se generan un CSV consolidado y un JSON para el mapa Leaflet (`datos_mapa.json`), consumido por `index.html` (desplegado en GitHub Pages).

## Estructura del proyecto

```
agua-mapa/
├── index.html          # Mapa Leaflet (GitHub Pages)
├── datos_mapa.json     # JSON final (generado por el pipeline)
├── serve.py            # Servidor local para desarrollo
├── requirements.txt    # Dependencias Python
├── scripts/            # Scripts del pipeline (lane_*, unificar, mapear_*, csv_*)
├── assets/             # Datos del pipeline (csv, json, tablas de mapeo)
├── doc/                # Documentación y reportes
│   └── PIPELINE.md     # Documentación completa del pipeline y cada script
└── tmp/                # Trabajo/investigación (gitignorado)
```

Ver [doc/PIPELINE.md](doc/PIPELINE.md) para la documentación detallada de cada script del pipeline.

## Clonar

```bash
git clone https://github.com/ctroncoso/calidad-agua.git
cd calidad-agua
```

## Instalar dependencias

Requiere Python 3.10+ y [uv](https://docs.astral.sh/uv/) (instalación: `curl -LsSf https://astral.sh/uv/install.sh | sh`).

### Python (con uv)

```bash
# Crear entorno virtual e instalar dependencias
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### Binarios del sistema

```bash
# Debian/Ubuntu
sudo apt install poppler-utils curl

# Arch
sudo pacman -S poppler curl
```

`poppler-utils` provee `pdftotext` para extraer el texto de los PDFs; `curl` para las descargas.

## Ejecutar el pipeline

```bash
python3 scripts/pipeline.py
```

Esto ejecuta secuencialmente los 8 pasos: descarga SNIFA → descarga SNIAQA → unificación → mapeo de nombres → asignación de coordenadas → asignación por BNA (catálogo DGA) → CSV final → JSON.

Salidas:
- `assets/csv/datos_final.csv` — CSV consolidado
- `datos_mapa.json` — JSON para el mapa

## Servidor local

```bash
python3 serve.py
```

Abrir en el navegador: `http://localhost:8000`

(El JSON se carga con `fetch()`, por lo que se necesita un servidor local para desarrollo; no funciona con `file://`.)

## GitHub Pages

El sitio desplegado usa solo `index.html` + `datos_mapa.json`:

- URL: https://ctroncoso.github.io/calidad-agua/
- Repo: https://github.com/ctroncoso/calidad-agua

La rama `main` es la que se publica; `dev` queda local para el trabajo de desarrollo.
