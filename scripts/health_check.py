"""HeavyMusix site health check (runs on GitHub every 6 hours).
Checks that the site is up, every internal link works, and the robots are keeping
news, headlines and the show fresh. Writes health_report.md; exits 1 if anything is wrong."""
import datetime, glob, json, os, random, re, subprocess, sys, urllib.request

SITE = "https://heavymusix.com/"
AZ = datetime.timezone(datetime.timedelta(hours=-7))
now = datetime.datetime.now(AZ)
problems, notes = [], []


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "HeavyMusix-health-check"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


# 1. Key pages and a random sample of all pages answer
locs = re.findall(r"<loc>([^<]+)</loc>", open("sitemap.xml", encoding="utf-8").read())
must = [SITE, SITE + "news.html", SITE + "show.html", SITE + "bands.html", SITE + "search.html",
        SITE + "feed.xml", SITE + "sitemap.xml", SITE + "robots.txt", SITE + "radio.js", SITE + "show/episodes.json"]
for url in must + random.sample(locs, min(25, len(locs))):
    try:
        status, _ = get(url)
        if status != 200:
            problems.append(f"{url} answered {status}")
    except Exception as e:
        problems.append(f"{url} did not load ({e})")
notes.append(f"Checked {len(must)} key pages and {min(25, len(locs))} random pages of {len(locs)}.")

# 2. Every internal link on every page points to a real file
broken = set()
for f in glob.glob("*.html") + glob.glob("*/*.html"):
    for href in re.findall(r'href="([^"#:?]+\.html)', open(f, encoding="utf-8").read()):
        if "'" in href or "+" in href or href.startswith("//"):
            continue
        if f.startswith("rock/") and os.path.exists("rock/" + href):   # rock pages read links from /rock/
            continue
        if not os.path.exists(href.lstrip("/")):
            broken.add(f"{f} -> {href}")
if broken:
    problems.append(f"{len(broken)} broken internal link(s): " + "; ".join(sorted(broken)[:15]))
else:
    notes.append("All internal links point to real pages.")

# 2b. No page was wiped by a bulk edit (Dec 27, 2026: a site-wide ?v= bump left band-kit.html
#     and have-your-say.html holding only "2" for a day; even the tiniest redirect page is ~800 bytes)
_wiped = [f for f in glob.glob("*.html") + glob.glob("*/*.html") if not f.startswith("social/") and (os.path.getsize(f) < 200 or "<html" not in open(f, encoding="utf-8", errors="ignore").read(400).lower())]
if _wiped:
    problems.append("Pages that are empty or wiped (restore them from git history: git log -- <page>): " + "; ".join(sorted(_wiped)[:15]))

# 2c. The email template keeps its logo and black header (Dec 27, 2026: every email from Dec 20-27 went out
#     without them, because the Gmail tool strips website pictures and the CSS word "background:")
_et = open("social/email_template.html", encoding="utf-8").read().split("-->", 1)[-1]
_bad_et = [w for w, hit in (("a picture linked from a website", re.search(r'<img[^>]+src="http', _et)),
                            ('"background:" instead of "background-color:"', re.search(r"background\s*:", _et)),
                            ("no attached logo (cid:att0)", "cid:att0" not in _et),
                            ("no attached signature (cid:att1)", "cid:att1" not in _et)) if hit]
_bad_et += [f + " is missing" for f in ("images/brand/email-logo-inline.jpg", "images/brand/heavy-signature.png") if not os.path.exists(f)]
if _bad_et:
    problems.append("Email template would lose its look when sent: " + "; ".join(_bad_et) + ". See the comment at the top of social/email_template.html.")

# 3. The robots are keeping things fresh
newest = max(re.findall(r'date:\s*"(\d{4}-\d\d-\d\d)"', open("news.js", encoding="utf-8").read()))
age = (now.date() - datetime.date.fromisoformat(newest)).days
(problems if age > 1 else notes).append(f"Newest HeavyMusix story is from {newest} ({age} day(s) old).")
wire = re.search(r'"updated":\s*"([^"]+)"', open("wire.js", encoding="utf-8").read())
if wire:
    w = datetime.datetime.fromisoformat(wire.group(1))
    hrs = (now - w).total_seconds() / 3600
    (problems if hrs > 10 else notes).append(f"Headlines robot last ran {hrs:.0f} hour(s) ago.")
ep = json.load(open("show/episodes.json", encoding="utf-8")).get("updated", "")
if ep:
    d = (now - datetime.datetime.fromisoformat(ep)).total_seconds() / 3600
    (problems if d > 30 else notes).append(f"Radio Show builder last ran {d:.0f} hour(s) ago.")

# 4. Today in metal history has entries (the morning task adds them by about 5 AM)
try:
    hist = open("history.js", encoding="utf-8").read()
    key = now.strftime("%m-%d")
    if now.hour >= 7:
        n = len(re.findall(r"year:\s*\d{4}", hist.split('"' + key + '"', 1)[1].split("]", 1)[0])) if '"' + key + '"' in hist else 0
        (problems if n == 0 else notes).append(f"Today in metal history ({key}) has {n} entr{'y' if n == 1 else 'ies'}.")
except Exception as e:
    problems.append(f"history.js could not be read ({e})")

# 4b. A history moment's band link must point at a band page that exists (Dec 28, 2026: the home page's
# "This day in metal" linked "Listen on HeavyMusix Radio" to Avenged Sevenfold, which has no page and isn't on the radio).
try:
    for _slug in sorted(set(re.findall(r'band:\s*"([^"]+)"', open("history.js", encoding="utf-8").read()))):
        if not os.path.exists(os.path.join("bands", _slug + ".html")):
            problems.append(f'history.js links band "{_slug}" but bands/{_slug}.html does not exist (set band: "" or build the page).')
except Exception as e:
    problems.append(f"history.js band links could not be checked ({e})")

# 5. Today's social clips were made (the clip robot runs at 6:11 AM)
try:
    ci = json.load(open("clips/info.json", encoding="utf-8"))
    if now.hour >= 8:
        (problems if ci.get("date") != now.date().isoformat() or not ci.get("made") else notes).append(
            f"Social clips last made {ci.get('date')} ({len(ci.get('made', []))} clip(s)).")
except FileNotFoundError:
    notes.append("Social clips: none made yet.")

# 6. Content rules: nothing invites band submissions while they are closed, and share titles match page titles
closed = "Closed until submissions open" in open("submit.html", encoding="utf-8").read()
if closed:
    bad = re.compile(r"submissions (are|now) open\b|send (it|your music|us your music)[^.]{0,40}submit@|"
                     r"email (us )?your (music|band)|submit your music now|"
                     r"bands:\s*(<[^>]+>\s*)*submit@|submissions are free[^.]{0,20}submit@", re.I)
    hits = set()
    for f in ["news.js", "shows.js", "wire.js", "scripts/fan_email.py"] + glob.glob("*.html") + glob.glob("*/*.html"):
        try:
            txt = open(f, encoding="utf-8").read()
        except FileNotFoundError:
            continue
        for m in bad.finditer(txt):
            hits.add(f"{f}: \"{m.group(0)[:60]}\"")
    if hits:
        problems.append("Site says band submissions are open, but they are closed: " + "; ".join(sorted(hits)[:10]))
    else:
        notes.append("No page invites band submissions early.")
mism = []
for f in glob.glob("*.html"):
    txt = open(f, encoding="utf-8").read()
    t = re.search(r"<title>([^<]*)</title>", txt)
    o = re.search(r'property="og:title" content="([^"]*)"', txt)
    if t and o and t.group(1).strip() != o.group(1).strip():
        mism.append(f"{f} (title \"{t.group(1)}\", share title \"{o.group(1)}\")")
(problems if mism else notes).append("Share titles that don't match the page: " + "; ".join(mism) if mism
                                     else "Every hand-made page's share title matches its page title.")

# 7. Code and data files still load (a broken file breaks the site for every visitor)
def node(args):
    try:
        r = subprocess.run(["node"] + args, capture_output=True, text=True, timeout=60)
        return r.returncode, (r.stderr or r.stdout).strip().splitlines()[-1:] or [""]
    except FileNotFoundError:
        return None, ["node not installed"]
bad_code = []
for js in ["radio.js", "skin.js", "hmx.js"]:
    if os.path.exists(js):
        rc, err = node(["--check", js])
        if rc:
            bad_code.append(f"{js}: {err[0]}")
for js, var in [("news.js", "NEWS"), ("shows.js", "SHOWS"), ("history.js", "HISTORY"), ("wire.js", "WIRE")]:
    if os.path.exists(js):
        rc, err = node(["-e", "var window=globalThis;" + f"eval(require('fs').readFileSync('{js}','utf8'));" + f"if(typeof {var}==='undefined')throw Error('{var} missing')"])
        if rc:
            bad_code.append(f"{js}: {err[0]}")
for jf in glob.glob("show/*.json") + glob.glob("clips/*.json") + glob.glob("social/*.json"):
    try:
        json.load(open(jf, encoding="utf-8"))
    except Exception as e:
        bad_code.append(f"{jf}: {e}")
if bad_code:
    problems.append("Files that won't load: " + "; ".join(bad_code))
else:
    notes.append("All scripts and data files load.")

# 8. Wording checks on every page: misspelled band names, and search summaries cut off mid-word
misspell = {r"\bJorn Lande\b": "Jørn Lande", r"\bMotley Crue\b": "Mötley Crüe", r"\bMotorhead\b": "Motörhead",
            r"\bBlue Oyster Cult\b": "Blue Öyster Cult", r"\bQueensryche\b": "Queensrÿche"}
spell = set()
for f in ["news.js", "history.js"] + glob.glob("*.html"):
    txt = open(f, encoding="utf-8").read()
    for pat, right in misspell.items():
        if re.search(pat, txt):
            spell.add(f"{f}: should be {right}")
if spell:
    problems.append("Misspelled names: " + "; ".join(sorted(spell)[:10]))
# Outside links on phones must open in the same tab (a new tab is left as a blank white page when the phone hands the link to an app; owner, Nov 26, 2026)
_rj = open("radio.js", encoding="utf-8").read()
if "function isPhone()" not in _rj or "a.removeAttribute('target')" not in _rj or "if (isPhone()){ return; }" not in _rj:
    problems.append("radio.js lost the phone rule for outside links (same tab on phones, so Back never shows a blank white page). Put it back in the outside-link click handler.")
# Arizona shows: every venue needs an address in venues.js so the show gets Directions (and tap-to-call when it has a phone)
try:
    vs = json.loads(subprocess.run(["node", "-e", "const fs=require('fs');eval(fs.readFileSync('venues.js','utf8')+fs.readFileSync('shows.js','utf8'));"
                                    "process.stdout.write(JSON.stringify([...new Set(SHOWS.map(s=>s.venue))].filter(v=>!VENUES[v]||!VENUES[v].address)))"],
                                   capture_output=True, text=True, timeout=60).stdout or "[]")
    if vs:
        problems.append("Arizona venue missing details (add address, city and phone to venues.js from the venue's own site): " + "; ".join(vs))
    else:
        notes.append("Every Arizona show's venue has an address and Directions.")
