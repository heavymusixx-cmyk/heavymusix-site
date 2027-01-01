"""
HeavyMusix Rock: the 24/7 hard rock playlist on the HeavyMusix Rock YouTube channel (Heavy, Dec 28, 2026:
"Can you just update the playlist for hard rock and shuffle daily?", then "Yes" to starting the rock channel now).

What it does, once a day (workflow rock-playlist.yml):
  1. Reads social/rock_playlist_draft.json. Nothing happens until Heavy's picks are in ("picks_done": true).
     Songs that go on: "ranked" entries (and "your_call" entries marked "in": true) whose lyrics "verdict" is "ok"
     (the one rule: Satan, anti-Christ, racism, hate or harm) and that Heavy did not cut ("cut": true).
  2. Finds each song's video with YouTube Music search (costs no YouTube units) and remembers it ("videoId").
  3. Signs in as the HeavyMusix Rock channel (YT_ROCK_TOKEN secret, its own Google project, so the metal robots
     never lose any of their daily YouTube allowance) and refuses to touch any other channel.
  4. Builds the playlist "HeavyMusix Rock: 24/7 Hard Rock Playlist" in the strategic order (big hits first, a big
     hit at least every third song, the same band never closer than 8 songs, also across the loop), adding up to
     --max-adds songs a day until all are in.
  5. Daily shuffle once it is full: --shuffle trades a day, a song near the top changing places with one of the same pace
     further down, while the first 5 stay big hits and no band comes within 8 songs of itself.
  6. New songs: SiriusXM's rock channels feed the waiting list; the lyrics check clears them; next morning they go on.
     Songs Heavy adds by hand on YouTube stay on and join the shuffle; the robot only removes songs it added itself.
Never touches HeavyMusix Radio or any metal playlist. Log: social/rock_playlist_log.json.
"""
import argparse, datetime as dt, json, os, random, re, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DRAFT = os.path.join(ROOT, "social", "rock_playlist_draft.json")
SITE_LIST = os.path.join(ROOT, "show", "rock_playlist.json")
LOG = os.path.join(ROOT, "social", "rock_playlist_log.json")
TOKEN = os.path.join(HERE, "rock_token.json")
NAME = "HeavyMusix Rock: 24/7 Hard Rock Playlist"
DESC = ("Hard rock and classic rock with the volume up: arena anthems, glam, grunge and the riffs everybody knows. "
        "Free, 24/7, no soft stuff. Built from what rock fans play most on radio and streaming, and shuffled every day "
        "so it keeps moving. Where the Rockers live.\u2122\n\n"
        "Want it heavier? Free 24/7 metal radio, news and shows: heavymusix.com and @HeavyMusix")
SCOPES = ["https://www.googleapis.com/auth/youtube"]
GAP = 8


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s.replace("&", "and"))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return default


def metal_radio_bands():
    """Bands on HeavyMusix Radio. Heavy, Dec 28, 2026: "Metal is metal and rock is rock": the playlists stay
    separate, crossover bands included (they share news and shows only), so none of these go in the rock playlist."""
    cat = load(os.path.join(ROOT, "show", "catalog.json"), [])
    return {str(s.get("n", "")).strip().lower() for s in cat if s.get("n")}


def feed_new(d, today):
    """New songs from SiriusXM's rock channels (scout_feed.json rock_xm) join the waiting list. They go on the playlist
    only after the lyrics check gives them "verdict": "ok" AND "fit": true (hard rock or a power ballad by a hard rock band, not metal). Returns how many."""
    feed = load(os.path.join(HERE, "scout_feed.json"), {}).get("rock_xm", {})
    metal = {norm(b) for b in metal_radio_bands()}
    blocked = {norm(b) for b in load(os.path.join(HERE, "not_here.json"), {}).get("bands", [])}
    blocked |= {norm(b) for b in ("Korn", "Ghost", "BABYMETAL", "Linkin Park")}
    key = lambda b, s: (norm(b), norm(re.sub(r"\(.*?\)", "", s)))
    known = {key(e["band"], e["song"]) for k in ("ranked", "your_call") for e in d.get(k, [])}
    n = 0
    for station, v in feed.items():
        for s in (v or {}).get("songs", []) if isinstance(v, dict) else []:
            b, name = s.get("band", ""), s.get("song", "")
            if not b or not name or key(b, name) in known or norm(b) in metal | blocked:
                continue
            known.add(key(b, name))
            d.setdefault("ranked", []).append({"band": b, "song": name, "score": 0.45, "siriusxm_plays_week": s.get("plays"),
                                               "station": station, "found": today, "lyrics_checked": False, "fit": None})
            n += 1
    return n


