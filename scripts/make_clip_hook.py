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
# Dec 30, 2026 (Heavy: "Our posts need to be flawless"): Instagram's phone preview zooms into the middle of a Reel and cut the logo
# and both sides of the headline off the Blue Oyster Cult reel. Everything now sits inside x 285-795, y 460-1365 (video_check.py enforces it).
L, R, TOP, BOT = 285, 795, 460, 1300
CX = (L + R) // 2
LW = 360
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
BH = 160 if b2 else 250   # one fact alone gets a taller box, so its words can be bigger
# Every fact box must fit above the link (Dec 30, 2026: a box that didn't fit used to be dropped without a word): the headline
# shrinks first, and if it still can't fit the clip is refused, never posted with a fact missing.
room = BOT - 60 - (TOP + logo.height + 95) - sum(24 + BH for x in (b1, b2) if x)
# a fact that can't fit its box whole is refused too: never a sentence cut in half
for _b in (b1, b2):
    if _b and len(wrap(probe, _b, fb(30), R - L - 60)) * 30 * 1.22 > BH - 40:
        sys.exit(f"Not made: this fact is too long for its box: {_b[:60]}")
size = 84
while size > 40:
    lines = wrap(probe, headline, fb(size), R - L)
    if len(lines) * size * 1.12 <= min(330, room): break
    size -= 4
if len(lines) * size * 1.12 > room:
    sys.exit(f"Not made: the headline and facts don't fit the safe area ({headline[:60]})")
FS = next((z for z in (40, 36, 33, 30) if all(len(wrap(probe, x, fb(z), R - L - 60)) * z * 1.22 <= BH - 40 for x in (b1, b2) if x)), 30)
KZ = next((z for z in range(56, 24, -2) if probe.textlength(kicker.upper(), font=fm(z)) <= R - L), 24)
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
        shadow_text(d, (CX, TOP + logo.height + 42), kicker.upper(), fm(KZ), HOT, anchor="mm")
        y = TOP + logo.height + 95
        for ln in lines:
            shadow_text(d, (L, y), ln, fb(size), BONE); y += int(size * 1.12)
        for k, (beat, start) in enumerate(((b1, 2.5), (b2, 5.0))):  # fact cards slide in
            a2 = ease((t - start) / 0.5)
            if a2 <= 0 or not beat: continue
            top = y + 24 + k * (BH + 16); x = int(L - (1 - a2) * 1000)
            if top + BH > BOT - 60: continue   # never cover the link at the bottom
            d.rectangle([x, top, x + R - L, top + BH], fill=(22, 16, 16), outline=HOT, width=5)
            yy = top + 22
            # Dec 29, 2026: the box showed 3 lines and dropped the rest, so a sentence stopped halfway. Smaller type first; if it
            # still doesn't fit, end on a whole word with an ellipsis.
            fs = FS   # one size for both boxes (Dec 30, 2026: the second box came out smaller than the first)
            ls = wrap(d, beat, fb(fs), R - L - 60); most = int((BH - 40) // (fs * 1.22))
            if len(ls) > most:
                ls = ls[:most]; ls[-1] = ls[-1].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            for ln in ls:
                d.text((x + 30, yy), ln, font=fb(fs), fill=BONE); yy += int(fs * 1.22)
        d.text((CX, BOT - 32), link, font=fb(44), fill=BONE, anchor="mm")
        song_line.draw(d, CX, BOT + 24, track["credit"], fb, BONE, 32, R - L)   # what is playing, the whole time
    else:  # end card
        a = ease((t - 10) / 0.6)
        im.paste(logo, (CX - logo.width // 2, TOP), logo)
        shadow_text(d, (CX, TOP + logo.height + 70), CTA, fm(64 if len(CTA) < 14 else 52), BONE, anchor="mm")
        # Nothing in a video can be a button, so point at our real name in the corner (Heavy, Dec 29, 2026; see make_reel.py endl)
        # Heavy, Dec 30, 2026: "On videos with arrows, no link or logo nothing": the arrow pointed at an empty corner on most
        # apps. No arrow, no "tap our name": follow plus our address, centered (see make_reel.py endl).
        fz = next(z for z in range(66, 30, -2) if d.textlength("HEAVYMUSIX", font=fb(z + 6)) <= R - L - 10)
        shadow_text(d, (CX, 790), "FOLLOW", fb(int(fz + 6 * a)), HOT, anchor="mm")
        shadow_text(d, (CX, 870), "HEAVYMUSIX", fb(int(fz + 6 * a)), HOT, anchor="mm")
        lf = next(z for z in (52, 48, 44, 40, 36) if d.textlength(link, font=fb(z)) <= R - L)
        d.text((CX, 965), link, font=fb(lf), fill=BONE, anchor="mm")
        shadow_text(d, (CX, 1070), "Where the" if ROCK else "Where every Band", fm(44), HOT, anchor="mm")
        shadow_text(d, (CX, 1124), "Rockers live." if ROCK else "and MetalHead belongs.", fm(44), HOT, anchor="mm")
        song_line.draw(d, CX, 1225, track["credit"], fb, BONE, 30, R - L)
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
