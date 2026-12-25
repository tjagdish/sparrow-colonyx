#!/bin/zsh
# rebuild a scene and draw drafts: go.sh <scene> shots...
cd "$(dirname "$0")"; sc=$1; shift
uv run -q --python 3.11 --with bpy --with numpy python3 model/$sc.py 2>&1 | grep -iE "built|error|line |raise" ; uv run -q --python 3.11 --with bpy --with numpy python3 model/draft.py $sc "$@" 2>&1 | grep -E " s$|rror|line "
