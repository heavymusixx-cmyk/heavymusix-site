"""Every way to follow or join can really be tapped, with the player open (Heavy, Dec 30, 2026: "check every place to follow
sign subscribe isn't having a issue like the player", then "this is another check for bot auditors. When we do az music same
issue"). On phones and a computer, with the radio started: the footer "Follow us" at the very bottom of the page and every
visible email box's Join button (scrolled to the middle of the screen) must be the thing a finger lands on, not the player or
the pop-up character. Also checks the videos' last slides still carry logo, slogan, FOLLOW HEAVYMUSIX and the web address.
Usage: python3 scripts/join_reach_test.py http://localhost:8123   (run by the health check; AZMusix pages get added here too)
"""
import glob, os, sys
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8123").rstrip("/")
news = sorted(glob.glob("news/*.html"))[-1:]
band = [f for f in ("bands/testament.html", "bands/metallica.html") if os.path.exists(f)][:1]
PAGES = ["index.html", "news.html", "metal-shows.html", "metal-festivals.html", "bands.html", "arizona.html", "series.html",
         "have-your-say.html", "newsletter.html", "submit.html", "shop.html", "rock/index.html", "rock/news.html"] + news + band
# AZMusix (Heavy, Dec 30, 2026: "When we do az music same issue"): add its pages here the day its site goes up.
PAGES = [p for p in PAGES if os.path.exists(p)]

JS = """async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));
 const tapOK=e=>{const r=e.getBoundingClientRect();const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
   return t&&(t===e||e.contains(t))?'ok':(t?(t.closest('#hmx-dock')?'player':t.closest('#hm-pop')?'pop-up':(t.className||t.tagName)):'nothing')};
 const out=[];
 scrollTo(0,document.body.scrollHeight);await w(900);scrollTo(0,document.body.scrollHeight);await w(300);
 const f=document.querySelector('footer [data-follow]');if(f){const v=tapOK(f);if(v!=='ok')out.push('footer Follow us covered by '+v)}
 for(const b of document.querySelectorAll('form.panjoin .joinbtn, #joinform button[type=submit]')){
   if(!b.offsetParent||b.closest('details:not([open])'))continue;
   b.scrollIntoView({block:'center'});await w(300);const v=tapOK(b);
   if(v!=='ok')out.push('Join button ('+((b.closest('form')||{}).dataset||{}).from+') covered by '+v)}
 return out}"""

problems = []
with sync_playwright() as p:
    br = p.chromium.launch()
    for dev in ("iPhone SE", "Pixel 7", "Desktop Chrome"):
        ctx = br.new_context(**p.devices[dev])
        for u in PAGES:
            pg = ctx.new_page()
            pg.route("**/*", lambda r: r.abort() if not r.request.url.startswith(BASE) else r.continue_())
            try:
                pg.goto(f"{BASE}/{u}", wait_until="load", timeout=30000)
                pg.add_style_tag(content="html,body{scroll-behavior:auto!important}")
                pg.wait_for_timeout(800)
                lb = pg.query_selector('button:has-text("Listen free"), a:has-text("Listen free")')
                if lb:
                    try: lb.click(timeout=3000)
                    except Exception: pass
                    pg.wait_for_timeout(1500)
                for x in pg.evaluate(JS):
                    problems.append(f"{dev} {u}: {x}")
            except Exception as e:
                problems.append(f"{dev} {u}: did not load ({str(e)[:80]})")
            pg.close()
        ctx.close()
    br.close()

# The videos' last slides (Heavy, Dec 30, 2026: "last slide shows logo .com slogan"): logo, slogan, follow, web address.
reel = open("scripts/make_reel.py", encoding="utf-8").read()
for need in ("endlogo", "WHERE EVERY BAND AND", "METALHEAD BELONGS", '"FOLLOW"', '"HEAVYMUSIX"', '"heavymusix.com"'):
    if need not in reel:
        problems.append(f"story Shorts' last slide lost: {need}")
hook = open("scripts/make_clip_hook.py", encoding="utf-8").read()
for need in ("Where every Band", "and MetalHead belongs.", "Rockers live."):
    if need not in hook:
        problems.append(f"news, history and rock clips' last slide lost: {need}")

if problems:
    print("Follow and join check: " + str(len(problems)) + " problem(s)\n" + "\n".join(problems[:40]))
    sys.exit(1)
print(f"Follow and join check: every Follow us and Join button can be tapped with the player open ({len(PAGES)} pages, phones and computer); last slides OK.")
