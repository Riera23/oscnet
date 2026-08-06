"""3- and 4-oscillator networks under different topologies (ring,
all-to-all, arbitrary networkx graph), illustrating how OscillatorNetwork
is parameterized uniformly by N regardless of topology.

Run: python examples/small_networks.py
"""

import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.order_parameter import order_parameter


def demo(net, x0, t_span, label):
    res = net.solve(x0, t_span, method="scipy", rtol=1e-9, atol=1e-11)
    theta = res.unpack()["theta"]
    r, _ = order_parameter(theta)
    return res.t, r, label


def main():
    model = KuramotoModel(alpha=0.0)
    rng = np.random.default_rng(0)

    configs = []

    # 3 oscillators, all-to-all.
    N = 3
    net = OscillatorNetwork.all_to_all(N, K=3.0, omega=rng.normal(scale=0.3, size=N), model=model)
    configs.append((net, rng.uniform(-np.pi, np.pi, N), "N=3 all-to-all"))

    # 4 oscillators, ring (nearest-neighbor).
    N = 4
    net = OscillatorNetwork.ring(N, k_neighbors=1, K=3.0, omega=rng.normal(scale=0.3, size=N), model=model)
    configs.append((net, rng.uniform(-np.pi, np.pi, N), "N=4 ring"))

    # 4 oscillators, arbitrary networkx graph (star topology).
    N = 4
    star = nx.star_graph(N - 1)
    for u, v in star.edges():
        star[u][v]["weight"] = 3.0
    net = OscillatorNetwork.from_networkx(star, omega=rng.normal(scale=0.3, size=N), model=model)
    configs.append((net, rng.uniform(-np.pi, np.pi, N), "N=4 star (networkx)"))

    fig, axes = plt.subplots(1, len(configs), figsize=(4 * len(configs), 3.5))
    for ax, (net, x0, label) in zip(axes, configs):
        t, r, lbl = demo(net, x0, (0, 30), label)
        ax.plot(t, r)
        ax.set_title(lbl)
        ax.set_xlabel("t")
        ax.set_ylabel("r(t)")
        ax.set_ylim(0, 1.05)

    fig.tight_layout()
    fig.savefig("examples/small_networks.png", dpi=120)
    print("Saved examples/small_networks.png")


if __name__ == "__main__":
    main()
