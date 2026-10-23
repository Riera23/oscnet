"""Genera archivos de importacion para Falstad (circuitjs) de la red XOR de osciladores
van der Pol acoplados, y valida el cableado: parsea el archivo generado, reconstruye el netlist
(union-find de coordenadas) y lo simula en ngspice.

Uso:  python3 gen_falstad.py            -> escribe falstad_xor_<x1><x2>.txt y valida los 4 patrones
Formato verificado contra OpAmpElm.java / VoltageElm.java de circuitjs1:
  a x1 y1 x2 y2 flags maxOut minOut gbw v0 v1 gain   (pin '-' en (x1,y1-16), '+' en (x1,y1+16), out en (x2,y2))
  v x1 y1 x2 y2 flags waveform freq maxV bias phase_rad duty   (post2 = terminal positivo)
"""
import math, subprocess, tempfile, os, sys
import numpy as np

# ---------------- parametros del circuito ----------------
L, C = 1e-3, 25e-6          # tanque: f ~ 1 kHz, Z0 = sqrt(L/C) = 6.3 ohm
RF, RA, RB = 40.0, 1e3, 1e3 # NIC: g1 = (G-1)/RF con G = 1+RA/RB = 2  -> 25 mS, eps = g1*Z0 ~ 0.16
GAIN = 2e3                   # ganancia del op-amp en el modelo ngspice (Falstad usa 1e5)
VMAX = 2.0                  # saturacion del op-amp (fija la amplitud del oscilador)
RU = 1e3                    # R de acople = RU/|K|
RINV = 10e3                 # inversor (ganancia -1) para el peso negativo
K = dict(K13=3, K23=3, K14=1, K24=1, K34=-2, b3=2, b4=1)
FSRC = 1000.0               # se reemplaza por la frecuencia libre medida
ASRC = 1.0                  # se reemplaza por la amplitud libre medida

def components(x1, x2):
    """(tipo, nombre, [redes...], params). Tipos: R, L, C, V, OA(+,-,out)."""
    P = []
    ph = lambda b: math.pi*b
    P += [("V","Vref",["GND","REF"],(FSRC,ASRC,0.0)),
          ("V","V1",["GND","X1"],(FSRC,ASRC,ph(x1))),
          ("V","V2",["GND","X2"],(FSRC,ASRC,ph(x2)))]
    for n, N in (("h","H"),("o","O")):
        P += [("C","C"+n,[N,"GND"],C), ("L","L"+n,[N,"GND"],L),
              ("R","Rf"+n,["Q"+n,N],RF), ("R","Ra"+n,["Q"+n,"M"+n],RA), ("R","Rb"+n,["M"+n,"GND"],RB),
              ("OA","NIC"+n,[N,"M"+n,"Q"+n],VMAX)]            # (+)=N, (-)=M, out=Q
    R = lambda k: RU/abs(k)
    P += [("R","R13",["X1","H"],R(K["K13"])), ("R","R23",["X2","H"],R(K["K23"])),
          ("R","R14",["X1","O"],R(K["K14"])), ("R","R24",["X2","O"],R(K["K24"])),
          ("R","Rb3",["REF","H"],R(K["b3"])), ("R","Rb4",["REF","O"],R(K["b4"]))]
    for n, N, NN in (("h","H","HN"),("o","O","ON")):          # inversores: out = -V(N)
        P += [("R","Rin"+n,[N,"MI"+n],RINV), ("R","Rfb"+n,["MI"+n,NN],RINV),
              ("OA","INV"+n,["GND","MI"+n,NN],VMAX*10)]
    P += [("R","R34a",["HN","O"],R(K["K34"])), ("R","R34b",["ON","H"],R(K["K34"]))]
    return P

# ---------------- layout y escritura Falstad ----------------
def build_file(x1, x2):
    return layout(components(x1, x2))

def layout(comps):
    nets = []
    for _,_,ns,_ in comps:
        for n in ns:
            if n not in nets: nets.append(n)
    BUS0, DBUS = 96, 16
    busy = {n: BUS0 + DBUS*i for i, n in enumerate(nets)}
    YC = BUS0 + DBUS*len(nets) + 64
    lines, attach = [], {n: [] for n in nets}
    X = 64
    def wire(a, b):
        if a != b: lines.append(f"w {a[0]} {a[1]} {b[0]} {b[1]} 0")
    def connect(pin, net, stub=0):
        x, y = pin
        if stub:                       # tramo horizontal a la izquierda antes de subir al bus
            wire((x, y), (x-stub, y)); x -= stub
        wire((x, y), (x, busy[net])); attach[net].append(x)
    for typ, name, ns, p in comps:
        if typ in "RLCV":
            xa, xb = X, X+64; X += 128
            if typ == "R": lines.append(f"r {xa} {YC} {xb} {YC} 0 {p}")
            if typ == "L": lines.append(f"l {xa} {YC} {xb} {YC} 0 {p} 0")
            if typ == "C": lines.append(f"c {xa} {YC} {xb} {YC} 0 {p} 0")
            if typ == "V":
                f, a, phs = p                       # post1 = GND (primer neto), post2 = hot
                lines.append(f"v {xa} {YC} {xb} {YC} 0 1 {f} {a} 0 {phs} 0.5")
            connect((xa, YC), ns[0]); connect((xb, YC), ns[1])
        else:                                       # op-amp: ns = (+, -, out)
            xa, xb = X+32, X+112; X += 192
            lines.append(f"a {xa} {YC} {xb} {YC} 8 {p} {-p} 1000000 0 0 100000")
            connect((xa, YC-16), ns[1])             # '-'
            connect((xa, YC+16), ns[0], stub=32)    # '+'
            connect((xb, YC), ns[2])
    for n in nets:                                  # buses
        xs = sorted(attach[n])
        for a, b in zip(xs, xs[1:]): wire((a, busy[n]), (b, busy[n]))
    gx = min(attach["GND"]); lines.append(f"g {gx} {busy['GND']} {gx} {busy['GND']+16} 0 0")
    allx = [l.split()[1] for l in lines if l[0] in "wrlcvag"] + [l.split()[3] for l in lines if l[0] in "wrlcva"]
    return ["$ 1 0.00001 10.2 50 5 50"] + lines

