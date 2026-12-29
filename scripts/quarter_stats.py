"""
Numbers for the quarterly touring trends report (Heavy, Dec 29, 2026: "let's build data for real good trends quarterly report").

Fair comparison is the whole point. We add bands to the site all the time, so counting everything would show "growth" that is
only us. This counts the same fixed group of bands every quarter: show/trend_panel.json, frozen Dec 29, 2026. Never add to or
take from that group; a band that breaks up stays in it (that is a trend too).
Only our own show data, read from scripts/data_archive.py. No Spotify, SiriusXM, ticket-sales or fee numbers.

Usage: python scripts/data_archive.py /tmp/archive && python scripts/quarter_stats.py /tmp/archive 2027Q1 > /tmp/2027Q1.json
"""
import collections as C, csv, datetime as dt, json, os, re, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from band_numbers import key, load

FIRST_FULL = dt.date(2027, 1, 1)  # before this we did not track every band in the group yet


def main(folder, q):
    y, n = int(q[:4]), int(q[-1])
    a = dt.date(y, 3 * n - 2, 1)
    b = (dt.date(y + (n == 4), 1 if n == 4 else 3 * n + 1, 1)) - dt.timedelta(1)
    group = {key(x) for x in load("show/trend_panel.json")["bands"]}
    rows = [r for r in csv.DictReader(open(os.path.join(folder, "shows.csv"), encoding="utf-8"))
            if r["List"] == "Band tour" and key(r["Band or bill"]) in group and a.isoformat() <= r["Show date"] <= b.isoformat()]
    kept = [r for r in rows if r["What became of it"] != "Taken off early"]
    nights, by = {}, C.defaultdict(set)
    for r in kept:  # a night with several of our bands on one bill counts once
        nights.setdefault((r["Show date"], key(r["City"].split(",")[0]), key(r["Venue"])[:10]), r)
        by[r["Band or bill"]].add(dt.date.fromisoformat(r["Show date"]))
    day = lambda r: dt.date.fromisoformat(r["Show date"])
    runs, off = C.Counter(), []
    for ds in by.values():
        ds, run, gap = sorted(ds), 1, 0
        for p, c in zip(ds, ds[1:]):
            d = (c - p).days
            if d == 1:
                run += 1
            else:
                runs[min(run, 7)] += 1; run = 1
                gap += d - 1 if d <= 5 else 0
        runs[min(run, 7)] += 1
        if len(ds) >= 10:
            off.append(gap / len(ds))
    ages = C.Counter(r["Age limit"] for r in nights.values() if r["Age limit"])
    notice = [int(r["Days listed ahead"]) for r in kept if r["First listed"] > "2026-12-29"]
    done = dt.date.today() > b
    out = {"quarter": q, "from": a.isoformat(), "to": b.isoformat(),
           "status": "finished" if done else "still filling: dates are being announced, do not compare yet",
           "fair_to_compare": done and a >= FIRST_FULL, "bands_in_group": len(group), "bands_playing": len(by),
           "nights": len(nights), "band_dates": len(kept),
           "nights_by_weekday": dict(C.Counter(day(r).strftime("%A") for r in nights.values()).most_common()),
           "nights_by_month": dict(sorted(C.Counter(r["Show date"][:7] for r in nights.values()).items())),
           "top_cities": C.Counter(r["City"] for r in nights.values()).most_common(25),
           "nights_in_a_row": dict(sorted(runs.items())),
           "days_off_per_show_bands_with_10_plus": round(statistics.median(off), 2) if off else None,
           "median_days_notice": statistics.median(notice) if len(notice) >= 30 else None,
           "taken_off_early": len(rows) - len(kept),
           "with_source_link": sum(1 for r in kept if r["Sources"]), "nights_with_age_limit": sum(ages.values()), "age_limits": dict(ages)}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3]) if len(sys.argv) == 3 else sys.exit(__doc__)
