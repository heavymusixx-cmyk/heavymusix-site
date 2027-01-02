"""HeavyMusix page builder. Runs on GitHub after every news update and every few hours.

Builds real, search-friendly pages from the site's data files:
  news/<story>.html      one page per news story (from news.js), with Google News labels
  bands/<band>.html      one page per band on the radio (from show/bands.json + show/catalog.json)
  episodes/<n>.html      one page per live Radio Show episode (from show/episodes.json)
  arizona-metal-shows.html   Phoenix / Arizona metal shows this week and coming up (from shows.js)
  feed.xml               RSS news feed (latest stories)
  sitemap.xml            every page, for Google and Bing

Never edit the generated files by hand; edit news.js, shows.js or show/*.json instead.
"""
import datetime, difflib, html, json, os, re, shutil, subprocess, hashlib
from email.utils import format_datetime
from urllib.parse import quote


def _playall_n(songs):
    return sum(1 for s in songs if s["v"] not in UNPLAYABLE)


def _playall_text(songs):
    # Owner, Dec 18, 2026: make it plain this plays every song by the band, band only, then back to the radio.
    n = _playall_n(songs)
    return "Play their song" if n == 1 else f"Play all {n} songs"


def _playall_aria(name, songs):
    n = _playall_n(songs)
    return f"Play {name}'s song" if n == 1 else f"Play all {n} {name} songs"


def cut(s, n):
    """Shorten to n chars at a word boundary, with an ellipsis (no cut-off words)."""
    s = " ".join(str(s).split())
    if len(s) <= n:
        return s
    s = s[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return s + "…"


SITE = "https://heavymusix.com/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
AZ = datetime.timezone(datetime.timedelta(hours=-7))          # Arizona, no daylight saving
TODAY = datetime.datetime.now(AZ).date()
esc = lambda s: html.escape(str(s or ""), quote=True)


def js_data(file, var):
    """Read a JavaScript data file (news.js / shows.js) with node and return the array."""
    code = (f"eval(require('fs').readFileSync({json.dumps(file)},'utf8')"
            f"+';process.stdout.write(JSON.stringify({var}))')")
    return json.loads(subprocess.check_output(["node", "-e", code], text=True))


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return default


def slug_of(n):  # same as slugOf() in news.js
    return n["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", n["title"].lower()).strip("-")[:60]


def fmt_date(d):
    y, m, dd = map(int, d.split("-"))
    return datetime.date(y, m, dd).strftime("%B %-d, %Y")


# ---------------------------------------------------------------- page shell
TEMPLATE = open("article.html", encoding="utf-8").read()
HEADER = re.search(r"<body>(.*?</header>)", TEMPLATE, re.S).group(1)
FOOTER = re.search(r"(<footer.*?</footer>)", TEMPLATE, re.S).group(1)
STYLE = re.search(r'<link rel="stylesheet" href="([^"]+)"', TEMPLATE).group(1)
RADIO = re.search(r'<script src="(radio\.js[^"]*)"', TEMPLATE).group(1)


def go_tiles(items, label=""):
    """Compact link tiles (owner, Dec 4, 2026: one look for section-level choices). items: (href, name, icon[, extra attrs])."""
    nav = f'<div class="hm-tiles go-tiles go-wide" role="group" aria-label="{esc(label)}">' if label else '<div class="hm-tiles go-tiles go-wide">'
    out = []
    for it in items:
        extra = (" " + it[3]) if len(it) > 3 and it[3] else ""
        out.append(f'<a class="hm-tile hm-go" href="{esc(it[0])}"{extra}><span class="tile-ico" aria-hidden="true">{it[2]}</span>'
                   f'<span class="tile-txt"><span class="tile-name">{esc(it[1])}</span></span><span class="tile-arrow" aria-hidden="true"></span></a>')
    return nav + "".join(out) + "</div>"

# Fan email tile (Dec 21, 2026): story, band and history pages are where Google and social visitors land, and they
# never offered the email; the sign-up lived only in the menu and Follow. One tile above the footer fixes that.
FANMAIL = """<section class="gotband fanmail" aria-label="For MetalHeads"><div class="wrap"><div class="joinhere" data-joinbox="page"></div></div></section>"""
GOTBAND = """<section class="gotband" aria-label="For bands"><div class="wrap"><a class="hm-tile hm-go" href="submit.html"><span class="tile-ico" aria-hidden="true">&#129304;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Got a band?</span><span class="tile-live">Free airplay, your own band page and real help with the business. Never exclusive.</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div></section>"""


def page(path, title, desc, body, nav=None, ld=None, extra_head="", image="og/default.png", gotband=True):
    head_nav = HEADER.replace(' class="on" aria-current="page"', "").replace(' class="on"', "")
    if nav:
        head_nav = head_nav.replace(f'<a href="{nav}">', f'<a href="{nav}" class="on" aria-current="page">', 1)
    ld_tag = (f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
              if ld else "")
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<base href="/">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'' if 'name="robots"' in extra_head else '<meta name="robots" content="max-image-preview:large">'}
<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="{'article' if path.startswith('news/') else 'website'}">
<meta property="og:site_name" content="HeavyMusix">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="HeavyMusix metal news" href="{SITE}feed.xml">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="images/app/apple-touch-icon.png">
<meta name="theme-color" content="#0a0a0a">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=New+Rocker&family=Pirata+One&family=Archivo:wdth,wght@62..125,400..800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{STYLE}">
<script src="skin.js?v=7"></script>
{extra_head}{ld_tag}</head>
<body>
<!-- Built automatically by scripts/build_pages.py. Do not edit by hand. -->
{head_nav}
<main id="main">
{body}
{FANMAIL}
{GOTBAND if gotband else ""}
</main>
{FOOTER}
<script src="hmx.js?v=23"></script>
<script src="{RADIO}"></script>
<script data-goatcounter="https://heavymusix.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(doc)


ORG = {"@type": "Organization", "name": "HeavyMusix", "url": SITE,
       "logo": {"@type": "ImageObject", "url": SITE + "og/default.png"},
       "sameAs": ["https://www.instagram.com/heavymusix/", "https://www.threads.net/@heavymusix",
                  "https://www.youtube.com/@HeavyMusix"]}
HEAVY = {"@type": "Person", "name": "Heavy", "url": SITE + "about.html", "jobTitle": "Editor and DJ, HeavyMusix"}


def tour_place(t):
    """schema.org Place for a tour date ("City, ST" or "City, Country"), so search engines can read the event."""
    city = t.get("city", "") or ""
    parts = [x.strip() for x in city.rsplit(",", 1)]
    addr = {"@type": "PostalAddress", "addressLocality": parts[0]}
    if len(parts) == 2:
        if re.fullmatch(r"[A-Z]{2}", parts[1]) and parts[1] not in ("UK",):
            addr["addressRegion"] = parts[1]
            addr["addressCountry"] = "CA" if parts[1] in ("ON", "QC", "BC", "AB", "MB", "NS", "NB", "SK") else "US"
        else:
            addr["addressCountry"] = parts[1]
    return {"@type": "Place", "name": t.get("venue") or parts[0], "address": addr}


def city_link(city):
    """The city in a band's tour date links to our shows page for that city, when there is one. Google had never
    read the city pages because only metal-shows.html linked to them (Search Console, Dec 27, 2026)."""
    k = re.sub(r"[^a-z0-9]+", "-", city.lower()).strip("-")
    return f'<a href="metal-shows/{k}.html">{esc(city)}</a>' if k and os.path.exists(f"metal-shows/{k}.html") else esc(city)


def tour_event(name, t):
    return {"@type": "MusicEvent", "name": f"{name} live in {t.get('city', '')}",
            "startDate": t["d"], "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "eventStatus": "https://schema.org/EventScheduled",
            "performer": {"@type": "MusicGroup", "name": name}, "location": tour_place(t),
            # Search Console, Dec 29, 2026: "Missing field description / image" on Events (caretaker).
            "image": SITE + "og/default.png",
            "description": f"{name} live" + (f" at {t['venue']}" if t.get("venue") else "") + (f" in {t['city']}" if t.get("city") else "") + "."}


def crumbs(*items):
    """Breadcrumb trail for Google: crumbs(("News", "news.html"), ("Story title", "news/x.html"))."""
    trail = [("Home", "")] + list(items)
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(trail)]}
pages = []   # (path, lastmod) for the sitemap


def fresh_dir(d):
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)


# ---------------------------------------------------------------- share pictures (1200x630, for Instagram/Facebook/Threads link previews)
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None
FONT = os.path.join("assets", "fonts", "DejaVuSans-Bold.ttf")


OG_STYLE = 3   # share pictures, version 2 (owner, Dec 7, 2026: "improve art"): stage lights, crowd throwing horns, real logo
_og_parts = {}


def _og_art():
    """Stage beams, the crowd and the site logo, made once per run (same look as the site and the Kit videos)."""
    if _og_parts:
        return _og_parts
    from PIL import ImageFilter, ImageChops
    import sys
    sys.path.insert(0, "scripts")
    import pro_look
    W, H = 1200, 630
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):   # deep red at the top fading to black, like a stage at night
        k = max(0.0, 1 - y / 520)
        d.line([(0, y), (W, y)], fill=(int(8 + 80 * k), int(4 + 4 * k), int(8 + 6 * k)))
    beams = Image.new("RGBA", (300, 158), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    for ox, ang, col in ((40, .35, (255, 40, 40)), (150, -.1, (255, 170, 60)), (250, -.4, (255, 40, 40)), (205, .2, (200, 200, 255))):
        import math
        L, sp = 190, .09
        bd.polygon([(ox, 0), (ox + math.sin(ang - sp) * L, math.cos(ang - sp) * L), (ox + math.sin(ang + sp) * L, math.cos(ang + sp) * L)], fill=col + (70,))
    beams = beams.filter(ImageFilter.GaussianBlur(4)).resize((W, H))
    bg.paste(beams, (0, 0), beams)
    crowd = pro_look.CROWD
    ch = 230                                                     # the whole crowd, small, tiled across the bottom
    crowd = crowd.resize((int(crowd.width * ch / crowd.height), ch), Image.LANCZOS)
    for x in range(-40, W, crowd.width - 40):
        bg.paste(crowd, (x, H - ch + 40), crowd)
    ban = Image.open(os.path.join("images", "brand", "banner.png")).convert("RGB")
    full = ban.crop((235, 115, 1265, 430))            # "HeavyMusix" + brand line, as on the site
    logo = full.resize((int(full.width * 118 / full.height), 118), Image.LANCZOS)
    _og_parts.update(bg=bg, logo=logo, lighter=ImageChops.lighter)
    return _og_parts


def share_picture(path, headline, footer, force=False):
    if Image is None or (os.path.exists(path) and not force):
        return
    W, H = 1200, 630
    art = _og_art()
    im = art["bg"].copy()
    box = (44, 26, 44 + art["logo"].width, 26 + art["logo"].height)
    im.paste(art["lighter"](im.crop(box), art["logo"]), box)
    d = ImageDraw.Draw(im)
    size = 60
    while size > 32:
        f = ImageFont.truetype(FONT, size)
        words, lines, cur = headline.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= W - 96:
                cur = t
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) * size * 1.16 <= 300:
            break
        size -= 4
    y = 168 + (300 - len(lines) * size * 1.16) / 2
    for ln in lines:
        d.text((50, y + 3), ln, font=f, fill=(0, 0, 0))            # shadow so it reads over the lights
        d.text((48, y), ln, font=f, fill=(244, 236, 220))
        y += size * 1.16
    d.rectangle([48, H - 66, 150, H - 61], fill=(209, 22, 31))
    d.text((48, H - 52), footer, font=ImageFont.truetype(FONT, 24), fill=(214, 204, 192))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)


# Redraw every share picture once when the style changes.
_og_mark = os.path.join("og", f".style-{OG_STYLE}")
OG_FORCE = Image is not None and not os.path.exists(_og_mark)


share_picture("og/default.png", "Unsigned metal from around the world + the heavy hitters you love",
              "heavymusix.com  ·  HeavyMusix Radio, news, bands", force=OG_FORCE or not os.path.exists("og/default.png"))

# ---------------------------------------------------------------- which bands a story mentions
bands = load_json("show/bands.json", {})
# YouTube placeholder channels are not bands: never link their name in stories (auditor, Dec 28, 2026: the word
# "Release" in a Judas Priest story linked to a band page called "Release").
NOT_A_BAND = {"Release", "Various Artists", "WWE"}
_names = sorted(((b["name"], k) for k, b in bands.items() if b.get("songs") and len(b.get("name", "")) >= 3 and b.get("name") not in NOT_A_BAND),
                key=lambda x: -len(x[0]))


