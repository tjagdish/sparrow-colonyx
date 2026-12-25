"""Project each bus relative to a fixed roadside witness, then look for its headlights on film."""
from pathlib import Path
import subprocess as sp
import ast,math,sys,re,json,numpy as np
here=Path(__file__).resolve().parent;root=here.parents[1]
def travel(ver):
    scene=(here.parent/ver/'convoy.py').read_text()
    return float(re.search(r'; V = ([0-9.]+); GAP =',scene)[1])
mph=lambda x:x*24*3600/1609.344
speed=travel('v6')
source=(here/'convoy.py').read_text()
gap=float(re.search(r'GAP = ([0-9.]+)',source)[1])
def function(path,name,variables):
    node=next(t for t in ast.parse(path.read_text()).body if isinstance(t,ast.FunctionDef) and t.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),variables)
    return variables[name]
shake=function(here.parent/'kit.py','shake',{'math':math})
shoulder=function(here/'convoy.py','shoulder',{'math':math,'shake':shake})
unit=lambda v:v/np.linalg.norm(v)
def pose(f):
    cam=shoulder(f/39.,f)
    pos=np.array(cam['pos']);front=unit(cam['to']-pos)
    right=unit(np.cross(front,[0.,0.,1.]));up=unit(np.cross(right,front))
    r=math.radians(cam['roll'])
    return pos,front,right*math.cos(r)+up*math.sin(r),up*math.cos(r)-right*math.sin(r)
def screen(f,point):
    pos,front,H,U=pose(f);v=point-pos
    depth=front@v
    if depth<=0:return (2.,2.)
    sc=28./(36.*depth)
    return (.5+sc*(H@v),.5-sc*(U@v)*2.4)
def bus(f,i):
    return np.array((30.-gap*i-(3.1 if i==1 else 0)-.76*math.sin(1.7*i)+f*speed,-1.87+.19*math.sin(i*3.76),.02))
def main():
    validation='--movie' in sys.argv
    data={'v5_mph':mph(travel('v5')),'v6_mph':mph(speed),'speed_m_per_frame':speed,'buses':[]}
    road=np.array([screen(f,np.array([30.,-3.4,.02])) for f in range(40)])
    data['max_road_shift_fraction']=np.max(np.linalg.norm(road-road[0],axis=1)).item()
    assert data['max_road_shift_fraction']<.023
    if validation:
        film=root/'out/v6/parts/0920_S11.mp4'
        movie=np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1','-i',str(film),'-vf','crop=3840:1600:0:280,scale=960:400:flags=area','-pix_fmt','rgb24','-f','rawvideo','-']),np.uint8).reshape(40,400,960,3)
    for i in range(3):
        lamp=[];checks=[]
        for f in range(40):
            x,y=screen(f,bus(f,i)+[4.68,-.86,1.02])
            if 0<x<1 and 0<y<1:lamp.append((f,x,y))
            if validation and .49<x<.96 and f not in range(10,15):
                X,Y=round(x*960),round(y*400)
                crop=movie[f,Y-12:Y+13,X-19:X+20,:]
                strength=crop.min(axis=2)
                checks.append((f,int(strength.max()),float(x)))
        exit_frame=next((f for f in range(40) if screen(f,bus(f,i)+[-5.35,-1.20,.1])[0]>1),None)
        passed=next((f for f in range(40) if bus(f,i)[0]>pose(f)[0][0]),None)
        result={'index':i,'near_headlight_first_last':[lamp[0],lamp[-1]],'passes_camera_center':passed,'tail_clear':exit_frame,'on_film':checks}
        if validation:assert len(checks)>0 and min(u[1] for u in checks)>150,(i,checks)
        data['buses'].append(result)
    assert (data['buses'][0]['tail_clear'] or 50)<16 and (data['buses'][1]['tail_clear'] or 50)<38
    print('Road reference max displacement',round(100*data['max_road_shift_fraction'],2),'percent')
    for b in data['buses']:print(b['index'],b['near_headlight_first_last'],'tail clear',b['tail_clear'],'movie matches',len(b['on_film']))
    print('Model speed in mph',data['v5_mph'],data['v6_mph'])
    (root/'out/v6/qc/passing.json').write_text(json.dumps(data,indent=2,default=float)+'\n')
if __name__=='__main__':main()
