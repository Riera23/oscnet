"""Genera el netlist ngspice de la red XOR (5 nodos: ref, x1, x2, oculto h, salida o)
y lee la fase de salida. Uso: python3 gen_xor.py  (corre los 4 patrones)."""
import subprocess, sys, numpy as np, tempfile, os

F_T = 10e3                      # frecuencia del tanque
Z0 = 3.0                        # impedancia caracteristica sqrt(L/C): eps = g1*Z0 chico
L, C = Z0/(2*np.pi*F_T), 1/(2*np.pi*F_T*Z0)
F0 = 1/(2*np.pi*np.sqrt(L*C))
G1, G3 = 40e-3, None           # eps = G1*Z0 = 0.12
A = 1.0                        # amplitud de oscilador y de fuentes [V]
G3 = 4*(G1-8e-3)/(3*A**2)      # amplitud ~A descontando la carga de los R de acople
GU = 1e-3                      # conductancia por unidad de K [S]  (K_unit = GU/(2C))
K = dict(K13=3, K23=3, K14=1, K24=1, K34=-2, b3=2, b4=1)   # constructive_K(1)
R = lambda k: 1/(GU*abs(k))

def free_freq():
    """Frecuencia del oscilador aislado (difiere de F0 en ~eps^2/16 por la no linealidad)."""
    net = f"""free
C1 h 0 {C}
L1 h 0 {L}
B1 h 0 I = -{G1}*V(h) + {G3}*V(h)*V(h)*V(h)
.ic v(h)=0.05
.tran 0.5u 60m uic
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
    t, v = D[:, 0], D[:, 1]; m = t > 0.03; t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i]*(t[i+1]-t[i])/(v[i+1]-v[i])
    return 1/np.mean(np.diff(tz))

FS = None   # frecuencia de las fuentes = frecuencia libre del tanque

def netlist(x1, x2, tstop=200e-3):
    ph = lambda b: 180*b
    F0 = FS
    s = f"""* XOR con osciladores van der Pol acoplados
Vref ref 0 SIN(0 {A} {F0:.6g} 0 0 0)
V1 x1 0 SIN(0 {A} {F0:.6g} 0 0 {ph(x1)})
V2 x2 0 SIN(0 {A} {F0:.6g} 0 0 {ph(x2)})
* oscilador oculto h
Ch h 0 {C}
Lh h 0 {L}
Bh h 0 I = -{G1}*V(h) + {G3}*V(h)*V(h)*V(h)
* oscilador de salida o
Co o 0 {C}
Lo o 0 {L}
Bo o 0 I = -{G1}*V(o) + {G3}*V(o)*V(o)*V(o)
* pesos positivos: R directa
R13 x1 h {R(K['K13'])}
R23 x2 h {R(K['K23'])}
R14 x1 o {R(K['K14'])}
R24 x2 o {R(K['K24'])}
Rb3 ref h {R(K['b3'])}
Rb4 ref o {R(K['b4'])}
* peso negativo h-o: inversores ideales (en hardware: op-amp inversor)
Einv_h hn 0 h 0 -1
Einv_o on 0 o 0 -1
R34a hn o {R(K['K34'])}
R34b on h {R(K['K34'])}
.ic v(h)=0.05 v(o)=-0.05
.tran 0.5u {tstop} uic
.control
run
wrdata out.txt v(ref) v(o) v(h)
quit
.endc
.end
"""
    return s

def run(x1, x2):
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(netlist(x1, x2))
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/out.txt")
    t0, t1 = D[-1, 0]*0.8, D[-1, 0]
    tt = np.arange(t0, t1, 1/(F0*200))          # wrdata es de paso variable: remuestrear
    Vref, Vo, Vh = (np.interp(tt, D[:, 0], D[:, c]) for c in (1, 3, 5))
    w = np.exp(-2j*np.pi*F0*tt)
    def phase(v):                 # fase relativa a la referencia
        z, zr = np.sum(v*w), np.sum(Vref*w)
        return np.angle(z/zr), abs(z)/len(tt)*2
    return phase(Vo), phase(Vh)

if __name__ == "__main__":
    FS = free_freq(); F0 = FS; print(f"f libre = {FS:.1f} Hz")
    for x1, x2 in [(0,0),(0,1),(1,0),(1,1)]:
        (po, ao), (ph_, ah) = run(x1, x2)
        print(f"x=({x1},{x2})  fase_o={po:+.2f} rad (amp {ao:.2f})  fase_h={ph_:+.2f}  -> bit {int(abs(po)>np.pi/2)}  (esperado {x1^x2})")
