#!/bin/zsh
set -eu -o pipefail
cd "${0:A:h}/../../.."
d=out/v9/opening
export OMP_NUM_THREADS=1
output=${1:-compare}
shift
(( $# )) || exit 1
frames=("$@")
for f in "${frames[@]}"; do
   for prev in out/v7/opening "$d"; do
      "$prev"/grade "$f" "$((f+1))"
   done
done | ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format yuv420p -video_size 3840x2160 -framerate 24 -colorspace bt709 -color_range tv -i pipe:0 \
 -vf "crop=3840:1600:0:280,scale=816:340:flags=area:in_color_matrix=bt709,tile=2x${#frames}:padding=2" -fps_mode vfr -frames:v 1 -threads 1 -q:v 1 "$d/qc/$output.jpg"
