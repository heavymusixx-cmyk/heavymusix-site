"""Simple cartoon cast for the Band Survival Kit videos (owner, Dec 7, 2026: option 2, characters act out each lesson).
Drawn in code with Pillow (flat shapes), so it is free and automatic. These drawings never go on merch.
The band is Overdue Notice (Series Bible): Vic Venom (singer, sunglasses), Stax Steel (lead guitar, gear addict),
Ledger Lux (bass, reads the fine print), Bash Brewsky (drums, big beard), Spare Parts (new guy, price tag on his guitar),
plus side characters: the venue manager and the promoter."""
import math
from PIL import ImageDraw, ImageFont

SKIN = [(236, 188, 150), (198, 140, 100), (150, 100, 70), (232, 196, 170), (176, 120, 86)]
CAST = {
    "vic":     {"name": "Vic Venom",    "skin": SKIN[0], "hair": (20, 20, 22),   "shirt": (150, 20, 28),  "pants": (25, 25, 30), "prop": "mic",     "shades": True},
    "stax":    {"name": "Stax Steel",   "skin": SKIN[3], "hair": (235, 205, 90), "shirt": (230, 230, 225), "pants": (40, 50, 80), "prop": "guitar",  "spiky": True},
    "ledger":  {"name": "Ledger Lux",   "skin": SKIN[1], "hair": (60, 38, 24),   "shirt": (40, 110, 70),  "pants": (30, 30, 35), "prop": "bass",    "glasses": True},
    "bash":    {"name": "Bash Brewsky", "skin": SKIN[4], "hair": (90, 50, 25),   "shirt": (18, 18, 18),   "pants": (50, 40, 35), "prop": "sticks",  "beard": True, "bandana": (170, 25, 30)},
    "spare":   {"name": "Spare Parts",  "skin": SKIN[2], "hair": (30, 22, 18),   "shirt": (225, 190, 40), "pants": (60, 60, 70), "prop": "tagged",  "big": True},
    "manager": {"name": "Venue manager", "skin": SKIN[0], "hair": (120, 120, 120), "shirt": (90, 95, 105), "pants": (55, 58, 66), "prop": "clipboard", "tie": True},
    "promoter": {"name": "Promoter",    "skin": SKIN[3], "hair": (40, 30, 20),   "shirt": (60, 30, 90),   "pants": (25, 25, 30), "prop": "phone",   "shades": True},
}
INK = (10, 10, 10)
SCALE = 1.45


def _font(path, size):
    return ImageFont.truetype(path, size)


