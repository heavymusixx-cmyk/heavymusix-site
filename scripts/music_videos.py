"""HeavyMusix music videos: finds the official music video for each radio song.

Owner, Dec 9, 2026: when a song has an official music video, heavymusix.com's radio plays the
video instead of the audio-only upload. Site only: the YouTube Music playlist never changes.

How it knows: YouTube Music pairs each song (audio upload) with its official video itself
(the Song/Video switch in the YouTube Music app). This asks YouTube Music for that pairing with
ytmusicapi (no sign-in and no YouTube quota, so the playlist reshuffle is never affected), keeps
only videos YouTube marks as official music videos (OMV), and checks each one may play on other
websites. Lyric videos, fan uploads and live clips are never used.

Writes show/videos.json: {song id: {"mv": video id or null, "c": "YYYY-MM-DD"}}.
radio.js reads it; a song with "mv" plays its video, and falls back to the audio if the video fails.
Checks up to --max songs a run: new songs first, then songs not checked for 30 days.
"""
import argparse, datetime as dt, json, os, sys, time, urllib.error, urllib.request

OUT = "show/videos.json"
RECHECK_DAYS = 30


def embeddable(v):
    """True if YouTube lets this video play inside other websites (same test as check_songs.py)."""
    url = "https://www.youtube.com/oembed?format=json&url=https%3A//www.youtube.com/watch%3Fv%3D" + v
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (HeavyMusix music videos; +https://heavymusix.com)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status == 200
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(10 * (attempt + 1)); continue
            return False
        except Exception:
            time.sleep(2)
    return None   # unknown: try again next run


def official_video(yt, v):
    """The official music video paired with song v, or None. Raises on a lookup failure."""
    wp = yt.get_watch_playlist(videoId=v, limit=1)
    tracks = (wp or {}).get("tracks") or []
    if not tracks:
        return None
    t = tracks[0]
    if t.get("videoId") and t.get("videoId") != v:
        return None   # YouTube Music answered about a different song: don't guess
    if t.get("videoType") == "MUSIC_VIDEO_TYPE_OMV":
        return None   # the playlist entry is already the official video
    cp = t.get("counterpart") or {}
    if cp.get("videoType") == "MUSIC_VIDEO_TYPE_OMV" and cp.get("videoId") and cp["videoId"] != v:
        return cp["videoId"]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=150)
    ap.add_argument("--debug", type=int, default=0, help="print what YouTube Music returns for this many songs, change nothing")
    a = ap.parse_args()
    from ytmusicapi import YTMusic
    yt = YTMusic()
    catalog = json.load(open("show/catalog.json", encoding="utf-8"))
    if a.debug:   # diagnosis only (Dec 10, 2026: first run found 0 videos for 150 songs)
        for s in catalog[: a.debug]:
            try:
                wp = yt.get_watch_playlist(videoId=s["v"], limit=1)
                t0 = ((wp or {}).get("tracks") or [{}])[0]
                print(s["v"], s.get("n"), "|", s.get("t"), "| first:", t0.get("videoId"), t0.get("videoType"),
                      "| counterpart:", (t0.get("counterpart") or {}).get("videoId"), (t0.get("counterpart") or {}).get("videoType"),
                      "| keys:", sorted(t0.keys()))
            except Exception as e:
                print(s["v"], "lookup failed:", e)
        return
    data = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    today = dt.date.today()
    ids = [s["v"] for s in catalog if s.get("v")]
    keep = set(ids)
    data = {k: x for k, x in data.items() if k in keep}   # songs taken off the playlist drop out

    def age(v):
        c = (data.get(v) or {}).get("c")
        return 10**6 if not c else (today - dt.date.fromisoformat(c)).days
    todo = sorted([v for v in ids if age(v) >= RECHECK_DAYS], key=age, reverse=True)[: a.max]

    found = fails = 0
    for v in todo:
        try:
            mv = official_video(yt, v)
        except Exception as e:
            fails += 1
            print(f"{v}: lookup failed ({e})")
            if fails >= 10 and found == 0:
                print("YouTube Music lookups keep failing; stopping without changes to the rest.")
                break
            continue
        if mv:
            ok = embeddable(mv)
            if ok is None:
                continue   # unknown, try next run
            if not ok:
                mv = None   # the video's owner blocks other websites: keep the audio
        data[v] = {"mv": mv, "c": today.isoformat()}
        if mv:
            found += 1
        time.sleep(0.5)

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(data.items())), f, ensure_ascii=False, indent=0)
        f.write("\n")
    total = sum(1 for x in data.values() if x.get("mv"))
    print(f"Checked {len(todo)} songs; {found} new official videos this run; {total} songs now play their video on the site.")
    if todo and fails == len(todo):
        sys.exit(1)


if __name__ == "__main__":
    main()
