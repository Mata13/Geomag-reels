"""Simula tres protones de distinta energía lanzados desde el mismo punto y guarda sus destinos.

Uso: uv run python scripts/simulate_three_protons.py configs/three_protons_L4.toml
Cada protón se guarda con prefijo p0_, p1_, ... porque sus trayectorias tienen largos distintos.
"""

import math
import sys
import time

import numpy as np

from geomag import analytic
from geomag.io import load_config, save_run
from geomag.trapped import simulate_trapped_particle


def main(config_path):
    config = load_config(config_path)
    launch, field, integration = config["launch"], config["field"], config["integration"]
    boundaries = config["boundaries"]

    # 1. Parámetros de la config.
    B0_T = 1e-9 * math.sqrt(field["g10_nT"] ** 2 + field["g11_nT"] ** 2 + field["h11_nT"] ** 2)
    R_E, L = field["earth_radius_m"], field["L"]

    # 2. Simulación de cada protón.
    arrays = {}
    for i, proton in enumerate(config["protons"]):
        started = time.perf_counter()
        run = simulate_trapped_particle(
            launch["species"], proton["energy_MeV"], launch["equatorial_pitch_deg"],
            B0_T, R_E, L,
            integration["steps_per_mirror_gyroperiod"], integration["t_end_s"], integration["save_every_steps"],
            1e3 * boundaries["atmosphere_altitude_km"], boundaries["escape_radius_RE"] * R_E,
        )
        print(f"{proton['energy_MeV']:g} MeV: desenlace {run.outcome} a t = {run.t_s[-1]:.3f} s "
              f"({time.perf_counter() - started:.1f} s de cómputo)")
        arrays |= {f"p{i}_t_s": run.t_s, f"p{i}_x_m": run.x_m, f"p{i}_energy_MeV": proton["energy_MeV"],
                   f"p{i}_outcome": run.outcome}

    # 3. Referencias para el render.
    foot_latitude = math.acos(math.sqrt(1.0 / L))
    latitudes = np.linspace(-foot_latitude, foot_latitude, 400)
    save_run(
        config["output"]["path"], **arrays,
        n_protons=len(config["protons"]),
        field_line_rz_RE=np.array([analytic.dipole_field_line_rz(L, lat) for lat in latitudes]),
        earth_radius_m=R_E, L=L, equatorial_pitch_deg=launch["equatorial_pitch_deg"],
    )
    print(f"guardado en {config['output']['path']}")


if __name__ == "__main__":
    main(sys.argv[1])
