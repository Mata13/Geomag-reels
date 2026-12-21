<div align="center">

<img src="docs/media/hero.png" alt="Protones atrapados en el campo magnético terrestre" width="100%">

# Geomag-reels

**Física real del campo magnético terrestre, convertida en video vertical.**

Protones atrapados, cinturones de radiación y rayos cósmicos simulados partícula por partícula,
validados contra soluciones analíticas y renderizados a 1080×1920 para Reels y TikTok.

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-2.x-013243?logo=numpy&logoColor=white)
![Numba](https://img.shields.io/badge/Numba-JIT-00A3E0?logo=numba&logoColor=white)
![matplotlib](https://img.shields.io/badge/render-matplotlib-11557c)
![uv](https://img.shields.io/badge/entorno-uv-DE5FE9)
![tests](https://img.shields.io/badge/tests-21%20en%20verde-2ea44f)
![formato](https://img.shields.io/badge/video-1080×1920%20·%2030%20fps-black)

</div>

---

## Galería

<table>
<tr>
<td align="center" width="50%">
<img src="docs/media/proton_L4.gif" alt="Un protón atrapado" width="300"><br>
<b>Un protón atrapado</b><br>
<sub>10 MeV en la capa L = 4. Gira, rebota entre hemisferios y da la vuelta al planeta hacia el oeste.</sub>
</td>
<td align="center" width="50%">
<img src="docs/media/three_protons_L4.gif" alt="Tres protones, tres destinos" width="300"><br>
<b>Tres protones, tres destinos</b><br>
<sub>Misma capa, misma dirección. 10 MeV queda atrapado, 100 MeV choca con la atmósfera y 1 GeV escapa.</sub>
</td>
</tr>
</table>

Nada de esto está animado a mano: cada curva es la trayectoria que sale de integrar las
ecuaciones de movimiento en el campo dipolar de IGRF-14. La Tierra y las órbitas están a escala.

---

## Qué se ve en pantalla

Un protón atrapado en el campo terrestre hace tres movimientos a la vez, en escalas de tiempo muy distintas:

| Movimiento | Qué es | Simulado (10 MeV, L = 4) | Teoría de centro de guía |
|---|---|---|---|
| **Giro** | Vuelta alrededor de la línea de campo | 0.14 s | 0.143 s |
| **Rebote** | Viaje de un hemisferio a otro y de regreso | 2.24 s | 2.35 s |
| **Deriva** | Vuelta completa al planeta, hacia el oeste | 72.6 s | 74.7 s |

La diferencia de unos puntos porcentuales no es un error: a 10 MeV el radio de giro mide
~1000 km (0.16 radios terrestres) y la teoría de centro de guía deja de ser exacta. A 0.1 MeV
la simulación coincide con la teoría al 1 %. **Los videos rotulan siempre lo medido.**

### Tres destinos

<img src="docs/media/three_protons_strip.png" alt="Secuencia de tres protones" width="100%">

La trampa magnética funciona mientras el giro del protón es pequeño frente al tamaño del campo.
Al subir la energía, el protón deja de "sentir" el embudo de los polos:

- **10 MeV** queda atrapado indefinidamente.
- **100 MeV** se vuelve caótico y termina chocando con la atmósfera. En 24 corridas casi
  idénticas (campo perturbado una parte en un millón), 22 chocaron antes de 3 minutos, con
  mediana de ~30 s. Chocar es lo típico; el instante exacto es azar. El video usa el campo
  exacto de IGRF, sin ajustes, y lo rotula como un ejemplo.
- **1 GeV** gira en un círculo de casi 2 radios terrestres y escapa al espacio en 0.42 s.

---

## Cómo funciona

```mermaid
flowchart LR
    A["configs/*.toml<br/>parámetros con unidades"] --> B["simulate_*.py<br/>Boris relativista + Numba"]
    B --> C[("data/*.npz<br/>trayectorias y referencias")]
    C --> D["render_*.py<br/>matplotlib, sin física"]
    D --> E["PNG 1080×1920<br/>secuencia para Premiere"]
    E --> F["encode_video.sh<br/>H.264 con NVENC"]
    F --> G["MP4 para Reels / TikTok"]
```

La simulación y el render están separados por un archivo `.npz`. **El render nunca recalcula
física**: solo proyecta y dibuja lo que la simulación guardó. Así un cambio de colores o de
cámara no puede alterar un resultado.

---

## La física

**Integrador de Boris relativista.** Se avanza el momento por unidad de masa $\mathbf{u} = \gamma\mathbf{v}$
con medio empujón eléctrico, una rotación magnética exacta y otro medio empujón:

$$
\mathbf{u}^- = \mathbf{u}^n + \frac{q\,\Delta t}{2m}\mathbf{E},\qquad
\mathbf{t} = \frac{q\,\Delta t}{2m\,\gamma^-}\mathbf{B},\qquad
\mathbf{s} = \frac{2\mathbf{t}}{1+|\mathbf{t}|^2}
$$

$$
\mathbf{u}' = \mathbf{u}^- + \mathbf{u}^-\times\mathbf{t},\qquad
\mathbf{u}^+ = \mathbf{u}^- + \mathbf{u}'\times\mathbf{s},\qquad
\mathbf{u}^{n+1} = \mathbf{u}^+ + \frac{q\,\Delta t}{2m}\mathbf{E}
$$

La rotación conserva $|\mathbf{u}|$ exactamente, así que en un campo magnético puro la energía
se conserva hasta el redondeo de la máquina (< 10⁻¹² en 90 000 pasos).

**Campo dipolar** con $B_0 = \sqrt{g_{10}^2 + g_{11}^2 + h_{11}^2} \approx 29\,733$ nT (IGRF-14, época 2025):

$$
\mathbf{B}(\mathbf{r}) = B_0 R_E^3\,\frac{r^2\hat{\mathbf{z}} - 3z\,\mathbf{r}}{r^5},
\qquad r = L\cos^2\lambda \ \text{(línea de campo)}
$$

**Punto espejo y cono de pérdida.** Por conservación del primer invariante adiabático, el
protón rebota donde $B/B_{\text{ec}} = 1/\sin^2\alpha_{\text{ec}}$. Si el ángulo de paso
ecuatorial es menor que el cono de pérdida, el espejo queda bajo la atmósfera:

$$
\sin^2\alpha_{\text{pérdida}} = \frac{1}{L^3\sqrt{4 - 3/L}} \quad\Rightarrow\quad \alpha_{\text{pérdida}} \approx 5.3^\circ \ \text{en}\ L = 4
$$

---

## Validación

Cada pieza se prueba contra una solución conocida. Los tests se verificaron con **pruebas de
mutación**: se rompe a propósito el código (signo de la rotación, factor de la integral,
signo del dipolo) y se confirma que fallan.

| Test | Contra qué | Tolerancia |
|---|---|---|
| Energía en campo magnético puro | Conservación exacta | < 10⁻¹² |
| Radio y frecuencia de giro | Solución discreta exacta de Boris | 10⁻⁹ |
| Radio y frecuencia de giro | Analítica, 200 pasos por giro | 10⁻³ |
| Sentido de giro | Protón horario visto desde +B | exacto |
| Campo eléctrico puro | Momento lineal en el tiempo | 10⁻¹² |
| Deriva E×B sin fuerza neta | $\mathbf{E}\times\mathbf{B}/B^2$ | 10⁻⁶ |
| Dipolo en ecuador y polo | $B_0$ y $-2B_0$ | 10⁻¹⁴ |
| Tangencia a la línea de campo | $r = L\cos^2\lambda$ | 10⁻¹⁰ |
| Rebote, deriva, latitud espejo (0.1 MeV) | Centro de guía | 1 %, 1 %, 0.5° |
| Deriva al oeste, cono de pérdida | Signo, 5.3° | exacto, 0.05° |
| Paradas en atmósfera y escape | Paso exacto de cruce | exacto |
| Línea de tiempo del video | Velocidad rotulada | 10⁻¹² |

```sh
uv run pytest
```

---

## Principios

- **Sin valores por defecto para la física.** Todo parámetro vive en `configs/*.toml` con su
  unidad en el nombre (`energy_MeV`, `t_end_s`). Si falta uno, la corrida se detiene.
- **Toda compresión de tiempo o escala se rotula.** Cámara lenta, tiempo acelerado y
  simplificaciones aparecen en pantalla.
- **Lo medido manda.** Cuando la simulación y la fórmula difieren, se explica por qué y se
  muestra lo simulado.
- **Sin elegir a modo.** Un resultado caótico se presenta con su estadística, no como
  si fuera el único posible.
- **Los rayos cósmicos no causan las auroras.** Las causan electrones de keV de la lámina de plasma.

---

## Inicio rápido

**Requisitos:** Linux o Windows, [uv](https://docs.astral.sh/uv/) y FFmpeg. Una GPU NVIDIA es
opcional: solo acelera la codificación final con NVENC. La física corre en CPU.

```sh
git clone https://github.com/TU_USUARIO/geomag-reels.git
cd geomag-reels
uv sync          # crea .venv con Python 3.13; no toca el Python del sistema
uv run pytest    # 21 tests
```

**Un protón atrapado:**

```sh
uv run python scripts/simulate_trapped_proton.py configs/proton_10MeV_L4.toml
uv run python scripts/render_trapped_proton.py configs/render_proton_L4.toml
bash scripts/encode_video.sh renders/proton_L4_frames renders/proton_L4.mp4
```

**Tres protones, tres destinos:**

```sh
uv run python scripts/simulate_three_protons.py configs/three_protons_L4.toml
uv run python scripts/render_three_protons.py configs/render_three_protons_L4.toml
bash scripts/encode_video.sh renders/three_protons_frames renders/three_protons_L4.mp4
```

- `--every 30` en cualquier render guarda un cuadro de cada 30, para revisar rápido.
- Sin GPU NVIDIA, agrega `cpu` al final de `encode_video.sh` para usar libx264.
- `bash scripts/check_hardware.sh` reporta CPU, RAM, GPU y codificadores disponibles.

**GIF para el README:** los MP4 se publican en redes y no se suben al repositorio
(el `.gitignore` los excluye). Para la galería se usa un GIF ligero:

```sh
bash scripts/make_gif.sh renders/three_protons_L4.mp4 docs/media/three_protons_L4.gif   # ~3–4 MB
```

**Tiempos de referencia** (VM de 2 núcleos, sin GPU): simulación 2–4 s, render 45–75 s,
codificación unos segundos.

**A Premiere:** importa la carpeta de PNG como secuencia de imágenes a 30 fps.

---

## Estructura

```text
geomag-reels/
├── configs/                  parámetros de simulación y de render (TOML, sin valores por defecto)
├── scripts/
│   ├── simulate_*.py         config → data/*.npz
│   ├── render_*.py           data/*.npz → renders/*_frames/*.png
│   ├── encode_video.sh       PNG → MP4 (NVENC o CPU)
│   ├── make_gif.sh           MP4 → GIF ligero para el README
│   └── check_hardware.sh
├── src/geomag/
│   ├── constants.py  units.py     constantes CODATA 2022 y conversiones relativistas
│   ├── fields.py                  campo uniforme y dipolo
│   ├── pusher.py                  integrador de Boris con paradas
│   ├── trapped.py                 lanzamiento desde el ecuador
│   ├── analytic.py  measure.py    teoría y mediciones para validar
│   ├── io.py                      TOML y .npz
│   ├── timeline.py                tiempo de video ↔ tiempo de física
│   ├── camera.py                  proyección y ocultamiento tras la Tierra
│   ├── palette.py  backdrop.py  trail.py
│   └── scene.py  scene_three.py   una escena por video
├── tests/
└── docs/media/               imágenes y GIFs de este README (lo único visual que se sube)
```

No se suben: `data/`, `renders/`, videos (`*.mp4`, `*.mov`…), proyectos y cachés de Premiere,
`.venv/` ni la caché de Numba.

Cada archivo tiene una sola responsabilidad. Las escenas comparten el fondo (`backdrop.py`) y la
estela (`trail.py`), así que un video nuevo solo escribe su propio texto y su lógica.

---

## Hoja de ruta

- [x] Integrador de Boris relativista validado
- [x] Dipolo IGRF-14 y protón atrapado
- [x] Video: *Un protón atrapado*
- [x] Video: *Tres protones, tres destinos*
- [ ] *El cono de pérdida*: abanico de ángulos de paso, unos rebotan y otros caen
- [ ] *Así se forma el cinturón de Van Allen*: cientos de partículas en paralelo
- [ ] *Electrones al este, protones al oeste*: la corriente de anillo
- [ ] *El escudo de la Tierra*: corte de Störmer por retrotrazado de antiprotones
- [ ] *Júpiter*: el mismo código con el campo joviano
- [ ] Dipolo inclinado ≈ 9° y, después, IGRF completo (Anomalía del Atlántico Sur)

---

## Referencias

- J. P. Boris (1970). *Relativistic plasma simulation: optimization of a hybrid code.* Proc. 4th Conf. Numerical Simulation of Plasmas.
- C. K. Birdsall y A. B. Langdon (1991). *Plasma Physics via Computer Simulation.* IOP.
- J.-L. Vay (2008). Simulation of beams or plasmas crossing at relativistic velocity. *Physics of Plasmas* 15, 056701.
- D. A. Hamlin et al. (1961). Mirror and azimuthal drift frequencies for geomagnetically trapped particles. *J. Geophys. Res.* 66, 1.
- M. Schulz y L. J. Lanzerotti (1974). *Particle Diffusion in the Radiation Belts.* Springer.
- C. Størmer (1955). *The Polar Aurora.* Oxford.
- IAGA, *International Geomagnetic Reference Field*, 14.ª generación (IGRF-14).

---

## Licencia

Aún sin licencia. Mientras no exista un archivo `LICENSE`, el código y los videos quedan con
todos los derechos reservados.
