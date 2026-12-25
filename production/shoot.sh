#!/bin/zsh
# all faces, the two you see first at the front of the queue: shoot.sh <size> <samples>
cd "$(dirname "$0")"; mkdir -p out/faces
one() { uv run -q --python 3.11 --with bpy --with numpy python3 model/shoot.py "$@" 2>&1 | grep --line-buffered -E " s$|rror|line " }
one dome $1 $2 pz; one tower $1 $2 pz; one dome $1 $2 px,nx,ny,py,nz; one tower $1 $2 px,nx,ny,py,nz; echo done
