import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
errs=[]
def check(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n,x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,headless=True)   # default autoplay policy this time
    pg=b.new_page(viewport={'width':1180,'height':820}); logs=[]
    pg.on('pageerror',lambda e: logs.append(str(e)))
    pg.goto(APP)
    for f,mime in [('IMG_0906.MOV','video/quicktime'),('noext_clip',''),('clip.m4v','video/x-m4v')]:
        data=open(SAMPLES+''+f,'rb').read()
        if not pg.evaluate("()=>!document.querySelector('#start').hidden"):
            pg.click('#binBtn'); pg.click('#cOk')
        pg.set_input_files('#fileInput',files=[{'name':f,'mimeType':mime,'buffer':data}])
        pg.wait_for_function("()=>window.__usbc.clip || (document.querySelector('#toast').classList.contains('show'))",timeout=30000)
        c=pg.evaluate("()=>window.__usbc.clip && {w:window.__usbc.clip.w,h:window.__usbc.clip.h,d:window.__usbc.clip.duration}")
        pl=pg.evaluate("()=>window.__usbc.playing")
        check(f'opens {f} ({mime or "no type"})', bool(c) and not pl, (c, pg.inner_text('#toastText') if not c else ''))
        pg.wait_for_timeout(600)
        check(f'  sits on frame 1, paused', pg.evaluate("()=>window.__usbc.frame")==0 and not pg.evaluate("()=>window.__usbc.playing"))
        if f.endswith('MOV'): pg.screenshot(path=SHOTS+'/30-mov.png')
    print(logs or 'no page errors'); b.close()
print('FAILED',errs) if errs else print('ALL PASS')
