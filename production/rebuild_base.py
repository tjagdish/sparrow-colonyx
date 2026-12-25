#!/usr/bin/env python3
"""Regenerate the early picture layers used in the final cut. See BASE.md."""
import argparse
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
P53 = Path(os.environ.get('SPARROW_PY53', 'out/v5/bpy53/bin/python'))
# Keep the earlier numerical environment for grades, where available.
PY = Path(os.environ.get('SPARROW_PY', 'out/venv/bin/python' if Path('out/venv/bin/python').is_file() else P53))
ORIG = Path('out/film')
V5 = Path('out/v5')
# End frames are exclusive. These are camera-local numbers, not timeline numbers.
BASE = {
    'A1': ('rooms', 0, 256), 'S03': ('rooms', 0, 128), 'SH': ('fresh', 0, 64),
    'S07': ('under', 0, 96), 'RE': ('fresh', 4, 44), 'FI': ('depot', 2, 46),
    'HB': ('fresh', 6, 50), 'WH': ('earthly', 4, 36), 'MW': ('earthly', 4, 36),
    'SP': ('flock', 4, 36), 'S22': ('last', 0, 192),
}
V5_RANGE = {'HB': (6, 50), 'S12': (0, 64), 'S14': (0, 192), 'S03': (0, 128)}
PART = {'FI': '0832_FI', 'HB': '0876_HB', 'WH': '1664_WH'}
MODELS = {'A1': 'dome', 'S03': 'tower', 'SP': 'tower'}
SIM = {'depot': (1.0, [288, 120, 192], 48), 'blast': (0.9, [192, 144, 135], 44)}
SHOTS = list(dict.fromkeys([*BASE, *V5_RANGE]))
SCENE_BASE = set(BASE) - {'HB'}  # HB first needs the unedited storm sky.
SCENE_V5 = {'HB', 'S12'}


def need(value, message):
    if not value:
        raise SystemExit(message)


def run(*args, **settings):
    env = os.environ.copy()
    for key in ('FULL', 'TEST', 'REV', 'SAVE', 'FILM', 'REMAKE', 'NP', 'PYTHONPATH'):
        env.pop(key, None)
    env.update(PYTHONWARNINGS="ignore::DeprecationWarning", PYTHONDONTWRITEBYTECODE='1', BLENDER_USER_RESOURCES=str(ROOT / V5 / 'config'))
    for k, val in dict(DEV='CPU', TH=7, OMP_NUM_THREADS=2, ENC=4).items():
        env.setdefault(k, str(val))
    env.update({k: str(v) for k, v in settings.items()})
    print('+', *args, flush=True)
    sp.run([str(a) for a in args], check=True, env=env)


def check_assets():
    manifest = Path('assets.txt')
    if manifest.is_file():
        assets = [p for p in manifest.read_text().splitlines() if p and not p.startswith('#')]
        missing = [p for p in assets if not Path(p).is_file()]
        need(not missing, 'Missing source files: ' + ', '.join(missing))
        print(len(assets), 'base source files found.')
    for exe in (PY, P53):
        need(exe.is_file(), f'Missing {exe}. See BASE.md for Python setup.')
    run(PY, '-B', '-c', 'import numpy,PIL,scipy; print(numpy.__version__,PIL.__version__,scipy.__version__)')
    run(P53, '-B', '-c', 'import bpy,numpy,PIL,scipy; '
        'print(bpy.app.version_string,numpy.__version__,PIL.__version__,scipy.__version__); '
        'assert bpy.app.version[:2] == (5,3)')
    for tool in ('clang++', 'zsh', 'ffmpeg', 'ffprobe'):
        need(shutil.which(tool), f'Missing tool: {tool}')


def sim(name, build=False):
    scale, dims, n = SIM[name]
    d = ORIG / 'sim' / name
    if build and not (d / 'grid.json').exists():
        need(not d.exists() or not any(d.iterdir()), f'Move aside the incomplete {d} first.')
        run(PY, '-B', 'film/gas.py', name, scale)
    msg = f'Check {d}. Restore the supplied grids or use --sim {name} in a fresh copy.'
    need((d / 'grid.json').is_file(), msg)
    grid = json.loads((d / 'grid.json').read_text())
    need(grid['frames'] == n and grid['n'] == dims, msg)
    for f in range(n):
        p = d / f'{f:04}.npy'
        need(p.is_file() and p.stat().st_size >= 4 * dims[0] * dims[1] * dims[2], msg)
    print(name, n, 'volume grids present.')


