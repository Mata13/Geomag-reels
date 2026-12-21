"""Integrador de Boris relativista (Boris 1970; ver Birdsall & Langdon, cap. 15).

Variables: x en m, u = γv en m/s (momento por unidad de masa).
Esquema leapfrog: u vive en medios pasos, u[n-1/2] -> u[n+1/2].

`field(x, t)` es una función compilada con Numba que devuelve (E en V/m, B en T).
"""

import numpy as np
from numba import njit

from geomag.constants import SPEED_OF_LIGHT_m_per_s

C = SPEED_OF_LIGHT_m_per_s


@njit(cache=True)
def _cross(a, b):
    return np.array(
        [
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        ]
    )


@njit(cache=True)
def _gamma(u):
    return np.sqrt(1.0 + (u[0] ** 2 + u[1] ** 2 + u[2] ** 2) / C**2)


@njit(cache=True)
def boris_velocity_update(u, E, B, q_over_m, dt):
    """Un paso de u: medio empujón eléctrico, rotación magnética, medio empujón eléctrico."""
    half_kick = 0.5 * q_over_m * dt * E
    u_minus = u + half_kick

    t = 0.5 * q_over_m * dt * B / _gamma(u_minus)
    s = 2.0 * t / (1.0 + t[0] ** 2 + t[1] ** 2 + t[2] ** 2)
    u_prime = u_minus + _cross(u_minus, t)
    u_plus = u_minus + _cross(u_prime, s)

    return u_plus + half_kick


@njit(cache=True)
def half_step_back(field, x0, u0, q_over_m, dt):
    """Lleva u de t=0 a t=-dt/2 para arrancar el leapfrog con la fase correcta."""
    E, B = field(x0, 0.0)
    return boris_velocity_update(u0, E, B, q_over_m, -0.5 * dt)


# Desenlace de una integración.
RAN_TO_END = 0
HIT_INNER_BOUNDARY = 1  # p. ej. entró a la atmósfera
CROSSED_OUTER_BOUNDARY = 2  # p. ej. escapó del campo


@njit(cache=True)
def integrate(field, x0, u_half, q_over_m, dt, n_steps, save_every, r_min_m, r_max_m):
    """Avanza hasta n_steps pasos y guarda cada `save_every`.

    Se detiene antes si |x| < r_min_m o |x| > r_max_m; ese último punto siempre se guarda.
    Devuelve (t, x, u, desenlace): x en t, u en t - dt/2 (la que llevó x hasta t).
    """
    n_saved = n_steps // save_every + 2
    t_out = np.empty(n_saved)
    x_out = np.empty((n_saved, 3))
    u_out = np.empty((n_saved, 3))

    x = x0.copy()
    u = u_half.copy()
    t_out[0] = 0.0
    x_out[0] = x
    u_out[0] = u

    saved = 1
    outcome = RAN_TO_END
    for step in range(1, n_steps + 1):
        t = (step - 1) * dt
        E, B = field(x, t)
        u = boris_velocity_update(u, E, B, q_over_m, dt)
        x = x + u * dt / _gamma(u)

        r2 = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
        if r2 < r_min_m**2:
            outcome = HIT_INNER_BOUNDARY
        elif r2 > r_max_m**2:
            outcome = CROSSED_OUTER_BOUNDARY

        if step % save_every == 0 or outcome != RAN_TO_END:
            t_out[saved] = step * dt
            x_out[saved] = x
            u_out[saved] = u
            saved += 1
        if outcome != RAN_TO_END:
            break

    return t_out[:saved], x_out[:saved], u_out[:saved], outcome
