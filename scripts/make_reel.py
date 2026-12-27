"""Animated vertical clip (Reels / Shorts / TikTok / Threads) in the new HeavyMusix post look (owner, Dec 19, 2026:
"add the logo with the hand ... a better post that is exciting"; "We can work different vids").

12 seconds, 1080x1920, 30 fps. Stage lights that sway, the horns-hand logo with a pulsing red glow, the red kicker
pops in, the big line (year or headline, Metal Mania) slides up, the checked fact fades in, then an end card:
"ALL YOUR METAL. ONE PLACE." + HEAVYMUSIX.COM. Music: an approved track from assets/music (human-made, CC BY, not in
Content ID; see social/free_music.json) or silent when none is on hand. Credit goes in the caption.

    python3 scripts/make_reel.py OUT.mp4 KICKER BIG "BODY" [MUSIC.mp3 [START_SECONDS]]
"""
import math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig_card as C

W, H, FPS, SECS = 1080, 1920, 30, 12
# Story beats (Dec 26, 2026; Heavy: "you are not learning adjusting"). Our Shorts were watched 10-11 of 12 seconds on average:
# people left when the 3.4-second end card about us came up, and the picture stood still for 8 seconds before it. Now the
# hook is alone first, the facts arrive one sentence at a time (something new every 2-3 seconds), the site's name stays
# small on screen the whole time, and the end card is short.
END = 10.3
SAFE_BOTTOM = 1150   # words stay above this line (platform buttons and captions cover the rest)
SIDE = 150           # and this far from each edge (the like/comment/share column sits on the right)


def beats(body):
    """The body in up to 3 parts, split at sentence ends (never after No., St., vs. and the like)."""
    parts = [p for p in re.split(r"(?<=[.!?])(?<!\bNo\.)(?<!\bSt\.)(?<!\bvs\.)(?<!\bMr\.)(?<!\bDr\.)(?<!\bJr\.)(?<!\bInc\.)(?<!\bft\.)\s+", body.strip()) if p]
    while len(parts) > 3:
        i = min(range(len(parts) - 1), key=lambda k: len(parts[k]) + len(parts[k + 1]))
        parts[i:i + 2] = [parts[i] + " " + parts[i + 1]]
    return parts, {1: [1.3], 2: [1.3, 4.6], 3: [1.3, 3.9, 6.6]}[max(1, len(parts))]


def _ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def _bg():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        k = max(0.0, 1 - y / 1500)
        d.line([(0, y), (W, y)], fill=(int(10 + 95 * k ** 1.4), int(3 + 6 * k), int(6 + 8 * k)))
    return bg.convert("RGBA")


def _front():
    """Crowd throwing horns at the bottom and a soft dark panel behind the words, drawn over the lights."""
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shade = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shade).rounded_rectangle([50, 560, W - 50, 1500], radius=60, fill=170)
    shade = shade.filter(ImageFilter.GaussianBlur(50))
    bg.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0), shade)
    try:
        import pro_look
        crowd = pro_look.CROWD
        ch = 420
        crowd = crowd.resize((int(crowd.width * ch / crowd.height), ch), Image.LANCZOS)
        for x in range(-40, W, crowd.width - 40):
            bg.alpha_composite(crowd, (x, H - ch + 90))
    except Exception:
        pass
    return bg


def _beams(t):
    beams = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    for i, (ox, ang, col) in enumerate(((30, .3, (255, 40, 40)), (118, -.08, (255, 170, 60)), (160, .12, (210, 210, 255)), (240, -.34, (255, 40, 40)))):
        a = ang + 0.12 * math.sin(t * 1.3 + i * 1.7)
        L, sp = 600, .085
        bd.polygon([(ox, -5), (ox + math.sin(a - sp) * L, math.cos(a - sp) * L), (ox + math.sin(a + sp) * L, math.cos(a + sp) * L)], fill=col + (60,))
    return beams.filter(ImageFilter.GaussianBlur(4)).resize((W, H))


