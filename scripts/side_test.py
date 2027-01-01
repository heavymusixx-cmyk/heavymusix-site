"""Total review of both sides, metal and rock (Heavy, Dec 28, 2026: "make sure everything runs, links work ... flawless for Rock
and Metal"). Part 1, always: every link, picture, script and data file on every page points to something real, rock pages never
load metal's player or data, and metal pages never load rock's. Part 2, with --browser: opens the main pages of both sides on a
computer and a phone, presses the menu, search, mixes and shows, and reports script errors, sideways overflow or missing files.
Usage: python scripts/side_test.py [--browser http://localhost:8123]   Exit code 1 when something is wrong."""
import glob, json, os, re, sys, html as H
from urllib.parse import unquote, urljoin, urlparse
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bad = {}
def note(k, v): bad.setdefault(k, []).append(v)
files = [f for f in glob.glob("**/*.html", recursive=True) if not f.startswith(("social/", "scripts/", "azmusix/", "preview/"))]
def exists(p):
    p = unquote(p).lstrip("/")
    return p == "" or os.path.isfile(p) or os.path.isfile(os.path.join(p, "index.html")) or os.path.isfile(p + ".html")
ids = {}
def idset(p):
    p = unquote(p).lstrip("/") or "index.html"
    if os.path.isdir(p): p = os.path.join(p, "index.html")
    if p not in ids:
        ids[p] = set(re.findall(r'\bid="([^"]+)"', open(p, encoding="utf-8").read())) if os.path.isfile(p) else set()
    return ids[p]
for f in files:
    t = open(f, encoding="utf-8").read()
    rock = f.startswith("rock/")
    b = re.search(r'<base href="([^"]+)"', t)
    base = "https://x" + (b.group(1) if b else "/" + f)
    body = re.sub(r"(<script\b[^>]*>).*?</script>", r"\1</script>", t, flags=re.S)
    for a, u in re.findall(r'\b(href|src|poster)="([^"]*)"', body):
        u = H.unescape(u)
        if not u or u.startswith(("mailto:", "tel:", "data:", "javascript:", "//")): continue
        x = urlparse(urljoin(base, u))
        if x.scheme not in ("http", "https") or x.netloc not in ("x", "heavymusix.com"): continue
        if not exists(x.path): note("dead link or missing file", f"{f} -> {u}")
        elif a == "href" and x.fragment and x.path.endswith((".html", "/")) and x.fragment not in idset(x.path) and not re.match(r"(az-|city-|my-)", x.fragment):
            note("link to a spot that isn't on the page", f"{f} -> {u}")
    if rock and re.search(r'src="/?radio\.js|src="/?hmx\.js|src="/?news(-latest)?\.js|src="/?shows\.js', t): note("rock page loading metal's files", f)
    if not rock and "/rock/radio.js" in t: note("metal page loading rock's player", f)
    if 'class="wip"' in t and 'class="sideswitch"' not in t: note("page without the Metal | Rock switch", f)
    if rock and f != "rock/player.html":
        if 'data-side="rock"' not in t: note("rock page without the rock look", f)
        m = re.search(r"<header class=\"site\">.*?</header>", t, re.S)
        if m and re.search(r'href="(?!/)[^"]*metal', m.group(0)): note("rock menu pointing to metal", f)
for pat, want in (("news/2*.html", "NewsArticle"), ("bands/*.html", "MusicGroup"), ("rock/bands/*.html", "MusicGroup"), ("rock/news/2*.html", "NewsArticle"), ("metal-shows/*.html", "MusicEvent"), ("rock/shows/*.html", "MusicEvent")):
    for f in glob.glob(pat):   # labels Google and Bing read (Dec 28, 2026: rock news and bands had none)
        t = open(f, encoding="utf-8").read()
        if 'http-equiv="refresh"' in t: continue   # forwarding page for a story whose headline changed
        if want not in t and not (f.startswith("rock/news/") and os.path.isfile(f[5:])) and not re.search(r'name="robots" content="noindex', t) and "bands/" + os.path.basename(f) not in ("bands/index.html",):
            note(f"page without its search label ({want})", f)
cat = json.load(open("rock/show/catalog.json")); rb = json.load(open("rock/show/bands.json"))
metal = {s["v"] for s in json.load(open("show/catalog.json"))}
# Posts auditor, Jan 1, 2027: a song Heavy names for the rock playlist ("heavy_ok": true in social/rock_playlist_draft.json;
# first one Judas Priest "Breaking the Law", Jan 1, 2027) is allowed on both; it was flagged every night as a problem.
try:
    _dr = json.load(open("social/rock_playlist_draft.json"))
    _ok = {str(x.get("videoId") or x.get("v")) for _l in _dr.values() if isinstance(_l, list) for x in _l if isinstance(x, dict) and x.get("heavy_ok")}
except Exception:
    _ok = set()
both = [s["n"] + " - " + s["t"] for s in cat if s["v"] in metal and s["v"] not in _ok]
if both: note("song on both radios", ", ".join(both[:5]))
for s in cat:
    if s["b"] not in rb: note("rock song without a band", s["n"])
for k in rb:
    if not os.path.isfile(f"rock/bands/{k}.html"): note("rock band without a page", k)
R = open("rock/radio.js", encoding="utf-8").read()
for w in ("PLcJENP7Pnf5xXQk", "24/7 metal", "HeavyMusix Radio", "'hmxOrder'", "'hmxRadioPos'"):
    if w in R: note("metal setting left in the rock player", w)
