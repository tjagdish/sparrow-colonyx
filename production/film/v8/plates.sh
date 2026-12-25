#!/bin/zsh
set -eu
cd "${0:A:h}/../.."
for spec in "VP 2208 20" "S19 2400 16" "S21 2208 14"; do
 set -- ${=spec}
 echo "Starting $1";date
 zsh film/v8/blender.sh "$@" all >"out/v8/qc/$1.final.log" 2>&1 || { tail -10 "out/v8/qc/$1.final.log"; exit 1; }
 tail -2 "out/v8/qc/$1.final.log"
done
