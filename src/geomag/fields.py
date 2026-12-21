"""Campos E y B. Cada constructor devuelve `field(x, t) -> (E, B)` compilado con Numba."""

import numpy as np
from numba import njit


def make_uniform_field(E_V_per_m, B_T):
    E = np.asarray(E_V_per_m, dtype=np.float64)
    B = np.asarray(B_T, dtype=np.float64)

    @njit
    def field(x, t):
        return E.copy(), B.copy()

    return field


def make_dipole_field(B0_T, earth_radius_m):
    """Dipolo centrado y alineado con el eje z, momento apuntando a -z como el terrestre.

    B = B0·R_E³·(r²·ẑ − 3z·r) / r⁵: en el ecuador vale B0 y apunta al norte (+z).
    """
    k = B0_T * earth_radius_m**3

    @njit
    def field(x, t):
        r2 = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
        scale = k / r2**2.5
        B = np.empty(3)
        B[0] = -3.0 * x[2] * x[0] * scale
        B[1] = -3.0 * x[2] * x[1] * scale
        B[2] = (r2 - 3.0 * x[2] ** 2) * scale
        return np.zeros(3), B

    return field
