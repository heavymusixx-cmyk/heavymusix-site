"""
HeavyMusix show history (Heavy, Dec 29, 2026: "Yes" to a weekly saved copy of our own tour, festival and venue data).

Trends need history, and the site only keeps what is still ahead. This reads every day's saved version of our own
data files from git and builds one row per show: when we first listed it, when we last listed it, and what became of it.
Only data we gathered ourselves (shows, festivals, venues). No Spotify, SiriusXM, ticket sales or fee numbers.

Needs the full git history (git fetch --unshallow). Writes CSV files to the folder you name, never into the repo.
Usage: python scripts/data_archive.py /tmp/archive
"""
import csv, datetime as dt, json, os, re, subprocess, sys, unicodedata

os.environ.setdefault("TZ", "America/Phoenix")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JS = ("const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);"
      "vm.runInContext(fs.readFileSync(0,'utf8')+';this.__o=typeof %s===\"undefined\"?null:%s',c,{timeout:5000});"
      "process.stdout.write(JSON.stringify(c.__o))")


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, encoding="utf-8")


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*?\)|^the ", "", s))


_seen = {}


def load(rev, path):
    """The file as it was in that version (None if it wasn't there or couldn't be read). Same content is read once."""
    blob = git("rev-parse", f"{rev}:{path}").stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", blob):
        return None
    if blob not in _seen:
        text = git("cat-file", "blob", blob).stdout
        try:
            if path.endswith(".js"):
                var = {"shows.js": "SHOWS", "venues.js": "VENUES"}[path]
                r = subprocess.run(["node", "-e", JS % (var, var)], input=text, capture_output=True, text=True, encoding="utf-8")
                _seen[blob] = json.loads(r.stdout)
            else:
                _seen[blob] = json.loads(text)
        except (ValueError, KeyError) as e:
            print(f"could not read {path} at {rev[:8]}: {e}", file=sys.stderr)
            _seen[blob] = None
    return _seen[blob]


def rows_of(rev):
    """(kind, date, who, venue, city, age, sources) for every show in that version."""
    for s in load(rev, "shows.js") or []:
        city = s.get("city") or ""
        yield "Arizona list", s["date"], s.get("bands") or "", s.get("venue") or "", city + ("" if "," in city else ", AZ"), s.get("age"), s.get("src")
    for path, kind in (("show/world_shows.json", "City list"), ("show/rock_shows.json", "Rock tour")):
        for s in (load(rev, path) or {}).get("shows", []):
            if s.get("ok"):
                yield kind, s["d"], s["bands"], s.get("venue") or "", s.get("city") or "", s.get("age"), s.get("src")
    for b in (load(rev, "show/bands.json") or {}).values():
        for t in b.get("tour") or []:
            if t.get("d"):
                yield "Band tour", t["d"], b["name"], t.get("venue") or "", t.get("city") or "", t.get("age"), t.get("src")


def main(out):
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        sys.exit("This copy of the repo has no history. Run: git fetch --unshallow")
    os.makedirs(out, exist_ok=True)
    days = {}
    for line in git("log", "--first-parent", "--format=%H %cd", "--date=format-local:%Y-%m-%d").stdout.splitlines():
        h, d = line.split()
        days.setdefault(d, h)  # newest first, so this is each day's last version
    days = sorted(days.items())
    shows, fests, venues, counts = {}, {}, {}, []
    for day, rev in days:
        n = 0
        for kind, d, who, venue, city, age, src in rows_of(rev):
            # a listed show is the night at that venue (its bill can change); a tour date is the band on that night
            k = (kind, d, norm(who if kind in ("Band tour", "Rock tour") else venue), norm(city.split(",")[0]))
            if not shows.get(k) or shows[k]["last"] != day:
                n += 1
            r = shows.setdefault(k, {"first": day})
            if r.get("venue") and norm(r["venue"]) != norm(venue):
                r["old_venue"] = r["venue"]
            if r.get("who") and norm(r["who"]) != norm(who):
                r["old_bill"] = r["who"]
            r.update(kind=kind, date=d, who=who, venue=venue, city=city, last=day)
            r["age"] = age or r.get("age", "")
            r["src"] = " ".join(src if isinstance(src, list) else [src]) if src else r.get("src", "")
        for f in (load(rev, "show/festivals.json") or {}).get("festivals", []):
            k = f["name"] + "|" + (f.get("start") or "")[:4]
            bill = f.get("bill") or []
            r = fests.setdefault(k, {"first": day, "first_bill": len(bill)})
            r.update(name=f["name"], kind=f.get("kind", ""), start=f.get("start", ""), end=f.get("end", ""), place=f.get("place", ""),
                     bill=bill, last=day)
        az, world = load(rev, "venues.js") or {}, load(rev, "show/venues_world.json") or {}
        for name, v in [(k, v) for k, v in az.items()] + list(world.items()):
            if isinstance(v, dict) and v.get("address"):
                r = venues.setdefault(name, {"first": day})
                r.update(v, last=day)
        counts.append((day, n, len(fests), len(venues)))
    latest = days[-1][0]

    def fate(r):
        if r["date"] < latest and r["last"] >= (dt.date.fromisoformat(r["date"]) - dt.timedelta(3)).isoformat():
            return "Date passed"
        if r["last"] == latest:
            return "Upcoming"
        return "Taken off early"  # cancelled, moved, or we could not confirm it: the reason is not recorded

    def save(name, head, data):
        with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(head); w.writerows(data)
        print(name, len(data))

    order = sorted(shows.values(), key=lambda r: (r["date"], r["who"].lower(), r["kind"]))
    save("shows.csv", ["Show date", "Band or bill", "City", "Venue", "List", "First listed", "Last listed", "What became of it",
                       "Days listed ahead", "Age limit", "Earlier venue", "Earlier bill", "Sources"],
         [[r["date"], r["who"], r["city"], r["venue"], r["kind"], r["first"], r["last"], fate(r),
           (dt.date.fromisoformat(r["date"]) - dt.date.fromisoformat(r["first"])).days, r["age"], r.get("old_venue", ""), r.get("old_bill", ""), r["src"]] for r in order])
    save("festivals.csv", ["Festival", "Kind", "Starts", "Ends", "Place", "Bands on the bill", "Bands when first listed", "First listed", "Last listed", "Bill"],
         [[r["name"], r["kind"], r["start"], r["end"], r["place"], len(r["bill"]), r["first_bill"], r["first"], r["last"], ", ".join(map(str, r["bill"]))]
          for r in sorted(fests.values(), key=lambda r: (r["start"] or "9", r["name"]))])
    save("venues.csv", ["Venue", "Address", "Phone", "Younger fans", "Merch", "First listed", "Last listed"],
         [[n, v["address"], v.get("phone", ""), v.get("kids", ""), v.get("merch", ""), v["first"], v["last"]] for n, v in sorted(venues.items())])
    save("by_day.csv", ["Day", "Show rows saved that day", "Festivals so far", "Venues so far"], counts)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