COMMON_WORDS = {"Down", "Death", "Riot", "Kingdom", "Opeth Down"}   # band names that are also everyday words


def bands_in(text, title=""):
    found, taken = [], []
    for name, key in _names:
        if name in COMMON_WORDS and not re.search(r"(?<![\w])" + re.escape(name) + r"(?![\w])", title):
            continue  # only link these when the headline names them
        for m in re.finditer(r"(?<![\w])" + re.escape(name) + r"(?![\w])", text):
            if any(a <= m.start() < b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            if key not in found:
                found.append(key)
    return found


story_bands = {}
# "Listen to <band>" under story headlines (owner, Dec 1, 2026): news readers become radio listeners.
_early_roots = {x.get("v") for x in load_json("show/roots.json", [])}
_early_bad = {x["v"] for x in load_json("show/unplayable.json", {"songs": []}).get("songs", [])}
_band_ids = {}
for _x in load_json("show/catalog.json", []):
    if _x.get("v") and _x.get("b") and _x["v"] not in _early_roots and _x["v"] not in _early_bad:
        _band_ids.setdefault(_x["b"], []).append(_x["v"])
# Bands that get a page (songs in the catalog, same test as the band-page loop) and aren't blocked:
# a story links only these, so taking a band off never leaves dead "Bands in this story" links (Dec 27, 2026).
_page_keys = {_x["b"] for _x in load_json("show/catalog.json", []) if _x.get("b") and _x.get("v") not in _early_roots}

# ---------------------------------------------------------------- news stories
STORY_ART = {"News": "news", "Tours": "tours", "Shows": "tours", "Releases": "releases", "Arizona": "arizona", "Throwback": "throwback"}   # original HeavyMusix story pictures (owner approved, Dec 1, 2026)
# One block list for the whole site (Heavy, Dec 26, 2026).
def _nh(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", (s or "").replace("ł", "l").replace("Ł", "L").replace("ø", "o")).encode("ascii", "ignore").decode().lower())


_nhf = json.load(open("rotator/not_here.json", encoding="utf-8"))
NOT_HERE, NOT_FEST = {_nh(b) for b in _nhf["bands"]}, {_nh(b) for b in _nhf["festivals"]}


def clean_bill(bill):
    """The bill without blocked names; "" when a blocked name leads it (that show is theirs, so it isn't listed)."""
    names = [b.strip() for b in (bill or "").split(",") if b.strip()]
    if not names or any(_nh(n.split(":")[-1]) in NOT_HERE or _nh(n) in NOT_HERE for n in names[:1]):
        return ""
    keep = [n for n in names if _nh(n) not in NOT_HERE]
    return bill if len(keep) == len(names) else ", ".join(keep)


news = js_data("news.js", "NEWS")
_nhw = [n["title"] for n in news if any(_nh(n["title"]).startswith(b) for b in NOT_HERE if len(b) > 3)]   # a story ABOUT the band; a tour of ours that names one is fine
if _nhw:
    print("WARNING: a story names a band we don't cover (rotator/not_here.json):", _nhw[:5])
# Facts auditor, Dec 28, 2026: three headlines still named Deicide, Dark Funeral and Immolation (blocked Dec 27) in the
# middle of the title, which the check above missed. A blocked name anywhere in a headline is now a warning too.
_nhre = [re.compile(r"(?<![a-z0-9])" + re.escape(b.lower()) + r"(?![a-z0-9])") for b in _nhf["bands"] if len(b) > 3]
_nhw2 = [n["title"] for n in news if any(r.search(n["title"].lower()) for r in _nhre) and n["title"] not in _nhw]
if _nhw2:
    print("WARNING: a headline names a band on rotator/not_here.json (rewrite it without the name):", _nhw2[:5])
# Faster home page (owner, Dec 7, 2026): news-latest.js carries only the newest 40 stories plus the same helper
# functions, for pages that just show recent headlines (home, Arizona). The full news.js stays for the news page.
_nsrc = open("news.js", encoding="utf-8").read()
_tail = _nsrc[re.search(r"^\];[ \t]*$", _nsrc, re.M).end():]
with open("news-latest.js", "w", encoding="utf-8") as _f:
    _f.write("/* Built by scripts/build_pages.py from news.js: the newest 40 stories. Do not edit by hand. */\nvar NEWS = "
             + json.dumps(news[:40], ensure_ascii=False) + ";" + _tail)

# Credit AND link the outlets we use (owner, Dec 20, 2026: HeavyMusix tells zines "when our news uses
# your pieces, we credit and link you"). Known outlet names in a "Source:" line become links to the
# outlet's home page; unknown names stay plain text. Add outlets here as the news robot uses them.
SOURCE_SITES = {
    "Toilet ov Hell": "https://www.toiletovhell.com/", "Forgotten Scroll": "https://forgotten-scroll.net/",
    "Riff Relevant": "https://riffrelevant.com/",
    "Rock Sins": "https://www.rocksins.com/", "Everything Is Noise": "https://everythingisnoise.net/",
    "Rockmagazine.net": "https://rockmagazine.net/",
    "LA Metal Media": "https://www.lametalmedia.com/", "DC Heavy Metal": "https://dcheavymetal.com/",
    "Blabbermouth": "https://blabbermouth.net/", "Metal Injection": "https://metalinjection.net/",
    "No Clean Singing": "https://www.nocleansinging.com/", "Heavy Blog Is Heavy": "https://www.heavyblogisheavy.com/",
    "Invisible Oranges": "https://www.invisibleoranges.com/", "Decibel": "https://www.decibelmagazine.com/",
    "MetalSucks": "https://www.metalsucks.net/", "Revolver": "https://www.revolvermag.com/",
    "Loudwire": "https://loudwire.com/", "Kerrang!": "https://www.kerrang.com/", "Kerrang": "https://www.kerrang.com/",
    "Metal Hammer": "https://www.loudersound.com/metal-hammer", "Louder": "https://www.loudersound.com/",
    "Phoenix New Times": "https://www.phoenixnewtimes.com/", "BraveWords": "https://bravewords.com/",
    "Brave Words": "https://bravewords.com/", "Lambgoat": "https://lambgoat.com/", "Ghost Cult": "https://ghostcultmag.com/",
    "Angry Metal Guy": "https://www.angrymetalguy.com/", "Metal Insider": "https://www.metalinsider.net/",
    "Metal Storm": "https://metalstorm.net/", "Distorted Sound": "https://distortedsoundmag.com/",
    "Consequence": "https://consequence.net/", "Rolling Stone": "https://www.rollingstone.com/",
    "Billboard": "https://www.billboard.com/", "Bandcamp Daily": "https://daily.bandcamp.com/",
    "Chaoszine": "https://www.chaoszine.net/", "ThePRP": "https://www.theprp.com/",
    "Season of Mist": "https://www.season-of-mist.com/", "Metal Blade Records": "https://www.metalblade.com/",
    "Atom Splitter PR": "https://www.atomsplitterpr.com/", "International Judo Federation": "https://www.ijf.org/",
    "The Metalverse": "https://www.themetalverse.net/", "Metalverse": "https://www.themetalverse.net/",
    "Blaze Radio": "https://www.blazeradioonline.com/", "KAMP Student Radio": "https://studentmedia.arizona.edu/kamp-radio",
    "The State Press": "https://www.statepress.com/", "State Press": "https://www.statepress.com/",
    "Westword": "https://www.westword.com/", "Exclaim!": "https://exclaim.ca/", "Exclaim": "https://exclaim.ca/",
    "Tucson Weekly": "https://www.tucsonweekly.com/",
    "MetalTalk": "https://metaltalk.net/", "Illinois Entertainer": "https://illinoisentertainer.com/",
    "The Lumberjack": "https://jackcentral.org/",
    "Mesa Legend": "https://mesalegend.com/",
    "Metal-Roos": "https://metal-roos.com.au/", "Metal Roos": "https://metal-roos.com.au/",
    "Bark at the News": "https://barkatthenews.com/", "HM Magazine": "https://hmmagazine.com/",
    "MetalBite": "https://www.metalbite.com/",
    "Metal Nation": "https://metalnation.com/", "Heavy Music HQ": "https://heavymusichq.com/",
    "Metal Devastation Radio": "https://metaldevastationradio.com/",
}


def src_links(line):
    """'Source: Blabbermouth, Metal Injection' -> each known outlet linked (new tab), the rest plain."""
    m = re.match(r"(?i)(source:\s*)(.*)", line)
    if not m:
        return esc(line)
    names = [x.strip() for x in re.split(r",|\band\b|;", m.group(2)) if x.strip()]
    out = []
    for nm in names:
        url = SOURCE_SITES.get(nm)
        out.append(f'<a href="{url}" target="_blank" rel="noopener">{esc(nm)}</a>' if url else esc(nm))
    return esc(m.group(1)) + ", ".join(out)

_old_news = {f[:-5] for f in os.listdir("news") if f.endswith(".html")} if os.path.isdir("news") else set()
_moved = load_json("news/moved.json", {})   # kept in news/ so every robot that saves the stories saves it too
fresh_dir("news")
for i, n in enumerate(news):
    slug = slug_of(n)
    paras = "".join(f'<p class="src">{src_links(p)}</p>' if re.match(r"(?i)source:", p) else f"<p>{esc(p)}</p>"
                    for p in n["text"])
    more = [m for m in news if m is not n][:6]
    in_story = [k for k in bands_in(n["title"] + " " + " ".join(n["text"]), n["title"])
                if k in _page_keys and _nh(bands[k]["name"]) not in NOT_HERE]
    for k in in_story:
        story_bands.setdefault(k, []).append(n)
    chips = ("<h2 class=\"sub\">Bands in this story</h2>" +
             go_tiles([(f"bands/{k}.html", bands[k]["name"], "&#9654;&#xFE0E;") for k in in_story], "Bands in this story")
             ) if in_story else ""
    share_picture(f"og/{slug}.png", n["title"], f"heavymusix.com  ·  {n['tag']}  ·  {fmt_date(n['date'])}", force=OG_FORCE)
    body = f"""<section><div class="wrap">
    <article class="post story">
      <span class="tag">{esc(n['tag'])}</span>
      <div class="date muted"><time datetime="{n['date']}">{fmt_date(n['date'])}</time> &middot; By <a href="about.html#heavy">Heavy</a> &middot; <a href="about.html#news-standards">How we write the news</a></div>
      <h1>{esc(n['title'])}</h1>
      {''.join(f'<div class="btns"><button type="button" class="btn playband" data-playband="{esc(",".join(_band_ids[k]))}" data-label="{esc(bands[k]["name"])}">&#9654;&#xFE0E; Listen to {esc(bands[k]["name"])}</button></div>' for k in in_story[:1] if _band_ids.get(k))}
      <img class="storyart" src="images/story/{STORY_ART.get(n['tag'], 'default')}.svg" alt="" width="800" height="400" decoding="async">
      {paras}
      <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this story</button><button type="button" class="sharebtn" data-follow aria-controls="hmx-follow" aria-expanded="false">Follow HeavyMusix</button></div>
      {chips}
    </article>
    <h2 class="sub">More metal news</h2>
    <ul class="morenews">{''.join(f'<li><a href="news/{slug_of(m)}.html">{esc(m["title"])}</a><span class="wsrc">{fmt_date(m["date"])}</span></li>' for m in more)}</ul>
    {go_tiles([("news.html", "All metal news", "&#9733;&#xFE0E;"), ("feed.xml", "News feed (RSS)", "&#8767;&#xFE0E;", 'target="_blank" rel="noopener"')])}
</div></section>"""
    desc = cut(n["text"][0], 155)
    ld = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": cut(n["title"], 110),
          "datePublished": n["date"] + "T05:00:00-07:00", "dateModified": n["date"] + "T05:00:00-07:00",
          "articleSection": n["tag"], "description": desc,
          "author": HEAVY, "publisher": ORG, "isAccessibleForFree": True,
          "mainEntityOfPage": f"{SITE}news/{slug}.html"}
    ld["image"] = f"{SITE}og/{slug}.png"
    page(f"news/{slug}.html", f"{n['title']} | HeavyMusix", desc, body, nav="news.html",
         ld=[ld, crumbs(("News", "news.html"), (n["title"][:80], f"news/{slug}.html"))], image=f"og/{slug}.png")
    pages.append((f"news/{slug}.html", n["date"]))

# Moved stories (Dec 29, 2026): a story's address comes from its headline, so a changed headline used to leave the old
# address dead. news/moved.json maps old address -> new one and each old address gets a small forwarding page.
# A headline changed on the same date is noticed here and added by itself; a story taken off on purpose gets none.
def _moved_stories():
    moved = dict(_moved)
    live = {slug_of(n) for n in news}
    fresh = live - _old_news
    for old in sorted(_old_news - live - set(moved)):
        near = [(difflib.SequenceMatcher(None, old[11:], s[11:]).ratio(), s) for s in fresh if s[:10] == old[:10]]
        if near and max(near)[0] >= 0.6:
            moved[old] = max(near)[1]
    for old, new in list(moved.items()):
        hops = 0
        while new not in live and new in moved and hops < 10:   # renamed twice: go straight to the newest
            new, hops = moved[new], hops + 1
        moved[old] = new
        if old in live or new not in live:
            continue
        with open(f"news/{old}.html", "w", encoding="utf-8") as f:
            f.write('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>This story moved | HeavyMusix</title>'
                    '<meta name="viewport" content="width=device-width, initial-scale=1">'
                    f'<link rel="canonical" href="{SITE}news/{new}.html"><meta http-equiv="refresh" content="0; url=/news/{new}.html">'
                    f'</head><body><main><h1>This story moved</h1><p><a href="/news/{new}.html">Read it here</a></p></main></body></html>\n')
    with open("news/moved.json", "w", encoding="utf-8") as f:
        json.dump(moved, f, ensure_ascii=False, indent=1)
        f.write("\n")
_moved_stories()

# ---------------------------------------------------------------- RSS feed
items = []
for n in news[:40]:
    y, m, d = map(int, n["date"].split("-"))
    when = format_datetime(datetime.datetime(y, m, d, 5, 0, tzinfo=AZ))
    url = f"{SITE}news/{slug_of(n)}.html"
    text = " ".join(p for p in n["text"] if not re.match(r"(?i)source:", p))
    items.append(f"""  <item>
    <title>{esc(n['title'])}</title>
    <link>{url}</link>
    <guid isPermaLink="true">{url}</guid>
    <pubDate>{when}</pubDate>
    <category>{esc(n['tag'])}</category>
    <description>{esc(text)}</description>
  </item>""")
with open("feed.xml", "w", encoding="utf-8") as f:
    f.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>HeavyMusix: metal news from around the world</title>
  <link>{SITE}news.html</link>
  <atom:link href="{SITE}feed.xml" rel="self" type="application/rss+xml"/>
  <description>Metal news written by HeavyMusix: new albums, tours, festivals, the underground and Arizona metal.</description>
  <language>en-us</language>
  <lastBuildDate>{format_datetime(datetime.datetime.now(AZ))}</lastBuildDate>
{chr(10).join(items)}
</channel>
</rss>
""")

# ---------------------------------------------------------------- bands
# No genre labels anywhere on the site (owner, Nov 21, 2026): it's metal, period.

catalog = load_json("show/catalog.json", [])
_roots_vids = {x.get("v") for x in load_json("show/roots.json", [])}
catalog = [x for x in catalog if x.get("v") not in _roots_vids]   # classical/jazz never on the site
UNPLAYABLE = {x["v"] for x in load_json("show/unplayable.json", {"songs": []}).get("songs", [])}
SONGINFO = load_json("show/songinfo.json", {})


def song_meta(v):
    """Album and year, ONLY when checked against a second source ("ok": true). The automatic lookup
    has known mistakes (e.g. Master of Puppets listed on the 1991 album), so unchecked entries never show."""
    i = SONGINFO.get(v) or {}
    if not i.get("ok") or not i.get("al"):
        return ""
    return f'{i["al"]} ({i["y"]})' if i.get("y") else i["al"]
try:
    _HIST_FOR_BANDS = js_data("history.js", "HISTORY")
except Exception:
    _HIST_FOR_BANDS = {}
band_history = {}   # band key -> [(month-day key, history item)], so band pages can show their history moments
for _hk, _items in _HIST_FOR_BANDS.items():
    for _h in _items:
        if _h.get("band"):
            band_history.setdefault(_h["band"], []).append((_hk, _h))



def play_button(v, label):
    """Play button, or a YouTube link for songs whose owners only allow them on YouTube."""
    if v in UNPLAYABLE:
        return (f'<a class="playbtn yt" href="https://www.youtube.com/watch?v={esc(v)}" target="_blank" rel="noopener" '
                f'aria-label="{esc(label)} (plays on YouTube, opens a new tab)">&#9654;&#xFE0E; YouTube &#8599;</a>')
    return (f'<button type="button" class="playbtn" data-v="{esc(v)}" data-label="{esc(label)}" '
            f'aria-label="Play {esc(label)}">&#9654;&#xFE0E; Play</button>')
eps = load_json("show/episodes.json", {}).get("episodes", [])
live = [e for e in eps if e.get("status") == "live"]
where = lambda b: ", ".join(x for x in (b.get("city"), b.get("region"), b.get("country")) if x)
fresh_dir("bands")
# Show and club helpers (used by band pages, Arizona shows and the worldwide shows)
VENUES = js_data("venues.js", "VENUES") if os.path.exists("venues.js") else {}

def age_html(show, short=False):
    """Age limit pill (owner, Dec 20, 2026). Only from the show's own listing or the venue's own policy; unknown says so."""
    a = (show or {}).get("age", "")
    if a:
        return f'<span class="sage" title="Age limit for this show">{esc(a)}</span>'
    return ('<span class="sage unk" title="The venue hasn\'t posted an age limit for this show yet">'
            + ("Age: not posted" if short else "Age limit not posted yet") + "</span>")


def show_rows(lst):
    if not lst:
        return '<p class="muted">No metal shows on the calendar yet. Check back soon.</p>'
    return '<ul class="morenews">' + "".join(
        f'<li class="srow" data-date="{s["date"]}" data-city="{esc(s["city"])}">{show_badge(s["date"])}<strong>{esc(s["bands"])}</strong><span class="wsrc">'
        f'{datetime.date.fromisoformat(s["date"]).strftime("%a, %b %-d")} &middot; {esc(s["venue"])}, {esc(s["city"])}{(" &middot; " + esc(VENUES[s["venue"]]["community"])) if VENUES.get(s["venue"], {}).get("community") else ""}</span>{age_html(s)}{venue_html(s["venue"], s)}</li>'
        for s in lst) + "</ul>"


def show_badge(date):
    """Tonight / This weekend badge (owner, Dec 1, 2026), same rules as showWeekendSoon() in shows.js."""
    d = datetime.date.fromisoformat(date)
    days = (d - TODAY).days
    if days == 0:
        return '<span class="sbadge">Tonight</span>'
    if 0 < days <= 6 and d.weekday() in (4, 5, 6):
        return '<span class="sbadge wk">This weekend</span>'
    return ""


def calendar_html(s):
    """Add to calendar: an all-day Google Calendar event (same as calendarLink() in venues.js). s["where"], if given,
    is the full place for shows outside Arizona ("Las Vegas, NV")."""
    d = datetime.date.fromisoformat(s["date"])
    url = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + quote(f'{s["bands"]} at {s["venue"]}', safe="")
           + f'&dates={d:%Y%m%d}/{d + datetime.timedelta(days=1):%Y%m%d}&location=' + quote(f'{s["venue"]}, ' + (s.get("where") or f'{s["city"]}, AZ'), safe="")
           + "&details=" + quote("Found on HeavyMusix: https://heavymusix.com/arizona-metal-shows.html", safe=""))
    return (f'<a class="vcal" href="{url}" target="_blank" rel="noopener" aria-label="Add {esc(s["bands"])} at {esc(s["venue"])} '
            f'to Google Calendar (opens in a new tab)">&#43; Add to calendar</a>')


def venue_html(name, show=None):
    """Address, tap-to-call, Directions and Add to calendar (same markup as venueDetails() in venues.js)."""
    v = VENUES.get(name)
    cal = calendar_html(show) if show else ""
    if not v:
        return f'<span class="vlinks">{cal}</span>' if cal else ""
    full = f'{v["address"]}, {v["city"]}, AZ {v.get("zip", "")}'.strip()
    maps = "https://www.google.com/maps/dir/?api=1&destination=" + quote(f"{name}, {full}", safe="")
    call = (f'<a class="vcall" href="tel:+1{re.sub(r"[^0-9]", "", v["phone"])}" aria-label="Call {esc(name)} at {esc(v["phone"])}">&#9742;&#xFE0E; {esc(v["phone"])}</a>'
            if v.get("phone") else "")
    comm = f'<span class="vaddr vcomm">On {esc(v["community"])} land</span>' if v.get("community") else ""
    comm += f'<span class="vaddr vkids">Ages: {esc(v["kids"])}</span>' if v.get("kids") else ""
    comm += f'<span class="vaddr vkids">Merch: {esc(v["merch"])}</span>' if v.get("merch") else ""   # Fair venue (Dec 24, 2026)
    return (f'<details class="vdet"><summary>Club info</summary><span class="vname">{esc(name)}</span><span class="vaddr">{esc(full)}</span>{comm}<span class="vlinks">{call}'
            f'<a class="vdir" href="{maps}" target="_blank" rel="noopener" aria-label="Directions to {esc(name)} (opens Google Maps in a new tab)">&#10148;&#xFE0E; Directions</a>{cal}</span></details>')


# Clubs outside Arizona (owner, Dec 20, 2026: "click the date and band or vice versa and club data comes up"):
# show/venues_world.json {"<Venue> | <City, ST or City, Country>": {"address", "phone", "kids", "src": [..]}}, each detail
# confirmed on the venue's own site plus one more source by the nightly world-shows task. Never guessed.
WVENUES = load_json("show/venues_world.json", {})


def world_venue_html(venue, place, show):
    """Club info for any show: Arizona clubs from venues.js, others from venues_world.json, else a map search."""
    if not venue:
        return ""
    if place.endswith(", AZ") and VENUES.get(venue):
        return venue_html(venue, dict(show, venue=venue, city=place[:-4]))
    v = WVENUES.get(f"{venue} | {place}") or {}
    cal = calendar_html(dict(show, venue=venue, where=place))
    if v.get("address"):
        full = f'{v["address"]}'
        maps = "https://www.google.com/maps/dir/?api=1&destination=" + quote(f"{venue}, {full}", safe="")
        call = (f'<a class="vcall" href="tel:{esc(re.sub(r"[^0-9+]", "", v["phone"]))}" aria-label="Call {esc(venue)} at {esc(v["phone"])}">&#9742;&#xFE0E; {esc(v["phone"])}</a>'
                if v.get("phone") else "")
        kids = f'<span class="vaddr vkids">Ages: {esc(v["kids"])}</span>' if v.get("kids") else ""
        kids += f'<span class="vaddr vkids">Merch: {esc(v["merch"])}</span>' if v.get("merch") else ""   # Fair venue (Dec 24, 2026)
        return (f'<details class="vdet"><summary>Club info</summary><span class="vname">{esc(venue)}</span><span class="vaddr">{esc(full)}</span>{kids}<span class="vlinks">{call}'
                f'<a class="vdir" href="{maps}" target="_blank" rel="noopener" aria-label="Directions to {esc(venue)} (opens Google Maps in a new tab)">&#10148;&#xFE0E; Directions</a>{cal}</span></details>')
    maps = "https://www.google.com/maps/search/?api=1&query=" + quote(f"{venue}, {place}", safe="")
    return (f'<details class="vdet"><summary>Club info</summary><span class="vname">{esc(venue)}</span><span class="vaddr">{esc(place)}</span>'
            f'<span class="vaddr vnote">We haven\'t checked this club\'s address and phone yet. The map finds it for you.</span><span class="vlinks">'
            f'<a class="vdir" href="{maps}" target="_blank" rel="noopener" aria-label="Find {esc(venue)} on the map (opens Google Maps in a new tab)">&#10148;&#xFE0E; Map</a>{cal}</span></details>')


exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "festivals_part.py"), encoding="utf-8").read())   # festivals and cruises (Heavy, Dec 26, 2026)

for key, b in bands.items():
    songs = [s for s in catalog if s.get("b") == key]
    songs.sort(key=lambda s: s["v"] != b.get("lead"))   # "lead" in bands.json: the song Heavy picked goes first (Jan 1, 2027)
    if not songs:
        continue
    loc = where(b)
    bits = [x for x in (loc,) if x]
    # Thin pages don't get indexed by Google, so band pages also show real data we already have:
    # history moments, news, and other bands from the same place. (Album/year data in songinfo.json
    # has known mistakes, e.g. Master of Puppets listed on the 1991 album, so it stays off pages until checked.)
    intro = b.get("bio") or (f"{b['name']} is a metal band"
                             + (f" from {loc}" if loc else "")
                             + (". HeavyMusix Radio plays 1 song" if len(songs) == 1 else f". HeavyMusix Radio plays {len(songs)} of their songs")
                             + ". Hit play on any song below to hear it free, right here, while you keep browsing.")
    # "More metal from ..." (owner, Dec 1, 2026: "from USA" is too broad): same city first, then same state or
    # region (Arizona bands show "More Arizona metal"), and only then the country, written naturally ("the USA").
    def _near(x):
        if b.get("city") and x.get("city") == b.get("city") and x.get("region") == b.get("region"):
            return 0
        if b.get("region") and x.get("region") == b.get("region") and x.get("country") == b.get("country"):
            return 1
        if b.get("country") and x.get("country") == b.get("country"):
            return 2
        return 9
    _same_place = [k for k, x in bands.items() if k != key and x.get("songs")
                   and any(c.get("b") == k for c in catalog) and _near(x) < 9]
    _same_place.sort(key=lambda k: (_near(bands[k]), not bands[k].get("merch_deal"), bands[k]["name"].lower()))   # closest first, then HeavyMusix bands
    _tier = _near(bands[_same_place[0]]) if _same_place else 9
    _same_place = [k for k in _same_place if _near(bands[k]) <= 1]
    _the = {"USA": "the USA", "UK": "the UK", "Netherlands": "the Netherlands", "Czech Republic": "the Czech Republic",
            "Philippines": "the Philippines", "United States": "the USA", "United Kingdom": "the UK"}
    if _tier == 0:
        _more_title = f"More metal from {b['city']}"
    elif _tier == 1:
        _more_title = f"More {b['region']} metal"
    # Country-only matches are dropped (owner, Dec 1, 2026, decision #14): a country list is random, a local scene isn't.
    else:
        _more_title = ""
    more_place = (f'<h2 class="sub">{esc(_more_title)} on HeavyMusix Radio</h2>'
                  + go_tiles([(f"bands/{k}.html", bands[k]["name"], "&#9654;&#xFE0E;") for k in _same_place[:4]], _more_title)
                  ) if _same_place and _more_title else ""
    if b.get("region") == "Arizona":   # Arizona bands always point to the local scene (owner, Dec 1, 2026)
        more_place += '<div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="arizona.html"><span class="tile-ico" aria-hidden="true">&#9873;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Arizona metal scene</span></span><span class="tile-arrow" aria-hidden="true"></span></a><a class="hm-tile hm-go" href="arizona-metal-shows.html"><span class="tile-ico" aria-hidden="true">&#9873;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Arizona shows this week</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>'
    _hist = sorted(band_history.get(key, []), key=lambda t: (t[0] != TODAY.strftime("%m-%d"), t[1].get("year", 0)))   # today's moment first
    hist_html = ('<h2 class="sub">' + esc(b['name']) + ' in metal history</h2><ul class="morenews">'
                 + "".join(f'<li><a href="history/{esc(hk)}.html">{"On this day: " if hk == TODAY.strftime("%m-%d") else ""}{esc(datetime.date(2000, *map(int, hk.split("-"))).strftime("%B %-d"))}, {h.get("year", "")}</a>'
                           f'<span>{esc(h.get("text", ""))}</span></li>' for hk, h in _hist[:3])
                 + "</ul>"
                 + (('<details class="morebox"><summary>More ' + esc(b['name']) + ' history</summary><ul class="morenews">'
                     + "".join(f'<li><a href="history/{esc(hk)}.html">{esc(datetime.date(2000, *map(int, hk.split("-"))).strftime("%B %-d"))}, {h.get("year", "")}</a>'
                               f'<span>{esc(h.get("text", ""))}</span></li>' for hk, h in _hist[3:6])
                     + "</ul></details>") if len(_hist) > 3 else "")) if _hist else ""
    # Outside links (owner, Dec 1, 2026, decision 15d, replacing the Nov 29 "no links unless signed" rule):
    # EVERY band gets ONE small "Official site" link at the very bottom of its page, only once the address is
    # confirmed as the band's own ("official": url, "official_ok": true in show/bands.json). Bloodline bands
    # ("merch_deal": true) get the HeavyMusix shop "Buy merch" button up top; the band's own store, Bandcamp
    # and socials are never shown, so merch sales stay with the HeavyMusix shop. Clicks are counted (GoatCounter)
    # to review after 30 days (from Dec 2, 2026).
    _shop = (b.get("links") or {}).get("merch") if b.get("merch_deal") else None
    links = {"merch": _shop} if _shop else {}
    _official = b.get("official") if b.get("official_ok") and str(b.get("official", "")).startswith("https://") else None
    official_html = (f'<p class="offsite"><a href="{esc(_official)}" target="_blank" rel="noopener" data-leave '
                     f'data-goatcounter-click="out-{esc(key)}" data-goatcounter-title="Official site: {esc(b["name"])}">'
                     f'{esc(b["name"])} official site<span class="hmx-sr"> (opens a new tab)</span> <span aria-hidden="true">&#8599;</span></a></p>') if _official else ""
    # Discography (owner, Nov 29, 2026): every album with its year, oldest first; the band's most popular
    # albums are marked "Fan favorite" in words (never color alone). Data: "albums": [{"t", "y", "top"}].
    _albs = sorted([a for a in (b.get("albums") or []) if a.get("t")], key=lambda a: (a.get("y") or 9999, a["t"].lower()))
    # Who played on each album (owner, Dec 4, 2026): "m": [{"n": "Name", "r": "vocals"}], only names
    # confirmed on two independent sources (majority wins if they disagree; otherwise leave "m" out).
    def _lineup(a):
        _m = [x for x in (a.get("m") or []) if x.get("n")]
        if not _m:
            return ''
        # folded so long album lists stay short (owner, Dec 7, 2026); one tap shows who played
        return ('<details class="lineup"><summary>Lineup</summary>' + ', '.join(esc(x["n"]) + (f' ({esc(x["r"])})' if x.get("r") else '') for x in _m) + '</details>')
    _alb_li = [f'<li><strong>{esc(a["t"])}</strong><span>{esc(str(a.get("y") or ""))}'
               + (' &middot; Fan favorite' if a.get("top") else '') + '</span>' + _lineup(a) + '</li>' for a in _albs]
    _tops = [a for a in _albs if a.get("top")]
    disc_html = ""
    if _albs:
        disc_html = ('<h2 class="sub">' + esc(b['name']) + ' albums, in order</h2>'
                     + (f'<p>Most popular: {esc(", ".join(a["t"] + (" (" + str(a["y"]) + ")" if a.get("y") else "") for a in _tops))}.</p>' if _tops else '')
                     + '<ul class="morenews">' + "".join(_alb_li[:5]) + '</ul>'
                     + (f'<details><summary>Show all {len(_albs)} albums</summary><ul class="morenews">' + "".join(_alb_li[5:]) + '</ul></details>' if len(_alb_li) > 5 else ''))
    # Tour dates (owner, Nov 29, 2026): upcoming shows only, with the date they were last checked.
    # No ticket links (owner's no-outside-links rule). Data: "tour": [{"d": "YYYY-MM-DD", "city", "venue"}], "tour_checked".
    _tour = sorted([t for t in (b.get("tour") or []) if t.get("d", "") >= TODAY.isoformat()], key=lambda t: t["d"])
    tour_html = ""
    if _tour:
        _tli = [f'<li class="srow"><strong>{esc(fmt_date(t["d"]))}</strong><span>{", ".join(x for x in (esc(t.get("venue") or ""), city_link(t.get("city") or "")) if x)}</span>{age_html(t, short=True)}'
                f'{world_venue_html(t.get("venue", ""), t.get("city", ""), {"date": t["d"], "bands": b["name"]})}</li>' for t in _tour]
        # Weekly UX review (Dec 2, 2026): the next 5 dates show, plus any Arizona dates (our home fans), the rest one tap away.
        _az = [bool(re.search(r'(,\s*AZ\b|Arizona)', t.get("city") or "")) for t in _tour]
        _show = [li for i, li in enumerate(_tli) if i < 5 or _az[i]]
        _rest = [li for i, li in enumerate(_tli) if not (i < 5 or _az[i])]
        tour_html = ('<h2 class="sub" id="tour">' + esc(b['name']) + ' tour dates</h2><ul class="morenews">' + "".join(_show) + '</ul>'
                     + (f'<details><summary>Show {len(_rest)} more dates</summary><ul class="morenews">' + "".join(_rest) + '</ul></details>' if _rest else '')
                     + (f'<p class="wupd">Dates checked {esc(fmt_date(b["tour_checked"]))}. Always confirm with the venue before you go.</p>' if b.get("tour_checked") else ''))
    # Next show up top (Heavy, Dec 28, 2026: "I like the ideas"): fans come for tour dates, which sit about 2 phone
    # screens down, so one line under the band's city answers it and jumps to the list.
    next_html = (f'<p class="nextshow"><a href="bands/{esc(key)}.html#tour" data-goatcounter-click="next-show">Next show: '
                 f'{esc(datetime.date.fromisoformat(_tour[0]["d"]).strftime("%b %-d, %Y"))}, {esc(_tour[0].get("city") or "")}'
                 + (f' &middot; {len(_tour)}&nbsp;dates' if len(_tour) > 1 else '') + '</a></p>') if _tour else ''
    link_html = "".join(f'<a class="btn ghost" href="{esc(v)}">{esc("Band merch" if k == "merch" else k.capitalize())}</a>'
                        for k, v in links.items())
    on_eps = [e for e in live if any(s.get("b") == key for s in e.get("songs", []))]
    song_list = "".join(
        f'<li>{play_button(s["v"], b["name"] + " – " + s["t"])}'
        f'<span class="sinfo"><strong>{esc(s["t"])}</strong>'
        + (f' <span class="muted">from {esc(song_meta(s["v"]))}</span>' if song_meta(s["v"]) else '')
        + '</span></li>' for s in songs)
    body = f"""<section class="hero bandhero"><div class="wrap"><div class="bandposter">
  <p class="kicker">{'HeavyMusix Bloodline' if b.get('merch_deal') else 'HeavyMusix unsigned pick' if b.get('unsigned') and b.get('signed_up') else 'On HeavyMusix Radio'}</p>
  <h1>{esc(b['name'])}</h1>
  <p class="lead">{esc(' · '.join(bits))}</p>{next_html}
  <div class="btns">{(f'<button type="button" class="btn playband" data-playband="{esc(",".join(("!" if s["v"] == b.get("lead") else "") + s["v"] for s in songs if s["v"] not in UNPLAYABLE))}" data-label="{esc(b["name"])}" aria-label="{esc(_playall_aria(b["name"], songs))}">&#9654;&#xFE0E; {esc(_playall_text(songs))}</button>') if any(s["v"] not in UNPLAYABLE for s in songs) else ''}<button type="button" class="btn ghost mystar" data-myband="{esc(key)}" data-name="{esc(b['name'])}" aria-pressed="false">&#9734;&#xFE0E; Add to My bands</button></div></div>
  <p>{esc(intro)}</p>
  {f'<div class="btns">{link_html}</div>' if link_html else ''}
  <details class="listenbox"{' open' if len(songs) <= 3 else ''}><summary><span class="lb-icon" aria-hidden="true">&#9654;&#xFE0E;</span> Listen: {len(songs)} song{'s' if len(songs) != 1 else ''} on HeavyMusix Radio</summary>
  <ul class="songs">{song_list}</ul></details>
  </div></section>
{GOTBAND}
<section><div class="wrap">
  {tour_html}{fest_line(key)}
  {disc_html}
  {('<h2 class="sub">' + esc(b['name']) + ' in the news</h2><ul class="morenews">' + ''.join(f'<li><a href="news/{slug_of(m)}.html">{esc(m["title"])}</a><span class="wsrc">{fmt_date(m["date"])}</span></li>' for m in story_bands.get(key, [])[:3]) + '</ul>' + (('<details class="morebox"><summary>More ' + esc(b['name']) + ' news</summary><ul class="morenews">' + ''.join(f'<li><a href="news/{slug_of(m)}.html">{esc(m["title"])}</a><span class="wsrc">{fmt_date(m["date"])}</span></li>' for m in story_bands.get(key, [])[3:8]) + '</ul></details>') if len(story_bands.get(key, [])) > 3 else '')) if story_bands.get(key) else ''}
  {hist_html}
  {more_place}
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this band</button></div>
  <details class="followbox"><summary>In {esc(b['name'])}? Add the HeavyMusix Radio badge to your site</summary>
    <p><img src="assets/badge.svg" alt="Played on HeavyMusix Radio" width="240" height="64"></p>
    <p>Copy this into your website or link page:</p>
    <pre class="snippet">&lt;a href="{SITE}bands/{esc(key)}.html"&gt;&lt;img src="{SITE}assets/badge.svg" alt="Played on HeavyMusix Radio" width="240" height="64"&gt;&lt;/a&gt;</pre>
  </details>
  {('<p class="wupd">Played on ' + ', '.join(f'<a href="episodes/{e["n"]}.html">Show #{e["n"]}</a>' for e in on_eps) + '.</p>') if on_eps else ''}
  <div class="hm-tiles go-tiles go-wide"><a class="hm-tile hm-go" href="bands.html"><span class="tile-ico" aria-hidden="true">&#129304;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Find another band</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
  {official_html}
</div></section>"""
    # Search (Nov 30, 2026): pages with a finished bio target what fans actually type,
    # "<band> tour dates", "<band> albums", "<band> bio", and describe the band in its own words.
    _tour_up = [t for t in (b.get("tour") or []) if t.get("d", "") >= TODAY.isoformat()]
    if b.get("bio"):
        _first = re.split(r"(?<=[.!?])\s", b["bio"].strip(), maxsplit=1)[0]
        _next = (f" Next show: {fmt_date(_tour_up[0]['d'])}, {_tour_up[0].get('city', '')}." if _tour_up else "")
        desc = f"{_first}{_next} Bio, albums, tour dates and free songs on HeavyMusix."
        _what = "Bio, Albums & Tour Dates" if _tour_up else "Bio, Albums & Songs"
        title = f"{b['name']}: {_what} | HeavyMusix"
    else:
        desc = (f"{b['name']}: metal from {loc}. Listen to {len(songs)} song{'s' if len(songs) != 1 else ''} free on HeavyMusix Radio."
                if loc else f"{b['name']} on HeavyMusix Radio: listen to {len(songs)} songs free.")
        title = f"{b['name']} | Metal{' from ' + (b.get('city') or b.get('country')) if (b.get('city') or b.get('country')) else ''} | HeavyMusix"
    ld = {"@context": "https://schema.org", "@type": "MusicGroup", "name": b["name"], "url": f"{SITE}bands/{key}.html"}
    ld["genre"] = "Metal"
    if loc: ld["foundingLocation"] = {"@type": "Place", "name": loc}
    if b.get("bio"): ld["description"] = b["bio"]
    if _official: ld["sameAs"] = [_official]
    if b.get("albums"):
        ld["album"] = [dict({"@type": "MusicAlbum", "name": a["t"], "datePublished": a.get("rd") or str(a.get("y", ""))},
                            **({"contributor": [{"@type": "Person", "name": x["n"]} for x in a["m"] if x.get("n")]} if a.get("m") else {}))
                       for a in b["albums"] if a.get("t")]
    if _tour_up:
        ld["event"] = [tour_event(b["name"], t) for t in _tour_up[:20]]
    page(f"bands/{key}.html", title,
         cut(desc, 160), body, nav="bands.html", ld=[ld, crumbs(("Bands", "bands.html"), (b["name"], f"bands/{key}.html"))], gotband=False,
         image=f"og/band-{key}.png" if os.path.exists(f"og/band-{key}.png") else "og/default.png")   # the band's own share card (Dec 10, 2026)
    pages.append((f"bands/{key}.html", TODAY.isoformat()))

# ---------------------------------------------------------------- radio show episodes
fresh_dir("episodes")
for e in live:
    tracks = "".join(f'<li><a href="bands/{esc(s["b"])}.html">{esc(s["band"])}</a> &ndash; {esc(s["song"])}</li>'
                     for s in e.get("songs", []))
    body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">HeavyMusix Radio Show{(' &middot; ' + esc(e['live'])) if e.get('live') else ''}</p>
  <h1>{esc(e['title'])}</h1>
  <p class="lead">Unsigned bands you should hear, right next to the heavy hitters you love. Hosted by Heavy.</p>
  <button type="button" class="btn playep" data-n="{e['n']}">&#9654;&#xFE0E; Play Show #{e['n']}</button>
  <h2 class="sub">Track list</h2>
  <ol class="tracks">{tracks}</ol>
  <div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="show.html"><span class="tile-ico" aria-hidden="true">&#9835;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">All episodes</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
</div></section>"""
    names = ", ".join(dict.fromkeys(s["band"] for s in e.get("songs", [])))
    page(f"episodes/{e['n']}.html", f"{e['title']} | HeavyMusix Radio",
         cut(f"{e['title']}: {names}", 160), body, nav="show.html")
    pages.append((f"episodes/{e['n']}.html", (e.get("live") or TODAY.isoformat())[:10]))

# ---------------------------------------------------------------- Arizona shows this week
_az_raw = js_data("shows.js", "SHOWS")
if any(clean_bill(s["bands"]) != s["bands"] for s in _az_raw if s["date"] >= TODAY.isoformat()):
    print("WARNING: shows.js lists a band we don't cover (rotator/not_here.json); take it out")
shows = sorted(({**s, "bands": clean_bill(s["bands"])} for s in _az_raw if s["date"] >= TODAY.isoformat() and clean_bill(s["bands"])),
               key=lambda s: (s["date"], s["city"]))
week_end = (TODAY + datetime.timedelta(days=7)).isoformat()
this_week = [s for s in shows if s["date"] < week_end]
later = [s for s in shows if s["date"] >= week_end][:60]


cities = sorted({s["city"] for s in shows})
# Show of the week (owner, Dec 7, 2026): the biggest bill in the next 7 days (most bands; earliest wins a tie). Picked by
# the size of the bill only, never by any deal.
_wk = sorted(this_week, key=lambda x: (-len([b for b in x["bands"].split(",") if b.strip()]), x["date"]))
show_week = ""
if _wk:
    _s = _wk[0]
    _d = datetime.date.fromisoformat(_s["date"])
    show_week = (f'<div class="showweek"><p class="kicker">Show of the week</p><p class="sw-bands">{esc(_s["bands"])}</p>'
                 f'<p class="sw-when">{_d.strftime("%A, %B %-d")} &middot; {esc(_s["venue"])}, {esc(_s["city"])}</p>{age_html(_s)}{venue_html(_s["venue"], _s)}</div>')
# Show filters (owner, Dec 7, 2026: "find something to do in two taps"): Tonight, This weekend, and the cities that have shows.
_city_count = {}
for _s in shows:
    _city_count[_s["city"]] = _city_count.get(_s["city"], 0) + 1
_top_cities = [c for c, _ in sorted(_city_count.items(), key=lambda x: (-x[1], x[0]))][:4]
show_filters = ('<div class="showfilt" role="group" aria-label="Filter shows">'
                '<button type="button" aria-pressed="true" data-f="all">All</button>'
                '<button type="button" aria-pressed="false" data-f="tonight">Tonight</button>'
                '<button type="button" aria-pressed="false" data-f="weekend">This weekend</button>'
                + "".join(f'<button type="button" aria-pressed="false" data-f="city:{esc(c)}">{esc(c)}</button>' for c in _top_cities)
                + '</div><p class="showfilt-none muted" hidden>No shows match that yet. Try All.</p>')
SHOW_FILTER_JS = """<script>(function(){
  var bar=document.querySelector('.showfilt'); if(!bar) return;
  var az=new Date(Date.now()-7*3600e3), today=az.toISOString().slice(0,10);
  function inWeekend(d){var t=new Date(d+'T12:00:00Z'),n=new Date(today+'T12:00:00Z'),days=Math.round((t-n)/864e5),w=t.getUTCDay();return days>=0&&days<=6&&(w===5||w===6||w===0);}
  bar.addEventListener('click',function(e){
    var b=e.target.closest('button'); if(!b) return; var f=b.getAttribute('data-f'), shown=0;
    bar.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
    var more=document.querySelector('details.morebox'); if(more&&f!=='all') more.open=true;
    document.querySelectorAll('li[data-date]').forEach(function(li){
      var d=li.getAttribute('data-date'), ok=f==='all'||(f==='tonight'&&d===today)||(f==='weekend'&&inWeekend(d))||(f.indexOf('city:')===0&&li.getAttribute('data-city')===f.slice(5));
      li.hidden=!ok; if(ok) shown++;
    });
    document.querySelectorAll('.showlist-h').forEach(function(h){var ul=h.nextElementSibling;h.hidden=!!(ul&&ul.querySelectorAll&&ul.querySelectorAll('li[data-date]:not([hidden])').length===0&&f!=='all');if(ul&&ul.tagName==='UL')ul.hidden=h.hidden;});
    document.querySelector('.showfilt-none').hidden=shown>0;
  });
})();</script>"""
body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Arizona metal</p>
  <h1 class="compact">Metal shows in Phoenix and Arizona this week</h1>
  <p class="lead">Every heavy show we know about in Phoenix, Tempe, Mesa, Tucson and around Arizona. Updated every day. Week of {TODAY.strftime('%B %-d, %Y')}.</p>
  {show_week}
  {show_filters}
  <h2 class="sub showlist-h">This week: {TODAY.strftime('%a, %b %-d')} to {(TODAY + datetime.timedelta(days=6)).strftime('%a, %b %-d')}</h2>
  {show_rows(this_week)}
  <h2 class="sub showlist-h">Coming up</h2>
  {show_rows(later[:10])}
  {('<details class="morebox"><summary>Show ' + str(len(later) - 10) + ' more shows</summary>' + show_rows(later[10:]) + '</details>') if len(later) > 10 else ''}
  <p class="wupd">Playing a show in Arizona? Send the details to info@heavymusix.com.</p>
  <div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="arizona.html"><span class="tile-ico" aria-hidden="true">&#9873;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Arizona metal news</span></span><span class="tile-arrow" aria-hidden="true"></span></a><a class="hm-tile hm-go" href="arizona-metal-tours.html"><span class="tile-ico" aria-hidden="true">&#9992;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Tours coming to Arizona</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
</div></section>"""
events = [{"@context": "https://schema.org", "@type": "MusicEvent", "name": s["bands"],
           "startDate": s["date"], "endDate": s["date"],
           "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
           "eventStatus": "https://schema.org/EventScheduled",
           "location": {"@type": "Place", "name": s["venue"],
                        "address": {"@type": "PostalAddress", **({"streetAddress": VENUES[s["venue"]]["address"], "postalCode": VENUES[s["venue"]].get("zip", "")} if s["venue"] in VENUES else {}), "addressLocality": s["city"],
                                    "addressRegion": "AZ", "addressCountry": "US"}},
           "performer": [{"@type": "MusicGroup", "name": p.strip()} for p in s["bands"].split(",") if p.strip()],
           "image": SITE + "og/default.png",
           "description": f"{s['bands']} live at {s['venue']} in {s['city']}, Arizona."}
          # No "organizer" (we don't know who promotes each show, and Search Console wanted a url we don't have)
          # and no "offers" (no ticket links or prices we can stand behind). Caretaker, Nov 28, 2026.
          for s in shows[:40]]
# My shows (owner approved, Dec 10, 2026): fans star the shows they're going to; a countdown list at the top,
# saved on their own phone only (localStorage "hmxMyShows"), with Play for those bands on HeavyMusix Radio.
MYSHOWS_HTML = """<section id="my-shows" class="myshows" aria-labelledby="my-shows-h"><div class="wrap">
  <h2 id="my-shows-h">&#9733;&#xFE0E; My shows</h2>
  <div id="my-shows-list"><p class="muted">Going to a show? Tap the &#9734;&#xFE0E; beside any show on this page and it lands here with a countdown. Saved on this phone only, no sign-up.</p></div>
</div></section>
"""
# Festivals too (Heavy, Dec 26, 2026: "a save like shows"): anything with data-fest (scripts/festivals_part.py) is saved in the
# same list, so it shows under My shows and under My festivals (a list with data-only="fest" shows festivals only).
MYFESTS_HTML = """<section id="my-festivals" class="myshows" aria-labelledby="my-fest-h"><div class="wrap">
  <h2 id="my-fest-h">&#9733;&#xFE0E; My festivals</h2>
  <div id="my-shows-list" data-only="fest"><p class="muted">Going to one? Tap the &#9734;&#xFE0E; beside it and it lands here with a countdown. Saved on this phone only, no sign-up.</p></div>
</div></section>
"""
MYSHOWS_JS = """<script>(function(){
  var KEY = "hmxMyShows", box = document.getElementById("my-shows-list"), FO = !!box && box.getAttribute("data-only") === "fest";
  if (!box && !document.querySelector("[data-fest]")) return;
  if (window.hmxMS){ document.removeEventListener("click", hmxMS.click); if (hmxMS.mo) hmxMS.mo.disconnect(); }   // pages load in place: only this page's list listens
  var HINT = box ? box.innerHTML : "";
  var esc = function(s){ return String(s).replace(/[&<>"]/g, function(c){ return {"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;"}[c]; }); };
  function load(){ try { return JSON.parse(localStorage.getItem(KEY) || "[]") || []; } catch (x) { return []; } }
  function save(a){ try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (x) {} }
  function gc(n){ try { if (window.goatcounter && goatcounter.count) goatcounter.count({path: n, title: n, event: true}); } catch (x) {} }
  var now = new Date(), today = now.getFullYear() + "-" + String(now.getMonth() + 1).padStart(2, "0") + "-" + String(now.getDate()).padStart(2, "0");
  var mine = load().filter(function(s){ return (s.end || s.date) >= today; }); save(mine);
  function keyOf(li){ var b = li.querySelector("strong"); return li.getAttribute("data-date") + "|" + (b ? b.textContent : ""); }
  function has(k){ return mine.some(function(s){ return s.k === k; }); }
  var cat = null;
  function ids(bands){
    if (!cat) return [];
    var want = bands.toLowerCase().split(/,\\s*/), out = [];
    cat.forEach(function(x){ if (x.v && x.n && want.indexOf(x.n.toLowerCase()) >= 0) out.push(x.v); });
    return out;
  }
  function days(d){ var a = new Date(d + "T12:00:00"), b = new Date(today + "T12:00:00"); return Math.round((a - b) / 864e5); }
  function draw(){
    if (!box) return;
    mine.sort(function(a, b){ return a.date < b.date ? -1 : 1; });
    var show = FO ? mine.filter(function(s){ return s.fest; }) : mine;
    if (!show.length){ box.innerHTML = HINT; return; }
    box.innerHTML = '<ul class="myshow-list">' + show.map(function(s){
      var n = days(s.date), when = s.fest && n <= 0 ? "ON NOW!" : n === 0 ? "TONIGHT!" : n === 1 ? "Tomorrow!" : "in " + n + " days";
      var p = ids(s.acts || s.bands);
      return '<li><span class="ms-count">' + when + '</span><strong>' + (s.url && /^metal-festivals/.test(s.url) ? '<a href="/' + esc(s.url) + '">' + esc(s.bands) + '</a>' : esc(s.bands)) + '</strong><span class="muted">' + esc(s.where) + '</span>' +
        '<span class="ms-btns">' + (p.length ? '<button type="button" data-msplay="' + esc(s.k) + '">&#9654;&#xFE0E; Warm up: play these bands</button>' : '') +
        '<button type="button" class="alt" data-msdel="' + esc(s.k) + '" aria-label="Remove ' + esc(s.bands) + (s.fest ? ' from My festivals' : ' from My shows') + '">Remove</button></span></li>';
    }).join("") + '</ul>';
  }
  function stars(){
    document.querySelectorAll("[data-fest]").forEach(function(b){
      if (b._set) return;
      var f = JSON.parse(b.getAttribute("data-fest")), txt = b.classList.contains("ms-save");
      b.setAttribute("data-mskey", f.k); b._fest = f;
      b._set = function(on){
        b.innerHTML = (on ? "&#9733;&#xFE0E;" : "&#9734;&#xFE0E;") + (txt ? (on ? " Saved to My festivals" : " Save this festival") : "");
        b.setAttribute("aria-pressed", on ? "true" : "false");
        if (!txt) b.setAttribute("aria-label", (on ? "Saved to My festivals: " : "Save to My festivals: ") + f.bands);
      };
      b._set(has(f.k));
    });
    document.querySelectorAll(".morenews li[data-date]").forEach(function(li){
      if (li.querySelector(".ms-star")) return;
      var k = keyOf(li), b = document.createElement("button"), name = (li.querySelector("strong") || {}).textContent || "this show";
      b.type = "button"; b.className = "ms-star"; b.setAttribute("data-mskey", k);
      var set = function(on){ b.innerHTML = on ? "&#9733;&#xFE0E;" : "&#9734;&#xFE0E;"; b.setAttribute("aria-pressed", on ? "true" : "false"); b.setAttribute("aria-label", (on ? "Saved to My shows: " : "Save to My shows: ") + name); };
      set(has(k)); b._set = set;
      li.classList.add("ms-row"); li.insertBefore(b, li.firstChild);
    });
  }
  var click = function(e){
    var st = e.target.closest(".ms-star, .ms-save");
    if (st){
      var k = st.getAttribute("data-mskey"), li = st.closest("li");
      if (has(k)) mine = mine.filter(function(s){ return s.k !== k; });
      else if (st._fest){ mine.push(st._fest); gc("myfest-save"); }
      else { var w = li.querySelector(".wsrc"); mine.push({k: k, date: li.getAttribute("data-date"), bands: (li.querySelector("strong") || {}).textContent || "", where: w ? w.textContent : ""}); gc("myshows-save"); }
      save(mine); document.querySelectorAll('.ms-star, .ms-save').forEach(function(x){ if (x._set) x._set(has(x.getAttribute("data-mskey"))); }); draw(); return;
    }
    var d = e.target.closest("[data-msdel]");
    if (d){ var dk = d.getAttribute("data-msdel"); mine = mine.filter(function(s){ return s.k !== dk; }); save(mine); document.querySelectorAll('.ms-star, .ms-save').forEach(function(x){ if (x._set) x._set(has(x.getAttribute("data-mskey"))); }); draw(); return; }
    var pl = e.target.closest("[data-msplay]");
    if (pl){ var s = mine.filter(function(x){ return x.k === pl.getAttribute("data-msplay"); })[0]; var p = s ? ids(s.acts || s.bands) : []; if (p.length && window.hmxPlayBand){ gc("myshows-play"); window.hmxPlayBand(p, s.bands); } }
  };
  document.addEventListener("click", click); window.hmxMS = {click: click};
  stars(); draw();
  try { var mo, t; mo = window.hmxMS.mo = new MutationObserver(function(){ clearTimeout(t); t = setTimeout(stars, 150); }); mo.observe(document.body, {childList: true, subtree: true}); } catch (x) {}   // rows drawn later (Your city) get stars too
  fetch("/show/catalog.json", {cache: "no-cache"}).then(function(r){ return r.json(); }).then(function(c){ cat = c || []; draw(); }).catch(function(){});
})();</script>"""
page("arizona-metal-shows.html", "Metal shows in Phoenix & Arizona this week | HeavyMusix",
     f"Metal concerts in Phoenix, Tempe, Mesa, Tucson and across Arizona this week and coming up. Updated daily. {len(shows)} shows listed.",
     body.replace("</section>", "</section>\n" + '<section class="nearsec" aria-label="Shows near you by email"><div class="wrap"><div data-nearjoin="Phoenix, AZ"></div></div></section>' + MYSHOWS_HTML + GOTBAND, 1) + SHOW_FILTER_JS + MYSHOWS_JS, nav="arizona-metal-shows.html", ld=events or None, gotband=False)
pages.append(("arizona-metal-shows.html", TODAY.isoformat()))

shutil.rmtree("genres", ignore_errors=True)   # genre pages retired Nov 21, 2026; old links land on 404.html, which sends them to Find a band

# ---------------------------------------------------------------- this week in metal (rolling 7 days)
week_ago = (TODAY - datetime.timedelta(days=7)).isoformat()
recent = [n for n in news if n["date"] > week_ago and n.get("tag") not in ("Site", "Coming soon")]
groups = {}
for n in recent:
    groups.setdefault(n["tag"], []).append(n)
WEEK_SHOW = 5   # owner's standard: long lists show a sensible amount at a time, the rest behind "Show more" (Dec 12, 2026)
def _week_li(n):
    return f'<li><a href="news/{slug_of(n)}.html">{esc(n["title"])}</a><span class="wsrc">{fmt_date(n["date"])}</span></li>'
def _week_group(t, lst):
    rows = [_week_li(n) for n in lst]
    if len(rows) <= WEEK_SHOW + 1:
        return f'<h2 class="sub">{esc(t)}</h2><ul class="morenews">' + "".join(rows) + "</ul>"
    word = "story" if len(rows) - WEEK_SHOW == 1 else "stories"
    return (f'<h2 class="sub">{esc(t)}</h2><ul class="morenews">' + "".join(rows[:WEEK_SHOW]) + "</ul>"
            + f'<details class="morebox"><summary>Show {len(rows) - WEEK_SHOW} more {word}</summary><ul class="morenews">'
            + "".join(rows[WEEK_SHOW:]) + "</ul></details>")
sections = "".join(_week_group(t, lst) for t, lst in groups.items())
body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Week in review</p>
  <h1>This week in metal</h1>
  <p class="lead">The {len(recent)} biggest metal stories of the past seven days, from around the world. Updated every day.</p>
  {sections or '<p class="muted">New stories land every morning.</p>'}
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this week in metal</button><a class="sharebtn" href="news.html">All news</a></div>
</div></section>"""
share_picture("og/week.png", "This week in metal", f"heavymusix.com  ·  {len(recent)} stories  ·  week of {TODAY.strftime('%B %-d, %Y')}", force=True)
page("this-week-in-metal.html", f"This week in metal: {len(recent)} stories | HeavyMusix",
     cut(f"The biggest metal news of the week: {', '.join(n['title'] for n in recent[:3])}", 158), body, nav="news.html", image="og/week.png")
pages.append(("this-week-in-metal.html", TODAY.isoformat()))

# ---------------------------------------------------------------- today in metal history (one page per day of the year)
try:
    HIST = js_data("history.js", "HISTORY")
except Exception:
    HIST = {}
fresh_dir("history")
for key, items in sorted(HIST.items()):
    m, d = map(int, key.split("-"))
    label = datetime.date(2000, m, d).strftime("%B %-d")
    rows = "".join(
        f'<li><strong>{h["year"]} &middot; {esc(h["type"])}</strong>'
        + f'<span>{esc(h["text"])}'
        + (f' <a href="bands/{esc(h["band"])}.html">Listen on HeavyMusix Radio</a>' if h.get("band") and os.path.exists(f"bands/{h['band']}.html") else "")
        + f'</span><span class="wsrc">Source: {esc(h.get("source", ""))}</span></li>'
        for h in sorted(items, key=lambda h: h["year"]))
    prev_d = datetime.date(2000, m, d) - datetime.timedelta(days=1)
    next_d = datetime.date(2000, m, d) + datetime.timedelta(days=1)
    nav = [(f"history/{x.strftime('%m-%d')}.html", x.strftime("%B %-d"), ico)
           for x, ico in ((prev_d, "&#9664;&#xFE0E;"), (next_d, "&#9654;&#xFE0E;")) if x.strftime("%m-%d") in HIST]
    body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Today in metal history</p>
  <h1>{esc(label)} in metal history</h1>
  <p class="lead">Albums, birthdays, band beginnings and big moments in metal on {esc(label)}, checked against two sources each.</p>
  <ul class="morenews">{rows}</ul>
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Share {esc(label)} in metal</button></div>
  {go_tiles(nav + [("index.html", "Today on HeavyMusix", "&#9733;&#xFE0E;")])}
</div></section>"""
    first = sorted(items, key=lambda h: h["year"])[0]
    share_picture(f"og/history-{key}.png", f"{label} in metal history", f"heavymusix.com  ·  {len(items)} moment{'s' if len(items) != 1 else ''} from {first['year']} on", force=OG_FORCE)
    page(f"history/{key}.html", f"{label} in metal history: albums, birthdays and more | HeavyMusix",
         cut(f"What happened in metal on {label}: " + "; ".join(h["text"].rstrip(".") for h in items[:2]) + ".", 155), body, nav="index.html#t-hist", image=f"og/history-{key}.png")
    pages.append((f"history/{key}.html", TODAY.isoformat()))

# ---------------------------------------------------------------- album anniversaries (owner OK, Nov 29, 2026)
# Built only from album years the band-page task has confirmed on multiple sources ("albums" in show/bands.json).
# "rd" (full release date, YYYY-MM-DD) is optional; with it an album can show under "This week".
MILESTONES = (10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60)
wk_end = TODAY + datetime.timedelta(days=6)
this_week, this_year = [], {}
for key, b in bands.items():
    if not os.path.exists(f"bands/{key}.html"):
        continue
    for a in b.get("albums") or []:
        y = a.get("y")
        if not isinstance(y, int) or not a.get("t"):
            continue
        age = TODAY.year - y
        if age in MILESTONES:
            this_year.setdefault(age, []).append((b["name"], key, a))
            rd = a.get("rd") or ""
            if len(rd) == 10:
                try:
                    md = datetime.date(TODAY.year, int(rd[5:7]), int(rd[8:10]))
                    if TODAY <= md <= wk_end:
                        this_week.append((md, age, b["name"], key, a))
                except ValueError:
                    pass
def _alb_li(name, key, a, extra=""):
    return (f'<li><a href="bands/{esc(key)}.html">{esc(name)}</a><span><strong>{esc(a["t"])}</strong> ({a["y"]})'
            + (' &middot; Fan favorite' if a.get("top") else '') + extra + '</span></li>')
ann_count = sum(len(v) for v in this_year.values())
if True:
    wk_html = ""
    if this_week:
        wk_html = ('<h2 class="sub">Turning a big number this week</h2><ul class="morenews">'
                   + "".join(_alb_li(n, k, a, f' &middot; {age} years on {md.strftime("%B %-d")}') for md, age, n, k, a in sorted(this_week)) + '</ul>')
    ALB_SHOW = 5   # owner's standard: long lists show a sensible amount at a time, the rest behind "Show more"
    def _alb_group(age):
        rows = [_alb_li(n, k, a) for n, k, a in sorted(this_year[age], key=lambda t: (not t[2].get("top"), t[0].lower()))]
        more = (f'<details class="morebox"><summary>Show {len(rows) - ALB_SHOW} more {age}-year-old albums</summary><ul class="morenews">'
                + "".join(rows[ALB_SHOW:]) + '</ul></details>') if len(rows) > ALB_SHOW + 1 else ''
        return f'<h2 class="sub">{age} years old in {TODAY.year}</h2><ul class="morenews">' + "".join(rows[:ALB_SHOW] if more else rows) + '</ul>' + more
    yr_html = "".join(_alb_group(age) for age in sorted(this_year, reverse=True))
    body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Album anniversaries</p>
  <h1>{('Metal albums turning ' + ', '.join(str(x) for x in sorted(this_year)[:3]) + (' and more' if len(this_year) > 3 else '') + ' in ' + str(TODAY.year)) if this_year else 'Metal album anniversaries'}</h1>
  <p class="lead">Classic and modern metal records hitting big birthdays this year, from bands on HeavyMusix Radio. Every album and year is checked against multiple sources.</p>
  {wk_html}
  {yr_html or '<p>Album years are being added and double-checked band by band. Check back soon.</p>'}
  <div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="bands.html"><span class="tile-ico" aria-hidden="true">&#129304;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Find a band</span></span><span class="tile-arrow" aria-hidden="true"></span></a><a class="hm-tile hm-go" href="index.html#t-hist"><span class="tile-ico" aria-hidden="true">&#8987;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Today in metal history</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
</div></section>"""
    page("album-anniversaries.html", f"Metal album anniversaries {TODAY.year}" + (f": {ann_count} albums hitting big birthdays" if ann_count else "") + " | HeavyMusix",
         cut(f"Metal albums hitting big birthdays in {TODAY.year}, from bands on HeavyMusix Radio.", 158), body, nav="news.html",
         extra_head="" if ann_count else '<meta name="robots" content="noindex, follow">')
    if ann_count:
        pages.append(("album-anniversaries.html", TODAY.isoformat()))

# ---------------------------------------------------------------- tours coming to Arizona (from band tour dates)
AZ_TOWN = re.compile(r"\b(AZ|Arizona|Phoenix|Tempe|Mesa|Tucson|Scottsdale|Glendale|Chandler|Gilbert|Peoria|Flagstaff|Prescott|Bisbee|Surprise|Goodyear|Avondale|Yuma|Sedona)\b")
az_tour = sorted(((t["d"], b["name"], key, t) for key, b in bands.items() if os.path.exists(f"bands/{key}.html")
                  for t in (b.get("tour") or []) if t.get("d", "") >= TODAY.isoformat() and AZ_TOWN.search(t.get("city", ""))),
                 key=lambda x: (x[0], x[1].lower()))
if True:
    rows = "".join(f'<li><strong>{esc(fmt_date(d))}</strong><span><a href="bands/{esc(k)}.html">{esc(n)}</a> &middot; '
                   f'{esc(", ".join(x for x in (t.get("venue"), t.get("city")) if x))}</span></li>' for d, n, k, t in az_tour)
    body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Arizona metal</p>
  <h1>Metal tours coming to Arizona</h1>
  <p class="lead">Announced tour dates in Phoenix, Tempe, Tucson and the rest of Arizona from bands on HeavyMusix Radio, months ahead. Dates are checked against the band and the venue; always confirm with the venue before you go.</p>
  {('<ul class="morenews tourlist">' + rows + '</ul>') if rows else '<p>Tour dates are being added and checked band by band. Meanwhile, see this week&rsquo;s shows.</p>'}
  <div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="arizona-metal-shows.html"><span class="tile-ico" aria-hidden="true">&#9873;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Metal shows this week</span></span><span class="tile-arrow" aria-hidden="true"></span></a><a class="hm-tile hm-go" href="arizona.html"><span class="tile-ico" aria-hidden="true">&#9873;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Arizona metal scene</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
</div></section>"""
    page("arizona-metal-tours.html", "Metal tours coming to Phoenix and Arizona" + (f": {len(az_tour)} dates" if az_tour else "") + " | HeavyMusix",
         cut("Upcoming metal tour dates in Arizona" + (f": {', '.join(n for _, n, _, _ in az_tour[:4])} and more." if az_tour else " from bands on HeavyMusix Radio."), 158), body, nav="arizona-metal-shows.html",
         ld=([{"@context": "https://schema.org", **tour_event(n, t)} for _, n, _, t in az_tour[:50]] + [crumbs(("Arizona", "arizona.html"), ("Tours coming to Arizona", "arizona-metal-tours.html"))]) if az_tour else None,
         extra_head="" if az_tour else '<meta name="robots" content="noindex, follow">')
    if az_tour:
        pages.append(("arizona-metal-tours.html", TODAY.isoformat()))

# ---------------------------------------------------------------- unsigned picks page (owner, Dec 7, 2026)
# Replaces the "Unsigned picks only" checkbox on Find a band. Lists ONLY unsigned bands Heavy has signed up
# ("signed_up": true, set by the owner); noindex and off the sitemap until there is at least one.
uns = sorted(((b["name"], key, b) for key, b in bands.items()
              if b.get("unsigned") and b.get("signed_up") and os.path.exists(f"bands/{key}.html")),
             key=lambda x: x[0].lower())
if True:
    def _first_sentence(t):
        m = re.match(r"(.+?[.!?])(\s|$)", t or "")
        return m.group(1) if m else (t or "")
    cards = "".join(
        f'<a class="hm-tile hm-go" href="bands/{esc(k)}.html"><span class="tile-ico" aria-hidden="true">&#9733;&#xFE0E;</span>'
        f'<span class="tile-txt"><span class="tile-name">{esc(n)}</span><span class="tile-live">'
        f'{esc(", ".join(x for x in (b.get("city"), b.get("country")) if x))}{(" &middot; " + esc(_first_sentence(b.get("bio")))) if b.get("bio") else ""}</span></span>'
        f'<span class="tile-arrow" aria-hidden="true"></span></a>' for n, k, b in uns)
    body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">HeavyMusix unsigned picks</p>
  <h1>Unsigned picks</h1>
  <p class="lead">Unsigned bands Heavy picked for HeavyMusix Radio, playing right next to the heavy hitters. Picked for the music, nothing else, and never exclusive.</p>
  {('<div class="hm-tiles">' + cards + '</div>') if cards else '<p>Our first unsigned picks are on the way. Got an unsigned band? Submissions open soon.</p>'}
  <div class="hm-tiles go-tiles"><a class="hm-tile hm-go" href="bands.html"><span class="tile-ico" aria-hidden="true">&#129304;&#xFE0E;</span><span class="tile-txt"><span class="tile-name">Find a band</span></span><span class="tile-arrow" aria-hidden="true"></span></a></div>
</div></section>"""
    page("unsigned-picks.html", "Unsigned metal bands picked by HeavyMusix" + (f": {len(uns)} bands" if uns else "") + " | HeavyMusix",
         cut("Unsigned metal bands hand-picked for HeavyMusix Radio" + (f": {', '.join(n for n, _, _ in uns[:4])}." if uns else "."), 158), body, nav="bands.html",
         extra_head="" if uns else '<meta name="robots" content="noindex, follow">')
    if uns:
        pages.append(("unsigned-picks.html", TODAY.isoformat()))

# ---------------------------------------------------------------- metal workout playlist (heavymusix.com/gym)
# Dec 26, 2026: a landing page for the January gym posts; plays in our own player. Same look as a band page. Not in the menu.
if os.path.exists("show/gym.json"):
    _gym = json.load(open("show/gym.json", encoding="utf-8"))["songs"]
    _gym = [s for s in _gym if s["v"] not in UNPLAYABLE]
    _li = "".join(f'<li><button type="button" class="playbtn" data-v="{esc(s["v"])}" data-label="{esc(s["b"])} – {esc(s["t"])}" aria-label="Play {esc(s["b"])} – {esc(s["t"])}">&#9654;&#xFE0E; Play</button>'
                  f'<span class="sinfo"><strong>{esc(s["t"])}</strong> <span class="muted">{esc(s["b"])}</span></span></li>' for s in _gym)
    _gb = list(dict.fromkeys(s["b"] for s in _gym))
    page("gym.html", f"Metal workout songs: {len(_gym)} heavy songs for the gym, free | HeavyMusix",
         cut(f"Free metal workout playlist: {', '.join(_gb[:6])} and more. {len(_gym)} songs, no sign-up. Just press play.", 158),
         f"""<section class="hero"><div class="wrap">
  <div class="bandposter"><p class="kicker">On HeavyMusix Radio</p>
  <h1>Metal workout</h1>
  <p class="lead">{len(_gym)} heavy songs for the gym. Free. No sign-up. Just press play.</p>
  <div class="btns"><button type="button" class="btn playband" data-playband="{esc(",".join(s["v"] for s in _gym))}" data-label="Metal workout">&#9654;&#xFE0E; Play all {len(_gym)} songs</button></div></div>
  <p>{esc(", ".join(_gb[:9]))} and more, picked to lift, run and train to.</p>
  <details class="listenbox"><summary><span class="lb-icon" aria-hidden="true">&#9654;&#xFE0E;</span> See all {len(_gym)} songs</summary>
  <ul class="songs">{_li}</ul></details>
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this playlist</button></div>
</div></section>""")
    pages.append(("gym.html", TODAY.isoformat()))

# ---------------------------------------------------------------- metal of the year (heavymusix.com/metal-2026.html)
# Dec 26, 2026 (growth run): every year-end list (Metal Hammer, Loudwire, Revolver) is out and people want to hear the year's
# songs. This page plays every song on HeavyMusix Radio whose release year is checked (songinfo "ok") as this year, one band
# at a time so no band hogs the top, famous names first. Songs already on the radio only. Same look as gym.html; not in the menu.
def _year_page(yr):
    try:
        from social_plan import BIG_NAMES as _big
    except Exception:
        _big = ()
    _cat = load_json("show/catalog.json", [])
    _si = load_json("show/songinfo.json", {})
    rows = [s for s in _cat if _si.get(s["v"], {}).get("ok") and _si[s["v"]].get("y") == yr and s["v"] not in UNPLAYABLE]
    if len(rows) < 20:
        return
    byb = {}
    for s in rows:
        byb.setdefault(s["n"], []).append(s)
    order = sorted(byb, key=lambda n: (n not in _big, -len(byb[n]), n.lower()))
    songs = []
    while any(byb.values()):
        for n in order:
            if byb[n]:
                songs.append(byb[n].pop(0))
    names = list(dict.fromkeys(s["n"] for s in songs))
    li = "".join(f'<li><button type="button" class="playbtn" data-v="{esc(s["v"])}" data-label="{esc(s["n"])} – {esc(s["t"])}" aria-label="Play {esc(s["n"])} – {esc(s["t"])}">&#9654;&#xFE0E; Play</button>'
                 f'<span class="sinfo"><strong>{esc(s["t"])}</strong> <span class="muted">{esc(s["n"])}</span></span></li>' for s in songs)
    fn = f"metal-{yr}.html"
    page(fn, f"New metal of {yr}: {len(songs)} songs from {', '.join(names[:3])} and more, free | HeavyMusix",
         cut(f"Hear {yr}'s new metal free: {', '.join(names[:6])} and more. {len(songs)} songs from {len(names)} bands, no sign-up. Just press play.", 158),
         f"""<section class="hero"><div class="wrap">
  <div class="bandposter"><p class="kicker">On HeavyMusix Radio</p>
  <h1>New metal of {yr}</h1>
  <p class="lead">{len(songs)} songs that came out in {yr}, from {len(names)} bands. Free. No sign-up. Just press play.</p>
  <div class="btns"><button type="button" class="btn playband" data-playband="{esc(",".join(s["v"] for s in songs))}" data-label="New metal of {yr}">&#9654;&#xFE0E; Play all {len(songs)} songs</button></div></div>
  <p>{esc(", ".join(names[:12]))} and more. Read the year-end lists, then hear the songs here.</p>
  <details class="listenbox"><summary><span class="lb-icon" aria-hidden="true">&#9654;&#xFE0E;</span> See all {len(songs)} songs</summary>
  <ul class="songs">{li}</ul></details>
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Share this page</button></div>
</div></section>""")
    pages.append((fn, TODAY.isoformat()))


_year_page(2026)
_fest_pages()

# ---------------------------------------------------------------- song share cards
# Owner, Dec 10, 2026: a shared song link shows the band and song in the text-message preview.
# s/<song id>.html carries the preview (song title + the band's share picture) and forwards to /?song=<id>,
# where the one-tap Play box waits. Hidden from Google. Pictures are made once per band (og/band-<key>.png).
def _song_share_pages():
    os.makedirs("s", exist_ok=True)
    keep = set()
    for x in load_json("show/catalog.json", []):
        sid, bk = x.get("v"), x.get("b")
        if not sid or not re.fullmatch(r"[\w-]{6,20}", sid) or sid in _early_roots or sid in _early_bad:
            continue
        bname = (bands.get(bk) or {}).get("name") or x.get("n") or "HeavyMusix Radio"
        img = f"og/band-{bk}.png" if bk else "og/default.png"
        if bk:
            share_picture(img, f"{bname} on HeavyMusix Radio", "heavymusix.com  ·  Free metal radio, 24/7  ·  Tap Play")
        if not os.path.exists(img):
            img = "og/default.png"
        song = re.sub(r"\s*[\(\[][^\)\]]*(remaster|official|video|audio|lyric|visuali[sz]er|\bhd\b|4k|explicit)[^\)\]]*[\)\]]", "",
                      x.get("t") or "", flags=re.I).strip() or x.get("t") or ""
        head = f"{bname} — {song} · HeavyMusix Radio"
        doc = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
               f"<title>{esc(head)}</title><meta name=\"robots\" content=\"noindex\">"
               "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
               "<meta property=\"og:type\" content=\"music.song\"><meta property=\"og:site_name\" content=\"HeavyMusix\">"
               f"<meta property=\"og:title\" content=\"{esc(head)}\">"
               "<meta property=\"og:description\" content=\"A MetalHead sent you a song. Tap Play, then HeavyMusix Radio keeps rolling. Free, 24/7.\">"
               f"<meta property=\"og:image\" content=\"{SITE}{img}\"><meta property=\"og:url\" content=\"{SITE}s/{sid}.html\">"
               "<meta name=\"twitter:card\" content=\"summary_large_image\">"
               f"<link rel=\"canonical\" href=\"{SITE}?song={sid}\"><meta http-equiv=\"refresh\" content=\"0; url=/?song={sid}\">"
               f"</head><body><p><a href=\"/?song={sid}\">Play {esc(bname)} — {esc(song)} on HeavyMusix Radio</a></p></body></html>\n")
        out = f"s/{sid}.html"
        keep.add(sid + ".html")
        if not os.path.exists(out) or open(out, encoding="utf-8").read() != doc:
            with open(out, "w", encoding="utf-8") as f:
                f.write(doc)
    for old in os.listdir("s"):   # songs taken off the radio: their share page goes too
        if old.endswith(".html") and old not in keep:
            os.remove(os.path.join("s", old))
_song_share_pages()

# Your metal birthday (owner approved, Dec 10, 2026): a small album list for birthday.html, built only from album
# years (and full release dates, "rd") the band-page task has confirmed on two sources. [band key, band, album, year, date]
_bday = sorted(([k, b.get("name") or k, a["t"], a["y"], a.get("rd", "")] for k, b in bands.items() if _band_ids.get(k)
                for a in b.get("albums", []) if a.get("t") and isinstance(a.get("y"), int)), key=lambda r: (r[3], r[4], r[1]))
_bdoc = json.dumps(_bday, ensure_ascii=False, separators=(",", ":"))
if not os.path.exists("show/albums.json") or open("show/albums.json", encoding="utf-8").read() != _bdoc:
    with open("show/albums.json", "w", encoding="utf-8") as f:
        f.write(_bdoc)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "world_shows_part.py"), encoding="utf-8").read())   # metal shows worldwide (owner, Dec 20, 2026)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "shows_report_part.py"), encoding="utf-8").read())   # metal shows report (Heavy, Dec 28, 2026)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rock_part.py"), encoding="utf-8").read())   # HeavyMusix Rock (Heavy, Dec 28, 2026)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rock_site.py"), encoding="utf-8").read())   # the whole /rock/ side, built from the metal side
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calendar_part.py"), encoding="utf-8").read())   # city calendar, metal and rock, so after both sides (Heavy, Dec 29, 2026)
# ---------------------------------------------------------------- sitemap
MAIN = ["", "rock/", "news.html", "show.html", "bands.html", "arizona.html", "series.html",
        "arizona-metal-history.html", "submit.html", "shop.html", "about.html", "checklist-ep1.html", "search.html", "ideas.html", "fair-deal.html", "birthday.html", "have-your-say.html", "privacy.html", "terms.html", "newsletter.html"]

