#!/usr/bin/env python3
"""
HeavyMusix Radio: add the songs people stream most, automatically (Heavy, Dec 24, 2026: "Can you start automatically
adding the ones people are streaming most", after we found the radio had 4 Metallica songs and no Motorhead at all,
while new listeners come in from posts about famous bands).

Heavy, Dec 24, 2026 (latest): "Heavy Musix Picks, the HM radio is both. The goal is to be the Metal hub, I can have
my own picks of songs I like which, would be the radio shows." and "Right away", "Half and half". So these hits go
straight onto the 24/7 HeavyMusix Radio playlist; everything else on it is Heavy's Picks, and the Radio Show is built
from his Picks only (scripts/show.py skips "hit_added" songs). It only picks:
  1. SiriusXM Liquid Metal's most-heard songs of the week (rotator/scout_feed.json, filled Saturdays), and
  2. the most-played songs (YouTube Music's "top songs", ordered by plays) of the well-known bands in BIG_BANDS,
     the bands with the fewest songs on the radio first, at most one new song per band per day.
Never: a song or band Heavy removed (remove_queue.json), a song he already passed on in his review playlist
(add_queue.json history), anything already on the radio, Linkin Park (blocked by Heavy), classical/jazz. Real music only and No hate: BIG_BANDS are long-established bands of real
players; Heavy can ask to take any one off (the daily song check was stopped Dec 25, 2026).

Every song sent is logged in add_queue.json with status "hit_added", src "Auto: most streamed" and the date.
Each add costs 50 of YouTube's daily units: the count goes to auto_added_today.txt and the reshuffle budget drops by it.

Usage:  python rotator/auto_hits.py [--apply] [--max 15]   (15 a day since Dec 24, 2026: listeners asap)
"""
import argparse, datetime, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from add_songs import norm, first_band, roots_bands, _retry  # same matching rules as the review robot

QUEUE = os.path.join(HERE, "add_queue.json")
REMOVE = os.path.join(HERE, "remove_queue.json")
FEED = os.path.join(HERE, "scout_feed.json")
COUNT = os.path.join(HERE, "auto_added_today.txt")
SRC = "Auto: most streamed"
PER_BAND_TARGET = 18          # stop adding a band's hits once it has this many songs on the radio
NOT_ORIGINAL = __import__("re").compile(r"\b(live|remaster|remastered|anniversary|edition|demo|acoustic|remix|version)\b", __import__("re").I)
SKIP = {norm(b) for b in ("Linkin Park",   # blocked by Heavy, Nov 24, 2026
    # Classic rock, hard rock and hair bands never go on the radio (Heavy, Dec 26, 2026). All metal, extreme, hardcore
    # and some punk are fine. News posts may cover any of these.
    "AC/DC", "Guns N' Roses", "Alice Cooper", "Led Zeppelin", "Deep Purple", "KISS", "Van Halen", "Aerosmith", "Queen",
    "Thin Lizzy", "ZZ Top", "Scorpions", "Def Leppard", "Bon Jovi", "Whitesnake",
    "Mötley Crüe", "Poison", "Ratt", "Warrant", "Cinderella", "Winger", "Dokken", "Skid Row", "Quiet Riot", "Twisted Sister",
    "Great White", "Stryper", "Slaughter", "Firehouse", "Tesla",
    "Rage Against The Machine", "Faith No More",   # these two: Heavy, Dec 26, 2026, "Do it"
    # Robots never add these; any song Heavy picks himself stays (Heavy, Dec 26, 2026: "not good bands like ghost baby metal korn").
    "Korn", "Ghost", "BABYMETAL",
    # Heavy, Dec 26, 2026: "Just metal. Not hard rock", then picked these as out. Robots never add them; his own picks stay.
    "Five Finger Death Punch", "Disturbed", "Avenged Sevenfold", "Tool", "Rob Zombie", "White Zombie", "System Of A Down", "Rammstein", "Ministry")}
# Heavy, Dec 26, 2026 ("Add to my review"): these bands' top songs go to his private Big Hits review playlist, never straight
# onto the radio. He moves the keepers himself. At most REVIEW_MAX a day so the list stays easy to go through.
REVIEW_ONLY = {norm(b) for b in ("Slipknot", "Trivium", "Bullet For My Valentine", "Killswitch Engage", "Deftones",
                                 "Nightwish", "In Flames", "Children Of Bodom")}
