"""MOEA/D de arquitectura y conexiones por capas, tres objetivos, evaluacion EP por lotes en GPU.

Teoria: docs/moead_v2.md. Este modulo implementa:
- codificacion de arquitecturas por capas (4 entradas, hasta 4 capas ocultas de hasta 4 osciladores, 3 salidas);
- factibilidad y reparacion (desactivar nodos sin entrada o sin salida, capas contiguas, camino entrada-salida);
- motor EP por lotes: cada elemento del lote es (arquitectura, pliegue). Las ecuaciones son las de
  oscnet.experiments.general_ep (relax RK4 sobre K aumentada, regla de actualizacion simetrica y paso adaptativo
  por rigidez, mismos valores que worker.py / protocolo de Iris). Se valida contra ep_torch.epoca_t en
  tests/test_moead_capas.py;
- MOEA/D con descomposicion de Tchebycheff en 3 objetivos, actualizacion por lotes parciales (M hijos por generacion)
  y archivo no dominado con hipervolumen 3D.

Uso: [MOEAD_LMAX=3 MOEAD_WMAX=3] python3 moead_capas.py [--desde_cero] [--generaciones G] [--M M]
(capacidad por defecto 4 capas x 4 osciladores; con MOEAD_LMAX/MOEAD_WMAX se cambia el espacio)
Salida: resultados/MOEAD_CAPAS/ (estado por generacion, progreso.log, trayectoria/, frente.json)
"""
import itertools
import json
import math
import os
import pickle
import sys
import time
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import torch  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))
import worker  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

DEV = torch.device("cuda" if torch.cuda.is_available() else "cpu")
DT = torch.float64

# ---------------------------------------------------------------- capacidades fijas
N_IN, N_OUT = 4, 3
L_MAX, W_MAX = int(os.environ.get("MOEAD_LMAX", 4)), int(os.environ.get("MOEAD_WMAX", 4))
# carpeta de salida: la configuracion de referencia (4x4) va a MOEAD_CAPAS; las demas, a MOEAD_CAPAS_L<l>W<w>
NOMBRE_SALIDA = "MOEAD_CAPAS" if (L_MAX, W_MAX) == (4, 4) else f"MOEAD_CAPAS_L{L_MAX}W{W_MAX}"
NH = L_MAX * W_MAX                 # nodos ocultos potenciales (16), orden por capa: nodo = l*4 + k
NG = 1 + N_IN + NH + N_OUT         # nodos en la matriz K aumentada (tierra, entradas, ocultos, salidas) = 24
G_IDX, I0, H0, O0 = 0, 1, 1 + N_IN, 1 + N_IN + NH   # 0, 1, 5, 21
N_IH = N_IN * W_MAX                # 16: entradas x nodos de la capa 1
N_HH = (L_MAX - 1) * W_MAX * W_MAX  # 48: bloques l -> l+1
N_HO = L_MAX * W_MAX * N_OUT       # 48: bloques H_l -> O (solo la ultima capa activa cuenta)
N_IO = N_IN * N_OUT                # 12
D_EDGES = N_IH + N_HH + N_HO + N_IO  # 124 = |E_max|
D = NH + D_EDGES                   # 140 = dimension del vector de decision
EPOCAS = 100
ETA, BETA = 1.5, 0.4
T_LIBRE, T_NUDGE = 60.0, 30.0
PASO_CAP = 20.0 / 150.0
PARTICION = 0
N_PLIEGUES = 4


# ---------------------------------------------------------------- codificacion y factibilidad
@dataclass
class Arq:
    a: np.ndarray       # (16,) bool: nodo activo
    Mih: np.ndarray     # (4,16) bool: entrada -> capa 1
    Mhh: np.ndarray     # (16,16) bool simetrica: capa l -> capa l+1 (solo consecutivas)
    Mho: np.ndarray     # (16,3) bool: ultima capa -> salida
    Mio: np.ndarray     # (4,3) bool: entrada -> salida directa
    L: int              # profundidad (capas activas)

    @property
    def n_aristas(self):
        return int(self.Mih.sum() + self.Mho.sum() + self.Mio.sum() + np.triu(self.Mhh, 1).sum())

    @property
    def n_nodos(self):
        return int(self.a.sum())

    def descripcion(self):
        anchos = [int(self.a[l * W_MAX:(l + 1) * W_MAX].sum()) for l in range(self.L)]
        return {"profundidad": self.L, "anchos": anchos, "aristas": self.n_aristas, "osciladores_ocultos": self.n_nodos}


def _filas_capa(l):
    return slice(l * W_MAX, (l + 1) * W_MAX)


