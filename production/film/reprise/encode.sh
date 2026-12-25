#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-5}
shot=$2
name=$(basename $(grep "_$shot.mp4'" out/v9/site/edit.txt | cut -d"'" -f2))
dest=out/reprise/parts/$name
source=out/v9/site/$(grep "_$shot.mp4'" out/v9/site/edit.txt | cut -d"'" -f2)
n=$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$source")
raw=(ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0)
function frames_reprise(){
 if [[ "$1" == blast && "$shot" == S11 ]] || [[ "$1" == story && "$shot" != S22 ]] || [[ "$1" == newyork || "$1" == lantern || "$1" == reactor ]]; then
   out/reprise/$1 "$shot" "$2" "$3"
 else
   ffmpeg -v error -nostdin -threads 2 -filter_threads 1 -i "$source" -vf "trim=start_frame=${2}:end_frame=${3},crop=3840:1600:0:280,scale=in_color_matrix=bt709,format=rgb24" -f rawvideo - | out/reprise/$1 "$shot" "$2" "$3"
 fi
}
if (( $# > 2 )); then
 for f in "${@:3}"; do
  frames_reprise $1 $f $(($f+1)) | "${raw[@]}" -vf 'scale=1200:500:flags=lanczos' -frames:v 1 -q:v 2 "out/reprise/qc/$shot-$f.jpg"
 done
else
 frames_reprise $1 0 $n | "${raw[@]}" -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' \
    -c:v libx264 -pix_fmt yuv420p -preset fast -crf 12 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 3 -maxrate 82M -bufsize 94M \
    -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0:scenecut=0' \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$dest.build.mp4"
 test "$n" = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$dest.build.mp4")"
 mv "$dest.build.mp4" "$dest"
 date;ls -lh "$dest"
fi
