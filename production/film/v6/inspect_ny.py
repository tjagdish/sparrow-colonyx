"""New York plate QC only. No renders, edits to footage or network access.
Run 'out/venv/bin/python -B film/v6/inspect_ny.py --complete' from walk.
Use --old for a separate Midtown reference, --stop 32 for a partial check, or --follow to
process frames as completed (waits up to 45 seconds per frame).
"""
from pathlib import Path
import argparse, ctypes, json, math, os, struct, subprocess as sp, sys, time
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
            'OMP_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[key]='1'
if sys.platform=='darwin':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(0x11,0)  # QOS_CLASS_UTILITY
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter

ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
QC=ROOT/'out/v6/qc/nycheck'
QC.mkdir(exist_ok=True,parents=True)
NAMES=('sky','walls','fort')
EXPLAIN=(
    'Pre-title display luma on a 0-255 scale. Each set uses its own camera. '
    'Track stable sky directions or wall planes by inverse depth across three frames. '
    'Discard water, disocclusions, grazing angles and depth edges. '
    'Use centered second differences / sqrt(6) to remove linear brightness trends. '
    'RMS95 trims the upper 5 percent by absolute residual. p95 and p99 are untrimmed quantiles. '
    'Native measures original samples with a cubic B-spline kernel. Matched averages to '
    '1920x800 and applies a 0.9 px Gaussian before the same kernel. Quiet walls have '
    'low contrast (+/-2 px differences <=6) in the two adjacent frames. '
    'Residuals include changing reflections, smoke, shutter blur and aliasing. '
    'v5 Midtown and v6 Lower Manhattan differ in lighting, camera, surfaces and framing. '
    'Sites overlay: green facades, violet sky, amber masonry. '
    'Use v5 for context only. It follows approximate Midtown wall planes with rooftop masks, '
    'omitting sub-150m buildings, birds and rooftop fixtures from the geometry comparison.'
)


def midtown():
    """v5 city.py footprint proxy in metres; most of its walls are flat textured quads."""
    ca,sa=math.cos(math.radians(29)),math.sin(math.radians(29))
    kx=111320*math.cos(math.radians(40.74844))
    def loc(lon,lat,*args):
        x=(lon+73.98566)*kx; y=(lat-40.74844)*110950
        return x*ca-y*sa,x*sa+y*ca
    with (QC/'midtown.bin').open('wb') as fp:
        def add(pts,z):
            fp.write(struct.pack('<if',len(pts),z))
            fp.write(np.asarray(pts,dtype='<f4').tobytes())
        for off in (0,5000,10000):
            for item in json.loads(Path(f'site/nyc/b{off}.json').read_text()):
                h=.3048*float(item.get('height_roof') or 0)
                top=h+.3048*float(item.get('ground_elevation') or 30)
                if top<25:continue
                for poly in item['the_geom']['coordinates']:
                    p=[loc(*v) for v in poly[0][:-1]]
                    if len(p)<3:continue
                    cx=sum(x for x,y in p)/len(p);cy=sum(y for x,y in p)/len(p)
                    if (abs(cx)<75 and abs(cy)<45 and h>300) or (
                            abs(cx-583)<48 and abs(cy-727)<48 and h>200) or (h>395 and 380<cy<760):
                        continue
                    area=sum(a*d-b*c for (a,b),(c,d) in zip(p,p[1:]+p[:1]))
                    if abs(area)>=60:add(p,top)
        for (x,y),tiers in [
            ((0,0),[(129,57,36),(104,52,92),(86,48,118),(74,41,290),(60,41,312),
                    (46,34,332),(34,26,344)]),
            (loc(-73.97543,40.75162),[(60,60,70),(44,44,115),(33,27,238),(27,33,238),(30,30,244)])
        ]:
            for w,d,z in tiers:
                add([(x+w*a/2,y+d*b/2) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]],z)


