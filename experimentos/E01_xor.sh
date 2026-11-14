#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Experimento E01_xor: ver docs/protocolo_experimental.md, seccion 7.
exec $HOME/venvs/ds/bin/python ejecutor.py E01_xor "$@"
