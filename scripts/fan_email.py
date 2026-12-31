"""Weekly fan email: every Tuesday morning (owner, Dec 13, 2026: so fans have time to plan for shows), sends "This week in HeavyMusix" to the Brevo list
"HeavyMusix Fans" (fans who signed up and confirmed by email).

Content, worldwide first: "Find your metal shows" (every city), the week's top stories, then Arizona, our home scene (show of the week, coming up), "New on HeavyMusix" (site updates from
social/updates.json), newly announced Arizona shows coming up, 3 Band Survival Kit
tips (tips.js; the newest ones, each from a different topic), and a link back to
the radio. Built only from the site's own data (news.js, shows.js, updates.json, tips.js).

Announcements: `python scripts/fan_email.py --announce` sends the one-off email in
social/announcement.json (launch day, band submissions open, a merch drop...) once,
after the owner approves it. Run it from the "Weekly fan email" workflow with
"announce" switched on.

Needs the GitHub secret BREVO_API_KEY. Without it the robot does nothing.
Sender: HeavyMusix <info@heavymusix.com> (must be a verified sender in Brevo).
Every email carries our own one-click unsubscribe link at the top and bottom ({{ unsubscribe }},
filled in by Brevo); Brevo also adds its postal footer and the List-Unsubscribe header.
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

API = "https://api.brevo.com/v3"
ROCK = "--rock" in sys.argv   # the rock edition (Dec 28, 2026): same email, same day, its own list, only rock news and shows
LIST_NAME = "HeavyMusix Rock Fans" if ROCK else "HeavyMusix Fans"
SITE = "https://heavymusix.com/"
HOME = SITE + ("rock/" if ROCK else "")
W = "rock" if ROCK else "metal"
WSHOWS, SHOWDIR, SIDE = ("shows.html", "shows/", "rock/") if ROCK else ("metal-shows.html", "metal-shows/", "")
CAMPAIGN = "Weekly rock fan email" if ROCK else "Weekly fan email"
AZ = dt.timezone(dt.timedelta(hours=-7))
esc = lambda s: html.escape(str(s or ""), quote=True)


# Logo and brand line at the top and bottom of every email (owner, Dec 15, 2026). The brand line is real text, so it
# still shows when a mail app blocks images. New logo: replace images/brand/email-logo.png (1120x285).
def brand_row(width, size, pad):
    # Fixed width AND height: when a mail app can't load the picture (iPhone Mail, Dec 15, 2026), the space
    # stays logo-sized and shows "HeavyMusix" in big letters instead of a huge empty square.
    height = round(width * 285 / 1120)
    return (f'<tr><td align="center" style="background:#050404;padding:{pad};text-align:center">'
            f'<a href="{HOME}?ref=email" style="color:#e8e2d4;text-decoration:none">'
            f'<img src="{SITE}images/brand/email-logo.png" width="{width}" height="{height}" alt="HeavyMusix" '
            f'style="display:block;width:{width}px;height:{height}px;margin:0 auto;border:0;font:700 {round(height * .5)}px/{height}px Georgia,serif;color:#e8e2d4;text-align:center"></a>'
            f'<div style="font:700 {size}px/1.4 Georgia,serif;color:#e8e2d4;margin-top:4px">{"HeavyMusix Rock &middot; Where the Rockers live." if ROCK else "Where every Band and MetalHead belongs."}&trade;</div></td></tr>')


HEADER = brand_row(290, 15, "14px 8px 16px")
FOOTER = brand_row(220, 14, "16px 8px 18px")


def js_data(file, var):
    code = (f"eval(require('fs').readFileSync({json.dumps(file)},'utf8')"
            f"+';process.stdout.write(JSON.stringify({var}))')")
    return json.loads(subprocess.check_output(["node", "-e", code], text=True))


def slug_of(n):  # same as build_pages.py / news.js
    return n["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", n["title"].lower()).strip("-")[:60]


def call(method, path, key, body=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"api-key": key, "accept": "application/json",
                                          "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        return json.loads(raw) if raw else {}


def pick_tips(today, week_ago, n=3):
    """3 tips for the email (owner, Nov 30, 2026): newest first (added in the last 7 days),
    each from a different topic; the rest filled by a weekly rotation so emails don't repeat."""
    try:
        tips = js_data("tips.js", "TIPS")
    except Exception:
        return []
    out, cats = [], set()
    def add(t):
        if len(out) < n and t not in out and t["cat"] not in cats:
            out.append(t); cats.add(t["cat"])
    for t in reversed(tips):  # new tips go at the end of the list
        if t.get("added", "") > week_ago:
            add(t)
    week = (today - dt.date(2026, 11, 27)).days // 7
    for i in range(len(tips)):
        add(tips[(week * n + i) % len(tips)])
    return out


