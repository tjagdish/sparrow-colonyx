"""Verify the exact H.264 configuration and display timeline at the splice."""
from pathlib import Path
import json,subprocess as sp
d=Path("out/v9/parts")
ref=Path("out/v7/opening/0000_A1.mp4")
new=d/"0000_A1.mp4"
def probe(path):
    return json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-show_packets",
        "-show_entries","stream=width,height,codec_name,profile,pix_fmt,level,nb_frames,time_base,r_frame_rate,duration_ts,extradata_hash,color_range,color_space,color_primaries,color_transfer,chroma_location,sample_aspect_ratio:packet=pts",
        "-show_data_hash","sha256","-of","json",str(path)]))
a,b=probe(ref),probe(new)
assert a["streams"]==b["streams"],(a["streams"],b["streams"])
assert len(b["streams"])==1
assert sorted(int(item["pts"]) for item in b["packets"])==[1000*i for i in range(256)]
print("A1 matches the v7 codec parameters and every display timestamp.")
print(b["streams"][0])