def moods_of(band, song, tempo=None):
    """Mood mixes this song belongs to (social/rock_moods.json), for the buttons on heavymusix.com/rock."""
    out = []
    for m in load(os.path.join(ROOT, "social", "rock_moods.json"), {}).get("moods", []):
        slow = tempo == "ballad"
        if (m.get("tempo") and m["tempo"] == tempo) or norm(song) in {norm(x) for x in m.get("songs", [])} \
                or (not slow or m["id"] == "glam") and norm(band) in {norm(x) for x in m.get("bands", [])}:
            out.append(m["id"])
    return out


def picks(d):
    metal = metal_radio_bands()
    out, per_band = [], {}
    for e in d.get("ranked", []) + [x for x in d.get("your_call", []) if x.get("in")]:
        if "fit" in e and e["fit"] is not True:
            continue
        # "heavy_ok": Heavy asked by name for this one song in the rock playlist (e.g. Judas Priest "Breaking the Law",
        # Jan 1, 2027), so a metal-radio band's song may go on; nothing else of that band does.
        if e.get("verdict") == "ok" and not e.get("cut") and (e.get("heavy_ok") or e.get("band", "").strip().lower() not in metal):
            b = norm(e["band"])
            if per_band.get(b, 0) >= 6:   # no band takes over
                continue
            per_band[b] = per_band.get(b, 0) + 1
            out.append(e)
    return out