# ---------- Shows near you (Heavy, Dec 26, 2026: show reminders by email, "Do what's best"). The city a fan typed when signing up
# is the switch: with a city, the Tuesday email opens with the shows near it; without one, nothing changes. Never print an address
# or a city a fan typed: these logs are public.


def _plain(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip()


COUNTRY_ALIAS = {"usa": "united states", "us": "united states", "america": "united states", "uk": "united kingdom", "england": "united kingdom",
                 "scotland": "united kingdom", "wales": "united kingdom", "deutschland": "germany", "holland": "netherlands", "brasil": "brazil", "espana": "spain"}
CITY_ALIAS = {"munchen": "munich", "koln": "cologne", "wien": "vienna", "praha": "prague", "warszawa": "warsaw", "milano": "milan", "roma": "rome",
              "lisboa": "lisbon", "kobenhavn": "copenhagen", "ciudad de mexico": "mexico city", "cdmx": "mexico city", "nyc": "new york", "new york city": "new york", "la": "los angeles"}


def near_key(typed, cities):
    """"Phoenix, USA" -> "phoenix-az"; a city we list no show in -> its state or country, "@United States: Arizona" / "@Germany"; else ""."""
    parts = [_plain(p) for p in re.split(r"[,/;]", typed or "") if _plain(p)]
    if not parts:
        return ""
    name = CITY_ALIAS.get(parts[0], parts[0])
    rest = [COUNTRY_ALIAS.get(p, p) for p in parts[1:]]
    place = lambda c: {_plain(c[2]), _plain(c[6].split(":")[-1]), _plain(c[1].rsplit(",", 1)[-1]) if "," in c[1] else ""}
    hits = [c for c in cities if _plain(c[1].rsplit(",", 1)[0]) == name]
    if hits and rest:
        named = [c for c in hits if any(p in place(c) for p in rest)]
        # "Birmingham, France" is not our Birmingham: with a known country that doesn't fit, use the country instead
        hits = named if named or any(p in place(c) for c in cities for p in rest) else hits
    if not hits and name in PHX and (not rest or rest[0] in ("arizona", "az", "united states")):
        return "phoenix-az"
    if hits:
        return max(hits, key=lambda c: len(c[4]))[0]
    for p in rest + [COUNTRY_ALIAS.get(parts[0], parts[0])]:   # smallest area first: a US state, then a country
        for want in (lambda c: ":" in c[6] and p in (_plain(c[6].split(":")[-1]), _plain(c[1].rsplit(",", 1)[-1])), lambda c: p == _plain(c[2])):
            g = [c for c in cities if want(c)]
            if g:
                return "@" + (g[0][6] if want(g[0]) and p != _plain(g[0][2]) else g[0][2])
    return ""


METRO = {"phoenix-az", "mesa-az", "tempe-az", "glendale-az", "scottsdale-az", "chandler-az", "gilbert-az", "peoria-az"}   # one drive: a Phoenix fan wants the Mesa shows too
PHX = {"gilbert", "chandler", "scottsdale", "peoria", "glendale", "tempe", "mesa", "surprise", "goodyear", "avondale", "queen creek", "apache junction"}


def near_block(key, cities, today):
    """The "Shows near you" block for one city key: its own shows in the next 60 days, then others in the same state or country."""
    lo, hi = today.isoformat(), (today + dt.timedelta(days=60)).isoformat()
    rows = lambda cs: sorted({(x[0], x[1], x[2], c[1]) for c in cs for x in c[4] if lo <= x[0] <= hi})
    me = next((c for c in cities if c[0] == key), None)
    area = me[6] if me else key[1:]
    home = [c for c in cities if c[0] in METRO] if key in METRO else [me] if me else []
    mine = rows(home)[:8]
    seen = {(a[0], a[1]) for a in mine}
    around = [x for x in rows([c for c in cities if c not in home and (c[6] == area or c[2] == area)]) if (x[0], x[1]) not in seen][:4 if mine else 6]
    if not mine and not around:
        return ""
    li = lambda x: f'<li style="margin:6px 0"><strong>{esc(x[1])}</strong><br>{dt.date.fromisoformat(x[0]).strftime("%A, %b %-d")} &middot; {esc(x[2])}{", " if x[2] else ""}{esc(x[3])}</li>'
    title = "Phoenix area" if key in METRO else me[1] if me else area.split(": ")[-1]
    out = f'<div style="font:700 20px Georgia,serif;margin-bottom:6px">Shows near you: {esc(title)}</div>'
    if mine:
        out += '<ul style="padding-left:18px;margin:0 0 8px">' + "".join(map(li, mine)) + "</ul>"
    elif me:
        out += f'<p style="margin:0 0 8px">Nothing in {esc(me[1].rsplit(",", 1)[0])} in the next 60 days. Closest we have:</p>'
    if around:
        out += (f'<div style="font:700 15px Arial,sans-serif;margin:8px 0 2px">Also in {esc(area.split(": ")[-1])}</div>' if mine else "") + '<ul style="padding-left:18px;margin:0">' + "".join(map(li, around)) + "</ul>"
    link = f"{HOME}{SHOWDIR}{key}.html" if me and me[3] else HOME + WSHOWS
    return (f'<tr><td style="padding:18px 22px 0;font:15px/1.5 Arial,sans-serif;color:#e8e2d4"><div style="border:2px solid #a3121b;padding:16px;background:#140708">{out}'
            f'<p style="margin:10px 0 0"><a href="{link}?ref=email" style="color:#ff4a52">See every show and club info</a></p>'
            f'<p style="margin:6px 0 0;font-size:13px;color:#b9b0a2">Always check with the venue before you go. Wrong city? Just reply with yours.</p></div></td></tr>')


def near_sections(today, max_cities=60):
    """The local blocks, one shown per fan. Our key may send emails but not read the fan list, so nothing here looks at any fan:
    the email carries a block for each city with the most shows, and the email service picks the one that fits the city the fan typed."""
    cities = js_data(SIDE + "world-shows.js", "WORLD")["cities"]
    lo, hi = today.isoformat(), (today + dt.timedelta(days=60)).isoformat()
    n = lambda c: sum(lo <= x[0] <= hi for x in c[4])
    has = lambda words: " or ".join(f'"{v}" in contact.CITY' for w in words for v in dict.fromkeys((w, w.lower(), w.upper())))
    tests = [(has(sorted(w.title() for w in PHX | {"phoenix"})), near_block("phoenix-az", cities, today))]
    seen = {"phoenix"} | PHX
    for c in sorted(cities, key=lambda c: -n(c)):
        name = c[1].rsplit(",", 1)[0].strip()
        if n(c) < 2 or len(name) < 4 or _plain(name) in seen or '"' in name:
            continue
        seen.add(_plain(name))
        tests.append((has(dict.fromkeys([name, unaccent(name)])), near_block(c[0], cities, today)))
        if len(tests) >= max_cities:
            break
    by = {}
    for c in cities:
        by[c[2]] = by.get(c[2], 0) + n(c)
    tests.append((has(["Arizona", ", Az"]), near_block("@United States: Arizona", cities, today)))
    for land in sorted((x for x in by if x != "United States" and by[x] >= 3), key=lambda x: -by[x])[:20]:
        tests.append((has([land] + (["England", "Scotland", "Wales", ", UK"] if land == "United Kingdom" else [])), near_block("@" + land, cities, today)))
    tests = [(a, b) for a, b in tests if b]
    out = "{% if contact.CITY %}" + "".join(("{% if " if k == 0 else "{% elif ") + a + " %}" + b for k, (a, b) in enumerate(tests)) + "{% endif %}{% endif %}"
    print(f"Shows near you: {len(tests)} places ready, {len(out) // 1024} KB")
    return out


def unaccent(s):
    import unicodedata
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def build(today):
    news = js_data(SIDE + "news.js", "NEWS")
    shows = js_data(SIDE + "shows.js", "SHOWS")
    # Dec 26, 2026 (Heavy: "Any auto posts and emails follow the music rule in or out"): no story or show that names a
    # band on the one block list (rotator/not_here.json).
    try:
        _nb = [re.compile(r"(?<!\w)" + re.escape(b) + r"(?!\w)", re.I) for b in json.load(open("rotator/not_here.json", encoding="utf-8")).get("bands", []) if len(b) > 2]
    except Exception:
        _nb = []
    _bad = lambda t: any(p.search(t or "") for p in _nb)
    news = [n for n in news if not _bad(n.get("title", "") + " " + " ".join(n.get("text", [])))]
    shows = [s for s in shows if not _bad(json.dumps(s, ensure_ascii=False))]
    try:   # the worldwide metal hub (owner, Dec 20, 2026): everyone gets the link to their own city's shows
        _w = js_data(SIDE + "world-shows.js", "WORLD")["cities"]
        world = (len(_w), len({c[2] for c in _w}))
    except Exception:
        world = None
    week_ago = (today - dt.timedelta(days=7)).isoformat()
    stories = [n for n in news if n["date"] > week_ago]
    week_line = f"This week in {W}"
    if ROCK and len(stories) < 3:   # a quiet rock week: the newest stories of the last 3 weeks, and never call them this week's
        stories, week_line = [n for n in news if n["date"] > (today - dt.timedelta(days=21)).isoformat()], "The latest in rock"
        _mo = "January February March April May June July August September October November December".split()
        def _over(n):   # "...on December 18" is old news on December 29
            m = re.search(r"\b(" + "|".join(_mo) + r") (\d{1,2})\b(?!,? 20\d\d)", n["title"])
            if not m:
                return False
            try:
                return dt.date.fromisoformat(n["date"]) <= dt.date(int(n["date"][:4]), _mo.index(m.group(1)) + 1, int(m.group(2))) < today
            except ValueError:
                return False
        stories = [n for n in stories if not _over(n)]
    lead = [n for n in stories if n.get("tag") != "Throwback"][:6] + [n for n in stories if n.get("tag") == "Throwback"][:1]
    try:
        ups = json.load(open("social/updates.json", encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        ups = []
    ups = [u for u in ups if u.get("date", "") > week_ago and (not ROCK or re.search(r"\brock\b", u.get("text", ""), re.I))][:5]
    soon = [s for s in shows if today.isoformat() <= s["date"] <= (today + dt.timedelta(days=21)).isoformat()][:8]
    soon_title = "coming up"
    if not soon:  # quiet stretch (like the holidays): list the next shows instead of nothing
        soon = sorted([s for s in shows if s["date"] >= today.isoformat()], key=lambda s: s["date"])[:5]
        soon_title = "next shows"
    # Show of the week (owner, Dec 7, 2026): same pick as the shows page, the biggest bill in the next 7 days; never by any deal.
    wk = sorted([s for s in shows if today.isoformat() <= s["date"] <= (today + dt.timedelta(days=6)).isoformat()],
                key=lambda s: (-len([b for b in s["bands"].split(",") if b.strip()]), s["date"]))
    sotw = wk[0] if wk and not ROCK else None
    red, bone = "#a3121b", "#e8e2d4"
    # Band of the Week (Heavy, Dec 26, 2026): same band as that week's posts; never by any deal.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from social_plan import week_band
    bow = None if ROCK else week_band(today)
    bow_text = " ".join((bow["posts"].get("mon") or ["", ""])[:2]).replace(" They're our Band of the Week.", "") if bow else ""
    rows = "".join(
        f'<tr><td style="padding:14px 0;border-bottom:1px solid #2a2324">'
        f'<div style="font:700 12px Arial,sans-serif;color:#ff4a52;text-transform:uppercase;letter-spacing:.06em">{esc(n.get("tag", "News"))}</div>'
        f'<a href="{HOME}news/{slug_of(n)}.html?ref=email" style="font:700 19px Georgia,serif;color:{bone};text-decoration:none">{esc(n["title"])}</a>'
        f'<div style="font:15px/1.5 Arial,sans-serif;color:#cfc7b4;margin-top:6px">{esc(n["text"][0][:220])}{"..." if len(n["text"][0]) > 220 else ""}</div></td></tr>'
        for n in lead)
    show_rows = "".join(
        f'<li style="margin:6px 0"><strong>{esc(s["bands"])}</strong> &middot; {esc(s["venue"])}, {esc(s["city"])} &middot; {dt.date.fromisoformat(s["date"]).strftime("%a, %b %-d")}</li>'
        for s in soon)
    tip_rows = "".join(
        f'<div style="margin:0 0 12px;padding-left:12px;border-left:4px solid {red}">'
        f'<div style="font:700 16px Georgia,serif;color:{bone}">{esc(t["title"])}</div>'
        f'<div style="font:15px/1.5 Arial,sans-serif;color:#cfc7b4;margin-top:4px">{esc(t["text"])}</div></div>'
        for t in pick_tips(today, week_ago))
    up_rows = "".join(
        f'<li style="margin:6px 0">{esc(u["text"])}' + (f' <a href="{esc(u["link"])}{"&" if "?" in u["link"] else "?"}ref=email" style="color:#ff4a52">See it</a>' if u.get("link") else "") + '</li>'
        for u in ups)
    body = f"""<div style="background:#050404;padding:24px 0"><table role="presentation" width="100%" style="max-width:600px;margin:0 auto;background:#0b0a0a;border:3px solid {bone}">
<tr><td style="padding:8px 22px;font:13px Arial,sans-serif;color:#b9b0a2;text-align:right">Not into it anymore? <a href="{{{{ unsubscribe }}}}" style="color:#e8e2d4">Unsubscribe in one click</a>, no hard feelings.</td></tr>
{HEADER}
<tr><td style="background:{red};padding:10px 22px;font:700 20px Georgia,serif;color:#fff;text-align:center">{week_line}</td></tr>
<!--near-->
{f'<tr><td style="padding:18px 22px 0;font:15px/1.5 Arial,sans-serif;color:{bone}"><div style="border:1px solid #555;padding:14px;background:#111"><div style="font:700 18px Georgia,serif;margin-bottom:4px">Find your {W} shows</div>Upcoming {W} shows in {world[0]} cities across {world[1]} countries. Pick your city once and it&rsquo;s always first.<br><a href="{HOME}{WSHOWS}?ref=email" style="color:#ff4a52">See shows in your city</a> &middot; <a href="{HOME}{WSHOWS}?ref=email#request-city" style="color:#ff4a52">Request your city</a></div></td></tr>' if world else ''}
<tr><td style="padding:8px 22px 0"><table role="presentation" width="100%">{rows}</table></td></tr>
{f'<tr><td style="padding:18px 22px 0;font:15px/1.5 Arial,sans-serif;color:{bone}"><div style="font:700 12px Arial,sans-serif;color:#ff4a52;text-transform:uppercase;letter-spacing:.06em">Band of the Week</div><div style="font:700 22px Georgia,serif;margin:2px 0 6px">{esc(bow["band"])}</div>{esc(bow_text)}<br><a href="{SITE}bands/{bow["slug"]}.html?ref=email" style="color:#ff4a52">Hear {esc(bow["band"])} free</a></td></tr>' if bow else ''}
{f'<tr><td style="padding:18px 22px 0"><div style="border:2px solid {red};padding:16px;text-align:center;background:#140708"><div style="font:700 12px Arial,sans-serif;color:#ff4a52;text-transform:uppercase;letter-spacing:.1em">Arizona show of the week</div><div style="font:700 24px Georgia,serif;color:{bone};margin:6px 0">{esc(sotw["bands"])}</div><div style="font:15px Arial,sans-serif;color:#cfc7b4">{dt.date.fromisoformat(sotw["date"]).strftime("%A, %B %-d")} &middot; {esc(sotw["venue"])}, {esc(sotw["city"])}</div><a href="{SITE}arizona-metal-shows.html?ref=email" style="display:inline-block;margin-top:10px;color:#ff4a52">Directions and calendar</a></div></td></tr>' if sotw else ''}
{f'<tr><td style="padding:18px 22px;font:15px/1.5 Arial,sans-serif;color:{bone}"><div style="font:700 18px Georgia,serif;margin-bottom:6px">Arizona, our home scene: {soon_title}</div><ul style="padding-left:18px;margin:0">{show_rows}</ul></td></tr>' if soon else ''}
{f'<tr><td style="padding:18px 22px 0;font:15px/1.5 Arial,sans-serif;color:{bone}"><div style="font:700 18px Georgia,serif;margin-bottom:6px">New on HeavyMusix</div><ul style="padding-left:18px;margin:0">{up_rows}</ul></td></tr>' if ups else ''}
{f'<tr><td style="padding:18px 22px 0;font:15px/1.5 Arial,sans-serif;color:{bone}"><div style="font:700 18px Georgia,serif;margin-bottom:8px">3 tips for bands this week</div>{tip_rows}<a href="{SITE}band-kit.html?ref=email" style="color:#ff4a52">Want them all? Open your Band Survival Kit</a></td></tr>' if tip_rows else ''}
<tr><td style="padding:18px 22px 24px;font:15px/1.5 Arial,sans-serif;color:{bone}">
<a href="{HOME}?ref=email" style="display:inline-block;background:{red};color:#fff;font:700 16px Arial,sans-serif;padding:12px 20px;text-decoration:none;border:2px solid {bone}">&#9654;&#xFE0E; Listen to HeavyMusix {"Rock" if ROCK else "Radio"}</a>
<p style="margin:16px 0 0;color:#cfc7b4">In a band? Band submissions open soon at <a href="https://heavymusix.com/submit?ref=email" style="color:#cfc7b4">heavymusix.com/submit</a>. Free, always.</p>
<p style="margin:12px 0 0;color:#cfc7b4">Know a {"rocker" if ROCK else "MetalHead"} who&rsquo;d dig this? Forward it. They can join free at <a href="{"https://heavymusix.com/rock/newsletter.html" if ROCK else "https://heavymusix.com/join"}?ref=forward" style="color:#cfc7b4">{"heavymusix.com/rock" if ROCK else "heavymusix.com/join"}</a>. Follow us: <a href="https://www.instagram.com/heavymusix/" style="color:#cfc7b4">Instagram</a>{"" if ROCK else ' &middot; <a href="https://www.youtube.com/@HeavyMusix" style="color:#cfc7b4">YouTube</a>'}.</p>
<p style="margin:12px 0 0;color:#cfc7b4">{"Keep it loud, family!" if ROCK else "Stay heavy, family!"} &#129304;&#xFE0E; &mdash; Heavy</p></td></tr>
{FOOTER}
<tr><td style="padding:14px 22px 20px;border-top:1px solid #333;font:13px/1.5 Arial,sans-serif;color:#b9b0a2">You get this because you signed up at heavymusix.com. Want out? <a href="{{{{ unsubscribe }}}}" style="color:#e8e2d4">Unsubscribe in one click</a>, or just reply &ldquo;unsubscribe.&rdquo; You&rsquo;re always welcome back.<br>HeavyMusix &middot; 2345 E Thomas Rd Ste 100 #520 &middot; Phoenix, AZ 85016 &middot; USA</td></tr>
</table></div>"""
    # The best-known band leads the subject (Dec 26, 2026): Dec 22 went out as "Manntra fire off...", while our own numbers
    # say famous names get opened. Falls back to the top story.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from social_plan import BIG_NAMES
    known = [n for n in lead if n.get("tag") != "Throwback" and any(re.search(r"(?<!\w)" + re.escape(b) + r"(?!\w)", n["title"][:70]) for b in BIG_NAMES)]
    lead_title = (known or lead)[0]["title"] if lead else week_line
    # Worldwide first (owner, Dec 20-21, 2026: "we are world wide"): the subject leads with the week's top story;
    # the email opens with "Find your metal shows" for every city, and Arizona (our home scene) follows the stories.
    head = lead_title.split(", plus ")[0].split(" plus ")[0]
    subject = week_line + ": " + (head if len(head) <= 80 else head[:77].rsplit(" ", 1)[0] + "...")
    return subject, body, len(lead)


def build_announcement():
    """One-off email from social/announcement.json: {"id", "subject", "title", "text": [paragraphs], "link", "button"}."""
    a = json.load(open("social/announcement.json", encoding="utf-8"))
    red, bone = "#a3121b", "#e8e2d4"
    link = a["link"] + ("&" if "?" in a["link"] else "?") + "ref=announce"
    paras = "".join(f'<p style="margin:0 0 12px">{esc(t)}</p>' for t in a["text"])
    body = f"""<div style="background:#050404;padding:24px 0"><table role="presentation" width="100%" style="max-width:600px;margin:0 auto;background:#0b0a0a;border:3px solid {bone}">
<tr><td style="padding:8px 22px;font:13px Arial,sans-serif;color:#b9b0a2;text-align:right">Not into it anymore? <a href="{{{{ unsubscribe }}}}" style="color:#e8e2d4">Unsubscribe in one click</a>, no hard feelings.</td></tr>
{HEADER}
<tr><td style="padding:22px;font:16px/1.55 Arial,sans-serif;color:{bone}"><div style="font:700 26px Georgia,serif;margin-bottom:12px">{esc(a["title"])}</div>{paras}
<a href="{esc(link)}" style="display:inline-block;background:{red};color:#fff;font:700 16px Arial,sans-serif;padding:12px 20px;text-decoration:none;border:2px solid {bone}">{esc(a.get("button", "See it on HeavyMusix"))}</a>
<p style="margin:16px 0 0;color:#cfc7b4">&mdash; Heavy</p></td></tr>
{FOOTER}
<tr><td style="padding:14px 22px 20px;border-top:1px solid #333;font:13px/1.5 Arial,sans-serif;color:#b9b0a2">You get this because you signed up at heavymusix.com. Want out? <a href="{{{{ unsubscribe }}}}" style="color:#e8e2d4">Unsubscribe in one click</a>, or just reply &ldquo;unsubscribe.&rdquo; You&rsquo;re always welcome back.<br>HeavyMusix &middot; 2345 E Thomas Rd Ste 100 #520 &middot; Phoenix, AZ 85016 &middot; USA</td></tr></table></div>"""
    return a["subject"][:120], body, a.get("id", "")


def main():
    key = os.environ.get("BREVO_API_KEY", "").strip()
    today = dt.datetime.now(AZ).date()
    announce = "--announce" in sys.argv
    if announce:
        if not os.path.exists("social/announcement.json"):
            print("No social/announcement.json; nothing to announce."); return
        subject, body, aid = build_announcement()
        sent = []
        try:
            sent = json.load(open("social/announced.json", encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            pass
        if aid in sent and "--preview" not in sys.argv:
            print(f"Announcement {aid} was already sent; not sending it twice."); return
        count = 99
    else:
        subject, body, count = build(today)
    if "--preview" in sys.argv:
        for a in sys.argv:   # --near="Phoenix, USA" shows what that fan would see
            if a.startswith("--near="):
                cs = js_data(SIDE + "world-shows.js", "WORLD")["cities"]
                body = body.replace("<!--near-->", near_block(near_key(a[7:], cs), cs, today))
        open("announcement-preview.html" if announce else ("rock-" if ROCK else "") + "fan-email-preview.html", "w", encoding="utf-8").write(body)
        print(f"Preview written ({count} stories): {subject}")
        return
    if not key:
        print("BREVO_API_KEY is not set yet; the weekly fan email is waiting for the owner's Brevo key.")
        return
    now = dt.datetime.now(AZ)
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not (now.weekday() == 1 and now.hour >= 6):
        print(f"Too early or not Tuesday ({now:%a %H:%M} Arizona); the next timer sends it."); return
    if count < 3:
        print("Fewer than 3 stories this week; skipping the email.")
        sys.exit("The email check needs at least 3 stories.") if "--check" in sys.argv else None
        return
    try:
        lists = call("GET", "/contacts/lists?limit=50", key).get("lists", [])
        lst = next((l for l in lists if l.get("name", "").strip().lower() == LIST_NAME.lower()), None)
        if not lst:
            print(f'No Brevo list named "{LIST_NAME}" yet; nothing sent.')
            return
        if "--check" not in sys.argv and not (lst["uniqueSubscribers"] if lst.get("uniqueSubscribers") is not None else lst.get("totalSubscribers")):   # people who left do not count
            print("The fan list has no subscribers yet; nothing sent.")
            return
        if not announce and "--check" not in sys.argv:   # never twice in a week (Dec 15, 2026: a second run sent the same email again)
            since = today - dt.timedelta(days=5)
            for c in call("GET", "/emailCampaigns?type=classic&limit=50&sort=desc&excludeHtmlContent=true", key).get("campaigns", []):
                m = re.match(re.escape(CAMPAIGN) + r" (\d{4}-\d{2}-\d{2})$", c.get("name", ""))
                if m and dt.date.fromisoformat(m.group(1)) > since and c.get("status") != "draft":
                    print(f"This week's email already went out ({m.group(1)}); not sending it twice."); return
        near = ""
        if not announce:
            try:
                near = near_sections(today)
            except Exception as e:   # the weekly email always goes out, with or without the local block
                print("Shows near you left out this week:", type(e).__name__, getattr(e, "code", ""), getattr(e, "url", "").split("?")[0][-40:], e.read().decode(errors="replace")[:200] if hasattr(e, "read") else "")
        plain_body, body = body, body.replace("<!--near-->", near)
        make = lambda html_: call("POST", "/emailCampaigns", key, {
            "name": (f"Announcement {aid}" if announce else f"{CAMPAIGN} {today.isoformat()}"),
            "subject": subject,
            "sender": {"name": "HeavyMusix Rock" if ROCK else "HeavyMusix", "email": "info@heavymusix.com"},
            "replyTo": "info@heavymusix.com",
            "htmlContent": "<html><body style=\"margin:0\">" + html_ + "</body></html>",
            **({} if "--check" in sys.argv else {"recipients": {"listIds": [lst["id"]]}}),
        })
        if "--check" in sys.argv:   # is the email accepted as built? Makes a draft, never sends it, deletes it again
            camp = make(body)
            call("DELETE", f"/emailCampaigns/{camp['id']}", key)
            print("Check passed: the email service accepted this week's email" + (" with the shows near each fan." if near else ", without the local shows.")); return
        try:
            camp = make(body)
        except urllib.error.HTTPError as e:
            if not near:
                raise
            print(f"Sent without the local block (the email service refused it: {e.code})")
            camp = make(plain_body)
        call("POST", f"/emailCampaigns/{camp['id']}/sendNow", key)
        print(f"Sent to list {lst['id']}: {subject}")
        if announce:
            json.dump(sent + [aid], open("social/announced.json", "w", encoding="utf-8"), indent=1)
    except urllib.error.HTTPError as e:
        said = e.read().decode(errors="replace")[:400]
        if "no contacts associated" in said:   # everyone left, or no one has confirmed yet: not a fault
            print("The fan list has nobody on it yet; nothing sent."); return
        print(f"Brevo error {e.code}: {said}")
        sys.exit(1)


if __name__ == "__main__":
    main()
