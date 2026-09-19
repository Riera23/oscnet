"""Serialization of trained EP parameters (``general_ep.init_params`` /
``train_epoch`` output), needed to separate "entrenamiento externo" (done
once, digitally) from "carga en el sustrato fisico" (A6.2 Sec. 3) as two
independent steps/scripts. No such utility existed before this activity
(parameters were only ever kept in-memory in notebooks)."""

from __future__ import annotations

import numpy as np


def save_params(P: dict, path: str) -> None:
    np.savez(path, **{k: np.asarray(v) for k, v in P.items()})


def load_params(path: str) -> dict:
    data = np.load(path)
    return {k: data[k] for k in data.files}
