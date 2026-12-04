"""Comparacion de la red de osciladores (EP) con MLP y clasificadores clasicos.

Protocolo cerrado: docs/libro/_aud/protocolo_comparacion.md.
Problemas: XOR, Iris, MNIST-5, MNIST-10, con los datos, particiones, semillas y preprocesamiento
de las corridas de referencia del libro (worker.cargar). Metodos: EP, MLP de igual topologia (mlp_top),
MLP de igual numero de parametros (mlp_par), regresion logistica (rl), SVM y bosque aleatorio (ba).

Uso:
  ./.venv/bin/python experimentos/comparacion_metodos.py busqueda [--procesos 22]
  ./.venv/bin/python experimentos/comparacion_metodos.py final [--procesos 22]
  ./.venv/bin/python experimentos/comparacion_metodos.py curvas [--procesos 22]
  ./.venv/bin/python experimentos/comparacion_metodos.py analisis
Cada tarea escribe un JSON propio; una tarea ya hecha no se repite (reanudable).
Salida: experimentos/resultados/COMP_METODOS/
"""
import argparse
import copy
import json
import os
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))

SALIDA = RAIZ / "experimentos" / "resultados" / "COMP_METODOS"
REF = RAIZ / "experimentos" / "resultados"

PROBLEMAS = {
    "xor": {"exp": "E01_xor", "semillas": list(range(20)), "umbral": 1.00},
    "iris": {"exp": "E03_iris_protocolo_T60", "semillas": list(range(30)), "umbral": 0.90},
    "mnist5": {"exp": "E04_mnist5_protocolo", "semillas": list(range(30)), "umbral": 0.90},
}
# MNIST-10 quedo fuera de la comparacion por su costo de computo (enmienda 1 del protocolo).
METODOS = ["ep", "mlp_top", "mlp_par", "rl", "svm", "ba"]
INDICE_METODO = {m: i for i, m in enumerate(METODOS)}
CLASICOS = ["rl", "svm", "ba"]
N_CONFIG = 8
SEMILLAS_BUSQUEDA = [0, 1]
FRACCIONES = [0.1, 0.25, 0.5]
SEMILLAS_CURVAS = list(range(10))
SIGMAS_X = [0.1, 0.2, 0.4, 0.8]
SIGMAS_W = [0.05, 0.1, 0.2, 0.4]
REPETICIONES_RUIDO = 10
LOTE = 32


def metodos_de(prob):
    return ["ep", "mlp_top", "mlp_par"] if prob == "xor" else METODOS


# ---------------------------------------------------------------- datos

def cfg_ref(prob):
    import definiciones
    return copy.deepcopy(definiciones.EXPERIMENTOS[PROBLEMAS[prob]["exp"]][0])


_CACHE = {}


def datos(prob, seed):
    """Los mismos arreglos que recibe la corrida de referencia de EP (worker.cargar)."""
    clave = (prob, seed)
    if clave not in _CACHE:
        import worker
        cargar = getattr(worker, "_cargar_original", worker.cargar)
        _CACHE[clave] = tuple(np.asarray(a) for a in cargar(cfg_ref(prob), seed))
    return _CACHE[clave]


def particion_interna(ytr, seed):
    from sklearn.model_selection import train_test_split
    idx = np.arange(len(ytr))
    a, b = train_test_split(idx, test_size=0.2, random_state=1000 + seed, stratify=ytr)
    return np.sort(a), np.sort(b)


def submuestra(ytr, frac, seed):
    from sklearn.model_selection import train_test_split
    if frac >= 1.0:
        return np.arange(len(ytr))
    idx = np.arange(len(ytr))
    a, _ = train_test_split(idx, train_size=frac, random_state=2000 + seed, stratify=ytr)
    return np.sort(a)


# ---------------------------------------------------------------- configuraciones

