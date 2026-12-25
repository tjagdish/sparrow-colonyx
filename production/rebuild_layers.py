"""Rebuild selected silent picture clips for Sparrow. Run beside film/, model/, site/ and out/."""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import shlex
import shutil
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'out/rebuild'
BPY = 'out/v5/bpy53/bin/python'
PY = 'out/venv/bin/python'
TABLE = 'out/v9/site/edit.txt'
JOBS = runpy.run_path(str(ROOT / 'film/v6/timeline.py'))['jobs']
NAMES = {k: f'{job[0]:04d}_{k}.mp4' for k, job in JOBS.items()}
NATIVE = {'S03', 'HB', 'S12', 'S14'}
BASE = {'A1', 'RE', 'S07', 'SH', 'SP', 'MW', 'S22'} | NATIVE
CUES = ('out/v6/typography', 'out/v10/art', 'out/reprise/art')


def override(shot):
    return ROOT / 'overrides' / f'{shot}.blend'


def required(path):
    p = ROOT / path
    if not p.is_file() or not p.stat().st_size:
        raise SystemExit(f'Missing input {path}. See REBUILD.md for the preceding render step.')
    return p


def inputs():
    """Use only the picture sources the final cut needs."""
    for i in (0, 5000, 10000, 15000):
        yield f'out/v6/nyc/b{i}.json'
    for i in (0, 7):
        yield f'out/v6/nyc/sky/p{i:02d}.jpg'
    yield from ('out/v8/A1.jpg', 'out/v8/B1.jpg', 'out/v7/finale/name.dat',
                'out/v7/finale/series.dat', TABLE)
    for folder in CUES:
        p = f'{folder}/lines'
        yield p
        for line in required(p).read_text().splitlines():
            yield f'{folder}/line-{int(line.split()[0])}.raw'


def earlier_parts():
    paths = re.findall(r"^file '([^']+\.mp4)'$", required(TABLE).read_text(), re.M)
    if [Path(p).name for p in paths] != list(NAMES.values()):
        raise SystemExit('The v9 picture list differs from the production clock.')
    for p in paths:
        rel = Path(os.path.normpath(Path(TABLE).parent / p))
        if rel.parts[:2] not in [('out', v) for v in ('v6', 'v7', 'v8', 'v9')]:
            raise SystemExit(f'Unexpected path in the v9 picture list: {p}')
        yield rel


def check(selected, reuse_pad):
    for p in [*inputs(), *earlier_parts(), 'site/galaxy.npy', 'site/earth/clouds.png',
              'site/emblem.png', 'site/body_col.png', 'film/v5/optic.h', 'film/v5/haboob.h',
              'film/v5/assemble.py', 'film/v6/cinema.cpp', 'film/v7/finale/Credits.swift',
              'film/v8/camera.h', 'film/v9/light.cpp', 'film/v10/print.cpp',
              'film/reprise/story.cpp', 'film/sun_SP.json']:
        f = required(p)
        if f.suffix == '.raw' and f.stat().st_size != 3*3840*400:
            raise SystemExit(f'Incomplete caption mask {p}')
    print('Checked the 25 source clip paths, shot clock, sky maps and caption masks.')
    if 'S13' in selected and reuse_pad:
        for i in range(104):
            required(f'out/v10/clean/pad13_{i:03d}.png')
    for shot in ['S11', 'Rabbit', 'VP', 'S06', 'S19', 'S21', 'A1', 'S13']:
        active = shot in selected
        if shot == 'Rabbit':
            active = 'S12' in selected
        if shot == 'S13':
            active = ('S13' in selected and not reuse_pad) or bool(selected & {'S15', 'S16', 'S17'})
        if active and override(shot).is_file():
            required(override(shot))
            if shot not in {'A1', 'S13'}:
                required('render_scene.py')
            print('Using edited scene', override(shot), flush=True)
    if 'A1' in selected and not override('A1').is_file():
        required('out/dome.blend')
    if 'S11' in selected:
        simulator = json.loads(required('out/film/sim/blast/grid.json').read_text())
        for i in range(simulator['frames']):
            required(f'out/film/sim/blast/{i:04d}.npy')
    for shot in sorted(selected & BASE):
        directory = 'out/v5/render' if shot in NATIVE else 'out/film'
        _, start, length, _ = JOBS[shot]
        if shot in {'RE', 'S12'}:
            length = 32
        if shot == 'S22':
            length = 192
        for i in range(start, start + length):
            required(f'{directory}/{shot}/{i:04d}.png')
    for shot in selected & {'FI', 'WH'}:
        required('out/v5/parts/' + NAMES[shot])
    if selected:
        print('Checked base frames and inputs for', *sorted(selected), flush=True)


