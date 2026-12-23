"""
Owner-ordered adds to HeavyMusix Radio (owner, Dec 23, 2026: "I'm overwriting right now. Find the most people like
by them. Add to playlist and add to the page."). Robots never add songs to the radio on their own; this runs ONLY
when Heavy orders it for a named band, through the "Owner: add band's top songs" workflow.

How it finds the songs: one of the band's songs already on the radio (--seed video id) gives the band's official
YouTube Music artist channel, so a different band with the same name can't slip in. The artist page lists the
band's songs in YouTube Music's own popularity order; the top --count songs not already on the radio are added.
Without --apply it only prints what it would add.

Usage: python rotator/owner_add.py --seed <videoId> --count 2 [--apply]
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", required=True)
    ap.add_argument("--count", type=int, default=2)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--after", default="", help="put the band's No. 1 song right after this band's first song in the list")
    a = ap.parse_args()
    from ytmusicapi import YTMusic
    ym = YTMusic()
    seed = ym.get_watch_playlist(videoId=a.seed, limit=1)["tracks"][0]
    art = [x for x in seed.get("artists", []) if x.get("id")][0]
    channel, band = art["id"], art["name"]
    print(f"Seed: {seed.get('title')} by {band} (artist {channel})")
    artist = ym.get_artist(channel)
    print(f"Artist page: {artist.get('name')}  subscribers: {artist.get('subscribers')}  monthly listeners: {artist.get('monthlyListeners')}")
    sec = artist.get("songs") or {}
    songs = sec.get("results", [])
    if a.count > len(songs) and sec.get("browseId"):   # the full "Songs" list, still in popularity order
        try:
            songs = ym.get_playlist(sec["browseId"], limit=200).get("tracks", []) or songs
        except Exception as e:
            print("Full song list not available, using the top songs:", e)
    print("Top songs on YouTube Music (YouTube's popularity order):")
    for i, s in enumerate(songs, 1):
        print(f"  {i}. {s.get('title')} | album: {(s.get('album') or {}).get('name')} | plays: {s.get('views') or s.get('plays')} | {s.get('videoId')}")
    import playlist_rotator as R
    yt = R.youtube_client(scheduled=True)
    main_id = R.extract_id(open(R.LINK_FILE).read())
    have = {it.get("snippet", {}).get("resourceId", {}).get("videoId") for it in R.fetch_items(yt, main_id)}
    import re
    base = lambda t: re.sub(r"\s*\((feat|ft)\.?[^)]*\)", "", t or "", flags=re.I).strip().lower()
    seen = {base(s.get("title")) for s in songs if s.get("videoId") in have}
    picks = []
    for s in songs:   # one version of each song (a single and its album cut count as one)
        if s.get("videoId") and s["videoId"] not in have and base(s.get("title")) not in seen:
            picks.append(s); seen.add(base(s.get("title")))
    picks = picks[:a.count]
    added = []
    for s in picks:
        if not a.apply:
            print(f"WOULD ADD: {band} - {s['title']} ({s['videoId']})")
            continue
        yt.playlistItems().insert(part="snippet", body={"snippet": {
            "playlistId": main_id, "resourceId": {"kind": "youtube#video", "videoId": s["videoId"]}}}).execute()
        added.append({"band": band, "song": s["title"], "videoId": s["videoId"]})
        print(f"ADDED to HeavyMusix Radio: {band} - {s['title']} ({s['videoId']})")
    if a.after and songs and a.apply:
        top = songs[0].get("videoId")
        items = R.fetch_items(yt, main_id)
        me = next((it for it in items if it["snippet"]["resourceId"].get("videoId") == top), None)
        rest = [it for it in items if it is not me]
        want = a.after.lower()
        idx = next((i for i, it in enumerate(rest) if want in (it["snippet"].get("videoOwnerChannelTitle", "") + " " + it["snippet"].get("title", "")).lower()), None)
        if me and idx is not None:
            sn = me["snippet"]
            yt.playlistItems().update(part="snippet", body={"id": me["id"], "snippet": {"playlistId": main_id,
                "resourceId": sn["resourceId"], "position": idx + 1}}).execute()
            after = rest[idx]["snippet"]
            print(f"MOVED: {band} - {sn.get('title')} now plays right after {after.get('videoOwnerChannelTitle','')} - {after.get('title')} (spot {idx + 2})")
        else:
            print(f"Could not place the No. 1 song after {a.after} (song found: {bool(me)}, {a.after} found: {idx is not None})")
    if added:
        log = os.path.join(HERE, "owner_adds.json")
        hist = json.load(open(log, encoding="utf-8")) if os.path.exists(log) else []
        import datetime
        hist[:0] = [{**x, "date": datetime.date.today().isoformat(), "by": "owner order"} for x in added]
        json.dump(hist, open(log, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
