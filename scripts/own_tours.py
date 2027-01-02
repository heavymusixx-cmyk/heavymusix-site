#!/usr/bin/env python3
"""Own tour pages (Heavy, Jan 2, 2027: "That should always be the source first ... people depend on it", then "Fix dude").

Opens every band's OWN site in a real browser, because most tour lists are loaded by a widget a plain page reader can't
see, and compares the shows there with our band page. It never changes a band page itself: it writes show/own_tours.json,
and the band-bios task (or a live session) adds what is missing, by the "source comes first" rule in CLAUDE.md.

For each band: {"url", "checked", "got": "dates" | "none" | "unreadable" | "robots no", "shows": [{"d", "city", "venue", "text"}],
"missing": dates they list and we don't, "extra": dates we list inside their range and they don't (never removed by this alone)}.

It reads a site's robots.txt first and leaves the site alone when that says no. Each site: at most 3 pages a day, no sign-in,
no forms. Run: python3 scripts/own_tours.py [band keys...]   (GitHub: .github/workflows/own-tours.yml, daily)
"""
import asyncio, datetime, json, os, re, sys, urllib.parse, urllib.request, urllib.robotparser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "show/own_tours.json")
TODAY = datetime.date.today()
AGENT = "HeavyMusixBot"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36 "
      f"{AGENT}/1.0 (+https://heavymusix.com)")
SOCIAL = ("bandcamp.", "facebook.", "instagram.", "linktr.", "//x.com", "twitter.")
MON = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
MON.update({"mai": 5, "okt": 10, "dez": 12, "ene": 1, "abr": 4, "ago": 8, "dic": 12, "mär": 3})
M = r"(?P<m>Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Mai|Okt|Dez|Ene|Abr|Ago|Dic|Mär)[a-zé]*\.?"
PATS = [re.compile(r"\b(?P<d>\d\d)\.(?P<n>\d\d)\.?\s*[-–]\s*\d\d\.\d\d\.(?P<y>20\d\d)\b"),   # "29.04-01.05.2027": the first day
        re.compile(r"^\W*(?P<d>\d{1,2})\s+" + M + r"\s+(?P<y>\d\d)\b(?![:.])", re.I),   # "27 Jan 17" = 2017
        re.compile(r"\b(?P<y>20\d\d)[-./](?P<n>\d\d)[-./](?P<d>\d\d)\b"),
        re.compile(r"\b" + M + r"\s*(?P<d>\d{1,2})(?:st|nd|rd|th)?\b(?:\s*[-–]\s*\d{1,2})?(?:[,\s]+(?P<y>20\d\d))?", re.I),
        re.compile(r"\b(?P<d>\d{1,2})(?:st|nd|rd|th|\.)?(?:\s*[-–]\s*\d{1,2})?\s*" + M + r"(?:[,\s]+(?P<y>(?:20)?\d\d)(?![\d:.]))?", re.I),
        re.compile(r"\b(?P<d>\d\d)\.(?P<n>\d\d)\.(?P<y>20\d\d)\b")]
TOUR = re.compile(r"\b(tour|tours|shows?|live|dates|gigs?|concerts?|konzerte|termine|fechas|events?)\b", re.I)

# Album, video and news lines also carry dates: never shows.
NOISE = re.compile(r"album|single|video|read more|pre-?(order|save)|premiere|last updated|soundtrack|on sale|posted|out now|unleash|released|was born|copyright|©|sold since", re.I)
# Words a site uses when it truly has no shows, and when it is holding robots back (never pushed past: we wait).
NONE = re.compile(r"no upcoming (shows|tour|events|dates)|(there are|currently) no (upcoming|shows|tour)", re.I)
HELD = re.compile(r"request is being verified|checking (the site|your browser)|verify you are human|requires cookies to be enabled", re.I)
REREAD = 2        # days before a site that was read fine is opened again: be a light visitor
REREAD_HELD = 4   # days before a site that held us back is tried again
KEEP = 14         # days a good result is kept when a later visit can't read the page

# Places a show list service mixes up with a band (first run, Jan 2, 2027: "Down" got County Down's football ground).
WRONG = {"down": r"pairc esler|wexford park"}

