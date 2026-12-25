#!/bin/zsh
# Silent upper/lower comparison. Each excerpt has the exact same 24 fps timebase.
set -euo pipefail
cd "${0:A:h}/../.."
keep="between(n,384,667)+between(n,960,1279)+between(n,1408,1599)+between(n,1728,1815)"
screen="select='$keep',setpts=N/(24*TB),crop=3840:1600:0:280,scale=1920:800:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1"
ffmpeg -xerror -nostdin -threads 2 -v error -y -i out/v9/site/Sparrow-4K.mp4 -threads 2 -i out/v10/site/Sparrow-4K.mp4 -filter_complex_threads 2 \
-filter_complex "[0:v]$screen,pad=1920:804:0:0:color=0x302C28[top];[1:v]${screen}[bottom];[top][bottom]vstack=shortest=1[video]" \
-map '[video]' -an -pix_fmt yuv420p -c:v libx264 -threads 4 -preset veryfast -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart out/v10/qc/Sparrow-Comparison.mp4
ffprobe -v error -show_entries stream=nb_frames,duration,width,height,avg_frame_rate -of csv=p=0 out/v10/qc/Sparrow-Comparison.mp4
ffmpeg -nostdin -xerror -v error -threads 2 -i out/v10/qc/Sparrow-Comparison.mp4 -f null -

test 884 = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 out/v10/qc/Sparrow-Comparison.mp4)"
