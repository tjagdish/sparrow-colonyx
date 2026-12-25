#!/bin/zsh
set -e
cd "${0:A:h}/../.."
export BLENDER_USER_RESOURCES="$PWD/out/v5/config" PYTHONDONTWRITEBYTECODE=1
export NP=1
if [[ "$1" == proof ]]; then
  TH=9 WIDE=960 SPP=6 ADAPT=.042 out/v5/bpy53/bin/python -u film/v6/render.py S11 test 0,7,18,24,31,39 > out/v6/qc/bustest.log 2>&1
else
  TH=10 WIDE=2304 SPP=14 ADAPT=.03 out/v5/bpy53/bin/python -u film/v6/render.py S11 final >out/v6/qc/bus.log 2>&1
fi
