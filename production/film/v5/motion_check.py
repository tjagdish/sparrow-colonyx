"""Track the train headlight in the first second to check screen motion, including camera movement."""
from pathlib import Path
import json,subprocess as sp
import numpy as np
root=Path(__file__).resolve().parents[2]
def headlight(movie,k,offset):
    # Match active picture sizes. The headlight cluster lies below the moon and above the caption.
    cmd=['ffmpeg','-v','error','-ss',str(offset),'-threads','3','-i',str(movie),'-frames:v','25','-vf',f'crop={1920*k}:{800*k}:0:{140*k},scale=960:400:flags=area','-pix_fmt','gray','-f','rawvideo','-']
    frames=np.frombuffer(sp.check_output(cmd),dtype='uint8').reshape(25,400,960)
    path=[]
    for frame in frames:
        band=frame[259 if k==1 else 205:313]
        assert band.max()>215
        y,x=np.where(band>=int(band.max())-10)
        center=np.median(x)
        assert np.ptp(x)<90
        path.append(round(float(center*100/960),2))
    assert min(np.diff(path))>-.75
    return {'percent_of_width':path,'first_second_change':round(path[-1]-path[0],2)}
def main():
    old=headlight(root/'out/film/Sparrow-trailer.mp4',1,40)
    final=root/'out/v5/site/Sparrow-4K.mp4'
    new=headlight(final,2,40) if final.exists() else headlight(root/'out/v5/parts/0960_S12.mp4',2,0)
    record={'v4':old,'v5':new,'factor':round(new['first_second_change']/old['first_second_change'],2)}
    print(record)
    (root/'out/v5/qc/motion.json').write_text(json.dumps(record,indent=2))
if __name__=='__main__':main()
