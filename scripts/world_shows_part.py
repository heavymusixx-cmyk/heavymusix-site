# ---------------------------------------------------------------- metal shows worldwide (owner, Dec 20, 2026)
# "We become a metal hub for news and shows around the metal fans around the world": every upcoming show we know
# of, by country and city. Sources: Arizona shows (shows.js), the checked tour dates of every radio band
# (show/bands.json "tour"), and shows the world-shows robot checked on two sources (show/world_shows.json, "ok": true).
# Writes metal-shows.html (the hub), metal-shows/<city>.html (cities with 3+ shows) and world-shows.js (home card).
# Executed inside build_pages.py (exec), so it uses its helpers: page, esc, bands, news, shows, slug_of, tour_event ...
US_ST = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK "
            "OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC PR".split())
CA_PR = set("ON QC BC AB MB NS NB SK NL PE".split())
COUNTRY_FIX = {"UK": "United Kingdom", "England": "United Kingdom", "Scotland": "United Kingdom", "Wales": "United Kingdom",
               "Northern Ireland": "United Kingdom", "USA": "United States", "US": "United States", "U.S.": "United States",
               "Czechia": "Czech Republic", "Holland": "Netherlands", "The Netherlands": "Netherlands"}
CITY_ALIAS = {"Frankfurt am Main": "Frankfurt", "Montréal": "Montreal", "Köln": "Cologne", "München": "Munich", "Wien": "Vienna",
              "Praha": "Prague", "Kraków": "Krakow", "Lisboa": "Lisbon", "New York City": "New York", "NYC": "New York",
              "Québec City": "Quebec City", "Zürich": "Zurich", "Göteborg": "Gothenburg", "København": "Copenhagen", "Łódź": "Lodz"}
NEWS_SKIP_CITY = {"Nice", "Reading", "Mobile", "Orange", "Normal", "Wolf", "Hell", "Sale", "Bath", "Split", "Commerce"}


def world_place(city):
    """("Los Angeles", "CA", "United States") from "Los Angeles, CA"; ("London", "", "United Kingdom") from "London, UK"."""
    parts = [x.strip() for x in (city or "").rsplit(",", 1)]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return None
    name, tail = parts
    name = CITY_ALIAS.get(name, name)
    if tail in US_ST:
        return name, tail, "United States"
    if tail in CA_PR:
        return name, "", "Canada"   # tour pages mix "Toronto, ON" and "Toronto, Canada": one Toronto
    return name, "", COUNTRY_FIX.get(tail, tail)


