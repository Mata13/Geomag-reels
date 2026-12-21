"""Corrida de un protón lanzado desde el ecuador del dipolo. La usan los scripts y los tests.

Se detiene si entra a la atmósfera (r < R_E + altitud) o escapa (r > radio de escape).
"""

import math
from dataclasses import dataclass

import numpy as np

from geomag import analytic, units
from geomag.constants import PARTICLES
from geomag.fields import make_dipole_field
from geomag.pusher import half_step_back, integrate


@dataclass(frozen=True)
class TrappedRun:
    t_s: np.ndarray
    x_m: np.ndarray
    u_m_per_s: np.ndarray
    gamma: float
    speed_m_per_s: float
    dt_s: float
    outcome: int  # RAN_TO_END, HIT_INNER_BOUNDARY o CROSSED_OUTER_BOUNDARY (geomag.pusher)


def simulate_trapped_particle(species, energy_MeV, equatorial_pitch_deg, B0_T, earth_radius_m, L,
                              steps_per_mirror_gyroperiod, t_end_s, save_every_steps,
                              atmosphere_altitude_m, escape_radius_m):
    charge_C, mass_kg = PARTICLES[species]
    pitch = math.radians(equatorial_pitch_deg)
    gamma = units.gamma_from_kinetic_energy(energy_MeV, mass_kg)
    speed = units.speed_from_gamma(gamma)

    # El paso resuelve el giro más rápido, que ocurre en el punto espejo (B_m = B_eq / sin²α).
    B_eq = analytic.dipole_equatorial_B_T(B0_T, L)
    B_mirror = B_eq / math.sin(pitch) ** 2
    dt = analytic.gyroperiod_s(gamma, mass_kg, charge_C, B_mirror) / steps_per_mirror_gyroperiod
    n_steps = round(t_end_s / dt)

    # Centro de giro en (L·R_E, 0, 0). Con B en +z y v⊥ en +y, un protón gira
    # alrededor de un centro en +x, así que la partícula arranca r_L hacia adentro.
    v_perp, v_par = speed * math.sin(pitch), speed * math.cos(pitch)
    r_larmor = analytic.larmor_radius_m(gamma, mass_kg, charge_C, B_eq, v_perp)
    x0 = np.array([L * earth_radius_m - r_larmor, 0.0, 0.0])
    u0 = gamma * np.array([0.0, v_perp, v_par])

    field = make_dipole_field(B0_T, earth_radius_m)
    q_over_m = charge_C / mass_kg
    u_half = half_step_back(field, x0, u0, q_over_m, dt)
    t, x, u, outcome = integrate(field, x0, u_half, q_over_m, dt, n_steps, save_every_steps,
                                 earth_radius_m + atmosphere_altitude_m, escape_radius_m)
    return TrappedRun(t, x, u, gamma, speed, dt, outcome)