def build():
    deps=[Path('film/v6/inspect_ny.cpp'), Path('film/v6/harbor.h'),
          Path('film/v6/battery.h'), Path('film/v5/optic.h')]
    probe=QC/'tracking.dylib'
    if not probe.is_file() or any(path.stat().st_mtime>probe.stat().st_mtime for path in deps):
        sp.run(['clang++','-dynamiclib','-std=c++17','-O3','-ffast-math','-Ifilm/v5',
                '-I/opt/homebrew/include','-I/opt/homebrew/opt/libomp/include',
                '-L/opt/homebrew/lib','-ljpeg','-lpng',str(deps[0]),'-o',str(probe)],
               check=True,env={**os.environ,'TMPDIR':str(QC)})
    lib=ctypes.CDLL(str(probe))
    lib.configure.argtypes=(ctypes.c_int,ctypes.c_int)
    lib.configure.restype=None
    lib.tracks_for.argtypes=(ctypes.c_int,ctypes.c_void_p)
    lib.tracks_for.restype=ctypes.c_int
    return lib


def load(path):
    with Image.open(path) as im:
        rgb=np.asarray(im.convert('RGB'))
    h,w=rgb.shape[:2]
    assert (w,h) in ((1920,800),(3840,1600)),(path,w,h)
    y=np.einsum('...c,c->...',rgb,np.array([.2126,.7152,.0722],dtype=np.float32))
    common=y if w==1920 else (y[::2,::2]+y[::2,1::2]+y[1::2,::2]+y[1::2,1::2])*.25
    return y,gaussian_filter(common,.9)


def sample(y,uv):
    coords=uv.T[::-1]
    if y.shape[1]!=1920:coords=2*coords+.5
    # Cubic B-spline without prefilter has nearly constant spread across subpixel offsets.
    return map_coordinates(y,coords,order=3,prefilter=False)


def dispersion(delta):
    a=np.abs(delta)
    p50,p95,p99=np.percentile(a,[50,95,99])
    trimmed=a[a<=p95]
    return {'p50':float(p50),'p95':float(p95),'p99':float(p99),
            'rms95':float(np.sqrt(np.mean(trimmed**2)))}


def analyze(plates,xy):
    xyz=xy[:,1:].reshape(-1,3,2)
    a,b,c=plates
    native=[sample(im[0],p) for im,p in zip(plates,xyz.transpose(1,0,2))]
    matched=[sample(im[1],p) for im,p in zip(plates,xyz.transpose(1,0,2))]
    native_diff=np.diff(native,n=2,axis=0)[0]/np.sqrt(6)
    matched_diff=np.diff(matched,n=2,axis=0)[0]/np.sqrt(6)
    screen=sample(a[1],xyz[:,1])
    displacement=np.linalg.norm(xyz[:,2]-xyz[:,0],axis=1)*.5
    # Do not classify quiet areas from a possibly corrupted central frame.
    contrast=np.zeros(len(xy))
    walls=xy[:,0]==1
    for im,p in [(a[1],xyz[walls,0]),(c[1],xyz[walls,2])]:
        for axis in [(2.,0.),(0.,2.)]:
            v=np.array(axis,dtype=np.float32)
            contrast[walls]=np.maximum(contrast[walls],abs(sample(im,p+v)-sample(im,p-v)))
    result={}
    for j,name in enumerate(NAMES+('quiet',)):
        mask=(xy[:,0]==j) if j<3 else (walls & (contrast<=6))
        n=int(mask.sum())
        if n<40:continue
        result[name]=dict(n=n,matched=dispersion(matched_diff[mask]),native=dispersion(native_diff[mask]),
            speed=float(np.median(displacement[mask])),
            stationary_mae=float(abs(screen[mask]-matched[1][mask]).mean()),
            tracked_mae=float(abs(matched[0][mask]-matched[1][mask]).mean()))
    return result


def flag(rows):
    """Find stale images, full-frame pulses and unusually noisy triplets by local MAD."""
    alarms=[]
    for i,row in enumerate(rows):
        frame=row['frame']
        if row['repeat']:alarms.append([frame,'consecutive duplicate'])
        if 0<i<len(rows)-1:
            pulse=abs(rows[i-1]['mean']+rows[i+1]['mean']-2*row['mean'])/math.sqrt(6)
            if pulse>1.0:alarms.append([frame,'whole-frame pulse',round(pulse,3)])
        for name in NAMES+('quiet',):
            if name not in row:continue
            for scale in ('matched','native'):
                metric=lambda d:d[name][scale]['p95']
                ref=[metric(d) for d in rows[max(0,i-8):i+9] if name in d and abs(d['frame']-frame)>1]
                if len(ref)<5:continue
                mid=np.median(ref);mad=np.median(abs(ref-mid))
                if metric(row)>mid+max(7*1.4826*mad,.5*mid,.25):
                    alarms.append([frame,name+' '+scale+' p95',round(metric(row),3),round(float(mid),3)])
    return alarms


