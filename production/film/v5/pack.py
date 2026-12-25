"""Produce a private, portable copy containing just the five player assets."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
from hashlib import sha256
from tempfile import NamedTemporaryFile
from preview import ASSETS, BASE
import json

def digest(f):
    h=sha256()
    while data:=f.read(2**20):h.update(data)
    return h.hexdigest()

def pack(site,output):
    files={'Sparrow'+name:site/name[1:] for name in ASSETS}
    assert len(files)==5 and all(p.is_file() and not p.is_symlink() for p in files.values())
    with NamedTemporaryFile(dir=output.parent,suffix='.writing',prefix='.screening-',delete=False) as temp:
        tmp=Path(temp.name)
        with ZipFile(temp,'w',compression=ZIP_STORED) as z:
            for name,f in files.items():z.write(f,name)
    try:
        with ZipFile(tmp) as z:
            assert z.namelist()==list(files)
            for name,f in files.items():
                with z.open(name) as member,f.open('rb') as original:
                    assert digest(member)==digest(original),name
        tmp.replace(output)
    finally:
        if tmp.exists():tmp.unlink()
    print('Verified all five files byte for byte:',output.name,output.stat().st_size)
if __name__=='__main__':
    qc=BASE.parent/'qc'
    check=json.loads((qc/'verification.json').read_text())
    assert check['frames']==2304 and check['duration']==96
    assert check['bytes']==(BASE/'Sparrow-4K.mp4').stat().st_size
    assert not (check['unplanned_black'] or check['stuck'] or check['purple'])
    assert all(i in (930,1290,1301,1302,1640) for i,*_ in check['jumps'])
    pack(BASE,BASE.parent/'Sparrow-Screening.zip')
