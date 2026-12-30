"""The song's name on screen for the whole clip (Heavy, Dec 29, 2026: "Yes"). A fan asked "Que tema es este" (what song is this?) on
the Cozy Powell Short: the credit was tiny, up for under 2 seconds, and the screen named other bands. Used by make_reel.py and make_clip_hook.py."""
import re


def label(credit):
    """'Music: "Dark Wrath" by David J. Barrios, CC BY 4.0' -> 'Dark Wrath · David J. Barrios' ('' when there is no credit)."""
    m = re.search(r'"(.+?)" by (.+?)(?:, CC\b.*)?$', credit or "")
    return f"{m.group(1)} \u00b7 {m.group(2)}" if m else re.sub(r"^Music:\s*", "", credit or "")


def draw(d, cx, y, credit, font_of, fill, size=34, width=740):
    """A small music note and the song's name, centered on (cx, y), never wider than width."""
    text = label(credit)
    if not text:
        return
    while size > 22 and d.textlength(text, font=font_of(size)) + size * 1.1 > width:
        size -= 2
    f, note = font_of(size), size * 1.1
    x = cx - (d.textlength(text, font=f) + note) / 2
    s = size / 34   # the note is drawn: our fonts have no music note in them
    d.ellipse([x, y + 4 * s, x + 14 * s, y + 15 * s], fill=fill)
    d.rectangle([x + 11 * s, y - 15 * s, x + 14 * s, y + 9 * s], fill=fill)
    d.polygon([(x + 14 * s, y - 15 * s), (x + 24 * s, y - 5 * s), (x + 24 * s, y + 2 * s), (x + 14 * s, y - 6 * s)], fill=fill)
    d.text((x + note, y), text, font=f, fill=fill, anchor="lm")