def w_slug(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


W_ROWS, _w_seen = [], {}


def _w_plain(s):
    """No accents, lower case: "Zénith" and "Zenith", "Düsseldorf" and "Dusseldorf" are one place."""
    import unicodedata
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower() or (s or "").lower()


_w_day = {}


def _w_club(venue, city):
    """The club's name for matching: no "The", no "(with ...)" or festival note, no city at the end. Room notes stay,
    named rooms too: The Masquerade's Heaven and Hell can hold two different shows on one night (second look, Dec 29, 2026)."""
    v = re.sub(r"\s*\((?![^)]*(?:stairs|room|stage|patio|outdoor|indoor|lounge|bar|heaven|hell|purgatory|altar|sala|pandora|catacombs|grand theatre))[^)]*\)", "", _w_plain(venue)).strip()
    v = re.sub(r"^the\s+|[^\w]+", "", v)
    c = re.sub(r"[^\w]+", "", _w_plain(city))
    return v[:-len(c)] if v.endswith(c) and len(v) > len(c) + 4 else v


def _w_like(a, b, city):
    a, b = _w_club(a, city), _w_club(b, city)
    return bool(a and b) and (a in b or b in a or a[:6] == b[:6])


def _w_band(x):
    """A band's name for matching: "Brutal Bash 3: Nuclear Remains" is Nuclear Remains (Dec 29, 2026: listed twice on one bill)."""
    return x.split(": ", 1)[-1].strip().lower()


def _w_add(d, bill, venue, city_txt, band_key="", age=""):
    p, bill = world_place(city_txt), clean_bill(bill)
    if not p or not bill or _nh(venue) in NOT_FEST or d < TODAY.isoformat():
        return
    name, region, country = p
    # Same night, same city, same club = one show, even when one source writes "The Rebel Lounge" and another "Rebel Lounge"
    # (Dec 26, 2026). The fuller bill wins. The city is part of the check, so House of Blues in two cities stays two shows.
    # A "(with ...)" note after the club ("Arizona Financial Theatre (with Polyphia)") is not part of its name (Dec 28, 2026:
    # Phoenix listed Ladrones and Polyphia's Feb 5 bill twice).
    # "House of Blues" and "House of Blues Dallas" are one club, and a band plays a city once a night, so two rows that
    # share a band are one show too (Dec 29, 2026: Clutch's Dallas date and Judas Priest's Las Vegas date were listed twice).
    k = (d, _w_plain(name), region if region else country, _w_club(venue, name))
    old = _w_seen.get(k) if venue else None
    mine = [x.strip() for x in bill.split(",") if x.strip()]
    if not old:
        old = next((r for r in _w_day.get(k[:3], []) if {_w_band(x) for x in r["bands"].split(",")} & {_w_band(x) for x in mine}), None)
        if old and venue and old["venue"] and not _w_like(old["venue"], venue, name):
            print(f"NOTE: {d} {city_txt}: {bill[:40]} is listed at both {old['venue']} and {venue}; shown once, check the club")
    if old:
        theirs = [x.strip() for x in old["bands"].split(",") if x.strip()]
        first, second = (mine, theirs) if len(mine) > len(theirs) else (theirs, mine)   # the fuller bill's order wins
        full = []
        for x in first + second:
            if _w_band(x) not in {_w_band(y) for y in full}:
                full.append(x)
        if len(full) > 1:
            old["band"] = ""
        old["bands"] = ", ".join(full)
        old["venue"] = old["venue"] or venue or ""
        old["age"] = old["age"] or age
        if venue:
            _w_seen.setdefault(k, old)
        # The full bill can link two rows that shared no band before (Testament's date and Meshuggah's, then the tour's
        # own row): fold the leftover one in too (Dec 29, 2026).
        have = {_w_band(x) for x in full}
        for r in [r for r in _w_day.get(k[:3], []) if r is not old and {_w_band(x) for x in r["bands"].split(",")} & have]:
            for x in (x.strip() for x in r["bands"].split(",")):
                if x and _w_band(x) not in {_w_band(y) for y in full}:
                    full.append(x)
            old["bands"], old["band"] = ", ".join(full), "" if len(full) > 1 else old["band"]
            old["venue"], old["age"] = old["venue"] or r["venue"], old["age"] or r["age"]
            W_ROWS[:] = [x for x in W_ROWS if x is not r]
            _w_day[k[:3]].remove(r)
            for kk in [kk for kk, v in _w_seen.items() if v is r]:
                _w_seen[kk] = old
        return
    W_ROWS.append({"d": d, "bands": bill, "venue": venue or "", "name": name, "region": region, "country": country,
                   "key": w_slug(name + ("-" + region if region else "") + ("" if region else "-" + country)),
                   "show": name + (", " + region if region else ""), "band": band_key, "age": age})
    _w_seen[k] = W_ROWS[-1]
    _w_day.setdefault(k[:3], []).append(W_ROWS[-1])


for _s in shows:                                             # Arizona (full bills, already checked daily)
    _w_add(_s["date"], _s["bands"], _s["venue"], f'{_s["city"]}, AZ', "", _s.get("age", ""))
for _bk, _b in bands.items():                                # every radio band's checked tour dates
    for _t in (_b.get("tour") or []):
        _w_add(_t.get("d", ""), _b["name"], _t.get("venue", ""), _t.get("city", ""), _bk if os.path.exists(f"bands/{_bk}.html") else "", _t.get("age", ""))
for _s in load_json("show/world_shows.json", {"shows": []}).get("shows", []):   # big metal cities, two sources each
    if _s.get("ok"):
        _w_add(_s.get("d", ""), _s.get("bands", ""), _s.get("venue", ""), _s.get("city", ""), "", _s.get("age", ""))
W_ROWS.sort(key=lambda r: (r["d"], r["bands"].lower()))

W_CITY = {}
for _r in W_ROWS:
    W_CITY.setdefault(_r["key"], {"show": _r["show"], "name": _r["name"], "country": _r["country"], "rows": []})["rows"].append(_r)
W_COUNTRY = {}
for _k, _c in W_CITY.items():
    W_COUNTRY.setdefault(_c["country"], []).append(_k)
_w_order = sorted(W_COUNTRY, key=lambda c: (-sum(len(W_CITY[k]["rows"]) for k in W_COUNTRY[c]), c))
for _c in W_COUNTRY:
    W_COUNTRY[_c].sort(key=lambda k: (-len(W_CITY[k]["rows"]), W_CITY[k]["show"]))


# City picker order (owner's friend, Dec 20, 2026: "some kind of sorting on the city names selector. Either by state or
# city by alpha"): US cities grouped by state, A to Z; then every other country A to Z, cities A to Z inside each.
US_STATES = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
             "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia",
             "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
             "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
             "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
             "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
             "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
             "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
             "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
             "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming"}


