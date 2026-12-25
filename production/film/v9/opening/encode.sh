#!/bin/zsh
set -eu -o pipefail
cd "${0:A:h}/../../.."
d=out/v9/opening
# The incoming YUV already uses Rec.709 limited range. Explicit input flags
# prevent an implicit second color conversion in recent FFmpeg versions.
OMP_NUM_THREADS=1 "$d"/grade | ffmpeg -hide_banner -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format yuv420p -video_size 3840x2160 -framerate 24 -colorspace bt709 -color_range tv -i pipe:0 \
  -vf setsar=1 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 13 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 2 \
  -x264-params "rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0" \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$d"/building.mp4
[[ "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$d"/building.mp4)" == 256 ]]
mv "$d"/building.mp4 out/v9/parts/0000_A1.mp4
