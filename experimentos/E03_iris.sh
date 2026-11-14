#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Experimento E03_iris: ver docs/protocolo_experimental.md, seccion 7.
exec $HOME/venvs/ds/bin/python ejecutor.py E03_iris "$@"
