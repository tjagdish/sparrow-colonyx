#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
d=out/reprise
sed -e '/^int main/i\
#include "suspension.h"
' -e 's/grade(buffer,f);/grade(buffer,f); slings(buffer,f);/' film/v9/opening/grade.cpp > "$d/air.cpp"
clang++ -std=c++17 -O3 -ffast-math -Wno-return-type -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include -L/opt/homebrew/opt/libomp/lib -I/opt/homebrew/include -L/opt/homebrew/lib -Ifilm/v5 -lomp -ljpeg -lpng -I/opt/homebrew/opt/ffmpeg/include -L/opt/homebrew/opt/ffmpeg/lib -Iout/v9/opening -Ifilm/reprise -lswscale -lavutil "$d/air.cpp" -o "$d/air"
export OMP_NUM_THREADS=2
if [[ $# -gt 0 ]]; then
for k in "$@"; do
 "$d/air" "$k" "$((k+1))" | ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format yuv420p -video_size 3840x2160 -framerate 24 -colorspace bt709 -color_range tv -i pipe:0 -vf "crop=3840:1600,scale=1200:500" -q:v 2 -frames:v 1 "$d/qc/air-$k.jpg"
done
exit 0
fi
ffmpeg -v error -y -nostdin -i out/v9/parts/0000_A1.mp4 -map 0:v -frames:v 173 -c copy "$d/stem.mp4"
"$d"/air 173 256 | ffmpeg -hide_banner -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format yuv420p -video_size 3840x2160 -framerate 24 -colorspace bt709 -color_range tv -i pipe:0 \
  -vf setsar=1 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 13 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 2 \
  -x264-params "rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$d"/rise.mp4
printf "file 'stem.mp4'\nfile 'rise.mp4'\n" > "$d/air.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$d/air.txt" -map 0:v -c copy -bsf:v 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000' -video_track_timescale 24000 -movflags +faststart "$d/a1.mp4"
test 256 = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$d/a1.mp4")"
mv "$d/a1.mp4" "$d/parts/0000_A1.mp4"