def configuraciones(prob, met):
    """Ocho configuraciones: la 0 es la de referencia; las demas se sortean con semilla fija."""
    rng = np.random.default_rng(12345 + INDICE_METODO[met])
    out = []
    for i in range(N_CONFIG):
        if met == "ep":
            if i == 0:
                out.append({})
                continue
            import worker
            c = cfg_ref(prob)
            eta0 = worker.tasa_de_aprendizaje(c.get("eta", "k2"), int(c["K"]))
            out.append({"eta": float(eta0 * 2 ** rng.uniform(-1, 1)),
                        "beta": float(c["beta"] * 2 ** rng.uniform(-1, 1)),
                        "escala_init": float(rng.uniform(0.3, 1.0))})
        elif met in ("mlp_top", "mlp_par"):
            if i == 0:
                out.append({"tasa": 0.01, "l2": 0.0, "escala": 0.5})
                continue
            l2 = 0.0 if rng.uniform() < 0.5 else float(10 ** rng.uniform(-5, -2))
            out.append({"tasa": float(10 ** rng.uniform(-3, np.log10(0.3))), "l2": l2,
                        "escala": float(rng.uniform(0.2, 1.0))})
        elif met == "rl":
            out.append({"C": 1.0} if i == 0 else {"C": float(10 ** rng.uniform(-3, 3))})
        elif met == "svm":
            out.append({"C": 1.0, "gamma": "scale"} if i == 0 else
                       {"C": float(10 ** rng.uniform(-2, 3)), "gamma": float(10 ** rng.uniform(-4, 1))})
        elif met == "ba":
            if i == 0:
                out.append({"n_estimators": 200, "max_depth": None, "max_features": "sqrt"})
                continue
            out.append({"n_estimators": int(rng.choice([100, 200, 500])),
                        "max_depth": [None, 3, 5, 10, 20][int(rng.integers(5))],
                        "max_features": ["sqrt", 0.5][int(rng.integers(2))]})
    return out


def ancho_mlp_par(prob):
    """Ancho de una capa oculta sin conexion directa con el numero de parametros mas cercano al de EP."""
    d, h, k = dims(prob)
    o = 1 if k == 2 else k
    objetivo = n_param_top(prob)
    mejor = None
    for w in range(1, 200):
        n = w * (d + 1) + o * (w + 1)
        clave = (abs(n - objetivo), -w)
        if mejor is None or clave < mejor[0]:
            mejor = (clave, w, n)
    return mejor[1]


def dims(prob):
    c = cfg_ref(prob)
    k = 2 if prob == "xor" else int(c["K"])
    return int(c["n_in"]), int(c["n_h"]), k


def n_param_top(prob):
    d, h, k = dims(prob)
    o = 1 if k == 2 else k
    return d * h + h + h * o + o + d * o


# ---------------------------------------------------------------- MLP (extiende comparacion_retropropagacion_xor.perceptron)

class MLP:
    """Una capa oculta tanh; salida sigmoidea (binario) o softmax; conexion directa opcional."""

    def __init__(self, d, h, k, directa, escala, seed):
        rng = np.random.default_rng(seed)
        self.o = 1 if k == 2 else k
        self.P = {"W1": rng.normal(0, escala * np.sqrt(2.0 / d), (d, h)), "b1": np.zeros(h),
                  "W2": rng.normal(0, escala * np.sqrt(2.0 / h), (h, self.o)), "b2": np.zeros(self.o)}
        if directa:
            self.P["Wd"] = rng.normal(0, escala * np.sqrt(2.0 / d), (d, self.o))

    def n_param(self):
        return int(sum(v.size for v in self.P.values()))

    def logits(self, X, P=None):
        P = P or self.P
        H = np.tanh(X @ P["W1"] + P["b1"])
        z = H @ P["W2"] + P["b2"]
        if "Wd" in P:
            z = z + X @ P["Wd"]
        return H, z

    def predecir(self, X, P=None):
        _, z = self.logits(X, P)
        return (z[:, 0] >= 0).astype(int) if self.o == 1 else np.argmax(z, axis=1)

    def costo(self, X, y):
        _, z = self.logits(X)
        if self.o == 1:
            return float(np.mean(np.logaddexp(0.0, z[:, 0]) - y * z[:, 0]))
        z = z - z.max(axis=1, keepdims=True)
        lse = np.log(np.exp(z).sum(axis=1))
        return float(np.mean(lse - z[np.arange(len(y)), y]))

    def gradiente(self, X, y, l2):
        H, z = self.logits(X)
        n = len(X)
        if self.o == 1:
            dz = (1.0 / (1.0 + np.exp(-z)) - y[:, None]) / n
        else:
            e = np.exp(z - z.max(axis=1, keepdims=True))
            p = e / e.sum(axis=1, keepdims=True)
            p[np.arange(n), y] -= 1.0
            dz = p / n
        dA = (dz @ self.P["W2"].T) * (1.0 - H ** 2)
        g = {"W1": X.T @ dA, "b1": dA.sum(0), "W2": H.T @ dz, "b2": dz.sum(0)}
        if "Wd" in self.P:
            g["Wd"] = X.T @ dz
        for k in ("W1", "W2", "Wd"):
            if k in g:
                g[k] = g[k] + l2 * self.P[k]
        return g


