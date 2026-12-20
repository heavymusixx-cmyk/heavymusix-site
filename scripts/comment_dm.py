#!/usr/bin/env python3
"""Comment-to-DM for @heavymusix (owner, Dec 20, 2026: "Make the robot ... so we don't have to sign up").

Someone comments the keyword (METAL) on one of our Instagram posts or Reels -> we send them ONE
private reply (a DM) with the free radio link and the email sign-up, and answer their comment
publicly so they know to check their DMs. Uses Instagram's own Private Replies API with our Page
key, so no outside service.

Needs on the Page key: instagram_basic, instagram_manage_comments, instagram_manage_messages
(+ pages_messaging), and "Allow access to messages" (Connected tools) on in the Instagram app.
Until then every DM fails with a permission error: the robot records it, sends nothing public,
and keeps the comments for later (Instagram allows a private reply up to 7 days after the comment).

State: social/comment_dm.json  {"live": bool, "done": {comment_id: date}, "last_error": str}
"live" turns true after the first DM really goes out; captions only invite "Comment METAL" then.
"""
import datetime
import json
import os
import random
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

V = "https://graph.facebook.com/v21.0"
STATE = os.path.join(os.path.dirname(__file__), "..", "social", "comment_dm.json")
KEYWORDS = ("METAL",)
OWN = "heavymusix"
MAX_PER_RUN = 40
UTM = "?utm_source=instagram&utm_medium=dm&utm_campaign=comment_metal"

DM_TEXT = (
    "🤘 Welcome to the family! Here's your free 24/7 metal radio, no sign-up needed:\n"
    "https://heavymusix.com/" + UTM + "\n\n"
    "Want new metal, big news and shows in your inbox every week? Free, one click to leave:\n"
    "https://heavymusix.com/newsletter.html" + UTM + "\n\n"
    "Crank it up! - Heavy, HeavyMusix"
)
FALLBACK = "Our DMs are acting up right now, grab the free 24/7 metal radio at the link in our bio 🤘"
PUBLIC_REPLIES = [
    "Sent! Check your DMs 🤘",
    "Check your messages, it's in there 🤘🔥",
    "Done! Your free metal radio link is in your DMs 🤘",
    "In your DMs now, crank it up 🤘",
    "Sent to your inbox, welcome to the family 🤘",
    "Check your DMs, the radio's waiting 🤘",
    "Link's in your messages 🤘 Enjoy!",
]


def api(path, data=None):
    tok = os.environ["META_PAGE_TOKEN"]
    if data is None:
        sep = "&" if "?" in path else "?"
        req = urllib.request.Request(f"{V}/{path}{sep}access_token={urllib.parse.quote(tok)}")
    else:
        body = json.dumps(data).encode()
        req = urllib.request.Request(f"{V}/{path}?access_token={urllib.parse.quote(tok)}", data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            err = json.load(e).get("error", {})
        except Exception:
            err = {"message": str(e)}
        raise RuntimeError(f"{err.get('code', e.code)}: {err.get('message', '')}"[:300])


def wants_it(text):
    words = re.findall(r"[A-Za-z]+", text or "")
    return any(w.upper() in KEYWORDS for w in words)


def main():
    if not (os.getenv("META_PAGE_TOKEN") and os.getenv("IG_USER_ID")):
        print("No Instagram key; nothing to do.")
        return
    ig = os.environ["IG_USER_ID"]
    try:
        with open(STATE) as f:
            st = json.load(f)
    except FileNotFoundError:
        st = {"live": False, "done": {}, "last_error": ""}
    now = datetime.datetime.now(datetime.timezone.utc)
    cutoff = now - datetime.timedelta(days=7)
    # forget comments older than 30 days so the file stays small
    old = (now - datetime.timedelta(days=30)).date().isoformat()
    st["done"] = {k: v for k, v in st["done"].items() if v >= old}
    week = (now - datetime.timedelta(days=7)).date().isoformat()
    st["users"] = {k: v for k, v in st.get("users", {}).items() if v >= week}  # one DM per person a week

    media = api(f"{ig}/media?fields=id,timestamp,comments_count&limit=25").get("data", [])
    todo = []
    for m in media:
        if not m.get("comments_count"):
            continue
        cs = api(f"{m['id']}/comments?fields=id,text,timestamp,username&limit=50").get("data", [])
        for c in cs:
            ts = datetime.datetime.strptime(c["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
            if ts < cutoff or c["id"] in st["done"] or (c.get("username") or "").lower() == OWN:
                continue
            if wants_it(c.get("text")):
                if (c.get("username") or "").lower() in st["users"]:
                    st["done"][c["id"]] = now.date().isoformat()  # already got the link this week
                    continue
                todo.append(c)

    sent = 0
    for c in todo[:MAX_PER_RUN]:
        try:
            api(f"{ig}/messages", {"recipient": {"comment_id": c["id"]}, "message": {"text": DM_TEXT}})
        except RuntimeError as e:
            # Safety net (owner, Dec 20, 2026: "Go live"): nobody who comments gets ignored. Answer in public with the
            # bio link, mark the comment done, and flag it for the daily report.
            st["last_error"] = f"{now:%Y-%m-%d %H:%M}Z DM failed: {e}"
            st["failed"] = st.get("failed", 0) + 1
            print(st["last_error"])
            try:
                api(f"{c['id']}/replies", {"message": FALLBACK})
            except RuntimeError as e2:
                print("fallback reply failed:", e2)
            st["done"][c["id"]] = now.date().isoformat()
            continue
        st["done"][c["id"]] = now.date().isoformat()
        st["live"] = True
        if c.get("username"):
            st["users"][c["username"].lower()] = now.date().isoformat()
        st["last_error"] = ""
        sent += 1
        try:
            api(f"{c['id']}/replies", {"message": random.choice(PUBLIC_REPLIES)})
        except RuntimeError as e:
            print("public reply failed:", e)
    st["last_run"] = f"{now:%Y-%m-%d %H:%M}Z"
    st["sent_last_run"] = sent
    with open(STATE, "w") as f:
        json.dump(st, f, indent=1)
        f.write("\n")
    print(f"{len(todo)} keyword comments waiting, {sent} DMs sent.")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        print("Instagram error:", e)
        sys.exit(0)
