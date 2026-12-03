"""Shared settings for the browser tests. Run from the repo root:
     sh tests/make_samples.sh && python3 tests/t1.py
   The app is served over http://127.0.0.1 (like real hosting, and so browser
   storage works). CHROME can point at a Chrome/Chromium binary; otherwise
   Playwright's own browser is used."""
import os, pathlib, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
ROOT = pathlib.Path(__file__).resolve().parent.parent
SAMPLES = str(ROOT / 'tests' / 'samples') + '/'
SHOTS = str(ROOT / 'tests' / 'shots')
os.makedirs(SHOTS, exist_ok=True)
CHROME = os.environ.get('CHROME') or None

class _Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
_srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(_Quiet, directory=str(ROOT)))
threading.Thread(target=_srv.serve_forever, daemon=True).start()
APP = os.environ.get('APP_URL', f'http://127.0.0.1:{_srv.server_address[1]}/index.html')
