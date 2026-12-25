#!/bin/zsh
set -eu -o pipefail
cd "${0:A:h}/../../.."
d=out/v9/opening
export OMP_NUM_THREADS=1
python3 -B film/v9/opening/validate.py
# Reuse only the baseline measured from these exact v7 bytes.
if [[ "$(shasum -a 256 out/v7/opening/0000_A1.mp4 | cut -f1 -d ' ')" == 1d31933170ea7d6cb942391d8aac7cc538b4004e8f2d19aff82780fdbcefd203 && -s out/v7/opening/qc/v7.csv ]]; then
   cp out/v7/opening/qc/v7.csv "$d"/qc/v7.csv
else
   ffmpeg -v error -threads 1 -filter_threads 1 -i out/v7/opening/0000_A1.mp4 -an -vf 'crop=3840:1600:0:280,extractplanes=y' -pix_fmt gray -threads 1 -f rawvideo pipe:1 |
       "$d"/residual pipe 1 255 1 > "$d"/qc/v7.csv
fi
ffmpeg -v error -xerror -threads 1 -filter_threads 1 -i out/v9/parts/0000_A1.mp4 -an -vf 'crop=3840:1600:0:280,extractplanes=y' -pix_fmt gray -threads 1 -f rawvideo pipe:1 |
    "$d"/residual pipe 1 255 1 > "$d"/qc/v9.csv
python3 -B film/v9/opening/report.py
out/v5/bpy53/bin/python -B film/v9/opening/probe.py