# ---------------- parser + validacion con ngspice ----------------
def parse_to_spice(lines, tstop):
    par = {}
    def find(a):
        par.setdefault(a, a)
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    def union(a, b): par[find(a)] = find(b)
    els = []
    for l in lines[1:]:
        t = l.split(); k = t[0]; v = list(map(float, t[1:5])); p = (v[0], v[1]); q = (v[2], v[3])
        if k == "w": union(p, q)
        elif k == "g": find(p); els.append(("g", p))
        elif k in "rlcv": els.append((k, p, q, t[6:]))
        elif k == "a": els.append(("a", (v[0], v[1]-16), (v[0], v[1]+16), q, t[6:]))
    gnd = [e[1] for e in els if e[0] == "g"][0]
    name = {}
    def nd(pt):
        r = find(pt)
        if find(gnd) == r: return "0"
        return name.setdefault(r, f"n{len(name)+1}")
    out, i = ["* netlist reconstruido del archivo de Falstad"], 0
    for e in els:
        i += 1; k = e[0]
        if k == "r": out.append(f"R{i} {nd(e[1])} {nd(e[2])} {e[3][0]}")
        elif k == "l": out.append(f"L{i} {nd(e[1])} {nd(e[2])} {e[3][0]}")
        elif k == "c": out.append(f"C{i} {nd(e[1])} {nd(e[2])} {e[3][0]}")
        elif k == "v":
            wf, f, a, b, ph, _ = e[3]
            out.append(f"V{i} {nd(e[2])} {nd(e[1])} SIN(0 {a} {f} 0 0 {float(ph)*180/math.pi})")
        elif k == "a":
            mx = float(e[4][1]); inv, nin, o = nd(e[1]), nd(e[2]), nd(e[3])
            out.append(f"Ccm{i} {inv} 0 100p")   # capacidad parasita: evita el lazo algebraico en t=0
            out.append(f"B{i} {o} 0 V = {mx}*tanh({GAIN}*(V({nin})-V({inv}))/{mx})")
    # cuenta de nodos nombrados para localizar H, O, REF: se devuelven por pin conocido
    return out, nd

def run_spice(lines, tstop=0.4):
    sp, nd = parse_to_spice(lines, tstop)
    return sp, nd

def free_run():
    """Frecuencia y amplitud del oscilador NIC aislado (mismos valores de componentes)."""
    net = f"""free
Cc h 0 {C}
Ll h 0 {L}
Rf q h {RF}
Ra q m {RA}
Rb m 0 {RB}
Bo q 0 V = {VMAX}*tanh({GAIN}*(V(h)-V(m))/{VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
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
        open(f"{d}/n.cir","w").write(net)
        subprocess.run(["ngspice","-b","n.cir"],cwd=d,capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t, v = D[:,0], D[:,1]; m = t > 0.15; t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i]*(t[i+1]-t[i])/(v[i+1]-v[i])
    return 1/np.mean(np.diff(tz)), v.max()

if __name__ == "__main__":
    FSRC, ASRC = free_run()
    print(f"oscilador libre: f = {FSRC:.2f} Hz, amplitud = {ASRC:.3f} V")
    ok = 0
    for x1, x2 in [(0,0),(0,1),(1,0),(1,1)]:
        lines = build_file(x1, x2)
        open(f"falstad_xor_{x1}{x2}.txt","w").write("\n".join(lines)+"\n")
        sp, nd = parse_to_spice(lines, 0.4)
        # localizar nodos H, O, REF a partir de las coordenadas: los guardamos buscando por nombre en el layout
        # (se recupera leyendo los nodos de Cc/Co: los dos condensadores son los tanques h y o)
        caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
        nH, nO = caps[0].split()[1], caps[1].split()[1]
        vref = [l for l in sp if l.startswith("V")][0].split()[1]
        net = "\n".join(sp) + f"\n.ic v({nH})=0.05 v({nO})=-0.05\n.tran 5u 0.6 uic\n.control\nrun\nwrdata o.txt v({vref}) v({nO}) v({nH})\nquit\n.endc\n.end\n"
        with tempfile.TemporaryDirectory() as d:
            open(f"{d}/n.cir","w").write(net)
            r = subprocess.run(["ngspice","-b","n.cir"],cwd=d,capture_output=True,text=True)
            D = np.loadtxt(f"{d}/o.txt")
        t = D[:,0]; tt = np.arange(0.5, t[-1], 1/(FSRC*200)); w = np.exp(-2j*np.pi*FSRC*tt)
        z = [np.sum(np.interp(tt,t,D[:,c])*w) for c in (1,3,5)]
        po, ph_ = np.angle(z[1]/z[0]), np.angle(z[2]/z[0])
        bit = int(abs(po) > np.pi/2); ok += bit == (x1 ^ x2)
        print(f"x=({x1},{x2}) fase_o={po:+.2f} fase_h={ph_:+.2f} amp_o={abs(z[1])/len(tt)*2:.2f} -> bit {bit} (esperado {x1^x2})")
    print(f"{ok}/4 correctos")
