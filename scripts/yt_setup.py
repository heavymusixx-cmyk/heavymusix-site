"""YouTube and YouTube Music setup for HeavyMusix (owner, Dec 20, 2026: "Get me noticed on YouTube and YouTube music.
Do what it needs to be done to get views" ... "get yt set up right organized ... smaller playlist is fine but we have a
main player 24/7").

What it does (safe to run again; it only changes what is different):
  1. The 24/7 playlist HeavyMusix Radio (rotator/playlist.txt): sets a searchable title and description and keeps it
     public. It NEVER adds, removes or reorders songs there; the daily reshuffle robot owns the songs and order.
  2. The channel: description and keywords (no genre labels; worldwide; real music only).
  3. "HeavyMusix Radio: Fresh Adds", a small public playlist: the 20 newest songs added to HeavyMusix Radio
     (one per band), from rotator/playlist_items.json. Refreshed weekly by the "YouTube setup" workflow.
  4. Tries to put the 24/7 playlist and Fresh Adds on the channel's home page (YouTube may refuse this through the
     API; that is reported, never fatal).
Quota: about 300 units plus 50 per song changed in Fresh Adds. The workflow runs late Friday night Pacific, after the
day's reshuffle and Short, so it never takes quota the 24/7 playlist needs.
Sign-in: rotator/token.json written from the YT_TOKEN secret, the same as the reshuffle robot.
Writes social/youtube_setup.json with what it did."""
import json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "rotator"))
import playlist_rotator as R

SITE = "https://heavymusix.com"
MAIN_TITLE = "HeavyMusix Radio: Best Metal Songs, 24/7 Metal Playlist"
MAIN_DESC = (   # Dec 26, 2026: first lines say what people search for, and only name bands that are on the playlist
    "The best metal songs in one free playlist that never stops: Metallica, Slayer, Slipknot, Pantera, Megadeth, Gojira and hundreds more. "
    "Over 1,000 songs, a new running order every day, new songs added all the time.\n\n"
    "Save this playlist so it's there next time. Press Play, not Shuffle: our order keeps bands spaced out so you hear a "
    "different band every song.\n\n"
    "Free metal radio, news and shows in your city: " + SITE + "\n\n"
    "Real music only: every song is written and played by real people. No AI music, no hate.\n\n"
    "HeavyMusix: where every Band and MetalHead belongs.")
FRESH_TITLE = "HeavyMusix Radio: Fresh Adds"
REVIEW_TITLE = "PRIVATE: Heavy's Review (New Songs)"   # must match rotator/add_songs.py
REVIEW_DESC = ("PRIVATE, only Heavy sees this. New songs for Heavy to check, 3 a day. Add the keepers to the 24/7 "
               "playlist (HeavyMusix Radio: Best Metal Songs, 24/7 Metal Playlist) by hand; delete the rest here. Each song is sent here only once.")
FRESH_DESC = (
    "The 20 newest songs added to HeavyMusix Radio, one per band, updated every week. Hear them all, then keep going "
    "on the full 24/7 playlist: HeavyMusix Radio: Best Metal Songs, 24/7 Metal Playlist.\n\n"
    "Real music only. Free metal radio, news and shows in your city worldwide: " + SITE)
CHANNEL_DESC = (
    "Tired of searching for metal? HeavyMusix puts it all in one place: free 24/7 metal radio, metal news from around the world and metal shows in cities worldwide. "
    "Daily metal news and metal history Shorts, plus the HeavyMusix Radio playlist that never stops.\n\n"
    "Real music only (no AI music) and no hate. Where every Band and MetalHead belongs.\n\n"
    "Listen free and find your shows: " + SITE + "\n"
    "The week in metal, one free email every Tuesday: " + SITE + "/join")
KEYWORDS = 'HeavyMusix "metal radio" "metal news" "metal shows" "heavy metal" MetalHead "metal history" "new metal"'
FRESH_N = 20
# Heavy's personal playlists kept off the public channel (owner, Dec 20, 2026: "make it private").
MAKE_PRIVATE = []
RESTORE_PUBLIC = []   # one-time list; emptied after use so Heavy controls his own playlists


