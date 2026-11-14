#!/usr/bin/env bash
# Corre en serie los experimentos que faltan. Es reanudable: si se interrumpe (pausa, reinicio),
# volver a lanzarlo saltea las semillas con final.json y retoma las demas desde su checkpoint.
# Uso: nohup experimentos/correr_faltantes.sh > experimentos/resultados/faltantes.log 2>&1 &
set -u
cd "$(dirname "$0")/.."
PY=~/venvs/ds/bin/python

paso() { echo "=== $(date '+%F %T') $*"; }

# 1. Iris de referencia con normalizacion solo de entrenamiento (30 semillas, minutos)
paso "E03_iris_norm_entrenamiento"
$PY -I experimentos/ejecutor.py E03_iris_norm_entrenamiento --semillas 0-29 --paralelo 6

# 2. MNIST-10 espacial 13x13 (10 semillas, GPU, checkpoint cada 5 epocas)
paso "E07_espacial_mnist10"
$PY -I experimentos/ejecutor.py E07_espacial_mnist10 --semillas 0-9 --paralelo 5

paso "resumen"
$PY - <<'EOF'
import json, glob, statistics as st
for exp in ["E03_iris_protocolo_T60", "E03_iris_norm_entrenamiento", "E07_espacial_mnist10", "E05_mnist10_protocolo"]:
    acc = [json.load(open(f))["acc"] for f in sorted(glob.glob(f"experimentos/resultados/{exp}/*/final.json"))]
    if acc:
        print(f"{exp}: n={len(acc)} media={st.mean(acc):.3f} sd={st.stdev(acc) if len(acc) > 1 else 0:.3f}")
EOF
paso "fin"
