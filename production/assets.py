"""Fetch the private render materials beside the production code, or verify a local copy."""
import argparse,hashlib,json,shutil,subprocess as sp,tempfile,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PACKS=json.loads((ROOT/'packs.json').read_text())
REPO='tjagdish/sparrow-colonyx'
TAG='sparrow-v13-production'

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def check(path,size,sha):
    return path.is_file() and path.stat().st_size==size and digest(path)==sha

def filename(rel):
    dest=ROOT/rel
    if ROOT not in dest.resolve().parents or dest.resolve()!=dest or any(p in ('..','.') for p in Path(rel).parts):
        raise SystemExit(f'Unexpected destination {rel}')
    return dest

def extract(zipfile_path, pack, pending):
    if not check(zipfile_path,pack['bytes'],pack['sha256']):
        raise SystemExit(f'Check the downloaded file {zipfile_path.name}. Its size or SHA-256 differs.')
    with zipfile.ZipFile(zipfile_path) as z:
        names=z.namelist()
        if sorted(names)!=sorted(pack['files']):raise SystemExit('Archive contents differ from manifest.')
        for rel in sorted(pending):
            dst=filename(rel)
            size,sha=pack['files'][rel]
            if z.getinfo(rel).file_size!=size:raise SystemExit(f'Incorrect size for {rel}')
            dst.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=dst.parent) as job:
                tmp=Path(job)/'verified'
                with z.open(rel) as source,tmp.open('wb') as target:
                    shutil.copyfileobj(source,target,1024*1024)
                if not check(tmp,size,sha):raise SystemExit(f'Checksum failed for {rel}')
                if dst.exists():raise SystemExit(f'Found an existing file at {rel}. Kept both the source archive and your file.')
                tmp.rename(dst)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('groups',nargs='*',help='Defaults to all five packs. Valid choices are '+', '.join(PACKS))
    flags=p.add_mutually_exclusive_group()
    flags.add_argument('--check',action='store_true',help='Verify installed files without downloading anything')
    flags.add_argument('--local',type=Path,help='Read existing ZIPs in this folder, offline')
    args=p.parse_args()
    groups=args.groups or list(PACKS)
    if not set(groups)<=set(PACKS):p.error('Unknown asset group.')
    pending={}
    for group in groups:
        missing=[]
        for rel,spec in PACKS[group]['files'].items():
            file=filename(rel)
            if not file.exists():missing.append(rel)
            elif not check(file,*spec):
                raise SystemExit(f'Local file differs: {rel}. Your edits were preserved. Work in a fresh checkout or move that file aside.')
        if missing:pending[group]=missing
        else:print(group,'already complete',flush=True)
    if args.check and pending:raise SystemExit('Missing inputs in '+', '.join(pending)+'. Run python3 assets.py to install.')
    with tempfile.TemporaryDirectory() as where:
        for group,files in pending.items():
            name='Sparrow-'+group+'.zip'
            if args.local:
                src=args.local/name
            else:
                if not shutil.which('gh'):raise SystemExit('Install and sign in to GitHub CLI, or supply --local PATH to the downloaded ZIPs.')
                print('Downloading',name,flush=True)
                sp.run(['gh','release','download',TAG,'--repo',REPO,'--pattern',name,'--dir',where],check=True)
                src=Path(where)/name
            extract(src,PACKS[group],files)
            if not args.local:src.unlink()
            print('Verified and installed',len(files),'files from',name,flush=True)
    print('All selected production assets verified.')

if __name__=='__main__':main()
