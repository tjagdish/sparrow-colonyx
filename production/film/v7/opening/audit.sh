#!/bin/zsh
set -eu -o pipefail
cd "${0:A:h}/../../.."
d=out/v7/opening
export OMP_NUM_THREADS=1
python3 -B film/v7/opening/validate.py
for pair in v6:out/v6/parts/0000_A1.mp4 v7:$d/0000_A1.mp4; do
  name=${pair%:*}
  movie=${pair#*:}
  ffmpeg -v error -threads 1 -filter_threads 1 -i "$movie" -an -vf 'crop=3840:1600:0:280,extractplanes=y' -pix_fmt gray -threads 1 -f rawvideo pipe:1 |
      "$d"/residual pipe 1 255 1 > "$d"/qc/"$name".csv
  print "$name decoded"
done
python3 film/v7/opening/report.py
out/venv/bin/python -B film/v7/opening/probe.py
