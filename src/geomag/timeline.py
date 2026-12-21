"""Relación entre tiempo de video y tiempo de física cuando la velocidad cambia.

La velocidad (segundos de física por segundo de video) se da en puntos clave y se interpola
en escala logarítmica, para pasar de cámara lenta a tiempo acelerado sin saltos.
"""

import numpy as np


def frame_times(keyframe_video_s, keyframe_rate, fps):
    """Devuelve (video_s, physics_s, rate) para cada cuadro."""
    n_frames = round(keyframe_video_s[-1] * fps)
    video_s = np.arange(n_frames) / fps
    rate = np.exp(np.interp(video_s, keyframe_video_s, np.log(keyframe_rate)))
    physics_s = np.concatenate([[0.0], np.cumsum(rate[:-1]) / fps])
    return video_s, physics_s, rate


def rate_label(rate):
    if rate < 1.0:
        return f"cámara lenta ×1/{1.0 / rate:.0f}"
    return f"tiempo acelerado ×{rate:.1f}"