def _alpha(t):
    import unicodedata
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def _pick_groups():
    """[(group label, [city keys])]: US states first (A-Z), then countries (A-Z); cities A-Z inside each."""
    us, other = {}, {}
    for k, c in W_CITY.items():
        if c["country"] == "United States":
            st = c["show"].rsplit(",", 1)[-1].strip()
            us.setdefault(f"United States: {US_STATES.get(st, st)}", []).append(k)
        else:
            other.setdefault(c["country"], []).append(k)
    out = []
    for groups in (us, other):
        for g in sorted(groups, key=_alpha):
            out.append((g, sorted(groups[g], key=lambda k: _alpha(W_CITY[k]["show"]))))
    return out


def _w_txt(t):
    return " ".join(str(x) for x in t) if isinstance(t, list) else str(t or "")


def _w_news(city):
    """Newest metal news that names this city (word match), for the city's local news."""
    nm = city["name"]
    if len(nm) < 4 or nm in NEWS_SKIP_CITY:
        return []
    rx = re.compile(r"\b" + re.escape(nm) + r"\b")
    return [n for n in news if n.get("tag") not in ("Site", "Coming soon") and rx.search(n.get("title", "") + " " + _w_txt(n.get("text", "")))][:3]


W_PAGE_MIN = 3   # a city gets its own page once it has 3+ upcoming shows (thin pages hurt more than help)


def _w_li(r):
    d = datetime.date.fromisoformat(r["d"])
    who = f'<a href="bands/{esc(r["band"])}.html">{esc(r["bands"])}</a>' if r["band"] else esc(r["bands"])
    return (f'<li class="srow" data-date="{r["d"]}">{show_badge(r["d"])}<strong>{who}</strong><span class="wsrc">{d.strftime("%a, %b %-d, %Y")}'
            f'{(" &middot; " + esc(r["venue"])) if r["venue"] else ""}, {esc(r["show"])}</span>{age_html(r, short=True)}{world_venue_html(r["venue"], r["show"] if r["region"] else r["show"] + ", " + r["country"], {"date": r["d"], "bands": r["bands"]})}</li>')


def _w_nights():
    """Every show of the next 8 days, one row per night, plus the next few after that, for the Tonight and This weekend
    buttons (Heavy, Dec 31, 2026: "For shows can we add a tonight search?"). It sits in a <template>, so it costs nothing until
    tapped, and the fan's own device decides what "tonight" is. The build-time badge comes off: it could be a day old."""
    end = (TODAY + datetime.timedelta(days=8)).isoformat()
    rows = [r for r in W_ROWS if r["d"] <= end] or []
    rows += [r for r in W_ROWS if r["d"] > end][:max(0, 6 - len(rows))]
    return "".join(_w_li(r).replace(show_badge(r["d"]), "", 1).replace('<li class="srow"', f'<li class="srow" data-key="{esc(r["key"])}" data-country="{esc(r["country"])}"', 1)
                   for r in rows)


