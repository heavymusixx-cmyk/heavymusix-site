#!/usr/bin/env python3
"""Tour check (Heavy, Dec 27, 2026: "Fix these ongoing catch the things now. Add checks").

Our own news ran Overkill's and Cannibal Corpse's tours on Dec 12-13, 2026, and two weeks later their band pages still
showed no dates. This check catches that: for every tour or festival story in news.js from the last 30 days, each band
NAMED IN THE TITLE that has a band page must show a date inside the story's date range, either in its "tour"
(show/bands.json) or through a festival in show/festivals.json. It also counts band pages whose tour dates were last
checked more than 14 days ago.

A band must show the FIRST and the LAST date the story names (more than 3 weeks after the story, so ticket on-sale
days don't count). If a band truly isn't on one of those dates (the story names another band's or another festival's
date), the fixer adds it to show/tour_check_ok.json with the reason, and the check stops asking. An entry with "until"
is a dated hold (a second source not found yet): after that day the check asks again.

Run: python3 scripts/tour_check.py         (prints MISSING lines and the stale count; exit 1 if anything is MISSING)
Used by: scripts/health_check.py (raises a problem) and the "HeavyMusix band bios" task (fixes the MISSING lines first).
"""
import datetime, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MONTHS = {m: i + 1 for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
DATE_RE = re.compile(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(20\d\d))?\b")
TOURISH = re.compile(r"tour|festival|fest\b|dates|shows|bill|lineup|line-up|headline|residency|cruise", re.I)


def load_news():
    js = ("const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8').replace(/^\\s*(const|let) /mg,'var '));"
          "process.stdout.write(JSON.stringify(NEWS))")
    out = subprocess.run(["node", "-e", js, os.path.join(ROOT, "news.js")], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def story_range(s):
    """Earliest and latest future date the story mentions."""
    text = " ".join([s.get("title", "")] + list(s.get("text") or []))
    sd = datetime.date.fromisoformat(s["date"])
    found = []
    for mon, day, yr in DATE_RE.findall(text):
        try:
            if yr:
                d = datetime.date(int(yr), MONTHS[mon.lower()[:3]], int(day))
            else:   # no year written: the next time that day comes round after the story
                d = datetime.date(sd.year, MONTHS[mon.lower()[:3]], int(day))
                if d < sd:
                    if (sd - d).days <= 100:   # a day that just passed (on-sale day, a tour start): not a future date
                        continue
                    d = d.replace(year=sd.year + 1)
        except ValueError:
            continue
        if d > sd + datetime.timedelta(days=21):   # skip ticket on-sale dates right after the story
            found.append(d)
    return (min(found), max(found)) if found else None


def covered(band, key, name, d, fest):
    """Is date d (give or take a day) on the band's page, as a tour date or a festival it plays?"""
    lo, hi = (d - datetime.timedelta(days=1)).isoformat(), (d + datetime.timedelta(days=1)).isoformat()
    if any(lo <= t.get("d", "") <= hi for t in band.get("tour") or []):
        return True
    for f in fest:
        if f.get("start", "9") <= hi and f.get("end", f.get("start", "0")) >= lo:
            if key in (f.get("lineup") or []) or any(name.lower() == str(b).lower() for b in (f.get("bill") or [])):
                return True
    return False


def main():
    print("ORDERS FOR THE BAND PAGES TASK (these win over older numbers in its own prompt, Jan 2, 2027): no 40-date limit, put in "
          "every date; read the band's own tour page first, then its label, then the venue; clear every MISSING and OWN SITE GAP line "
          "this run; then work OWN SITE TO DO, soonest show first, 25 a run, and write \"tour_own\" each time.")
    today = datetime.date.today()
    bands = json.load(open(os.path.join(ROOT, "show/bands.json"), encoding="utf-8"))
    fest = json.load(open(os.path.join(ROOT, "show/festivals.json"), encoding="utf-8")).get("festivals", [])
    pages = {k for k in bands if os.path.exists(os.path.join(ROOT, "bands", k + ".html"))}
    names = {k: (bands[k].get("name") or k.replace("-", " ").title()) for k in pages}
    missing = []
    # Checked exceptions: {"ok": [{"story": "<first 60 characters of the title>", "band": "<key>", "why": "...", "date": "...", "until": optional}]}
    try:
        # An entry with "until" (YYYY-MM-DD) is a dated hold, e.g. a second source not found yet: after that day the
        # check asks again (Auditor, Dec 26, 2026), so an unconfirmed tour can't be parked forever.
        ok = {(x["story"], x["band"]) for x in json.load(open(os.path.join(ROOT, "show/tour_check_ok.json"), encoding="utf-8"))["ok"]
              if x.get("until", "9999") >= today.isoformat()}
    except (FileNotFoundError, ValueError, KeyError):
        ok = set()
    for s in load_news():
        try:
            sd = datetime.date.fromisoformat(s.get("date", ""))
        except ValueError:
            continue
        if (today - sd).days > 30 or not (s.get("tag") == "Tours" or TOURISH.search(s.get("title", ""))):
            continue
        if re.match(r"(on this day|this day in metal)", s.get("title", ""), re.I):   # history, not a new tour
            continue
        rng = story_range(s)
        if not rng or rng[1] < today:
            continue
        for k in pages:
            n = names[k]
            m = None if len(n) < 3 else re.search(r"(?<![\w'-])" + re.escape(n) + r"(?![\w'])", s["title"], re.I)
            # The verb "release" in a headline is not the band Release: an all-lowercase match of a one-word
            # name is an ordinary word, not a band (Morning check, Dec 27, 2026)
            if not m or (" " not in n and m.group(0).islower() and not n.islower()):
                continue
            if re.search(r"\b(ex-|former\s+)" + re.escape(n), s["title"], re.I):   # a former member's news, not the band's
                continue
            if (s["title"][:60], k) in ok:
                continue
            gaps = [d for d in sorted(set(rng)) if not covered(bands[k], k, n, d, fest)]
            if gaps:
                missing.append(f"MISSING: {n} (bands/{k}.html) shows no date on {', '.join(map(str, gaps))} from the story "
                               f"\"{s['title'][:90]}\" ({s['date']}); tour last checked {bands[k].get('tour_checked', 'never')}. "
                               f"Add the dates, or if the band truly isn't on that date, add it to show/tour_check_ok.json")
    # Every band named on a show we list (shows.js, show/world_shows.json) must show that date on its page too (facts
    # auditor, Dec 27, 2026: 200 Stab Wounds' page had 4 of its 55 tour dates, including its Apr 13 Mesa show that our
    # own Arizona list carried, because the band-pages task filled the headliners' tours but not the support acts').
    # A band truly not on a listed date goes in show/tour_check_ok.json as {"story": "show <date> <venue>", "band": key}.
    byname = {names[k].lower(): k for k in pages}
    js = ("const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8').replace(/^var SHOWS/m,'global.SHOWS'));"
          "process.stdout.write(JSON.stringify(SHOWS))")
    try:
        az = json.loads(subprocess.run(["node", "-e", js, os.path.join(ROOT, "shows.js")], capture_output=True, text=True, check=True).stdout)
    except Exception:
        az = []
    listed = [(s.get("date", ""), s.get("bands", ""), s.get("venue", ""), s.get("city", "") + ", AZ") for s in az]
    listed += [(s.get("d", ""), s.get("bands", ""), s.get("venue", ""), s.get("city", ""))
               for s in json.load(open(os.path.join(ROOT, "show/world_shows.json"), encoding="utf-8")).get("shows", []) if s.get("ok")]
    for d, bill, venue, city in listed:
        if d < today.isoformat():
            continue
        for n in [x.strip().split(":")[-1].strip() for x in bill.split(",")]:
            k = byname.get(n.lower())
            if not k or (f"show {d} {venue}"[:60], k) in ok:
                continue
            if not covered(bands[k], k, names[k], datetime.date.fromisoformat(d), fest):
                missing.append(f"MISSING: {names[k]} (bands/{k}.html) shows no date on {d} ({venue}, {city}), a show we list with "
                               f"them on the bill; tour last checked {bands[k].get('tour_checked', 'never')}. Add the date (and check the "
                               f"rest of that tour), or if the band truly isn't on it, add it to show/tour_check_ok.json")
    # Bands on one shared tour must show the same dates (facts auditor, Dec 30, 2026: Paleface Swiss's page had all 26
    # dates of the In Flames and Trivium spring 2027 run, but both headliners' pages stopped at 24, copied from a
    # label page that left off Riga and Katowice). Two pages sharing 8+ dates (same day, same city) are one tour: a date
    # one of them has inside that run (up to a week after its last shared date), from a source that also backs its shared
    # dates, that the other lacks is printed as a CHECK line.
    # A band truly not on that date goes in show/tour_check_ok.json as {"story": "cotour <date> <city>", "band": key}.
    def city0(c):
        return (c or "").split(",")[0].strip().lower()
    tours = {k: {(t.get("d", ""), city0(t.get("city"))) for t in (bands[k].get("tour") or []) if t.get("d", "") >= today.isoformat()}
             for k in pages}
    srcs = {k: {(t.get("d", ""), city0(t.get("city"))): set(t.get("src") or []) for t in (bands[k].get("tour") or [])} for k in pages}
    keys = [k for k in pages if len(tours[k]) >= 8]
    cotour = []   # printed as CHECK lines (not a failure yet): many are support acts on only part of a run
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            shared = tours[a] & tours[b]
            if len(shared) < 8:
                continue
            lo = min(d for d, _ in shared)
            hi = (datetime.date.fromisoformat(max(d for d, _ in shared)) + datetime.timedelta(days=7)).isoformat()
            for x, y in ((a, b), (b, a)):
                ydays = {d for d, _ in tours[y]}
                # Only a date from the same announcement as the shared run on x's own page (a source in common), so a
                # support act's separate headline shows don't count as the other band's.
                run_src = set().union(*(srcs[x].get(sd, set()) for sd in shared))
                for d, c in sorted(tours[x] - tours[y]):
                    if not (srcs[x].get((d, c), set()) & run_src):
                        continue
                    if lo <= d <= hi and d not in ydays and (f"cotour {d} {c}"[:60], y) not in ok:
                        cotour.append(f"CHECK: {names[y]} (bands/{y}.html) shows no date on {d} ({c}) although "
                                       f"{names[x]}'s page has it inside the {len(shared)} dates the two bands share; "
                                       f"check the full tour announcement and add it, or if {names[y]} truly isn't on it, add "
                                       f"it to show/tour_check_ok.json")
    # A tour's own source link often names every band on it ("...ingested-announce-tour-with-psycroptic..."). If one of our
    # bands is named there and its page lacks 3 or more of those dates, it is MISSING (Heavy, Jan 2, 2027: "This should be
    # flawless people depend on it"; Psycroptic's page showed 0 of 23 dates while Ingested's page linked that very story).
    # A band truly not on them goes in show/tour_check_ok.json as {"story": "named <source link>"[:60], "band": key}.
    def slug(x):
        return re.sub(r"[^a-z0-9]+", "-", (x or "").lower()).strip("-")
    slugs = {k: slug(names[k]) for k in pages if len(slug(names[k])) >= 6}   # short names ("death") are ordinary words
    named = {}
    for k in pages:
        for t in bands[k].get("tour") or []:
            if t.get("d", "") < today.isoformat():
                continue
            for u in t.get("src") or []:
                path = "-" + slug(u.split("//")[-1].partition("/")[2]) + "-"
                for o, sl in slugs.items():
                    if (o == k or f"-{sl}-" not in path or f"-ex-{sl}-" in path or f"-former-{sl}-" in path
                            or any(sl != s2 and sl in s2 and f"-{s2}-" in path for s2 in slugs.values())
                            or (f"named {u}"[:60], o) in ok):
                        continue
                    if not covered(bands[o], o, names[o], datetime.date.fromisoformat(t["d"]), fest):
                        named.setdefault((o, u), set()).add((t["d"], k))
    for (o, u), ds in named.items():
        days = sorted({d for d, _ in ds})
        if len(days) >= 3:
            missing.append(f"MISSING: {names[o]} (bands/{o}.html) shows none of {len(days)} dates from {days[0]} to {days[-1]} on "
                           f"{names[sorted(ds)[0][1]]}'s page whose source names it: {u}. Open {names[o]}'s own site and add them, or if "
                           f"it truly isn't on them, add it to show/tour_check_ok.json")
    # What the real-browser reader found on each band's own site (scripts/own_tours.py, daily). A date there that our page
    # lacks is a gap; one that truly isn't a show goes in show/tour_check_ok.json as {"story": "own <date>", "band": key}.
    gaps = []
    try:
        own = json.load(open(os.path.join(ROOT, "show/own_tours.json"), encoding="utf-8"))
        for k, r in own["bands"].items():
            if k not in pages:
                continue
            have = {t["d"] for t in bands[k].get("tour") or []}
            miss = [s for s in r.get("shows", []) if s["d"] >= today.isoformat() and s["d"] not in have and (f"own {s['d']}", k) not in ok]
            if miss:
                gaps.append((miss[0]["d"], f"OWN SITE GAP: {names[k]} (bands/{k}.html) lacks {len(miss)} date(s) its own site lists, first {miss[0]['d']}: "
                             + "; ".join((s["d"] + " " + (s["city"] or s["text"]))[:70] for s in miss[:6]) + f" | {r['url']}"))
        age = (today - datetime.date.fromisoformat(own["updated"])).days
    except (FileNotFoundError, ValueError, KeyError):
        age = 99
    for _, g in sorted(gaps):
        print(g)
    print(f"OWN SITE GAPS: {len(gaps)} band page(s) lack dates the band's own site lists; its reader last ran {age} day(s) ago")
    # The band's own site comes first (same day). Every check writes "tour_own": {"url", "date", "got": "dates" | "none" |
    # "unreadable"}. OWN SITE lists the pages whose last check did not open it, soonest show first: the band-pages task's queue.
    social = ("bandcamp.", "facebook.", "instagram.", "linktr.", "x.com", "twitter.")
    hasown = [k for k in pages if bands[k].get("official_ok") and not any(s in (bands[k].get("official") or "") for s in social)]
    def nxt(k):
        return min([t["d"] for t in bands[k].get("tour") or [] if t.get("d", "") >= today.isoformat()] or ["9999"])
    todo = sorted((k for k in hasown if (bands[k].get("tour_own") or {}).get("date", "") < (bands[k].get("tour_checked") or "0")), key=nxt)
    unread = sorted((k for k in hasown if (bands[k].get("tour_own") or {}).get("got") == "unreadable"), key=nxt)
    skipped = [k for k in todo if (bands[k].get("tour_checked") or "") >= "2027-01-03"]   # the rule started Jan 2, 2027
    print(f"OWN SITE SKIPPED: {len(skipped)} band pages were checked without opening the band's own site" + (": " + ", ".join(skipped[:25]) if skipped else ""))
    print(f"OWN SITE TO DO: {len(todo)} of {len(hasown)} still to be read at the band's own site, soonest show first: " + ", ".join(todo[:25]))
    print(f"OWN SITE UNREADABLE: {len(unread)} load their dates in a way we can't read; try the tour page in a browser, then the label: " + ", ".join(unread[:25]))
    stale = sorted(k for k in pages if bands[k].get("bio") and
                   (today - datetime.date.fromisoformat(bands[k].get("tour_checked") or "2000-01-01")).days > 14)
    for m in sorted(set(missing)):
        print(m)
    for m in sorted(set(cotour)):
        print(m)
    print(f"SHARED-TOUR GAPS: {len(set(cotour))} (CHECK lines; the band-pages task clears them, newest tour news first)")
    print(f"STALE: {len(stale)} of {len(pages)} band pages have tour dates last checked more than 14 days ago"
          + (": " + ", ".join(stale[:25]) + (" ..." if len(stale) > 25 else "") if stale else ""))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
