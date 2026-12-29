"""HeavyMusix Radio Show builder.

Runs on GitHub Actions (free). Each run it:
  1. Reads the HeavyMusix Radio playlist from YouTube -> show/catalog.json
  2. Keeps the band directory up to date -> show/bands.json (never removes Heavy's edits)
  3. Plans episodes ahead (5-episode buffer) with fair rotation:
       - no band repeats until every band has played, then a new random round
       - no song by a band repeats until all of that band's songs have played
       - unsigned bands Heavy has signed up ("signed_up": true) get guaranteed spots every episode
  4. Finds Heavy's talk breaks: audio files in show/clips/ named by code (E001-01.mp3), played from heavymusix.com
     between the songs (owner, Dec 20, 2026); a YouTube upload titled with the code still works as a fallback
  5. Marks episodes ready when every clip is uploaded, and releases one a week
Writes show/episodes.json for the website. Python standard library only.
"""
import json, os, re, random, urllib.request, datetime as dt

PLAYLIST = "PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M"
CHANNEL_HANDLE = "@HeavyMusix"
SONGS_PER_EPISODE = 12
UNSIGNED_SLOTS = 3
NEWS_AFTER_SONG = 6
BUFFER = 5
# No song over 8 minutes in a Radio Show episode (owner, Dec 20, 2026: ads "not in middle of song"): YouTube only puts
# ads in the middle of videos about 8 minutes or longer. Long songs still play on the 24/7 radio.
MAX_SHOW_SECONDS = 480
RELEASE_GAP_DAYS = 7
# Launch hold (Heavy, Nov 28, 2026): episodes can be recorded and marked ready now,
# but none go live until launch day. On launch day set this to True.
LAUNCHED = False
DIR = "show"
ROOTS_GENRES = {"Classical", "Jazz"}
AZ = dt.timezone(dt.timedelta(hours=-7))

# Channel names that are not the band's own name
ALIASES = {
    "Jinjer Metal Band": "Jinjer", "Jinjer Metal Band and Napalm Records": "Jinjer", "darkesthourdudes": "Darkest Hour",
    "Dr. Otep Shamaya, Esquire": "Otep", "Cryptopsy Official": "Cryptopsy", "OfficialClutch": "Clutch", "Orbit Culture Official": "Orbit Culture",
    "HAVOKband": "Havok", "Spiritbox Official": "Spiritbox", "Annihilator Official": "Annihilator",
    "Diamond Head Official": "Diamond Head", "OfficialIcedEarth": "Iced Earth",
    "Body Count Band Official": "Body Count", "ANALEPSY Official": "Analepsy",
    "TheHauntedOfficial": "The Haunted", "Rings of Saturn Band Official": "Rings of Saturn",
    "Archspiremetal": "Archspire", "TERRIFIER - CANADA": "Terrifier", "WatchTower": "Watchtower",
    "BeyondCreation": "Beyond Creation", "destrage": "Destrage", "DECAPITATED": "Decapitated",
    "POWER TRIP": "Power Trip", "MELVINS": "Melvins", "BATTLECROSS": "Battlecross",
    "GOROD": "Gorod", "DOWN": "Down", "BAEST": "Baest", "SpiritWorldProphet": "SpiritWorld",
    "POISON THE WELL (OFFICIAL)": "Poison the Well", "shadowsfallvideos": "Shadows Fall",
    "atthegatesofficial": "At the Gates", "cobofficial": "Children of Bodom", "PlanetSaxon": "Saxon",
}
# YouTube files some songs under a placeholder channel instead of the band: take the band from the add queue
PLACEHOLDERS = {"Release", "Various Artists"}
# Songs whose YouTube channel is a placeholder even in the owner's view, checked by hand (auditor, Dec 28, 2026:
# "No Hoard of Value" is Jinjer's, from Cloud Factory, 2014, but showed on the site as a band called "Release")
# Also songs filed under a non-band channel ("WWE" for Motorhead's "The Game"): band and, if set, the clean title.
# "Transmuted into Gold" is the Brazilian Inception (Corpus Hermeticum, 2024), not the Norwegian INCEPTION (Dec 29, 2026).
VIDEO_BAND = {"eNKWC1aVKt4": "Jinjer", "sztfYk_JM_s": "Inception (Brazil)", "GH6790tufGI": ("Motörhead", "The Game")}
# Uploader channels (labels, fan channels): take the band from the video title instead
UPLOADERS = {"Napalm Records", "Prosthetic Records", "MetalSinPantalones", "AGNT Thrasher",
             "Ola Englund", "Nathan Cejas", "Ektonorth", "Nuclear Blast Records", "Century Media Records", "Metal Blade Records"}
