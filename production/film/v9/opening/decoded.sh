#!/bin/zsh
set -eu -o pipefail
cd "${0:A:h}/../../.."
d=out/v9/opening/qc
# Build a matched sheet directly from both AVC files. No intermediate grading.
{
   for p in out/v7/opening/0000_A1.mp4 out/v9/parts/0000_A1.mp4;do
    ffmpeg -v error -nostdin -threads 1 -filter_threads 1 -i "$p" -an \
     -vf "select='eq(n,103)+eq(n,181)+eq(n,184)+eq(n,201)+eq(n,239)',crop=3840:1600:0:280,scale=720:300:flags=area:in_color_matrix=bt709:out_color_matrix=bt709,tile=1x5:padding=2" \
      -fps_mode vfr -frames:v 1 -threads 1 -pix_fmt yuv420p -f rawvideo pipe:1
   done
} | ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format yuv420p -video_size 720x1508 -colorspace bt709 -color_range tv -i pipe:0 \
  -vf "tile=2x1:padding=2,scale=iw:ih:in_color_matrix=bt709:out_color_matrix=bt601" -fps_mode vfr -frames:v 1 -threads 1 -q:v 1 "$d"/decoded.jpg
