#!/bin/zsh
set -eu
cd "${0:A:h}/../../.."
dir=out/v7/launch
mkdir -p $dir/steam
sed -e "s@\.\./v5/cinema.cpp@cinema.cpp@" -e "/^int main/,$ d" film/v6/cinema.cpp > "$dir/letter.h"
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Iout/v7/launch -Ifilm/v5 -Ifilm/v6 -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lomp -ljpeg -lpng -lswscale -lavutil film/v7/launch/$1.cpp -o $dir/$1.build
mv $dir/$1.build $dir/$1
