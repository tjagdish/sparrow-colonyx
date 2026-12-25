"""Finish a shot after the last Blender layer is completely saved."""
import time,sys,subprocess
from pathlib import Path
for shot in sys.argv[1:]:
    count=128 if shot=='S21' else 64
    width=2400 if shot=='S19' else 2208
    dest=Path('out/v8')/(shot+str(width))
    log=dest.parent/'qc'/(shot+'.final.log')
    until=time.time()+2700
    while True:
        if time.time()>until:raise TimeoutError(dest)
        if log.is_file():
            output=log.read_text()
            if 'Traceback' in output:raise RuntimeError(output[-500:])
            if f'Rendered {dest}/{count-1:04}.png' in output and len(list(dest.glob('*.png')))==count:break
        time.sleep(5)
    subprocess.run(['zsh','film/v8/encode.sh',shot],check=True)
