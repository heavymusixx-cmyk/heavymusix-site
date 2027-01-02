#!/usr/bin/env python3
"""HeavyMusix scorecard: the growth numbers, kept day by day (owner, Dec 20, 2026: "set up back office work and
reports to measure investments and roi. Including what's working and not, adjusting for views subscribers and email
and listeners").

Runs after the stats robots in the Visitor stats workflow. Reads the reports branch files they just wrote
(visitors.json, social.json, facebook.json), adds the email list size, and keeps one row per day in scorecard.json
(on the reports branch, never on the website). It also writes a "summary": today vs 7 and 30 days ago for every
number, and what's working: average views per post by platform and by post type over the last 14 days.

Money is NOT here: the reports branch is public. Costs and ROI live in the owner's private Investments & ROI sheet;
the weekly scorecard task reads this file and fills the sheet's growth numbers.
"""
import datetime as dt
import json
import os
import re
import urllib.request

AZ = dt.timezone(dt.timedelta(hours=-7))
REP = os.environ.get("REP", "rep")
OUT = os.path.join(REP, "scorecard.json")
LIST_NAME = "HeavyMusix Fans"


def load(name, default):
    try:
        with open(os.path.join(REP, name), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return default


def email_subscribers():
    key = os.environ.get("BREVO_API_KEY", "").strip()
    if not key:
        return None
    req = urllib.request.Request("https://api.brevo.com/v3/contacts/lists?limit=50",
                                 headers={"api-key": key, "accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            lists = json.load(r).get("lists", [])
    except Exception as e:  # the email service being down must not stop the scorecard
        print("email list:", str(e)[:120])
        return None
    lst = next((l for l in lists if l.get("name", "").strip().lower() == LIST_NAME.lower()), None)
    if not lst:
        return 0
    # The list's own totals keep counting people who unsubscribed, so count who can still get the email (Dec 26, 2026).
    n, off = 0, 0
    try:
        while True:
            r = urllib.request.Request(f"https://api.brevo.com/v3/contacts/lists/{lst['id']}/contacts?limit=500&offset={off}",
                                       headers={"api-key": key, "accept": "application/json"})
            with urllib.request.urlopen(r, timeout=30) as x:
                cs = json.load(x).get("contacts", [])
            n += sum(not c.get("emailBlacklisted") for c in cs)
            off += len(cs)
            if len(cs) < 500:
                break
    except Exception as e:
        print("email list:", str(e)[:120])
        return None
    print("fan email: on the list", off, "| still get it", n)
    return n


def post_type(text):
    t = (text or "").lower()
    for kind, words in (("email", ["heavymusix email", "join the family"]), ("history", ["this day", "on this day", "years ago", "history"]),
                        ("shows", ["shows", "tour", "live in"]), ("tips", ["tip", "band survival"]),
                        ("promo", ["free metal radio", "24/7"]), ("news", [])):
        if not words or any(w in t for w in words):
            return kind
    return "news"


# 15 of our Instagram followers are family and friends (Heavy, Jan 1, 2027: "don't include 15 in statistics"). Our numbers leave them
# out; the count Instagram itself shows stays in "instagram_followers_all" (its own follower bars use that one).
IG_FAMILY = 15


def ig_real(d):
    """Split a day's Instagram count into all and real followers, once."""
    if isinstance(d.get("instagram_followers"), (int, float)) and "instagram_followers_all" not in d:
        d["instagram_followers_all"] = d["instagram_followers"]
        d["instagram_followers"] = max(0, d["instagram_followers"] - IG_FAMILY)
    return d


def main():
    today = dt.datetime.now(AZ).date()
    visitors = load("visitors.json", [])
    social = load("social.json", {})
    fb = load("facebook.json", [])
    acc = social.get("accounts", {})
    last_v = visitors[-1] if visitors else {}
    week_v = [v for v in visitors if v.get("date", "") >= (today - dt.timedelta(days=7)).isoformat()]

    row = {
        "date": today.isoformat(),
        "visitors_yesterday": last_v.get("heavymusix_visitors"),
        "azmusix_visitors_yesterday": last_v.get("azmusix_visitors"),
        "listeners_yesterday": last_v.get("listeners"),
        "listening_hours_yesterday": last_v.get("listening_hours"),
        "avg_listeners_now": last_v.get("avg_listeners_now"),
        "instagram_followers": (acc.get("instagram") or {}).get("followers"),
        "facebook_followers": (acc.get("facebook") or {}).get("followers") or (fb[-1].get("followers") if fb else None),
        "threads_followers": (acc.get("threads") or {}).get("followers"),
        "youtube_subscribers": (acc.get("youtube") or {}).get("subscribers"),
        "youtube_views": (acc.get("youtube") or {}).get("views"),
        "youtube_radio_views": (acc.get("youtube") or {}).get("radio_playlist_views"),   # the radio playlist on YouTube, all time
        "youtube_rock_views": (acc.get("youtube") or {}).get("rock_playlist_views"),   # the rock playlist on YouTube, all time
        "email_subscribers": email_subscribers(),
        "signup_clicks_yesterday": last_v.get("signup_clicks"),
        "follow_opens_yesterday": last_v.get("follow_opens"),
        "song_shares_yesterday": last_v.get("song_shares"),
    }
    card = load("scorecard.json", {"days": []})
    days = [ig_real(d) for d in card.get("days", []) if d.get("date") != row["date"]]
    ig_real(row)
    # keep yesterday's real number if a source failed today (None) so trends don't break
    if days:
        for k, v in row.items():
            if v is None and days[-1].get(k) is not None and not k.endswith("_yesterday"):
                row[k] = days[-1][k]
    days.append(row)
    days = days[-400:]

    def ago(n):
        want = (today - dt.timedelta(days=n)).isoformat()
        older = [d for d in days if d["date"] <= want]
        return older[-1] if older else None

    change = {}
    for k in row:
        if k == "date":
            continue
        now = row[k]
        c = {"now": now}
        for n in (7, 30):
            past = ago(n)
            if past and isinstance(now, (int, float)) and isinstance(past.get(k), (int, float)):
                c[f"vs_{n}d"] = round(now - past[k], 2)
        change[k] = c

    # what's working: last 14 days of posts, by platform and by type
    cut = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).isoformat()[:10]
    groups = {}
    for p in social.get("posts", []):
        if (p.get("when") or "")[:10] < cut:
            continue
        views = p.get("views") or p.get("post_video_views") or p.get("post_media_view") or 0
        inter = sum(p.get(k) or 0 for k in ("likes", "comments", "replies", "shares", "saved", "reposts"))
        for g in (f"platform:{p.get('platform')}", f"type:{post_type(p.get('text'))}"):
            s = groups.setdefault(g, {"posts": 0, "views": 0, "interactions": 0})
            s["posts"] += 1
            s["views"] += views
            s["interactions"] += inter
    working = {g: dict(s, views_per_post=round(s["views"] / s["posts"], 1),
                       interactions_per_post=round(s["interactions"] / s["posts"], 2))
               for g, s in sorted(groups.items(), key=lambda x: -x[1]["views"] / max(1, x[1]["posts"]))}
    top = sorted((p for p in social.get("posts", []) if (p.get("when") or "")[:10] >= cut),
                 key=lambda p: -(p.get("views") or p.get("post_video_views") or 0))[:5]

    # Money milestones (Heavy, Dec 28, 2026: "Yes"). YouTube pays in two steps (YouTube Help, checked Dec 28, 2026):
    # entry tier = 500 subscribers + 3 uploads in 90 days + 3M Shorts views in 90 days (or 3,000 watch hours in 12 months);
    # full tier = 1,000 subscribers + 10M Shorts views in 90 days (or 4,000 watch hours). Watch hours can't be read here.
    # Shorts views = lifetime views of the Shorts posted in the last 90 days (close enough to see the trend).
    cut90 = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).isoformat()[:10]
    shorts90 = [p for p in social.get("posts", []) if p.get("platform") == "youtube" and (p.get("when") or "")[:10] >= cut90]
    sv90 = sum(p.get("views") or 0 for p in shorts90)
    subs, fans = row.get("youtube_subscribers"), row.get("email_subscribers")
    def pct(n, goal):
        return round(100 * n / goal, 1) if isinstance(n, (int, float)) else None
    milestones = {
        "youtube_entry_tier": {"subscribers": subs, "subscribers_goal": 500, "subscribers_pct": pct(subs, 500),
                               "shorts_views_90d": sv90, "shorts_views_goal": 3_000_000, "shorts_views_pct": pct(sv90, 3_000_000),
                               "uploads_90d": len(shorts90), "uploads_goal": 3},
        "youtube_full_tier": {"subscribers_goal": 1000, "subscribers_pct": pct(subs, 1000),
                              "shorts_views_goal": 10_000_000, "shorts_views_pct": pct(sv90, 10_000_000)},
        # sponsors ask for the email list first; 1,000 real fans is the first number worth showing a local sponsor
        "email_fans": {"now": fans, "goal": 1000, "pct": pct(fans, 1000)},
        "note": "Shorts views are lifetime views of Shorts posted in the last 90 days; watch hours are not readable here.",
    }

    card = {
        "updated": dt.datetime.now(AZ).strftime("%Y-%m-%d %H:%M Arizona"),
        "summary": {
            "visitors_last_7_days": sum(v.get("heavymusix_visitors") or 0 for v in week_v),
            "listening_hours_last_7_days": round(sum(v.get("listening_hours") or 0 for v in week_v), 2),
            # Dec 28, 2026 (Heavy: "No one is listening"): people listen on YouTube, not on the site, so plays of the
            # 24/7 radio playlist on YouTube count as listening too (views gained in the last 7 days).
            "youtube_radio_plays_last_7_days": change.get("youtube_radio_views", {}).get("vs_7d"),
            "money_milestones": milestones,
            "signup_clicks_last_7_days": sum(v.get("signup_clicks") or 0 for v in week_v),
            "visitor_to_signup_click_rate_7d": round(sum(v.get("signup_clicks") or 0 for v in week_v) / max(1, sum(v.get("heavymusix_visitors") or 0 for v in week_v)), 3),
            "change": change,
            "working_last_14_days": working,
            "top_posts_last_14_days": [{"platform": p.get("platform"), "views": p.get("views") or p.get("post_video_views") or 0,
                                        "text": re.sub(r"\s+", " ", p.get("text") or "")[:80], "link": p.get("link")} for p in top],
        },
        "days": days,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(card, f, indent=1, ensure_ascii=False)
    print("scorecard:", json.dumps(row))


if __name__ == "__main__":
    main()