REVIEW_MAX = 5
# Titles that may cross Heavy's line (Dec 27, 2026: no Satan worship or Antichrist; horror, stories and questions are fine).
# A title is never proof, so these are not refused: they go to his private review list instead of straight onto the radio.
HOLD = __import__("re").compile(r"satan|lucifer|anti-?christ|\b666\b|baphomet|blasphem|\bchrist\b|\bjesus\b|crucif|\bunholy\b|black mass|blasphem|godless|anti-?god|xenochrist|crosswhore|\bbaphomet\b", __import__("re").I)
# Bands Heavy said yes to by name: their N most-played songs go straight onto the radio, first, all at once
# (Heavy, Dec 26, 2026, on Trivium: "Add their best").
# Pain of Truth: Heavy, Dec 30, 2026, "No review for playlist just the normal rules checks" (he added "Stranded" himself).
HEAVY_OK = {"Trivium": 10, "Pain of Truth": 5}
with open(os.path.join(HERE, "not_here.json"), encoding="utf-8") as _fh:   # one block list for the radio and the site (Heavy, Dec 26, 2026)
    SKIP |= {norm(b) for b in json.load(_fh)["bands"]}

BIG_BANDS = [  # well-known metal bands fans come in for (Heavy, Dec 24, 2026: "Motorhead, Metallica, etc.")
    "Motörhead", "Metallica", "Black Sabbath", "Ozzy Osbourne", "Iron Maiden", "Judas Priest", "Slayer", "Megadeth",
    "Anthrax", "Dio", "Slipknot",
    "Lamb of God", "Gojira", "Mastodon", "Sepultura", "Machine Head",
    "Trivium", "Bullet For My Valentine", "Killswitch Engage", "Deftones",
    "Testament", "Exodus", "Kreator", "Arch Enemy", "In Flames", "Amon Amarth", "Opeth",
    "Fear Factory", "Children Of Bodom", "Nightwish", "Cannibal Corpse", "Death", "King Diamond",
    "Venom", "Overkill", "Accept", "Saxon", "Pantera", "Down",   # Pantera and Down: Heavy, Dec 24, 2026
]

HITS_FILE = os.path.join(HERE, "hits_playlist.txt")
HITS_TITLE = "PRIVATE: Heavy's Review (Big Hits)"
HITS_DESC = ("PRIVATE, only Heavy sees this. The most-streamed metal songs (big bands' top songs and SiriusXM Liquid Metal's "
             "most heard) that aren't on HeavyMusix Radio yet. Move the keepers into the 24/7 playlist by hand; delete the rest here. "
             "Each song is sent here only once.")


def hits_playlist(yt):
    """The private Big Hits review playlist: from hits_playlist.txt, else one with that title, else a new one."""
    if os.path.exists(HITS_FILE) and open(HITS_FILE).read().strip():
        return open(HITS_FILE).read().strip()
    token = None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token).execute()
        for p in r.get("items", []):
            if p["snippet"]["title"] == HITS_TITLE:
                open(HITS_FILE, "w").write(p["id"] + "\n")
                return p["id"]
        token = r.get("nextPageToken")
        if not token:
            break
    p = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": HITS_TITLE, "description": HITS_DESC},
                                                          "status": {"privacyStatus": "private"}}).execute()
    open(HITS_FILE, "w").write(p["id"] + "\n")
    print(f"   created private playlist \"{HITS_TITLE}\": https://www.youtube.com/playlist?list={p['id']}")
    return p["id"]


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def radio_songs():
    """(band, title, videoId) for every song on HeavyMusix Radio, from the site's catalog (no YouTube units)."""
    cat = load(os.path.join(HERE, "..", "show", "catalog.json"), [])
    cat = cat if isinstance(cat, list) else list(cat.values())
    return [(c.get("n", ""), c.get("t", ""), c.get("v", "")) for c in cat]