def copy_input(path):
    p = Path(path)
    p.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(required(p), p)


def prepare(reuse_pad, redraw):
    OUT.mkdir(exist_ok=True, parents=True)
    work = Path(tempfile.mkdtemp(prefix='run-', dir=OUT))
    print('Working directory', work, flush=True)
    os.chdir(work)
    for folder in ['film', 'model']:
        for src in (ROOT / folder).rglob('*'):
            if src.suffix in {'.py', '.sh', '.cpp', '.h', '.swift', '.json', '.inc'}:
                copy_input(src.relative_to(ROOT))
    for d in ('v5/config', 'v6/parts', 'v6/render/A1', 'v6/render/NY', 'v6/qc',
              'v6/finale/plates', 'v7/launch/blender', 'v8/qc', 'v8/space', 'v9/qc',
              'v9/parts', 'v10/clean', 'v10/parts', 'reprise/parts', 'reprise/qc'):
        Path('out', d).mkdir(exist_ok=True, parents=True)
    for p in ('site', 'out/dome.blend', 'out/film', 'out/v5/bpy53', 'out/venv',
              'out/v5/render', 'out/v5/parts', 'out/v5/typography'):
        source = ROOT / p
        if p in {'out/venv', 'out/v5/bpy53'}:
            variable = 'SPARROW_PY' if p == 'out/venv' else 'SPARROW_PY53'
            if os.getenv(variable):
                source = (ROOT / os.environ[variable]).absolute().parent.parent
        if p == 'out/venv' and not (source / 'bin/python').is_file():
            source = Path('v5/bpy53')
            if not Path('out/v5/bpy53/bin/python').is_file():
                continue
            Path(p).symlink_to(source)
        elif source.exists():
            Path(p).symlink_to(source)
    for p in inputs():
        copy_input(p)
    for p in earlier_parts():
        # The A1, HB, FI and S22 scripts write their rebuilt inputs to these paths.
        copy_input(p)
    if reuse_pad:
        for i in range(104):
            copy_input(f'out/v10/clean/pad13_{i:03d}.png')
    if not redraw:
        # Use the supplied masks. Change only this run's copy of the original driver.
        script = Path('film/v10/build.sh')
        script.write_text(script.read_text().replace(BPY + ' -B film/v10/cues.py', ':'))
    # The final title needs sky, camera and emblem. The earlier closing quote was dropped.
    script = Path('film/v6/finale/resources.py')
    script.write_text(script.read_text().split('# Closing line,')[0])
    os.environ.update(BLENDER_USER_RESOURCES=str(work / 'out/v5/config'), DEV='CPU',
                      PYTHONDONTWRITEBYTECODE='1', VECLIB_MAXIMUM_THREADS='1',
                      OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='3', ENC='3', REMAKE='1')
    for name in ('PROXY', 'LAST_PART', 'WIDTH', 'VF', 'SS', 'SAVE', 'SPARROW_SCENE_ONLY', 'PYTHONPATH'):
        os.environ.pop(name, None)
    return work


def run(*cmd, **env):
    print('+', shlex.join(cmd), flush=True)
    sp.run(cmd, env={**os.environ, **env}, check=True)


def sh(script, *args, **env):
    run('zsh', f'film/{script}.sh', *args, **env)


def render_override(shot, directory, count, width):
    if not override(shot).is_file():
        return False
    dest = Path(directory).resolve()
    dest.mkdir(exist_ok=True, parents=True)
    run(BPY, '-B', str(ROOT / 'render_scene.py'), shot, str(dest), '0', str(count),
        '--width', str(width))
    return True


def export_geometry(shot):
    """Use the production exporters with a saved scene instead of building it again."""
    if shot == 'A1':
        script = Path('film/v6/dome_geometry.py')
        call = "roll('A1',256,[])"
    elif shot == 'S13':
        script = Path('film/v7/launch/export.py')
        call = 'export()'
    else:
        script = Path('film/v9/transit/export.py')
    saved = override(shot)
    if not saved.is_file():
        if shot in {'S06', 'S19'}:
            sh('v10/hull' if shot == 'S06' else 'v9/transit/export')
        else:
            run(BPY, '-B' if shot == 'A1' else '-Bu', str(script))
        return
    load = "bpy.ops.wm.open_mainfile(filepath=os.environ['SPARROW_OVERRIDE_FILE'], load_ui=False, use_scripts=False)"
    src = script.read_text()
    if shot in {'A1', 'S13'}:
        head, sep, tail = src.rpartition('runpy.run_path(')
        if not sep or len(tail.splitlines()) != 1:
            raise SystemExit(f'Check the last scene call in {script}')
        src = head + load + '\n' + call + '\n'
    else:
        # Match the ship stabilizer to the edited geometry and the 23 rigid groups.
        # The engine plumes are a separate optical pass, outside the hull.
        src = src[:src.index('src=Path(')] + load + '\n' + src[src.index('names=[None'):]
        src = src.replace('    parent=ob.parent.name',
                          "    if ob.name.split('.')[0]=='plume':continue\n    parent=ob.parent.name")
        if shot == 'S06':
            src = src.replace('out/v9/transit/eagle.bin', 'out/v10/eagle.bin')
        Path('out/v9/transit').mkdir(parents=True, exist_ok=True)
    adapter = script.with_name(f'export_{shot}.py')
    adapter.write_text(src)
    run(BPY, '-B', str(adapter), SPARROW_OVERRIDE_FILE=str(saved))


