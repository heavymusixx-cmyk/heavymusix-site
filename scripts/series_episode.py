"""Band Survival Kit video series: builds the next episode from show/series.json.
Narration (owner, Dec 7, 2026: "Clone"): Heavy's own cloned voice on ElevenLabs (Starter plan, Instant Voice
Clone), API key in the ELEVENLABS_API_KEY secret; the robot finds the cloned voice by itself. Fallback: Google Cloud
Text-to-Speech stock voice with the TTS_API_KEY secret. A quiet label on the end card and in the description: 'Host voice: Heavy, with AI' (owner, Dec 7, 2026). Visuals: drawn here with Pillow, joined by ffmpeg.
Output: clips/series/epNN.mp4 (vertical 1080x1920, for Shorts, Reels, TikTok and the weekly emails)
and the episode's "made" date in show/series.json.

Usage:
  python3 scripts/series_episode.py            # next episode not made yet (needs TTS_API_KEY)
  python3 scripts/series_episode.py --n 1      # a given episode
  python3 scripts/series_episode.py --preview  # no voice: silent draft at reading speed, for checking the look
No music yet: the free human-made tracks are web pages, not stored files; a music bed comes once the
approved tracks are saved in the repo with their credit lines. Never AI music."""
import base64, datetime, json, os, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cartoon
import pro_look

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "show", "series.json")
BOLD = os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")
W, H, FPS = 1080, 1920, 30
BONE, RED, HOT, INK, GOLD = (244, 236, 220), (163, 18, 27), (209, 22, 31), (8, 8, 8), (232, 179, 58)
font = lambda s: ImageFont.truetype(BOLD, s)
# Running gag (owner, Dec 20, 2026: "a joke all the time on the lessons", the quick guitar pinch squeal "each time"):
# a real, human-played pinch-harmonic squeal (social/sting/squeal.*, recorded by Heavy or a guitarist friend, never AI,
# never copied from any show) hits when the episode's money-tip beat lands, and an off-screen heckler ("PRODUCER")
# gets one line on screen with the host's comeback. No other show or band is ever named. Lines rotate by episode.
HECKLES = [   # witty for MetalHeads, not dumb (owner, Dec 20, 2026); "anime band", never "cartoon band" (owner's word)
    ("Hey, didn't some anime band already do the guitar squeal thing?", "Never heard of 'em. Back to the money."),
    ("Do we owe royalties on that squeal?", "Only if it signs a 360 deal."),
    ("Was that squeal really necessary?", "It's in the contract. Read yours too."),
    ("Can you turn the squeal down?", "This amp only has one setting."),
    ("That squeal was flat.", "So is your merch table. Fix that first."),
    ("Who keeps letting the guitarist near the button?", "He's been asking for a solo since 1986."),
]


def sting_file():
    d = os.path.join(ROOT, "social", "sting")
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.lower().split(".")[-1] in ("wav", "mp3", "m4a", "ogg"):
                return os.path.join(d, f)
    return None


def money_beat(ep):
    """Which beat is the money tip: 'sting_beat' in the script, else the first beat with a $ or %, else the last."""
    if isinstance(ep.get("sting_beat"), int):
        return ep["sting_beat"]
    for i, b in enumerate(ep["beats"]):
        if "$" in b or "%" in b:
            return i
    return len(ep["beats"]) - 1


END = 8.0  # seconds of end card after the voice (owner, Dec 7, 2026: long enough to read)


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return [l for l in lines + [cur] if l]


