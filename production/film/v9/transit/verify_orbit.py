"""Compare decoded S19 ring detail, tracked pose residual and sky luminance."""
import subprocess
import cv2 as cv
import numpy as np
from verify import ROOT, info, residual

cv.setNumThreads(1)
before=ROOT/'out/v8/space/1536_S19.mp4'
after=ROOT/'out/v9/parts/1536_S19.mp4'
camera=np.loadtxt(ROOT/'out/v8/S192400/cam.txt')
with open(ROOT/'out/v9/transit/eagle.bin','rb') as f:
    poses=np.fromfile(f,'float32',64*23*12).reshape(64,23,3,4)
    faces=[]
    for group in range(23):
        n=np.fromfile(f,np.int32,1)[0]
        faces.append(np.fromfile(f,'float32',n*9).reshape(n,3,3))

def read(path):
    data=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i',path,
       '-vf','crop=3840:1600:0:280,scale=1920:800:flags=area,format=gray','-threads','1','-f','rawvideo','-'])
    return np.frombuffer(data,np.uint8).reshape(64,800,1920)

def wheel(video,group):
    # Track the same triangle centers and sample their luminance through
    # the shot. Occlusions and highlights can still contribute residuals.
    pts=faces[group].mean(1).astype('float64')
    vals=[]
    for k in range(64):
        lens=camera[k]
        m=poses[k,group]
        v=pts@m[:,:3].T+m[:,3]-lens[:3]
        uv=np.stack((v@lens[3:6],v@lens[6:9]),1)/(v@lens[9:12])[:,None]
        uv=(uv*lens[12]*1920+[959.5,399.5]).astype('float32')
        vals.append(cv.remap(video[k].astype('float32'),uv[:,None,:],None,cv.INTER_LINEAR).reshape(-1))
    vals=np.array(vals)
    change=np.abs(.5*np.diff(vals,n=2,axis=0))
    print('Tracked group',group,'mean, spatial contrast, temporal residual mean/median/p95',
          np.round([vals.mean(),vals.std(),change.mean(),*np.percentile(change,[50,95])],3))

def assess(path):
    print(path)
    video=read(path)
    print('Frames',len(video),'mean luma whole, upper-left space and lower-right Earth',
          np.round([video.mean(),video[:,:120,:420].mean(),video[:,615:,1480:].mean()],3))
    wheel(video,1)
    wheel(video,2)
    print('Wheel crop motion-compensated high-frequency residual at 1920 active width')
    residual(video[:,0:700,864:1728].copy(),range(1,63))
    print('Full-frame motion-compensated high-frequency residual at 1920 active width')
    residual(video,range(2,62,3))

print(info(before))
assert info(after)==info(before)
for path in (before,after):assess(path)
