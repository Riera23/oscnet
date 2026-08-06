"""Two coupled Kuramoto oscillators: synchronization vs. drift around the
analytical threshold K_c = |omega1 - omega2| (see
tests/test_two_oscillator_sync_threshold.py for the full derivation under
this library's 1/N-normalized model).

Run: python examples/two_oscillators.py
"""

import numpy as np
import matplotlib.pyplot as plt

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.order_parameter import order_parameter


def run(K, omega1, omega2, t_span=(0, 40)):
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork.all_to_all(2, K=K, omega=np.array([omega1, omega2]), model=model)
    x0 = np.array([0.0, 0.7])
    res = net.solve(x0, t_span, method="scipy", scipy_method="RK45", rtol=1e-10, atol=1e-12)
    return res


def main():
    omega1, omega2 = 1.2, 0.8
    K_c = abs(omega1 - omega2)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, K, label in [
        (axes[0], 1.5 * K_c, f"K = 1.5 Kc = {1.5*K_c:.2f} (sincroniza)"),
        (axes[1], 0.5 * K_c, f"K = 0.5 Kc = {0.5*K_c:.2f} (deriva)"),
    ]:
        res = run(K, omega1, omega2)
        phi = res.x[0] - res.x[1]
        ax.plot(res.t, np.angle(np.exp(1j * phi)))
        ax.set_title(label)
        ax.set_xlabel("t")
        ax.set_ylabel("theta1 - theta2 (wrapped)")

    fig.suptitle(f"Kc = |omega1-omega2| = {K_c:.3f}")
    fig.tight_layout()
    fig.savefig("examples/two_oscillators.png", dpi=120)
    print("Saved examples/two_oscillators.png")


if __name__ == "__main__":
    main()
