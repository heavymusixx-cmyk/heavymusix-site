#!/usr/bin/env python3
"""Outreach log check (outreach auditor, Dec 27, 2026).

Reads social/band_notes.json and social/media_outreach.json and prints:
  PROBLEM: <text>   a rule in CLAUDE.md was broken (health_check.py raises these)
  NOTE: <text>      worth knowing (days well under the limit while contacts wait)

Rules checked (CLAUDE.md "Every task: today's settings" and "Outreach is Claude's job"):
  - nobody is written to twice, on any channel (same address, or same band in band_notes)
  - a label, management or PR address (same domain) at most once in 7 days, across both logs
  - daily limits: band notes 8, media notes 4, venues 3, festivals 4
  - every entry names its source (the published page the address came from)
  - an address marked bounced is never used again
  - Jinjer only on Jan 11; Band of the Week bands not before the Tuesday of their week
Usage: python3 scripts/outreach_check.py [--days N]   (default: look at the last 14 days for limits)
"""
import collections, datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FREE = {"gmail.com", "googlemail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "aol.com",
        "protonmail.com", "proton.me", "gmx.de", "gmx.net", "web.de", "live.com", "msn.com", "mail.com"}
LIMITS = {"band": 8, "media": 4, "venue": 3, "festival": 4, "community": 99, "label": 3}
SOURCE_FROM = "2026-12-24"  # older rows were logged before "source" was required


def load(name):
    with open(os.path.join(ROOT, "social", name), encoding="utf-8") as f:
        return json.load(f)


def kind(e):
    t = (e.get("type") or "").lower()
    if t.startswith("venue"):
        return "venue"
    if t.startswith("festival") or "cruise" in t:
        return "festival"
    if any(w in t for w in ("gym", "fitness", "lifting", "community")):
        return "community"  # growth-task notes to gyms and communities, not the media task's 4
    return "media"


