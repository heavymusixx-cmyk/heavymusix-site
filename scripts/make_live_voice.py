"""Heavy's recorded voice over Heavy's OWN concert footage (Jan 2, 2027: "I have my own video clips of Jinjer I filmed", then "We just
adding right? Where I talk"). Takes a finished voice video he already approved and changes only the pictures: his voice, the music under
it, the words and their timing stay as they were.

Rules (CLAUDE.md "Photos in posts and videos"): only footage and photos Heavy took himself; the clip's live sound is never opened; posts
about that band only; no close-ups of fans; he sees the finished clip and says yes before it posts.
Bright stage lights would fool video_check.py into seeing "words" everywhere, so the same words are drawn once on plain black and THAT
version is checked; only when it passes is the finished file's fingerprint written to social/live_ok.json, which video_check.py reads.

    python3 scripts/make_live_voice.py PLAN.json OUT.mp4
PLAN: {"from": approved voice mp4, "kicker", "hook", "sub": [second, [lines]], "filmed", "credit", "ask": [line, line], "end", "total",
 "cards": [{"at", "lines": [[second, "words, *red words*"]], "shots": [{"at": second it starts (default: the card's), "clip", "from",
 "x": [[second in shot, centre 0-1], ...]} or {"photo", "crop": [l, t, r, b]}]}]}   (card 0 is the hook)"""
import hashlib, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_reel as R, make_voice as V, read_time, song_line, video_check
C, W, H, FPS = R.C, R.W, R.H, R.FPS
PIC = 1500      # the footage fills the top 1500 px; below it, black, where the apps put their caption
OK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "social", "live_ok.json")


def shade(rows):
    """Darkness by height: [(y, 0-255), ...], straight lines between."""
    a = np.interp(np.arange(H), [y for y, _ in rows], [v for _, v in rows]).astype(np.uint8)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); im.putalpha(Image.fromarray(np.repeat(a[:, None], W, 1))); return im


