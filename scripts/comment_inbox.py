#!/usr/bin/env python3
"""Fan comment inbox and replies (owner, Dec 20, 2026: "Like your job is running the marketing side").

Two jobs, run hourly by the comment-to-DM workflow:
  collect  Gathers new fan comments (last 7 days) on @heavymusix Instagram posts and the HeavyMusix
           Facebook Page into social/comments_inbox.json, so the daily social manager can answer them.
           Skips our own comments, comments already answered, and METAL comments (comment_dm.py answers those).
  send     Posts the replies the social manager queued in social/comment_replies.json
           ([{"id": comment id, "platform": "instagram"|"facebook", "message": "..."}]), at most 25 a run,
           then moves each to "replied" in the inbox and empties the queue.

Replies are written by the social manager in Heavy's voice (CLAUDE.md host style): thanks, answers from the
site's checked facts, links only to heavymusix.com. Anything rude, legal, about money or a deal is never
answered here: it goes to the owner in the daily report.
Needs on the Page key: instagram_basic, instagram_manage_comments; for Facebook, pages_read_user_content and
pages_manage_engagement. A missing permission is recorded in "last_error" and nothing is posted.

YouTube and Threads (Heavy, Dec 25, 2026: "Can you monitor comments so I know to respond"): read here with
YT_TOKEN and THREADS_TOKEN. They land in the same inbox. Since Jan 1, 2027 (Heavy: "comments, postings, all that stuff"
on auto) the robot answers them too, from the same queue ("platform": "youtube" or "threads").
A comment HeavyMusix already answered in the app, on any platform, drops out of the inbox by itself.
"""
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

V = "https://graph.facebook.com/v21.0"
ROOT = os.path.join(os.path.dirname(__file__), "..", "social")
INBOX = os.path.join(ROOT, "comments_inbox.json")
QUEUE = os.path.join(ROOT, "comment_replies.json")
OWN = {"heavymusix", "heavymusix radio"}
MAX_SEND = 25


