#!/bin/zsh
set -eu
cd "${0:A:h}/../../.."
d=out/v7/finale
mkdir -p "$d"
clang++ -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lswscale -lavutil -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -lomp -ljpeg -lpng "film/v7/finale/title.cpp" -o "$d/title.build"
mv -f "$d/title.build" "$d/title"