# Full lists with plain links (Dec 26, 2026): the Bands and News pages fill in by script, so search engines found no links to our
# band pages and stories. Google showed about 11 of our 620 pages, and no band or city page.
def _az_page(path, kicker, title, h1, lead, desc, groups, nav, back):
    jump = " ".join(f'<a class="azj" href="{path}#g-{w_slug(g)}">{esc(g)}</a>' for g, _ in groups)
    secs = "".join(f'<h2 id="g-{w_slug(g)}">{esc(g)}</h2><ul class="azl">' + "".join(f'<li><a href="{esc(u)}">{esc(t)}</a></li>' for t, u in items) + "</ul>"
                   for g, items in groups)
    body = f"""<style>.azj{{display:inline-flex;min-width:44px;min-height:44px;align-items:center;justify-content:center;padding:0 .5rem}}
.azl{{list-style:none;margin:0 0 1.4rem;padding:0;columns:16rem;column-gap:2rem}}.azl li{{break-inside:avoid}}.azl a{{display:block;padding:.6rem 0;line-height:1.35}}</style>
<section class="hero"><div class="wrap"><p class="kicker">{kicker}</p><h1>{h1}</h1><p class="lead">{lead}</p></div></section>
<section><div class="wrap"><nav aria-label="Jump to">{jump}</nav>{secs}{go_tiles([back])}</div></section>"""
    page(path, title, cut(desc, 158), body, nav=nav, ld=crumbs((h1, path)), gotband=False)
    pages.append((path, TODAY.isoformat()))


