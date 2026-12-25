"""Measure optical flow only. Keep adjacent views within the 32-frame shot."""
import cv2 as cv,numpy as np,subprocess as sp
cv.setNumThreads(1)
width=1440
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
flow.setFinestScale(0)
data=sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i','out/v6/parts/1696_WI.mp4','-vf','crop=3840:1600:0:280,scale=1440:600:flags=area,format=gray','-f','rawvideo','-'])
a=np.frombuffer(data,'uint8').reshape(32,600,width)
with open('out/v9/wind.bin','wb') as dest:
 for i in range(32):
    for j in [max(0,i-1),min(31,i+1)]:
        flow.calc(a[i],a[j],None).tofile(dest)
