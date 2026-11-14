"""Red de Iris (4 entradas, 1 oculta, 3 salidas) como circuito de osciladores van der Pol acoplados.
Genera archivos de Falstad para una muestra por clase y valida el cableado en ngspice contra el modelo de fase.

Requiere los pesos entrenados en /tmp/iris/P.npz (ver docs/spice/train_iris.py) o pasa --weights.
Uso: python3 gen_falstad_iris.py
"""
import sys, math, subprocess, tempfile, numpy as np
import gen_falstad as g

RU_IRIS = 2.5e3     # R de acople = RU/|K|  (0.4 mS por unidad de K; la carga total sobre cada tanque queda << g1 = 25 mS)

def components_iris(P, theta):
    """theta: 4 fases de entrada [0,pi]. K<0 en una arista desde una fuente => se usa la fuente en fase +pi."""
    comps = [("V", "Vref", ["GND", "REF"], (g.FSRC, g.ASRC, 0.0))]
    used = {}
    def src(name, phase, net):
        if net not in used:
            used[net] = True
            comps.append(("V", "V"+net, ["GND", net], (g.FSRC, g.ASRC, phase)))
    def srcnet(base, phase, K):
        net = base if K > 0 else base + "N"
        src(base, phase if K > 0 else phase + math.pi, net)
        return net
    for n, N in (("h", "H"), ("o1", "O1"), ("o2", "O2"), ("o3", "O3")):
        comps += [("C","C"+n,[N,"GND"],g.C), ("L","L"+n,[N,"GND"],g.L),
                  ("R","Rf"+n,["Q"+n,N],g.RF), ("R","Ra"+n,["Q"+n,"M"+n],g.RA), ("R","Rb"+n,["M"+n,"GND"],g.RB),
                  ("OA","NIC"+n,[N,"M"+n,"Q"+n],g.VMAX)]
    R = lambda k: RU_IRIS/abs(k)
    for i in range(4):
        K = P["W_ih"][i, 0]; comps.append(("R", f"Rih{i}", [srcnet(f"I{i+1}", theta[i], K), "H"], R(K)))
        for k in range(3):
            K = P["W_io"][i, k]; comps.append(("R", f"Rio{i}{k}", [srcnet(f"I{i+1}", theta[i], K), f"O{k+1}"], R(K)))
    def refnet(K):                      # el nodo "tierra" del documento: senoide de referencia (fase 0, o pi si K<0)
        if K > 0: return "REF"
        src("REF", math.pi, "REFN"); return "REFN"
    K = P["b_h"][0]; comps.append(("R", "Rbh", [refnet(K), "H"], R(K)))
    for k in range(3):
        K = P["b_o"][k]; comps.append(("R", f"Rbo{k}", [refnet(K), f"O{k+1}"], R(K)))
    inv = {}
    def inverted(node):
        if node not in inv:
            inv[node] = node + "N"
            comps.extend([("R","Rin"+node,[node,"MI"+node],g.RINV), ("R","Rfb"+node,["MI"+node,node+"N"],g.RINV),
                      ("OA","INV"+node,["GND","MI"+node,node+"N"],g.VMAX*10)])
        return node + "N"
    for k in range(3):
        K = P["W_ho"][0, k]; O = f"O{k+1}"
        if K > 0:
            comps.append(("R", f"Rho{k}", ["H", O], R(K)))
        else:
            comps.append(("R", f"Rho{k}a", [inverted("H"), O], R(K)))
            comps.append(("R", f"Rho{k}b", [inverted(O), "H"], R(K)))
    W_oo = P.get("W_oo")
    if W_oo is not None:
        for k in range(3):
            for l in range(k + 1, 3):
                K = W_oo[k, l]
                if abs(K) < 1e-12:
                    continue
                Ok, Ol = f"O{k+1}", f"O{l+1}"
                if K > 0:
                    comps.append(("R", f"Roo{k}{l}", [Ok, Ol], R(K)))
                else:
                    comps.append(("R", f"Roo{k}{l}a", [inverted(Ok), Ol], R(K)))
                    comps.append(("R", f"Roo{k}{l}b", [inverted(Ol), Ok], R(K)))
    return comps

