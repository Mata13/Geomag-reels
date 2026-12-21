"""La línea de tiempo del video: el rótulo de velocidad debe coincidir con lo que avanza la física."""

import numpy as np
import pytest

from geomag.timeline import frame_times, rate_label


def test_constant_rate_is_linear():
    video_s, physics_s, rate = frame_times([0.0, 10.0], [5.0, 5.0], 30)
    assert len(video_s) == 300
    np.testing.assert_allclose(physics_s, 5.0 * video_s, rtol=1e-12)
    np.testing.assert_allclose(rate, 5.0)


def test_physics_advances_by_the_labelled_rate():
    fps = 30
    _, physics_s, rate = frame_times([0.0, 3.0, 7.0, 18.0], [0.02, 0.02, 5.0, 5.0], fps)
    np.testing.assert_allclose(np.diff(physics_s), rate[:-1] / fps, rtol=1e-12)
    assert np.all(np.diff(physics_s) > 0.0)


def test_rate_labels():
    assert rate_label(0.02) == "cámara lenta ×1/50"
    assert rate_label(5.0) == "tiempo acelerado ×5.0"


def test_rate_changes_smoothly():
    _, _, rate = frame_times([0.0, 3.0, 7.0, 18.0], [0.02, 0.02, 5.0, 5.0], 30)
    # Interpolación logarítmica: ningún cuadro cambia la velocidad más que unos pocos %.
    assert np.max(rate[1:] / rate[:-1]) == pytest.approx(250 ** (1 / 120), rel=1e-9)
