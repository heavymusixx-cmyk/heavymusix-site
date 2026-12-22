"""Draws HeavyMusix's own page art (images/art/*.svg): the stage behind every band page's poster block and the
metal city at night behind the shows pages. Original art, no outside images. Design review, Dec 22, 2026.
Run: python3 scripts/page_art.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story_art import BONE, BLOOD, HOT, INK, DEEP, skull  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "art")
DEFS = f"""<pattern id="d" width="9" height="9" patternUnits="userSpaceOnUse"><circle cx="4.5" cy="4.5" r="1.4" fill="#000" opacity=".55"/></pattern>
<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BONE}" stop-opacity=".34"/><stop offset="1" stop-color="{BONE}" stop-opacity="0"/></linearGradient>
<linearGradient id="rbeam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{HOT}" stop-opacity=".45"/><stop offset="1" stop-color="{HOT}" stop-opacity="0"/></linearGradient>"""


def crowd(w, base, seed, step=40, horns_every=3):
    r = random.Random(seed)
    out = []
    for i, x in enumerate(range(-20, w + 40, step)):
        h = r.randint(0, 26)
        y = base - h
        out.append(f'<circle cx="{x}" cy="{y}" r="16"/><rect x="{x - 22}" y="{y + 10}" width="44" height="90" rx="18"/>')
        if i % horns_every == 1:
            ax, ay = x + 15, y + 14
            a = r.choice((-14, 12, 20))
            out.append(f'<g transform="rotate({a} {ax} {ay})"><rect x="{ax - 5}" y="{ay - 60}" width="11" height="62" rx="5"/><rect x="{ax - 8}" y="{ay - 72}" width="17" height="15" rx="4"/>'
                       f'<rect x="{ax - 8}" y="{ay - 88}" width="5" height="18" rx="2"/><rect x="{ax + 4}" y="{ay - 88}" width="5" height="18" rx="2"/></g>')
    return f'<g fill="#030203">{"".join(out)}</g>'


def amp_stack(x, y, cols=2, rows=3, w=84, h=62):
    s = []
    for c in range(cols):
        for r_ in range(rows):
            X, Y = x + c * (w + 4), y + r_ * (h + 4)
            s.append(f'<rect x="{X}" y="{Y}" width="{w}" height="{h}" fill="#100b0c" stroke="#3a2b2d" stroke-width="3"/>'
                     f'<rect x="{X + 8}" y="{Y + 8}" width="{w - 16}" height="{h - 16}" fill="url(#d)" stroke="#2a1e20"/>')
        s.append(f'<rect x="{X}" y="{y - 22}" width="{w}" height="20" fill="#1a1112" stroke="#3a2b2d" stroke-width="3"/><circle cx="{X + 14}" cy="{y - 12}" r="3" fill="{HOT}"/>')
    return "".join(s)


def band_stage():
    W, H = 1200, 520
    lamps = [120, 260, 400, 520, 680, 800, 940, 1080]
    beams = "".join(f'<path d="M{x - 10} 46 {x - 150 + (i % 3) * 60} {H}H{x + 150 - (i % 2) * 70}Z" fill="url(#{"rbeam" if i % 2 else "beam"})"/>' for i, x in enumerate(lamps))
    truss = (f'<rect x="0" y="18" width="{W}" height="22" fill="#141011"/>'
             + "".join(f'<path d="M{x} 18 {x + 20} 40M{x + 20} 18 {x} 40" stroke="#3a2b2d" stroke-width="3"/>' for x in range(0, W, 20))
             + "".join(f'<rect x="{x - 14}" y="38" width="28" height="18" rx="3" fill="#1f1718"/><circle cx="{x}" cy="56" r="9" fill="{BONE if i % 2 == 0 else HOT}"/>' for i, x in enumerate(lamps)))
    smoke = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="40" fill="{BONE}" opacity=".05"/>' for x, y, rx in ((200, 360, 260), (600, 380, 320), (1000, 350, 260), (420, 330, 200), (820, 335, 220)))
    drums = (f'<rect x="470" y="352" width="260" height="30" fill="#140e0f" stroke="#3a2b2d" stroke-width="3"/>'
             f'<circle cx="600" cy="310" r="58" fill="#0e0a0b" stroke="{BONE}" stroke-opacity=".5" stroke-width="5"/>{skull(600, 312, .32, BONE, INK)}'
             f'<ellipse cx="520" cy="262" rx="40" ry="7" fill="#7a6a40" opacity=".8"/><path d="M520 262V352" stroke="#555" stroke-width="3"/>'
             f'<ellipse cx="690" cy="250" rx="46" ry="8" fill="#7a6a40" opacity=".8"/><path d="M690 250V352" stroke="#555" stroke-width="3"/>'
             f'<rect x="525" y="300" width="34" height="40" rx="6" fill="#1a1314" stroke="#3a2b2d" stroke-width="2"/><rect x="642" y="300" width="34" height="40" rx="6" fill="#1a1314" stroke="#3a2b2d" stroke-width="2"/>')
    mics = "".join(f'<path d="M{x} 382V300l18-26" stroke="#666" stroke-width="4" fill="none"/><rect x="{x + 14}" y="262" width="10" height="16" rx="4" transform="rotate(34 {x + 19} 270)" fill="#888"/>' for x in (300, 860))
    floor = f'<path d="M0 382H{W}V{H}H0Z" fill="#0a0708"/><path d="M0 382H{W}" stroke="{HOT}" stroke-width="3" opacity=".7"/>'
    body = (f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{beams}{truss}{smoke}{amp_stack(30, 190)}{amp_stack(996, 190)}{drums}{mics}{floor}'
            f'{crowd(W, 452, 7)}<rect width="{W}" height="{H}" fill="url(#d)" opacity=".7"/><rect width="{W}" height="{H}" fill="url(#vg)"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"><defs>{DEFS}'
            f'<radialGradient id="bg" cx="50%" cy="40%" r="70%"><stop offset="0" stop-color="{BLOOD}"/><stop offset=".55" stop-color="{DEEP}"/><stop offset="1" stop-color="{INK}"/></radialGradient>'
            f'<radialGradient id="vg" cx="50%" cy="45%" r="75%"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".8"/></radialGradient></defs>{body}</svg>')


def city_night():
    W, H = 1200, 600
    r = random.Random(42)
    sky = f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    moon = f'<circle cx="860" cy="170" r="110" fill="{HOT}"/><circle cx="860" cy="170" r="110" fill="url(#d)"/><circle cx="860" cy="170" r="150" fill="none" stroke="{HOT}" stroke-opacity=".25" stroke-width="2"/>'
    search = "".join(f'<path d="M{x} 470 {x + dx - 40} 0H{x + dx + 40}Z" fill="url(#beam)" opacity=".7"/>' for x, dx in ((260, -160), (300, 120), (980, -120), (1010, 200)))
    far, near = [], []
    x = 0
    while x < W:
        w = r.randint(40, 90)
        h = r.randint(90, 230)
        far.append(f'<rect x="{x}" y="{470 - h - 40}" width="{w}" height="{h + 40}"/>')
        x += w - 6
    x = -10
    wins = []
    while x < W:
        w = r.randint(60, 130)
        h = r.randint(80, 260)
        top = 470 - h
        near.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}"/>')
        if r.random() < .25:
            near.append(f'<path d="M{x + w / 2 - 2} {top}V{top - r.randint(30, 70)}h4V{top}Z"/>')   # antenna
        if r.random() < .2:
            near.append(f'<path d="M{x + 10} {top}l{w / 2 - 10}-{r.randint(30, 60)} {w / 2 - 10} {0}Z" transform="translate(0 0)"/>')
        for wy in range(top + 14, 460, 22):
            for wx in range(x + 10, x + w - 14, 18):
                if r.random() < .18:
                    wins.append(f'<rect x="{wx}" y="{wy}" width="8" height="10"/>')
        x += w + r.randint(-4, 10)
    club = (f'<g transform="translate(470 330)"><rect width="260" height="140" fill="#140c0d" stroke="#3a2b2d" stroke-width="3"/>'
            f'<rect x="-14" y="-6" width="288" height="52" fill="{BLOOD}" stroke="{BONE}" stroke-width="3"/>'
            + "".join(f'<circle cx="{bx}" cy="-6" r="4" fill="{BONE}"/><circle cx="{bx}" cy="46" r="4" fill="{BONE}"/>' for bx in range(-6, 280, 22))
            + f'<path d="M10 20H250" stroke="{BONE}" stroke-width="6" stroke-dasharray="26 10" opacity=".9"/>'
            f'<rect x="100" y="70" width="60" height="70" fill="{HOT}" opacity=".85"/><rect x="100" y="70" width="60" height="70" fill="url(#d)"/>'
            f'<rect x="20" y="66" width="56" height="40" fill="#2a1a1c" stroke="{BONE}" stroke-opacity=".4"/><rect x="184" y="66" width="56" height="40" fill="#2a1a1c" stroke="{BONE}" stroke-opacity=".4"/></g>')
    street = f'<path d="M0 470H{W}V{H}H0Z" fill="#060405"/><path d="M0 470H{W}" stroke="{HOT}" stroke-width="3" opacity=".6"/>'
    body = (f'{sky}{moon}{search}<g fill="#1d0f11">{"".join(far)}</g><g fill="#0d0809">{"".join(near)}</g><g fill="#e8c24a" opacity=".5">{"".join(wins)}</g>'
            f'{club}{street}{crowd(W, 540, 3, step=44)}<rect width="{W}" height="{H}" fill="url(#d)" opacity=".6"/><rect width="{W}" height="{H}" fill="url(#vg)"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"><defs>{DEFS}'
            f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset=".55" stop-color="{DEEP}"/><stop offset=".8" stop-color="{BLOOD}"/></linearGradient>'
            f'<radialGradient id="vg" cx="50%" cy="45%" r="80%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient></defs>{body}</svg>')


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("band-stage", band_stage()), ("city-night", city_night())):
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        print(name, len(svg), "bytes")