# Reads the known tour widgets (Bandsintown, Seated, Songkick), then schema.org events, then the page's own text.
JS = r"""() => {
  const T = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : '', out = [];
  document.querySelectorAll('.bit-event').forEach(e => out.push({date: T(e.querySelector('.bit-date, .bit-event-date')) ||
    (T(e.querySelector('.bit-topDate')) + ' ' + T(e.querySelector('.bit-bottomDate'))), city: T(e.querySelector('.bit-location')),
    venue: T(e.querySelector('.bit-venue')), text: T(e)}));
  document.querySelectorAll('.seated-event-row').forEach(e => out.push({date: T(e.querySelector('.seated-event-date-cell')),
    city: T(e.querySelector('.seated-event-venue-location')), venue: T(e.querySelector('.seated-event-venue-name')), text: T(e)}));
  const ld = [];
  document.querySelectorAll('script[type="application/ld+json"]').forEach(s => { try {
    const w = o => { if (Array.isArray(o)) o.forEach(w); else if (o && typeof o == 'object') {
      if (/Event|Festival/.test(String(o['@type'])) && o.startDate) { const l = Array.isArray(o.location) ? o.location[0] : (o.location || {}), a = l.address || {};
        ld.push({date: String(o.startDate).slice(0, 10), city: typeof a == 'string' ? a : [a.addressLocality, a.addressRegion, a.addressCountry && (a.addressCountry.name || a.addressCountry)].filter(Boolean).join(', '),
                 venue: l.name || '', text: o.name || ''}); }
      Object.values(o).forEach(w); } }; w(JSON.parse(s.textContent)); } catch (e) {} });
  return {widget: out, ld, text: document.body ? document.body.innerText.slice(0, 60000) : '',
          links: [...document.querySelectorAll('a[href]')].map(a => [a.href, (a.innerText || a.getAttribute('aria-label') || '').trim()]).slice(0, 400)};
}"""


def day(s, near=None):
    """The first date in s. With no year written: the next time that day comes round."""
    for p in PATS:
        m = p.search(s or "")
        if not m:
            continue
        g = m.groupdict()
        try:
            mo = int(g["n"]) if g.get("n") else MON[g["m"].lower()[:3]]
            if g.get("y"):
                return datetime.date(int(g["y"]) + (2000 if len(g["y"]) == 2 else 0), mo, int(g["d"])), True   # "27 Jan 17" = 2017
            d = datetime.date(TODAY.year, mo, int(g["d"]))
            if d < TODAY - datetime.timedelta(days=45):
                d = d.replace(year=d.year + 1)
            return d, False
        except (ValueError, KeyError):
            continue
    return None, False


def from_text(text):
    """Lines that carry a date, with the lines around them, when the page has no known widget."""
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.split("\n")]
    cut = []
    for x in lines:   # a whole tour written as one paragraph: start a new line at every date
        at = [m.start() for m in re.finditer(r"(?:\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[a-z]*,? )?\b" + M + r"\s*\d{1,2}\b|\b\d{1,2}\.\d\d\.20\d\d", x, re.I)]
        cut += [x[i:j].strip() for i, j in zip([0] + at, at + [len(x)])] if len(at) > 2 else [x]
    lines = [x for x in cut if x]
    out, head = [], 0
    for i, x in enumerate(lines):
        h = re.fullmatch(r"(?:[A-Za-z/ &]{2,30}\s)?(20\d\d)(?:\s*[-–:]\s*[A-Za-z/ &]{2,30})?", x)   # "2026", "EUROPE/UK 2027", "2027 - USA"
        if h and not day(x)[0] and not (i and len(x) < 8 and day(lines[i - 1])[0]):   # a bare year right after a date belongs to it
            head = int(h.group(1))   # a heading such as "2026" or "2027 - USA" gives the year for the lines under it
        if NOISE.search(x):
            continue
        two = x if day(x)[0] else (x + " " + lines[i + 1] if re.fullmatch(M + r"|\d{1,2}\.?", x, re.I) and i + 1 < len(lines) else "")   # "JAN" / "20"
        d, y = day(two)
        nxt = re.fullmatch(r"[^\d©]{0,3}(20\d\d)\D{0,3}", lines[i + 1]) if i + 1 < len(lines) else None
        if d and not y and (nxt or head):   # "OCT 29" with "2026" on the next line, or under a year heading
            try:
                d, y = d.replace(year=int(nxt.group(1)) if nxt else head), True
            except ValueError:
                pass
        if d and len(x) < 120:
            out.append({"d": d, "year": y, "city": "", "venue": "", "text": " | ".join(lines[i:i + 5])[:220]})
    return out