except Exception as e:
    notes.append(f"Venue check skipped ({e})")
# Privacy page and terms still match what the site collects (Heavy, Dec 28, 2026: "something to audit and review as we build")
try:
    import legal_check
    _lg = legal_check.problems()
    if _lg:
        problems.append("Privacy page and terms need a read: " + "; ".join(_lg[:5]) + ". Correct the facts on privacy.html / terms.html if needed, then run scripts/legal_check.py --reviewed \"what was checked\".")
    else:
        notes.append("Privacy page and terms match what the site collects.")
except Exception as e:
    problems.append(f"The privacy and terms check could not run ({e})")
# Radio scroll data (owner: band, song, year, country; blank when unknown). Not a problem, a to-do list:
# the Song info robot retries missing years every 30 days; the Saturday caretaker fills countries from real sources.
try:
    cat = json.load(open("show/catalog.json", encoding="utf-8"))
    bnd = json.load(open("show/bands.json", encoding="utf-8"))
    inf = json.load(open("show/songinfo.json", encoding="utf-8"))
    noc = sorted({bnd[s["b"]]["name"] for s in cat if s["b"] in bnd and not bnd[s["b"]].get("country")})
    noy = sum(1 for s in cat if not inf.get(s["v"], {}).get("y"))
    # YouTube channel names that slipped in as band names ("BAND (OFFICIAL)", "XYZ TV", "... - Topic", VEVO)
    chan = sorted({v["name"] for v in bnd.values() if v.get("songs") and re.search(r"\bofficial\b|\bTV\b|- Topic$|VEVO|\brecords\b|[a-z]videos?$|^(Release|Various Artists)$", v.get("name", ""), re.I)})
    if chan:
        problems.append("Band names that look like YouTube channel names (add the right band to ALIASES or UPLOADERS in scripts/show.py): " + "; ".join(chan[:10]))
    notes.append(f"Radio scroll: {noy} of {len(cat)} songs have no year yet; {len(noc)} bands have no country yet"
                 + (": " + ", ".join(noc[:15]) if noc else "") + ".")
except Exception as e:
    notes.append(f"Radio scroll check skipped ({e})")
# YouTube playlists hold at most 5,000 songs (owner, Nov 29, 2026: warn at 4,500 so a "HeavyMusix Radio 2"
# can be started and the site radio set to mix both playlists into one station).
try:
    size = len(json.load(open("show/catalog.json", encoding="utf-8"))) + len(json.load(open("show/roots.json", encoding="utf-8")))
    if size >= 4500:
        problems.append(f"HeavyMusix Radio has about {size} songs; YouTube's limit is 5,000 per playlist. Time to start HeavyMusix Radio 2 and have the site radio mix both.")
    else:
        notes.append(f"HeavyMusix Radio has about {size} of YouTube's 5,000-song playlist limit (warning at 4,500).")
except Exception as e:
    notes.append(f"Playlist size check skipped ({e})")
cut = []
for f in glob.glob("*.html") + glob.glob("*/*.html"):
    m = re.search(r'name="description" content="([^"]*)"', open(f, encoding="utf-8").read())
    if m and len(m.group(1)) >= 150 and not re.search(r'[.!?…)"\']$|&quot;$', m.group(1).strip()):
        cut.append(f)
if cut:
    problems.append(f"{len(cut)} search summary(ies) cut off mid-word: " + ", ".join(cut[:8]))

# 9. Did any robot fail in the last 24 hours? (needs the gh tool, which GitHub provides)
try:
    out = subprocess.run(["gh", "run", "list", "-L", "60", "--json", "name,conclusion,createdAt,url"],
                         capture_output=True, text=True, timeout=60)
    if out.returncode == 0:
        since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=24)
        fails, recovered, fixed = {}, set(), []
        # A robot whose workflow file was removed since (a one-off test) can't be rerun: not a live fault.
        live = set()
        for wf in glob.glob(".github/workflows/*.yml") + glob.glob(".github/workflows/*.yaml"):
            m = re.search(r"^name:\s*['\"]?(.+?)['\"]?\s*$", open(wf, encoding="utf-8").read(), re.M)
            if m:
                live.add(m.group(1))
        for r in json.loads(out.stdout):  # newest first
            if live and r["name"] not in live:
                continue
            when = datetime.datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00"))
            if r.get("conclusion") == "success":
                recovered.add(r["name"])  # a later run worked, so an older failure is already fixed
            if when > since and r.get("conclusion") == "failure" and r["name"] != "Site health check":
                if r["name"] in recovered:
                    if r["name"] not in fixed:
                        fixed.append(r["name"])
                else:
                    fails.setdefault(r["name"], r["url"])
        if fixed:
            notes.append("Failed earlier but ran fine since: " + ", ".join(fixed) + ".")
        if fails:
            problems.append("Robots that failed in the last 24 hours: " + "; ".join(f"{n} ({u})" for n, u in fails.items()))
        else:
            notes.append("No robot failed in the last 24 hours.")
    else:
        notes.append("Robot run list not available here.")
except FileNotFoundError:
    notes.append("Robot run list not available here (no gh).")

# 9b. Did every connected social account get the latest post? A later "nothing to do" run
# counts as a success above, so read the post log itself (Dec 19, 2026: Facebook missed posts unseen).
try:
    posted = json.load(open("social/posted.json", encoding="utf-8"))
    # Date first, then slot in day order ("morning" sorts after "evening" as plain text).
    _slot = {"morning": 0, "midday": 1, "afternoon": 2, "matinee": 3, "evening": 4, "night": 5}
    keys = sorted((k for k in posted if re.match(r"\d{4}-\d\d-\d\d-", k)), key=lambda k: (k[:10], _slot.get(k[11:], 9)))[-6:]
    if keys:
        plats = ("facebook", "instagram", "threads", "bluesky", "discord")
        recent = {p for k in keys for p in plats if p in posted[k]}
        missed = sorted(p for p in recent if p not in posted[keys[-1]])
        # The afternoon post never goes to Instagram (owner, Dec 20, 2026: autopost.yml), so that is no miss.
        if keys[-1].endswith(("-afternoon", "-midday", "-matinee", "-night")):
            # Facebook and Threads post only morning and evening since Dec 28, 2026 (autopost.py), so no miss either.
            for _p in ("instagram", "facebook", "threads"):
                if _p in missed:
                    missed.remove(_p)
        if missed:
            problems.append(f"Auto-post: {', '.join(missed)} missed the latest post ({keys[-1]}) but posted in the days before. "
                            "Check the newest Auto-post run log for the platform's own reason.")
        else:
            notes.append(f"Latest social post ({keys[-1]}) reached: {', '.join(p for p in sorted(recent) if p in posted[keys[-1]]) or 'none'}.")
except (FileNotFoundError, ValueError) as e:
    notes.append(f"social/posted.json could not be read ({e}).")

# 9b2. Heavy's review playlist gets songs every day (Dec 26, 2026: the waiting list ran dry on Dec 23 and he noticed first).
try:
    _songs = json.load(open("rotator/add_queue.json", encoding="utf-8"))["songs"]
    _last = max((x.get("sent_on", "") for x in _songs), default="")
    _wait = sum(x.get("status") in ("queued", "failed") for x in _songs)
    if (datetime.date.today() - datetime.date.fromisoformat(_last or "2026-12-26")).days > 2:
        problems.append(f"No new songs reached Heavy's private review playlist since {_last or 'Dec 22'} ({_wait} waiting). Run the 'Send review songs now' "
                        "workflow after 1 AM Arizona, when YouTube's daily limit resets, and read its log.")
    else:
        notes.append(f"Review playlist: last songs sent {_last or 'soon'}, {_wait} waiting.")
except (OSError, ValueError, KeyError) as e:
    problems.append(f"The review song list could not be read ({e}).")

