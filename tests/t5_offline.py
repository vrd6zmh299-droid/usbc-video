"""Checks the app opens with no network once it has been visited (service worker)."""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(__file__))
from conf import ROOT, SAMPLES, CHROME
from playwright.sync_api import sync_playwright
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765', '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1); errs = []
def check(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n, x)
    if not c: errs.append(n)
try:
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True)
        ctx = b.new_context(viewport={'width': 1180, 'height': 820}); pg = ctx.new_page()
        pg.goto('http://localhost:8765/')
        pg.wait_for_function("async()=>{const r=await navigator.serviceWorker.ready;return !!r.active}", timeout=30000)
        pg.reload(); pg.wait_for_timeout(500)
        check('controlled by the offline cache', pg.evaluate("()=>!!navigator.serviceWorker.controller"))
        ctx.set_offline(True)
        pg.reload(); pg.wait_for_timeout(500)
        check('opens offline', pg.is_visible('#chooseBtn'))
        pg.set_input_files('#fileInput', SAMPLES + 'sample30.mp4')
        pg.wait_for_function("()=>window.__usbc.clip", timeout=30000)
        check('plays a clip offline', pg.evaluate("()=>window.__usbc.clip.w") == 1280)
        b.close()
finally:
    srv.terminate()
print('FAILED', errs) if errs else print('ALL PASS')