def _w_run_li(rs):
    """A band playing the same venue 3+ nights (a residency) is one row, with every date folded underneath,
    so one big run doesn't bury every other show in the city (owner, Dec 20, 2026, Las Vegas)."""
    r = rs[0]
    a, b = datetime.date.fromisoformat(rs[0]["d"]), datetime.date.fromisoformat(rs[-1]["d"])
    span = f'{a.strftime("%b %-d")} to {b.strftime("%b %-d, %Y")}'
    who = f'<a href="bands/{esc(r["band"])}.html">{esc(r["bands"])}</a>' if r["band"] else esc(r["bands"])
    dates = "".join(f'<li>{datetime.date.fromisoformat(x["d"]).strftime("%a, %b %-d, %Y")}{age_html(x, short=True)}</li>' for x in rs)
    return (f'<li class="srow" data-date="{r["d"]}">{show_badge(r["d"])}<strong>{who}</strong><span class="wsrc">{len(rs)} nights'
            f'{(" at " + esc(r["venue"])) if r["venue"] else ""}, {esc(r["show"])}: {span}</span>'
            f'{world_venue_html(r["venue"], r["show"] if r["region"] else r["show"] + ", " + r["country"], {"date": r["d"], "bands": r["bands"]})}<details class="wrun"><summary>All {len(rs)} dates</summary><ul>{dates}</ul></details></li>')


def _w_items(rows):
    """Rows as list items, in date order, with each 3+ night run at one venue folded into one item."""
    groups = {}
    for r in rows:
        groups.setdefault((r["bands"].lower(), r["venue"].lower(), r["key"]), []).append(r)
    out, done = [], set()
    for r in rows:
        g = (r["bands"].lower(), r["venue"].lower(), r["key"])
        if len(groups[g]) >= 3 and r["venue"]:
            if g not in done:
                done.add(g)
                out.append(_w_run_li(groups[g]))
        else:
            out.append(_w_li(r))
    return out


def _w_list(rows, n=5):
    items = _w_items(rows)
    if len(items) <= n:
        return '<ul class="morenews">' + "".join(items) + "</ul>"
    return ('<ul class="morenews">' + "".join(items[:n]) + "</ul>"
            f'<details class="wmore"><summary>Show {len(items) - n} more</summary><ul class="morenews">'
            + "".join(items[n:]) + "</ul></details>")


def _w_news_html(city):
    ns = _w_news(city)
    if not ns:
        return ""
    return (f'<p class="wnews-h">Metal news from {esc(city["name"])}</p><ul class="wnews">'
            + "".join(f'<li><a href="news/{esc(quote(slug_of(n)))}.html">{esc(n["title"])}</a></li>' for n in ns) + "</ul>")


# "Get shows near you by email" (radio.js nearJoin draws the box; scripts/fan_email.py sends that city's shows first)
W_NEAR = '<section class="nearsec" aria-label="Shows near you by email"><div class="wrap"><div data-nearjoin="CITY"></div></div></section>'
W_REQ = """<section class="wreq" id="request-city" aria-labelledby="wreq-h"><div class="wrap">
  <h2 id="wreq-h">Don&rsquo;t see your city?</h2>
  <p>Tell us where you rock. The cities fans ask for most are the ones we add next.</p>
  <form id="cityreq" class="cityreq">
    <label for="cityreq-in">Your city and country</label>
    <div class="cityreq-row"><input id="cityreq-in" name="city" type="text" maxlength="60" required autocomplete="address-level2" placeholder="e.g. Monterrey, Mexico"><button type="submit">Request my city</button></div>
    <p class="muted small">We only count the city name. No email, no account, nothing else.</p>
    <p id="cityreq-msg" role="status" aria-live="polite"></p>
  </form>
</div></section>"""

