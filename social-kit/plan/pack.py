"""Package the four reels in the gift gallery with plain text copy, ready to post."""
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED

gift = Path(__file__).resolve().parents[2] / 'gift'
code = (gift / 'social.js').read_text(encoding='utf-8')
campaign = json.JSONDecoder().raw_decode(code.split('const campaign=', 1)[1])[0]
reels = [post for post in campaign['posts'].values() if post['reel']]
assert len(reels) == 4
archive = gift / 'Sparrow-Reels.zip'
with ZipFile(archive.with_suffix('.partial'), 'w', ZIP_STORED) as bundle:
    for i, post in enumerate(reels, 1):
        base = f"{i:02d} " + post['title']
        caption = '\n\n'.join(f'{network}\n\n{copy}' for network, copy in post['captions'].items())
        text = f"{post['title']}\n{post['format']}\n\n{caption}\n\nVisual description\n\n{post['alt']}\n"
        for ext, content in [('mp4', (gift / post['href']).read_bytes()),
                             ('jpg', (gift / post['thumb']).read_bytes()),
                             ('txt', text.encode('utf-8'))]:
            entry = ZipInfo(f'{base}/{base}.{ext}', date_time=(2026, 12, 25, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            bundle.writestr(entry, content)
archive.with_suffix('.partial').replace(archive)
print(archive.name, archive.stat().st_size, 'bytes')
