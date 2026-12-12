"""Batched EP relaxation in PyTorch (CPU or GPU), with the same update rule as ``general_ep``.

Fixed-step RK4 over the augmented network of ``general_ep.build_augmented_K``, in float64, with every
sample of the batch integrated in parallel. This is the relaxation used to train the networks of the
thesis; ``tests/test_torch_relaxation.py`` checks it against ``general_ep.relax`` and against
``scipy.integrate.solve_ivp``. Set the environment variable ``OSC_DEVICE=cuda`` to run on a GPU.

``cost`` selects the output cost of the nudged relaxations, ``"cosine"`` (``1 - cos d``, the default)
or ``"log"`` (``-ln(1 + eps + cos d)``); see ``oscnet.experiments.costs``.
"""
import os

import numpy as np
import torch

from oscnet.experiments import general_ep as gep
from oscnet.experiments.costs import DEFAULT_COST, DEFAULT_EPS, check_cost, cost_value, force_profile

DEVICE = os.environ.get("OSC_DEVICE", "cpu")
DTYPE = torch.float64


def _t(a):
    if isinstance(a, torch.Tensor):
        return a.to(device=DEVICE, dtype=DTYPE)
    return torch.as_tensor(np.asarray(a), dtype=DTYPE, device=DEVICE)


def relax_nudge_t(X, P, n_out, theta_h0, theta_o0, Yobj, Wm, beta, T, paso, cost=DEFAULT_COST, eps=DEFAULT_EPS):
    check_cost(cost, eps)
    n_h = theta_h0.shape[1]
    B = X.shape[0]
    K_np, layout = gep.build_augmented_K(P, X.shape[1], n_h, n_out, beta=0.0)
    _, _, h0, _, _, _ = layout
    K = _t(K_np)
    Xt = _t(X)
    Yt = _t(Yobj)
    Wt = _t(Wm)
    n = int(round(T / paso))
    h = T / n
    zero = torch.zeros((B, 1), dtype=DTYPE, device=DEVICE)

    def f(x):
        th_all = torch.cat([zero, Xt, x], dim=1)
        s, c = torch.sin(th_all), torch.cos(th_all)
        A = s @ K.T
        Bc = c @ K.T
        dx = c[:, h0:] * A[:, h0:] - s[:, h0:] * Bc[:, h0:]
        force = -beta * Wt * force_profile(x[:, n_h:] - Yt, cost, eps)
        return torch.cat([dx[:, :n_h], dx[:, n_h:] + force], dim=1)

    x = torch.cat([_t(theta_h0), _t(theta_o0)], dim=1)
    for _ in range(n):
        k1 = f(x)
        k2 = f(x + 0.5 * h * k1)
        k3 = f(x + 0.5 * h * k2)
        k4 = f(x + h * k3)
        x = x + (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return x[:, :n_h], x[:, n_h:]


def libre_t(X, P, n_h, n_out, T, paso, inicio=None):
    B = len(X)
    if inicio is None:
        th0 = np.full((B, n_h), 0.1)
        to0 = np.full((B, n_out), -0.1)
    else:
        th0, to0 = inicio(X, P)
    zeros = np.zeros((B, n_out))
    return relax_nudge_t(X, P, n_out, th0, to0, zeros, zeros, 0.0, T, paso)


def epoca_t(X, y, P, n_h, n_out, T, eta, beta, paso, Wm, masks=None, use_io=True, Yobj=None, decode_fn=None, T_nudge=None, update_hh=True, update_oo=True, inicio=None,
            cost=DEFAULT_COST, eps=DEFAULT_EPS):
    masks = masks or {}
    T_n = T if T_nudge is None else T_nudge
    Y = gep.target_phase(y, n_out) if Yobj is None else Yobj
    th0, to0 = libre_t(X, P, n_h, n_out, T, paso, inicio=inicio)
    thp, top = relax_nudge_t(X, P, n_out, th0, to0, Y, Wm, beta, T_n, paso, cost, eps)
    thm, tom = relax_nudge_t(X, P, n_out, th0, to0, Y, Wm, -beta, T_n, paso, cost, eps)
    to0n = to0.cpu().numpy()
    thp_n, top_n = thp.cpu().numpy(), top.cpu().numpy()
    thm_n, tom_n = thm.cpu().numpy(), tom.cpu().numpy()
    gep.ep_update(X, thp_n, top_n, thm_n, tom_n, P, eta, beta, update_io=use_io, update_hh=update_hh, update_oo=update_oo, **masks)
    valor = cost_value(to0n, Y, cost=cost, eps=eps)
    decodificar = decode_fn or gep.decode
    acc = float((decodificar(to0n) == y).mean())
    return valor, acc
