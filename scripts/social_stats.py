"""Daily numbers for every recent HeavyMusix post on Instagram, Facebook, Threads and YouTube (owner, Dec 19, 2026:
"Look at stats and adjust posts accordingly"). Read only, never posts. Writes social.json on the "reports" branch:
  {"updated": ..., "accounts": {...followers...}, "posts": [{platform, id, when, kind, text, link, views, likes, ...}]}
The daily social review (a Claude scheduled task) reads it to decide what to post, when, and how to open each video.
Needs META_PAGE_TOKEN + IG_USER_ID (Instagram and the Facebook Page; the key needs instagram_manage_insights, added Dec 19, 2026; it must be the Page key) and THREADS_TOKEN. Missing keys are skipped.
Meta renames metrics now and then, so every metric is asked for on its own and a missing one is simply left out."""
import datetime, json, os, urllib.error, urllib.parse, urllib.request

OUT = os.environ.get("OUT", "social.json")
META = os.environ.get("META_PAGE_TOKEN", "").strip()
IG = os.environ.get("IG_USER_ID", "").strip()
TH = os.environ.get("THREADS_TOKEN", "").strip().strip('"')
FB = "https://graph.facebook.com/v21.0/"
THR = "https://graph.threads.net/v1.0/"
errors = []


def get(base, path, tok, **q):
    q["access_token"] = tok
    try:
        with urllib.request.urlopen(base + path + "?" + urllib.parse.urlencode(q), timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read())
        except ValueError:
            return {"error": {"message": f"HTTP {e.code}"}}
    except Exception as e:
        return {"error": {"message": str(e)[:120]}}


def metric(base, obj, tok, name, **q):
    r = get(base, f"{obj}/insights", tok, metric=name, **q)
    if "error" in r:
        msg = f"{name}: " + r["error"].get("message", "")[:140]
        if msg not in errors and len(errors) < 12:
            errors.append(msg)   # e.g. a missing permission, so the review knows why a number is blank
        return None
    d = (r.get("data") or [{}])[0]
    if "values" in d:
        return (d["values"] or [{}])[-1].get("value")
    return d.get("total_value", {}).get("value")


accounts, posts = {}, []

# ---------- Instagram
if META and IG:
    me = get(FB, IG, META, fields="followers_count,media_count,username")
    if "error" in me:
        errors.append("instagram: " + me["error"].get("message", "")[:150])
    else:
        accounts["instagram"] = {"followers": me.get("followers_count"), "posts": me.get("media_count")}
        media = get(FB, f"{IG}/media", META, fields="id,timestamp,media_type,media_product_type,caption,permalink,like_count,comments_count", limit=30)
        for m in media.get("data", []):
            row = {"platform": "instagram", "id": m["id"], "when": m.get("timestamp"),
                   "kind": (m.get("media_product_type") or m.get("media_type") or "").lower(),
                   "text": (m.get("caption") or "")[:140], "link": m.get("permalink"),
                   "likes": m.get("like_count"), "comments": m.get("comments_count")}
            for name in ["views", "reach", "shares", "saved", "total_interactions", "follows",
                         "ig_reels_avg_watch_time", "ig_reels_video_view_total_time"]:
                v = metric(FB, m["id"], META, name)
                if v is not None:
                    row[name] = v
            co = get(FB, f"{m['id']}/collaborators", META, fields="username,invite_status")   # who we invited to share it, and who said yes
            if "error" in co:
                msg = "collaborators: " + co["error"].get("message", "")[:140]
                if msg not in errors and len(errors) < 12:
                    errors.append(msg)
            co = co.get("data")
            if co:
                row["collabs"] = {c.get("username", "?"): c.get("invite_status", "") for c in co}
            posts.append(row)

# ---------- Facebook Page
if META:
    page = get(FB, "me", META, fields="id,followers_count,fan_count")
    if "error" in page:
        errors.append("facebook: " + page["error"].get("message", "")[:150])
    else:
        accounts["facebook"] = {"followers": page.get("followers_count"), "likes": page.get("fan_count")}
        feed = get(FB, "me/posts", META, fields="id,created_time,message,permalink_url,shares,"
                   "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0)", limit=30)
        for p in feed.get("data", []):
            row = {"platform": "facebook", "id": p["id"], "when": p.get("created_time"), "kind": "post",
                   "text": (p.get("message") or "")[:140], "link": p.get("permalink_url"),
                   "likes": p.get("reactions", {}).get("summary", {}).get("total_count"),
                   "comments": p.get("comments", {}).get("summary", {}).get("total_count"),
                   "shares": (p.get("shares") or {}).get("count", 0)}
            for name in ["post_media_view", "post_clicks", "post_video_views"]:
                v = metric(FB, p["id"], META, name)
                if v is not None:
                    row[name] = v
            posts.append(row)