# 9b3. Spam guard (Auditor, Dec 26, 2026: an Anthrax post was queued for Dec 30 night and another for Dec 31 evening, and
# nothing caught it; Heavy: "Max out posts. But again concerned on issues and spam"). Over the next 7 days of planned and
# queued posts, a famous band that is the SUBJECT of a post (named in its kicker or headline) must not be the subject of
# another post within 2 days. Mentions in a body text (a playlist list, a band history) don't count.
try:
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
    import social_plan as _sp
    _q = json.load(open("social/queue.json", encoding="utf-8"))
    _posts = []
    _d0 = datetime.date.today()
    # Posts auditor, Dec 27, 2026: Savage Lands led the Dec 25 morning post and was queued again for Dec 27 evening, and a
    # Metallica moment was the Dec 27 fallback the day after the Lars Ulrich post. Every radio band counts now (not only
    # the famous list), and what really went out in the last 3 days (posted.json) counts too.
    try:
        _bn = [b.get("name", "") for b in json.load(open("show/bands.json", encoding="utf-8")).values()]
    except Exception:
        _bn = []
    _all_names = list(_sp.BIG_NAMES + _sp.HARD_ROCK) + [n for n in _bn if len(n) >= 4 and n not in ("Death",)]
    _pat = [(n, re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)")) for n in set(_all_names)]
    try:
        _posted3 = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        _posted3 = {}
    for _k, _v in sorted(_posted3.items()):
        if re.match(r"\d{4}-\d\d-\d\d", _k) and 0 < (_d0 - datetime.date.fromisoformat(_k[:10])).days <= 3:
            _head = str(_v.get("what", ""))
            _posts.append((datetime.date.fromisoformat(_k[:10]), _k[11:] + " (posted)", {n for n, r in _pat if r.search(_head)}))
    for _i in range(7):
        _d = _d0 + datetime.timedelta(days=_i)
        for _s in ("morning", "midday", "afternoon", "matinee", "evening", "night"):
            _it = dict(_sp.plan(_d, _s) or {})
            for _e in _q:
                if _e.get("date") == _d.isoformat() and _e.get("slot") == _s:
                    _it.update({k: v for k, v in _e.items() if k in ("kicker", "big") and v})
                    break
            _head = f"{_it.get('kicker', '')} {_it.get('big', '')}"
            _names = {n for n, r in _pat if r.search(_head)}
            # Band of the Week posts are five planned posts for one band in one week (Heavy, Dec 26, 2026: "Do it
            # partner"), so two of them never clash with each other; a BOTW post next to any OTHER post on the same
            # band still does (morning check, Dec 30, 2026: Necrot's Jan 4 and Jan 6 BOTW posts were flagged).
            _posts.append((_d, _s + (" (botw)" if _head.strip().lower().startswith("band of the week") else ""), _names))
    _clash = set()
    for _a in range(len(_posts)):
        for _b in range(_a + 1, len(_posts)):
            if (_posts[_b][0] - _posts[_a][0]).days > 2:
                break
            if "(posted)" in _posts[_a][1] and "(posted)" in _posts[_b][1]:
                continue   # both already out: nothing left to move
            if "(botw)" in _posts[_a][1] and "(botw)" in _posts[_b][1]:
                continue   # the Band of the Week run itself
            for _n in _posts[_a][2] & _posts[_b][2]:
                _clash.add(f"{_n}: {_posts[_a][0]} {_posts[_a][1]} and {_posts[_b][0]} {_posts[_b][1]}")
    if _clash:
        problems.append("Spam guard: the same band leads two posts within 2 days (" + "; ".join(sorted(_clash)) +
                        "). Move one of them in social/queue.json.")
    else:
        notes.append("Spam guard: no band leads two posts within 2 days in the next week.")
except Exception as e:
    notes.append(f"Spam guard could not run ({e}).")

# 9b4. Same post twice, and queued posts that promise what isn't there (Auditor, Dec 27, 2026: the plan had the same fan
# question 3 days running and each night promo came back as the next-but-two day's 11:41 AM promo; a queued Jan 3 post
# said "Hear Disturbed free on HeavyMusix Radio" and linked bands/disturbed.html, but Disturbed is off the radio and has
# no page). Next 7 days: no kicker+headline repeated within 3 days. Next 30 days of social/queue.json: every local page
# exists and every "Hear <band> free on HeavyMusix Radio" band has songs in show/catalog.json.
try:
    import urllib.parse as _up
    _seen = []
    _rep = set()
    _d0 = datetime.date.today()
    for _i in range(7):
        _d = _d0 + datetime.timedelta(days=_i)
        for _s in ("morning", "midday", "afternoon", "matinee", "evening", "night"):
            _it = dict(_sp.plan(_d, _s) or {})
            for _e in _q:
                if _e.get("date") == _d.isoformat() and _e.get("slot") == _s:
                    _it.update({k: v for k, v in _e.items() if k in ("kicker", "big") and v})
                    break
            _key = (_it.get("kicker", ""), _it.get("big", ""))
            for _pd, _ps, _pk in _seen:
                if _pk == _key and _key[1] and (_d - _pd).days < 3:
                    _rep.add(f"'{_key[1]}': {_pd} {_ps} and {_d} {_s}")
            _seen.append((_d, _s, _key))
    # Posts auditor, Dec 27, 2026: the "<band>: N songs. Free. Press play." ad ran Testament Dec 24 and 27 and was set for
    # Dec 31 again (Exodus Dec 22, 28 and Jan 1). The same band ad within 7 days, counting what really went out.
    try:
        _posted = json.load(open("social/posted.json", encoding="utf-8"))
    except Exception:
        _posted = {}
    _ads = [(datetime.date.fromisoformat(k[:10]), "posted", str(v.get("what", "")).split(":")[0].strip())
            for k, v in _posted.items() if re.match(r"\d{4}-\d\d-\d\d", k) and "songs. Free. Press play" in str(v.get("what", ""))
            and (_d0 - datetime.date.fromisoformat(k[:10])).days <= 7]
    _ads += [(_pd, _ps, _pk[0]) for _pd, _ps, _pk in _seen if str(_pk[1]).endswith("songs. Free. Press play.")]
    for _a in range(len(_ads)):
        for _b in range(_a + 1, len(_ads)):
            if _ads[_a][2] == _ads[_b][2] and _ads[_a][:2] != _ads[_b][:2] and 0 < abs((_ads[_b][0] - _ads[_a][0]).days) < 7:
                _rep.add(f"'{_ads[_a][2]}' band ad: {_ads[_a][0]} {_ads[_a][1]} and {_ads[_b][0]} {_ads[_b][1]}")
    # Posts auditor, Dec 28, 2026: a night promo came back as an 11:41 AM promo 6 days later (birthday tool Dec 27 night,
    # Jan 2 midday; "Everything we know about the business" Dec 28 midday, Jan 3 night). Any headline twice within 7 days,
    # counting what really went out.
    _heads = [(datetime.date.fromisoformat(k[:10]), k[11:] or "posted", str(v.get("what", "")).split(":", 1)[-1].strip())
              for k, v in _posted.items() if re.match(r"\d{4}-\d\d-\d\d-", k) and ":" in str(v.get("what", ""))
              and 0 < (_d0 - datetime.date.fromisoformat(k[:10])).days <= 7]
    _heads += [(_pd, _ps, str(_pk[1]).strip()) for _pd, _ps, _pk in _seen if _pk[1]]
    for _a in range(len(_heads)):
        for _b in range(_a + 1, len(_heads)):
            if _heads[_a][2] == _heads[_b][2] and not _heads[_a][2].endswith("songs. Free. Press play.") and _heads[_a][:2] != _heads[_b][:2] and 0 < abs((_heads[_b][0] - _heads[_a][0]).days) < 7:
                _rep.add(f"'{_heads[_a][2]}': {_heads[_a][0]} {_heads[_a][1]} and {_heads[_b][0]} {_heads[_b][1]}")
    # Posts auditor, Dec 30, 2026: two hand-written "Metal workout" posts (Dec 31 afternoon, Jan 4 evening) had different
    # headlines but the same page, the same hook idea and the same ask, 4 days apart, so the headline check above missed
    # them. Queued posts with the same page AND the same ask within 7 days are near-duplicates.
    _qs = [e for e in _q if e.get("page") and e.get("ask") and re.match(r"\d{4}-\d\d-\d\d$", str(e.get("date", "")))
           and 0 <= (datetime.date.fromisoformat(e["date"]) - _d0).days < 14]
    for _a in range(len(_qs)):
        for _b in range(_a + 1, len(_qs)):
            _A, _B = _qs[_a], _qs[_b]
            if (_A["page"].split("?")[0] == _B["page"].split("?")[0] and _A["ask"].strip() == _B["ask"].strip()
                    and abs((datetime.date.fromisoformat(_A["date"]) - datetime.date.fromisoformat(_B["date"])).days) < 7):
                _rep.add(f"near-duplicate (same page {_A['page']} and ask): {_A['date']} {_A.get('slot')} and {_B['date']} {_B.get('slot')}")
    if _rep:
        problems.append("Spam guard: the same post comes back too soon (" + "; ".join(sorted(_rep)) +
                        "). Fix the rotation in scripts/social_plan.py or the entry in social/queue.json.")
    _cat = {str(x.get("n", "")).lower() for x in json.load(open("show/catalog.json", encoding="utf-8"))}
    _bad = []
    _offs = [o for o in json.load(open("show/lyrics_checked.json", encoding="utf-8"))["songs"].values()
             if o.get("verdict") == "off" and o.get("band") and o.get("song")]
    _end = (_d0 + datetime.timedelta(days=30)).isoformat()
    for _e in _q:
        if not (_d0.isoformat() <= str(_e.get("date", "")) <= _end):
            continue
        _pg = str(_e.get("page", "")).split("#")[0].split("?")[0]
        if _pg and not _pg.startswith("http") and not os.path.exists(_up.unquote(_pg)):
            _bad.append(f"{_e['date']} {_e.get('slot')}: page {_pg} doesn't exist")
        # Posts auditor, Dec 28, 2026: genre hashtags (#thrashmetal, #deathmetal, #groovemetal, #hardcore) sorted posts by
        # genre, against "No genre labels anywhere". Plain #metal, #metalhead and band names only.
        _g = re.findall(r"#(thrashmetal|deathmetal|groovemetal|hardcore|blackmetal|doommetal|metalcore|deathcore|powermetal|numetal|sludgemetal|progmetal|techdeath|nwobhm|grindcore)\b",
                        str(_e.get("tags", "")), re.I)
        if _g:
            _bad.append(f"{_e['date']} {_e.get('slot')}: genre hashtag #{_g[0]}")
        # Second look, Dec 30, 2026: a Venom story was built on "Welcome to Hell" the day after Heavy took that song off.
        _all = " ".join(str(_e.get(k, "")) for k in ("kicker", "big", "body", "hook", "text", "yt_title")).lower()
        for _o in _offs:
            if _o["band"].lower() in _all and re.search(r"(?<!\w)" + re.escape(_o["song"].lower()) + r"(?!\w)", _all):
                _bad.append(f"{_e['date']} {_e.get('slot')}: names {_o['band']} '{_o['song']}', which is off the radio for its lyrics")
        _m = re.search(r"Hear (.+?) free on HeavyMusix Radio", str(_e.get("more", "")) + " " + str(_e.get("text", "")))
        if _m and _m.group(1).lower() not in ("it all", "bands", "them") and _m.group(1).lower() not in _cat:
            _bad.append(f"{_e['date']} {_e.get('slot')}: says hear {_m.group(1)} on the radio, but it has no songs there")
        # Posts auditor, Dec 29, 2026: the Dec 31 and Jan 4 "Metal workout" posts named Rammstein and Disturbed as songs on
        # the gym playlist; neither is on it (show/gym.json), and both are bands robots never add to the metal radio.
        # A post that points at gym.html may name only bands that are really on that playlist.
        if _pg == "gym.html":
            _gb = {str(x.get("b", "")).lower() for x in json.load(open("show/gym.json", encoding="utf-8")).get("songs", [])}
            _txt = " ".join(str(_e.get(k, "")) for k in ("big", "body", "hook", "text", "yt_title"))
            # Band names as written (case kept), so a plain word like "death" in the text never counts as the band Death.
            _names = {str(x.get("n", "")) for x in json.load(open("show/catalog.json", encoding="utf-8"))} | {
                "Rammstein", "Disturbed", "Five Finger Death Punch", "Avenged Sevenfold", "Tool", "Rob Zombie",
                "White Zombie", "System Of A Down", "Ministry", "Korn", "Ghost", "BABYMETAL", "Linkin Park"}
            for _n in sorted(_names):
                if len(_n) > 3 and _n.lower() not in _gb and re.search(r"(?<![\w])" + re.escape(_n) + r"(?![\w])", _txt):
                    _bad.append(f"{_e['date']} {_e.get('slot')}: names {_n} but it isn't on the gym playlist")
    if _bad:
        problems.append("Queued posts promise what isn't there: " + "; ".join(_bad) + ". Fix them in social/queue.json.")
    elif not _rep:
        notes.append("Spam guard: no post repeats within 3 days; queued posts' pages and radio claims check out.")
    # Posts auditor, Jan 1, 2027: Request Friday (Heavy, Dec 28, 2026) lived only in a hand-queued post; the Jan 8 night
    # had fallen back to a plain question. social_plan now makes it every Friday; this catches a queued post that takes
    # the slot from it.
    try:
        _rf = []
        for _i in range(8):
            _dd = _d0 + datetime.timedelta(days=_i)
            if _dd.weekday() == 4 and (_sp.plan(_dd, "night") or {}).get("kicker") not in ("Request Friday", "You asked, we added"):
                _rf.append(_dd.isoformat())
        if _rf:
            problems.append("Request Friday missing on Friday night " + ", ".join(_rf) + ": a queued post took the 8:41 PM slot; move it (social/queue.json).")
        else:
            notes.append("Request Friday: every Friday night in the next week asks for a song.")
    except Exception as _e:
        notes.append(f"Request Friday check skipped ({_e}).")
except Exception as e:
    notes.append(f"Queue truth check could not run ({e}).")

# 9c. Can anyone SEE the posts? (Dec 26, 2026: every Facebook robot post had 0 views for a week because the public
# could not open them, and Facebook still told us "published".) The newest 8 posts with 0 views between them = a problem.
try:
    _seen = {}
    for x in sorted(json.load(open("reports/social.json", encoding="utf-8")).get("posts", []), key=lambda x: x.get("when", ""), reverse=True):
        v = [x[k] for k in ("views", "post_media_view", "post_video_views") if isinstance(x.get(k), (int, float))]
        if v:
            _seen.setdefault(x["platform"], []).append(max(v))
    for plat, v in sorted(_seen.items()):
        if len(v) >= 8 and sum(v[:8]) == 0:
            problems.append(f"{plat}: the newest 8 posts have 0 views in total. Open the newest one in a browser that is NOT signed in: "
                            "if it says the content isn't available, the public can't see our posts (Facebook: the posting app must be switched to Live).")
except (FileNotFoundError, ValueError):
    notes.append("Post views not available here, so the 'can anyone see it' check was skipped.")

# 9d. Did Claude ask itself the daily questions? (Heavy, Dec 26, 2026; "The daily questions" in CLAUDE.md)
try:
    _dq = max(x["date"] for x in json.load(open("social/daily_questions.json", encoding="utf-8")))
    _gap = (datetime.date.today() - datetime.date.fromisoformat(_dq)).days
    if _gap > 1:   # Dec 27, 2026: one missed day is a fault (was 2)
        problems.append(f"The daily growth questions were last answered on {_dq}. The daily growth task was skipped or stopped: run it and see why.")
except (FileNotFoundError, ValueError, KeyError):
    problems.append("social/daily_questions.json is missing or broken: the daily growth questions are not being answered.")

# 9d3. Audience building is audited too (Heavy, Dec 30, 2026: "Audit it as well"; CLAUDE.md "Building the audience is Claude's job").
# (a) the daily growth answer measures subscribers per 1,000 Shorts views, not only views; (b) story Shorts get their
# "Metal truth #N" number (scripts/autopost.py truth_label); (c) no growth test passes its check_on date without a verdict.
try:
    _dql = sorted(json.load(open("social/daily_questions.json", encoding="utf-8")), key=lambda x: x.get("date", ""))
    _new = _dql[-1] if _dql else {}
    if _new.get("date", "") >= "2026-12-31" and not re.search(r"per 1,?000", str(_new.get("views", ""))):
        problems.append(f"The daily growth answer of {_new.get('date')} does not give subscribers per 1,000 Shorts views: views alone are not the goal (CLAUDE.md 'Building the audience is Claude's job').")
except (FileNotFoundError, ValueError) as e:
    notes.append(f"Subscriber-rate check skipped ({e}).")
try:
    _since = (now.date() - datetime.timedelta(days=2)).isoformat()
    _shorts = [k for k, v in json.load(open("social/posted.json", encoding="utf-8")).items()
               if re.match(r"\d{4}-\d{2}-\d{2}-(morning|evening|matinee)$", k) and k[:10] >= max(_since, "2026-12-31") and isinstance(v, dict) and v.get("youtube")]
    _nums = json.load(open("social/metal_truth.json", encoding="utf-8")).get("posts", {}) if os.path.exists("social/metal_truth.json") else {}
    if len(_shorts) >= 3 and not any(k in _nums for k in _shorts):
        problems.append(f"{len(_shorts)} Shorts in the last 2 days and none carries a 'Metal truth #N' number: the series label stopped working (scripts/autopost.py truth_label, social/metal_truth.json).")
except (FileNotFoundError, ValueError) as e:
    notes.append(f"Series label check skipped ({e}).")
try:
    _late = [f"{x.get('date')}: {str(x.get('change', ''))[:60]}" for x in json.load(open("social/growth_log.json", encoding="utf-8"))
             if x.get("check_on") and x["check_on"] < (now.date() - datetime.timedelta(days=1)).isoformat() and not x.get("verdict")]
    if _late:
        problems.append(f"{len(_late)} growth test(s) passed their check date with no verdict (write keep, fix or undo in \"verdict\" with the number): " + "; ".join(_late[:5]))
except (FileNotFoundError, ValueError) as e:
    notes.append(f"Growth test check skipped ({e}).")

# 9d5. Platform features (Heavy, Jan 1, 2027: "learn instagram, tix toc, YT services", "added to the bots/audtiors"): the
# feature list is re-checked weekly, and a feature whose follower bar we passed is used.
try:
    _pf = json.load(open("social/platforms.json", encoding="utf-8"))
    if (now.date() - datetime.date.fromisoformat(_pf["checked"])).days > 8:
        problems.append(f"social/platforms.json was last checked {_pf['checked']}: the daily growth task re-opens the platforms' help pages every Friday (CLAUDE.md 'Master every platform').")
    _sj = subprocess.run(["git", "show", "origin/reports:social.json"], capture_output=True, text=True)
    _ac = json.loads(_sj.stdout).get("accounts", {}) if _sj.returncode == 0 else {}
    for _f in _pf["features"]:
        _n = _ac.get(_f["platform"], {}); _n = _n.get("followers", _n.get("subscribers", 0)) or 0
        if _f["status"] == "later" and _f.get("unlocks_at_followers") and _n >= _f["unlocks_at_followers"]:
            problems.append(f"We passed {_f['unlocks_at_followers']} on {_f['platform']}: start '{_f['feature'][:60]}' this week and change its status in social/platforms.json (money ones go to Heavy first).")
except (FileNotFoundError, ValueError, KeyError) as e:
    problems.append(f"social/platforms.json is missing or broken ({e}).")

# 9d4. Studying the rest of the music industry (Heavy, Dec 30, 2026: "examine what other sites do ... Everyone on the music industry").
try:
    _st = re.findall(r"Studied \((\d{4}-\d{2}-\d{2})\)", open("social/growth_playbook.md", encoding="utf-8").read())
    if not _st or (now.date() - datetime.date.fromisoformat(max(_st))).days > 2:
        problems.append(f"No 'Studied (date)' entry in social/growth_playbook.md since {max(_st) if _st else 'ever'}: the daily growth task must study one other music-industry player a day (CLAUDE.md 'Study everyone in the music industry').")
except (FileNotFoundError, ValueError) as e:
    notes.append(f"Industry study check skipped ({e}).")

# 9d2. A new place every day (CLAUDE.md "A new place every day"). Auditor, Dec 27, 2026: social/places.json had no new
# place for Dec 27 and nothing caught it. Every new place carries "date" (the day it was worked); a gap over 1 day is a fault.
try:
    _pl = [x.get("date") for x in json.load(open("social/places.json", encoding="utf-8"))["places"]
           if x.get("date") and x.get("status") != "next"]   # "next" = only written down, not worked (second look, Dec 30, 2026)
    _pd = max(_pl) if _pl else "none"
    if not _pl or (now.date() - datetime.date.fromisoformat(_pd)).days > 1:
        problems.append(f"No new place worked in social/places.json since {_pd} ('next' does not count): the daily growth task must work at least one new free place a day (three on Wed and Sat), each entry with \"date\".")
    # Yesterday's quota (auditor, Dec 30, 2026: Dec 29 had only a 'next' place and Wednesday Dec 30 one worked place
    # plus one waiting for Heavy, while the gap check above stayed quiet). Waiting on Heavy ("(Heavy)", "needs ...")
    # or only written down ("next") is not a worked place.
    # Second look, Dec 31, 2026: nobody can work a place yesterday, so the alarm stayed red all day whatever was done. Extra places
    # today (above today's own number) make up what yesterday missed and switch it off.
    _yd = now.date() - datetime.timedelta(days=1)
    _pl = json.load(open("social/places.json", encoding="utf-8"))["places"]
    _quota = lambda d: 3 if d.weekday() in (2, 5) else 1
    _done = lambda d: sum(1 for x in _pl if x.get("date") == d.isoformat() and x.get("status") != "next"
                          and "(Heavy)" not in str(x.get("status")) and not str(x.get("status", "")).startswith("needs"))
    # Carried over a rolling week, not just yesterday (auditor, Jan 1, 2027: Wednesday Dec 30 worked 1 of 3, Dec 31 worked
    # its own 1 and made up nothing, and the yesterday-only check went quiet on Jan 1 with the 2 still owed).
    _days = [d for d in (now.date() - datetime.timedelta(days=i) for i in range(7, 0, -1)) if d >= datetime.date(2026, 12, 30)]
    _need = sum(_quota(d) for d in _days)
    _have = sum(min(_done(d), _quota(d)) for d in _days)
    _extra = sum(max(0, _done(d) - _quota(d)) for d in _days + [now.date()])
    _short = _need - _have - _extra
    if _short > 0:
        _owed = ", ".join(f"{d} {_done(d)} of {_quota(d)}" for d in _days if _done(d) < _quota(d))
        problems.append(f"Places: {_short} new place(s) still owed from the last 7 days ({_owed}) in social/places.json "
                        f"('next' and ones waiting on Heavy don't count): the daily growth task adds {_short} on top of today's own.")
except (FileNotFoundError, ValueError, KeyError):
    problems.append("social/places.json is missing or broken: the new-place-a-day log can't be read.")

# 9e. Band pages show the tours our own news announced (Heavy, Dec 27, 2026: "Fix these ongoing catch the things now.
# Add checks"; Overkill's and Cannibal Corpse's tours were in our news for two weeks but not on their band pages).
try:
    _tc = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tour_check.py")],
                         capture_output=True, text=True, timeout=120).stdout.splitlines()
    _miss = [l[9:] for l in _tc if l.startswith("MISSING: ")]
    if _miss:
        problems.append(f"{len(_miss)} band page(s) miss tour dates our own news announced (run the HeavyMusix band bios task; "
                        "it fixes these first): " + " | ".join(m.split(" from the story")[0] for m in _miss[:8]))
    # Shared-tour gaps (facts auditor, Dec 30, 2026: In Flames' and Trivium's pages lacked 2 of the 26 dates their
    # support act's page had). Reported as a note with the count so it can be seen falling; the band bios task clears them.
    _sg = next((l for l in _tc if l.startswith("SHARED-TOUR GAPS: ")), "")
    if _sg:
        notes.append(_sg.split(" (")[0] + " band-page dates another band on the same tour shows (tour_check.py CHECK lines)")
    # The band's own site first, then label, venue, media (Heavy, Jan 2, 2027: "That should always be the source first").
    _ow = next((l for l in _tc if l.startswith("OWN SITE SKIPPED: ")), "")
    if _ow and not _ow.startswith("OWN SITE SKIPPED: 0 "):
        problems.append(_ow + ". Open each band's own tour page and record it in \"tour_own\".")
    _og = next((l for l in _tc if l.startswith("OWN SITE GAPS: ")), "")
    if _og and not _og.startswith("OWN SITE GAPS: 0 "):
        problems.append(_og + ": " + " | ".join(l[14:120] for l in _tc if l.startswith("OWN SITE GAP: "))[:900])
    if _og and int(re.search(r"ran (\d+) day", _og).group(1)) > 2:
        problems.append("The band own-tour-page reader (own-tours.yml) has not run for over 2 days.")
    notes += [l[:160] for l in _tc if l.startswith("OWN SITE TO DO: ") or l.startswith("OWN SITE UNREADABLE: ")]
    _st = next((l for l in _tc if l.startswith("STALE: ")), "")
    _n = int(re.search(r"STALE: (\d+)", _st).group(1)) if _st else 0
    if _n > 30:
        problems.append(f"{_n} band pages have tour dates older than 14 days (should be under 30). The band bios task must re-check more a run.")
    elif _st:
        notes.append(_st[:200])
