import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
out = SHOTS; errs = []
from playwright.sync_api import sync_playwright
def check(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n,x); 
    if not c: errs.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    ctx=b.new_context(viewport={'width':1024,'height':768},device_scale_factor=2,has_touch=True)
    pg=ctx.new_page(); logs=[]
    pg.on('console',lambda m: logs.append(m.type+': '+m.text) if m.type in('error','warning') else None)
    pg.on('pageerror',lambda e: logs.append('PAGEERROR: '+str(e)))
    pg.goto(APP)
    pg.set_input_files('#fileInput',SAMPLES+'ntsc.mp4')
    pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown",timeout=30000)
    c=pg.evaluate("()=>({...window.__usbc.clip})"); check('29.97 detected', c['fps']==29.97, c['fps'])
    tb=pg.evaluate("()=>{const t=document.querySelector('#toolbar');return [t.scrollHeight,t.clientHeight,[...t.querySelectorAll('button')].map(b=>Math.round(b.getBoundingClientRect().height))]}")
    check('toolbar fits at 1024x768', tb[0]<=tb[1], tb)
    cdp=ctx.new_cdp_session(pg)
    st=pg.locator('#stage').bounding_box(); sx,sy=st['x'],st['y']
    def touch(type,pts): cdp.send('Input.dispatchTouchEvent',{'type':type,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    def pen(type,x,y,force,buttons=1): cdp.send('Input.dispatchMouseEvent',{'type':type,'x':x,'y':y,'button':'left','buttons':buttons,'clickCount':1,'pointerType':'pen','force':force})
    # before any Pencil is used, a finger draws
    touch('touchStart',[(sx+200,sy+200)]); touch('touchMove',[(sx+260,sy+240)]); touch('touchEnd',[])
    check('finger draws before a Pencil is used', pg.evaluate("()=>window.__usbc.strokes.length")==1 and pg.evaluate("()=>window.__usbc.fingerDraw"))
    # palm rejection: pen down, then a touch lands and moves -> ignored
    pen('mousePressed',sx+300,sy+300,0.4)
    for i in range(1,10): pen('mouseMoved',sx+300+i*10,sy+300,0.5)
    touch('touchStart',[(sx+500,sy+450)]); touch('touchMove',[(sx+560,sy+480)]); 
    for i in range(10,20): pen('mouseMoved',sx+300+i*10,sy+300,0.5)
    pen('mouseReleased',sx+500,sy+300,0,0); touch('touchMove',[(sx+600,sy+500)]); touch('touchEnd',[])
    v=pg.evaluate("()=>window.__usbc.view"); check('palm ignored while pen draws', pg.evaluate("()=>window.__usbc.strokes.length")==2 and abs(v['panX'])<1e-6 and v['zoom']==1, v)
    check('using the Pencil switches fingers to move and zoom', not pg.evaluate("()=>window.__usbc.fingerDraw") and pg.get_attribute('#fingerBtn','aria-pressed')=='false')
    n1=pg.evaluate("()=>window.__usbc.strokes.length")
    touch('touchStart',[(sx+200,sy+200)]); touch('touchMove',[(sx+260,sy+240)]); touch('touchEnd',[])
    check('after the Pencil, one finger pans', pg.evaluate("()=>window.__usbc.strokes.length")==n1 and pg.evaluate("()=>window.__usbc.view.panX")==0)
    # zoom in then draw with pen; stroke stays glued to image point
    pg.mouse.move(sx+400,sy+300); pg.mouse.wheel(0,-600); pg.wait_for_timeout(700)
    r=pg.evaluate("()=>window.__usbc.videoRect()")
    pen('mousePressed',sx+400,sy+300,0.5); pen('mouseMoved',sx+450,sy+300,0.5); pen('mouseReleased',sx+450,sy+300,0,0)
    s=pg.evaluate("()=>window.__usbc.strokes.at(-1)")
    check('stroke stored in image coords under zoom', s and abs(s['pts'][0]-(400-r['x'])/r['w'])<1e-6, (s['pts'][:3] if s else None))
    pg.screenshot(path=out+'/20-1024-zoomed.png')
    pg.click('#zoomPill')
    # finger drawing toggle
    pg.click('#fingerBtn'); pg.wait_for_timeout(100); pg.screenshot(path=out+'/21-finger-on.png')
    check('hand button turns finger drawing on', pg.evaluate("()=>window.__usbc.fingerDraw"))
    n0=pg.evaluate("()=>window.__usbc.strokes.length")
    touch('touchStart',[(sx+200,sy+400)]); 
    for i in range(1,8): touch('touchMove',[(sx+200+i*15,sy+400+i*5)])
    touch('touchEnd',[])
    check('finger draws when enabled', pg.evaluate("()=>window.__usbc.strokes.length")==n0+1, n0)
    touch('touchStart',[(sx+300,sy+300),(sx+400,sy+300)]); touch('touchMove',[(sx+250,sy+300),(sx+450,sy+300)]); touch('touchEnd',[])
    check('two fingers still pinch, no stray stroke', pg.evaluate("()=>window.__usbc.strokes.length")==n0+1 and pg.evaluate("()=>window.__usbc.view.zoom")>1.5)
    pg.click('#zoomPill')
    # play to end, press play again -> restarts
    pg.evaluate("()=>{document.querySelector('#video').currentTime=3.6}"); pg.wait_for_timeout(300)
    pg.click('#playBtn'); pg.wait_for_timeout(1200)
    e=pg.evaluate("()=>({p:window.__usbc.playing,f:window.__usbc.frame,txt:document.querySelector('#frameText').textContent})"); check('stops at end', not e['p'], e)
    pg.click('#playBtn'); pg.wait_for_timeout(400); t=pg.evaluate("()=>window.__usbc.time"); check('play at end restarts', pg.evaluate("()=>window.__usbc.playing") and t<1.5, t)
    pg.click('#playBtn'); pg.wait_for_timeout(250)
    # paused frame counter matches what the video shows
    ok=pg.evaluate("()=>{const v=document.querySelector('#video');return Math.floor(v.currentTime*29.97+1e-4)===window.__usbc.frame}"); check('paused frame counter consistent', ok)
    # bad json
    import os; open(SHOTS+'/bad.json','w').write('{"hello":1}')
    pg.set_input_files('#jsonInput',SHOTS+'/bad.json'); pg.wait_for_timeout(200); check('bad json rejected', 'not a drawings file' in pg.inner_text('#toastText'))
    # not a video
    pg.click('#binBtn'); pg.click('#cOk'); pg.wait_for_timeout(200)
    pg.set_input_files('#fileInput',SHOTS+'/bad.json'); pg.wait_for_timeout(300); check('non-video rejected', 'could not be opened' in pg.inner_text('#toastText') and pg.evaluate("()=>!window.__usbc.clip"))
    # portrait phone-ish
    pg.set_viewport_size({'width':820,'height':1180})
    pg.set_input_files('#fileInput',SAMPLES+'sample30.mp4'); pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown",timeout=30000); pg.wait_for_timeout(1500)
    pg.screenshot(path=out+'/22-portrait-ipad.png')
    pg.set_viewport_size({'width':1024,'height':768}); pg.wait_for_timeout(300)
    pg.click('[data-tool=angle]'); pg.click('#nextBtn'); pg.wait_for_timeout(300); pg.screenshot(path=out+'/23-1024.png')
    pg.reload(); pg.wait_for_timeout(300)
    check('finger choice remembered after reload', pg.evaluate("()=>window.__usbc.fingerDraw"))
    print('\n'.join(logs) or 'no console errors'); b.close()
print('FAILED:',errs) if errs else print('ALL PASS')