_bn = sorted(((bands[p[6:-5]]["name"], p) for p, _ in pages if p.startswith("bands/") and p[6:-5] in bands), key=lambda x: x[0].lower())
_bg = {}
for _n, _p in _bn:
    _bg.setdefault(_n[0].upper() if _n[0].isascii() and _n[0].isalpha() else "0-9 and more", []).append((_n, _p))
_az_page("bands-a-z.html", "Find a band", f"All {len(_bn)} Metal Bands on HeavyMusix Radio, A to Z | HeavyMusix", "Every band, A to Z",
         f"All {len(_bn)} bands with a page on HeavyMusix: bio, albums and songs you can play free.",
         f"All {len(_bn)} metal bands on HeavyMusix Radio, A to Z. Each has its own page with a bio, albums and songs you can play free.",
         sorted(_bg.items()), "bands.html", ("bands.html", "Search bands", "&#129304;&#xFE0E;"))
_ng = {}
for _x in sorted(news, key=lambda n: n["date"], reverse=True):
    _ng.setdefault(datetime.date.fromisoformat(_x["date"]).strftime("%B %Y"), []).append((_x["title"], f"news/{slug_of(_x)}.html"))
_az_page("news-archive.html", "HeavyMusix News", "Metal News Archive: Every Story by Month | HeavyMusix", "Every metal news story",
         f"All {len(news)} HeavyMusix stories, newest first.", f"Every metal news story from HeavyMusix by month: new albums, tours, festivals, lineup changes and metal history. {len(news)} stories.",
         list(_ng.items()), "news.html", ("news.html", "Latest metal news", "&#9733;&#xFE0E;"))