except Exception as e:
    problems.append(f"The tour check could not run ({e}).")

# 9e1. No band from the block list in history moments, the agencies list or queued posts (facts auditor, Dec 27, 2026:
# Dissection and Deicide album moments were still on two "This day in metal" pages a day after the block list went in,
# because build_pages.py only checked news headlines that START with a blocked name).
try:
    _nhb = [b for b in json.load(open("rotator/not_here.json", encoding="utf-8"))["bands"] if len(b) > 3]
    _blk = []
    for _f in ("history.js", "show/agencies.json", "social/queue.json"):
        try:
            _s = open(_f, encoding="utf-8").read()
        except FileNotFoundError:
            continue
        for _b in _nhb:
            if re.search(r"(?<![A-Za-z])" + re.escape(_b) + r"(?![A-Za-z])", _s):
                _blk.append(f"{_b} in {_f}")
    # Dec 28, 2026: news headlines too (Deicide, Dark Funeral and Immolation were still in three titles).
    _titles = "\n".join(re.findall(r'^\s*title: "(.*)",\s*$', open("news.js", encoding="utf-8").read(), re.M))
    for _b in _nhb:
        if re.search(r"(?<![A-Za-z])" + re.escape(_b) + r"(?![A-Za-z])", _titles):
            _blk.append(f"{_b} in a news.js headline")
    if _blk:
        problems.append("Block list names on the site (rotator/not_here.json; take the line out, never explain why): " + "; ".join(_blk[:10]))
