"""Ejecuta UNA configuracion con UNA semilla (ver docs/protocolo_experimental.md).

Uso: OSC_DEVICE=cuda python worker.py '<json de configuracion>'
La salida va a experimentos/resultados/<experimento>/<nombre>_s<seed>/ con
resumen.jsonl (por epoca) y final.json (metrica principal y secundarias).
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "experimentos"))

import ep_generico as eg  # noqa: E402
import ep_torch as et  # noqa: E402
from pareto_densidad_exactitud import load_mnist, load_mnist_espacial, mascaras_espaciales  # noqa: E402
from oscnet.optimization import topology as topo  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

BETA_BASE, ETA_BASE, K_BASE = 0.1, 3.0, 5


def tasa_de_aprendizaje(spec, K):
    if spec == "k2":
        return ETA_BASE * (K / K_BASE) ** 2
    if spec == "lineal":
        return ETA_BASE * (K / K_BASE)
    return float(spec)


def _particion(X, y, seed=0, test=0.3):
    from sklearn.model_selection import train_test_split
    return train_test_split(X, y, test_size=test, random_state=seed, stratify=y)


def patrones_booleanos(tabla, n_por_patron=20, ruido=0.06, seed=0):
    """Dos entradas en fase (0 o pi) mas ruido gaussiano; tabla = salidas para 00,01,10,11."""
    rng = np.random.default_rng(seed)
    base = np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi
    X = np.repeat(base, n_por_patron, axis=0) + rng.normal(scale=ruido, size=(4 * n_por_patron, 2))
    y = np.repeat(np.array([int(c) for c in tabla]), n_por_patron)
    return X, y


def cargar_booleana(tabla, ruido=0.12, n_por_patron=20, test=0.3):
    X, y = patrones_booleanos(tabla, n_por_patron=n_por_patron, ruido=ruido)
    Xtr, Xte, ytr, yte = _particion(X, y, test=test)
    return Xtr, ytr, Xte, yte


def cargar_iris(test=0.3, seed=0, normalizacion="todas"):
    """normalizacion="todas": min-max sobre las 150 muestras; "entrenamiento": min-max solo con la
    particion de entrenamiento, y la prueba recortada a [0, pi]."""
    from sklearn.datasets import load_iris
    d = load_iris()
    if normalizacion == "entrenamiento":
        Rtr, Rte, ytr, yte = _particion(d.data, d.target, seed=seed, test=test)
        lo, hi = Rtr.min(axis=0), Rtr.max(axis=0)
        Xtr = np.pi * (Rtr - lo) / (hi - lo)
        Xte = np.clip(np.pi * (Rte - lo) / (hi - lo), 0.0, np.pi)
        return Xtr, ytr, Xte, yte
    lo, hi = d.data.min(axis=0), d.data.max(axis=0)
    X = np.pi * (d.data - lo) / (hi - lo)
    Xtr, Xte, ytr, yte = _particion(X, d.target, seed=seed, test=test)
    return Xtr, ytr, Xte, yte


CLAVES_NO_NEGATIVAS = ("W_ih", "W_io", "W_ho", "b_h", "b_o")


def proyectar_no_negativo(P):
    """Proyeccion al ortante K_ij >= 0, b_i >= 0 (opcion no_negativo; se aplica a los pesos iniciales y tras cada actualizacion de EP)."""
    for k in CLAVES_NO_NEGATIVAS:
        P[k] = np.maximum(P[k], 0.0)


def cargar(cfg, seed=0):
    semilla_particion = seed if cfg.get("particion") == "semilla" else 0
    if cfg.get("dataset") == "booleana":
        if cfg.get("exactos"):
            # Patrones exactos: entrenamiento y prueba son el mismo conjunto (opcion agregada para XOR_exactos).
            X, y = patrones_booleanos(cfg["tabla"], n_por_patron=cfg.get("n_por_patron", 1), ruido=cfg.get("ruido", 0.0))
            return X, y, X, y
        Xtr, ytr, Xte, yte = cargar_booleana(cfg["tabla"], cfg.get("ruido", 0.12), cfg.get("n_por_patron", 20), cfg.get("test", 0.3))
        return Xtr, ytr, Xte, yte
    if cfg.get("dataset") == "iris":
        return cargar_iris(cfg.get("test", 0.3), semilla_particion, cfg.get("normalizacion", "todas"))
    if cfg.get("dataset") == "mnist_espacial":
        d = load_mnist_espacial(cfg["K"], cfg["n_clase"], test_size=cfg.get("test", 0.3), split_seed=semilla_particion)
        return d["Xtr"], d["ytr"], d["Xte"], d["yte"]
    data = load_mnist(cfg["K"], cfg["n_clase"], test_size=cfg.get("test", 0.3), n_components=cfg["n_in"], split_seed=semilla_particion)
    Xtr, ytr, Xte, yte = data["Xtr"], data["ytr"], data["Xte"], data["yte"]
    if cfg.get("quad"):
        Xtr = np.concatenate([Xtr, np.mod(Xtr + np.pi / 2, 2 * np.pi)], axis=1)
        Xte = np.concatenate([Xte, np.mod(Xte + np.pi / 2, 2 * np.pi)], axis=1)
    return Xtr, ytr, Xte, yte


def usa_hh(cfg):
    """Conexiones entre ocultas: capas densas (capas > 1) o la red espacial ordenada."""
    return cfg.get("capas", 1) > 1 or cfg.get("conexion") == "espacial"


def construir(cfg, seed, n_in):
    K, capas = cfg["K"], cfg.get("capas", 1)
    n_h = cfg["n_h"]
    masks = {}
    if capas > 1:
        w = n_h // capas
        n_h = capas * w
        masks = eg.mascaras_capas(n_in, K, capas, w)
    if cfg.get("conexion") == "espacial":
        e = cfg["espacial"]
        masks, n_h = mascaras_espaciales(e["tamanos"], e["ventanas"], e["pasos"], K)
    if "z" in cfg:
        # Arquitectura fija sobre E_max sin O-O (busqueda MOEA/D): z[i]=1 activa la arista i.
        spec = topo.build_emax(cfg["n_in"], n_h, K, con_oo=False)
        masks = topo.z_to_masks(spec, np.array(cfg["z"], dtype=np.int8))
    escala = 0.5
    if cfg.get("escala") == "fanin":
        escala = 0.5 * np.sqrt(135.0 / (n_in + n_h))
    escala = cfg.get("escala_init", escala)
    P = gep.init_params(n_in, n_h, K, seed=seed, scale=escala,
                        use_io=bool(cfg.get("io", True)), use_hh=usa_hh(cfg), use_oo=False, **masks)
    return P, masks, n_h


def objetivo_circular(y, K):
    """Objetivo de fase 2*pi*k/K para la clase k, repetido en todas las salidas."""
    fase = 2.0 * np.pi * np.asarray(y) / K
    return np.repeat(fase[:, None], K, axis=1)


def decodificar_circular(theta_o, K):
    media = np.angle(np.exp(1j * theta_o).mean(axis=1))
    centros = 2.0 * np.pi * np.arange(K) / K
    dist = np.abs(np.angle(np.exp(1j * (media[:, None] - centros[None, :]))))
    return np.argmin(dist, axis=1)


def diagnostico_circular(Xte, yte, P, n_h, K, T):
    th_h, to = eg.libre(Xte, P, n_h, K, T)
    return {"acc": float((decodificar_circular(to, K) == yte).mean())}


def inicio_hardware(X, P):
    """Fase inicial de cada oscilador segun el circuito: la suma compleja de sus entradas (igual que init_phases de docs/spice/train_iris_hw.py)."""
    e = np.exp(1j * X)
    h0 = np.angle(P["b_h"][None, :] + e @ P["W_ih"])
    o0 = np.angle(P["b_o"][None, :] + e @ P["W_io"])
    return h0, o0


def diagnostico_arranque(X, y, P, n_h, K, T, inicio):
    if inicio is None:
        return eg.diagnostico(X, y, P, n_h, K, T)
    th0, to0 = inicio(X, P)
    _, to = eg.relax_nudge(X, P, K, th0, to0, np.zeros((len(X), K)), np.zeros((len(X), K)), 0.0, T)
    return {"acc": float((gep.decode(to) == y).mean())}


def estado_libre(X, P, n_h, K, inicio, T):
    """Estado al que relaja la fase libre desde el arranque indicado (paso eg.PASO)."""
    if inicio is None:
        th0, to0 = np.full((len(X), n_h), 0.1), np.full((len(X), K), -0.1)
    else:
        th0, to0 = inicio(X, P)
    zeros = np.zeros((len(X), K))
    return eg.relax_nudge(X, P, K, th0, to0, zeros, zeros, 0.0, T)


def paso_adaptivo(X, P, n_h, K, inicio, beta, W_max):
    """Paso min(20/150, 2/lambda_max) con lambda del estado libre mas beta*W_max, que cubre la fase perturbada."""
    eg.PASO = 20.0 / 150.0
    th, to = estado_libre(X, P, n_h, K, inicio, 60.0)
    lam = eg.rigidez(X, P, n_h, K, estado=(th, to)) + beta * W_max
    return min(20.0 / 150.0, 2.0 / max(lam, 1e-9))


def velocidad(X, P, th, to, Y, Wm, beta):
    """Velocidad angular maxima por muestra tras un paso de integracion (criterio de convergencia)."""
    _, to2 = eg.relax_nudge(X, P, to.shape[1], th, to, Y, Wm, beta, eg.PASO)
    return np.abs(np.angle(np.exp(1j * (to2 - to)))).max(axis=1) / eg.PASO


def convergencia(X, y, P, n_h, K, T, T_n, beta, inicio, paso):
    """Fraccion de muestras convergidas en la fase libre (T) y en la perturbada (T_n, desde el estado libre)."""
    eg.PASO = paso
    Y = gep.target_phase(y, K)
    Wm = np.ones((len(X), K))
    zeros = np.zeros((len(X), K))
    th, to = estado_libre(X, P, n_h, K, inicio, T)
    v_libre = velocidad(X, P, th, to, zeros, zeros, 0.0)
    th_p, to_p = eg.relax_nudge(X, P, K, th, to, Y, Wm, beta, T_n)
    v_pert = velocidad(X, P, th_p, to_p, Y, Wm, beta)
    return {"conv_libre": float((v_libre < 1e-3).mean()), "conv_perturbada": float((v_pert < 1e-3).mean())}


def ejecutar(cfg, seed, salida):
    salida.mkdir(parents=True, exist_ok=True)
    Xtr, ytr, Xte, yte = cargar(cfg, seed)
    n_in = Xtr.shape[1]
    K = int(cfg["K"])
    P, masks, n_h = construir(cfg, seed, n_in)
    if cfg.get("no_negativo"):
        proyectar_no_negativo(P)
    eta = tasa_de_aprendizaje(cfg.get("eta", "k2"), K)
    beta = float(cfg.get("beta", BETA_BASE))
    T = float(cfg.get("T", 60.0))
    W = np.ones((len(ytr), K))
    if cfg.get("balanceado", True) and K > 1:
        W = np.full((len(ytr), K), 1.0 / (K - 1))
        W[np.arange(len(ytr)), ytr] = 1.0
    paso_fijo = cfg.get("paso", "adaptivo")
    circular = cfg.get("geometria", "estandar") == "circulo"
    inicio = inicio_hardware if cfg.get("arranque") == "hardware" else None
    log = salida / "resumen.jsonl"
    ckpt = salida / "checkpoint.npz"
    paso = 20.0 / 150.0
    ep0, seg0 = 0, 0.0
    if ckpt.exists():
        # Reanudacion: la epoca no usa azar (el paso adaptivo usa una semilla por epoca), asi que
        # continuar desde el checkpoint da el mismo resultado que una corrida sin interrupcion.
        d = np.load(ckpt)
        for k in P:
            P[k] = d["P_" + k].copy()
        ep0, paso, seg0 = int(d["epoca"]), float(d["paso"]), float(d["segundos"])
        lineas = [l for l in log.read_text().splitlines() if l and json.loads(l)["epoca"] <= ep0]
        log.write_text("".join(l + "\n" for l in lineas))
        ult = json.loads(lineas[-1])
        acc, cost = ult["acc_train"], ult["costo"]
        print(f"reanuda desde epoca {ep0}", flush=True)
    else:
        log.write_text("")
    cada = int(cfg.get("checkpoint_cada", 5))
    t0 = time.perf_counter() - seg0
    for ep in range(ep0 + 1, int(cfg.get("epocas", 300)) + 1):
        if paso_fijo == "adaptivo":
            idx = np.random.default_rng(1000 * seed + ep).choice(len(Xtr), size=min(200, len(Xtr)), replace=False)
            paso = paso_adaptivo(Xtr[idx], P, n_h, K, inicio, beta, float(W.max()))
        else:
            paso = float(paso_fijo)
        b_antes = P["b_o"].copy()
        if circular:
            cost, acc = et.epoca_t(Xtr, ytr, P, n_h, K, T, eta, beta, paso, W, masks=masks,
                                   use_io=bool(cfg.get("io", True)), Yobj=objetivo_circular(ytr, K),
                                   decode_fn=lambda th: decodificar_circular(th, K))
        else:
            cost, acc = et.epoca_t(Xtr, ytr, P, n_h, K, T, eta, beta, paso, W, masks=masks,
                                   use_io=bool(cfg.get("io", True)), T_nudge=cfg.get("T_nudge"),
                                   update_hh=usa_hh(cfg), update_oo=False, inicio=inicio)
        if cfg.get("no_negativo"):
            proyectar_no_negativo(P)
        modo_sesgo = cfg.get("sesgo_salida", "libre")
        if modo_sesgo == "cero":
            P["b_o"][:] = 0.0
        elif modo_sesgo == "acotado":
            P["b_o"][:] = np.clip(P["b_o"], -1.0, 1.0)
        elif modo_sesgo == "paso_bajo":
            P["b_o"][:] = b_antes + 0.1 * (P["b_o"] - b_antes)
        rec = {"epoca": ep, "costo": cost, "acc_train": acc, "paso": paso,
               "segundos": round(time.perf_counter() - t0, 1)}
        if ep in (1, 5) or ep % 10 == 0:
            eg.PASO = paso
            rec["test"] = diagnostico_circular(Xte, yte, P, n_h, K, T) if circular else diagnostico_arranque(Xte, yte, P, n_h, K, T, inicio)
        with log.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        if cada > 0 and ep % cada == 0:
            tmp = salida / "checkpoint_tmp.npz"
            np.savez(tmp, epoca=ep, paso=paso, segundos=rec["segundos"], **{"P_" + k: P[k] for k in P})
            tmp.replace(ckpt)
    eg.PASO = paso
    fin = diagnostico_circular(Xte, yte, P, n_h, K, T) if circular else diagnostico_arranque(Xte, yte, P, n_h, K, T, inicio)
    fin.update({"acc_train_final": acc, "costo_final": cost, "eta": eta, "beta": beta, "arranque": cfg.get("arranque", "software"),
                "seed": seed, "K": K, "n_h": n_h, "epocas": int(cfg.get("epocas", 300))})
    if not circular:
        T_n = float(cfg.get("T_nudge", T))
        fin["paso_final"] = paso
        fin["convergencia"] = {"train": convergencia(Xtr, ytr, P, n_h, K, T, T_n, beta, inicio, paso),
                               "test": convergencia(Xte, yte, P, n_h, K, T, T_n, beta, inicio, paso)}
    (salida / "final.json").write_text(json.dumps(fin, indent=2))
    np.savez(salida / "pesos_final.npz", **{k: P[k] for k in P})
    ckpt.unlink(missing_ok=True)
    return fin


def main():
    cfg = json.loads(sys.argv[1])
    seed = int(cfg["seed"])
    carpeta = RAIZ / "experimentos" / "resultados" / cfg["experimento"] / f"{cfg['nombre']}_s{seed}"
    fin = ejecutar(cfg, seed, carpeta)
    print("FIN", json.dumps({"nombre": cfg["nombre"], "seed": seed, "acc_test": fin["acc"]}), flush=True)


if __name__ == "__main__":
    main()