TITLE_FIX = {"EVILE": "Evile", "FEARED": "Feared", "Havok": "Havok", "Psycroptic": "Psycroptic", "Aggression": "Aggression"}


def slug(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"[^\w]+", "-", s, flags=re.UNICODE).strip("-")
    return s or "band"


def clean_song(title, band):
    t = re.sub(r"\s*\|.*$", "", title)
    t = re.sub(r"\s*[\(\[](official|hd|lyric|music video|audio|visualizer)[^\)\]]*[\)\]]", "", t, flags=re.I)
    if band and t.lower().startswith(band.lower() + " - "):
        t = t[len(band) + 3:]
    m = re.match(r'^' + re.escape(band or "") + r'\s+["\u201c](.+?)["\u201d]', t, flags=re.I) if band else None
    if m:   # BAND "Song" 03 - LABEL Album Stream
        t = m.group(1)
    t = re.sub(r"\s*-\s*[^-]*\b(album stream|full album|official stream)\b.*$", "", t, flags=re.I)
    return clean_words(t.strip() or title)


def clean_words(t):
    """Swear words starred out wherever a song title shows on the site (Heavy, Dec 27, 2026: "Great idea on the scroll").
    The song itself plays as the band made it; also cleanWords() in radio.js."""
    return re.sub(r"(?:mother)?(?:fuck|shit|cunt|bitch)", lambda m: m.group(0)[0] + "*" * (len(m.group(0)) - 1), t, flags=re.I)


def band_for(title, channel):
    ch = re.sub(r" - Topic$", "", channel).strip()
    if ch in UPLOADERS:
        m = re.match(r"\s*([^\-\"“]+?)\s*(?:-|\"|“)", title)
        if m:
            name = m.group(1).strip()
            return TITLE_FIX.get(name, name.title() if name.isupper() else name)
        return ch
    if ch in ALIASES:
        return ALIASES[ch]
    # "BAND (OFFICIAL)" / "Band Official" channel names: drop the tag, never show it as part of a band name
    return re.sub(r"\s*[\(\[]?\bofficial\b[\)\]]?\s*$", "", ch, flags=re.I).strip() or ch


# ---------- YouTube reading (public pages, no sign-in) ----------
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9", "Cookie": "CONSENT=YES+1; SOCS=CAI"}


def http(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    h = dict(UA)
    if data:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def _secs(txt):
    m = re.fullmatch(r"(?:(\d+):)?(\d{1,2}):(\d{2})", (txt or "").strip())
    return (int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3))) if m else 0


def _find_time(o):
    """The first 'm:ss' text inside a lockup (its duration badge), in seconds; 0 if none."""
    if isinstance(o, dict):
        for v in o.values():
            t = _find_time(v)
            if t:
                return t
    elif isinstance(o, list):
        for v in o:
            t = _find_time(v)
            if t:
                return t
    elif isinstance(o, str):
        return _secs(o)
    return 0


def _item(o):
    if not isinstance(o, dict):
        return None
    if "lockupViewModel" in o:
        x = o["lockupViewModel"]
        if x.get("contentType") != "LOCKUP_CONTENT_TYPE_VIDEO":
            return None
        md = (x.get("metadata") or {}).get("lockupMetadataViewModel") or {}
        try:
            ch = md["metadata"]["contentMetadataViewModel"]["metadataRows"][0]["metadataParts"][0]["text"]["content"]
        except Exception:
            ch = ""
        return {"v": x.get("contentId"), "t": (md.get("title") or {}).get("content", ""), "c": ch,
                "d": _find_time(x.get("contentImage") or {})}
    if "playlistVideoRenderer" in o:
        r = o["playlistVideoRenderer"]
        return {"v": r.get("videoId"), "t": ((r.get("title") or {}).get("runs") or [{}])[0].get("text", ""),
                "c": ((r.get("shortBylineText") or {}).get("runs") or [{}])[0].get("text", ""),
                "d": int(r.get("lengthSeconds") or 0)}
    return None


