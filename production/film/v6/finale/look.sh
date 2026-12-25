#!/bin/zsh
set -eu
set -o pipefail
cd "${0:A:h}/../../.."
d=out/v6/finale
export OMP_NUM_THREADS=1
"$d/title" 7 35 55 79 117 160 204 238 273 310 334 353 | ffmpeg -v error -threads 1 -filter_threads 1 -y -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i - -vf 'scale=744:310:flags=lanczos,tile=2x6' -frames:v 1 -q:v 2 "$d/proof.jpg"