def candidates(ym, radio, today):
    """Liquid Metal's most-heard first, then the big bands' top songs, fewest-on-radio bands first."""
    per_band = {}
    for b, _, _ in radio:
        per_band[norm(b)] = per_band.get(norm(b), 0) + 1
    out = []
    for s in (load(FEED, {}).get("liquid_metal") or {}).get("songs", [])[:15]:
        out.append({"band": s["band"], "song": s["song"], "why": "Liquid Metal most heard"})
    order = list(HEAVY_OK) + sorted((b for b in BIG_BANDS if b not in HEAVY_OK), key=lambda b: per_band.get(norm(b), 0))
    for band in order:
        if per_band.get(norm(band), 0) >= PER_BAND_TARGET and band not in HEAVY_OK:
            continue
        try:
            arts = ym.search(band, filter="artists", limit=3)
            art = next((a for a in arts if norm(a.get("artist", "")) == norm(band)), None)
            if not art:
                continue
            sec = ym.get_artist(art["browseId"]).get("songs") or {}
            songs = sec.get("results", [])
            if sec.get("browseId"):   # the artist's full "top songs" list, most played first (the page shows only 5)
                try:
                    songs = ym.get_playlist(sec["browseId"], limit=25).get("tracks") or songs
                except Exception:
                    pass
        except Exception as e:
            print(f"   lookup problem for {band}: {str(e)[:120]}")
            continue
        # Only each band's 5 most-played songs, the originals (Heavy, Dec 26, 2026: "just the most streamed and metal radio plays").
        for s in songs[:HEAVY_OK.get(band, 5)]:
            if s.get("videoId") and not NOT_ORIGINAL.search(s.get("title", "")):
                out.append({"band": band, "song": s.get("title", ""), "videoId": s["videoId"], "why": "top songs"})
        time.sleep(0.5)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--max", type=int, default=15)
    a = ap.parse_args()
    open(COUNT, "w").write("0")
    today = datetime.date.today().isoformat()
    data = load(QUEUE, {"songs": []})
    rq = load(REMOVE, {"songs": [], "blocked_bands": []})
    radio = radio_songs()
    on_radio = {v for _, _, v in radio} | {norm(first_band(b)) + "|" + norm(t) for b, t, _ in radio}
    blocked_bands = {norm(x["band"]) for x in rq.get("blocked_bands", [])} | SKIP
    removed = {x.get("v") for x in rq.get("songs", [])} | {norm(first_band(x["band"])) + "|" + norm(x["song"]) for x in rq.get("songs", [])}
    passed = {norm(first_band(q["band"])) + "|" + norm(q["song"]) for q in data["songs"]}   # anything robots handled before
    passed |= {q.get("videoId") for q in data["songs"] if q.get("videoId")}
    for x in load(os.path.join(HERE, "top_fill.json"), {}).get("songs", []):   # added by fill_tops.py, maybe minutes ago
        if x.get("status") == "added":
            on_radio |= {x.get("videoId"), norm(first_band(x["band"])) + "|" + norm(x["song"])}
    roots = roots_bands()

    from ytmusicapi import YTMusic
    ym = YTMusic()
    import add_songs
    search = add_songs.ytmusic_search()
    yt = main_id = hits_id = None
    if a.apply:
        import playlist_rotator as R
        yt = R.youtube_client(scheduled=True)
        main_id = R.extract_id(open(R.LINK_FILE).read())
        hits_id = hits_playlist(yt)
        for q in data["songs"]:   # robot songs Heavy moved from the radio to his review (the radio copy comes off via remove_queue)
            if q.get("status") == "move_to_review" and q.get("videoId"):
                try:
                    _retry(lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
                        "playlistId": hits_id, "resourceId": {"kind": "youtube#video", "videoId": q["videoId"]}}}).execute())
                    q["status"] = "hit_review"
                    print(f"   moved to Heavy's review: {q['band']} - {q['song']}")
                except Exception as e:
                    print(f"   could not move {q['band']} - {q['song']} to review: {str(e)[:120]}")

    added, bands_today, lm, reviewed = 0, set(), 0, 0
    LM_MAX = 4   # Liquid Metal's new hits: at most 4 a day, so the big bands' classics fill in fast (Dec 24, 2026)
    for c in candidates(ym, radio, today):
        if added >= a.max:
            break
        b = norm(first_band(c["band"]))
        if c["why"].startswith("Liquid") and lm >= LM_MAX:
            continue
        key = b + "|" + norm(c["song"])
        ok = b in {norm(x) for x in HEAVY_OK}
        if b in blocked_bands or b in roots or (b in bands_today and not ok):
            continue
        if key in on_radio or key in removed or key in passed or (c.get("videoId") and c["videoId"] in (on_radio | removed | passed)):
            continue
        to_review = (b in REVIEW_ONLY and not ok) or bool(HOLD.search(c["song"]))
        if to_review and reviewed >= REVIEW_MAX:
            continue
        vid = c.get("videoId")
        if not vid:
            vid, _ = add_songs.find_video(search, c["band"], c["song"])
            if not vid or vid in on_radio or vid in removed or vid in passed:
                continue
        entry = {"band": c["band"], "song": c["song"], "src": SRC, "why": c["why"], "videoId": vid, "date": today}
        if not a.apply:
            print(f"   would add to the radio: {c['band']} - {c['song']} ({c['why']})")
        else:
            try:
                _retry(lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": hits_id if to_review else main_id, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute())
            except Exception as e:
                print(f"   could not add {c['band']} - {c['song']}: {str(e)[:160]}")
                if "quota" in str(e).lower():
                    break
                continue
            entry["status"] = "hit_review" if to_review else "hit_added"
            data["songs"].append(entry)
            print(f"   {'sent to Heavy' + chr(39) + 's review' if to_review else 'added to the radio'}: {c['band']} - {c['song']} ({c['why']})")
        if to_review:
            reviewed += 1
            bands_today.add(b)
            on_radio |= {key, vid}
            continue
        on_radio |= {key, vid}
        bands_today.add(b)
        lm += c["why"].startswith("Liquid")
        added += 1
    if a.apply:
        open(COUNT, "w").write(str(added))
        json.dump(data, open(QUEUE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"{'Added' if a.apply else 'Would add'} {added} song(s) today.")


if __name__ == "__main__":
    main()
