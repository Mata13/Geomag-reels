"""Mediciones sobre una trayectoria simulada (t en s, x en m, dipolo centrado en el origen)."""

import numpy as np


def bounce_period_s(t, x):
    """Dos cruces del ecuador por rebote; z es monótono cerca del ecuador porque B ∥ z ahí."""
    crossings = np.flatnonzero(np.diff(np.sign(x[:, 2])) != 0)
    return 2.0 * np.mean(np.diff(t[crossings]))


def drift_angular_velocity_rad_per_s(t, x):
    """Pendiente del azimut desenrollado. Negativa = deriva hacia el oeste."""
    azimuth = np.unwrap(np.arctan2(x[:, 1], x[:, 0]))
    slope, _ = np.polyfit(t, azimuth, 1)
    return slope


def max_latitude_deg(x):
    r = np.linalg.norm(x, axis=1)
    return np.degrees(np.arcsin(np.abs(x[:, 2]) / r)).max()