if "--browser" in sys.argv:
    from playwright.sync_api import sync_playwright
    url = sys.argv[sys.argv.index("--browser") + 1].rstrip("/")
    exe = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium") if os.path.exists(p)), None)
    PAGES = ["/", "/news.html", "/metal-shows.html", "/metal-festivals.html", "/bands.html", "/submit.html", "/about.html", "/search.html?q=slayer", "/series.html", "/fair-deal.html",
             "/rock/", "/rock/news.html", "/rock/shows.html", "/rock/festivals.html", "/rock/bands.html", "/rock/submit.html", "/rock/about.html", "/rock/search.html?q=love", "/rock/series.html",
             "/rock/fair-deal.html", "/rock/ideas.html", "/rock/privacy.html", "/rock/player.html", "/rock/" + sorted(glob.glob("rock/news/*.html"))[-1][5:], "/rock/bands/skid-row.html" if os.path.exists("rock/bands/skid-row.html") else "/rock/bands.html",
             "/rock/" + sorted(glob.glob("rock/shows/*.html"))[0][5:]]
    EMAIL_PAGES = ["/", "/newsletter.html", "/metal-shows.html", "/" + sorted(glob.glob("news/2*.html"))[-1], "/rock/", "/rock/newsletter.html", "/rock/shows.html", "/rock/" + sorted(glob.glob("rock/news/*.html"))[-1][5:], "/rock/bands/skid-row.html"]
    PAGES += [u for u in EMAIL_PAGES if u not in PAGES]
    FORM = {s: re.search(r"var SIGNUP = '([^']+)'", open(f, encoding="utf-8").read()).group(1) for s, f in (("metal", "radio.js"), ("rock", "rock/radio.js"))}
    if FORM["metal"] == FORM["rock"]: note("rock sign-ups go to the metal list", "rock/radio.js")
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        for dev, kw in (("computer", {"viewport": {"width": 1400, "height": 800}}), ("phone", {"viewport": {"width": 390, "height": 800}, "is_mobile": True, "has_touch": True})):
            cx = br.new_context(reduced_motion="no-preference", **kw)
            for u in PAGES:
                pg = cx.new_page(); er = []
                pg.on("pageerror", lambda e: er.append("script error: " + str(e)[:160]))
                pg.on("response", lambda r: er.append(f"missing {r.status}: {r.url[len(url):]}") if r.url.startswith(url) and r.status >= 400 else None)
                pg.goto(url + u, wait_until="load"); pg.wait_for_timeout(1200)
                w = pg.evaluate("[document.documentElement.scrollWidth, innerWidth]")
                if w[0] > w[1] + 1: er.append(f"wider than the screen ({w[0]} vs {w[1]})")
                if "player.html" not in u:
                    pg.evaluate("document.querySelector('#hmd') && document.querySelector('#hmd').click()")
                    sc = pg.evaluate("(document.querySelector('#hmx-now .tick-text')||{}).innerText||''")
                    if "NOW PLAYING" not in sc.upper(): er.append("song scroll is empty")
                    pg.click(".navtoggle"); pg.wait_for_timeout(200)
                    if not pg.is_visible("nav.main .navfind input"): er.append("menu did not open")
                    pg.fill("nav.main .navfind input", "led zep" if "/rock" in u else "slayer"); pg.wait_for_timeout(500)
                    if not pg.query_selector("nav.main .navsugg a[href^='bands/']"): er.append("search shows no band")
                    pg.keyboard.press("Escape")
                    pg.click(".followbtn"); pg.wait_for_timeout(200)
                    if not pg.is_visible("#hmx-follow"): er.append("Join free did not open")
                # Email box (Dec 28, 2026): on the page, sends to its own side's list, says so. The answer is faked here: nobody is ever signed up.
                if u in EMAIL_PAGES:
                    sent = []
                    pg.route(re.compile("sibforms"), lambda r: (sent.append(r.request.url), r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*"}, body='{"success":true}')))
                    pg.keyboard.press("Escape"); pg.reload(); pg.wait_for_timeout(900)
                    pg.evaluate("document.querySelector('#hmd') && document.querySelector('#hmd').click()")
                    f = pg.locator("main form.joinform, .fanmail form.joinform").first
                    if not f.count(): er.append("no email box on the page")
                    else:
                        f.locator("input[type=email]").fill("test@example.com"); f.locator(".joinbtn").click(); pg.wait_for_timeout(600)
                        if not pg.get_by_text("Almost in!").count(): er.append("email box did not answer")
                        if not sent or FORM["rock" if u.startswith("/rock") else "metal"] not in sent[0]: er.append("email box sent to the wrong list")
                    pg.goto(url + u.split("?")[0] + "?subscribed=1"); pg.wait_for_timeout(600)
                    if not pg.locator(".joinwelcome").count(): er.append("no welcome after confirming the email")
                if u in ("/rock/shows.html", "/metal-shows.html"):
                    pg.reload(); pg.wait_for_timeout(800)
                    n = pg.evaluate("""()=>{const d=document.querySelector('.wcountry');d.open=true;d.querySelectorAll('.wcity').forEach(x=>x.open=true);const r=d.querySelector('.srow');
                        const v=r.querySelector('details.vdet');if(v)v.open=true;return [!!v,!!(v&&/google.com\\/maps/.test(v.innerHTML)),!!r.querySelector('[aria-label*="show" i],[data-show],button')]}""")
                    if not n[0] or not n[1]: er.append(f"club info or directions missing {n}")
                if u == "/rock/":
                    if pg.locator(".rockmix button").count() < 5: er.append("mixes missing")
                for e in dict.fromkeys(er): note(f"{dev} {u}", e)
                pg.close()
            cx.close()
        br.close()
for k, v in bad.items():
    print(f"- {k}: {len(v)}"); [print("    ", x) for x in v[:8]]
print("Side test:", "PROBLEMS" if bad else f"all good ({len(files)} pages).")
sys.exit(1 if bad else 0)
