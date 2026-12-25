#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
export OMP_NUM_THREADS=3
d=out/reprise
if [[ $# -gt 0 ]]; then
 "$d/emblem" "$@" | ffmpeg -v error -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0 -vf 'scale=644:-2,tile=2x4' -frames:v 1 -q:v 2 "$d/qc/tail.jpg"
 exit 0
fi
ffmpeg -v error -y -nostdin -i out/v7/finale/1920_S22.mp4 -map 0:v -frames:v 191 -c copy "$d/open-title.mp4"
"$d/emblem" | ffmpeg -hide_banner -loglevel error -nostdin -y -filter_threads 2 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0 -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' -c:v libx264 -pix_fmt yuv420p -preset fast -crf 13 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 2 -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$d/close-title.mp4"
printf "file 'open-title.mp4'\nfile 'close-title.mp4'\n" >"$d/title.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$d/title.txt" -map 0:v -c copy -bsf:v 'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000' -video_track_timescale 24000 -movflags +faststart "$d/title.mp4"
test 384 = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$d/title.mp4")"
mv "$d/title.mp4" "$d/parts/1920_S22.mp4"
