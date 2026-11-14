"""Configuraciones de los experimentos a reportar (ver docs/protocolo_experimental.md, seccion 7).

Cada experimento es una lista de configuraciones; cada una se ejecuta con las semillas
indicadas (por defecto 0 a 19). Los campos son los del worker.py.
"""
import itertools

BASE_BINARIO = {"dataset": "booleana", "K": 1, "n_h": 1, "n_in": 2, "eta": "3.0", "beta": 0.1,
                "balanceado": False, "paso": "adaptivo", "epocas": 300, "io": True, "T": 60.0}

BASE_MNIST = {"dataset": "mnist", "n_clase": 300, "n_in": 100, "n_h": 100, "eta": "k2", "beta": 0.1,
              "balanceado": True, "paso": "adaptivo", "epocas": 300, "io": True, "T": 60.0}


def _c(nombre, base, **kw):
    d = dict(base)
    d.update(kw)
    d["nombre"] = nombre
    return d


TABLAS_BOOLEANAS = ["".join(b) for b in itertools.product("01", repeat=4)]

EXPERIMENTOS = {
    # Problemas de juguete
    "E01_xor": [_c("xor", BASE_BINARIO, tabla="0110", eta="0.6", beta=0.35, paso=0.15, T=12.0,
                   T_nudge=6.0, escala_init=0.9, ruido=0.12, n_por_patron=20, test=0.25, epocas=250)],
    "E02_booleanas": [_c(f"tabla_{t}", BASE_BINARIO, tabla=t, eta="0.6", beta=0.35, paso=0.15,
                         T=12.0, T_nudge=6.0, escala_init=0.9, epocas=250, ruido=0.12, n_por_patron=20, test=0.25)
                 for t in TABLAS_BOOLEANAS],
    "E03_iris": [_c("iris", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4, paso=0.2,
                    T=10.0, T_nudge=5.0, escala_init=0.7, epocas=180, n_clase=None, io=True, balanceado=False, test=38/150)],
    # Protocolo Iris (docs/protocolo_iris.md): arranque hardware, paso adaptativo, particion por semilla
    "E03_iris_protocolo": [_c("iris_proto", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4,
                              paso="adaptivo", T=30.0, T_nudge=15.0, escala_init=0.7, epocas=200, n_clase=None,
                              io=True, balanceado=False, test=38/150, particion="semilla", arranque="hardware")],
    # Misma configuracion con tiempos T 60 / 30 (enmienda 1 de docs/protocolo_iris.md)
    "E03_iris_protocolo_T60": [_c("iris_proto60", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4,
                                  paso="adaptivo", T=60.0, T_nudge=30.0, escala_init=0.7, epocas=200, n_clase=None,
                                  io=True, balanceado=False, test=38/150, particion="semilla", arranque="hardware")],
    # Extremos del frente MOEA/D final (docs/protocolo_moead_iris.md): protocolo de Iris completo, 200 epocas, 20 semillas
    "E07_moead_extremo_7": [_c("extremo_7", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4,
                               paso="adaptivo", T=60.0, T_nudge=30.0, escala_init=0.7, epocas=200, n_clase=None,
                               io=True, balanceado=False, test=38/150, particion="semilla", arranque="hardware",
                               z=[0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1])],
    "E07_moead_extremo_10": [_c("extremo_10", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4,
                                paso="adaptivo", T=60.0, T_nudge=30.0, escala_init=0.7, epocas=200, n_clase=None,
                                io=True, balanceado=False, test=38/150, particion="semilla", arranque="hardware",
                                z=[0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 1, 1, 1, 0, 0])],
    # Misma configuracion con tiempos T 60 / 30 (enmienda 1 de docs/protocolo_iris.md)
    "E03_iris_protocolo_T60": [_c("iris_proto60", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5", beta=0.4,
                                  paso="adaptivo", T=60.0, T_nudge=30.0, escala_init=0.7, epocas=200, n_clase=None,
                                  io=True, balanceado=False, test=38/150, particion="semilla", arranque="hardware")],
    # Extremos del frente MOEA/D (docs/protocolo_moead_iris.md): protocolo de Iris completo, 200 epocas, 20 semillas
    # MNIST-5 con entradas espaciales (docs/protocolo_espacial_mnist5.md): 169 ventanas 4x4, 36 ocultas, sin I-O
    "E06_espacial_local": [_c("espacial_local", BASE_MNIST, dataset="mnist_espacial", K=5, n_in=169, n_h=36, n_clase=300,
                              eta="k2", beta=0.1, balanceado=True, paso="adaptivo", T=60.0, T_nudge=30.0, epocas=200,
                              io=False, test=0.2, particion="semilla", arranque="hardware", conexion="espacial",
                              espacial={"tamanos": [13, 6], "ventanas": [3], "pasos": [2]})],
    "E06_espacial_2capas": [_c("espacial_2capas", BASE_MNIST, dataset="mnist_espacial", K=5, n_in=169, n_h=52, n_clase=300,
                               eta="k2", beta=0.1, balanceado=True, paso="adaptivo", T=60.0, T_nudge=30.0, epocas=200,
                               io=False, test=0.2, particion="semilla", arranque="hardware", conexion="espacial",
                               espacial={"tamanos": [13, 6, 4], "ventanas": [3, 3], "pasos": [2, 1]})],
    "E06_espacial_denso": [_c("espacial_denso", BASE_MNIST, dataset="mnist_espacial", K=5, n_in=169, n_h=36, n_clase=300,
                              eta="k2", beta=0.1, balanceado=True, paso="adaptivo", T=60.0, T_nudge=30.0, epocas=200,
                              io=False, test=0.2, particion="semilla", arranque="hardware")],
    # MNIST con la mezcla elegida: arquitectura 30/20/K del libro; eta, beta, balanceo y paso de BASE_MNIST;
    # arranque hardware, particion por semilla y tiempos del protocolo de Iris (T 60 / 30)
    "E04_mnist5_protocolo": [_c("mnist5_proto", BASE_MNIST, K=5, n_in=30, n_h=20, n_clase=300, eta="k2", beta=0.1,
                                balanceado=True, paso="adaptivo", T=60.0, T_nudge=30.0, epocas=200, io=True,
                                test=0.2, particion="semilla", arranque="hardware")],
    "E05_mnist10_protocolo": [_c("mnist10_proto", BASE_MNIST, K=10, n_in=30, n_h=20, n_clase=300, eta="k2", beta=0.1,
                                 balanceado=True, paso="adaptivo", T=60.0, T_nudge=30.0, epocas=200, io=True,
                                 test=0.2, particion="semilla", arranque="hardware")],
    # MNIST-10 con la arquitectura espacial 13x13 de E06_espacial_local (comparacion con la red plana)
    "E07_espacial_mnist10": [_c("espacial_mnist10", BASE_MNIST, dataset="mnist_espacial", K=10, n_in=169, n_h=36,
                                n_clase=300, eta="k2", beta=0.1, balanceado=True, paso="adaptivo", T=60.0,
                                T_nudge=30.0, epocas=200, io=False, test=0.2, particion="semilla",
                                arranque="hardware", conexion="espacial",
                                espacial={"tamanos": [13, 6], "ventanas": [3], "pasos": [2]})],
    # Iris de referencia con normalizacion min-max calculada solo con la particion de entrenamiento
    "E03_iris_norm_entrenamiento": [_c("iris_normtr", BASE_MNIST, dataset="iris", K=3, n_in=4, n_h=1, eta="1.5",
                                       beta=0.4, paso="adaptivo", T=60.0, T_nudge=30.0, escala_init=0.7, epocas=200,
                                       n_clase=None, io=True, balanceado=False, test=38/150, particion="semilla",
                                       arranque="hardware", normalizacion="entrenamiento")],
    # MNIST (solo MNIST-5 y MNIST-10 se reportan)
    "E04_mnist5": [_c("mnist5", BASE_MNIST, K=5)],
    "E05_mnist10": [_c("mnist10", BASE_MNIST, K=10)],
}

# Experimentos definidos pero aun sin script ejecutable (faltan datos o implementacion):
# frontera densidad-exactitud, robustez a dispersion de frecuencias, GA por capas, NSGA-II,
# simulacion RLC (XOR, Iris, MNIST-5) y montaje fisico (XOR, AND, OR, comparacion sim-fisico).

SEMILLAS_POR_DEFECTO = list(range(20))
