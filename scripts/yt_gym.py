"""HeavyMusix Radio: Metal Workout Songs, a public playlist built only from songs already on HeavyMusix Radio (show/gym.json).
Why (Dec 26, 2026): people search "metal workout playlist" and gyms fill up in January; a private person's list sits at the top
of that search. Safe to run again: it only adds what is missing, so a run stopped by YouTube's daily limit finishes next time.
Official music videos are used where we have a checked one (they carry the band's picture), the song itself otherwise."""
import json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rotator"))
import playlist_rotator as R
F = os.path.join(ROOT, "show", "gym.json")
TITLE = "HeavyMusix Radio: Metal Workout Songs, Gym Playlist"
d = json.load(open(F, encoding="utf-8"))
bands = list(dict.fromkeys(s["b"] for s in d["songs"]))
DESC = (f"Metal for the gym: {len(d['songs'])} heavy, fast songs to lift, run and train to. {', '.join(bands[:8])} and more.\n\n"
        "Save this playlist so it's there for your next workout.\n\n"
        "Want metal all day? HeavyMusix Radio is free, 24/7, no sign-up: https://heavymusix.com/gym\n\n"
        "Real music only: every song is written and played by real people.")
yt = R.youtube_client(scheduled=True)
pid = d.get("playlist")
if not pid:
    tok = None
    while True:
        r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
        pid = pid or next((p["id"] for p in r["items"] if p["snippet"]["title"] == TITLE), "")
        tok = r.get("nextPageToken")
        if pid or not tok:
            break
if not pid:
    pid = yt.playlists().insert(part="snippet,status", body={"snippet": {"title": TITLE, "description": DESC, "defaultLanguage": "en"},
                                                             "status": {"privacyStatus": "public"}}).execute()["id"]
    time.sleep(20)
d["playlist"] = pid
json.dump(d, open(F, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
try:
    have = {h["snippet"]["resourceId"]["videoId"] for h in R.fetch_items(yt, pid)}
except Exception:
    have = set()
try:   # keep the name and text in step with the songs; take off songs that left the radio (Dec 27, 2026)
    p = yt.playlists().list(part="snippet,status", id=pid).execute()["items"][0]
    if p["snippet"].get("description") != DESC or p["snippet"]["title"] != TITLE:
        yt.playlists().update(part="snippet,status", body={"id": pid, "snippet": {"title": TITLE, "description": DESC, "defaultLanguage": "en"}, "status": {"privacyStatus": "public"}}).execute()
    for h in R.fetch_items(yt, pid):
        if h["snippet"]["resourceId"]["videoId"] in set(d.get("gone", [])):
            yt.playlistItems().delete(id=h["id"]).execute()
except Exception as e:
    print("Tidy-up not finished:", str(e)[:150])
added, bad = 0, []
for s in d["songs"]:
    v = s["mv"] or s["v"]
    if v in have or s["v"] in have:
        continue
    try:
        yt.playlistItems().insert(part="snippet", body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": v}}}).execute()
        added += 1
    except Exception as e:
        if "quota" in str(e).lower():
            print("Stopped by YouTube's daily limit; run again tomorrow."); break
        bad.append((s["b"], s["t"], str(e)[:120]))
print(f"Playlist {pid}: {added} added, {len(have)} already there, {len(d['songs'])} wanted. Problems: {bad}")
