#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -lomp -ljpeg -lpng film/v9/branches.cpp -o out/v9/branches
zsh film/v9/vision.sh film/v9/measure.py
zsh film/v9/batch.sh WI
