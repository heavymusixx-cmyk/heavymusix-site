"""Looks at a finished clip before anything posts it (Heavy, Dec 29, 2026: "You need to make sure it's done correctly before posting").
Why: the Alice Cooper Reel ran edge to edge, so Instagram's name, buttons and caption sat on our logo and web address.
Instagram, TikTok and YouTube cover the top, the bottom quarter and the lower right side, and tall phones trim the sides. Bright pixels
(our words and logo) in those places = fail. Also fails on a wrong size, a missing sound track, or a blank picture.
Usage: python3 scripts/video_check.py clip.mp4   (exit 1 = do not post)   or   video_check.problems(path) -> list of plain sentences."""
import filecmp, glob, hashlib, json, os, subprocess, sys
from PIL import Image

W, H = 1080, 1920
ZONES = {"the top, under the app's name": (0, 0, W, 195), "the bottom, under the caption": (0, 1500, W, 1895),
         "the left edge": (0, 0, 45, 1895), "the right edge": (W - 45, 0, W, 1895), "the lower right, under the buttons": (950, 1060, W, 1895)}
# Dec 30, 2026 (Heavy: "Our posts need to be flawless", "Make that a requirement before postings on any platform"): Instagram's
# phone preview zooms into the middle of a Reel (about x 237-842, y 421-1494) and cut our logo and the sides of the headline off
# the Blue Oyster Cult reel. That preview is made from the opening, so in the FIRST SECOND words and logo stay inside x 285-795, y 460-1365.
HOOK_ZONES = {"the top that phone previews cut off": (0, 195, W, 445), "the left side that phone previews cut off": (45, 195, 275, 1500),
              "the right side that phone previews cut off": (805, 195, W - 45, 1500), "the low band under our safe area": (0, 1375, W, 1500)}
# Dec 31, 2026 (Heavy: "Seems small"): after the first second the words fill the screen people watch, x 160-920, y 300-1495.
LATER_ZONES = {"the top, too close to the app's name": (0, 195, W, 285), "the left side, too close to the edge": (45, 195, 145, 1500),
               "the right side, under the app's buttons": (935, 195, W - 45, 1500)}


def _run(*a):
    return subprocess.run(a, capture_output=True, stdin=subprocess.DEVNULL)


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import read_time


def _comment(path):
    return _run("ffprobe", "-v", "error", "-show_entries", "format_tags=comment", "-of", "default=nw=1:nk=1", path).stdout.decode("utf-8", "replace").strip()


def timing(path, secs):
    """Time to read everything (Heavy, Jan 1, 2027: "make sure this is in the robots and auditor check before posting"). Promo films
    Heavy approved by eye (social/promo, like V9) carry no timing and pass."""
    if any(filecmp.cmp(path, f, shallow=False) for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "social", "promo", "*.mp4"))):
        return []
    return read_time.too_fast(_comment(path), secs)


def problems(path, timed=True):
    out = []
    info = _run("ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "default=nw=1", path).stdout.decode()
    if f"width={W}" not in info or f"height={H}" not in info:
        return [f"the clip is not {W} x {H}: {info.strip()[:120]}"]
    if "codec_type=audio" not in info:
        out.append("the clip has no sound track")
    secs = float(next((l.split("=")[1] for l in info.splitlines() if l.startswith("duration=")), "0"))
    if timed:
        out += timing(path, secs)
    # Heavy's own concert footage is bright everywhere, so the pixel look below can't tell lights from words. Its words were checked on
    # plain black when it was made (scripts/make_live_voice.py); only that exact file, by fingerprint, skips it (Jan 2, 2027).
    try:
        live = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "social", "live_ok.json"), encoding="utf-8"))
        if hashlib.sha256(open(path, "rb").read()).hexdigest() in live:
            return out
    except (OSError, ValueError):
        pass
    # Look after each line has landed, never while it slides in (Jan 1, 2027: a good Def Leppard clip was refused mid-slide), and look
    # at every part: each fact and the last slide.
    starts = read_time.starts(_comment(path))
    looks = [0.1, 0.7, secs * .3, secs * .6, secs - .4] + [a + 1.0 for a in starts if a]
    for t in sorted({round(next((a + 0.8 for a in starts if a and a - 0.35 <= t < a + 0.8), t), 2) for t in looks}):
        raw = _run("ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-").stdout
        if len(raw) != W * H:
            out.append(f"no picture at {t:.1f} seconds"); continue
        g = Image.frombytes("L", (W, H), raw).point(lambda v: 255 if v > 125 else 0)
        if g.histogram()[255] < 3000:
            out.append(f"nothing to read at {t:.1f} seconds")
        for name, (x0, y0, x1, y1) in {**ZONES, **(HOOK_ZONES if t < 1 else LATER_ZONES)}.items():
            if g.crop((x0, y0, x1, y1)).histogram()[255] > 60:
                out.append(f"at {t:.1f} seconds something sits in {name}")
    return out


if __name__ == "__main__":
    bad = problems(sys.argv[1])
    print("\n".join("PROBLEM: " + b for b in bad) or "Video check: OK")
    sys.exit(1 if bad else 0)
