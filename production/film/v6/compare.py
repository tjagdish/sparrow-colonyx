"""Make a silent, synchronised screening comparison. The films are read-only.

From walk: out/venv/bin/python film/v6/compare.py
Use --test for four frames of the existing v5 master on both sides.
"""
import argparse
import json
from pathlib import Path
import subprocess as sp

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out/v6/qc/compare'
OLD = ROOT / 'out/v5/site/Sparrow-4K.mp4'
NEW = ROOT / 'out/v6/site/Sparrow-4K.mp4'
FPS = 24
W, H = 1536, 640
# Start inclusive and end exclusive. The first span includes the dome and city.
SPANS = ((0, 840), (876, 1296), (1896, 2304))


def inspect(path, width, height, count):
    result = sp.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
        '-of', 'json', str(path)])
    meta = json.loads(result)['streams'][0]
    assert (meta['width'], meta['height']) == (width, height), path
    assert meta['avg_frame_rate'] == f'{FPS}/1', path
    assert int(meta['nb_frames']) == count, path
    assert abs(float(meta['duration']) * FPS - count) < 0.001, path


def badge(label, path):
    # Only render the type. FFmpeg does all the picture work.
    font = ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', 28, index=2)
    art = Image.new('RGBA', (76, 46))
    draw = ImageDraw.Draw(art)
    draw.rounded_rectangle((0, 0, 75, 45), radius=7, fill=(6, 9, 14, 164))
    draw.text((38, 23), label, anchor='mm', font=font, fill=(248, 248, 246, 255))
    art.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('--threads', type=int, default=3, choices=range(1, 9))
    options = parser.parse_args()
    test = options.test
    OUT.mkdir(exist_ok=True, parents=True)
    target = OUT / ('test-v5-v5.mp4' if test else 'Sparrow-v5-v6.mp4')
    temp = target.with_suffix('.building.mp4')
    spans = ((0, 4),) if test else SPANS
    count = sum(b - a for a, b in spans)
    selection = '+'.join(f'between(n,{a},{b-1})' for a, b in spans)
    command = ['ffmpeg', '-y', '-loglevel', 'error', '-nostdin', '-xerror',
               '-filter_complex_threads', '1', '-filter_threads', '1']
    for movie in (OLD, OLD if test else NEW):
        inspect(movie, 3840, 2160, 2304)
        if test:
            command += ['-ss', '16', '-t', '0.167']
        command += ['-threads', '1', '-an', '-i', str(movie)]
    graph = []
    for index, label in enumerate(('V5', 'V6')):
        png = OUT / (label + '.png')
        badge(label, png)
        command += ['-threads', '1', '-framerate', '24', '-i', str(png)]
        graph += [
            f"[{index}:v]select='{selection}',setpts=N/({FPS}*TB),"
            f"crop=3840:1600:0:280,scale={W}:{H}:flags=area,setsar=1[pic{index}]",
            f"[pic{index}][{2+index}:v]overlay=28:24:eof_action=repeat[row{index}]"]
    graph += ['[row0][row1]vstack=inputs=2:shortest=1[review]']
    threads = '1' if test else str(options.threads)
    command += [
        '-filter_complex', ';'.join(graph), '-map', '[review]', '-frames:v', str(count),
        '-an', '-map_metadata', '-1', '-c:v', 'libx264', '-threads', threads,
        '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-g', '48',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-color_range', 'tv', '-video_track_timescale', '24000', '-movflags', '+faststart',
        str(temp)]
    sp.run(command, check=True)
    inspect(temp, W, 2 * H, count)
    temp.replace(target)
    print(f'{target}  {count} frames, {count/FPS:.3f} seconds at 24 fps, silent')


if __name__ == '__main__':
    main()
