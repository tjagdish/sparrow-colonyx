"""Queue the remaining v5 encodes after the initial locked shots have completed."""
import os,sys,time
from pathlib import Path
from subprocess import run
import assemble as a
go=sys.executable
wait=['S14','S12','HB','S11']
def done(key):return a.target(key).is_file()
while not all(done(s) for s in a.jobs if s not in wait):time.sleep(8)
for s in wait:
    while not a.existing(s):time.sleep(5)
    run([go,'-u','film/v5/assemble.py','make',s],check=True)
run([go,'-u','film/v5/assemble.py','join'],check=True)
run([go,'-u','film/v5/verify.py'],check=True)
