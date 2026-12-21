"""Renderiza "Tres protones, tres destinos" como secuencia PNG 1080×1920.

Uso: uv run python scripts/render_three_protons.py configs/render_three_protons_L4.toml [--every N]
--every N dibuja solo uno de cada N cuadros, para revisar rápido.
"""

import argparse
import time
from pathlib import Path

import numpy as np

from geomag.camera import Camera
from geomag.io import load_config, load_run
from geomag.scene_three import ThreeProtonsScene
from geomag.timeline import frame_times


def main(config_path, every):
    config = load_config(config_path)
    timing, camera_cfg = config["timing"], config["camera"]

    # 1. Datos de la simulación.
    run = load_run(config["input"]["run_path"])
    scene = ThreeProtonsScene(run)

    # 2. Tiempos de cada cuadro y cámara.
    video_s, physics_s, rate = frame_times(timing["keyframe_video_s"], timing["keyframe_rate"], timing["fps"])
    n_frames = len(video_s)
    azimuths = np.linspace(camera_cfg["azimuth_start_deg"], camera_cfg["azimuth_end_deg"], n_frames)

    # 3. Cuadros. Se dibujan todos en orden aunque solo se guarde uno de cada `every`,
    #    porque el destello de impacto recuerda en qué cuadro empezó.
    out_dir = Path(config["output"]["frames_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    for index in range(n_frames):
        scene.draw(video_s[index], physics_s[index], rate[index],
                   Camera(azimuths[index], camera_cfg["elevation_deg"]))
        if index % every == 0:
            scene.figure.savefig(out_dir / f"frame_{index:05d}.png", facecolor=scene.figure.get_facecolor())
    elapsed = time.perf_counter() - started
    print(f"{len(range(0, n_frames, every))} cuadros de {n_frames} en {elapsed:.0f} s -> {out_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config")
    parser.add_argument("--every", type=int, default=1)
    args = parser.parse_args()
    main(args.config, args.every)
