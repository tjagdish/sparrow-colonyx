#!/bin/zsh
set -e
cd "$(dirname "$0")/../.."
export BLENDER_USER_RESOURCES="$PWD/out/v5/config" PYTHONDONTWRITEBYTECODE=1
TH=7 WIDE=3840 SPP=8 ADAPT=.038 out/v5/bpy53/bin/python -u film/v5/render.py HB final 6:50 >out/v5/qc/chase_4k.log 2>&1
TH=12 WIDE=2304 SPP=11 ADAPT=.034 out/v5/bpy53/bin/python -u film/v5/render.py S11 final >out/v5/qc/blast_film.log 2>&1
