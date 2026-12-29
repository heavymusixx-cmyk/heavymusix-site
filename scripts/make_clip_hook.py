"""Daily news/history clips (owner approved Dec 19, 2026: "I like the change you made"): a 15-second vertical clip with a hard-hitting first second.
Usage: python3 scripts/make_clip_hook.py out.mp4 "KICKER" "Headline" "beat one" "beat two" "heavymusix.com/news"
Changes from make_clip.py, to cut the skip rate (half of viewers swiped away in the first 3 seconds):
  - frame 1 already shows the horns-hand logo and the whole headline, big, in metal lettering (no typing out)
  - the logo slams in with a red flash in the first half second
  - real, human-made music (CC BY, from social/free_music.json) starts on a heavy hit, so the clip isn't silent
  - the screen is full from top to bottom (no empty black half)"""
import json, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

out, kicker, headline, b1, b2, link = sys.argv[1:7]
W, H, FPS, SECS = 1080, 1920, 30, 15
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")
METAL = os.path.join(ROOT, "assets", "fonts", "MetalMania-Regular.ttf")
BONE, RED, HOT, INK = (244, 236, 220), (163, 18, 27), (226, 34, 44), (8, 8, 8)
ROCK = os.environ.get("HMX_SIDE") == "rock"   # the rock channel's look (Dec 28, 2026): gold, ROCK under the logo, its own end card
CTA = os.environ.get("HMX_CTA", "Full story")
if ROCK: HOT = (238, 184, 62)
fb = lambda s: ImageFont.truetype(BOLD, s)
fm = lambda s: ImageFont.truetype(METAL, s)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur]


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def shadow_text(d, xy, text, font, fill, anchor="la", off=5):
    d.text((xy[0] + off, xy[1] + off), text, font=font, fill=(0, 0, 0), anchor=anchor)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


# Background: deep red glow over the whole screen, with a stage-light cone.
bg = Image.new("RGB", (W, H), INK)
gd = ImageDraw.Draw(bg)
for y in range(H):
    k = max(0.0, 1 - abs(y - 700) / 1100)
    gd.line([(0, y), (W, y)], fill=(int(14 + 92 * k), int(8 + 62 * k), 10) if ROCK else (int(14 + 120 * k), 6, 10))
logo = Image.open(os.path.join(ROOT, "images", "doors", "logo.webp")).convert("RGBA")
LW = W - 120
logo = logo.resize((LW, int(logo.height * LW / logo.width)), Image.LANCZOS)
if ROCK:
    _c = Image.new("RGBA", (logo.width, logo.height + 64), (0, 0, 0, 0)); _c.paste(logo, (0, 0), logo)
    ImageDraw.Draw(_c).text((logo.width // 2, logo.height + 26), "R O C K", font=fb(58), fill=HOT, anchor="mm"); logo = _c

# Headline sized to fill the middle of the screen.
probe = ImageDraw.Draw(bg)
size = 112
while size > 60:
    lines = wrap(probe, headline, fb(size), W - 120)
    if len(lines) * size * 1.12 < 820: break
    size -= 6

tmp = tempfile.mkdtemp()
rng = random.Random(7)
for i in range(FPS * SECS):
    t = i / FPS
    im = bg.copy(); d = ImageDraw.Draw(im)
    if t < 10:
        # Logo slams in: starts 30% bigger, lands by 0.35 s with a small shake.
        a = ease(t / 0.35)
        sc = 1.3 - 0.3 * a
        lg = logo.resize((int(logo.width * sc), int(logo.height * sc)), Image.LANCZOS)
        sx = rng.randint(-10, 10) if 0.35 < t < 0.6 else 0
        im.paste(lg, ((W - lg.width) // 2 + sx, 110 + (logo.height - lg.height) // 2), lg)
        shadow_text(d, (W // 2, 460 if ROCK else 420), kicker.upper(), fm(96), HOT, anchor="mm")
        y = 560 if ROCK else 520
        for ln in lines:
            shadow_text(d, (60, y), ln, fb(size), BONE); y += int(size * 1.12)
        for k, (beat, start) in enumerate(((b1, 2.5), (b2, 5.0))):  # fact cards slide in
            a2 = ease((t - start) / 0.5)
            if a2 <= 0 or not beat: continue
            top = y + 40 + k * 234; x = int(60 - (1 - a2) * 900)
            if top + 210 > H - 170: continue   # never cover the link at the bottom
            d.rectangle([x, top, x + W - 120, top + 210], fill=(22, 16, 16), outline=HOT, width=5)
            yy = top + 28
            # Dec 29, 2026: the box showed 3 lines and dropped the rest, so a sentence stopped halfway. Smaller type first; if it
            # still doesn't fit, end on a whole word with an ellipsis.
            fs = next((z for z in (44, 40, 36, 32) if len(wrap(d, beat, fb(z), W - 200)) * z * 1.22 <= 164), 32)
            ls = wrap(d, beat, fb(fs), W - 200); most = int(164 // (fs * 1.22))
            if len(ls) > most:
                ls = ls[:most]; ls[-1] = ls[-1].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            for ln in ls:
                d.text((x + 40, yy), ln, font=fb(fs), fill=BONE); yy += int(fs * 1.22)
        d.text((W // 2, H - 120), link, font=fb(52), fill=BONE, anchor="mm")
    else:  # end card
        a = ease((t - 10) / 0.6)
        im.paste(logo, ((W - logo.width) // 2, 520), logo)
        shadow_text(d, (W // 2, 900), CTA, fm(110 if len(CTA) < 14 else 84), BONE, anchor="mm")
        shadow_text(d, (W // 2, 1040), link, fb(int(58 + 8 * a)), HOT, anchor="mm")
        d.text((W // 2, 1230), "Tap our name to subscribe or listen", font=fb(52), fill=BONE, anchor="mm")
        shadow_text(d, (W // 2, 1420), "Where the" if ROCK else "Where every Band", fm(84), HOT, anchor="mm")
        shadow_text(d, (W // 2, 1520), "Rockers live." if ROCK else "and MetalHead belongs.", fm(84), HOT, anchor="mm")
    if t < 0.15:  # red flash on the first hit
        im = Image.blend(im, Image.new("RGB", (W, H), (200, 20, 30)), 0.45 * (1 - t / 0.15))
    ImageDraw.Draw(im).rectangle([0, H - 14, int(W * (t / SECS)), H], fill=HOT)
    im.save(f"{tmp}/f{i:04d}.jpg", quality=92)

track = next(x for x in json.load(open(os.path.join(ROOT, "social", "free_music.json")))["tracks"]
             if x.get("file") and x.get("status") == "approved" and x.get("video"))
start = track.get("clip_starts", [0])[0]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.jpg",
                "-ss", str(start), "-t", str(SECS), "-i", os.path.join(ROOT, track["file"]),
                "-af", f"afade=t=out:st={SECS - 1.5}:d=1.5", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print("made", out, "|", track["credit"])
