"""Arma circuit_viewer.html inyectando circuit_data.json en la plantilla.
Correr circuit_report.py antes si cambiaron los pesos o los componentes.

Uso: python3 circuit_report.py > circuit_data.json && python3 build_viewer.py
"""
data = open("circuit_data.json").read()
tpl = open("circuit_viewer_template.html").read()
open("circuit_viewer.html", "w").write(tpl.replace("__CIRCUIT_DATA__", data))
print("circuit_viewer.html actualizado")
