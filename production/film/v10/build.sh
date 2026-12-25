#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
mkdir -p out/v10/{parts,site,art,previews,clean,qc}
sed -e 's#out/v6/typography/#out/v10/art/#g' -e '/^int main(/,$d' film/v6/cinema.cpp >out/v10/lettering.h
sed -e '/^int main(/,$d' film/v9/light.cpp >out/v10/grade.h
out/v5/bpy53/bin/python -B film/v10/cues.py
clang++ -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lswscale -lavutil -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -Ifilm/v6 -Iout/v10 -Ifilm/v9 -lomp -ljpeg -lpng film/v10/print.cpp -o out/v10/composite.new
mv out/v10/composite.new out/v10/composite