def entrenar_mlp(prob, met, hp, seed, Xtr, ytr, Xev, yev, epocas):
    d, h, k = dims(prob)
    if met == "mlp_par":
        h = ancho_mlp_par(prob)
    m = MLP(d, h, k, directa=(met == "mlp_top"), escala=hp["escala"], seed=seed)
    rng = np.random.default_rng(seed + 7)
    mom = {k_: np.zeros_like(v) for k_, v in m.P.items()}
    vel = {k_: np.zeros_like(v) for k_, v in m.P.items()}
    t = 0
    curva = []
    for ep in range(1, epocas + 1):
        orden = rng.permutation(len(Xtr))
        for i in range(0, len(orden), LOTE):
            b = orden[i:i + LOTE]
            g = m.gradiente(Xtr[b], ytr[b], hp["l2"])
            t += 1
            for k_ in m.P:
                mom[k_] = 0.9 * mom[k_] + 0.1 * g[k_]
                vel[k_] = 0.999 * vel[k_] + 0.001 * g[k_] ** 2
                mh = mom[k_] / (1 - 0.9 ** t)
                vh = vel[k_] / (1 - 0.999 ** t)
                m.P[k_] -= hp["tasa"] * mh / (np.sqrt(vh) + 1e-8)
        rec = {"epoca": ep, "costo": m.costo(Xtr, ytr), "acc_train": float((m.predecir(Xtr) == ytr).mean())}
        if ep in (1, 5) or ep % 10 == 0:
            rec["test"] = {"acc": float((m.predecir(Xev) == yev).mean())}
        curva.append(rec)
    return m, curva


# ---------------------------------------------------------------- clasicos

def clasico(met, hp, seed):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import SVC
    if met == "rl":
        return LogisticRegression(C=hp["C"], max_iter=5000)
    if met == "svm":
        return SVC(C=hp["C"], gamma=hp["gamma"], kernel="rbf", random_state=seed)
    return RandomForestClassifier(n_estimators=hp["n_estimators"], max_depth=hp["max_depth"],
                                  max_features=hp["max_features"], random_state=seed, n_jobs=1)


def n_param_clasico(met, mod):
    if met == "rl":
        return int(mod.coef_.size + mod.intercept_.size)
    if met == "svm":
        return int(mod.support_vectors_.size + mod.dual_coef_.size + mod.intercept_.size)
    return int(sum(e.tree_.node_count for e in mod.estimators_))


# ---------------------------------------------------------------- EP (worker.ejecutar con los datos dados)

def cfg_ep(prob, hp):
    c = cfg_ref(prob)
    if hp:
        c["eta"] = str(hp["eta"])
        c["beta"] = hp["beta"]
        c["escala_init"] = hp["escala_init"]
    return c


def entrenar_ep(prob, hp, seed, Xtr, ytr, Xev, yev, salida, epocas=None):
    import worker
    c = cfg_ep(prob, hp)
    if epocas:
        c["epocas"] = epocas
    if not hasattr(worker, "_cargar_original"):
        worker._cargar_original = worker.cargar
    worker.cargar = lambda cfg, s: (Xtr, ytr, Xev, yev)
    fin = worker.ejecutar(c, seed, salida)
    curva = [json.loads(l) for l in (salida / "resumen.jsonl").read_text().splitlines() if l]
    return fin, curva