def _profundidad(a):
    capas = a.any(axis=1)
    L = 0
    while L < L_MAX and capas[L]:
        L += 1
    return L


def _mascaras(a, L, zIH, zHH, zHO, zIO):
    Mih = np.zeros((N_IN, NH), dtype=bool)
    Mih[:, :W_MAX] = zIH & a[0][None, :]
    Mhh = np.zeros((NH, NH), dtype=bool)
    for l in range(L - 1):
        Mhh[l * W_MAX:(l + 1) * W_MAX, (l + 1) * W_MAX:(l + 2) * W_MAX] = zHH[l] & a[l][:, None] & a[l + 1][None, :]
    Mhh = Mhh | Mhh.T
    Mho = np.zeros((NH, N_OUT), dtype=bool)
    Mho[(L - 1) * W_MAX:L * W_MAX] = zHO[L - 1] & a[L - 1][:, None]
    return Mih, Mhh, Mho, zIO.copy()


def decode(x: np.ndarray) -> Arq:
    """Decodifica un vector en [0,1]^D y aplica la reparacion (teoria, secciones 2 y 3).

    1) Profundidad: capas activas contiguas desde la primera (las posteriores a un hueco se desactivan).
    2) Nodos sin entrada o sin salida se desactivan, iterando hasta estabilizar. Si no queda ningun
       nodo oculto, se usa el respaldo minimo: un nodo en la capa 1 con entrada 0 y salida a O.
    3) Cada salida debe ser alcanzable desde una entrada; si no, se agrega la arista directa I0 -> O.
    """
    a = (x[:NH] >= 0.5).reshape(L_MAX, W_MAX).copy()
    zIH = (x[NH:NH + N_IH] >= 0.5).reshape(N_IN, W_MAX)
    o = NH + N_IH
    zHH = (x[o:o + N_HH] >= 0.5).reshape(L_MAX - 1, W_MAX, W_MAX)
    o += N_HH
    zHO = (x[o:o + N_HO] >= 0.5).reshape(L_MAX, W_MAX, N_OUT)
    o += N_HO
    zIO = (x[o:o + N_IO] >= 0.5).reshape(N_IN, N_OUT)
    respaldo = False
    for _ in range(4 * NH):
        L = _profundidad(a)
        if L == 0:
            respaldo = True
            break
        a[L:, :] = False
        Mih, Mhh, Mho, Mio = _mascaras(a, L, zIH, zHH, zHO, zIO)
        entra = np.zeros(NH, dtype=bool)
        entra[:W_MAX] = Mih.any(axis=0)[:W_MAX]
        for l in range(1, L):
            entra[_filas_capa(l)] = Mhh[_filas_capa(l - 1)][:, _filas_capa(l)].any(axis=0)
        sale = np.zeros(NH, dtype=bool)
        for l in range(L - 1):
            sale[_filas_capa(l)] = Mhh[_filas_capa(l)][:, _filas_capa(l + 1)].any(axis=1)
        sale[_filas_capa(L - 1)] = Mho[_filas_capa(L - 1)].any(axis=1)
        nuevo = a.reshape(-1) & entra & sale
        if np.array_equal(nuevo, a.reshape(-1)):
            break
        a = nuevo.reshape(L_MAX, W_MAX)
    else:
        respaldo = True
    if respaldo:
        a = np.zeros((L_MAX, W_MAX), dtype=bool)
        a[0, 0] = True
        L = 1
        zIH = np.zeros((N_IN, W_MAX), dtype=bool)
        zIH[0, 0] = True
        zHO = np.zeros((L_MAX, W_MAX, N_OUT), dtype=bool)
        zHO[0, 0, :] = True
        zHH = np.zeros((L_MAX - 1, W_MAX, W_MAX), dtype=bool)
        Mih, Mhh, Mho, Mio = _mascaras(a, L, zIH, zHH, zHO, zIO)
    arq = Arq(a=a.reshape(-1).copy(), Mih=Mih, Mhh=Mhh, Mho=Mho, Mio=Mio, L=L)
    alcanzable = _salidas_alcanzables(arq)
    for o_ in range(N_OUT):
        if not alcanzable[o_]:
            arq.Mio[0, o_] = True
    return arq


def _salidas_alcanzables(arq: Arq) -> np.ndarray:
    capa = np.zeros(NH, dtype=bool)
    if arq.L >= 1:
        capa[:W_MAX] = arq.a[:W_MAX] & arq.Mih.any(axis=0)[:W_MAX]
    for l in range(1, arq.L):
        capa[_filas_capa(l)] = arq.a[_filas_capa(l)] & (arq.Mhh[_filas_capa(l - 1)][:, _filas_capa(l)].T @ capa[_filas_capa(l - 1)] > 0)
    out = arq.Mio.any(axis=0)
    if arq.L >= 1:
        ult = _filas_capa(arq.L - 1)
        out = out | ((arq.Mho[ult].T @ capa[ult].astype(int)) > 0)
    return out


