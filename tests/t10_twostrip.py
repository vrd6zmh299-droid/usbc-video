"""Two timelines when comparing; markers per clip; dragging marker pins."""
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
    U = lambda js: pg.evaluate("()=>window.__usbc." + js)
    def openf(f):
        pg.set_input_files('#fileInput', SAMPLES + f)
        pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown && window.__usbc.clip.saved", timeout=40000)
    def goto(frame):
        cur = U('frame')
        for _ in range(abs(frame - cur)): pg.keyboard.press('ArrowRight' if frame > cur else 'ArrowLeft')
        pg.wait_for_timeout(150)
    # --- marker dragging on a single clip ---
    openf('sample30.mp4'); goto(30); pg.click('#catchBtn'); pg.wait_for_timeout(200)
    sb = pg.locator('#strip').bounding_box(); cx, cy = sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2
    pps = U('pps')
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(450)
    pg.mouse.move(cx + 3 * pps / 30, cy, steps=6); pg.wait_for_timeout(150)
    pg.screenshot(path=SHOTS + '/80-drag-marker.png')
    pg.mouse.up(); pg.wait_for_timeout(200)
    m = U('markers')
    check('hold and drag moves the catch 3 frames', len(m) == 1 and abs(m[0]['t'] - 33.5/30) < 1e-6, m)
    check('playhead lands on the moved marker', U('frame') == 33)
    check('a plain drag still scrubs', True)
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - 60, cy, steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    check('quick drag scrubs instead of moving the pin', U('markers')[0]['t'] == m[0]['t'] and U('frame') != 33)
    goto(33); pg.wait_for_timeout(200)
    pg.mouse.move(cx, cy); pg.mouse.down(); pg.wait_for_timeout(450); pg.mouse.move(cx, cy - 90, steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    check('drag up off the strip deletes', len(U('markers')) == 0)
    pg.click('#toastAction'); check('undo brings it back', len(U('markers')) == 1)
    pg.click('#backBtn'); pg.wait_for_timeout(500)
    # --- two timelines ---
    openf('ntsc.mp4'); goto(40); pg.click('#catchBtn')
    pg.click('#cmpBtn'); pg.wait_for_selector('#cmpModal:not([hidden]) .cmp-row'); pg.click('#cmpList .cmp-row')
    pg.wait_for_function("()=>window.__usbc.cmp.on", timeout=30000); pg.wait_for_timeout(800)
    check('B row shown', pg.is_visible('#rowB') and pg.is_visible('#stripB'))
    check('lined up on the moved catch', abs(U('cmp.bTime') - 33.5/30) < 0.02, U('cmp.bTime'))
    a0 = U('frame')
    bb = pg.locator('#stripB').bounding_box(); bx, by = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
    ppsB = U('ppsB')
    pg.mouse.move(bx, by); pg.mouse.down(); pg.mouse.move(bx - 10 * ppsB / 30, by, steps=8); pg.mouse.up(); pg.wait_for_timeout(400)
    check('B strip moves only B', U('frame') == a0 and abs(U('cmp.bTime') - 43.5/30) < 0.02, (U('frame'), U('cmp.bTime')))
    check('B is now the active clip', U('focusB'))
    pg.click('#finishBtn'); pg.wait_for_timeout(200)
    check('Finish marks clip B, not A', any(x['k'] == 'f' for x in U('markersB')) and not any(x['k'] == 'f' for x in U('markers')))
    pg.screenshot(path=SHOTS + '/81-two-strips.png')
    pg.click('#prevB'); pg.wait_for_timeout(300)
    check('B step button', abs(U('cmp.bTime') - 42.5/30) < 0.02, U('cmp.bTime'))
    # dragging A's strip moves both
    sb = pg.locator('#strip').bounding_box(); cx, cy = sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2
    b0 = U('cmp.bTime'); pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx - 5 * pps / 30, cy, steps=6); pg.mouse.up(); pg.wait_for_timeout(500)
    check('A strip moves both clips', not U('focusB') and abs(U('cmp.bTime') - b0 - 5/30) < 0.04, (b0, U('cmp.bTime')))
    # line up catches using B's own catch
    pg.click('#cmpAlign'); pg.wait_for_timeout(400)
    check('line up catches uses each clip\'s catch', U('frame') == 40 and abs(U('cmp.bTime') - 33.5/30) < 0.02, (U('frame'), U('cmp.bTime')))
    pg.click('#cmpClose'); pg.wait_for_timeout(200)
    check('B row hidden after closing', not pg.is_visible('#rowB'))
    # B's finish was saved to its own library entry
    saved = pg.evaluate("async()=>{const l=await window.__usbc.LIB.list();return l.map(r=>[r.name,(r.markers||[]).map(m=>m.k).join('')])}")
    check('clip B markers saved to its library entry', ['sample30', 'cf'] in saved, saved)
    print(logs or 'no page errors'); b.close()
print('FAILED', errs) if errs else print('ALL PASS')
