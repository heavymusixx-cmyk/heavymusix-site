# ---------------------------------------------------------------- HeavyMusix Rock (Heavy, Dec 28, 2026)
# "Like to see if we can add Metal and Rock so people know we offer both", "even cross over"; the Metal | Rock switch he
# approved the same day. This part works out the rock bands, shows and news and writes show/scroll.json;
# rock_site.py then builds the whole rock side in /rock/.
# Metal is metal and rock is rock: this page runs its own copy of the player (rock/radio.js), so the metal radio is never on it, and it lists only
# rock bands (social/rock_playlist_draft.json) and crossover bands (social/crossover.json). A mixed bill shows its rock names.
# Executed inside build_pages.py (exec) after world_shows_part.py: uses W_ROWS, news, esc, slug_of, fmt_date, cut, FOOTER.
_rk_cross = load_json("social/crossover.json", {}).get("crossover", {}).get("bands", [])
_rk_draft = load_json("social/rock_playlist_draft.json", {})
_rk_block = {_nh(b) for b in load_json("rotator/not_here.json", {}).get("bands", [])}
_rk_bands = {}
for _b in _rk_cross + [e["band"] for e in _rk_draft.get("ranked", []) + _rk_draft.get("your_call", [])
                       if e.get("fit") is not False and not e.get("cut")]:
    if _nh(_b) not in _rk_block:
        _rk_bands.setdefault(_nh(_b), _b)
_rk_pid = _rk_draft.get("playlist_id", "")
_RK_MOODS = json.dumps([[m["id"], m["name"]] for m in load_json("social/rock_moods.json", {}).get("moods", [])], ensure_ascii=False)

_rk_rows, _rk_seen = [], set()
for _r in sorted(W_ROWS, key=lambda r: r["d"]):
    _names = [_x.strip() for _x in re.split(r",|\+", re.sub(r"\([^)]*\)", "", _r["bands"]))]
    _mine = [_rk_bands[_nh(_x)] for _x in _names if _nh(_x) in _rk_bands]
    _k = (_r["d"], _r["name"], tuple(_mine))
    if _mine and _k not in _rk_seen:
        _rk_seen.add(_k)
        _rk_rows.append((_r, _mine))


def _rk_is_news(n):
    t = n["title"]
    if re.match(r"On this day|New Metal Friday|New metal releases|Big week|This week|Today in", t, re.I):
        return False
    if (TODAY - datetime.date.fromisoformat(n["date"])).days > 150:
        return False
    return any(len(b) > 3 and re.search(r"(?<![\w])" + re.escape(b) + r"(?![\w])", t)
               for b in _rk_cross + [b for b in _rk_bands.values() if " " in b or b in _rk_cross])


_rk_own = load_json("social/rock_news.json", {}).get("stories", [])   # rock-only stories
_rk_news = sorted(_rk_own + [n for n in news if _rk_is_news(n)], key=lambda n: n["date"], reverse=True)[:80]
# The rotating lines in the now-playing scroll on computers (Heavy, Dec 28, 2026: "Add more to computer scroll so people can
# read others ... like a rotation ... promoting us as well both Rock and Metal"). radio.js and rock.html read show/scroll.json.
# Each line: k = small label, t = text, u = link, d = the last day it is true (shows only).
def _sc_news(lst, side=""):
    return [{"k": "News", "t": cut(n["title"], 95), "u": side + "/news/" + slug_of(n) + ".html"} for n in lst]


def _sc_shows(rows, url, names):
    out, seen = [], set()
    for r in rows:
        who = names(r)
        if who in seen or not who:
            continue
        seen.add(who)
        d = datetime.date.fromisoformat(r["d"])
        out.append({"k": "Upcoming show", "t": f'{who} · {r["name"]} · {d.strftime("%a, %b %-d")}', "u": url, "d": r["d"]})
        if len(out) == 8:
            break
    return out


def _sc_mix(a, b, c):   # news, promo, show, news, promo, show ...
    out = []
    for i in range(max(len(a), len(b), len(c))):
        out += [x[i % len(x)] for x in (a, b, c) if x and (i < len(x) or x is b)]
    return out


_sc_fresh = [n for n in news if not re.match(r"On this day|New Metal Friday|New metal releases|Big week", n["title"], re.I)
             and (TODAY - datetime.date.fromisoformat(n["date"])).days <= 10][:8]
_sc_metal_promo = [
    {"k": "HeavyMusix Rock", "t": "Love hard rock too? Our rock side plays free, 24/7", "u": "/rock/"},
    {"k": "For bands", "t": "Got a band? Get heard free. Never exclusive", "u": "/submit.html"},
    {"k": "Your city", "t": "Find the next metal shows near you", "u": "/metal-shows.html"},
    {"k": "Free email", "t": "The big metal news and shows, every Tuesday", "u": "/newsletter.html"},
    {"k": "Band tips", "t": "3 free business tips for bands, new every day", "u": "/series.html"},
    {"k": "Find a band", "t": "Every band on HeavyMusix Radio, from legends to underground", "u": "/bands.html"}]
_sc_rock_promo = [
    {"k": "HeavyMusix Metal", "t": "Want it heavier? Metal radio, news and shows, free, 24/7", "u": "/"},
    {"k": "YouTube", "t": "Follow HeavyMusix Rock on YouTube", "u": "https://www.youtube.com/@HeavyMusixRock"},
    {"k": "For bands", "t": "Got a rock band? Free for bands, never exclusive", "u": "/submit.html"}]
with open("show/scroll.json", "w", encoding="utf-8") as f:
    json.dump({"metal": _sc_mix(_sc_news(_sc_fresh), _sc_metal_promo,
                                _sc_shows(sorted(W_ROWS, key=lambda r: r["d"]), "/metal-shows.html", lambda r: cut(r["bands"].split(",")[0].strip(), 40))),
               "rock": _sc_mix(_sc_news(_rk_news[:8], "/rock"), _sc_rock_promo,
                               _sc_shows([r for r, m in _rk_rows], "/rock/shows.html",
                                         lambda r: next((_rk_bands[_nh(x.strip())] for x in r["bands"].split(",") if _nh(x.strip()) in _rk_bands), "")))},
              f, indent=0, ensure_ascii=False)