except Exception as e:
    problems.append(f"The block list check could not run ({e}).")

# 9e1b. Show sources: aggregator and ticket-info sites never count (CLAUDE.md "We say only what's true"). Facts auditor,
# Dec 27, 2026: TesseracT's Mesa date leaned on a resale site and 11 world shows each had one aggregator as a "source".
try:
    _AGG = re.compile(r"rateyourseats|eventworld|concerts50|seatgeek|songkick|bandsintown|jambase|nightout\.com|eventticketscenter|"
                      r"concertful|catchmovement|vividseats|stubhub|viagogo|hellotickets|discotech|gametime|americanarenas|"
                      r"concertarchives|setlist\.fm|ckord|oazis|extrachill|festt\.io|musicfestivalwizard|hypebot")
    _today = now.date().isoformat()
    _sh = [(s.get("d", ""), s.get("bands", ""), s.get("src") or []) for s in json.load(open("show/world_shows.json", encoding="utf-8"))["shows"]]
    _azs = open("shows.js", encoding="utf-8").read()
    for m in re.finditer(r'\{date:"([\d-]+)", bands:"([^"]*)"[^\n]*?src:\[([^\]]*)\]', _azs):
        _sh.append((m.group(1), m.group(2), re.findall(r'"([^"]+)"', m.group(3))))
    _all_agg = [f"{d} {b[:30]}" for d, b, src in _sh if d >= _today and src and all(_AGG.search(u) for u in src)]
    _some = sum(1 for d, b, src in _sh if d >= _today and any(_AGG.search(u) for u in src))
    if _all_agg:
        problems.append(f"{len(_all_agg)} upcoming show(s) rest only on aggregator sites (confirm on the band's own page, or the venue plus one more, or take them off): " + "; ".join(_all_agg[:8]))
    if _some:
        notes.append(f"{_some} upcoming show(s) list an aggregator in src; it doesn't count, so the other source must be the band's own (world-shows task: replace it).")
    # Auditor, Dec 27, 2026: a Nervosa date in Mesa had no src at all, only resale sites listed it, and it had to come off.
    # Arizona shows without any src are counted; one within 30 days is a problem (confirm it or take it off before it happens).
    _nosrc = [(m.group(1), m.group(2)) for m in re.finditer(r'\{date:"([\d-]+)", bands:"([^"]*)"([^\n]*)', _azs)
              if m.group(1) >= _today and "src:" not in m.group(3)]
    _soon = (now.date() + datetime.timedelta(days=30)).isoformat()
    _near = [f"{d} {b[:30]}" for d, b in _nosrc if d <= _soon]
    if _near:
        problems.append(f"{len(_near)} Arizona show(s) in the next 30 days have no src (confirm on the band's own page, or two proper sources, or take them off): " + "; ".join(_near[:8]))
    elif _nosrc:
        notes.append(f"{len(_nosrc)} upcoming Arizona show(s) in shows.js still have no src (world-shows task backfills 5 a run; soonest {min(d for d, b in _nosrc)}).")
except Exception as e:
    problems.append(f"The show source check could not run ({e}).")

# 9e0. The same song twice on the radio (Jan 2, 2027: 12 songs had two uploads on the playlist, so they played twice as often).
# Only exact same band + same title; live versions keep their own title. Heavy, Jan 2, 2027: "No duplicate": rotator/remove_songs.py takes the extra copy off at the next run; still here after a day = look at that robot.
try:
    _cat = json.load(open("show/catalog.json", encoding="utf-8"))
    _cat = _cat if isinstance(_cat, list) else _cat.get("songs", [])
    _seen, _twice = set(), []
    for _s in _cat:
        _k = (_s.get("b"), str(_s.get("t", "")).strip().lower())
        if _k in _seen:
            _twice.append(f"{_s.get('n')} - {_s.get('t')}")
        _seen.add(_k)
    if _twice:
        notes.append(f"{len(_twice)} song(s) are on the radio twice (two uploads; the removal robot takes the extra copy off at its next run): " + "; ".join(_twice[:15]))
except Exception as e:
    problems.append(f"The double song check could not run ({e}).")

# 9e1c. Festival days on band pages (facts auditor, Dec 28, 2026): After The Burial's page named a single day at six
# 2027 festivals (e.g. Rockville May 7) that no festival had announced. A band's festival date must fall inside the
# festival's dates, and a day other than the first needs a "src" naming that day; otherwise use the start date and
# say "festival <dates>, day not announced" in the venue.
try:
    _fests = json.load(open("show/festivals.json", encoding="utf-8"))["festivals"]
    _bj = json.load(open("show/bands.json", encoding="utf-8"))
    _today = now.date().isoformat()
    _out, _nosrc = [], []
    # Block-list bands (rotator/not_here.json) get no page, so their dates show nowhere: skip them (auditor, Jan 2, 2027).
    _blocked = {str(x).lower() for x in json.load(open("rotator/not_here.json", encoding="utf-8")).get("bands", [])}
    for _k, _v in _bj.items():
        if str(_v.get("name", "")).lower() in _blocked:
            continue
        for _t in _v.get("tour") or []:
            _ven, _d = _t.get("venue", ""), _t.get("d", "")
            if _d < _today:
                continue
            for _f in _fests:
                if _f.get("name") and _f["name"] in _ven and re.search(_f.get("match") or re.escape(_f["name"]), _ven, re.I) and _f.get("start") and _f.get("end") and _d[:4] == _f["start"][:4]:
                    if not (_f["start"] <= _d <= _f["end"]):
                        _out.append(f"{_k} {_d} {_f['name']} ({_f['start']}..{_f['end']})")
                    elif _d != _f["start"] and not _t.get("src"):
                        _nosrc.append(f"{_k} {_d} {_f['name']}")
                    break
    if _out:
        problems.append(f"{len(_out)} band festival date(s) fall outside the festival's own dates (fix the day in show/bands.json): " + "; ".join(_out[:8]))
    if _nosrc:
        notes.append(f"{len(_nosrc)} band festival date(s) name a day after the first with no src (band-bios task: add the source naming that day, "
                     "or use the start date with 'day not announced'): " + "; ".join(_nosrc[:6]))
except Exception as e:
    problems.append(f"The festival day check could not run ({e}).")

# 9e1e. Warm bands (Heavy, Jan 1, 2027): a band that came to us is never left waiting for its next step.
try:
    _late = [f"{w['who']} (step {w.get('step')}, due {w['next_on']})" for w in json.load(open("social/follow_list.json", encoding="utf-8")).get("warm", [])
             if w.get("next_on") and w["next_on"] < (now.date() - datetime.timedelta(days=2)).isoformat()]
    if _late:
        problems.append("Warm bands waiting on us (CLAUDE.md 'Warm bands'; follow list and share-back task): " + ", ".join(_late[:6]))
except (FileNotFoundError, ValueError, KeyError) as e:
    notes.append(f"Warm band check skipped ({e}).")

