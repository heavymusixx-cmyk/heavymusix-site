"""Weekly long YouTube video: "This week in metal" (Dec 24, 2026; Heavy: "Get me listeners ... Get us there").
Why: YouTube is our biggest reach (about 500 views a Short) but Shorts can't carry a clickable link. A normal
(horizontal, over 3 minutes) video's description links ARE clickable, and every Short can point to it with YouTube's
"related video" link. So once a week this stitches the week's own HeavyMusix clips (social/cards/<date>-<slot>.mp4,
our cards with their credited CC music, nothing else) into one landscape video, with each moment's band page link in
the description. Runs on Sunday evenings INSTEAD of that evening's Short (same upload allowance, see yt_short.py).

Usage: python3 scripts/yt_weekly.py [--build-only] [YYYY-MM-DD]   (date = the Sunday; default today, Arizona)
"""
import datetime, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AZ = datetime.timezone(datetime.timedelta(hours=-7))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
BUILD_ONLY = "--build-only" in sys.argv
day = datetime.date.fromisoformat(args[0]) if args else datetime.datetime.now(AZ).date()
KEY = f"weekly-{day.isoformat()}"
OUT = os.path.join(ROOT, "social", "cards", f"{KEY}.mp4")
W, H = 1920, 1080
RED, CREAM, INK = (225, 30, 40), (246, 238, 224), (12, 10, 10)
FONTS = os.path.join(ROOT, "assets", "fonts")
SITE = "https://heavymusix.com/"
UTM = "utm_source=youtube&utm_medium=video&utm_campaign=weekly"


def ff(*a):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)


def font(name, size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            line = t
        else:
            if line:
                lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def side_panel(path, what, n, total):
    """Transparent 1920x1080 overlay: the moment's headline at left, the listen line at right."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    big, small = font("Poppins-Bold.ttf", 46), font("Poppins-Bold.ttf", 34)
    y = 300
    d.text((80, 220), f"{n} / {total}", font=small, fill=RED)
    for ln in wrap(d, what, big, 560)[:6]:
        d.text((80, y), ln, font=big, fill=CREAM)
        y += 62
    x = W - 80 - 560
    d.text((x, 380), "HEAR IT FREE, 24/7", font=small, fill=RED)
    for i, ln in enumerate(wrap(d, "HeavyMusix Radio: metal radio, news and shows in one place.", big, 560)[:4]):
        d.text((x, 440 + i * 62), ln, font=big, fill=CREAM)
    d.text((x, 720), "heavymusix.com", font=font("MetalMania-Regular.ttf", 70), fill=CREAM)
    d.text((x, 810), "Links for every moment below", font=small, fill=(190, 180, 170))
    im.save(path)


def card(path, lines):
    """Full intro/outro card: dark ground, logo lettering, lines centered."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)
    logo = font("MetalMania-Regular.ttf", 150)
    t = "HeavyMusix"
    d.text(((W - d.textlength(t, font=logo)) / 2, 230), t, font=logo, fill=CREAM)
    y = 470
    for size, text, color in lines:
        f = font("Poppins-Bold.ttf", size)
        d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=color)
        y += int(size * 1.5)
    im.save(path)