def encode_aleatorio(rng: np.random.Generator) -> np.ndarray:
    x = rng.uniform(0.0, 1.0, D)
    return x


def factible(arq: Arq) -> bool:
    return bool(_salidas_alcanzables(arq).all()) and arq.L >= 1 and arq.n_nodos >= 1


# ---------------------------------------------------------------- muestra y pliegues
def datos_pliegues():
    from sklearn.model_selection import StratifiedKFold
    Xtr, ytr, _, _ = worker.cargar_iris(38 / 150, seed=PARTICION)
    skf = StratifiedKFold(n_splits=N_PLIEGUES, shuffle=True, random_state=PARTICION)
    pl = list(skf.split(Xtr, ytr))
    tam_tr = {len(tr) for tr, _ in pl}
    tam_va = {len(va) for _, va in pl}
    assert len(tam_tr) == 1 and len(tam_va) == 1, "pliegues de distinto tamano: el lote exige tamano fijo"
    Xf = np.stack([Xtr[tr] for tr, _ in pl])
    yf = np.stack([ytr[tr] for tr, _ in pl])
    Xv = np.stack([Xtr[va] for _, va in pl])
    yv = np.stack([ytr[va] for _, va in pl])
    return Xf, yf, Xv, yv


# ---------------------------------------------------------------- motor EP por lotes
def _target(y: np.ndarray, n_out: int) -> np.ndarray:
    """Fase objetivo por muestra: 0 para la clase correcta, pi para las demas (misma regla que gep.target_phase)."""
    B, S = y.shape
    Y = np.full((B, S, n_out), np.pi)
    idx = np.arange(B)[:, None], np.arange(S)[None, :]
    Y[idx[0], idx[1], y] = 0.0
    return Y


def inicio_hardware(X, Wih, Wio, bh, bo):
    """Fase inicial de cada oscilador segun sus entradas (igual que worker.inicio_hardware), batched.
    X (B,S,4); Wih (B,4,16); Wio (B,4,3); bh (B,16); bo (B,3)."""
    cx, sx = torch.cos(X), torch.sin(X)
    h0 = torch.atan2(torch.einsum("bsi,bih->bsh", sx, Wih), bh[:, None, :] + torch.einsum("bsi,bih->bsh", cx, Wih))
    o0 = torch.atan2(torch.einsum("bsi,bio->bso", sx, Wio), bo[:, None, :] + torch.einsum("bsi,bio->bso", cx, Wio))
    return h0, o0


def _construir_K(Wih, Wio, Who, Whh, bh, bo):
    """K aumentada (B, NG, NG), misma convencion que gep.build_augmented_K (sin nudge)."""
    B = Wih.shape[0]
    K = torch.zeros(B, NG, NG, dtype=DT, device=DEV)
    K[:, G_IDX, H0:H0 + NH] = bh
    K[:, H0:H0 + NH, G_IDX] = bh
    K[:, G_IDX, O0:O0 + N_OUT] = bo
    K[:, O0:O0 + N_OUT, G_IDX] = bo
    K[:, I0:I0 + N_IN, H0:H0 + NH] = Wih
    K[:, H0:H0 + NH, I0:I0 + N_IN] = Wih.transpose(1, 2)
    K[:, I0:I0 + N_IN, O0:O0 + N_OUT] = Wio
    K[:, O0:O0 + N_OUT, I0:I0 + N_IN] = Wio.transpose(1, 2)
    K[:, H0:H0 + NH, O0:O0 + N_OUT] = Who
    K[:, O0:O0 + N_OUT, H0:H0 + NH] = Who.transpose(1, 2)
    K[:, H0:H0 + NH, H0:H0 + NH] = Whh
    return K


def _f(x, X, K, Kt, beta, Y, Wm):
    """Campo vectorial de los nodos libres (ocultos y salidas). x (B,S,19); X (B,S,4)."""
    B, S, _ = x.shape
    zero = torch.zeros(B, S, 1, dtype=DT, device=DEV)
    th = torch.cat([zero, X, x], dim=-1)
    s, c = torch.sin(th), torch.cos(th)
    A = torch.bmm(s.reshape(B, S, NG), Kt)
    Bc = torch.bmm(c.reshape(B, S, NG), Kt)
    dx = c[..., H0:] * A[..., H0:] - s[..., H0:] * Bc[..., H0:]
    if beta != 0.0:
        dx = dx.clone()
        dx[..., NH:] += -beta * Wm * torch.sin(x[..., NH:] - Y)
    return dx


