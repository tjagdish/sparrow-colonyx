#!/bin/zsh
# quick small stills, tiled: peek1.sh <file.py> <shot> f,f,f
cd "$(dirname "$0")/.."; out/venv/bin/python film/$1 $2 peek $3 2>&1 | grep -E "peek [0-9]+ frames|rror|line " | grep -v luminance
cd out/film; fs=(); for f in ${(s:,:)3}; do fs+=(-i $2_look/$(printf %04d $f).png); done; n=$(( ${#fs} / 2 )); [ $n -gt 1 ] && ffmpeg -v error -y $fs -filter_complex vstack=$n look_$2.png || cp $2_look/$(printf %04d $3).png look_$2.png
