"""Click-through test of every JAMM Pad feature.

    pip install playwright pillow && playwright install chromium
    python3 tests/test_app.py                      # BROWSER=webkit or firefox for the others
    SPEED=1 python3 tests/test_app.py              # also fail if drawing is slow with the processor slowed 6x
"""
import asyncio,os,json,math,sys,http.server,threading,functools
from playwright.async_api import async_playwright
ROOT=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)));URL=sys.argv[2] if len(sys.argv)>2 else None
if not URL:
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(s,*a):pass
    sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=sv.serve_forever,daemon=True).start();URL=f'http://127.0.0.1:{sv.server_port}/index.html'
H="(()=>{const c=document.getElementById('c'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let h=0;for(let i=0;i<d.length;i++)h=(h*31+d[i])|0;return h})()"
PX="(()=>{const c=document.getElementById('c');return [...c.getContext('2d').getImageData(0,0,c.width,c.height).data]})()"
close=lambda a,c:len(a)==len(c) and max(abs(x-y) for x,y in zip(a,c))<=4   # browsers round see-through pixels a little differently when saving
import tempfile;TMP=tempfile.mkdtemp()+'/'
bad=[];n=0
def ok(name,c,x=''):
    global n;n+=1;print(('ok   ' if c else 'FAIL ')+name,'' if c else x)
    if not c:bad.append(name)
