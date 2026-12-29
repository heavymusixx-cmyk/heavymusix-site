# ---------------------------------------------------------------- HeavyMusix Rock, the whole side (Heavy, Dec 28, 2026)
# "The Rock page should be exactly the same, same process. It's just different music", "Same search idea", "I'll let you fix it
# all so it runs separately between Rock and Metal but offers the same exact style". Everything in /rock/ is built from the
# metal side's own files: the same player, scroll, menu, search, club info, My shows and doors, fed with rock data. Improve the
# metal side and the rock side follows on the next build. <base href="/rock/"> makes every relative link and data file
# (show/catalog.json, bands/..., news.js) resolve inside /rock/. Never edit files in /rock/ by hand.
# Executed inside build_pages.py (exec) after rock_part.py.
import shutil
_RD = "rock"
_rk_songs = load_json("show/rock_playlist.json", {}).get("songs", [])
_rk_info = {k: v for k, v in load_json("social/rock_bands.json", {}).items() if not k.startswith("_")}
_rk_moods = load_json("social/rock_moods.json", {}).get("moods", [])


def rockwords(t):
    """Our own wording, metal to rock. Never run on band names, venues or headlines."""
    t = t.replace("HeavyMusix Radio", "HeavyMusix Rock").replace("HeavyMusix <em>Radio</em>", "HeavyMusix <em>Rock</em>")
    t = re.sub(r"\bMetalHeads\b", "Rockers", t)
    t = re.sub(r"\bMetalHead\b", "Rocker", t)
    t = re.sub(r"\bmetalheads?\b", "rock fans", t)
    t = re.sub(r"(?<![\w/.\-#\"'])metal(?![\w\-/])", "rock", t)
    t = re.sub(r"(?<=[\"'>])metal(?= )", "rock", t)
    return re.sub(r"(?<![\w/.\-#])Metal(?![\w\-/])", "Rock", t)


# Rock fans have their own email list and sign-up form (Brevo: "HeavyMusix Rock Fans", made Dec 28, 2026)
ROCK_SIGNUP = "https://30fca79f.sibforms.com/serve/MUIFACggR9vH-noIEF7GvcpdmwdZ5vaQ2N01I7zFucVk5331tJ6UatF462llECVEEhB16qpakzBdDGfcHWBMAVVNTdLgGzlphd1Bps6_asNAgmTrxQyVpPIbHt5axhguxqw1hA3F678f655tF30gLmeLloUoxX-S0IXoW8CZU6V2h7MsOE3p1E3CabiQEmfgIWRjQJaYp6fneTN85w=="

for _d in ("shows", "news", "bands", "show"):
    shutil.rmtree(f"{_RD}/{_d}", ignore_errors=True)
    os.makedirs(f"{_RD}/{_d}")

# ---- data: songs and bands, same shape as the metal side's
_RB, _RCAT = {}, []
for _s in _rk_songs:
    _k = w_slug(_s["n"])
    _i = _rk_info.get(_s["n"]) or next((v for n, v in _rk_info.items() if _nh(n) == _nh(_s["n"])), {})
    _b = _RB.setdefault(_k, {"name": _s["n"], "city": _i.get("city", ""), "region": _i.get("region", ""), "country": _i.get("country", ""),
                            "genre": _i.get("genre", "Hard rock"), "songs": 0, "unsigned": False})
    _b["songs"] += 1
    _RCAT.append({"v": _s["v"], "t": _s["t"], "n": _s["n"], "b": _k, "m": _s.get("m", [])})
for _f, _o in {"catalog": _RCAT, "bands": _RB, "songinfo": {}, "videos": {}, "unplayable": {"songs": []},
               "episodes": {"updated": "", "playlist": _rk_pid, "ready_ahead": 0, "episodes": []}}.items():
    with open(f"{_RD}/show/{_f}.json", "w", encoding="utf-8") as f:
        json.dump(_o, f, indent=0, ensure_ascii=False)
_RKEY = {_nh(b["name"]): k for k, b in _RB.items()}

