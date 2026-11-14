"""Pruebas del motor por lotes de moead_capas frente al motor secuencial de referencia (ep_torch.epoca_t)."""
import os
import sys
os.environ.setdefault("OSC_DEVICE", "cuda")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "benchmarks"))
import numpy as np  # noqa: E402
import ep_torch as et  # noqa: E402
import worker  # noqa: E402
import moead_capas as m  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402


def arq_de_prueba(seed=3):
    rng = np.random.default_rng(seed)
    while True:
        a = m.decode(m.encode_aleatorio(rng))
        if a.L >= 2 and a.n_aristas >= 8:
            return a


def comparar_una_epoca():
    arq = arq_de_prueba()
    Xf, yf, Xv, yv = m.datos_pliegues()
    paso = 0.1333333
    masks = {"mask_ih": arq.Mih.astype(float), "mask_io": arq.Mio.astype(float),
             "mask_ho": arq.Mho.astype(float), "mask_hh": arq.Mhh.astype(float)}
    P = gep.init_params(m.N_IN, m.NH, m.N_OUT, scale=0.7, seed=0, use_io=True, use_hh=True, use_oo=False, **masks)
    P["b_h"] = P["b_h"] * arq.a
    W = np.ones((len(yf[0]), m.N_OUT))
    et.epoca_t(Xf[0], yf[0], P, m.NH, m.N_OUT, m.T_LIBRE, m.ETA, m.BETA, paso, W, masks=masks,
               use_io=True, T_nudge=m.T_NUDGE, update_hh=True, update_oo=False, inicio=worker.inicio_hardware)
    acc, Pb = m.entrenar_lote([arq], Xf[:1], yf[:1], Xv[:1], yv[:1], [0], epocas=1, paso_fijo=paso, devolver_P=True)
    err = {}
    for clave, ref in (("Wih", P["W_ih"]), ("Who", P["W_ho"]), ("Wio", P["W_io"]), ("Whh", P["W_hh"])):
        mine = Pb[clave][0].cpu().numpy()
        err[clave] = float(np.max(np.abs(mine - ref)))
    err["bh"] = float(np.max(np.abs(Pb["bh"][0].cpu().numpy() - P["b_h"] * arq.a)))
    err["bo"] = float(np.max(np.abs(Pb["bo"][0].cpu().numpy() - P["b_o"])))
    print("error maximo por bloque tras 1 epoca:", {k: f"{v:.2e}" for k, v in err.items()})
    assert max(err.values()) < 1e-8, err
    print("OK: motor por lotes == motor secuencial (1 epoca)")


def factibilidad_repetida():
    rng = np.random.default_rng(1)
    for _ in range(500):
        a = m.decode(m.encode_aleatorio(rng))
        assert 1 <= a.L <= m.L_MAX
        assert m._salidas_alcanzables(a).all()
        assert a.n_nodos >= 1
    print("OK: 500 arquitecturas reparadas son factibles")


if __name__ == "__main__":
    factibilidad_repetida()
    comparar_una_epoca()
