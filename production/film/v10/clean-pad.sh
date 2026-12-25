#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
mkdir -p out/v10/{parts,site,art,previews,clean,qc}
[[ -f out/v9/pad.cpp ]] || python3 -B film/v9/pad.py
sed -e 's#out/v9/qc/#out/v10/clean/#g' out/v9/pad.cpp > out/v10/pad.cpp
clang++ -std=c++17 -O3 -ffast-math -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Iout/v7/launch -Ifilm/v5 -Ifilm/v6 -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -lomp -ljpeg -lpng -lswscale -lavutil -Ifilm/v7/launch out/v10/pad.cpp -o out/v10/pad
export OMP_NUM_THREADS=6 SS=2 VF=3
frames=()
for i in 0 20 54 90 {1..103};do
 if (( ${frames[(Ie)$i]} == 0 )) && [[ ! -s out/v10/clean/pad13_$(printf %03d $i).png ]];then frames+=($i);fi
done
if (( ${#frames} ));then out/v10/pad 3840 13 "${frames[@]}";fi
