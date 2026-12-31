"""Posts the day's HeavyMusix video to YouTube Shorts on the @HeavyMusix channel (owner, Dec 19, 2026: "YouTube Shorts").
Runs after scripts/autopost.py in the Auto-post workflow. Morning and evening slots: two Shorts a day (owner, Dec 20, 2026:
"Should we do more?"; Shorts are our best reach). The playlist reshuffle's daily budget was trimmed (180 -> 130 changes)
so both uploads fit inside YouTube's daily allowance, which the playlist robots share. Afternoon: a third Short only when
it is a famous band's moment (Dec 26, 2026, social_plan._famous_extra); questions and tips stay off YouTube. Uses the same video autopost.py made
(social/cards/<date>-<slot>.mp4) and its music credit, and remembers the upload in social/posted.json.
Sign-in: the YT_TOKEN secret (the HeavyMusix Google account, "youtube" permission, which includes uploads).
Note: YouTube keeps uploads from unaudited API projects private. If YouTube locks the Short as private, that is
recorded as "youtube_note" so the daily social review can tell Heavy (the fix is YouTube's free API audit form)."""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

AZ = datetime.timezone(datetime.timedelta(hours=-7))
now = datetime.datetime.now(AZ)
slot = sys.argv[1] if len(sys.argv) > 1 else __import__("social_plan").slot_now(now)
key = f"{now.date().isoformat()}-{slot}"
if slot not in ("morning", "afternoon", "matinee", "evening", "special"):   # "special": an extra post the owner asks for by hand
    print("No Short for this slot."); sys.exit(0)
raw = os.environ.get("YT_TOKEN", "").strip()
if not raw:
    print("No YT_TOKEN; skipping Shorts."); sys.exit(0)
if slot == "evening" and now.weekday() == 6:
    # Dec 24, 2026 (first goal: 100 listening hours a week): Sunday evening uploads the weekly long "This week in metal"
    # video instead of a Short. Its description links are clickable (Shorts' aren't), and it uses the same daily upload
    # allowance as the Short it replaces. The evening post still goes out everywhere else.
    import subprocess
    sys.exit(subprocess.call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "yt_weekly.py")]))
posted = json.load(open("social/posted.json", encoding="utf-8")) if os.path.exists("social/posted.json") else {}
entry = posted.get(key, {})
video = f"social/cards/{key}.mp4"
if "youtube" in entry or "youtube_error" in entry:
    print("Short already handled for", key); sys.exit(0)
if not os.path.exists(video) or not entry:
    print("No video or no post for", key, "yet; skipping."); sys.exit(0)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_check   # Dec 30, 2026 (Heavy: a requirement before posting on any platform): checked again right before upload
_vbad = video_check.problems(video)
if _vbad:
    print("Short NOT uploaded, the video failed its check:", "; ".join(_vbad)); sys.exit(0)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import social_plan
item = social_plan.plan(now.date(), slot)
for q in (json.load(open("social/queue.json")) if os.path.exists("social/queue.json") else []):
    if q.get("date") == now.date().isoformat() and q.get("slot") == slot:
        item.pop("yt_title", None)   # Dec 28, 2026: a queued story replaces the planned ad, so never keep the ad's "N songs, free, press play" title
        item.update({k: v for k, v in q.items() if k in ("kicker", "big", "body", "hook", "text", "ask", "page", "more", "tags", "third_short", "yt_title") and v})
if slot in ("afternoon", "matinee") and not item.get("third_short"):   # hand-written afternoon posts opt in with "third_short": true
    print("This post is not about a famous band; no extra Short."); sys.exit(0)
credit = ""
if os.path.exists(video + ".json"):
    credit = json.load(open(video + ".json")).get("credit", "")



