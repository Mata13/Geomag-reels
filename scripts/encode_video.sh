#!/usr/bin/env bash
# Codifica una secuencia PNG a H.264 1080×1920 para Reels/TikTok.
# Uso: bash scripts/encode_video.sh renders/proton_L4_frames renders/proton_L4.mp4 [nvenc|cpu]
# nvenc (por omisión) usa la GPU NVIDIA; cpu usa libx264 si NVENC no está disponible.
set -euo pipefail

frames_dir=$1
output=$2
encoder=${3:-nvenc}

case "$encoder" in
    nvenc) codec=(-c:v h264_nvenc -preset p5 -rc vbr -b:v 10M -maxrate 12M -bufsize 20M) ;;
    cpu)   codec=(-c:v libx264 -preset veryfast -b:v 10M -maxrate 12M -bufsize 20M) ;;
    *)     echo "encoder debe ser nvenc o cpu" >&2; exit 2 ;;
esac

ffmpeg -y -hide_banner -loglevel warning \
    -framerate 30 -pattern_type glob -i "$frames_dir/frame_*.png" \
    "${codec[@]}" -pix_fmt yuv420p -profile:v high -movflags +faststart \
    "$output"
echo "listo: $output"
