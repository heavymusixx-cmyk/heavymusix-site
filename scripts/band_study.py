"""
Tour and airplay study numbers (Dec 29, 2026): for each band page's upcoming dates, how many shows, straight-line miles,
days off, countries, Arizona nights, and open nights near Phoenix; plus SiriusXM plays per band. Prints one JSON object.
Used by the weekly private band study; writes nothing in the repo. Block-list names are left out.
Needs: pip install geonamescache.  Usage: python scripts/band_study.py > /tmp/study.json
"""
import collections as C, datetime as dt, json, math, os, re, sys

import geonamescache

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, "scripts")
from band_numbers import key

T = dt.date.today().isoformat()
BL = {key(z) for z in re.findall(r"'([^']+)'", str(json.load(open("rotator/not_here.json"))))}
b = {k: v for k, v in json.load(open("show/bands.json")).items() if key(v["name"]) not in BL}
gc=geonamescache.GeonamesCache(min_city_population=1000)
cities=C.defaultdict(list)
for c in gc.get_cities().values():
    for n in [c['name']]+c.get('alternatenames',[]): cities[key(n)].append(c)
ST={k for k in gc.get_us_states()}
CC={key(v['name']):k for k,v in gc.get_countries().items()};CC.update(uk='GB',england='GB',scotland='GB',usa='US',czechrepublic='CZ',netherlands='NL',thenetherlands='NL',wales='GB',northernireland='GB')
CA={'ON':'08','QC':'10','BC':'02','AB':'01','MB':'03','SK':'11','NS':'07','NB':'04','NL':'05'}
def geo(s):
    p=[x.strip() for x in s.split(',')];c=cities.get(key(p[0]),[])
    if len(p)>1:
        q=p[-1]
        if q in ST:c=[x for x in c if x['countrycode']=='US' and x['admin1code']==q]
        elif q in CA:c=[x for x in c if x['countrycode']=='CA' and x['admin1code']==CA[q]]
        elif key(q) in CC:c=[x for x in c if x['countrycode']==CC[key(q)]]
    c=sorted(c,key=lambda x:-x['population']);return (c[0]['latitude'],c[0]['longitude'],c[0]['countrycode'],c[0]['admin1code'],c[0]['name']) if c else None
def mi(a,b):
    p=math.pi/180;h=math.sin((b[0]-a[0])*p/2)**2+math.cos(a[0]*p)*math.cos(b[0]*p)*math.sin((b[1]-a[1])*p/2)**2
    return 7918*math.asin(math.sqrt(h))
tours=[];miss=C.Counter();gaps=[]
PHX=(33.45,-112.07)
for k,v in b.items():
    d=sorted({(t['d'],t['city'],t.get('venue','')) for t in v.get('tour') or [] if t['d']>=T})
    if not d: continue
    g=[(x,geo(x[1])) for x in d]
    for x,y in g:
        if not y:miss[x[1]]+=1
    ok=[(x,y) for x,y in g if y];m=0;off=0;az=sum(y[2]=='US' and y[3]=='AZ' for x,y in ok)
    for (x,y),(x2,y2) in zip(ok,ok[1:]):
        m+=mi(y,y2);gd=(dt.date.fromisoformat(x2[0])-dt.date.fromisoformat(x[0])).days
        if 1<gd<=5: off+=gd-1
        # open nights near Phoenix
        if y[2]==y2[2]=='US' and 2<=gd<=5 and 'AZ' not in(y[3],y2[3]):
            a,bb=mi(y,PHX),mi(PHX,y2);base=mi(y,y2)
            if a<650 and bb<1100 and a+bb-base<350: gaps.append((x[0],x2[0],gd-1,v['name'],x[1],x2[1],round(a+bb-base)))
    tours.append(dict(k=k,name=v['name'],n=len(d),first=d[0][0],last=d[-1][0],ctry=len({y[2] for _,y in ok}),miles=round(m),off=off,az=az,us=sum(y[2]=='US' for _,y in ok),perhop=round(m/max(1,len(ok)-1)),dates=d,geo=ok))
tours.sort(key=lambda t: -t["n"])
cities_n, seen, az = C.Counter(), set(), {}
for t in tours:
    for x, y in t["geo"]:
        s = (x[0], y[4], re.sub("^the ", "", x[2].lower())[:10])
        if s not in seen:
            seen.add(s); cities_n[y[4] + ", " + (y[3] if y[2] == "US" else y[2])] += 1
        if y[2] == "US" and y[3] == "AZ":
            az.setdefault(x[0] + " " + x[1], []).append(t["name"])
f = json.load(open("rotator/scout_feed.json")); xm = C.defaultdict(C.Counter)
for st, songs in [("liquidmetal", f["liquid_metal"].get("songs", []))] + [(s, v.get("songs", [])) for s, v in f["rock_xm"].items() if isinstance(v, dict)]:
    for s in songs:
        n = re.split(r",| vs ", s["band"])[0]
        if key(n) not in BL:
            xm[st][n] += s["plays"] or 0
keep = ("name", "n", "first", "last", "ctry", "us", "az", "miles", "off")
big = [t for t in tours if t["n"] >= 15]
print(json.dumps({"made": T, "bands_touring": len(tours), "dates": sum(t["n"] for t in tours), "cities": cities_n.most_common(20),
                  "avg_days_off_15plus": round(sum(t["off"] for t in big) / max(1, len(big)), 1),
                  "avg_miles_between_15plus": round(sum(t["miles"] for t in big) / max(1, sum(t["n"] - 1 for t in big))),
                  "tours": [{k: t[k] for k in keep} for t in tours],
                  "big_us_runs_no_arizona": [(t["name"], t["us"]) for t in tours if t["us"] >= 12 and not t["az"]],
                  "arizona_nights": dict(sorted(az.items())),
                  "open_nights_near_phoenix": [dict(zip(("after", "before", "nights", "band", "from", "to", "extra_miles"), g)) for g in sorted(gaps)],
                  "siriusxm": {k: v.most_common(50) for k, v in xm.items()}, "places_not_found": sum(miss.values())},
                 ensure_ascii=False, indent=1))
