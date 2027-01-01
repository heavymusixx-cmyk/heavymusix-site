"""Daily news/history clips (owner approved Dec 19, 2026: "I like the change you made"): a vertical clip, as long as its words need (scripts/read_time.py), with a hard-hitting first second.
Usage: python3 scripts/make_clip_hook.py out.mp4 "KICKER" "Headline" "beat one" "beat two" "heavymusix.com/news"
Changes from make_clip.py, to cut the skip rate (half of viewers swiped away in the first 3 seconds):
  - frame 1 already shows the horns-hand logo and the whole headline, big, in metal lettering (no typing out)
  - the logo slams in with a red flash in the first half second
  - real, human-made music (CC BY, from social/free_music.json) starts on a heavy hit, so the clip isn't silent
  - the screen is full from top to bottom (no empty black half)"""
import json, os, random, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

out, kicker, headline, b1, b2, link = sys.argv[1:7]
W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import read_time   # Jan 1, 2027 (Heavy: "too fast based on the content"): the words set the length, not a fixed 15 seconds
_at, END, SECS = read_time.plan(headline, [x for x in (b1, b2) if x])
_at = iter(_at)
AT1, AT2 = (next(_at) if b1 else 0), (next(_at) if b2 else 0)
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
# Dec 31, 2026 (Heavy, on the Blue Medusa reel: "Seems small"): that zoomed preview is made from the opening, so only the FIRST SECOND
# stays in the small middle box; then everything grows to the screen people really watch, x 160-920, y 300-1495 (see make_reel.py).
CX = W // 2
rawlogo = logo


