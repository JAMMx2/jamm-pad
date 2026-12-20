"""Browser checks for JAMM Pad. Run: python3 tests/test_app.py  (needs playwright + Chrome)."""
import os, sys, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = ROOT.joinpath("index.html").as_uri() + "#jp-test"
fails = []; n = 0
def check(name, cond, extra=""):
    global n; n += 1
    print(("ok   " if cond else "FAIL ") + name + (("  -> " + str(extra)) if (extra != "" and not cond) else ""))
    if not cond: fails.append(name)

SETUP = """
window.T = {
  px: function(c,x,y){ var d=c.getContext('2d').getImageData(x,y,1,1).data; return [d[0],d[1],d[2],d[3]]; },
  flat: function(x,y){ return T.px(__jp('flatten(false)'),x,y); },
  ev: function(type,id,x,y,ptype,extra){ var b=document.getElementById('board'), r=b.getBoundingClientRect();
    var o={pointerId:id,clientX:r.left+x,clientY:r.top+y,pointerType:ptype||'touch',bubbles:true,cancelable:true,pressure:0.5,isPrimary:id===1,button:0,buttons:type==='pointerup'?0:1};
    for(var k in (extra||{})) o[k]=extra[k]; b.dispatchEvent(new PointerEvent(type,o)); },
  inked: function(){ var d=__jp('curLayer().ctx.getImageData(0,0,DOC_W,DOC_H).data'), c=0; for(var i=3;i<d.length;i+=4) if(d[i]) c++; return c; }
};
board.setPointerCapture=function(){};
window.confirm=function(){ return true; };
"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1300, "height": 850})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(URL); pg.wait_for_timeout(400)
    pg.evaluate(SETUP)
    J = lambda src: pg.evaluate("(s)=>__jp(s)", src)
    E = pg.evaluate

    check("loads, version 1.3.0", J("APP_VERSION") == "1.3.0" and "1.3.0" in pg.inner_text("#verTag"))
    check("new tools present", J("TOOLS.indexOf('Lasso')>=0 && TOOLS.indexOf('Wand')>=0 && TOOL_KEYS.q==='Lasso' && TOOL_KEYS.w==='Wand'"))

    # ---- blend modes ----
    J("curLayer().ctx.fillStyle='rgb(200,100,50)'; curLayer().ctx.fillRect(0,0,DOC_W,DOC_H); addLayer(); curLayer().ctx.fillStyle='rgb(128,128,128)'; curLayer().ctx.fillRect(0,0,400,400); 1")
    check("normal blend shows top layer", E("T.flat(10,10)")[:3] == [128, 128, 128])
    J("curLayer().blend='multiply'; 1")
    m = E("T.flat(10,10)")
    check("multiply blend = product", all(abs(m[i] - v) <= 2 for i, v in enumerate([100, 50, 25])), m)
    pg.select_option("#layerBlend", "screen")
    m = E("T.flat(10,10)")
    check("blend select drives the layer (screen)", J("curLayer().blend") == "screen" and abs(m[0] - 228) <= 2, m)
    J("curLayer().opacity=0.5; curLayer().blend='source-over'; 1")
    m = E("T.flat(10,10)")
    check("layer opacity composites", abs(m[0] - 164) <= 2, m)
    J("curLayer().opacity=1; 1")

    # ---- masks ----
    pg.click("#maskAdd")
    check("mask added and editing on", J("!!curLayer().mask && maskEditing"))
    u0 = J("undoStack.length")
    J("setTool('Eraser'); setSize(40); beginStroke({x:100,y:100}); moveStroke({x:200,y:100}); endStroke(); 1")
    check("erasing on mask hides the layer", E("T.flat(150,100)")[:3] == [200, 100, 50])
    check("layer pixels untouched under mask", E("T.px(__jp('curLayer().canvas'),150,100)") == [128, 128, 128, 255])
    check("mask stroke is one undo step tagged mask", J("undoStack.length") == u0 + 1 and J("undoStack[undoStack.length-1].mask") is True)
    J("setTool('Pen'); beginStroke({x:150,y:100}); endStroke(); 1")
    check("painting on mask reveals", E("T.flat(150,100)")[:3] == [128, 128, 128])
    J("undo(); undo(); 1")
    check("undo restores the mask", E("T.flat(150,100)")[:3] == [128, 128, 128] and E("T.flat(110,100)")[:3] == [128, 128, 128])
    J("redo(); 1")
    check("redo re-hides", E("T.flat(110,100)")[:3] == [200, 100, 50])
    # effects while mask-editing hit the layer and undo restores the layer
    J("fxInvert(); 1")
    check("effect during mask edit changes the layer", E("T.px(__jp('curLayer().canvas'),300,300)") == [127, 127, 127, 255])
    check("...and leaves the mask alone", E("T.px(__jp('curLayer().mask'),110,100)")[3] == 0 and E("T.px(__jp('curLayer().mask'),300,300)")[3] == 255)
    J("undo(); 1")
    check("undo of that effect restores the layer, not the mask", E("T.px(__jp('curLayer().canvas'),300,300)") == [128, 128, 128, 255] and E("T.px(__jp('curLayer().mask'),110,100)")[3] == 0)
    # serialise + reload keeps blend and mask
    J("curLayer().blend='multiply'; window.__rec=JSON.parse(JSON.stringify(serializeDoc('t'))); 1")
    check("saved file carries blend + mask", J("__rec.frames[0].layers[1].blend==='multiply' && /^data:image\\/png/.test(__rec.frames[0].layers[1].mask)"))
    J("newDoc(); loadProject(__rec); 1"); pg.wait_for_timeout(500)
    check("reload restores blend + mask", J("layers.length===2 && layers[1].blend==='multiply' && !!layers[1].mask"))
    m = E("T.flat(110,100)"); m2 = E("T.flat(300,300)")
    check("reloaded art composites the same", m[:3] == [200, 100, 50] and all(abs(m2[i] - v) <= 2 for i, v in enumerate([100, 50, 25])), (m, m2))
    J("active=1; renderLayerList(); addFrame(false); 1")
    check("duplicated frame copies blend + mask", J("anim.frames.length===2 && layers[1].blend==='multiply' && !!layers[1].mask && layers[1].mask!==anim.frames[0].layers[1].mask"))
    J("delFrame(); active=1; renderLayerList(); dupLayer(); 1")
    check("duplicated layer copies blend + mask", J("layers.length===3 && layers[2].blend==='multiply' && !!layers[2].mask"))
    J("delLayer(); active=1; renderLayerList(); setMaskEditing(true); 1")
    pg.click("#maskDel")
    check("mask delete removes it and its undo steps", J("!curLayer().mask && !maskEditing && undoStack.every(function(s){return !s.mask;})"))

    # ---- selections ----
    J("newDoc(); curLayer().ctx.fillStyle='#ff0000'; curLayer().ctx.fillRect(100,100,100,100); curLayer().ctx.fillStyle='#0000ff'; curLayer().ctx.fillRect(400,100,50,50); 1")
    J("setTool('Wand'); beginStroke({x:150,y:150}); endStroke(); 1")
    check("wand selects the red square exactly", J("selection && selection.x===100 && selection.y===100 && selection.w===100 && selection.h===100 && !!selection.mask"), J("selection && [selection.x,selection.y,selection.w,selection.h]"))
    J("beginStroke({x:150,y:150}); moveStroke({x:450,y:450}); endStroke(); commitSelection(); 1")
    check("wand selection moves the pixels", E("T.px(__jp('curLayer().canvas'),150,150)")[3] == 0 and E("T.px(__jp('curLayer().canvas'),450,450)") == [255, 0, 0, 255])
    J("setTool('Lasso'); beginStroke({x:390,y:90}); [[460,90],[460,160],[390,160]].forEach(function(q){ moveStroke({x:q[0],y:q[1]}); }); endStroke(); 1")
    check("lasso makes a shaped selection", J("selection && !!selection.mask && selection.w===70 && selection.h===70"), J("selection && [selection.x,selection.y,selection.w,selection.h]"))
    J("deleteSelection(); 1")
    check("delete cuts the lassoed pixels", E("T.px(__jp('curLayer().canvas'),425,125)")[3] == 0)
    J("undo(); 1")
    check("undo brings them back", E("T.px(__jp('curLayer().canvas'),425,125)") == [0, 0, 255, 255])
    # triangle lasso only takes the inside
    J("setTool('Lasso'); beginStroke({x:400,y:400}); moveStroke({x:500,y:400}); moveStroke({x:400,y:500}); endStroke(); deleteSelection(); 1")
    check("lasso respects its shape", E("T.px(__jp('curLayer().canvas'),410,410)")[3] == 0 and E("T.px(__jp('curLayer().canvas'),495,495)") == [255, 0, 0, 255])
    # rectangle select: hovering afterwards must not resize it
    J("setTool('Select'); beginStroke({x:10,y:10}); moveStroke({x:60,y:60}); endStroke(); 1")
    E("T.ev('pointermove',1,700,500,'mouse',{buttons:0})")
    check("hover after a rectangle select leaves it alone", J("selection.w===50 && selection.h===50 && !drawing"))
    J("commitSelection(); setTool('Pen'); 1")
    k = E("T.inked()"); E("T.ev('pointermove',1,300,300,'mouse',{buttons:0})")
    check("hover never draws", E("T.inked()") == k)

    # ---- adjustments vs the browser's own filters ----
    J("""newDoc(); (function(){ var c=curLayer().ctx, g=c.createLinearGradient(0,0,DOC_W,DOC_H); g.addColorStop(0,'#e63946'); g.addColorStop(0.5,'#2a9d8f'); g.addColorStop(1,'#f4d35e'); c.fillStyle=g; c.fillRect(0,0,DOC_W,DOC_H);
      c.fillStyle='rgba(20,40,200,0.5)'; c.fillRect(200,200,300,300); })(); 1""")
    worst = E("""()=>{ var worst=0; [[1.3,1,1,0],[1,1.4,1,0],[1,0.6,1,0],[1,1,1.7,0],[1,1,0.2,0],[1,1,1,90],[1,1,1,-120],[0.8,1.2,1.5,45]].forEach(function(v){
      var L=__jp('curLayer()'), W=L.canvas.width, H=L.canvas.height;
      var o=document.createElement('canvas'); o.width=W; o.height=H; var ox=o.getContext('2d');
      ox.filter='brightness('+v[0]+') contrast('+v[1]+') saturate('+v[2]+') hue-rotate('+v[3]+'deg)'; ox.drawImage(L.canvas,0,0);
      var a=ox.getImageData(0,0,W,H).data, img=L.ctx.getImageData(0,0,W,H); __jp('adjustPixels')(img.data,{b:v[0],c:v[1],s:v[2],h:v[3]});
      for(var i=0;i<a.length;i+=41){ var d=Math.abs(a[i]-img.data[i]); if(d>worst) worst=d; } }); return worst; }""")
    check("adjust maths matches the browser filter (max channel diff <= 5)", worst <= 5, worst)
    before = E("T.flat(50,50)")
    pg.evaluate("()=>{ var s=document.getElementById('adjBright'); s.value=150; s.dispatchEvent(new Event('input')); }"); pg.wait_for_timeout(120)
    check("slider previews without changing the layer", J("!!adjPrev") and E("T.px(__jp('curLayer().canvas'),50,50)")[:3] == before[:3] and E("T.flat(50,50)")[0] >= before[0])
    u0 = J("undoStack.length"); pg.click("#adjApply")
    aft = E("T.px(__jp('curLayer().canvas'),50,50)")
    check("apply bakes it in, one undo step, sliders reset", J("undoStack.length") == u0 + 1 and aft[1] > before[1] and pg.input_value("#adjBright") == "100" and J("!adjPrev"), (before, aft))
    J("undo(); 1")
    check("undo restores the colours", E("T.px(__jp('curLayer().canvas'),50,50)")[:3] == before[:3])

    # ---- blur without canvas filters ----
    d = E("""()=>{ __jp("newDoc(); curLayer().ctx.fillStyle='#000'; curLayer().ctx.fillRect(300,200,200,200); 1");
      var L=__jp('curLayer()'), W=L.canvas.width, H=L.canvas.height, o=document.createElement('canvas'); o.width=W; o.height=H; var ox=o.getContext('2d');
      ox.filter='blur(3px)'; ox.drawImage(L.canvas,0,0); var a=ox.getImageData(250,150,300,300).data;
      __jp('fxBlur()'); var b=L.ctx.getImageData(250,150,300,300).data, mx=0, sum=0;
      for(var i=3;i<a.length;i+=4){ var q=Math.abs(a[i]-b[i]); sum+=q; if(q>mx) mx=q; } return [mx, sum/(a.length/4)]; }""")
    check("blur is soft and close to a 3px gaussian", d[0] <= 16 and d[1] < 1.5, d)
    check("blur keeps the middle solid and the far outside clear", E("T.px(__jp('curLayer().canvas'),400,300)")[3] == 255 and E("T.px(__jp('curLayer().canvas'),100,100)")[3] == 0)

    # ---- canvas size ----
    J("newDoc(); curLayer().ctx.fillStyle='#00ff00'; curLayer().ctx.fillRect(0,0,640,400); addMask(); 1")
    pg.click(".szp[data-w='1920']")
    check("resize to 1920x1200 scales layers and masks", J("DOC_W===1920 && DOC_H===1200 && curLayer().canvas.width===1920 && curLayer().mask.width===1920 && preview.width===1920 && undoStack.length===0"))
    check("art scales with it", E("T.px(__jp('curLayer().canvas'),900,500)")[:3] == [0, 255, 0] and E("T.px(__jp('curLayer().canvas'),1000,500)")[3] == 0)
    J("canvasBudgetMB=function(){ return 30; }; 1")
    check("memory guard refuses a canvas that will not fit", J("resizeCanvas(2560,1600)") is False and J("DOC_W") == 1920)
    nl = J("layers.length"); J("addLayer(); 1")
    check("memory guard refuses extra layers", J("layers.length") == nl)
    J("canvasBudgetMB=function(){ return 2000; }; resizeCanvas(1280,800); 1")
    check("undo depth shrinks on big canvases", J("(function(){ var a=undoMax(); DOC_W=4096; DOC_H=4096; var b=undoMax(); DOC_W=1280; DOC_H=800; return a>b && b>=4; })()"))

    # ---- touch + pen ----
    J("newDoc(); setTool('Pen'); setSize(10); setPenOnly(false,true); penOnlySet=true; 1")
    u0 = J("undoStack.length")
    E("T.ev('pointerdown',1,300,300); T.ev('pointerdown',2,400,300); T.ev('pointermove',1,280,300); T.ev('pointermove',2,430,300); T.ev('pointerup',1,280,300); T.ev('pointerup',2,430,300)")
    check("pinch leaves no stray mark and no undo step", E("T.inked()") == 0 and J("undoStack.length") == u0 and J("!drawing && !gestureNav"))
    E("T.ev('pointerdown',1,300,300); T.ev('pointermove',1,340,320); T.ev('pointerup',1,340,320)")
    k = E("T.inked()")
    check("one finger still draws", k > 0 and J("undoStack.length") == u0 + 1)
    E("T.ev('pointerdown',1,500,300); T.ev('pointerdown',2,560,300); T.ev('pointerup',1,500,300); T.ev('pointerup',2,560,300)")
    check("two-finger tap undoes", E("T.inked()") == 0 and J("undoStack.length") == u0)
    E("T.ev('pointerdown',1,500,300); T.ev('pointerdown',2,560,300); T.ev('pointerdown',3,620,300); T.ev('pointerup',1,500,300); T.ev('pointerup',2,560,300); T.ev('pointerup',3,620,300)")
    check("three-finger tap redoes", E("T.inked()") == k)
    J("penOnlySet=false; 1")
    E("T.ev('pointerdown',5,300,500,'pen',{pressure:0.7}); T.ev('pointermove',5,360,520,'pen',{pressure:0.7}); T.ev('pointerup',5,360,520,'pen')")
    k2 = E("T.inked()")
    check("first pen stroke draws and switches Pen only on", k2 > k and J("penOnly") and "on" in pg.get_attribute("#penOnly", "class"))
    vx = J("view.x")
    E("T.ev('pointerdown',1,300,600); T.ev('pointermove',1,340,600); T.ev('pointerup',1,340,600)")
    check("in Pen only a finger pans instead of drawing", E("T.inked()") == k2 and abs(J("view.x") - vx - 40) < 1)
    E("T.ev('pointerdown',5,600,500,'pen',{pressure:0.7}); T.ev('pointerdown',1,200,200); T.ev('pointermove',5,650,520,'pen',{pressure:0.7}); T.ev('pointerup',1,200,200); T.ev('pointerup',5,650,520,'pen')")
    check("a resting finger does not break a pen stroke", E("T.inked()") > k2 and J("!drawing && strokePid===null && !gestureNav"))
    J("setPenOnly(false,true); steadyV=60; 1")
    k3 = E("T.inked()")
    E("T.ev('pointerdown',1,100,700); for(var i=1;i<=20;i++) T.ev('pointermove',1,100+i*10,700+(i%2?12:-12)); T.ev('pointerup',1,300,700)")
    check("steady stroke draws and reaches the lift point", E("T.inked()") > k3 and J("!drawing"))
    J("steadyV=0; setTool('Polygon'); 1")
    E("T.ev('pointerdown',1,300,300); T.ev('pointerdown',2,400,300); T.ev('pointerup',1,300,300); T.ev('pointerup',2,400,300)")
    check("pinch does not drop a polygon point", J("poly.length") == 0)
    J("setTool('Pen'); 1")

    # ---- existing features still work ----
    J("newDoc(); beginStroke({x:50,y:50}); moveStroke({x:150,y:150}); endStroke(); addFrame(false); 1")
    check("frames + flatten still work", J("anim.frames.length") == 2 and E("T.flat(100,100)")[:3] == [0, 0, 0])
    check("png export canvas has doc size", J("flatten(true).width===DOC_W"))
    check("no emoji in the page", not __import__("re").search("[\U0001F300-\U0001FAFF\u2600-\u27BF]", ROOT.joinpath("index.html").read_text(encoding="utf8")) )
    check("no console errors", not errs, errs[:3])
    b.close()
print("\n%d checks, %d failed" % (n, len(fails)))
sys.exit(1 if fails else 0)
