# Proyecto geomag-reels: contexto y decisiones

Animaciones con física real para Reels/TikTok (1080×1920, 30 fps), editadas en Premiere Pro.
Repositorio: `~/geomag-reels` (desktop). README público para GitHub en la raíz.
Última actualización: 2026-12-19.

## Cómo retomar

```sh
cd ~/geomag-reels && uv sync && uv run pytest     # 21 tests en verde
```

1. Leer este archivo y el README.
2. Elegir el siguiente video de la lista "Siguientes videos".
3. Copiar el ritmo de los existentes: `configs/X.toml` → `scripts/simulate_X.py` → `data/X.npz`
   → `configs/render_X.toml` → `scripts/render_X.py` (+ `src/geomag/scene_X.py`) → `encode_video.sh`.

## Objetivos originales

- **Video A:** líneas de campo del dipolo, r = L cos²λ, inclinado ≈9° (IGRF-14, época 2025:
  g10=-29350.0, g11=-1410.3, h11=4545.5 nT). *Pendiente.*
- **Video B:** protón atrapado de 10 MeV en L=4. *Hecho (borrador).*
- **Video C:** corte de Störmer, R_c ≈ 14.9 cos⁴λ GV, por retrotrazado de antiprotones. *Pendiente.*
- Honestidad: los rayos cósmicos (GeV) no causan las auroras; las causan electrones de keV de la
  lámina de plasma. Toda compresión de tiempo o escala se rotula.

## Repositorio y publicación

- GitHub lleva solo código, configs, tests, README y GIFs de `docs/media/` (~7.6 MB, 40 archivos).
- Los MP4 se publican en redes; el `.gitignore` excluye videos, `data/`, `renders/`, Premiere y cachés.
- Video nuevo → `bash scripts/make_gif.sh renders/X.mp4 docs/media/X.gif` (300 px, 10 fps, ~3 MB) y
  agregarlo a la galería del README.
- Trampa: en `.gitignore` los comentarios van en línea propia; un `#` tras un patrón lo rompe.

## Videos hechos

| Video | Archivos | Estado |
|---|---|---|
| Un protón atrapado | `proton_10MeV_L4.toml`, `render_proton_L4.toml`, `scene.py` | Borrador, 15 s, tiempo ×5 |
| Tres protones, tres destinos | `three_protons_L4.toml`, `render_three_protons_L4.toml`, `scene_three.py` | Borrador, 18 s, ×1/50 → ×5 |

## Resultados físicos que importan

- **10 MeV en L=4, α_eq=30°:** giro 0.143 s; rebote medido 2.24 s (centro de guía 2.35 s);
  deriva medida 72.6 s al oeste (74.7 s); latitud máxima 29.8° (espejo teórico 33.2°).
  La diferencia es física: r_L ≈ 0.16 R_E, la teoría de centro de guía no es exacta.
  A 0.1 MeV coincide al 1 %. Los rótulos muestran lo medido.
- El "deriva ≈64 s" del plan original corresponde a α ≈ 90°, no a 30°.
- Cono de pérdida en L=4: 5.3°.
- **Tres destinos (misma capa L=4, α_eq=30°):** 10 MeV atrapado; 100 MeV choca con la atmósfera
  (100 km) a los 43.2 s; 1 GeV escapa (r > 10 R_E) a los 0.42 s. Comparten centro de giro, no
  punto de partida (r_L de 1 GeV ≈ 1.9 R_E).
- **100 MeV es caótico:** cambiar B0 en 1e-5 cambia el desenlace en 40 s. Ensamble de 24 corridas
  (B0 ±1e-6): 22 chocan antes de 180 s, mediana ≈ 30 s. A 30 MeV: 0 de 24. Se usa el B0 exacto
  de IGRF y se rotula "un ejemplo".
- Energía conservada a 2e-14 relativo en 89 700 pasos (corrida de 80 s).

## Trampas encontradas

- La fórmula lineal de Hamlin para τ_b (1.30 − 0.56 sin α) falla 2 % cerca de 30°: se usa la
  integral exacta (`analytic.bounce_period_s`).
- Boris relativista tiene error en E×B ∝ (v/c)² (Vay 2008). No afecta al dipolo puro (E = 0);
  revisar antes del Video C si se agrega campo eléctrico.
- Numba no puede usar `np.dot` sin SciPy: productos escritos a mano en `pusher.py`.
- `u` se guarda en t − dt/2 (medio paso detrás de `x`).
- Turing (RTX 2060) no codifica AV1 aunque FFmpeg liste `av1_nvenc`. Usar H.264/HEVC.

## Stack y hardware

- Física: Python 3.13 (uv, venv en `.venv`, no toca el Python 3.14 del sistema), NumPy, Numba en CPU.
- Render: **solo matplotlib** por decisión del usuario (sencillo y bonito; sin PyVista ni Blender
  por ahora). Intercambio con Premiere: secuencia PNG. Entrega: H.264 1080×1920 30 fps, 10 Mbps, NVENC.
- Desktop: Ryzen 3 3100 (4C/8T, AVX2), 16 GB, RTX 2060 6 GB (driver 620), Omarchy Linux + Windows 11.
- Laptop: RTX 3060 Laptop, 16 GB, Windows 11 (sin probar todavía; `uv sync` debería bastar).

## Reglas de código

- Sin valores por defecto para parámetros físicos: todo en `configs/*.toml`, con la unidad en el
  nombre de la clave. Se accede con `config["seccion"]["clave"]`, nunca `.get`.
- Simulación → .npz → render. El render nunca recalcula física; los valores de los rótulos se
  calculan y guardan en la simulación.
- Un archivo, una responsabilidad. Las escenas comparten `backdrop.py`, `trail.py` y `palette.py`.
- Tests contra soluciones analíticas, verificados con mutación. 21 tests hoy.

## Siguientes videos (por impacto / esfuerzo)

1. **El cono de pérdida:** 20 protones de 2° a 15°; los de < 5.3° chocan en los polos. Solo un bucle.
2. **Así se forma el cinturón de Van Allen:** cientos de partículas al azar, estelas tenues que
   dibujan la dona. Requiere paralelizar con Numba (`prange`) y una escena de muchas estelas.
3. **El escudo de la Tierra (Video C):** mapa de corte de Störmer sobre el globo.
4. **Electrones al este, protones al oeste:** agregar electrón a `PARTICLES`; corrida más larga.
5. **Júpiter:** misma física, config con el campo joviano; comparar a escala con la Tierra.
6. **¿Y si el campo se debilita?:** tres destinos con B0 al 50 % y 10 %, rotulado como hipotético.
7. **Video A:** dipolo inclinado ≈9°. Después IGRF completo → Anomalía del Atlántico Sur.
8. **Botella magnética (fusión):** misma física de espejo en un campo de dos bobinas.

## Mejoras técnicas pendientes

- El render de un protón usa compresión constante; podría migrar a `timeline.py` como el de tres.
- Añadir `LICENSE` (el usuario debe elegir) y reemplazar `TU_USUARIO` en el README.
- Antes del primer push: `git init`, revisar `git status` (deben ser ~40 archivos).
- Considerar PNG RGBA con fondo transparente si se quiere componer en Premiere.
- Medir tiempos de render en el desktop (los de referencia son de una VM de 2 núcleos).