def _f_t(x, X, Kt, beta, Y, Wm):
    """Campo vectorial con beta como tensor (apto para capturar en un grafo CUDA)."""
    B, S, _ = x.shape
    zero = torch.zeros(B, S, 1, dtype=DT, device=DEV)
    th = torch.cat([zero, X, x], dim=-1)
    s, c = torch.sin(th), torch.cos(th)
    A = torch.bmm(s, Kt)
    Bc = torch.bmm(c, Kt)
    dx = c[..., H0:] * A[..., H0:] - s[..., H0:] * Bc[..., H0:]
    fuerza = -beta * Wm * torch.sin(x[..., NH:] - Y)
    return torch.cat([dx[..., :NH], dx[..., NH:] + fuerza], dim=-1)


class _Motor:
    """Etapas RK4 sobre buffers estaticos; en CUDA cada etapa se captura en un grafo y se repite.
    Cada red del lote tiene su propio paso h_b y su propio numero de pasos n_b = round(T/h_b); una red
    deja de integrar cuando completa sus n_b pasos (mascara act). Asi el resultado de una red no depende
    de las demas del lote. Mismas ecuaciones que _relax y ep_torch.relax_nudge_t."""

    def __init__(self, B, S):
        self.x = torch.zeros(B, S, NH + N_OUT, dtype=DT, device=DEV)
        self.X = torch.zeros(B, S, N_IN, dtype=DT, device=DEV)
        self.K = torch.zeros(B, NG, NG, dtype=DT, device=DEV)
        self.Kt = torch.zeros(B, NG, NG, dtype=DT, device=DEV)
        self.Y = torch.zeros(B, S, N_OUT, dtype=DT, device=DEV)
        self.Wm = torch.zeros(B, S, N_OUT, dtype=DT, device=DEV)
        self.beta = torch.zeros((), dtype=DT, device=DEV)
        self.h = torch.zeros(B, 1, 1, dtype=DT, device=DEV)
        self.act = torch.zeros(B, 1, 1, dtype=DT, device=DEV)
        self.graph = None
        self.B = B

    def _paso(self):
        x, X, Kt, beta, Y, Wm, h = self.x, self.X, self.Kt, self.beta, self.Y, self.Wm, self.h
        k1 = _f_t(x, X, Kt, beta, Y, Wm)
        k2 = _f_t(x + 0.5 * h * k1, X, Kt, beta, Y, Wm)
        k3 = _f_t(x + 0.5 * h * k2, X, Kt, beta, Y, Wm)
        k4 = _f_t(x + h * k3, X, Kt, beta, Y, Wm)
        self.x.copy_(x + self.act * (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4))

    def _capturar(self):
        s = torch.cuda.Stream()
        s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            for _ in range(2):
                self._paso()
        torch.cuda.current_stream().wait_stream(s)
        self.graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(self.graph):
            self._paso()

    def relax(self, x0, X, K, beta, Y, Wm, T, h):
        B = self.B
        h_b = np.full(B, float(h)) if np.isscalar(h) else np.asarray(h.detach().cpu(), dtype=float).reshape(B)
        n_b = np.maximum(1, np.round(T / h_b).astype(int))
        h_eff = T / n_b
        n_max = int(n_b.max())
        mascara = torch.as_tensor((np.arange(n_max)[:, None] < n_b[None, :]).astype(float), dtype=DT, device=DEV)
        self.X.copy_(X); self.K.copy_(K); self.Kt.copy_(K.transpose(1, 2))
        self.Y.copy_(Y); self.Wm.copy_(Wm)
        self.beta.fill_(float(beta))
        self.h.copy_(torch.as_tensor(h_eff, dtype=DT, device=DEV).view(B, 1, 1))
        self.x.copy_(x0)
        if DEV.type == "cuda":
            if self.graph is None:
                self.act.fill_(0.0)
                self._capturar()
                self.x.copy_(x0)
            for t in range(n_max):
                self.act.copy_(mascara[t].view(B, 1, 1))
                self.graph.replay()
        else:
            for t in range(n_max):
                self.act.copy_(mascara[t].view(B, 1, 1))
                self._paso()
        return self.x.clone()


_MOTORES = {}


def _relax(x0, X, K, beta, Y, Wm, T, h):
    """RK4 de paso fijo h sobre T (n = round(T/h) pasos), como ep_torch.relax_nudge_t, con motor por forma."""
    clave = (X.shape[0], X.shape[1])
    if clave not in _MOTORES:
        _MOTORES[clave] = _Motor(*clave)
    return _MOTORES[clave].relax(x0, X, K, beta, Y, Wm, T, h)