W_JS = """<script>(function(){
  var K = "hm-city", sel = document.getElementById("mycity");
  function get(){ try { return localStorage.getItem(K) || ""; } catch(e){ return ""; } }
  function put(v){ try { if (v) localStorage.setItem(K, v); else localStorage.removeItem(K); } catch(e){} }
  function gc(p){ try { if (window.goatcounter && goatcounter.count) goatcounter.count({path: p, title: p, event: true}); } catch(e){} }
  function show(v){
    var out = document.getElementById("mycity-out"); if (!out) return;
    var src = v && document.getElementById("city-" + v);
    if (!src){ out.innerHTML = ""; out.hidden = true; return; }
    out.hidden = false;
    out.innerHTML = '<h2 class="mycity-h">Your city: ' + src.getAttribute("data-name") + '</h2>' + src.querySelector(".wbody").innerHTML;
  }
  if (sel){
    var v = get(); if (v && document.getElementById("city-" + v)) { sel.value = v; show(v); }
    sel.addEventListener("change", function(){ put(sel.value); show(sel.value); if (sel.value) gc("my-city/" + sel.value); });
  }
  var nbar = document.getElementById("wnight"), nout = document.getElementById("wnight-out"), ntpl = document.getElementById("wnight-rows");
  function iso(x){ return x.getFullYear() + "-" + String(x.getMonth() + 1).padStart(2, "0") + "-" + String(x.getDate()).padStart(2, "0"); }
  function night(f){
    nbar.querySelectorAll("button").forEach(function(b){ b.setAttribute("aria-pressed", b.getAttribute("data-n") === f ? "true" : "false"); });
    nout.innerHTML = ""; nout.hidden = !f; if (!f) return;
    var n = new Date(), a = iso(n), z = a, w = n.getDay(), when = f === "tonight" ? "tonight" : "this weekend";
    if (f === "weekend"){   // Friday to Sunday; once it has started, what is left of it
      var s = new Date(n), e = new Date(n); e.setDate(e.getDate() + (7 - w) % 7);
      if (w > 0 && w < 5) s.setDate(s.getDate() + 5 - w);
      a = iso(s); z = iso(e);
    }
    var rows = [].slice.call(ntpl.content.querySelectorAll("li[data-key]")), key = sel ? sel.value : "";
    var hit = rows.filter(function(li){ var d = li.getAttribute("data-date"); return d >= a && d <= z; });
    var sec = key && document.getElementById("city-" + key), name = sec ? sec.getAttribute("data-name") : "";
    var first = rows.concat(sec ? [].slice.call(sec.querySelectorAll("li[data-date]")) : []).filter(function(li){ return li.getAttribute("data-key") === key; })[0];
    var land = first ? first.getAttribute("data-country") : (sec && sec.closest(".wcountry") ? sec.closest(".wcountry").querySelector(".tile-name").textContent : "");
    function put2(tag, txt, cls){ var x = document.createElement(tag); x.textContent = txt; if (cls) x.className = cls; nout.appendChild(x); return x; }
    function list(lis, max){
      var ul = document.createElement("ul"); ul.className = "morenews";
      lis.slice(0, max).forEach(function(li){ ul.appendChild(li.cloneNode(true)); }); nout.appendChild(ul);
      if (lis.length > max){
        var d = document.createElement("details"), sm = document.createElement("summary"), u2 = document.createElement("ul");
        d.className = "wmore"; sm.textContent = "Show " + (lis.length - max) + " more"; u2.className = "morenews";
        lis.slice(max).forEach(function(li){ u2.appendChild(li.cloneNode(true)); }); d.appendChild(sm); d.appendChild(u2); nout.appendChild(d);
      }
    }
    put2("h2", "Metal shows " + when, "mycity-h");
    var here = hit.filter(function(li){ return li.getAttribute("data-key") === key; }), rest = hit.filter(function(li){ return here.indexOf(li) < 0; });
    if (name){
      if (here.length){ put2("h3", "In " + name); list(here, 10); }
      else {
        put2("p", "Nothing on our list in " + name + " " + when + ".");
        var nx = [].slice.call(sec.querySelectorAll("li[data-date]")).filter(function(li){ return li.getAttribute("data-date") > z; }).slice(0, 1);
        if (nx.length){ put2("h3", "Next in " + name); list(nx, 1); }
      }
    }
    if (rest.length){
      rest.sort(function(x, y){ return (y.getAttribute("data-country") === land) - (x.getAttribute("data-country") === land); });
      if (name) put2("h3", "Everywhere else"); list(rest, 8);
    } else if (!hit.length){
      if (!name) put2("p", "Nothing on our list " + when + ".");
      var soon = rows.filter(function(li){ return li.getAttribute("data-date") > z; }).slice(0, 5);
      if (soon.length){ put2("h3", name ? "Next up everywhere" : "Next up"); list(soon, 5); }
    }
    if (!name && hit.length) put2("p", "Pick your city above to see it first.", "muted small");
  }
  if (nbar && nout && ntpl){
    nbar.addEventListener("click", function(e){
      var b = e.target.closest("button"); if (!b) return;
      var f = b.getAttribute("aria-pressed") === "true" ? "" : b.getAttribute("data-n"); night(f); if (f) gc("shows-" + f);
    });
    if (sel) sel.addEventListener("change", function(){ var on = nbar.querySelector('[aria-pressed="true"]'); if (on) night(on.getAttribute("data-n")); });
    if (location.hash === "#tonight" || location.hash === "#weekend") night(location.hash.slice(1));
  }
  var f = document.getElementById("cityreq");
  if (f) f.addEventListener("submit", function(e){
    e.preventDefault();
    var inp = document.getElementById("cityreq-in"), msg = document.getElementById("cityreq-msg");
    var c = (inp.value || "").replace(/[^A-Za-z\\u00C0-\\u024F0-9 ,.'-]/g, "").trim().slice(0, 60);
    if (c.length < 2){ msg.textContent = "Type your city and country first."; inp.focus(); return; }
    gc("city-request/" + c.toLowerCase().replace(/[^a-z0-9\\u00C0-\\u024F]+/g, "-").replace(/^-|-$/g, ""));
    msg.textContent = "Got it! " + c + " is on our list. Keep the radio loud.";
    inp.value = "";
  });
})();</script>"""

