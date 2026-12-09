"""Medicion de la frecuencia libre del tanque aislado por (metodo, paso) y XOR semilla 3 (valores ideales) con la fuente
igual a esa frecuencia. Uso: python3 ctrl_paso_resintonizado.py {libre|xor} ..."""
import json, sys, subprocess, tempfile
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "docs/spice"), str(RAIZ / "experimentos")]
import gen_falstad as g


def libre(metodo, paso, tstop=0.3):
    """Misma construccion que g.free_run, con metodo y paso elegibles."""
    net = f"""free
Cc h 0 {g.C}
Ll h 0 {g.L}
Rf q h {g.RF}
Ra q m {g.RA}
Rb m 0 {g.RB}
Bo q 0 V = {g.VMAX}*tanh({g.GAIN}*(V(h)-V(m))/{g.VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
{'.options method=gear' if metodo == 'gear' else ''}
.tran {paso} {tstop} uic
.control
run
wrdata o.txt v(h)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t, v = D[:, 0], D[:, 1]; m = t > tstop / 2; t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    return float(1 / np.mean(np.diff(tz))), float(v.max())


if __name__ == "__main__":
    if sys.argv[1] == "libre":
        out = {}
        for metodo, paso in (("gear", "5u"), ("gear", "1u"), ("gear", "0.5u"), ("trap", "5u"), ("trap", "1u")):
            out[f"{metodo}_{paso}"] = libre(metodo, paso); print(metodo, paso, out[f"{metodo}_{paso}"], flush=True)
        json.dump(out, open(RAIZ / "experimentos/resultados/CTRL_PASO_RESINTONIZADO/frecuencia_libre.json", "w"), indent=1)