def _rigidez(x_libre, X, K):
    """Maximo |autovalor| del Jacobiano sobre las muestras (igual que ep_generico.rigidez), batched."""
    B, S, _ = x_libre.shape
    zero = torch.zeros(B, S, 1, dtype=DT, device=DEV)
    th = torch.cat([zero, X, x_libre], dim=-1)            # (B,S,NG)
    Cf = torch.cos(th[:, :, None, :] - th[:, :, H0:, None])  # (B,S,19,NG): cos(th_j - th_i), i libre
    M = K[:, None, H0:, :] * Cf                              # (B,S,19,NG)
    Dg = M.sum(dim=-1)                                       # (B,S,19)
    J = M[..., H0:] - torch.diag_embed(Dg)                   # (B,S,19,19)
    ev = torch.linalg.eigvalsh(J.cpu())                      # en CPU: el espacio de trabajo batched de GPU es grande
    return ev.abs().amax(dim=(1, 2)).to(DEV)                  # (B,)


def entrenar_lote(archs, X_tr, y_tr, X_va, y_va, semillas, epocas=EPOCAS, paso_fijo=None, devolver_P=False):
    """Entrena una arquitectura por (arquitectura, pliegue) y devuelve la exactitud de validacion por arquitectura.

    Elemento b = arq_idx * N_PLIEGUES + k. Pesos iniciales: gep.init_params(seed=k) con mascaras de la arquitectura.
    X_tr (K,S,4), y_tr (K,S), X_va (K,Sv,4), y_va (K,Sv): datos por pliegue.
    """
    n_arq = len(archs)
    K_f = X_tr.shape[0]
    # ---- parametros iniciales por elemento
    Wih, Wio, Who, Whh, bh, bo, Mih, Mio, Mho, Mhh, act = ([] for _ in range(11))
    for arq in archs:
        for k in range(K_f):
            P = gep.init_params(N_IN, NH, N_OUT, scale=0.7, seed=semillas[k], use_io=True, use_hh=True, use_oo=False,
                                mask_ih=arq.Mih.astype(float), mask_io=arq.Mio.astype(float),
                                mask_ho=arq.Mho.astype(float), mask_hh=arq.Mhh.astype(float))
            Wih.append(P["W_ih"]); Wio.append(P["W_io"]); Who.append(P["W_ho"]); Whh.append(P["W_hh"])
            bh.append(P["b_h"] * arq.a); bo.append(P["b_o"])
            Mih.append(arq.Mih.astype(float)); Mio.append(arq.Mio.astype(float))
            Mho.append(arq.Mho.astype(float)); Mhh.append(arq.Mhh.astype(float)); act.append(arq.a.astype(float))
    T_ = lambda L_: torch.tensor(np.stack(L_), dtype=DT, device=DEV)  # noqa: E731
    Wih, Wio, Who, Whh, bh, bo = map(T_, (Wih, Wio, Who, Whh, bh, bo))
    Mih, Mio, Mho, Mhh, act = map(T_, (Mih, Mio, Mho, Mhh, act))
    # datos por elemento (cada pliegue se repite por arquitectura)
    rep = lambda A: torch.as_tensor(np.tile(A, (n_arq, 1, 1)), dtype=DT, device=DEV)  # noqa: E731
    X = rep(X_tr)
    Xv = rep(X_va)
    Yt = torch.as_tensor(np.tile(_target(y_tr, N_OUT), (n_arq, 1, 1)), dtype=DT, device=DEV)
    Wm = torch.ones_like(Yt)
    y_tr_t = np.tile(y_tr, (n_arq, 1))
    paso = PASO_CAP
    for ep in range(1, epocas + 1):
        K = _construir_K(Wih, Wio, Who, Whh, bh, bo)
        h0, o0 = inicio_hardware(X, Wih, Wio, bh, bo)
        x0 = torch.cat([h0, o0], dim=-1)
        if paso_fijo is None:
            x_r = _relax(x0, X, K, 0.0, Yt, Wm, T_LIBRE, PASO_CAP)
            lam = _rigidez(x_r, X, K) + BETA
            paso_b = torch.clamp(2.0 / torch.clamp(lam, min=1e-9), max=PASO_CAP)
            paso = paso_b
        else:
            paso = paso_fijo
        x_libre = _relax(x0, X, K, 0.0, Yt, Wm, T_LIBRE, paso)
        x_p = _relax(x_libre, X, K, BETA, Yt, Wm, T_NUDGE, paso)
        x_m = _relax(x_libre, X, K, -BETA, Yt, Wm, T_NUDGE, paso)
        _actualizar(X, x_p, x_m, Wih, Wio, Who, Whh, bh, bo, Mih, Mio, Mho, Mhh, act)
    # ---- validacion con el paso final
    K = _construir_K(Wih, Wio, Who, Whh, bh, bo)
    h0, o0 = inicio_hardware(Xv, Wih, Wio, bh, bo)
    x_v = _relax_libre_val(Xv, K, h0, o0, paso)
    th_o = x_v[..., NH:].cpu().numpy()
    pred = np.argmax(np.cos(th_o), axis=-1)
    acc = (pred == np.tile(y_va, (n_arq, 1))).mean(axis=1).reshape(n_arq, K_f)
    if devolver_P:
        return acc.mean(axis=1), {"Wih": Wih, "Wio": Wio, "Who": Who, "Whh": Whh, "bh": bh, "bo": bo}
    return acc.mean(axis=1)


