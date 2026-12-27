"""
Biggest missing songs for bands ALREADY on HeavyMusix Radio (Heavy, Dec 26, 2026: "look at the az bands on playlist and
add songs that are missing which are the most streamed liked and played on radio including xm do same for all the bands
on current playlists but Az first then Bay Area and LA then everyone else"). His direct order for these bands; it never
adds a new band.

  --scan          (no YouTube units) finds each band's most-played songs on YouTube Music, plus any song of theirs in
                  SiriusXM Liquid Metal's most heard, and writes the missing ones to top_fill.json in his order.
  --add N [--apply]   adds the next N to the 24/7 playlist (50 units each) and marks them "added".

Each band ends up with its top 5 most-played songs (Arizona bands: top 10). Never a song Heavy removed, cleared or still
has in review, never a blocked band, never a live, demo or remix version. The band is matched through one of its own
songs on the radio, so another band with the same name can't slip in.
"""
import argparse, datetime, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from add_songs import norm, first_band, roots_bands, _retry
from auto_hits import SKIP, REVIEW_ONLY, HOLD

OUT, COUNT = os.path.join(HERE, "top_fill.json"), os.path.join(HERE, "top_fill_today.txt")
TOP, TOP_AZ = 5, 10
BAY = {"san francisco bay area", "san francisco", "oakland", "berkeley", "richmond", "concord"}
LA = {"los angeles", "huntington park", "glendale", "oxnard", "orange county", "huntington beach", "riverside"}
NOT = re.compile(r"\b(live|demo|remix|remixed|instrumental|acoustic|karaoke|commentary|interlude|intro|medley|re-?recorded|sped up|slowed|alternate|alternative version|edit|bonus track|credits)\b", re.I)


def load(*p, default=None):
    try:
        return json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
    except Exception:
        return default


def base(t):
    t = re.sub(r"\s*[\(\[][^)\]]*(feat|ft\.|remaster|version|edit|explicit|\d{4})[^)\]]*[\)\]]", "", t or "", flags=re.I)
    return norm(re.sub(r"\s+-\s+.*remaster.*$", "", t, flags=re.I))


def area(b):
    city, reg, usa = (b.get("city") or "").lower(), b.get("region") or "", b.get("country") == "USA"
    if usa and reg == "Arizona":
        return 0, "Arizona"
    if usa and reg == "California" and (city in BAY or b.get("name") == "Metallica"):   # formed in LA, Bay Area since 1983
        return 1, "Bay Area"
    if usa and reg == "California" and city in LA:
        return 2, "Los Angeles"
    return 3, "Everyone else"


