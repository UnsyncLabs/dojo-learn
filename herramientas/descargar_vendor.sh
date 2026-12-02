#!/usr/bin/env bash
# Copyright Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
#
# Descarga las librerías de terceros a web/vendor/ (Pyodide y CodeMirror 5).
# Así la página no depende de ningún CDN cuando está abierta.
# Cada paquete se baja del registro de npm y se comprueba su suma SHA-512
# (la misma "integrity" que publica npm) antes de descomprimirlo.

set -euo pipefail

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
VENDOR="$RAIZ/web/vendor"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

PYODIDE_VER="314.0.8"
PYODIDE_SHA="74Wq1kXOC+CCEzAfxuRAO701nAcCMLjf8NrwvWpu8S41dVMXwXmLQ05dYB+F4e46AdnGo0oq7YHSVUpHsoarLQ=="
vendor_python="${DOJO_VENDOR_PYTHON:-python3}"
CM_VER="5.65.21"
CM_SHA="6teYk0bA0nR3QP0ihGMoxuKzpl5W80FpnHpBJpgy66NK3cZv5b/d/HY8PnRvfSsCG1MTfr92u2WUl+wT0E40mQ=="

# bajar URL ARCHIVO SUMA: descarga y aborta si la suma no coincide.
bajar() {
  curl -fsSL "$1" -o "$2"
  local suma
  suma="$(openssl dgst -sha512 -binary "$2" | openssl base64 -A)"
  if [[ "$suma" != "$3" ]]; then
    echo "ERROR: la suma de $1 no coincide" >&2
    exit 1
  fi
}

echo "Descargando Pyodide $PYODIDE_VER..."
bajar "https://registry.npmjs.org/pyodide/-/pyodide-$PYODIDE_VER.tgz" "$TMP/pyodide.tgz" "$PYODIDE_SHA"
echo "Descargando CodeMirror $CM_VER..."
bajar "https://registry.npmjs.org/codemirror/-/codemirror-$CM_VER.tgz" "$TMP/cm.tgz" "$CM_SHA"

rm -rf "$VENDOR"
mkdir -p "$VENDOR/pyodide" "$VENDOR/codemirror"

# Pyodide: el paquete npm trae el intérprete (wasm), la librería estándar y el cargador.
tar -xzf "$TMP/pyodide.tgz" -C "$TMP"
cp "$TMP"/package/pyodide.js "$TMP"/package/pyodide.mjs "$TMP"/package/pyodide.asm.* \
   "$TMP"/package/python_stdlib.zip "$TMP"/package/pyodide-lock.json "$VENDOR/pyodide/"

# CodeMirror 5: núcleo, modos Python y Rust cubiertos por el checksum del paquete, addons de paréntesis y sugerencias, tema oscuro.
mkdir "$TMP/cm" && tar -xzf "$TMP/cm.tgz" -C "$TMP/cm"
cp "$TMP/cm/package/lib/codemirror.js" "$TMP/cm/package/lib/codemirror.css" \
   "$TMP/cm/package/mode/python/python.js" "$TMP/cm/package/mode/rust/rust.js" \
   "$TMP/cm/package/addon/mode/simple.js" "$TMP/cm/package/addon/edit/matchbrackets.js" \
   "$TMP/cm/package/addon/hint/show-hint.js" "$TMP/cm/package/addon/hint/show-hint.css" \
   "$TMP/cm/package/theme/material-darker.css" "$VENDOR/codemirror/"

# Jedi y parso (autocompletado): ruedas de Python puro que Pyodide carga con
# loadPackage("jedi"). No vienen en el paquete npm, se bajan de la CDN de
# Pyodide y se comprueba el sha256 que trae pyodide-lock.json.
for paquete in jedi parso; do
  read -r archivo suma < <("$vendor_python" -c '
import json, sys
p = json.load(open(sys.argv[1]))["packages"][sys.argv[2]]
print(p["file_name"], p["sha256"])' "$VENDOR/pyodide/pyodide-lock.json" "$paquete")
  # Python on Windows prints CRLF; drop the carriage return before comparing.
  suma="${suma%$'\r'}"
  echo "Descargando $archivo..."
  curl -fsSL "https://cdn.jsdelivr.net/pyodide/v$PYODIDE_VER/full/$archivo" -o "$VENDOR/pyodide/$archivo"
  if [[ "$(openssl dgst -sha256 -r "$VENDOR/pyodide/$archivo" | cut -d" " -f1)" != "$suma" ]]; then
    echo "ERROR: la suma de $archivo no coincide" >&2
    exit 1
  fi
done

echo "Listo: $VENDOR"
