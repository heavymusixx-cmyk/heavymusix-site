"""Real play test: taps Listen free like a fan (phone and computer), with real YouTube, and reports whether music starts."""
import os, shutil, sys
from playwright.sync_api import sync_playwright
BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://heavymusix.com").rstrip("/")
os.makedirs("pt", exist_ok=True)
HOOK = """(() => { let P; const log = window.__yt = [];
 Object.defineProperty(window, 'YT', {configurable:true, get(){return P}, set(v){P=v;
  const t=setInterval(()=>{ if(P && P.Player && !P.Player.__h){ clearInterval(t); const O=P.Player;
   const N=function(el,o){ const ev=o.events||{}; ['onReady','onStateChange','onError'].forEach(k=>{const f=ev[k]; ev[k]=e=>{let v='';try{v=e.target.getVideoData().video_id}catch(x){} log.push([Math.round(performance.now()),k,e.data,v]); f&&f(e)}}); const p=new O(el,o); window.__p=p; return p}; N.__h=1; Object.assign(N,O); N.prototype=O.prototype; P.Player=N; } },1); }}); })()"""
STATE = "() => { let r={}; try{r.state=__p.getPlayerState(); r.time=__p.getCurrentTime(); r.muted=__p.isMuted(); r.vol=__p.getVolume(); r.vid=__p.getVideoData()}catch(e){r.err=String(e)} r.log=window.__yt; const d=document.getElementById('hmx-dock'); r.dock=d?d.className+'|'+d.style.cssText:null; return r }"
with sync_playwright() as p:
    runs = []
    exe = shutil.which("google-chrome")
    for name, eng, dev in (("computer-chrome", "c", None), ("android", "c", "Pixel 7"), ("iphone", "w", "iPhone 13")):
        for path, sel in (("/index.html", ".playcover"), ("/news.html", "#hmx-actplay"), ("/bands/iron-maiden.html", ".playband")):
            b = p.chromium.launch(executable_path=exe, headless=True, args=["--autoplay-policy=document-user-activation-required"]) if eng == "c" else p.webkit.launch()
            c = b.new_context(**(p.devices[dev] if dev else {"viewport": {"width": 1280, "height": 850}}))
            pg = c.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.on("console", lambda m: errs.append("C:" + m.text[:200]) if m.type == "error" else None)
            pg.add_init_script(HOOK)
            try:
                pg.goto(BASE + path, wait_until="domcontentloaded", timeout=60000)
                pg.wait_for_timeout(6500)
                print("BEFORE", pg.evaluate("()=>({yt:!!window.YT,p:!!window.__p,log:window.__yt})"))
                (pg.tap if dev else pg.click)(sel, timeout=8000)
                for s in (4, 8):
                    pg.wait_for_timeout(s * 1000)
                    print(f"{name} {path} +{s}s", pg.evaluate(STATE))
                fr = [f for f in pg.frames if "youtube" in f.url and "embed" in f.url]
                for f in fr:
                    try: print("  FRAME TEXT:", f.evaluate("()=>document.body.innerText.slice(0,300)").replace("\n", " | "), f.url[:200])
                    except Exception as e: print("  frame", str(e)[:100])
                pg.screenshot(path=f"pt/{name}{path.replace('/', '-')}.png")
            except Exception as e:
                print(name, path, "FAILED", str(e)[:300])
            print("  errors:", errs[:6]); b.close()
