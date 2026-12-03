import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
from playwright.sync_api import sync_playwright
errs=[]
def check(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n,x)
    if not c: errs.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,headless=True)
    for fails in (1,2):
        pg=b.new_page(viewport={'width':1180,'height':820}); logs=[]
        pg.on('pageerror',lambda e: logs.append(str(e)))
        # Simulate Safari refusing the first N source URLs with a decode error.
        pg.add_init_script(f"""(()=>{{let n={fails};const real=URL.createObjectURL.bind(URL);
          URL.createObjectURL=o=>(o instanceof Blob && o.size>1e5 && n-- > 0) ? 'blob:null/refused-'+n : real(o);}})()""")
        pg.goto(APP)
        data=open(SAMPLES+'IMG_0906.MOV','rb').read()
        pg.set_input_files('#fileInput',files=[{'name':'IMG_0906.MOV','mimeType':'video/quicktime','buffer':data}])
        pg.wait_for_function("()=>window.__usbc.clip || document.querySelector('#toast').classList.contains('show')",timeout=60000)
        c=pg.evaluate("()=>window.__usbc.clip && window.__usbc.clip.w")
        check(f'opens after {fails} refused attempt(s)', c==1920, pg.inner_text('#toastText'))
        pg.wait_for_function("()=>{const [a,b]=window.__usbc.thumbs.split('/');return +b>0&&a===b}",timeout=30000)
        check('  filmstrip built from fallback source', True, pg.evaluate("()=>window.__usbc.thumbs"))
        print(logs or 'no page errors'); pg.close()
    pg=b.new_page(); pg.add_init_script("(()=>{const real=URL.createObjectURL.bind(URL);URL.createObjectURL=o=>(o instanceof Blob&&o.size>1e5)?'blob:null/x':real(o);})()")
    pg.goto(APP)
    pg.set_input_files('#fileInput',files=[{'name':'IMG_0906.MOV','mimeType':'video/quicktime','buffer':open(SAMPLES+'IMG_0906.MOV','rb').read()}])
    pg.wait_for_function("()=>document.querySelector('#toast').classList.contains('show')",timeout=90000)
    t=pg.inner_text('#toastText'); check('all fail -> clear message, back on start', '3 ways tried' in t and pg.evaluate("()=>!document.querySelector('#start').hidden"), t)
    b.close()
print('FAILED',errs) if errs else print('ALL PASS')
