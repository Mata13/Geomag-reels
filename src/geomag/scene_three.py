"""Escena "Tres protones, tres destinos": misma salida, energías distintas, desenlaces distintos.

Solo dibuja lo que recibe: no calcula física. `draw(video_s, t_s, rate, camera)` necesita el
tiempo de video además del de física porque el destello de impacto dura lo mismo en pantalla
aunque la velocidad del tiempo cambie.
"""

import numpy as np
from matplotlib.figure import Figure

from geomag.backdrop import Backdrop
from geomag.palette import AMBER, BACKGROUND, MAGENTA, MUTED_COLOR, TEXT_COLOR, VIOLET
from geomag.pusher import CROSSED_OUTER_BOUNDARY, HIT_INNER_BOUNDARY, RAN_TO_END
from geomag.timeline import rate_label
from geomag.trail import Trail

COLORS = [AMBER, MAGENTA, VIOLET]
TRAIL_LENGTH_VIDEO_s = 0.6
TRAIL_LENGTH_MAX_s = 2.0  # en tiempo acelerado, una cola de 0.6 s de video sería demasiado larga
FLASH_DURATION_VIDEO_s = 1.5


def _energy_label(energy_MeV):
    return f"{energy_MeV / 1000:g} GeV" if energy_MeV >= 1000 else f"{energy_MeV:g} MeV"


def _status(outcome, end_t_s, t_s):
    if outcome == RAN_TO_END:
        return "sigue atrapado"
    if t_s < end_t_s:
        return "…"
    if outcome == HIT_INNER_BOUNDARY:
        return f"chocó con la atmósfera  (t = {end_t_s:.1f} s)"
    if outcome == CROSSED_OUTER_BOUNDARY:
        return f"escapó al espacio  (t = {end_t_s:.2f} s)"
    raise ValueError(f"desenlace desconocido: {outcome}")


class ThreeProtonsScene:
    def __init__(self, run):
        self.figure = Figure(figsize=(10.8, 19.2), dpi=100, facecolor=BACKGROUND)
        self.backdrop = Backdrop(self.figure, run["field_line_rz_RE"])
        R_E = run["earth_radius_m"]

        self.protons = []
        for i in range(int(run["n_protons"])):
            t, x = run[f"p{i}_t_s"], run[f"p{i}_x_m"] / R_E
            self.protons.append({
                "trail": Trail(self.backdrop.ax, t, x, COLORS[i]),
                "energy_MeV": float(run[f"p{i}_energy_MeV"]),
                "outcome": int(run[f"p{i}_outcome"]),
                "end_t_s": float(t[-1]),
                "end_position_RE": x[-1],
            })

        ax = self.backdrop.ax
        self.flash_ring = ax.scatter([], [], s=0, facecolors="none", linewidths=2.5, zorder=9)
        self.flash_glow = ax.scatter([], [], s=0, linewidths=0, zorder=9)
        self.flash_video_s = None
        self._build_text()

    def _build_text(self):
        fig = self.figure
        fig.text(0.5, 0.875, "Tres protones, tres destinos", ha="center", color=TEXT_COLOR, fontsize=42, weight="bold")
        fig.text(0.5, 0.842, "Misma capa L = 4, misma dirección. Solo cambia la energía.",
                 ha="center", color=MUTED_COLOR, fontsize=22)
        self.clock = fig.text(0.5, 0.238, "", ha="center", color=TEXT_COLOR, fontsize=24, family="monospace")

        self.status_texts = []
        for i, proton in enumerate(self.protons):
            y = 0.205 - 0.03 * i
            fig.text(0.10, y + 0.004, "●", color=COLORS[i], fontsize=22)
            fig.text(0.15, y, _energy_label(proton["energy_MeV"]), color=COLORS[i], fontsize=23, weight="bold")
            self.status_texts.append(fig.text(0.34, y, "", color=TEXT_COLOR, fontsize=21))
        fig.text(0.5, 0.122,
                 "A 100 MeV el movimiento es caótico: el instante del choque cambia\n"
                 "con detalles mínimos, pero chocar es lo típico. Este es un ejemplo.\n"
                 "Dipolo IGRF-14 (2025), integrador de Boris. Tierra y órbitas a escala.",
                 ha="center", va="top", color=MUTED_COLOR, fontsize=15, linespacing=1.5)

    def _draw_flash(self, video_s, t_s, camera):
        crashed = [p for p in self.protons if p["outcome"] == HIT_INNER_BOUNDARY and t_s >= p["end_t_s"]]
        if not crashed:
            return
        if self.flash_video_s is None:
            self.flash_video_s = video_s
        age = (video_s - self.flash_video_s) / FLASH_DURATION_VIDEO_s
        if age > 1.0:
            self.flash_ring.set_sizes([0])
            self.flash_glow.set_sizes([0])
            return

        u, v = camera.project_visible(crashed[0]["end_position_RE"][None, :])
        color = MAGENTA
        self.flash_ring.set_offsets(np.column_stack([u, v]))
        self.flash_ring.set_sizes([200 + 5000 * age])
        self.flash_ring.set_edgecolors([(*color, 0.9 * (1.0 - age))])
        self.flash_glow.set_offsets(np.column_stack([u, v]))
        self.flash_glow.set_sizes([1500 * (1.0 - age)])
        self.flash_glow.set_facecolors([(*color, 0.5 * (1.0 - age))])

    def draw(self, video_s, t_s, rate, camera):
        self.backdrop.draw(camera)
        for proton, status in zip(self.protons, self.status_texts):
            proton["trail"].draw(t_s, min(TRAIL_LENGTH_VIDEO_s * rate, TRAIL_LENGTH_MAX_s), camera)
            status.set_text(_status(proton["outcome"], proton["end_t_s"], t_s))
        self._draw_flash(video_s, t_s, camera)
        self.clock.set_text(f"t = {t_s:6.2f} s   ·   {rate_label(rate)}")
