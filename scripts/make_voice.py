"""Story video led by Heavy's own recorded voice (Heavy, Jan 1, 2027: "we should [have music], but my voice should be over it", "putting the
text too so they can read it as I'm talking"). His words appear line by line as he says them, over our dark stock crowd photos, with an
approved real-music track kept low under the voice. Same safe boxes, logo, song credit, timing tag and final check as make_reel.py.
Never used with a cloned or AI voice, and nothing it makes is posted before Heavy has seen it and said yes.

    python3 scripts/make_voice.py PLAN.json OUT.mp4
PLAN: {"voice": wav, "kicker": str, "hook": str, "music": mp3, "music_start": s, "credit": str, "end": s, "total": s, "ask": [line, line],
       "cards": [{"at": s, "photo": jpg, "big": bool, "lines": [[start second, "words, *red words*"], ...]}, ...]}   (card 0 is the hook)"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_reel as R, read_time, song_line, video_check
C, W, H, FPS = R.C, R.W, R.H, R.FPS
DIM = (150, 144, 138)
plain = lambda s: s.replace("*", "")


def spans(text):
    out, red = [], False
    for part in re.split(r"(\*)", text):
        if part == "*": red = not red
        else: out += [(w, red) for w in part.split()]
    return out


def wrap(d, text, font, width):
    lines, cur = [], []
    for w in spans(text):
        if cur and d.textlength(" ".join(x[0] for x in cur + [w]), font=font) > width:
            lines.append(cur); cur = []
        cur.append(w)
    return lines + [cur]


def draw_lines(d, lines, font, size, y, lead, dim=False):
    for ln in lines:
        x = W / 2 - d.textlength(" ".join(w for w, _ in ln), font=font) / 2
        for w, red in ln:
            col = R.RED if red else DIM if dim else R.INK
            d.text((x + 3, y + 4), w, font=font, fill=(0, 0, 0), anchor="ls")
            d.text((x, y), w, font=font, fill=col, anchor="ls")
            x += d.textlength(w + " ", font=font)
        y += size * lead
    return y


def layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def levels(wav, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-f", "s16le", "-ac", "1", "-ar", "15360", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16) / 32768
    bands = np.zeros((n, 14))
    for i in range(n):
        s = a[i * 512:i * 512 + 1024]
        if len(s) < 1024: break
        f = np.abs(np.fft.rfft(s * np.hanning(1024)))
        edges = np.geomspace(6, 260, 15).astype(int)
        bands[i] = [f[x:max(y, x + 1)].mean() for x, y in zip(edges, edges[1:])]
    b = np.sqrt(bands / (np.percentile(bands, 98, axis=0) + 1e-6)).clip(0, 1)
    for i in range(1, n): b[i] = np.maximum(b[i], b[i - 1] * .8)
    return b


def make(plan, out):
    p = json.load(open(plan)); cards, END, SECS = p["cards"], p["end"], p["total"]
    font = lambda path, z: C._font(path, z)
    logo = Image.open(C.LOGO).convert("RGBA")
    sized = lambda w: logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    photos = []
    for c in cards:
        ph = Image.open(c["photo"]).convert("RGB"); k = max(W / ph.width, H / ph.height) * 1.1
        ph = ph.resize((int(ph.width * k) + 1, int(ph.height * k) + 1), Image.LANCZOS)
        x, y = (ph.width - int(W * 1.1)) // 2, (ph.height - int(H * 1.1)) // 2
        ph = ImageEnhance.Brightness(ph.crop((x, y, x + int(W * 1.1), y + int(H * 1.1)))).enhance(.36)
        photos.append(ph)
    shade = R._bg_black()
    # hook: small middle box, readable from the first frame
    hook, d = layer(); hook.alpha_composite(sized(300), ((W - 300) // 2, R.SAFE_TOP))
    R._spaced(d, (W / 2, 625), p["kicker"].upper(), font(C.BOLD, 40), R.RED, 5)
    w0 = W - 2 * R.SIDE - 6; z = 120
    while True:
        f = font(R.ROCKER, z); L = wrap(d, p["hook"], f, w0)
        if len(L) * z * 1.05 <= 520 and max(d.textlength(" ".join(w for w, _ in l), font=f) for l in L) <= w0: break
        z -= 4
    draw_lines(d, L, f, z, (905 if p.get("sub") else 945) - len(L) * z * 1.05 / 2 + z * .8, 1.05)
    R._spaced(d, (W / 2, R.SAFE_BOTTOM - 20), "HEAVYMUSIX.COM", font(C.BOLD, 30), R.GREY, 7)
    sub_at, sub_lines = p.get("sub") or (1e9, [])   # what he says while the hook is still up
    sub, d = layer()
    for j, ln in enumerate(sub_lines): d.text((W / 2, 1178 + j * 56), ln, font=font(C.BOLD, 46), fill=R.INK, anchor="mm")
    # frame for every later card
    fr, d = layer(); fr.alpha_composite(sized(440), ((W - 440) // 2, R.WIDE_TOP))
    R._spaced(d, (W / 2, 1420), "HEAVYMUSIX.COM", font(C.BOLD, 38), R.GREY, 8)
    song_line.draw(d, W / 2, 1472, p["credit"], lambda q: font(C.BOLD, q), R.INK, size=40, width=W - 2 * R.WIDE_SIDE)
    # text layers: one per spoken line, bright while it is said, then grey
    text = []
    for c in cards[1:]:
        path = R.ROCKER if c.get("big") else C.BOLD; lead = 1.08 if c.get("big") else 1.2
        z = 150 if c.get("big") else 92
        while True:
            f = font(path, z); _, d = layer(); gap = z * .5
            blocks = [wrap(d, t, f, W - 2 * R.WIDE_SIDE - 10) for _, t in c["lines"]]
            tall = sum(len(b) * z * lead for b in blocks) + gap * (len(blocks) - 1)
            if tall <= 700 and max(d.textlength(" ".join(w for w, _ in l), font=f) for b in blocks for l in b) <= W - 2 * R.WIDE_SIDE - 10: break
            z -= 2
        y, rows = 850 - tall / 2 + z * .8, []
        for (at, _), b in zip(c["lines"], blocks):
            a, da = layer(); g, dg = layer(); draw_lines(da, b, f, z, y, lead); y2 = draw_lines(dg, b, f, z, y, lead, True)
            rows.append((at, a, g)); y = y2 + gap
        text.append(rows)
    end, d = layer(); end.alpha_composite(Image.new("RGBA", (W, H), (6, 5, 6, 225))); end.alpha_composite(sized(640), ((W - 640) // 2, R.WIDE_TOP + 20))
    R._spaced(d, (W / 2, 535), "WHERE EVERY BAND AND", font(C.BOLD, 36), R.INK, 3); R._spaced(d, (W / 2, 583), "METALHEAD BELONGS.\u2122", font(C.BOLD, 36), R.INK, 3)
    for t, y in zip(p["ask"], (745, 860)): d.text((W / 2, y), t, font=font(R.ROCKER, 104), fill=R.INK, anchor="mm")
    d.text((W / 2, 1010), "FOLLOW", font=font(C.BOLD, 92), fill=R.RED, anchor="mm"); d.text((W / 2, 1110), "HEAVYMUSIX", font=font(C.BOLD, 100), fill=R.RED, anchor="mm")
    d.text((W / 2, 1225), "heavymusix.com", font=font(C.BOLD, 72), fill=R.INK, anchor="mm")
    song_line.draw(d, W / 2, 1360, p["credit"], lambda q: font(C.BOLD, q), R.INK, size=42, width=W - 2 * R.WIDE_SIDE)
    d.text((W / 2, 1415), "Music license: CC BY 4.0", font=font(C.BOLD, 30), fill=R.GREY, anchor="mm")

    n = int(round(SECS * FPS)); bars = levels(p["voice"], n); ats = [c["at"] for c in cards]
    rows = [["headline", plain(p["hook"]), 0, ats[1]]] + ([["line", " ".join(sub_lines), sub_at, ats[1]]] if sub_lines else []) + [["fact", plain(" ".join(t for _, t in c["lines"])), c["at"], b] for c, b in zip(cards[1:], ats[2:] + [END])] + [["last slide", read_time.END_WORDS, END, SECS]]
    mix = (f"[1:a]aresample=48000,apad=whole_dur={SECS},asplit[v][k];[2:a]atrim=0:{SECS},asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-13.5:TP=-1.5:LRA=7,equalizer=f=2200:t=o:w=1.8:g=-4,aresample=48000,afade=t=in:d=0.08,"
           f"afade=t=out:st={SECS - 1.3}:d=1.3[m];[m][k]sidechaincompress=threshold=0.05:ratio=2:attack=15:release=350[u];[v][u]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=disabled[a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", p["voice"], "-ss", str(p["music_start"]), "-i", p["music"],
           "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-t", str(SECS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-metadata", "comment=HMXTIME:" + json.dumps(rows), "-movflags", "+faststart", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    fade = lambda im, k: im if k >= 1 else (lambda e: (e.putalpha(e.split()[3].point(lambda v: int(v * k))), e)[1])(im.copy())

    def back(ci, t):
        k = 1.1 - .07 * min(1, max(0, (t - ats[ci]) / 8)); w, h = int(W * k), int(H * k); ph = photos[ci]; x, y = (ph.width - w) // 2, (ph.height - h) // 2
        return ph.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
    for i in range(n):
        t = i / FPS; ci = max(j for j, a in enumerate(ats) if t >= a); b = back(ci, t); q = (t - ats[ci]) / .25
        if ci and q < 1: b = Image.blend(back(ci - 1, t), b, q)
        im = Image.blend(b.convert("RGBA"), shade, .35)
        if t < END:
            if ci == 0:
                im.alpha_composite(hook)
                if t >= sub_at - .08: im.alpha_composite(fade(sub, (t - sub_at + .08) / .14))
            else:
                im.alpha_composite(fade(fr, min(1, q)))
                ls = text[ci - 1]; cur = max([j for j, r in enumerate(ls) if t >= r[0] - .08] or [0])
                for j, (at, a, g) in enumerate(ls):
                    if t >= at - .08: im.alpha_composite(fade(a if j == cur else g, (t - at + .08) / .14))
                d = ImageDraw.Draw(im)
                for j, v in enumerate(bars[i]):
                    hh = 4 + v * 44; x = W / 2 - 14 * 15 + j * 30 + 9; d.rectangle([x, 1330 - hh, x + 12, 1330 + hh], fill=R.RED)
        if t >= END - .2: im.alpha_composite(fade(end, (t - END + .2) / .25))
        pr.stdin.write(im.convert("RGB").tobytes())
    pr.stdin.close()
    if pr.wait(): raise SystemExit("ffmpeg failed")
    bad = video_check.problems(out)
    print("\n".join("PROBLEM: " + b for b in bad) or "Video check: OK")
    return bad


if __name__ == "__main__":
    sys.exit(1 if make(sys.argv[1], sys.argv[2]) else 0)
