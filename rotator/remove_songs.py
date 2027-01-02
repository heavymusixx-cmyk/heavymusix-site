"""
Removes songs the owner asked to take OFF the HeavyMusix Radio playlist, and keeps them off.

rotator/remove_queue.json lists them: {"songs": [{"band", "song", "v" (video id), "status"}]}.
No doubles (Heavy, Jan 2, 2027: "No duplicate"): queue_doubles() also lists, every run, the extra upload of any song that is
on the radio twice: same band, same title, lengths within 20 seconds. The copy that was on the radio first stays. Live
versions have their own title, so they are kept. Test: python3 rotator/remove_songs.py --test

"pending" songs are deleted from the main playlist (every copy of that video), then marked
"removed". Removed songs stay in this file on purpose: add_songs.py and the weekly song scout
read it and never add them back. Writes how many YouTube changes it made (50 units each) to
removed_today.txt so the reshuffle budget shrinks to stay inside YouTube's daily limit.

Usage:  python remove_songs.py --apply      (without --apply it only shows what it would do)
"""
import argparse, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join(HERE, "remove_queue.json")
COUNT = os.path.join(HERE, "removed_today.txt")
sys.path.insert(0, HERE)


DOUBLES_MAX = 15   # safety: more than this at once means something is wrong with the data, so nothing is queued


def find_doubles(catalog, added, order, gone, pinned=()):
    """Extra copies to take off: [(extra song, kept video id)]. Songs already off ("gone") are left out first."""
    groups = {}
    for s in catalog:
        if s.get("v") and s.get("b") and s.get("t") and s["v"] not in gone:
            groups.setdefault((s["b"], s["t"].strip().lower()), {})[s["v"]] = s
    out = []
    for g in groups.values():
        if len(g) < 2:
            continue
        # Heavy's own opening pick first, then the one added first, then the higher one in the playlist
        g = sorted(g.values(), key=lambda s: (s["v"] not in pinned, added.get(s["v"]) or "9999", order.get(s["v"], 10**6)))
        for s in g[1:]:
            if abs((s.get("d") or 0) - (g[0].get("d") or 0)) <= 20:
                out.append((s, g[0]["v"]))
    return out


def queue_doubles(data):
    def load(*path):
        with open(os.path.join(HERE, *path), encoding="utf-8") as f:
            return json.load(f)
    try:
        cat = load("..", "show", "catalog.json")
        cat = cat if isinstance(cat, list) else cat.get("songs", [])
        pl = load("playlist_items.json")
        pl = pl if isinstance(pl, list) else (pl.get("items") or pl.get("songs") or [])
        pinned = {n.get("v") for n in load("top_song.json").get("next", [])}
    except (OSError, ValueError, AttributeError) as e:
        print("   double song check skipped:", str(e)[:120])
        return 0
    gone = {s.get("v") for s in data["songs"] if s.get("status") != "cancelled"}
    extra = find_doubles(cat, {x["v"]: x.get("added") for x in pl}, {x["v"]: i for i, x in enumerate(pl)}, gone, pinned)
    if len(extra) > DOUBLES_MAX:
        print(f"   {len(extra)} doubles found, more than {DOUBLES_MAX}: nothing queued, look at show/catalog.json first.")
        return 0
    for s, keep in extra:
        data["songs"].append({"band": s.get("n"), "song": s["t"], "v": s["v"], "status": "pending",
                              "asked": datetime.date.today().isoformat(), "kept": keep,
                              "why": "Second upload of a song already on the radio (Heavy: no duplicates). The other copy stays."})
        print(f"   double: {s.get('n')} - {s['t']} ({s['v']} comes off, {keep} stays)")
    return len(extra)


def test():
    S = lambda v, t, d, b="x": {"v": v, "t": t, "d": d, "b": b, "n": b}
    cat = [S("a", "Song", 200), S("b", "song", 205), S("c", "Song (Live)", 210), S("d", "Song", 300), S("e", "Song", 200, "y")]
    got = find_doubles(cat, {"a": "2026-12-02", "b": "2026-12-01"}, {}, set())
    assert [(s["v"], k) for s, k in got] == [("a", "b")], got                      # first added stays; live, long and other band stay
    assert not find_doubles(cat, {}, {}, {"a"}), "a copy already off must not take the last one off"
    assert [s["v"] for s, _ in find_doubles(cat, {"b": "2026-12-01"}, {}, set(), {"a"})] == ["b"]   # Heavy's pick stays
    print("double song test: all good")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--queue-only", action="store_true", help="list the doubles in the queue, touch nothing on YouTube")
    a = ap.parse_args()
    if a.test:
        return test()
    open(COUNT, "w").write("0")
    data = json.load(open(QUEUE, encoding="utf-8")) if os.path.exists(QUEUE) else {"songs": []}
    found = queue_doubles(data)
    if found and (a.apply or a.queue_only):   # saved first, so a YouTube limit never loses them
        json.dump(data, open(QUEUE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if a.queue_only:
        return
    todo = [s for s in data["songs"] if s.get("status") == "pending"]
    if not todo:
        print("No songs waiting to be removed.")
        return
    import playlist_rotator as R
    yt = R.youtube_client(scheduled=True)
    main_id = R.extract_id(open(R.LINK_FILE, encoding="utf-8-sig").read())
    in_main = {}
    try:
        for it in R.fetch_items(yt, main_id):
            v = it.get("snippet", {}).get("resourceId", {}).get("videoId")
            in_main.setdefault(v, []).append(it["id"])
    except Exception as e:
        if "quota" not in str(e).lower():
            raise
        # YouTube's daily limit is used up: nothing changed, the songs stay "pending" and come off
        # at the next run after the limit resets (midnight Pacific; this workflow's 08:10 UTC run).
        print(f"YouTube's daily limit reached before reading the playlist; {len(todo)} song(s) still waiting, retried after the reset.")
        return
    changes = 0
    for s in todo:
        try:
            items = in_main.get(s["v"], [])
            for item_id in items:
                if not a.apply:
                    print(f"   would remove: {s['band']} - {s['song']}")
                    continue
                yt.playlistItems().delete(id=item_id).execute()
                changes += 1
            if a.apply:
                s["status"] = "removed"
                print(f"   removed: {s['band']} - {s['song']}" + ("" if items else " (was already off the playlist)"))
        except Exception as e:
            msg = str(e)
            print(f"   could not remove {s['band']} - {s['song']}: {msg[:160]}")
            if "quota" in msg.lower():
                print("   YouTube's daily limit reached; the rest come off tomorrow.")
                break
    open(COUNT, "w").write(str(changes))
    if a.apply:
        json.dump(data, open(QUEUE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    left = sum(1 for s in data["songs"] if s.get("status") == "pending")
    print(f"Removed: {changes} YouTube changes today; {left} song(s) still waiting.")


if __name__ == "__main__":
    main()
