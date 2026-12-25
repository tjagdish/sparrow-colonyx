#!/bin/zsh
# From walk, run with film/v6/finale/encode.sh. The master is replaced only after full decode and QC.
set -eu
set -o pipefail
cd "${0:A:h}/../../.."
export OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
d=out/v6/finale
film/v6/finale/build.sh
out/venv/bin/python -B film/v6/finale/plates.py
out/venv/bin/python -B film/v6/finale/resources.py
"$d/title" | ffmpeg -hide_banner -loglevel error -nostdin -y -filter_threads 2 -f rawvideo -pixel_format rgb24 -s 3840x1600 -r 24 -i pipe:0 -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1' -c:v libx264 -pix_fmt yuv420p -preset fast -crf 13 -profile:v high -level:v 5.1 -g 48 -bf 3 -threads 2 -x264-params 'rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0' -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 24000 -fps_mode passthrough -an "$d/1920_S22.building.mp4"
out/venv/bin/python -B film/v6/finale/verify.py "$d/1920_S22.building.mp4"
mv -f "$d/1920_S22.building.mp4" "$d/1920_S22.mp4"
