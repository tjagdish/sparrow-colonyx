"""Loopback-only private screening. Never exposes files outside the five-item allowlist."""
import argparse, os, re, sys, webbrowser, threading, socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from contextlib import suppress
ASSETS={'/index.html':'text/html; charset=utf-8','/dawn.jpg':'image/jpeg','/mark.png':'image/png','/sparrow.png':'image/png','/Sparrow-4K.mp4':'video/mp4'}
BASE=Path(__file__).resolve().parents[2]/'out/v5/site'
class Projection(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    server_version='Screening'
    sys_version=''
    def log_message(self,*args):pass
    def do_GET(self):self.serve(True)
    def do_HEAD(self):self.serve(False)
    def serve(self,body):
        if self.headers.get('Host','').lower() not in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}'):
            return self.send_error(403)
        if self.headers.get('Sec-Fetch-Site')=='cross-site' and self.headers.get('Sec-Fetch-Mode')!='navigate':
            return self.send_error(403)
        path=urlsplit(self.path).path
        if path=='/':path='/index.html'
        if path not in ASSETS:return self.send_error(404)
        p=BASE/path[1:]
        if not p.is_file() or p.is_symlink():return self.send_error(404)
        with p.open('rb') as source:
            n=os.fstat(source.fileno()).st_size
            a,b=0,n-1;header=self.headers.get("Range")
            if header:
                m=re.fullmatch(r'bytes=(\d{0,18})-(\d{0,18})',header.strip())
                if not m or not any(m.groups()):return self.bad_range(n)
                x,y=m.groups()
                if not x:a=max(0,n-int(y))
                else:
                    a=int(x)
                    if y:b=min(n-1,int(y))
                if a>=n or a>b:return self.bad_range(n)
            self.send_response(206 if header else 200)
            self.send_header('Content-Type',ASSETS[path])
            self.send_header('Content-Length',str(b-a+1))
            self.send_header('Accept-Ranges','bytes')
            if header:self.send_header('Content-Range',f'bytes {a}-{b}/{n}')
            self.send_header('Cache-Control','private, no-store')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self'; media-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            if not body:return
            source.seek(a);remaining=b-a+1
            with suppress(OSError):
                while remaining:
                    block=source.read(min(remaining,256*1024))
                    if not block:return
                    self.wfile.write(block)
                    remaining-=len(block)
    def bad_range(self,n):
        self.send_response(416)
        self.send_header('Content-Range',f'bytes */{n}')
        self.send_header('Content-Length','0')
        self.end_headers()
class PrivateServer(ThreadingHTTPServer):
    daemon_threads=True
    def handle_error(self,request,client_address):
        if not issubclass(sys.exc_info()[0],(ConnectionResetError,BrokenPipeError)):super().handle_error(request,client_address)
def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--open',action='store_true')
    parser.add_argument('--port',type=int,default=43619)
    args=parser.parse_args()
    with PrivateServer(('127.0.0.1',args.port),Projection) as http:
        url=f'http://127.0.0.1:{http.server_port}/'
        print('Screening on this Mac only',url,flush=True)
        if args.open:threading.Timer(.25,webbrowser.open,args=(url,)).start()
        with suppress(KeyboardInterrupt):http.serve_forever()
if __name__=='__main__':run()
