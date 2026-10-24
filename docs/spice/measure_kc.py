"""Mide el umbral de sincronizacion K_c de un par de tanques RLC activos
acoplados resistivamente, en el mismo circuito (NIC con amplificador
operacional) que usan gen_falstad.py/gen_falstad_iris.py, y lo compara
contra la prediccion K_c=|Delta_omega|/2 (sec. "Umbral de sincronizacion de
dos osciladores", docs/libro/capitulos/03b_materiales_sistema_elegido.tex).

No existe binding directo de Kc en ohms a un valor absoluto independiente
(la conversion resistor->K depende de la constante de diseno RU, que es una
eleccion de escala y no una prediccion fisica), asi que la validacion que
se puede hacer con lo que hay es de la FORMA de la ley: Kc debe crecer
linealmente con |Delta_omega|. Este script arma dos tanques con un
desajuste de L controlado (Delta_omega medido, no supuesto), barre la
resistencia de acople y ubica el limite locked/unlocked por biseccion, para
dos o mas valores de desajuste, y reporta si 1/R_c escala linealmente con
el Delta_omega medido (que es lo que la teoria predice, porque K=const/R).

Uso: python3 measure_kc.py
"""
from __future__ import annotations

import math
import subprocess
import tempfile

import numpy as np

import gen_falstad as g

TSTOP = 0.6          # s, duracion de la simulacion por corrida
T_SETTLE = 0.3       # s, descarta transitorio antes de este tiempo


def oscillator_netlist(name: str, node: str, L: float) -> str:
    """Un tanque NIC aislado, igual al de gen_falstad.components, con L propio."""
    return f"""
C{name} {node} 0 {g.C}
L{name} {node} 0 {L}
Rf{name} Q{name} {node} {g.RF}
Ra{name} Q{name} M{name} {g.RA}
Rb{name} M{name} 0 {g.RB}
B{name} Q{name} 0 V = {g.VMAX}*tanh({g.GAIN}*(V({node})-V(M{name}))/{g.VMAX})
Cm{name} M{name} 0 100p
"""


def free_freq(L: float) -> float:
    net = f"""free
{oscillator_netlist('h', 'h', L)}
.ic v(h)=0.05
.options method=gear
.tran 5u 0.3 uic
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
    t, v = D[:, 0], D[:, 1]
    m = t > 0.15
    t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    return 1 / np.mean(np.diff(tz))


def coupled_run(L1: float, L2: float, R: float, tstop: float = TSTOP):
    """Dos tanques acoplados por un resistor R. Devuelve t, fase1-fase2 (envolvente
    de Hilbert discreta via cruces por cero, una muestra de fase por ciclo de osc. 1)."""
    net = f"""coupled
{oscillator_netlist('a', 'a', L1)}
{oscillator_netlist('b', 'b', L2)}
Rcoupling a b {R}
.ic v(a)=0.05 v(b)=-0.05
.options method=gear
.tran 5u {tstop} uic
.control
run
wrdata o.txt v(a) v(b)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        r = subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True, text=True)
        try:
            D = np.loadtxt(f"{d}/o.txt")
        except Exception:
            return None
    return D


def is_locked(D, f_nominal: float) -> bool | None:
    """Clasifica locked/unlocked a partir de los cruces por cero de v(a) y v(b)
    despues del transitorio: si la diferencia de fase instantanea queda acotada,
    esta enganchado; si crece sin limite (deriva), no."""
    if D is None or len(D) < 10:
        return None
    t, va, vb = D[:, 0], D[:, 1], D[:, 3]
    m = t > T_SETTLE
    t, va, vb = t[m], va[m], vb[m]
    if len(t) < 10:
        return None

    def zero_crossings(v, tt):
        i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
        if len(i) < 3:
            return np.array([])
        return tt[i] - v[i] * (tt[i + 1] - tt[i]) / (v[i + 1] - v[i])

    za, zb = zero_crossings(va, t), zero_crossings(vb, t)
    if len(za) < 3 or len(zb) < 3:
        return None
    # fase de b interpolada en los instantes de cruce de a, en ciclos
    period_est = 1 / f_nominal
    phase_b_at_a = np.interp(za, zb, np.arange(len(zb)))
    phase_a = np.arange(len(za))
    diff = phase_a - np.interp(za, za, phase_a) * 0 - phase_b_at_a  # ciclos de deriva relativa
    # mejor criterio: pendiente de (indice_a - indice_b_interpolado) vs tiempo
    drift = phase_a - phase_b_at_a
    if len(drift) < 4:
        return None
    slope = np.polyfit(za, drift, 1)[0]  # ciclos de deriva por segundo
    return bool(abs(slope) < 0.5)  # menos de medio ciclo/s de deriva relativa: enganchado


def find_rc(L1: float, L2: float, f_nominal: float, r_lo: float, r_hi: float, tol: float = 0.03):
    """Biseccion en R: R chico = acople fuerte (locked), R grande = acople debil
    (unlocked). Devuelve R_c en el borde."""
    lock_lo = is_locked(coupled_run(L1, L2, r_lo), f_nominal)
    lock_hi = is_locked(coupled_run(L1, L2, r_hi), f_nominal)
    if lock_lo != True or lock_hi != False:
        return None, lock_lo, lock_hi
    while (r_hi - r_lo) / r_hi > tol:
        r_mid = math.sqrt(r_lo * r_hi)  # paso geometrico, R abarca ordenes de magnitud
        locked = is_locked(coupled_run(L1, L2, r_mid), f_nominal)
        if locked is None:
            break
        if locked:
            r_lo = r_mid
        else:
            r_hi = r_mid
    return math.sqrt(r_lo * r_hi), True, False


def main():
    f0 = g.free_run()[0]
    print(f"f libre (L nominal) = {f0:.2f} Hz")
    cases = []
    for frac in (0.02, 0.05, 0.10):
        L2 = g.L * (1 + frac)
        f1 = free_freq(g.L)
        f2 = free_freq(L2)
        domega = 2 * math.pi * abs(f1 - f2)
        print(f"\n--- desajuste de L: {frac*100:.0f}% -> f1={f1:.2f} Hz, f2={f2:.2f} Hz, "
              f"Delta_omega={domega:.1f} rad/s ---")
        r_c, lo, hi = find_rc(g.L, L2, (f1 + f2) / 2, r_lo=50.0, r_hi=20000.0)
        if r_c is None:
            print(f"  no se pudo acotar: locked(50 ohm)={lo}, locked(20000 ohm)={hi}")
            continue
        g_c = 1 / r_c  # conductancia critica, Siemens
        print(f"  R_c ~ {r_c:.1f} ohm  ->  G_c = 1/R_c = {g_c*1e3:.4f} mS")
        cases.append((domega, g_c))

    if len(cases) >= 2:
        print("\n--- chequeo de forma: Kc (~ G_c) debe escalar con Delta_omega ---")
        for domega, g_c in cases:
            print(f"  Delta_omega={domega:7.1f} rad/s   G_c={g_c*1e3:.4f} mS   "
                  f"G_c/Delta_omega={g_c/domega*1e6:.4f} (uS por rad/s)")
        ratios = [g_c / domega for domega, g_c in cases]
        print(f"  dispersion relativa de G_c/Delta_omega: "
              f"{(max(ratios)-min(ratios))/np.mean(ratios)*100:.1f} %")


if __name__ == "__main__":
    main()