def publish(shot, folder='reprise/parts'):
    p = Path('out', folder, NAMES[shot])
    data = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-of', 'json',
        '-show_entries', 'stream=codec_name,width,height,avg_frame_rate,nb_frames,time_base:packet=pts', p]))
    streams = data['streams']
    v = streams[0]
    count = JOBS[shot][3]
    if (len(streams) != 1 or v['codec_name'] != 'h264' or
        (v['width'], v['height'], v['avg_frame_rate'], v['time_base']) != (3840,2160,'24/1','1/24000')
        or int(v['nb_frames']) != count or
        sorted(int(x['pts']) for x in data['packets']) != list(range(0, count*1000, 1000))):
        raise SystemExit(f'Unexpected format or timing in {p}')
    dest = OUT / 'parts' / p.name
    dest.parent.mkdir(exist_ok=True)
    tmp = Path(p.name)
    shutil.copyfile(p, tmp)
    tmp.replace(dest)
    print('Verified', dest, count, 'frames', flush=True)


def build(s, reuse_pad, redraw):
    if redraw:
        run(PY, '-B', 'film/v6/lines.py')
        run(BPY, '-B', 'film/reprise/cues.py')
    if 'A1' in s:
        export_geometry('A1')
        sh('v6/build', 'stilllight')
        run('out/v6/stilllight')
        sh('v9/opening/build')
        run('out/v9/opening/residual', 'render', '0', '256')
        sh('v9/opening/encode')
        sh('reprise/air')
        publish('A1')
    # These headers are generated from the v6 compositor and shared by later passes.
    if s & {'NY', 'RE', 'HB'}:
        sh('v9/build')
    if 'NY' in s:
        run(BPY, '-B', 'film/v6/downtown.py')
        sh('v6/build', 'hudson')
        run('out/v6/hudson', '3840', '2')
        sh('reprise/harbor')
        publish('NY')
    if s & {'S03', 'SH', 'S06', 'MW', 'SP'}:
        sh('v10/build')
    for shot in ['S03', 'SH', 'MW', 'SP']:
        if shot in s:
            run(BPY, '-Bu', 'film/v10/room.py', shot)
            sh('v10/encode', shot)
            publish(shot, 'v10/parts')
    if 'S07' in s:
        sh('v6/build', 'cinema')
        run(PY, '-Bu', 'film/v6/film.py', 'make', 'S07')
        publish('S07', 'v6/parts')
    if 'RE' in s:
        sh('reprise/build', 'reactor')
        sh('reprise/encode', 'reactor', 'RE')
        publish('RE')
    if 'WH' in s:
        publish('WH', 'v5/parts')
    if s & {'FI', 'HB', 'S11'}:
        if 'FI' in s:
            shutil.copyfile('out/v5/parts/' + NAMES['FI'], 'out/v6/parts/' + NAMES['FI'])
        if 'HB' in s:
            sh('v9/batch', 'HB')
        if 'S11' in s and not render_override('S11', 'out/v6/render/S11', 40, 2304):
            sh('v6/bus', 'final')
        sh('reprise/build', 'blast')
        for shot in ['FI', 'HB', 'S11']:
            if shot in s:
                sh('reprise/encode', 'blast', shot)
                publish(shot)
    if s & {'S15', 'S16', 'S17'} or ('S13' in s and not reuse_pad):
        export_geometry('S13')
        for label, tex in [('plate','metal_plate_02'), ('floor','concrete_floor_worn_001')]:
            run('ffmpeg', '-nostdin', '-threads', '1', '-v', 'error', '-y', '-i',
                f'site/scan/{tex}_col.jpg', '-vf', 'scale=1024:1024', f'out/v7/launch/{label}.png')
        sh('v7/launch/build', 'portrait')
        if s & {'S15', 'S16'}:
            sh('v7/launch/build', 'deluge')
            run('out/v7/launch/deluge')
            for k in ['15', '16']:
                if 'S'+k in s:
                    sh('v7/launch/encode', k)
                    publish('S'+k, 'v7/launch')
        if 'S17' in s:
            sh('v7/launch/encode', '17')
            sh('v9/ascent/build')
            run('python3', '-B', 'film/v10/ascent.py')
            sh('v10/cloud')
            publish('S17', 'v10/parts')
        if 'S13' in s and not reuse_pad:
            sh('v10/clean-pad')
    if s & {'S12', 'S14', 'S13'}:
        if 'S12' in s and not render_override('Rabbit', 'out/reprise/rabbit', 32, 1440):
            sh('reprise/rabbit', *map(str, range(32)), WIDE='1440')
        sh('reprise/build', 'story')
        for shot in ['S12', 'S14', 'S13']:
            if shot in s:
                sh('reprise/encode', 'story', shot)
                publish(shot)
    if 'WI' in s:
        run('python3', '-B', 'film/reprise/lantern.py')
        sh('reprise/encode', 'lantern', 'WI')
        publish('WI')
    if s & {'S06', 'VP', 'S19'}:
        sh('v8/build', 'maps')
        run('out/v8/maps')
    if 'S06' in s:
        export_geometry('S06')
        run('python3', '-B', 'film/v10/space.py')
        if not render_override('S06', 'out/v10/S062304', 64, 2304):
            sh('v10/make-eagle', 'S06', '2304', '18', 'all')
        sh('v10/encode', 'S06', RES='2304', OMP_NUM_THREADS='4')
        publish('S06', 'v10/parts')
    if 'VP' in s:
        sh('v8/build', 'photograph')
        if not render_override('VP', 'out/v8/VP2208', 64, 2208):
            sh('v8/blender', 'VP', '2208', '20', 'all')
        sh('v8/encode', 'VP')
        publish('VP', 'v8/space')
    if 'S19' in s:
        if not render_override('S19', 'out/v8/S192400', 64, 2400):
            sh('v8/blender', 'S19', '2400', '16', 'all')
        export_geometry('S19')
        run('python3', '-B', 'film/v10/orbit.py')
        sh('v10/orbit')
        publish('S19', 'v10/parts')
    if 'LP' in s:
        sh('v8/build', 'ring')
        sh('v8/encode', 'LP')
        publish('LP', 'v8/space')
    if 'S21' in s:
        if not render_override('S21', 'out/reprise/S211728', 128, 1728):
            sh('reprise/away', 'S21', '1728', '10', 'all')
        run('python3', '-B', 'film/reprise/journey.py')
        sh('reprise/journey')
        publish('S21')
    if 'S22' in s:
        run(PY, '-B', 'film/v6/finale/resources.py')
        run(PY, '-B', 'film/v6/finale/plates.py')
        # Keep the original Swift masks on disk unless explicitly redrawing type.
        script = Path('film/v7/finale/encode.sh')
        text = script.read_text().replace('\nfilm/v7/finale/build.sh', '\nzsh film/v7/finale/build.sh')
        if not redraw:
            text = '\n'.join(line for line in text.splitlines() if not line.startswith('swift ')) + '\n'
        script.write_text(text)
        sh('v7/finale/encode')
        run('python3', '-B', 'film/reprise/emblem.py')
        sh('reprise/emblem')
        publish('S22')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shots', nargs='*', help='Space-separated IDs: ' + ' '.join(JOBS))
    parser.add_argument('--check', action='store_true', help='Check supplied files and selected shot inputs, then exit.')
    parser.add_argument('--all', action='store_true', help='Build all 25 clips from base renders.')
    parser.add_argument('--reuse-pad', action='store_true', help='Use the supplied text-free S13 launch pad.')
    parser.add_argument('--redraw', action='store_true', help='Regenerate lettering from source. Requires macOS fonts and Swift.')
    args = parser.parse_args()
    selected = set(JOBS) if args.all else set(args.shots)
    if selected - JOBS.keys() or (args.shots and args.all):
        parser.error('Choose --all or shot IDs from ' + ' '.join(JOBS))
    if not selected and not args.check:
        parser.print_help()
        return
    check(selected, args.reuse_pad)
    if args.check:
        return
    work = prepare('S13' in selected and args.reuse_pad, args.redraw)
    try:
        build(selected, args.reuse_pad, args.redraw)
    except sp.CalledProcessError as exc:
        raise SystemExit(f'Stopped at {exc.cmd}. The render files remain in {work}.') from exc
    print('Finished', len(selected), 'clip(s) in', OUT / 'parts')


if __name__ == '__main__':
    main()
