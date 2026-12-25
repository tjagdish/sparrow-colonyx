#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
dir=out/v8
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -Ifilm/v6 -lomp -ljpeg -lpng film/v8/$1.cpp -o $dir/$1.build
mv $dir/$1.build $dir/$1
