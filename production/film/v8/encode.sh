#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
case "$1" in
 VP) start=1472; n=64; res=2208; engine=photograph ;;
 S19) start=1536; n=64; res=2400; engine=photograph ;;
 LP) start=1600; n=64; res=0; engine=ring ;;
 S21) start=1792; n=128; res=2208; engine=ring ;;
esac
file="out/v8/space/${start}_$1"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3}
echo "Encoding $1"; date
out/v8/$engine "$1" 3840 "$res" stream | ffmpeg -hide_banner -loglevel error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0 \
 -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' \
 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 12 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 3 \
 -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0:scenecut=0' \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$file.build.mp4"
test "$n" = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$file.build.mp4")"
mv "$file.build.mp4" "$file.mp4"
date; ls -lh "$file.mp4"
