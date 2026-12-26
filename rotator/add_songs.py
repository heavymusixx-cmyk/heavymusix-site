"""
Sends new songs from add_queue.json to the private "HeavyMusix New Songs" review playlist, a few a day.
Owner's rule (Nov 24, 2026): the robot never adds songs to HeavyMusix Radio itself. Heavy listens to the
review playlist and adds or deletes songs himself. A song is sent only once, ever: if he deletes it from the
review playlist, it is never sent again (add_queue.json keeps the history). There is no "never" list here.

Why a few a day: YouTube gives the playlist robot about 10,000 "units" a day. The morning
reshuffle uses about 9,000 (each moved song costs 50). Adding a song also costs 50, so this
adds up to --max songs (default 20 = 1,000 units) and writes how many it added to
added_today.txt; the workflow then gives the reshuffle that much less budget.

Finding the right video: YouTube Music search (ytmusicapi, which costs no YouTube units).
A result is used only if its title and artist both match the queued song; otherwise the
song is marked not_found for a person to add by hand. Nothing is ever removed.

Usage:  python add_songs.py --apply [--max 20]     (without --apply it only shows what it would do)
"""
import argparse, datetime, json, os, re, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
REVIEW_FILE = os.path.join(HERE, "review_playlist.txt")
REVIEW_TITLE = "PRIVATE: Heavy's Review (New Songs)"   # was "HeavyMusix New Songs"; renamed Dec 23, 2026 (scripts/yt_setup.py)
REVIEW_DESC = ("PRIVATE, only Heavy sees this. New songs for Heavy to check, 3 a day. Add the keepers to the 24/7 "
               "playlist (HeavyMusix Radio: Best Metal Songs, 24/7 Metal Playlist) by hand; delete the rest here. Each song is sent here only once.")
SENT = ("sent", "added", "already_there", "pull_back", "hits_sent", "hit_added")   # statuses that mean this song was already handled once
QUEUE = os.path.join(HERE, "add_queue.json")
COUNT = os.path.join(HERE, "added_today.txt")
sys.path.insert(0, HERE)


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\((?:[^)]*(?:remaster|live|official|video|audio|lyric|version|edit|explicit|feat|ft\.)[^)]*)\)|\[[^\]]*\]", "", s)
    s = re.sub(r"\b(feat|ft)\.?\s.*$", "", s)
    return re.sub(r"[^a-z0-9]", "", s.replace("&", "and"))


def first_band(band):
    return re.split(r",| vs\.? | & | and ", band, maxsplit=1)[0].strip()


def good_match(want_band, want_song, title, artists):
    """True when the result's title is the song and one of its artists is the (first) band."""
    t, s = norm(title), norm(want_song)
    if not s or not (t == s or (t.startswith(s) and len(t) - len(s) <= 6)):
        return False
    b = norm(first_band(want_band))
    return any(b and (b == norm(a) or b in norm(a) or norm(a) in b) for a in artists if norm(a))


def find_video(search, band, song):
    """search(query) -> list of {videoId, title, artists:[names]}.
    Returns (videoId or None, whether the search returned anything at all)."""
    got_any = False
    for q in (f"{band} {song}", f"{first_band(band)} {song}"):
        res = search(q)
        got_any = got_any or bool(res)
        for r in res[:8]:
            if r.get("videoId") and good_match(band, song, r.get("title", ""), r.get("artists", [])):
                return r["videoId"], True
    return None, got_any


def ytmusic_search():
    from ytmusicapi import YTMusic
    ym = YTMusic()
    def search(q):
        out = []
        for flt in ("songs", "videos"):
            try:
                for r in ym.search(q, filter=flt, limit=8):
                    out.append({"videoId": r.get("videoId"), "title": r.get("title", ""),
                                "artists": [a.get("name", "") for a in (r.get("artists") or [])]})
            except Exception as e:
                print(f"   search problem ({flt}): {e}")
            time.sleep(0.5)
        return out
    return search


def roots_bands():
    """Normalized names of classical/jazz acts (scripts/bandinfo.py genre), kept off the main playlist."""
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("bandinfo", os.path.join(HERE, "..", "scripts", "bandinfo.py"))
        info = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(info)
        return {norm(n) for n, v in info.B.items() if len(v) > 3 and v[3] in ("Classical", "Jazz")}
    except Exception:
        return set()