def _walk(o, out):
    it = _item(o)
    if it:
        out.append(it)
        return
    if isinstance(o, dict):
        for v in o.values():
            _walk(v, out)
    elif isinstance(o, list):
        for v in o:
            _walk(v, out)


def read_playlist(pl):
    html = http(f"https://www.youtube.com/playlist?list={pl}&hl=en")
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)', html).group(1)
    raw = re.search(r"var ytInitialData = (\{.*?\});</script>", html, re.S).group(1)
    out = []
    _walk(json.loads(raw), out)
    m = re.search(r'"continuationCommand":\{"token":"([^"]+)"', raw)
    tok, pages = (m.group(1) if m else None), 0
    while tok and pages < 60:
        pages += 1
        j = json.loads(http("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false",
                            {"context": {"client": {"clientName": "WEB", "clientVersion": ver, "hl": "en", "gl": "US"}},
                             "continuation": tok}))
        arr = []
        for a in j.get("onResponseReceivedActions", []):
            arr += (a.get("appendContinuationItemsAction") or {}).get("continuationItems", [])
        n, tok = 0, None
        for o in arr:
            it = _item(o)
            if it:
                out.append(it)
                n += 1
            else:
                mm = re.search(r'"token":"([^"]+)"', json.dumps(o, separators=(",", ":")))
                if mm:
                    tok = mm.group(1)
        if not n:
            break
    seen, uniq = set(), []
    for x in out:
        if x["v"] and x["v"] not in seen:
            seen.add(x["v"])
            uniq.append(x)
    return uniq


def channel_uploads():
    html = http(f"https://www.youtube.com/{CHANNEL_HANDLE}?hl=en")
    m = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', html)
    if not m:
        return []
    return read_playlist("UU" + m.group(1)[2:])


# ---------- files ----------
def load(name, default):
    p = os.path.join(DIR, name)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return default


