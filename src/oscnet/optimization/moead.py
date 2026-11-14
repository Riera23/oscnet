"""MOEA/D (Zhang y Li, 2007) para la busqueda de arquitectura con EP.

Descripcion completa, decisiones y parametros en docs/moead.md. Resumen:

- Dos objetivos a minimizar, ambos en [0, 1]: ``f1 = 1 - A_val`` y ``f2 = |z| / |E_max|``.
  El evaluador ``evaluator(z)`` devuelve la tupla ``(f1, f2)``; la libreria no sabe nada de EP.
- Descomposicion de Tchebycheff con N vectores de pesos y vecindades de tamano T.
- Genotipo continuo x en [0, 1]^n, decodificado por umbral 0,5 y reparado con
  ``topology.repair`` cuando la arquitectura resultante no es factible.
- Cruce DE/rand/1/bin (CR, F) y mutacion polinomial (eta_m, p_m) sobre x.
- Archivo externo con las soluciones no dominadas encontradas.

Referencia: Q. Zhang y H. Li, "MOEA/D: A multiobjective evolutionary algorithm based on
decomposition", IEEE Transactions on Evolutionary Computation 11(6), 2007.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import numpy as np

from . import topology as topo

LAMBDA_MIN = 1e-6


@dataclass
class MOEADConfig:
    N: int = 50                 # subproblemas (vectores de pesos)
    T: int = 10                 # tamano de la vecindad
    generations: int = 40
    CR: float = 1.0
    F: float = 0.5
    eta_m: float = 20.0
    p_m: float | None = None    # None -> 1/n
    delta: float = 0.9          # prob. de elegir padres de la vecindad
    n_r: int = 2                # maximo de reemplazos por hijo
    rho0: float = 0.5           # densidad de la poblacion inicial
    seed: int = 0


@dataclass
class Solucion:
    z: np.ndarray
    objetivos: tuple[float, float]


@dataclass
class MOEADResult:
    archivo: list[Solucion]
    evaluaciones: int
    historia_hv: list[float] = field(default_factory=list)


def pesos(N: int) -> np.ndarray:
    """N vectores (lambda_1, lambda_2) uniformes en el simplex de 2 objetivos."""
    j = np.arange(N)
    lam = np.stack([j / (N - 1), 1.0 - j / (N - 1)], axis=1)
    return np.maximum(lam, LAMBDA_MIN)


def vecindades(lam: np.ndarray, T: int) -> np.ndarray:
    """Indices de los T vectores de pesos mas cercanos a cada uno (incluido el propio)."""
    D = np.linalg.norm(lam[:, None, :] - lam[None, :, :], axis=2)
    return np.argsort(D, axis=1)[:, :T]


def tchebycheff(f: np.ndarray, lam: np.ndarray, z_star: np.ndarray) -> float:
    return float(np.max(lam * np.abs(f - z_star)))


def domina(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def actualizar_archivo(archivo: list[Solucion], nueva: Solucion) -> list[Solucion]:
    """Agrega ``nueva`` si no es dominada, y quita las que ella domina."""
    if any(domina(s.objetivos, nueva.objetivos) or s.objetivos == nueva.objetivos for s in archivo):
        return archivo
    return [s for s in archivo if not domina(nueva.objetivos, s.objetivos)] + [nueva]


def hipervolumen_2d(objetivos: list[tuple[float, float]], ref: tuple[float, float] = (1.0, 1.0)) -> float:
    """Area dominada por el conjunto de puntos (minimizacion) respecto de ``ref``."""
    pts = sorted({p for p in objetivos if p[0] < ref[0] and p[1] < ref[1]})
    nd, mejor_f2 = [], float("inf")
    for f1, f2 in pts:
        if f2 < mejor_f2:
            nd.append((f1, f2))
            mejor_f2 = f2
    area, f2_prev = 0.0, ref[1]
    for f1, f2 in nd:
        area += (ref[0] - f1) * (f2_prev - f2)
        f2_prev = f2
    return float(area)


class MOEADOptimizer:
    """``evaluator(z) -> (f1, f2)``, ambos a minimizar."""

    def __init__(self, spec: topo.TopologySpec, evaluator: Callable[[np.ndarray], tuple[float, float]],
                 config: MOEADConfig, evaluador_lote: Callable[[list[np.ndarray]], list[tuple[float, float]]] | None = None):
        self.spec = spec
        self.evaluator = evaluator
        # Evaluacion en lote (p. ej. en paralelo). Si es None se evalua una a una con ``evaluator``.
        self.evaluador_lote = evaluador_lote
        self.cfg = config
        self.rng = np.random.default_rng(config.seed)
        self.p_m = config.p_m if config.p_m is not None else 1.0 / spec.n_emax
        self.lam = pesos(config.N)
        self.B = vecindades(self.lam, config.T)
        self.evaluaciones = 0

    def _factible(self, z: np.ndarray) -> np.ndarray:
        arch = topo.decode(self.spec, z)
        ok, _ = topo.is_feasible(arch)
        if ok:
            return z
        return topo.encode(topo.repair(arch, self.rng))

    def _decodificar(self, x: np.ndarray) -> np.ndarray:
        return self._factible((x >= 0.5).astype(np.int8))

    def _evaluar_lote(self, zs: list[np.ndarray]) -> list[tuple[float, float]]:
        self.evaluaciones += len(zs)
        if self.evaluador_lote is not None:
            out = self.evaluador_lote(zs)
        else:
            out = [self.evaluator(z) for z in zs]
        return [(float(f1), float(f2)) for f1, f2 in out]

    def _inicial(self) -> tuple[np.ndarray, np.ndarray, list[tuple[float, float]]]:
        n = self.spec.n_emax
        X, Z = [], []
        for _ in range(self.cfg.N):
            z = topo.random_feasible_z(self.spec, self.rng, rho0=self.cfg.rho0)
            x = np.where(z == 1, self.rng.uniform(0.5, 1.0, n), self.rng.uniform(0.0, 0.5, n))
            X.append(x)
            Z.append(z)
        F = self._evaluar_lote(Z)
        return np.array(X), np.array(Z), F

    def _hijo(self, j: int, X: np.ndarray) -> np.ndarray:
        cfg, n = self.cfg, self.spec.n_emax
        if self.rng.random() < cfg.delta:
            pool = self.B[j]
        else:
            pool = np.arange(cfg.N)
        r1, r2, r3 = self.rng.choice(pool, size=3, replace=len(pool) < 3)
        v = X[r1] + cfg.F * (X[r2] - X[r3])
        cruza = self.rng.random(n) < cfg.CR
        y = np.where(cruza, v, X[j])
        y = np.clip(y, 0.0, 1.0)
        return self._mutar(y)

    def _mutar(self, y: np.ndarray) -> np.ndarray:
        eta = self.cfg.eta_m
        y = y.copy()
        for i in np.where(self.rng.random(len(y)) < self.p_m)[0]:
            u = self.rng.random()
            if u < 0.5:
                d = (2 * u) ** (1 / (eta + 1)) - 1
                y[i] = y[i] + d * y[i]
            else:
                d = 1 - (2 * (1 - u)) ** (1 / (eta + 1))
                y[i] = y[i] + d * (1 - y[i])
        return np.clip(y, 0.0, 1.0)

    def ejecutar(self, al_terminar_generacion: Callable[[dict], None] | None = None,
                 estado: dict | None = None) -> MOEADResult:
        """Corre MOEA/D. ``al_terminar_generacion(estado)`` recibe, tras cada generacion, el estado completo
        (suficiente para reanudar). ``estado`` (salida previa de ese callback) reanuda una corrida interrumpida."""
        cfg = self.cfg
        if estado is None:
            X, Z, F = self._inicial()
            z_star = np.min(np.array(F), axis=0)
            archivo: list[Solucion] = []
            for z, f in zip(Z, F):
                archivo = actualizar_archivo(archivo, Solucion(z=z.copy(), objetivos=f))
            historia: list[float] = []
            gen_inicial = 0
        else:
            X, Z, F = estado["X"], estado["Z"], [tuple(f) for f in estado["F"]]
            z_star = estado["z_star"]
            archivo = [Solucion(z=np.array(s.z), objetivos=tuple(s.objetivos)) for s in estado["archivo"]]
            historia = list(estado["historia_hv"])
            gen_inicial = estado["generacion"]
            self.evaluaciones = estado["evaluaciones"]
            self.rng.bit_generator.state = estado["rng_state"]

        for gen in range(gen_inicial, cfg.generations):
            # Generacion sincronica: todos los hijos salen de la poblacion actual y se evaluan juntos.
            hijos = [self._hijo(j, X) for j in range(cfg.N)]
            zs = [self._decodificar(y) for y in hijos]
            fs = self._evaluar_lote(zs)
            for j in range(cfg.N):
                y, z_y, f_y = hijos[j], zs[j], fs[j]
                z_star = np.minimum(z_star, f_y)
                archivo = actualizar_archivo(archivo, Solucion(z=z_y.copy(), objetivos=f_y))

                reemplazos = 0
                for k in self.rng.permutation(self.B[j]):
                    if reemplazos >= cfg.n_r:
                        break
                    fv = np.array(f_y)
                    if tchebycheff(fv, self.lam[k], z_star) <= tchebycheff(np.array(F[k]), self.lam[k], z_star):
                        X[k] = y
                        Z[k] = z_y
                        F[k] = f_y
                        reemplazos += 1
            historia.append(hipervolumen_2d([s.objetivos for s in archivo]))
            if al_terminar_generacion is not None:
                al_terminar_generacion({
                    "generacion": gen + 1, "X": X, "Z": Z, "F": F, "z_star": z_star, "archivo": archivo,
                    "historia_hv": historia, "evaluaciones": self.evaluaciones,
                    "rng_state": self.rng.bit_generator.state,
                })

        return MOEADResult(archivo=sorted(archivo, key=lambda s: s.objetivos[1]),
                           evaluaciones=self.evaluaciones, historia_hv=historia)


def busqueda_aleatoria(spec: topo.TopologySpec, evaluator: Callable[[np.ndarray], tuple[float, float]],
                       n_evaluaciones: int, rho0: float = 0.5, seed: int = 0) -> MOEADResult:
    """Control: muestrea arquitecturas factibles y devuelve el mismo tipo de archivo no dominado."""
    rng = np.random.default_rng(seed)
    archivo: list[Solucion] = []
    for _ in range(n_evaluaciones):
        z = topo.random_feasible_z(spec, rng, rho0=rho0)
        archivo = actualizar_archivo(archivo, Solucion(z=z.copy(), objetivos=tuple(map(float, evaluator(z)))))
    return MOEADResult(archivo=sorted(archivo, key=lambda s: s.objetivos[1]), evaluaciones=n_evaluaciones)
