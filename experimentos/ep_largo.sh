#!/usr/bin/env bash
# EP con 5 veces mas epocas (XOR 1250, Iris 1000, MNIST-5 1000), configuracion de referencia.
cd "$(dirname "$0")/.."
PY=./.venv/bin/python
$PY experimentos/ep_largo.py iris --paralelo 12 > experimentos/resultados_ep_largo_iris.log 2>&1 &
$PY experimentos/ep_largo.py xor --paralelo 12 > experimentos/resultados_ep_largo_xor.log 2>&1 &
wait
$PY experimentos/ep_largo.py mnist5 --paralelo 24 > experimentos/resultados_ep_largo_mnist5.log 2>&1
echo listo > experimentos/resultados_ep_largo_listo.txt
