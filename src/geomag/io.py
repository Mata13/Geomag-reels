"""Lectura de configs TOML y escritura/lectura de corridas .npz.

Las configs no tienen valores por defecto: se accede con config["seccion"]["clave"],
así que una clave faltante detiene la corrida con KeyError.
"""

import tomllib
from pathlib import Path

import numpy as np


def load_config(path):
    with open(path, "rb") as file:
        return tomllib.load(file)


def save_run(path, **arrays):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def load_run(path):
    with np.load(path) as data:
        return {key: data[key] for key in data.files}