def draw_char(d, who, cx, feet, talking, t, scale=1.0, flip=False):
    c = CAST[who]
    s = scale
    bob = int(6 * s * math.sin(t * 7)) if talking else int(2 * s * math.sin(t * 2 + cx))
    y0 = feet - int(250 * s) + bob          # top of head area
    hx, hy, hr = cx, y0 + int(48 * s), int(44 * s)
    # legs
    d.rectangle([cx - int(30 * s), feet - int(80 * s), cx - int(6 * s), feet], fill=c["pants"], outline=INK, width=3)
    d.rectangle([cx + int(6 * s), feet - int(80 * s), cx + int(30 * s), feet], fill=c["pants"], outline=INK, width=3)
    # body
    bw = int((52 if c.get("big") else 42) * s)
    d.rounded_rectangle([cx - bw, y0 + int(88 * s), cx + bw, feet - int(72 * s)], radius=int(16 * s), fill=c["shirt"], outline=INK, width=3)
    if c.get("tie"):
        d.polygon([(cx, y0 + int(96 * s)), (cx - int(8 * s), y0 + int(150 * s)), (cx, y0 + int(160 * s)), (cx + int(8 * s), y0 + int(150 * s))], fill=(160, 20, 30))
    # arms (one waves while talking)
    wave = int(20 * s * math.sin(t * 9)) if talking else 0
    d.line([(cx - bw, y0 + int(105 * s)), (cx - bw - int(26 * s), y0 + int(160 * s) - wave)], fill=c["skin"], width=int(14 * s))
    d.line([(cx + bw, y0 + int(105 * s)), (cx + bw + int(26 * s), y0 + int(165 * s))], fill=c["skin"], width=int(14 * s))
    # props
    px, py = cx + bw + int(26 * s), y0 + int(165 * s)
    p = c["prop"]
    if p == "mic":
        d.line([(px, py), (px + int(6 * s), py - int(40 * s))], fill=(60, 60, 60), width=int(6 * s))
        d.ellipse([px - int(4 * s), py - int(58 * s), px + int(16 * s), py - int(36 * s)], fill=(120, 120, 120), outline=INK, width=2)
    elif p in ("guitar", "bass", "tagged"):
        body = (200, 25, 35) if p == "guitar" else ((30, 60, 160) if p == "bass" else (140, 90, 40))
        gx, gy = cx - int(10 * s), y0 + int(170 * s)
        d.polygon([(gx - int(40 * s), gy - int(10 * s)), (gx + int(20 * s), gy - int(30 * s)), (gx + int(30 * s), gy + int(25 * s)), (gx - int(30 * s), gy + int(35 * s))], fill=body, outline=INK)
        neck = int((120 if p == "bass" else 100) * s)
        d.line([(gx + int(20 * s), gy - int(10 * s)), (gx + int(20 * s) + neck, gy - int(60 * s))], fill=(90, 60, 30), width=int(9 * s))
        if p == "tagged":
            tx, ty = gx + int(20 * s) + neck, gy - int(60 * s)
            d.line([(tx, ty), (tx + int(10 * s), ty + int(22 * s))], fill=INK, width=2)
            d.rectangle([tx + int(2 * s), ty + int(20 * s), tx + int(34 * s), ty + int(38 * s)], fill=(245, 245, 235), outline=INK)
            d.text((tx + int(5 * s), ty + int(21 * s)), "$", fill=INK)
    elif p == "sticks":
        d.line([(px - int(10 * s), py), (px + int(30 * s), py - int(50 * s))], fill=(210, 180, 120), width=int(6 * s))
        d.line([(cx - bw - int(26 * s), y0 + int(160 * s) - wave), (cx - bw - int(60 * s), y0 + int(110 * s) - wave)], fill=(210, 180, 120), width=int(6 * s))
    elif p == "clipboard":
        d.rectangle([px - int(14 * s), py - int(40 * s), px + int(22 * s), py + int(6 * s)], fill=(150, 110, 60), outline=INK, width=2)
        d.rectangle([px - int(8 * s), py - int(32 * s), px + int(16 * s), py], fill=(245, 245, 240))
    elif p == "phone":
        d.rounded_rectangle([px - int(4 * s), py - int(34 * s), px + int(14 * s), py], radius=3, fill=(30, 30, 30), outline=(200, 200, 200))
    # head
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=c["skin"], outline=INK, width=3)
    if c.get("spiky"):
        for k in range(-3, 4):
            x = hx + k * int(13 * s)
            d.polygon([(x - int(10 * s), hy - int(28 * s)), (x, hy - int(70 * s)), (x + int(10 * s), hy - int(28 * s))], fill=c["hair"], outline=INK)
    elif c.get("bandana"):
        d.chord([hx - hr, hy - hr, hx + hr, hy + hr], 180, 360, fill=c["bandana"], outline=INK, width=3)
    elif who == "vic":
        d.chord([hx - hr - 6, hy - hr - 6, hx + hr + 6, hy + hr + 6], 160, 380, fill=c["hair"])
        d.rectangle([hx - hr - 6, hy, hx - hr + 10, hy + int(70 * s)], fill=c["hair"])
        d.rectangle([hx + hr - 10, hy, hx + hr + 6, hy + int(70 * s)], fill=c["hair"])
    else:
        d.chord([hx - hr, hy - hr, hx + hr, hy + hr], 180, 360, fill=c["hair"], outline=INK, width=3)
    # face
    ey = hy + int(2 * s)
    if c.get("shades"):
        d.rounded_rectangle([hx - int(32 * s), ey - int(10 * s), hx - int(4 * s), ey + int(10 * s)], radius=5, fill=INK)
        d.rounded_rectangle([hx + int(4 * s), ey - int(10 * s), hx + int(32 * s), ey + int(10 * s)], radius=5, fill=INK)
        d.line([(hx - int(4 * s), ey - 4), (hx + int(4 * s), ey - 4)], fill=INK, width=3)
    else:
        blink = (int(t * 10 + cx) % 37) == 0
        for ex in (hx - int(16 * s), hx + int(16 * s)):
            if blink:
                d.line([(ex - 5, ey), (ex + 5, ey)], fill=INK, width=3)
            else:
                d.ellipse([ex - int(5 * s), ey - int(6 * s), ex + int(5 * s), ey + int(6 * s)], fill=INK)
        if c.get("glasses"):
            for ex in (hx - int(16 * s), hx + int(16 * s)):
                d.ellipse([ex - int(13 * s), ey - int(12 * s), ex + int(13 * s), ey + int(12 * s)], outline=INK, width=3)
            d.line([(hx - int(3 * s), ey), (hx + int(3 * s), ey)], fill=INK, width=3)
    if c.get("beard"):
        d.chord([hx - hr, hy - int(10 * s), hx + hr, hy + hr + int(30 * s)], 0, 180, fill=c["hair"], outline=INK, width=3)
    mo = talking and int(t * 12) % 2 == 0
    my = hy + int(24 * s)
    if mo:
        d.ellipse([hx - int(10 * s), my - int(4 * s), hx + int(10 * s), my + int(12 * s)], fill=(90, 15, 20), outline=INK, width=2)
    else:
        d.arc([hx - int(12 * s), my - int(10 * s), hx + int(12 * s), my + int(6 * s)], 20, 160, fill=INK, width=3)


