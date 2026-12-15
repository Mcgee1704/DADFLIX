#!/usr/bin/env bash
# Build from outlines and generated audio only, in a new directory outside the clone.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
out=$(realpath -m "${1:?Bitte neues Zielverzeichnis angeben}")
case "$out/" in "$here/../"*|"$(dirname "$here")/"*) echo 'Bitte außerhalb des Repositorys rendern.' >&2; exit 1;; esac
mkdir "$out"
mkdir "$out/Assets" "$out/Intro" "$out/work"
cp "$here"/{ton.py,marke.py,titel.cpp,winter.h,winter.py} "$out/work/"
cd "$out/work"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1
semi=${SEMI_FONT:-$(fc-match -f '%{file}' 'Open Sans:style=SemiBold')}
bold=${BOLD_FONT:-$(fc-match -f '%{file}' 'Open Sans:style=ExtraBold')}
python3 -B marke.py
magick -size 3840x240 xc:black -fill white -gravity center -font "$semi" -pointsize 53 -kerning 11 -annotate +0+0 'TOTGESAGTE STREAMEN LÄNGER.' -depth 8 gray:slogan.gray
magick -size 3840x240 xc:black -fill white -gravity center -font "$bold" -pointsize 154 -kerning 27 -annotate +0+0 'KIDS' -depth 8 gray:kids.gray
g++ -std=c++17 -fopenmp -O3 -march=native -ffast-math titel.cpp -o titel
python3 -B ton.py
render(){
  local suffix=$1 music=$2 kind=$3
  ./titel "$kind" 3840 | ffmpeg -y -hide_banner -loglevel error -nostdin -filter_threads 1 -f rawvideo -pix_fmt rgb24 -s 3840x2160 -framerate 25 -i pipe:0 -i "$music.wav" \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset veryfast -profile:v high -level:v 5.1 -crf 15 -maxrate 24M -bufsize 28M -threads 3 -g 25 -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 256k -movflags +faststart -metadata title="DADFLIX$suffix" "../Intro/DADFLIX$suffix-4K.mp4"
  ffmpeg -y -hide_banner -loglevel error -nostdin -filter_threads 1 -threads 2 -i "../Intro/DADFLIX$suffix-4K.mp4" -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -crf 15 -preset veryfast -profile:v high -level:v 4.1 -g 25 -threads 3 -c:a copy -movflags +faststart "../Intro/DADFLIX$suffix-HD.mp4"
  echo "DADFLIX$suffix fertig"
}
render '' dadflix 0
render '-Kids' kids 1

python3 -B winter.py