def robots(url, cache={}):
    host = "/".join(url.split("/")[:3])
    if host not in cache:
        rp = urllib.robotparser.RobotFileParser()
        try:
            txt = urllib.request.urlopen(urllib.request.Request(host + "/robots.txt", headers={"User-Agent": UA}), timeout=15).read().decode("utf-8", "replace")
            rp.parse(txt.splitlines())
        except urllib.error.HTTPError as e:
            rp.parse([] if 400 <= e.code < 500 and e.code not in (401, 403, 429) else ["User-agent: *", "Disallow: /"])
        except Exception:
            rp.parse(["User-agent: *", "Disallow: /"])   # can't read the rules: leave the site alone
        cache[host] = rp
    return cache[host].can_fetch(AGENT, url)


async def read(ctx, key, band):
    start = (band.get("tour_own") or {}).get("url") or band["official"]
    todo, seen, shows, err, blocked, peek = [start], [], [], "", 0, ""
    if start.rstrip("/") != band["official"].rstrip("/"):
        todo.append(band["official"])
    base = urllib.parse.urlparse(band["official"]).netloc.replace("www.", "")
    while todo and len(seen) < 3 and not shows:
        u = todo.pop(0)
        if u.split("#")[0].rstrip("/") in [s.split("#")[0].rstrip("/") for s in seen]:
            continue
        if not await asyncio.to_thread(robots, u):
            blocked += 1
            continue
        seen.append(u)
        pg = await ctx.new_page()
        try:
            r = await pg.goto(u, wait_until="domcontentloaded", timeout=45000)
            if r and r.status >= 400:
                err = f"HTTP {r.status}"
                continue
            for _ in range(4):
                await pg.mouse.wheel(0, 2500)
                await pg.wait_for_timeout(1700)
            for name in ("Accept all", "Accept", "Alle akzeptieren"):   # a cookie box often holds the widget back
                b = pg.get_by_role("button", name=name, exact=True)
                if await b.count():
                    await b.first.click(timeout=3000)
                    await pg.wait_for_timeout(3500)
                    break
            more = pg.get_by_text(re.compile(r"^\s*(show all( tour)? dates|show more( dates)?|view all( dates)?|load more|more dates)\s*$", re.I))
            if await more.count():
                try:
                    await more.first.click(timeout=3000)
                    await pg.wait_for_timeout(3000)
                except Exception:
                    pass
            found, texts, links = [], [], []
            for f in pg.frames:
                try:
                    x = await f.evaluate(JS)
                except Exception:
                    continue
                found += x["widget"] or x["ld"]
                own = f == pg.main_frame or re.search(r"bandsintown|seated|songkick|tour|event", f.url, re.I)
                if own:
                    texts.append(x["text"])
                if f == pg.main_frame:
                    links = x["links"]
            m = re.search(r"(tour|live|upcoming|shows?|dates)\b", " ".join(texts), re.I)
            peek = re.sub(r"\s+", " ", " ".join(texts))[m.start() if m else 0:][:600] or peek
            for e in found:
                d, y = day(e["date"])
                if d:
                    shows.append({"d": d, "year": y, "city": e["city"][:80], "venue": e["venue"][:100], "text": e["text"][:220]})
            if not shows:   # some bands list a tour without ever writing "tour" (Psycroptic, Jan 2, 2027)
                shows = [s for s in from_text("\n".join(texts)) if s["d"] >= TODAY]
                if not re.search(r"/(tour|shows?|live|dates|gigs|concerts?|events?)", u, re.I) and len({s["d"] for s in shows}) < 4:
                    shows = []   # a few dates on a home page are usually news (an album, a video), not a tour list
            for h, t in links:
                if base in urllib.parse.urlparse(h).netloc and (TOUR.search(t[:30]) or re.search(r"/(tour|tours|shows?|live|dates|gigs|concerts?|tour-dates|events)/?$", h, re.I)) \
                        and not re.search(r"merch|product|collection|video|album|news|archive|past|announce|/tag/|/category/", h, re.I):
                    todo.insert(0, h) if h not in todo else None
        except Exception as e:
            err = str(e).split("\n")[0][:120]
        finally:
            await pg.close()
    uniq = {}
    for s in sorted(shows, key=lambda s: s["d"]):
        if key in WRONG and re.search(WRONG[key], s["venue"] + s["text"], re.I):
            continue
        if s["d"] >= TODAY:
            uniq.setdefault((s["d"], s["city"]), s)
    rows = [{"d": s["d"].isoformat(), "city": s["city"], "venue": s["venue"], "text": s["text"], **({} if s["year"] else {"no_year": True})} for s in uniq.values()]
    got = "dates" if rows else "robots no" if blocked and not seen else "held" if HELD.search(peek) else "none" if NONE.search(peek) else "unreadable"
    ours = {t["d"] for t in band.get("tour") or [] if t["d"] >= TODAY.isoformat()}
    theirs = {r["d"] for r in rows}
    res = {"url": seen[-1] if seen else start, "checked": TODAY.isoformat(), "got": got, "shows": rows,
           "missing": sorted(theirs - ours), "extra": sorted(d for d in ours - theirs if theirs and min(theirs) <= d <= max(theirs))}
    if not rows:
        res["peek"] = peek[:600]   # what the page showed, so the next fix doesn't have to guess
    if err and not rows:
        res["error"] = err
    return key, res