def bubble(d, fontpath, text, cx, bottom, width, tail_x):
    f = _font(fontpath, 34)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= width - 40:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    h = 26 + 42 * len(lines)
    x0 = max(20, min(cx - width // 2, 1080 - 20 - width))
    top = bottom - h
    d.rounded_rectangle([x0, top, x0 + width, bottom], radius=22, fill=(250, 248, 240), outline=INK, width=4)
    d.polygon([(tail_x - 14, bottom - 2), (tail_x + 14, bottom - 2), (tail_x, bottom + 26)], fill=(250, 248, 240), outline=INK)
    d.line([(tail_x - 12, bottom - 2), (tail_x + 12, bottom - 2)], fill=(250, 248, 240), width=6)
    y = top + 14
    for ln in lines:
        d.text((x0 + 20, y), ln, font=f, fill=INK); y += 42


def scene(im, fontpath, cast, lines, t, talk, top, bottom, W=1080):
    """cast: list of character keys standing left to right; lines: [{"who","say"}] spread evenly over the talk."""
    d = ImageDraw.Draw(im)
    # stage floor and back light
    d.rectangle([0, bottom - 30, W, bottom], fill=(40, 22, 18))
    d.line([(0, bottom - 30), (W, bottom - 30)], fill=(120, 60, 30), width=4)
    n = max(1, len(cast))
    xs = [int(W * (k + 1) / (n + 1)) for k in range(n)]
    slot = talk / max(1, len(lines))
    cur = min(int(t / slot), len(lines) - 1) if lines else -1
    speaker = lines[cur]["who"] if lines and t < talk else None
    for who, x in zip(cast, xs):
        draw_char(d, who, x, bottom - 34, talking=(who == speaker), t=t, scale=SCALE)
    if speaker and speaker in cast:
        sx = xs[cast.index(speaker)]
        bubble(d, fontpath, lines[cur]["say"], sx, bottom - 34 - int(300 * SCALE) - 34, 640, sx)
        d.text((sx, bottom - 6), CAST[speaker]["name"], font=_font(fontpath, 26), fill=(240, 220, 180), anchor="md")
