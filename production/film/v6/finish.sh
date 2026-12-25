#!/bin/zsh
# Run from walk when all the plates, parts and finale have been prepared.
set -eu
set -o pipefail
cd "${0:A:h}/../.."
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=3 ENC=4 VECLIB_MAXIMUM_THREADS=1
typeset -r py=out/venv/bin/python
typeset -r lib=film/v6
typeset -r qc=out/v6/qc
"$py" -B "$lib/script_check.py"
"$py" -Bu "$lib/film.py" make S11
"$py" -B "$lib/passing.py" --movie
"$py" -B "$lib/monitor.py" crossing
"$py" -Bu "$lib/film.py" join
"$py" -Bu "$lib/film.py" check | tee "$qc/full-check.log"
"$py" -B "$lib/decoded.py"
"$py" -B "$lib/compare.py" --threads 4
