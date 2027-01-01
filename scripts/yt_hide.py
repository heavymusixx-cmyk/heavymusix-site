"""Hides (or shows again) our own YouTube videos without deleting anything: the views, likes and comments stay, and it can be undone.
Heavy, Jan 1, 2027: "Clean up our bad video postings". By hand only: .github/workflows/yt-hide.yml.
    python3 scripts/yt_hide.py private ID,ID,...     (or: public)
Log with the undo: social/hidden_videos.json"""
import datetime, json, os, re, sys

LOG = "social/hidden_videos.json"
want, ids = sys.argv[1], [i for i in re.split(r"[,\s]+", sys.argv[2]) if i]
if want not in ("private", "public") or not ids or not all(re.fullmatch(r"[\w-]{11}", i) for i in ids):
    raise SystemExit("usage: yt_hide.py private|public ID,ID")
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
c = Credentials.from_authorized_user_info(json.loads(os.environ["YT_TOKEN"]), ["https://www.googleapis.com/auth/youtube"])
if not c.valid:
    c.refresh(Request())
y = build("youtube", "v3", credentials=c, cache_discovery=False)
mine = y.channels().list(part="id", mine=True).execute()["items"][0]["id"]
log = json.load(open(LOG)) if os.path.exists(LOG) else {}
got = {v["id"]: v for v in y.videos().list(part="snippet,status,statistics", id=",".join(ids)).execute().get("items", [])}
bad = 0
for i in ids:
    v = got.get(i)
    if not v or v["snippet"]["channelId"] != mine:
        print("skipped, not our video:", i); bad += 1; continue
    st = {k: v["status"][k] for k in ("license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids") if k in v["status"]}
    r = y.videos().update(part="status", body={"id": i, "status": {**st, "privacyStatus": want}}).execute()
    now = r["status"]["privacyStatus"]
    print(now, i, v["snippet"]["title"], v["statistics"].get("viewCount"), "views"); bad += now != want
    log[i] = {"title": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0)), "now": now,
              "date": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-7))).strftime("%Y-%m-%d %H:%M Arizona"),
              "undo": f"run the 'Hide or show YouTube videos' workflow with public and {i}"}
json.dump(log, open(LOG, "w"), indent=1, ensure_ascii=False)
sys.exit(1 if bad else 0)
