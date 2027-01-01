"""What each auto-post says (owner, Dec 19, 2026: "all posting auto should promote the site well that really brings in
traffic ... the site promotion needs to be the one to get people into it").

News, history, shows and tips are the HOOK; heavymusix.com is the PAYOFF. Every post points to one exact page with a
reason to click, and ends with the same site pitch. Some evenings are pure site promotion (radio, bands, the email).

Weekly plan (Arizona time):
  every morning  today's top metal news (Arizona stories first)
  Mon evening    metal shows this week, worldwide
  Tue evening    This day in metal history (radio promo only if there is none; Dec 22, 2026)
  Wed evening    This day in metal history (band tip only if there is none; tips also run in the afternoons)
  Thu evening    This day in metal history (worldwide hub only if there is none; Dec 22, 2026)
  Fri evening    This day in metal history, else PROMO for bands: HeavyMusix is built for bands (submissions "opening soon" until the lawyer signs off)
  Sat evening    This day in metal history, with a fan question
  Sun evening    This day in metal history, pointing to the free Tuesday email (email promo only if there is none; Dec 23, 2026)

Facts come only from the site's own checked files (news.js, history.js, shows.js, tips.js). No genre labels.
Each link carries ?utm_source=<site> so the visitor report shows which site and which kind of post brings people in.
"""
import datetime, json, os, re, subprocess

SITE = "https://heavymusix.com/"
# Pitch (Heavy's own reason for building it, Dec 22, 2026; used everywhere from Dec 23, 2026): one place, no more searching.
PITCH = "🤘 Tired of searching for metal? We put it all in one place: 24/7 radio, metal news and metal shows in cities worldwide. Free: heavymusix.com"
TAGS = "#metal #heavymetal #metalhead #metalnews #HeavyMusix"
# Genre hashtags stripped from metal captions (same list as health_check.py's queue check).
GENRE_TAGS = "thrashmetal|deathmetal|groovemetal|hardcore|blackmetal|doommetal|metalcore|deathcore|powermetal|numetal|sludgemetal|progmetal|techdeath|nwobhm|grindcore"


def _not_here():
    """Names on the one block list (rotator/not_here.json, Heavy, Dec 26, 2026), as word-boundary patterns."""
    try:
        d = json.load(open("rotator/not_here.json", encoding="utf-8"))
        return [re.compile(r"(?<!\w)" + re.escape(b) + r"(?!\w)", re.I) for b in d.get("bands", []) if len(b) > 2]
    except Exception:
        return []


NOT_HERE = _not_here()


def blocked(text):
    """True when a post would name a band we never play, list or cover. Posts and emails follow the same list as the radio."""
    return any(p.search(text or "") for p in NOT_HERE)


def js(file, var):
    code = f"eval(require('fs').readFileSync({json.dumps(file)},'utf8')+';process.stdout.write(JSON.stringify({var}))')"
    data = json.loads(subprocess.check_output(["node", "-e", code], text=True))
    # Dec 26, 2026 (Heavy: "Any auto posts and emails follow the music rule in or out"): a story or moment that names a
    # blocked band never becomes a post.
    if var == "NEWS" and isinstance(data, list):
        data = [n for n in data if not blocked(n.get("title", "") + " " + " ".join(n.get("text", [])))]
    elif var == "HISTORY" and isinstance(data, dict):
        data = {k: [h for h in v if not blocked(h.get("text", ""))] for k, v in data.items()}
    return data


def clip(s, n):
    return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0] + "…"


def first_sentence(s, n=220):
    # Growth, Dec 29, 2026: Coroner's post stopped at "Tommy T." (the initial in "Tommy T. Baron"). An initial or a short
    # title (Dr., St., Mr., Jr., vs.) is not the end of a sentence.
    for m in re.finditer(r"[.!?](?=\s|$)", s):
        before = s[:m.start()].rsplit(" ", 1)[-1]
        if m.group() == "." and (re.fullmatch(r"[A-Z]", before) or before.lower() in ("dr", "st", "mr", "mrs", "ms", "jr", "sr", "vs", "no", "mt", "ft")):
            continue
        return clip(s[:m.end()], n)
    return clip(s, n)


_BANDS = None


def _named(name, text):
    """One-word names must be written as a name: "until his death" is not the band Death (Dec 23, 2026)."""
    if len(re.findall(r"[A-Za-z0-9]+", name)) != 1:
        return True
    return bool(re.search(r"(?<!\w)" + re.escape(name[:1].upper()) + r"(?i:" + re.escape(name[1:]) + r")(?!\w)", text))


def collab_handles(item, n=5):
    """Who is invited to share this Reel on their own profile (Instagram's collab invite, up to 5; Heavy, Dec 26, 2026: "that share
    idea. How do we use it wisely"). "collabs" in a queue entry lists band slugs from show/bands.json; else the one band the text is
    about. Only accounts confirmed on two sources."""
    if item.get("side") == "rock":
        return []   # rock bands' accounts are not confirmed yet: never invite a guess
    if item.get("collabs"):
        try:
            bands = json.load(open("show/bands.json", encoding="utf-8"))
        except Exception:
            return []
        return [bands[k]["ig"].lstrip("@") for k in item["collabs"] if bands.get(k, {}).get("ig") and bands[k].get("ig_ok")][:n]
    # Posts auditor, Dec 28, 2026: the Jan 1 Megadeth post ("Metallica fired Dave Mustaine...") invited @metallica, the
    # first band its text names. The band whose page the post links to comes first.
    pg = str(item.get("page", ""))
    if pg.startswith("bands/"):
        try:
            b = json.load(open("show/bands.json", encoding="utf-8")).get(pg[6:].split(".html")[0], {})
        except Exception:
            b = {}
        if b.get("ig") and b.get("ig_ok"):
            return [b["ig"].lstrip("@")]
    return [m.lstrip("@") for m in band_mentions(item.get("text", ""), 1)]


def band_tags(text, n=3):
    """Hashtags for the bands a post is about (#JudasPriest), so fans who follow those bands find it
    (owner, Dec 19, 2026: "get us noticed"). Only bands on HeavyMusix Radio, longest names first."""
    global _BANDS
    if _BANDS is None:
        try:
            _BANDS = sorted({b.get("name", "") for b in json.load(open("show/bands.json", encoding="utf-8")).values()}, key=len, reverse=True)
        except Exception:
            _BANDS = []
    out, low = [], " " + re.sub(r"[^a-z0-9]+", " ", text.lower()) + " "
    for name in _BANDS:
        key = " " + re.sub(r"[^a-z0-9]+", " ", name.lower()).strip() + " "
        tag = "#" + re.sub(r"[^A-Za-z0-9]", "", name.title() if name.isupper() or name.islower() else name)
        if not _named(name, text):
            continue
        if len(key.strip()) >= 3 and len(tag) > 3 and key in low and tag not in out:
            out.append(tag); low = low.replace(key, " ")
        if len(out) >= n:
            break
    return out


def band_mentions(text, n=3):
    """@mentions for the bands a post is about, so the band is notified and may reshare (owner, Dec 19, 2026:
    "Tag bands in posts"). Only handles confirmed as the band's own official Instagram on two sources
    ("ig": "handle", "ig_ok": true in show/bands.json). Instagram and Threads use the same handle."""
    try:
        bands = json.load(open("show/bands.json", encoding="utf-8")).values()
    except Exception:
        return []
    low = " " + re.sub(r"[^a-z0-9]+", " ", text.lower()) + " "
    out = []
    for b in sorted(bands, key=lambda b: len(b.get("name", "")), reverse=True):
        key = " " + re.sub(r"[^a-z0-9]+", " ", b.get("name", "").lower()).strip() + " "
        if b.get("ig") and b.get("ig_ok") and len(key.strip()) >= 3 and key in low and _named(b["name"], text):
            out.append("@" + b["ig"].lstrip("@")); low = low.replace(key, " ")
        if len(out) >= n:
            break
    return out


def ig_tags(tags):
    """Instagram counts hashtags against a small cap; keep the 5 most useful: bands and Arizona first, then #metal, #HeavyMusix."""
    ts = tags.split()
    first = [x for x in ts if x not in ("#metal", "#heavymetal", "#metalhead", "#metalnews", "#HeavyMusix")]
    keep = (first + ["#metal", "#HeavyMusix", "#metalhead"])
    seen = []
    for x in keep:
        if x not in seen:
            seen.append(x)
    return " ".join(seen[:5])