def review_id(yt, apply):
    """The private review playlist: from review_playlist.txt, else one with that title, else a new one."""
    if os.path.exists(REVIEW_FILE):
        pid = open(REVIEW_FILE, encoding="utf-8").read().strip()
        if pid:
            return pid
    token = None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=token).execute()
        for p in r.get("items", []):
            if p["snippet"]["title"] == REVIEW_TITLE:
                open(REVIEW_FILE, "w", encoding="utf-8").write(p["id"] + "\n")
                return p["id"]
        token = r.get("nextPageToken")
        if not token:
            break
    if not apply:
        print(f"   would create the private playlist \"{REVIEW_TITLE}\"")
        return None
    p = yt.playlists().insert(part="snippet,status", body={
        "snippet": {"title": REVIEW_TITLE, "description": REVIEW_DESC},
        "status": {"privacyStatus": "private"}}).execute()
    open(REVIEW_FILE, "w", encoding="utf-8").write(p["id"] + "\n")
    print(f"   created private playlist \"{REVIEW_TITLE}\": https://www.youtube.com/playlist?list={p['id']}")
    return p["id"]


def top_up(songs, low=6, fill=9):
    """Never let Heavy's review list run dry (Dec 26, 2026: it was empty Dec 23-26 and nobody noticed). When fewer than
    `low` songs wait, add songs from the scout's own feed (SiriusXM Liquid Metal's most heard) up to `fill`, then other songs by bands on the radio: only bands we
    already checked (on the radio, or picked by the scout before), one song per band, never one sent before, removed or blocked."""
    waiting = [q for q in songs if q.get("status") in ("queued", "failed")]
    if len(waiting) >= low:
        return 0
    try:
        from auto_hits import SKIP
        here = lambda *p: json.load(open(os.path.join(HERE, *p), encoding="utf-8"))
        feed, bands, rq = here("scout_feed.json"), here("..", "show", "bands.json"), here("remove_queue.json")
    except Exception as e:
        print("   top-up skipped:", str(e)[:160])
        return 0
    blocked = {norm(x["band"]) for x in rq.get("blocked_bands", [])} | SKIP
    blocked |= {norm(first_band(q["band"])) for q in songs if q.get("status") == "removed"}
    known = {norm(b.get("name", "")) for b in bands.values()} | {norm(first_band(q["band"])) for q in songs if q.get("status") in SENT}
    seen = {(norm(first_band(q["band"])), norm(q["song"])) for q in songs}
    radio, busy, n = set(feed.get("radio_keys", [])), {norm(first_band(q["band"])) for q in waiting}, 0
    for s in feed.get("liquid_metal", {}).get("songs", []):
        b, t = norm(first_band(s["band"])), norm(s["song"])
        if len(waiting) + n >= fill:
            break
        if not b or " vs " in s["band"].lower() or b in blocked or b in busy or b not in known or (b, t) in seen or b + "|" + t in radio:
            continue
        songs.append({"band": s["band"], "song": s["song"], "src": "SiriusXM Liquid Metal", "why": "top-up: the list was running low", "status": "queued"})
        busy.add(b); n += 1
        print(f"   added to the waiting list: {s['band']} - {s['song']}")
    if len(waiting) + n >= fill:
        return n
    # Still short: another song by a band Heavy already kept but plays little (1 or 2 songs on the radio).
    try:
        from collections import Counter
        from ytmusicapi import YTMusic
        from auto_hits import BIG_BANDS
        ym, big = YTMusic(), {norm(b) for b in BIG_BANDS}
        plays, roots = Counter(k.split("|")[0] for k in radio if "|" in k), roots_bands()
        small = [b["name"] for b in bands.values() if 1 <= plays[norm(b["name"])] <= 2 and norm(b["name"]) not in blocked | big | busy | roots]
        import random
        random.Random(datetime.date.today().isoformat()).shuffle(small)
        for name in small[:30]:
            if len(waiting) + n >= fill:
                break
            b = norm(name)
            for r in ym.search(name, filter="songs", limit=10):
                t = norm(r.get("title", ""))
                if (r.get("artists") and norm(r["artists"][0]["name"]) == b and t and (b, t) not in seen and b + "|" + t not in radio
                        and not re.search(r"live|remix|demo|instrumental|karaoke|remaster", r["title"], re.I)):
                    songs.append({"band": name, "song": r["title"], "src": "Another song by a band you kept", "why": "top-up: the list was running low", "status": "queued"})
                    n += 1
                    print(f"   added to the waiting list: {name} - {r['title']}")
                    break
            time.sleep(0.5)
    except Exception as e:
        print("   second top-up stopped:", str(e)[:160])
    return n


