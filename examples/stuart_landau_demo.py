"""Stuart-Landau network: amplitude death vs. limit-cycle synchronization,
as the diffusive coupling mu is varied. Amplitude death occurs when the
coupling drives all amplitudes r_i -> 0 (the origin, an otherwise unstable
fixed point for lam > 0, is stabilized by strong enough diffusive coupling)
-- see the project's docs/ for the reduction to Kuramoto in the lam -> inf
limit and the general Stuart-Landau background.

Run: python examples/stuart_landau_demo.py
"""

import numpy as np
import matplotlib.pyplot as plt

from oscnet import OscillatorNetwork, StuartLandauModel


# Parameters chosen numerically (see report/tests) to land on either side of
# the Aronson-Ermentrout-Kopell amplitude-death boundary for 2 diffusively
# coupled Stuart-Landau oscillators: death requires *both* large enough
# frequency detuning domega AND strong enough coupling mu relative to it
# (identical oscillators, domega=0, do NOT die under this real coupling --
# they just fully synchronize at r=sqrt(lam)).
LAM = 1.0
DOMEGA = 3.0  # omega = (+domega/2, -domega/2)


def run(mu, lam=LAM, domega=DOMEGA, t_span=(0, 60)):
    model = StuartLandauModel(lam=lam, mu=mu)
    omega = np.array([domega / 2, -domega / 2])
    net = OscillatorNetwork.all_to_all(2, K=1.0, omega=omega, model=model)
    x0 = np.array([1.0, 0.0, 0.3, -0.2])
    res = net.solve(x0, t_span, method="scipy", rtol=1e-9, atol=1e-11)
    r = res.unpack()["r"]
    return res.t, r


def main():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    t, r = run(mu=0.5)  # weak coupling: limit-cycle oscillation persists
    for ri in r:
        axes[0].plot(t, ri)
    axes[0].set_title(f"mu=0.5, domega={DOMEGA} (acoplamiento débil: oscilación persiste)")
    axes[0].set_xlabel("t")
    axes[0].set_ylabel("r_i(t) = |z_i(t)|")
    axes[0].set_ylim(0, 1.1)

    t, r = run(mu=3.0)  # strong coupling + detuning: amplitude death
    for ri in r:
        axes[1].plot(t, ri)
    axes[1].set_title(f"mu=3.0, domega={DOMEGA} (acoplamiento fuerte: amplitude death)")
    axes[1].set_xlabel("t")
    axes[1].set_ylabel("r_i(t) = |z_i(t)|")
    axes[1].set_ylim(0, 1.1)

    fig.tight_layout()
    fig.savefig("examples/stuart_landau_demo.png", dpi=120)
    print("Saved examples/stuart_landau_demo.png")


if __name__ == "__main__":
    main()
