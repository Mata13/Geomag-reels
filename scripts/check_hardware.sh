#!/usr/bin/env bash
# Reporta el hardware y las herramientas que usa geomag-reels. Solo lee; no cambia nada.
set -u

section() { printf '\n== %s ==\n' "$1"; }

section "CPU"
lscpu | grep -E 'Model name|^CPU\(s\)|Thread\(s\) per core'
grep -qw avx2 /proc/cpuinfo && echo "AVX2: sí (Numba vectoriza)" || echo "AVX2: no"

section "RAM"
free -h | head -2

section "GPU (nvidia-smi)"
if command -v nvidia-smi >/dev/null; then
    nvidia-smi --query-gpu=name,memory.total,driver_version,compute_cap --format=csv
else
    echo "nvidia-smi no encontrado (¿falta el paquete nvidia-utils?)"
fi

section "FFmpeg: codificadores NVENC"
if command -v ffmpeg >/dev/null; then
    ffmpeg -hide_banner -encoders 2>/dev/null | grep -E 'nvenc|prores' || echo "sin nvenc/prores"
else
    echo "ffmpeg no encontrado"
fi

section "Python y uv"
python3 --version 2>&1
uv --version 2>&1 || echo "uv no encontrado (sudo pacman -S uv)"

section "Disco libre en la carpeta del proyecto"
df -h "$(dirname "$0")/.." | tail -1
