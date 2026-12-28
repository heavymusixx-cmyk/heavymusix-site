# Metal shows report (Heavy, Dec 28, 2026: "Yes" to a monthly report built from the shows we already list).
# Run inside build_pages.py right after world_shows_part.py, so it uses the same checked rows (W_ROWS, W_CITY, W_COUNTRY):
# no new collecting, no outside data. Builds metal-shows-report.html every day (the numbers are always current) and keeps
# one snapshot a month in show/shows_report.json so the page can show the change from last month. Totals only.
# Honest wording: these are the shows ON OUR LIST, never "all metal shows in the world".
# Money later (Money Ideas, Heavy's call): a sponsored city page or a deeper report for bookers. Never paid placement here.
import collections as _rc

_rp_90 = (TODAY + datetime.timedelta(days=90)).isoformat()
_rp_rows = W_ROWS
_rp_next90 = [r for r in _rp_rows if r["d"] <= _rp_90]
_rp_city = _rc.Counter(r["key"] for r in _rp_rows)
_rp_country = _rc.Counter(r["country"] for r in _rp_rows)
_rp_venue = _rc.Counter((r["venue"], r["show"]) for r in _rp_rows if r["venue"])
_rp_band = _rc.Counter(r["band"] for r in _rp_rows if r["band"])
_rp_month = _rc.Counter(r["d"][:7] for r in _rp_rows)
_rp_aged = [r for r in _rp_rows if r.get("age")]
_rp_all_ages = sum(1 for r in _rp_aged if r["age"] == "All ages")

# one snapshot a month (the first build of the month), so next month can say "up N"
_rp_file = "show/shows_report.json"
_rp_snap = load_json(_rp_file, {"months": {}})
_rp_key = TODAY.strftime("%Y-%m")
if _rp_key not in _rp_snap.get("months", {}):
    _rp_snap.setdefault("months", {})[_rp_key] = {
        "date": TODAY.isoformat(), "shows": len(_rp_rows), "cities": len(W_CITY), "countries": len(W_COUNTRY),
        "next_90_days": len(_rp_next90), "top_cities": [[W_CITY[k]["show"], n] for k, n in _rp_city.most_common(10)]}
    with open(_rp_file, "w", encoding="utf-8") as f:
        json.dump(_rp_snap, f, indent=1, ensure_ascii=False)
_rp_prev = sorted(k for k in _rp_snap["months"] if k < _rp_key)
_rp_last = _rp_snap["months"][_rp_prev[-1]] if _rp_prev else None


def _rp_change(now, key):
    if not _rp_last or not isinstance(_rp_last.get(key), int):
        return ""
    d = now - _rp_last[key]
    return f' <span class="muted small">({"up" if d >= 0 else "down"} {abs(d)} since {datetime.date.fromisoformat(_rp_last["date"]).strftime("%b %-d")})</span>'


def _rp_ol(items):
    return '<ol class="rp-ol">' + "".join(f"<li><span>{label}</span><span class=\"rp-n\">{n:,}</span></li>" for label, n in items) + "</ol>"


def _rp_city_label(k):
    c = W_CITY[k]
    return (f'<a href="metal-shows/{esc(k)}.html">{esc(c["show"])}</a>' if os.path.exists(f"metal-shows/{k}.html")
            else esc(c["show"])) + (f' <span class="muted small">{esc(c["country"])}</span>' if c["country"] not in ("USA", "United States") else "")


