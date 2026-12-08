"""Cartoon cast for the Band Survival Kit videos (owner, Dec 7, 2026: option 2, characters act out each lesson;
"this is metal, characters are metalheads"). Drawn in code with Pillow, so it is free and automatic.
These drawings never go on merch.
The band is Overdue Notice (Series Bible): Vic Venom (singer, shades, leather jacket), Stax Steel (lead guitar,
gear addict), Ledger Lux (bass, reads the fine print), Bash Brewsky (drums, huge beard), Spare Parts (new guy,
price tag on his guitar), plus side characters: the venue boss and the promoter. Everyone is a metalhead:
long hair, black band tees, leather or denim battle vests, studded wristbands, ripped jeans and boots.
Talking characters headbang and throw the horns."""
import math
from PIL import ImageDraw, ImageFont

INK = (10, 10, 10)
SCALE = 1.5
BLACK, LEATHER, DENIM = (22, 22, 24), (48, 44, 46), (58, 78, 120)
TEE_PRINT = (200, 30, 36)

CAST = {
    "vic":      {"name": "Vic Venom",    "skin": (236, 188, 150), "hair": (16, 16, 18),  "hair_len": 2.2, "jacket": LEATHER, "shades": True, "prop": "mic"},
    "stax":     {"name": "Stax Steel",   "skin": (232, 196, 170), "hair": (232, 200, 90), "hair_len": 1.8, "jacket": DENIM,  "goatee": True, "prop": "guitar"},
    "ledger":   {"name": "Ledger Lux",   "skin": (198, 140, 100), "hair": (55, 34, 20),  "hair_len": 2.0, "jacket": None,   "glasses": True, "prop": "bass"},
    "bash":     {"name": "Bash Brewsky", "skin": (176, 120, 86),  "hair": (80, 45, 22),  "hair_len": 1.4, "jacket": DENIM,  "beard": True, "bandana": (170, 25, 30), "prop": "sticks"},
    "spare":    {"name": "Spare Parts",  "skin": (150, 100, 70),  "hair": (28, 20, 16),  "hair_len": 1.2, "jacket": None,   "big": True, "beanie": (40, 40, 44), "prop": "tagged"},
    "manager":  {"name": "Venue boss",   "skin": (236, 188, 150), "hair": None,          "hair_len": 0,   "jacket": None,   "beard": True, "beard_color": (110, 110, 110), "tattoo": True, "prop": "clipboard"},
    "promoter": {"name": "Promoter",     "skin": (232, 196, 170), "hair": (30, 24, 18),  "hair_len": 1.0, "jacket": LEATHER, "shades": True, "prop": "phone"},
}


def _font(path, size):
    return ImageFont.truetype(path, size)


def _p(v, s):
    return int(v * s)