# ---- the engine: copies of the metal side's scripts with rock settings
_rv = hashlib.sha1((open("radio.js", encoding="utf-8").read() + open("hmx.js", encoding="utf-8").read() + open(__file__.replace("build_pages.py", "rock_site.py"), encoding="utf-8").read()).encode()).hexdigest()[:8]
_js = open("radio.js", encoding="utf-8").read()
_rk_open = [s["v"] for s in _RCAT[:5]]
for _a, _b2 in [("PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M", _rk_pid), ("(d.metal || [])", "(d.rock || [])"), ("'hmx-radio'", "'hmx-rock'"), ("'hmxPlayer'", "'hmxRockPlayer'"),
                ("'24/7 metal radio. No sign-up.'", "'24/7 hard rock playlist. No sign-up.'"), ("<small>24/7 metal radio. No sign-up.</small>", "<small>24/7 hard rock playlist. No sign-up.</small>"),
                ("if (/^\\/rock(\\.html|\\/|$)/.test(u.pathname)) return false;", "if (!/^\\/rock\\//.test(u.pathname)) return false;"),
                ("'https://www.youtube.com/@HeavyMusix'", "'https://www.youtube.com/@HeavyMusixRock'"), ("note: '@HeavyMusix', href: 'https://www.youtube", "note: '@HeavyMusixRock', href: 'https://www.youtube"),
                (re.search(r"var SIGNUP = '([^']+)'", _js).group(1), ROCK_SIGNUP), ("Join HeavyMusix, free", "Join HeavyMusix Rock, free"),
                ("location.origin + '/s/' + encodeURIComponent(id) + '.html'", "location.origin + '/rock/?song=' + encodeURIComponent(id)")]:
    if _a not in _js:
        print("WARNING: rock side: the player changed, this rock setting no longer fits:", _a[:70])
    _js = _js.replace(_a, _b2)
_js = re.sub(r"var OPENERS = \[.*?\];", "var OPENERS = " + json.dumps(_rk_open) + ";", _js, count=1, flags=re.S)
for _key in ("hmxPopoutAlive", "hmxNowText", "hmxOrder", "hmxRadioPos", "hmxNowPlaying", "hmxStartCmd"):   # each side keeps its own place
    if f"'{_key}'" not in _js:
        print("WARNING: rock side: saved-spot name missing in radio.js:", _key)
    _js = _js.replace(f"'{_key}'", f"'{_key}Rock'")
_js = rockwords(_js).replace("'images/", "'/images/").replace('"images/', '"/images/')
with open(f"{_RD}/radio.js", "w", encoding="utf-8") as f:
    f.write("/* Built from radio.js by scripts/rock_site.py. Do not edit by hand. */\n" + _js)
_hx = open("hmx.js", encoding="utf-8").read()
_hx = re.sub(r"(MYKEY\s*=\s*')([^']+)'", r"\1\2Rock'", _hx)
with open(f"{_RD}/hmx.js", "w", encoding="utf-8") as f:
    f.write("/* Built from hmx.js by scripts/rock_site.py. Do not edit by hand. */\n" + rockwords(_hx).replace("'images/", "'/images/").replace('"images/', '"/images/'))
_slugs = json.dumps({slug_of(n): 1 for n in _rk_news})
for _f in ("news.js", "news-latest.js"):
    _t = open("news.js", encoding="utf-8").read()
    with open(f"{_RD}/{_f}", "w", encoding="utf-8") as f:
        _t = re.sub(r"var NEWS = \[.*?\n\];", lambda m: "var NEWS = " + json.dumps(_rk_news, ensure_ascii=False) + ";", _t, count=1, flags=re.S)
        f.write(_t.replace("More metal news", "More rock news").replace("'images/", "'/images/").replace('"images/', '"/images/').replace("`images/", "`/images/"))
_az = [dict(s, bands=", ".join(_rk_bands[_nh(x.strip())] for x in s["bands"].split(",") if _nh(x.strip()) in _rk_bands)) for s in shows]
with open(f"{_RD}/shows.js", "w", encoding="utf-8") as f:
    _t = open("shows.js", encoding="utf-8").read()
    f.write(_t + "\nSHOWS = " + json.dumps([s for s in _az if s["bands"]], ensure_ascii=False) + ";\n")