def slug_of(n):
    return n["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", n["title"].lower()).strip("-")[:60]


def _news(day):
    news = [n for n in js("news.js", "NEWS") if n["date"] == day.isoformat() and n.get("tag") not in ("Site", "Coming soon")]
    if not news:
        return None
    # Worldwide hub (owner, Dec 20, 2026): the day's lead story leads, Arizona stories no longer jump the line.
    n = news[0]
    # Worldwide hub (owner, Dec 20, 2026: "The post still show Arizona news"): social posts never lead with Arizona.
    title = re.sub(r"^coming to arizona:\s*", "", n["title"], flags=re.I)
    body = first_sentence(n["text"][0])
    return {"kicker": "Metal news", "big": _short_head(title), "body": body,
            "hook": "🚨 METAL NEWS 🚨",
            "text": f"{title}\n\n{clip(n['text'][0], 330)}",
            "ask": "Thoughts? Tell us below 👇",
            "page": f"news/{slug_of(n)}.html", "more": "Full story and the rest of today's metal news on heavymusix.com",
            "tags": " ".join(band_tags(title + " " + n["text"][0], 2)) + " " + TAGS}


def _short_head(t, n=70):
    """Picture headline: whole title if it fits, else the part before the first comma or ' plus ', never a cut-off '…'."""
    if len(t) <= n:
        return t
    for sep in (", plus ", " plus ", ", ", " with "):
        head = t.split(sep)[0]
        if 20 <= len(head) <= n:
            return head
    return clip(t, n)


HIST_KICK = {"Born": "Born on this day", "Album": "Released on this day", "Died": "Remembering", "Remembering": "Remembering", "Event": "On this day"}


# Names nearly every metalhead knows, on top of the bands on the radio (used only to choose which moment to post).
# Hard rock names are fine in news and history posts, never on the radio (Heavy, Dec 26, 2026: "I'm fine for news posts but not radio").
# They score one point under a metal band, so metal wins when both have a moment that day.
BIG_NAMES = ("Metallica", "Iron Maiden", "Judas Priest", "Black Sabbath", "Ozzy", "Slayer", "Megadeth", "Anthrax", "Motörhead", "Dio",
             "Slipknot", "Korn", "Tool", "Rammstein", "Sepultura",
             "System Of A Down", "Testament", "Exodus", "Lamb of God", "Gojira", "Mastodon",
             "Kreator", "Destruction", "Opeth", "Cannibal Corpse", "Deftones", "Meshuggah", "Dream Theater", "Helloween", "Manowar", "Venom")
HARD_ROCK = ("AC/DC", "Guns N' Roses", "Mötley Crüe", "Alice Cooper", "Rage Against The Machine", "Faith No More")


def _hist_score(h, day):
    """Which moment stops people (Dec 22, 2026): our one breakout Short was a famous band. Famous name first, then a round
    anniversary, then an album or live moment over a birthday."""
    text, years = h["text"], day.year - h["year"]
    s = 4 if any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text) for n in BIG_NAMES) else 3 if any(n in text for n in HARD_ROCK) else 2 if h.get("band") else 0
    s += 3 if years % 10 == 0 else 1 if years % 5 == 0 else 0
    s += 1 if h.get("type") in ("Album", "Event") else 0
    if h.get("type") in ("Died", "Remembering") or re.search(r"overdos|suicid|killed|murder|shot dead", text, re.I):
        s -= 6   # never turn a tragedy into a hook when anything else is there
    return s


def _band_page(key, star=""):
    """(path, name) of the band's HeavyMusix page when the band is on the radio and its page exists, else None."""
    try:
        bands = json.load(open("show/bands.json", encoding="utf-8"))
    except Exception:
        return None
    # The famous name on screen comes first (it's what the viewer saw); else the band the moment is tagged with.
    by_star = next((k for k, b in bands.items() if star and b.get("name", "").lower() == star.lower()), "")
    for k in (by_star, key):
        if k in bands and os.path.exists(f"bands/{k}.html"):
            return f"bands/{k}.html", bands[k].get("name") or k
    return None


def _is_hard_rock(text):
    return any(re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text or "") for n in HARD_ROCK + ("Led Zeppelin", "Queen", "Foreigner", "Deep Purple", "KISS", "Van Halen", "Aerosmith", "Def Leppard", "Bon Jovi"))


def _hard_rock_recent(day):
    """True when a hard rock post went out in the 6 days before this day (social/posted.json)."""
    try:
        posted = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        return False
    cut = (day - datetime.timedelta(days=6)).isoformat()
    return any(cut <= k[:10] < day.isoformat() and _is_hard_rock(str(v.get("what", ""))) for k, v in posted.items())


