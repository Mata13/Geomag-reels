#!/usr/bin/env bash
# Convierte un MP4 en un GIF ligero para el README (300 px de ancho, 10 fps, ~3 MB por 15 s).
# Uso: bash scripts/make_gif.sh renders/proton_L4.mp4 docs/media/proton_L4.gif
set -euo pipefail

input=$1
output=$2

# Paleta propia del video (96 colores) y tramado ordenado: GIF pequeño sin bandas fuertes.
ffmpeg -y -hide_banner -loglevel warning -i "$input" \
    -vf "fps=10,scale=300:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
    "$output"

size_mb=$(du -m "$output" | cut -f1)
echo "listo: $output (${size_mb} MB)"
if [ "$size_mb" -gt 10 ]; then
    echo "aviso: pasa de 10 MB; recorta el video o baja fps/ancho" >&2
fi