# 9e1d. Instagram handles for Collab invites (auditor, Dec 28, 2026: the Dec 28 follow-list run confirmed 2 new handles,
# not the 5 a run CLAUDE.md asks, and sent 16 of 20 follows, and nothing caught it). The follow-list task logs each run's
# newly confirmed handles in social/follow_list.json "confirmed": {date: [band keys]}; every key must really have ig + ig_ok.
try:
    _fl = json.load(open("social/follow_list.json", encoding="utf-8"))
    _bd = json.load(open("show/bands.json", encoding="utf-8"))
    _days = sorted({x.get("date", "") for x in _fl.get("suggested", []) if x.get("date", "") >= "2026-12-28"})
    if _days:
        _last = _days[-1]
        _conf = (_fl.get("confirmed") or {}).get(_last)
        _ok = sum(1 for v in _bd.values() if v.get("ig") and v.get("ig_ok"))
        _fake = [k for d in (_fl.get("confirmed") or {}).values() for k in d if not (_bd.get(k, {}).get("ig") and _bd.get(k, {}).get("ig_ok"))]
        _nsug = sum(1 for x in _fl.get("suggested", []) if x.get("date") == _last)
        if _conf is None:
            problems.append(f"Follow list ran {_last} but logged no 'confirmed' handles in social/follow_list.json (follow-list task: log each run's new Instagram handles, at least 5).")
        elif len(_conf) < 5 and (_last < "2026-12-29" or len((_fl.get("tried") or {}).get(_last) or []) + len(_conf) >= 15):
            # Second look, Dec 29, 2026: the rule is "5 confirmed or 15 tried", and the Dec 28 run came before the rule.
            notes.append(f"Follow list {_last}: {len(_conf)} new Instagram handle(s) confirmed ({_ok} bands have one).")
        elif len(_conf) < 5:
            problems.append(f"Follow list {_last}: only {len(_conf)} new Instagram handle(s) confirmed, 5 a run is the rule ({_ok} bands have one); posts about the rest go out without a Collab invite.")
        else:
            notes.append(f"Follow list {_last}: {len(_conf)} new Instagram handles confirmed ({_ok} bands have one).")
        if _fake:
            problems.append("follow_list.json 'confirmed' names bands with no ig/ig_ok in show/bands.json: " + ", ".join(_fake[:8]))
        if _nsug < 20:
            notes.append(f"Follow list {_last}: {_nsug} of 20 accounts suggested.")
except Exception as e:
    problems.append(f"The Instagram handle check could not run ({e}).")

# 9e2. Outreach logs keep CLAUDE.md's rules (outreach auditor, Dec 27, 2026): nobody written twice, labels and management
# once a week, daily limits, a published source for every address, bounced addresses never reused, Jinjer and Band of
# the Week dates. Band notes at 3 of 8 for days while 'retry' bands wait is a fault too (Dec 24-27, 2026).
try:
    _oc = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "outreach_check.py")],
                         capture_output=True, text=True, timeout=60).stdout.splitlines()
    _op = [l[9:] for l in _oc if l.startswith("PROBLEM: ")]
    if _op:
        problems.append("Outreach logs break the rules: " + " | ".join(_op[:6]))
    _under = [l for l in _oc if "band notes while" in l]
    if len(_under) >= 3:
        _pace = next((l.split("PACE: ", 1)[1].split(" (")[0] for l in _oc if "PACE: " in l), "8 band notes a day")
        problems.append(f"Band notes ran far under the pace ({_pace}) on {len(_under)} of the last 4 days while unwritten bands wait (see "
                        "social/band_notes.json): the band-notes task must keep going down its list until the pace is met or 20 bands tried.")
except Exception as e:
    problems.append(f"The outreach check could not run ({e}).")

# 9f. Every song on the radio has had its lyrics checked against Heavy's line (Heavy, Dec 27, 2026: "make sure you have
# this and audited for robots cause I'm adding music but need your review"). The "HeavyMusix lyrics check" task fills
# show/lyrics_checked.json twice a day (11:37 AM, 8:37 PM), so a song added before today has had both runs. Was "more than
# 2 days" until Dec 29, 2026, when the midday run saved nothing while 59 new songs waited and nothing raised it.
try:
    _lc = json.load(open("show/lyrics_checked.json", encoding="utf-8")).get("songs", {})
    _cat = json.load(open("show/catalog.json", encoding="utf-8"))
    try:
        _pl = json.load(open("rotator/playlist_items.json", encoding="utf-8")).get("songs", [])
        _added = {o["v"]: o.get("added", "") for o in _pl}
        _snap = json.load(open("rotator/playlist_items.json", encoding="utf-8")).get("checked_utc", "")[:10]
    except Exception:
        _pl, _added, _snap = [], {}, ""
    # A song missing from playlist_items.json joined the radio after that snapshot was taken, so it is newer than the
    # snapshot, not "over 2 days" (auditor, Dec 29, 2026: 59 hits added that morning were reported as 2+ days old).
    try:
        _fresh_snap = bool(_snap) and (now.date() - datetime.date.fromisoformat(_snap)).days < 1
    except ValueError:
        _fresh_snap = False
    # The YouTube playlist also holds songs the site can't play (site_ok false); they need the lyrics check too (Dec 27, 2026).
    _rq = {x.get("v") for x in json.load(open("rotator/remove_queue.json", encoding="utf-8")).get("songs", []) if x.get("status") != "cancelled"}
    _have = {s["v"] for s in _cat}
    _cat = _cat + [{"v": o["v"], "n": o.get("c", "").replace(" - Topic", ""), "t": o.get("t", "")} for o in _pl if o["v"] not in _have and o["v"] not in _rq]
    _late = [s for s in _cat if s["v"] not in _lc and
             ((not _added.get(s["v"]) and not (_fresh_snap and s["v"] not in _added)) or (_added.get(s["v"]) and (now.date() - datetime.date.fromisoformat(_added[s["v"]][:10])).days >= 1))]
    _new = [s for s in _cat if s["v"] not in _lc and s not in _late]
    if _new:
        notes.append(f"Lyrics check: {len(_new)} song(s) new on the radio since the last playlist snapshot, not checked yet (due by tonight's 8:37 PM run).")
    _ask = [v for v in _lc.values() if v.get("verdict") == "ask"]
    if _late:
        problems.append(f"{len(_late)} song(s) on the radio since before today with no lyrics check (run the 'HeavyMusix lyrics check' task): "
                        + "; ".join(f"{s['n']} - {s['t']}" for s in _late[:8]))
    if _ask:
        notes.append(f"Lyrics check: {len(_ask)} questionable song(s) waiting for Heavy's keep or off.")
except Exception as e:
    problems.append(f"The lyrics check record could not be read ({e}).")

# 10. Brand watch (owner, Nov 26, 2026): every HeavyMusix domain stays paid and locked,
# and the site's security certificate stays valid. Expiry soon = problem; unlocked = note.
DOMAINS = ["heavymusix.com", "heavymusix.net", "heavymetalworld.com", "heavymetalworld.net",
           "heavymusicworld.com", "azmusix.com", "azmusix.net"]  # heavymusicworld.net is not registered (checked Nov 26, 2026)
utcnow = datetime.datetime.now(datetime.timezone.utc)
unlocked = []
for d in DOMAINS:
    tld = d.rsplit(".", 1)[1]
    try:
        req = urllib.request.Request(f"https://rdap.verisign.com/{tld}/v1/domain/{d}",
                                     headers={"User-Agent": "HeavyMusix health check"})
        info = json.load(urllib.request.urlopen(req, timeout=30))
        exp = next((e["eventDate"] for e in info.get("events", []) if e.get("eventAction") == "expiration"), None)
        if exp:
            days = (datetime.datetime.fromisoformat(exp.replace("Z", "+00:00")) - utcnow).days
            if days < 45:
                problems.append(f"Domain {d} expires in {days} days: renew it in GoDaddy (turn Auto-renew on).")
            elif days <= 100:
                notes.append(f"HEADS-UP: domain {d} runs out {exp[:10]} ({days} days).")
            else:
                notes.append(f"Domain {d} paid through {exp[:10]}.")
        if "client transfer prohibited" not in info.get("status", []):
            unlocked.append(d)
    except Exception as e:
        notes.append(f"Could not check domain {d} ({e}).")
if unlocked:
    notes.append("Domains without the GoDaddy transfer lock: " + ", ".join(unlocked) + ".")
else:
    notes.append("All HeavyMusix domains are locked.")
try:
    import socket, ssl
    with socket.create_connection(("heavymusix.com", 443), timeout=30) as s:
        with ssl.create_default_context().wrap_socket(s, server_hostname="heavymusix.com") as t:
            cert_end = datetime.datetime.strptime(t.getpeercert()["notAfter"], "%b %d %H:%M:%S %Y %Z")
    cert_days = (cert_end.replace(tzinfo=datetime.timezone.utc) - utcnow).days
    if cert_days < 14:
        problems.append(f"The site's security certificate expires in {cert_days} days (GitHub Pages should renew it; check Settings > Pages).")
    else:
        notes.append(f"Security certificate good for {cert_days} more days.")
except Exception as e:
    problems.append(f"Could not check the site's security certificate ({e}).")

# 9g. Every video we made since Dec 30, 2026 passes the look check (Heavy, Dec 29: "Need to make sure this is all good before posting so
# add your bot audits to review"). The makers already refuse a bad clip; this catches one that got around them, and any queued promo.
try:
    import glob, shutil
    sys.path.insert(0, "scripts")
    import video_check
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        _since = max("2026-12-31", (now - datetime.timedelta(days=2)).strftime("%Y-%m-%d"))
        _q = [x["video"] for x in json.load(open("social/queue.json", encoding="utf-8")) if x.get("video") and x.get("date", "") >= _since]
        _vids = [f for f in sorted(glob.glob("social/cards/*.mp4")) if os.path.basename(f)[:10] >= _since] + [f for f in _q if os.path.exists(f)]
        # Time to read (Heavy, Jan 1, 2027): every video dated Jan 2, 2027 or later, and every queued promo, must prove its words stay up long enough.
        _badv = [(f, video_check.problems(f, timed=os.path.basename(f)[:10] >= "2027-01-02")) for f in _vids]
        for f, b in _badv:
            if b:
                problems.append(f"Video {f} fails the look and reading-time check: " + "; ".join(b[:3]))
        notes.append(f"Video look check: {len(_vids)} recent videos, {sum(1 for _, b in _badv if b)} bad.")
    else:
        notes.append("Video look check skipped: no ffmpeg on this computer.")
except Exception as e:
    problems.append(f"The video look check could not run ({e}).")

# 9g2. Instagram as a stranger sees it (Heavy, Dec 30, 2026: "Has to be flawless. Be creative"): scripts/ig_preview_check.py photographs
# every new Reel on a signed-out phone browser and checks for cut words and a missing logo. Any "fail" in the last 3 days is a problem.
try:
    _ig = json.load(open("social/ig_preview.json", encoding="utf-8")) if os.path.exists("social/ig_preview.json") else {}
    _cut = max("2026-12-31", (datetime.date.today() - datetime.timedelta(days=3)).isoformat())   # Reels before the Dec 30 fix are known
    # A fail already on Heavy's "Metal" list to re-cover by hand ("on_heavys_list": date) is a NOTE, not a problem every run
    # (auditor, Jan 1, 2027: the Dec 31 Blue Medusa and Billy Idol Reels kept the check red after the cover fix and the list item).
    _igbad = [f"{k} ({v.get('why')}) {v.get('url')}" for k, v in _ig.items() if k[:10] >= _cut and v.get("verdict") == "fail" and not v.get("on_heavys_list")]
    _igheavy = [k for k, v in _ig.items() if k[:10] >= _cut and v.get("verdict") == "fail" and v.get("on_heavys_list")]
    if _igheavy:
        notes.append(f"Instagram preview check: waiting for Heavy to re-cover by hand (on his list): {', '.join(_igheavy)}.")
    if _igbad:
        problems.append("Instagram preview check: Reels that look wrong to a stranger: " + "; ".join(_igbad[:4]) +
                        ". Fix the video maker, then Heavy deletes or re-covers the Reel by hand (robots can't).")
    notes.append(f"Instagram preview check: {sum(1 for k in _ig if k[:10] >= _cut)} recent Reels looked at, {len(_igbad)} bad.")
