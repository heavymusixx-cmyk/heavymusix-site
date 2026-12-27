# ---------------------------------------------------------------- metal festivals and cruises
# Heavy, Dec 26, 2026: "do we have a festival and cruise page that lists all festivals bands and links to their page on site or
# visa versa?", "important to also have festival page with city country search". Data: show/festivals.json (rules inside) plus every
# radio band's own checked tour dates. Executed inside build_pages.py: the lists are made before the band pages (so each band page
# can link its festivals), and _fest_pages() writes metal-festivals.html and metal-festivals/<festival>.html after them.
FESTS, FEST_BY_BAND = [], {}
_f_songs = {}
for _x in catalog:
    if _x.get("b") and _x["v"] not in UNPLAYABLE:
        _f_songs.setdefault(_x["b"], []).append(_x)


def _f_slug(s):
    import unicodedata
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("'", "")).strip("-")


def _f_when(f):
    """"June 17-20, 2027" from the festival's dates, or the first date one of our bands plays it."""
    s, e = f.get("start"), f.get("end")
    if not s:
        s = e = min(f["days"].values())
        return "Our band plays " + fmt_date(s) if len(f["days"]) == 1 else "From " + fmt_date(s)
    a, b = datetime.date.fromisoformat(s), datetime.date.fromisoformat(e)
    if a == b:
        return fmt_date(s)
    return f"{a:%B} {a.day}-{b.day}, {b.year}" if a.month == b.month else f"{a:%B} {a.day} to {b:%B} {b.day}, {b.year}"


for _f in load_json("show/festivals.json", {"festivals": []})["festivals"]:
    _rx = re.compile(_f["match"], re.I)
    _days = {}
    for _k, _b in bands.items():
        for _t in _b.get("tour") or []:
            if _t.get("d", "") >= TODAY.isoformat() and _rx.search(_t.get("venue", "")):
                _days[_k] = min(_t["d"], _days.get(_k, "9"))
    _last = _f.get("end") or (max(_days.values()) if _days else "")
    if not _last or _last < TODAY.isoformat():
        continue
    _ks = [k for k in dict.fromkeys(list(_days) + _f["lineup"]) if k in bands and _f_songs.get(k)]   # a band page exists for every band with a song on the radio
    _pl = _f["place"]
    _tail = _pl.rsplit(",", 1)[-1].strip()
    _country = "At sea" if _f["kind"] == "cruise" else "United States" if re.fullmatch(r"[A-Z]{2}", _tail) and _tail != "UK" else {"UK": "United Kingdom"}.get(_tail, _tail)
    FESTS.append({**_f, "days": _days, "slug": _f_slug(_f["name"]), "country": _country,
                  "sort": _f.get("start") or min(_days.values()), "bands": sorted(_ks, key=lambda k: (-len(_f_songs.get(k, [])), bands[k]["name"].lower()))})
FESTS.sort(key=lambda f: f["sort"])
for _f in FESTS:
    _f["page"] = f"metal-festivals/{_f['slug']}.html" if len(_f["bands"]) >= 4 else ""
    for _k in _f["bands"]:
        FEST_BY_BAND.setdefault(_k, []).append(_f)


def fest_line(key):
    """The "Festivals" line on a band page."""
    fs = FEST_BY_BAND.get(key)
    if not fs:
        return ""
    return ('<h2 class="sub">' + esc(bands[key]["name"]) + ' at festivals and on cruises</h2><ul class="morenews">' + "".join(
        f'<li><a href="{f["page"] or "metal-festivals.html#f-" + f["slug"]}">{esc(f["name"])}</a><span>{esc(_f_when(f) if f.get("start") else fmt_date(f["days"][key]))}, {esc(f["place"])}</span></li>' for f in fs) + "</ul>")


def _f_play(f):
    """Up to 3 songs from each of its bands, mixed so every band comes up."""
    lists = [[s["v"] for s in _f_songs.get(k, [])[:3]] for k in f["bands"]]
    ids = [l[i] for i in range(3) for l in lists if len(l) > i]
    if not ids:
        return ""
    return (f'<div class="btns"><button type="button" class="btn playband" data-playband="{esc(",".join(ids))}" data-label="{esc(f["name"])}">'
            f'&#9654;&#xFE0E; Play {len(ids)} song{"s" if len(ids) != 1 else ""} from {esc(f["name"])} bands</button></div>')


def _f_bands(f):
    return '<ul class="fb">' + "".join(
        f'<li><a href="bands/{esc(k)}.html">{esc(bands[k]["name"])}</a>' + (f' <span class="muted">{esc(datetime.date.fromisoformat(f["days"][k]).strftime("%b %-d"))}</span>' if k in f["days"] else "") + "</li>"
        for k in sorted(f["bands"], key=lambda k: bands[k]["name"].lower())) + "</ul>"


