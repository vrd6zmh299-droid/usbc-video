"""Compare: pick clip B from the library, catch alignment, frame-locked stepping, play/pause sync, overlay."""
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
    def openf(f):
        pg.set_input_files('#fileInput', SAMPLES + f)
        pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown && window.__usbc.clip.saved", timeout=40000)
    def goto(frame):
        cur = pg.evaluate("()=>window.__usbc.frame")
        for _ in range(abs(frame - cur)): pg.keyboard.press('ArrowRight' if frame > cur else 'ArrowLeft')
        pg.wait_for_timeout(150)
    openf('sample30.mp4'); goto(10); pg.click('#catchBtn'); pg.click('#backBtn'); pg.wait_for_timeout(500)
    openf('ntsc.mp4'); goto(40); pg.click('#catchBtn'); goto(20)
    pg.click('#cmpBtn'); pg.wait_for_selector('#cmpModal:not([hidden]) .cmp-row')
    check('library clip offered', 'catches marked' in pg.inner_text('#cmpList'), pg.inner_text('#cmpList'))
    pg.click('#cmpList .cmp-row'); pg.wait_for_function("()=>window.__usbc.cmp.on", timeout=30000); pg.wait_for_timeout(600)
    c = pg.evaluate("()=>window.__usbc.cmp")
    check('lined up at the catch', abs(c['offset'] - (10.5/30 - 40.5/29.97)) < 1e-6, c['offset'])
    check('A sits on its catch', pg.evaluate("()=>window.__usbc.frame") == 40)
    check('B shows its catch frame', abs(c['bTime'] - 10.5/30) < 0.02, c['bTime'])
    pg.screenshot(path=SHOTS + '/60-compare-side.png')
    goto(43); pg.wait_for_timeout(300)
    c = pg.evaluate("()=>window.__usbc.cmp")
    check('stepping A steps B', abs(c['bTime'] - 13.5/30) < 0.02, c['bTime'])
    pg.click('#cmpNext'); pg.wait_for_timeout(300)
    c2 = pg.evaluate("()=>window.__usbc.cmp")
    check('nudge B one frame', abs(c2['bTime'] - 14.5/30) < 0.02, c2['bTime'])
    pg.click('#playBtn'); pg.wait_for_timeout(700)
    c = pg.evaluate("()=>window.__usbc.cmp"); ta = pg.evaluate("()=>window.__usbc.time")
    check('B plays with A', not c['bPaused'] and abs(c['bTime'] - (ta + c['offset'])) < 0.15, (c['bTime'], ta + c['offset']))
    pg.click('#playBtn'); pg.wait_for_timeout(400)
    check('B pauses with A', pg.evaluate("()=>window.__usbc.cmp.bPaused"))
    # drawing on B's half does nothing; on A's half it draws
    st = pg.locator('#stage').bounding_box(); n0 = pg.evaluate("()=>window.__usbc.strokes.length")
    pg.mouse.move(st['x'] + st['width'] * 0.75, st['y'] + 200); pg.mouse.down(); pg.mouse.move(st['x'] + st['width'] * 0.8, st['y'] + 260, steps=4); pg.mouse.up()
    check('no drawing on clip B', pg.evaluate("()=>window.__usbc.strokes.length") == n0)
    pg.mouse.move(st['x'] + 150, st['y'] + 300); pg.mouse.down(); pg.mouse.move(st['x'] + 300, st['y'] + 340, steps=4); pg.mouse.up()
    check('drawing on clip A', pg.evaluate("()=>window.__usbc.strokes.length") == n0 + 1)
    pg.click('#cmpMode button[data-v="overlay"]'); pg.wait_for_timeout(300)
    check('overlay shows strength slider', pg.is_visible('#cmpOpacity'))
    pg.screenshot(path=SHOTS + '/61-compare-overlay.png')
    pg.click('#cmpClose'); pg.wait_for_timeout(200)
    check('close compare', not pg.evaluate("()=>window.__usbc.cmp.on") and pg.is_hidden('#videoB'))
    r = pg.evaluate("()=>window.__usbc.videoRect()"); sw = st['width']
    check('clip A uses the full stage again', r['w'] > sw * 0.9, r)
    print(logs or 'no page errors'); b.close()
print('FAILED', errs) if errs else print('ALL PASS')
