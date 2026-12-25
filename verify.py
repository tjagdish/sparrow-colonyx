"""Check the original checkout, local links, streaming media, print kit and MP4."""
import argparse
import json
import posixpath
import re
import zipfile
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from build import ROOT, digest, release
from restore import recover


def require(value, message):
    if not value:
        raise ValueError(message)


def checksums():
    count = 0
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        sha, name = line.split('  ', 1)
        source = ROOT / name
        require(ROOT in source.resolve().parents and not source.is_symlink(), name)
        require(source.is_file() and digest(source) == sha, f'Changed or missing: {name}')
        count += 1
    originals = json.loads((ROOT / 'master/trees.json').read_text(encoding='utf-8'))
    for gift, kind in [(False, 'reader'), (True, 'gift')]:
        table = release(gift)
        require(sorted(table) == originals[kind], f'{kind} file inventory changed')
    print(f'Checked {count} original files and both edition inventories.')


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.refs = []
        self.anchors = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            require(attrs['id'] not in self.anchors, 'Duplicate HTML ID ' + attrs['id'])
            self.anchors.add(attrs['id'])
        for name in ('src', 'href', 'poster'):
            if attrs.get(name):
                self.refs.append(attrs[name])
        if attrs.get('property') == 'og:image':
            self.refs.append(attrs['content'])
        if tag == 'video':
            require('autoplay' not in attrs, 'Video should wait for a viewer action.')


def links(table):
    pages = {key: Page(path.read_text(encoding='utf-8')) for key, path in table.items()
             if key.endswith('.html')}
    records = [(key, page.refs) for key, page in pages.items()]
    for key in table:
        if key.endswith('.css'):
            css = table[key].read_text(encoding='utf-8')
            records.append((key, re.findall(r"""(?:url\(\s*|@import\s+)['"]?([^'")\s]+)""", css)))
    for name, refs in records:
        for ref in refs:
            parts = urlsplit(ref)
            if parts.scheme or parts.netloc:
                continue
            require(not parts.path.startswith('/'), f'Root-only URL at {name}: {ref}')
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parts.path))) if parts.path else name
            require(path in table, f'Missing asset in {name}: {ref}')
            if parts.fragment and path in pages:
                require(unquote(parts.fragment) in pages[path].anchors,
                        f'Missing section in {name}: {ref}')


def streaming(table):
    def playlist(name):
        return table['stream/' + name].read_text(encoding='utf-8').splitlines()
    source = playlist('master.m3u8')
    tiers = [s for s in source if s and not s.startswith('#')]
    require(tiers == ['sd/list.m3u8','hd/list.m3u8','uhd/list.m3u8'], 'Unexpected playlists')
    for resolution in ['1280x720', '1920x1080', '3840x2160']:
        require(any('RESOLUTION=' + resolution in s for s in source), resolution)
    timing = None
    for tier in tiers:
        rows = playlist(tier)
        require(rows[0] == '#EXTM3U' and rows[-1] == '#EXT-X-ENDLIST', tier)
        require('#EXT-X-MAP:URI="init.mp4"' in rows, tier)
        times = [float(s.split(':')[1].split(',')[0]) for s in rows if s.startswith('#EXTINF:')]
        names = [s for s in rows if s and not s.startswith('#')]
        require(len(times) == len(names) and abs(sum(times) - 96) < 0.01, f'Duration changed: {tier}')
        if timing is None:
            timing = times
        require(times == timing, f'Tiers out of sync: {tier}')
        base = 'stream/' + posixpath.dirname(tier) + '/'
        for name in ['init.mp4'] + names:
            file = table[base + name]
            require(file.stat().st_size > 0, file)
    require(table['stream/mobile.mp4'].stat().st_size > 0, 'Missing fallback')
    print(f'Streams aligned. 720p, 1080p and 4K, each with {len(timing)} segments over 96 seconds.')


def check():
    reader, gift = release(), release(True)
    links(reader)
    links(gift)
    require('social.html' in gift['index.html'].read_text(encoding='utf-8'), 'Missing gallery link')
    extras = gift.keys() - reader.keys()
    for reel in ('silence','one-way','four-names','inside-job'):
        require({reel + '.mp4', reel + '.jpg'} <= extras, f'Missing reel or cover: {reel}')
    require('Sparrow-Reels.zip' in extras, 'Missing reel handoff')
    pictures = {name for name in extras if re.fullmatch(r'Sparrow-0[1-5]-[A-Za-z0-9-]+[.]jpg', name)}
    orbit = {f'Sparrow-Orbit-{i:02}.jpg' for i in range(1, 5)}
    albums = {'Sparrow-Carousel.zip': pictures, 'Sparrow-Orbit.zip': orbit}
    for topic in ('Underground','Keepsake'):
        albums[f'Sparrow-{topic}.zip']={f'Sparrow-{topic}-{n:02d}.jpg' for n in range(1,6)}
        require(albums[f'Sparrow-{topic}.zip']<=extras,topic)
    require({f'Sparrow-{key}.jpg' for key in ('Clover','Engineer','Poll','Read','Review','Sample')} <= extras,'Missing image')
    require(len(pictures) == 5 and orbit <= extras and albums.keys() <= extras, 'Missing original images or gallery ZIP files.')
    require(not any(s in reader for s in ('social.html','social.css','social.js')), 'Gallery in public pages')
    for scene in ('dome', 'tower'):
        for scale in ('hi', 'half'):
            for side in ('px', 'nx', 'py', 'ny', 'pz', 'nz'):
                require(f'media/{scene}/{scale}/{side}.webp' in reader, '360° image missing.')
    for name, path in gift.items():
        if name.endswith('.zip'):
            with zipfile.ZipFile(path) as z:
                require(z.testzip() is None, f'Corrupt archive: {name}')
                if name == 'Sparrow-Reels.zip':
                    code = gift['social.js'].read_text(encoding='utf-8')
                    content = json.JSONDecoder().raw_decode(code.split('const campaign=', 1)[1])[0]
                    films = [p for p in content['posts'].values() if p['reel']]
                    require(len(films) == 4 and len(z.namelist()) == 12, name)
                    for i, film in enumerate(films, 1):
                        stem = f"{i:02d} " + film['title']
                        base = stem + '/' + stem
                        for ext, key in [('mp4', 'href'), ('jpg', 'thumb')]:
                            require(z.read(base + '.' + ext) == gift[film[key]].read_bytes(), stem)
                        text = z.read(base + '.txt').decode('utf-8')
                        require(film['alt'] in text and all(c in text for c in film['captions'].values()), stem)
                elif name == 'press/Sparrow-Press-Kit.zip':
                    for image in ('Dan-English.jpg', 'Sparrow-Dan-English.png'):
                        require(z.read(image) == reader['press/' + image].read_bytes(), image)
                else:
                    if name in albums:
                        require(sorted(z.namelist()) == sorted(albums[name]), f'Unexpected archive contents: {name}')
                    for f in z.namelist():
                        if f in gift:
                            require(z.read(f) == gift[f].read_bytes(), f)
    print('Checked both navigation trees, press materials, four reels, four albums, six individual images and 24 cube faces.')
    streaming(reader)
    recover()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edited', action='store_true', help='Skip original file hashes after intentional edits.')
    args = parser.parse_args()
    if not args.edited:
        checksums()
    check()