def run(yt, playlist_id, search, queue, max_add, apply, fetch_items, main_id=None):
    """Sends up to max_add queued songs to the review playlist (playlist_id). Returns how many were sent.
    Never sends a song twice: skips anything sent before (even if Heavy deleted it since), anything
    already in HeavyMusix Radio (main_id) and anything already in the review playlist."""
    have_vids = set()
    for pid in (playlist_id, main_id):
        if pid:
            for it in fetch_items(yt, pid):
                have_vids.add(it.get("snippet", {}).get("resourceId", {}).get("videoId"))
    done_vids = {q.get("videoId") for q in queue if q.get("status") in SENT and q.get("videoId")}
    done_songs = {(norm(first_band(q["band"])), norm(q["song"])) for q in queue if q.get("status") in SENT}
    added, blank = 0, 0
    roots = roots_bands()
    for q in queue:
        if added >= max_add:
            break
        if q.get("status") not in ("queued", "failed"):
            continue
        key = (norm(first_band(q["band"])), norm(q["song"]))
        if key in done_songs:   # sent once already (maybe deleted by Heavy since): never again
            q["status"] = "duplicate"
            continue
        if norm(first_band(q["band"])) in roots:   # classical/jazz never go in the main playlist
            q["status"] = "held_roots"
            print(f"   held for the Roots playlist (not added): {q['band']} - {q['song']}")
            continue
        vid, got_any = find_video(search, q["band"], q["song"])
        if not got_any:
            blank += 1
            if blank >= 3:
                print("   YouTube Music search is returning nothing; leaving the rest queued for tomorrow.")
                break
            continue
        blank = 0
        if not vid:
            q["status"] = "not_found"
            print(f"   not found (add by hand if you want it): {q['band']} - {q['song']}")
            continue
        if vid in have_vids or vid in done_vids:
            q["status"], q["videoId"] = "already_there", vid
            done_songs.add(key)
            continue
        if not apply:
            print(f"   would send for review: {q['band']} - {q['song']} ({vid})")
            done_songs.add(key)
            added += 1
            continue
        try:
            _retry(lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": playlist_id, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute())
            q["status"], q["videoId"], q["sent_on"] = "sent", vid, datetime.date.today().isoformat()
            have_vids.add(vid); done_vids.add(vid); done_songs.add(key)
            added += 1
            print(f"   sent for review: {q['band']} - {q['song']}")
        except Exception as e:
            msg = str(e)
            q["status"] = "failed"
            print(f"   could not add {q['band']} - {q['song']}: {msg[:160]}")
            if "quota" in msg.lower():
                print("   YouTube's daily limit reached; the rest wait for tomorrow.")
                break
    return added



def _retry(call):
    """YouTube sometimes answers 409 "operation aborted" or 5xx; wait and try again."""
    for attempt in range(4):
        try:
            return call()
        except Exception as e:
            m = str(e)
            busy = any(w in m for w in ("SERVICE_UNAVAILABLE", "aborted", "backendError",
                                        "HttpError 409", "HttpError 500", "HttpError 503"))
            if not busy or attempt == 3:
                raise
            wait = 3 * (attempt + 1)
            print(f"   YouTube was busy, waiting {wait} seconds and trying again...")
            time.sleep(wait)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--max", type=int, default=3)
    a = ap.parse_args()
    data = json.load(open(QUEUE, encoding="utf-8"))
    top_up(data["songs"])
    left = [q for q in data["songs"] if q.get("status") in ("queued", "failed")]
    open(COUNT, "w").write("0")
    if not left:
        print("Nothing waiting to be added.")
        return
    import playlist_rotator as R
    yt = R.youtube_client(scheduled=True)
    main_id = R.extract_id(open(R.LINK_FILE).read())
    pid = review_id(yt, a.apply)
    if not pid:
        print("No review playlist yet (dry run); nothing sent.")
        return
    n = run(yt, pid, ytmusic_search(), data["songs"], a.max, a.apply, R.fetch_items, main_id)
    open(COUNT, "w").write(str(n if a.apply else 0))
    json.dump(data, open(QUEUE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    s = {}
    for q in data["songs"]:
        s[q["status"]] = s.get(q["status"], 0) + 1
    print(f"Sent for review today: {n}. Queue now: " + ", ".join(f"{v} {k}" for k, v in sorted(s.items())))


if __name__ == "__main__":
    main()
