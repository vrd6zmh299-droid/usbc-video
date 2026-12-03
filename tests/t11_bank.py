"""Video bank: add several videos at once without opening them; crew tagging; compare from Photos saves B."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
errs = []
def check(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n, x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_context(viewport={'width': 1180, 'height': 820}, device_scale_factor=2).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)))
    pg.goto(APP)
    names = lambda: pg.eval_on_selector_all('#libGrid .card-name', 'els=>els.map(e=>e.textContent)')
    # several picked from the main button: added, not opened
    pg.set_input_files('#fileInput', [SAMPLES + 'sample30.mp4', SAMPLES + 'portrait50.mp4', SAMPLES + 'IMG_0906.MOV'])
    pg.wait_for_function("()=>document.querySelectorAll('#libGrid .card').length===3", timeout=60000)
    check('three added at once', sorted(names()) == ['IMG_0906', 'portrait50', 'sample30'], names())
    check('stays on the clip list', pg.evaluate("()=>!window.__usbc.clip && !document.querySelector('#start').hidden"))
    check('toast says how many', 'Added 3 videos' in pg.inner_text('#toastText'), pg.inner_text('#toastText'))
    check('thumbnails made', pg.evaluate("()=>[...document.querySelectorAll('#libGrid .card-thumb img')].length") == 3)
    # crew tagging: open one, set crew, back, filter, add more via Add videos
    pg.click('#libGrid .card-open'); pg.wait_for_function("()=>window.__usbc.clip", timeout=30000)
    pg.click('#titleBtn'); pg.fill('#dCrew', 'W1 8+'); pg.click('#detailsForm button[type=submit]'); pg.click('#backBtn'); pg.wait_for_timeout(400)
    pg.click('#crewChips .crewchip:nth-child(2)'); pg.wait_for_timeout(200)
    pg.set_input_files('#bankInput', [SAMPLES + 'ntsc.mp4', SAMPLES + 'clip.m4v'])
    pg.wait_for_function("()=>document.querySelectorAll('#libGrid .card').length===3", timeout=60000)
    check('Add videos while viewing a crew tags them with it', sorted(names()) == sorted(['ntsc', 'clip', names()[-1]]) and len(names()) == 3, names())
    pg.screenshot(path=SHOTS + '/90-bank.png')
    # a bad file is skipped
    open(SHOTS + '/bad.mp4', 'wb').write(b'not a video at all' * 100)
    pg.click('#crewChips .crewchip:nth-child(1)')
    pg.set_input_files('#bankInput', [SAMPLES + 'sample30.mp4', SHOTS + '/bad.mp4'])
    pg.wait_for_function("()=>/could not be opened/.test(document.querySelector('#toastText').textContent)", timeout=90000)
    pg.wait_for_function("()=>document.querySelectorAll('#libGrid .card').length===6", timeout=10000)
    check('bad file skipped, good one added', len(names()) == 6, pg.inner_text('#toastText'))
    # opening a banked clip measures its frame rate
    pg.click('#libGrid .card-open'); pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown", timeout=40000)
    check('banked clip opens and gets its frame rate', pg.evaluate("()=>window.__usbc.clip.fps") > 0)
    # compare: clip B from Photos is saved to the bank
    pg.click('#cmpBtn'); pg.wait_for_selector('#cmpModal:not([hidden])')
    with pg.expect_file_chooser() as fc: pg.click('#cmpPhotos')
    fc.value.set_files(SAMPLES + 'portrait50.mp4')
    pg.wait_for_function("()=>window.__usbc.cmp.on", timeout=60000)
    n = pg.evaluate("async()=>(await window.__usbc.LIB.list()).length")
    check('clip B from Photos joins the bank', n == 7, n)
    print(logs or 'no page errors'); b.close()
print('FAILED', errs) if errs else print('ALL PASS')
