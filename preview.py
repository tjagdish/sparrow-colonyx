"""Serve one previously built tree on the loopback interface. No deployment."""
import argparse
import mimetypes
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit
from build import ROOT, files

MIME = {'.m3u8': 'application/vnd.apple.mpegurl', '.m4s': 'video/iso.segment',
        '.woff2': 'font/woff2', '.js': 'text/javascript', '.mp4': 'video/mp4',
        '.webp': 'image/webp', '.zip': 'application/zip'}


def bounds(spec, size):
    if not spec:
        return 0, size - 1
    match = re.fullmatch(r'bytes=(\d{0,18})-(\d{0,18})', spec.strip())
    if not match or not any(match.groups()):
        raise ValueError
    left, right = match.groups()
    start = int(left) if left else max(0, size - int(right))
    end = min(size - 1, int(right)) if left and right else size - 1
    if end < start:
        raise ValueError
    return start, end


def handler(directory, mount):
    table = files(directory)
    table.pop('_headers', None)
    class Request(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.send_file(False)

        def do_GET(self):
            self.send_file(True)

        def send_file(self, body):
            path = unquote(urlsplit(self.path).path)
            if not path.startswith(mount):
                return self.send_error(404)
            name = path[len(mount):] or 'index.html'
            if name in ('press', 'guide'):
                name += '.html'
            file = table.get(name)
            if file is None or not file.is_file():
                return self.send_error(404)
            size = file.stat().st_size
            requested = self.headers.get('Range')
            try:
                start, end = bounds(requested, size)
            except ValueError:
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            self.send_response(206 if requested else 200)
            mime = MIME.get(file.suffix) or mimetypes.guess_type(name)[0] or 'application/octet-stream'
            self.send_header('Content-Type', mime)
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Robots-Tag', 'noindex, nofollow, noarchive')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Accept-Ranges', 'bytes')
            if requested:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            length = end - start + 1
            self.send_header('Content-Length', str(length))
            if file.suffix == '.zip':
                self.send_header('Content-Disposition', f'attachment; filename="{file.name}"')
            self.end_headers()
            if body:
                try:
                    with file.open('rb') as src:
                        src.seek(start)
                        while length:
                            block = src.read(min(length, 128 * 1024))
                            if not block:
                                break
                            self.wfile.write(block)
                            length -= len(block)
                except (BrokenPipeError, ConnectionResetError):
                    pass
    return Request


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--mount', default='/', help='Optional folder to test, e.g. /books/sparrow/')
    parser.add_argument('--gift', action='store_true', help='Use gift-preview/ instead of dist/')
    args = parser.parse_args()
    if not re.fullmatch(r'/(?:[A-Za-z0-9_-]+/)*', args.mount):
        parser.error('Use a path with a leading and trailing slash, e.g. /books/sparrow/')
    root = ROOT / ('gift-preview' if args.gift else 'dist')
    if not (root / 'index.html').is_file() or root.is_symlink():
        parser.error('Run python3 build.py' + (' --gift' if args.gift else '') + ' first.')
    with ThreadingHTTPServer(('127.0.0.1', args.port), handler(root, args.mount)) as server:
        print(f'Preview {root.name}/ at http://127.0.0.1:{server.server_port}{args.mount}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
