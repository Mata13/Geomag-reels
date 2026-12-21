"""Conversiones cinemáticas relativistas entre energía, γ, velocidad y u = γv."""

import math

from geomag.constants import JOULES_PER_MeV, SPEED_OF_LIGHT_m_per_s

C = SPEED_OF_LIGHT_m_per_s


def gamma_from_kinetic_energy(energy_MeV, mass_kg):
    rest_energy_J = mass_kg * C**2
    return 1.0 + energy_MeV * JOULES_PER_MeV / rest_energy_J


def speed_from_gamma(gamma):
    return C * math.sqrt(1.0 - 1.0 / gamma**2)


def gamma_from_u(u_norm_m_per_s):
    """u = γv es el momento por unidad de masa, la variable que empuja Boris."""
    return math.sqrt(1.0 + (u_norm_m_per_s / C) ** 2)
