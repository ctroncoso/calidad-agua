#!/usr/bin/env python3
"""Servidor HTTP local para visualizar el prototipo del mapa calidad de agua.

Uso:
    python3 serve.py
    
Luego abre en el navegador:
    http://localhost:8000

El servidor servirá archivos desde el directorio actual, incluyendo:
  - prototipo_index.html (el mapa con Leaflet + tabla sincronizada)
  - datos_mapa.json (cargado dinámicamente por el HTML)
  - datos_mapa.js (opcional, solo si el HTML lo referencia)

Presiona Ctrl+C para detener el servidor.
"""

import http.server
import socketserver
import os
import sys

PORT = 8000
Handler = http.server.SimpleHTTPRequestHandler

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print(f"\nServidor HTTP iniciado en http://localhost:{PORT}")
print("Sirviendo desde:", os.getcwd())
print("Abre tu navegador en la dirección de arriba.")
print("Presiona Ctrl+C para detener.\n")

try:
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()
except KeyboardInterrupt:
    print("\nServidor detenido.")
    sys.exit(0)
