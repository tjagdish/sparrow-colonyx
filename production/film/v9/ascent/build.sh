#!/bin/zsh
# S17 only. Reuse the Blender mesh, 3-D camera, geometry, lenses and exposure
# from launch, replacing the cloud transport and the material/sky integration.
set -eu
cd "${0:A:h}/../../.."
src=film/v9/ascent
out=out/v9/ascent
mkdir -p "$out"
sed -e "s@\.\./v5/cinema.cpp@cinema.cpp@" -e "/^int main/,$ d" film/v6/cinema.cpp > "$out/letter.h"
{
  sed '/^void shot(/,$d' film/v7/launch/portrait.cpp
  echo '#include "ascent.h"'
  sed -n '/^inline float filmic/,$p' film/v7/launch/portrait.cpp | sed -e 's@geometry();dawn();@geometry();ascent::hull();dawn();@' -e 's@out/v7/launch/v%d_@out/v9/ascent/v%d_@' -e 's@cut=atoi(argv\[2\]);@cut=atoi(argv[2]); assert(cut==17);@'
} > "$out/source.cpp"
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp \
  -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib \
  -I"$src" -Ifilm/v5 -Ifilm/v6 -Ifilm/v7/launch -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib \
  -lomp -ljpeg -lpng -lswscale -lavutil "$out/source.cpp" -o "$out/ascent.build"
mv "$out/ascent.build" "$out/ascent"
