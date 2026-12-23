"""Build only the reader website by default. All operations are local."""
import argparse
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent
READER = ROOT / 'site'
EXTRAS = ROOT / 'gift'


def files(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f'Expected an ordinary source folder: {folder.name}')
    found = {}
    for file in sorted(folder.rglob('*')):
        if file.name == '.DS_Store':
            continue
        if any(p.startswith('.') for p in file.relative_to(folder).parts):
            raise ValueError(f'Unexpected hidden file in the release: {file.name}')
        if file.is_symlink():
            raise ValueError(f'Links are not allowed inside the release. Check {file.name}')
        if file.is_file():
            found[file.relative_to(folder).as_posix()] = file
    return found


def digest(file):
    sha = hashlib.sha256()
    with file.open('rb') as src:
        for chunk in iter(lambda: src.read(1024 * 1024), b''):
            sha.update(chunk)
    return sha.hexdigest()


def release(gift=False):
    reader = files(READER)
    overlay = files(EXTRAS)
    if 'social.html' in reader or 'social.html' in reader['index.html'].read_text(encoding='utf-8'):
        raise ValueError('Move the social gallery and its menu links to gift/.')
    if any(path.startswith(('social-kit/', 'gift/', 'master/', '.git/')) for path in reader):
        raise ValueError('The reader site contains private project files.')
    collisions = reader.keys() & overlay.keys()
    shared = {'index.html', 'guide.html', 'press.html', 'site.js', 'sections.js', 'style.css', 'theater.css', '_headers'}
    if collisions - shared:
        raise ValueError('Preview assets also present in the reader site: ' + str(sorted(collisions - shared)))
    if gift:
        if 'social.html' not in overlay:
            raise ValueError('Missing gift/social.html')
        reader.update(overlay)
    return reader


def checked_base(url):
    # Allow a root domain or a simple subdirectory. Keep credentials out of metadata.
    if not re.fullmatch(r'https://[a-zA-Z0-9.-]+(?:/[a-zA-Z0-9_~.-]+)*/?', url):
        raise ValueError('Use a clean HTTPS site URL, with an optional folder.')
    if any(p in ('.','..') for p in urlsplit(url).path.split('/')):
        raise ValueError('Remove relative folders from the public URL.')
    return url.rstrip('/') + '/'


def indexable(dest, url):
    base = checked_base(url)
    prefix = urlsplit(base).path.rstrip('/')
    locations = []
    for page in sorted(dest.glob('*.html')):
        location = base if page.name == 'index.html' else urljoin(base, page.name)
        locations.append(location)
        text = page.read_text(encoding='utf-8')
        text = re.sub(r'<meta name="robots"[^>]*>\s*', '', text)
        text = text.replace('</head>', f'<link rel="canonical" href="{location}">\n</head>')
        if page.name == 'index.html':
            text = text.replace('</head>', f'<meta property="og:url" content="{base}">\n</head>')
            text = text.replace('property="og:image" content="media/', f'property="og:image" content="{base}media/')
            def book(match):
                obj = json.loads(match[2])
                obj['url'] = base
                if obj.get('image'):
                    obj['image'] = urljoin(base, obj['image'])
                return match[1] + json.dumps(obj, ensure_ascii=False) + match[3]
            text = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', book, text, flags=re.S)
        if 'noindex' in text.lower():
            raise ValueError(f'{page.name} still contains a noindex instruction')
        page.write_text(text, encoding='utf-8')
    headers = dest / '_headers'
    lines = [line for line in headers.read_text(encoding='utf-8').splitlines()
             if not line.lower().strip().startswith('x-robots-tag:')]
    headers.write_text(''.join((prefix if s.startswith('/') else '') + s + '\n' for s in lines), encoding='utf-8')
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap += [f'  <url><loc>{loc}</loc></url>' for loc in locations]
    (dest / 'sitemap.xml').write_text('\n'.join(sitemap + ['</urlset>', '']), encoding='utf-8')
    if not prefix:
        (dest / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n', encoding='utf-8')


def build(gift=False, public_url=None):
    if gift and public_url:
        raise ValueError('The gallery is available only in the gift preview.')
    if public_url:
        checked_base(public_url)
    sources = release(gift)
    dest = ROOT / ('gift-preview' if gift else 'dist')
    if dest.is_symlink():
        raise ValueError('Output must be a real folder.')
    if dest.exists():
        # Only refresh a previous build. Do not sweep up someone else's files.
        unknown = files(dest).keys() - sources.keys() - {'sitemap.xml', 'robots.txt'}
        if unknown:
            raise ValueError(f'Move {dest.name}/ aside first. Unrecognized files: {sorted(unknown)}')
    with tempfile.TemporaryDirectory(prefix='.sparrow-build-', dir=ROOT) as tmp:
        staging = Path(tmp) / 'ready'
        for rel, src in sources.items():
            target = staging / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, target)
        if public_url:
            indexable(staging, public_url)
        if not gift and 'social.html' in files(staging):
            raise ValueError('The reader build must exclude the gallery.')
        if dest.exists():
            dest.rename(Path(tmp) / 'old')
        try:
            staging.rename(dest)
        except BaseException:
            if (Path(tmp) / 'old').exists():
                (Path(tmp) / 'old').rename(dest)
            raise
    print(f"{dest.name}/ ready. {len(files(dest))} files. "
          + ('Search metadata enabled.' if public_url else 'Search indexing discouraged.'))
    return dest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--gift', action='store_true', help='Include social examples in gift-preview/')
    modes.add_argument('--public-url', help='Only for an approved launch. Set canonical HTTPS address and allow indexing.')
    args = parser.parse_args()
    build(args.gift, args.public_url)
