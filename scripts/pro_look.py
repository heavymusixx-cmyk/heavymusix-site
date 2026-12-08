"""Professional "metal magazine" look for the Band Survival Kit videos (owner, Dec 7, 2026: "as close as
professional, fun, entertaining" as the big metal sites). Everything is drawn in code, so it is free and
automatic: sweeping stage lights in haze, a crowd silhouette throwing horns, glass cards and numbers that
count up. No photos of real people or bands."""
import math, random, re
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920
_rng = random.Random(666)


def _haze():
    """A wide soft fog texture that drifts sideways."""
    small = Image.new("L", (540, 240), 0)
    d = ImageDraw.Draw(small)
    for _ in range(90):
        x, y, r = _rng.randint(0, 540), _rng.randint(0, 240), _rng.randint(14, 46)
        d.ellipse([x - r, y - r, x + r, y + r], fill=_rng.randint(20, 60))
    fog = small.filter(ImageFilter.GaussianBlur(16)).resize((2160, 960))
    fade = Image.new("L", (2160, 960))
    fd = ImageDraw.Draw(fade)
    for y in range(960):   # soft top and bottom edges so the fog has no hard line
        fd.line([(0, y), (2160, y)], fill=int(255 * math.sin(math.pi * y / 959)))
    return Image.composite(fog, Image.new("L", fog.size, 0), fade)


def _crowd():
    """Black crowd silhouette for the bottom of the frame, with some hands throwing horns."""
    im = Image.new("RGBA", (W + 80, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for row, (base, size) in enumerate(((330, 44), (420, 54), (520, 64))):
        x = -30 + row * 17
        while x < W + 110:
            r = size + _rng.randint(-6, 8)
            top = base - r - _rng.randint(0, 26)
            d.ellipse([x - r, top - r, x + r, top + r], fill=(4, 4, 6, 255))                     # head
            d.rounded_rectangle([x - r * 1.7, top + r * 0.6, x + r * 1.7, 560], radius=int(r * .8), fill=(4, 4, 6, 255))  # shoulders
            if _rng.random() < 0.28:                                                         # a raised arm with the horns
                ax, ay = x + _rng.randint(-20, 20), top - r * 2.6
                d.line([(x + r * 0.9, top + r), (ax, ay)], fill=(4, 4, 6, 255), width=int(r * .42))
                d.ellipse([ax - r * .3, ay - r * .3, ax + r * .3, ay + r * .25], fill=(4, 4, 6, 255))
                d.line([(ax - r * .2, ay - r * .1), (ax - r * .28, ay - r * .9)], fill=(4, 4, 6, 255), width=int(r * .14))
                d.line([(ax + r * .2, ay - r * .1), (ax + r * .28, ay - r * .9)], fill=(4, 4, 6, 255), width=int(r * .14))
            x += int(r * 2.3)
    return im


HAZE = _haze()
CROWD = _crowd()
BASE = Image.new("RGB", (W, H))
_bd = ImageDraw.Draw(BASE)
for _y in range(H):   # deep red at the top fading to black, like a stage at night
    k = max(0.0, 1 - _y / 1100)
    _bd.line([(0, _y), (W, _y)], fill=(int(10 + 70 * k), int(4 + 4 * k), int(8 + 6 * k)))


def background(t):
    im = BASE.copy()
    # stage light beams, drawn small and blurred for a soft, real look
    beams = Image.new("RGBA", (270, 480), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    for k, (ox, col, speed, phase) in enumerate(((40, (255, 40, 40), 0.35, 0.0), (135, (255, 170, 60), 0.27, 1.7),
                                                   (230, (255, 40, 40), 0.31, 3.1), (90, (200, 200, 255), 0.22, 4.4))):
        ang = math.sin(t * speed + phase) * 0.45
        length, spread = 470, 0.07 + 0.015 * k
        tip = (ox, 0)
        a1 = (ox + math.sin(ang - spread) * length, math.cos(ang - spread) * length)
        a2 = (ox + math.sin(ang + spread) * length, math.cos(ang + spread) * length)
        bd.polygon([tip, a1, a2], fill=col + (46,))
    beams = beams.filter(ImageFilter.GaussianBlur(7)).resize((W, H))
    im.paste(beams, (0, 0), beams)
    # haze drifting through the lights
    off = int((t * 18) % 1080)
    fog = HAZE.crop((off, 0, off + W, 960)).resize((W, 960))
    im.paste(Image.new("RGB", (W, 960), (110, 36, 36)), (0, 640), fog)
    # the crowd, bouncing a little with the beat
    bounce = int(8 * abs(math.sin(t * 4.2)))
    im.paste(CROWD, (-40, H - 470 + bounce), CROWD)
    return im


NUM = re.compile(r"\$?\d+(?:\.\d+)?%?")


def counting(text, a):
    """Numbers count up from zero while a card slides in (a goes 0 to 1)."""
    if a >= 1:
        return text

    def roll(m):
        s = m.group(0)
        pre = "$" if s.startswith("$") else ""
        suf = "%" if s.endswith("%") else ""
        core = s.strip("$%")
        val = float(core) * a
        return pre + (f"{val:.2f}" if "." in core else str(int(round(val)))) + suf
    return NUM.sub(roll, text)


def glass(im, box, accent, alpha=200):
    """A dark see-through card with a colored edge."""
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", (x1 - x0, y1 - y0), (12, 10, 12, alpha))
    im.paste(layer, (x0, y0), layer)
    d = ImageDraw.Draw(im)
    d.rectangle(box, outline=(90, 80, 80), width=2)
    d.rectangle([x0, y0, x0 + 14, y1], fill=accent)
