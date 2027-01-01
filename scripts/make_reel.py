"""Animated vertical clip (Reels / Shorts / TikTok / Threads) in the new HeavyMusix post look (owner, Dec 19, 2026:
"add the logo with the hand ... a better post that is exciting"; "We can work different vids").

1080x1920, 30 fps, as long as its words need (scripts/read_time.py; 12 seconds fixed until Jan 1, 2027). Since Dec 27, 2026: quiet and black like the site (Style C). The hook fills the screen
for the first second in New Rocker (its last sentence in red), then settles at the top while the checked facts arrive
one at a time, every word inside the platforms' safe zone, then an end card:
"ALL YOUR METAL. ONE PLACE." + HEAVYMUSIX.COM. Music: an approved track from assets/music (human-made, CC BY, not in
Content ID; see social/free_music.json) or silent when none is on hand. Credit goes in the caption.

    python3 scripts/make_reel.py OUT.mp4 KICKER BIG "BODY" [MUSIC.mp3 [START_SECONDS]]
"""
import math, os, re, subprocess, sys
from PIL import ImageEnhance, Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig_card as C
import song_line, read_time

W, H, FPS = 1080, 1920, 30
# Story beats (Dec 26, 2026; Heavy: "you are not learning adjusting"). Our Shorts were watched 10-11 of 12 seconds on average:
# people left when the 3.4-second end card about us came up, and the picture stood still for 8 seconds before it. Now the
# hook is alone first, the facts arrive one sentence at a time (something new every 2-3 seconds), the site's name stays
# small on screen the whole time. Jan 1, 2027 (Heavy: "too fast based on the content"): each part stays up as long as its words need.
# Dec 30, 2026 (Heavy, on the Blue Oyster Cult reel: "Our posts need to be flawless"): Instagram's phone preview zooms into the
# middle of a Reel (about x 237-842, y 421-1494), which cut our logo off the top and letters off both sides. Every word and the logo
# now sit inside x 285-795, y 460-1365, which also keeps clear of the apps' own name, buttons and caption. scripts/video_check.py
# refuses any clip with words outside it.
SAFE_TOP = 460
SAFE_BOTTOM = 1305   # words stay above this line (platform buttons and captions cover the rest)
SIDE = 285           # and this far from each edge
# Dec 31, 2026 (Heavy, on the Blue Medusa reel: "Seems small"): the zoomed preview is made from the opening of the clip, so only the
# first second (the hook) has to stay in that small middle box. From then on the words use the screen people really watch: x 160-920,
# y 300-1495, clear of the apps' name (top), buttons (x 924 and up on his phone) and caption. video_check.py knows both boxes.
WIDE_TOP, WIDE_BOTTOM, WIDE_SIDE = 300, 1430, 160


def beats(body, big=""):
    """The body in up to 3 parts and the second each one arrives, split at sentence ends (never after No., St., vs. and the like)."""
    parts = [p for p in re.split(r"(?<=[.!?])(?<!\bNo\.)(?<!\bSt\.)(?<!\bvs\.)(?<!\bMr\.)(?<!\bDr\.)(?<!\bJr\.)(?<!\bInc\.)(?<!\bft\.)\s+", body.strip()) if p]
    while len(parts) > 3:
        i = min(range(len(parts) - 1), key=lambda k: len(parts[k]) + len(parts[k + 1]))
        parts[i:i + 2] = [parts[i] + " " + parts[i + 1]]
    return parts, read_time.plan(big, parts)[0]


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


ROCKER = os.path.join(C.ROOT, "assets", "fonts", "NewRocker-Regular.ttf")   # the site's title font (Style C)
INK, RED, GREY = (241, 232, 220), (226, 52, 44), (150, 144, 138)


def _spaced(d, xy, text, font, fill, track):
    """Letter-spaced capitals, centered on xy (Style C: everything small is spaced caps)."""
    w = sum(d.textlength(ch, font=font) for ch in text) + track * (len(text) - 1)
    x, y = xy[0] - w / 2, xy[1]
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor="lm")
        x += d.textlength(ch, font=font) + track


def _wrap_keep(d, text, font, width):
    """Like ig_card._wrap, but a no-break space keeps "No. 1" together."""
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip(" ")
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def _widest(d, lines, font):
    """Width of the longest line. One long word ("MetalHeads.") cannot wrap, so the headline has to shrink until it fits
    (Dec 31, 2026: the New Year video was refused for this)."""
    return max((d.textlength(ln, font=font) for ln in lines), default=0)