def short_title(item):
    """Band-first titles under about 60 characters (owner, Dec 20, 2026: "yes" to band-first Short titles): fans search
    band names, so news and history Shorts lead with the band or person from the checked text; promos keep
    "kicker: big"."""
    import re
    text = (item.get("text") or "").strip().split("\n")[0]
    year = ""
    m = re.match(r"(\d{4}):\s*(.+)", text)
    if m:
        year, text = m.group(1), m.group(2)
    news = item.get("kicker", "").lower() in ("metal news",) or year
    if news and text:
        t = re.match(r"(.+?[.!?])(\s|$)", text)
        t = (t.group(1) if t else text).rstrip(".")
        if year and len(t) + 7 <= 60:
            t += f" ({year})"
        return t if len(t) <= 60 else t[:59].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    t = f"{item['kicker']}: {item['big']}"
    return t if len(t) <= 60 else t[:59].rsplit(" ", 1)[0] + "…"


def next_show_line(item, today):
    """Shorts point to shows (Dec 27, 2026, site analysis: Shorts reach 1,400-2,200 people but send a handful to the site;
    shows give a reason to click, the radio doesn't). When the Short is about one band with an upcoming checked date,
    line two names its next show and links its band page (all its dates). Number to watch: youtube referrals in
    visitors.json; check Jan 17, 2027. Undo: return "" here."""
    import re
    try:
        bands = json.load(open("show/bands.json", encoding="utf-8"))
    except Exception:
        return ""
    slug = ""
    m = re.match(r"bands/([a-z0-9-]+)\.html", item.get("page", "") or "")
    if m and m.group(1) in bands:
        slug = m.group(1)
    else:
        low = " " + re.sub(r"[^a-z0-9]+", " ", (item.get("text", "") + " " + item.get("big", "") + " " + item.get("kicker", "")).lower()) + " "
        for k, b in sorted(bands.items(), key=lambda kv: -len(kv[1].get("name", ""))):
            nm = re.sub(r"[^a-z0-9]+", " ", b.get("name", "").lower()).strip()
            if len(nm) > 3 and f" {nm} " in low:
                slug = k; break
    if not slug:
        return ""
    t = sorted([d for d in bands[slug].get("tour", []) if d.get("d", "") >= today.isoformat() and d.get("city")], key=lambda d: d["d"])
    if not t:
        return ""
    d = datetime.date.fromisoformat(t[0]["d"])
    link = f"https://heavymusix.com/bands/{slug}.html?utm_source=youtube&utm_medium=short&utm_campaign=nextshow"
    more = f" (+{len(t) - 1} more dates)" if len(t) > 1 else ""
    return f"🎟️ Is {bands[slug]['name']} coming to your city? Next: {d.strftime('%b')} {d.day}, {t[0]['city']}{more}. All dates: {link}"



title = item["yt_title"][:60] if item.get("yt_title") else short_title(item)
RADIO = "https://www.youtube.com/playlist?list=PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M"
# Dec 21, 2026: Shorts are ~98% of all our views but sent 2 visitors a day, and the first line sent viewers to the
# YouTube playlist instead of our site (where listeners, sign-ups and shows are counted). First line = the site now.
SITE = "https://heavymusix.com/?utm_source=youtube&utm_medium=short&utm_campaign=autopost"
# Dec 27, 2026 (back office): listeners live on YouTube (24/7 playlist ~71 views a day, site 0 listening hours a week),
# so the first line is now the one-tap Play on the playlist; the site (shows, news, email) is line two. Check Jan 10.
SHOWLINE = next_show_line(item, now.date())
desc = (f"▶️ Press play: free 24/7 metal playlist: {RADIO}\n👉 New here? Tap our name in the bottom left corner: a true metal story every day\n" + (SHOWLINE + "\n" if SHOWLINE else "") + f"🤘 Shows near you, news and the free Tuesday email: {SITE}\n#Shorts #metal\n\n{item['hook']}\n\n{item['text']}\n\n{item['ask']}\n\n{item['more']}\n👉 {social_plan.link(item, 'youtube')}\n\n"
        f"{social_plan.PITCH}\n📬 Metal shows near you, every Tuesday, free: heavymusix.com/join\n\n{credit}\n\n{item['tags']}").strip()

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
