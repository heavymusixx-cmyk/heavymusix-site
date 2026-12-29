"""Daily visitor count from GoatCounter (owner, Dec 18, 2026).

Reads yesterday's numbers (Arizona time) with the read-only GOATCOUNTER_TOKEN
("Read statistics" only) and writes reports/visitors.json on the "reports" branch:
HeavyMusix visitors, AZMusix visitors (pages under /azmusix/) and the top pages.
The owner's own visits are left out by GoatCounter itself (his home IP is on the
ignore list and his browsers are switched off with #toggle-goatcounter).
"""
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

SITE = "https://heavymusix.goatcounter.com"
AZ = dt.timezone(dt.timedelta(hours=-7))  # Arizona: no daylight saving
OUT = os.environ.get("OUT", "visitors.json")


def api(path, **params):
    url = SITE + "/api/v0/" + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + os.environ["GOATCOUNTER_TOKEN"].strip(),
        "Content-Type": "application/json",
    })
    # Retry (Dec 27, 2026): GoatCounter once answered 404 "not found" for a moment and the
    # whole day's row was lost until a rerun 3 hours later. Try 4 times, a minute apart.
    import time
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as e:
            code = getattr(e, "code", None)
            body = e.read()[:300] if hasattr(e, "read") else str(e)
            print("GoatCounter", path, "answered", code, body, "try", attempt + 1)
            if attempt == 3 or code in (400, 401, 403):
                raise
            time.sleep(60)


