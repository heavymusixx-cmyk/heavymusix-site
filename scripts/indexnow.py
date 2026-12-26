"""Tell Bing and other IndexNow search engines about new and changed pages right away.

Run by the Build pages robot after it publishes. Reads the pages changed in the last commit.
The key file (8041d8c2080c95d0ab29c5b0fcde3bff.txt at the site root) proves we own heavymusix.com. Standard library only.
"""
import json, subprocess, sys, urllib.request

KEY = "8041d8c2080c95d0ab29c5b0fcde3bff"
SITE = "https://heavymusix.com/"

# Every kind of page counts, city show pages too (they were left out until Dec 26, 2026). show/lastmod.json has the true change dates.
import datetime
changed = set(subprocess.run(["git", "diff", "--name-only", "HEAD~1", "HEAD"], capture_output=True, text=True).stdout.split())
added = subprocess.run(["git", "diff", "--name-only", "--diff-filter=A", "HEAD~1", "HEAD"], capture_output=True, text=True).stdout.split()
today = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=7)).date().isoformat()
if "show/lastmod.json" in added or "--all" in sys.argv:   # first time: send every page once
    import re
    urls = re.findall(r"<loc>([^<]+)</loc>", open("sitemap.xml", encoding="utf-8").read())
else:
    mods = json.load(open("show/lastmod.json", encoding="utf-8"))
    urls = [SITE + p for p, (_, d) in mods.items() if d == today and p in changed]
    urls += [SITE + p for p in changed if p.startswith("news/") and p.endswith(".html") and p in added]
urls.insert(0, SITE)
urls = list(dict.fromkeys(urls))[:5000]
body = json.dumps({"host": "heavymusix.com", "key": KEY, "keyLocation": SITE + KEY + ".txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow: sent {len(urls)} pages, answer {r.status}")
except Exception as e:
    print(f"IndexNow: not sent ({e})")   # never fail the build over this
    sys.exit(0)
