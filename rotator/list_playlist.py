"""
HeavyMusix: lists every song in HeavyMusix Radio exactly as the signed-in owner sees it. Read-only: never
changes the playlist. Writes rotator/playlist_items.json for the site (scripts/show.py).

Why (owner, Dec 18, 2026: "Anything I add on my playlist should be on the radio"): the site's own reader sees
the playlist like a visitor who is not signed in, and YouTube hides some songs there (for example its
music-only "- Topic" versions). Those songs still play on other websites, so the site needs the owner's view.

Sign-in: the YT_TOKEN secret (environment variable) or rotator/token.json. Costs about 40 of YouTube's
10,000 daily units (one unit per 50 songs, twice).

Usage:  python rotator/list_playlist.py [--out FILE]   (the Radio Show builder writes a fresh copy to a temp file each run)
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "playlist_items.json")
SCOPES = ["https://www.googleapis.com/auth/youtube"]


def client():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    raw = os.environ.get("YT_TOKEN", "").strip()
    if raw.startswith("{"):
        info = json.loads(raw)
    else:
        info = json.load(open(os.path.join(HERE, "token.json")))
    creds = Credentials.from_authorized_user_info(info, SCOPES)
    creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def main():
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else OUT
    yt = client()
    pl = open(os.path.join(HERE, "playlist.txt")).read().split("list=")[1].split("&")[0].strip()
    rows, tok = [], None
    while True:
        r = yt.playlistItems().list(part="snippet,status", playlistId=pl, maxResults=50, pageToken=tok).execute()
        for it in r["items"]:
            sn = it["snippet"]
            rows.append({"v": sn.get("resourceId", {}).get("videoId", ""), "t": sn.get("title", ""),
                         "c": sn.get("videoOwnerChannelTitle", ""), "added": sn.get("publishedAt", "")[:10]})
        tok = r.get("nextPageToken")
        if not tok:
            break
    info, region = {}, {}
    ids = [x["v"] for x in rows if x["v"]]
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="status,contentDetails", id=",".join(ids[i:i + 50])).execute().get("items", []):
            st, cd = v.get("status", {}), v.get("contentDetails", {})
            rr = cd.get("regionRestriction") or {}
            info[v["id"]] = {"privacy": st.get("privacyStatus", ""), "embeddable": st.get("embeddable", False),
                             "age": (cd.get("contentRating") or {}).get("ytRating") == "ytAgeRestricted",
                             "us_ok": "US" not in rr.get("blocked", []) and ("allowed" not in rr or "US" in rr["allowed"])}
            region[v["id"]] = rr
    for x in rows:
        x.update(info.get(x["v"], {"gone": True}))
    # playable on heavymusix.com: still there, not private, allowed on other sites, not age-locked, plays in the US
    for x in rows:
        x["site_ok"] = bool(not x.get("gone") and x.get("privacy") in ("public", "unlisted") and x.get("embeddable")
                            and not x.get("age") and x.get("us_ok"))
    data = {"checked_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M"), "songs": rows}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=0, ensure_ascii=False)
    print(f"Playlist as the owner sees it: {len(rows)} songs, {sum(x['site_ok'] for x in rows)} can play on the site.")
    # can fans outside the US play it? (Dec 26, 2026: a signed-out browser on a foreign or data-center server saw no songs)
    for cc in ("US", "CA", "GB", "IE", "DE", "FR", "SE", "FI", "CZ", "PT", "ES", "BR", "MX", "CR", "AU", "JP", "IN"):
        n = sum(1 for x in rows if x["v"] in region and cc not in region[x["v"]].get("blocked", [])
                and ("allowed" not in region[x["v"]] or cc in region[x["v"]]["allowed"]))
        print(f"   Plays in {cc}: {n} of {len(rows)}")
    for x in rows:
        if not x["site_ok"]:
            why = ("removed" if x.get("gone") else "private" if x.get("privacy") == "private" else
                   "not allowed on other sites" if not x.get("embeddable") else "age-restricted" if x.get("age") else "blocked in the US")
            print(f"   Can't play on the site ({why}): {x['c']} - {x['t']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.exit(f"Could not list the playlist: {str(e)[:300]}")