def scan():
    from ytmusicapi import YTMusic
    ym = YTMusic()
    cat = load("..", "show", "catalog.json", default=[])
    cat = cat if isinstance(cat, list) else list(cat.values())
    bands = {norm(b["name"]): b for b in load("..", "show", "bands.json").values()}
    queue, rq = load("add_queue.json")["songs"], load("remove_queue.json", default={})
    old = {(norm(x["band"]), base(x["song"])): x for x in (load("top_fill.json", default={}) or {}).get("songs", [])}
    blocked = {norm(x["band"]) for x in rq.get("blocked_bands", [])} | SKIP | REVIEW_ONLY | roots_bands()   # REVIEW_ONLY: auto_hits sends those to Heavy's review
    no = {(norm(first_band(q["band"])), base(q["song"])) for q in queue if q.get("status") in ("sent", "cleared", "removed", "queued", "failed")}
    no |= {(norm(first_band(x["band"])), base(x["song"])) for x in rq.get("songs", []) if x.get("band")}
    no_v = {x.get("v") for x in rq.get("songs", [])}
    have, seeds = {}, {}
    for c in cat:
        k = norm(c["n"]); have.setdefault(k, set()).add(base(c["t"])); seeds.setdefault(k, []).append(c["v"])
    xm = {}
    for s in ((load("scout_feed.json", default={}) or {}).get("liquid_metal") or {}).get("songs", []):
        xm.setdefault(norm(first_band(s["band"])), []).append(s)
    out, trouble = [], []
    order = sorted((k for k in have if k in bands and k not in blocked), key=lambda k: (area(bands[k])[0], len(have[k]), k))
    for k in order:
        b, (rank, where) = bands[k], area(bands[k])
        art = None
        for v in seeds[k][:4]:
            try:
                tr = ym.get_watch_playlist(videoId=v, limit=1)["tracks"][0]
                art = next((a for a in tr.get("artists", []) if a.get("id") and norm(a["name"]) == k), None)
            except Exception:
                pass
            if art:
                break
        if not art:
            try:
                hit = [a for a in ym.search(b["name"], filter="artists", limit=5) if norm(a.get("artist", "")) == k]
                art = {"id": hit[0]["browseId"]} if len(hit) == 1 else None
            except Exception:
                pass
        if not art:
            trouble.append(b["name"]); continue
        try:
            page = ym.get_artist(art["id"]); sec = page.get("songs") or {}; songs = sec.get("results", [])
            if sec.get("browseId"):
                try:
                    songs = ym.get_playlist(sec["browseId"], limit=40).get("tracks") or songs
                except Exception:
                    pass
        except Exception:
            trouble.append(b["name"]); continue
        want, tops, seen = (TOP_AZ if rank == 0 else TOP), [], set()
        for s in songs:
            t = base(s.get("title"))
            if not s.get("videoId") or not t or t in seen or NOT.search(s.get("title", "")) or not any(norm(a.get("name", "")) == k for a in s.get("artists", [])) or any(norm(a.get("name", "")) in SKIP for a in s.get("artists", [])):   # no song featuring a band robots never add (Dec 26, 2026)
                continue
            seen.add(t); tops.append((s, "top song on YouTube Music", len(tops) + 1))
            if len(tops) >= want:
                break
        for x in xm.get(k, []):
            if base(x["song"]) not in seen:
                m = next((s for s in songs if base(s.get("title")) == base(x["song"])), None)
                if m:
                    tops.append((m, "SiriusXM Liquid Metal most heard", 0)); seen.add(base(x["song"]))
        for s, why, n in tops:
            t = base(s["title"])
            if t in have[k] or (k, t) in no or s["videoId"] in no_v:
                continue
            was = old.get((k, t), {})
            out.append({"band": b["name"], "song": s["title"], "videoId": s["videoId"], "area": where, "place": n, "why": why,
                        "plays": s.get("views") or "", "listeners": page.get("monthlyListeners") or "", "status": was.get("status", "waiting"), **({"added_on": was["added_on"]} if was.get("added_on") else {})})
        time.sleep(0.3)
    keep = {(norm(x["band"]), base(x["song"])) for x in out}
    out += [x for key, x in old.items() if x.get("status") == "added" and key not in keep]
    json.dump({"_about": "Biggest missing songs for bands already on the radio, in Heavy's order (Dec 26, 2026). Written by fill_tops.py --scan; added a few a day by the reshuffle.",
               "scanned": datetime.date.today().isoformat(), "not_matched": trouble, "songs": out}, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    from collections import Counter
    print("Missing songs by area:", dict(Counter(x["area"] for x in out if x["status"] == "waiting")), "| bands not matched:", trouble)


def add(n, apply):
    open(COUNT, "w").write("0")
    data = load("top_fill.json", default={}) or {}
    # Bands in social/band_of_week.json go first within their area, so their page has songs before their week starts.
    soon = {norm(w["band"]) for w in (load("..", "social", "band_of_week.json", default={}) or {}).get("weeks", [])}
    rank = {"Arizona": 0, "Bay Area": 1, "Los Angeles": 2}
    # "heavy_ok": Heavy said yes to this song by name, so it goes first and skips the review-first list (Dec 26, 2026).
    off = {norm(x["band"]) for x in (load("remove_queue.json", default={}) or {}).get("blocked_bands", [])}   # blocked since the last scan
    # HOLD: titles that may cross Heavy's line wait for his yes (Dec 27, 2026).
    todo = sorted((x for x in data.get("songs", []) if x.get("status") == "waiting" and norm(first_band(x["band"])) not in off
                   and (x.get("heavy_ok") or (norm(first_band(x["band"])) not in (SKIP | REVIEW_ONLY) and not HOLD.search(x["song"])))),
                  key=lambda x: (not x.get("heavy_ok"), rank.get(x["area"], 3), norm(x["band"]) not in soon))[:n]
    if not todo:
        print("No missing top songs waiting."); return
    if not apply:
        for x in todo:
            print(f"   would add: {x['band']} - {x['song']} ({x['area']})")
        return
    import playlist_rotator as R
    yt, main_id = R.youtube_client(scheduled=True), R.extract_id(open(R.LINK_FILE).read())
    have = {it.get("snippet", {}).get("resourceId", {}).get("videoId") for it in R.fetch_items(yt, main_id)}
    # Another robot may have added the same song today in another version (auto_hits, or Heavy himself).
    cat = load("..", "show", "catalog.json", default=[])
    names = {(norm(c["n"]), base(c["t"])) for c in (cat if isinstance(cat, list) else cat.values())}
    names |= {(norm(first_band(q["band"])), base(q["song"])) for q in load("add_queue.json")["songs"] if q.get("status") == "hit_added"}
    done = 0
    try:
        for x in todo:
            if x["videoId"] in have or (norm(x["band"]), base(x["song"])) in names:
                x["status"] = "added"; continue
            try:
                _retry(lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": main_id,
                    "resourceId": {"kind": "youtube#video", "videoId": x["videoId"]}}}).execute())
            except Exception as e:
                print(f"   could not add {x['band']} - {x['song']}: {str(e)[:160]}")
                if "quota" in str(e).lower():
                    break
                x["status"] = "failed"; continue
            x["status"], x["added_on"] = "added", datetime.date.today().isoformat()
            have.add(x["videoId"]); done += 1
            print(f"   added to the radio: {x['band']} - {x['song']} ({x['area']})")
    finally:
        open(COUNT, "w").write(str(done))
        json.dump(data, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"Added {done} top songs. Still waiting: {sum(x.get('status') == 'waiting' for x in data['songs'])}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", action="store_true"); ap.add_argument("--add", type=int, default=0); ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if a.scan:
        scan()
    if a.add:
        add(a.add, a.apply)
