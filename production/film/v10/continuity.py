"""Compare the two local screenings, without modifying the other timeline or making a release."""
from pathlib import Path
source=Path('film/v10/test_cut.py').read_text()
exec(source.split('old,music=')[0])
old,music=packets('v10')
new,mix=packets('reprise')
assert music==mix
assert len(old)==len(new)==2304 and all(a[:2]==b[:2] for a,b in zip(old,new))
print('Sound and frame timing preserved across both films.')
for shot,i,n in [('S03',384,128),('SH',512,64),('S06',576,92),('S17',1408,64),('S19',1536,64),('MW',1728,32),('SP',1760,32)]:
    assert old[i:i+n]==new[i:i+n],shot
    print('identical',shot,i,n)
