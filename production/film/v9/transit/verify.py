"""Decode and measure transit. Use a local environment with numpy and cv2."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np
import cv2 as cv

cv.setNumThreads(1)
ROOT = Path(__file__).resolve().parents[3]
old = ROOT / 'out/v8/space/1792_S21.mp4'
new = ROOT / 'out/v9/parts/1792_S21.mp4'
mat = np.loadtxt(ROOT / 'out/v8/S212208/cam.txt')

def cone(offset):
    angles = np.linspace(0,2*np.pi,1081)
    diameters = []
    top = []
    for frame, lens in enumerate(mat):
        u = min(1.,frame/80.)
        x = 3400 - 3300*(frame/127)**2.6 + offset*(1-u*u*(3-2*u))
        p = np.stack((angles*0+x,640*np.cos(angles),640*np.sin(angles)),1) - lens[:3]
        y = (p@lens[6:9])/(p@lens[9:12])*lens[12]*3840+800
        top.append(y.min())
        diameters.append(y.max()-y.min())
    print('Opening top in px, selected diameters, largest single-frame contraction in px',round(top[0],3),
          np.round(diameters[:81:16],2),round(min(np.diff(diameters[:81])),3))
    return np.array(diameters)

def info(path):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
    assert len(data)==1
    props='codec_name profile width height pix_fmt level color_range color_space color_transfer color_primaries r_frame_rate time_base start_pts duration nb_frames'.split()
    return {key:data[0].get(key) for key in props}

def read(path, w, h):
    data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i',path,
       '-vf',f'crop=3840:1600:0:280,scale={w}:{h}:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    return np.frombuffer(data,np.uint8).reshape(128,h,w)

def residual(video, frames):
    h,w=video.shape[1:]
    y,x=np.mgrid[:h,:w].astype('float32')
    coords=np.stack((x,y),2)
    fl=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_ULTRAFAST)
    fl.setFinestScale(1)
    err=[]
    for k in frames:
        image=video[k]
        dif=image.astype('float32')
        for s in (-1,1):
            delta=fl.calc(image,video[k+s],None)
            dif-=.5*cv.remap(video[k+s],coords+delta,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        hf=np.abs(dif-cv.GaussianBlur(dif,(5,5),1.2))
        tiles=hf.reshape(10,h//10,24,w//24).mean((1,3))
        err.append((hf.mean(),(hf>=5).mean()*100,tiles.max(),*np.unravel_index(np.argmax(tiles),tiles.shape)))
    err=np.array(err)
    print('HF residual, %>=5, average worst tile, worst 24x10 tile addresses',
        np.round(err[:,:3].mean(0),3),err[:,3:].astype(int).tolist())

def registered(video, frames):
    h,w=video.shape[1:]
    # Left upper and right upper radiator panels. Compare the same points
    # through time with real camera matrices, independent of optical flow.
    sx,r=np.mgrid[-175:-68:100j,34:143:150j]
    for sign in (1,-1):
        pts=np.stack((sx,r*sign/np.sqrt(2),r/np.sqrt(2)),axis=2)
        values=[]
        for k in range(frames[0]-1,frames[-1]+2):
            lens=mat[k]
            v=pts-lens[:3]
            uv=np.stack([v@lens[3:6],v@lens[6:9]],axis=2)/(v@lens[9:12])[:,:,None]
            uv=uv*lens[12]*w + [w*.5-.5,h*.5-.5]
            values.append(cv.remap(video[k].astype('float32'),uv.astype('float32'),None,cv.INTER_LINEAR))
        values=np.array(values)
        d=np.abs(.5*np.diff(values,n=2,axis=0))
        print('Radiator',sign,'registered residual, p95, mean and spatial contrast',
              np.round([d.mean(),np.percentile(d,95),values.mean(),values.std()],3))

if __name__=='__main__':
    before=cone(0)
    after=cone(850)
    assert min(np.diff(after[:81]))>0
    assert np.all(after[80:]==before[80:])
    frames=range(53,63)
    baseline='old' in sys.argv
    if not baseline:assert info(old)==info(new)
    print(info(old))
    for path in [old] if baseline else [new]:
        print(path)
        for w,h in [(576,240),(1920,800)]:
            video=read(path,w,h)
            print(w,'final means',np.round(video[122:].mean((1,2)),2))
            residual(video,frames)
            registered(video,frames)
            del video
