"""Boris relativista en campos uniformes contra soluciones analíticas.

Caso de referencia: protón de 10 MeV en B = 464 nT, el campo ecuatorial en L = 4
(|B0| ≈ 29.7 μT de IGRF-14 dividido entre L³ = 64). El giro analítico es ≈ 0.143 s.
"""

import math

import numpy as np
import pytest

from geomag import analytic, units
from geomag.constants import PARTICLES
from geomag.fields import make_uniform_field
from geomag.pusher import CROSSED_OUTER_BOUNDARY, HIT_INNER_BOUNDARY, RAN_TO_END, half_step_back, integrate

CHARGE_C, MASS_kg = PARTICLES["proton"]
Q_OVER_M = CHARGE_C / MASS_kg
ENERGY_MeV = 10.0
B_T = 464e-9
PITCH_ANGLE_deg = 30.0
STEPS_PER_GYRO = 200
N_GYROS = 20

GAMMA = units.gamma_from_kinetic_energy(ENERGY_MeV, MASS_kg)
SPEED = units.speed_from_gamma(GAMMA)
V_PERP = SPEED * math.sin(math.radians(PITCH_ANGLE_deg))
V_PAR = SPEED * math.cos(math.radians(PITCH_ANGLE_deg))
T_GYRO_s = analytic.gyroperiod_s(GAMMA, MASS_kg, CHARGE_C, B_T)
R_LARMOR_m = analytic.larmor_radius_m(GAMMA, MASS_kg, CHARGE_C, B_T, V_PERP)
DT_s = T_GYRO_s / STEPS_PER_GYRO
OMEGA_DT = 2.0 * math.pi / STEPS_PER_GYRO
NO_BOUNDARIES = (0.0, math.inf)


def _fit_circle(x, y):
    """Ajuste algebraico (Kåsa): exacto si los puntos están sobre un círculo."""
    A = np.column_stack([2.0 * x, 2.0 * y, np.ones_like(x)])
    (a, b, c), *_ = np.linalg.lstsq(A, x**2 + y**2, rcond=None)
    return a, b, math.sqrt(c + a**2 + b**2)


@pytest.fixture(scope="module")
def gyration():
    field = make_uniform_field([0.0, 0.0, 0.0], [0.0, 0.0, B_T])
    x0 = np.zeros(3)
    u0 = GAMMA * np.array([V_PERP, 0.0, V_PAR])
    u_half = half_step_back(field, x0, u0, Q_OVER_M, DT_s)
    t, x, u, outcome = integrate(field, x0, u_half, Q_OVER_M, DT_s, STEPS_PER_GYRO * N_GYROS, 1, *NO_BOUNDARIES)
    assert outcome == RAN_TO_END
    return t, x, u


def test_reference_gyroperiod_matches_project_estimate():
    assert T_GYRO_s == pytest.approx(0.143, abs=0.001)


def test_kinetic_energy_conserved_in_pure_magnetic_field(gyration):
    _, _, u = gyration
    gamma = np.sqrt(1.0 + np.sum(u**2, axis=1) / units.C**2)
    relative_error = np.abs(gamma - GAMMA) / (GAMMA - 1.0)
    assert relative_error.max() < 1e-12


def test_parallel_velocity_is_constant(gyration):
    _, _, u = gyration
    relative_error = np.abs(u[:, 2] / GAMMA - V_PAR) / V_PAR
    assert relative_error.max() < 1e-12


def test_larmor_radius(gyration):
    _, x, _ = gyration
    _, _, radius = _fit_circle(x[:, 0], x[:, 1])
    # Boris pone los puntos sobre un círculo de radio r_L·sqrt(1 + (Ωdt/2)²).
    discrete_radius = R_LARMOR_m * math.sqrt(1.0 + (OMEGA_DT / 2.0) ** 2)
    assert radius == pytest.approx(discrete_radius, rel=1e-9)
    assert radius == pytest.approx(R_LARMOR_m, rel=1e-3)