def _history(day, question=False, skip=""):
    hist = [h for h in js("history.js", "HISTORY").get(day.strftime("%m-%d"), []) if not skip or clip(h["text"], 330) not in skip]
    # Hard rock: news and history only, at most one post a week, and only when no metal band has a moment that day
    # (Heavy, Dec 26, 2026: "I'm fine for news posts but not radio", then "Your thought" on keeping it in posts).
    if any(not _is_hard_rock(h["text"]) for h in hist) or _hard_rock_recent(day):
        hist = [h for h in hist if not _is_hard_rock(h["text"])]
    if not hist:
        return None
    h = max(hist, key=lambda x: (_hist_score(x, day), -x["year"]))
    died = h.get("type") in ("Died", "Remembering")
    # The famous name goes on screen in the first second, with the moment in big letters (Dec 23, 2026: automatic history
    # videos opened on a bare year like "1956", while our breakout Short led with the band's name).
    # Only a band the moment is really about counts: named in the first sentence, or a birthday tagged with its band.
    first = first_sentence(h["text"]).rstrip(".")
    star = next((n for n in BIG_NAMES + HARD_ROCK if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", first)), "")
    kick, big = HIST_KICK.get(h.get("type"), "On this day"), str(h["year"])
    whole = first.count('"') % 2 == 0 and not re.search(r"\b(No|Inc|St|Jr|Mr|Dr|vs|feat)$", first)   # not cut at "No." or "Inc."
    if not died and h.get("type") == "Born" and h.get("band"):
        try:
            name = json.load(open("show/bands.json", encoding="utf-8")).get(h["band"], {}).get("name", "")
        except Exception:
            name = ""
        if name and whole and len(first) + len(name) <= 85:
            kick, big = f"Born on this day, {h['year']}", first + ("" if name in first else f" ({name})")
    elif not died and star:
        kick, big = (f"{star}, {h['year']}", first) if whole and len(first) <= 90 else (f"{star}: on this day", str(h["year"]))
    # Land on what the post was about (Dec 23, 2026 growth run): 16-19 visitors a day gave 1 Play tap, and history posts
    # sent people to the generic today/ page. A band page has a Listen box playing that band, so when the moment's band
    # is on HeavyMusix Radio the link goes there (as the hand-written Iron Maiden posts already do).
    page, more = "today/", "More moments from today in metal history on heavymusix.com"
    bp = _band_page(h.get("band", ""), star)
    if bp:
        page, more = bp[0], f"Hear {bp[1]} free on HeavyMusix Radio. Press play on heavymusix.com"
    return {"kicker": kick, "big": big, "body": clip(h["text"], 230),
            "hook": "🕯️ TODAY IN METAL HISTORY" if died else "⚡ TODAY IN METAL HISTORY ⚡",
            "text": f"{h['year']}: {clip(h['text'], 330)}",
            "ask": ("Share a favorite memory below 🖤" if died else
                    ("Where were you when you first heard them? 👇" if question else "Did you know this one? 👇")),
            "page": page, "more": more,
            "tags": " ".join(band_tags(h["text"], 2)) + " " + TAGS + " #metalhistory"}


def _shows(day):
    """Metal shows this week, worldwide (owner, Dec 20, 2026: posts are for the whole world, not Arizona)."""
    end = (day + datetime.timedelta(days=7)).isoformat()
    try:
        cities = js("world-shows.js", "WORLD")["cities"]
    except Exception:
        return None
    picks, seen = [], set()
    for c in cities:
        for s in c[4]:   # [date, bands, venue, {extras}]: extra fields may be added, so read by position
            d, bands, venue = s[0], s[1], s[2]
            if day.isoformat() <= d < end:
                picks.append((d, bands.split(",")[0].split(":")[0].strip(), venue, c[1], c[2]))
    if not picks:
        return None
    picks.sort()
    lines = []
    for d, band, venue, city, country in picks:
        if city in seen:
            continue
        seen.add(city)
        place = city if country == "United States" else f"{city}, {country}"
        lines.append(f"{datetime.date.fromisoformat(d):%a}: {band} at {venue}, {place}")
        if len(lines) == 4:
            break
    w = _world_numbers()
    return {"kicker": "Metal shows this week", "big": f"{len(picks)} shows worldwide",
            "body": clip(" · ".join(lines), 230), "hook": "🎟️ METAL SHOWS THIS WEEK 🎟️",
            "text": "Metal shows this week around the world:\n\n" + "\n".join(lines)
                    + ("\n…and more" if len(picks) > len(lines) else "")
                    + (f"\n\nFind yours: {w[0]} cities in {w[1]} countries." if w else ""),
            "ask": "Which show are you hitting, and where? 🤘", "page": "metal-shows.html",
            "more": "Shows near you, anywhere in the world, on heavymusix.com",
            "tags": TAGS + " #livemusic #metalshows"}


def _tip(day):
    tips = js("tips.js", "TIPS")
    if not tips:
        return None
    t = tips[day.toordinal() * 3 % len(tips)]   # a different tip each day it is used
    # Question first (owner, Dec 21, 2026): the band's real question is the hook, the tip is the answer.
    try:
        q = json.load(open("social/tip_questions.json")).get(t["id"], "")
    except Exception:
        q = ""
    if q:
        return {"kicker": "Bands ask", "big": clip(q, 70), "body": t["title"] + ". " + first_sentence(t["text"], 200),
                "hook": "🎸 " + q, "text": f"{q}\n\nAnswer: {t['title']}.\n\n{clip(t['text'], 330)}",
                "ask": "Bands: what's your question? Drop it below and we'll answer it 👇", "page": "series.html",
                "more": "Three new free tips for bands every day on heavymusix.com",
                "tags": TAGS + " #bandlife #musicbusiness #unsignedbands"}
    return {"kicker": "Tip for bands", "big": clip(t["title"], 60), "body": first_sentence(t["text"], 230),
            "hook": "🎸 TIP FOR BANDS 🎸", "text": f"Tip for bands: {t['title']}\n\n{clip(t['text'], 330)}",
            "ask": "Bands: what's the best advice you ever got? 👇", "page": "series.html",
            "more": "Three new free tips for bands every day on heavymusix.com",
            "tags": TAGS + " #bandlife #musicbusiness #unsignedbands"}


PROMOS = {
    "radio": {"kicker": "Tired of searching?", "big": "Metal in one place",
              "body": "Tired of searching for metal? Heavy was too. Radio, shows and news, all in one place. Free. No sign-up.",
              "hook": "🤘 TIRED OF SEARCHING FOR METAL? 🤘",
              "text": "\"I love metal and got tired of searching for it, so I put it all in one place.\" Heavy, HeavyMusix\n\nRadio, shows near you and metal news. Free. No sign-up. Just press play.",
              "ask": "What should we crank next? 👇", "page": "", "more": "Press play at heavymusix.com",
              "tags": TAGS + " #metalradio #newmetal"},
    "bands": {"kicker": "Got a band?", "big": "Built for bands",
              "body": "You make the music. We pick by the music alone, never for money. Free, never exclusive. Band submissions open soon.",
              "hook": "🤘 GOT A BAND? 🤘",
              "text": "You make the music. HeavyMusix picks songs for the radio by the music alone, never for money. Free, never exclusive.\n\nFree tips every day, a Fair Deal calculator to check any offer, and band submissions open soon. Get ready now.",
              "ask": "Bands: what's the hardest part of the business for you? 👇", "page": "submit.html",
              "more": "Everything for bands on heavymusix.com", "tags": TAGS + " #unsignedbands #bandlife #undergroundmetal"},
    "email": {"kicker": "Free weekly email", "big": "Join the family",
              "body": "Metal shows, the week's biggest metal news and tips for bands, every Tuesday morning. Free. Unsubscribe anytime.",
              "hook": "📬 THE HEAVYMUSIX EMAIL 📬",
              "text": "One email a week, every Tuesday morning: metal shows, the week's biggest metal news and tips for bands.\n\nFree. Unsubscribe anytime.",
              "ask": "Join the family 🤘", "page": "newsletter.html", "more": "Sign up free on heavymusix.com",
              "tags": TAGS + " #metalhead"},
}


def _world_numbers():
    """(cities, countries) from world-shows.js, or None."""
    try:
        w = js("world-shows.js", "WORLD")
        return len(w["cities"]), len({c[2] for c in w["cities"]})
    except Exception:
        return None


def _hub(day):
    """Thursday evening: the metal hub, shows and news in your city anywhere (owner, Dec 20, 2026)."""
    w = _world_numbers()
    if not w:
        return None
    return {"kicker": "Your metal shows", "big": f"{w[0]} cities",
            "body": f"Metal shows in {w[0]} cities across {w[1]} countries, plus local metal news. Pick your city once and it's always first.",
            "hook": "🌍 YOUR METAL SHOWS, WORLDWIDE 🌍",
            "text": f"Find your metal shows! HeavyMusix now lists metal shows in {w[0]} cities across {w[1]} countries, plus local metal news.\n\nPick your city once and it's always first. Don't see it? Request it and we'll add it.",
            "ask": "Drop your city below 👇", "page": "metal-shows.html",
            "more": "Find your metal shows on heavymusix.com", "tags": TAGS + " #metalconcert #livemetal #metalshows"}


# Fan questions (Dec 21, 2026; owner: "posting things like what's your fav band ... fun"). Promos were our weakest
# posts (5-30 views) and Threads/Facebook reward replies, so three afternoons a week ask fans a real question instead.
# Never engagement bait ("comment YES", "tag 3 friends"), never genre labels, never a promise to play a band.
# Dec 26, 2026 (Heavy: "asking questions on social we not only collect data from answers we can suttle promote"): each question has
# its own quiet, true reason to visit (page, line) instead of one plug for all, and the ones marked "learn" tell us how to run
# HeavyMusix better. Answers are saved in social/fan_answers.json (rules there). Never ask for age, address, money or health.
QUESTIONS = [
    ("Favorite band right now?", "Who's your favorite band right now, and what's the song that hooked you?", "bands.html", "See if we play them: search every band on heavymusix.com"),
    ("First metal show?", "What was the first metal show you ever went to? Who played, and where?", "metal-shows.html", "Find your next one: metal shows near you on heavymusix.com"),
    ("Save one album", "Your house is on fire. You can save ONE metal album. Which one?", "", "Free metal radio while you decide: heavymusix.com"),
    ("Gateway song", "What song got you into metal? Be honest, we won't judge... much.", "", "Old favorites and new blood: free metal radio, 24/7 on heavymusix.com"),
    ("Best show this year", "Best band you saw live this year? Tell us the city too.", "metal-shows.html", "See who's coming to your city on heavymusix.com"),
    ("Local legends", "Name a local band from your city that everyone should hear.", "bands.html", "Meet more bands you haven't heard yet on heavymusix.com"),
    ("On repeat", "What's on repeat for you this week?", "", "Need something new? Free metal radio, 24/7 on heavymusix.com"),
    ("Opening track", "Greatest opening track on a metal album, ever? Go.", "", "Crank it while you think: free metal radio on heavymusix.com"),
    ("Most-worn shirt", "Which band shirt have you worn the most? Bonus points for holes.", "metal-shows.html", "Get the next one at the merch table: metal shows near you on heavymusix.com"),
    ("Album cover", "Favorite metal album cover of all time?", "album-anniversaries.html", "See which classic albums have a big birthday this year on heavymusix.com"),
    ("Loudest show", "Loudest show you've ever been to? Are your ears still ringing?", "metal-shows.html", "Find your next loud night on heavymusix.com"),
    ("Dream lineup", "Build a 3-band dream bill. Who opens, who headlines?", "metal-shows.html", "See the real bills near you on heavymusix.com"),
    ("Underrated", "Most underrated band in metal? Make your case.", "bands.html", "Find your next favorite band on heavymusix.com"),
    ("Car or headphones", "Where does metal hit hardest: car, headphones, gym or the pit?", "gym.html", "For the gym crowd: a heavy workout mix, free on heavymusix.com"),        # learn
    ("How did you find them?", "Think of the last new band you fell for. How did you find them: a friend, a show, a playlist, a video?", "bands.html", "Or find the next one here: heavymusix.com"),        # learn
    ("The show you missed", "Ever find out a band played your town the day after? Who was it?", "metal-shows.html", "Never again: metal shows near you on heavymusix.com"),        # learn
    ("What kills a station?", "What makes you turn off a metal station: too many ads, the same songs, too much talking?", "", "Try ours and tell us the truth: free metal radio, 24/7 on heavymusix.com"),        # learn
    ("When do you press play?", "When do you play metal the most: morning coffee, work, the drive home, late at night?", "", "We're on for all of it. Free metal radio on heavymusix.com"),        # learn
    ("One metal email a week", "If you got one metal email a week, what would you want in it: shows near you, new songs, or news?", "newsletter.html", "Ours is free and comes Tuesdays: heavymusix.com"),        # learn
]


_QMEMO = {}


def _question(day, night=False, _depth=0):
    # One question a day at most (Tuesday can have two), so walking the list by date never repeats one within two weeks.
    n = len(QUESTIONS)
    # Auditor, Dec 27, 2026: the old walk (one step a day) gave the 1:41 PM and the 8:41 PM question the same start, so the
    # plan showed "Local legends" three days running and "Opening track" two nights running. Two steps a day, the night one
    # odd, so no question can come back within 9 days even before posted.json is checked.
    i = (2 * day.toordinal() + (1 if night else 0)) % n
    # Dec 26, 2026 (social manager): night questions made the date walk repeat ("Gateway song" Dec 22, then planned Dec 27),
    # so skip any question posted in the last 14 days (social/posted.json keys are "YYYY-MM-DD-slot").
    recent = set()
    try:
        cut = (day - datetime.timedelta(days=14)).isoformat()
        own = f"{day.isoformat()}-{'night' if night else 'afternoon'}"   # the same day's other question counts too
        for k, v in json.load(open("social/posted.json", encoding="utf-8")).items():
            w = str(v.get("what", ""))
            if k[:10] >= cut and k[:10] <= day.isoformat() and k != own and w.startswith("MetalHeads, tell us: "):
                recent.add(w[len("MetalHeads, tell us: "):])
    except Exception:
        pass
    # Posts auditor, Dec 28, 2026: skipping posted questions made two nights land on the same one ("Most-worn shirt"
    # Jan 5 and Jan 6). Also skip what the 6 days before would ask.
    # Second look, Dec 29, 2026: looking one level deep guessed the days before wrongly, so "Loudest show" was still planned
    # for both Jan 6 and Jan 7. Each day before today is now worked out in full, back to today; older ones are in posted.json.
    for back in range(1, 7):
        bd = day - datetime.timedelta(days=back)
        if bd < datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7))).date():
            break
        for nt in (False, True):
            if (bd, nt) not in _QMEMO:
                _QMEMO[(bd, nt)] = _question(bd, nt)["big"]
            if len(recent) < n - 1:
                recent.add(_QMEMO[(bd, nt)])
    for step in range(n):
        if QUESTIONS[(i + step) % n][0] not in recent:
            i = (i + step) % n
            break
    big, text, page, more = QUESTIONS[i]
    return {"kicker": "MetalHeads, tell us", "big": big, "body": text,
            "hook": "🤘 METALHEADS, TELL US 🤘", "text": text,
            "ask": "Drop your answer below 👇", "page": page, "more": more,
            "tags": TAGS + " #metalfamily #metalcommunity"}


