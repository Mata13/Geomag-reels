"""Simula un protón atrapado en el dipolo y guarda trayectoria + referencias en .npz.

Uso: uv run python scripts/simulate_trapped_proton.py configs/proton_10MeV_L4.toml
"""

import math
import sys
import time

import numpy as np

from geomag import analytic, measure
from geomag.constants import PARTICLES
from geomag.io import load_config, save_run
from geomag.trapped import simulate_trapped_particle


def main(config_path):
    config = load_config(config_path)
    particle, field, integration = config["particle"], config["field"], config["integration"]
    boundaries = config["boundaries"]

    # 1. Parámetros de la config.
    B0_T = 1e-9 * math.sqrt(field["g10_nT"] ** 2 + field["g11_nT"] ** 2 + field["h11_nT"] ** 2)
    R_E, L = field["earth_radius_m"], field["L"]

    # 2. Simulación.
    started = time.perf_counter()
    run = simulate_trapped_particle(
        particle["species"], particle["energy_MeV"], particle["equatorial_pitch_deg"],
        B0_T, R_E, L,
        integration["steps_per_mirror_gyroperiod"], integration["t_end_s"], integration["save_every_steps"],
        1e3 * boundaries["atmosphere_altitude_km"], boundaries["escape_radius_RE"] * R_E,
    )
    print(f"dt = {run.dt_s * 1e3:.3f} ms, {time.perf_counter() - started:.1f} s de cómputo")

    # 3. Referencias de centro de guía y mediciones, para los rótulos del render.
    #    A 10 MeV el radio de giro es ~0.16 R_E, así que lo medido se aparta unos % del centro de guía.
    charge_C, mass_kg = PARTICLES[particle["species"]]
    pitch = math.radians(particle["equatorial_pitch_deg"])
    B_eq = analytic.dipole_equatorial_B_T(B0_T, L)
    t, x = run.t_s, run.x_m
    foot_latitude = math.acos(math.sqrt(1.0 / L))
    latitudes = np.linspace(-foot_latitude, foot_latitude, 400)

    save_run(
        config["output"]["path"],
        t_s=t, x_m=x, u_m_per_s=run.u_m_per_s,
        field_line_rz_RE=np.array([analytic.dipole_field_line_rz(L, lat) for lat in latitudes]),
        earth_radius_m=R_E, L=L, energy_MeV=particle["energy_MeV"],
        equatorial_pitch_deg=particle["equatorial_pitch_deg"],
        gyroperiod_eq_s=analytic.gyroperiod_s(run.gamma, mass_kg, charge_C, B_eq),
        bounce_period_s=analytic.bounce_period_s(L, R_E, run.speed_m_per_s, pitch),
        drift_period_s=analytic.drift_period_s(L, R_E, B0_T, run.gamma, mass_kg, charge_C,
                                               run.speed_m_per_s, pitch),
        mirror_latitude_deg=math.degrees(analytic.mirror_latitude_rad(pitch)),
        measured_bounce_period_s=measure.bounce_period_s(t, x),
        measured_drift_period_s=2.0 * math.pi / abs(measure.drift_angular_velocity_rad_per_s(t, x)),
        measured_max_latitude_deg=measure.max_latitude_deg(x),
    )
    print(f"guardado en {config['output']['path']}")


if __name__ == "__main__":
    main(sys.argv[1])
