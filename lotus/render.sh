#!/usr/bin/env bash
# Ubuntu dependencies: g++ libcairo2 ffmpeg python3-numpy
set -eo pipefail
cd "$(dirname "$0")"
g++ -O3 lake.cpp -l:libcairo.so.2 -o lake
./lake | ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i - -pix_fmt yuv420p -c:v libx264 -preset veryfast -crf 17 -movflags faststart silent.mp4
python3 sounds.py
ffmpeg -loglevel error -y -i silent.mp4 -i lake.wav -c:v copy -c:a aac -b:a 160k -movflags faststart Lotus-Lake.mp4
