"""Weekly TikTok pack (owner, Dec 19, 2026: TikTok won't approve the robot app, so Heavy posts TikTok himself; Claude
chose a weekly pack). Lists the past week's daily videos (social/cards/<date>-<slot>.mp4, kept 7 days by autopost.py)
with a ready TikTok caption for each, so Heavy can schedule the week in TikTok Studio in one sitting.

  python3 scripts/tiktok_pack.py            -> prints JSON: [{"key", "file", "caption"}], oldest first
The weekly "TikTok pack" scheduled task emails these videos and captions to the owner. Nothing is posted here."""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import social_plan


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return default


queue = load("social/queue.json", [])
pack = []
for name in sorted(os.listdir("social/cards")):
    if not name.endswith(".mp4"):
        continue
    key = name[:-4]                       # 2026-12-19-evening
    day, slot = key[:10], key[11:]
    try:
        item = social_plan.plan(datetime.date.fromisoformat(day), slot)
    except Exception as e:                # an old day the plan can't rebuild: skip rather than guess a caption
        print(f"skipped {key}: {str(e)[:120]}", file=sys.stderr)
        continue
    for q in queue:                       # the same hand-written overrides autopost.py used for that post
        if q.get("date") == day and q.get("slot") == slot:
            item.update({k: v for k, v in q.items() if k in ("kicker", "big", "body", "hook", "text", "ask", "page", "more", "tags", "music_credit") and v})
            break
    credit = load(f"social/cards/{name}.json", {}).get("credit") or item.get("music_credit", "")
    cap = social_plan.caption(item, "tiktok") + (("\n" + credit) if credit else "")
    pack.append({"key": key, "file": f"social/cards/{name}", "caption": cap[:2200]})
print(json.dumps(pack, indent=1, ensure_ascii=False))