def save(name, data):
    os.makedirs(DIR, exist_ok=True)
    with open(os.path.join(DIR, name), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


# ---------- planning ----------
def clip_code(ep, k):
    return f"E{ep:03d}-{k:02d}"


def plan_episode(n, catalog, bands, state, rng):
    # Skip songs that can't play on the site (found weekly by scripts/check_songs.py)
    bad = {x["v"] for x in load("unplayable.json", {"songs": []}).get("songs", [])}
    by_band = {}
    for s in catalog:
        if s["v"] not in bad and s.get("d", 0) <= MAX_SHOW_SECONDS:
            by_band.setdefault(s["b"], []).append(s["v"])
    # Only unsigned bands Heavy has signed up get the guaranteed spots (owner, Dec 5, 2026); the rest play in the main rotation
    unsigned = sorted(b for b in by_band if bands.get(b, {}).get("unsigned") and bands.get(b, {}).get("signed_up"))
    picks = []

    def next_song(b):
        cyc = [v for v in state["songs"].get(b, []) if v in by_band[b]]
        if not cyc:
            cyc = by_band[b][:]
            rng.shuffle(cyc)
        v = cyc.pop(0)
        state["songs"][b] = cyc
        return v

    # Guaranteed unsigned spots, rotating fairly among Heavy's picks
    for _ in range(min(UNSIGNED_SLOTS, len(unsigned))):
        q = [b for b in state.get("unsigned_cycle", []) if b in unsigned and b not in picks]
        if not q:
            q = [b for b in unsigned if b not in picks]
            rng.shuffle(q)
        b = q.pop(0)
        state["unsigned_cycle"] = q
        picks.append(b)

    # Main rotation: every band once before anyone repeats (unsigned picks have their own spots)
    pool = [b for b in by_band if b not in unsigned] or list(by_band)
    target = min(SONGS_PER_EPISODE, len(picks) + len(pool))
    guard = 0
    while len(picks) < target and guard < 5000:
        guard += 1
        cyc = [b for b in state.get("band_cycle", []) if b in pool]
        if not cyc:
            cyc = pool[:]
            rng.shuffle(cyc)
            if cyc[0] == state.get("last_band") and len(cyc) > 1:
                cyc.append(cyc.pop(0))
        b = cyc.pop(0)
        state["band_cycle"] = cyc
        if b in picks:
            continue
        picks.append(b)
        state["last_band"] = b

    # Spread unsigned picks through the hour instead of bunching them at the start
    unsigned_picks = [b for b in picks if b in unsigned][:UNSIGNED_SLOTS]
    rest = [b for b in picks if b not in unsigned_picks]
    order = rest[:]
    for i, b in enumerate(unsigned_picks):
        pos = min(len(order), 2 + i * 4)
        order.insert(pos, b)

    songs = []
    title_of = {s["v"]: s for s in catalog}
    for b in order:
        v = next_song(b)
        s = title_of[v]
        songs.append({"v": v, "b": b, "band": bands.get(b, {}).get("name", s["n"]), "song": s["t"]})

    clips = [{"code": clip_code(n, 1), "role": "Show open"}]
    seq = [{"clip": clip_code(n, 1)}]
    k = 2
    for i, s in enumerate(songs, 1):
        if i == NEWS_AFTER_SONG + 1:
            clips.append({"code": clip_code(n, 90), "role": "News break"})
            seq.append({"clip": clip_code(n, 90)})
        role = ("Unsigned spotlight: " if bands.get(s["b"], {}).get("unsigned") else "Intro: ") + s["band"] + " - " + s["song"]
        clips.append({"code": clip_code(n, k), "role": role})
        seq.append({"clip": clip_code(n, k)})
        seq.append({"song": s["v"]})
        k += 1
    clips.append({"code": clip_code(n, 99), "role": "Show close"})
    seq.append({"clip": clip_code(n, 99)})
    return {"n": n, "title": f"HeavyMusix Radio Show #{n}", "songs": songs, "clips": clips, "seq": seq,
            "status": "needs_voice", "planned": dt.datetime.now(AZ).strftime("%Y-%m-%d")}


def swap_long(eps, catalog, bands, rng):
    """In episodes not yet live, replace any song over MAX_SHOW_SECONDS with a shorter song by the same band
    (or, if it has none, by a band not already in the episode). Clip codes stay; only the intro wording changes."""
    dur = {x["v"]: x.get("d", 0) for x in catalog}
    by_band = {}
    for x in catalog:
        if x.get("d", 0) <= MAX_SHOW_SECONDS:
            by_band.setdefault(x["b"], []).append(x)
    for e in eps:
        if e["status"] == "live":
            continue
        used_v = {x["v"] for x in e["songs"]}
        used_b = {x["b"] for x in e["songs"]}
        for i, x in enumerate(e["songs"]):
            if dur.get(x["v"], 0) <= MAX_SHOW_SECONDS:
                continue
            same = [y for y in by_band.get(x["b"], []) if y["v"] not in used_v]
            if same:
                new, b = rng.choice(same), x["b"]
            else:
                free = [bb for bb in by_band if bb not in used_b and not bands.get(bb, {}).get("unsigned")]
                if not free:
                    continue
                b = rng.choice(free)
                new = rng.choice(by_band[b])
            new_song = {"v": new["v"], "b": b, "band": bands.get(b, {}).get("name", new["n"]), "song": new["t"]}
            for c in e["clips"]:
                for pre in ("Intro: ", "Unsigned spotlight: "):
                    if c["role"] == pre + x["band"] + " - " + x["song"]:
                        c["role"] = pre + new_song["band"] + " - " + new_song["song"]
            for st in e["seq"]:
                if st.get("song") == x["v"]:
                    st["song"] = new["v"]
            e["songs"][i] = new_song
            used_v.add(new["v"]); used_b.add(b)
            print(f"Episode {e['n']}: swapped long song {x['band']} - {x['song']} ({dur[x['v']]}s) for {new_song['band']} - {new_song['song']}")


def swap_roots(eps, catalog, bands, state, rng, roots_vids):
    """In episodes not yet live, replace any roots (classical/jazz) song with a metal song by a band
    not already in that episode. Clip codes stay the same; only the intro wording changes."""
    by_band = {}
    for s in catalog:
        by_band.setdefault(s["b"], []).append(s)
    for e in eps:
        if e["status"] == "live" or not any(x["v"] in roots_vids for x in e["songs"]):
            continue
        used = {x["b"] for x in e["songs"]}
        free = [b for b in by_band if b not in used and not bands.get(b, {}).get("unsigned")]
        rng.shuffle(free)
        k = 0
        for i, x in enumerate(e["songs"]):
            if x["v"] not in roots_vids or not free:
                continue
            b = free.pop(0)
            new = rng.choice(by_band[b])
            old_role = "Intro: " + x["band"] + " - " + x["song"]
            e["songs"][i] = {"v": new["v"], "b": b, "band": bands.get(b, {}).get("name", new["n"]), "song": new["t"]}
            for c in e["clips"]:
                if c["role"] == old_role:
                    c["role"] = "Intro: " + e["songs"][i]["band"] + " - " + new["t"]
            for st in e["seq"]:
                if st.get("song") == x["v"]:
                    st["song"] = new["v"]
            k += 1
            print(f"Episode {e['n']}: swapped roots song {x['band']} - {x['song']} for {e['songs'][i]['band']} - {new['t']}")


def main():
    rng = random.Random()
    today = dt.datetime.now(AZ).date()

    # 1. Catalog
    old = load("catalog.json", [])
    try:
        raw = read_playlist(PLAYLIST)
        print(f"Playlist read: {len(raw)} videos")
        # Owner, Dec 18, 2026: "Anything I add on my playlist should be on the radio" and "Anything I remove should
        # not be in player or site". YouTube hides some songs from visitors who are not signed in (e.g. its music-only
        # "- Topic" versions), so each run also reads the playlist as the signed-in owner (rotator/list_playlist.py,
        # into OWNER_VIEW) and adds every song there that can play on the site. Only a copy made in the last 2 hours
        # (this run) is used, so a song taken off the playlist is never brought back from an older list.
        try:
            own = json.load(open(os.environ.get("OWNER_VIEW") or os.path.join("rotator", "playlist_items.json"), encoding="utf-8"))
            age = dt.datetime.now(dt.timezone.utc) - dt.datetime.strptime(own["checked_utc"], "%Y-%m-%d %H:%M").replace(tzinfo=dt.timezone.utc)
            if age < dt.timedelta(hours=2):
                have = {x["v"] for x in raw}
                extra = [{"v": x["v"], "t": x["t"], "c": x["c"]} for x in own["songs"] if x.get("site_ok") and x["v"] and x["v"] not in have]
                listed = {x["v"] for x in own["songs"]}
                gone = [x for x in raw if x["v"] not in listed]
                if gone and len(listed) > 50:   # the owner's view is the truth: anything not on it is off the radio
                    raw = [x for x in raw if x["v"] in listed]
                    print(f"Songs no longer on the playlist, left off: {len(gone)}")
                raw += extra
                print(f"Songs added from the owner's view of the playlist: {len(extra)}")
            else:
                print("Owner's view of the playlist is not from this run; using the public view only")
        except (OSError, ValueError, KeyError) as e:
            print(f"Owner's view of the playlist not available ({e})")
    except Exception as e:
        print(f"Could not read playlist ({e}); keeping the saved catalog")
        raw = None
    old_len = {x["v"]: x.get("d", 0) for x in old}
    if raw:
        catalog = []
        try:   # songs and bands the owner took off the radio (rotator/remove_queue.json) never show on the site
            rq = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rotator", "remove_queue.json"), encoding="utf-8"))
        except (OSError, ValueError):
            rq = {}
        off_vids = {s.get("v") for s in rq.get("songs", []) if s.get("status") != "cancelled"}   # a removal Heavy took back stays on (Dec 27, 2026)
        off_bands = {b["band"].lower() for b in rq.get("blocked_bands", [])}
        try:
            queued = {q["videoId"]: q["band"] for q in json.load(open(os.path.join("rotator", "add_queue.json"), encoding="utf-8")).get("songs", [])
                      if q.get("videoId") and q.get("band")}
        except (OSError, ValueError):
            queued = {}
        try:   # the owner's view names the real channel ("Jinjer - Topic") where the public view says "Release"
            own_ch = {o["v"]: o.get("c", "") for o in json.load(open(os.path.join("rotator", "playlist_items.json"), encoding="utf-8")).get("songs", [])}
        except (OSError, ValueError, KeyError, TypeError):
            own_ch = {}
        for x in raw:
            name = band_for(x["t"], x["c"])
            if name in PLACEHOLDERS:
                name = queued.get(x["v"]) or name
            fixed_title = None
            if x["v"] in VIDEO_BAND:
                name = VIDEO_BAND[x["v"]]
                if isinstance(name, tuple):
                    name, fixed_title = name
            if name in PLACEHOLDERS and own_ch.get(x["v"]) and band_for(x["t"], own_ch[x["v"]]) not in PLACEHOLDERS:
                name = band_for(x["t"], own_ch[x["v"]])
            if x["v"] in off_vids or name.lower() in off_bands:
                continue
            entry = {"v": x["v"], "t": fixed_title or clean_song(x["t"], name), "n": name, "b": slug(name)}
            d = x.get("d") or old_len.get(x["v"], 0)
            if d:
                entry["d"] = d   # length in seconds (shows skip songs over MAX_SHOW_SECONDS)
            catalog.append(entry)
        save("catalog.json", catalog)
    else:
        catalog = old
    # Classical/jazz ("roots", saved for a future show idea) stay off the site and out of shows:
    # they go to show/roots.json instead of the catalog.
    try:
        import importlib.util as _u
        _sp = _u.spec_from_file_location("bandinfo", os.path.join("scripts", "bandinfo.py"))
        _bi = _u.module_from_spec(_sp)
        _sp.loader.exec_module(_bi)
        roots_names = {n for n, v in _bi.B.items() if len(v) > 3 and v[3] in ROOTS_GENRES}
    except Exception:
        roots_names = set()
    roots_names |= {v.get("name") for v in load("bands.json", {}).values() if v.get("genre") in ROOTS_GENRES}
    roots = {x["v"]: x for x in load("roots.json", [])}
    for x in catalog:
        if x["n"] in roots_names:
            roots[x["v"]] = x
    catalog = [x for x in catalog if x["n"] not in roots_names and x["v"] not in roots]
    save("catalog.json", catalog)
    save("roots.json", list(roots.values()))
    if roots:
        print(f"Roots songs kept off the site and shows: {len(roots)}")
    if not catalog:
        print("No catalog yet; nothing to plan")
        return

    # 2. Band directory (keep everything Heavy or Claude already filled in)
    bands = load("bands.json", {})
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("bandinfo", os.path.join("scripts", "bandinfo.py"))
        info = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(info)
        known = info.B
    except Exception:
        known = {}
    counts = {}
    for s in catalog:
        counts[s["b"]] = counts.get(s["b"], 0) + 1
        if s["b"] not in bands:
            city, region, country, genre = known.get(s["n"], ("", "", "", ""))
            bands[s["b"]] = {"name": s["n"], "city": city, "region": region, "country": country,
                             "genre": genre, "unsigned": False, "links": {}, "bio": ""}
        else:
            kn = known.get(bands[s["b"]].get("name", s["n"]))
            if kn:
                for f, val in zip(("city", "region", "country", "genre"), kn):
                    if not bands[s["b"]].get(f):
                        bands[s["b"]][f] = val
    for b in bands:
        bands[b]["songs"] = counts.get(b, 0)
    save("bands.json", bands)

    # 3. Plan episodes to keep the buffer full
    state = load("state.json", {"band_cycle": [], "songs": {}, "unsigned_cycle": [], "episodes": []})
    eps = state["episodes"]
    try:   # classical songs already taken off the playlist (rotator/roots_pending.json) leave the planned shows too
        moved = {x.get("v") for x in json.load(open(os.path.join("rotator", "roots_pending.json"), encoding="utf-8")).get("songs", [])}
    except (OSError, ValueError):
        moved = set()
    # HeavyMusix Picks (Heavy, Dec 24, 2026: "I can have my own picks of songs I like which, would be the radio shows"):
    # the 24/7 radio plays Heavy's picks AND the most-streamed hits the robot adds (rotator/auto_hits.py, status
    # "hit_added" in add_queue.json); the Radio Show is built from his picks only.
    try:
        hits = {q.get("videoId") for q in json.load(open(os.path.join("rotator", "add_queue.json"), encoding="utf-8")).get("songs", [])
                if q.get("status") == "hit_added"}
    except (OSError, ValueError):
        hits = set()
    # Heavy, Dec 24, 2026 (later): "if I love, like that's my picks we use for the shows". His Picks = songs he rated
    # Love or Good in the daily song check (rotator/song_check.json) plus songs he ordered added himself
    # (rotator/owner_adds.json). Until there are 40 of those, the show also uses the rest of the radio minus the hits.
    # Unsigned signed-up bands and the Roots song are added to every show by the steps below, as before.
    try:
        rated = json.load(open(os.path.join("rotator", "song_check.json"), encoding="utf-8")).get("ratings", {})
        liked = {v for v, r in rated.items() if r.get("r") in ("love", "good")}
    except (OSError, ValueError):
        liked = set()
    try:
        liked |= {o.get("videoId") for o in json.load(open(os.path.join("rotator", "owner_adds.json"), encoding="utf-8"))}
    except (OSError, ValueError):
        pass
    picks = [x for x in catalog if x["v"] in liked]
    if len(picks) < 40:
        picks = [x for x in catalog if x["v"] not in hits or x["v"] in liked] or catalog
    print(f"Show songs: {len(picks)} ({len(liked)} of Heavy's Picks rated or added)")
    swap_roots(eps, picks, bands, state, rng, set(roots) | moved)
    swap_long(eps, picks, bands, rng)
    waiting = [e for e in eps if e["status"] != "live"]
    while len(waiting) < BUFFER:
        n = (eps[-1]["n"] + 1) if eps else 1
        e = plan_episode(n, picks, bands, state, rng)
        eps.append(e)
        waiting.append(e)
        print(f"Planned episode {n}")

    # 4. Find Heavy's uploaded DJ clips
    try:
        uploads = channel_uploads()
    except Exception as e:
        print(f"Could not read channel uploads ({e})")
        uploads = []
    found = {}
    for u in uploads:
        m = re.search(r"E(\d{3})-(\d{2})", u["t"])
        if m:
            found[f"E{m.group(1)}-{m.group(2)}"] = u["v"]
    # Heavy's talk breaks live on heavymusix.com (owner, Dec 20, 2026: "Songs play on yt but the dj from the site"):
    # an audio file named by its code in show/clips/ (E001-01.mp3, .m4a or .ogg) wins over a YouTube upload.
    audio = {}
    clip_dir = os.path.join(DIR, "clips")
    if os.path.isdir(clip_dir):
        for f in sorted(os.listdir(clip_dir)):
            m = re.match(r"(E\d{3}-\d{2})\.(mp3|m4a|ogg)$", f, re.I)
            if m:
                audio[m.group(1).upper()] = f"{DIR}/clips/{f}"
    print(f"DJ clips found: {len(found)} on YouTube, {len(audio)} on the site")

    # 5. Ready / release (one episode a week; first one the day it is ready)
    last_live = max((dt.date.fromisoformat(e["live"]) for e in eps if e.get("live")), default=None)
    for e in eps:
        for c in e["clips"]:
            if c["code"] in audio:
                c["a"] = audio[c["code"]]
                c.pop("v", None)
            elif c["code"] in found:
                c["v"] = found[c["code"]]
        have = sum(1 for c in e["clips"] if c.get("a") or c.get("v"))
        e["clips_done"], e["clips_total"] = have, len(e["clips"])
        if e["status"] == "live":
            continue
        if have == len(e["clips"]):
            e["status"] = "ready"
            due = today if last_live is None else last_live + dt.timedelta(days=RELEASE_GAP_DAYS)
            prev = [x for x in eps if x["n"] < e["n"]]
            if LAUNCHED and all(x["status"] == "live" for x in prev) and today >= due:
                e["status"] = "live"
                e["live"] = today.isoformat()
                last_live = today
                print(f"Episode {e['n']} is now LIVE")
        else:
            e["status"] = "needs_voice"
    save("state.json", state)

    # Public file for the website and the script writer
    pub = []
    for e in eps:
        item = {"n": e["n"], "title": e["title"], "status": e["status"], "live": e.get("live"),
                "clips_done": e["clips_done"], "clips_total": e["clips_total"],
                "songs": e["songs"], "clips": [{"code": c["code"], "role": c["role"]} for c in e["clips"]]}
        if e["status"] == "live":
            vmap = {c["code"]: ({"a": c["a"]} if c.get("a") else c.get("v")) for c in e["clips"]}
            item["play"] = [vmap[s["clip"]] if "clip" in s else s["song"] for s in e["seq"]]
        pub.append(item)
    ready_ahead = sum(1 for e in eps if e["status"] == "ready")
    save("episodes.json", {"updated": dt.datetime.now(AZ).isoformat(timespec="minutes"),
                           "playlist": PLAYLIST, "ready_ahead": ready_ahead, "episodes": pub})
    print(f"Done. Live: {sum(1 for e in eps if e['status']=='live')}, ready ahead: {ready_ahead}")


if __name__ == "__main__":
    main()
