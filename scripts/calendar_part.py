# City calendar of metal shows (Heavy, Dec 29, 2026: "Best idea go", then "Why just local?": every city, not only Phoenix).
# For clubs, promoters, agents and bands: pick a city and a distance, see which nights already have a metal show on our list.
# Metal and rock together, rock marked, with a metal-only choice (Heavy, Dec 29, 2026: "it works better to see all shows to plan better").
# This page only: the two sides of the site stay separate. Run inside build_pages.py after rock_site.py, from both sides' checked
# rows (W_ROWS, W_CITY and the rock copies in _g). No new collecting.
# SAMPLE: noindex, not linked and off the sitemap until Heavy has looked at it. Free. Nothing is offered or priced here.
# "Free of metal shows" means on OUR list, never that a room is available: the page says so.
# City positions: show/city_geo.json, kept up to date weekly by scripts/city_geo.py (a city without one shows only its own nights).
_cal_geo = load_json("show/city_geo.json", {})
_cal_end = (TODAY + datetime.timedelta(days=370)).isoformat()
_cal_day = {}
for _r in W_ROWS:
    _cal_day.setdefault((_r["d"], _r["key"]), set()).update(_w_band(x) for x in _r["bands"].split(","))
_cal_rock = [r for r in _g["W_ROWS"] if not {_w_band(x) for x in r["bands"].split(",")} & _cal_day.get((r["d"], r["key"]), set())]   # a crossover band's show is already there
_cal_city = {**_g["W_CITY"], **W_CITY}
_cal_rows = sorted([[r["d"], r["key"], r["bands"], r["venue"], k] for k, rs in ((0, W_ROWS), (1, _cal_rock)) for r in rs if r["d"] <= _cal_end], key=lambda x: (x[0], x[4], x[2].lower()))
_cal_doc = json.dumps({"made": TODAY.isoformat(),
                       "cities": {k: [c["show"], c["country"]] + (_cal_geo.get(k) or []) for k, c in _cal_city.items()},
                       "shows": _cal_rows},
                      ensure_ascii=False, separators=(",", ":"))
if not os.path.exists("show/calendar.json") or open("show/calendar.json", encoding="utf-8").read() != _cal_doc:
    with open("show/calendar.json", "w", encoding="utf-8") as f:
        f.write(_cal_doc)
_cal_keep, W_CITY = W_CITY, _cal_city   # _pick_groups() lists W_CITY
_cal_opts = "".join(f'<optgroup label="{esc(g)}">' + "".join(f'<option value="{esc(k)}">{esc(W_CITY[k]["show"])}</option>' for k in ks) + "</optgroup>"
                    for g, ks in _pick_groups())
