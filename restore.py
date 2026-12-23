"""Recover the exact delivery MP4 using the shipped media. Python 3.9+."""
import argparse
import hashlib
import json
from collections import Counter
from contextlib import ExitStack, nullcontext
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'master'
UHD = ROOT / 'site/stream/uhd'


def recover(output=None):
    meta = json.loads((DATA / 'packets.json').read_text(encoding='utf-8'))
    segments = [line for line in (UHD / 'list.m3u8').read_text().splitlines()
                if line.endswith('.m4s')]
    acc = hashlib.sha256()
    length = 0
    streams = Counter()
    with ExitStack() as stack:
        parts = [stack.enter_context((UHD / file).open('rb')) for file in segments]
        sink = stack.enter_context(output.open('xb') if output else nullcontext())
        def emit(chunk):
            nonlocal length
            length += len(chunk)
            acc.update(chunk)
            if sink:
                sink.write(chunk)
        emit((DATA / 'container.bin').read_bytes())
        for channel, part, offset, count in meta['packets']:
            src = parts[part]
            src.seek(offset)
            data = src.read(count)
            if len(data) != count:
                raise ValueError(f"Short read at {segments[part]} byte {offset}")
            emit(data)
            streams[channel] += 1
    if acc.hexdigest() != meta['sha256'] or length != meta['bytes']:
        raise ValueError('Master hash mismatch. Check the UHD files and packet map.')
    print(f"4K feature verified. {length:,} bytes, {streams[0]} video frames, "
          f"{streams[1]} audio packets.\nSHA-256 {acc.hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Verify without writing an MP4')
    args = parser.parse_args()
    dest = ROOT / 'Sparrow-4K.mp4'
    if args.check:
        recover()
        return
    if dest.exists() or dest.is_symlink():
        parser.error('Sparrow-4K.mp4 already exists. Move it first or run with --check.')
    # The output stays outside both build folders. Never publish a partial file.
    tmp = ROOT / 'Sparrow-4K.mp4.partial'
    if tmp.exists() or tmp.is_symlink():
        parser.error('Move the previous partial file before restoring again.')
    try:
        recover(tmp)
        tmp.rename(dest)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    print(dest.name)


if __name__ == '__main__':
    main()