except Exception as e:
    problems.append(f"The Instagram preview check could not be read ({e}).")

# 9g2b. The playlist's first song changed yesterday or today (Heavy, Jan 1, 2027: "It needs to change daily").
try:
    _tj = json.load(open("rotator/top_song.json", encoding="utf-8"))
    _ts = _tj.get("used", [])
    _az = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=7)).date()
    _held = any(x.get("heavy") and x.get("until", "") >= (_az - datetime.timedelta(days=1)).isoformat() for x in _tj.get("next", []))   # Heavy asked for this one to stay up a few days
    if not _held and _az >= datetime.date(2027, 1, 3) and (not _ts or (_az - datetime.date.fromisoformat(_ts[0]["date"])).days > 1):
        problems.append("The 24/7 playlist's first song has not changed since " + (_ts[0]["date"] if _ts else "Jan 1") + ": check the last step of the Playlist reshuffle run.")
    if not _held and len(_ts) > 1 and _ts[0]["v"] == _ts[1]["v"]:
        problems.append("The 24/7 playlist opened with the same song two days in a row.")
except Exception as e:
    problems.append(f"The playlist starter check could not run ({e}).")

# 9h. The blueprint is tested one row a day by the every-robot auditor (Heavy, Jan 2, 2027: "everything in HM is the
# blueprint ... makes it perfect running system"; BLUEPRINT.md, "Kept true").
try:
    _bp = [r for r in json.load(open("social/audit_log.json", encoding="utf-8")).get("runs", []) if r.get("blueprint")]
    _last = max((r.get("date", "")[:10] for r in _bp), default="")
    if not _last or (datetime.date.today() - datetime.date.fromisoformat(_last)).days > 2:
        problems.append("No blueprint row was tested in the last 2 days (BLUEPRINT.md, one row a day, logged in social/audit_log.json).")
    _newest = {}
    for r in sorted(_bp, key=lambda r: r.get("date", "")):
        _newest[r["blueprint"]] = r.get("result")
    notes.append("Blueprint rows passing: %d of 12; open: %s" % (sum(v in ("pass", "fixed") for v in _newest.values()),
                                                                ", ".join(k for k, v in _newest.items() if v == "open") or "none"))
except (FileNotFoundError, ValueError, KeyError) as e:
    problems.append("social/audit_log.json can't be read for the blueprint check: " + str(e)[:80])

# 9g3. Every video post of the next 7 days fits the video's safe area (Dec 30, 2026): a story too long for it posts as a picture
# instead of a video, so the queue gets shortened days ahead, not on the morning.
try:
    sys.path.insert(0, "scripts")
    import make_reel as _mr
    _long, _qq = [], json.load(open("social/queue.json", encoding="utf-8"))
    _done = json.load(open("social/posted.json", encoding="utf-8")) if os.path.exists("social/posted.json") else {}
    for _i in range(7):
        _d = datetime.date.today() + datetime.timedelta(days=_i)
        for _s in ("morning", "afternoon", "matinee", "evening"):
            _it = dict(_sp.plan(_d, _s) or {})
            for _e in _qq:
                if _e.get("date") == _d.isoformat() and _e.get("slot") == _s:
                    _it.update({k: v for k, v in _e.items() if v})
                    break
            if f"{_d}-{_s}" in _done or _it.get("video") or not (_s in ("morning", "evening") or _it.get("third_short")) or not _it.get("big"):
                continue
            _why = _mr.fits(_it.get("kicker", ""), _it.get("big", ""), _it.get("body", ""))
            if _why:
                _long.append(f"{_d} {_s} '{_it.get('big')}'")
    if _long:
        problems.append("Video text too long for the safe area (it would post as a picture): " + "; ".join(_long[:6]) +
                        ". Shorten 'body' (whole sentences) in social/queue.json; check with make_reel.fits().")
except Exception as e:
    problems.append(f"The video fit check could not run ({e}).")

# 9g4. A video slot that went out with no YouTube Short (posts auditor, Dec 31, 2026): the Kreator story at 3:41 PM posted only to
# Bluesky because its first second ran 8 px past the phone-preview box, and nothing told anyone. Shorts are the main growth work,
# so a refused clip is a fault to fix the same day, not a quiet picture post. Sunday evening is the weekly long video.
try:
    _pd = json.load(open("social/posted.json", encoding="utf-8")) if os.path.exists("social/posted.json") else {}
    _qd = json.load(open("social/queue.json", encoding="utf-8"))
    _miss = []
    for _k, _v in _pd.items():
        _m = re.match(r"(\d{4}-\d{2}-\d{2})-(morning|matinee|afternoon|evening)$", _k)
        if not _m or _m.group(1) < max("2026-12-31", (datetime.date.today() - datetime.timedelta(days=2)).isoformat()) or not isinstance(_v, dict):
            continue
        _d, _s = datetime.date.fromisoformat(_m.group(1)), _m.group(2)
        if _s == "evening" and _d.weekday() == 6:
            continue
        _qe = next((e for e in _qd if e.get("date") == _m.group(1) and e.get("slot") == _s), {})
        if _s in ("matinee", "afternoon") and not _qe.get("third_short"):
            continue
        if not _v.get("youtube") and not _v.get("youtube_error"):
            _miss.append(f"{_k} ({_v.get('what', '')[:50]})")
    if _miss:
        problems.append("Video slots that went out with no YouTube Short (clip refused or never made; read that run's 'Video not made' line): " + "; ".join(_miss[:5]))
    notes.append(f"Short check: {len(_miss)} recent video slots without a Short.")
except Exception as e:
    problems.append(f"The missing-Short check could not run ({e}).")