def evaluar_ep(prob, P, X, y, paso, hp):
    import ep_generico as eg
    import worker
    c = cfg_ep(prob, hp)
    n_h, K = int(c["n_h"]), int(c["K"])
    inicio = worker.inicio_hardware if c.get("arranque") == "hardware" else None
    eg.PASO = paso
    return worker.diagnostico_arranque(X, y, P, n_h, K, float(c.get("T", 60.0)), inicio)["acc"]


# ---------------------------------------------------------------- ruido

def ruido(prob, predecir_x, predecir_w, Xte, yte, seed, pesos):
    """predecir_x(X) -> etiquetas; predecir_w(P) -> etiquetas sobre Xte; pesos: dict de arreglos (o None)."""
    out = {"limpia": float((predecir_x(Xte) == yte).mean()), "entradas": {}, "pesos": {}}
    for sx in SIGMAS_X:
        accs = []
        for r in range(REPETICIONES_RUIDO):
            rng = np.random.default_rng(100000 + 1000 * seed + 10 * r + SIGMAS_X.index(sx))
            accs.append(float((predecir_x(Xte + rng.normal(0, sx, Xte.shape)) == yte).mean()))
        out["entradas"][str(sx)] = accs
    if pesos is not None:
        for sw in SIGMAS_W:
            accs = []
            for r in range(REPETICIONES_RUIDO):
                rng = np.random.default_rng(200000 + 1000 * seed + 10 * r + SIGMAS_W.index(sw))
                Pn = {k: v * (1.0 + sw * rng.normal(size=v.shape)) for k, v in pesos.items()}
                accs.append(float((predecir_w(Pn) == yte).mean()))
            out["pesos"][str(sw)] = accs
    return out


# ---------------------------------------------------------------- tareas

def _escribir(ruta, obj):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=1))
    tmp.replace(ruta)


def tarea_busqueda(prob, met, i, seed):
    ruta = SALIDA / "busqueda" / prob / met / f"c{i}_s{seed}.json"
    if ruta.exists():
        return str(ruta)
    t0 = time.perf_counter()
    Xtr, ytr, _, _ = datos(prob, seed)
    a, b = particion_interna(ytr, seed)
    hp = configuraciones(prob, met)[i]
    epocas = int(cfg_ref(prob).get("epocas", 200))
    if met == "ep":
        fin, _ = entrenar_ep(prob, hp, seed, Xtr[a], ytr[a], Xtr[b], ytr[b],
                             SALIDA / "busqueda" / prob / met / f"c{i}_s{seed}_ep")
        acc = float(fin["acc"])
    elif met.startswith("mlp"):
        m, _ = entrenar_mlp(prob, met, hp, seed, Xtr[a], ytr[a], Xtr[b], ytr[b], epocas)
        acc = float((m.predecir(Xtr[b]) == ytr[b]).mean())
    else:
        mod = clasico(met, hp, seed).fit(Xtr[a], ytr[a])
        acc = float((mod.predict(Xtr[b]) == ytr[b]).mean())
    _escribir(ruta, {"problema": prob, "metodo": met, "config": i, "hp": hp, "semilla": seed,
                     "acc_validacion": acc, "n_entrenamiento": int(len(a)), "n_validacion": int(len(b)),
                     "segundos": round(time.perf_counter() - t0, 2)})
    return str(ruta)


def seleccion():
    out = {}
    for prob in PROBLEMAS:
        out[prob] = {}
        for met in metodos_de(prob):
            medias = []
            for i in range(N_CONFIG):
                v = [json.loads((SALIDA / "busqueda" / prob / met / f"c{i}_s{s}.json").read_text())["acc_validacion"]
                     for s in SEMILLAS_BUSQUEDA]
                medias.append(float(np.mean(v)))
            mejor = int(np.argmax(medias))  # argmax devuelve el menor indice en empates
            out[prob][met] = {"config": mejor, "hp": configuraciones(prob, met)[mejor], "validacion": medias}
            if met == "ep" and mejor != 0:
                # Enmienda 2 del protocolo: EP se compara con la configuracion de referencia del libro (config 0),
                # para que sus cifras sean las mismas en todo el libro; la elegida por validacion se informa como
                # analisis de sensibilidad (final_ep_elegida).
                out[prob][met]["elegida_por_validacion"] = {"config": mejor, "hp": configuraciones(prob, met)[mejor]}
                out[prob][met].update({"config": 0, "hp": configuraciones(prob, met)[0]})
    _escribir(SALIDA / "seleccion.json", out)
    return out