def _layer(draw_fn):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(im)
    return im


def make(out, kicker, big, body, music=None, start=0.0, credit=""):
    bg = _bg()
    front = _front()
    logo = Image.open(C.LOGO).convert("RGBA")
    lw = 940
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    lx, ly = (W - lw) // 2, 220
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow.paste(Image.new("RGBA", logo.size, C.RED + (255,)), (lx, ly), logo.split()[3])
    glow = glow.filter(ImageFilter.GaussianBlur(26))
    d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
    # Hook on frame one (Dec 26, 2026). The first frame used to be our logo on an empty red screen and the band's name was the
    # smallest line; on Instagram people left after 3-4 of 12 seconds. Now the band and the hook fill the top from the very
    # first frame and our logo waits, small, under the words until the end card.
    ks = 132
    while ks > 60 and d0.textlength(kicker.upper(), font=C._font(C.METAL, ks)) > W - 140:
        ks -= 6
    kf = C._font(C.METAL, ks)
    kw = d0.textlength(kicker.upper(), font=kf)
    ky = 330
    sw = 400
    small = logo.resize((sw, int(logo.height * sw / logo.width)), Image.LANCZOS)
    # Safe zone (Dec 27, 2026, Heavy: "Some of the posts don't look good", a YouTube Short whose logo, web address and last
    # lines sat under YouTube's channel name, title and buttons). Shorts, Reels and Facebook cover the bottom third and a
    # strip on the right, so every word stays above SAFE_BOTTOM and inside SIDE on both sides.
    small_y = SAFE_BOTTOM

    def kick(im):
        # A plain label with red rules on each side, not a filled pill: the pill looked like a button, and
        # tapping it only paused the video (owner, Dec 23, 2026: "it just stops the video ... we should remove").
        d = ImageDraw.Draw(im)
        d.text((W / 2, ky), kicker.upper(), font=kf, fill=(255, 70, 60), anchor="mm")
        d.rectangle([W / 2 - 170, ky + ks * .62, W / 2 + 170, ky + ks * .62 + 7], fill=C.RED)
    kick_l = _layer(kick)
    # big line
    size = 300 if len(big) <= 5 else 150
    while size > 64:
        bf = C._font(C.METAL, size)
        blines = C._wrap(d0, big, bf, W - 2 * SIDE)
        if len(blines) <= (1 if len(big) <= 5 else 3) or (size <= 104 and len(blines) <= 4):
            break
        size -= 8
    by0 = ky + ks * .62 + 60 + size * 0.6

    def bigl(im):
        y = by0
        for ln in blines:
            C._glow_text(im, (W / 2, y), ln, bf, C.CREAM, C.RED, blur=18)
            y += size * 1.02
    big_l = _layer(bigl)
    hook_l = Image.alpha_composite(kick_l, big_l)
    body_top = by0 + len(blines) * size * 1.02 + 10
    fs = 58
    while fs > 34:
        tf = C._font(C.BOLD, fs)
        blocks = [C._wrap(d0, part, tf, W - 2 * SIDE - 20) for part in beats(body)[0]]
        if sum(len(b) * fs * 1.3 + fs * .55 for b in blocks) <= small_y - 40 - body_top:
            break
        fs -= 2

    times, body_ls, y0 = beats(body)[1], [], body_top
    for b in blocks:
        def one(im, b=b, y=y0):
            d = ImageDraw.Draw(im)
            for ln in b:
                d.text((W / 2 + 2, y + 3), ln, font=tf, fill=(0, 0, 0), anchor="ma")
                d.text((W / 2, y), ln, font=tf, fill=C.CREAM, anchor="ma")
                y += fs * 1.3
        body_ls.append(_layer(one))
        y0 += len(b) * fs * 1.3 + fs * .55

    def footl(im):
        ImageDraw.Draw(im).text((W / 2, SAFE_BOTTOM + 25), "Free metal radio  ·  heavymusix.com", font=C._font(C.BOLD, 38), fill=(214, 204, 192), anchor="mm")
    foot_l = _layer(footl)
    if y0 > small_y - 20:
        print(f"WARNING: the words run {int(y0 - small_y + 20)} px too low: shorten the text ({kicker}: {big})")

    def endl(im):
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([60, 470, W - 60, 1170], radius=40, fill=(0, 0, 0, 175))
        d.text((W / 2, 560), "ALL YOUR METAL. ONE PLACE.", font=C._font(C.BOLD, 54), fill=C.CREAM, anchor="mm")
        d.text((W / 2, 640), "Free 24/7 radio  ·  News  ·  Shows worldwide", font=C._font(C.BOLD, 38), fill=(214, 204, 192), anchor="mm")
        C._glow_text(im, (W / 2, 800), "HEAVYMUSIX.COM", C._font(C.METAL, 120), (255, 255, 255), C.RED, blur=16)
        d = ImageDraw.Draw(im)
        d.text((W / 2, 950), "Where every Band and MetalHead belongs.", font=C._font(C.BOLD, 34), fill=(214, 204, 192), anchor="mm")
        # A video can't hold a button: "Press play" here made viewers tap the video, which only pauses it (owner, Dec 23, 2026).
        d.text((W / 2, 1050), "Tap our name to listen free", font=C._font(C.METAL, 64), fill=C.RED, anchor="mm")
        if credit:   # Instagram Stories have no caption, and the music license needs the credit shown (Dec 26, 2026)
            d.text((W / 2, 1130), credit, font=C._font(C.BOLD, 26), fill=(214, 204, 192), anchor="mm")
    end_l = _layer(endl)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if music and os.path.exists(music):
        cmd += ["-ss", str(start), "-i", music, "-filter_complex", f"[1:a]atrim=0:{SECS},afade=t=in:d=0.05,afade=t=out:st={SECS - 1.2}:d=1.2[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-t", str(SECS), "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a"]
    cmd += ["-t", str(SECS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(FPS * SECS):
        t = i / FPS
        fr = bg.copy()
        fr.alpha_composite(_beams(t))
        fr.alpha_composite(front)
        g = glow.copy()
        g.putalpha(g.split()[3].point(lambda v, k=0.75 + 0.25 * math.sin(t * 3): int(v * k)))
        if t >= END - 0.15:   # the big logo belongs to the end card
            fr.alpha_composite(g)
            fr.alpha_composite(logo, (lx, ly))
        if t < END:
            hook = hook_l
            if t < 0.35:   # lands with a small punch, but is readable from frame one
                z = 1 + 0.07 * (1 - _ease(t / 0.35))
                big_im = hook_l.resize((int(W * z), int(H * z)), Image.BILINEAR)
                x0, y0c = (big_im.width - W) // 2, int((big_im.height - H) * 0.25)
                hook = big_im.crop((x0, y0c, x0 + W, y0c + H))
            fr.alpha_composite(hook)
            # (the small logo under the words is gone: it sat under the platforms' captions; the end card carries the big logo)
            for bl, at in zip(body_ls, times):
                k = _ease((t - at) / 0.35)
                if k > 0:
                    b = bl
                    if k < 1:
                        b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                        b.alpha_composite(bl, (0, int(50 * (1 - k))))
                        b.putalpha(b.split()[3].point(lambda v, k=k: int(v * k)))
                    fr.alpha_composite(b)
            fr.alpha_composite(foot_l)
        if t >= END - 0.3:
            k = _ease((t - END + 0.3) / 0.3)
            e = end_l.copy()
            if k < 1:
                e.putalpha(e.split()[3].point(lambda v, k=k: int(v * k)))
            fr.alpha_composite(e)
        out_fr = fr.convert("RGB")
        p.stdin.write(out_fr.tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed")
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else None, float(a[5]) if len(a) > 5 else 0.0)
