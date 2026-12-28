"""Are we getting results, not just running? (Heavy, Dec 23, 2026: "It's like it gets caught and fixed when I see or ask.")

health_check.py proves the pages load and the robots ran. It said "success" for days while nobody could be heard
listening. This looks at what a fan and Heavy would notice. Needs reports/visitors.json and reports/social.json next to
the repo files (the workflow copies them from the "reports" branch). Exit 1 and results_report.md when something is wrong.
"""
import datetime, json, os, sys

sys.path.insert(0, "scripts")
import social_plan

now = datetime.datetime.now(datetime.timezone.utc)
today = (now - datetime.timedelta(hours=7)).date()   # Arizona
bad = []


def load(p, d):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return d


# 1. People visit but nobody listens, two full days running: treat the radio as broken until proven otherwise.
days = [d for d in load("reports/visitors.json", []) if d.get("listeners") is not None][-2:]
if len(days) == 2 and all(d["listeners"] == 0 and d.get("all_visitors", 0) >= 5 for d in days):
    bad.append("Nobody listened on " + " or ".join(d["date"] for d in days) + f" ({sum(d['all_visitors'] for d in days)} visitors). "
               "Press Listen free as a first-time visitor on a phone and a computer; look at play_taps and play-blocked.")
if not days:
    bad.append("No listener numbers at all: the visitor report isn't counting listeners.")
elif (today - datetime.date.fromisoformat(days[-1]["date"])).days > 2:
    bad.append(f"The visitor report is old: the last day is {days[-1]['date']}.")

# 2. The social numbers must be fresh, or every "what works" decision is a guess.
up = (load("reports/social.json", {}).get("updated") or "")[:10]
if not up or (today - datetime.date.fromisoformat(up)).days > 1:
    bad.append(f"Social numbers are old (last: {up or 'never'}).")

# 3. Yesterday's morning and evening posts really went out, on YouTube too (our best channel).
posted = load("social/posted.json", {})
y = (today - datetime.timedelta(days=1)).isoformat()
for slot in ("morning", "evening"):
    p = posted.get(f"{y}-{slot}")
    if not p:
        bad.append(f"Yesterday's {slot} post never went out.")
    elif not p.get("youtube") and not (slot == "evening" and (today - datetime.timedelta(days=1)).weekday() == 6
                                         and posted.get(f"weekly-{y}", {}).get("youtube")):
        # Sunday evening uploads the weekly long video instead of a Short (scripts/yt_short.py), so that counts.
        bad.append(f"Yesterday's {slot} video didn't reach YouTube: {p.get('youtube_error', 'no reason logged')[:160]}")

# 4. The next 2 evenings have a real hook, not a promo about ourselves (promos: 7-29 views; bands: 76-1,365).
queue = {(q.get("date"), q.get("slot")) for q in load("social/queue.json", [])}
promos = {v["kicker"] for v in social_plan.PROMOS.values()}
for i in (0, 1):
    d = today + datetime.timedelta(days=i)
    if (d.isoformat(), "evening") not in queue and social_plan.plan(d, "evening")["kicker"] in promos:
        bad.append(f"The {d:%a %b} {d.day} evening post is only a promo. Queue a checked famous-band moment.")

if bad:
    text = "Things a fan or Heavy would notice:\n\n" + "\n".join("- " + b for b in bad) + "\n"
    open("results_report.md", "w", encoding="utf-8").write(text)
    print(text)
    sys.exit(1)
print("Results check: people can listen and are listening, posts went out, the next evenings have a hook.")