def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def eleven(text, out):
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        return False
    h = {"xi-api-key": key, "Accept": "application/json"}
    req = urllib.request.Request("https://api.elevenlabs.io/v1/voices", headers=h)
    voices = json.loads(urllib.request.urlopen(req, timeout=60).read()).get("voices", [])
    mine = [v for v in voices if v.get("category") in ("cloned", "professional")]
    if not mine:
        print("ElevenLabs key found, but no cloned voice yet (Heavy uploads his recording once).")
        return False
    vid = (next((v for v in mine if "heavy" in v.get("name", "").lower()), None) or mine[0])["voice_id"]
    body = json.dumps({"text": text, "model_id": "eleven_multilingual_v2",
                       "voice_settings": {"stability": 0.35, "similarity_boost": 0.8, "style": 0.45, "use_speaker_boost": True}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                                 data=body, headers={"xi-api-key": key, "Content-Type": "application/json",
                                                     "Accept": "audio/mpeg"})
    with urllib.request.urlopen(req, timeout=180) as r:
        open(out, "wb").write(r.read())
    return True


def speak(text, voice, out):
    if eleven(text, out):
        return True
    key = os.environ.get("TTS_API_KEY", "").strip()
    if not key:
        return False
    body = json.dumps({"input": {"text": text},
                       "voice": {"languageCode": voice[:5], "name": voice},
                       "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.0}}).encode()
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize",
                                 data=body, headers={"Content-Type": "application/json", "X-Goog-Api-Key": key})
    with urllib.request.urlopen(req, timeout=120) as r:
        audio = json.loads(r.read())["audioContent"]
    open(out, "wb").write(base64.b64decode(audio))
    return True


def seconds(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=nw=1:nk=1", path], text=True)
    return float(out.strip())


def brand():
    """The site's own logo (Metal Mania "HeavyMusix" + brand line) from images/brand/banner.png."""
    ban = Image.open(os.path.join(ROOT, "images", "brand", "banner.png")).convert("RGB")
    word = ban.crop((235, 115, 1265, 350))          # "HeavyMusix" wordmark
    full = ban.crop((235, 115, 1265, 430))          # wordmark + brand line
    hw = int(word.width * 124 / word.height)
    head = word.resize((hw, 124), Image.LANCZOS)
    line = ban.crop((280, 372, 1225, 425))         # brand line under the logo, like the site header
    lw = 900
    tag = line.resize((lw, int(line.height * lw / line.width)), Image.LANCZOS)
    fw = W - 100
    end = full.resize((fw, int(full.height * fw / full.width)), Image.LANCZOS)
    return head, tag, end


def blend(im, logo, xy):
    """Lay the logo on the frame without its black box: keep the brighter pixel of each."""
    x, y = xy
    box = (x, y, x + logo.width, y + logo.height)
    im.paste(ImageChops.lighter(im.crop(box), logo), box)


STYLE = "pro"


def render(ep, talk, audio, out):
    secs = talk + END
    beats = ep["beats"]
    # beats appear evenly through the talk, after the title has had 3 seconds
    starts = [3.0 + i * max(2.5, (talk - 4.0) / max(1, len(beats))) for i in range(len(beats))]
    bg = Image.new("RGB", (W, H), INK)
    gd = ImageDraw.Draw(bg)
    for y in range(H):
        gd.line([(0, y), (W, y)], fill=(int(8 + 110 * max(0, 1 - y / 900)), 8, 10))
    head, tag, endlogo = brand()
    cartoon_on = STYLE == "cartoon" and ep.get("cast")
    sting = sting_file()
    gag_at = starts[min(money_beat(ep), len(starts) - 1)] if sting and starts else None
    heckle = tuple(ep["heckle"]) if ep.get("heckle") else HECKLES[(ep["n"] - 1) % len(HECKLES)]
    tmp = tempfile.mkdtemp()
    for i in range(int(FPS * secs)):
        t = i / FPS
        im = pro_look.background(t) if not cartoon_on else bg.copy()
        d = ImageDraw.Draw(im)
        if t < talk:
            blend(im, head, (40, 14))
            blend(im, tag, (40, 146))
            d.text((40 + tag.width + 4, 146 + tag.height // 2), "\u2122", font=font(28), fill=BONE, anchor="lm")
            d.text((W - 50, 80), f"EP {ep['n']}", font=font(44), fill=BONE, anchor="rm")
            d.line([(0, 214), (W, 214)], fill=RED, width=6)
        if t < talk:
            d.text((60, 250), "BAND SURVIVAL KIT", font=font(40), fill=GOLD)
            d.text((60, 306), ep["stage"].upper(), font=font(40), fill=HOT)
            size = 84
            while size > 54:
                lines = wrap(d, ep["title"], font(size), W - 120)
                if len(lines) * size * 1.15 < 520: break
                size -= 6
            shown_words = int(ease(t / 1.8) * len(ep["title"].split()) + 0.999)
            shown, y = 0, 392
            for ln in lines:
                ws = ln.split(); part = " ".join(ws[:max(0, shown_words - shown)]); shown += len(ws)
                d.text((60, y), part, font=font(size), fill=BONE); y += size * 1.15
            top = 740 if cartoon_on else 820
            last = max([k for k, st in enumerate(starts) if t >= st], default=-1)
            for k, (beat, start) in enumerate(zip(beats, starts)):
                a = ease((t - start) / 0.6)
                if a <= 0: continue
                x = int(60 - (1 - a) * 900)
                newest = k == last
                fs = 46 if newest else 40
                bl = wrap(d, pro_look.counting(beat, ease((t - start) / 1.1)), font(fs), W - 230)[:2]
                hgt = 40 + int(fs * 1.3) * len(bl)
                if cartoon_on:
                    d.rectangle([x, top, x + W - 120, top + hgt], fill=(20, 18, 18), outline=BONE, width=3)
                    d.rectangle([x, top, x + 16, top + hgt], fill=HOT)
                else:
                    pro_look.glass(im, (x, top, x + W - 120, top + hgt), GOLD if newest else HOT)
                    d = ImageDraw.Draw(im)
                yy = top + 20
                for ln in bl:
                    d.text((x + 46, yy), ln, font=font(fs), fill=BONE if newest or cartoon_on else (205, 198, 186)); yy += int(fs * 1.3)
                top += hgt + 22
            if cartoon_on:
                cartoon.scene(im, BOLD, ep["cast"], ep.get("scene", []), t, talk, 1300, H - 20)
            if gag_at is not None and gag_at + 0.7 <= t < gag_at + 4.2:   # the heckler, right after the squeal
                a = ease((t - gag_at - 0.7) / 0.35)
                y0 = int(H - 330 + (1 - a) * 200)
                d.rectangle([40, y0, W - 40, y0 + 250], fill=(14, 12, 12), outline=GOLD, width=3)
                d.text((70, y0 + 22), "PRODUCER (off screen):", font=font(30), fill=GOLD)
                yy = y0 + 62
                for ln in wrap(d, heckle[0], font(36), W - 150)[:2]:
                    d.text((70, yy), ln, font=font(36), fill=BONE); yy += 44
                if t >= gag_at + 2.0:
                    d.text((70, yy + 6), "HEAVY: " + heckle[1], font=font(34), fill=HOT)
        else:
            a = ease((t - talk) / 0.8)
            blend(im, endlogo, (50, 470))
            d.text((W - 60, 470 + endlogo.height - 18), "\u2122", font=font(30), fill=BONE, anchor="rm")
            d.text((W // 2, 1010), "Band Survival Kit", font=font(64), fill=BONE, anchor="mm")
            d.text((W // 2, 1100), f"Episode {ep['n']}", font=font(52), fill=GOLD, anchor="mm")
            d.text((W // 2, 1250), "More free tips:", font=font(48), fill=BONE, anchor="mm")
            d.text((W // 2, 1330), "heavymusix.com/series", font=font(int(50 + 8 * a)), fill=HOT, anchor="mm")
            # Why HeavyMusix (Heavy, Dec 24, 2026): every lesson says it
            d.text((W // 2, 1440), "Bands never pay to be heard on HeavyMusix.", font=font(36), fill=GOLD, anchor="mm")
            d.text((W // 2, 1560), "General education, not legal or tax advice.", font=font(30), fill=BONE, anchor="mm")
            d.text((W // 2, 1610), "Host voice: Heavy, with AI.", font=font(30), fill=BONE, anchor="mm")
        d.rectangle([0, H - 14, int(W * (t / secs)), H], fill=HOT)
        im.save(f"{tmp}/f{i:05d}.png")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{tmp}/f%05d.png"]
    if audio and gag_at is not None:
        ms = int(gag_at * 1000)
        cmd += ["-i", audio, "-i", sting, "-filter_complex",
                f"[1:a]apad=pad_dur={END}[v];[2:a]volume=0.8,adelay={ms}|{ms}[s];"
                f"[v][s]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]",
                "-map", "0:v", "-map", "[a]"]
    elif audio:
        cmd += ["-i", audio, "-filter_complex", f"[1:a]apad=pad_dur={END}[a]", "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-f", "lavfi", "-t", str(secs), "-i", "anullsrc=r=44100:cl=stereo"]
    cmd += ["-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)


def main():
    args = sys.argv[1:]
    preview = "--preview" in args
    data = json.load(open(DATA))
    global STYLE
    STYLE = data.get("style", "pro")
    eps = data["episodes"]
    if "--n" in args:
        ep = next(e for e in eps if e["n"] == int(args[args.index("--n") + 1]))
    else:
        ep = next((e for e in eps if not e.get("made")), None)
        if not ep:
            print("No new episode scripts waiting. Add the next one to show/series.json."); return
    os.makedirs(os.path.join(ROOT, "clips", "series"), exist_ok=True)
    out = os.path.join(ROOT, "clips", "series", ("preview-" if preview else "") + f"ep{ep['n']:02d}.mp4")
    audio = None
    if not preview:
        audio = os.path.join(tempfile.mkdtemp(), "voice.mp3")
        if not speak(ep["script"], data.get("voice", "en-US-Chirp3-HD-Charon"), audio):
            print("No voice key yet (ELEVENLABS_API_KEY, or TTS_API_KEY as a fallback): no episode made.")
            return
        talk = seconds(audio) + 0.5
    else:
        talk = max(20.0, len(ep["script"].split()) / 2.6)  # about the speed of a calm narrator
    render(ep, talk, audio, out)
    if not preview:
        ep["made"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7))).date().isoformat()
        json.dump(data, open(DATA, "w"), indent=1, ensure_ascii=False)
        open(DATA, "a").write("\n")
    print("made", os.path.relpath(out, ROOT), f"{talk + END:.0f}s")


if __name__ == "__main__":
    main()