def draw_char(d, who, cx, feet, talking, t, scale=1.0):
    c = CAST[who]
    s = scale
    bang = math.sin(t * 9) if talking else 0.0           # headbang when talking
    bob = _p(4, s) * math.sin(t * 2 + cx)
    top = feet - _p(260, s) + int(bob)
    hx = cx + int(_p(10, s) * bang)
    hy = top + _p(52, s) + int(_p(8, s) * abs(bang))
    hr = _p(40, s)
    bw = _p(50 if c.get("big") else 42, s)
    shoulder = top + _p(98, s)
    waist = feet - _p(86, s)

    # long hair behind the head and shoulders
    if c["hair"] and c["hair_len"] > 1.1:
        L = c["hair_len"]
        sway = int(_p(14, s) * bang)
        d.polygon([(hx - hr - _p(6, s), hy - _p(10, s)), (hx + hr + _p(6, s), hy - _p(10, s)),
                   (hx + hr + _p(14, s) + sway, hy + _p(40 * L, s)), (hx - hr - _p(14, s) + sway, hy + _p(40 * L, s))],
                  fill=c["hair"], outline=INK)

    # legs: ripped black jeans and boots
    for sx in (-1, 1):
        x0, x1 = (cx - _p(32, s), cx - _p(6, s)) if sx < 0 else (cx + _p(6, s), cx + _p(32, s))
        d.rectangle([x0, waist, x1, feet - _p(14, s)], fill=BLACK, outline=INK, width=3)
        d.line([(x0 + _p(6, s), waist + _p(30, s)), (x1 - _p(6, s), waist + _p(34, s))], fill=(120, 120, 120), width=2)  # rip
        d.rounded_rectangle([x0 - _p(4, s), feet - _p(18, s), x1 + _p(6, s), feet], radius=_p(5, s), fill=(12, 12, 12), outline=INK)

    # torso: black band tee
    d.rounded_rectangle([cx - bw, shoulder, cx + bw, waist + _p(6, s)], radius=_p(14, s), fill=BLACK, outline=INK, width=3)
    # tee print: a skull circle
    d.ellipse([cx - _p(16, s), shoulder + _p(26, s), cx + _p(16, s), shoulder + _p(56, s)], fill=TEE_PRINT)
    d.ellipse([cx - _p(8, s), shoulder + _p(35, s), cx - _p(2, s), shoulder + _p(42, s)], fill=BLACK)
    d.ellipse([cx + _p(2, s), shoulder + _p(35, s), cx + _p(8, s), shoulder + _p(42, s)], fill=BLACK)
    # jacket or battle vest, open at the front
    if c["jacket"]:
        d.polygon([(cx - bw, shoulder + _p(4, s)), (cx - _p(14, s), shoulder + _p(4, s)), (cx - _p(20, s), waist + _p(6, s)), (cx - bw, waist + _p(6, s))], fill=c["jacket"], outline=INK)
        d.polygon([(cx + bw, shoulder + _p(4, s)), (cx + _p(14, s), shoulder + _p(4, s)), (cx + _p(20, s), waist + _p(6, s)), (cx + bw, waist + _p(6, s))], fill=c["jacket"], outline=INK)
        if c["jacket"] == DENIM:  # patches
            d.rectangle([cx - bw + _p(6, s), shoulder + _p(30, s), cx - bw + _p(22, s), shoulder + _p(44, s)], fill=(200, 200, 190))
            d.rectangle([cx + bw - _p(22, s), shoulder + _p(52, s), cx + bw - _p(6, s), shoulder + _p(66, s)], fill=TEE_PRINT)
        else:  # studs on leather
            for k in range(4):
                d.ellipse([cx - bw + _p(8, s), shoulder + _p(14 + 14 * k, s), cx - bw + _p(13, s), shoulder + _p(19 + 14 * k, s)], fill=(200, 200, 205))

    # arms: one throws the horns while talking
    arm = _p(13, s)
    lhx, lhy = cx - bw - _p(24, s), shoulder + _p(70, s)
    if talking and math.sin(t * 2.2 + cx) > 0.2:
        lhx, lhy = cx - bw - _p(30, s), shoulder - _p(50, s)        # arm up
    d.line([(cx - bw + _p(4, s), shoulder + _p(10, s)), (lhx, lhy)], fill=c["skin"], width=arm)
    d.rectangle([lhx - _p(9, s), lhy - _p(3, s), lhx + _p(9, s), lhy + _p(9, s)], fill=(30, 30, 30))   # studded wristband
    if lhy < shoulder:  # the horns: fist with index and pinky up
        d.ellipse([lhx - _p(9, s), lhy - _p(20, s), lhx + _p(9, s), lhy - _p(2, s)], fill=c["skin"], outline=INK)
        d.line([(lhx - _p(6, s), lhy - _p(16, s)), (lhx - _p(8, s), lhy - _p(38, s))], fill=c["skin"], width=_p(5, s))
        d.line([(lhx + _p(6, s), lhy - _p(16, s)), (lhx + _p(8, s), lhy - _p(38, s))], fill=c["skin"], width=_p(5, s))
    rhx, rhy = cx + bw + _p(26, s), shoulder + _p(72, s)
    d.line([(cx + bw - _p(4, s), shoulder + _p(10, s)), (rhx, rhy)], fill=c["skin"], width=arm)
    d.rectangle([rhx - _p(9, s), rhy - _p(9, s), rhx + _p(9, s), rhy + _p(3, s)], fill=(30, 30, 30))
    if c.get("tattoo"):
        d.line([(cx + bw + _p(4, s), shoulder + _p(30, s)), (cx + bw + _p(16, s), shoulder + _p(50, s))], fill=(40, 60, 110), width=_p(4, s))

    # props
    p = c["prop"]
    if p == "mic":
        d.line([(rhx, rhy), (rhx + _p(6, s), rhy - _p(40, s))], fill=(70, 70, 70), width=_p(6, s))
        d.ellipse([rhx - _p(4, s), rhy - _p(58, s), rhx + _p(16, s), rhy - _p(36, s)], fill=(130, 130, 130), outline=INK, width=2)
    elif p in ("guitar", "bass", "tagged"):
        gx, gy = cx - _p(6, s), waist - _p(10, s)
        if p == "guitar":   # a flying-V
            d.polygon([(gx + _p(20, s), gy - _p(20, s)), (gx - _p(50, s), gy - _p(4, s)), (gx - _p(10, s), gy + _p(8, s)), (gx - _p(46, s), gy + _p(34, s))], fill=(200, 25, 35), outline=INK)
        else:
            body = (20, 20, 22) if p == "bass" else (120, 80, 40)
            d.polygon([(gx - _p(40, s), gy - _p(10, s)), (gx + _p(20, s), gy - _p(30, s)), (gx + _p(30, s), gy + _p(25, s)), (gx - _p(30, s), gy + _p(35, s))], fill=body, outline=(200, 200, 200) if p == "bass" else INK)
        neck = _p(126 if p == "bass" else 104, s)
        nx, ny = gx + _p(20, s) + neck, gy - _p(64, s)
        d.line([(gx + _p(20, s), gy - _p(12, s)), (nx, ny)], fill=(70, 45, 25), width=_p(9, s))
        d.polygon([(nx - _p(4, s), ny - _p(4, s)), (nx + _p(18, s), ny - _p(20, s)), (nx + _p(10, s), ny + _p(4, s))], fill=(30, 30, 30))   # pointy headstock
        if p == "tagged":
            d.line([(nx, ny), (nx + _p(10, s), ny + _p(22, s))], fill=INK, width=2)
            d.rectangle([nx + _p(2, s), ny + _p(20, s), nx + _p(34, s), ny + _p(38, s)], fill=(245, 245, 235), outline=INK)
            d.text((nx + _p(6, s), ny + _p(20, s)), "$", fill=INK)
    elif p == "sticks":
        d.line([(rhx - _p(6, s), rhy), (rhx + _p(34, s), rhy - _p(50, s))], fill=(215, 185, 125), width=_p(6, s))
        d.line([(lhx, lhy), (lhx - _p(36, s), lhy - _p(46, s))], fill=(215, 185, 125), width=_p(6, s))
    elif p == "clipboard":
        d.rectangle([rhx - _p(14, s), rhy - _p(42, s), rhx + _p(22, s), rhy + _p(4, s)], fill=(150, 110, 60), outline=INK, width=2)
        d.rectangle([rhx - _p(8, s), rhy - _p(34, s), rhx + _p(16, s), rhy - _p(2, s)], fill=(245, 245, 240))
    elif p == "phone":
        d.rounded_rectangle([rhx - _p(4, s), rhy - _p(36, s), rhx + _p(14, s), rhy], radius=3, fill=(30, 30, 30), outline=(200, 200, 200))

    # head
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=c["skin"], outline=INK, width=3)
    if c.get("bandana"):
        d.chord([hx - hr, hy - hr, hx + hr, hy + hr], 180, 360, fill=c["bandana"], outline=INK, width=3)
        for k in range(3):
            d.ellipse([hx - _p(20 - 18 * k, s), hy - _p(26, s), hx - _p(14 - 18 * k, s), hy - _p(20, s)], fill=(240, 240, 240))
    elif c.get("beanie"):
        d.chord([hx - hr - 2, hy - hr - _p(6, s), hx + hr + 2, hy + hr], 180, 360, fill=c["beanie"], outline=INK, width=3)
        d.rectangle([hx - hr - 2, hy - _p(8, s), hx + hr + 2, hy], fill=(70, 70, 76), outline=INK)
        d.rectangle([hx - hr - _p(4, s), hy, hx - hr + _p(10, s), hy + _p(36, s)], fill=c["hair"])
        d.rectangle([hx + hr - _p(10, s), hy, hx + hr + _p(4, s), hy + _p(36, s)], fill=c["hair"])
    elif c["hair"]:
        d.chord([hx - hr - 3, hy - hr - 4, hx + hr + 3, hy + hr], 170, 370, fill=c["hair"], outline=INK, width=2)   # long hair with a center part
        d.line([(hx, hy - hr - 2), (hx, hy - hr + _p(14, s))], fill=INK, width=2)
    # face
    ey = hy + _p(4, s)
    if c.get("shades"):
        d.rounded_rectangle([hx - _p(30, s), ey - _p(10, s), hx - _p(4, s), ey + _p(10, s)], radius=5, fill=INK)
        d.rounded_rectangle([hx + _p(4, s), ey - _p(10, s), hx + _p(30, s), ey + _p(10, s)], radius=5, fill=INK)
        d.line([(hx - _p(4, s), ey - 4), (hx + _p(4, s), ey - 4)], fill=INK, width=3)
    else:
        blink = (int(t * 10 + cx) % 37) == 0
        for ex in (hx - _p(15, s), hx + _p(15, s)):
            if blink:
                d.line([(ex - 5, ey), (ex + 5, ey)], fill=INK, width=3)
            else:
                d.ellipse([ex - _p(5, s), ey - _p(6, s), ex + _p(5, s), ey + _p(6, s)], fill=INK)
        if c.get("glasses"):
            for ex in (hx - _p(15, s), hx + _p(15, s)):
                d.ellipse([ex - _p(12, s), ey - _p(11, s), ex + _p(12, s), ey + _p(11, s)], outline=INK, width=3)
            d.line([(hx - _p(3, s), ey), (hx + _p(3, s), ey)], fill=INK, width=3)
    # angry metal eyebrows
    d.line([(hx - _p(24, s), ey - _p(16, s)), (hx - _p(6, s), ey - _p(11, s))], fill=INK, width=_p(4, s))
    d.line([(hx + _p(24, s), ey - _p(16, s)), (hx + _p(6, s), ey - _p(11, s))], fill=INK, width=_p(4, s))
    if c.get("beard"):
        bc = c.get("beard_color", c["hair"] or (80, 45, 22))
        d.chord([hx - hr - 2, hy - _p(8, s), hx + hr + 2, hy + hr + _p(40, s)], 0, 180, fill=bc, outline=INK, width=3)
    if c.get("goatee"):
        d.polygon([(hx - _p(10, s), hy + _p(30, s)), (hx + _p(10, s), hy + _p(30, s)), (hx, hy + _p(54, s))], fill=c["hair"], outline=INK)
    mopen = talking and int(t * 12) % 2 == 0
    my = hy + _p(24, s)
    if mopen:   # yelling mouth
        d.ellipse([hx - _p(11, s), my - _p(5, s), hx + _p(11, s), my + _p(14, s)], fill=(90, 15, 20), outline=INK, width=2)
    else:       # metal grin
        d.arc([hx - _p(12, s), my - _p(10, s), hx + _p(12, s), my + _p(6, s)], 20, 160, fill=INK, width=3)


