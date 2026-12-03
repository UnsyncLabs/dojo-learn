#!/usr/bin/env bash
# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
#
# Arranca el Python Dojo en http://127.0.0.1:8810
# Sólo escucha en 127.0.0.1.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -f web/dist/app.js ]]; then
  echo "Falta web/dist: ejecuta npm ci && npm run build" >&2
  exit 1
fi
if [[ ! -d web/vendor ]]; then
  echo "Falta web/vendor: ejecuta herramientas/descargar_vendor.sh" >&2
  exit 1
fi
# DOJO_PUERTO cambia el puerto (para una instancia de pruebas con DOJO_DATOS, DOJO_RETOS y DOJO_RUTAS).
exec .venv/bin/uvicorn servidor.app:app --host 127.0.0.1 --port "${DOJO_PUERTO:-8810}" "$@"
