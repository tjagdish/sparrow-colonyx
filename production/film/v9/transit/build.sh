#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../../.."
dir=out/v9/transit
mkdir -p "$dir" out/v9/parts
engine=${1:-transit}
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -Ifilm/v6 -Ifilm/v8 -lomp -ljpeg -lpng film/v9/transit/$engine.cpp -o "$dir/$engine.build"
mv "$dir/$engine.build" "$dir/$engine"