def simulate(lines, tstop=0.8, init=None, a0=0.05):
    """Por defecto los tanques arrancan en reposo (lo que hace el circuito en Falstad). init = fases iniciales
    (H, O1, O2, O3) opcionales: estado inicial v = a0 sin(phi), iL = -C a0 w cos(phi)."""
    sp, nd = g.parse_to_spice(lines, tstop)
    w0 = 2*math.pi*g.FSRC; k = 0
    for j, l in enumerate(sp):
        if init is not None and l[0] == "L" and l[1].isdigit() and k < 4:
            sp[j] = l + f" ic={-g.C*a0*w0*math.cos(init[k]):.6g}"; k += 1
    caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
    nodes = [c.split()[1] for c in caps[:4]]            # H, O1, O2, O3
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    ic = " ".join(f"v({n})={a0*math.sin(init[j]):.6g}" for j, n in enumerate(nodes)) if init is not None else "v(%s)=0" % nodes[0]
    net = "\n".join(sp) + f"\n.ic {ic}\n.tran 5u {tstop} uic\n.control\nrun\nwrdata o.txt v({vref}) " + " ".join(f"v({n})" for n in nodes) + "\nquit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t = D[:, 0]; tt = np.arange(tstop*0.8, t[-1], 1/(g.FSRC*200)); w = np.exp(-2j*np.pi*g.FSRC*tt)
    z = [np.sum(np.interp(tt, t, D[:, c])*w) for c in (1, 3, 5, 7, 9)]
    ph = [np.angle(zz/z[0]) for zz in z[1:]]; amp = [abs(zz)/len(tt)*2 for zz in z[1:]]
    return ph, amp

if __name__ == "__main__":
    import os
    from concurrent.futures import ProcessPoolExecutor
    here = os.path.dirname(os.path.abspath(__file__))
    Z = np.load(os.environ.get("IRIS_WEIGHTS", os.path.join(here, "iris_weights_hw.npz")))
    P = {k: Z[k] for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")}
    if "W_oo" in Z.files:
        P["W_oo"] = Z["W_oo"]
    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f = {g.FSRC:.2f} Hz, amplitud = {g.ASRC:.3f} V", flush=True)
    if "W_oo" in Z.files:
        P["W_oo"] = Z["W_oo"]
    Xte, yte = Z["Xte"], Z["yte"]
    names = ["setosa", "versicolor", "virginica"]

    def phase_model(theta):                 # equilibrio del modelo de fase (referencia)
        from oscnet.experiments import general_ep as gep
        from oscnet.core.models import KuramotoModel
        import train_iris_hw as T
        x = np.array([theta]); h0, o0 = T.init_phases(x, P)
        _, o = gep.relax(x, P, 1, 3, t_span=(0, 10), n_steps=50, theta_h0=h0, theta_o0=o0, model=KuramotoModel(alpha=0.0))
        return int(gep.decode(o)[0]), o[0]

    def job(idx):
        lines = g.layout(components_iris(P, Xte[idx]))
        ph, amp = simulate(lines)
        return idx, ph, amp

    sel = [int(np.where(yte == c)[0][0]) for c in range(3)]      # una muestra de test por clase (para los archivos)
    sel_all = list(range(len(yte)))
    if "--quick" in sys.argv: sel_all = sel
    for c, idx in zip(range(3), sel):
        open(os.path.join(here, f"falstad_iris_{names[c]}.txt"), "w").write("\n".join(g.layout(components_iris(P, Xte[idx]))) + "\n")
    ok_c = ok_m = 0
    with ProcessPoolExecutor() as ex:
        for idx, ph, amp in ex.map(job, sel_all):
            ph = np.array(ph[1:]) if len(ph) == 4 and False else np.array(ph)
            cls = int(np.argmax(np.cos(ph[1:])))                # ph = [H, O1, O2, O3]
            pm, th_o = phase_model(Xte[idx])
            ok_c += cls == yte[idx]; ok_m += pm == yte[idx]
            print(f"muestra {idx:2d} clase real {yte[idx]}  circuito->{cls}  modelo de fase->{pm}  fases O={np.round(ph[1:],2)}  (modelo {np.round(th_o,2)})", flush=True)
    print(f"circuito: {ok_c}/{len(sel_all)}   modelo de fase: {ok_m}/{len(sel_all)}")
