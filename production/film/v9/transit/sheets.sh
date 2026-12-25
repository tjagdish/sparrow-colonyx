#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../../.."
before=out/v8/space/1792_S21.mp4
after=out/v9/parts/1792_S21.mp4
dir=out/v9/transit
filters="select='eq(n,0)+eq(n,56)+eq(n,85)+eq(n,117)',crop=3840:1600:0:280,scale=864:360:flags=lanczos,tile=1x4:padding=3"
detail="select='eq(n,53)+eq(n,58)+eq(n,62)',crop=836:442:1052:904,tile=1x3:padding=4"
for kind in comparison detail; do
    if [[ "$kind" == detail ]];then filters="$detail";fi
    ffmpeg -loglevel error -nostdin -y -filter_complex_threads 1 -threads 1 -i "$before" -threads 1 -i "$after" \
       -filter_complex "[0:v]${filters}[left];[1:v]${filters}[right];[left][right]hstack=inputs=2" \
       -q:v 1 -frames:v 1 -threads 1 "$dir/$kind.jpg"
done