async def main():
    from playwright.async_api import async_playwright
    bands = json.load(open(os.path.join(ROOT, "show/bands.json"), encoding="utf-8"))
    keys = sys.argv[1:] or [k for k, b in bands.items() if b.get("official_ok") and os.path.exists(os.path.join(ROOT, "bands", k + ".html"))
                            and not any(s in b["official"] for s in SOCIAL)]
    try:
        old = json.load(open(OUT, encoding="utf-8"))["bands"]
    except (FileNotFoundError, ValueError, KeyError):
        old = {}
    def due(k):
        r = old.get(k) or {}
        try:
            days = (TODAY - datetime.date.fromisoformat(r.get("tried") or r["checked"])).days
        except (KeyError, ValueError):
            return True
        return days >= (REREAD_HELD if r.get("last_try") == "held" else REREAD if r.get("got") in ("dates", "none") else 1)
    if not sys.argv[1:]:
        keys = [k for k in keys if due(k)]
    sem = asyncio.Semaphore(4)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(user_agent=UA, locale="en-US", viewport={"width": 1280, "height": 900})

        async def one(k):
            async with sem:
                try:
                    return await asyncio.wait_for(read(ctx, k, bands[k]), 240)
                except Exception as e:
                    return k, {"url": bands[k]["official"], "checked": TODAY.isoformat(), "got": "unreadable", "shows": [], "missing": [], "extra": [], "error": str(e)[:120] or "too slow"}
        res = dict(await asyncio.gather(*[one(k) for k in keys]))
        await br.close()
    for k, r in res.items():
        was = old.get(k) or {}
        if r["got"] in ("unreadable", "held") and was.get("got") in ("dates", "none") \
                and (TODAY - datetime.date.fromisoformat(was["checked"])).days <= KEEP:
            was.update(tried=TODAY.isoformat(), last_try=r["got"])   # keep the last good read; "checked" stays its real day
            old[k] = was
        else:
            r["tried"], r["last_try"] = TODAY.isoformat(), r["got"]
            old[k] = r
    json.dump({"_about": "What each band's own site lists, read daily by scripts/own_tours.py. 'missing' = on their site, not on our page.",
               "updated": TODAY.isoformat(), "bands": dict(sorted(old.items()))}, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    from collections import Counter
    print("Own tour pages:", dict(Counter(r["got"] for r in res.values())))
    for k, r in res.items():
        print(f"{k}: {r['got']}, {len(r['shows'])} shows, missing {len(r['missing'])}, extra {len(r['extra'])} {r.get('error', '')} {r['url']}")


if __name__ == "__main__":
    asyncio.run(main())
