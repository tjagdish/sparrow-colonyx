#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3}
case "$1" in
 S03) start=384;n=128;j=0;;
 MW) start=1728;n=32;j=0;;
 SP) start=1760;n=32;j=0;;
 SH) start=512;n=64;j=0;;
 S06) start=576;n=92;j=0;;
 S12) start=960;n=64;j=0;;
 S14) start=1024;n=152;j=26;;
 S13) start=1176;n=104;j=0;;
 S19) echo 'For S19 use film/v10/orbit.sh' >&2; exit 2;;
 *) echo 'Choose S03, SH, S06, S12, S14, S13, MW or SP' >&2; exit 2;;
esac
name="$(printf %04d $start)_$1"
dest=out/v10/parts/$name
function sparrow_lightframes(){
  if [[ "$1" == S06 ]];then
    if (( $3==1 && $2<640 ));then
       out/v10/dawn S06 3840 ${RES:-2304} pipe "$(($2-start))" | out/v10/composite S06 "$2" "$2" -576
    elif (( $3==92 ));then
       out/v10/dawn S06 3840 ${RES:-2304} stream | out/v10/composite S06 576 667 -576
    else
       out/v10/composite S06 "$2" "$2" -576
    fi
  else
    out/v10/composite "$1" "$2" "$(( $2+$3-1 ))" "$(( j-start ))"
  fi
}
raw=(ffmpeg -hide_banner -loglevel error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0)
if (( $# > 1 )); then
  for f in "${@:2}";do
    sparrow_lightframes $1 $f 1 | "${raw[@]}" -vf 'scale=960:400:flags=lanczos,format=yuvj420p' -threads 1 -frames:v 1 -q:v 2 "out/v10/qc/$1-$f.jpg"
  done
else
  date
  sparrow_lightframes $1 $start $n | "${raw[@]}" -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' \
    -c:v libx264 -pix_fmt yuv420p -preset fast -crf 12 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 3 -maxrate 82M -bufsize 94M \
    -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0:scenecut=0' \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$dest.build.mp4"
  test "$n" = "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$dest.build.mp4")"
  mv "$dest.build.mp4" "$dest.mp4"
  date;ls -lh "$dest.mp4"
fi
