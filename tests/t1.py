import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from conf import APP, SAMPLES, SHOTS, CHROME
import sys, json, time
from playwright.sync_api import sync_playwright
out=SHOTS
errs=[]
def check(name, cond, extra=''):
    print(('PASS ' if cond else 'FAIL ')+name, extra); 
    if not cond: errs.append(name)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,headless=True,args=['--autoplay-policy=no-user-gesture-required'])
    ctx=b.new_context(viewport={'width':1180,'height':820},device_scale_factor=2,accept_downloads=True)
    pg=ctx.new_page()
    logs=[]
    pg.on('console',lambda m: logs.append(m.type+': '+m.text) if m.type in('error','warning') else None)
    pg.on('pageerror',lambda e: logs.append('PAGEERROR: '+str(e)))
    pg.goto(APP); pg.wait_for_timeout(300)
    pg.screenshot(path=out+'/01-start.png')
    pg.set_input_files('#fileInput',SAMPLES+'sample30.mp4')
    pg.wait_for_selector('#app:not([hidden])',timeout=30000)
    pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown",timeout=30000)
    clip=pg.evaluate("()=>({...window.__usbc.clip})"); print(clip)
    check('fps detected 30', clip['fps']==30, clip['fps'])
    pg.wait_for_function("()=>{const [a,b]=window.__usbc.thumbs.split('/');return a===b}",timeout=60000)
    print('thumbs',pg.evaluate("()=>window.__usbc.thumbs"))
    pg.screenshot(path=out+'/02-loaded.png')
    # frame stepping
    for i in range(5): pg.click('#nextBtn')
    pg.wait_for_timeout(400)
    fr=pg.evaluate("()=>window.__usbc.frame"); ct=pg.evaluate("()=>document.querySelector('#video').currentTime")
    check('step to frame 5', fr==5 and abs(ct-5.5/30)<1e-3, (fr,ct))
    pg.click('#prevBtn'); pg.click('#prevBtn'); pg.wait_for_timeout(300)
    check('step back to frame 3', pg.evaluate("()=>window.__usbc.frame")==3, pg.inner_text('#frameText')+' '+pg.inner_text('#tCur'))
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(200)
    check('keyboard step', pg.evaluate("()=>window.__usbc.frame")==4)
    # draw freehand (mouse)
    st=pg.locator('#stage').bounding_box(); sx,sy=st['x'],st['y']
    pg.mouse.move(sx+200,sy+200); pg.mouse.down()
    for i in range(30): pg.mouse.move(sx+200+i*8, sy+200+ (40 if i%2 else 0)*0+ i*3)
    pg.mouse.up()
    check('freehand stroke', pg.evaluate("()=>window.__usbc.strokes.length")==1)
    # line
    pg.click('[data-tool=line]'); pg.click('.sw[data-color="#FFD60A"]')
    pg.mouse.move(sx+500,sy+120); pg.mouse.down(); pg.mouse.move(sx+800,sy+420,steps=6); pg.mouse.up()
    s=pg.evaluate("()=>window.__usbc.strokes[1]"); check('line stroke', s['t']=='line' and s['c']=='#FFD60A', s)
    # angle: right angle
    pg.click('[data-tool=angle]'); pg.click('.sw[data-color="#30D158"]')
    pg.mouse.move(sx+300,sy+500); pg.mouse.down(); pg.mouse.move(sx+500,sy+500,steps=5); pg.mouse.up()
    pg.wait_for_timeout(100); print('hint:',pg.inner_text('#hint'))
    pg.mouse.move(sx+500,sy+420); pg.mouse.down(); pg.mouse.move(sx+500,sy+330,steps=5)
    pg.wait_for_timeout(100); pg.screenshot(path=out+'/03-angle-live.png')
    pg.mouse.up()
    a=pg.evaluate("()=>{const s=window.__usbc.strokes[2];return s&&{t:s.t,deg:window.__usbc.angleDegrees(s)}}")
    check('angle 90deg', a and a['t']=='angle' and abs(a['deg']-90)<0.5, a)
    # second angle ~ 45
    pg.mouse.move(sx+700,sy+560); pg.mouse.down(); pg.mouse.move(sx+900,sy+560,steps=5); pg.mouse.up()
    pg.mouse.move(sx+800,sy+460); pg.mouse.down(); pg.mouse.move(sx+760,sy+420,steps=5); pg.mouse.up()
    a=pg.evaluate("()=>{const s=window.__usbc.strokes[3];return s&&window.__usbc.angleDegrees(s)}"); check('angle 45deg', a and abs(a-45)<0.5, a)
    # pen with pressure via CDP
    pg.click('[data-tool=pen]'); pg.click('.sw[data-color="#FF3B30"]')
    cdp=ctx.new_cdp_session(pg)
    def pen(type,x,y,force,buttons=1):
        cdp.send('Input.dispatchMouseEvent',{'type':type,'x':x,'y':y,'button':'left','buttons':buttons,'clickCount':1,'pointerType':'pen','force':force})
    import math
    pen('mousePressed',sx+150,sy+380,0.1)
    for i in range(1,60): pen('mouseMoved',sx+150+i*6,sy+380+40*math.sin(i/6),0.1+0.85*abs(math.sin(i/12)))
    pen('mouseReleased',sx+150+60*6,sy+380,0,0)
    s=pg.evaluate("()=>{const s=window.__usbc.strokes[4];return s&&{t:s.t,pr:s.pr,n:s.pts.length/3,p:[s.pts[2],s.pts[92]]}}"); check('pen pressure stroke', s and s['pr'] and s['n']>20, s)
    pg.wait_for_timeout(150); pg.screenshot(path=out+'/04-drawn.png')
    # undo/redo/clear
    pg.keyboard.press('Control+z'); check('undo', pg.evaluate("()=>window.__usbc.strokes.length")==4)
    pg.keyboard.press('Control+Shift+z'); check('redo', pg.evaluate("()=>window.__usbc.strokes.length")==5)
    pg.click('#clearBtn'); check('clear', pg.evaluate("()=>window.__usbc.strokes.length")==0)
    pg.wait_for_timeout(250); pg.screenshot(path=out+'/05-cleared-toast.png')
    pg.click('#toastAction'); check('undo clear via toast', pg.evaluate("()=>window.__usbc.strokes.length")==5)
    # eraser
    pg.click('[data-tool=eraser]'); pg.wait_for_timeout(100); pg.screenshot(path=out+'/06-eraser-pop.png')
    pg.mouse.move(sx+640,sy+250); pg.mouse.down(); pg.mouse.move(sx+660,sy+290,steps=4); pg.mouse.up()
    check('eraser removed the line', pg.evaluate("()=>window.__usbc.strokes.length")==4 and pg.evaluate("()=>window.__usbc.strokes.every(s=>s.t!=='line')"))
    pg.click('#undoBtn'); check('undo erase', pg.evaluate("()=>window.__usbc.strokes.length")==5)
    # zoom: wheel at a point, check anchor stays
    pg.click('[data-tool=pen]')
    r0=pg.evaluate("()=>window.__usbc.videoRect()")
    u=(sx+500-sx-r0['x'])/r0['w']
    pg.mouse.move(sx+500,sy+300); pg.mouse.wheel(0,-400); pg.wait_for_timeout(150)
    r1=pg.evaluate("()=>window.__usbc.videoRect()"); z=pg.evaluate("()=>window.__usbc.view.zoom")
    check('wheel zoom anchored', z>1.5 and abs((500-r1['x'])/r1['w']-u)<1e-3, (z,pg.inner_text('#zoomText')))
    pg.screenshot(path=out+'/07-zoomed.png')
    # slider
    zt=pg.locator('#zoomTrack').bounding_box()
    pg.mouse.move(zt['x']+zt['width']/2, zt['y']+zt['height']-2); pg.mouse.down(); pg.mouse.move(zt['x']+zt['width']/2, zt['y']+2,steps=5); pg.mouse.up()
    check('slider to max', abs(pg.evaluate("()=>window.__usbc.view.zoom")-5)<0.1, pg.inner_text('#zoomText'))
    check('slider did not draw', pg.evaluate("()=>window.__usbc.strokes.length")==5)
    pg.screenshot(path=out+'/08-zoom-max.png')
    pg.click('#zoomPill'); check('zoom reset', pg.evaluate("()=>window.__usbc.view.zoom")==1)
    # touch pinch via CDP
    def touch(type,pts): cdp.send('Input.dispatchTouchEvent',{'type':type,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
    cx,cy=sx+500,sy+300
    touch('touchStart',[(cx-50,cy),(cx+50,cy)])
    for d in range(60,160,10): touch('touchMove',[(cx-d,cy),(cx+d,cy)])
    touch('touchEnd',[])
    z=pg.evaluate("()=>window.__usbc.view.zoom"); check('pinch zoom', 2.5<z<3.5, z)
    touch('touchStart',[(cx,cy)]); 
    for d in range(0,120,20): touch('touchMove',[(cx+d,cy+d/2)])
    touch('touchEnd',[])
    v=pg.evaluate("()=>window.__usbc.view"); check('one finger pans, no drawing', v['panX']>50 and pg.evaluate("()=>window.__usbc.strokes.length")==5, v)
    pg.click('#zoomPill')
    # playback
    pg.click('#playBtn'); pg.wait_for_timeout(700)
    check('playing', pg.evaluate("()=>window.__usbc.playing")); t1=pg.evaluate("()=>window.__usbc.time")
    pg.screenshot(path=out+'/09-playing.png')
    # scrub while playing: drag strip right (go back), toggling nothing -> resumes
    sb=pg.locator('#strip').bounding_box(); mx,my=sb['x']+sb['width']/2, sb['y']+sb['height']/2
    pg.mouse.move(mx,my); pg.mouse.down(); pg.mouse.move(mx+120,my,steps=8)
    mid=pg.evaluate("()=>({p:window.__usbc.playing,t:window.__usbc.time,icon:document.querySelector('#icPause').hidden})")
    check('paused during scrub, button still shows pause', (not mid['p']) and mid['icon']==False, mid)
    pg.wait_for_timeout(200); pg.mouse.up(); pg.wait_for_timeout(500)
    check('resumes after scrub', pg.evaluate("()=>window.__usbc.playing"))
    pg.click('#playBtn'); pg.wait_for_timeout(200); check('pause', not pg.evaluate("()=>window.__usbc.playing"))
    # scrub while paused; press play (keyboard) mid-scrub -> plays after
    f0=pg.evaluate("()=>window.__usbc.frame")
    pg.mouse.move(mx,my); pg.mouse.down(); pg.mouse.move(mx-60,my,steps=6); pg.wait_for_timeout(250)
    f1=pg.evaluate("()=>window.__usbc.frame"); check('scrub 60px = 10 frames', f1-f0==10, (f0,f1))
    pg.keyboard.press('Space'); pg.wait_for_timeout(100); pg.mouse.up(); pg.wait_for_timeout(400)
    check('play toggled mid-scrub takes effect', pg.evaluate("()=>window.__usbc.playing"))
    pg.keyboard.press('Space'); pg.wait_for_timeout(200)
    # fling inertia
    pg.mouse.move(mx,my); pg.mouse.down()
    for i in range(1,8): pg.mouse.move(mx-i*25,my); pg.wait_for_timeout(8)
    fa=pg.evaluate("()=>window.__usbc.frame"); pg.mouse.up(); pg.wait_for_timeout(1500); fb=pg.evaluate("()=>window.__usbc.frame")
    check('fling coasts forward', fb>fa, (fa,fb)); check('not playing after coast', not pg.evaluate("()=>window.__usbc.playing"))
    # speed
    pg.click('#speedBtn'); pg.wait_for_timeout(100); pg.screenshot(path=out+'/10-speed.png'); pg.click('#speedPop [data-rate="0.25"]')
    check('speed set', pg.evaluate("()=>document.querySelector('#video').playbackRate")==0.25 and pg.inner_text('#speedBtn')=='0.25×')
    pg.click('#speedBtn'); pg.click('#speedPop [data-rate="1"]')
    # thickness popover
    pg.click('#sizeBtn'); pg.wait_for_timeout(100); pg.screenshot(path=out+'/11-size.png'); pg.click('.preset[data-size="12"]'); n0=pg.evaluate('()=>window.__usbc.strokes.length'); pg.mouse.click(sx+60,sy+500); check('menu-dismiss tap does not draw', pg.evaluate('()=>window.__usbc.strokes.length')==n0 and pg.evaluate('()=>document.querySelector("#sizePop").hidden'))
    # export menu + PNG
    pg.click('#exportBtn'); pg.wait_for_timeout(100); pg.screenshot(path=out+'/12-export-menu.png')
    pg.click('#mPng'); pg.wait_for_selector('#resultModal:not([hidden])',timeout=10000); pg.wait_for_timeout(300)
    dims=pg.evaluate("()=>{const i=document.querySelector('#rPreview img');return [i.naturalWidth,i.naturalHeight]}"); check('png full res', dims==[1280,720], dims)
    pg.screenshot(path=out+'/13-png-result.png')
    with pg.expect_download() as d: pg.click('#rDownload')
    d.value.save_as(out+'/export.png'); print('png name',d.value.suggested_filename)
    pg.click('#rDone')
    # json save / load
    pg.click('#exportBtn')
    with pg.expect_download() as d: pg.click('#mSave')
    d.value.save_as(out+'/drawings.json'); print('json name',d.value.suggested_filename)
    n=pg.evaluate("()=>window.__usbc.strokes.length")
    pg.click('#clearBtn'); pg.set_input_files('#jsonInput',out+'/drawings.json'); pg.wait_for_timeout(300)
    check('json roundtrip', pg.evaluate("()=>window.__usbc.strokes.length")==n, n)
    # video export
    pg.click('#exportBtn'); pg.click('#mVideo'); pg.wait_for_timeout(2500); pg.screenshot(path=out+'/14-export-progress.png')
    pg.wait_for_selector('#resultModal:not([hidden])',timeout=30000); pg.wait_for_timeout(300)
    print('result:',pg.inner_text('#rTitle'),'|',pg.inner_text('#rBody'))
    with pg.expect_download() as d: pg.click('#rDownload')
    name=d.value.suggested_filename; d.value.save_as(out+'/'+name); print('video name',name)
    pg.screenshot(path=out+'/15-video-result.png'); pg.click('#rDone')
    # name and crew
    pg.click('#titleBtn'); pg.fill('#dName','W1 8+ catch timing'); pg.fill('#dCrew','W1 8+'); pg.click('#detailsForm button[type=submit]')
    check('rename', pg.inner_text('#titleText')=='W1 8+ catch timing' and pg.inner_text('#crewText')=='W1 8+')
    # back goes to the library, which lists the clip
    nb=pg.evaluate('()=>window.__usbc.strokes.length')
    pg.click('#backBtn'); pg.wait_for_selector('#library:not([hidden]) .card',timeout=5000)
    check('back shows the clip in the library', pg.inner_text('#libGrid .card-name')=='W1 8+ catch timing')
    pg.screenshot(path=out+'/16-library.png')
    pg.click('#libGrid .card-open'); pg.wait_for_function("()=>window.__usbc.clip",timeout=30000)
    check('reopened with its drawings', nb>0 and pg.evaluate("()=>window.__usbc.strokes.length")==nb, pg.evaluate("()=>window.__usbc.strokes.length"))
    pg.click('#binBtn'); pg.click('#cOk'); pg.wait_for_timeout(300)
    check('delete returns to start with an empty library', pg.evaluate("()=>!window.__usbc.clip && !document.querySelector('#start').hidden && document.querySelector('#library').hidden"))
    # portrait 50fps clip
    pg.set_input_files('#fileInput',SAMPLES+'portrait50.mp4')
    pg.wait_for_function("()=>window.__usbc.clip && window.__usbc.clip.fpsKnown",timeout=30000)
    c2=pg.evaluate("()=>({...window.__usbc.clip})"); check('50fps detected', abs(c2['fps']-50)<0.01, c2['fps'])
    pg.wait_for_timeout(1500); pg.screenshot(path=out+'/17-portrait.png')
    print('\n'.join(logs) or 'no console errors')
    b.close()
print('FAILED:',errs) if errs else print('ALL PASS')