# ---- the page around it
_SW = '<nav class="sideswitch" aria-label="Metal or rock"><a href="/">Metal</a><a href="/rock/" aria-current="true">Rock</a></nav>'
_H = HEADER.replace(re.search(r'<nav class="sideswitch".*?</nav>', HEADER, re.S).group(0), _SW)
_H = _H.replace(' class="on" aria-current="page"', "").replace(' class="on"', "")
_H = re.sub(r'<nav class="topnav".*?</nav>', '<nav class="topnav" aria-label="Main pages"><a href="shows.html">Shows</a><a href="festivals.html">Festivals</a>'
            '<a href="news.html">News</a><a href="bands.html">Bands</a><a href="submit.html">Get heard</a></nav>', _H, flags=re.S)
_H = re.sub(r'<div class="navquick".*?</div>', '<div class="navquick" role="group" aria-label="Most used"><a href="index.html#radio">&#9654;&#xFE0E; Listen</a><a href="shows.html">&#127758;&#xFE0E; Your shows</a>'
            '<a href="news.html">&#9998;&#xFE0E; Rock news</a><a href="submit.html">&#129304;&#xFE0E; For bands</a></div>', _H, flags=re.S)
_H = re.sub(r'<div class="navcol">.*(?=\s*</nav>\s*</div></header>)', '''<div class="navcol"><div class="navgrp" role="group" aria-labelledby="nh-news"><p class="navh" id="nh-news">For Rockers</p><a href="shows.html#my-shows">My shows</a><a href="festivals.html">Festivals</a><a href="index.html#mixes">Rock mixes</a><a href="bands.html">Find a band</a></div><div class="navgrp" role="group" aria-labelledby="nh-bands"><p class="navh" id="nh-bands">For bands</p><a href="series.html">Band Survival Kit</a><a href="fair-deal.html">Fair Deal calculator</a></div></div>
    <div class="navcol"><div class="navgrp" role="group" aria-labelledby="nh-hmx"><p class="navh" id="nh-hmx">HeavyMusix Rock</p><a href="about.html">About</a><a href="ideas.html">Share an idea</a><a href="/">The metal side</a></div></div>''', _H, flags=re.S)
_H = re.sub(r'(<span class="brand-tag">).*?(</span>)', r'<span class="brand-rock">Rock</span>\1Where the Rockers live.&trade;\2', _H)
_H = rockwords(_H).replace("24/7 rock radio", "24/7 hard rock").replace(">Rock</a><a href=\"/rock/\"", ">Metal</a><a href=\"/rock/\"").replace("The rock side</a>", "The metal side</a>").replace('aria-label="Rock or rock"', 'aria-label="Metal or rock"')
_H = _H.replace('data-follow>Join free', 'data-follow>Join free')
_F = re.sub(r'(<p class="foottag">).*?</p>', r'\1Where the Rockers live.&trade;</p>', FOOTER).replace("Heavy<span>Musix</span>", "Heavy<span>Musix</span>")
_RHEAD = '<base href="/rock/">'


def to_rock(html, path, canonical=None, words=False, nav=None, noindex=False):
    """One finished metal page into its rock twin."""
    html = re.sub(r'<base href="[^"]*">\n?', "", html)
    html = html.replace('<html lang="en">', '<html lang="en" data-side="rock">', 1).replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + _RHEAD, 1)
    html = re.sub(r'<link rel="alternate" type="application/rss\+xml"[^>]*>\n?', "", html)
    main = re.search(r"<main.*?</main>", html, re.S)
    if words and main:
        html = html.replace(main.group(0), rockwords(main.group(0)), 1)
    h = _H.replace(f'<a href="{nav}">', f'<a href="{nav}" class="on" aria-current="page">', 1) if nav else _H
    html = re.sub(r'(<a class="skip"[^>]*>.*?</a>\s*)?<nav class="sideswitch".*?</header>', lambda m: h.strip(), html, count=1, flags=re.S)
    html = re.sub(r"<footer.*?</footer>", lambda m: _F, html, count=1, flags=re.S)
    html = html.replace(GOTBAND, rockwords(GOTBAND))
    html = re.sub(r'src="radio\.js[^"]*"', f'src="/rock/radio.js?v={_rv}"', html)
    html = re.sub(r'src="hmx\.js[^"]*"', f'src="/rock/hmx.js?v={_rv}"', html)
    html = re.sub(r'src="(news|news-latest|shows)\.js[^"]*"', lambda m: f'src="/rock/{m.group(1)}.js?v={TODAY:%m%d}"', html)
    html = re.sub(r'"world-shows\.js\?', '"/rock/world-shows.js?', html)
    if canonical is not None:
        html = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}{canonical}">', html)
    if noindex and 'name="robots"' in html:
        html = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex">', html)
    os.makedirs(os.path.dirname(f"{_RD}/{path}") or ".", exist_ok=True)
    with open(f"{_RD}/{path}", "w", encoding="utf-8") as f:
        f.write(html)


