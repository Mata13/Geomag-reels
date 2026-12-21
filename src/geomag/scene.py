"""Escena vertical 1080×1920 de un protón atrapado, dibujada con matplotlib.

Solo dibuja lo que recibe: no calcula física. Distancias en radios terrestres (R_E).
`Scene(run)` arma la figura una vez; `draw(t_s, camera)` actualiza los artistas de un cuadro.
"""

from matplotlib.figure import Figure

from geomag.backdrop import Backdrop
from geomag.palette import AMBER, BACKGROUND, MUTED_COLOR, TEXT_COLOR
from geomag.trail import Trail

TRAIL_LENGTH_s = 1.6


class Scene:
    def __init__(self, run, time_compression):
        self.time_compression = time_compression
        self.figure = Figure(figsize=(10.8, 19.2), dpi=100, facecolor=BACKGROUND)
        self.backdrop = Backdrop(self.figure, run["field_line_rz_RE"])
        self.trail = Trail(self.backdrop.ax, run["t_s"], run["x_m"] / run["earth_radius_m"], AMBER)
        self._build_text(run)

    def _build_text(self, run):
        fig = self.figure
        fig.text(0.5, 0.875, "Un protón atrapado", ha="center", color=TEXT_COLOR, fontsize=46, weight="bold")
        fig.text(0.5, 0.842, f"{float(run['energy_MeV']):g} MeV  ·  capa L = {float(run['L']):g} del campo terrestre",
                 ha="center", color=MUTED_COLOR, fontsize=22)
        self.clock = fig.text(0.5, 0.238, "", ha="center", color=TEXT_COLOR, fontsize=24, family="monospace")

        rows = [
            ("Giro alrededor de la línea", f"{float(run['gyroperiod_eq_s']):.2f} s"),
            ("Rebote entre hemisferios", f"{float(run['measured_bounce_period_s']):.1f} s"),
            ("Vuelta al planeta (al oeste)", f"{float(run['measured_drift_period_s']):.0f} s"),
        ]
        for i, (label, value) in enumerate(rows):
            y = 0.205 - 0.03 * i
            fig.text(0.14, y, label, color=TEXT_COLOR, fontsize=23)
            fig.text(0.86, y, value, ha="right", color=AMBER, fontsize=23, weight="bold")
        fig.text(0.5, 0.105, "Simulación: dipolo IGRF-14 (2025) e integrador de Boris.\nTierra y órbita a escala.",
                 ha="center", color=MUTED_COLOR, fontsize=15, linespacing=1.5)

    def draw(self, t_s, camera):
        self.backdrop.draw(camera)
        self.trail.draw(t_s, TRAIL_LENGTH_s, camera)
        self.clock.set_text(f"t = {t_s:5.1f} s   ·   tiempo acelerado ×{self.time_compression:g}")