def _fair(day):
    """An evening with no band story (Heavy, Dec 26, 2026, on why the fair-metal posts weren't on Instagram, YouTube and TikTok:
    "Why wouldn't you?"): one of them runs instead of the plain radio promo, so it gets a video. Never one the 11:41 AM post uses that day."""
    pool = [p for p in _site_promos() if p["kicker"] in ("Let's make metal fair", "Metal, no strings") and p["big"] != _promo(day)["big"]]
    return dict(pool[(day.toordinal() // 2) % len(pool)]) if pool else dict(PROMOS["radio"])


def _sunday(h):
    """Sunday evening (Dec 23, 2026): the email promo alone got 7 YouTube views, history hundreds. So history is the
    hook and the free Tuesday email is the reason to tap; the plain promo only runs when there's no history."""
    if not h:
        return dict(PROMOS["email"])
    return dict(h, page="newsletter.html", more="Get the week's metal in one free email every Tuesday. Sign up on heavymusix.com")


# ---------- Six posts a day (Heavy, Dec 26, 2026: "why are you not just blasting every few hours? Sending site promos on
# rotations"). Threads, Facebook and Bluesky get a post every 2-3 hours from 8:41 AM to 8:41 PM Arizona. The three new ones are
# picture posts: 11:41 AM a site promo with one specific reason, 3:41 PM a band to hear, 8:41 PM a fan question or another promo.
# Instagram stays at 2 a day and YouTube at 2-3: our promos got 8-55 views there and famous-band stories 1,000+.
SLOT_STARTS = [(8, 0, "morning"), (11, 30, "midday"), (13, 0, "afternoon"), (15, 30, "matinee"), (17, 0, "evening"), (20, 30, "night")]
EXTRA_SLOTS = ("midday", "matinee", "night")


def slot_now(now):
    """The slot a timed start belongs to: the latest one whose time has come."""
    due = [s for h, m, s in SLOT_STARTS if (now.hour, now.minute) >= (h, m)]
    return due[-1] if due else "morning"


def _site_promos():
    w = _world_numbers()
    n = len([f for f in os.listdir("bands") if f.endswith(".html")]) if os.path.isdir("bands") else 0
    out = [dict(PROMOS["radio"])]
    if w:
        out.append({"kicker": "Never miss a show", "big": "Is your band coming to town?",
            "body": f"Metal shows in {w[0]} cities across {w[1]} countries. Pick your city once and it's always first.",
            "hook": "🎟️ EVER FIND OUT ABOUT A SHOW THE DAY AFTER?", "text": f"Never again. HeavyMusix lists metal shows in {w[0]} cities across {w[1]} countries. Pick yours once and it's always first. Free, no sign-up.",
            "ask": "What show did you miss that still hurts? 👇", "page": "metal-shows.html", "more": "Find your city on heavymusix.com", "tags": TAGS + " #metalshows #livemusic"})
    out.append({"kicker": "One free email", "big": "The week in metal, in 2 minutes",
            "body": "The biggest stories and the shows coming up. Every Tuesday. Leave in one click.",
            "hook": "📬 TOO MUCH METAL NEWS TO KEEP UP WITH?", "text": "Get the week in one free email: the biggest stories and the shows coming up. Every Tuesday morning. One click to leave, and we never share your address.",
            "ask": "What do you want more of: news or shows? 👇", "page": "newsletter.html", "more": "Join free on heavymusix.com", "tags": TAGS + " #metalhead"})
    out.append({"kicker": "Your metal birthday", "big": "Which metal albums came out the year you were born?",
            "body": "Type in your birthday, see the albums, then press play. Nothing is saved.",
            "hook": "🎂 WHICH METAL ALBUMS CAME OUT THE YEAR YOU WERE BORN?", "text": "Type in your birthday and find out, then press play on them. Free, no sign-up, and your birthday never leaves your phone.",
            "ask": "What album did you get? 👇", "page": "birthday.html", "more": "Find yours on heavymusix.com", "tags": TAGS + " #metalhistory"})
    if n:
        out.append({"kicker": "Find your band", "big": f"{n} metal bands, one press each",
            "body": "Every band has a page: songs, albums in order, tour dates when they're touring. Press play, free.",
            "hook": f"🤘 {n} METAL BANDS. ONE PRESS EACH.", "text": f"{n} bands on HeavyMusix, each with its own page: their songs, albums in order, and tour dates when they're touring. Press play and hear them. Free, no sign-up.",
            "ask": "Which band do you look up first? 👇", "page": "bands.html", "more": "Find your band on heavymusix.com", "tags": TAGS})
    # Let's make metal fair (Heavy, Dec 26, 2026: "We need to promote what's free and how we are going to help you", then "Not directly
    # attacking just why we are better"). Only what WE do and why it's good for bands and fans: no "they", no comparison, no digs.
    # Every line must be something people can use today; no ad claims (YouTube can play ads on our radio).
    fair = "#MakeMetalFair "
    out.append({"kicker": "Let's make metal fair", "big": "Every band we play gets its own page. Free.",
            "body": "Bio, albums in order, tour dates and songs to play. We pick for the music. Bands never pay.",
            "hook": "🤘 YOUR MUSIC. YOUR PAGE. NO BILL. 🤘", "text": "When we play a band, we build it a page: bio, albums in order, tour dates and songs to play.\n\nIt's free, because the music earned it. Bands never pay to be here.",
            "ask": "Which band should more people know about? 👇", "page": "bands.html", "more": "Meet the bands on heavymusix.com", "tags": fair + TAGS + " #bandlife"})
    out.append({"kicker": "Let's make metal fair", "big": "Every song here earned its spot",
            "body": "HeavyMusix Radio picks for the music. New bands play right next to the legends.",
            "hook": "🤘 PICKED FOR THE MUSIC. NOTHING ELSE. 🤘", "text": "Every song on HeavyMusix Radio is there because it's good metal. New bands play right next to the legends, and no band pays to be heard. Ever.",
            "ask": "Which band deserves more airplay? 👇", "page": "", "more": "Press play free: heavymusix.com", "tags": fair + TAGS + " #metalradio"})
    # Fair venues (Heavy, Dec 26, 2026: "Something for bands and fans to know"). Only clubs confirmed on two sources get the line.
    # Posts auditor, Jan 1, 2027: the big line said "The band keeps every dollar" for any shirt, which is only true at the
    # clubs we marked; now it asks which clubs, and the text says the club takes no cut (not that every dollar is profit).
    out.append({"kicker": "Let's make metal fair", "big": "Which clubs let bands keep their merch money?",
            "body": "Tap Club info on any show. When a club lets bands keep 100% of their merch, we say so.",
            "hook": "🤘 WHICH CLUBS LET BANDS KEEP THEIR MERCH MONEY? 🤘", "text": "Tap Club info on any show on HeavyMusix. When a club lets bands keep 100% of their merch, we tell you, so you know the club takes no cut of your shirt money.\n\nWe only mark it once we've checked it. More clubs every night.",
            "ask": "What's the best band shirt you ever bought at a show? 👇", "page": "metal-shows.html", "more": "Find your city on heavymusix.com", "tags": fair + TAGS + " #bandmerch #supportlocalmusic"})
    # Support local metal (Heavy, Dec 27, 2026: "supporting local metal pay for shows and buy something if you liked them").
    out.append({"kicker": "Support local metal", "big": "Pay the cover. Buy the shirt.",
            "body": "Liked the band? Grab a shirt, a patch or a CD. That's how your local scene stays alive.",
            "hook": "🤘 LOVE YOUR LOCAL SCENE? SHOW UP. 🤘", "text": "Your local bands live on two things: people at the show and money at the merch table.\n\nPay the cover. If you liked them, buy something: a shirt, a patch, a CD. Every dollar keeps them playing.\n\nFind metal shows near you on HeavyMusix, free.",
            "ask": "Which local band should everyone go see? 👇", "page": "metal-shows.html", "more": "Find shows near you on heavymusix.com", "tags": TAGS + " #supportlocalmusic #localmetal #bandmerch"})
    out.append({"kicker": "Let's make metal fair", "big": "Know who gets paid before you sign",
            "body": "Put the numbers in our Fair Deal calculator and see the split in plain words. Free, nothing saved.",
            "hook": "🤘 BANDS: KNOW YOUR NUMBERS FIRST 🤘", "text": "Got an offer? Put the numbers in our free Fair Deal calculator and see who gets paid what, in plain words. It's education, not legal advice.",
            "ask": "What do you wish you knew before your first deal? 👇", "page": "fair-deal.html", "more": "Free on heavymusix.com", "tags": fair + TAGS + " #bandlife #musicbusiness"})
    out.append({"kicker": "Let's make metal fair", "big": "Everything we know about the business. Free.",
            "body": "Every tip we've posted on booking, money, merch and deals, in one place. It comes with the Tuesday email.",
            "hook": "🤘 BANDS: THIS IS YOURS. FREE. 🤘", "text": "The Band Survival Kit: every booking, money, merch and deal tip we've posted, in one place you can print. It comes with the free Tuesday email.\n\nWhen bands know the business, everybody in metal wins.",
            "ask": "What's the hardest part of running a band? 👇", "page": "newsletter.html", "more": "Get it free on heavymusix.com", "tags": fair + TAGS + " #bandlife"})
    out.append({"kicker": "Metal, no strings", "big": "Just press play",
            "body": "No account. No card. No app to install. Metal radio, shows near you and news, free.",
            "hook": "🤘 NO ACCOUNT. NO CARD. JUST METAL. 🤘", "text": "Metal radio, shows near you and news, all in one place. Free, with nothing to sign up for. Just press play.",
            "ask": "What are you playing first? 👇", "page": "", "more": "Press play at heavymusix.com", "tags": TAGS + " #metalradio"})
    return out


def _promo(day, offset=0):
    p = _site_promos()
    return p[(day.toordinal() + offset) % len(p)]


_HEAR_OK = None
_HEAR_MEMO = {}
_HEAR_EPOCH = datetime.date(2026, 12, 20)


def _hear_pool():
    """Radio bands with a bio and 2+ songs on their page, in a fixed shuffled order (read once per run)."""
    global _HEAR_OK
    if _HEAR_OK is None:
        import hashlib
        try:
            bands = json.load(open("show/bands.json", encoding="utf-8"))
        except Exception:
            bands = {}
        ok = []
        for k, b in bands.items():
            if not b.get("bio") or "Anselmo" in b["bio"] or not os.path.exists(f"bands/{k}.html"):
                continue
            m = re.search(r'data-playband="([^"]+)"', open(f"bands/{k}.html", encoding="utf-8").read())
            songs = len(m.group(1).split(",")) if m else 0
            if songs >= 2:
                ok.append((k, b, songs))
        ok.sort(key=lambda x: hashlib.md5(x[0].encode()).hexdigest())
        _HEAR_OK = ok
    return _HEAR_OK


def _posted_heads(day, days=7):
    """What led each post that really went out in the `days` days before `day` (posted.json "what", before the colon)."""
    try:
        posted = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        return set()
    cut = (day - datetime.timedelta(days=days)).isoformat()
    return {str(v.get("what", "")).split(":")[0].strip() for k, v in posted.items() if cut <= k[:10] < day.isoformat()}


def _hear(day, famous=False):
    """A band on the radio to press play on: a famous one and a lesser-known one on alternate days, never the same twice until
    all have had a turn. Picked by rotation only, never by any deal."""
    key = (day, famous)
    if key not in _HEAR_MEMO:
        _HEAR_MEMO[key] = _hear_pick(day, famous)
    return _HEAR_MEMO[key]


def _hear_pick(day, famous):
    ok = _hear_pool()
    big = [x for x in ok if x[1]["name"] in BIG_NAMES]
    rest = [x for x in ok if x[1]["name"] not in BIG_NAMES]
    # Dec 26, 2026: about two days in three are a famous band (known-band Shorts get about 1,000+ views, others 80-700).
    # famous=True is the spare for a morning or evening with no story: always a famous band, never one of the 3:41 PM
    # bands 3 days either side, nor one this slot used in the 3 days before.
    n = day.toordinal()
    is_big = famous or n % 3 != 2
    if famous:
        big = [x for x in big if x[2] >= 4] or big     # "2 songs" is a weak promise for a famous name
    pool = (big if is_big else rest) or ok
    # Dec 26, 2026 (growth run): skip bands that a hand-written queue.json post covers within 3 days either side
    # (Anthrax and Metallica were set to run twice on one day, Black Sabbath and Judas Priest two days apart).
    busy = _queue_bands(day)
    pool = [x for x in pool if x[0] not in busy and x[1]["name"] not in busy] or pool
    if not pool:
        return None
    if famous:
        import datetime as _dt
        # Posts auditor, Dec 27, 2026: 3 days either side let the same "N songs. Free. Press play." post run twice in a
        # week (Testament Dec 27 matinee and Dec 31 morning; Exodus Dec 28 and Jan 1). Now 7 days either side.
        near = {(_hear(day + _dt.timedelta(days=i)) or {}).get("kicker") for i in range(-7, 8)} | _posted_heads(day)
        # Earlier mornings are worked out in date order from a fixed start, so every run agrees on them.
        d = max(_HEAR_EPOCH, day - _dt.timedelta(days=60))
        while d < day - _dt.timedelta(days=3):
            _hear(d, famous=True); d += _dt.timedelta(days=1)
        near |= {(_hear(day - _dt.timedelta(days=i), famous=True) or {}).get("kicker") for i in (1, 2, 3)
                 if day - _dt.timedelta(days=i) >= _HEAR_EPOCH and not _queued(day - _dt.timedelta(days=i), "morning")}
        # Every famous band used within 7 days: fall back to the old 3-day window before repeating anything closer.
        near3 = {(_hear(day + _dt.timedelta(days=i)) or {}).get("kicker") for i in range(-3, 4)} | _posted_heads(day, 3)
        near3 |= {(_hear(day - _dt.timedelta(days=i), famous=True) or {}).get("kicker") for i in (1, 2, 3)
                  if day - _dt.timedelta(days=i) >= _HEAR_EPOCH and not _queued(day - _dt.timedelta(days=i), "morning")}
        rot = [pool[(n + i) % len(pool)] for i in range(len(pool))]
        k, b, songs = next((x for x in rot if x[1]["name"] not in near), None) or next((x for x in rot if x[1]["name"] not in near3), rot[0])
    else:
        # Posts auditor, Dec 27, 2026: the 3:41 PM rotation shifted whenever the pool changed size and ran Testament on
        # Dec 24 and 27, Exodus on Dec 22 and 28, Slipknot Dec 25 and Jan 3. Never a band that led a post in the 7 days
        # before (posted.json for days already out, this same pick for days still to come).
        import datetime as _dt
        today = _dt.date.today()
        avoid = _posted_heads(day)
        for i in range(1, 8):
            d = day - _dt.timedelta(days=i)
            if d >= today:
                avoid.add((_hear(d) or {}).get("kicker"))
        start = (n - n // 3 if is_big else n // 3) % len(pool)
        k, b, songs = next((pool[(start + i) % len(pool)] for i in range(len(pool)) if pool[(start + i) % len(pool)][1]["name"] not in avoid), pool[start])
    line = first_sentence(b["bio"])
    from urllib.parse import quote
    return {"kicker": b["name"], "big": f"{songs} songs. Free. Press play.", "body": "On HeavyMusix Radio, all day and all night. No sign-up. Which one do you play first?", "hook": f"▶️ {b['name'].upper()}. {songs} SONGS. FREE.",
            "text": clip(line, 300), "ask": "Best song of theirs? 👇", "page": f"bands/{quote(k)}.html",
            "more": f"Hear {b['name']} free, no sign-up, on heavymusix.com", "tags": " ".join(band_tags(b["name"], 1)) + " " + TAGS,
            "yt_title": f"{b['name']}: {songs} songs, free, press play",
            # Social manager, Dec 28, 2026: no YouTube Short for the plain "N songs. Free. Press play." ad. Ad Shorts got
            # 58 (Testament Dec 27) and 3 (Exodus Dec 28) views; story Shorts 959-2,234 the same week, and every upload
            # spends YouTube daily allowance the playlist needs. The 3:41 PM Short now comes only from a checked story
            # (queue.json "third_short": true, or _afternoon_story). Undo: put back "third_short": b["name"] in BIG_NAMES.
            "third_short": False}


def week_band(day):
    """This week's entry in social/band_of_week.json (Monday to Sunday), or None."""
    try:
        weeks = json.load(open("social/band_of_week.json", encoding="utf-8"))["weeks"]
    except Exception:
        return None
    mon = (day - datetime.timedelta(days=day.weekday())).isoformat()
    w = next((w for w in weeks if w.get("start") == mon), None)
    return w if w and os.path.exists(f"bands/{w['slug']}.html") else None


def _week_band(day):
    """Band of the Week (Heavy, Dec 26, 2026: "Do it partner"): a smaller band we play gets a week of posts, free. Never by any deal."""
    w = week_band(day)
    p = ((w or {}).get("posts") or {}).get(("mon", "tue", "wed", "thu", "fri", "sat", "sun")[day.weekday()])
    if not p:
        return None
    from urllib.parse import quote
    big, body, ask = p
    return {"kicker": f"Band of the Week: {w['band']}", "big": big, "body": body, "hook": f"🤘 BAND OF THE WEEK: {w['band'].upper()} 🤘",
            "text": f"{big}\n\n{body}", "ask": ask, "page": f"bands/{quote(w['slug'])}.html",
            "more": f"Hear {w['band']} free, no sign-up, on heavymusix.com", "tags": " ".join(band_tags(w["band"], 1)) + " " + TAGS,
            "yt_title": f"{w['band']}: {big}", "collabs": [w["slug"]]}


def _queue_bands(day, days=3):
    """Band page slugs and famous names used by hand-written queue.json posts within `days` of this day."""
    from urllib.parse import unquote
    try:
        q = json.load(open("social/queue.json", encoding="utf-8"))
    except Exception:
        return set()
    lo, hi = (day - datetime.timedelta(days=days)).isoformat(), (day + datetime.timedelta(days=days)).isoformat()
    out = set()
    for e in q:
        if not (lo <= e.get("date", "") <= hi):
            continue
        m = re.match(r"bands/(.+)\.html", e.get("page", ""))
        if m:
            out.add(unquote(m.group(1)))
        out |= _names_in(" ".join(str(e.get(k, "")) for k in ("kicker", "big", "yt_title")))
    return out


def _queued(day, slot):
    """The hand-written entry for this day and slot in social/queue.json, or None."""
    try:
        q = json.load(open("social/queue.json", encoding="utf-8"))
    except Exception:
        return None
    return next((e for e in q if e.get("date") == day.isoformat() and e.get("slot") == slot), None)


def _names_in(text):
    return {n for n in BIG_NAMES if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text)}


def _recent_names(day, days=2):
    """Famous bands that led a post in the last `days` days (Auditor, Dec 26, 2026: a Lars Ulrich post on Dec 26 evening was
    followed by a Metallica moment the next afternoon; Heavy: "Max out posts. But again concerned on issues and spam")."""
    try:
        posted = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        return set()
    cut = (day - datetime.timedelta(days=days)).isoformat()
    heads = " ".join(str(v.get("what", "")).split(":")[0] for k, v in posted.items() if cut <= k[:10] < day.isoformat())
    return _names_in(heads)


def _famous_extra(day):
    """Third Short of the day (Dec 26, 2026; owner: "Why are we not posting more"): a famous band's moment from today that
    the morning and evening posts don't cover. Shorts led by a famous band get about 1,000-1,350 views each, even three in
    one day (Dec 24); the rest get 8-690. No famous moment left = None, so the usual question or tip runs and YouTube is skipped."""
    if _queued(day, "afternoon"):
        return None
    taken = ""
    for slot in ("morning", "evening"):
        it = _queued(day, slot) or plan(day, slot) or {}
        taken += " " + " ".join(str(it.get(k, "")) for k in ("kicker", "big", "body", "hook", "text"))
    used = _names_in(taken) | _recent_names(day)
    all_hist = js("history.js", "HISTORY").get(day.strftime("%m-%d"), [])
    good = [h for h in all_hist if h.get("type") not in ("Died", "Remembering") and _hist_score(h, day) >= 4
            and _names_in(first_sentence(h["text"])) and not (_names_in(h["text"]) & used)]
    if not good:
        return None
    best = max(good, key=lambda x: (_hist_score(x, day), -x["year"]))
    it = _history(day, skip=" ".join(clip(h["text"], 330) for h in all_hist if h is not best))
    return dict(it, third_short=True) if it else None


def _night_story(day):
    """A metal history moment for 8:41 PM that no other post today uses, about no famous band led in the last 2 days."""
    taken = ""
    for slot in ("morning", "afternoon", "evening"):
        it = _queued(day, slot) or plan(day, slot) or {}
        taken += " " + " ".join(str(it.get(k, "")) for k in ("kicker", "big", "body", "hook", "text"))
    used = _names_in(taken) | _recent_names(day)
    all_hist = js("history.js", "HISTORY").get(day.strftime("%m-%d"), [])
    skip = " ".join(clip(h["text"], 330) for h in all_hist
                    if clip(h["text"], 330) in taken or (_names_in(h["text"]) & used) or h.get("type") in ("Died", "Remembering"))
    if all_hist and all(clip(h["text"], 330) in skip for h in all_hist):
        return None
    return _history(day, skip=skip) if all_hist else None


_STOP = {"metal", "metalheads", "heavymusix", "press", "songs", "every", "their", "there", "where", "which", "about", "free.", "band's", "bands"}


def _words(text):
    return {w for w in re.findall(r"[a-z']{5,}", (text or "").lower()) if w not in _STOP}


def _night_promo(day):
    """The 8:41 PM promo: 6 days from its 11:41 AM run (the most 12 promos allow), unless a hand-written post within 7 days
    says the same thing (Posts auditor, Dec 27, 2026: "Support local metal: pay the cover, buy the shirt" was set for Jan 1,
    four days after the queued "Your local club needs you" post). Then the next-farthest promo that doesn't."""
    try:
        q = json.load(open("social/queue.json", encoding="utf-8"))
    except Exception:
        q = []
    lo, hi = (day - datetime.timedelta(days=7)).isoformat(), (day + datetime.timedelta(days=7)).isoformat()
    near = " ".join(str(e.get("kicker", "")) for e in q if lo <= e.get("date", "") <= hi)
    taken = _words(near)
    for off in (6, 5, 7, 4, 8):
        p = _promo(day, off)
        if not (_words(p["kicker"]) & taken) and not _promo_near(p, day):
            return p
    # Posts auditor, Dec 28, 2026: with 12 promos at 11:41 AM, every night promo repeats a midday one within 6 days
    # (birthday tool Dec 27 night and Jan 2 midday; "Everything we know about the business" Dec 28 midday and Jan 3 night).
    # No promo free of that = None, so the night falls back to a tip or a question instead of a repeat.
    return None


def _promo_posted(p, day, days=7):
    """True when this promo's headline really went out in the `days` days before `day` (posted.json "what")."""
    try:
        posted = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        return False
    cut = (day - datetime.timedelta(days=days)).isoformat()
    return any(p["big"] in str(v.get("what", "")) for k, v in posted.items() if cut <= k[:10] < day.isoformat())


def _promo_near(p, day):
    """True when the same promo runs at 11:41 AM within 6 days either side, or went out in the last 7 days."""
    if any(_promo(day + datetime.timedelta(days=i))["big"] == p["big"] for i in range(-6, 7)):
        return True
    return _promo_posted(p, day)


def _is_promo(it):
    """A post that sells HeavyMusix itself (a site promo, the radio promo, a fair-metal promo) rather than a story or question."""
    if not it:
        return False
    k = str(it.get("kicker", ""))
    kick = {p["kicker"] for p in _site_promos()} | {p["kicker"] for p in PROMOS.values()}
    return k in kick or k.startswith(("Fair to bands", "Let's make metal fair", "Metal, no strings"))


def _night_tip(day):
    """A tip for bands at 8:41 PM, unless the 5:41 PM post that day is already a tip."""
    ev = _queued(day, "evening") or plan(day, "evening") or {}
    return None if ev.get("kicker") in ("Tip for bands", "Bands ask") else _tip(day)


def _request_friday(day):
    """Request Friday (Heavy, Dec 28, 2026: 'Do what is best'): every Friday night asks which metal song to add.
    Posts auditor, Jan 1, 2027: the first one (Jan 1) was hand-queued and Jan 8 fell back to a plain question, so the
    plan now makes it every Friday; a queued night post still wins. Never promises a song will play."""
    if day.weekday() != 4:
        return None
    return {"kicker": "Request Friday", "big": "Which metal song should we add?",
            "body": "Name one metal song you want on HeavyMusix Radio. Heavy reads every request and picks what plays.",
            "hook": "🤘 REQUEST FRIDAY: WHAT SHOULD WE ADD? 🤘",
            "text": "It's Request Friday. Tell us one metal song you want on HeavyMusix Radio: any era, any kind of metal. "
                    "Heavy reads every request, every song gets a lyrics check, and he picks what plays.",
            "ask": "Band and song, drop it below 👇", "tags": "#RequestFriday #metal #HeavyMusix #metalhead",
            "page": "radio/", "more": "Hear what's already on HeavyMusix Radio, free, on heavymusix.com"}


def _plan(day, slot):
    """The post for this day and slot, with a fallback so there is always something worth posting."""
    wd = day.weekday()   # Mon=0
    if slot == "midday":
        # Posts auditor, Dec 28, 2026: skip the promo when the same one went out in the last 7 days (an older night
        # promo); a tip runs instead, unless that day's afternoon is already a tip, then a question.
        # Same run: no two promos back to back on Bluesky/Discord, so a promo-type 1:41 PM post (queue or plan) skips it too.
        order = [lambda: None if (_promo_posted(_promo(day), day) or _is_promo(_queued(day, "afternoon") or plan(day, "afternoon"))) else _promo(day),
                 lambda: None if (_queued(day, "afternoon") or plan(day, "afternoon") or {}).get("kicker") in ("Tip for bands", "Bands ask") else _tip(day),
                 lambda: _question(day), lambda: _promo(day)]
    elif slot == "matinee":
        order = [lambda: _week_band(day) if wd != 3 else None, lambda: _hear(day), lambda: _promo(day, 2)]
    elif slot == "night":   # a question on the days the afternoon post isn't one (Wed, Fri, Sun), else a second, different promo
        # Dec 26, 2026 (social manager): Wed/Fri/Sun assumed the afternoon was a question, but a queued post or the
        # famous-band extra often takes the afternoon, leaving the day with no question at all. Questions get our best
        # Threads views (19-20 vs 1-6) and feed social/fan_answers.json, so ask at night whenever the afternoon didn't.
        aft = _queued(day, "afternoon") or plan(day, "afternoon") or {}
        asked = aft.get("kicker") == "MetalHeads, tell us"
        # Auditor, Dec 27, 2026: offset 3 made each night promo the 11:41 AM promo three days later ("Metal in one place"
        # Dec 27 night, Dec 30 midday). 12 promos, offset 6: the same promo is at least 6 days apart on either side.
        # Posts auditor, Dec 27, 2026: with 12 promos cycling through 11:41 AM every 12 days, any night promo is the same
        # post as a midday one within 6 days (birthday tool Dec 27 night and Jan 2 midday; Fair business Dec 28 and Jan 3).
        # So the night after a question runs one of today's metal history stories (hub plan: stories first) and the
        # promo is only the fallback when today has no unused story.
        order = [lambda: _night_story(day), lambda: _night_promo(day), lambda: _night_tip(day), lambda: _question(day, night=True)] if (wd in (2, 4, 6) and asked) else [lambda: _question(day, night=True)]
        order = [lambda: _request_friday(day)] + order
    elif slot == "morning":
        order = [lambda: _week_band(day) if wd == 3 else None, lambda: _news(day), lambda: _history(day), lambda: _hear(day, famous=True)]
    elif slot == "afternoon":
        # Never the same kind as that day's evening post (evening: Mon shows/hub, Tue radio, Wed tip, Thu hub,
        # Fri bands, Sat history question, Sun email).
        # The worldwide shows post runs at most 3 times a week in all (here Tue; evenings Mon and Thu).
        # Tue: the hub only when Monday evening ran the shows list; if Monday fell back to the hub, ask fans instead
        # (Dec 21, 2026: two near-identical hub posts within a day).
        tue = [lambda: _hub(day)] if _shows(day - datetime.timedelta(days=1)) else [lambda: _question(day)]
        order = {0: [lambda: _tip(day)], 1: tue, 2: [lambda: _question(day)],
                 3: [lambda: _tip(day)], 4: [lambda: _question(day)], 5: [lambda: _tip(day)],
                 6: [lambda: _question(day)]}[wd]
        order = [lambda: _famous_extra(day)] + order + [lambda: dict(PROMOS["radio"])]
    else:
        # Dec 22, 2026: history gets ~270 views a post, promos 5-30, tips ~3, so Tue, Wed and Fri evenings lead with
        # today's most famous moment too (never the one the morning post used); the promo or tip is only the fallback.
        # Dec 22, 2026 (evening run): Thursday too; the hub/city post got 12 YouTube views vs 152-1,356 for news and
        # history Shorts, so it is now Thursday's fallback (it still runs Monday when there's no shows list and Tue afternoon).
        used = (plan(day, "morning") or {}).get("text", "")
        # Posts auditor, Dec 27, 2026: Dec 27 evening fell back to a Metallica moment the day after the Lars Ulrich post.
        # Skip moments about a famous band that led a post in the 3 days before.
        _rec = _recent_names(day, 3)
        used += " " + " ".join(clip(h["text"], 330) for h in js("history.js", "HISTORY").get(day.strftime("%m-%d"), [])
                               if _names_in(first_sentence(h["text"])) & _rec)
        hist = lambda q=False: _history(day, question=q, skip=used)
        order = {0: [lambda: _shows(day), lambda: _hub(day)], 1: [hist, lambda: _fair(day)], 2: [hist, lambda: _tip(day)],
                 3: [hist, lambda: _hub(day)], 4: [hist, lambda: dict(PROMOS["bands"])],
                 5: [lambda: hist(True)], 6: [lambda: _sunday(hist())]}[wd]
        order += [lambda: _history(day), lambda: _fair(day)]
    for f in order:
        it = f()
        if it:
            return it
    return dict(PROMOS["radio"])


def link(item, source):
    return f"{SITE}{item['page']}?utm_source={source}&utm_medium=social&utm_campaign=autopost"


# One clear ask per post, rotating through the four things we need (Heavy, Dec 27, 2026: "We need clicks emails listeners",
# then "Asking people to share and follow email and listen"). Each post carries one, picked from the post itself so the
# same post always says the same thing and a day's posts spread across all four. A queue post can set "cta" to choose.
ASKS = {
    "listen": "🎧 Press play: free metal radio, 24/7 at heavymusix.com",
    "share": "📤 Know a MetalHead who'd love this? Send it to them 🤘",
    "follow": "➕ Follow HeavyMusix for a metal moment every day",
    "email": "📬 The week in metal, one free email every Tuesday: heavymusix.com/join",
}


DAY_ASKS = ("listen", "share", "follow", "listen", "email", "share")   # 2 listen, 2 share, 1 follow, 1 email a day
SLOTS6 = ("morning", "midday", "afternoon", "matinee", "evening", "night")


def plan(day, slot):
    """_plan, plus which one ask this post ends with: shifted a step each day so every platform sees all four."""
    it = _plan(day, slot)
    if it and not it.get("cta") and slot in SLOTS6:
        it = dict(it, cta=DAY_ASKS[(SLOTS6.index(slot) + day.toordinal()) % 6])
    return it


def ask_for(item):
    if item.get("side") == "rock":
        return "➕ Follow HeavyMusix: metal and rock, every day"
    return _ask_for(item)


def _ask_for(item):
    k = item.get("cta")
    if k not in ASKS:
        k = "email" if str(item.get("page", "")).startswith("newsletter") else \
            ("listen", "share", "listen", "follow", "share")[sum(map(ord, item.get("big", "") + item.get("hook", ""))) % 5]   # listening counts double
    # Posts auditor, Dec 31, 2026: "Bands, save this" (Jan 5) gave the email address twice ("Free weekly email" in its own
    # line, then the email ask) and the gym post asked to press play twice. One clear ask per post: when the post's own
    # site line already asks the same thing, the closing ask becomes a share. Undo: delete these four lines.
    more = str(item.get("more", "")) + " " + str(item.get("page", ""))
    if (k == "email" and re.search(r"heavymusix\.com/join|free weekly email|newsletter", more, re.I)) or \
            (k == "listen" and re.search(r"press play|free metal radio|playlist", more, re.I)):
        # Second look, Jan 1, 2027: always falling back to "share" made it 37 of the next 59 queued posts. Shares and follows now
        # split evenly, because followers are the weak step. Undo: k = "share".
        k = ("follow", "share")[sum(map(ord, item.get("hook", "") + item.get("big", ""))) // 5 % 2]
    return ASKS[k]


def caption(item, source):
    """Hook, the checked facts, a question, then the site pitch. Instagram can't link in captions: 'link in bio'."""
    # Auditor, Jan 1, 2027: a chat-written queue post carried #hardcore (health check flagged it two weeks out). Genre
    # hashtags never go out on the metal side, whoever wrote the post ("No genre labels anywhere"). Undo: delete these lines.
    if item.get("side") != "rock" and item.get("tags"):
        item = dict(item, tags=re.sub(r"\s*#(?:" + GENRE_TAGS + r")\b", "", item["tags"], flags=re.I).strip())
    if source == "facebook_reel":
        # Dec 26, 2026: no links in a Facebook Reel's words (it can't be tapped there and Facebook shows link posts to
        # fewer people). autopost.py puts the tappable link in the first comment.
        return f"{item['hook']}\n\n{item['text']}\n\n{item['ask']}\n\n🎧 Free {'rock' if item.get('side') == 'rock' else 'metal radio'}, 24/7. Link in the first comment 👇\n\n{item['tags'].strip()}"
    where = "👉 Link in bio" if source in ("instagram", "tiktok") else "👉 " + link(item, source)
    # Links in these captions can't be tapped, so an email post gives an address short enough to type (Heavy, Dec 26, 2026:
    # "How do we build to get email and get to the site? Do we add the different links").
    if source in ("instagram", "tiktok") and item.get("page", "").startswith("newsletter"):
        where = "📬 Free weekly email: heavymusix.com/join\n" + where
    tags = ig_tags(item["tags"]) if source == "instagram" and item.get("side") != "rock" else item["tags"].strip()
    if source in ("instagram", "threads"):
        m = band_mentions(item.get("text", ""))
        if m:
            tags = " ".join(m) + "\n" + tags
    if source == "instagram" and dm_live() and item.get("side") != "rock":   # the DM robot sends the metal radio link
        where = "💬 Comment METAL and we'll DM you the free radio link 🤘\n" + where
    return (f"{item['hook']}\n\n{item['text']}\n\n{item['ask']}\n\n{item['more']}\n{where}\n\n{ask_for(item)}\n\n{tags}")


def dm_live():
    """True once scripts/comment_dm.py has really sent a DM (never promise a DM before that)."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "social", "comment_dm.json")) as f:
            st = json.load(f)
        return bool(st.get("live") or st.get("invite"))   # "invite": owner turned the invitation on (Dec 20, 2026)
    except Exception:
        return False


if __name__ == "__main__":
    import sys
    d = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
    # Auditor, Dec 27, 2026: show all six posts, with social/queue.json on top, as autopost.py sends them (the preview
    # left out the 11:41 AM, 3:41 PM and 8:41 PM posts, so repeats there were never seen).
    try:
        _qq = json.load(open("social/queue.json", encoding="utf-8"))
    except Exception:
        _qq = []
    for s in ("morning", "midday", "afternoon", "matinee", "evening", "night"):
        it = dict(plan(d, s) or {})
        src = "plan"
        for _e in _qq:
            if _e.get("date") == d.isoformat() and _e.get("slot") == s:
                it.update({k: v for k, v in _e.items() if v})
                src = "queue"
                break
        if not it.get("hook"):
            continue
        print(f"=== {d:%a %b %d} {s} ({src}): {it.get('kicker', '')} | {it.get('big', '')}\n{caption(it, 'instagram')}\n")
        # Growth, Dec 29, 2026: "big" is the video's first frame and the YouTube title. A bare band name there
        # ("New on HeavyMusix Radio: Praetor") got 32 views; the same kind of story with its hook in "big" (Trivium) got 1,002.
        if len(str(it.get("big", "")).split()) <= 3 and s in ("morning", "evening"):
            print(f"WARNING: {s} 'big' is only '{it.get('big')}': put the hook there (the band name goes in 'kicker').\n")
