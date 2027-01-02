#!/usr/bin/env python3
"""
HeavyMusix Radio: a big song opens the playlist, a DIFFERENT one every day (Heavy, Jan 1, 2027: "its been the same one for a
while. Put up the most played one or viral one going on in the Metal World", "It needs to change daily too as if anyone going
back can see the playlist is always new and fresh"). Since Dec 22, 2026 a famous song opened it, but the robot did nothing
whenever a famous song was already on top, so Megadeth stayed there for days.

How today's song is picked, first one that fits wins (nothing is ever added or removed, only moved):
  0. "next" with "heavy": true: a song Heavy named himself; it goes up right away, even on a day that already has a starter; with "until": "YYYY-MM-DD" it stays on top through that day
  1. "next" in top_song.json: a song that is blowing up right now, put there by the growth task (video id, already on the radio)
  2. what metal radio plays most right now (SiriusXM Liquid Metal, scout_feed.json, refreshed every morning), well-known bands only
  3. the all-time classics in OPENERS
Never the song on top now, never a song used in the last 14 days, never a band used in the last 3 days, only songs whose
lyrics check says ok, and the 30-song band rule holds. Every pick is written in rotator/top_song.json.

Runs after the daily reshuffle, and by itself from the "Top song" workflow: ONE YouTube change.

Usage:  python rotator/top_song.py            preview
        python rotator/top_song.py --apply    really move it
"""
import datetime, json, os, re, sys
import playlist_rotator as R
from add_songs import norm, first_band
from auto_hits import BIG_BANDS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(HERE, "top_song.json")
SONG_DAYS, BAND_DAYS = 14, 3
# Well-known names besides BIG_BANDS: a starter has to be a band people recognize.
BIG = {norm(b) for b in BIG_BANDS}
KNOWN = BIG | {norm(b) for b in ("Power Trip", "Kerry King", "Death Angel", "Hatebreed", "Clutch", "Suicide Silence",
         "Whitechapel", "Lorna Shore", "Jinjer", "Meshuggah", "Behemoth", "Carcass", "Obituary", "Dying Fetus", "The Black Dahlia Murder", "DevilDriver", "August Burns Red", "Parkway Drive", "Sabaton", "Spiritbox", "Architects", "Nile", "Municipal Waste", "Sodom", "Destruction")}

OPENERS = [  # video id, band and song (for people reading this)
    ("Z3LRHlUDClk", "Metallica - Master of Puppets"),
    ("sYXz3vZvtL8", "Iron Maiden - The Number of the Beast"),
    ("Gy3BOmvLf2w", "Slayer - Raining Blood"),
    ("4s1gBIVOTtk", "Judas Priest - Painkiller"),
    ("ADu6Va8y3QU", "Dio - Holy Diver"),
    ("WdoXZf-FZyA", "Megadeth - Symphony Of Destruction"),
    ("w6J8wVYEhfE", "Lamb Of God - Redneck"),
    ("B2lmOei7qfk", "Slipknot - Duality"),
    ("zgychWIo6UA", "Gojira - Stranded"),
    ("a_ITtP033RI", "Metallica - Battery"),
    ("wBzFgGn8g2Y", "Iron Maiden - 2 Minutes to Midnight"),
    ("hVJ4rYjUgX4", "Slayer - Seasons In The Abyss"),
    ("sI_PQZvz5js", "Exodus - The Toxic Waltz"),
    ("bexwj3gTiBg", "Dio - We Rock"),
    ("CHIWNDAwTqQ", "Metallica - Enter Sandman"),
    ("xpM59e6lyws", "Black Sabbath - Paranoid"),
    ("kOV2iTeGQik", "Pantera - Walk"),
    ("hQ_Z-10dXSE", "Ozzy Osbourne - Crazy Train"),
    ("wQchKv6OSQA", "Motorhead - Ace of Spades"),
    ("WeVLw9GJbWM", "Iron Maiden - The Trooper"),
    ("L8HhOMNrulE", "Megadeth - Tornado Of Souls"),
    ("-XlW-cyAdiw", "Slipknot - Psychosocial"),
    ("sM8Awen6umM", "Machine Head - Davidian"),
    ("KuMlv7hmrFg", "Sepultura - Roots Bloody Roots"),
    ("7ukEcQ_H774", "Lamb of God - Laid to Rest"),
    ("fnwZca8z9II", "Mastodon - Blood and Thunder"),
    ("tX1MHYIZ0As", "Trivium - In Waves"),
    ("sq7DG1NFXAw", "Jinjer - Pisces"),
    ("-ABqhtOH7TM", "Gojira - Silvera"),
    ("XphUURIAx5g", "Anthrax - Caught In A Mosh"),
    ("XkEb1vj6ssY", "Bullet For My Valentine - Tears Don't Fall"),
    ("_y1j-d6aaIM", "Amon Amarth - Twilight Of The Thunder God"),
]


def base(t):
    return norm(re.sub(r"[(\[].*?[)\]]", "", t))


