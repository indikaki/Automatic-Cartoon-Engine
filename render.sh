#!/usr/bin/env bash
set -euo pipefail
g++ -O2 render.cpp -o renderer $(pkg-config --cflags --libs cairo)
./renderer "${1:-300}" | ffmpeg -y -f rawvideo -pixel_format bgra -video_size 1920x1080 -framerate 30 -i - -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p cartoon.mp4