F_CSS = """<style>.fb{list-style:none;margin:10px 0 0;padding:0;columns:14rem;column-gap:1.5rem}.fb li{break-inside:avoid}.fb a{display:inline-block;padding:9px 0}
.ffind{display:flex;flex-wrap:wrap;gap:14px;margin:18px 0 0;max-width:740px}.ffind label{flex:1 1 240px;min-width:0;font:700 16px/1.3 "Archivo",sans-serif}
.ffind input,.ffind select{display:block;width:100%;min-height:50px;margin-top:6px;padding:8px 12px;font-size:18px;border:1px solid #8a8378;border-radius:0;background:#0b0a0a;color:#f4ecdc;color-scheme:dark}
.ffind input:focus-visible,.ffind select:focus-visible{outline:2px solid #fff;outline-offset:2px}</style>"""


F_STATES = {"OH": "Ohio", "FL": "Florida", "WI": "Wisconsin", "MD": "Maryland", "TX": "Texas", "PA": "Pennsylvania", "WA": "Washington", "OK": "Oklahoma", "CA": "California", "KY": "Kentucky",
            "NV": "Nevada", "AZ": "Arizona", "NY": "New York", "IL": "Illinois", "MI": "Michigan", "CO": "Colorado", "GA": "Georgia", "NC": "North Carolina", "VA": "Virginia", "MA": "Massachusetts", "TN": "Tennessee", "MO": "Missouri"}