def week_items():
    posted = json.load(open(os.path.join(ROOT, "social", "posted.json"), encoding="utf-8"))
    start = day - datetime.timedelta(days=6)
    out = []
    # Dec 27, 2026: the recap promises "a link to hear that band free" and is titled "This week in metal", so hard rock
    # history (AC/DC etc., fine as a single post) and anything on the block list stay out (Heavy, Dec 26: "Just metal",
    # hard rock "never 'hear them on HeavyMusix Radio'"). Clips run in the order they went out: day, then slot.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from social_plan import _is_hard_rock, NOT_HERE
    blocked = lambda t: _is_hard_rock(t) or any(p.search(t) for p in NOT_HERE)
    order = {"morning": 0, "afternoon": 1, "evening": 2, "special": 3}
    for k in sorted(posted, key=lambda k: (k[:10], order.get(k[11:], 9))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(morning|afternoon|evening|special)$", k)
        if not m or not (start <= datetime.date.fromisoformat(m.group(1)) <= day):
            continue
        e, video = posted[k], os.path.join(ROOT, "social", "cards", f"{k}.mp4")
        if not os.path.exists(video) or not e.get("what"):
            continue
        what = e["what"].strip()
        if blocked(what):
            continue
        link = re.sub(r"\?.*$", "", e.get("site_link") or SITE) + "?" + UTM
        # Only real metal moments (news and history); promos, questions and greetings don't stand alone in a recap.
        if not re.search(r"/(news|bands|today)/", link) or re.match(r"(?i)^(on this day: \d{4}$|metalheads, tell us|from the heavymusix family)", what):
            continue
        credit = ""
        if os.path.exists(video + ".json"):
            credit = json.load(open(video + ".json")).get("credit", "")
        out.append({"key": k, "what": what, "video": video, "link": link, "credit": credit})
    return out[-16:]


def build(items):
    tmp = tempfile.mkdtemp()
    parts, enc = [], ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", "-r", "30",
                      "-c:a", "aac", "-ar", "44100", "-ac", "2", "-b:a", "160k"]
    first, last = items[0]["key"][:10], items[-1]["key"][:10]
    span = f"{datetime.date.fromisoformat(first):%b %-d} to {datetime.date.fromisoformat(last):%b %-d, %Y}"
    card(os.path.join(tmp, "intro.png"), [(64, "THIS WEEK IN METAL", RED), (48, span, CREAM),
                                          (40, f"{len(items)} moments. Links to every band below.", CREAM)])
    card(os.path.join(tmp, "outro.png"), [(64, "HEAR IT ALL FREE, 24/7", RED), (56, "heavymusix.com", CREAM),
                                          (40, "Metal radio, news and shows in one place.", CREAM),
                                          (40, "No sign-up. Just press play.", CREAM)])
    for name, secs in (("intro", 5), ("outro", 12)):
        p = os.path.join(tmp, f"{name}.mp4")
        ff("-loop", "1", "-t", str(secs), "-i", os.path.join(tmp, f"{name}.png"),
           "-f", "lavfi", "-t", str(secs), "-i", "anullsrc=r=44100:cl=stereo", "-shortest", *enc, p)
        parts.append((name, p))
    segs = []
    for i, it in enumerate(items, 1):
        ov, p = os.path.join(tmp, f"ov{i}.png"), os.path.join(tmp, f"seg{i}.mp4")
        side_panel(ov, it["what"], i, len(items))
        ff("-i", it["video"], "-i", ov, "-filter_complex",
           f"[0:v]scale={W}:{W * 16 // 9},crop={W}:{H},boxblur=30:3,eq=brightness=-0.35[bg];"
           f"[0:v]scale=-2:{H}[fg];[bg][fg]overlay=(W-w)/2:0[v1];[v1][1:v]overlay=0:0[v]",
           "-map", "[v]", "-map", "0:a", *enc, p)
        segs.append(p)
    order = [parts[0][1]] + segs + [parts[1][1]]
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in order))
    ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", OUT)
    # timestamps for the description: intro 5 s, then 12 s clips (read real lengths)
    t, stamps = 5.0, []
    for p in segs:
        stamps.append(t)
        t += float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                            "-of", "csv=p=0", p]).decode().strip())
    return span, stamps, t + 12


def describe(items, span, stamps):
    lines = [f"🤘 Hear it all free, 24/7, no sign-up: {SITE}?{UTM}",
             f"📬 Get the week in metal and shows near you, one free email every Tuesday: {SITE}newsletter.html?{UTM}", "",
             f"This week in metal on HeavyMusix ({span}): every moment, with a link to each one.", ""]
    for it, s in zip(items, stamps):
        lines.append(f"{int(s) // 60}:{int(s) % 60:02d} {it['what']}\n👉 {it['link']}")
    credits = sorted({it["credit"] for it in items if it["credit"]})
    lines += ["", "HeavyMusix: metal radio, news and shows in one place. Free.", "", *credits, "", "#metal #heavymetal #metalnews"]
    return "\n".join(lines)


