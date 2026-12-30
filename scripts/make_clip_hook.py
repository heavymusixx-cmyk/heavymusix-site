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
# Dec 29, 2026 (Heavy, on the Alice Cooper Reel: "too big"): Instagram, TikTok and YouTube lay their own name, buttons and caption
# over the top 14%, the right edge and the bottom quarter, and tall phones trim the sides. Everything now sits inside this box.
L, R, TOP, BOT = 120, W - 170, 280, 1440
CX = (L + R) // 2
LW = 560
logo = logo.resize((LW, int(logo.height * LW / logo.width)), Image.LANCZOS)
if ROCK:
    _c = Image.new("RGBA", (logo.width, logo.height + 64), (0, 0, 0, 0)); _c.paste(logo, (0, 0), logo)
    ImageDraw.Draw(_c).text((logo.width // 2, logo.height + 26), "R O C K", font=fb(42), fill=HOT, anchor="mm"); logo = _c

sys.path.insert(0, os.path.join(ROOT, "scripts"))
import song_line
track = next(x for x in json.load(open(os.path.join(ROOT, "social", "free_music.json")))["tracks"]
             if x.get("file") and x.get("status") == "approved" and x.get("video"))

# Headline sized to fill the middle of the screen.
probe = ImageDraw.Draw(bg)
size = 84
while size > 48:
    lines = wrap(probe, headline, fb(size), R - L)
    if len(lines) * size * 1.12 < 400: break
    size -= 6

BH = 196 if b2 else 300   # one fact alone gets a taller box, so its words can be bigger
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
        im.paste(lg, (CX - lg.width // 2 + sx, TOP + (logo.height - lg.height) // 2), lg)
        shadow_text(d, (CX, TOP + logo.height + 50), kicker.upper(), fm(64), HOT, anchor="mm")
        y = TOP + logo.height + 110
        for ln in lines:
            shadow_text(d, (L, y), ln, fb(size), BONE); y += int(size * 1.12)
        for k, (beat, start) in enumerate(((b1, 2.5), (b2, 5.0))):  # fact cards slide in
            a2 = ease((t - start) / 0.5)
            if a2 <= 0 or not beat: continue
            top = y + 30 + k * 214; x = int(L - (1 - a2) * 1000)
            if top + BH > BOT - 60: continue   # never cover the link at the bottom
            d.rectangle([x, top, x + R - L, top + BH], fill=(22, 16, 16), outline=HOT, width=5)
            yy = top + 22
            # Dec 29, 2026: the box showed 3 lines and dropped the rest, so a sentence stopped halfway. Smaller type first; if it
            # still doesn't fit, end on a whole word with an ellipsis.
            fs = next((z for z in (44, 40, 36, 33, 30) if len(wrap(d, beat, fb(z), R - L - 60)) * z * 1.22 <= BH - 40), 30)
            ls = wrap(d, beat, fb(fs), R - L - 60); most = int((BH - 40) // (fs * 1.22))
            if len(ls) > most:
                ls = ls[:most]; ls[-1] = ls[-1].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            for ln in ls:
                d.text((x + 30, yy), ln, font=fb(fs), fill=BONE); yy += int(fs * 1.22)
        d.text((CX, BOT - 32), link, font=fb(44), fill=BONE, anchor="mm")
        song_line.draw(d, CX, BOT + 24, track["credit"], fb, BONE, 32)   # what is playing, the whole time
    else:  # end card
        a = ease((t - 10) / 0.6)
        im.paste(logo, (CX - logo.width // 2, 330), logo)
        shadow_text(d, (CX, 620), CTA, fm(72 if len(CTA) < 14 else 60), BONE, anchor="mm")
        # Nothing in a video can be a button, so point at our real name in the corner (Heavy, Dec 29, 2026; see make_reel.py endl)
        shadow_text(d, (CX, 800), "TAP OUR NAME", fb(int(76 + 6 * a)), HOT, anchor="mm")
        d.text((CX, 890), "in the bottom left corner", font=fb(48), fill=BONE, anchor="mm")
        d.line([(330, 980), (190, 980), (190, 1350)], fill=HOT, width=18, joint="curve")
        d.polygon([(130, 1330), (250, 1330), (190, 1430)], fill=HOT)
        d.text((CX + 60, 1060), "or go to " + link, font=fb(34), fill=BONE, anchor="mm")
        shadow_text(d, (CX + 60, 1210), "Where the" if ROCK else "Where every Band", fm(54), HOT, anchor="mm")
        shadow_text(d, (CX + 60, 1275), "Rockers live." if ROCK else "and MetalHead belongs.", fm(54), HOT, anchor="mm")
        song_line.draw(d, CX + 60, 1355, track["credit"], fb, BONE, 32, 600)
    if t < 0.15:  # red flash on the first hit
        im = Image.blend(im, Image.new("RGB", (W, H), (200, 20, 30)), 0.45 * (1 - t / 0.15))
    ImageDraw.Draw(im).rectangle([0, H - 14, int(W * (t / SECS)), H], fill=HOT)
    im.save(f"{tmp}/f{i:04d}.jpg", quality=92)

start = track.get("clip_starts", [0])[0]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.jpg",
                "-ss", str(start), "-t", str(SECS), "-i", os.path.join(ROOT, track["file"]),
                "-af", f"afade=t=out:st={SECS - 1.5}:d=1.5", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], check=True)
print("made", out, "|", track["credit"])

sys.path.insert(0, os.path.join(ROOT, "scripts"))
import video_check   # Dec 29, 2026: a clip with words where the apps put their buttons is never posted
_bad = video_check.problems(sys.argv[1])
if _bad:
    os.remove(sys.argv[1])
    sys.exit("Video check failed, nothing to post: " + "; ".join(_bad[:3]))
