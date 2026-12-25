#!/bin/zsh
set -eu
cd "${0:A:h}/../../.."
d=out/v9/opening
mkdir -p "$d"/{render,qc} out/v9/parts
flags=(-std=c++17 -O3 -ffast-math -Wno-return-type -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -lomp -ljpeg -lpng)
clang++ "${flags[@]}" film/v9/opening/residual.cpp -o "$d"/residual
# Keep all original motion and mattes for the four captions.
sed -n '/^struct Reveal{/,/^};/p' film/v6/cinema.cpp | \
  sed -e 's/vector<Pixel>/vector<V>/g' -e 's/Pixel\&c=/V\&c=/g' -e 's/vec(c)/c/g' -e 's/c=rgb(/c=(/g' > "$d"/float-reveal.inc
cat > "$d"/reveal.inc <<'HEADER'
#define main earlier
#include "cinema.cpp"
#undef main
#include "float-reveal.inc"
HEADER
clang++ "${flags[@]}" -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -I"$d" -lswscale -lavutil film/v9/opening/grade.cpp -o "$d"/grade
