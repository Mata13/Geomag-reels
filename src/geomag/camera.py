"""Cámara ortográfica: puntos 3D (en radios terrestres) a coordenadas de pantalla.

El observador mira hacia el origen desde el azimut `azimuth_deg`, elevado `elevation_deg`
sobre el ecuador. `depth` es positiva hacia el observador.
"""

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Camera:
    azimuth_deg: float
    elevation_deg: float

    def project(self, points):
        """points: (n, 3) -> (u, v, depth), cada uno de forma (n,)."""
        az, el = math.radians(self.azimuth_deg), math.radians(self.elevation_deg)
        x, y, z = points[:, 0], points[:, 1], points[:, 2]
        toward_viewer = x * math.cos(az) + y * math.sin(az)
        u = -x * math.sin(az) + y * math.cos(az)
        v = z * math.cos(el) - toward_viewer * math.sin(el)
        depth = toward_viewer * math.cos(el) + z * math.sin(el)
        return u, v, depth

    def project_visible(self, points):
        """Igual que project, con NaN donde la Tierra (radio 1) tapa el punto."""
        u, v, depth = self.project(points)
        hidden = (depth < 0.0) & (u**2 + v**2 < 1.0)
        u, v = u.copy(), v.copy()
        u[hidden] = np.nan
        v[hidden] = np.nan
        return u, v
