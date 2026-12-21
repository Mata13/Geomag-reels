"""Estela brillante de una partícula: rastro tenue completo, cola reciente con brillo y cabeza.

`Trail(ax, t_s, position_RE, color)` guarda la trayectoria; `draw(t_now, length_s, camera)`
dibuja el estado en t_now. Pasado el final de la trayectoria la cabeza desaparece y la cola
se apaga sola, porque la ventana [t_now − length_s, t_now] se queda sin puntos.
"""

import numpy as np
from matplotlib.collections import LineCollection

HISTORY_STRIDE = 3  # el rastro completo es tenue: basta un punto de cada tres


def _segments(u, v):
    points = np.column_stack([u, v])
    return np.stack([points[:-1], points[1:]], axis=1)


class Trail:
    def __init__(self, ax, t_s, position_RE, color):
        self.t = t_s
        self.position_RE = position_RE
        self.color = color

        self.history = ax.plot([], [], color=color, lw=0.7, alpha=0.15, zorder=2)[0]
        self.glow = LineCollection([], linewidths=7.0, capstyle="round", zorder=5)
        self.core = LineCollection([], linewidths=1.8, capstyle="round", zorder=6)
        ax.add_collection(self.glow)
        ax.add_collection(self.core)
        self.head_glow = ax.scatter([], [], s=650, color=color, alpha=0.25, linewidths=0, zorder=7)
        self.head = ax.scatter([], [], s=70, color="white", linewidths=0, zorder=8)

    def draw(self, t_now, length_s, camera):
        now = np.searchsorted(self.t, t_now, side="right")
        self.history.set_data(*camera.project_visible(self.position_RE[:now:HISTORY_STRIDE]))

        start = np.searchsorted(self.t, t_now - length_s)
        u, v = camera.project_visible(self.position_RE[start:now])
        if len(u) > 1:
            fade = np.linspace(0.0, 1.0, len(u) - 1) ** 1.5
            colors = np.column_stack([np.tile(self.color, (len(fade), 1)), fade])
            self.core.set_segments(_segments(u, v))
            self.core.set_color(colors)
            self.glow.set_segments(_segments(u, v))
            self.glow.set_color(np.column_stack([colors[:, :3], 0.18 * fade]))
        else:
            self.core.set_segments([])
            self.glow.set_segments([])

        if len(u) > 0 and t_now <= self.t[-1]:
            head = np.array([[u[-1], v[-1]]])
        else:
            head = np.empty((0, 2))
        self.head.set_offsets(head)
        self.head_glow.set_offsets(head)
