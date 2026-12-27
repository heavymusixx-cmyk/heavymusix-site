"""Instagram picture for each auto-post (owner, Dec 19, 2026: "add the logo with the hand ... a better post that is exciting").

Tall 1080x1350 (Instagram's 4:5 feed shape, so nothing gets cut off): stage lights and a crowd throwing horns,
the horns-hand HeavyMusix logo on top, a red kicker, the big year or headline in Metal Mania (the site's lettering),
the checked fact in plain bold type, and "heavymusix.com" at the bottom. Saved as JPEG (what Instagram takes).

    python3 scripts/ig_card.py OUT.jpg KICKER BIG "BODY TEXT"
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
METAL = os.path.join(ROOT, "assets", "fonts", "MetalMania-Regular.ttf")
BOLD = os.path.join(ROOT, "assets", "fonts", "Poppins-Bold.ttf")
LOGO = os.path.join(ROOT, "images", "doors", "logo.webp")   # the horns-hand logo, same as the Facebook Page picture
RED, CREAM = (225, 30, 40), (246, 238, 224)


def _font(path, size):
    return ImageFont.truetype(path, size)


def _wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _stage():
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):   # blood red at the top, black at the bottom
        k = max(0.0, 1 - y / 1050)
        d.line([(0, y), (W, y)], fill=(int(10 + 95 * k ** 1.4), int(3 + 6 * k), int(6 + 8 * k)))
    beams = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beams)
    for ox, ang, col in ((120, .32, (255, 40, 40)), (470, -.08, (255, 170, 60)), (640, .12, (210, 210, 255)), (960, -.36, (255, 40, 40))):
        L, sp = 1500, .085
        bd.polygon([(ox, -20), (ox + math.sin(ang - sp) * L, math.cos(ang - sp) * L),
                    (ox + math.sin(ang + sp) * L, math.cos(ang + sp) * L)], fill=col + (58,))
    beams = beams.filter(ImageFilter.GaussianBlur(14))
    bg.paste(beams, (0, 0), beams)
    try:   # the same crowd throwing horns as the site and the share pictures
        sys.path.insert(0, HERE)
        import pro_look
        crowd = pro_look.CROWD
        ch = 300
        crowd = crowd.resize((int(crowd.width * ch / crowd.height), ch), Image.LANCZOS)
        for x in range(-40, W, crowd.width - 40):
            bg.paste(crowd, (x, H - ch + 70), crowd)
    except Exception:
        pass
    shade = Image.new("L", (W, H), 0)   # darken the middle so the words pop
    sd = ImageDraw.Draw(shade)
    sd.rounded_rectangle([40, 330, W - 40, 1120], radius=36, fill=150)
    shade = shade.filter(ImageFilter.GaussianBlur(40))
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, shade)
    return bg


def _glow_text(im, xy, text, font, fill, glow, anchor="mm", blur=14):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text(xy, text, font=font, fill=glow + (255,), anchor=anchor)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    im.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(im)
    d.text((xy[0] + 4, xy[1] + 5), text, font=font, fill=(0, 0, 0), anchor=anchor)
    d.text(xy, text, font=font, fill=fill, anchor=anchor)


def make(out, kicker, big, body):
    im = _stage().convert("RGBA")
    # logo with a red glow behind it
    logo = Image.open(LOGO).convert("RGBA")
    lw = 900
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    lx, ly = (W - lw) // 2, 70
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    a = logo.split()[3]
    glow.paste(Image.new("RGBA", logo.size, RED + (255,)), (lx, ly), a)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    im.alpha_composite(glow)
    im.alpha_composite(logo, (lx, ly))
    d = ImageDraw.Draw(im)
    # red kicker pill
    kf = _font(METAL, 46)
    kw = d.textlength(kicker.upper(), font=kf)
    ky = ly + logo.height + 70
    # A plain label with red rules, not a filled pill that looks like a button nobody can press (owner, Dec 23, 2026).
    d.text((W / 2, ky + 2), kicker.upper(), font=kf, fill=(255, 255, 255), anchor="mm")
    for x0, x1 in (((W - kw) / 2 - 110, (W - kw) / 2 - 26), ((W + kw) / 2 + 26, (W + kw) / 2 + 110)):
        if x0 > 20 and x1 < W - 20:
            d.rectangle([x0, ky - 2, x1, ky + 3], fill=RED)
    d.rectangle([(W - kw) / 2, ky + 34, (W + kw) / 2, ky + 39], fill=RED)
    # the big line: a year, or a short headline
    size = 260 if len(big) <= 5 else 120
    while size > 60:
        bf = _font(METAL, size)
        blines = _wrap(d, big, bf, W - 120)
        if len(blines) <= (1 if len(big) <= 5 else 3):
            break
        size -= 8
    by = ky + 70 + size * 0.62
    for ln in blines:
        _glow_text(im, (W / 2, by), ln, bf, CREAM, RED, blur=18)
        by += size * 1.02
    d = ImageDraw.Draw(im)
    # the fact, plain and readable
    size = 46
    while size > 30:
        tf = _font(BOLD, size)
        tlines = _wrap(d, body, tf, W - 160)
        if len(tlines) * size * 1.3 <= 1120 - by - 10:
            break
        size -= 2
    ty = by - size * 0.2
    for ln in tlines:
        d.text((W / 2 + 2, ty + 3), ln, font=tf, fill=(0, 0, 0), anchor="ma")
        d.text((W / 2, ty), ln, font=tf, fill=CREAM, anchor="ma")
        ty += size * 1.3
    # bottom call to action
    cf = _font(METAL, 58)
    d.text((W / 2, H - 172), "ALL YOUR METAL, ONE PLACE: RADIO  ·  NEWS  ·  SHOWS", font=_font(BOLD, 28), fill=CREAM, anchor="mm")
    d.rectangle([W / 2 - 60, H - 150, W / 2 + 60, H - 144], fill=RED)
    _glow_text(im, (W / 2, H - 92), "HEAVYMUSIX.COM", cf, (255, 255, 255), RED, blur=10)
    d = ImageDraw.Draw(im)
    d.text((W / 2, H - 38), "Where every Band and MetalHead belongs.", font=_font(BOLD, 26), fill=(214, 204, 192), anchor="mm")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.convert("RGB").save(out, "JPEG", quality=90)
    return out


def slides(prefix, items):
    """Swipe-through pictures for one Instagram post (Dec 26, 2026; the two most shared posts Heavy sent were both slides).
    items = [[big line, short text], ...], up to 10. The first is the hook. Writes <prefix>-s1.jpg ... and returns the paths."""
    items, out = items[:10], []
    for i, (big, body) in enumerate(items, 1):
        out.append(make(f"{prefix}-s{i}.jpg", "Swipe" if i == 1 else f"{i} of {len(items)}", big, body))
    return out


if __name__ == "__main__":
    make(*sys.argv[1:5])