def api(path, data=None):
    tok = os.environ["META_PAGE_TOKEN"]
    if data is None:
        sep = "&" if "?" in path else "?"
        req = urllib.request.Request(f"{V}/{path}{sep}access_token={urllib.parse.quote(tok)}")
    else:
        req = urllib.request.Request(f"{V}/{path}?access_token={urllib.parse.quote(tok)}",
                                     data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {"message": str(e)}
        raise RuntimeError(f"{err.get('code', e.code)}: {err.get('message', '')}"[:300])


def fetch(url, headers=None, data=None):
    """GET (or form POST) JSON; the error text never includes the address, which can hold a key."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
            msg = err.get("message", "") if isinstance(err, dict) else str(err)
        except Exception:
            msg = ""
        raise RuntimeError(f"{e.code}: {msg}"[:300])
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise RuntimeError(type(e).__name__)


def when(ts):
    return datetime.datetime.fromisoformat(re.sub(r"([+-]\d\d)(\d\d)$", r"\1:\2", ts.replace("Z", "+00:00")))


def collect_youtube(items, answered, cutoff, box):
    tk = json.loads(os.environ["YT_TOKEN"])
    at = fetch(tk.get("token_uri", "https://oauth2.googleapis.com/token"), data=urllib.parse.urlencode({
        "client_id": tk["client_id"], "client_secret": tk["client_secret"],
        "refresh_token": tk["refresh_token"], "grant_type": "refresh_token"}).encode())["access_token"]

    def yt(path, **q):
        return fetch("https://www.googleapis.com/youtube/v3/" + path + "?" + urllib.parse.urlencode(q),
                     {"Authorization": "Bearer " + at})
    ch = yt("channels", part="id,contentDetails", mine="true")["items"][0]
    me = ch["id"]
    try:
        threads = yt("commentThreads", part="snippet,replies", allThreadsRelatedToChannelId=me,
                     order="time", maxResults=50).get("items", [])
    except RuntimeError as e:
        if "scope" not in str(e):
            raise
        # The sign-in may not read comment text (needs the youtube.force-ssl permission), but it can count comments:
        # a Short whose count went up gets one "go look" line, with the link.
        box["youtube_mode"] = "counts only: the YouTube sign-in can't read comment text"
        up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
        ids = [i["contentDetails"]["videoId"] for i in
               yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50).get("items", [])]
        seen = box.setdefault("youtube_counts", {})
        for v in (yt("videos", part="snippet,statistics", id=",".join(ids)).get("items", []) if ids else []):
            n, old = int(v["statistics"].get("commentCount", 0)), seen.get(v["id"], 0)
            if n > old:
                items[f"yt-{v['id']}"] = {"platform": "youtube", "user": "", "new": n - old, "ts":
                                          datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                                          "text": "", "post": v["snippet"].get("title", "")[:140],
                                          "link": f"https://www.youtube.com/watch?v={v['id']}"}
            seen[v["id"]] = n
        return
    box.pop("youtube_mode", None)
    for k in [k for k in items if k.startswith("yt-")]:  # old "go look" counts: real comments replace them (Jan 1, 2027)
        del items[k]
    for t in threads:
        top, c = t["snippet"]["topLevelComment"], t["snippet"]["topLevelComment"]["snippet"]
        ours = lambda x: (x.get("authorChannelId") or {}).get("value") == me
        if ours(c):
            continue
        if any(ours(x["snippet"]) for x in (t.get("replies") or {}).get("comments", [])):
            answered.add(top["id"])
            continue
        if when(c["publishedAt"]) < cutoff:
            continue
        vid = t["snippet"].get("videoId", "")
        items.setdefault(top["id"], {"platform": "youtube", "user": c.get("authorDisplayName", ""),
                                     "text": (c.get("textOriginal") or c.get("textDisplay") or "")[:500],
                                     "ts": c["publishedAt"], "post": "",
                                     "link": f"https://www.youtube.com/watch?v={vid}&lc={top['id']}"})


def reply_youtube(cid, msg):
    """Needs the youtube.force-ssl permission: on the sign-in since Jan 1, 2027 (redo: rotator/sign_in.py)."""
    if cid.startswith("yt-"):
        raise RuntimeError("only a comment count, not a comment: the YouTube sign-in can't read comments yet")
    tk = json.loads(os.environ["YT_TOKEN"])
    at = fetch(tk.get("token_uri", "https://oauth2.googleapis.com/token"), data=urllib.parse.urlencode({
        "client_id": tk["client_id"], "client_secret": tk["client_secret"], "refresh_token": tk["refresh_token"],
        "grant_type": "refresh_token"}).encode())["access_token"]
    fetch("https://www.googleapis.com/youtube/v3/comments?part=snippet",
          headers={"Authorization": "Bearer " + at, "Content-Type": "application/json"},
          data=json.dumps({"snippet": {"parentId": cid, "textOriginal": msg}}).encode())


def reply_threads(cid, msg):
    """Needs threads_manage_replies on the Threads key; a refusal is recorded and nothing is posted."""
    tok = os.environ["THREADS_TOKEN"].strip().strip('"')
    u = "https://graph.threads.net/v1.0/me/"
    c = fetch(u + "threads", data=urllib.parse.urlencode({"media_type": "TEXT", "text": msg, "reply_to_id": cid, "access_token": tok}).encode())
    fetch(u + "threads_publish", data=urllib.parse.urlencode({"creation_id": c["id"], "access_token": tok}).encode())


def collect_threads(items, answered, cutoff, box):
    tok = os.environ["THREADS_TOKEN"].strip().strip('"')

    def th(path, **q):
        return fetch("https://graph.threads.net/v1.0/" + path + "?" + urllib.parse.urlencode({**q, "access_token": tok}))
    for p in th("me/threads", fields="id,text,permalink", limit=25).get("data", []):
        got = th(f"{p['id']}/conversation", fields="id,text,username,timestamp,permalink,replied_to", limit=50).get("data", [])
        done = {(c.get("replied_to") or {}).get("id") for c in got if (c.get("username") or "").lower() in OWN}
        for c in got:
            if (c.get("username") or "").lower() in OWN:
                continue
            if c["id"] in done:
                answered.add(c["id"])
            elif when(c["timestamp"]) >= cutoff:
                items.setdefault(c["id"], {"platform": "threads", "user": c.get("username", ""),
                                           "text": (c.get("text") or "")[:500], "ts": c["timestamp"],
                                           "post": (p.get("text") or "")[:140], "link": c.get("permalink") or p.get("permalink", "")})


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def is_metal_keyword(text):
    return any(w.upper() == "METAL" for w in re.findall(r"[A-Za-z]+", text or "")) and len((text or "").split()) <= 3


def collect(box):
    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = now - datetime.timedelta(days=7)
    items, errors, answered = box.setdefault("items", {}), [], set()
    ig = os.getenv("IG_USER_ID")
    if ig:
        try:
            for m in api(f"{ig}/media?fields=id,caption,permalink,comments_count&limit=25").get("data", []):
                if not m.get("comments_count"):
                    continue
                for c in api(f"{m['id']}/comments?fields=id,text,timestamp,username,replies{{username}}&limit=50").get("data", []):
                    ts = datetime.datetime.strptime(c["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
                    user = (c.get("username") or "").lower()
                    if any((x.get("username") or "").lower() in OWN for x in (c.get("replies") or {}).get("data", [])):
                        answered.add(c["id"])
                        continue
                    if ts < cutoff or user in OWN or c["id"] in box["replied"] or is_metal_keyword(c.get("text")):
                        continue
                    items.setdefault(c["id"], {"platform": "instagram", "user": c.get("username", ""),
                                               "text": (c.get("text") or "")[:500], "ts": c["timestamp"],
                                               "post": (m.get("caption") or "")[:140], "link": m.get("permalink", "")})
        except RuntimeError as e:
            errors.append(f"instagram: {e}")
    try:
        page = api("me?fields=id,name")
        posts = api(f"{page['id']}/posts?fields=id,message,permalink_url,created_time,"
                    "comments.limit(50){id,message,from,created_time,comments.limit(25){from}}&limit=15").get("data", [])
        for p in posts:
            for c in (p.get("comments") or {}).get("data", []):
                ts = datetime.datetime.strptime(c["created_time"], "%Y-%m-%dT%H:%M:%S%z")
                who = (c.get("from") or {})
                if any((x.get("from") or {}).get("id") == page["id"] for x in (c.get("comments") or {}).get("data", [])):
                    answered.add(c["id"])
                    continue
                if ts < cutoff or who.get("id") == page["id"] or c["id"] in box["replied"]:
                    continue
                items.setdefault(c["id"], {"platform": "facebook", "user": who.get("name", ""),
                                           "text": (c.get("message") or "")[:500], "ts": c["created_time"],
                                           "post": (p.get("message") or "")[:140], "link": p.get("permalink_url", "")})
    except RuntimeError as e:
        errors.append(f"facebook: {e}")
    for name, key, job in (("youtube", "YT_TOKEN", collect_youtube), ("threads", "THREADS_TOKEN", collect_threads)):
        if os.getenv(key, "").strip():
            try:
                job(items, answered, cutoff, box)
            except (RuntimeError, KeyError, IndexError, ValueError) as e:
                errors.append(f"{name}: {e if isinstance(e, RuntimeError) else type(e).__name__}")
    # forget unanswered comments older than 7 days (platforms stop showing them in the feed)
    box["items"] = {k: v for k, v in items.items()
                    if k not in answered and when(v["ts"]) >= cutoff}
    mark_bands(box["items"])
    return errors


def mark_bands(items):
    """A comment from a band we cover (its confirmed Instagram handle) gets "band": answered first, by the warm-band steps
    in CLAUDE.md (Heavy, Jan 1, 2027: "We should be asking and requesting when stuff like this gets noticed")."""
    try:
        with open(os.path.join(ROOT, "..", "show", "bands.json"), encoding="utf-8") as f:
            ours = {str(b["ig"]).lower().lstrip("@"): b.get("name") or k for k, b in json.load(f).items()
                    if isinstance(b, dict) and b.get("ig") and b.get("ig_ok")}
    except (OSError, ValueError):
        return
    for v in items.values():
        if v.get("platform") in ("instagram", "threads") and v.get("user", "").lower() in ours:
            v["band"] = ours[v["user"].lower()]


def send(box):
    queue, sent, errors = load(QUEUE, []), 0, []
    left = []
    for q in queue:
        cid, msg = q.get("id"), (q.get("message") or "").strip()
        if not cid or not msg or cid in box["replied"]:
            continue
        if q.get("platform") not in ("instagram", "facebook", "youtube", "threads"):
            errors.append(f"skipped {cid}: no way to answer {q.get('platform')} from here")
            continue
        links = re.findall(r"https?://\S+", msg)
        if sent >= MAX_SEND or any("heavymusix.com" not in u for u in links):
            if sent < MAX_SEND:
                errors.append(f"skipped {cid}: only heavymusix.com links allowed")
            else:
                left.append(q)
            continue
        try:
            if q.get("platform") == "facebook":
                api(f"{cid}/comments", {"message": msg})
            elif q.get("platform") == "youtube":
                reply_youtube(cid, msg)
            elif q.get("platform") == "threads":
                reply_threads(cid, msg)
            else:   # "new": true = a comment of our own under one of our posts (id = the post), e.g. thanking a band that shared it
                api(f"{cid}/{'comments' if q.get('new') else 'replies'}", {"message": msg})
        except RuntimeError as e:
            errors.append(f"reply {cid}: {e}")
            continue
        box["replied"][cid] = datetime.date.today().isoformat()
        box["items"].pop(cid, None)
        sent += 1
    with open(QUEUE, "w") as f:
        json.dump(left, f, indent=1, ensure_ascii=False)
    return sent, errors


def main():
    if not os.getenv("META_PAGE_TOKEN"):
        print("No Meta key; nothing to do.")
        return
    box = load(INBOX, {"items": {}, "replied": {}})
    box.setdefault("replied", {})
    old = (datetime.date.today() - datetime.timedelta(days=30)).isoformat()
    box["replied"] = {k: v for k, v in box["replied"].items() if v >= old}
    what = sys.argv[1] if len(sys.argv) > 1 else "both"
    errors = []
    if what in ("send", "both"):
        sent, e = send(box)
        errors += e
        box["sent_last_run"] = sent
    if what in ("collect", "both"):
        errors += collect(box)
    box["last_run"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%MZ")
    box["last_error"] = "; ".join(errors)[:600]
    with open(INBOX, "w") as f:
        json.dump(box, f, indent=1, ensure_ascii=False)
    print(f"inbox {len(box['items'])} waiting, sent {box.get('sent_last_run', 0)}", box["last_error"])


if __name__ == "__main__":
    main()
