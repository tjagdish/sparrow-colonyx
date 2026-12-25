#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
mkdir -p out/v9/{parts,qc}
# Import the v6 lettering compositor, leaving both earlier executables untouched.
sed '/^int main(/,$d' film/v6/cinema.cpp > out/v9/lettering.h
clang++ -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lswscale -lavutil -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -Ifilm/v6 -Iout/v9 -lomp -ljpeg -lpng film/v9/light.cpp -o out/v9/light.tmp
mv out/v9/light.tmp out/v9/light
