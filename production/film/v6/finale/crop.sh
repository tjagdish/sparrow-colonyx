#!/bin/zsh
set -eu
set -o pipefail
cd "${0:A:h}/../../.."
d=out/v6/finale
export OMP_NUM_THREADS=1
"$d/title" 55 74 79 87 95 140 | ffmpeg -v error -threads 1 -filter_threads 1 -y -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i - -vf 'crop=560:380:460:560,tile=2x3' -frames:v 1 "$d/detail.png"
