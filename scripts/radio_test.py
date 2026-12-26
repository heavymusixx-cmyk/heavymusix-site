"""Radio test: taps Listen free on an iPhone-size page with a stand-in YouTube player. 'block' refuses sound until the video itself
is tapped (what iPhones do); 'ok' plays at once. Fails if the radio is ever muted, silent with no message, or the video can't be tapped.
Usage: python3 scripts/radio_test.py [site folder]  (added Dec 23, 2026)"""
import sys,http.server,threading,functools,shutil
bad=[]
from playwright.sync_api import sync_playwright as P
D=sys.argv[1] if len(sys.argv)>1 else '.'
h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=D); h.log_message=lambda *a:None
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),h);port=sv.server_address[1];threading.Thread(target=sv.serve_forever,daemon=True).start()
# Fake YouTube: 'block' = iPhone: play from the page refused unless muted; a tap on the video itself works. 'ok' = plays at once.
FAKE="""(()=>{const M='%s';class PL{constructor(id,o){this.s=-1;this.m=false;this.e=o.events;this.i=0;const el=document.getElementById(id);const f=document.createElement('button');f.id='fakeyt';f.style.cssText='position:absolute;inset:0;width:100%%;height:100%%;background:#222;color:#fff;border:0;font-size:30px';f.textContent='\\u25B6';el.replaceWith(f);f.onclick=()=>this.set(1);window.__p=this;setTimeout(()=>this.e.onReady({target:this}),200)}
set(s){this.s=s;this.e.onStateChange({data:s,target:this})} go(){ if(M==='ok'||this.m) setTimeout(()=>this.set(1),300)} loadPlaylist(l,i){this.l=l;this.go()} loadVideoById(v){this.l=[v.videoId||v];this.go()} cueVideoById(){} setLoop(){} playVideo(){this.go()} pauseVideo(){this.set(2)} stopVideo(){} destroy(){} mute(){this.m=true} unMute(){ this.m=false; } isMuted(){return this.m} getPlayerState(){return this.s} getPlaylistIndex(){return 0} getPlaylist(){return this.l} getCurrentTime(){return 0} getVideoData(){return {video_id:(this.l||[''])[0],title:''}} nextVideo(){} seekTo(){}}
window.YT={Player:PL}})()"""
with P() as p:
  b=p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),args=['--no-sandbox'])
  for kind in ('block','ok'):
    for path,sel in(('index.html','.playcover'),('news.html','#hmx-actplay'),('bands/iron-maiden.html','#hmx-actplay')):
      c=b.new_context(**p.devices['iPhone 13'],reduced_motion='reduce'); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:150]))
      g.route('**/*',lambda r:r.continue_() if '127.0.0.1' in r.request.url else r.abort()); g.add_init_script(FAKE%kind)
      g.goto(f'http://127.0.0.1:{port}/{path}',wait_until='domcontentloaded'); g.wait_for_timeout(3500)
      g.tap(sel); g.wait_for_timeout(5500)
      q="()=>({sound:window.__p&&__p.s===1&&!__p.m,muted:window.__p&&__p.m,state:window.__p&&__p.s,msg:(document.querySelector('.dock-hint,.dock-resume')||{}).innerText||''})"
      r=g.evaluate(q)
      if kind=='ok' and not r['sound']: bad.append(f'{path}: no sound after pressing play')
      if kind=='block':
        if r['muted'] or not r['msg']: bad.append(f'{path}: silent with no message when the phone blocks sound')
        try: g.tap('#fakeyt',timeout=2000); g.wait_for_timeout(600)
        except Exception: bad.append(f'{path}: the video cannot be tapped')
        r=g.evaluate(q)
        if not r['sound'] or r['msg']: bad.append(f'{path}: tapping the video did not start the sound')
      if path=='index.html':   # the big button must stay a wide bar with words once the player is open (it became an empty red circle, Dec 23, 2026)
        b1=g.evaluate("()=>{const b=document.querySelector('#radio .playcover'),r=b&&b.getBoundingClientRect(),t=b&&b.querySelector('.pc-cta'),q=t&&t.getBoundingClientRect();return b?{w:r.width,t:q?q.width:0,x:t?t.innerText.trim():''}:{w:0,t:0,x:''}}")
        if b1['w']<200 or b1['t']<40 or not b1['x']: bad.append('index.html: the Listen free button lost its words after pressing play')
      if kind=='ok' and path.startswith('bands/'):   # the Listen button must still be there after moving to another page with the radio on (Dec 26, 2026)
        ids=g.evaluate("()=>(document.querySelector('.bandposter [data-playband]')||{dataset:{playband:''}}).dataset.playband.split(',')")
        if not set(g.evaluate("()=>__p.l||[]"))<=set(ids): bad.append(f'{path}: the top Play button does not play this band')
        g.evaluate("()=>[...document.querySelectorAll('a')].find(a=>(a.getAttribute('href')||'').endsWith('news.html')).click()"); g.wait_for_timeout(3000)
        if not g.evaluate("()=>!!document.querySelector('#hmx-actplay')"): bad.append('the Listen button disappears on the next page once the radio is on')
        g.evaluate("()=>__p.set(2)"); g.wait_for_timeout(1500)
        if 'maiden' in (g.evaluate("()=>(document.querySelector('#hmx-actplay')||{}).innerText||''")).lower(): bad.append('the Listen button keeps the last band name on other pages')
      if er: bad.append(f'{path}: script error {er[0]}')
      c.close()
  b.close()
if bad:
  open('health_report.md','a').write('\n## Radio test\n\n'+''.join(f'- {x}\n' for x in bad)); print('\n'.join(bad)); sys.exit(1)
print('Radio test: plays, and says what to tap when a phone blocks sound.')
