"""Posts the day's HeavyMusix video to YouTube Shorts on the @HeavyMusix channel (owner, Dec 19, 2026: "YouTube Shorts").
Runs after scripts/autopost.py in the Auto-post workflow. Evening slot only (one Short a day keeps well inside YouTube's
daily upload allowance, which the playlist robots share). Uses the same video autopost.py made
(social/cards/<date>-<slot>.mp4) and its music credit, and remembers the upload in social/posted.json.
Sign-in: the YT_TOKEN secret (the HeavyMusix Google account, "youtube" permission, which includes uploads).
Note: YouTube keeps uploads from unaudited API projects private. If YouTube locks the Short as private, that is
recorded as "youtube_note" so the daily social review can tell Heavy (the fix is YouTube's free API audit form)."""
import datetime, json, os, sys

AZ = datetime.timezone(datetime.timedelta(hours=-7))
now = datetime.datetime.now(AZ)
slot = sys.argv[1] if len(sys.argv) > 1 else ("morning" if now.hour < 13 else "evening")
key = f"{now.date().isoformat()}-{slot}"
if slot != "evening":
    print("Shorts go up with the evening post only."); sys.exit(0)
raw = os.environ.get("YT_TOKEN", "").strip()
if not raw:
    print("No YT_TOKEN; skipping Shorts."); sys.exit(0)
posted = json.load(open("social/posted.json", encoding="utf-8")) if os.path.exists("social/posted.json") else {}
entry = posted.get(key, {})
video = f"social/cards/{key}.mp4"
if "youtube" in entry or "youtube_error" in entry:
    print("Short already handled for", key); sys.exit(0)
if not os.path.exists(video) or not entry:
    print("No video or no post for", key, "yet; skipping."); sys.exit(0)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import social_plan
item = social_plan.plan(now.date(), slot)
for q in (json.load(open("social/queue.json")) if os.path.exists("social/queue.json") else []):
    if q.get("date") == now.date().isoformat() and q.get("slot") == slot:
        item.update({k: v for k, v in q.items() if k in ("kicker", "big", "body", "hook", "text", "ask", "page", "more", "tags") and v})
credit = ""
if os.path.exists(video + ".json"):
    credit = json.load(open(video + ".json")).get("credit", "")

title = f"{item['kicker']}: {item['big']}"
title = (title if len(title) <= 88 else title[:87].rsplit(" ", 1)[0] + "…") + " #Shorts"
desc = (f"{item['hook']}\n\n{item['text']}\n\n{item['ask']}\n\n{item['more']}\n👉 {social_plan.link(item, 'youtube')}\n\n"
        f"{social_plan.PITCH}\n\n{credit}\n\n{item['tags']}").strip()

try:
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds = Credentials.from_authorized_user_info(json.loads(raw), ["https://www.googleapis.com/auth/youtube"])
    if not creds.valid:
        creds.refresh(Request())
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    body = {"snippet": {"title": title, "description": desc[:4900], "categoryId": "10",
                        "tags": [t.lstrip("#") for t in item["tags"].split()][:10]},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False}}
    r = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(video, mimetype="video/mp4")).execute()
    entry["youtube"] = f"https://youtube.com/shorts/{r['id']}"
    if r.get("status", {}).get("privacyStatus") != "public":
        entry["youtube_note"] = f"YouTube set it to {r.get('status', {}).get('privacyStatus')} (API project not audited yet)"
    print("Short:", entry["youtube"], entry.get("youtube_note", ""))
except Exception as e:
    entry["youtube_error"] = str(e)[:300]
    print("Short not posted:", entry["youtube_error"])
posted[key] = entry
json.dump(posted, open("social/posted.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
