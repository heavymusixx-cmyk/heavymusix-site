"""One YouTube Short a day on the HeavyMusix Rock channel, never the same thing twice (Heavy, Dec 28, 2026: "make new videos not
repeating on YT and post", "This just needs to auto run"). Runs in .github/workflows/rock-short.yml, on the rock channel's own sign-in and allowance.

What it posts, in this order: a rock story from the last 4 days that has not had a Short; else, taking turns: a rock tour coming to a
country (rock bands only), rock shows coming to a city, or a mix from the playlist. Every fact comes from data already checked for the
site (rock/news.js, rock/world-shows.js, show/rock_playlist.json). Each one is written down in social/rock_posted.json and never used again.
Usage: python3 scripts/rock_short.py            makes today's clip and posts it
       python3 scripts/rock_short.py --plan 14  shows what the next days would say, posts nothing
       python3 scripts/rock_short.py --make x.mp4   makes the clip only"""
import datetime as dt, json, os, re, subprocess, sys, unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts")
TODAY = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=7)).date()
LOG = "social/rock_posted.json"
PLAY = "https://www.youtube.com/playlist?list="
# Rock bands whose tours get a Short. Crossover metal names (Megadeth, Trivium...) stay on the metal channel.
METAL = {"megadeth", "bullet for my valentine", "trivium", "judas priest", "iron maiden", "metallica", "black label society", "five finger death punch", "architects", "spiritbox",
         "avenged sevenfold", "disturbed", "mastodon", "ozzy osbourne", "black sabbath", "motorhead", "slayer", "pantera", "anthrax"}


def js(file, var):
    return json.loads(subprocess.check_output(["node", "-e", f"eval(require('fs').readFileSync({json.dumps(file)},'utf8')+';process.stdout.write(JSON.stringify({var}))')"], text=True))


def plain(s):
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip()


