#!/usr/bin/env python3
"""
Playlist Rotator for YouTube Music  -  version 4 (30-song band spacing across the WHOLE playlist)

Owner's rules (Nov 26-27, 2026):
  * The same band never plays within 30 songs of itself ANYWHERE in the playlist, including
    the seam where the 24/7 stream loops from the bottom back to the top. The robot aims for
    33 apart, for a safety margin.
  * Bands with too many songs for a 30-song gap (e.g. Jinjer, Job For A Cowboy, Megadeth in a
    ~750-song list) keep ALL their songs and are spread as far apart as the playlist length allows.
  * FRESH songs (added in the last 14 days) stay as near the top 50 as the spacing rule allows.
  * The robot never adds songs to HeavyMusix Radio and never removes anything, with ONE
    exception: a one-time duplicate cleanup (owner, Nov 27, 2026: "Delete duplicates and spread
    as far apart as possible"). It deletes extra copies of the same band + same song (different
    videos of one song, or the same video twice), keeps one copy, writes what it removed to
    removed_duplicates.json, then switches itself off for good.

Each run, inside YouTube's daily limit (about 180 changes):
  0. top refresh (owner, Dec 7, 2026): the songs in the first 60 spots trade places with songs
     from deeper in the list (longest wait first), only where both still keep the band rule, so
     the playlist looks and sounds new every day; about 2 moves per trade;
  1. (only until it is done) the one-time duplicate cleanup, deletions first;
  2. checks the whole playlist and repairs it top first: songs that sit too close to the same
     band are moved down, the next song that fits moves up;
  3. once the rule holds everywhere, it reshuffles one block of songs among themselves (a new
     block each day, top to bottom, then round again) so the radio stays fresh, and only keeps
     a reshuffle that still passes the rule, so nothing below gets bunched.
  Dec 12, 2026: on days the full plan in step 2 can't finish inside the daily limit (a third
  of the playlist belongs to 7 bands, so it usually can't), it is skipped: half-done, its
  top-down moves shifted every song below them and left those bands back to back. Instead the
  day goes to (a) fresh songs moved up one move each, (b) the quick repair, and (c) the swap
  repair, where two songs trade places so nothing else moves. Every move is a finished
  improvement, so the spacing only ever gets better from day to day.
The run log shows a rule check (repeats closer than 30, and the worst bands) before and after.

Usage:
  python playlist_rotator.py            preview only, changes nothing
  python playlist_rotator.py --apply    really change the playlist on YouTube
Options:
  --budget N   max YouTube changes per run (default 180)
  --reset      forget which songs are new
"""
import argparse, datetime, json, os, random, re, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
MEMORY = os.path.join(HERE, "rotator_memory.json")       # which songs are new, where the block reshuffle is
OVERRIDES = os.path.join(HERE, "artists.json")           # {"videoId": "Artist"} fixes, always win
DUPES = os.path.join(HERE, "removed_duplicates.json")    # the one-time duplicate cleanup: switch + record
BANDS_FILE = os.path.join(HERE, "..", "show", "bands.json")  # the Radio Show builder's band list
SHOW_PY = os.path.join(HERE, "..", "scripts", "show.py")     # its channel-name fixes (ALIASES, UPLOADERS)
SECRETS = os.path.join(HERE, "client_secret.json")
TOKEN = os.path.join(HERE, "token.json")
LINK_FILE = os.path.join(HERE, "playlist.txt")
LOG_FILE = os.path.join(HERE, "rotator_log.txt")
SCOPES = ["https://www.googleapis.com/auth/youtube"]

RULE = 30          # owner's rule: a band never within 30 songs of itself
TARGET = 33        # what the robot aims for (safety margin)
URGENT = 1         # a crowded band gets pulled up when it has this little room left
BLOCK = 150        # songs reshuffled among themselves per run once the rule holds
FRESH_DAYS = 14    # how long a newly added song stays near the top
FRESH_TOP = 50     # ...within this many top spots (as far as the spacing rule allows)
FRESH_MAX = 25     # at most this many fresh songs pinned at once (newest first)
TOP_REFRESH = 60   # every day songs trade into the first 60 spots (about 2 moves each, at most half the day)
DUPE_MAX = 60      # safety: if the cleanup ever finds more than this, it deletes nothing and asks
GONE = ("Deleted video", "Private video")


# ------------------------------------------------------------ name matching
def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _show_tables():
    """ALIASES and UPLOADERS from scripts/show.py, read as text (never run). Empty if missing."""
    out = {"ALIASES": {}, "UPLOADERS": set()}
    try:
        import ast
        tree = ast.parse(open(SHOW_PY, encoding="utf-8").read())
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", "") in out:
                out[node.targets[0].id] = ast.literal_eval(node.value)
    except Exception:
        pass
    return out


_T = _show_tables()
ALIASES = dict(_T["ALIASES"])
LABELS = {  # label and aggregator channels: the band comes from the video title
    "napalm records", "nuclear blast", "nuclear blast records", "nuclear blast america", "century media records",
    "metal blade records", "prosthetic records", "season of mist", "relapse records", "spinefarm records",
    "sumerian records", "roadrunner records", "epitaph records", "fearless records", "solid state records",
    "rise records", "unfd", "sharptone records", "pure noise records", "mnrk heavy", "eone heavy", "earache records",
    "peaceville records", "svart records", "dark descent records", "20 buck spin", "profound lore records",
    "willowtip records", "unique leader records", "transcending obscurity", "listenable records", "agonia records",
    "inside out music", "insideoutmusictv", "frontiers music srl", "afm records", "massacre records", "steamhammer",
    "spv", "reigning phoenix music", "atomic fire records", "candlelight records", "candlelight", "osmose productions",
    "hammerheart records", "black lion records", "m-theory audio", "silver lining music", "better noise music",
    "eleven seven music", "cleopatra records", "magnetic eye records", "argonauta records", "debemur morti",
    "debemur morti productions", "les acteurs de l'ombre", "pelagic records", "metal injection", "metalsucks",
    "metal hammer", "revolver", "loudwire", "decibel magazine", "no clean singing", "brutal assault",
    "bloodblast distribution", "blood blast distribution", "metalsinpantalones", "agnt thrasher", "ola englund",
    "banger tv", "bangertv", "the pit", "metal archives", "metalheads", "thrash metal", "death metal",
}
LABELS |= {u.lower() for u in _T["UPLOADERS"]}
FAN_CHANNELS = {"metalsinpantalones", "agnt thrasher", "ola englund", "metal archives", "metalheads",
                "thrash metal", "death metal", "the pit", "banger tv", "bangertv"}
FEAT = re.compile(r"\s*[\(\[]?\s*\b(feat\.?|ft\.?|featuring)\s.*$", re.I)


def plain(s):
    """lower case, no accents, & -> and."""
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace("&", " and ").replace("’", "'")


