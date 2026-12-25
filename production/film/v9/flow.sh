#!/bin/zsh
set -euo pipefail
ffmpeg -v error -nostdin -threads 2 -filter_threads 1 -i out/v6/parts/1696_WI.mp4 -vf 'crop=3840:1600:0:280,scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=rgb24' -f rawvideo pipe:1 | out/v9/branches "$2" "$3"