urls = [(p, TODAY.isoformat()) for p in MAIN] + pages


# True "last changed" dates (Dec 26, 2026): the list used to say most pages changed today, every day, and Google ignores dates it
# can't trust. show/lastmod.json keeps a fingerprint of each page's own words and links; the date moves only when those change.
# A page we have no true date for yet goes out with no date.
def _finger(path):
    try:
        h = open(path or "index.html", encoding="utf-8").read()
    except OSError:
        return ""
    m = re.search(r"<main.*?</main>", h, re.S)
    h = re.sub(r"<(script|style)\b.*?</\1>", "", m.group(0) if m else h, flags=re.S)
    h = re.sub(r'<a\b[^>]*href="([^"?]*)[^>]*>', r" \1 ", h)
    return hashlib.sha1(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).encode()).hexdigest()[:12]


try:
    _seen = json.load(open("show/lastmod.json", encoding="utf-8"))
except (OSError, ValueError):
    _seen = {}
_mods, _dated = {}, []
for p, d in urls:
    if d == TODAY.isoformat():
        f_, old = _finger(p), _seen.get(p)
        d = old[1] if old and old[0] == f_ else d
        if not _seen:
            d = d if p.startswith("metal-shows") or p in ("bands-a-z.html", "news-archive.html") else ""
        _mods[p] = [f_, d]
    _dated.append((p, d))
