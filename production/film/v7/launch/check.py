"""Confirm that the four launch segments can replace their v6 cut counterparts."""
from pathlib import Path
import subprocess
import json

walk = Path(__file__).resolve().parents[3]
keys = ("codec_name,profile,codec_tag_string,pix_fmt,color_range,color_space,"
        "color_primaries,color_transfer,time_base,start_pts,duration_ts,level,"
        "has_b_frames,r_frame_rate,avg_frame_rate,nb_frames,width,height,"
        "sample_aspect_ratio,extradata_size")

def inspect(path):
    args = ["ffprobe", "-v", "error", "-show_entries",
            "stream=" + keys + ":packet=pts,dts,duration,flags", "-of", "json", str(path)]
    return json.loads(subprocess.check_output(args))

def check():
    total = 0
    for shot, frames in [(13,104), (15,64), (16,64), (17,64)]:
        filename = f"{1176+total}_S{shot}.mp4"
        prev = inspect(walk / "out/v6/parts" / filename)
        new = inspect(walk / "out/v7/launch" / filename)
        assert len(new["streams"]) == 1, filename
        assert prev["streams"] == new["streams"], (filename, prev["streams"],new["streams"])
        chunks = new["packets"]
        assert len(chunks) == frames and "K" in chunks[0]["flags"], filename
        assert sorted(p["pts"] for p in chunks) == list(range(0,frames*1000,1000)), filename
        assert [p["dts"] for p in chunks] == [p["dts"] for p in prev["packets"]], filename
        assert all(p["duration"] == 1000 for p in chunks), filename
        total += frames
        print(f"{filename}  {frames} frames  {Path(walk / 'out/v7/launch' / filename).stat().st_size / 1e6:.2f} MB")
    print(f"{total} frames across {total/24:.3f} s verified")
if __name__ == "__main__":
    check()