def _relax_libre_val(Xv, K, h0, o0, paso):
    x0 = torch.cat([h0, o0], dim=-1)
    zeros = torch.zeros_like(x0[..., NH:])
    return _relax(x0, Xv, K, 0.0, zeros, zeros, T_LIBRE, paso)


def _actualizar(X, x_p, x_m, Wih, Wio, Who, Whh, bh, bo, Mih, Mio, Mho, Mhh, act):
    """Regla simetrica de EP (gep.ep_update) por elemento: (eta/2 beta) * media[cos(+) - cos(-)]."""
    esc = ETA / (2 * BETA)
    hp, op = x_p[..., :NH], x_p[..., NH:]
    hm, om = x_m[..., :NH], x_m[..., NH:]
    dIH = (torch.cos(X[..., :, None] - hp[..., None, :]) - torch.cos(X[..., :, None] - hm[..., None, :])).mean(dim=1)
    dIO = (torch.cos(X[..., :, None] - op[..., None, :]) - torch.cos(X[..., :, None] - om[..., None, :])).mean(dim=1)
    dHO = (torch.cos(hp[..., :, None] - op[..., None, :]) - torch.cos(hm[..., :, None] - om[..., None, :])).mean(dim=1)
    dHH = (torch.cos(hp[..., :, None] - hp[..., None, :]) - torch.cos(hm[..., :, None] - hm[..., None, :])).mean(dim=1)
    eye = torch.eye(NH, dtype=DT, device=DEV)[None]
    dHH = dHH * (1 - eye)
    dbh = (torch.cos(hp) - torch.cos(hm)).mean(dim=1)
    dbo = (torch.cos(op) - torch.cos(om)).mean(dim=1)
    Wih += esc * dIH * Mih
    Wio += esc * dIO * Mio
    Who += esc * dHO * Mho
    Whh += esc * dHH * Mhh
    bh += esc * dbh * act
    bo += esc * dbo


# ---------------------------------------------------------------- MOEA/D de tres objetivos
H_SIMPLEX = 8
T_VECINOS = 10
DELTA = 0.9
N_R = 2
F_DE, CR, ETA_M = 0.5, 1.0, 20.0
LAMBDA_MIN = 1e-6


def pesos_simplex(H=H_SIMPLEX):
    v = []
    for i in range(H + 1):
        for j in range(H + 1 - i):
            k = H - i - j
            v.append((i / H, j / H, k / H))
    lam = np.maximum(np.array(v), LAMBDA_MIN)
    return lam


def vecindades(lam, T):
    Dm = np.linalg.norm(lam[:, None, :] - lam[None, :, :], axis=2)
    return np.argsort(Dm, axis=1)[:, :T]


def tchebycheff(f, lam, zs):
    return float(np.max(lam * np.abs(f - zs)))


def domina(a, b):
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def actualizar_archivo(archivo, nueva):
    if any(domina(s["f"], nueva["f"]) or s["f"] == nueva["f"] for s in archivo):
        return archivo
    return [s for s in archivo if not domina(nueva["f"], s["f"])] + [nueva]


def hipervolumen_2d(pts, ref=(1.0, 1.0)):
    pts = sorted({p for p in pts if p[0] < ref[0] and p[1] < ref[1]})
    nd, mejor = [], float("inf")
    for f1, f2 in pts:
        if f2 < mejor:
            nd.append((f1, f2))
            mejor = f2
    area, f2p = 0.0, ref[1]
    for f1, f2 in nd:
        area += (ref[0] - f1) * (f2p - f2)
        f2p = f2
    return area