def home_sections(yt, main_id, fresh_id, apply, report):
    """The radio first on the channel's home page (Dec 26, 2026: people who tapped our name from a Short saw a promo and more
    Shorts, never the radio; the old check only asked whether a section existed anywhere, not where or whether it could show)."""
    try:
        secs = yt.channelSections().list(part="snippet,contentDetails", mine=True).execute().get("items", [])
        report["home_before"] = [[s["snippet"].get("type"), s["snippet"].get("position"), s["snippet"].get("title", ""),
                                  s.get("contentDetails", {}).get("playlists", [])] for s in secs]
        st = yt.playlists().list(part="snippet,status,contentDetails", id=",".join(p for p in (main_id, fresh_id) if p)).execute().get("items", [])
        report["home_playlists"] = [[p["id"], p["snippet"]["title"], p["status"]["privacyStatus"], p["contentDetails"]["itemCount"]] for p in st]
        want = [p for p in (main_id, fresh_id) if any(x["id"] == p and x["status"]["privacyStatus"] == "public" for x in st)]
        # A row that shows a playlist's SONGS never appeared on the public page (seen Dec 26, 2026: saved at spot 1, missing on the
        # page). A row of PLAYLISTS shows our own cover with our own title, so one tap starts the radio.
        good = [s for s in secs if s.get("contentDetails", {}).get("playlists", []) == want and s["snippet"].get("position") == 0
                and s["snippet"].get("type", "").lower() == "multipleplaylists"]
        if want and not good:
            if apply:
                for s in secs:
                    if set(s.get("contentDetails", {}).get("playlists", [])) & set(want):   # only our own old radio rows
                        yt.channelSections().delete(id=s["id"]).execute()
                yt.channelSections().insert(part="snippet,contentDetails", body={
                    "snippet": {"type": "multiplePlaylists", "position": 0, "title": "\u25b6 Listen now: free metal radio, 24/7"},
                    "contentDetails": {"playlists": want}}).execute()
            report["done"].append("home page: radio row at the top")
        if apply:
            secs = yt.channelSections().list(part="snippet,contentDetails", mine=True).execute().get("items", [])
            report["home_after"] = [[s["snippet"].get("type"), s["snippet"].get("position"), s.get("contentDetails", {}).get("playlists", [])] for s in secs]
    except Exception as e:
        report["errors"].append(f"home page: {str(e)[:300]}")


def fresh_songs():
    data = json.load(open(os.path.join(ROOT, "rotator", "playlist_items.json"), encoding="utf-8"))
    cat = {c["v"]: c for c in json.load(open(os.path.join(ROOT, "show", "catalog.json"), encoding="utf-8"))}
    ok = [s for s in data.get("songs", []) if s.get("privacy") == "public" and s.get("embeddable") and not s.get("age")
          and not s.get("blocked") and s.get("added")]
    ok.sort(key=lambda s: s["added"], reverse=True)
    out, bands = [], set()
    for s in ok:
        band = (cat.get(s["v"], {}).get("b") or s.get("c", "")).lower()
        if band in bands:
            continue
        bands.add(band); out.append(s["v"])
        if len(out) >= FRESH_N:
            break
    return out


