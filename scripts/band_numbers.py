"""
How often people play the bands we cover (public chart numbers, read weekly on GitHub's computers).

Reads kworb.net's public tables (Spotify streams and monthly listeners per artist) and saves the rows for
bands we already have pages or songs for. Writes social/band_numbers.json only; touches no playlist or page.
A band that is not in those tables is left out: that means "too small for the table", never zero.
If a page can't be read, the last good numbers stay and "problems" says so.

Usage: python scripts/band_numbers.py
"""
import datetime as dt, html, json, os, re, unicodedata, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "social", "band_numbers.json")
UA = {"User-Agent": "Mozilla/5.0 (HeavyMusix band numbers; +https://heavymusix.com)"}


def key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", re.sub(r"^the ", "", s))


def load(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)


def our_bands():
    names = {b["name"] for b in load("show/bands.json").values()}
    names |= {s["n"] for s in load("show/rock_playlist.json")["songs"]}
    return {key(n): n for n in names if key(n)}


def rows(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        page = r.read().decode("utf-8", "replace")
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(cells) >= 3:
            out.append(cells)
    if len(out) < 500:
        raise ValueError(f"only {len(out)} rows, the page may have changed")
    return out


def num(s):
    return float(s.replace(",", "").replace("+", "") or 0)


def main():
    try:
        old = load("social/band_numbers.json")
    except FileNotFoundError:
        old = {"bands": {}}
    ours, bands, problems = our_bands(), {}, []

    def add(name, field, value):
        b = bands.setdefault(ours[key(name)], {})
        b.setdefault(field, value)  # tables run biggest first, so a small namesake never replaces the band

    try:
        for c in rows("https://kworb.net/spotify/artists.html"):
            if key(c[0]) in ours:
                add(c[0], "streams_m", num(c[1]))
                add(c[0], "daily_m", num(c[2]))
    except Exception as e:
        problems.append(f"streams: {e}")
    for page in ("listeners.html", "listeners2.html", "listeners3.html", "listeners4.html"):
        try:
            for c in rows(f"https://kworb.net/spotify/{page}"):
                if key(c[1]) in ours:
                    add(c[1], "listeners", int(num(c[2])))
        except Exception as e:
            problems.append(f"{page}: {e}")
    if not bands:
        bands = old["bands"]
    out = {"_about": "Written weekly by scripts/band_numbers.py. Public Spotify chart numbers via kworb.net: streams_m = all-time "
                     "streams (millions), daily_m = streams a day (millions), listeners = monthly listeners. A band not here is "
                     "too small for the tables, not zero. One-word names can match a namesake: check before use.",
           "updated": dt.date.today().isoformat(), "problems": problems, "bands": dict(sorted(bands.items()))}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(len(bands), "bands of", len(ours), problems)


if __name__ == "__main__":
    main()
