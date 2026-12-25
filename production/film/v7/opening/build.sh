#!/bin/zsh
set -eu
cd "${0:A:h}/../../.."
mkdir -p out/v7/opening/{render,qc}
clang++ -std=c++17 -O3 -ffast-math -Wno-return-type -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -lomp -ljpeg -lpng film/v7/opening/residual.cpp -o out/v7/opening/residual
# Reuse the same caption compositor on unclipped floating-point colors.
sed -n '/^struct Reveal{/,/^};/p' film/v6/cinema.cpp | \
  sed -e 's/vector<Pixel>/vector<V>/g' -e 's/Pixel\&c=/V\&c=/g' -e 's/vec(c)/c/g' -e 's/c=rgb(/c=(/g' > out/v7/opening/float-reveal.inc
cat > out/v7/opening/reveal.inc <<'HEADER'
#define main earlier
#include "cinema.cpp"
#undef main
#include "float-reveal.inc"
HEADER
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -Ifilm/v5 -Iout/v7/opening -lswscale -lavutil -lomp -ljpeg -lpng film/v7/opening/grade.cpp -o out/v7/opening/grade
