"""Shared paths for the browser tests. Run from the repo root:
     sh tests/make_samples.sh && python3 tests/t1.py
   CHROME can point at a Chrome/Chromium binary; otherwise Playwright's own is used."""
import os, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = os.environ.get('APP_URL', (ROOT / 'index.html').as_uri())
SAMPLES = str(ROOT / 'tests' / 'samples') + '/'
SHOTS = str(ROOT / 'tests' / 'shots')
os.makedirs(SHOTS, exist_ok=True)
CHROME = os.environ.get('CHROME') or None