W_CSS = """<style>
.wpick{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;margin:1rem 0}
.wpick label{font-weight:700}
.wpick select,.cityreq input{min-height:44px;padding:.5rem .7rem;border-radius:8px;border:1px solid #555;background:#111;color:#f2f2f2;font:inherit;max-width:100%}
.mycity{border:1px solid #444;border-radius:12px;padding:1rem;margin:1rem 0;background:#121212}
.mycity-h{margin-top:0}
.wcountry .tile-body h3{margin:1.2rem 0 .4rem}
.wcity{border-top:1px solid #333;padding:.4rem 0}
.wcity summary{min-height:44px;display:flex;align-items:center;cursor:pointer;font-weight:700}
.wmore summary{min-height:44px;display:inline-flex;align-items:center;cursor:pointer}
.wnews-h{font-weight:700;margin:.8rem 0 .2rem}
.wnews{margin:0 0 .6rem 1.1rem}
.cityreq-row{display:flex;flex-wrap:wrap;gap:.5rem;margin:.4rem 0}
.cityreq-row input{flex:1 1 14rem}
.cityreq button{min-height:44px}
.wstats{font-size:1.05rem}
.wmap{display:inline-flex;align-items:center;min-height:24px;padding:0 .45rem;margin-left:.4rem;border:1px solid #666;border-radius:6px;font-size:.85em;color:#f2f2f2;text-decoration:none;white-space:nowrap}
.wmap:hover,.wmap:focus-visible{border-color:#f2f2f2;text-decoration:underline}
.wrun summary{min-height:44px;display:inline-flex;align-items:center;cursor:pointer;font-size:.9em}
.wrun ul{margin:.2rem 0 .4rem 1.1rem}
</style>"""

# ---- city pages (3+ shows)
fresh_dir("metal-shows")
W_HAS_PAGE = set()
for _k, _c in W_CITY.items():
    if len(_c["rows"]) < W_PAGE_MIN:
        continue
    W_HAS_PAGE.add(_k)
    _body = f"""<section class="hero"><div class="wrap">
  <p class="kicker">Metal shows worldwide &middot; {esc(_c["country"])}</p>
  <h1>Metal shows in {esc(_c["show"])}</h1>
  <p class="lead">{len(_c["rows"])} upcoming metal shows in {esc(_c["name"])}, from bands on HeavyMusix Radio and checked listings. Always confirm with the venue before you go.</p>
  {_w_list(_c["rows"], 10)}
  {_w_news_html(_c)}
  {go_tiles([("metal-shows.html", "Metal shows worldwide", "&#127758;&#xFE0E;"), ("radio/", "Play HeavyMusix Radio", "&#9654;&#xFE0E;")])}
</div></section>
{W_NEAR.replace("CITY", esc(_c["show"] if _c["country"] == "United States" else _c["show"] + ", " + _c["country"]))}{MYSHOWS_HTML}{W_REQ}{W_JS}{MYSHOWS_JS}"""
    _ld = []
    for _r in _c["rows"][:50]:
        _ld.append({"@context": "https://schema.org", **tour_event(_r["bands"], {"d": _r["d"], "venue": _r["venue"], "city": _r["show"] + ("" if _r["region"] else ", " + _r["country"])})})
    _ld.append(crumbs(("Metal shows worldwide", "metal-shows.html"), (f"Metal shows in {_c['show']}", f"metal-shows/{_k}.html")))
    _yr = sorted({r["d"][:4] for r in _c["rows"]})   # people search "metal concerts in phoenix 2027"; every site above us has the year (Dec 26, 2026)
    page(f"metal-shows/{_k}.html", f"Metal Concerts in {_c['show']} {'-'.join(_yr[:1] + _yr[1:][-1:])}: {len(_c['rows'])} Metal Shows | HeavyMusix",
         cut(f"Upcoming metal concerts in {_c['show']}: {', '.join(list(dict.fromkeys(b.strip() for r in _c['rows'] for b in r['bands'].split(',') if b.strip()))[:6])} and more. Free, updated daily.", 158),
         W_CSS + _body, nav="metal-shows.html", ld=_ld)
    pages.append((f"metal-shows/{_k}.html", TODAY.isoformat()))