def main():
    days = 14
    if "--days" in sys.argv:
        days = int(sys.argv[sys.argv.index("--days") + 1])
    today = datetime.date.today()
    since = today - datetime.timedelta(days=days)
    problems, notes = [], []

    bn = load("band_notes.json")
    mo = load("media_outreach.json")
    rows = []  # (date, lane, who, to, to_type, source, status)
    for e in bn.get("sent", []):
        rows.append((e.get("date", ""), "band", e.get("band", ""), (e.get("to") or "").strip().lower(),
                     e.get("to_type") or "", e.get("source") or "", e.get("status") or "sent", e.get("channel") or "email"))
    for e in mo.get("sent", []):
        rows.append((e.get("date", ""), kind(e), e.get("outlet", ""), (e.get("to") or "").strip().lower(),
                     e.get("to_type") or "", e.get("source") or "", e.get("status") or "sent", "email"))

    # Labels and press lists (Dec 28, 2026: asked once on Dec 20, then nobody owned the job for 8 days).
    lp = load("label_press.json")
    for e in lp.get("sent", []):
        rows.append((e.get("date", ""), "label", e.get("who", ""), (e.get("to") or "").strip().lower() if "@" in (e.get("to") or "") else "",
                     "label", e.get("source") or ("log" if e.get("date", "") < "2026-12-29" else ""), e.get("status") or "sent", "email"))
    last = max((e.get("date", "") for e in lp.get("sent", [])), default="")
    if today >= datetime.date(2027, 1, 6) and last < str(today - datetime.timedelta(days=5)):
        problems.append(f"no label or PR firm asked for its press list since {last}, with {len(lp['targets_metal'])} metal and {len(lp['targets_rock'])} rock names waiting")

    # Same address twice (a follow-up in the same thread is not a new log row, so any repeat row is a fault).
    seen = collections.defaultdict(list)
    for r in rows:
        if r[3]:
            seen[r[3]].append(r)
    # A repeat already owned up to in the log ("note" starting "MISTAKE") is a NOTE, not a PROBLEM every day forever
    # (auditor, Dec 30, 2026: Night Ranger's PR address, already written Dec 20, kept the health check red).
    owned = {(e.get("to") or "").strip().lower() for e in bn.get("sent", []) if str(e.get("note", "")).startswith("MISTAKE")}
    for addr, rs in seen.items():
        if len(rs) > 1 and addr in owned:
            notes.append(f"{addr} was written to {len(rs)} times (logged as a mistake; never again)")
        elif len(rs) > 1:
            problems.append(f"{addr} was written to {len(rs)} times ({', '.join(f'{x[0]} {x[2]}' for x in rs)})")
    # A bounced note never arrived, so a resend to another published address is not a second contact (CLAUDE.md, Dec 28, 2026).
    bands = collections.Counter(e.get("slug") or e.get("band", "").lower() for e in bn.get("sent", []) if e.get("status") != "bounced")
    for b, n in bands.items():
        if n > 1:
            problems.append(f"band {b} has {n} band notes (one note per band, ever)")

    # Band-note bounce rate (auditor, Dec 29, 2026): CLAUDE.md says more than 2 band-note bounces in a week means going
    # back to 4 a day, and nothing counted them (Symphony X Dec 28, Nile Dec 29 = 2 real bounces). A dead-inbox
    # auto-reply (Diamond Head, Dec 29) was delivered, so it is shown but not counted toward the limit.
    week_ago = (today - datetime.timedelta(days=6)).isoformat()
    bounced = [e for e in bn.get("sent", []) if e.get("status") == "bounced" and e.get("date", "") >= week_ago]
    hard = [e for e in bounced if "auto-reply" not in (e.get("bounce") or "").lower()]
    # The pace itself drops to 4 while 3+ real bounces sit in the last 7 days (auditor, Jan 1, 2027: the alarm stayed red
    # and the "under 8 a day" alarm kept asking for 8 at the same time, so no robot knew which number to follow).
    # Only a day ABOVE 4 while the drop is on is a PROBLEM; the drop itself is a NOTE with the date it ends.
    band_limit = LIMITS["band"]
    if len(hard) > 2:
        band_limit = 4
        _bd = sorted(e.get("date", "") for e in hard)
        third = _bd[2]  # the day the third real bounce came in: the drop starts the day after
        ends = (datetime.date.fromisoformat(_bd[-3]) + datetime.timedelta(days=7)).isoformat()
        notes.append(f"PACE: 4 band notes a day until {ends} ({len(hard)} real bounces in 7 days: {', '.join(e.get('band', '?') for e in hard)}); "
                     "prefer the band's own published address and re-read any label or management address on its own site the same day")
        over = collections.Counter(e.get("date") for e in bn.get("sent", []) if e.get("date", "") > third and e.get("status") != "bounced")
        for d, n in sorted(over.items()):
            if n > 4:
                problems.append(f"{d}: {n} band notes while the pace is 4 a day ({len(hard)} real bounces in 7 days)")
    elif bounced:
        notes.append(f"band-note bounces in 7 days: {len(hard)} real ({', '.join(e.get('band', '?') for e in hard) or 'none'}), {len(bounced) - len(hard)} dead-inbox auto-replies; at 3 real ones the pace drops to 4 a day")

    # Label/management/PR domain once a week (shared company domains only; free mail is per person).
    by_dom = collections.defaultdict(list)
    for r in rows:
        if "@" not in r[3] or r[7] != "email":
            continue
        dom = r[3].split("@", 1)[1]
        if dom in FREE:
            continue
        if r[1] == "band" and r[4] not in ("label", "management", "pr", "booking"):
            continue
        by_dom[dom].append(r)
    for dom, rs in by_dom.items():
        rs = sorted(rs, key=lambda x: x[0])
        for a, b in zip(rs, rs[1:]):
            try:
                gap = (datetime.date.fromisoformat(b[0]) - datetime.date.fromisoformat(a[0])).days
            except ValueError:
                continue
            if gap < 7 and (a[1] == "band" or b[1] == "band"):
                problems.append(f"{dom} written to twice within a week ({a[0]} {a[2]}, {b[0]} {b[2]}); labels and management once a week")

    # Daily limits, and days well under them.
    per = collections.Counter((r[0], r[1]) for r in rows if r[0] >= since.isoformat())
    for (d, lane), n in sorted(per.items()):
        if n > LIMITS[lane] and not (lane == "label" and d < "2026-12-29"):
            problems.append(f"{d}: {n} {lane} notes (limit {LIMITS[lane]})")
    waiting = len(bn.get("retry", [])) + len(bn.get("no_email", []))
    _done = {e.get("slug") for k in ("sent", "no_email", "retry") for e in bn.get(k, []) if isinstance(e, dict)}
    unwritten = sum(1 for f in os.listdir(os.path.join(ROOT, "bands")) if f.endswith(".html") and f[:-5] not in _done) \
        if os.path.isdir(os.path.join(ROOT, "bands")) else 0
    for d in sorted({r[0] for r in rows if r[0] >= (today - datetime.timedelta(days=3)).isoformat()}):
        # Delivered notes only (outreach auditor, Dec 29, 2026: 5 band notes plus 1 bounce counted as 6, so the
        # 5-of-8 day slipped under the alarm).
        n = sum(1 for e in bn.get("sent", []) if e.get("date") == d and e.get("status") != "bounced")
        # Measured against bands still unwritten, not only 'retry' (auditor, Dec 29, 2026: 'retry' held 4 bands with no
        # address for days, which kept this alarm on while 170+ band pages were still waiting for a first note).
        if n < band_limit - 2 and (bn.get("retry") or unwritten):
            notes.append(f"{d}: only {n} of {band_limit} band notes while {len(bn.get('retry', []))} 'retry' and {unwritten} unwritten bands wait")
        if d >= "2026-12-26" and per.get((d, "venue"), 0) < LIMITS["venue"] and len(mo.get("venue_queue", [])) > 10:
            notes.append(f"{d}: {per.get((d, 'venue'), 0)} of 3 venue notes with {len(mo['venue_queue'])} venues queued")
        # Media and festivals too (outreach auditor, Dec 28, 2026). Only days the media task ran at all.
        ran = any(per.get((d, k), 0) for k in ("media", "venue", "festival"))
        if ran and d >= "2026-12-28" and per.get((d, "media"), 0) < LIMITS["media"] and len(mo.get("targets", [])) > 10:
            notes.append(f"{d}: {per.get((d, 'media'), 0)} of 4 media notes with {len(mo['targets'])} targets on file")
        if ran and d >= "2026-12-28" and per.get((d, "festival"), 0) < LIMITS["festival"] and len(mo.get("festival_queue", [])) > 5:
            notes.append(f"{d}: {per.get((d, 'festival'), 0)} of 4 festival notes with {len(mo['festival_queue'])} festivals queued")

    # Rock lane (CLAUDE.md, Dec 28, 2026: up to 2 of the 8 band notes go to a rock band). Outreach auditor, Dec 29, 2026:
    # the lane was never used on Dec 28 or 29 while 100+ rock band pages waited and the metal notes stopped at 5.
    rock_dir = os.path.join(ROOT, "rock", "bands")
    if os.path.isdir(rock_dir):
        rock_pages = sum(1 for f in os.listdir(rock_dir) if f.endswith(".html"))
        recent = [str(today - datetime.timedelta(days=i)) for i in range(0, 2)]
        ran = [d for d in recent if any(e.get("date") == d for e in bn.get("sent", []))]
        rock = [e for e in bn.get("sent", []) if e.get("side") == "rock" and e.get("date") in recent]
        if len(ran) == 2 and not rock and rock_pages > 10:
            notes.append(f"rock lane unused on {', '.join(sorted(ran))} with {rock_pages} rock band pages (up to 2 rock notes a day)")

    # Festival queue run dry (outreach auditor, Jan 1, 2027): 0 festival notes went out Jan 1 and the short-day check
    # above stayed quiet because festival_queue held only 2 entries, both already tried with no address. Say so, so the
    # nightly world-shows task adds festivals with pages and the media task re-tries festivals whose retry_after has come.
    fq = mo.get("festival_queue", [])
    due = [v for v in mo.get("venue_skipped", []) + mo.get("venue_no_email", [])
           if isinstance(v, dict) and "festival" in str(v.get("venue", "")).lower() and (v.get("retry_after") or "9999") <= str(today)]
    if len(fq) < 5:
        notes.append(f"festival_queue nearly empty ({len(fq)} left): add festivals that have a page (metal-festivals/*.html) and "
                     f"no note yet; {len(due)} tried festivals have reached retry_after")

    # Venues already found to have no published email must leave venue_queue (outreach auditor, Dec 29, 2026: 12 such
    # venues sat at the top of the queue and each run spent its 10 tries on them again, so only 1-2 of 3 went out).
    qn = mo.get("queue_notes", {})
    clogged = [v for v in mo.get("venue_queue", []) if any(k.split(" | ")[0] == v.split(" | ")[0] and "no published" in str(t).lower() for k, t in qn.items())]
    if clogged:
        notes.append(f"{len(clogged)} venues with no published email still in venue_queue (move them to venue_no_email): {', '.join(c.split(' | ')[0] for c in clogged[:5])}")

    # Stay with the festivals (Heavy, Dec 28, 2026): follow-ups on time, never more than 3 emails without an answer.
    for e in mo.get("sent", []):
        if kind(e) != "festival":
            continue
        st, touches = e.get("status") or "sent", len(e.get("touches", [])) or 1
        if st in ("sent", "followed up") and touches > 3:
            problems.append(f"{e.get('outlet')} got {touches} emails without answering (3 is the most)")
        due = e.get("follow_up_after") if st == "sent" and touches == 1 else e.get("last_note_after") if st == "followed up" and touches == 2 else None
        if due and str(today - datetime.timedelta(days=3)) > max(due, "2027-01-04"):
            notes.append(f"{e.get('outlet')}: festival follow-up was due {due}")

    # Source named.
    for r in rows:
        if not r[5] and r[0] >= max(since.isoformat(), SOURCE_FROM):
            problems.append(f"{r[0]} {r[2]}: no source for {r[3]} (addresses must come from a published page)")

    # Bounced addresses never reused.
    # "wrong_contact" (the office says it doesn't represent the band) counts as dead too (outreach auditor, Dec 30, 2026).
    dead = {r[3]: r[0] for r in rows if r[6] in ("bounced", "wrong_contact")}
    # An address read off an auto-reply is not a published page: Diamond Head's manager's auto-reply gave a
    # new address on Dec 29 and that office said on Dec 30 it does not represent the band.
    for r in rows:
        if r[0] >= "2026-12-31" and "auto-reply" in (r[5] or "").lower() and "/contact" not in (r[5] or ""):
            problems.append(f"{r[0]} {r[2]}: address {r[3]} came from an auto-reply; confirm it on the band's own published page first")
    for r in rows:
        if r[3] in dead and r[0] > dead[r[3]]:
            problems.append(f"{r[3]} bounced on {dead[r[3]]} but was used again on {r[0]}")

    # Jinjer and Band of the Week.
    for e in bn.get("sent", []):
        if "jinjer" in (e.get("band", "") + e.get("slug", "")).lower() and not e.get("date", "").endswith("-01-11"):
            problems.append(f"Jinjer got a band note on {e.get('date')} (only Jan 11)")
    try:
        bow = load("band_of_week.json").get("weeks", [])
        sent = {e.get("slug"): e.get("date", "") for e in bn.get("sent", [])}
        for w in bow:
            tue = (datetime.date.fromisoformat(w["start"]) + datetime.timedelta(days=1)).isoformat()
            if w.get("slug") in sent and sent[w["slug"]] < tue and sent[w["slug"]] >= "2026-12-26" and w.get("early_note"):
                notes.append(f"{w.get('band')} (Band of the Week {w['start']}) got an early note on {sent[w['slug']]} (logged in early_note)")
            elif w.get("slug") in sent and sent[w["slug"]] < tue and sent[w["slug"]] >= "2026-12-26":
                problems.append(f"{w.get('band')} (Band of the Week {w['start']}) got its note on {sent[w['slug']]}, before {tue}")
        # The band-notes task reads band_notes.json, not band_of_week.json, so the reservation lives there too
        # (auditor, Dec 30, 2026: Enforced, Band of the Week Jan 18, got its first note Dec 30).
        res = {str(x.get("slug", "")).lower() for x in bn.get("reserved", []) if isinstance(x, dict)}
        for w in bow:
            if w.get("start", "") >= str(today - datetime.timedelta(days=7)) and not w.get("note_sent") and w.get("slug") not in res:
                problems.append(f"{w.get('band')} (Band of the Week {w['start']}) is not in 'reserved' in social/band_notes.json, so the band-notes task can't see it is held")
    except Exception as ex:
        notes.append(f"band_of_week.json not read ({ex})")

    # Guest pitches on hold (Heavy, Dec 22, 2026). Outreach auditor, Dec 31, 2026: two Dec 31 follow-ups
    # (KAMP, Blaze Radio) repeated the "Heavy as a guest" line of their Dec 21 first notes, because the
    # logged angle still said "Heavy as guest". An angle the robots will act on may never offer him.
    import re as _re
    guest = _re.compile(r"heavy as (a )?guest|guest to talk|i'?d (love|be glad) to come on", _re.I)
    neg = _re.compile(r"(never|no|not|hold)[^.]{0,40}(heavy as (a )?guest)", _re.I)
    for t in mo.get("targets", []):
        a = str(t.get("angle", ""))
        if guest.search(a) and not neg.search(a):
            problems.append(f"target {t.get('outlet')}: angle offers Heavy as a guest while guest pitches are on hold")
    for e in mo.get("sent", []):
        a = str(e.get("angle", ""))
        open_fu = e.get("status", "sent") in ("sent", "") and e.get("follow_up_after")
        if open_fu and guest.search(a) and not neg.search(a):
            problems.append(f"{e.get('outlet')}: follow-up due {e.get('follow_up_after')} but the logged angle still offers Heavy as a guest")

    for p in problems:
        print("PROBLEM: " + p)
    for n in notes:
        print("NOTE: " + n)
    if not problems:
        print(f"OK: {len(rows)} outreach log rows checked")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
