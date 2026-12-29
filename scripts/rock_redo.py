"""Takes down one day's rock video everywhere a robot can, so it can be made again and reposted (Heavy, Dec 29, 2026: "Can you remove and repost").
Run by .github/workflows/rock-redo.yml, only after the new clip has been made and has passed scripts/video_check.py.
Prints what each platform answered. Instagram may refuse; then the owner deletes that one by hand."""
import datetime as dt, json, os, re, sys, urllib.parse, urllib.request
day = sys.argv[1]
P, S = "social/rock_posted.json", "social/rock_social.json"
yt_log, soc = json.load(open(P)), json.load(open(S))
e, s = yt_log.get(day, {}), soc.get(day + "-rock", {})
res = {}


def req(url, method="GET", data=None, headers=None):
    r = urllib.request.Request(url, data=data, method=method, headers={"User-Agent": "HeavyMusix", **(headers or {})})
    try:
        with urllib.request.urlopen(r, timeout=60) as f:
            return json.loads(f.read() or b"{}")
    except urllib.error.HTTPError as x:
        body = x.read()
        try: why = json.loads(body); why = (why.get("error") or {}).get("message") if isinstance(why.get("error"), dict) else why.get("message")
        except Exception: why = ""
        raise RuntimeError(f"HTTP {x.code} {why}") from None


def step(name, fn):
    try: res[name] = fn()
    except Exception as x: res[name] = "NOT removed: " + str(x)[:200]


def youtube():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    c = Credentials.from_authorized_user_info(json.loads(os.environ["YT_ROCK_TOKEN"]), ["https://www.googleapis.com/auth/youtube"])
    if not c.valid: c.refresh(Request())
    y = build("youtube", "v3", credentials=c, cache_discovery=False)
    vid = e["youtube"].rsplit("/", 1)[-1]
    y.videos().delete(id=vid).execute()
    return "removed " + vid


def meta(kind):
    t = os.environ["META_PAGE_TOKEN"].strip(); g = "https://graph.facebook.com/v21.0/"
    if kind == "facebook":
        pid = re.search(r"(\d{6,})", s["facebook"]).group(1)
    else:
        q = req(g + f"{os.environ['IG_USER_ID']}/media?fields=id,permalink&limit=25&access_token={urllib.parse.quote(t)}")
        pid = next(m["id"] for m in q["data"] if m.get("permalink", "").rstrip("/") == s["instagram"].rstrip("/"))
    req(g + pid + "?access_token=" + urllib.parse.quote(t), "DELETE")
    return "removed " + pid


def threads():
    t = os.environ["THREADS_TOKEN"].strip().strip('"'); g = "https://graph.threads.net/v1.0/"
    q = req(g + "me/threads?fields=id,permalink&limit=25&access_token=" + urllib.parse.quote(t))
    pid = next(m["id"] for m in q["data"] if m.get("permalink", "").rstrip("/") == s["threads"].rstrip("/"))
    req(g + pid + "?access_token=" + urllib.parse.quote(t), "DELETE")
    return "removed " + pid


def bluesky():
    api = "https://bsky.social/xrpc/"; h = {"Content-Type": "application/json"}
    a = req(api + "com.atproto.server.createSession", "POST", json.dumps({"identifier": os.environ["BLUESKY_HANDLE"].strip().lstrip("@"), "password": os.environ["BLUESKY_APP_PASSWORD"].strip()}).encode(), h)
    rk = s["bluesky"].rsplit("/", 1)[-1]
    req(api + "com.atproto.repo.deleteRecord", "POST", json.dumps({"repo": a["did"], "collection": "app.bsky.feed.post", "rkey": rk}).encode(), {**h, "Authorization": "Bearer " + a["accessJwt"]})
    return "removed " + rk


def discord():
    mid = re.search(r"(\d+)$", s["discord"]).group(1)
    req(os.environ["DISCORD_WEBHOOK_URL"].split("?")[0] + "/messages/" + mid, "DELETE")
    return "removed " + mid


if e.get("youtube"): step("youtube", youtube)
if s.get("facebook"): step("facebook", lambda: meta("facebook"))
if s.get("instagram"): step("instagram", lambda: meta("instagram"))
if s.get("threads"): step("threads", threads)
if s.get("bluesky"): step("bluesky", bluesky)
if s.get("discord"): step("discord", discord)
print(json.dumps(res, indent=1))
# Only what really came down is cleared, so the repost never leaves two copies. Instagram that refuses is reposted anyway (the owner deletes the old one).
old = json.load(open("social/rock_redone.json")) if os.path.exists("social/rock_redone.json") else {}
old[f"{day} {dt.datetime.now(dt.timezone.utc):%H:%M}Z"] = {"why": "layout ran under the apps' buttons", "result": res, "old": {**e, **s}}
json.dump(old, open("social/rock_redone.json", "w"), indent=1, ensure_ascii=False)
for k in ("facebook", "threads", "bluesky", "discord", "instagram"):
    if k in s and (k == "instagram" or str(res.get(k)).startswith("removed")): s.pop(k)
s.pop("facebook_link_comment", None)
soc[day + "-rock"] = s
if str(res.get("youtube")).startswith("removed"): yt_log.pop(day, None)
json.dump(yt_log, open(P, "w"), indent=1, ensure_ascii=False); json.dump(soc, open(S, "w"), indent=1, ensure_ascii=False)
