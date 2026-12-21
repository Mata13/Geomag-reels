"""Fondo común de las escenas: estrellas, Tierra sombreada, retícula y capa de líneas de campo.

`Backdrop(figure, field_line_rz)` crea el área de vista; `draw(camera)` reproyecta lo que rota.
Orden de capas (zorder): estrellas 0, líneas de campo 1, estelas ocultas 2, Tierra 3, retícula 4,
estelas visibles 5 en adelante.
"""

import numpy as np
from matplotlib.patches import Circle

from geomag.palette import BACKGROUND, FIELD_COLOR

FIELD_LINE_LONGITUDES = 12
VIEW_HALF_WIDTH_RE = 4.6
VIEW_RECT = [0.0, 0.255, 1.0, 0.5625]  # 1080×1080 px centrados en la figura vertical


def _earth_image(size_px):
    """Esfera sombreada con luz fija en la pantalla (la iluminación no rota con la cámara)."""
    coords = np.linspace(-1.0, 1.0, size_px)
    u, v = np.meshgrid(coords, coords[::-1])
    r2 = u**2 + v**2
    w = np.sqrt(np.clip(1.0 - r2, 0.0, None))
    light = np.array([-0.45, 0.55, 0.70]) / np.linalg.norm([-0.45, 0.55, 0.70])
    diffuse = np.clip(u * light[0] + v * light[1] + w * light[2], 0.0, None)
    shade = 0.10 + 0.90 * diffuse

    ocean_dark, ocean_lit = np.array([0.02, 0.05, 0.12]), np.array([0.16, 0.42, 0.78])
    rgb = ocean_dark + shade[..., None] * (ocean_lit - ocean_dark)
    rgb += (0.25 * (1.0 - w) ** 3)[..., None] * np.array([0.35, 0.65, 1.0])  # borde atmosférico
    edge = np.clip((1.0 - np.sqrt(r2)) * size_px / 3.0, 0.0, 1.0)  # antialias del contorno
    return np.dstack([np.clip(rgb, 0.0, 1.0), edge])


def _graticule():
    """Paralelos cada 30° y meridianos cada 30°, sobre la superficie (radio 1)."""
    s = np.linspace(0.0, 2.0 * np.pi, 181)
    lines = []
    for lat in np.radians([-60, -30, 0, 30, 60]):
        lines.append(np.column_stack([np.cos(lat) * np.cos(s), np.cos(lat) * np.sin(s), np.full_like(s, np.sin(lat))]))
    lat = np.linspace(-np.pi / 2, np.pi / 2, 91)
    for lon in np.radians(np.arange(0, 180, 30)):
        lines.append(np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]))
        lines.append(np.column_stack([-np.cos(lat) * np.cos(lon), -np.cos(lat) * np.sin(lon), np.sin(lat)]))
    return lines


def _field_shell(field_line_rz):
    """La línea de campo guardada, girada a varias longitudes: la capa L de la corrida."""
    rho, z = field_line_rz[:, 0], field_line_rz[:, 1]
    lines = []
    for lon in np.linspace(0.0, 2.0 * np.pi, FIELD_LINE_LONGITUDES, endpoint=False):
        lines.append(np.column_stack([rho * np.cos(lon), rho * np.sin(lon), z]))
    return lines


def _halo(radius, alpha):
    return Circle((0.0, 0.0), radius, color="#5fb4ff", alpha=alpha, lw=0, zorder=3)


class Backdrop:
    def __init__(self, figure, field_line_rz):
        self.graticule = _graticule()
        self.field_shell = _field_shell(field_line_rz)

        ax = figure.add_axes(VIEW_RECT)
        ax.set_xlim(-VIEW_HALF_WIDTH_RE, VIEW_HALF_WIDTH_RE)
        ax.set_ylim(-VIEW_HALF_WIDTH_RE, VIEW_HALF_WIDTH_RE)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_facecolor(BACKGROUND)

        stars = np.random.default_rng(7).uniform(-VIEW_HALF_WIDTH_RE, VIEW_HALF_WIDTH_RE, (260, 2))
        sizes = np.random.default_rng(8).uniform(0.3, 3.0, 260)
        ax.scatter(stars[:, 0], stars[:, 1], s=sizes, color="white", alpha=0.35, linewidths=0, zorder=0)

        self.field_lines = [ax.plot([], [], color=FIELD_COLOR, lw=1.0, alpha=0.28, zorder=1)[0] for _ in self.field_shell]
        for radius, alpha in [(1.10, 0.05), (1.05, 0.08), (1.02, 0.12)]:
            ax.add_patch(_halo(radius, alpha))
        ax.imshow(_earth_image(700), extent=[-1, 1, -1, 1], zorder=3, interpolation="bilinear")
        self.grid = [ax.plot([], [], color="white", lw=0.5, alpha=0.13, zorder=4)[0] for _ in self.graticule]
        self.ax = ax

    def draw(self, camera):
        for artist, line in zip(self.grid, self.graticule):
            u, v, depth = camera.project(line)
            artist.set_data(np.where(depth >= 0.0, u, np.nan), v)
        for artist, line in zip(self.field_lines, self.field_shell):
            artist.set_data(*camera.project_visible(line))
