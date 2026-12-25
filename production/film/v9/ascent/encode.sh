#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../../.."
dir=out/v9/ascent
mkdir -p "$dir" out/v9/parts
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3}
export VF=${VF:-2}
export SS=2
date
"$dir/ascent" 3840 17 stream | ffmpeg -v error -nostdin -y -filter_threads 1 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0 \
    -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' \
    -c:v libx264 -pix_fmt yuv420p -preset fast -crf 12 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 2 -maxrate 82M -bufsize 94M \
    -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0:scenecut=0' \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$dir/ascent.build.mp4"
python3 -B film/v9/ascent/check.py "$dir/ascent.build.mp4"
mv "$dir/ascent.build.mp4" out/v9/parts/1408_S17.mp4
date
ls -lh out/v9/parts/1408_S17.mp4