# ---------- Threads
if TH:
    me = get(THR, "me", TH, fields="id,username")
    if "error" in me:
        errors.append("threads: " + me["error"].get("message", "")[:150])
    else:
        r = get(THR, f"{me['id']}/threads_insights", TH, metric="followers_count")
        f = (r.get("data") or [{}])[0].get("total_value", {}).get("value") if "error" not in r else None
        accounts["threads"] = {"followers": f}
        ths = get(THR, "me/threads", TH, fields="id,timestamp,text,permalink,media_type", limit=30)
        for t in ths.get("data", []):
            row = {"platform": "threads", "id": t["id"], "when": t.get("timestamp"),
                   "kind": (t.get("media_type") or "").lower(), "text": (t.get("text") or "")[:140], "link": t.get("permalink")}
            for name in ["views", "likes", "replies", "reposts", "quotes", "shares"]:
                v = metric(THR, t["id"], TH, name)
                if v is not None:
                    row[name] = v
            posts.append(row)

# ---------- YouTube (owner, Dec 20, 2026: "How to increase you tube views?" -> numbers first). Read only.
# YT_TOKEN = the HeavyMusix Google sign-in (same secret the Shorts and playlist robots use). Views, likes and comments
# per recent upload; average view time and % watched come from YouTube Analytics when the project allows it.
YT = os.environ.get("YT_TOKEN", "").strip()
if YT:
    try:
        tk = json.loads(YT)
        body = urllib.parse.urlencode({"client_id": tk["client_id"], "client_secret": tk["client_secret"],
                                       "refresh_token": tk["refresh_token"], "grant_type": "refresh_token"}).encode()
        with urllib.request.urlopen(tk.get("token_uri", "https://oauth2.googleapis.com/token"), body, timeout=30) as r:
            at = json.loads(r.read())["access_token"]

        def yget(url, **q):
            req = urllib.request.Request(url + "?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + at})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                try:
                    return json.loads(e.read())
                except ValueError:
                    return {"error": {"message": f"HTTP {e.code}"}}

        API = "https://www.googleapis.com/youtube/v3/"
        ch = yget(API + "channels", part="statistics,contentDetails", mine="true")
        if "error" in ch:
            errors.append("youtube: " + str(ch["error"].get("message", ""))[:150])
        else:
            c = ch["items"][0]
            st = c.get("statistics", {})
            accounts["youtube"] = {"subscribers": int(st.get("subscriberCount", 0)), "views": int(st.get("viewCount", 0)),
                                   "videos": int(st.get("videoCount", 0))}
            up = c["contentDetails"]["relatedPlaylists"]["uploads"]
            pl = yget(API + "playlistItems", part="contentDetails", playlistId=up, maxResults=30)
            if "error" in pl:  # was silent: a used-up daily allowance left YouTube out of social.json with no error (Dec 27, 2026)
                errors.append("youtube uploads list: " + str(pl["error"].get("message", ""))[:140])
            items = pl.get("items", [])
            ids = [i["contentDetails"]["videoId"] for i in items]
            if ids:
                vids = yget(API + "videos", part="snippet,statistics,status", id=",".join(ids)).get("items", [])
                rows = {}
                for v in vids:
                    vs = v.get("statistics", {})
                    rows[v["id"]] = {"platform": "youtube", "id": v["id"], "when": v["snippet"].get("publishedAt"),
                                     "kind": "short", "text": v["snippet"].get("title", "")[:140],
                                     "link": f"https://youtube.com/shorts/{v['id']}",
                                     "privacy": v.get("status", {}).get("privacyStatus"),
                                     "views": int(vs.get("viewCount", 0)), "likes": int(vs.get("likeCount", 0)),
                                     "comments": int(vs.get("commentCount", 0))}
                today = datetime.date.today()
                an = yget("https://youtubeanalytics.googleapis.com/v2/reports", ids="channel==MINE",
                          startDate=(today - datetime.timedelta(days=90)).isoformat(), endDate=today.isoformat(),
                          metrics="views,averageViewDuration,averageViewPercentage,subscribersGained",
                          dimensions="video", filters="video==" + ",".join(ids))
                if "error" in an:
                    errors.append("youtube analytics (watch time): " + str(an["error"].get("message", ""))[:140])
                else:
                    for row in an.get("rows", []):
                        if row[0] in rows:
                            rows[row[0]].update({"avg_view_seconds": row[2], "avg_percent_watched": row[3],
                                                 "subscribers_gained": row[4]})
                posts.extend(rows.values())
    except Exception as e:
        errors.append("youtube: " + str(e)[:150])

# HeavyMusix Radio on YouTube (Dec 26, 2026): plays there never reach our site's listener count, so we were calling it "0 listeners"
# while the playlist showed 4,740 views. Read from the public pages, the way a fan sees them. Also: is the radio on the channel's home page?
def _page(url):
    import re
    r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
                                             "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(r, timeout=30) as x:
        return re, x.read().decode("utf-8", "replace")


RADIO_PL = "PLcJENP7Pnf5xXQk-R_SlBiDXeaSlSSJ6M"
yt_acc = accounts.setdefault("youtube", {})
try:
    re_, h = _page("https://www.youtube.com/playlist?list=" + RADIO_PL)
    # the playlist's own line reads "1,092 videos" then "4,740 views"; other view counts on the page belong to single videos
    m = re_.search(r'"[\d,]+ videos"(?:(?!"[\d,]+ videos").){0,1500}?"([\d,]+) views"', h, re_.S)
    print("radio page counts:", re_.findall(r'.{0,60}"[\d,.KM]+ (?:views|videos)".{0,20}', h)[:8])
    if m:
        yt_acc["radio_playlist_views"] = int(m.group(1).replace(",", ""))
    else:
        errors.append("youtube radio: no view count on the playlist page")
    # The rock playlist too (Dec 29, 2026), so the two sides can be compared. A playlist with no views yet shows no line.
    rock_pl = json.load(open("show/rock_playlist.json", encoding="utf-8")).get("playlist")
    if rock_pl:
        re_, h = _page("https://www.youtube.com/playlist?list=" + rock_pl)
        m = re_.search(r'"[\d,]+ videos"(?:(?!"[\d,]+ videos").){0,1500}?"([\d,]+|No) views?"', h, re_.S)
        print("rock page counts:", re_.findall(r'.{0,60}"(?:[\d,.KM]+|No) (?:views?|videos)".{0,20}', h)[:8])
        if m:
            yt_acc["rock_playlist_views"] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
        else:
            errors.append("youtube rock playlist: no view count on the playlist page")
    re_, h = _page("https://www.youtube.com/channel/UCDtu6AFy6USA0pGjMvJ-3EQ")
    if "HeavyMusix" in h and "/shorts/" in h:
        yt_acc["radio_on_home_page"] = RADIO_PL in h
        if RADIO_PL not in h:
            errors.append("youtube: the radio is missing from the channel's home page (run the YouTube setup workflow with what=home)")
except Exception as e:
    errors.append("youtube radio: " + str(e)[:150])

# Keep the last good YouTube rows when this run couldn't read them (the playlist robots can use up the day's YouTube
# allowance), so the reviews never lose a week of Short numbers to one failed read (weekly review, Dec 27, 2026).
# Same for Instagram, Facebook and Threads: a platform that returned nothing keeps its last rows, marked "stale".
try:
    _prev = json.load(open(OUT)).get("posts", [])
except (OSError, ValueError):
    _prev = []
for _pf in ("youtube", "instagram", "facebook", "threads"):
    if not any(p.get("platform") == _pf for p in posts):
        old = [dict(p, stale=True) for p in _prev if p.get("platform") == _pf]
        posts.extend(old)
        if old:
            errors.append(f"{_pf}: kept {len(old)} posts' numbers from the last good read")

out = {"updated": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="minutes"),
       "accounts": accounts, "errors": errors, "posts": sorted(posts, key=lambda p: p.get("when") or "", reverse=True)}
json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
print(json.dumps({"accounts": accounts, "posts": len(posts), "errors": errors}))
if os.getenv("GITHUB_STEP_SUMMARY"):
    open(os.environ["GITHUB_STEP_SUMMARY"], "a").write("Social " + json.dumps({"accounts": accounts, "posts": len(posts), "errors": errors}) + "\n")