def main():
    day = (dt.datetime.now(AZ) - dt.timedelta(days=1)).date()
    start = dt.datetime.combine(day, dt.time(0), AZ).astimezone(dt.timezone.utc)
    end = start + dt.timedelta(hours=24)
    rng = {"start": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": end.strftime("%Y-%m-%dT%H:%M:%SZ")}

    total = api("stats/total", **rng)
    page = api("stats/hits", limit=100, **rng)
    # The counter gives 100 rows at a time; the questionnaire can add 60 on a good day (Dec 26, 2026), so fetch the rest too.
    try:
        more, rows = page.get("more"), page.setdefault("hits", [])
        for _ in range(4):
            if not more:
                break
            nxt = api("stats/hits", limit=100, exclude_paths=",".join(str(h["path_id"]) for h in rows), **rng)
            new = [h for h in nxt.get("hits", []) if h["path_id"] not in {x["path_id"] for x in rows}]
            rows += new
            more = nxt.get("more") and new
    except Exception as e:  # noqa: BLE001
        print("more rows skipped:", e)
    hits = [h for h in page.get("hits", []) if not h.get("event")]

    az = [h for h in hits if str(h.get("path", "")).startswith("/azmusix")]
    hm = [h for h in hits if h not in az]
    count = lambda hs: sum(int(h.get("count", 0)) for h in hs)
    top = sorted(hm, key=lambda h: -int(h.get("count", 0)))[:5]

    row = {
        "date": day.isoformat(),
        "all_visitors": int(total.get("total", count(hits))),
        "heavymusix_visitors": count(hm),
        "azmusix_visitors": count(az),
        "top_pages": [{"path": h.get("path"), "title": h.get("title", ""), "visitors": int(h.get("count", 0))} for h in top],
        "note": "Owner's own visits excluded (home IP ignored, his browsers switched off).",
    }
    # Metal hub (owner, Dec 20, 2026): anonymous city requests and city picks guide which cities get added next.
    ev = [h for h in page.get("hits", []) if h.get("event")]
    for key, pre in (("city_requests", "city-request/"), ("city_picks", "my-city/")):
        row[key] = {str(h["path"]).lstrip("/")[len(pre):]: int(h.get("count", 0))
                    for h in ev if str(h.get("path", "")).lstrip("/").startswith(pre)}
    # Listening (Dec 20, 2026): anonymous radio.js events. listen-start = people who pressed play;
    # listen-30min/<n> = people who reached their n-th half hour. Hours / 24 = average listeners at any moment.
    evp = lambda h: str(h.get("path", "")).lstrip("/")
    row["listeners"] = sum(int(h.get("count", 0)) for h in ev if evp(h) == "listen-start")
    # Dec 24, 2026: listen-5min/<n> ticks (radio.js v101+) count short listens too; the larger of the two counts wins
    # so days before the 5-minute tick still read the same.
    h30 = 0.5 * sum(int(h.get("count", 0)) for h in ev if evp(h).startswith("listen-30min/"))
    h5 = sum(int(h.get("count", 0)) for h in ev if evp(h).startswith("listen-5min/")) / 12.0
    row["listening_hours"] = round(max(h30, h5), 1)
    row["avg_listeners_now"] = round(row["listening_hours"] / 24, 2)
    # Metal or rock (Dec 29, 2026, Heavy: "which playlist gets most listening time?"): radio.js v121+ says which side.
    for side in ("metal", "rock"):
        row[side + "_listeners"] = sum(int(h.get("count", 0)) for h in ev if evp(h) == "side-start/" + side)
        row[side + "_listening_hours"] = round(sum(int(h.get("count", 0)) for h in ev if evp(h).startswith("side-5min/" + side + "/")) / 12.0, 1)
    # Back office (owner, Dec 20, 2026): the steps from visitor to fan, counted with no cookies (radio.js).
    sumpre = lambda pre: sum(int(h.get("count", 0)) for h in ev if evp(h).startswith(pre))
    row["signup_clicks"] = sumpre("signup-click/")
    row["signup_clicks_by_page"] = {evp(h)[13:]: int(h.get("count", 0)) for h in ev if evp(h).startswith("signup-click/")}
    row["follow_opens"] = sumpre("follow-open")
    row["join_steps"] = {evp(h): int(h.get("count", 0)) for h in ev if evp(h).startswith(("join-start/", "join-sent/", "join-fallback/", "join-tap/", "join-invalid/"))}
    row["menu_opens"] = sumpre("menu-open")
    row["play_taps"] = {evp(h)[9:]: int(h.get("count", 0)) for h in ev if evp(h).startswith("play-tap/")}   # which play button gets used
    row["play_blocked"] = sumpre("play-blocked")   # Dec 26, 2026: pressed Play but the phone wanted a second tap
    row["follow_taps"] = {evp(h)[11:]: int(h.get("count", 0)) for h in ev if evp(h).startswith("follow-tap/")}
    row["song_shares"] = sumpre("share-song")
    row["promo_plays"] = {evp(h)[11:]: int(h.get("count", 0)) for h in ev if evp(h).startswith("promo-play/")}   # the videos for bands and fans
    row["survey"] = {evp(h)[4:]: int(h.get("count", 0)) for h in ev if evp(h).startswith("say/")}   # have-your-say.html, totals only
    row["shirt_want"] = sumpre("shirt-want")   # Dec 28, 2026: "I want a HeavyMusix shirt" taps on shop.html, demand before the Feb launch

    # Where visitors come from (Dec 21, 2026): Google, Instagram, YouTube, Facebook... and which countries.
    # Without this we can't tell which promotion works. One failing call never stops the rest.
    for key, ep in (("top_referrers", "stats/toprefs"), ("top_countries", "stats/locations")):
        try:
            st = api(ep, limit=10, **rng).get("stats") or []
            row[key] = [{"name": x.get("name") or "(direct or unknown)", "visitors": int(x.get("count", 0))} for x in st][:10]
        except Exception as e:  # noqa: BLE001
            print(ep, "skipped:", e)
    hist = []
    if os.path.exists(OUT):
        try:
            hist = json.load(open(OUT))
        except Exception:
            hist = []
    hist = [r for r in hist if r.get("date") != row["date"]] + [row]
    hist = sorted(hist, key=lambda r: r["date"])[-120:]
    json.dump(hist, open(OUT, "w"), indent=1)
    print(json.dumps(row, indent=1))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write(f"### Visitors {row['date']} (Arizona)\n\nHeavyMusix: **{row['heavymusix_visitors']}** · "
                    f"AZMusix: **{row['azmusix_visitors']}** · All: {row['all_visitors']}\n\n")
            for t in row["top_pages"]:
                f.write(f"- {t['path']}: {t['visitors']}\n")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError:
        sys.exit(1)