def pictures(shot, n):
    canvas = Image.new("RGB", (W, H))
    if "photo" in shot:
        im = ImageOps.exif_transpose(Image.open(shot["photo"])).convert("RGB").crop(shot["crop"])
        back = ImageEnhance.Brightness(ImageOps.fit(im, (W, PIC)).filter(ImageFilter.GaussianBlur(50))).enhance(.6)
        for i in range(n):
            w = int(W * (1 + .06 * i / max(1, n - 1))); s = im.resize((w, w * im.height // im.width), Image.BICUBIC)
            fr = canvas.copy(); fr.paste(back, (0, 0)); m = Image.fromarray(np.repeat((np.clip(np.arange(s.height) / 90, 0, 1) * 255).astype(np.uint8)[:, None], w, 1))
            fr.paste(s, ((W - w) // 2, shot.get("y", 200)), m); yield fr
        return
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", shot["clip"]],
                                   capture_output=True, text=True).stdout.strip().split("x")[:2])
    fw = w * PIC // h
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(shot["from"]), "-i", shot["clip"], "-an", "-frames:v", str(n), "-vf",
                          f"fps={FPS},scale={fw}:{PIC}:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.1:saturation=1.12", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    ts, xs = zip(*shot["x"])
    soft = Image.fromarray(np.repeat((np.clip(np.arange(PIC) / 60, 0, 1) * 255).astype(np.uint8)[:, None], W, 1))
    for i in range(n):
        raw = p.stdout.read(fw * PIC * 3)
        if len(raw) == fw * PIC * 3:
            im = Image.frombytes("RGB", (fw, PIC), raw)
        x = int(min(max(np.interp(i / FPS, ts, xs) * fw - W / 2, 0), fw - W))
        fr, cut, down = canvas.copy(), im.crop((x, 0, x + W, PIC)), shot.get("down", 170)   # lowered so our logo never sits on a face
        fr.paste(cut.crop((0, 0, W, 60)).resize((W, down + 120), Image.BICUBIC).filter(ImageFilter.GaussianBlur(25)), (0, 0))
        fr.paste(cut, (0, down), soft); yield fr
    p.stdout.close(); p.wait()


def wrap(d, text, font, width):
    """Even lines: the narrowest box that needs no extra line, so no single word is left alone."""
    best = V.wrap(d, text, font, width)
    while width > 300 and len(V.wrap(d, text, font, width - 12)) == len(best):
        width -= 12; nxt = V.wrap(d, text, font, width)
        if max(d.textlength(" ".join(w for w, _ in l), font=font) for l in nxt) > width: break
        best = nxt
    return best


def draw(d, lines, f, z, y, lead, dim=False):
    for ln in lines:
        x = W / 2 - d.textlength(" ".join(w for w, _ in ln), font=f) / 2
        for w, red in ln:
            d.text((x, y), w, font=f, fill=R.RED if red else (176, 170, 164) if dim else R.INK, anchor="ls", stroke_width=3, stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=f)
        y += z * lead
    return y


def render(p, out, plain):
    cards, END, SECS = p["cards"], p["end"], p["total"]
    font = C._font; logo = Image.open(C.LOGO).convert("RGBA")
    sized = lambda w: logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    hook = shade([(0, 40), (440, 150), (620, 175), (1300, 185), (1480, 225), (1680, 255), (H, 255)]); d = ImageDraw.Draw(hook)
    hook.alpha_composite(sized(300), ((W - 300) // 2, R.SAFE_TOP))
    R._spaced(d, (W / 2, 625), p["kicker"].upper(), font(C.BOLD, 40), R.RED, 5)
    w0 = W - 2 * R.SIDE - 10; z = 120
    while True:
        f = font(R.ROCKER, z); L = V.wrap(d, p["hook"], f, w0)
        if len(L) * z * 1.05 <= 470 and max(d.textlength(" ".join(w for w, _ in l), font=f) for l in L) <= w0: break
        z -= 4
    draw(d, L, f, z, 905 - len(L) * z * 1.05 / 2 + z * .8, 1.05)
    sub, d = V.layer()
    for j, ln in enumerate(p["sub"][1]): d.text((W / 2, 1200 + j * 58), ln, font=font(C.BOLD, 46), fill=R.INK, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    fr = shade([(0, 60), (270, 120), (480, 60), (640, 0), (780, 0), (915, 185), (1300, 215), (1500, 225), (1680, 255), (H, 255)]); d = ImageDraw.Draw(fr)
    fr.alpha_composite(sized(400), ((W - 400) // 2, R.WIDE_TOP))
    d.text((W / 2, 1474), p["filmed"], font=font(C.BOLD, 32), fill=R.INK, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    song_line.draw(d, W / 2, 1426, p["credit"], lambda q: font(C.BOLD, q), R.INK, size=36, width=W - 2 * R.WIDE_SIDE)
    text = []
    for c in cards[1:]:                       # all of his lines of one thought stay up, under the band, the one he is saying is bright
        z = 84
        while True:
            f = font(C.BOLD, z); _, d = V.layer(); gap = z * .32
            blocks = [wrap(d, t, f, W - 2 * R.WIDE_SIDE - 14) for _, t in c["lines"]]
            tall = sum(len(b) * z * 1.14 for b in blocks) + gap * (len(blocks) - 1)
            if tall <= 370 and max(d.textlength(" ".join(w for w, _ in l), font=f) for b in blocks for l in b) <= W - 2 * R.WIDE_SIDE - 14: break
            z -= 2
        y, rows = 1280 - tall + z * .85, []
        for (at, _), b in zip(c["lines"], blocks):
            a, da = V.layer(); g, dg = V.layer(); draw(da, b, f, z, y, 1.14); y2 = draw(dg, b, f, z, y, 1.14, True); rows.append((at, a, g)); y = y2 + gap
        text.append(rows)
    ends = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SECS - 1), "-i", p["from"], "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    end = Image.frombytes("RGB", (W, H), ends)                             # his approved last slide, as it was
    wav = os.path.join(tempfile.mkdtemp(), "a.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p["from"], "-vn", wav], check=True)
    n = int(round(SECS * FPS)); bars = V.levels(wav, n); ats = [c["at"] for c in cards]
    comment = video_check._comment(p["from"])
    q = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", p["from"], "-map", "0:v", "-map", "1:a",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", str(SECS), "-metadata", "comment=" + comment, "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    shots = sorted(({**s, "at": s.get("at", c["at"])} for c in cards for s in c["shots"]), key=lambda s: s["at"])
    cuts = [int(round(s["at"] * FPS)) for s in shots] + [n]
    def reel():
        for s, a, b in zip(shots, cuts, cuts[1:]):
            yield from ((Image.new("RGB", (W, H)) for _ in range(b - a)) if plain else pictures(s, b - a))
    fade = lambda im, k: im if k >= 1 else (lambda e: (e.putalpha(e.split()[3].point(lambda v: int(v * max(0, k)))), e)[1])(im.copy())
    for i, pic in enumerate(reel()):
        t = i / FPS; ci = max(j for j, a in enumerate(ats) if t >= a); im = pic.convert("RGBA")
        if t < END:
            if ci == 0:
                im.alpha_composite(hook)
                if t >= p["sub"][0] - .08: im.alpha_composite(fade(sub, (t - p["sub"][0] + .08) / .14))
            else:
                im.alpha_composite(fr); ls = text[ci - 1]; cur = max([j for j, r in enumerate(ls) if t >= r[0] - .08] or [0])
                for j, (at, a, g) in enumerate(ls):
                    if t >= at - .08: im.alpha_composite(fade(a if j == cur else g, (t - at + .08) / .14))
                d = ImageDraw.Draw(im)
                for j, v in enumerate(bars[i]):
                    hh = 3 + v * 30; x = W / 2 - 14 * 15 + j * 30 + 9; d.rectangle([x, 1350 - hh, x + 12, 1350 + hh], fill=R.RED)
        im = im.convert("RGB")
        if t >= END - .2: im = Image.blend(im, end, min(1, (t - END + .2) / .25))
        q.stdin.write(im.tobytes())
    q.stdin.close()
    if q.wait(): raise SystemExit("ffmpeg failed")


def make(plan, out):
    p = json.load(open(plan, encoding="utf-8"))
    words = os.path.join(tempfile.mkdtemp(), "words.mp4")
    render(p, words, True); bad = video_check.problems(words)
    if not bad:
        render(p, out, False)
        ok = json.load(open(OK, encoding="utf-8")) if os.path.exists(OK) else {"_about": "Videos over Heavy's own concert footage whose words passed video_check.py on plain black (scripts/make_live_voice.py). Fingerprint of the finished file -> what it is. Never add one by hand."}
        ok[hashlib.sha256(open(out, "rb").read()).hexdigest()] = os.path.basename(out)
        open(OK, "w", encoding="utf-8").write(json.dumps(ok, ensure_ascii=False, indent=1) + "\n")
        bad = video_check.problems(out)
    print("\n".join("PROBLEM: " + b for b in bad) or "Video check: OK")
    return bad


if __name__ == "__main__":
    sys.exit(1 if make(sys.argv[1], sys.argv[2]) else 0)
