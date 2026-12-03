"""Clip library: clips persist across reloads, crew filters, delete from a card."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
errs = []
def check(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n, x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = b.new_context(viewport={'width': 1180, 'height': 820}, device_scale_factor=2); pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)))
    pg.goto(APP)
    check('empty library hidden', pg.evaluate("()=>document.querySelector('#library').hidden"))
    for f, name, crew in [('sample30.mp4', 'Catch timing', 'W1 8+'), ('portrait50.mp4', 'Erg technique', 'M2 4+'), ('ntsc.mp4', 'Finish height', 'W1 8+')]:
        pg.set_input_files('#fileInput', SAMPLES + f)
        pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.saved", timeout=40000)
        pg.click('#titleBtn'); pg.fill('#dName', name); pg.fill('#dCrew', crew); pg.click('#detailsForm button[type=submit]')
        pg.click('#backBtn'); pg.wait_for_timeout(400)
    names = pg.eval_on_selector_all('#libGrid .card-name', 'els=>els.map(e=>e.textContent)')
    check('three clips, newest first', names == ['Finish height', 'Erg technique', 'Catch timing'], names)
    chips = pg.eval_on_selector_all('#crewChips .crewchip', 'els=>els.map(e=>e.textContent)')
    check('crew filters', chips == ['All crews', 'M2 4+', 'W1 8+'], chips)
    pg.screenshot(path=SHOTS + '/40-library.png')
    pg.click('#crewChips .crewchip:nth-child(3)'); pg.wait_for_timeout(200)
    names = pg.eval_on_selector_all('#libGrid .card-name', 'els=>els.map(e=>e.textContent)')
    check('filter by W1 8+', names == ['Finish height', 'Catch timing'], names)
    pg.reload(); pg.wait_for_selector('#libGrid .card', timeout=5000)
    check('library survives a reload', len(pg.query_selector_all('#libGrid .card')) == 3)
    pg.click('#libGrid .card:nth-child(2) .card-del'); pg.click('#cOk'); pg.wait_for_timeout(300)
    names = pg.eval_on_selector_all('#libGrid .card-name', 'els=>els.map(e=>e.textContent)')
    check('delete from card', names == ['Finish height', 'Catch timing'], names)
    pg.click('#titleBtn') if pg.is_visible('#titleBtn') else None
    pg.click('#libGrid .card:nth-child(1) .card-open'); pg.wait_for_function("()=>window.__usbc.clip", timeout=30000)
    check('reopen keeps name and crew', pg.inner_text('#titleText') == 'Finish height' and pg.inner_text('#crewText') == 'W1 8+')
    pg.wait_for_function("()=>window.__usbc.clip.fpsKnown", timeout=30000)
    check('frame rate known after reopening', pg.evaluate("()=>window.__usbc.clip.fps") == 29.97)
    pg.click('#backBtn')
    pg.set_viewport_size({'width': 820, 'height': 1180}); pg.wait_for_timeout(300); pg.screenshot(path=SHOTS + '/41-library-portrait.png')
    print(logs or 'no page errors'); b.close()
print('FAILED', errs) if errs else print('ALL PASS')
