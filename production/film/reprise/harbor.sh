#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
python3 film/reprise/harbor.py
sed -n '/^clang++/p' film/v9/build.sh |sed 's#film/v9/light.cpp -o out/v9/light.tmp#-Ifilm/v9 -Ifilm/reprise out/reprise/newyork.cpp -o out/reprise/newyork#' | zsh -e
zsh film/reprise/encode.sh newyork NY "$@"