urls = _dated
json.dump(_mods, open("show/lastmod.json", "w", encoding="utf-8"), indent=0, sort_keys=True)
with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for p, d in urls:
        f.write(f"  <url><loc>{esc(SITE + quote(p))}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n")
    f.write("</urlset>\n")

recent = [n for n in news if (TODAY - datetime.date.fromisoformat(n["date"])).days <= 2]
with open("news-sitemap.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n')
    for n in recent:
        f.write(f"  <url><loc>{esc(SITE + 'news/' + quote(slug_of(n)) + '.html')}</loc><news:news>"
                f"<news:publication><news:name>HeavyMusix</news:name><news:language>en</news:language></news:publication>"
                f"<news:publication_date>{n['date']}T05:00:00-07:00</news:publication_date>"
                f"<news:title>{esc(n['title'])}</news:title></news:news></url>\n")
    f.write("</urlset>\n")

print(f"Built {len(news)} stories, {sum(1 for p, _ in pages if p.startswith('bands/'))} band pages, "
      f"{len(live)} episodes, {len(shows)} Arizona shows; feed.xml and sitemap.xml ({len(urls)} pages).")

if OG_FORCE:   # every share picture is now in the current style
    open(_og_mark, "w").close()

# Menu check (owner, Dec 21, 2026: "Don't forget the hamburger adjustments when you make changes"): every hand-made page
# must carry the same hamburger menu as index.html (only the "current page" highlight may differ). Prints a warning to fix.
def _menu_of(t):
    i, j = t.find('<nav class="main"'), t.find("</nav>")
    return re.sub(r' class="on" aria-current="page"| class="navhot on"', "", t[i:j]).replace('class="navhot on"', 'class="navhot"') if i >= 0 and j > i else None
_ref = _menu_of(open("index.html", encoding="utf-8").read())
_off = [f for f in sorted(os.listdir(".")) + ["radio/index.html", "article.html"]
        if f.endswith(".html") and os.path.exists(f) and not f.startswith("google")
        and (lambda m: m is not None and m != _ref)(_menu_of(open(f, encoding="utf-8").read()))]
if _off:
    print("WARNING: hamburger menu differs from index.html on:", ", ".join(_off))
