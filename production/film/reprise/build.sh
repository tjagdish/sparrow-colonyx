#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
mkdir -p out/reprise/{parts,qc,previews,site,art}
sed '/^int main(/,$d' film/v6/cinema.cpp | sed 's#out/v6/typography/#out/reprise/art/#' >out/reprise/lettering.h
sed '/^int main(/,$d' film/v9/light.cpp >out/reprise/grade.h
clang++ -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lswscale -lavutil -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -Ifilm/v6 -Ifilm/v9 -Iout/reprise -lomp -ljpeg -lpng film/reprise/$1.cpp -o out/reprise/$1.new
mv out/reprise/$1.new out/reprise/$1