def _json(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def candidates(log, feed, catalog):
    """[(video id, why)] best first."""
    ids = {(norm(first_band(x["n"])), base(x["t"])): x["v"] for x in catalog}
    out = [(x["v"], x.get("why", "blowing up now")) for x in log.get("next", []) if x.get("v") and not x.get("heavy")]
    for x in sorted(feed.get("liquid_metal", {}).get("songs", []), key=lambda x: (norm(first_band(x["band"])) not in BIG, -(x.get("plays") or 0))):   # the biggest names first
        b = norm(first_band(x["band"]))
        v = ids.get((b, base(x["song"])))
        if v and b in KNOWN:
            out.append((v, f"{x.get('plays')} plays on SiriusXM Liquid Metal"))
    return out + [(v, "all-time classic") for v, _ in OPENERS]


def choose(playable, today, log, cands, ok=None):
    """(song, why) for spot 1 today, or (None, reason). `ok` = video ids whose lyrics check passed (None = don't look)."""
    if not playable:
        return None, "the playlist is empty"
    used = log.get("used", [])
    if any(u["date"] == today.isoformat() for u in used):
        return None, "today's starter is already up"
    ago = lambda u: (today - datetime.date.fromisoformat(u["date"])).days
    songs = {u["v"] for u in used if ago(u) <= SONG_DAYS} | {playable[0].video_id}
    bands = {u.get("key") for u in used if ago(u) <= BAND_DAYS} | {playable[0].key}
    gaps, _ = R.band_gaps(playable, R.RULE)
    now_bad = R.rule_report(playable)["avoidable"]
    where = {}
    for i, s in enumerate(playable):
        where.setdefault(s.video_id, i)
    # If nothing fits, allow a band from two or three days ago; then, rather than show the same starter twice, a song with at least
    # 12 songs between it and its band's next one (the next reshuffle opens that gap back up to 30).
    for skip_bands, near in ((bands, 0), ({playable[0].key}, 0), ({playable[0].key}, 12)):
        for v, why in cands:
            i = where.get(v)
            if i is None or v in songs or playable[i].key in skip_bands or (ok is not None and v not in ok):
                continue
            order = [playable[i]] + playable[:i] + playable[i + 1:]
            if near:
                fits = R._ok_at(order, 0, {**gaps, playable[i].key: min(near, gaps.get(playable[i].key, near))})
            else:
                fits = R._ok_at(order, 0, gaps) and R.rule_report(order)["avoidable"] <= now_bad
            if fits:
                return playable[i], why
    return None, "no big song fits the band rule today"


def main():
    apply = "--apply" in sys.argv
    today = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=7)).date()   # Arizona's day
    log = _json(LOG, {"used": [], "next": []})
    pl = R.extract_id(open(R.LINK_FILE, encoding="utf-8-sig").readline())
    yt = R.youtube_client(True)
    if not R.owner_check(yt, pl)[2]:
        sys.exit("The signed-in channel does not own the playlist, so nothing was changed.")
    songs, raw = R.to_songs(R.fetch_items(yt, pl))
    playable = [s for s in songs if s.playable]
    print("On top now:", playable[0].artist, "-", playable[0].title)
    checked = _json(os.path.join(ROOT, "show", "lyrics_checked.json"), {}).get("songs", {})
    ok = {v for v, x in checked.items() if x.get("verdict") in ("ok", "heavy_keep")} or None
    named = next((x for x in log.get("next", []) if x.get("heavy") and x.get("until", "9999") >= today.isoformat() and (ok is None or x.get("v") in ok)), None)   # Heavy's own order (Jan 1, 2027: "get a song up there on the top")
    s, why = next(((p, named.get("why", "Heavy's pick")) for p in playable if named and p.video_id == named["v"]), (None, None))
    if s and playable[0].video_id == s.video_id:
        print("Already on top:", s.artist, "-", s.title)
        return
    if not s:
        s, why = choose(playable, today, log, candidates(log, _json(os.path.join(HERE, "scout_feed.json"), {}), _json(os.path.join(ROOT, "show", "catalog.json"), [])), ok)
    if not s:
        print("No change:", why)
        return
    print("Moving to the top:", s.artist, "-", s.title, f"({why})", "" if apply else "(preview)")
    made, stop = R.do_single_moves(yt, pl, raw, [(s, 0)], apply)
    if apply:
        if not made:
            sys.exit("The move did not go through: " + str(stop))
        log["used"] = ([{"date": today.isoformat(), "v": s.video_id, "key": s.key, "band": s.artist, "song": s.title, "why": why}] + log.get("used", []))[:60]
        log["next"] = [x for x in log.get("next", []) if x.get("v") != s.video_id or x.get("until", "") > today.isoformat()]   # "until": stays on top through that day
        json.dump(log, open(LOG, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        top = yt.playlistItems().list(part="snippet", playlistId=pl, maxResults=5).execute()["items"]
        print("Top 5 now:", *[t["snippet"]["title"] for t in top], sep="\n   ")
        if top[0]["id"] != s.id:
            print("::warning::YouTube has not shown the new top song yet.")


if __name__ == "__main__":
    main()