def sized_logo(lw):
    lg = rawlogo.resize((lw, int(rawlogo.height * lw / rawlogo.width)), Image.LANCZOS)
    if ROCK:
        k = lw / 360
        c = Image.new("RGBA", (lg.width, lg.height + int(64 * k)), (0, 0, 0, 0)); c.paste(lg, (0, 0), lg)
        ImageDraw.Draw(c).text((lg.width // 2, lg.height + int(26 * k)), "R O C K", font=fb(int(42 * k)), fill=HOT, anchor="mm"); lg = c
    return lg

sys.path.insert(0, os.path.join(ROOT, "scripts"))
import song_line
track = next(x for x in json.load(open(os.path.join(ROOT, "social", "free_music.json")))["tracks"]
             if x.get("file") and x.get("status") == "approved" and x.get("video"))

probe = ImageDraw.Draw(bg)


def layout(L, R, TOP, BOT, LW, k, facts):
    """Sizes for one box; k scales the small lines. Every fact box must fit above the link (Dec 30, 2026: a box that didn't fit used
    to be dropped without a word): the headline shrinks first, and if it still can't fit the clip is refused, never posted with a
    fact missing. A fact that can't fit its box whole is refused too: never a sentence cut in half."""
    lg = sized_logo(LW)
    BH = int((160 if b2 else 250) * k)   # one fact alone gets a taller box, so its words can be bigger
    top_text = TOP + lg.height + int(95 * k)
    room = BOT - 60 - top_text - sum(24 + BH for x in facts if x)
    for _b in facts:
        if _b and len(wrap(probe, _b, fb(30), R - L - 60)) * 30 * 1.22 > BH - 40:
            sys.exit(f"Not made: this fact is too long for its box: {_b[:60]}")
    size = int(84 * k)
    while size > 40:
        lines = wrap(probe, headline, fb(size), R - L)
        if max(probe.textlength(x, font=fb(size)) for x in lines) <= R - L and len(lines) * size * 1.12 <= min(int(330 * k), room): break
        size -= 4
    if len(lines) * size * 1.12 > room:
        sys.exit(f"Not made: the headline and facts don't fit the safe area ({headline[:60]})")
    FS = next((z for z in range(int(40 * k), 29, -2) if all(len(wrap(probe, x, fb(z), R - L - 60)) * z * 1.22 <= BH - 40 for x in facts if x)), 30)
    KZ = next((z for z in range(int(56 * k), 24, -2) if probe.textlength(kicker.upper(), font=fm(z)) <= R - L), 24)
    return dict(L=L, R=R, TOP=TOP, BOT=BOT, logo=lg, k=k, BH=BH, y0=top_text, lines=lines, size=size, FS=FS, KZ=KZ)


HOOK = layout(285, 795, 460, 1300, 360, 1, ("", ""))   # the first second: headline only, the facts come once it has been read
WIDE = layout(160, 920, 300, 1430, 480, 1.35, (b1, b2))


def main_picture(t, v):
    L, R, TOP, BOT, logo, k0 = v["L"], v["R"], v["TOP"], v["BOT"], v["logo"], v["k"]
    im = bg.copy(); d = ImageDraw.Draw(im)
    # Logo slams in: starts 30% bigger, lands by 0.35 s with a small shake.
    sc = 1.3 - 0.3 * ease(t / 0.35)
    lg = logo.resize((int(logo.width * sc), int(logo.height * sc)), Image.LANCZOS)
    sx = rng.randint(-10, 10) if 0.35 < t < 0.6 else 0
    im.paste(lg, (CX - lg.width // 2 + sx, TOP + (logo.height - lg.height) // 2), lg)
    shadow_text(d, (CX, TOP + logo.height + int(42 * k0)), kicker.upper(), fm(v["KZ"]), HOT, anchor="mm")
    y = v["y0"]
    for ln in v["lines"]:
        shadow_text(d, (L, y), ln, fb(v["size"]), BONE); y += int(v["size"] * 1.12)
    BH, fs = v["BH"], v["FS"]   # one size for both boxes (Dec 30, 2026: the second box came out smaller than the first)
    for k, (beat, start) in enumerate(((b1, AT1), (b2, AT2))):  # fact cards slide in
        a2 = ease((t - start) / 0.5)
        if a2 <= 0 or not beat: continue
        top = y + 24 + k * (BH + 16); x = int(L - (1 - a2) * 1000)
        d.rectangle([x, top, x + R - L, top + BH], fill=(22, 16, 16), outline=HOT, width=5)
        yy = top + 22
        for ln in wrap(d, beat, fb(fs), R - L - 60):
            d.text((x + 30, yy), ln, font=fb(fs), fill=BONE); yy += int(fs * 1.22)
    d.text((CX, BOT - 32), link, font=fb(int(44 * k0)), fill=BONE, anchor="mm")
    song_line.draw(d, CX, BOT + (24 if k0 == 1 else 40), track["credit"], fb, BONE, int(32 * k0), R - L)   # what is playing, the whole time
    return im


tmp = tempfile.mkdtemp()
rng = random.Random(7)
for i in range(int(FPS * SECS)):
    t = i / FPS
    if t < END:
        im = main_picture(t, HOOK if t < 1.3 else WIDE)
        if 1.0 <= t < 1.3:   # grows from the small opening box to the full layout
            im = Image.blend(im, main_picture(t, WIDE), ease((t - 1.0) / 0.3))
    else:  # end card
        im = bg.copy(); d = ImageDraw.Draw(im)
        L, R, logo = WIDE["L"], WIDE["R"], WIDE["logo"]
        a = ease((t - END) / 0.6)
        im.paste(logo, (CX - logo.width // 2, 320), logo)
        shadow_text(d, (CX, 320 + logo.height + 80), CTA, fm(86 if len(CTA) < 14 else 70), BONE, anchor="mm")
        # Nothing in a video can be a button. Heavy, Dec 30, 2026: "On videos with arrows, no link or logo nothing": no arrow, no "tap
        # our name": follow plus our address, centered (see make_reel.py endl).
        fz = next(z for z in range(100, 30, -2) if d.textlength("HEAVYMUSIX", font=fb(z + 6)) <= R - L - 10)
        shadow_text(d, (CX, 760), "FOLLOW", fb(int(fz + 6 * a)), HOT, anchor="mm")
        shadow_text(d, (CX, 880), "HEAVYMUSIX", fb(int(fz + 6 * a)), HOT, anchor="mm")
        lf = next(z for z in range(70, 34, -2) if d.textlength(link, font=fb(z)) <= R - L)
        d.text((CX, 1010), link, font=fb(lf), fill=BONE, anchor="mm")
        shadow_text(d, (CX, 1150), "Where the" if ROCK else "Where every Band", fm(62), HOT, anchor="mm")
        shadow_text(d, (CX, 1224), "Rockers live." if ROCK else "and MetalHead belongs.", fm(62), HOT, anchor="mm")
        song_line.draw(d, CX, 1370, track["credit"], fb, BONE, 42, R - L)
    if t < 0.15:  # red flash on the first hit
        im = Image.blend(im, Image.new("RGB", (W, H), (200, 20, 30)), 0.45 * (1 - t / 0.15))
    ImageDraw.Draw(im).rectangle([0, H - 14, int(W * (t / SECS)), H], fill=HOT)
    im.save(f"{tmp}/f{i:04d}.jpg", quality=92)

start = track.get("clip_starts", [0])[0]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%04d.jpg",
                "-ss", str(start), "-t", str(SECS), "-i", os.path.join(ROOT, track["file"]),
                "-af", f"apad=whole_dur={SECS},afade=t=out:st={SECS - 1.5}:d=1.5", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-metadata", "comment=" + read_time.tag(headline, [x for x in (b1, b2) if x]), "-movflags", "+faststart", out], check=True)
print("made", out, "|", track["credit"])

sys.path.insert(0, os.path.join(ROOT, "scripts"))
import video_check   # Dec 29, 2026: a clip with words where the apps put their buttons is never posted
_bad = video_check.problems(sys.argv[1])
if _bad:
    os.remove(sys.argv[1])
    sys.exit("Video check failed, nothing to post: " + "; ".join(_bad[:3]))