def test_gyrofrequency_and_handedness(gyration):
    t, x, _ = gyration
    a, b, _ = _fit_circle(x[:, 0], x[:, 1])
    phase = np.unwrap(np.arctan2(x[:, 1] - b, x[:, 0] - a))
    angular_velocity = (phase[-1] - phase[0]) / (t[-1] - t[0])

    # Un protón gira en sentido horario visto desde +B.
    assert angular_velocity < 0.0
    # Boris gira un ángulo 2·atan(Ωdt/2) por paso.
    discrete_omega = 2.0 * math.atan(OMEGA_DT / 2.0) / DT_s
    analytic_omega = 2.0 * math.pi / T_GYRO_s
    assert abs(angular_velocity) == pytest.approx(discrete_omega, rel=1e-9)
    assert abs(angular_velocity) == pytest.approx(analytic_omega, rel=1e-3)


def test_pure_electric_field_gives_linear_momentum():
    E_V_per_m = 1e-3
    field = make_uniform_field([E_V_per_m, 0.0, 0.0], [0.0, 0.0, 0.0])
    n_steps = 1000
    u_half = half_step_back(field, np.zeros(3), np.zeros(3), Q_OVER_M, DT_s)
    t, _, u, _ = integrate(field, np.zeros(3), u_half, Q_OVER_M, DT_s, n_steps, 1, *NO_BOUNDARIES)

    # dp/dt = qE exacto, y u se guarda en t - dt/2: u = (q/m)·E·(t - dt/2).
    expected = Q_OVER_M * E_V_per_m * (t - 0.5 * DT_s)
    np.testing.assert_allclose(u[:, 0], expected, rtol=1e-12)


def test_force_free_particle_moves_at_exb_drift():
    drift_m_per_s = 1e5
    E_V_per_m = drift_m_per_s * B_T  # E en +y, B en +z  ->  E×B/B² en +x
    field = make_uniform_field([0.0, E_V_per_m, 0.0], [0.0, 0.0, B_T])
    gamma = 1.0 / math.sqrt(1.0 - (drift_m_per_s / units.C) ** 2)
    u0 = gamma * np.array([drift_m_per_s, 0.0, 0.0])

    u_half = half_step_back(field, np.zeros(3), u0, Q_OVER_M, DT_s)
    t, x, _, _ = integrate(field, np.zeros(3), u_half, Q_OVER_M, DT_s, 1000, 1, *NO_BOUNDARIES)

    # Boris relativista tiene un error conocido en E×B ∝ (v/c)² (Vay 2008); a 1e5 m/s es ~1e-7.
    np.testing.assert_allclose(x[:, 0], drift_m_per_s * t, rtol=1e-6)
    assert np.abs(x[:, 1]).max() < 1e-6 * drift_m_per_s * t[-1]


def test_stops_at_outer_boundary():
    """Partícula libre a velocidad constante: cruza r_max en el paso esperado y se guarda ese punto."""
    field = make_uniform_field([0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
    speed = 1e6
    u0 = np.array([speed, 0.0, 0.0])  # γ ≈ 1 + 5.6e-6: el error de posición es despreciable
    t, x, _, outcome = integrate(field, np.zeros(3), u0, Q_OVER_M, 1.0, 100, 7, 0.0, 10.5e6)

    assert outcome == CROSSED_OUTER_BOUNDARY
    assert t[-1] == 11.0  # primer paso con x > 10.5e6 m
    assert x[-1, 0] > 10.5e6 > x[-2, 0]


def test_stops_at_inner_boundary():
    field = make_uniform_field([0.0, 0.0, 0.0], [0.0, 0.0, 0.0])
    u0 = np.array([-1e6, 0.0, 0.0])
    t, x, _, outcome = integrate(field, np.array([10e6, 0.0, 0.0]), u0, Q_OVER_M, 1.0, 100, 7, 3.5e6, math.inf)

    assert outcome == HIT_INNER_BOUNDARY
    assert t[-1] == 7.0  # 10e6 − 7·1e6 = 3e6 < 3.5e6