def main():
    apply = "--apply" in sys.argv
    report = {"run_utc": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), "apply": apply, "done": [], "errors": []}
    yt = R.youtube_client(scheduled=True)
    main_id = R.extract_id(open(R.LINK_FILE).read())

    # 1. The 24/7 playlist: title, description, public. Songs untouched.
    try:
        p = yt.playlists().list(part="snippet,status", id=main_id).execute()["items"][0]
        sn, st = p["snippet"], p["status"]
        if sn.get("title") != MAIN_TITLE or sn.get("description") != MAIN_DESC or st.get("privacyStatus") != "public":
            body = {"id": main_id, "snippet": {"title": MAIN_TITLE, "description": MAIN_DESC,
                                               "defaultLanguage": sn.get("defaultLanguage", "en")},
                    "status": {"privacyStatus": "public"}}
            if apply:
                yt.playlists().update(part="snippet,status", body=body).execute()
            report["done"].append(f"24/7 playlist: title/description set (was '{sn.get('title')}')")
        else:
            report["done"].append("24/7 playlist already set")
    except Exception as e:
        report["errors"].append(f"24/7 playlist: {str(e)[:200]}")
    if "--main" in sys.argv:   # only the 24/7 playlist's name and description (51 units; the rest can cost 2,000)
        print(json.dumps(report, indent=1)); sys.exit(1 if report["errors"] else 0)

    # 2. Channel description and keywords.
    chan_id = None
    try:
        c = yt.channels().list(part="brandingSettings,id", mine=True).execute()["items"][0]
        chan_id = c["id"]
        ch = c.get("brandingSettings", {}).get("channel", {})
        if ch.get("description") != CHANNEL_DESC or ch.get("keywords") != KEYWORDS:
            ch.update({"description": CHANNEL_DESC, "keywords": KEYWORDS})
            if apply:
                yt.channels().update(part="brandingSettings",
                                     body={"id": chan_id, "brandingSettings": {"channel": ch}}).execute()
            report["done"].append("channel description and keywords set")
        else:
            report["done"].append("channel already set")
    except Exception as e:
        report["errors"].append(f"channel: {str(e)[:200]}")

    # 2b. Reach and safety settings the API allows (owner, Dec 20, 2026: "Make sure that we are reaching out"):
    # the channel is NOT made for kids (kids channels lose comments and reach) and its country is the United States.
    try:
        c = yt.channels().list(part="status,brandingSettings", mine=True).execute()["items"][0]
        report["made_for_kids"] = c.get("status", {}).get("madeForKids")
        report["self_declared_made_for_kids"] = c.get("status", {}).get("selfDeclaredMadeForKids")
        if c.get("status", {}).get("selfDeclaredMadeForKids") is not False:
            if apply:
                yt.channels().update(part="status", body={"id": c["id"], "status": {"selfDeclaredMadeForKids": False}}).execute()
            report["done"].append("channel set to not made for kids")
        ch = c.get("brandingSettings", {}).get("channel", {})
        report["country"] = ch.get("country")
        if ch.get("country") != "US":
            ch["country"] = "US"
            if apply:
                yt.channels().update(part="brandingSettings", body={"id": c["id"], "brandingSettings": {"channel": ch}}).execute()
            report["done"].append("channel country set to United States")
    except Exception as e:
        report["errors"].append(f"kids/country: {str(e)[:200]}")

    # 3. Fresh Adds playlist.
    fresh_id = None
    try:
        mine, tok = [], None
        while True:
            r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=tok).execute()
            mine += r["items"]; tok = r.get("nextPageToken")
            if not tok:
                break
        hit = [p for p in mine if p["snippet"]["title"] == FRESH_TITLE]
        if hit:
            fresh_id = hit[0]["id"]
        elif apply:
            fresh_id = yt.playlists().insert(part="snippet,status", body={
                "snippet": {"title": FRESH_TITLE, "description": FRESH_DESC, "defaultLanguage": "en"},
                "status": {"privacyStatus": "public"}}).execute()["id"]
            report["done"].append("Fresh Adds playlist created")
            import time; time.sleep(20)   # a brand-new playlist isn't readable for a few seconds
        want = fresh_songs()
        report["fresh_songs"] = want
        if fresh_id:
            try:
                have = R.fetch_items(yt, fresh_id)
            except Exception:
                have = []                                           # just created and not readable yet: start empty
            have_v = [h["snippet"]["resourceId"]["videoId"] for h in have]
            if have_v != want:
                if apply:
                    for h in have:                                  # simplest exact order: clear, then add in order
                        yt.playlistItems().delete(id=h["id"]).execute()
                    for v in want:
                        yt.playlistItems().insert(part="snippet", body={"snippet": {
                            "playlistId": fresh_id, "resourceId": {"kind": "youtube#video", "videoId": v}}}).execute()
                report["done"].append(f"Fresh Adds filled with {len(want)} songs")
            else:
                report["done"].append("Fresh Adds already current")
        report["fresh_playlist"] = f"https://music.youtube.com/playlist?list={fresh_id}" if fresh_id else ""
    except Exception as e:
        report["errors"].append(f"Fresh Adds: {str(e)[:200]}")

    # 3b. Personal playlists: private (songs untouched).
    try:
        for pl in mine:
            want = "private" if pl["snippet"]["title"] in MAKE_PRIVATE else ("public" if pl["snippet"]["title"] in RESTORE_PUBLIC else None)
            if want:
                st = yt.playlists().list(part="snippet,status", id=pl["id"]).execute()["items"][0]
                if st["status"].get("privacyStatus") != want:
                    if apply:
                        yt.playlists().update(part="snippet,status", body={"id": pl["id"],
                            "snippet": {"title": st["snippet"]["title"], "description": st["snippet"].get("description", "")},
                            "status": {"privacyStatus": want}}).execute()
                    report["done"].append(f"made {want}: {pl['snippet']['title']}")
    except Exception as e:
        report["errors"].append(f"make private: {str(e)[:200]}")

    # 3c. Public vs private at a glance (owner, Dec 23, 2026: "Is there a way it can be organized as public and
    # private?" after deleting songs from Fresh Adds by mistake). Heavy's review playlist (found by its id in
    # rotator/review_playlist.txt, so add_songs.py keeps working) gets a title that starts with PRIVATE and stays
    # private. Public playlists all start with "HeavyMusix Radio:".
    try:
        rid = open(os.path.join(ROOT, "rotator", "review_playlist.txt"), encoding="utf-8").read().strip()
        if rid:
            st = yt.playlists().list(part="snippet,status", id=rid).execute().get("items", [])
            if st:
                st = st[0]
                if st["snippet"]["title"] != REVIEW_TITLE or st["status"].get("privacyStatus") != "private":
                    if apply:
                        yt.playlists().update(part="snippet,status", body={"id": rid,
                            "snippet": {"title": REVIEW_TITLE, "description": REVIEW_DESC},
                            "status": {"privacyStatus": "private"}}).execute()
                    report["done"].append(f"review playlist renamed: {REVIEW_TITLE}")
                else:
                    report["done"].append("review playlist already labeled private")
    except Exception as e:
        report["errors"].append(f"review playlist label: {str(e)[:200]}")

    # 4. Channel home page.
    home_sections(yt, main_id, fresh_id, apply, report)

    report["main_playlist"] = f"https://music.youtube.com/playlist?list={main_id}"
    print(json.dumps(report, indent=1))
    if apply:
        json.dump(report, open(os.path.join(ROOT, "social", "youtube_setup.json"), "w"), indent=1)


