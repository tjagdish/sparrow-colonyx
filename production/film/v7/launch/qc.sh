#!/bin/zsh
set -euo pipefail
cd "${0:A:h}/../../.."
dir=out/v7/launch
for i in $@; do
    file=( "$dir"/*_S${i}.mp4 )
    f=$file[1]
    ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames,pix_fmt,color_space,color_range,r_frame_rate,time_base,width,height,sample_aspect_ratio,profile,level,duration -of csv=p=0 $f
    where='eq(n,3)+eq(n,19)+eq(n,37)+eq(n,61)'
    if [[ "$i" == 13 ]]; then where='eq(n,4)+eq(n,36)+eq(n,70)+eq(n,101)'; fi
    ffmpeg -nostdin -loglevel error -threads 1 -filter_threads 1 -y -i "$f" -vf "crop=3840:1600,scale=528:220,signalstats,metadata=print:file=$dir/stats$i.txt,select='$where',tile=2x2" -threads 1 -q:v 2 -fps_mode passthrough -update 1 $dir/qc$i.jpg
    expected=64
    if [[ "$i" == 13 ]]; then expected=104; fi
    awk -F '=' -v count=$expected '/YDIF=/{ if(n>0){if ($2<0.00001) dup++; if ($2>peak) {peak=$2; k=n} } n++ } END {printf "decoded %d frames, %d identical neighbors, largest mean absolute luma change %.3f at frame %d\n",n,dup,peak,k; if (n!=count || dup>0) exit 9}' "$dir/stats$i.txt"
    awk -F '=' '/YAVG/{ if(n>0){ d=$2-y; if(d<0) d=-d; if(d>high){ high=d; k=n } } y=$2; n++ } END {print "largest mean luma change",high,"at frame",k}' "$dir/stats$i.txt"
done
