#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Claude (Opus 5.5)
#
# Install the pinned PyInstaller for the desktop sidecar, plus any extra
# packages given as arguments (for example "." for Dojo itself).
#
# On Windows the bootloader is compiled from source here instead of using the
# prebuilt one in the wheel. The prebuilt bootloader is shared by every
# PyInstaller program, including malware, so antivirus tools flag it often.
#
#   bash escritorio/instalar_pyinstaller.sh .
set -euo pipefail

args=(-c escritorio/sidecar-constraints.txt "$@" "PyInstaller==6.22.3")
if [ "$(python -c 'import sys; print(sys.platform)')" != win32 ]; then
  python -m pip install "${args[@]}"
  exit 0
fi

log="$(mktemp)"
export PYINSTALLER_COMPILE_BOOTLOADER=1
if ! python -m pip install -v --no-binary pyinstaller "${args[@]}" > "$log" 2>&1; then
  tail -n 80 "$log"
  exit 1
fi
# waf prints one "Compiling" line per bootloader source file.
compiled="$(grep -c "Compiling" "$log" || true)"
rm -f "$log"
if [ "$compiled" -eq 0 ]; then
  echo "PyInstaller was installed without compiling its bootloader." >&2
  exit 1
fi
echo "PyInstaller bootloader compiled from source ($compiled files)."