def rock_page(path, title, desc, body, nav=None, ld=None, extra_head="", image="images/brand/rock-share.jpg", gotband=True):
    page(f"{_RD}/{path}", title, desc, body, None, ld, extra_head, image, gotband)
    to_rock(open(f"{_RD}/{path}", encoding="utf-8").read(), path, nav=nav)
    pages.append((f"{_RD}/{path}", TODAY.isoformat()))


def _meta(html, title, desc, path):
    for a, b in ((r"<title>.*?</title>", f"<title>{esc(title)}</title>"), (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">'),
                 (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">'),
                 (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">'),
                 (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{SITE}rock/{path}">'),
                 (r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}images/brand/rock-share.jpg">'),
                 (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}rock/{path}">')):
        html = re.sub(a, lambda m: b, html, count=1, flags=re.S)
    return re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", html, flags=re.S)


# ---- home
_ix = open("index.html", encoding="utf-8").read()
_ix = _meta(_ix, "HeavyMusix Rock | Free 24/7 Hard Rock, Rock News and Rock Shows",
            "Free 24/7 hard rock, classic rock, glam and grunge, plus rock news and rock shows near you with club info and directions. No sign-up. HeavyMusix Rock.", "")
_ix = re.sub(r'\s*<details class="hm-tile" name="hmtile" id="t-hist">.*?</details>', "", _ix, flags=re.S)
_ix = re.sub(r'<script src="history\.js[^"]*"></script>\n?', "", _ix)
_ix = re.sub(r'<figure class="promo-vid".*?</figure>', "", _ix, flags=re.S)
_ix = _ix.replace("All your metal in one place. Radio, news and shows, free.", "All your rock in one place. Music, news and shows, free.").replace("Underground + Heavy Hitters", "Classic, glam, grunge and new")
_ix = _ix.replace("PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M", _rk_pid).replace("Every band on the radio", "Every band on the playlist")
_mx = [(m["name"], [s["v"] for s in _RCAT if m["id"] in s["m"]]) for m in _rk_moods]
_mxh = "".join(f'<button type="button" class="btn ghost" data-playband="{esc(",".join(v))}" data-label="{esc(n)} mix">&#9654;&#xFE0E; {esc(n)}</button>' for n, v in _mx if len(v) >= 8)
_ix = _ix.replace('<section id="hm-grid">', f'<section id="mixes" aria-labelledby="mixes-h"><div class="wrap"><h2 id="mixes-h">Pick a mix</h2><div class="btns rockmix">{_mxh}</div></div></section>\n\n<section id="hm-grid">', 1)
_ix = re.sub(r'(<p class="kicker">Join the HeavyMusix family</p>\s*<h2>).*?(</h2>)', r'\1Never miss the rock that matters\2', _ix, count=1, flags=re.S)
to_rock(_ix, "index.html", words=True)

# ---- shows: the metal shows builder itself, run on rock rows
def _rk_filter(rows):
    out, seen = [], set()
    for r in rows:
        names = [x.strip() for x in re.split(r",|\+", re.sub(r"\([^)]*\)", "", r["bands"]))]
        mine = [_rk_bands[_nh(x)] for x in names if _nh(x) in _rk_bands]
        k = (r["d"], r["key"], tuple(mine))
        if mine and k not in seen:
            seen.add(k)
            out.append(dict(r, bands=", ".join(mine), band=(_RKEY.get(_nh(mine[0])) or r["band"]) if len(mine) == 1 else ""))
    return out


_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "world_shows_part.py"), encoding="utf-8").read()
_src = _src.replace("W_ROWS.sort(", "W_ROWS[:] = _rk_filter(W_ROWS)\nW_ROWS.sort(", 1)
_src = re.sub(r'\n  <p>Going to a festival or a cruise\?.*?</p>', '\n  <p>Going to a festival? <a href="festivals.html">Festivals with rock on the bill</a>.</p>', _src)
_src = re.sub(r'\n  <p>In Arizona\?.*?</p>|\n  <p>Where is metal playing most\?.*?</p>', "", _src)
_src = _src.replace('fresh_dir("metal-shows")', "pass").replace("metal-shows.html", "shows.html").replace("metal-shows/", "shows/").replace('("radio/", "Play HeavyMusix Radio"', '("index.html#radio", "Play HeavyMusix Rock"')
_src = _src.replace("from bands on HeavyMusix Radio, every Arizona show and checked listings in the big metal cities", "from rock bands and the bands both sides claim, checked before they go up")
_src = _src.replace("from bands on HeavyMusix Radio and checked listings", "from rock bands and the bands both sides claim").replace('"The metal hub"', '"The rock hub"')
_src = _src.replace('"world-shows.js"', '"rock/world-shows.js"').replace("| HeavyMusix\"", "| HeavyMusix Rock\"")
_src = _src.replace('load_json("show/world_shows.json", {"shows": []}).get("shows", [])', 'load_json("show/world_shows.json", {"shows": []}).get("shows", []) + load_json("show/rock_shows.json", {"shows": []}).get("shows", [])')   # rock tours, arenas and Sphere included
_src = rockwords(_src)
_g = dict(globals())
_g.update(page=rock_page, news=_rk_news, pages=[], _rk_filter=_rk_filter, os=os)
exec(compile(_src, "rock shows", "exec"), _g)
_rk_nshows = len(_g["W_ROWS"])
_g_li = _g["_w_items"]

# ---- festivals with rock on the bill
_fl = []
for _x in sorted(load_json("show/festivals.json", {}).get("festivals", []), key=lambda x: x.get("start", "")):
    _m = list(dict.fromkeys(_rk_bands[_nh(b)] for b in _x.get("bill", []) if _nh(b) in _rk_bands))
    if _m and _x.get("end", _x.get("start", "")) >= TODAY.isoformat():
        _a, _z = (datetime.date.fromisoformat(_x[k]) for k in ("start", "end"))
        _pg = f'metal-festivals/{w_slug(_x["name"])}.html'
        _fl.append(f'<li><strong>{esc(_x["name"])}</strong><span class="wsrc">{_a.strftime("%b %-d")} to {_z.strftime("%b %-d, %Y")} &middot; {esc(_x["place"])}</span>'
                   f'<span>{esc(", ".join(_m))}</span>' + (f'<a href="/{_pg}">Full lineup and details</a>' if os.path.exists(_pg) else "") + "</li>")
rock_page("festivals.html", "Rock Festivals 2027: Who's Playing | HeavyMusix Rock", "Festivals with hard rock and crossover bands on the bill: dates, places and the rock bands playing. Free from HeavyMusix Rock.",
          f'<section class="hero"><div class="wrap"><p class="kicker">Festivals</p><h1>Festivals with rock on the bill</h1><p class="lead">{len(_fl)} festivals, with the rock bands playing each one. Always confirm with the festival before you book.</p>'
          f'<ul class="morenews">{"".join(_fl)}</ul></div></section>', nav="festivals.html")

# ---- news: the list and each story, in rock dress (the story's home stays the metal page, so search engines see one copy)
_nh_ = _meta(open("news.html", encoding="utf-8").read(), "Rock News Today: Tours, Albums and Festivals | HeavyMusix Rock", "Rock news in our own words: tours, albums, festivals and shows from hard rock bands and the bands both sides claim. Free from HeavyMusix Rock.", "news.html")
_nh_ = re.sub(r'<nav class="hm-tiles go-tiles go-wide" aria-label="More metal news">.*?</nav>', "", _nh_, flags=re.S)
to_rock(_nh_, "news.html", words=True, nav="news.html")
for _n in _rk_news:
    _sl = slug_of(_n)
    _shared = os.path.exists(f"news/{_sl}.html")   # a crossover story: its home is the metal page
    _paras = "".join(f'<p class="src">{src_links(p)}</p>' if re.match(r"(?i)source:", p) else f"<p>{esc(p)}</p>" for p in _n["text"])
    _in = [k for k, b in _RB.items() if len(b["name"]) > 4 and re.search(r"(?<!\w)" + re.escape(b["name"]) + r"(?!\w)", _n["title"] + " " + " ".join(_n["text"]))][:6]
    _ch = '<h2 class="sub">Rock bands in this story</h2>' + go_tiles([(f"bands/{k}.html", _RB[k]["name"], "&#9654;&#xFE0E;") for k in _in], "Rock bands in this story") if _in else ""
    _mo = "".join(f'<li><a href="news/{slug_of(m)}.html">{esc(m["title"])}</a><span class="wsrc">{fmt_date(m["date"])}</span></li>' for m in [m for m in _rk_news if m is not _n][:6])
    _img = f"og/{_sl}.png" if os.path.exists(f"og/{_sl}.png") else "images/brand/rock-share.jpg"
    rock_page(f"news/{_sl}.html", f'{_n["title"]} | HeavyMusix Rock', cut(_n["text"][0], 155), f"""<section><div class="wrap">
    <article class="post story">
      <span class="tag">{esc(_n["tag"])}</span>
      <div class="date muted"><time datetime="{_n["date"]}">{fmt_date(_n["date"])}</time> &middot; By <a href="/about.html#heavy">Heavy</a> &middot; <a href="about.html#news-standards">How we write the news</a></div>
      <h1>{esc(_n["title"])}</h1>
      <img class="storyart" src="/images/story/{STORY_ART.get(_n["tag"], "default")}.svg" alt="" width="800" height="400" decoding="async">
      {_paras}
      <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this story</button></div>
      {_ch}
    </article>
    <h2 class="sub">More rock news</h2><ul class="morenews">{_mo}</ul>
</div></section>""", nav="news.html", image=_img,
              ld=None if _shared else [{"@context": "https://schema.org", "@type": "NewsArticle", "headline": cut(_n["title"], 110), "datePublished": _n["date"] + "T05:00:00-07:00",
                  "dateModified": _n["date"] + "T05:00:00-07:00", "articleSection": _n["tag"], "description": cut(_n["text"][0], 155), "author": HEAVY, "publisher": ORG,
                  "isAccessibleForFree": True, "mainEntityOfPage": f"{SITE}rock/news/{_sl}.html", "image": SITE + _img},
                  crumbs(("Rock", "rock/"), ("News", "rock/news.html"), (_n["title"][:80], f"rock/news/{_sl}.html"))])
    if _shared:
        pages.pop()   # search engines get the one copy
        _q = f"{_RD}/news/{_sl}.html"
        _t = open(_q, encoding="utf-8").read()
        open(_q, "w", encoding="utf-8").write(re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}news/{_sl}.html">', _t))

# ---- bands
to_rock(_meta(open("bands.html", encoding="utf-8").read(), "Every Rock Band on HeavyMusix Rock, A to Z", "Find a rock band, song or city and press play. Every band on the free 24/7 HeavyMusix Rock playlist.", "bands.html")
        .replace('<section><div class="wrap"><div class="hm-tiles go-tiles go-wide"><a class="hm-tile hm-go" href="bands-a-z.html">', '<section hidden><div class="wrap"><div class="hm-tiles go-tiles go-wide"><a class="hm-tile hm-go" href="bands.html">'), "bands.html", nav="bands.html")
for _k, _b in _RB.items():
    _ss = [s for s in _RCAT if s["b"] == _k]
    _where = ", ".join(x for x in (_b["city"], _b["region"], _b["country"]) if x)
    _sh = [r for r in _g["W_ROWS"] if _nh(_b["name"]) in {_nh(x.strip()) for x in r["bands"].split(",")}]
    _nw = [n for n in _rk_news if re.search(r"(?<!\w)" + re.escape(_b["name"]) + r"(?!\w)", n["title"])] if len(_b["name"]) > 4 else []
    _body = (f'<section class="hero bandposter"><div class="wrap"><p class="kicker">{esc(_b["genre"])}</p><h1>{esc(_b["name"])}</h1>' + (f'<p class="lead">{esc(_where)}</p>' if _where else "")
             + f'<div class="btns"><button type="button" class="btn playband" data-playband="{esc(",".join(s["v"] for s in _ss))}" data-label="{esc(_b["name"])}">&#9654;&#xFE0E; Play {esc(_b["name"])}</button>'
             f'<button type="button" class="btn ghost mystar" data-myband="{esc(_k)}" data-name="{esc(_b["name"])}" aria-pressed="false">&#9734;&#xFE0E; Add to My bands</button></div></div></section>'
             f'<section><div class="wrap"><h2>Songs on HeavyMusix Rock</h2><ul class="songs">'
             + "".join(f'<li>{play_button(s["v"], s["n"] + " – " + s["t"])}<span class="sinfo"><strong>{esc(s["t"])}</strong></span></li>' for s in _ss) + "</ul></div></section>"
             + (f'<section><div class="wrap"><h2>Upcoming shows</h2>{_g["_w_list"](_sh, 8)}</div></section>{MYSHOWS_HTML}{MYSHOWS_JS}' if _sh else "")
             + (f'<section><div class="wrap"><h2>News</h2><ul class="morenews">' + "".join(f'<li><a href="news/{esc(slug_of(n))}.html">{esc(n["title"])}</a><span class="wsrc">{fmt_date(n["date"])}</span></li>' for n in _nw[:5]) + "</ul></div></section>" if _nw else ""))
    rock_page(f"bands/{_k}.html", f'{_b["name"]}: Songs, Shows and News | HeavyMusix Rock', cut(f'Play {_b["name"]} free on HeavyMusix Rock' + (f', from {_where}' if _where else "") + ". Songs, upcoming shows and news, no sign-up.", 158),
              _g["W_CSS"] + _body, nav="bands.html",
              ld=[dict({"@context": "https://schema.org", "@type": "MusicGroup", "name": _b["name"], "url": f"{SITE}rock/bands/{_k}.html", "genre": _b["genre"]},
                       **({"foundingLocation": {"@type": "Place", "name": _where}} if _where else {})),
                  crumbs(("Rock", "rock/"), ("Bands", "rock/bands.html"), (_b["name"], f"rock/bands/{_k}.html"))])

# ---- about, search, band pages and the pop-out player
rock_page("about.html", "About HeavyMusix Rock: Where the Rockers Live", "HeavyMusix Rock is the hard rock side of HeavyMusix: free 24/7 hard rock, rock news and rock shows with club info. Bands never pay to be heard.", '''<section class="hero ab-hero"><div class="wrap">
  <p class="kicker">About HeavyMusix Rock</p>
  <h1>Hard rock deserved its own side.<br>So we built it.</h1>
  <p class="lead">HeavyMusix started in Phoenix, Arizona, as a home for metal. Hard rock is its own thing, so it has its own playlist, its own shows, its own news and its own name on the door.</p>
</div></section>
<section><div class="wrap">
  <p class="lead">Classic rock, hard rock, glam, grunge, power ballads and today&rsquo;s rock. Free for fans: no sign-up, no paywall. And bands never pay to be heard.</p>
  <div class="ab-two">
    <div class="hm-card"><h2>For Rockers</h2><ul class="check">
      <li><a href="index.html#radio">HeavyMusix Rock, 24/7</a>: new songs added daily, reshuffled every morning.</li>
      <li><a href="index.html#mixes">Mixes</a> for the road, the gym, a party or a slow dance.</li>
      <li><a href="shows.html">Your rock shows</a> in cities around the world, with club info, directions and age limits where clubs post them.</li>
      <li><a href="news.html">Rock news</a> in our own words.</li>
      <li>Star your favorites into <a href="bands.html">My bands</a>.</li></ul></div>
    <div class="hm-card"><h2>For bands</h2><ul class="check">
      <li>Get heard: picked for the music, free, never exclusive. <a href="submit.html">Submissions open soon</a>.</li>
      <li>The <a href="series.html">Band Survival Kit</a>: tips that save money and keep you from getting ripped off.</li>
      <li>The <a href="fair-deal.html">Fair Deal calculator</a>: check a deal before you sign.</li></ul></div>
  </div>
  <h2 id="news-standards">How we write the news</h2>
  <p>In our own words, from the bands, venues and reliable music press, with the sources named on every story. Found a mistake? Email <a href="mailto:info@heavymusix.com">info@heavymusix.com</a> and we fix it.</p>
  <h2 id="heavy">Metal or rock?</h2>
  <p>Two sides, one family. The metal side plays only metal, and the rock side plays only rock. Some bands belong to both, like Black Sabbath, Ozzy, Judas Priest, Iron Maiden and Metallica: their songs play on the metal side, and their news and shows are on both. <a href="/">Go to the metal side</a>.</p>
  <p class="lead"><strong>Our community:</strong> everyone who loves loud guitars is welcome. We don&rsquo;t play songs against Christ, songs that praise Satan, racism, or songs that mean harm to people.</p>
</div></section>''')
# ---- the email page: same page, rock list
_nl = _meta(open("newsletter.html", encoding="utf-8").read(), "Get the HeavyMusix Rock email (free)", "Rock shows near you and the week's biggest rock news, free every Tuesday. One click to leave.", "newsletter.html")
_nl = re.sub(r'var SIGNUP = "[^"]+"', lambda m: f'var SIGNUP = "{ROCK_SIGNUP}"', _nl).replace("metal-shows.html", "shows.html").replace("HeavyMusix Fans list", "HeavyMusix Rock Fans list")
to_rock(_nl, "newsletter.html", words=True)
pages.append((f"{_RD}/newsletter.html", TODAY.isoformat()))
_sr = _meta(open("search.html", encoding="utf-8").read(), "Search HeavyMusix Rock: Bands, Songs, Shows and News", "Search rock bands, songs, shows and news on HeavyMusix Rock.", "search.html").replace('<a href="arizona-metal-shows.html">All Arizona shows, with address and directions</a>', '<a href="shows.html">All rock shows, with address and directions</a>')
to_rock(_sr, "search.html")
_pl = open("player.html", encoding="utf-8").read().replace("HeavyMusix Radio", "HeavyMusix Rock")
to_rock(_pl, "player.html")
_sb = open("submit.html", encoding="utf-8").read().replace('name="side" value="Metal" checked', 'name="side" value="Metal"').replace('name="side" value="Rock"', 'name="side" value="Rock" checked')
_keep = re.search(r'<fieldset class="sidepick".*?</fieldset>', _sb, re.S)
to_rock(_sb.replace(_keep.group(0), "@@SIDE@@") if _keep else _sb, "submit.html", canonical="submit.html", words=True, nav="submit.html", noindex=True)
if _keep:
    _t = open(f"{_RD}/submit.html", encoding="utf-8").read().replace("@@SIDE@@", _keep.group(0))
    open(f"{_RD}/submit.html", "w", encoding="utf-8").write(_t)
for _p in ("series.html", "fair-deal.html", "ideas.html"):
    to_rock(open(_p, encoding="utf-8").read(), _p, canonical=_p, words=True, noindex=True)
for _p in ("privacy.html", "terms.html"):
    to_rock(open(_p, encoding="utf-8").read(), _p, canonical=_p, noindex=True)

# ---- every relative link: inside /rock/ when that page exists there, else the metal side's page
def _rk_fix(m):
    a, u = m.group(1), m.group(2)
    if re.match(r"[a-z][a-z0-9+.-]*:|/|#|\?|\{|'|\$|&", u, re.I) or not u:
        return m.group(0)
    p = re.split(r"[?#]", u)[0]
    if p in ("", "index.html") or os.path.exists(f"{_RD}/{p}"):
        return m.group(0)
    return f'{a}="/{u}"'


for _root, _ds, _fs in os.walk(_RD):
    for _f in _fs:
        if _f.endswith(".html"):
            _q = os.path.join(_root, _f)
            _t = open(_q, encoding="utf-8").read()
            _parts = re.split(r"(<script\b.*?</script>)", _t, flags=re.S)
            for _i in range(0, len(_parts)):
                if _i % 2 == 0:
                    _parts[_i] = re.sub(r'\b(href|src|poster)="([^"]*)"', _rk_fix, _parts[_i])
                else:
                    _parts[_i] = re.sub(r'^(<script[^>]*\bsrc)="((?!/|https?:)[^"]*)"', r'\1="/\2"', _parts[_i])
            _n2 = "".join(_parts)
            _n2 = _n2.replace('srcset="images/', 'srcset="/images/')
            if _n2 != _t:
                open(_q, "w", encoding="utf-8").write(_n2)
with open("rock.html", "w", encoding="utf-8") as f:
    f.write('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>HeavyMusix Rock</title><meta name="robots" content="noindex"><link rel="canonical" href="https://heavymusix.com/rock/"><meta http-equiv="refresh" content="0; url=/rock/"></head><body><p><a href="/rock/">Go to HeavyMusix Rock</a></p></body></html>\n')
print(f"HeavyMusix Rock side: {len(_RCAT)} songs, {len(_RB)} bands, {_rk_nshows} shows, {len(_rk_news)} stories, {len(_fl)} festivals.")