# ---- the hub
_n_cities, _n_countries = len(W_CITY), len(W_COUNTRY)
_opts, _sections = [], []
for _g, _ks in _pick_groups():
    _opts.append(f'<optgroup label="{esc(_g)}">' + "".join(
        f'<option value="{esc(k)}">{esc(W_CITY[k]["show"])} ({len(W_CITY[k]["rows"])})</option>' for k in _ks) + "</optgroup>")
for _cn in _w_order:
    _cities = []
    for _k in W_COUNTRY[_cn]:
        _c = W_CITY[_k]
        _more = f'<p><a href="metal-shows/{esc(_k)}.html">All {len(_c["rows"])} shows in {esc(_c["name"])}</a></p>' if _k in W_HAS_PAGE else ""
        _cities.append(f'<details class="wcity" id="city-{esc(_k)}" data-name="{esc(_c["show"])}"><summary>{esc(_c["show"])} '
                       f'&middot; {len(_c["rows"])} show{"s" if len(_c["rows"]) != 1 else ""}</summary><div class="wbody">'
                       f'{_w_list(_c["rows"][:10] if _k in W_HAS_PAGE else _c["rows"])}{_w_news_html(_c)}{_more}</div></details>')
    _ns = sum(len(W_CITY[k]["rows"]) for k in W_COUNTRY[_cn])
    _sections.append(f'<details class="hm-tile wcountry" id="country-{w_slug(_cn)}"><summary><span class="tile-ico" aria-hidden="true">&#127758;&#xFE0E;</span>'
                     f'<span class="tile-txt"><span class="tile-name">{esc(_cn)}</span><span class="tile-live">{_ns} show{"s" if _ns != 1 else ""} in '
                     f'{len(W_COUNTRY[_cn])} cit{"ies" if len(W_COUNTRY[_cn]) != 1 else "y"}</span></span><span class="tile-arrow" aria-hidden="true"></span></summary>'
                     f'<div class="tile-body">{"".join(_cities)}<p class="tile-foot"><button type="button" class="btn ghost tile-close">Close</button></p></div></details>')

