"""Grafica las formas de onda de la red XOR (ngspice) para los 4 patrones: ref vs salida."""
import subprocess, tempfile, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import gen_xor as g

g.FS = g.free_freq(); g.F0 = g.FS
fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
for a, (x1, x2) in zip(ax, [(0,0),(0,1),(1,0),(1,1)]):
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(g.netlist(x1, x2))
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/out.txt")
    t = D[:, 0]; m = t > t[-1] - 0.5e-3
    a.plot(t[m]*1e3, D[m, 1], label="ref (fase 0)")
    a.plot(t[m]*1e3, D[m, 3], label="salida o")
    a.set_title(f"x=({x1},{x2})  XOR esperado = {x1^x2}", fontsize=10, loc="left")
    a.set_ylabel("V")
ax[0].legend(loc="upper right"); ax[-1].set_xlabel("t [ms] (últimos 0.5 ms)")
plt.tight_layout(); plt.savefig("xor_waveforms.png", dpi=110)