def model(name):
    dest = Path('out') / ('dome.blend' if name == 'dome' else 'tower_film.blend')
    if not dest.exists():
        run(P53, '-B', 'model/' + name + '.py', **({'FILM': 1} if name == 'tower' else {}))
    need(dest.is_file() and dest.stat().st_size > 1000, f'Check model {dest}')


def png(p, width):
    if not p.is_file():
        return False
    with p.open('rb') as stream:
        header = stream.read(24)
        need(len(header) == 24, f'Truncated image: {p}')
        stream.seek(-12, 2)
        tail = stream.read()
    need(header.startswith(b'\x89PNG\r\n\x1a\n') and tail[4:8] == b'IEND' and
         struct.unpack('>II', header[16:]) == (width, width * 5 // 12),
         f'Invalid image or wrong dimensions: {p}. Move it aside before resuming.')
    return True


def missing(d, frames, width):
    return [i for i in frames if not png(d / f'{i:04}.png', width)]


def edited(shot):
    return (Path('overrides') / f'{shot}.blend').is_file()


def from_scene(shot, d, frames, width, preview=False):
    """Use the edited scene for missing runs. Always refresh a requested preview."""
    need(Path('render_scene.py').is_file(), 'Missing render_scene.py beside rebuild_base.py.')
    d.mkdir(parents=True, exist_ok=True)
    todo = list(frames) if preview else missing(d, frames, width)
    if not todo:
        return
    print(f'Using overrides/{shot}.blend', flush=True)

    def render(dest, start, stop):
        run(P53, '-B', 'render_scene.py', shot, str(dest), str(start), str(stop),
            '--width', str(width))
        need(not missing(dest, range(start, stop), width), f'Incomplete edited render: {dest}')

    if preview:
        f = todo[0]
        path = d / f'{f:04}.png'
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            render(Path(tmp), f, f + 1)
            (Path(tmp) / path.name).replace(path)
        print(path)
        return
    # Only pass uncached frames to the renderer, even when resuming a partial shot.
    start = prev = todo[0]
    for f in todo[1:]:
        if f != prev + 1:
            render(d, start, prev + 1)
            start = f
        prev = f
    render(d, start, prev + 1)


def original(shot, proof=None):
    file, start, stop = BASE[shot]
    if shot in SCENE_BASE and edited(shot):
        if proof is not None:
            return from_scene(shot, ORIG / (shot + '_look'), [proof], 768, preview=True)
        return from_scene(shot, ORIG / shot, range(start, stop), 1920)
    if shot in MODELS:
        model(MODELS[shot])
    if shot == 'FI':
        sim('depot')
    opts = {'NP': 1} if shot in ('FI', 'RE') else {}
    if proof is not None:
        run(P53, '-B', f'film/{file}.py', shot, 'peek', proof, **opts)
        p = ORIG / (shot + '_look') / f'{proof:04}.png'
        need(png(p, 768), f'Missing preview {p}')
        print(p)
        return
    d = ORIG / shot
    frames = range(start, stop)
    if missing(d, frames, 1920):
        run(P53, '-B', f'film/{file}.py', shot, 'final', f'{start}:{stop}', **opts)
    need(not missing(d, frames, 1920), f'Incomplete plates: {d}')


def compile_v5(tool):
    run('zsh', 'film/v5/build.sh', tool)
    return V5 / tool


def revised(shot, proof=None):
    start, stop = V5_RANGE[shot]
    test = proof is not None
    frames = [proof] if test else range(start, stop)
    d = V5 / ('qc' if test else 'render') / shot
    d.mkdir(exist_ok=True, parents=True)
    width = 1920 if shot == 'S03' else 768 if test else 3840
    if shot in SCENE_V5 and edited(shot):
        return from_scene(shot, d, frames, width, preview=test)
    todo = list(frames) if test else missing(d, frames, width)
    if not todo:
        return
    if shot in SCENE_V5:
        run(P53, '-B', 'film/v5/render.py', shot, 'test' if test else 'final',
            proof if test else f'{start}:{stop}', WIDE=width, SPP=3 if test else 8, ADAPT='.038')
    else:
        binary = compile_v5('escarpment' if shot == 'S03' else 'mineral')
        args = [] if shot == 'S03' else [width]
        # Explicit frame lists use the C++ programs' proof directory.
        if test or len(todo) < len(frames):
            tmp = V5 / 'qc' / shot
            tmp.mkdir(exist_ok=True, parents=True)
            run(binary, *args, *todo)
            if not test:
                for f in todo:
                    p = tmp / f'{f:04}.png'
                    need(png(p, width), f'Missing frame {p}')
                    p.replace(d / p.name)
        else:
            run(binary, *args)
    need(not missing(d, frames, width), f'Incomplete plates: {d}')
    if test:
        print(d / f'{proof:04}.png')


def parts(shots):
    if not shots:
        return
    dest = V5 / 'parts'
    dest.mkdir(parents=True, exist_ok=True)
    compile_v5('cinema')
    run(PY, '-B', 'film/v5/assemble.py', 'make', *shots)
    for s in shots:
        p = dest / (PART[s] + '.mp4')
        info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                              '-of', 'json', str(p)]))['streams']
        first, end = BASE[s][1:]
        need(len(info) == 1 and info[0]['codec_type'] == 'video' and
             int(info[0]['nb_frames']) == end - first and info[0]['width'] == 3840 and
             info[0]['height'] == 2160 and info[0]['avg_frame_rate'] == '24/1', f'Check {p}')
        print('Verified', p)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_mutually_exclusive_group(required=True)
    commands.add_argument('--all', action='store_true', help='Build all early layers required by later edits')
    commands.add_argument('--shots', nargs='+', choices=SHOTS, help='Build specific shots and their dependencies')
    commands.add_argument('--models', action='store_true', help='Build the tower and dome only')
    commands.add_argument('--proof', nargs=2, metavar=('SHOT', 'FRAME'), help='Preview one frame in a separate folder')
    commands.add_argument('--check', action='store_true', help='Check inputs, programs and the Python environments')
    commands.add_argument('--sim', choices=list(SIM), help='Generate a missing simulation with Numba')
    args = parser.parse_args()
    for d in (ORIG, V5 / 'config', V5 / 'qc'):
        d.mkdir(parents=True, exist_ok=True)
    if args.check:
        check_assets()
        for name in SIM:
            sim(name)
    elif args.models:
        for name in ('dome', 'tower'):
            model(name)
    elif args.sim:
        sim(args.sim, build=True)
    elif args.proof:
        shot, frame = args.proof
        need(shot in SHOTS and frame.isdigit(), 'Use one of ' + ', '.join(SHOTS) + ' and a frame number.')
        frame = int(frame)
        start, stop = V5_RANGE[shot] if shot in V5_RANGE else BASE[shot][1:]
        need(start <= frame < stop, f'{shot} uses frames {start} to {stop - 1}.')
        if shot in SCENE_BASE and edited(shot):
            original(shot, frame)  # S03 previews the editable camera before the C++ mountains.
        else:
            if shot in ('S03', 'HB') and not edited(shot):
                p = ORIG / shot / f'{frame:04}.png'
                need(png(p, 1920), f'Preview needs {p}. Build the source sequence with --shots {shot}.')
            (revised if shot in V5_RANGE else original)(shot, frame)
    else:
        shots = SHOTS if args.all else list(dict.fromkeys(args.shots))
        if args.all:
            sim('blast')  # Used by film/v6/convoy.py.
        for shot in shots:
            if shot in BASE:
                original(shot)
            if shot in V5_RANGE:
                revised(shot)
        parts([s for s in shots if s in PART])
        print('Early picture layers complete:', ' '.join(shots))


if __name__ == '__main__':
    main()
