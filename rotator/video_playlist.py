#!/usr/bin/env python3
"""
HeavyMusix: a second, UNLISTED playlist made only of official music videos of songs Heavy already has on
HeavyMusix Radio (owner, Dec 22, 2026: "can't you just fix"). Why: listeners who aren't signed in to YouTube
can't see or play most of the main playlist, because its songs are the audio-only "- Topic" versions.
Never touches HeavyMusix Radio. Adds nothing new: every pair below is (song on the radio, its official video
from show/videos.json). Safe to run again: it only adds what is missing. About 50 units per song.

Usage:  python rotator/video_playlist.py [--apply]
"""
import json, os, sys
import playlist_rotator as R

FILE = os.path.join(R.HERE, "video_playlist.txt")
TITLE = "HeavyMusix Radio: Official Metal Videos"
DESC = ("Official metal videos from HeavyMusix Radio. Real music only.\n\n"
        "Free 24/7 metal radio, metal news and metal shows worldwide: https://heavymusix.com\n\n"
        "Where every Band and MetalHead belongs.")
SONGS = [  # the song's id on HeavyMusix Radio
    "4s1gBIVOTtk", "sYXz3vZvtL8", "ADu6Va8y3QU", "B2lmOei7qfk", "WdoXZf-FZyA", "hVJ4rYjUgX4", "w6J8wVYEhfE",
    "zgychWIo6UA", "u1lJV0W83LQ", "UObs94oZRUU", "OqdCnNUrKjY", "lAy6Tc1u1rI", "2-a0LgKC99o", "3iIQoPWm8ho",
    "75rhSf6ORGg", "GrnRheIqUqc", "F_t06tUFI_A", "rlPOGaeTwjE", "Z-pFNdFtORA", "oIvj-uYq9So", "1DtDTj_4D_Q",
    "ea5CNoYjiYY", "A3bIRQetoSo", "zRtui-xskhc", "EvvBi6AHZ20",
]


def pairs():
    v = json.load(open(os.path.join(R.HERE, "..", "show", "videos.json"), encoding="utf-8"))
    v = v.get("videos", v)
    return [(s, (v.get(s) or {}).get("mv")) for s in SONGS]


def main():
    apply = "--apply" in sys.argv
    want = [mv for _, mv in pairs() if mv]
    yt = R.youtube_client(True)
    if not R.owner_check(yt, R.extract_id(open(R.LINK_FILE, encoding="utf-8-sig").readline()))[2]:
        sys.exit("Not signed in as HeavyMusix, so nothing was made.")
    good = []
    info = {x["id"]: x for x in yt.videos().list(part="snippet,status,contentDetails", id=",".join(want)).execute()["items"]}
    for mv in want:
        x = info.get(mv)
        rr = ((x or {}).get("contentDetails") or {}).get("regionRestriction") or {}
        ok = x and x["status"].get("privacyStatus") == "public" and "US" not in rr.get("blocked", []) \
            and ("allowed" not in rr or "US" in rr["allowed"]) and not x["snippet"]["channelTitle"].endswith("- Topic") \
            and (x["contentDetails"].get("contentRating") or {}).get("ytRating") != "ytAgeRestricted"
        print("OK  " if ok else "SKIP", mv, x and x["snippet"]["channelTitle"], "|", x and x["snippet"]["title"])
        if ok:
            good.append(mv)
    if not apply:
        return
    pid = open(FILE).read().strip() if os.path.exists(FILE) else ""
    if not pid:
        pid = yt.playlists().insert(part="snippet,status", body={
            "snippet": {"title": TITLE, "description": DESC}, "status": {"privacyStatus": "unlisted"}}).execute()["id"]
        open(FILE, "w").write(pid + "\n")
    have = {i["snippet"]["resourceId"]["videoId"] for i in R.fetch_items(yt, pid)}
    n = 0
    for mv in good:
        if mv in have:
            continue
        try:
            R._retry(lambda: yt.playlistItems().insert(part="snippet", body={"snippet": {
                "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": mv}}}).execute())
            n += 1
        except Exception as e:
            print("::warning::Stopped or skipped:", mv, str(e)[:200])
            if "quota" in str(e).lower():
                break
    print(f"Added {n}. https://www.youtube.com/playlist?list={pid}")


if __name__ == "__main__":
    main()