def _sel(prob, met):
    return json.loads((SALIDA / "seleccion.json").read_text())[prob][met]


def tarea_final(prob, met, seed, frac=1.0):
    nombre = f"s{seed}.json" if frac >= 1.0 else f"f{frac}_s{seed}.json"
    carpeta = "final" if frac >= 1.0 else "curvas"
    ruta = SALIDA / carpeta / prob / met / nombre
    if ruta.exists():
        return str(ruta)
    t0 = time.perf_counter()
    Xtr, ytr, Xte, yte = datos(prob, seed)
    idx = submuestra(ytr, frac, seed)
    Xtr, ytr = Xtr[idx], ytr[idx]
    sel = _sel(prob, met)
    hp = sel["hp"]
    epocas = int(cfg_ref(prob).get("epocas", 200))
    rec = {"problema": prob, "metodo": met, "semilla": seed, "fraccion": frac, "config": sel["config"], "hp": hp,
           "n_entrenamiento": int(len(ytr)), "n_prueba": int(len(yte))}
    if met == "ep":
        dir_ref = REF / PROBLEMAS[prob]["exp"]
        refs = list(dir_ref.glob(f"*_s{seed}"))
        reutiliza = (frac >= 1.0 and sel["config"] == 0 and len(refs) == 1
                     and (refs[0] / "pesos_final.npz").exists())
        if reutiliza:
            fin = json.loads((refs[0] / "final.json").read_text())
            curva = [json.loads(l) for l in (refs[0] / "resumen.jsonl").read_text().splitlines() if l]
            P = dict(np.load(refs[0] / "pesos_final.npz"))
            rec["origen"] = str(refs[0].relative_to(RAIZ))
        else:
            sal = SALIDA / carpeta / prob / met / nombre.replace(".json", "_ep")
            fin, curva = entrenar_ep(prob, hp, seed, Xtr, ytr, Xte, yte, sal)
            P = dict(np.load(sal / "pesos_final.npz"))
            rec["origen"] = str(sal.relative_to(RAIZ))
            if frac >= 1.0 and refs and (refs[0] / "final.json").exists() and sel["config"] == 0:
                rec["acc_referencia_libro"] = json.loads((refs[0] / "final.json").read_text())["acc"]
        paso = float(fin.get("paso_final", cfg_ref(prob).get("paso", 0.15)))
        rec["acc_prueba"] = float(fin["acc"])
        rec["n_parametros"] = n_param_top(prob)
        if frac >= 1.0:
            import ep_generico as eg  # noqa: F401
            import worker
            c = cfg_ep(prob, hp)
            n_h, K = int(c["n_h"]), int(c["K"])
            inicio = worker.inicio_hardware if c.get("arranque") == "hardware" else None
            T = float(c.get("T", 60.0))

            def pred(X, Pp):
                eg.PASO = paso
                if inicio is None:
                    _, to = eg.libre(X, Pp, n_h, K, T)
                else:
                    th0, to0 = inicio(X, Pp)
                    _, to = eg.relax_nudge(X, Pp, K, th0, to0, np.zeros((len(X), K)), np.zeros((len(X), K)), 0.0, T)
                from oscnet.experiments import general_ep as gep
                return gep.decode(to)

            claves = [k for k in P if k in ("W_ih", "W_ho", "W_io", "b_h", "b_o", "W_hh")]
            rec["ruido"] = ruido(prob, lambda X: pred(X, P), lambda Pn: pred(Xte, {**P, **Pn}), Xte, yte, seed,
                                 {k: P[k] for k in claves})
            rec["ruido"]["claves_pesos"] = claves
    elif met.startswith("mlp"):
        m, curva = entrenar_mlp(prob, met, hp, seed, Xtr, ytr, Xte, yte, epocas)
        rec["acc_prueba"] = float((m.predecir(Xte) == yte).mean())
        rec["n_parametros"] = m.n_param()
        if frac >= 1.0:
            rec["ruido"] = ruido(prob, m.predecir, lambda Pn: m.predecir(Xte, Pn), Xte, yte, seed, m.P)
    else:
        mod = clasico(met, hp, seed).fit(Xtr, ytr)
        curva = None
        rec["acc_prueba"] = float((mod.predict(Xte) == yte).mean())
        rec["n_parametros"] = n_param_clasico(met, mod)
        if frac >= 1.0:
            rec["ruido"] = ruido(prob, mod.predict, None, Xte, yte, seed, None)
    if curva is not None:
        rec["curva"] = [{"epoca": r["epoca"], "costo": r["costo"], "acc_train": r["acc_train"],
                         **({"acc_prueba": r["test"]["acc"]} if "test" in r else {})} for r in curva]
    rec["segundos"] = round(time.perf_counter() - t0, 2)
    _escribir(ruta, rec)
    return str(ruta)


