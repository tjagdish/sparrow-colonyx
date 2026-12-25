#!/bin/zsh
# A silent comparison at original speed. Previous cut on top.
set -euo pipefail
cd "${0:A:h}/../.."
d=out/reprise/qc
printf '' >"$d/clips.txt"
for span in 256-384 832-1024 1024-1280 1408-1472 1728-1920 2111-2304; do
  a=${span%-*}
  n=$((${span#*-} - a))
  seek=$(awk -v f="$a" 'BEGIN{printf "%.9f", f/24}')
  ffmpeg -v error -nostdin -y -filter_threads 1 -filter_complex_threads 1     -ss "$seek" -threads 2 -i out/v9/site/Sparrow-4K.mp4     -ss "$seek" -threads 2 -i out/reprise/site/Sparrow-4K.mp4     -filter_complex "[0:v]crop=3840:1600,scale=1536:640:flags=lanczos,pad=1536:644:0:0:black[a];[1:v]crop=3840:1600,scale=1536:640:flags=lanczos[b];[a][b]vstack=shortest=1" -frames:v "$n" -an -threads 3 -preset veryfast -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$d/$span.mp4"
  test "$n" = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$d/$span.mp4")"
  echo "file '$span.mp4'" >>"$d/clips.txt"
done
ffmpeg -nostdin -y -v error -f concat -i "$d/clips.txt" -c copy -movflags +faststart "$d/Sparrow-Comparison.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$d/Sparrow-Comparison.mp4"
