"""Matched, projected three-frame measurements taken from the H.264 decode."""
from pathlib import Path
import csv,json,math,sys
QC = Path("out/v9/opening/qc")
candidate=QC/sys.argv[1] if len(sys.argv)>1 else QC
rows = []
for cut in ("v7","v9"):
    with open((QC if cut=="v7" else candidate) / (cut+".csv")) as file:
        data = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(file)]
    rows.append(data)
    assert [r["frame"] for r in data] == list(range(1,255))
def block(area,a,b):
    values=[]
    for frames in rows:
        def total(col):return sum(row[area+col] for row in frames[a-1:b])
        n=total("Count")
        if not n: return None
        values.append(dict(count=int(n),rms=math.sqrt(total("SumSq")/n),tail_pct=total("Tail")*100/n,gradient=math.sqrt(total("GradSq")/n)))
    o,m=values
    assert o["count"]==m["count"]
    reduction=(1-m["rms"]/o["rms"])*100
    sharpness=m["gradient"]/o["gradient"]*100
    print(f"{a:03}-{b:03} {area:8} {o['rms']:.3f} -> {m['rms']:.3f}  {reduction:5.1f}% lower, {sharpness:5.1f}% gradient")
    return dict(v7=o,v9=m,residual_reduction_pct=reduction,gradient_retained_pct=sharpness)
report=dict(
    units="Rec.709 0-255 level equivalents after H.264 decode",
    method=("Average each 2x2 UHD luma group inside the picture. Exclude rows 197:540 of the 800 active lines to keep the central titles clear. "
            "Use the Blender camera and nearest visible mesh, extending the clover motion into the silhouette. "
            "Discard points that fail visibility or matched-depth tests in either neighbor. Sample by bicubic interpolation. "
            "RMS of the second difference divided by sqrt(6) suppresses linear illumination changes. "
            "Tail is the share above 3 luma units. Gradient is an independent spatial contrast check on the same crop. "
            "Only identical tracked pixels are included in both versions. "
            "Focus changes, moving occlusions and fine structures missing from the proxy can still affect the result. "
            "The margins overlap the other areas. Values are local to the shot."),
    windows={}
)
for a,b in [(1,39),(40,132),(133,165),(166,247),(174,210),(1,254)]:
    report["windows"][f"{a}-{b}"]={area:block(area,a,b) for area in ("edge","leaves","floor","room","sky","margins","all")}
(candidate/"result.json").write_text(json.dumps(report,indent=2)+"\n")