_rp_cities = _rp_ol([(_rp_city_label(k), n) for k, n in _rp_city.most_common(10)])
_rp_countries = _rp_ol([(esc(c), n) for c, n in _rp_country.most_common(10)])
_rp_venues = _rp_ol([(f'{esc(v)} <span class="muted small">{esc(s)}</span>', n) for (v, s), n in _rp_venue.most_common(10)])
_rp_bands = _rp_ol([(f'<a href="bands/{esc(k)}.html">{esc(bands[k]["name"])}</a>', n) for k, n in _rp_band.most_common(10) if k in bands])
_rp_months = _rp_ol([(datetime.date.fromisoformat(m + "-01").strftime("%B %Y"), n) for m, n in sorted(_rp_month.items())[:6]])
_rp_age_line = (f"<p>Of the {len(_rp_aged)} shows with a posted age limit, <strong>{_rp_all_ages}</strong> are all ages "
                f"({round(100 * _rp_all_ages / len(_rp_aged))}%). The rest are 13+, 16+, 18+ or 21+.</p>") if _rp_aged else ""

_rp_body = f"""<style>.rp-ol{{margin:0 0 1.6rem;padding-left:1.6rem}}.rp-ol li{{display:flex;justify-content:space-between;gap:1rem;padding:.55rem 0;border-bottom:1px solid rgba(255,255,255,.08)}}
.rp-n{{font-variant-numeric:tabular-nums;font-weight:700}}.rp-big{{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:1rem;margin:1.2rem 0}}
.rp-big p{{margin:0}}.rp-big strong{{display:block;font-size:2rem;line-height:1.1}}.rp-cols{{display:grid;gap:0 2.5rem;grid-template-columns:repeat(auto-fit,minmax(18rem,1fr))}}</style>
<section class="hero"><div class="wrap">
  <p class="kicker">Metal shows report</p>
  <h1>Where metal is playing, {TODAY.strftime("%B %Y")}</h1>
  <p class="lead">Every number here comes from the upcoming shows on our list: the tour dates of the bands on HeavyMusix Radio, every Arizona show and checked listings in the big metal cities. Updated every day.</p>
  <div class="rp-big">
    <p><strong>{len(_rp_rows):,}</strong>upcoming shows{_rp_change(len(_rp_rows), "shows")}</p>
    <p><strong>{len(W_CITY):,}</strong>cities{_rp_change(len(W_CITY), "cities")}</p>
    <p><strong>{len(W_COUNTRY):,}</strong>countries{_rp_change(len(W_COUNTRY), "countries")}</p>
    <p><strong>{len(_rp_next90):,}</strong>in the next 90 days</p>
  </div>
</div></section>
<section><div class="wrap"><div class="rp-cols">
  <div><h2>Busiest cities</h2>{_rp_cities}</div>
  <div><h2>Busiest countries</h2>{_rp_countries}</div>
  <div><h2>Busiest clubs and venues</h2>{_rp_venues}</div>
  <div><h2>Bands with the most dates</h2>{_rp_bands}</div>
  <div><h2>Shows by month</h2>{_rp_months}</div>
  <div><h2>Can you bring the kids?</h2>{_rp_age_line or "<p>Age limits are being added show by show.</p>"}</div>
</div>
  <p class="muted small">How we count: each show is confirmed by the band itself, or by two independent sources, before it goes on our list. Same night, same city, same club counts once. This is our list, not every metal show in the world, and it grows every night. Quote it freely with a link to heavymusix.com/metal-shows-report.html.</p>
  {go_tiles([("metal-shows.html", "Find shows near you", "&#127758;&#xFE0E;"), ("metal-festivals.html", "Festivals and cruises", "&#9733;&#xFE0E;")])}
</div></section>"""
page("metal-shows-report.html", f"Metal shows report {TODAY.strftime('%B %Y')}: {len(_rp_rows):,} upcoming shows in {len(W_CITY)} cities | HeavyMusix",
     cut(f"Where metal is playing: the busiest cities, countries, venues and touring bands from {len(_rp_rows)} upcoming shows on the HeavyMusix list, updated daily.", 158),
     _rp_body, nav="metal-shows.html", ld=crumbs(("Metal shows worldwide", "metal-shows.html"), ("Metal shows report", "metal-shows-report.html")))
pages.append(("metal-shows-report.html", TODAY.isoformat()))
