#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
python3 -B film/v10/space.py
OMP_NUM_THREADS=5 out/v10/dawn S06 1440 1104 0 28 55 63
ffmpeg -y -v error -pattern_type glob -i 'out/v10/qc/bow-*.png' -vf 'scale=720:-2,tile=2x2' -frames:v 1 -q:v 2 out/v10/qc/dawn.jpg