def _bg_black():
    """Quiet and black, like the site: near-black with one soft red glow behind the headline and a dark edge."""
    bg = Image.new("RGBA", (W, H), (9, 8, 9, 255))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([-200, 360, W + 200, 1120], fill=70)
    bg.paste(Image.new("RGBA", (W, H), (120, 14, 16, 255)), (0, 0), glow.filter(ImageFilter.GaussianBlur(160)))
    edge = Image.new("L", (W, H), 0)
    ImageDraw.Draw(edge).rectangle([0, 0, W, H], outline=255, width=140)
    bg.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0), edge.filter(ImageFilter.GaussianBlur(120)))
    return bg


def make(out, kicker, big, body, music=None, start=0.0, credit="", series="", check_only=False):
    """The look since Dec 27, 2026 (Heavy: "none look good", then "Just do what is best"): quiet and black like the site,
    one big headline in the site's title font with its last sentence in red, the band in spaced red capitals, small facts
    that arrive one at a time, every word inside the safe zone, and a short end card. Replaces the red stage-light look."""
    bg = _bg_black()
    # Photo behind the words (Heavy, Dec 31, 2026: "Yes", to a sample with a crowd photo). OFF unless HMX_BG_PHOTO points at a
    # picture we have the right to use: free stock of crowds, stages and gear (no band in it), or a label's press photo used
    # in coverage of that band, credited. Darkened hard so every word stays readable; the end card stays plain black.
    photo = os.environ.get("HMX_BG_PHOTO", "")
    if photo and os.path.exists(photo):
        ph = Image.open(photo).convert("RGB")
        k = max(W / ph.width, H / ph.height)
        ph = ph.resize((int(ph.width * k) + 1, int(ph.height * k) + 1), Image.LANCZOS)
        ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
        ph = ImageEnhance.Brightness(ph).enhance(0.32).convert("RGBA")
        bg = Image.blend(ph, bg, 0.35)
    d0 = ImageDraw.Draw(Image.new("RGB", (W, H)))
    logo = Image.open(C.LOGO).convert("RGBA")
    small = lambda sw: logo.resize((sw, int(logo.height * sw / logo.width)), Image.LANCZOS)
    lw = 700
    endlogo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)

    # headline: the last sentence of a two-part line goes red ("... in the US." / "This did.")
    parts = [x for x in re.split(r"(?<=[.!?])(?<!\bNo\.)\s+", big.strip()) if x]
    red_from = len(" ".join(parts[:-1])) if len(parts) > 1 else len(big) + 1
    big = re.sub(r"\b(No\.|St\.|Vol\.) ", lambda m: m.group(1) + "\u00a0", big)   # never "No." alone at a line end
    ky = WIDE_TOP + 225
    room = WIDE_BOTTOM - 80 - (ky + 90)   # headline + rule + facts must all fit above the footer

    def body_fit(top, fs):
        tf = C._font(C.BOLD, fs)
        blocks = [_wrap_keep(d0, re.sub(r"\b(No\.|St\.|Vol\.) ", lambda m: m.group(1) + "\u00a0", part), tf, W - 2 * WIDE_SIDE - 20) for part in beats(body)[0]]
        return tf, blocks, sum(len(b) * fs * 1.32 + fs * .6 for b in blocks)

    size = 150
    while size > 50:
        bf = C._font(ROCKER, size)
        blines = _wrap_keep(d0, big, bf, W - 2 * WIDE_SIDE)
        head_h = len(blines) * size * 1.05 + 90
        if len(blines) <= 4 and _widest(d0, blines, bf) <= W - 2 * WIDE_SIDE and head_h + body_fit(0, 50)[2] <= room:
            break
        size -= 6
    by0 = ky + 105 + size * 0.55

    def headl(im, font, fsize, lines, y, ky=ky, side=WIDE_SIDE, kmax=60):
        d = ImageDraw.Draw(im)
        kz = next((z for z in range(kmax, 20, -2) if sum(d.textlength(ch, font=C._font(C.BOLD, z)) for ch in kicker.upper()) + 6 * len(kicker) <= W - 2 * side), 20)
        _spaced(d, (W / 2, ky), kicker.upper(), C._font(C.BOLD, kz), RED, 6)   # always inside the safe area (Dec 30, 2026)
        d.rectangle([W / 2 - 50, ky + 40, W / 2 + 50, ky + 44], fill=RED)
        pos = 0
        for ln in lines:
            # colour word by word, so the red part starts where the last sentence starts
            words, x0 = ln.split(" "), W / 2 - d.textlength(ln, font=font) / 2
            for wd in words:
                col = RED if pos >= red_from else INK
                d.text((x0 + 3, y + 4), wd, font=font, fill=(0, 0, 0), anchor="ls")
                d.text((x0, y), wd, font=font, fill=col, anchor="ls")
                x0 += d.textlength(wd + " ", font=font)
                pos += len(wd) + 1
            y += fsize * 1.05
        return y
    # Second 0-1: the hook alone and BIG (what stops the scroll). Then it settles smaller at the top to make room for the facts.
    hky = 625   # the hook keeps the small middle box (see SAFE_TOP)
    hsize = 150
    # Posts auditor, Dec 31, 2026: the Kreator Short was refused because "drummer" filled the whole 510 px box and the 5% punch
    # zoom of the first 0.35 s (plus the 3 px shadow) pushed it 8 px past x 805. The hook now wraps inside 510 / 1.05 - 6 px.
    hook_w = int((W - 2 * SIDE) / 1.05) - 6
    while hsize > 50:
        hf = C._font(ROCKER, hsize)
        hlines = _wrap_keep(d0, big, hf, hook_w)
        if len(hlines) <= 4 and _widest(d0, hlines, hf) <= hook_w and len(hlines) * hsize * 1.05 <= SAFE_BOTTOM - 120 - (hky + 90):
            break
        hsize -= 6
    hf = C._font(ROCKER, hsize)
    hlines = _wrap_keep(d0, big, hf, hook_w)
    mid = (hky + 90 + SAFE_BOTTOM - 120) / 2
    hook_big = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    headl(hook_big, hf, hsize, hlines, mid - len(hlines) * hsize * 1.05 / 2 + hsize * 0.8, hky, SIDE, 46)
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    head_bottom = headl(tmp, bf, size, blines, by0)
    hook_l = tmp
    rule_y = head_bottom - size * 0.55 + 40
    # the rule belongs to the small headline: drawn on the frame it cut through the big hook in the first second
    # ("Trivium." looked crossed out; growth check, Dec 27, 2026)
    ImageDraw.Draw(hook_l).rectangle([W / 2 - 160, rule_y, W / 2 + 160, rule_y + 2], fill=(70, 66, 64))

    body_top = rule_y + 50
    fs = 64
    while fs > 32:
        tf, blocks, need = body_fit(body_top, fs)
        if need <= WIDE_BOTTOM - 80 - body_top:
            break
        fs -= 2
    times, END, SECS = read_time.plan(big, beats(body)[0])   # the words set the length
    body_ls, y0 = [], body_top
    for b in blocks:
        def one(im, b=b, y=y0):
            d = ImageDraw.Draw(im)
            for ln in b:
                d.text((W / 2, y), ln, font=tf, fill=(206, 198, 188), anchor="ma")
                y += fs * 1.32
        body_ls.append(_layer(one))
        y0 += len(b) * fs * 1.32 + fs * .6
    if int(y0) > WIDE_BOTTOM - 70:   # Dec 30, 2026: words over the site name are a flaw; the clip is refused, never posted
        raise SystemExit(f"Not made: the words run {int(y0 - WIDE_BOTTOM + 70)} px too low: shorten the text ({kicker}: {big})")
    if check_only:   # layout only, nothing drawn (social_plan.py and the health check use it to catch a too-long post days ahead)
        return True

    def frame_l(im, top, bottom, side, sw, k):   # k = size of the small lines, 1 in the hook's box
        d = ImageDraw.Draw(im)
        im.alpha_composite(small(sw), ((W - sw) // 2, top))
        if series:   # "METAL TRUTH #12" (Dec 30, 2026; Heavy: "It's your job to learn and adjust"): a named series gives a reason
            _spaced(d, (W / 2, top + int(105 * k)), series.upper(), C._font(C.BOLD, int(26 * k)), GREY, 5)   # to come back; check Jan 13 (growth_log.json)
        _spaced(d, (W / 2, bottom - 20), "HEAVYMUSIX.COM", C._font(C.BOLD, int(30 * k)), GREY, 7)
        song_line.draw(d, W / 2, bottom + 45, credit, lambda z: C._font(C.BOLD, z), INK, size=int(34 * k), width=W - 2 * side)   # what is playing, the whole time
    frame_hook = _layer(lambda im: frame_l(im, SAFE_TOP, SAFE_BOTTOM, SIDE, 300, 1))
    frame_ly = _layer(lambda im: frame_l(im, WIDE_TOP, WIDE_BOTTOM, WIDE_SIDE, 440, 1.3))

    def endl(im):
        im.alpha_composite(Image.new("RGBA", (W, H), (6, 5, 6, 235)))
        el = endlogo
        im.alpha_composite(el, ((W - lw) // 2, WIDE_TOP + 30))
        d = ImageDraw.Draw(im)
        # The slogan on the last slide (Heavy, Dec 30, 2026: "last slide shows logo .com slogan"): the one brand line, under the logo.
        _spaced(d, (W / 2, 560), "WHERE EVERY BAND AND", C._font(C.BOLD, 36), INK, 3)
        _spaced(d, (W / 2, 608), "METALHEAD BELONGS.\u2122", C._font(C.BOLD, 36), INK, 3)
        # Nothing in a video can be a button. Heavy tapped the name in the picture twice and it only paused (Dec 23 and 29, 2026), so the
        # card points at the real one: YouTube Shorts, Instagram and Facebook Reels and TikTok all show our name at the bottom left.
        # A specific reason beats "want more?" (Dec 30, 2026, Heavy: "turn views to audience subscribers"): Shorts were watched
        # 75-96% but brought about 0.8 subscribers per 1,000 views; guides on Shorts conversion say a CTA naming what comes
        # next converts better than a generic one. Check Jan 13 in social/growth_log.json. Undo: put back "WANT MORE?" at 740.
        fit = lambda t, z: next(C._font(C.BOLD, q) for q in range(z, 18, -2) if d.textlength(t, font=C._font(C.BOLD, q)) <= W - 2 * WIDE_SIDE - 10)
        d.text((W / 2, 735), "A TRUE METAL STORY", font=fit("A TRUE METAL STORY", 62), fill=INK, anchor="mm")
        d.text((W / 2, 805), "EVERY DAY", font=fit("A TRUE METAL STORY", 62), fill=INK, anchor="mm")
        # Heavy, Dec 30, 2026: "On videos with arrows, no link or logo nothing". The same file goes to Threads, Bluesky, Discord,
        # Instagram Stories and the feed, where nothing of ours sits in the bottom left, so the arrow pointed at an empty corner.
        # No arrow and no "tap our name" any more: an ending that reads the same on every app. Undo: git revert.
        d.text((W / 2, 945), "FOLLOW", font=fit("HEAVYMUSIX", 112), fill=RED, anchor="mm")
        d.text((W / 2, 1060), "HEAVYMUSIX", font=fit("HEAVYMUSIX", 112), fill=RED, anchor="mm")
        d.text((W / 2, 1190), "heavymusix.com", font=fit("heavymusix.com", 72), fill=INK, anchor="mm")
        if credit:   # Instagram Stories have no caption, and the music license needs the credit shown (Dec 26, 2026)
            song_line.draw(d, W / 2, 1330, credit, lambda z: C._font(C.BOLD, z), INK, size=42, width=W - 2 * WIDE_SIDE)
            lic = re.search(r"CC BY[\w .-]*$", credit)
            if lic:
                d.text((W / 2, 1385), "Music license: " + lic.group(0), font=C._font(C.BOLD, 30), fill=GREY, anchor="mm")
    end_l = _layer(endl)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if music and os.path.exists(music):
        cmd += ["-ss", str(start), "-i", music, "-filter_complex", f"[1:a]atrim=0:{SECS},apad=whole_dur={SECS},afade=t=in:d=0.05,afade=t=out:st={SECS - 1.2}:d=1.2[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-t", str(SECS), "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a"]
    cmd += ["-t", str(SECS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-metadata", "comment=" + read_time.tag(big, beats(body)[0]), "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(int(FPS * SECS)):
        t = i / FPS
        fr = bg.copy()
        if t < END:
            fr.alpha_composite(frame_hook if t < 1.0 else frame_ly if t >= 1.3 else Image.blend(frame_hook, frame_ly, _ease((t - 1.0) / 0.3)))
            if t < 1.0:
                hook = hook_big
                if t < 0.35:   # lands with a small punch, but is readable from frame one
                    z = 1 + 0.05 * (1 - _ease(t / 0.35))
                    big_im = hook_big.resize((int(W * z), int(H * z)), Image.BILINEAR)
                    x0, y0c = (big_im.width - W) // 2, int((big_im.height - H) * 0.4)
                    hook = big_im.crop((x0, y0c, x0 + W, y0c + H))
            elif t < 1.3:
                k = _ease((t - 1.0) / 0.3)
                hook = Image.blend(hook_big, hook_l, k)
            else:
                hook = hook_l
            fr.alpha_composite(hook)
            for bl, at in zip(body_ls, times):
                k = _ease((t - at) / 0.35)
                if k > 0:
                    b = bl
                    if k < 1:
                        b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                        b.alpha_composite(bl, (0, int(30 * (1 - k))))
                        b.putalpha(b.split()[3].point(lambda v, k=k: int(v * k)))
                    fr.alpha_composite(b)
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
    import video_check   # Dec 29, 2026: a clip with words where the apps put their buttons is never posted
    bad = video_check.problems(out)
    if bad:
        os.remove(out)
        raise RuntimeError("video check failed: " + "; ".join(bad[:3]))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], a[4] if len(a) > 4 else None, float(a[5]) if len(a) > 5 else 0.0, "", os.environ.get("HMX_SERIES", ""))


def fits(kicker, big, body):
    """'' when the post fits the video's safe area, else the reason. Fast: no picture is drawn."""
    try:
        make(None, kicker, big, body, check_only=True)
        return ""
    except SystemExit as e:
        return str(e)
