"""Daily Facebook Page numbers for HeavyMusix: followers, plus yesterday's reach and engagement when Meta has them.
Read only (never posts). Saves to facebook.json on the "reports" branch, keeping 120 days. Needs META_PAGE_TOKEN."""
import datetime, json, os, urllib.error, urllib.parse, urllib.request

OUT = os.environ.get("OUT", "facebook.json")
TOK = os.environ.get("META_PAGE_TOKEN", "").strip()
AZ = datetime.timezone(datetime.timedelta(hours=-7))
day = (datetime.datetime.now(AZ).date() - datetime.timedelta(days=1)).isoformat()


def get(path, **q):
    q["access_token"] = TOK
    url = "https://graph.facebook.com/v21.0/" + path + "?" + urllib.parse.urlencode(q)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read())
        except ValueError:
            return {"error": {"message": f"HTTP {e.code}"}}


if not TOK:
    print("No META_PAGE_TOKEN yet; skipping."); raise SystemExit(0)
row = {"day": day}
me = get("me", fields="name,followers_count,fan_count")
if "error" in me:
    row["error"] = me["error"].get("message", "")[:200]
else:
    row["followers"] = me.get("followers_count")
    row["likes"] = me.get("fan_count")
# Meta renames insight metrics now and then: ask one at a time so one missing name can't hide the others.
for m in ["page_impressions_unique", "page_post_engagements", "page_views_total", "page_daily_follows_unique"]:
    r = get("me/insights", metric=m, period="day")
    vals = (r.get("data") or [{}])[0].get("values", []) if "error" not in r else []
    v = next((x.get("value") for x in vals if str(x.get("end_time", "")).startswith(
        (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat())), None)
    if v is None and vals:
        v = vals[-1].get("value")
    if v is not None:
        row[m] = v
try:
    hist = json.load(open(OUT))
except (FileNotFoundError, ValueError):
    hist = []
hist = [h for h in hist if h.get("day") != day] + [row]
json.dump(hist[-120:], open(OUT, "w"), indent=1)
print(json.dumps(row))
if os.getenv("GITHUB_STEP_SUMMARY"):
    open(os.environ["GITHUB_STEP_SUMMARY"], "a").write("Facebook " + json.dumps(row) + "\n")
