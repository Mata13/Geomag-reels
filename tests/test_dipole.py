"""Dipolo terrestre y protón atrapado contra la teoría de centro de guía.

La teoría de centro de guía vale si el radio de giro es mucho menor que la escala del campo.
Por eso la precisión se prueba a 0.1 MeV (r_L ≈ 0.016 R_E en L = 4) y a 10 MeV
(r_L ≈ 0.16 R_E) solo lo que no depende de esa aproximación: energía y sentido de deriva.
"""

import math

import numpy as np
import pytest

from geomag import analytic, measure, units
from geomag.constants import PARTICLES
from geomag.fields import make_dipole_field
from geomag.pusher import RAN_TO_END
from geomag.trapped import simulate_trapped_particle

B0_T = 29733e-9  # |(g10, g11, h11)| de IGRF-14, época 2025
R_E = 6371200.0
L = 4.0
PITCH_deg = 30.0
CHARGE_C, MASS_kg = PARTICLES["proton"]


def _run(energy_MeV, t_end_s):
    return simulate_trapped_particle("proton", energy_MeV, PITCH_deg, B0_T, R_E, L,
                                     steps_per_mirror_gyroperiod=40, t_end_s=t_end_s,
                                     save_every_steps=5, atmosphere_altitude_m=100e3,
                                     escape_radius_m=10.0 * R_E)


@pytest.fixture(scope="module")
def low_energy():
    return _run(0.1, 60.0)


def test_dipole_magnitude_and_direction():
    field = make_dipole_field(B0_T, R_E)
    _, B_equator = field(np.array([R_E, 0.0, 0.0]), 0.0)
    _, B_pole = field(np.array([0.0, 0.0, R_E]), 0.0)

    np.testing.assert_allclose(B_equator, [0.0, 0.0, B0_T], rtol=1e-14)
    # En el polo norte geográfico el campo es 2·B0 y apunta hacia abajo (-z).
    np.testing.assert_allclose(B_pole, [0.0, 0.0, -2.0 * B0_T], rtol=1e-14)


def test_field_is_tangent_to_field_line():
    field = make_dipole_field(B0_T, R_E)
    lat = math.radians(40.0)
    rho, z = analytic.dipole_field_line_rz(L, lat)
    _, B = field(np.array([rho, 0.0, z]) * R_E, 0.0)

    d = 1e-6
    rho2, z2 = analytic.dipole_field_line_rz(L, lat + d)
    tangent = np.array([rho2 - rho, 0.0, z2 - z])
    cosine = abs(B @ tangent) / (np.linalg.norm(B) * np.linalg.norm(tangent))
    assert cosine == pytest.approx(1.0, abs=1e-10)


def test_energy_conserved_at_10_MeV():
    run = _run(10.0, 10.0)
    assert run.outcome == RAN_TO_END
    gamma = np.sqrt(1.0 + np.sum(run.u_m_per_s**2, axis=1) / units.C**2)
    assert (np.abs(gamma - run.gamma) / (run.gamma - 1.0)).max() < 1e-12


def test_proton_drifts_westward_at_10_MeV():
    run = _run(10.0, 10.0)
    assert measure.drift_angular_velocity_rad_per_s(run.t_s, run.x_m) < 0.0


def test_bounce_period(low_energy):
    expected = analytic.bounce_period_s(L, R_E, low_energy.speed_m_per_s, math.radians(PITCH_deg))
    measured = measure.bounce_period_s(low_energy.t_s, low_energy.x_m)
    assert measured == pytest.approx(expected, rel=0.01)


def test_drift_period(low_energy):
    expected = analytic.drift_period_s(L, R_E, B0_T, low_energy.gamma, MASS_kg, CHARGE_C,
                                       low_energy.speed_m_per_s, math.radians(PITCH_deg))
    omega = measure.drift_angular_velocity_rad_per_s(low_energy.t_s, low_energy.x_m)
    assert 2.0 * math.pi / abs(omega) == pytest.approx(expected, rel=0.01)


def test_mirror_latitude(low_energy):
    expected = math.degrees(analytic.mirror_latitude_rad(math.radians(PITCH_deg)))
    assert measure.max_latitude_deg(low_energy.x_m) == pytest.approx(expected, abs=0.5)


def test_loss_cone_at_L4_matches_project_estimate():
    """sin²α_lc = B_eq / B(superficie): el protón con α menor choca con la atmósfera."""
    foot_lat = math.acos(math.sqrt(1.0 / L))
    loss_cone = math.degrees(math.asin(math.sqrt(1.0 / analytic.dipole_mirror_ratio(foot_lat))))
    assert loss_cone == pytest.approx(5.3, abs=0.05)
