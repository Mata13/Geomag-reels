"""Soluciones analíticas contra las que se valida la simulación.

Rebote: integral exacta en el dipolo. Deriva: aproximación de Hamlin et al. (1961),
J. Geophys. Res. 66, 1, con error ~1 % (Schulz & Lanzerotti 1974, cap. I).
Ambas son de centro de guía: valen cuando el radio de giro es mucho menor que L·R_E.
"""

import math

import numpy as np


def gyroperiod_s(gamma, mass_kg, charge_C, B_T):
    return 2.0 * math.pi * gamma * mass_kg / (abs(charge_C) * B_T)


def larmor_radius_m(gamma, mass_kg, charge_C, B_T, v_perp_m_per_s):
    return gamma * mass_kg * v_perp_m_per_s / (abs(charge_C) * B_T)


def dipole_equatorial_B_T(B0_T, L):
    return B0_T / L**3


def dipole_field_line_rz(L, latitude_rad):
    """Línea de campo r = L·cos²λ (en radios terrestres): devuelve (ρ cilíndrico, z)."""
    r = L * math.cos(latitude_rad) ** 2
    return r * math.cos(latitude_rad), r * math.sin(latitude_rad)


def dipole_mirror_ratio(latitude_rad):
    """B(λ)/B_ecuador a lo largo de una línea de campo dipolar."""
    c = math.cos(latitude_rad)
    return math.sqrt(1.0 + 3.0 * math.sin(latitude_rad) ** 2) / c**6


def mirror_latitude_rad(equatorial_pitch_rad):
    """Latitud donde B/B_eq = 1/sin²α_eq (conservación de μ), por bisección."""
    target = 1.0 / math.sin(equatorial_pitch_rad) ** 2
    low, high = 0.0, math.pi / 2.0 - 1e-9
    for _ in range(100):
        middle = 0.5 * (low + high)
        if dipole_mirror_ratio(middle) < target:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def bounce_period_s(L, earth_radius_m, speed_m_per_s, equatorial_pitch_rad):
    """τ_b = (4·L·R_E / v)·T(y), con T(y) integrado numéricamente.

    El ajuste lineal 1.30 − 0.56·y se aleja 2 % de la integral cerca de 30°, por eso no se usa.
    Cambio λ = λ_m·sin θ: elimina la singularidad 1/sqrt del punto espejo.
    """
    mirror = mirror_latitude_rad(equatorial_pitch_rad)
    n = 20_000
    theta = (np.arange(n) + 0.5) * (0.5 * math.pi / n)  # regla del punto medio
    lat = mirror * np.sin(theta)
    sin2 = np.sin(lat) ** 2
    ratio = np.sqrt(1.0 + 3.0 * sin2) / np.cos(lat) ** 6
    integrand = (
        np.cos(lat) * np.sqrt(1.0 + 3.0 * sin2)
        / np.sqrt(1.0 - math.sin(equatorial_pitch_rad) ** 2 * ratio)
        * mirror * np.cos(theta)
    )
    T_y = integrand.mean() * 0.5 * math.pi
    return 4.0 * L * earth_radius_m / speed_m_per_s * T_y


def drift_period_s(L, earth_radius_m, B0_T, gamma, mass_kg, charge_C, speed_m_per_s,
                   equatorial_pitch_rad):
    angular_speed = (
        3.0 * L * gamma * mass_kg * speed_m_per_s**2
        / (abs(charge_C) * B0_T * earth_radius_m**2)
        * (0.35 + 0.15 * math.sin(equatorial_pitch_rad))
    )
    return 2.0 * math.pi / angular_speed