def band_key(name):
    """Matching key for a band: ignores case, accents, punctuation, 'The', '- Topic', 'VEVO',
    'Official', 'feat.', spaces, and a trailing 'Band' / 'Metal Band'."""
    s = ALIASES.get((name or "").strip(), name or "")
    s = FEAT.sub("", s)
    s = re.sub(r"\s*-\s*topic\s*$", "", s, flags=re.I)
    s = plain(s)
    s = re.sub(r"vevo\s*$", "", s)
    s = re.sub(r"\bofficial\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s).strip()
    s = re.sub(r"^the\s+", "", s)
    s = re.sub(r"\s+(metal band|band)$", "", s) if len(s.split()) > 1 else s
    k = s.replace(" ", "")
    for w in ("official",):
        if k.startswith(w) and len(k) > len(w) + 2:
            k = k[len(w):]
        if k.endswith(w) and len(k) > len(w) + 2:
            k = k[:-len(w)]
    return k


def clean_artist(name):
    name = ALIASES.get((name or "").strip(), name or "")
    name = FEAT.sub("", name.strip())
    name = re.sub(r"\s*-\s*Topic$", "", name, flags=re.I)
    name = re.sub(r"\s*VEVO$", "", name)
    return name.strip(" \"'“”") or name


def _known_bands():
    out = {}
    for v in load_json(BANDS_FILE, {}).values():
        n = (v or {}).get("name") if isinstance(v, dict) else None
        if n and len(band_key(n)) >= 3:
            out[band_key(n)] = n
    for a, n in ALIASES.items():
        out.setdefault(band_key(n), n)
    return out


KNOWN = _known_bands()


def is_label(channel):
    c = plain(re.sub(r"\s*-\s*Topic$", "", channel or "", flags=re.I)).strip()
    if c in LABELS:
        return True
    return bool(re.search(r"\b(records|recordings|music group|entertainment|productions)\b", c))


DASH = re.compile(r"\s[-–—]\s")


def split_title(title):
    """(left part, rest) of 'Band - Song', or 'BAND "Song"', else (None, title)."""
    t = re.sub(r"\s*[|｜].*$", "", title or "").strip()
    m = DASH.search(t)
    if m and m.start() > 0:
        return t[:m.start()].strip(), t[m.end():].strip()
    m = re.match(r'^\s*([^"“]{2,}?)\s+["“](.+?)["”]', t)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return None, t


def guess_artist(title, channel, override=None):
    """Returns (artist, certain). Your fix > '- Topic' channel > title on label channels >
    title/channel, checked against the Radio Show builder's band list."""
    if override:
        return override, True
    channel = channel or ""
    if re.search(r"-\s*Topic$", channel, re.I) and not is_label(channel):
        return clean_artist(channel), True
    left, _ = split_title(title)
    if is_label(channel) or not channel:
        if left:
            k = band_key(left)
            return KNOWN.get(k, clean_artist(left)), True
        tk = band_key(title)
        for k in sorted(KNOWN, key=len, reverse=True):          # 'JINJER Pisces' style titles
            if len(k) >= 4 and tk.startswith(k):
                return KNOWN[k], True
        return (clean_artist(channel), False) if channel else ("Unknown", False)
    ck = band_key(channel)
    if left:
        lk = band_key(left)
        if lk == ck:
            return KNOWN.get(ck, clean_artist(channel)), True
        if lk in KNOWN:
            return KNOWN[lk], True
        if ck in KNOWN:                                         # band channel, 'Song - Official Video'
            return KNOWN[ck], True
        return clean_artist(left), True
    return KNOWN.get(ck, clean_artist(channel)), ck in KNOWN


# Tags that don't make a different recording. Anything with 'live' in it always stays (a live
# version is a different track), and so does anything not listed here (acoustic, demo, remix...).
NOISE_WORDS = re.compile(
    r"\b(official|video|videoclip|clip|lyrics?|audio|visuali[sz]er|hd|hq|4k|1080p|explicit|uncensored|"
    r"remaster(ed)?|\d{4}\s+remix|remixed|full song|premiere|single|stream|album track|bonus track|from the album)\b", re.I)
BRACKETS = re.compile(r"\s*[\(\[\{]([^\)\]\}]*)[\)\]\}]")


def song_name(title, artist):
    """The song part of a title with tags like (Official Video), [HD], (2004 Remaster) removed."""
    left, rest = split_title(title)
    t = rest if left is not None and band_key(left) == band_key(artist) else (title or "")
    t = re.sub(r"\s*[|｜].*$", "", t)
    if band_key(t[:len(artist)]) == band_key(artist) and len(t) > len(artist) + 1:
        t = t[len(artist):].lstrip(" -–—:")                        # 'JINJER Pisces'
    t = BRACKETS.sub(lambda m: "" if NOISE_WORDS.search(m.group(1)) and not re.search(r"\blive\b", m.group(1), re.I)
                     else m.group(0), t)
    parts = DASH.split(t)                                       # 'Song - Official Music Video'
    t = parts[0] + "".join(" - " + p for p in parts[1:]
                           if not (NOISE_WORDS.search(p) and not re.search(r"\blive\b", p, re.I)))
    return t.strip(" \"'“”").strip() or (title or "")


def song_key(name):
    return re.sub(r"[^a-z0-9]+", "", plain(name))


def loose_song_key(name):
    """Looser: drops every bracket and 'feat.' part. Only used to LIST possible duplicates."""
    t = BRACKETS.sub("", name)
    t = FEAT.sub("", t)
    return song_key(t)


class Song:
    def __init__(self, item_id, video_id, title, channel, override=None, playable=True):
        self.id = item_id
        self.video_id = video_id
        self.raw_title = title or ""
        self.channel = channel or ""
        self.playable = playable
        self.artist, self.certain = guess_artist(title, channel, override)
        self.key = band_key(self.artist) or plain(self.artist)
        self.title = song_name(title, self.artist)
        self.song = song_key(self.title)

    def official(self):
        """0 = the band's own channel, its '- Topic' audio or a label; 1 = a fan or other upload."""
        c = self.channel
        if re.search(r"-\s*Topic$", c, re.I) or band_key(c) == self.key:
            return 0
        if is_label(c) and plain(c).strip() not in FAN_CHANNELS:
            return 0
        return 1


# ------------------------------------------------------------ the spacing rule
def max_gap(count, length):
    """The widest spacing (songs in between) a band with `count` songs can get in a looping
    playlist of `length` songs."""
    return length - 1 if count <= 1 else max(0, length // count - 1)


def band_gaps(songs, target=TARGET):
    counts = {}
    for s in songs:
        counts[s.key] = counts.get(s.key, 0) + 1
    n = len(songs)
    return {k: min(target, max_gap(c, n)) for k, c in counts.items()}, counts


def repeats(order):
    """Every pair of back-to-back plays of the same band, incl. the loop from bottom to top:
    (band key, songs in between, position of the second play)."""
    n, pos = len(order), {}
    for i, s in enumerate(order):
        pos.setdefault(s.key, []).append(i)
    out = []
    for k, ps in pos.items():
        if len(ps) < 2:
            continue
        for a, b in zip(ps, ps[1:]):
            out.append((k, b - a - 1, b))
        out.append((k, n - ps[-1] - 1 + ps[0], ps[0]))          # the seam
    return out


def rule_report(order, rule=RULE):
    """Counts repeats closer than `rule`. 'avoidable' = those from bands that have room for a
    `rule` gap; crowded bands (too many songs for it) are listed with the widest spacing their
    song count allows."""
    gaps, counts = band_gaps(order, rule)
    names = {}
    for s in order:
        names.setdefault(s.key, s.artist)
    close, avoidable, per = 0, 0, {}
    for k, d, _ in repeats(order):
        if d < rule:
            close += 1
            m = max_gap(counts[k], len(order))
            p = per.setdefault(k, [0, d, counts[k], m])
            p[0] += 1
            p[1] = min(p[1], d)
            if m >= rule:
                avoidable += 1
    worst = sorted(per.items(), key=lambda kv: (kv[1][3] < rule, kv[1][1] - min(kv[1][3], rule), -kv[1][0]))
    return {"close": close, "avoidable": avoidable,
            "worst": [(names[k], c, d, n, m) for k, (c, d, n, m) in worst]}


def print_report(label, rep, top=12):
    print(f"Rule check {label}: {rep['close']} band repeat(s) closer than {RULE} songs; "
          f"{rep['avoidable']} of them from bands that have room for {RULE} (the rest are from bands "
          f"with too many songs for a {RULE}-song gap).")
    for name, c, d, n, m in rep["worst"][:top]:
        extra = f" ({n} songs: the most possible is {m})" if m < RULE else ""
        print(f"   {name}: {c} close repeat(s), closest {d} songs apart{extra}")


def _ok_at(order, i, gaps):
    """Is the song at i far enough from its band's other songs (incl. the loop)?"""
    n, k = len(order), order[i].key
    g = min(gaps.get(k, 0), n - 1)
    for d in range(1, g + 1):
        if order[(i + d) % n].key == k or order[(i - d) % n].key == k:
            return False
    return True


def polish(order, gaps, fixed):
    """Last touch: a song still too close to its band swaps with another song where both fit.
    Songs of crowded bands (fixed spots) never move here."""
    order = list(order)
    n = len(order)
    for _ in range(3):
        bad = [i for i in range(n) if order[i].key not in fixed and not _ok_at(order, i, gaps)]
        if not bad:
            break
        for i in bad:
            if _ok_at(order, i, gaps):
                continue
            for j in sorted(range(n), key=lambda j: abs(j - i)):
                if j == i or order[j].key in fixed or order[j].key == order[i].key:
                    continue
                order[i], order[j] = order[j], order[i]
                if _ok_at(order, i, gaps) and _ok_at(order, j, gaps):
                    break
                order[i], order[j] = order[j], order[i]
    return order


def crowded(counts, n, target=TARGET):
    """Bands with too many songs to be spaced `target` apart with room to spare. They get
    evenly spread fixed spots (as far apart as the playlist length allows)."""
    return {k for k, c in counts.items() if c >= 2 and c * (target + 1) * 1.5 > n}


def _slots(n, c, offset):
    step = n / c
    return [int(offset + j * step) % n for j in range(c)]


def space_out(seq, gaps, wrap=True, offsets=None):
    """Keeps `seq` in order as much as possible while spacing each band at least gaps[band]
    songs apart (incl. the loop from bottom to top).
      * Crowded bands (too many songs for the target gap) get evenly spaced spots first, each
        band's songs in the order they come in `seq`; offsets[band] keeps a band's spots the
        same from day to day (filled in when missing).
      * Every other song keeps its order; one that would land too close to its band waits and
        the next song that fits moves up. Never fails: if nothing fits, the band heard longest
        ago goes next."""
    n = len(seq)
    if offsets is None:
        offsets = {}
    counts, where = {}, {}
    for i, s in enumerate(seq):
        counts[s.key] = counts.get(s.key, 0) + 1
        where.setdefault(s.key, []).append(i)
    big = crowded(counts, n)
    out = [None] * n
    for k in sorted(big, key=lambda k: (-counts[k], k)):
        c, step = counts[k], n / counts[k]
        off = offsets.get(k)
        if not isinstance(off, int) or not 0 <= off < step:
            best = None
            for o in range(max(1, int(step))):          # clear of other crowded bands, then the
                sl = _slots(n, c, o)                     # offset closest to where the songs are now
                clash = sum(1 for q in sl for x in (q - 1, q, q + 1) if 0 <= x < n and out[x] is not None)
                cost = clash * n * c + sum(abs(a - b) for a, b in zip(sl, where[k]))
                if best is None or cost < best[0]:
                    best = (cost, o)
            off = best[1]
        offsets[k] = off
        spots = []
        for q in _slots(n, c, off):
            for d in range(n):                          # nearest free spot (other crowded bands)
                hit = next((x for x in (q + d, q - d) if 0 <= x < n and out[x] is None and x not in spots), None)
                if hit is not None:
                    spots.append(hit)
                    break
        for p, i in zip(sorted(spots), where[k]):      # the band's songs keep their order
            out[p] = seq[i]
    rest = [s for s in seq if s.key not in big]
    rem = {}
    for s in rest:
        rem[s.key] = rem.get(s.key, 0) + 1
    free = [p for p in range(n) if out[p] is None]
    last, first = {}, {}
    for p in free:
        left = n - p

        def fits(k):
            g = gaps.get(k, 0)
            if k in last and p - last[k] - 1 < g:
                return False
            if wrap and k in first and (n - 1 - p) + first[k] < g:
                return False
            return True

        pick = None
        urgent = sorted((left - ((r - 1) * (gaps.get(k, 0) + 1) + 1), k) for k, r in rem.items() if r > 0)
        urgent = [x for x in urgent if x[0] <= URGENT and fits(x[1])]
        if urgent:
            k = urgent[0][1]
            pick = next(i for i, s in enumerate(rest) if s.key == k)
        else:
            pick = next((i for i, s in enumerate(rest) if fits(s.key)), None)
        if pick is None:                                # nothing fits: least-bad choice
            pick = max(range(len(rest)), key=lambda i: (p - last.get(rest[i].key, -10 ** 6), -i))
        s = rest.pop(pick)
        out[p] = s
        rem[s.key] -= 1
        last[s.key] = p
        first.setdefault(s.key, p)
    return polish(out, gaps, big)


def pin_fresh(order, fresh, top=FRESH_TOP):
    """Puts fresh songs (newest first) in evenly spread spots in the top `top` of the order;
    space_out() then lets any that would land too close to their band slide down."""
    if not fresh:
        return list(order)
    ids = {s.id for s in fresh}
    out = [s for s in order if s.id not in ids]
    step = top / len(fresh)
    for i, s in enumerate(fresh):
        out.insert(min(int(i * step) + 1, len(out)), s)
    return out


def count_moves(current_ids, target_ids):
    """How many YouTube moves apply_moves() needs to turn current into target (top down)."""
    cur, moves = list(current_ids), 0
    for pos, i in enumerate(target_ids):
        if cur[pos] != i:
            moves += 1
            cur.remove(i)
            cur.insert(pos, i)
    return moves


def top_refresh(target, fresh, topped, rng, size=TOP_REFRESH):
    """Daily top refresh (owner, Dec 7, 2026: the playlist 'looks the same for days').
    The first `size` spots of the planned order get new songs: each non-fresh song there TRADES
    places with a song from deeper in the list, so no other song moves and every gap stays the
    same (two YouTube moves per trade). Songs that have waited longest since their last turn on
    top go first (never-topped first, random among ties). A trade is made only if both songs
    keep the 30-song band rule in their new spots (incl. the loop seam); bands with too many
    songs for the rule keep their fixed, evenly spread spots and never trade.
    Returns ([(top spot, deep spot, song brought up)], the refreshed order)."""
    n = len(target)
    if size <= 0 or n < size * 3:
        return [], target
    gaps, _ = band_gaps(target)
    counts = {}
    for s in target:
        counts[s.key] = counts.get(s.key, 0) + 1
    big = crowded(counts, n)
    fresh_ids = {s.id for s in fresh}
    order = list(target)
    deep = [q for q in range(size * 2, n) if order[q].id not in fresh_ids and order[q].key not in big]
    rng.shuffle(deep)
    deep.sort(key=lambda q: topped.get(order[q].id, ""))
    used, picks = set(), []
    for p in range(size):
        if order[p].id in fresh_ids or order[p].key in big:
            continue
        for q in deep:
            if q in used:
                continue
            order[p], order[q] = order[q], order[p]
            if _ok_at(order, p, gaps) and _ok_at(order, q, gaps):
                used.add(q)
                picks.append((p, q, order[p]))
                break
            order[p], order[q] = order[q], order[p]
    return picks, order


def plan(playable, fresh, block_start, budget, rng, offsets=None):
    """The order to aim for: the current order repaired for spacing (fresh songs pinned near the
    top). If that needs no moves, one block is reshuffled among themselves instead, kept only
    if the result still passes the rule. Returns (target, block (start, size) or None)."""
    gaps, _ = band_gaps(playable)
    offsets = {} if offsets is None else offsets
    target = space_out(pin_fresh(playable, fresh), gaps, offsets=offsets)
    ids = [s.id for s in playable]
    if count_moves(ids, [s.id for s in target]) or len(playable) < 3 or budget < 2:
        return target, None
    base = rule_report(target)
    n = len(playable)
    start = block_start if 0 <= block_start < n else 0
    size = min(BLOCK, budget, n - start)
    for _ in range(8):
        if size < 2:
            break
        block = playable[start:start + size]
        rng.shuffle(block)
        cand = space_out(pin_fresh(playable[:start] + block + playable[start + size:], fresh), gaps,
                         offsets=dict(offsets))
        rep = rule_report(cand)
        m = count_moves(ids, [s.id for s in cand])
        if rep["avoidable"] <= base["avoidable"] and rep["close"] <= base["close"] and m <= budget:
            return cand, (start, size)
        size = int(size * 0.7)
    return target, None



# ------------------------------------------------------------ quick repair (owner, Dec 9, 2026)
REPAIR_REACH = 900   # how far (songs) a song may be moved to find it a better spot (whole playlist)
REPAIR_SECONDS = 45  # time limit per run for the search (the YouTube moves come after)

def repair_moves(order, gaps, budget, reach=REPAIR_REACH):
    """Fixes the spacing rule with as FEW YouTube moves as possible: each move picks up ONE song
    that sits too close to its band and drops it in the nearest spot where it fits, and is kept
    only if the playlist ends up with fewer rule breaks than before. Unlike the full plan (which
    can need 500+ moves and changes every day, so it never finished inside YouTube's daily
    limit), every single move here is a finished improvement.
    Returns ([(song, new position)], the order after those moves)."""
    order, n, moves = list(order), len(order), []
    if n < 3:
        return moves, order
    span = min(max(list(gaps.values()) + [0]), n - 1) + 1

    def short(key_at, i):
        """How many songs too close the song at i is to its band (0 = fine). Breaks by bands that
        have room for the full 30-song gap weigh 10x, so they get fixed first; bands with too many
        songs for it may end up one song short of their widest spacing to make room."""
        k = key_at(i)
        g = min(gaps.get(k, 0), n - 1)
        for d in range(1, g + 1):
            if key_at((i + d) % n) == k or key_at((i - d) % n) == k:
                return (g - d + 1) * (10 if g >= RULE else 1)
        return 0

    tried, t0 = set(), time.time()
    while len(moves) < budget and time.time() - t0 < REPAIR_SECONDS:
        old_key = lambda x: order[x].key
        offenders = sorted((i for i in range(n) if order[i].id not in tried and short(old_key, i)),
                           key=lambda i: -short(old_key, i))          # worst first
        if not offenders:
            break
        i = offenders[0]
        s = order[i]
        base = order[:i] + order[i + 1:]
        g = min(gaps.get(s.key, 0), n - 1)
        done = False
        for d in range(1, reach + 1):
            for j in (i - d, i + d):
                if not 0 <= j < n:
                    continue
                # would s fit at j? (base[j-g..j-1] are the songs before it, base[j..j+g-1] after)
                if any(base[(j + e) % (n - 1)].key == s.key for e in range(-g, g)):
                    continue

                def to_new(k, i=i, j=j):            # old position -> position after the move
                    if k == i:
                        return j
                    if i < k <= j:
                        return k - 1
                    if j <= k < i:
                        return k + 1
                    return k

                def to_old(k, i=i, j=j):            # position after the move -> old position
                    if k == j:
                        return i
                    if i <= k < j:
                        return k + 1
                    if j < k <= i:
                        return k - 1
                    return k

                new_key = lambda x: order[to_old(x)].key
                olds = {(c + e) % n for c in (i, j) for e in range(-span, span + 1)}
                olds |= {to_old((c + e) % n) for c in (i, j) for e in range(-span, span + 1)}
                before = sum(short(old_key, k) for k in olds)
                after = sum(short(new_key, to_new(k)) for k in olds)
                if after < before:
                    order, done = base[:j] + [s] + base[j:], True
                    moves.append((s, j))
                    break
            if done:
                break
        if not done:
            tried.add(s.id)          # no better spot anywhere: leave this one for another day
    return moves, order


def swap_repair(order, gaps, budget, seconds=None, keep=()):
    """Dec 12, 2026: fixes what single moves can't (bands with many songs that sit back to back):
    two songs TRADE places, so no other song moves and no gap anywhere else changes. A trade is
    kept only if the rule breaks around both spots go down. Bands with too many songs for the
    30-song gap get as close to their widest possible spacing as trades allow. 2 YouTube moves
    per trade. Returns ([(item id going down, item id coming up)], the order after the trades)."""
    order, n, trades = list(order), len(order), []
    if n < 3:
        return trades, order
    seconds = REPAIR_SECONDS if seconds is None else seconds
    G = lambda k: min(gaps.get(k, 0), n - 1)

    def near(i, k, skip=None):
        """Songs between the spot i and the nearest other song of band k (up to its gap)."""
        for d in range(1, G(k) + 1):
            for x in ((i + d) % n, (i - d) % n):
                if x != skip and order[x].key == k:
                    return d - 1
        return G(k)

    def short(i):
        k = order[i].key
        g = G(k)
        miss = g - near(i, k)
        return miss * miss * (100 if g >= RULE else 1)

    tried, t0 = set(), time.time()
    while len(trades) * 2 + 2 <= budget and time.time() - t0 < seconds:
        bad = sorted((i for i in range(n) if order[i].id not in tried and short(i)), key=lambda i: -short(i))
        if not bad:
            break
        i = bad[0]
        k = order[i].key
        here = near(i, k)
        done = False
        for d in range(1, n):
            for j in (i - d, i + d):
                if not 0 <= j < n or order[j].key == k or order[j].id in keep:
                    continue                            # fresh songs stay put near the top
                if order[i].id in keep and j >= FRESH_TOP:
                    continue
                if near(j, k, skip=i) <= here:
                    continue                            # band k would be no better off at j
                m = order[j].key
                spots = {(c + e) % n for c in (i, j) for e in range(-max(G(k), G(m)), max(G(k), G(m)) + 1)}
                spots = [x for x in spots if order[x].key in (k, m)]
                before = sum(short(x) for x in spots)
                order[i], order[j] = order[j], order[i]
                after = sum(short(x) for x in spots)
                if after < before:
                    trades.append((order[j].id, order[i].id))   # (goes down to j, comes up to i)
                    done = True
                    break
                order[i], order[j] = order[j], order[i]
            if done:
                break
        if not done:
            tried.add(order[i].id)
    return trades, order

# ------------------------------------------------------------ variety (Heavy, Dec 30, 2026)
# "the playlist on yt plays like music together. A little variety would be nice to add so it's easier for the palate."
# Six in ten songs are from 2010 on, so the radio could play 10-17 newer songs in a row with no classic, and long stretches of
# lesser-known bands with no name a listener knows. Like a radio programmer's clock: no more than VARIETY_RUN newer songs in a
# row, and a well-known band at least every FAMOUS_RUN songs. Two songs trade places (nothing else moves) only when the band
# rule still holds at both spots. Internal only: the site never labels or sorts bands by genre or era.
# Later the same night, in his words: five to seven songs in a row were "really hardcore, like death metal"; "after two or three
# real hardcore songs, the brain needs a break, to be able to appreciate the next hardcore stuff". So the HARSH rule comes first:
# never more than HARSH_RUN of the harshest bands (death metal, grind, deathcore and the like) in a row, top of the list first.
HARSH_RUN = 2           # at most this many of the harshest songs in a row, then a break
VARIETY_RUN = 4         # at most this many songs from 2010 on in a row
FAMOUS_RUN = 6          # a well-known band at least every this many songs
VARIETY_MOVES = 60      # YouTube moves a day for variety (2 per trade)
SONGINFO = os.path.join(HERE, "..", "show", "songinfo.json")
BANDS = os.path.join(HERE, "..", "show", "bands.json")
HARSH_WORDS = re.compile(r"death|grind|deathcore|brutal|slam|extreme|black metal", re.I)   # read in a band's "genre"
# Bands with no "genre" in bands.json (or one that doesn't say it) that sound this harsh. Add new ones here.
HARSH_BANDS = (
    "Unburier", "Nuclear Remains", "Fulci", "Crucifyce", "Ingested", "200 Stab Wounds", "Inception (Brazil)", "At the Gates",
    "Memoriam", "Pestilence", "Synestia", "Narcotic Wasteland", "Monstrosity", "Necrot", "PeelingFlesh", "Entheos", "Vomitory",
    "Left to Suffer", "Nails", "Funeral Dancer", "Konvent", "Benighted", "Napalm Death", "Suicide Silence",
    "Slaughter To Prevail", "Paleface Swiss", "Allegaeon", "Converge", "Nervosa", "Rings of Saturn")


def _famous():
    try:
        src = open(os.path.join(HERE, "auto_hits.py"), encoding="utf-8").read()
        block = src[src.index("BIG_BANDS = ["):]
        block = block[:block.index("]")]
        return {band_key(n) or plain(n) for n in re.findall(r'"([^"]+)"', block)}
    except Exception:
        return set()


def _harsh():
    """Band keys that count as harsh: by the genre in bands.json, plus HARSH_BANDS."""
    keys = {band_key(n) for n in HARSH_BANDS}
    try:
        for b in load_json(BANDS, {}).values():
            if HARSH_WORDS.search(b.get("genre") or ""):
                keys.add(band_key(b.get("name")))
    except Exception:
        pass
    return keys


# (test, longest run allowed, weight): the harsh rule outweighs the other two
VARIETY_RULES = ((lambda f: f[2], HARSH_RUN, 20), (lambda f: f[0] == "new", VARIETY_RUN, 1), (lambda f: not f[1], FAMOUS_RUN, 1))


def flavors(order):
    """(era, famous, harsh) for each song: era 'new' (2010 on), 'mid' (1992-2009), 'old' (before 1992), None when unknown."""
    info, big, harsh = load_json(SONGINFO, {}), _famous(), _harsh()
    out = []
    for s in order:
        y = (info.get(s.video_id) or {}).get("y")
        era = None if not isinstance(y, int) else ("old" if y < 1992 else "mid" if y < 2010 else "new")
        out.append((era, s.key in big, s.key in harsh))
    return out


def sameness(fl):
    """How samey the order sounds: squared overshoot of every run past the limits in VARIETY_RULES (harsh songs weigh most),
    counted around the loop's seam too."""
    n, score = len(fl), 0
    for test, lim, weight in VARIETY_RULES:
        if n == 0 or all(test(f) for f in fl):
            continue
        start = next(i for i in range(n) if not test(fl[i]))
        run = 0
        for d in range(1, n + 1):
            if test(fl[(start + d) % n]):
                run += 1
            else:
                score += weight * max(0, run - lim) ** 2
                run = 0
    return score


def longest_runs(order):
    """Longest run of [harsh songs, newer songs, lesser-known bands]."""
    fl, best = flavors(order), [0, 0, 0]
    for k, (test, _, _) in enumerate(VARIETY_RULES):
        run = 0
        for f in fl + fl:
            run = run + 1 if test(f) else 0
            best[k] = max(best[k], min(run, len(fl)))
    return best


def variety_budget(budget, pairs):
    """Moves set aside for variety: up to half the day, less when many bands play back to back, but never under a third.
    Second look, Jan 1, 2027: with no floor, a few dozen new songs landing side by side (34 Job For A Cowboy songs) took the
    whole day, so on Dec 31 and Jan 1 not one harsh run was broken up, although Heavy asked for exactly that."""
    return max(0, budget // 3, min(VARIETY_MOVES, budget // 2, budget - 3 * pairs))


def variety_trades(order, gaps, budget, keep=(), seconds=90):
    """Trades that break up long same-sounding stretches. Returns ([(item going away, item coming in)], new order)."""
    order, n, trades = list(order), len(order), []
    if n < 20:
        return trades, order
    fl = flavors(order)
    score, t0, tried = sameness(fl), time.time(), set()

    def room(i):
        """Songs between spot i and its band's nearest other song (stops at the band's gap)."""
        k = order[i].key
        g = min(gaps.get(k, 0), n - 1)
        return next((d - 1 for d in range(1, g + 1) if order[(i + d) % n].key == k or order[(i - d) % n].key == k), g)

    while len(trades) * 2 + 2 <= budget and score > 0 and time.time() - t0 < seconds:
        # harsh runs first, from the top of the list down (that's where people press play): the song after HARSH_RUN goes out
        wi, i = None, 0
        while i < n and wi is None:
            if not fl[i][2]:
                i += 1
                continue
            e = i
            while e < n and fl[e][2]:
                e += 1
            if e - i > HARSH_RUN:
                spots = [min(i + HARSH_RUN, e - 1)] + list(range(i + 1, e)) + [i]
                wi = next((x for x in spots if order[x].id not in tried and order[x].id not in keep), None)
            i = e
        # then the middle of the longest other run
        worst = 0
        for test, lim, _ in (VARIETY_RULES[1:] if wi is None else ()):
            run = 0
            for i in range(n):
                run = run + 1 if test(fl[i]) else 0
                if run > lim and run > worst:
                    mid = i - run // 2
                    if order[mid].id not in tried and order[mid].id not in keep:
                        worst, wi = run, mid
        if wi is None:
            break
        i, best = wi, None
        for j in sorted(range(n), key=lambda x: -abs(x - wi)):   # far-away songs first, so the stretch they leave stays mixed
            if j == i or order[j].id in keep or order[j].key == order[i].key or fl[j] == fl[i]:
                continue
            was_i, was_j = room(i), room(j)
            order[i], order[j] = order[j], order[i]
            fl[i], fl[j] = fl[j], fl[i]
            # the band rule holds at both spots, or (bands with too many songs for it) neither song ends up closer than before
            ok = (_ok_at(order, i, gaps) or room(i) >= was_j) and (_ok_at(order, j, gaps) or room(j) >= was_i)
            new = sameness(fl) if ok else score
            order[i], order[j] = order[j], order[i]
            fl[i], fl[j] = fl[j], fl[i]
            if ok and new < score:
                best = (j, new)
                break
            if time.time() - t0 > seconds:
                break
        if best is None:
            tried.add(order[i].id)
            continue
        j, score = best
        trades.append((order[i].id, order[j].id))   # order[i] goes to j, order[j] comes to i
        order[i], order[j] = order[j], order[i]
        fl[i], fl[j] = fl[j], fl[i]
    return trades, order


def fresh_moves(order, fresh, gaps, top=FRESH_TOP):
    """Dec 12, 2026: brings fresh songs that are still deep in the list up into the top `top`
    with ONE move each (used on days the full plan can't finish), each to the spot nearest its
    evenly spread place where its band keeps the rule. Returns ([(song, new position)], order)."""
    order, n, moves = list(order), len(order), []
    if not fresh or n < 3:
        return moves, order
    step = top / len(fresh)
    for idx, s in enumerate(fresh):
        i = next((x for x, o in enumerate(order) if o.id == s.id), None)
        if i is None or i < top:
            continue
        base = order[:i] + order[i + 1:]
        g, m = min(gaps.get(s.key, 0), n - 1), len(base)
        want = min(int(idx * step) + 1, m)
        for j in sorted(range(min(top + 30, m + 1)), key=lambda j: abs(j - want)):
            if j >= i:
                continue                                 # only ever moves a fresh song UP
            if not any(base[(j + e) % m].key == s.key for e in range(-g, g)):
                order = base[:j] + [s] + base[j:]
                moves.append((s, j))
                break
    return moves, order


def do_single_moves(yt, playlist_id, raw_by_id, moves, apply):
    """Makes the repair moves on YouTube, one at a time. Returns (moves made, stop reason)."""
    made = 0
    for s, pos in moves:
        if apply:
            sn = raw_by_id[s.id]["snippet"]
            try:
                _retry(lambda: yt.playlistItems().update(part="snippet", body={
                    "id": s.id,
                    "snippet": {"playlistId": playlist_id,
                                "resourceId": sn["resourceId"],
                                "position": pos}}).execute())
                time.sleep(0.5)
            except Exception as e:
                msg = str(e)
                if "quota" in msg.lower():
                    print("YouTube's daily limit was reached. It resets overnight; the next run continues.")
                    return made, "quota"
                print("YouTube refused a repair move, so the repair stopped here for today. Details: " + msg[:300])
                return made, "error"
        made += 1
    return made, None


# ------------------------------------------------------------ duplicate songs
def find_duplicates(songs):
    """Groups copies of the same song: the same video twice, or the same band + the same song
    name (tags like (Official Video), [HD], (2004 Remaster) ignored; live versions are their own
    song). Keeps ONE: the band's own / '- Topic' / label upload over a fan upload, then the one
    higher in the playlist. Returns (remove, keep_for, maybe): maybe = looser matches that are
    NOT removed, listed for the owner."""
    idx = {s.id: i for i, s in enumerate(songs)}
    parent = list(range(len(songs)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    seen = {}
    for i, s in enumerate(songs):
        if not s.playable:
            continue
        for key in (("v", s.video_id) if s.video_id else None,
                    ("s", s.key, s.song) if len(s.song) >= 2 and s.key else None):
            if key is None:
                continue
            if key in seen:
                parent[find(i)] = find(seen[key])
            else:
                seen[key] = i
    groups = {}
    for i, s in enumerate(songs):
        if s.playable:
            groups.setdefault(find(i), []).append(s)
    remove, keep_for = [], {}
    for g in groups.values():
        if len(g) < 2:
            continue
        g.sort(key=lambda s: (s.official(), idx[s.id]))
        for s in g[1:]:
            remove.append(s)
            keep_for[s.id] = g[0]
    remove.sort(key=lambda s: idx[s.id])
    gone = {s.id for s in remove}
    loose = {}
    for s in songs:
        if s.playable and s.id not in gone:
            loose.setdefault((s.key, loose_song_key(s.title)), []).append(s)
    maybe = [g for k, g in loose.items() if len(g) > 1 and len(k[1]) >= 2]
    return remove, keep_for, maybe


def dupe_cleanup(yt, current, apply, budget):
    """The ONE-TIME duplicate cleanup. Runs only while removed_duplicates.json says 'pending'.
    Deletes the extra copies (at most `budget` today), records each one, and switches itself to
    'done' when nothing is left. Quota or errors stop it safely; the next run resumes.
    Returns how many YouTube deletions it made."""
    state = load_json(DUPES, None)
    if not isinstance(state, dict) or state.get("status") != "pending":
        return 0
    state.setdefault("removed", [])
    remove, keep_for, maybe = find_duplicates(current)
    pos = {s.id: i + 1 for i, s in enumerate(current)}
    print(f"\nOne-time duplicate cleanup: {len(remove)} extra cop{'y' if len(remove) == 1 else 'ies'} found.")
    for s in remove:
        k = keep_for[s.id]
        print(f"   remove: {s.artist} - {s.title} (song {pos[s.id]}, {s.video_id}); "
              f"keeping song {pos[k.id]} ({k.video_id}, {k.channel or 'unknown channel'})")
    state["possible_duplicates_kept"] = [
        [{"band": s.artist, "song": s.title, "videoId": s.video_id, "position": pos[s.id]} for s in g] for g in maybe]
    if maybe:
        print(f"   {len(maybe)} possible duplicate(s) KEPT (not sure they are the same recording):")
        for g in maybe:
            print("     " + "  |  ".join(f"{s.artist} - {s.raw_title} (song {pos[s.id]})" for s in g))
    if not apply:
        print("   (preview: nothing deleted)")
        return 0
    if len(remove) > DUPE_MAX:
        state["status"] = "too_many"
        state["note"] = (f"Found {len(remove)} duplicates, more than the safety limit of {DUPE_MAX}, so nothing "
                         "was deleted. Check the list in the run log, then set status back to pending to run it.")
        print("   " + state["note"])
        _save_dupes(state)
        return 0
    made, stop = 0, None
    today = datetime.date.today().isoformat()
    for s in remove:
        if made >= budget:
            stop = "budget"
            break
        try:
            _retry(lambda: yt.playlistItems().delete(id=s.id).execute())
            made += 1
            note = ""
        except Exception as e:
            msg = str(e)
            if "notFound" in msg or "HttpError 404" in msg:
                note = " (was already gone)"
            elif "quota" in msg.lower():
                stop = "quota"
                break
            else:
                state["errors"] = state.get("errors", 0) + 1
                print("   YouTube refused a deletion, so the cleanup stopped for today. Details: " + msg[:300])
                stop = "error"
                break
        k = keep_for[s.id]
        state["removed"].append({"band": s.artist, "song": s.title, "title": s.raw_title, "videoId": s.video_id,
                                 "channel": s.channel, "position": pos[s.id], "kept_videoId": k.video_id,
                                 "date": today})
        print(f"   removed: {s.artist} - {s.title} (was song {pos[s.id]}, {s.video_id}){note}")
        _save_dupes(state)                         # saved after every deletion, so nothing is forgotten
    if stop is None:
        state["status"] = "done"
        state["finished"] = today
        print(f"   Duplicate cleanup finished: {len(state['removed'])} removed in all. It is now switched off for good.")
    elif stop == "quota":
        print("   YouTube's daily limit was reached; the cleanup carries on next run.")
    elif stop == "budget":
        print("   Today's change budget is used; the cleanup carries on next run.")
    if state.get("errors", 0) >= 3 and state["status"] == "pending":
        state["status"] = "stopped"
        state["note"] = "Stopped after YouTube refused deletions on 3 runs. Ask Claude to look at the run log."
        print("   " + state["note"])
    _save_dupes(state)
    return made


def _save_dupes(state):
    with open(DUPES, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)


def _retry(call):
    for attempt in range(6):                  # YouTube sometimes hiccups; wait and retry
        try:
            return call()
        except Exception as e:
            m = str(e)
            busy = any(w in m for w in ("SERVICE_UNAVAILABLE", "aborted", "backendError",
                                        "HttpError 409", "HttpError 500", "HttpError 503"))
            if not busy or attempt == 5:
                raise
            wait = 2 * (attempt + 1)
            print(f"   YouTube was busy, waiting {wait} seconds and trying again...")
            time.sleep(wait)


# ---------------------------------------------------------------- YouTube I/O
def youtube_client(scheduled=False):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    creds = None
    if os.path.exists(TOKEN):
        creds = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Google refused the saved sign-in: {e}")
                creds = None
        if not creds or not creds.valid:
            if scheduled:
                print(("No saved sign-in was found (the YT_TOKEN secret is empty or not a token).\n" if not creds and not os.path.exists(TOKEN) else "") +
                      "Google sign-in is needed, but this is the automatic run so nobody can click.\n"
                      "Double-click Start-Setup.bat once to sign in again. Tip: in Google Cloud, the\n"
                      "OAuth consent screen must say 'In production' (Publish App) or sign-in expires every 7 days.")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(SECRETS, SCOPES)
            creds = flow.run_local_server(port=0, prompt="select_account consent")
        with open(TOKEN, "w") as f:
            f.write(creds.to_json())
    return build("youtube", "v3", credentials=creds)


def owner_check(yt, playlist_id):
    """Returns (signed-in channel name, playlist owner name, same?)."""
    me = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    pl = yt.playlists().list(part="snippet", id=playlist_id).execute().get("items", [])
    my_id = me[0]["id"] if me else None
    my_name = me[0]["snippet"]["title"] if me else "(no YouTube channel)"
    if not pl:
        return my_name, "(playlist not found - check the link in playlist.txt)", False
    return my_name, pl[0]["snippet"].get("channelTitle", "?"), pl[0]["snippet"].get("channelId") == my_id


def fetch_items(yt, playlist_id):
    items, token = [], None
    while True:
        r = yt.playlistItems().list(part="snippet", playlistId=playlist_id,
                                    maxResults=50, pageToken=token).execute()
        items += r["items"]
        token = r.get("nextPageToken")
        if not token:
            return items


def to_songs(raw_items):
    """All items in playlist order. Deleted/private ones are kept (they still take up a spot)."""
    over = load_json(OVERRIDES, {})
    songs, raw_by_id = [], {}
    for it in raw_items:
        sn = it["snippet"]
        vid = sn.get("resourceId", {}).get("videoId", "")
        playable = sn.get("title") not in GONE
        songs.append(Song(it["id"], vid, sn.get("title", ""), sn.get("videoOwnerChannelTitle", ""),
                          over.get(vid), playable))
        raw_by_id[it["id"]] = it
    return songs, raw_by_id


def apply_moves(yt, playlist_id, current, target, raw_by_id, budget, apply):
    """Moves songs one at a time, from the top down, until the budget is used.
    Returns (moves made, how many top spots now match the plan, stop reason, order now)."""
    cur = [s.id for s in current]
    moves = done = 0
    for pos, s in enumerate(target):
        if not s.playable:          # deleted/private videos are left at the bottom, never moved
            return moves, done, None, cur
        if cur[pos] != s.id:
            if moves >= budget:
                return moves, done, "budget", cur
            if apply:
                sn = raw_by_id[s.id]["snippet"]
                try:
                    _retry(lambda: yt.playlistItems().update(part="snippet", body={
                        "id": s.id,
                        "snippet": {"playlistId": playlist_id,
                                    "resourceId": sn["resourceId"],
                                    "position": pos}}).execute())
                    time.sleep(0.5)                      # a short pause between moves keeps YouTube happy
                except Exception as e:
                    msg = str(e)
                    if "manualSortRequired" in msg:
                        print("YouTube says this playlist is not set to manual order.\n"
                              "Open the playlist on youtube.com, click Sort, choose 'Manual', then run again.")
                        return moves, done, "manual", cur
                    if "playlistItemsNotAccessible" in msg or "forbidden" in msg.lower():
                        print("YouTube says the signed-in account isn't allowed to change this playlist.\n"
                              "Delete token.json in this folder and run Start-Setup.bat again; at the Google\n"
                              "sign-in, pick the account/channel that OWNS the playlist.")
                        return moves, done, "forbidden", cur
                    if "quotaExceeded" in msg or "quota" in msg.lower():
                        print("YouTube's daily limit was reached. It resets overnight; the next run continues.")
                        return moves, done, "quota", cur
                    print("YouTube kept refusing a move, so this run stopped early. What was done is kept,\n"
                          "and the next run picks up from there. Details: " + msg[:300])
                    return moves, done, "error", cur
            moves += 1
            cur.remove(s.id)
            cur.insert(pos, s.id)
            if apply and moves % 20 == 0:
                print(f"   moved {moves} of up to {budget} songs...")
        done = pos + 1
    return moves, done, None, cur


def make_trades(yt, playlist_id, ids, raw_by_id, trades, budget, apply):
    """Does the top-refresh trades on YouTube. For each trade (top song a, deep song b): b moves
    up to a's spot, then a moves down to the spot b left, so every other song ends where it was.
    2 moves per trade; stops before the budget would be passed. `ids` is the whole playlist
    order (item ids, deleted ones included) and is updated in place.
    Returns (moves made, trades done, stop reason)."""
    moves = done = 0
    for a_id, b_id in trades:
        if moves + 2 > budget:
            return moves, done, "budget"
        steps = [(b_id, ids.index(a_id)), (a_id, ids.index(b_id))]
        for item, pos in steps:
            if apply:
                sn = raw_by_id[item]["snippet"]
                try:
                    _retry(lambda: yt.playlistItems().update(part="snippet", body={
                        "id": item,
                        "snippet": {"playlistId": playlist_id, "resourceId": sn["resourceId"],
                                    "position": pos}}).execute())
                    time.sleep(0.5)
                except Exception as e:
                    msg = str(e)
                    print("   The top refresh stopped early; the repairs still run. Details: " + msg[:200])
                    return moves, done, "quota" if "quota" in msg.lower() else "error"
            ids.remove(item)
            ids.insert(pos, item)
            moves += 1
        done += 1
    return moves, done, None


# ------------------------------------------------------------------------ main
class Tee:
    """Prints to the screen and also adds the same text to rotator_log.txt."""
    def __init__(self, stream, path):
        self.stream, self.f = stream, open(path, "a", encoding="utf-8")

    def write(self, text):
        enc = getattr(self.stream, "encoding", None) or "utf-8"
        try:
            self.stream.write(text.encode(enc, "replace").decode(enc, "replace"))
        except Exception:
            pass
        self.f.write(text)
        self.f.flush()

    def flush(self):
        try:
            self.stream.flush()
        except Exception:
            pass


def extract_id(text):
    text = (text or "").strip()
    m = re.search(r"list=([A-Za-z0-9_-]+)", text)
    return m.group(1) if m else text


def main():
    sys.stdout = Tee(sys.stdout, LOG_FILE)
    print("\n==== Run on", datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "(rotator v4) ====")
    ap = argparse.ArgumentParser()
    ap.add_argument("playlist", nargs="?", help="playlist link (optional if playlist.txt exists)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--budget", type=int, default=180)
    ap.add_argument("--reset", action="store_true")
    ap.add_argument("--top", type=int, default=TOP_REFRESH, help="songs refreshed on top each day (0 = off)")
    ap.add_argument("--scheduled", action="store_true", help="used by the daily task: never open a browser")
    a = ap.parse_args()
    budget = max(0, a.budget)

    link = a.playlist
    if not link and os.path.exists(LINK_FILE):
        with open(LINK_FILE, encoding="utf-8-sig") as f:
            link = next((l.strip() for l in f if l.strip()), "")
    if not link:
        sys.exit("No playlist link found. Put your link on the first line of playlist.txt in this folder.")
    playlist_id = extract_id(link)
    roots_file = os.path.join(HERE, "roots_playlist.txt")
    if os.path.exists(roots_file) and open(roots_file, encoding="utf-8").read().strip() == playlist_id:
        sys.exit("Refusing: that is the private HeavyMusix Roots playlist, which is never reshuffled.")

    yt = youtube_client(a.scheduled)
    me, owner, same = owner_check(yt, playlist_id)
    print(f"Signed in as channel: {me}")
    print(f"Playlist belongs to:  {owner}")
    if not same and not a.scheduled and os.path.exists(TOKEN):
        print("\nThose don't match, so YouTube won't let this account reorder the playlist.")
        print(f"Signing in again. In the browser, choose the account or channel named: {owner}")
        os.remove(TOKEN)
        yt = youtube_client(False)
        me, owner, same = owner_check(yt, playlist_id)
        print(f"Signed in as channel: {me}")
    if not same:
        print("\nThe signed-in channel does not own this playlist, so it can't be changed.\n"
              f"Run Start-Setup.bat again and at the Google sign-in pick: {owner}")
        if os.path.exists(TOKEN):
            os.remove(TOKEN)
        sys.exit(1)

    current, raw_by_id = to_songs(fetch_items(yt, playlist_id))
    playable = [s for s in current if s.playable]
    print(f"Found {len(playable)} songs in the playlist" +
          (f" (plus {len(current) - len(playable)} deleted/private)." if len(current) > len(playable) else "."))
    print_report("BEFORE", rule_report(playable))

    # 1. one-time duplicate cleanup (deletions first: they use the same daily limit)
    deleted = 0
    try:
        deleted = dupe_cleanup(yt, current, a.apply, budget)
    except Exception as e:                       # never let the cleanup stop the reshuffle
        print("   The duplicate cleanup hit a problem and was skipped today: " + str(e)[:300])
    if deleted:
        budget -= deleted
        current, raw_by_id = to_songs(fetch_items(yt, playlist_id))
        playable = [s for s in current if s.playable]
        print(f"Now {len(playable)} songs in the playlist.")
    gone = [s for s in current if not s.playable]

    # 2. new and fresh songs
    all_mem = load_json(MEMORY, {})
    mem = None if a.reset else all_mem.get(playlist_id)
    first_run = mem is None
    known = set(mem.get("known", [])) if mem else set()
    now_ids = {s.id for s in playable}
    new = [] if first_run else [s for s in playable if s.id not in known]
    today_s = datetime.date.today().isoformat()
    added = {i: d for i, d in (mem.get("added", {}) if mem else {}).items() if i in now_ids}
    for s in new:
        added.setdefault(s.id, today_s)
    cutoff = (datetime.date.today() - datetime.timedelta(days=FRESH_DAYS - 1)).isoformat()
    fresh = sorted((s for s in playable if added.get(s.id, "") >= cutoff),
                   key=lambda s: added[s.id], reverse=True)[:FRESH_MAX]
    print(f"New songs since last run: {len(new)}. Fresh songs kept near the top {FRESH_TOP}: {len(fresh)}.")
    block_start = mem.get("block", 0) if mem and mem.get("version") == 4 else 0
    offsets = dict(mem.get("spots", {})) if mem and mem.get("version") == 4 else {}

    # 3. today's top refresh (trades on the current order, done first), then the plan for the
    #    whole playlist and its moves (top first) with what is left of today's limit
    rng = random.Random()

    # 3a. quick repair first (owner, Dec 9, 2026: same band "short spaced" in YouTube Music):
    #     fix songs that sit too close to their band with one move each, before anything else
    rgaps, _ = band_gaps(playable)
    broken = rule_report(playable)["close"] > 0
    # Dec 12, 2026: when the full re-spacing plan can't finish today, its half-done top-down moves
    # shift every song below them and undo spacing (bands landed back to back). Then the WHOLE
    # day goes to the quick repair, where every single move is a finished improvement.
    plan_fits = count_moves([x.id for x in playable],
                            [x.id for x in space_out(pin_fresh(playable, fresh), rgaps,
                                                     offsets=dict(offsets))]) <= budget
    # half of the day's moves are set aside for variety (3c below), so the spacing repairs can't use them all; it runs last so
    # nothing undoes it, and its trades keep the band rule too
    # (bands playing back to back come first: each such pair keeps three moves for the repairs before variety gets its share)
    pairs = sum(1 for _, d, _ in repeats(playable) if d == 0)
    variety_share = variety_budget(budget, pairs)
    budget -= variety_share
    repaired = 0
    if not plan_fits and fresh:
        fm, fresh_order = fresh_moves(playable, fresh, rgaps)
        if fm:
            made, why = do_single_moves(yt, playlist_id, raw_by_id, fm[:max(0, budget // 3)], a.apply)
            budget -= made
            print(f"Fresh songs: {made} brought up into the top {FRESH_TOP} (one move each).")
            if a.apply:
                current, raw_by_id = to_songs(fetch_items(yt, playlist_id))
            else:
                current = fresh_order + [x for x in current if not x.playable]
            playable = [x for x in current if x.playable]
            broken = rule_report(playable)["close"] > 0
    fixes, fixed_order = (repair_moves(playable, rgaps, budget if not plan_fits else budget // 3)
                          if broken else ([], playable))
    if fixes:
        made, why = do_single_moves(yt, playlist_id, raw_by_id, fixes, a.apply)
        budget -= made
        repaired += made
        print(f"Quick repair: {made} song(s) moved to a spot that keeps the band rule "
              f"(one move each{'; stopped: ' + why if why else ''}).")
        if a.apply:
            current, raw_by_id = to_songs(fetch_items(yt, playlist_id))
        else:                                   # preview: every move counts as made
            current = fixed_order + [x for x in current if not x.playable]
        playable = [x for x in current if x.playable]
        print_report("AFTER the quick repair", rule_report(playable))
    if broken and not plan_fits and budget >= 4 and rule_report(playable)["close"]:
        trades, traded = swap_repair(playable, rgaps, budget, keep={x.id for x in fresh})
        if trades:
            ids = [s.id for s in current]
            # make_trades takes (top song, deep song): the first item ends where the second was
            tm, td, tstop = make_trades(yt, playlist_id, ids, raw_by_id,
                                        [(b, a) for a, b in trades], budget, a.apply)
            budget -= tm
            repaired += tm
            by_id0 = {s.id: s for s in current}
            current = [by_id0[i] for i in ids]
            playable = [s for s in current if s.playable]
            print(f"Swap repair: {td} pair(s) of songs traded places ({tm} moves; no other song moves).")
            print_report("AFTER the swap repair", rule_report(playable))
    topped = {i: d for i, d in (mem.get("topped", {}) if mem else {}).items() if i in now_ids}
    top = []
    # the top refresh waits only while today's repairs still found work to do (Dec 12, 2026)
    behind = not plan_fits and repaired > 0
    if behind and a.top > 0:
        print("Top refresh skipped today: the spacing repairs are still catching up, so they get the moves.")
    if a.top > 0 and not first_run and budget >= 4 and not behind:
        picks, refreshed = top_refresh(playable, fresh, topped, rng, a.top)
        if picks and rule_report(refreshed)["avoidable"] <= rule_report(playable)["avoidable"]:
            trades = [(playable[p].id, song.id) for p, q, song in picks]
            ids = [s.id for s in current]
            tm, td, tstop = make_trades(yt, playlist_id, ids, raw_by_id, trades, budget // 2, a.apply)
            top = [song for p, q, song in picks][:td]
            budget -= tm
            by_id0 = {s.id: s for s in current}
            current = [by_id0[i] for i in ids]
            playable = [s for s in current if s.playable]
            print(f"Top refresh: {td} song(s) from deeper in the list traded into the top {a.top} spots "
                  f"({tm} moves; longest wait first, band rule kept).")
    # 3c. variety (Heavy, Dec 30, 2026): break up long runs of harsh songs, newer songs and of lesser-known bands, a few trades a day
    budget += variety_share
    if budget >= 4:   # runs even while the spacing repairs catch up
        before = longest_runs(playable)
        vt, vorder = variety_trades(playable, rgaps, max(variety_share, min(VARIETY_MOVES, budget // 2)), keep={x.id for x in fresh})
        if vt:
            ids = [s.id for s in current]
            # make_trades takes (a, b) and puts b where a was, then a where b was
            vm, vd, vstop = make_trades(yt, playlist_id, ids, raw_by_id, vt, max(variety_share, min(VARIETY_MOVES, budget // 2)), a.apply)
            budget -= vm
            by_id0 = {s.id: s for s in current}
            current = [by_id0[i] for i in ids]
            playable = [s for s in current if s.playable]
            after = longest_runs(playable)
            print(f"Variety: {vd} pair(s) traded places ({vm} moves). Longest run of harsh songs {before[0]} -> {after[0]}, "
                  f"newer songs {before[1]} -> {after[1]}, lesser-known bands {before[2]} -> {after[2]} "
                  f"(aim: {HARSH_RUN}, {VARIETY_RUN} and {FAMOUS_RUN}).")
        else:
            print(f"Variety: nothing to trade today (longest runs: harsh {before[0]}, newer {before[1]}, lesser-known {before[2]}).")
    target, block = plan(playable, fresh, block_start, budget, rng, offsets)
    if not plan_fits and count_moves([s.id for s in current], [s.id for s in target + gone]) > budget:
        print("Full re-spacing plan skipped today: it can't finish inside today's limit, and half-done "
              "it would undo the repairs. The quick repair used the day instead.")
        target = playable
    if block:
        print(f"The spacing rule already holds everywhere, so today songs {block[0] + 1}-{block[0] + block[1]} "
              "are reshuffled among themselves.")
    need = count_moves([s.id for s in current], [s.id for s in target + gone])
    print(f"Moves needed for the plan: {need} (today's limit: {budget}).")
    print_report("PLAN (when every move is done)", rule_report(target), top=5)

    unsure = [s for s in playable if not s.certain]
    if unsure:
        print(f"\n{len(unsure)} song(s) have a guessed band (from the channel name). To fix one, add it to "
              'artists.json as  "VIDEO_ID": "Band Name"')
        for s in unsure[:10]:
            print(f"   {s.video_id}  guessed '{s.artist}'  from  {s.raw_title}")

    if a.apply:
        print("\nMoving songs on YouTube now.")
    used, done, stop, now = apply_moves(yt, playlist_id, current, target + gone, raw_by_id, budget, a.apply)
    by_id = {s.id: s for s in current}
    after = [by_id[i] for i in now if by_id[i].playable]
    print_report("AFTER today's moves" if a.apply else "AFTER today's moves (preview)", rule_report(after))
    left = need - used
    if left > 0:
        print(f"About {-(-left // max(min(a.budget, 180), 1))} more daily run(s) to finish the repair "
              f"({left} moves left).")

    if a.apply:
        if block and stop is None:
            block_start = block[0] + block[1]
            if block_start >= len(playable):
                block_start = 0
        for s in top:
            topped[s.id] = today_s
        all_mem[playlist_id] = {"version": 4, "known": sorted(now_ids), "added": added, "block": block_start,
                                "spots": offsets, "topped": topped}
        with open(MEMORY, "w", encoding="utf-8") as f:
            json.dump(all_mem, f)
        print(f"\nMoved {used} song(s)" + (f", deleted {deleted} duplicate(s)" if deleted else "") + ".")
    else:
        print(f"\nPreview only: {used} move(s) would be made. Add --apply to do it.")

    print("\nTop 25 songs after today's moves:")
    for i, s in enumerate(after[:25], 1):
        print(f"{i:3}. {s.artist} - {s.title}{'  FRESH' if s in fresh else ''}")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        import traceback
        print("\nSomething went wrong. Send these lines to Claude:")
        print(traceback.format_exc())
        sys.exit(1)