def tag(s):
    return "#" + re.sub(r"[^A-Za-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode())


def slug_of(n):
    return n["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", n["title"].lower()).strip("-")[:60]


def day(iso, year=False):
    d = dt.date.fromisoformat(iso)
    return f"{d:%B} {d.day}" + (f", {d.year}" if year else "")


def short_title(t, n=88):
    return t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"


def ideas(today):
    """Every Short we could make today, by kind, best first."""
    out = {"news": [], "tour": [], "city": [], "mix": []}
    for n in js("rock/news.js", "NEWS"):
        age = (today - dt.date.fromisoformat(n["date"])).days
        page = f"rock/news/{slug_of(n)}.html"
        if 0 <= age <= 4 and n.get("tag") != "Throwback" and os.path.exists(page):
            first = re.split(r"(?<=[.!?])\s", n["text"][0])
            # Dec 30, 2026 (Heavy: "flawless"): the second fact box was always empty, so news Shorts sat half empty for 8 seconds.
            # The next whole sentences of the story (never cut) fill it.
            more = [x for p in n["text"] for x in re.split(r"(?<=[.!?])\s", p)][1:]
            b2 = next((x for x in more if len(x) < 150 and not x.startswith("Source")), "")
            out["news"].append({"key": "news|" + slug_of(n), "kicker": "Rock news", "big": (n["title"].split(", with ")[0] if len(n["title"]) > 70 else n["title"]), "b1": first[0] if len(first[0]) < 150 else "", "b2": b2, "cta": "Full story",
                                "title": n["title"], "page": page, "text": " ".join(first[:2]), "tags": ["#rocknews"]})
    cities = js("rock/world-shows.js", "WORLD")["cities"]
    lo = (today + dt.timedelta(days=5)).isoformat()
    tours, seen = {}, set()
    for c in cities:
        rows = [s for s in c[4] if s[0] >= lo and "night" not in s[1]]
        for s in rows:
            bill = [b for b in s[1].split(", ") if plain(b) not in METAL]
            for b in [" and ".join(bill[:3])] if bill else []:   # bands touring together are one tour, one Short
                if (b, s[0], c[1]) not in seen:
                    seen.add((b, s[0], c[1])); tours.setdefault((b, c[2]), []).append((s[0], c[1], s[2]))
        rk = [s for s in rows if any(plain(b) not in METAL for b in s[1].split(", "))]
        if len(rk) >= 2:
            rk.sort(); page = f"rock/shows/{c[0]}.html" if os.path.exists(f"rock/shows/{c[0]}.html") else "rock/shows.html"
            names = list(dict.fromkeys(b for s in rk for b in s[1].split(", ") if plain(b) not in METAL))
            city = c[1]
            out["city"].append({"key": "city|" + c[0], "n": len(rk), "kicker": "Rock shows", "big": f"{city}: {len(rk)} big rock shows coming", "b1": f"{day(rk[0][0])}: {rk[0][1]}, {rk[0][2]}",
                                "b2": f"{day(rk[1][0])}: {rk[1][1]}, {rk[1][2]}", "cta": "See every show", "title": f"Rock shows coming to {city}: {', '.join(names[:3])}", "page": page,
                                "text": f"{city} has {len(rk)} rock shows coming: " + "; ".join(f"{s[1]} at {s[2]}, {day(s[0], True)}" for s in rk[:6]) + ".", "tags": [tag(city.split(",")[0])] + [tag(n) for n in names[:3]]})
    for (b, land), rows in tours.items():
        rows.sort(); n = len(rows)
        if n < 3:
            continue
        where = {"United States": "the US", "United Kingdom": "the UK"}.get(land, land)
        slug = next((f for f in [re.sub(r"[^a-z0-9]+", "-", plain(b.split(" and ")[0])).strip("-")] if os.path.exists(f"rock/bands/{f}.html")), "")
        out["tour"].append({"key": f"tour|{b}|{land}", "n": n, "kicker": "On tour", "big": f"{b}: {n} shows in {where}. Is your city on it?", "b1": f"First: {day(rows[0][0])}, {rows[0][1]}", "b2": f"Last: {day(rows[-1][0])}, {rows[-1][1]}",
                            "cta": "See every date", "title": f"{b} in {where}: {n} shows, all the dates", "page": f"rock/bands/{slug}.html" if slug else "rock/shows.html",
                            "text": f"{b} in {where}: " + "; ".join(f"{day(r[0], True)}, {r[1]} ({r[2]})" for r in rows[:10]) + (f"; and {n - 10} more." if n > 10 else "."), "tags": [tag(x) for x in b.split(" and ")] + ["#tour"]})
    pl = json.load(open("show/rock_playlist.json", encoding="utf-8")).get("songs", [])
    names = {"ballads": "Power ballads", "gym": "Gym rock", "road": "Songs for the road", "new": "New rock", "party": "Party rock",  "grunge": "Grunge", "classic": "Classic rock", "glam": "Glam and hair rock", "today": "Today's rock"}
    moods = {}
    for s in json.load(open("rock/show/catalog.json", encoding="utf-8")):
        for m in s.get("m", []):
            moods.setdefault(m, []).append(s)
    for m, ss in moods.items():
        bands = list(dict.fromkeys(s["n"] for s in ss))
        for k in range(0, min(len(bands) - 3, 12), 4):   # a new set of four bands each time
            g = bands[k:k + 4]; label = names.get(m.lower(), m[:1].upper() + m[1:])
            out["mix"].append({"key": f"mix|{m}|{k}", "kicker": "Free 24/7", "big": f"{label}: {', '.join(g[:3])} and more", "b1": "No sign-up. Just press play.", "b2": f"{len(pl)} rock songs, reshuffled every morning.", "cta": "Press play",
                               "title": f"{label} mix: {', '.join(g[:3])} | free 24/7", "page": "rock/", "text": f"{label} on HeavyMusix Rock: {', '.join(g)} and more. Free, 24/7, new songs added daily.", "tags": [tag(x) for x in g[:3]]})
    out["tour"].sort(key=lambda x: -x["n"]); out["city"].sort(key=lambda x: -x["n"])
    return out


def pick(today, done):
    p = ideas(today)
    used = {v["key"] for v in done.values()}
    last_topic = " ".join(v.get("title", "") for k, v in sorted(done.items())[-3:]).lower()
    turn = ["tour", "mix", "city"]
    k = len(done) % 3
    for kind in ["news"] + turn[k:] + turn[:k]:
        fresh = [x for x in p[kind] if x["key"] not in used]
        # not the same band two or three days in a row
        calm = [x for x in fresh if not any(w in last_topic for w in [x["key"].split("|")[1].lower()] if kind == "tour")]
        if calm or fresh:
            return (calm or fresh)[0]
    return None


def make(x, path):
    env = dict(os.environ, HMX_SIDE="rock", HMX_CTA=x["cta"])
    print(subprocess.check_output([sys.executable, "scripts/make_clip_hook.py", path, x["kicker"], short_title(x["big"], 120), x["b1"], x["b2"], "heavymusix.com/rock"], env=env, text=True).strip())
    tr = next(t for t in json.load(open("social/free_music.json", encoding="utf-8"))["tracks"] if t.get("file") and t.get("status") == "approved" and t.get("video"))
    return tr["credit"]


def social_item(x, credit):
    """The same video for Instagram, Facebook, Threads, Bluesky and Discord (scripts/autopost.py rock), marked ROCK so everyone knows."""
    ask = {"news": "What do you think? 👇", "tour": "Which city are you hitting? 👇", "city": "Which one are you going to? 👇", "mix": "What song has to be on it? 👇"}[x["key"].split("|")[0]]
    text = x["text"]
    if x["key"].split("|")[0] in ("tour", "city"):   # one date a line, easy to read on a phone
        head, _, rest = text.partition(": ")
        rows = [r.strip(" .") for r in rest.split("; ") if not r.startswith("and ")]
        text = head + ":\n" + "\n".join("🎟️ " + r.replace(f", {TODAY.year + 1}", "") for r in rows[:6]) + ("\n...and more on our site" if x["n"] > 6 else "")
    return {"date": str(TODAY), "side": "rock", "kicker": "ROCK: " + x["kicker"], "big": short_title(x["big"], 90), "body": x["b1"] or x["text"][:160], "hook": "🎸 ROCK: " + x["title"].split(" | ")[0],
            "text": text if len(text) < 480 else text[:480].rsplit(" ", 1)[0] + "...", "ask": ask, "page": x["page"], "more": "Metal and rock, both free, on heavymusix.com", "cta": "follow",
            "tags": " ".join(dict.fromkeys(["#rock", "#hardrock"] + [t for t in x["tags"] if len(t) > 2] + ["#HeavyMusix"])), "video": "/tmp/rock-short.mp4", "music_credit": credit}


def main():
    done = json.load(open(LOG, encoding="utf-8")) if os.path.exists(LOG) else {}
    if "--plan" in sys.argv:
        for i in range(int(sys.argv[sys.argv.index("--plan") + 1])):
            x = pick(TODAY + dt.timedelta(days=i), done)
            print(TODAY + dt.timedelta(days=i), "|", x["title"], "|", x["big"], "|", x["b1"], "|", x["b2"]) if x else print("nothing left")
            if x: done[str(TODAY + dt.timedelta(days=i))] = x
        return
    # Posts auditor, Dec 30, 2026: the 5:37 PM timer started at 12:09 AM, put Dec 30's Short on YouTube, and autopost.py (which
    # waits for 8 AM on a late timer) skipped the shared accounts, so Instagram, Facebook and Threads never got it. A late
    # timer before 8 AM Arizona now does nothing here either, so YouTube and the shared accounts always go out in one run.
    if os.getenv("GITHUB_EVENT_NAME") == "schedule" and (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=7)).hour < 8:
        print("Late timer before 8 AM Arizona: the rock Short waits for the day's run."); return
    if str(TODAY) in done and "--make" not in sys.argv:
        # Today's Short is on YouTube but the shared accounts may have missed it: remake the same clip (no second YouTube
        # upload) so autopost.py rock can post it. It skips by itself when rock_social.json already has today.
        shared = json.load(open("social/rock_social.json", encoding="utf-8")) if os.path.exists("social/rock_social.json") else {}
        if f"{TODAY}-rock" not in shared and not os.path.exists(f"social/cards/{TODAY}-rock.mp4"):
            same = next((y for kind in ideas(TODAY).values() for y in kind if y["key"] == done[str(TODAY)].get("key")), None)
            if same:
                try:
                    json.dump(social_item(same, make(same, "/tmp/rock-short.mp4")), open("social/rock_today.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
                    print("Remade today's rock Short for the shared accounts:", same["title"])
                except subprocess.CalledProcessError:
                    print("Remake failed its video check; the shared accounts skip it today.")
        print("Today's rock Short already went out:", done[str(TODAY)].get("youtube")); return
    x = pick(TODAY, done)
    if not x:
        sys.exit("No rock Short left to make that has not been posted already.")
    if "--make" in sys.argv:
        print(x["title"]); print(json.dumps(social_item(x, make(x, sys.argv[sys.argv.index("--make") + 1])), ensure_ascii=False)); return
    raw = os.environ.get("YT_ROCK_TOKEN", "").strip()
    if not raw:
        sys.exit("No YT_ROCK_TOKEN: the rock channel is not signed in.")
    skipped = {}
    for _ in range(3):   # a clip that fails the video check is not posted; the next story gets its turn
        try:
            credit = make(x, "/tmp/rock-short.mp4"); break
        except subprocess.CalledProcessError:
            print("Not posted, the clip failed its check:", x["title"])
            skipped["0000-" + x["key"]] = {"key": x["key"], "title": ""}
            x = pick(TODAY, {**done, **skipped})
            if not x:
                break
    else:
        x = None
    if not x:
        sys.exit("No rock clip passed the video check today.")
    json.dump(social_item(x, credit), open("social/rock_today.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    pid = json.load(open("social/rock_playlist_draft.json", encoding="utf-8"))["playlist_id"] if "playlist_id" in json.load(open("social/rock_playlist_draft.json", encoding="utf-8")) else ""
    utm = "?utm_source=youtube&utm_medium=short&utm_campaign=rockshort"
    desc = (f"▶️ Press play: free 24/7 rock playlist: {PLAY}{pid}\n👉 New here? Tap our name in the bottom left corner: hard rock every day\n🎟️ {x['cta']}: https://heavymusix.com/{x['page']}{utm}\n#Shorts #rock\n\n{x['text']}\n\n"
            f"Free: 24/7 rock, rock news and rock shows near you with club info and directions. Want it heavier? Metal: https://heavymusix.com/{utm}\n"
            f"📬 Rock shows near you, every Tuesday, free: https://heavymusix.com/rock/newsletter.html{utm}\n\nAlways check with the venue before you go.\n\n{credit}\n\n" + " ".join(dict.fromkeys(["#rock", "#hardrock"] + [t for t in x["tags"] if len(t) > 2])))
    import video_check   # Dec 30, 2026: checked again right before upload, on every platform (Heavy: "a requirement before postings")
    _vbad = video_check.problems("/tmp/rock-short.mp4")
    if _vbad:
        sys.exit("Rock Short NOT uploaded, the video failed its check: " + "; ".join(_vbad))
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials.from_authorized_user_info(json.loads(raw), ["https://www.googleapis.com/auth/youtube"])
    if not creds.valid:
        creds.refresh(Request())
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    me = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
    if "rock" not in me.lower():
        sys.exit(f"Signed in to {me}, not the rock channel; nothing posted.")   # rock never lands on the metal channel
    r = yt.videos().insert(part="snippet,status", body={"snippet": {"title": short_title(x["title"]).replace("<", "").replace(">", ""), "description": desc[:4900], "categoryId": "10", "tags": ["rock", "hard rock"] + [t.lstrip("#") for t in x["tags"]][:8]},
                           "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}, media_body=MediaFileUpload("/tmp/rock-short.mp4", mimetype="video/mp4")).execute()
    e = {k: x[k] for k in ("key", "title", "page")}
    e["youtube"] = f"https://youtube.com/shorts/{r['id']}"
    if r.get("status", {}).get("privacyStatus") != "public":
        e["youtube_note"] = f"YouTube set it to {r['status'].get('privacyStatus')}"
    done[str(TODAY)] = e
    json.dump(done, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("Rock Short:", e["youtube"], e.get("youtube_note", ""))


if __name__ == "__main__":
    main()
