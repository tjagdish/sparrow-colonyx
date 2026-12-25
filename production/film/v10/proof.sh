#!/bin/zsh
# Run after the final encodes. Never promote a workprint to the website.
set -euo pipefail
cd "${0:A:h}/../.."
[[ out/v10/parts/0576_S06.mp4 -nt out/v10/S062304/0063.png && -s out/v10/S062304/0063.png && -s out/v10/ascent/luma.csv ]]
[[ $(find out/v10/S062304 -name '*.png' -type f -size +1k |wc -l) -eq 64 ]]
python3 -Bu film/v10/assemble.py
python3 -Bu film/v10/test_cut.py
out/v5/bpy53/bin/python -Bu film/v10/smooth.py
out/v5/bpy53/bin/python -Bu film/v10/light.py
shasum -a 256 out/v10/site/Sparrow-4K.mp4 > out/v10/qc/master.sha256
cat out/v10/qc/master.sha256