def hipervolumen_3d(pts, ref=(1.0, 1.0, 1.0)):
    """Hipervolumen exacto por cortes en f3 (suficiente para frentes pequenos)."""
    pts = [p for p in pts if all(c < r for c, r in zip(p, ref))]
    if not pts:
        return 0.0
    zs = sorted({p[2] for p in pts} | {ref[2]})
    vol = 0.0
    for k in range(len(zs) - 1):
        cortes = [(p[0], p[1]) for p in pts if p[2] <= zs[k]]
        vol += hipervolumen_2d(cortes, ref[:2]) * (zs[k + 1] - zs[k])
    return vol


def g_tch(f, lam, zs):
    return tchebycheff(np.asarray(f), lam, zs)


def objetivos(arq: Arq, exactitud: float):
    return (1.0 - exactitud, arq.n_aristas / D_EDGES, arq.n_nodos / NH)


def poblacion_estratificada(rng, N):
    """Poblacion inicial con N/3 redes de cada profundidad (rechazo sobre genotipos aleatorios)."""
    cupo = {1: N - 2 * (N // 3), 2: N // 3, 3: N // 3}
    grupos = {L: [] for L in cupo}
    while any(len(grupos[L]) < cupo[L] for L in cupo):
        x = encode_aleatorio(rng)
        L = decode(x).L
        if len(grupos[L]) < cupo[L]:
            grupos[L].append(x)
    xs = grupos[1] + grupos[2] + grupos[3]
    return np.stack([xs[i] for i in rng.permutation(N)])


def ejecutar(generaciones=80, M=30, salida=None, desde_cero=False, seed=0, log=print, H=H_SIMPLEX, epocas=EPOCAS,
             programa=False, delta_fijo=None, nr_fijo=None):
    """programa=True: exploracion temprana y explotacion tardia. delta (prob. de padres en la vecindad) sube de
    0,5 a 0,95 y el maximo de reemplazos por hijo baja de 4 a 1, linealmente en las generaciones; la poblacion
    inicial se estratifica por profundidad. programa=False reproduce la busqueda de referencia."""
    rng = np.random.default_rng(seed)
    lam = pesos_simplex(H)
    N = len(lam)
    B = vecindades(lam, T_VECINOS)
    Xf, yf, Xv, yv = datos_pliegues()
    semillas = list(range(N_PLIEGUES))
    salida = Path(salida or (RAIZ / "experimentos" / "resultados" / NOMBRE_SALIDA))
    salida.mkdir(parents=True, exist_ok=True)
    ruta = salida / "estado.pkl"
    if ruta.exists() and not desde_cero:
        st = pickle.load(open(ruta, "rb"))
        X_pob, A_pob, F_pob, zs, archivo, hist, gen0, evals = (st[k] for k in ("X", "A", "F", "zs", "archivo", "hist", "gen", "evals"))
        rng.bit_generator.state = st["rng"]
        log(f"reanudando desde generacion {gen0}")
    else:
        # poblacion inicial: N arquitecturas aleatorias factibles
        X_pob = poblacion_estratificada(rng, N) if programa else np.stack([encode_aleatorio(rng) for _ in range(N)])
        A_pob = [decode(x) for x in X_pob]
        acc = entrenar_lote(A_pob, Xf, yf, Xv, yv, semillas, epocas=epocas)
        F_pob = [objetivos(a, e) for a, e in zip(A_pob, acc)]
        zs = np.min(np.array(F_pob), axis=0)
        archivo = []
        for a, f in zip(A_pob, F_pob):
            archivo = actualizar_archivo(archivo, {"f": f, "x": None, "desc": a.descripcion()})
        hist, gen0, evals = [], 0, N
        _guardar(ruta, X_pob, A_pob, F_pob, zs, archivo, hist, 0, evals, rng)
        log(f"poblacion inicial: {N} arquitecturas")
    cola = list(rng.permutation(N))
    for gen in range(gen0, generaciones):
        t0 = time.perf_counter()
        if len(cola) < M:
            cola += list(rng.permutation(N))
        sub = [cola.pop() for _ in range(M)]
        frac = gen / max(generaciones - 1, 1)
        delta_g = delta_fijo if delta_fijo is not None else (0.5 + 0.45 * frac if programa else DELTA)
        nr_g = nr_fijo if nr_fijo is not None else (int(round(4 - 3 * frac)) if programa else N_R)
        hijos_x, padres_j = [], []
        for j in sub:
            pool = B[j] if rng.random() < delta_g else np.arange(N)
            r1, r2, r3 = rng.choice(pool, size=3, replace=len(pool) < 3)
            v = X_pob[r1] + F_DE * (X_pob[r2] - X_pob[r3])
            y = np.where(rng.random(D) < CR, v, X_pob[j])
            y = np.clip(y, 0.0, 1.0)
            y = _mutar(y, rng)
            hijos_x.append(y)
            padres_j.append(j)
        A_h = [decode(y) for y in hijos_x]
        acc_h = entrenar_lote(A_h, Xf, yf, Xv, yv, semillas, epocas=epocas)
        F_h = [objetivos(a, e) for a, e in zip(A_h, acc_h)]
        evals += M
        for y, a, f, j in zip(hijos_x, A_h, F_h, padres_j):
            zs = np.minimum(zs, f)
            archivo = actualizar_archivo(archivo, {"f": f, "x": y, "desc": a.descripcion()})
        for idx in rng.permutation(M):
            y, a, f, j = hijos_x[idx], A_h[idx], F_h[idx], padres_j[idx]
            reem = 0
            for k in rng.permutation(B[j]):
                if reem >= nr_g:
                    break
                if g_tch(f, lam[k], zs) <= g_tch(F_pob[k], lam[k], zs):
                    X_pob[k] = y
                    A_pob[k] = a
                    F_pob[k] = f
                    reem += 1
        hv = hipervolumen_3d([s["f"] for s in archivo])
        hist.append(hv)
        dt = time.perf_counter() - t0
        log(f"gen {gen + 1:3d}/{generaciones} | evals {evals} | frente {len(archivo)} | HV {hv:.4f} | {dt:.0f} s")
        _guardar(ruta, X_pob, A_pob, F_pob, zs, archivo, hist, gen + 1, evals, rng)
        tray = salida / "trayectoria"
        tray.mkdir(exist_ok=True)
        json.dump({"gen": gen + 1, "hv": hv, "frente": [{"f": list(s["f"]), **s["desc"]} for s in archivo]},
                  open(tray / f"gen_{gen + 1:03d}.json", "w"))
    fin = {"evaluaciones": evals, "hipervolumen": hist,
           "frente": [{"f1_1_menos_acc": s["f"][0], "f2_aristas": s["f"][1], "f3_osciladores": s["f"][2],
                       "acc_validacion": 1 - s["f"][0], **s["desc"]} for s in sorted(archivo, key=lambda s: s["f"][1])]}
    json.dump(fin, open(salida / "frente.json", "w"), indent=1)
    return fin


def _mutar(y, rng):
    y = y.copy()
    p = 1.0 / D
    for i in np.where(rng.random(D) < p)[0]:
        u = rng.random()
        if u < 0.5:
            d = (2 * u) ** (1 / (ETA_M + 1)) - 1
            y[i] = y[i] + d * y[i]
        else:
            d = 1 - (2 * (1 - u)) ** (1 / (ETA_M + 1))
            y[i] = y[i] + d * (1 - y[i])
    return np.clip(y, 0.0, 1.0)


def _guardar(ruta, X_pob, A_pob, F_pob, zs, archivo, hist, gen, evals, rng):
    st = {"X": X_pob, "A": A_pob, "F": F_pob, "zs": zs, "archivo": archivo, "hist": hist,
          "gen": gen, "evals": evals, "rng": rng.bit_generator.state}
    tmp = ruta.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(st, f)
    tmp.replace(ruta)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde_cero", action="store_true")
    ap.add_argument("--programa", action="store_true", help="exploracion temprana y explotacion tardia (ver ejecutar)")
    ap.add_argument("--delta", type=float, default=None, help="fija delta (prob. de padres en la vecindad) en todas las generaciones")
    ap.add_argument("--nr", type=int, default=None, help="fija el maximo de reemplazos por hijo")
    ap.add_argument("--generaciones", type=int, default=80)
    ap.add_argument("--M", type=int, default=30)
    ap.add_argument("--seed", type=int, default=0, help="semilla de la búsqueda (población inicial y operadores)")
    ap.add_argument("--salida", type=str, default=None, help="carpeta de salida; por defecto resultados/<NOMBRE_SALIDA>")
    args = ap.parse_args()
    dest = Path(args.salida) if args.salida else RAIZ / "experimentos" / "resultados" / NOMBRE_SALIDA
    dest.mkdir(parents=True, exist_ok=True)
    logf = open(dest / "progreso.log", "a")

    def log(linea):
        print(linea, flush=True)
        logf.write(linea + "\n")
        logf.flush()
    fin = ejecutar(generaciones=args.generaciones, M=args.M, salida=dest, desde_cero=args.desde_cero, seed=args.seed, log=log,
                   programa=args.programa, delta_fijo=args.delta, nr_fijo=args.nr)
    log(f"terminado: {fin['evaluaciones']} evaluaciones, frente de {len(fin['frente'])} puntos")
