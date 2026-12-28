"""
Weekly helper for the Saturday song scout (owner, Dec 5, 2026: "whatever fixes to be made").
The scout runs in a cloud sandbox that cannot read some sources (xmplaylist blocks it, Metal Injection's
article pages fail there, and it cannot install ytmusicapi). GitHub's computers can, so this script runs
there an hour before the scout and writes rotator/scout_feed.json:

  liquid_metal     - SiriusXM Liquid Metal's most-played songs of the last 7 days (xmplaylist.com)
  metal_injection  - Metal Injection posts from the last 8 days (its RSS feed): title, link, date
  radio_keys       - every song on HeavyMusix Radio as "band|title" (normalized), for the no-duplicates check
  keepers          - per "src" in add_queue.json: songs sent to review vs. songs now on HeavyMusix Radio

The scout only READS this file; it still picks the songs itself. Each part fails on its own: an error is
written into the file ("error") and the rest still runs. Nothing here touches any playlist.

Usage: python rotator/scout_feed.py
"""
import datetime as dt, email.utils, json, os, sys, urllib.request, xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from add_songs import norm, first_band  # same matching rules as the review robot

OUT = os.path.join(HERE, "scout_feed.json")
QUEUE = os.path.join(HERE, "add_queue.json")
RADIO_ID = "PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M"
UA = {"User-Agent": "Mozilla/5.0 (HeavyMusix song scout; +https://heavymusix.com)"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read()


def tracks_in(obj, out):
    """Find {title, artists} track objects anywhere in xmplaylist's JSON (its shape has changed before)."""
    if isinstance(obj, dict):
        t = obj.get("track") if isinstance(obj.get("track"), dict) else obj
        if isinstance(t.get("title"), str) and isinstance(t.get("artists"), list):
            arts = [a if isinstance(a, str) else (a or {}).get("name", "") for a in t["artists"]]
            plays = obj.get("plays") or obj.get("count") or obj.get("playCount")
            out.append({"band": ", ".join(a for a in arts if a), "song": t["title"], "plays": plays})
            return
        for v in obj.values():
            tracks_in(v, out)
    elif isinstance(obj, list):
        for v in obj:
            tracks_in(v, out)


def liquid_metal(station="liquidmetal"):
    errs = []
    for url in (f"https://xmplaylist.com/api/station/{station}/most-heard?subDays=7",
                f"https://xmplaylist.com/api/station/{station}/most-heard"):
        try:
            found = []
            tracks_in(json.loads(get(url)), found)
            if found:
                return {"source": url, "songs": found[:50]}
            errs.append(f"{url}: no songs in the answer")
        except Exception as e:
            errs.append(f"{url}: {e}")
    return {"error": "; ".join(errs)}


def metal_injection():
    try:
        root = ET.fromstring(get("https://metalinjection.net/feed"))
        cut = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=8)
        posts = []
        for it in root.iter("item"):
            when = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
            if when < cut:
                continue
            posts.append({"date": when.date().isoformat(), "title": (it.findtext("title") or "").strip(),
                          "link": (it.findtext("link") or "").strip(),
                          "tags": [c.text for c in it.findall("category") if c.text][:8]})
        return {"source": "https://metalinjection.net/feed", "posts": posts}
    except Exception as e:
        return {"error": f"metalinjection.net/feed: {e}"}


def radio_and_keepers():
    try:
        from ytmusicapi import YTMusic
        items = YTMusic().get_playlist(RADIO_ID, limit=None).get("tracks", [])
    except Exception as e:
        return {"error": f"HeavyMusix Radio lookup: {e}"}, None
    ids, keys = set(), set()
    for t in items:
        arts = [a.get("name", "") for a in (t.get("artists") or [])]
        if t.get("videoId"):
            ids.add(t["videoId"])
        for a in arts[:1] or [""]:
            keys.add(norm(a) + "|" + norm(t.get("title", "")))
    songs = json.load(open(QUEUE, encoding="utf-8"))["songs"]
    keep = {}
    for s in songs:
        if s.get("status") != "sent" or not s.get("src"):
            continue
        k = keep.setdefault(s["src"], {"sent": 0, "kept": 0})
        k["sent"] += 1
        if s.get("videoId") in ids or norm(first_band(s["band"])) + "|" + norm(s["song"]) in keys:
            k["kept"] += 1
    return {"songs_on_radio": len(items), "by_source": keep}, sorted(keys)


def main():
    keepers, keys = radio_and_keepers()
    feed = {"_about": "Written by rotator/scout_feed.py on GitHub every Saturday before the song scout. Read-only input for the scout.",
            "made": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "liquid_metal": liquid_metal(), "metal_injection": metal_injection(), "keepers": keepers,
            # Hard rock corner only (Heavy, Dec 28, 2026: "Look everywhere what people listen too"): SiriusXM's hard rock,
            # glam, grunge and current hard rock (Octane) channels. Never used for HeavyMusix Radio (metal only); read by the rock playlist work.
            "rock_xm": {st: liquid_metal(st) for st in ("ozzysboneyard", "hairnation", "lithium", "octane")}}
    if keys is None and os.path.exists(OUT):  # keep last week's list rather than losing it
        feed["radio_keys"] = json.load(open(OUT, encoding="utf-8")).get("radio_keys", [])
    else:
        feed["radio_keys"] = keys or []
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(feed, f, indent=1, ensure_ascii=False)
    for part in ("liquid_metal", "metal_injection", "keepers"):
        print(part, "ERROR: " + feed[part]["error"] if "error" in feed[part] else "ok")


if __name__ == "__main__":
    main()