def _fest_pages():
    os.makedirs("metal-festivals", exist_ok=True)
    keep = set()
    note = '<p class="muted small">Bands listed here play on HeavyMusix Radio; the full bill is bigger. Dates and bands come from the bands and festivals and are checked before they go up. Always confirm with the festival before you book.</p>'
    for f in FESTS:
        if not f["page"]:
            continue
        keep.add(f["slug"] + ".html")
        nm, yr = f["name"], (f.get("start") or f["sort"])[:4]
        names = [bands[k]["name"] for k in f["bands"]]
        body = f"""{F_CSS}<section class="hero"><div class="wrap"><div class="bandposter">
  <p class="kicker">{"Metal cruise" if f["kind"] == "cruise" else "Metal festival"}</p>
  <h1>{esc(nm)} {yr}: hear the bands</h1>
  <p class="lead">{esc(_f_when(f))}. {esc(f["place"])}. {len(names)} of its bands play on HeavyMusix Radio. Warm up free, no sign-up.</p>
  {_f_play(f)}</div>
  <div class="sharebar"><button type="button" class="sharebtn" data-share>Send this to who you're going with</button></div>
</div></section>
<section><div class="wrap"><h2>Bands from {esc(nm)} you can hear now</h2>{_f_bands(f)}{note}
{go_tiles([("metal-festivals.html", "All festivals and cruises", "&#127758;&#xFE0E;"), ("metal-shows.html", "Shows near you", "&#127758;&#xFE0E;")])}</div></section>"""
        ev = {"@context": "https://schema.org", "@type": "MusicEvent" if f["kind"] == "cruise" else "Festival", "name": f"{nm} {yr}", "startDate": f.get("start") or f["sort"], "endDate": f.get("end") or f["sort"],
              "location": {"@type": "Place", "name": f["place"], "address": f["place"]}, "performer": [{"@type": "MusicGroup", "name": x} for x in names]}
        page(f["page"], f"{nm} {yr} bands: hear {', '.join(names[:3])} and more free | HeavyMusix",
             cut(f"{nm} {yr}, {_f_when(f)}, {f['place']}. Play songs from {len(names)} of its bands free: {', '.join(names[:5])} and more.", 158),
             body, nav="metal-shows.html", ld=[ev, crumbs(("Metal festivals and cruises", "metal-festivals.html"), (nm, f["page"]))])
        pages.append((f["page"], TODAY.isoformat()))
    for x in os.listdir("metal-festivals"):
        if x.endswith(".html") and x not in keep:
            os.remove(os.path.join("metal-festivals", x))

    def tile(f):
        names = [bands[k]["name"] for k in f["bands"]]
        nb = f' &middot; {len(names)} band{"s" if len(names) != 1 else ""} to hear' if names else ""
        find = " ".join([f["name"], f["place"], F_STATES.get(f["place"][-2:], ""), f["country"], {"United States": "usa us america", "United Kingdom": "uk england"}.get(f["country"], ""), _f_when(f), "cruise" if f["kind"] == "cruise" else "festival"] + names)
        inner = (_f_play(f) + _f_bands(f)) if names else "<p>No bands from our radio on this one yet. We add them as lineups come out.</p>"
        more = f'<a class="btn ghost" href="{f["page"]}">Open the {esc(f["name"])} page</a> ' if f["page"] else ""
        return (f'<details class="hm-tile fest" id="f-{f["slug"]}" data-c="{esc(f["country"])}" data-find="{esc(find.lower())}"><summary><span class="tile-ico" aria-hidden="true">{"&#9875;&#xFE0E;" if f["kind"] == "cruise" else "&#9733;&#xFE0E;"}</span>'
                f'<span class="tile-txt"><span class="tile-name">{esc(f["name"])}</span><span class="tile-live">{esc(_f_when(f))} &middot; {esc(f["place"])}{nb}</span></span><span class="tile-arrow" aria-hidden="true"></span></summary>'
                f'<div class="tile-body">{inner}<p class="tile-foot">{more}<button type="button" class="btn ghost tile-close">Close</button></p></div></details>')

    cr, fe = [f for f in FESTS if f["kind"] == "cruise"], [f for f in FESTS if f["kind"] != "cruise"]
    cs = sorted({f["country"] for f in fe})
    nb = len(FEST_BY_BAND)
    js = """<script>(function(){
  /* City, country, festival or band: filters the list on this page as you type. Nothing is sent or saved. */
  var q = document.getElementById("f-q"), c = document.getElementById("f-c"), out = document.getElementById("f-n"); if (!q || !c) return;
  var plain = function(s){ return s.toLowerCase().normalize("NFD").replace(/[\\u0300-\\u036f]/g, ""); };
  var list = [].slice.call(document.querySelectorAll(".fest")).map(function(e){ return [e, plain(e.dataset.find), e.dataset.c]; });
  function run(){
    var w = plain(q.value.trim()).split(/\\s+/).filter(Boolean), n = 0;
    list.forEach(function(x){ var ok = (!c.value || x[2] === c.value) && w.every(function(p){ return x[1].indexOf(p) > -1; }); x[0].hidden = !ok; if (ok) n++; });
    document.querySelectorAll("[data-fgroup]").forEach(function(g){ g.hidden = !g.querySelector(".fest:not([hidden])"); });
    out.textContent = (w.length || c.value) ? (n ? n + (n === 1 ? " match" : " matches") : "Nothing yet. Try a country, or a band.") : "";
  }
  q.addEventListener("input", run); c.addEventListener("change", run); run();
  if (location.hash.indexOf("#f-") === 0){ var d = document.getElementById(location.hash.slice(1)); if (d && d.tagName === "DETAILS") d.open = true; }
})();</script>"""
    body = f"""{F_CSS}<section class="hero"><div class="wrap">
  <p class="kicker">The metal hub</p>
  <h1>Metal festivals and cruises, 2027 and forward</h1>
  <p class="lead">{len(fe)} festivals in {len(cs)} countries and {len(cr)} cruises. {nb} of the bands we play are on the bill. Find them, then hear them free.</p>
  <div class="ffind" role="search"><label for="f-q">City, country, festival or band<input type="search" id="f-q" placeholder="Germany, Columbus, Jinjer" autocomplete="off"></label>
  <label for="f-c">Country<select id="f-c"><option value="">All countries</option>{"".join(f'<option>{esc(x)}</option>' for x in cs)}<option>At sea</option></select></label></div>
  <p id="f-n" role="status" aria-live="polite" class="muted"></p>
</div></section>
<section data-fgroup aria-labelledby="f-cr"><div class="wrap"><h2 id="f-cr">Metal cruises</h2><div class="hm-tiles">{"".join(map(tile, cr))}</div></div></section>
<section data-fgroup aria-labelledby="f-fe"><div class="wrap"><h2 id="f-fe">Metal festivals</h2><div class="hm-tiles">{"".join(map(tile, fe))}</div>{note}
<p>Run a festival or a cruise? Being listed is free. Send your dates and lineup to <strong>info@heavymusix.com</strong>.</p>
{go_tiles([("metal-shows.html", "Shows near you", "&#127758;&#xFE0E;"), ("bands.html", "Find a band", "&#129304;&#xFE0E;")])}</div></section>{js}"""
    ys = sorted({f["sort"][:4] for f in FESTS})
    page("metal-festivals.html", f"Metal Festivals and Cruises {'-'.join([ys[0], ys[-1]] if len(ys) > 1 else ys)}: Dates, Cities, Bands | HeavyMusix",
         cut(f"{len(fe)} metal festivals in {len(cs)} countries and {len(cr)} metal cruises: dates, cities and the bands playing. Search by city, country or band and hear them free.", 158),
         body, nav="metal-shows.html", ld=crumbs(("Metal festivals and cruises", "metal-festivals.html")))
    pages.append(("metal-festivals.html", TODAY.isoformat()))
    print(f"Metal festivals and cruises: {len(fe)} festivals, {len(cr)} cruises, {nb} of our bands, {len(keep)} festival pages")