async def m():
  async with async_playwright() as p:
    BN=os.environ.get('BROWSER','chromium');b=await getattr(p,BN).launch();cx=await b.new_context(viewport={'width':1280,'height':800},accept_downloads=True);pg=await cx.new_page();er=[]
    pg.on('pageerror',lambda e:er.append(str(e)));pg.on('console',lambda x:er.append(x.text) if x.type=='error' else None)
    h=lambda:pg.evaluate(H);txt=lambda s:pg.inner_text(s);W=pg.wait_for_timeout
    async def go():
        await pg.goto(URL);
        for _ in range(150):
            if await pg.evaluate('!!self.ready'): break
            await W(200)
        else: raise SystemExit('never became ready '+str(er))
        await W(300)
    async def page(q): await pg.click('#new');await W(150);await pg.click(f'#pp [data-n="{q}"]');await W(350)
    async def box(): return await pg.locator('#c').bounding_box()
    async def drag(*pts):
        await pg.mouse.move(*pts[0]);await pg.mouse.down()
        for a,c in zip(pts,pts[1:]):
            for i in range(1,9): await pg.mouse.move(a[0]+(c[0]-a[0])*i/8,a[1]+(c[1]-a[1])*i/8)
        await pg.mouse.up();await W(60)
    async def tool(g,t=None):
        await pg.click(f'#rail [data-t={g}]')
        if t:
            if await pg.locator('.fly').is_hidden(): await pg.click(f'#rail [data-t={g}]')
            await pg.click(f'.fly [data-t={t}]')
    await go();await pg.evaluate("localStorage.setItem('jamm-pad.asked','1')");h0=await h();ok('opens with the sample',await txt('#dn')=='Horse and rider')
    # every brush + undo
    await page('Wide page');w0=await h();q=await box();seen=set()
    for t in range(8):
      await pg.click(f'#tools [data-i="{t}"]')
      for v in range(3):
        await pg.click(f'#vr [data-i="{v}"]');y=q['y']+40+(t if t<7 else 2)*60;x=q['x']+30+v*290
        await drag((x,y),(x+120,y+14),(x+240,y));z=await h();assert z not in seen,(t,v);seen.add(z)
    ok('24 brushes all paint',len(seen)==24 and w0 not in seen)
    for _ in range(24): await pg.click('#undo')
    ok('24 undos reach blank',await h()==w0)
    for _ in range(24): await pg.click('#redo')
    ok('24 redos return',await h()==z)
    # selections
    await page('Wide page');w0=await h();q=await box();X,Y=q['x'],q['y']
    await pg.click('#tools [data-i="1"]');await drag((X+100,Y+100),(X+300,Y+160));d1=await h()
    await tool('srect');await drag((X+80,Y+80),(X+320,Y+190));ok('box select shows its bar',await pg.is_visible('#sbar [data-a=mv]'))
    await pg.click('#sbar [data-a=cp]');await pg.click('#sbar [data-a=dl]');ok('delete clears the selection',await h()==w0)
    await pg.click('#undo');ok('undo brings it back',await h()==d1)
    await pg.click('#sbar [data-a=mv]');await W(80);bb=await pg.locator('#box').bounding_box();await drag((bb['x']+bb['width']/2,bb['y']+bb['height']/2),(bb['x']+bb['width']/2+250,bb['y']+bb['height']/2+120))
    c=await pg.locator('#box .sc').bounding_box();await drag((c['x']+15,c['y']+15),(c['x']+75,c['y']+50));c=await pg.locator('#box .ro').bounding_box();await drag((c['x']+15,c['y']+15),(c['x']+80,c['y']+40));
    await pg.click('#sbar [data-a=ok]');d2=await h();ok('move, size and turn',d2 not in (d1,w0));await pg.click('#undo');ok('undo the move',await h()==d1);await pg.click('#redo');ok('redo the move',await h()==d2)
    await tool('srect','lasso');await drag((X+150,Y+60),(X+800,Y+60),(X+800,Y+500),(X+150,Y+500));ok('lasso selects',await pg.is_visible('#sbar [data-a=ct]'));await pg.click('#sbar [data-a=ct]');ok('cut empties it',await h()==w0)
    await pg.click('#sbar [data-a=pa]');await W(80);await pg.click('#sbar [data-a=ok]');ok('paste makes a layer',await pg.locator('.la').count()==3 and await h()!=w0)
    await tool('srect','lasso');await drag((X+400,Y+300),(X+600,Y+300),(X+600,Y+450),(X+400,Y+450));await tool('brush');a=await h();await drag((X+50,Y+40),(X+250,Y+50));ok('brush stays inside the selection (nothing outside)',await h()==a);await drag((X+300,Y+380),(X+800,Y+380));ok('brush paints inside it',await h()!=a);
    await pg.keyboard.press('Escape')
    await tool('srect','wand');await pg.mouse.click(X+30,Y+30);ok('magic wand selects',await pg.is_visible('#sbar [data-a=mv]') and await pg.is_visible('#tol'));await pg.keyboard.press('Escape')
    # text and bubbles
    await page('Four panels');q=await box();X,Y=q['x'],q['y'];c0=await h();last=c0
    for i,k in enumerate(['speech','thought','shout','whisper','caption','plain']):
        await pg.click('#rail [data-t=text]')
        if await pg.is_hidden('#txp'): await pg.click('#rail [data-t=text]')
        await pg.fill('#txt',['We are late.','Is it still out there?','RUN!','keep quiet','Meanwhile, across town','KRAKOOM'][i]);await pg.click(f'#tk [data-k={k}]');await pg.click(f"#tf [data-k={'Bangers' if k in('shout','plain') else 'Comic'}]")
        await pg.locator('#tsz').fill('90' if k=='plain' else '42');await pg.click('#tgo') ;await W(80)
        bb=await pg.locator('#box').bounding_box();cxx,cy=bb['x']+bb['width']/2,bb['y']+bb['height']/2;await pg.click('#txp [data-x]');tx,ty=[(.3,.12),(.72,.2),(.25,.47),(.75,.42),(.5,.66),(.5,.86)][i];await drag((cxx,cy),(X+q['width']*tx,Y+q['height']*ty));await pg.click('#sbar [data-a=ok]');z=await h();ok('bubble: '+k,z!=last);last=z
    
    await pg.click('#rail [data-t=text]')
    if await pg.is_visible('#txp'): await pg.click('#txp [data-x]')
    await pg.mouse.click(X+q['width']*.3,Y+q['height']*.12);await W(100);ok('tap a bubble to change it',await pg.input_value('#txt')=='We are late.');await pg.fill('#txt','Too late!');await pg.click('#tgo');await W(80);ok('edited',await h()!=last);await pg.click('#undo');ok('undo the edit',await h()==last)
    # animation
    await page('Animation');q=await box();X,Y=q['x'],q['y'];await tool('brush');fh=[]
    for f in range(4):
        if f: await pg.click('#fadd')
        await drag((X+80+f*120,Y+150),(X+180+f*120,Y+250));fh.append(await h())
    ok('4 frames, all different',await pg.locator('#frs button').count()==4 and len(set(fh))==4);
    await pg.click('#onion');a=await h();await pg.click('#onion');ok('ghost of the last frame shows',await h()!=a)
    await pg.click('#frs [data-i="0"]');await pg.click('#fdup');ok('copy a frame',await pg.locator('#frs button').count()==5);await pg.click('#undo');ok('undo the copy',await pg.locator('#frs button').count()==4)
    await pg.click('#fplay');await W(900);ok('plays',await pg.locator('#frs .on').count()==1);await pg.click('#fplay')
    async with pg.expect_download() as d: await pg.click('#fgif')
    await (await d.value).save_as(TMP+'t.gif')
    from PIL import Image
    g=Image.open(TMP+'t.gif');fr=[]
    for i in range(g.n_frames): g.seek(i);fr.append(g.convert('RGB').tobytes())
    ok('GIF has 4 different frames',g.n_frames==4 and len(set(fr))==4,g.n_frames)
    await pg.click('#save')
    async with pg.expect_download() as d: await pg.click('#ss')
    await (await d.value).save_as(TMP+'t-sheet.png');w=Image.open(TMP+'t-sheet.png').size;ok('sprite sheet',w[0]==4*1280,w)
    await pg.click('#frs [data-i="2"]');a=await pg.evaluate(PX);await pg.click('#save')
    async with pg.expect_download() as d: await pg.click('#sj')
    await (await d.value).save_as(TMP+'t.jam');await W(2600);await page('Wide page');await pg.set_input_files('#fo',TMP+'t.jam');await W(1200);ok('.jam keeps 4 frames and the picture',await pg.locator('#frs button').count()==4 and close(a,await pg.evaluate(PX)))
    # autosave
    await pg.evaluate('0');await drag((X+400,Y+80),(X+600,Y+120));await W(3000);a=await pg.evaluate(PX);await go();ok('closed and reopened: drawing is back',close(a,await pg.evaluate(PX)) and await pg.locator('#frs button').count()==4)
    await pg.click('#new');await W(500);ok('recent drawings listed',await pg.locator('#rc button').count()>=2,await pg.locator('#rc button').count());await pg.click('#dx')
    # old app: a real save from the live version
    await pg.evaluate("""new Promise(y=>{const c=document.createElement('canvas');c.width=1280;c.height=800;const x=c.getContext('2d');x.fillStyle='#a33';x.fillRect(100,100,600,400);const k=document.createElement('canvas');k.width=1280;k.height=800;k.getContext('2d').fillRect(0,0,400,800);const r={app:'jamm-pad',v:2,name:'Old robot',w:1280,h:800,fps:6,frames:[{active:0,layers:[{name:'Layer 1',visible:true,opacity:1,data:c.toDataURL(),mask:k.toDataURL()}]},{active:0,layers:[{name:'Layer 1',visible:true,opacity:1,data:c.toDataURL()}]}]};localStorage.setItem('jammpad.projects.v1',JSON.stringify([{...r,thumb:c.toDataURL('image/jpeg')}]));const q=indexedDB.open('jammpad',1);q.onupgradeneeded=()=>q.result.createObjectStore('kv');q.onsuccess=()=>{const t=q.result.transaction('kv','readwrite');t.objectStore('kv').put({...r,name:'autosave'},'autosave');t.oncomplete=()=>{q.result.close();y()}}})""")
    await pg.click('#new');await W(600);ok('old projects and old autosave are found',await pg.locator('#rc button',has_text='old JAMM Pad').count()==2);await pg.locator('#rc button',has_text='Old robot').click();await W(900)
    px=await pg.evaluate("[200,600].map(x=>[...document.getElementById('c').getContext('2d').getImageData(x,300,1,1).data].slice(0,3).join())");ok('old drawing opens with both frames and its mask',await pg.locator('#frs button').count()==2 and px==['170,51,51','255,255,255'],px)
    ok('old saves were not touched',await pg.evaluate("JSON.parse(localStorage.getItem('jammpad.projects.v1')).length")==1)
    # adjust
    await page('Sample drawing');await pg.click('.la >> text=Color');a=await h();await pg.click('#r_adj');await pg.locator('#ads [data-v=hue]').fill('120');await W(400);z=await h();ok('adjust previews',z!=a);await pg.click('#aok');ok('adjust applies',await h()==z);await pg.click('#undo');ok('undo adjust',await h()==a)
    await pg.click('#r_adj');
    if await pg.is_hidden('#adj'): await pg.click('#r_adj')
    await pg.click('#fh');ok('flip',await h()!=a);await pg.click('#sy [data-n="6"]');await pg.click('#adj [data-x]');await page('Wide page');await tool('brush');a=await h();await drag((q['x']+300,q['y']+100),(q['x']+350,q['y']+160));ok('symmetry paints',await h()!=a);await pg.click('#r_adj');await pg.click('#sy [data-n="1"]');await pg.click('#adj [data-x]')
    await page('Animation');ok('a new animation shows frame 1',await pg.locator('#frs button').count()==1);await page('Wide page');a0=await h();await tool('brush');await drag((q['x']+300,q['y']+100),(q['x']+350,q['y']+160))
    # touch: two finger tap undo
    a=await h();await pg.evaluate("(()=>{const s=document.getElementById('stage'),e=(k,i,x)=>s.dispatchEvent(new PointerEvent(k,{pointerId:i,pointerType:'touch',clientX:x,clientY:300,bubbles:true}));e('pointerdown',1,300);e('pointerdown',2,400);e('pointerup',1,300);e('pointerup',2,400)})()");await W(100);ok('two finger tap undoes',await h()!=a)
    # outside commands
    await pg.evaluate("jamm.run([{do:'text',kind:'speech',text:'Hello from outside',at:[600,300]},{do:'brush',use:'Chalk',size:40},{do:'stroke',points:[[100,700,.5],[900,760,.9]]}])");await W(100);ok('outside commands draw and letter',await pg.locator('.la').count()==3)
    await pg.click('#save');await pg.click('#hs');ok('home screen help opens',await pg.is_visible('#ins'));await pg.click('#ino')
    # offline
    if BN!='webkit' and 'http' in URL and os.path.exists(os.path.join(ROOT,'sw.js')):
        await pg.evaluate("navigator.serviceWorker.ready");await W(1500);await pg.evaluate("caches.open('runsheet-v1').then(c=>c.put('./x',new Response('1')))");await cx.set_offline(True);await go();ok('opens with no internet',True);await cx.set_offline(False);ok("leaves other apps' offline copies alone",await pg.evaluate("caches.has('runsheet-v1')"))
    await pg.set_viewport_size({'width':820,'height':1180});await page('Animation');await pg.set_viewport_size({'width':390,'height':844});await W(300);ok('no sideways scroll on a phone',await pg.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    if BN=='chromium':
        await pg.set_viewport_size({'width':1280,'height':800});await page('Sample drawing');s=await cx.new_cdp_session(pg);await s.send('Emulation.setCPUThrottlingRate',{'rate':6})
        f=await pg.evaluate("(async()=>{const s=document.getElementById('stage'),r=s.getBoundingClientRect(),o={};for(const[t,v]of[[1,0],[2,2],[4,0],[5,1]]){document.querySelector(`#tools [data-i=\"${t}\"]`).click();document.querySelector(`#vr [data-i=\"${v}\"]`).click();await new Promise(q=>setTimeout(q,300));const e=(k,i)=>s.dispatchEvent(new PointerEvent(k,{pointerId:5,pointerType:'mouse',clientX:r.left+80+i*6,clientY:r.top+200+Math.sin(i/9)*70,bubbles:true}));e('pointerdown',0);const a=performance.now();let n=0;for(;n<90;n++){e('pointermove',n);await new Promise(requestAnimationFrame)}o[document.querySelector('#vr [aria-checked=true]').textContent]=Math.round(n/(performance.now()-a)*1000);e('pointerup',90)}return o})()")
        print('frames a second, slowed 6x:',f);os.environ.get('SPEED') and ok('fast enough when slowed 6x',min(f.values())>=40,f)
    ok('no script errors',not er,er[:6]);await b.close()
asyncio.run(m());print(f'{n-len(bad)}/{n} passed',bad);sys.exit(bool(bad))