# 9f. Dec 28, 2026 decisions (Heavy: "Make sure you have audits to check and fix like everything else").
try:
    _rk = []
    _cat = json.load(open("show/catalog.json", encoding="utf-8"))
    _metal = {str(x.get("n", "")).strip().lower() for x in _cat if x.get("n")}
    _dr = json.load(open("social/rock_playlist_draft.json", encoding="utf-8"))
    _rockbands = {e["band"].strip().lower() for k in ("ranked", "your_call", "candidates", "songs") for e in _dr.get(k, []) if isinstance(e, dict) and e.get("band")}
    # (a) Metal is metal and rock is rock: a metal-radio band is never cleared for the rock playlist ...
    _both = sorted({e["band"] for e in _dr.get("ranked", []) + [x for x in _dr.get("your_call", []) if x.get("in")]
                    if e.get("band", "").strip().lower() in _metal and not e.get("cut") and not e.get("heavy_ok")})
    if _both:
        _rk.append("metal-radio bands not cut from the rock playlist draft (" + ", ".join(_both[:8]) + "); mark them \"cut\" with the reason")
    # ... and a rock-only band never reaches the metal radio (crossover bands share news and shows only)
    _cross = {b.lower() for b in json.load(open("social/crossover.json", encoding="utf-8"))["crossover"]["bands"]}
    _onmetal = sorted(b for b in _rockbands if b in _metal and b not in _cross)
    if _onmetal:
        _rk.append("rock bands on the metal radio (" + ", ".join(_onmetal[:8]) + "): take them off (rotator/remove_queue.json) unless Heavy made them crossover")
    # (b) The rock robot runs daily once it is set up
    _log = json.load(open("social/rock_playlist_log.json", encoding="utf-8")) if os.path.exists("social/rock_playlist_log.json") else {"runs": []}
    if _dr.get("picks_done") and _dr.get("playlist_id"):
        _last = (_log.get("runs") or [{}])[0].get("date", "")
        if _last < (now - datetime.timedelta(days=2)).strftime("%Y-%m-%d"):
            _rk.append(f"the rock playlist robot last ran {_last or 'never'} (rock-playlist.yml; check the YT_ROCK_TOKEN secret)")
        _run = (_log.get("runs") or [{}])[0]
        if _run.get("error"):
            _rk.append("the rock robot stopped part-way: " + _run["error"][:160])
        for _p in _run.get("problems", []):
            _rk.append("rock playlist: " + _p)
        if len(_run.get("no_video", [])) > 10:
            _rk.append(f"{len(_run['no_video'])} rock songs have no video found")
        if _run.get("songs_on_it", 99) < 60:
            _rk.append(f"the rock playlist has only {_run['songs_on_it']} songs")
        _notok = {e.get("videoId") for e in _dr.get("ranked", []) + _dr.get("your_call", []) if e.get("verdict") in ("off", "ask")} & set(_dr.get("robot_added", []))
        if _notok and _last != now.strftime("%Y-%m-%d"):
            _rk.append(f"{len(_notok)} rock song(s) without an ok lyrics verdict may still be on the playlist (run rock-playlist.yml)")
        _wait = [e for e in _dr.get("ranked", []) if e.get("found") and not e.get("cut") and not e.get("lyrics_checked") and e["found"] < (now - datetime.timedelta(days=5)).strftime("%Y-%m-%d")]
        if len(_wait) > 60:
            _rk.append(f"{len(_wait)} new rock songs waiting over 5 days for the lyrics check")
        try:
            _made = json.load(open("rotator/scout_feed.json", encoding="utf-8")).get("made", "")[:10]
            if _made < (now - datetime.timedelta(days=3)).strftime("%Y-%m-%d"):
                _rk.append(f"the rock radio charts were last read {_made} (scout-feed.yml), so no new songs are coming in")
        except Exception as _e:
            _rk.append(f"the rock radio charts file could not be read ({_e})")
    elif _dr.get("picks_done"):
        _rk.append("the rock picks are in but the playlist was never built (run rock-playlist.yml)")
    # The rock page and the Metal | Rock switch (live Dec 28, 2026)
    _rp = open("rock/index.html", encoding="utf-8").read() if os.path.exists("rock/index.html") else ""
    if "/rock/radio.js" not in _rp or len(json.load(open("show/rock_playlist.json", encoding="utf-8")).get("songs", [])) < 60:
        _rk.append("the rock home page is missing, loads the wrong player, or its song list is short (scripts/rock_site.py, show/rock_playlist.json)")
    for _n, _v in (_dr.get("channel_setup") or {}).items():   # cover, front page, bio: retried every morning
        if _v != "done" and not str(_v).startswith("by hand") and now.strftime("%Y-%m-%d") > "2026-12-31":
            _rk.append(f"the rock channel's {_n} still isn't set after 3 days: {_v[:120]}")
    if _dr.get("robot_added") and _dr.get("last_run", "") < (now - datetime.timedelta(days=2)).strftime("%Y-%m-%d"):
        _rk.append("the rock robot runs but its notes are not being saved (the Save step in rock-playlist.yml)")
    _dsk = json.load(open("social/rock_shows_checked.json", encoding="utf-8")) if os.path.exists("social/rock_shows_checked.json") else {}
    if now.strftime("%Y-%m-%d") > "2026-12-31" and max(_dsk.values(), default="") < (now - datetime.timedelta(days=2)).strftime("%Y-%m-%d"):
        _rk.append("the rock news and shows desk has not worked for 2 days (the 'HeavyMusix Rock: news and shows' task)")
    # The rotating scroll and the mood mixes (Dec 28, 2026)
    _sc = json.load(open("show/scroll.json", encoding="utf-8"))
    # One rock Short a day, never the same twice (Dec 28, 2026)
    _rs = json.load(open("social/rock_posted.json", encoding="utf-8")) if os.path.exists("social/rock_posted.json") else {}
    _az = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=7)).date() if hasattr(datetime, "datetime") else (datetime.now(timezone.utc) - timedelta(hours=7)).date()
    if str(_az) > "2026-12-30" and (not _rs or (_az - type(_az).fromisoformat(max(_rs))).days > 2):
        _rk.append(f"no rock Short since {max(_rs) if _rs else 'the start'} (rock-short.yml; YouTube limit or the YT_ROCK_TOKEN secret)")
    _ks = [v.get("key") for v in _rs.values()]
    if len(_ks) != len(set(_ks)):
        _rk.append("a rock Short was posted twice (social/rock_posted.json)")
    _so = json.load(open("social/rock_social.json", encoding="utf-8")) if os.path.exists("social/rock_social.json") else {}
    if _so and not {"instagram", "facebook", "threads"} <= set(_so[max(_so)]):
        _rk.append(f"the last rock video ({max(_so)}) missed " + ", ".join(sorted({"instagram", "facebook", "threads"} - set(_so[max(_so)]))) + " (rock-short.yml)")
    if str(_az) > "2026-12-30" and (not _so or (_az - type(_az).fromisoformat(max(_so)[:10])).days > 2):
        _rk.append("no rock video on Instagram, Facebook and Threads for 2 days (rock-short.yml)")
    _pv = [k for k, v in _rs.items() if v.get("youtube_note")]
    if _pv:
        _rk.append(f"YouTube locked {len(_pv)} rock Short(s) as private: the rock Google project needs YouTube's free audit form")
    for _side in ("metal", "rock"):
        if len(_sc.get(_side, [])) < 6:
            _rk.append(f"the {_side} scroll has only {len(_sc.get(_side, []))} rotating lines (show/scroll.json, scripts/rock_part.py)")
        _dead = [x["u"] for x in _sc.get(_side, []) if x["u"].startswith("/") and x["u"] != "/" and not os.path.exists(x["u"].split("#")[0].lstrip("/"))]
        if _dead:
            _rk.append("dead link in the scroll: " + ", ".join(_dead[:4]))
    _rsongs = json.load(open("show/rock_playlist.json", encoding="utf-8")).get("songs", [])
    _thin = [m["name"] for m in json.load(open("social/rock_moods.json", encoding="utf-8")).get("moods", []) if sum(m["id"] in s.get("m", []) for s in _rsongs) < 8]
    if len(_thin) > 1:   # one may be waiting for its songs
        _rk.append("rock mixes with under 8 songs, so hidden on the page: " + ", ".join(_thin))
    _nosw = [f for f in glob.glob("*.html") + glob.glob("bands/*.html") + glob.glob("news/*.html") if 'class="wip"' in (_h := open(f, encoding="utf-8").read()) and "sideswitch" not in _h]
    if _nosw:
        _rk.append(f"{len(_nosw)} page(s) without the Metal | Rock switch: " + ", ".join(_nosw[:5]))
    # Every link, picture and file on both sides, and nothing mixed between them (Heavy, Dec 28, 2026: "flawless for Rock and Metal")
    import subprocess as _spx
    _st = _spx.run([sys.executable, "scripts/side_test.py"], capture_output=True, text=True, timeout=600)
    if _st.returncode:
        _rk.append("side test: " + " ".join(_st.stdout.split())[:500])
    _rsh = [s for s in json.load(open("show/rock_shows.json", encoding="utf-8")).get("shows", []) if s.get("d", "") >= now.strftime("%Y-%m-%d")]
    if len(_rsh) < 25:
        _rk.append(f"only {len(_rsh)} rock tour dates left in show/rock_shows.json: the rock shows task needs to add new tours")
    # (c) Held pages stay off the site until Heavy says go
    _held = [f for f in ("royalty-check.html", "band-welcome.html", "band-form-help.html") if os.path.exists(f)]
    if _held:
        _rk.append("held pages are on the live site: " + ", ".join(_held) + " (take them off; they live on their held branches)")
    # (d) Rock venue notes (Sphere and other main venues) wait for the rock page
    _mo = json.load(open("social/media_outreach.json", encoding="utf-8"))
    if not (os.path.exists("rock.html") or os.path.exists("rock/index.html")) and any(v.get("status") == "sent" for v in _mo.get("rock_venue_queue", [])):
        _rk.append("a rock venue note went out before heavymusix.com/rock is live")
    # (e) Crossover bands are never on the block list
    _nh = {b.lower() for b in json.load(open("rotator/not_here.json", encoding="utf-8")).get("bands", [])}
    if _cross & _nh:
        _rk.append("crossover bands on the block list: " + ", ".join(sorted(_cross & _nh)))
    if _rk:
        problems.append("Metal and rock rules (Dec 28): " + "; ".join(_rk) + ".")
    else:
        notes.append(f"Metal and rock rules hold ({len(_cross)} crossover bands; rock picks {'in' if _dr.get('picks_done') else 'waiting for Heavy'}).")
except Exception as e:
    problems.append(f"The metal and rock rules check could not run ({e}).")

# 9g. The data work (Heavy, Dec 29, 2026: "Make sure all this happens and works flawlessly"): the numbers behind the weekly trends
# report stay fresh, the city calendar is built every day, and both sides' listening is really being counted.
try:
    _dw, _days = [], lambda d: (now.date() - datetime.date.fromisoformat(d)).days
    _bn = json.load(open("social/band_numbers.json", encoding="utf-8"))
    if _days(_bn["updated"]) > 8 or len(_bn["bands"]) < 60 or _bn.get("problems"):
        _dw.append(f"band streaming numbers are from {_bn['updated']} with {len(_bn['bands'])} bands (run band-numbers.yml) {_bn.get('problems') or ''}")
    _cj = json.load(open("show/calendar.json", encoding="utf-8"))
    if _days(_cj["made"]) > 2 or len(_cj["shows"]) < 500:
        _dw.append(f"the city calendar was last built {_cj['made']} with {len(_cj['shows'])} shows (calendar_part.py in build_pages.py)")
    if "cal-city" not in open("metal-calendar.html", encoding="utf-8").read():
        _dw.append("metal-calendar.html lost its city picker")
    for _f, _w in (("radio.js", "side-start/"), ("rock/radio.js", "side-start/"), ("have-your-say.html", 'name="ind-time"')):
        if _w not in open(_f, encoding="utf-8").read():
            _dw.append(f"{_f} no longer has {_w}")
    # Dec 29, 2026 promises kept: club sizes looked up every night, one "by the numbers" post a week, no show listed twice.
    _cq = json.load(open("show/capacity_queue.json", encoding="utf-8"))["venues"]
    _tried, _nights = sum(v.get("status") != "todo" for v in _cq), _days("2026-12-29")
    if _nights >= 3 and _tried < len(_cq) and _tried < 3 * (_nights - 1):
        _dw.append(f"only {_tried} club sizes looked up in {_nights} nights (the nightly world-shows task does 5 a night from show/capacity_queue.json)")
    _nq = [q["date"] for q in json.load(open("social/queue.json", encoding="utf-8")) if "by the numbers" in (q.get("kicker") or "").lower()]
    if now.date() >= datetime.date(2027, 1, 14) and not any(-7 <= _days(d) <= 7 for d in _nq):
        _dw.append("no 'by the numbers' post within a week either side of today (the social manager writes one a week in social/queue.json)")
    _once = {}
    for _d, _k, _b, _v, *_ in _cj["shows"]:
        for _x in {x.strip().lower() for x in _b.split(",")}:
            _once[(_d, _k, _x)] = _once.get((_d, _k, _x), 0) + 1
    _twice = sorted(k for k, n in _once.items() if n > 1)
    if _twice:
        _dw.append(f"{len(_twice)} band(s) listed twice in one city on one night: " + "; ".join(" ".join(k) for k in _twice[:4]))
    if _dw:
        problems.append("Data work: " + "; ".join(_dw) + ".")
    else:
        notes.append(f"Data work: {len(_bn['bands'])} bands with streaming numbers, {len(_cj['shows'])} shows in the city calendar.")
except Exception as e:
    problems.append(f"The data work check could not run ({e}).")

# 11. Room to grow (Heavy, Dec 29, 2026: tell him about upgrades about three months ahead).
# The web host allows 1 GB for the whole site; 201 MB on Dec 29, 2026, growing about 57 MB a week.
try:
    import subprocess
    _files = [f for f in subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True).stdout.split("\0") if f and os.path.exists(f)]
    _mb = sum(os.path.getsize(f) for f in _files) / 1e6
    if not _files:
        notes.append("Site size could not be measured.")
    elif _mb > 800:
        problems.append(f"The site is {_mb:.0f} MB of the 1,000 MB the host allows: clear out old share pictures and cards, or move host, now.")
    else:
        notes.append(("HEADS-UP: " if _mb > 450 else "") + f"Site size {_mb:.0f} MB of 1,000 MB, {len(_files)} files.")
except Exception as e:
    problems.append(f"The site size check could not run ({e}).")

report = ["# HeavyMusix health check", f"Checked {now.strftime('%Y-%m-%d %H:%M')} Arizona time.", ""]
report += ["## Problems"] + [f"- {p}" for p in problems] + [""] if problems else ["All good."]
report += ["## Details"] + [f"- {n}" for n in notes]
open("health_report.md", "w").write("\n".join(report) + "\n")
print("\n".join(report))
sys.exit(1 if problems else 0)