def _costo_estimado(t):
    prob, met = t[1], t[2]
    base = {"xor": 1, "iris": 2, "mnist5": 50}[prob]
    return base * (100 if met == "ep" else 1)


def correr(tareas, procesos):
    tareas = sorted(tareas, key=_costo_estimado, reverse=True)
    t0 = time.perf_counter()
    errores = []
    with ProcessPoolExecutor(max_workers=procesos) as ex:
        fut = {ex.submit(t[0], *t[1:]): t for t in tareas}
        for n, f in enumerate(as_completed(fut), 1):
            try:
                f.result()
            except Exception as e:  # se informa y se sigue
                errores.append((fut[f][1:], repr(e)))
                print("ERROR", fut[f][1:], repr(e), flush=True)
            if n % 20 == 0 or n == len(tareas):
                print(f"{n}/{len(tareas)} tareas, {time.perf_counter() - t0:.0f} s", flush=True)
    return time.perf_counter() - t0, errores


def registrar_tiempo(bloque, seg):
    ruta = SALIDA / "entorno.json"
    d = json.loads(ruta.read_text()) if ruta.exists() else {}
    import scipy
    import sklearn
    try:
        import torch
        tv = torch.__version__
    except ImportError:
        tv = None
    cpu = ""
    try:
        cpu = next(l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name"))
    except Exception:
        pass
    d.update({"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
              "scikit_learn": sklearn.__version__, "torch": tv, "procesador": cpu, "nucleos": os.cpu_count(),
              "sistema": platform.platform(), "dispositivo_ep": os.environ.get("OSC_DEVICE", "cpu")})
    d.setdefault("segundos_por_bloque", {})[bloque] = round(seg, 1)
    _escribir(ruta, d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fase", choices=["busqueda", "final", "curvas", "analisis"])
    ap.add_argument("--procesos", type=int, default=22)
    ap.add_argument("--problemas", nargs="*", default=list(PROBLEMAS))
    a = ap.parse_args()
    if a.fase == "busqueda":
        tareas = [(tarea_busqueda, p, m, i, s) for p in a.problemas for m in metodos_de(p)
                  for i in range(N_CONFIG) for s in SEMILLAS_BUSQUEDA]
        seg, err = correr(tareas, a.procesos)
        registrar_tiempo("busqueda", seg)
        if not err:
            seleccion()
    elif a.fase == "final":
        tareas = [(tarea_final, p, m, s) for p in a.problemas for m in metodos_de(p) for s in PROBLEMAS[p]["semillas"]]
        seg, _ = correr(tareas, a.procesos)
        registrar_tiempo("final", seg)
    elif a.fase == "curvas":
        tareas = [(tarea_final, p, m, s, f) for p in a.problemas for m in metodos_de(p)
                  for s in SEMILLAS_CURVAS for f in FRACCIONES]
        seg, _ = correr(tareas, a.procesos)
        registrar_tiempo("curvas", seg)
    else:
        import comparacion_analisis
        comparacion_analisis.main()


if __name__ == "__main__":
    main()
