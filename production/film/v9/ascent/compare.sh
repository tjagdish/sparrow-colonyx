#!/bin/zsh
# Left = v7/v8. Right = v9. Rows 1416, 1428, 1438, 1451, 1471.
set -euo pipefail
cd "${0:A:h}/../../.."
dir=out/v9/ascent
previous=out/v7/launch/1408_S17.mp4
current=out/v9/parts/1408_S17.mp4
select="select='eq(n,8)+eq(n,20)+eq(n,30)+eq(n,43)+eq(n,63)'"
views="$select,crop=3840:1600:0:280,scale=960:400:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601,setsar=1,tile=1x5:padding=4:color=black"
ffmpeg -nostdin -v error -y -threads 1 -i "$previous" -threads 1 -i "$current" -filter_complex_threads 1 \
    -filter_complex "[0:v]$views,pad=964:ih:0:0:black[before];[1:v]${views}[after];[before][after]hstack=shortest=1" \
    -frames:v 1 -threads 1 -q:v 2 "$dir/comparison.jpg"
ffmpeg -nostdin -v error -y -threads 1 -i "$current" -filter_threads 1 \
    -vf 'crop=3840:1600:0:280,scale=336:140:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601,tile=8x8:padding=4:color=black' \
    -frames:v 1 -threads 1 -q:v 2 "$dir/frames.jpg"
