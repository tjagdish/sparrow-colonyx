"""v6 picture changes. Frame numbers are inclusive at the head, exclusive at the tail."""
FPS=24
CUT=[('A1',0,256),('NY',0,128),('S03',0,128),('SH',0,64),('S06',34,64),
     ('black',0,28),('S07',0,96),('black',0,4),('RE',4,40),('black',0,24),
     ('FI',2,44),('HB',6,44),('S11',0,40),('S12',0,64),
     ('S14',26,120),('black',0,32),('S13',0,104),
     ('S15',0,64),('S16',0,64),('S17',0,64),('VP',0,64),('S19',0,64),('LP',0,64),
     ('WH',4,32),('WI',4,32),('MW',4,32),('SP',4,32),('S21',0,128),('S22',0,384)]
START=[];TOTAL=0
for name,first,n in CUT:
    START.append(TOTAL);TOTAL+=n
jobs={}
for i,((name,first,n),st) in enumerate(zip(CUT,START)):
    if name=='black':continue
    end=next((t for (s,_,_),t in zip(CUT[i+1:],START[i+1:]) if s!='black'),TOTAL)
    assert name not in jobs
    jobs[name]=(st,first,n,end-st)
def at(shot,f=0):return jobs[shot][0]+f-jobs[shot][1]
assert TOTAL==2304 and sum(j[3] for j in jobs.values())==2304
assert [at(s,f) for s,f in [('S11',10),('S15',10),('S17',24),('S19',38),('LP',40),('S22',0)]]==[930,1290,1432,1574,1640,1920]
assert list(jobs)[12:17]==['S13','S15','S16','S17','VP']
assert 'S23' not in jobs and list(jobs)[-1]=='S22'
if __name__=='__main__':
    for k,(start,first,n,count) in jobs.items():print(f'{start:04} {start/24:6.2f}s {k:5} {first:3} + {n:3} + {count-n:2}')
