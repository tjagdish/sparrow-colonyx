#!/bin/zsh
set -e
cd "$(dirname "$0")/../.."
extra=()
if [[ "$1" = cinema ]]; then extra=(-I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lswscale -lavutil); fi
clang++ "$extra[@]" -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -lomp -ljpeg -lpng "film/v5/$1.cpp" -o "out/v5/$1.build"
mv -f "out/v5/$1.build" "out/v5/$1"
