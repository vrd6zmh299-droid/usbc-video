"""Voice-over: records stage + microphone; drawings appear in the output; guards while recording."""
import sys, os, subprocess, json; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
from PIL import Image
errs = []
def check(n, c, x=''):
    print(('PASS ' if c else 'FAIL ') + n, x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True, args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 1180, 'height': 820}, device_scale_factor=2, accept_downloads=True, permissions=['microphone'])
    pg = ctx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)))
    pg.goto(APP)
    pg.set_input_files('#fileInput', SAMPLES + 'sample30.mp4')
    pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.saved", timeout=40000)
    pg.click('#recBtn'); pg.wait_for_function("()=>window.__usbc.recording", timeout=10000)
    check('recording starts', pg.inner_text('#recLabel') == 'Stop' and pg.is_visible('#recPill'))
    check('export and back are locked while recording', pg.is_disabled('#exportBtn') and pg.is_disabled('#backBtn'))
    check('clip muted while recording', pg.evaluate("()=>document.querySelector('#video').muted"))
    pg.wait_for_timeout(800)
    pg.click('.sw[data-color="#FFFFFF"]'); pg.click('#sizeBtn'); pg.click('.preset[data-size="12"]'); pg.mouse.click(5, 5)
    st = pg.locator('#stage').bounding_box(); sx, sy = st['x'], st['y']
    pg.mouse.move(sx + 300, sy + 400); pg.mouse.down(); pg.mouse.move(sx + 700, sy + 400, steps=10); pg.mouse.up()
    pg.click('#playBtn'); pg.wait_for_timeout(1200); pg.click('#playBtn'); pg.wait_for_timeout(600)
    pg.screenshot(path=SHOTS + '/70-recording.png')
    pg.click('#recBtn'); pg.wait_for_selector('#resultModal:not([hidden])', timeout=20000)
    check('result offered', pg.inner_text('#rTitle') == 'Voice-over ready', pg.inner_text('#rBody'))
    check('clip sound restored', not pg.evaluate("()=>document.querySelector('#video').muted"))
    with pg.expect_download() as d: pg.click('#rDownload')
    out = SHOTS + '/' + d.value.suggested_filename; d.value.save_as(out); print('saved', d.value.suggested_filename)
    pg.click('#rDone')
    stage_w = st['width']
    print(logs or 'no page errors'); b.close()
probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', out], capture_output=True, text=True).stdout)
kinds = sorted(s['codec_type'] for s in probe['streams'])
check('video and audio tracks', kinds == ['audio', 'video'], kinds)
dur = float(probe['format'].get('duration', 0) or 0)
check('has a sensible length', 2.5 < dur < 15, dur)
vs = [s for s in probe['streams'] if s['codec_type'] == 'video'][0]
W = int(vs['width']); k = W / stage_w
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-sseof', '-0.5', '-i', out, '-frames:v', '1', SHOTS + '/71-voiceover-last.png'])
im = Image.open(SHOTS + '/71-voiceover-last.png').convert('RGB')
px = im.getpixel((int(500 * k), int(400 * k)))
check('drawn line is in the recording', min(px) > 200, px)
print('FAILED', errs) if errs else print('ALL PASS')
