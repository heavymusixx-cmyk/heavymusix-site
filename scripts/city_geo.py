"""
Map positions for the cities on our show list, so the city calendar can count shows nearby (Dec 29, 2026).
Adds only cities missing from show/city_geo.json ({city key: [lat, lon]}). Uses the open GeoNames list.
Needs: pip install geonamescache.  Usage: python scripts/city_geo.py
"""
import json, os, re, unicodedata

import geonamescache

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
key = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
gc = geonamescache.GeonamesCache(min_city_population=1000)
by = {}
for c in gc.get_cities().values():
    for n in {key(x) for x in [c["name"], *c.get("alternatenames", [])]}:
        by.setdefault(n, []).append(c)
code = {key(v["name"]): k for k, v in gc.get_countries().items()}
code.update({"czechrepublic": "CZ", "netherlands": "NL", "thenetherlands": "NL", "unitedkingdom": "GB", "northernireland": "GB", "turkey": "TR", "usa": "US"})
try:
    geo = json.load(open("show/city_geo.json"))
except FileNotFoundError:
    geo = {}
miss = []
for k, c in json.load(open("show/calendar.json", encoding="utf-8"))["cities"].items():
    if k in geo:
        continue
    name, _, st = c[0].partition(", ")
    hit = [x for x in by.get(key(name), []) if x["countrycode"] == code.get(key(c[1])) and (not st or x["admin1code"] == st)]
    if hit:
        b = max(hit, key=lambda x: x["population"])
        geo[k] = [round(b["latitude"], 3), round(b["longitude"], 3)]
    else:
        miss.append(c[0] + ", " + c[1])
json.dump(dict(sorted(geo.items())), open("show/city_geo.json", "w"), separators=(",", ":"))
print(len(geo), "cities placed; not found:", miss)