def home_only(apply):
    """Just the channel's home page: about 100 units, so it can run any time without touching the day's uploads."""
    yt = R.youtube_client(scheduled=True)
    old = json.load(open(os.path.join(ROOT, "social", "youtube_setup.json"), encoding="utf-8"))
    main_id = R.extract_id(open(R.LINK_FILE).read())
    report = {"done": [], "errors": []}
    home_sections(yt, main_id, old.get("fresh_playlist", "").split("list=")[-1], apply, report)
    try:   # the channel's own words, so a change here doesn't wait for Friday
        c = yt.channels().list(part="brandingSettings", mine=True).execute()["items"][0]
        ch = c["brandingSettings"]["channel"]
        if apply and ch.get("description") != CHANNEL_DESC:
            ch.update({"description": CHANNEL_DESC, "keywords": KEYWORDS})
            yt.channels().update(part="brandingSettings", body={"id": c["id"], "brandingSettings": {"channel": ch}}).execute()
            report["done"].append("channel description updated")
    except Exception as e:
        report["errors"].append(f"channel description: {str(e)[:200]}")
    print(json.dumps(report, indent=1))
    old["home_page"] = report
    if apply:
        json.dump(old, open(os.path.join(ROOT, "social", "youtube_setup.json"), "w"), indent=1)


if __name__ == "__main__":
    home_only("--apply" in sys.argv) if "--home" in sys.argv else main()
