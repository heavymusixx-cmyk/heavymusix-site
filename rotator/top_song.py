#!/usr/bin/env python3
"""
HeavyMusix Radio: a famous song always opens the playlist (owner, Dec 22, 2026: "Yeah" to a heavy hitter on top
instead of a piano piece; the first song is what a new listener hears and the picture people see).

Runs after the daily reshuffle, and by itself from the "Top song" workflow. Picks one song from OPENERS (songs
Heavy already has on the playlist; nothing is ever added or removed) and moves it to spot 1: ONE YouTube change.
A different song each day. Only a song whose band is not already within the band rule's reach of spot 1
(counting the loop from the bottom) is used; if today's top song is already an opener, nothing changes.

Usage:  python rotator/top_song.py            preview
        python rotator/top_song.py --apply    really move it
"""
import datetime, os, sys
import playlist_rotator as R

OPENERS = [  # video id, band and song (for people reading this)
    ("Z3LRHlUDClk", "Metallica - Master of Puppets"),
    ("sYXz3vZvtL8", "Iron Maiden - The Number of the Beast"),
    ("Gy3BOmvLf2w", "Slayer - Raining Blood"),
    ("4s1gBIVOTtk", "Judas Priest - Painkiller"),
    ("ADu6Va8y3QU", "Dio - Holy Diver"),
    ("WdoXZf-FZyA", "Megadeth - Symphony Of Destruction"),
    ("w6J8wVYEhfE", "Lamb Of God - Redneck"),
    ("B2lmOei7qfk", "Slipknot - Duality"),
    ("zgychWIo6UA", "Gojira - Stranded"),
    ("a_ITtP033RI", "Metallica - Battery"),
    ("wBzFgGn8g2Y", "Iron Maiden - 2 Minutes to Midnight"),
    ("hVJ4rYjUgX4", "Slayer - Seasons In The Abyss"),
    ("sI_PQZvz5js", "Exodus - The Toxic Waltz"),
    ("bexwj3gTiBg", "Dio - We Rock"),
]


def choose(playable, day):
    """The song to move to spot 1, or None when an opener is already there or none fits.
    `playable` = the playlist in order; `day` = a number that goes up by 1 every day (rotates the list)."""
    ids = [v for v, _ in OPENERS]
    if not playable or playable[0].video_id in ids:
        return None
    gaps, _ = R.band_gaps(playable, R.RULE)
    where = {}
    for i, s in enumerate(playable):
        where.setdefault(s.video_id, i)
    for k in range(len(ids)):
        i = where.get(ids[(day + k) % len(ids)])
        if i is None:
            continue
        order = [playable[i]] + playable[:i] + playable[i + 1:]
        if R._ok_at(order, 0, gaps) and R.rule_report(order)["avoidable"] <= R.rule_report(playable)["avoidable"]:
            return playable[i]
    return None


def main():
    apply = "--apply" in sys.argv
    pl = R.extract_id(open(R.LINK_FILE, encoding="utf-8-sig").readline())
    yt = R.youtube_client(True)
    if not R.owner_check(yt, pl)[2]:
        sys.exit("The signed-in channel does not own the playlist, so nothing was changed.")
    songs, raw = R.to_songs(R.fetch_items(yt, pl))
    playable = [s for s in songs if s.playable]
    print("On top now:", playable[0].artist, "-", playable[0].title)
    s = choose(playable, datetime.date.today().toordinal())
    if not s:
        print("No change needed (a famous opener is already on top, or none fits the band rule today).")
        return
    print("Moving to the top:", s.artist, "-", s.title, "" if apply else "(preview)")
    made, why = R.do_single_moves(yt, pl, raw, [(s, 0)], apply)
    if apply:
        if not made:
            sys.exit("The move did not go through: " + str(why))
        top = yt.playlistItems().list(part="snippet", playlistId=pl, maxResults=5).execute()["items"]
        print("Top 5 now:", *[t["snippet"]["title"] for t in top], sep="\n   ")
        if top[0]["id"] != s.id:
            print("::warning::YouTube has not shown the new top song yet.")


if __name__ == "__main__":
    main()