def strategic_order(songs, seed=0):
    """Big hits first (5 different bands), a big hit at least every third song, same band >= GAP apart (loop too)."""
    rng = random.Random(seed)
    songs = sorted(songs, key=lambda e: -(e.get("score") or 0))
    hit_cut = sorted((e.get("score") or 0 for e in songs), reverse=True)[max(0, len(songs) // 3 - 1)] if songs else 0
    is_hit = lambda e: (e.get("score") or 0) >= hit_cut
    best = None
    for attempt in range(200):
        order, rest = [], songs[:]
        order = sorted([x for x in rest if x.get("opener")], key=lambda x: x["opener"])[:5]
        for e in [x for x in rest if is_hit(x)]:
            if len(order) < 5 and all(norm(e["band"]) != norm(o["band"]) for o in order):
                order.append(e)
        rest = [x for x in rest if x not in order]
        rng.shuffle(rest)
        ok = True
        while rest:
            recent = {norm(o["band"]) for o in order[-(GAP - 1):]}
            need_hit = len(order) >= 2 and not is_hit(order[-1]) and not is_hit(order[-2])
            cands = [x for x in rest if norm(x["band"]) not in recent and (is_hit(x) or not need_hit)]
            if not cands:
                cands = [x for x in rest if norm(x["band"]) not in recent]
            if not cands:
                ok = False
                break
            left = {}
            for x in rest:
                left[norm(x["band"])] = left.get(norm(x["band"]), 0) + 1
            if order and order[-1].get("tempo") == "slow":   # never two slow songs back to back
                cands = [x for x in cands if x.get("tempo") != "slow"] or cands
            # Ballads (Dec 28, 2026) are spread evenly through the whole list, at least 4 songs apart and never next to a slow song
            fresh = [x for x in rest if norm(x["band"]) not in recent]
            left_b = sum(1 for x in rest if x.get("tempo") == "ballad")
            last_b = max([i for i, x in enumerate(order) if x.get("tempo") == "ballad"], default=1)
            due = left_b and len(order) - last_b >= max(4, len(rest) // left_b)
            b_ok = [x for x in fresh if x.get("tempo") == "ballad"]
            if due and b_ok:
                cands = b_ok
            else:
                cands = [x for x in cands if x.get("tempo") != "ballad"] or [x for x in fresh if x.get("tempo") != "ballad"] or cands
                soon = left_b and len(order) + 1 - last_b >= max(4, len(rest) // left_b)
                if soon or (order and order[-1].get("tempo") in ("ballad", "slow")):
                    cands = [x for x in cands if x.get("tempo") != "slow"] or cands
            cands.sort(key=lambda x: (-left[norm(x["band"])], rng.random()))
            pick = cands[0]
            order.append(pick)
            rest.remove(pick)
        n = len(order)
        if ok:
            bad = 10 * sum(norm(order[i]["band"]) == norm(order[(i + k) % n]["band"]) for i in range(n) for k in range(1, min(GAP, n)))
            bad += sum(order[i].get("tempo") == "ballad" == order[(i + k) % n].get("tempo") for i in range(n) for k in range(1, min(4, n)))
            if best is None or bad < best[0]:
                best = (bad, order)
            if not bad:
                return order
        rng = random.Random(seed + attempt + 1)
    return best[1] if best else order  # best effort; the report below says so


def yt_client():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    if not os.path.exists(TOKEN):
        sys.exit("No rock sign-in yet (YT_ROCK_TOKEN secret is empty). Nothing to do until Heavy signs the rock channel in.")
    creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if not creds.valid:
        creds.refresh(Request())
    yt = build("youtube", "v3", credentials=creds)
    me = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    name = me[0]["snippet"]["title"] if me else ""
    if "rock" not in name.lower():
        sys.exit(f"Signed in as '{name}', not the HeavyMusix Rock channel. Stopping: the rock robot never touches the metal channel.")
    return yt


def find_playlist(yt, known=None):
    if known:   # the id saved from last time, so a slow YouTube list can never lead to a second playlist
        if yt.playlists().list(part="snippet", id=known).execute().get("items"):
            return known
    req = yt.playlists().list(part="snippet,status", mine=True, maxResults=50)
    while req:
        res = req.execute()
        for p in res.get("items", []):
            if p["snippet"]["title"] == NAME:
                return p["id"]
        req = yt.playlists().list_next(req, res)
    return None


def short_version(e):
    """The official music video no longer than max_seconds, from the band's own channel; None when there isn't one (then the song stays off)."""
    try:
        from ytmusicapi import YTMusic
        for r in YTMusic().search(f"{e['band']} {e['song']} official music video", filter="videos", limit=20):
            who = [a.get("name", "").lower() for a in (r.get("artists") or [])]
            title, sec = r.get("title", "").lower(), r.get("duration_seconds") or 0
            if (e["band"].lower() in who and e["song"].lower() in title and 120 < sec <= e["max_seconds"]
                    and not re.search(r"\blive\b|cover|karaoke|lyric|remix|demo|audio|sped|slowed", title)):
                print("   short version:", e["band"], "-", r.get("title"), r["videoId"], sec, "seconds")
                return r["videoId"]
    except Exception as x:
        print("   short version not found:", x)
    return None


def playlist_items(yt, pid):
    items, req = [], yt.playlistItems().list(part="snippet", playlistId=pid, maxResults=50)
    while req:
        res = req.execute()
        items += res.get("items", [])
        req = yt.playlistItems().list_next(req, res)
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--max-adds", type=int, default=120)   # about 6,000 of the rock project's 10,000 daily units; 1,600 are kept for the daily rock Short
    ap.add_argument("--shuffle", type=int, default=20)
    ap.add_argument("--setup-only", action="store_true")
    a = ap.parse_args()
    today = dt.date.today().isoformat()
    d = load(DRAFT, {})
    log = load(LOG, {"runs": []})
    if not d.get("picks_done"):
        print("Waiting for Heavy's picks (picks_done is not set in social/rock_playlist_draft.json). Nothing to do.")
        return
    new = feed_new(d, today)
    print(f"{new} new songs from rock radio joined the waiting list for the lyrics check.")
    songs = picks(d)
    print(f"{len(songs)} songs cleared (lyrics ok, not cut).")
    # 2. find videos (free); a video already used by another entry is not used twice
    used = {e["videoId"] for e in songs if e.get("videoId")}
    missing = [e for e in songs if not e.get("videoId")]
    if missing:
        sys.path.insert(0, HERE)
        from add_songs import find_video, ytmusic_search
        search = ytmusic_search()
        for e in missing:
            # Heavy kept the song only without one scene (Disturbed, Dec 28, 2026): only the band's own music video, and only a short enough one
            vid = short_version(e) if e.get("max_seconds") else find_video(search, e["band"], e["song"])[0]
            if vid and vid not in used and vid != e.get("dead_video"):
                e["videoId"] = vid
                used.add(vid)
            else:
                e["video_note"] = f"not found {today}"
        with open(DRAFT, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
    songs_all, songs = songs, [e for e in songs if e.get("videoId")]
    seed = int(d.get("order_seed", 7))
    target = strategic_order(songs, seed)
    run = {"date": today, "new_waiting": new, "cleared": len(songs), "added": 0, "moved": 0, "removed": 0,
           "no_video": [e["band"] + " - " + e["song"] for e in songs_all if not e.get("videoId")]}
    if not a.apply:
        for i, e in enumerate(target[:15]):
            print(i + 1, e["band"], "-", e["song"])
        print("(dry run: add --apply)")
        return
    yt = yt_client()
    channel_setup(yt, d)
    if a.setup_only:
        with open(DRAFT, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1, ensure_ascii=False)
        return
    try:
        build_and_shuffle(yt, d, target, run, a, today)
    except Exception as e:   # YouTube said no part-way (daily limit, hiccup): keep what was done, finish tomorrow
        run["error"] = str(e)[:300]
    d["last_run"] = today
    with open(DRAFT, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
    log["runs"] = ([run] + log.get("runs", []))[:60]
    with open(LOG, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1, ensure_ascii=False)
    print(json.dumps(run, ensure_ascii=False))


def repair_swaps(order, clash, kind, most):
    """The song swaps (positions x < y, same pace) that take a list from 'a band too close to itself' to clean, best first."""
    o, out = order[:], []
    while len(out) < most and clash(o):
        now, best = clash(o), None
        for x in range(len(o)):
            for y in range(x + 1, len(o)):
                if kind.get(o[x]) != kind.get(o[y]):
                    continue
                o[x], o[y] = o[y], o[x]
                c = clash(o)
                o[x], o[y] = o[y], o[x]
                if c < now and (best is None or c < best[0]):
                    best = (c, x, y)
            if best and best[0] == 0:
                break
        if not best:
            break
        _, x, y = best
        o[x], o[y] = o[y], o[x]
        out.append((x, y))
    return out


def self_check(items, target, by_hand, max_adds_hit):
    """Reads the finished playlist back and lists anything wrong, in plain words. Empty list = all good."""
    bad = []
    items = sorted(items, key=lambda x: x["snippet"]["position"])
    vids = [it["snippet"]["resourceId"]["videoId"] for it in items]
    info = {e["videoId"]: e for e in target}
    twice = sorted({v for v in vids if vids.count(v) > 1})
    if twice:
        bad.append(f"{len(twice)} song(s) on it twice")
    missing = [e for e in target if e["videoId"] not in set(vids)]
    if missing and not max_adds_hit:
        bad.append(f"{len(missing)} cleared song(s) not on it: " + "; ".join(e["band"] + " - " + e["song"] for e in missing[:5]))
    dead = [v for it, v in zip(items, vids) if it["snippet"].get("title") in ("Deleted video", "Private video")]
    if dead:
        bad.append(f"{len(dead)} dead video(s)")
    names = [norm(info[v]["band"]) if v in info else None for v in vids]
    n = len(names)
    close = {names[i] for i in range(n) for k in range(1, min(GAP, n)) if names[i] and names[i] == names[(i + k) % n]}
    if close and n >= 60:
        bad.append("same band closer than 8 songs: " + ", ".join(sorted(close)[:5]))
    metal = {norm(b) for b in metal_radio_bands()}
    crossed = sorted({x["band"] for x in by_hand if norm(x["band"]) in metal})
    if crossed:
        bad.append("Heavy added metal-radio band(s) by hand, ask him if he wants them here: " + ", ".join(crossed[:5]))
    return bad


BIO = ("Hard rock, classic rock, glam, grunge, power ballads and today's rock. Free, 24/7. Where the Rockers live.\u2122\n\n"
       "Play the 24/7 playlist: new songs added daily, reshuffled every morning.\n"
       "Rock news and rock shows near you: https://heavymusix.com/rock/\n\n"
       "Want it heavier? Metal lives on @HeavyMusix.\n\nContact: info@heavymusix.com")


def channel_setup(yt, d):
    """Once each: playlist cover, playlist at the top of the channel page, channel bio (Heavy, Dec 28, 2026: "make the playlist
    and the art whatever, description"). A step YouTube refuses is tried again the next morning; it never stops the playlist."""
    done, pid = d.setdefault("channel_setup", {}), d.get("playlist_id")
    if not pid:
        return
    def step(name, fn):
        if done.get(name) == "done":
            return
        try:
            fn()
            done[name] = "done"
        except Exception as e:
            if "403" in str(e) and "forbidden" in str(e).lower():
                # YouTube refuses this call for our app outright (not a passing error): stop retrying daily
                done[name] = "by hand: YouTube refuses robots (403 forbidden), tried " + dt.date.today().isoformat()
            else:
                done[name] = "tried " + dt.date.today().isoformat() + ": " + str(e)[:200]
        print("channel setup:", name, done[name])

    def cover():
        from googleapiclient.http import MediaFileUpload
        yt.playlistImages().insert(part="snippet", body={"snippet": {"playlistId": pid, "type": "hero"}},
                                   media_body=MediaFileUpload(os.path.join(ROOT, "images", "brand", "rock-playlist.png"), mimetype="image/png")).execute()

    def home():
        for s in yt.channelSections().list(part="contentDetails", mine=True).execute().get("items", []):
            if pid in s.get("contentDetails", {}).get("playlists", []):
                return   # already on the front page
        yt.channelSections().insert(part="snippet,contentDetails", body={"snippet": {"type": "singlePlaylist", "position": 0},
                                                                         "contentDetails": {"playlists": [pid]}}).execute()

    def bio():
        ch = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]
        b = ch["brandingSettings"]
        b.setdefault("channel", {})["description"] = BIO
        yt.channels().update(part="brandingSettings", body={"id": ch["id"], "brandingSettings": {"channel": b["channel"]}}).execute()
    for n, f in (("cover", cover), ("home", home), ("bio", bio)):
        step(n, f)


def build_and_shuffle(yt, d, target, run, a, today):
    pid = find_playlist(yt, d.get("playlist_id"))
    if not pid:
        privacy = d.get("playlist_privacy", "public")
        pid = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": NAME, "description": DESC},
            "status": {"privacyStatus": privacy}}).execute()["id"]
        print("Created", NAME, privacy)
        for wait in (5, 10, 20, 30, 45):   # a brand new playlist takes YouTube a moment to show up
            time.sleep(wait)
            try:
                playlist_items(yt, pid)
                break
            except Exception as e:
                if "playlistNotFound" not in str(e) and "404" not in str(e):
                    raise
    d["playlist_id"] = pid
    items = playlist_items(yt, pid)
    for it in items[:]:   # dead videos come off; the song gets a fresh video on the next run
        if it["snippet"].get("title") in ("Deleted video", "Private video"):
            yt.playlistItems().delete(id=it["id"]).execute()
            items.remove(it)
            for e in target:
                if e["videoId"] == it["snippet"]["resourceId"]["videoId"]:
                    e["dead_video"] = e.pop("videoId")
            target = [e for e in target if e.get("videoId")]
    have = {it["snippet"]["resourceId"]["videoId"]: it for it in items}
    want = [e["videoId"] for e in target]
    # Songs Heavy put on by hand stay (Dec 28, 2026: "I may add songs too"). Only songs this robot added
    # ("robot_added") are ever taken off, when they are cut or their lyrics verdict changes.
    mine = set(d.get("robot_added", []))
    d["robot_added"] = list(mine)
    by_hand = []
    for vid, it in list(have.items()):
        if vid not in set(want) and vid not in mine:
            sn = it["snippet"]
            by_hand.append({"videoId": vid, "title": sn.get("title", ""),
                            "band": re.sub(r"( - Topic|VEVO| Official)$", "", sn.get("videoOwnerChannelTitle", "")).strip()})
        elif vid not in set(want):
            yt.playlistItems().delete(id=it["id"]).execute()
            run["removed"] += 1
            del have[vid]
    d["added_by_heavy"] = by_hand
    # add missing ones at their place in the target order
    pos_now = [it["snippet"]["resourceId"]["videoId"] for it in sorted(have.values(), key=lambda x: x["snippet"]["position"])]
    for vid in want:
        if vid in have or run["added"] >= a.max_adds:
            continue
        idx = len([v for v in want[:want.index(vid)] if v in set(pos_now)])
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "position": idx,
                                  "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
        pos_now.insert(idx, vid)
        run["added"] += 1
        mine.add(vid)
        d["robot_added"].append(vid)
        time.sleep(0.3)
    # 5. daily shuffle once full: lift songs from the bottom into slots 6-30, keeping the band gap
    if set(want) <= set(pos_now) and a.shuffle:
        band = {x["videoId"]: norm(x["band"]) or x["videoId"] for x in by_hand}
        band.update({e["videoId"]: norm(e["band"]) for e in target})
        slow = {e["videoId"] for e in target if e.get("tempo") == "ballad"}
        clash = lambda o: sum(o[i] in slow and o[(i + k) % len(o)] in slow for i in range(len(o)) for k in range(1, 4)) + sum(band.get(o[i], o[i]) == band.get(o[(i + k) % len(o)], o[(i + k) % len(o)])
                              for i in range(len(o)) for k in range(1, GAP))
        items = {it["snippet"]["resourceId"]["videoId"]: it for it in playlist_items(yt, pid)}
        rng = random.Random(today)
        kind = {e["videoId"]: "slow" if e.get("tempo") in ("ballad", "slow") else "fast" for e in target}
        tempo = {e["videoId"]: e.get("tempo") for e in target}
        n, used = len(pos_now), set()
        # First fix what is wrong: a big day of new songs can leave a band too close to itself (Dec 29, 2026: 55 added,
        # AC/DC, Def Leppard and Scorpions close). The shuffle below only avoids making it worse. Up to 10 swaps a day.
        def swap(x, y):
            for vid, dst in sorted(((pos_now[y], x), (pos_now[x], y)), key=lambda q: q[1]):   # top slot first
                it = items[vid]
                yt.playlistItems().update(part="snippet", body={"id": it["id"], "snippet": {
                    "playlistId": pid, "position": dst, "resourceId": it["snippet"]["resourceId"]}}).execute()
        for pair in repair_swaps(pos_now, clash, kind, 10):
            swap(*pair)
            used |= {pos_now[pair[0]], pos_now[pair[1]]}
            pos_now[pair[0]], pos_now[pair[1]] = pos_now[pair[1]], pos_now[pair[0]]
            run["moved"] += 1
        tries = 0
        while run["moved"] < a.shuffle and tries < 4000 and n > 12:   # trade places: two songs of the same pace, one of them near the top
            tries += 1
            x, y = rng.randrange(5, min(45, n)), rng.randrange(5, n)
            vx, vy = pos_now[x], pos_now[y]
            if abs(x - y) < 10 or vx in used or vy in used or kind.get(vx) != kind.get(vy) or tempo.get(vx) != tempo.get(vy):
                continue
            trial = pos_now[:]
            trial[x], trial[y] = vy, vx
            if clash(trial) > clash(pos_now):   # never closer than the rules allow; a hand-added song may start close
                continue
            for vid, dst in sorted(((vy, x), (vx, y)), key=lambda q: q[1]):   # top slot first, so the second lands exactly right
                it = items[vid]
                yt.playlistItems().update(part="snippet", body={"id": it["id"], "snippet": {
                    "playlistId": pid, "position": dst, "resourceId": it["snippet"]["resourceId"]}}).execute()
            pos_now = trial
            used |= {vx, vy}
            run["moved"] += 1
    for wait in (15, 30, 45):   # right after moving songs YouTube's list can skip one for a moment: read it again before judging
        time.sleep(wait)
        final = playlist_items(yt, pid)
        if {e["videoId"] for e in target} <= {it["snippet"]["resourceId"]["videoId"] for it in final}:
            break
    run["songs_on_it"] = len(final)
    run["by_heavy"] = len(by_hand)
    run["problems"] = self_check(final, target, by_hand, run["added"] >= a.max_adds)

    known = {e["videoId"]: e for e in target}
    songs = []   # what heavymusix.com/rock plays, in this exact order
    for it in sorted(final, key=lambda x: x["snippet"]["position"]):
        sn, v = it["snippet"], it["snippet"]["resourceId"]["videoId"]
        name = known[v]["band"] if v in known else re.sub(r"( - Topic|VEVO)$", "", sn.get("videoOwnerChannelTitle", "")).strip()
        title = known[v]["song"] if v in known else re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", sn["title"]).strip()
        songs.append({"v": v, "n": name, "t": title, "m": moods_of(name, title, known.get(v, {}).get("tempo"))})
    with open(SITE_LIST, "w", encoding="utf-8") as f:
        json.dump({"updated": today, "playlist": pid, "songs": songs}, f, indent=0, ensure_ascii=False)
    d["now_playing"] = [it["snippet"]["title"] + " / " + re.sub(r" - Topic$", "", it["snippet"].get("videoOwnerChannelTitle", ""))
                        for it in sorted(final, key=lambda x: x["snippet"]["position"])]


if __name__ == "__main__":
    main()
