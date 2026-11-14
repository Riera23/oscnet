#!/usr/bin/env bash
# MNIST-5 y MNIST-10 con la mezcla de parametros elegida (arquitectura 30/20/K del libro;
# eta, beta, balanceo y paso de BASE_MNIST; arranque hardware, particion por semilla, T 60 / 30, 200 epocas).
# Reanudable: las semillas que ya tienen final.json se omiten.
set -euo pipefail
cd "$(dirname "$0")"
for par in "E04_mnist5_protocolo mnist5_proto 5" "E05_mnist10_protocolo mnist10_proto 10"; do
  set -- $par
  exp=$1; nombre=$2; K=$3
  for s in $(seq 0 29); do
    [ -f "resultados/${exp}/${nombre}_s${s}/final.json" ] || echo "$s"
  done | xargs -r -P 12 -I{} sh -c "OSC_DEVICE=cpu OMP_NUM_THREADS=1 \"\$HOME/venvs/ds/bin/python\" -I worker.py '{\"experimento\":\"${exp}\",\"nombre\":\"${nombre}\",\"seed\":{},\"dataset\":\"mnist\",\"K\":${K},\"n_clase\":300,\"n_in\":30,\"n_h\":20,\"epocas\":200,\"eta\":\"k2\",\"beta\":0.1,\"balanceado\":true,\"paso\":\"adaptivo\",\"T\":60.0,\"T_nudge\":30.0,\"io\":true,\"test\":0.2,\"particion\":\"semilla\",\"arranque\":\"hardware\"}' > /dev/null 2>&1"
  echo "${exp} terminado"
done
