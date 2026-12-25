#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
test $(ls out/reprise/rabbit/1440-*.png | wc -l) = 32
zsh film/reprise/encode.sh story S12
python3 -B film/reprise/projection.py final
python3 -B film/reprise/test_cut.py
