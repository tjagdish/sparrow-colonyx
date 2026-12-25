#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../.."
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3}
case "$1" in
 NY) start=256;n=128;j=0;version=6;;
 HB) start=876;n=44;j=6;version=6;;
 S11) start=920;n=40;j=0;version=6;;
 S12) start=960;n=64;j=0;version=6;;
 S14) start=1024;n=152;j=26;version=6;;
 WI) start=1696;n=32;j=4;version=6;;
 S13) start=1176;n=104;j=0;version=7;;
 S19) echo 'For S19 use film/v9/transit/orbit.sh' >&2; exit 2;;
 *) echo 'Choose NY, HB, S11, S12, S14, WI or S13' >&2; exit 2;;
esac
name="$(printf %04d $start)_$1"
dest=out/v9/parts/$name
function sparrow_lightframes(){
  if [[ $1 == S13 ]]; then
    SS=2 VF=3 out/v9/pad 3840 13 stream "$(($2-1176))" "$(($2+$3-1176))"
  elif [[ $1 == WI ]]; then
    zsh film/v9/flow.sh "$1" "$2" "$3"
  else
    out/v9/light "$1" "$2" "$(( $2+$3-1 ))" "$(( j-start ))"
  fi
}
raw=(ffmpeg -hide_banner -loglevel error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0)
if (( $# > 1 )); then
  ref=out/v$version/parts/$name.mp4
  [[ $version != 7 ]] || ref=out/v7/launch/$name.mp4
  for f in "${@:2}"; do
    sparrow_lightframes $1 $f 1 | "${raw[@]}" -threads 1 -ss "$(( ($f-$start)/24.0 ))" -i "$ref" -filter_complex_threads 1 -filter_complex '[1:v]crop=3840:1600:0:280,scale=1152:480:flags=lanczos:in_color_matrix=bt709,format=rgb24[a];[0:v]scale=1152:480:flags=lanczos,format=rgb24[b];[a][b]vstack=shortest=1' -frames:v 1 -q:v 2 "out/v9/qc/$1-$f.jpg"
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