W_CITY = _cal_keep
_cal_js = r"""
(function(){
  var out = document.getElementById("cal-out"); if (!out) return;
  var city = document.getElementById("cal-city"), far = document.getElementById("cal-far"), kind = document.getElementById("cal-kind"), sum = document.getElementById("cal-sum"), D = null;
  var MON = ["January","February","March","April","May","June","July","August","September","October","November","December"];
  var DAY = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
  function el(t, c, x){ var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function iso(y, m, d){ return y + "-" + ("0" + (m + 1)).slice(-2) + "-" + ("0" + d).slice(-2); }
  function miles(a, b){ var p = Math.PI / 180, h = Math.pow(Math.sin((b[2] - a[2]) * p / 2), 2) + Math.cos(a[2] * p) * Math.cos(b[2] * p) * Math.pow(Math.sin((b[3] - a[3]) * p / 2), 2); return 7918 * Math.asin(Math.sqrt(h)); }
  /* Who is playing and where, under each month without a tap (Heavy, Dec 29, 2026: "It just says how many shows?"). A tap on a night narrows it. */
  function rows(info, title, list, more, fn){
    info.textContent = ""; info.appendChild(el("p", "cal-t", title)); var u = el("ul");
    list.forEach(function(x){ var s = x[1], li = el("li"); if (x[0]) li.appendChild(el("span", "cal-w", x[0])); var w = el("div"); w.appendChild(el("strong", "", s[2])); if (s[4]) w.appendChild(el("span", "cal-r", "Rock")); w.appendChild(el("span", "cal-v", (s[3] ? s[3] + ", " : "") + D.cities[s[1]][0])); li.appendChild(w); u.appendChild(li); });
    info.appendChild(u);
    if (more){ var b = el("button", "cal-more", more); b.type = "button"; b.addEventListener("click", fn); info.appendChild(b); }
  }
  function all(info, month, g, full){
    g.querySelectorAll("button").forEach(function(q){ q.setAttribute("aria-expanded", "false"); });
    var cut = !full && month.length > 10;
    rows(info, "Who\u2019s playing", cut ? month.slice(0, 8) : month, cut ? "Show all " + month.length : "", function(){ all(info, month, g, 1); });
  }
  function draw(){
    if (!D) return; if (!city.value){ out.textContent = ""; sum.textContent = "Type a city to see its nights."; return; }
    var full = /-az$/.test(city.value), me = D.cities[city.value], lim = +far.value, near = {}, by = {}, n = 0, both = kind.value !== "metal", what = both ? "metal or rock show" : "metal show";
    Object.keys(D.cities).forEach(function(k){ var c = D.cities[k]; if (k === city.value || (lim && me.length > 3 && c.length > 3 && miles(me, c) <= lim)) near[k] = 1; });
    D.shows.forEach(function(s){ if (near[s[1]] && (both || !s[4])){ (by[s[0]] = by[s[0]] || []).push(s); n++; } });
    out.textContent = "";
    var t = D.made.split("-"), y = +t[0], m0 = +t[1] - 1, today = +t[2], open = 0, wk = 0;
    for (var i = 0; i < 6; i++){
      var yy = y + Math.floor((m0 + i) / 12), mm = (m0 + i) % 12, last = new Date(yy, mm + 1, 0).getDate(), pad = new Date(yy, mm, 1).getDay();
      var sec = el("div", "cal-m"), h = el("h2", "", MON[mm] + " " + yy), g = el("div", "cal-g"), info = el("div", "cal-i");
      info.setAttribute("aria-live", "polite"); var month = [];
      DAY.forEach(function(d){ var x = el("span", "cal-h", d.slice(0, 3)); x.setAttribute("aria-hidden", "true"); g.appendChild(x); });
      for (var p = 0; p < pad; p++) g.appendChild(el("span", "cal-x"));
      var free = [], wk0 = wk;
      for (var d = 1; d <= last; d++){
        var k = iso(yy, mm, d), a = by[k] || [], dw = new Date(yy, mm, d).getDay(), past = i === 0 && d < today;
        if (past){ g.appendChild(el("span", "cal-d cal-p", d)); continue; }
        if (dw === 5 || dw === 6){ wk++; if (!a.length){ open++; free.push(DAY[dw].slice(0, 3) + " " + d); } }
        var b = el(a.length ? "button" : "span", "cal-d" + (a.length ? " cal-on" : ""), d);
        if (a.length){
          a.forEach(function(s){ month.push([DAY[dw].slice(0, 3) + " " + d, s]); });
          b.type = "button"; b.appendChild(el("small", "", a.length === 1 ? "1 show" : a.length + " shows"));
          b.setAttribute("aria-label", DAY[dw] + ", " + MON[mm] + " " + d + ": " + (a.length === 1 ? "1 " + what : a.length + " " + what + "s")); b.setAttribute("aria-expanded", "false");
          (function(b, a, info, label, g, month){ b.addEventListener("click", function(){
            var was = b.getAttribute("aria-expanded") === "true";
            g.querySelectorAll("button").forEach(function(q){ q.setAttribute("aria-expanded", "false"); });
            if (was){ all(info, month, g, 0); return; } b.setAttribute("aria-expanded", "true");
            rows(info, label, a.map(function(s){ return ["", s]; }), "Show the whole month", function(){ all(info, month, g, 0); });
          }); })(b, a, info, DAY[dw] + ", " + MON[mm] + " " + d, g, month);
        }
        g.appendChild(b);
      }
      sec.appendChild(h); sec.appendChild(g); if (month.length) all(info, month, g, 0);
      if (wk > wk0) sec.appendChild(el("p", "cal-f", free.length ? (full ? "Weekend nights with no " + what + " on our list: " : "Weekend nights with nothing on our list yet: ") + free.join(", ") : "Every Friday and Saturday left this month has a " + what + " on our list."));
      sec.appendChild(info);
      out.appendChild(sec);
    }
    var c = Object.keys(near).length;
    sum.textContent = n + " " + what + (n === 1 ? "" : "s") + " on our list for " + me[0] + (c > 1 ? " and " + (c - 1) + (c === 2 ? " nearby city" : " nearby cities") : "") + ". " + (full ? "In the next six months, " + open + " of " + wk + " Fridays and Saturdays have none." : "We don\u2019t have every show here yet, so check an empty night before you book it.");
    try { history.replaceState(null, "", location.pathname + "?city=" + city.value + "&far=" + far.value + (both ? "" : "&show=metal")); } catch (x) {}
  }
  city.addEventListener("change", draw); far.addEventListener("change", draw); kind.addEventListener("change", draw);
  fetch("/show/calendar.json").then(function(r){ return r.json(); }).then(function(j){
    D = j; var q = new URLSearchParams(location.search), w = q.get("city"); if (w && D.cities[w]) city.value = w; if (q.get("show") === "metal") kind.value = "metal"; if (q.get("far")) far.value = q.get("far"); if (!far.value) far.value = "40"; city.dispatchEvent(new Event("change", {bubbles: true}));
  }).catch(function(){ sum.textContent = "The calendar didn\u2019t load. Try again in a minute."; });
})();
"""
_cal_body = f"""<style>.cal-c{{display:grid;gap:16px;max-width:560px;margin:0 0 1rem}}.cal-c .wpick{{margin:0}}
.cal-c label{{display:block;margin:0 0 6px}}.cal-c select{{width:100%;min-height:48px;font-size:17px;padding:8px 10px}}
.cal-m{{padding:0 !important;margin:0 0 2.4rem;max-width:760px;background:none !important;border:0 !important}}.cal-g{{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px}}
.cal-h{{text-align:center;font-size:.85rem;padding:4px 0}}.cal-d{{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:52px;border:1px solid var(--edge);background:#0a090b;color:var(--bone);font:600 16px "Archivo",sans-serif;padding:3px 0;margin:0}}
.cal-p{{opacity:.45}}.cal-on{{background:var(--blood);color:#fff;border-color:var(--blood);cursor:pointer}}.cal-on small{{font-size:11px;line-height:1.2;color:#fff}}.cal-on[aria-expanded=true]{{outline:2px solid var(--bone);outline-offset:-2px}}
.cal-i ul{{list-style:none;margin:0;padding:0}}.cal-i li{{display:flex;gap:14px;padding:.6rem 0;border-bottom:1px solid var(--edge)}}.cal-w{{flex:0 0 4rem;font-weight:700;white-space:nowrap}}.cal-v{{display:block}}.cal-r{{display:inline-block;margin:0 0 0 .5rem;padding:0 .45rem;border:1px solid var(--bone-dim,#cfc7b4);font-size:.8rem;white-space:nowrap}}.cal-more{{min-height:44px;margin:.8rem 0 0}}.cal-t{{margin:1rem 0 .2rem;font-weight:700}}.cal-f{{margin:.8rem 0 0}}</style>
<section class="hero"><div class="wrap">
  <p class="kicker">For clubs, promoters, agents and bands</p>
  <h1>Is that night taken?</h1>
  <p class="lead">Type a city. See which nights already have a metal or rock show, who is playing and where, before you book one.</p>
</div></section>
<section><div class="wrap">
  <div class="cal-c"><div class="wpick"><label for="cal-city">City</label><select id="cal-city" data-citysearch><option value="">Choose a city</option>{_cal_opts}</select></div>
  <div><label for="cal-far">Count shows within</label><select id="cal-far"><option value="0">This city only</option><option value="25">25 miles (40 km)</option><option value="40" selected>40 miles (65 km)</option><option value="100">100 miles (160 km)</option></select></div>
  <div><label for="cal-kind">Show</label><select id="cal-kind"><option value="all">Metal and rock</option><option value="metal">Metal only</option></select></div></div>
  <p class="muted small">City not there? <a href="metal-shows.html#cityreq">Request it</a>.</p>
  <p id="cal-sum" role="status" aria-live="polite">Loading the calendar&hellip;</p>
  <div id="cal-out"></div>
  <p class="muted small">This is our list, not every show. In Arizona we list every metal show we can confirm. Everywhere else, and for rock, it is the tour dates of the bands we follow plus checked listings, so a night with nothing here may still have a show. It never means a room is free: ask the club. Updated every day.</p>
</div></section>
<script>{_cal_js}</script>"""
page("metal-calendar.html", "Metal and rock show calendar by city: which nights are taken? | HeavyMusix",
     "Pick a city and see which nights already have a metal or rock show on the HeavyMusix list. Free for clubs, promoters, agents and bands.",
     _cal_body, nav="metal-shows.html", extra_head='<meta name="robots" content="noindex, follow">')
_cal_miss = [k for k in _cal_city if k not in _cal_geo]
if len(_cal_miss) > 25:
    print(f"City calendar: {len(_cal_miss)} cities have no map position yet (scripts/city_geo.py adds them weekly)")
