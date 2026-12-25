#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../../.."
export BLENDER_USER_RESOURCES="$PWD/out/v9/transit/blender" PYTHONDONTWRITEBYTECODE=1 DEV=CPU OMP_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$BLENDER_USER_RESOURCES"
out/v5/bpy53/bin/python -u film/v9/transit/export.py