def title_for(items, span):
    known = json.load(open(os.path.join(ROOT, "show", "bands.json"), encoding="utf-8"))
    names = sorted({(v.get("name") if isinstance(v, dict) else None) or "" for v in (known.values() if isinstance(known, dict) else known)}, key=len, reverse=True)
    bands = []
    for it in items:
        lead = re.split(r"[:,]", it["what"])[0].strip()
        hits = [(m.start(), n) for n in names if len(n) > 2
                for m in [re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", it["what"])] if m]
        subj = re.match(r"(?:Metal news: )?((?:[A-Z][\w'’.&-]*\s?)+)", it["what"])
        b = lead if lead in names else (min(hits)[1] if hits else (subj.group(1).strip() if subj else ""))
        if b and b not in bands:
            bands.append(b)
    # Biggest names first (Dec 26, 2026): famous-band Shorts get 1,000+ views, the rest far fewer.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from social_plan import BIG_NAMES
    for it in items:
        for n in BIG_NAMES:
            if n not in bands and re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", it["what"]):
                bands.append(n)
    count = lambda b: sum(b in it["what"] for it in items)
    bands.sort(key=lambda b: (b not in BIG_NAMES, -count(b), BIG_NAMES.index(b) if b in BIG_NAMES else 99))   # stable: ties keep the week's order
    # Dec 27, 2026: ties go to the more searched name (BIG_NAMES is in fame order), so Metallica beats Destruction.
    if not bands:
        bands = ["metal news and history"]
    t = f"This week in metal: {', '.join(bands[:3])}" + (" and more" if len(items) > 3 else "")
    return (t if len(t) <= 80 else t[:79].rsplit(" ", 1)[0]) + " | HeavyMusix"


def main():
    if not BUILD_ONLY and KEY in json.load(open(os.path.join(ROOT, "social", "posted.json"), encoding="utf-8")):
        print("Weekly video already handled for", KEY); return
    items = week_items()
    if len(items) < 6:
        print(f"Only {len(items)} clips this week; no weekly video."); return
    span, stamps, length = build(items)
    title, desc = title_for(items, span), describe(items, span, stamps)
    open(OUT + ".txt", "w", encoding="utf-8").write(title + "\n\n" + desc)
    print(f"Built {OUT} ({length:.0f} s, {len(items)} moments)\n{title}")
    if BUILD_ONLY:
        return
    raw = os.environ.get("YT_TOKEN", "").strip()
    posted_path = os.path.join(ROOT, "social", "posted.json")
    posted = json.load(open(posted_path, encoding="utf-8"))
    if not raw or KEY in posted:
        print("No YT_TOKEN or already posted; not uploading."); return
    entry = {"what": title}
    try:
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build as gbuild
        from googleapiclient.http import MediaFileUpload
        creds = Credentials.from_authorized_user_info(json.loads(raw), ["https://www.googleapis.com/auth/youtube"])
        if not creds.valid:
            creds.refresh(Request())
        yt = gbuild("youtube", "v3", credentials=creds, cache_discovery=False)
        body = {"snippet": {"title": title, "description": desc[:4900], "categoryId": "10",
                            "tags": ["metal", "heavy metal", "metal news", "metal history", "HeavyMusix"]},
                "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
        r = yt.videos().insert(part="snippet,status", body=body,
                               media_body=MediaFileUpload(OUT, mimetype="video/mp4", resumable=True)).execute()
        entry["youtube"] = f"https://youtube.com/watch?v={r['id']}"
        if r.get("status", {}).get("privacyStatus") != "public":
            entry["youtube_note"] = f"YouTube set it to {r.get('status', {}).get('privacyStatus')}"
        print("Weekly video:", entry["youtube"])
    except Exception as e:
        entry["youtube_error"] = str(e)[:300]
        print("Weekly video not posted:", entry["youtube_error"])
    posted[KEY] = entry
    json.dump(posted, open(posted_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
