"""MOEA/D: piezas basicas y una corrida corta con un evaluador sintetico (sin EP)."""
import numpy as np

from oscnet.optimization import topology as topo
from oscnet.optimization.moead import (
    MOEADConfig,
    MOEADOptimizer,
    actualizar_archivo,
    busqueda_aleatoria,
    domina,
    hipervolumen_2d,
    pesos,
    tchebycheff,
    vecindades,
    Solucion,
)


def test_pesos_son_uniformes_y_positivos():
    lam = pesos(50)
    assert lam.shape == (50, 2)
    assert np.all(lam > 0)
    assert np.allclose(lam.sum(axis=1), 1.0, atol=1e-5)


def test_vecindad_incluye_al_propio_subproblema():
    lam = pesos(50)
    B = vecindades(lam, 10)
    assert B.shape == (50, 10)
    assert all(j in B[j] for j in range(50))


def test_tchebycheff_maximo_ponderado():
    f = np.array([0.3, 0.6])
    lam = np.array([0.5, 0.5])
    z_star = np.array([0.1, 0.1])
    assert np.isclose(tchebycheff(f, lam, z_star), 0.5 * 0.5)


def test_hipervolumen_2d_conocido():
    assert np.isclose(hipervolumen_2d([(0.2, 0.5), (0.5, 0.2)]), 0.55)


def test_archivo_solo_guarda_no_dominadas():
    arch = []
    arch = actualizar_archivo(arch, Solucion(np.zeros(3), (0.5, 0.5)))
    arch = actualizar_archivo(arch, Solucion(np.zeros(3), (0.6, 0.6)))  # dominada
    assert [s.objetivos for s in arch] == [(0.5, 0.5)]
    arch = actualizar_archivo(arch, Solucion(np.zeros(3), (0.4, 0.7)))  # no dominada
    arch = actualizar_archivo(arch, Solucion(np.zeros(3), (0.3, 0.3)))  # domina a las dos
    assert [s.objetivos for s in arch] == [(0.3, 0.3)]
    assert domina((0.3, 0.3), (0.5, 0.5))


def _evaluador_sintetico(spec):
    """Minimiza el error respecto de un patron objetivo y el numero de aristas (sin EP)."""
    rng = np.random.default_rng(123)
    objetivo = rng.integers(0, 2, spec.n_emax)

    def ev(z):
        f1 = float(np.mean(z != objetivo))
        f2 = float(z.sum()) / spec.n_emax
        return f1, f2

    return ev


def test_moead_corrida_corta_produce_frente_factible_y_hv_creciente():
    spec = topo.build_emax(4, 1, 3, con_oo=False)
    ev = _evaluador_sintetico(spec)
    cfg = MOEADConfig(N=20, T=5, generations=5, seed=1)
    res = MOEADOptimizer(spec, ev, cfg).ejecutar()
    assert res.evaluaciones == cfg.N + cfg.N * cfg.generations
    assert len(res.archivo) >= 1
    for s in res.archivo:
        ok, _ = topo.is_feasible(topo.decode(spec, s.z))
        assert ok
    objs = [s.objetivos for s in res.archivo]
    for a in objs:
        for b in objs:
            assert not domina(a, b) or a == b
    hv = res.historia_hv
    assert all(b >= a - 1e-12 for a, b in zip(hv, hv[1:]))


def test_busqueda_aleatoria_mismo_tipo_de_resultado():
    spec = topo.build_emax(4, 1, 3, con_oo=False)
    ev = _evaluador_sintetico(spec)
    res = busqueda_aleatoria(spec, ev, n_evaluaciones=100, seed=2)
    assert res.evaluaciones == 100
    assert len(res.archivo) >= 1
