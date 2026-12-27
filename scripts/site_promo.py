"""Films scripts/stories/site-promo.html into clips/for-bands.mp4 (submit.html) and clips/for-fans.mp4 (home and About), with their
stills (Heavy, Dec 26, 2026: "Pin video to site as an embedded promo when bands are on site they can read or watch what we offer",
"Same for fans"). Run by hand after any change to the offer: python3 scripts/site_promo.py bands|fans [--stills FOLDER]"""
import os, subprocess, sys
from playwright.sync_api import sync_playwright
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WHO = sys.argv[1]
FPS, OUT = 25, f"clips/for-{WHO}.mp4"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1080})
    pg.goto("file://" + os.path.abspath("scripts/stories/site-promo.html") + "?" + WHO)
    pg.evaluate("Promise.all([document.fonts.load('20px MM'),document.fonts.load('20px PB'),document.getElementById('logo').decode()])")
    total, at = pg.evaluate("[TOTAL,S.map((s,i)=>AT[i]+s[0]*.7)]")
    if "--stills" in sys.argv:
        for i, t in enumerate(at):
            pg.evaluate("t=>seek(t)", t); pg.screenshot(path=os.path.join(sys.argv[-1], f"o{i}.png"))
        raise SystemExit
    pg.evaluate("seek(0)"); pg.screenshot(path=f"clips/for-{WHO}.jpg", type="jpeg", quality=85)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(FPS), "-i", "-", "-ss", "45.5" if WHO == "bands" else "62.8", "-i", "assets/music/dark-wrath.mp3",
        "-filter_complex", f"[1:a]atrim=0:{total},loudnorm=I=-18:TP=-1.5,afade=t=in:d=0.5,afade=t=out:st={total - 2.5}:d=2.5[a]", "-map", "0:v", "-map", "[a]", "-t", str(total),
        "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-b:a", "128k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for f in range(int(total * FPS)):
        pg.evaluate("t=>seek(t)", f / FPS); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close(); b.close()
    if ff.wait():
        raise SystemExit("ffmpeg failed")
print(OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB", total, "s")