W_BODY = f"""<section class="hero"><div class="wrap">
  <p class="kicker">The metal hub</p>
  <h1>Your metal shows, anywhere in the world</h1>
  <p class="lead wstats">{len(W_ROWS)} upcoming metal shows in {_n_cities} cities and {_n_countries} countries, from bands on HeavyMusix Radio, every Arizona show and checked listings in the big metal cities. New shows every day.</p>
  <div class="wpick"><label for="mycity">Your city</label><select id="mycity" data-citysearch><option value="">Pick your city</option>{"".join(_opts)}</select></div>
  <div class="showfilt" id="wnight" role="group" aria-label="Shows by night"><button type="button" aria-pressed="false" data-n="tonight">Tonight</button><button type="button" aria-pressed="false" data-n="weekend">This weekend</button></div>
  <div class="mycity" id="wnight-out" role="region" aria-label="Shows by night" hidden></div>
  <template id="wnight-rows">{_w_nights()}</template>
  <p class="muted small">We remember your city on this device only. No account needed. Going to a show? Tap the &#9734;&#xFE0E; beside it and it lands in <a href="#my-shows">My shows</a> with a countdown.</p>
  <div class="mycity" id="mycity-out" hidden></div>
  <p>Going to a festival or a cruise? <a href="metal-festivals.html">Metal festivals and cruises</a>, with the bands to hear first.</p>
  <p>In Arizona? <a href="arizona-metal-shows.html">Every Arizona metal show this week</a> has filters and venue directions.</p>
  <p>Where is metal playing most? <a href="metal-shows-report.html">The metal shows report</a>: busiest cities, clubs and touring bands.</p>
</div></section>
{W_NEAR.replace("CITY", "")}{MYSHOWS_HTML}<section aria-labelledby="w-browse"><div class="wrap">
  <h2 id="w-browse">Browse by country</h2>
  <div class="hm-tiles">{"".join(_sections)}</div>
  <p class="muted small">Dates come from the bands and venues and are checked before they go up. Always confirm with the venue before you go.</p>
</div></section>
{W_REQ}{W_JS}{MYSHOWS_JS}"""
page("metal-shows.html", f"Metal shows near you, worldwide: {len(W_ROWS)} upcoming concerts | HeavyMusix",
     cut(f"Find metal concerts in your city: {len(W_ROWS)} upcoming shows in {_n_cities} cities and {_n_countries} countries, updated daily. Free from HeavyMusix.", 158),
     W_CSS + W_BODY, nav="metal-shows.html",
     ld=crumbs(("Metal shows worldwide", "metal-shows.html")))
pages.append(("metal-shows.html", TODAY.isoformat()))

# ---- data for the home page "Your local metal" card (next 5 shows per city)
def _w_vinfo(r):
    """Checked club details for the home card's Club info panel: Arizona from venues.js, others from venues_world.json."""
    place = r["show"] if r["region"] else r["show"] + ", " + r["country"]
    v = VENUES.get(r["venue"]) if place.endswith(", AZ") else WVENUES.get(f'{r["venue"]} | {place}')
    out = {"w": place}
    if v and v.get("address"):
        out["a"] = (f'{v["address"]}, {v["city"]}, AZ {v.get("zip", "")}'.strip() if place.endswith(", AZ") else v["address"])
        for k, kk in (("phone", "p"), ("kids", "k"), ("community", "c"), ("merch", "m")):
            if v.get(k):
                out[kk] = v[k]
    if r.get("age"):
        out["g"] = r["age"]
    return out


def _w_card_rows(rows):
    """Next shows for the home card, a 3+ night run at one venue as one entry ("Metallica (12 nights, Jan 28 to Mar 13)")."""
    groups, out, done = {}, [], set()
    for r in rows:
        groups.setdefault((r["bands"].lower(), r["venue"].lower()), []).append(r)
    for r in rows:
        g = groups[(r["bands"].lower(), r["venue"].lower())]
        if len(g) >= 3 and r["venue"]:
            if id(g) in done:
                continue
            done.add(id(g))
            a, b = datetime.date.fromisoformat(g[0]["d"]), datetime.date.fromisoformat(g[-1]["d"])
            out.append([r["d"], f'{r["bands"]} ({len(g)} nights, {a.strftime("%b %-d")} to {b.strftime("%b %-d")})', r["venue"], _w_vinfo(r)])
        else:
            out.append([r["d"], r["bands"], r["venue"], _w_vinfo(r)])
    return out

_wjs = {"cities": [[k, W_CITY[k]["show"], W_CITY[k]["country"], 1 if k in W_HAS_PAGE else 0,
                    _w_card_rows(W_CITY[k]["rows"])[:5],
                    [[slug_of(n), n["title"]] for n in _w_news(W_CITY[k])[:2]], g]
                   for g, ks in _pick_groups() for k in ks], "total": len(W_ROWS)}
_wdoc = "/* Built by scripts/build_pages.py: metal shows worldwide for the home page card. Do not edit by hand. */\nvar WORLD = " + json.dumps(_wjs, ensure_ascii=False, separators=(",", ":")) + ";\n"
if not os.path.exists("world-shows.js") or open("world-shows.js", encoding="utf-8").read() != _wdoc:
    with open("world-shows.js", "w", encoding="utf-8") as _f:
        _f.write(_wdoc)
print(f"Metal shows worldwide: {len(W_ROWS)} shows, {_n_cities} cities, {_n_countries} countries, {len(W_HAS_PAGE)} city pages.")