def report(rows):
    out={}
    for name in NAMES+('quiet',):
        chosen=[r for r in rows if name in r]
        if not chosen:continue
        one={'triplets':len(chosen),'points':sum(r[name]['n'] for r in chosen)}
        for scale in ('matched','native'):
            for key in ('p50','p95','p99','rms95'):
                one[scale+'_'+key]=round(float(np.median([r[name][scale][key] for r in chosen])),4)
        for m in ('speed','stationary_mae','tracked_mae'):
            one[m]=round(float(np.median([r[name][m] for r in chosen])),4)
        out[name]=one
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--old',action='store_true',help='Use the v5 Midtown plates as a separate context reference.')
    ap.add_argument('--start',type=int,default=0)
    ap.add_argument('--stop',type=int,default=128,help='exclusive end frame')
    ap.add_argument('--follow',action='store_true')
    ap.add_argument('--complete',action='store_true',help='Require all 128 plates.')
    args=ap.parse_args()
    version=5 if args.old else 6
    base=Path('out/film/NY' if args.old else 'out/v6/render/NY')
    first=args.start
    assert 0<=first<args.stop<=128
    def ready(i):
        p=base/f'{i:04}.png'
        if not p.exists() or p.stat().st_size<16:return False
        with p.open('rb') as fp:
            fp.seek(-8,2)
            return fp.read(4)==b'IEND'
    last=first-1
    for i in range(first,args.stop):
        if not args.follow and not ready(i):break
        last=i
    if args.complete and (first!=0 or last!=127):sys.exit(f'Incomplete sequence, found {first} through {last}')
    if last<first+2:sys.exit('Need at least three complete consecutive PNGs.')
    if args.old:midtown()
    probe=build()
    print(f'v{version} frames {first} to {last}',flush=True)
    rows=[];plates=[]
    probe.configure(version,first)
    xy=np.empty((480*200,7),dtype=np.float32)
    map_frames=[5,34,85,121] if args.old else [3,42,80,126]
    proof=Image.new('RGB',(1280,4*266))
    for i in range(first,last+1):
        deadline=time.monotonic()+45
        while args.follow and not ready(i):
            if time.monotonic()>deadline:sys.exit(f'Timed out waiting for frame {i}')
            time.sleep(1.)
        new=load(base/f'{i:04}.png')
        rows.append(dict(frame=i,mean=float(new[1].mean()),repeat=bool(plates and np.array_equal(new[0],plates[-1][0]))))
        plates.append(new)
        if len(plates)<3:continue
        n=probe.tracks_for(i,xy.ctypes.data)
        rows[-2].update(analyze(plates,xy[:n]))
        plates.pop(0)
        if i-1 in map_frames and (first,last)==(0,127):
            k=map_frames.index(i-1)
            with Image.open(base/f'{i-1:04}.png') as im:
                vis=im.convert('RGB').resize((640,266))
            arr=np.asarray(vis).astype(np.float32)*.4
            for j,color in enumerate([(150,95,250),(55,210,130),(230,130,40)]):
                x,y=(xy[:n][xy[:n,0]==j,3:5]/3).astype(int).T
                good=y<266
                arr[y[good],x[good]]+=np.array(color)*.58
            proof.paste(vis,(0,k*266))
            proof.paste(Image.fromarray(np.minimum(arr,255).astype('uint8')),(640,k*266))
            ImageDraw.Draw(proof).text((4,k*266+3),str(i-1),fill='white',stroke_width=2,stroke_fill='black')
        if args.follow and i%24==23:
            print('Through frame',i,'provisional flags:',flag(rows),flush=True)
    if (first,last)==(0,127):proof.save(QC/f'sites-v{version}.png')
    summary=report(rows);alarms=flag(rows)
    label=f'v{version}'+('' if (first,last)==(0,127) else f'_{first}-{last}')
    data=dict(version=version,method=EXPLAIN,resolution=list(reversed(new[0].shape)),frames=[first,last],
              median_across_triplets=summary,flags=alarms,details=rows)
    (QC/(label+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(summary,indent=2));print('Review',alarms);print(QC/(label+'.json'))


if __name__=='__main__':
    main()
