"""How long words stay on screen in every video we make (Heavy, Jan 1, 2027: "Make sure videos/posts give a reader enough time to read
everything. Sometimes I think its too fast based on the content"). Until then every story video was 12 seconds whatever it said, and the
last slide (logo, slogan, FOLLOW, heavymusix.com) was up for 1.7 seconds. Now the words set the length: an easy pace for someone reading
for the first time on a phone, plus a moment to notice that something new appeared. Used by make_reel.py and make_clip_hook.py.The clip carries its own timing (tag()), and video_check.py refuses to post any clip whose words are up too short, or that has no timing."""
import json
PACE = 2.7       # words a second for a fact
HEAD_PACE = 3.2  # big headline, which also stays up after the facts arrive
NOTICE = 0.7     # time to see that something new came up
END_CARD = 4.5   # last slide: logo, slogan, follow, address


def words(text):
    return len((text or "").split())


def fact(text):
    """Seconds a fact needs before the next thing appears."""
    return max(2.4, NOTICE + words(text) / PACE)


def headline(text):
    """Seconds the headline is alone before the first fact."""
    return max(1.8, 0.4 + words(text) / HEAD_PACE)


def plan(head, facts):
    """(start second of each fact, second the last slide starts, total seconds)."""
    t, at = headline(head), []
    for f in facts:
        at.append(round(t, 2))
        t += fact(f)
    t = max(t, 7.5)
    return at, round(t, 2), round(t + END_CARD, 1)


END_WORDS = "HeavyMusix slogan follow address"


def tag(head, facts):
    """What is on screen from when to when, written inside the finished video so the checker can hold us to it."""
    at, end, total = plan(head, facts)
    return "HMXTIME:" + json.dumps([["headline", head, 0, end]] + [["fact", f, a, b] for f, a, b in zip(facts, at, at[1:] + [end])] + [["last slide", END_WORDS, end, total]])


def starts(comment):
    """Second each part comes up, from the timing inside the clip."""
    return [r[2] for r in json.loads(comment[8:])] if comment.startswith("HMXTIME:") else []


def too_fast(comment, secs):
    """Checked on the finished file, with its own numbers so a changed pace above can't quietly pass: list of plain sentences."""
    if not comment.startswith("HMXTIME:"):
        return ["nobody timed how long its words stay up (remake it with make_reel.py or make_clip_hook.py)"]
    rows, out = json.loads(comment[8:]), []
    for kind, text, a, b in rows:
        need = 4.0 if kind == "last slide" else max(2.2, 0.5 + words(text) / 3.0)
        if b - a < need - 0.05:
            out.append(f"too fast to read: {kind} '{text[:40]}' is up {b - a:.1f} s and needs {need:.1f} s")
    if abs(rows[-1][3] - secs) > 0.6:
        out.append(f"the video is {secs:.1f} s but its words were timed for {rows[-1][3]:.1f} s")
    first = [r for r in rows if r[0] == "fact"]
    if first and first[0][2] < min(1.8, 0.3 + words(rows[0][1]) / 3.5) - 0.05:
        out.append("the first fact arrives before the headline can be read")
    return out
