"""Catch/finish markers: rate, drive/recovery, seat timing, persistence."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
errs = []
def check(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n, x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    pg = b.new_context(viewport={'width': 1180, 'height': 820}, device_scale_factor=2).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)))
    pg.goto(APP)
    pg.set_input_files('#fileInput', SAMPLES + 'sample30.mp4')
    pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown && window.__usbc.clip.saved", timeout=40000)
    def goto(frame):
        pg.evaluate(f"()=>{{}}"); cur = pg.evaluate("()=>window.__usbc.frame")
        for _ in range(abs(frame - cur)): pg.keyboard.press('ArrowRight' if frame > cur else 'ArrowLeft')
        pg.wait_for_timeout(120)
    # 30 fps clip: catches every 60 frames (2.0 s → 30 spm), finish 20 frames after each catch
    for c in (10, 70, 130):
        goto(c); pg.click('#catchBtn')
        goto(c + 20); pg.click('#finishBtn')
    st = pg.evaluate("()=>window.__usbc.strokeStats()")
    check('rate 30 spm', abs(st['rate'] - 30) < 1e-6, st['rate'])
    check('drive 0.667 s', abs(st['drive'] - 20/30) < 1e-6, st['drive'])
    check('recovery 1.333 s, ratio 1:2', abs(st['recovery'] - 40/30) < 1e-6 and abs(st['ratio'] - 2) < 1e-6, (st['recovery'], st['ratio']))
    check('chip shows rate', pg.inner_text('#strokesBtn') == '30.0 spm', pg.inner_text('#strokesBtn'))
    goto(70); pg.wait_for_timeout(150)
    check('badge on a catch frame', pg.is_visible('#mkBadge') and pg.inner_text('#mkBadge') == 'Catch, stroke 2', pg.inner_text('#mkBadge'))
    check('catch button shows pressed', pg.get_attribute('#catchBtn', 'aria-pressed') == 'true')
    pg.screenshot(path=SHOTS + '/50-markers.png')
    # toggle off + undo
    pg.click('#catchBtn'); check('tap again removes', len(pg.evaluate("()=>window.__usbc.markers")) == 5)
    pg.click('#toastAction'); check('undo restores', len(pg.evaluate("()=>window.__usbc.markers")) == 6)
    # slow-motion footage
    pg.click('#strokesBtn'); pg.wait_for_timeout(150)
    pg.click('#tsSeg button[data-v="0.25"]')
    check('quarter-speed footage → 120 spm', abs(pg.evaluate("()=>window.__usbc.strokeStats().rate") - 120) < 1e-6)
    pg.click('#tsSeg button[data-v="1"]')
    # seat timing: 8+, seats catch over frames 100..103
    pg.click('#seatModeBtn'); pg.wait_for_timeout(100)
    pg.screenshot(path=SHOTS + '/51-strokes-panel.png')
    pg.mouse.click(5, 5); pg.wait_for_timeout(100)
    for frame, seats in [(100, [8, 7]), (101, [6, 5, 4]), (102, [3, 2]), (103, [1])]:
        goto(frame)
        for seat in seats:
            pg.click('#catchBtn'); pg.wait_for_selector('#seatPop:not([hidden])')
            pg.click(f'#seatGrid button:nth-child({seat})')
    cl = pg.evaluate("()=>window.__usbc.seatClusters()")
    check('one stroke, 8 seats', len(cl) == 1 and len(cl[0]['marks']) == 8, len(cl))
    check('spread 3 frames = 100 ms', cl[0]['frames'] == 3 and cl[0]['ms'] == 100, (cl[0]['frames'], cl[0]['ms']))
    pg.click('#strokesBtn'); pg.wait_for_timeout(200); pg.screenshot(path=SHOTS + '/52-crew-timing.png')
    pg.mouse.click(5, 5)
    # persistence through the library
    n = len(pg.evaluate("()=>window.__usbc.markers"))
    pg.click('#backBtn'); pg.wait_for_selector('#libGrid .card'); pg.click('#libGrid .card-open')
    pg.wait_for_function("()=>window.__usbc.clip", timeout=30000)
    check('markers saved with the clip', len(pg.evaluate("()=>window.__usbc.markers")) == n and pg.inner_text('#strokesBtn') == '30.0 spm', n)
    print(logs or 'no page errors'); b.close()
print('FAILED', errs) if errs else print('ALL PASS')
