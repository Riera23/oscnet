#!/usr/bin/env bash
# Iris, protocolo de docs/protocolo_iris.md: arranque hardware, paso adaptativo, particion por semilla,
# T libre 30 / T perturbada 15, 200 epocas, 30 semillas.
set -euo pipefail
cd "$(dirname "$0")"
seq 0 29 | xargs -P 12 -I{} sh -c 'OSC_DEVICE=cpu OMP_NUM_THREADS=1 "$HOME/venvs/ds/bin/python" -I worker.py "{\"experimento\":\"E03_iris_protocolo\",\"nombre\":\"iris_proto\",\"seed\":{},\"dataset\":\"iris\",\"K\":3,\"n_in\":4,\"n_h\":1,\"epocas\":200,\"eta\":\"1.5\",\"beta\":0.4,\"paso\":\"adaptivo\",\"T\":30.0,\"T_nudge\":15.0,\"escala_init\":0.7,\"balanceado\":false,\"io\":true,\"test\":0.25333333,\"particion\":\"semilla\",\"arranque\":\"hardware\"}" > /dev/null 2>&1'
echo "iris protocolo terminado"