def bubble(d, fontpath, text, cx, bottom, width, tail_x):
    f = _font(fontpath, 36)
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) <= width - 40:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    h = 28 + 44 * len(lines)
    x0 = max(20, min(cx - width // 2, 1080 - 20 - width))
    top = bottom - h
    d.rounded_rectangle([x0, top, x0 + width, bottom], radius=22, fill=(250, 248, 240), outline=INK, width=4)
    d.polygon([(tail_x - 14, bottom - 2), (tail_x + 14, bottom - 2), (tail_x, bottom + 26)], fill=(250, 248, 240), outline=INK)
    d.line([(tail_x - 12, bottom - 2), (tail_x + 12, bottom - 2)], fill=(250, 248, 240), width=6)
    y = top + 14
    for ln in lines:
        d.text((x0 + 20, y), ln, font=f, fill=INK); y += 44


def scene(im, fontpath, cast, lines, t, talk, top, bottom, W=1080):
    """cast: list of character keys standing left to right; lines: [{"who","say"}] spread evenly over the talk."""
    d = ImageDraw.Draw(im)
    # stage: floor boards, a red back glow and two amp stacks
    for k in range(0, W, 120):
        d.rectangle([k + 6, bottom - 260, k + 18, bottom - 30], fill=(26, 18, 18))
    d.rectangle([24, bottom - 250, 124, bottom - 30], fill=(18, 18, 18), outline=(80, 80, 80), width=3)
    d.rectangle([W - 124, bottom - 250, W - 24, bottom - 30], fill=(18, 18, 18), outline=(80, 80, 80), width=3)
    for x in (34, W - 114):
        for r in range(3):
            d.ellipse([x + 16, bottom - 236 + r * 70, x + 64, bottom - 188 + r * 70], fill=(40, 40, 40), outline=(90, 90, 90))
    d.rectangle([0, bottom - 30, W, bottom], fill=(40, 22, 18))
    d.line([(0, bottom - 30), (W, bottom - 30)], fill=(140, 70, 30), width=4)
    n = max(1, len(cast))
    xs = [int(160 + (W - 320) * (k + 0.5) / n) for k in range(n)]
    slot = talk / max(1, len(lines))
    cur = min(int(t / slot), len(lines) - 1) if lines else -1
    speaker = lines[cur]["who"] if lines and t < talk else None
    for who, x in zip(cast, xs):
        draw_char(d, who, x, bottom - 34, talking=(who == speaker), t=t, scale=SCALE)
    if speaker and speaker in cast:
        sx = xs[cast.index(speaker)]
        bubble(d, fontpath, lines[cur]["say"], sx, bottom - 34 - _p(300, SCALE) - 30, 660, sx)
        d.text((sx, bottom - 6), CAST[speaker]["name"], font=_font(fontpath, 26), fill=(240, 220, 180), anchor="md")
