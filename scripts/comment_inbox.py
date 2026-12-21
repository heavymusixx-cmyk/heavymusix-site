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
    items, errors = box.setdefault("items", {}), []
    ig = os.getenv("IG_USER_ID")
    if ig:
        try:
            for m in api(f"{ig}/media?fields=id,caption,permalink,comments_count&limit=25").get("data", []):
                if not m.get("comments_count"):
                    continue
                for c in api(f"{m['id']}/comments?fields=id,text,timestamp,username&limit=50").get("data", []):
                    ts = datetime.datetime.strptime(c["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
                    user = (c.get("username") or "").lower()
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
                    "comments.limit(50){id,message,from,created_time}&limit=15").get("data", [])
        for p in posts:
            for c in (p.get("comments") or {}).get("data", []):
                ts = datetime.datetime.strptime(c["created_time"], "%Y-%m-%dT%H:%M:%S%z")
                who = (c.get("from") or {})
                if ts < cutoff or who.get("id") == page["id"] or c["id"] in box["replied"]:
                    continue
                items.setdefault(c["id"], {"platform": "facebook", "user": who.get("name", ""),
                                           "text": (c.get("message") or "")[:500], "ts": c["created_time"],
                                           "post": (p.get("message") or "")[:140], "link": p.get("permalink_url", "")})
    except RuntimeError as e:
        errors.append(f"facebook: {e}")
    # forget unanswered comments older than 7 days (platforms stop showing them in the feed)
    box["items"] = {k: v for k, v in items.items()
                    if datetime.datetime.strptime(v["ts"], "%Y-%m-%dT%H:%M:%S%z") >= cutoff}
    return errors


def send(box):
    queue, sent, errors = load(QUEUE, []), 0, []
    left = []
    for q in queue:
        cid, msg = q.get("id"), (q.get("message") or "").strip()
        if not cid or not msg or cid in box["replied"]:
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
            else:
                api(f"{cid}/replies", {"message": msg})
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
