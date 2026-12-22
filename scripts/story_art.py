"""Draws HeavyMusix's own story art (images/story/*.svg): gig-poster style pictures for news stories,
the news list and the home page. Original art, no outside images. Design review, Dec 21, 2026.
Run: python3 scripts/story_art.py  (rewrites the six SVGs; each stays a few KB so pages stay fast).
Every picture is 800x400 and keeps its subject in the middle 5:2 band, because the news list crops it."""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images", "story")
BONE, BLOOD, HOT, INK, DEEP = "#efe7d6", "#a3121b", "#ff4a52", "#0b0809", "#1c0d0f"


def rays(cx, cy, n=28, r=900, color=BLOOD, op=.22):
    """Poster sunburst: n wedges, every other one filled."""
    d = []
    for i in range(0, n, 2):
        a1, a2 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        d.append(f"M{cx} {cy}L{cx + r * math.cos(a1):.0f} {cy + r * math.sin(a1):.0f}L{cx + r * math.cos(a2):.0f} {cy + r * math.sin(a2):.0f}Z")
    return f'<path d="{"".join(d)}" fill="{color}" opacity="{op}"/>'


def frame(body, glow_y="55%", glow=BLOOD):
    """Shared poster frame: dark ground, red glow, halftone dots, vignette and a bone border."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 400" width="800" height="400">
<defs><radialGradient id="g" cx="50%" cy="{glow_y}" r="65%"><stop offset="0" stop-color="{glow}"/><stop offset=".55" stop-color="{DEEP}"/><stop offset="1" stop-color="{INK}"/></radialGradient>
<pattern id="d" width="10" height="10" patternUnits="userSpaceOnUse"><circle cx="5" cy="5" r="1.6" fill="#000" opacity=".5"/></pattern>
<radialGradient id="v" cx="50%" cy="50%" r="75%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".85"/></radialGradient></defs>
<rect width="800" height="400" fill="url(#g)"/>
{body}
<rect width="800" height="400" fill="url(#d)"/><rect width="800" height="400" fill="url(#v)"/>
</svg>
"""


def skull(x, y, s=1, fill=BONE, ink=INK):
    teeth = "".join(f'<path d="M{t} 46V76"/>' for t in range(-30, 31, 12))
    return f"""<g transform="translate({x} {y}) scale({s})"><path fill="{fill}" d="M-80-12C-80-72-44-104 0-104S80-72 80-12C80 14 70 30 58 38V64C58 72 51 78 42 78H-42C-51 78-58 72-58 64V38C-70 30-80 14-80-12Z"/>
<g fill="{ink}"><path d="M-54-10C-54-36-14-36-12-8-12 12-28 20-40 16-50 12-54 4-54-10Z"/><path d="M54-10C54-36 14-36 12-8 12 12 28 20 40 16 50 12 54 4 54-10Z"/><path d="M0 18-11 40 0 35 11 40Z"/></g>
<g stroke="{ink}" stroke-width="4">{teeth}<path d="M-46 60H46"/></g><path d="M-24-96-14-70-26-52" fill="none" stroke="{ink}" stroke-width="3"/></g>"""


def bolt(x, y, s=1, fill=HOT):
    return f'<path transform="translate({x} {y}) scale({s})" fill="{fill}" d="M14 0 0 44H16L6 84 38 30H20L32 0Z"/>'


ART = {}

# Metal news: a skull under a burst of rays, lightning either side.
ART["news"] = frame(rays(400, 210) + skull(400, 200, 1.05) + bolt(230, 150, 1.2) + bolt(530, 150, 1.2)
                    + f'<path d="M0 318H800V400H0Z" fill="{INK}"/><path d="M0 318H800" stroke="{HOT}" stroke-width="4"/>')

# Tours and shows: the tour van on a highway into the mountains, under a blood moon and stage beams.
_beams = "".join(f'<path d="M{x} 0 {x - 70} 400H{x + 70}Z" fill="{BONE}" opacity=".05"/>' for x in (150, 400, 650))
ART["tours"] = frame(_beams + f"""<circle cx="590" cy="118" r="62" fill="{HOT}"/><circle cx="590" cy="118" r="62" fill="url(#d)"/>
<path d="M0 250 120 170 210 220 330 130 450 215 560 160 680 225 800 175V400H0Z" fill="#2a1416"/>
<path d="M0 290 160 230 300 270 440 215 600 280 800 240V400H0Z" fill="#170b0c"/>
<path d="M372 250H428L660 400H140Z" fill="#241a1b"/>
<g fill="{BONE}"><path d="M398 276h4v10h-4zM396 302h8v16h-8zM393 340h14v26h-14z"/></g>
<g transform="translate(272 186) scale(1.5)"><path d="M10 58V20C10 9 18 0 30 0H140C152 0 160 9 160 20V58Z" fill="{BONE}"/>
<path d="M22 12H74V34H22ZM84 12H148V34H84Z" fill="{INK}"/><path d="M10 40H160V48H10Z" fill="{BLOOD}"/>
<circle cx="40" cy="60" r="13" fill="{INK}"/><circle cx="130" cy="60" r="13" fill="{INK}"/><circle cx="40" cy="60" r="5" fill="{BONE}"/><circle cx="130" cy="60" r="5" fill="{BONE}"/>
<path d="M16 50h10v6H16zM144 50h10v6h-10z" fill="{HOT}"/></g>""", glow_y="30%")

# New releases: a vinyl record sliding out of a black sleeve with a skull label.
_grooves = "".join(f'<circle cx="470" cy="200" r="{r}"/>' for r in range(70, 150, 12))
ART["releases"] = frame(rays(470, 200, op=.16) + f"""<circle cx="470" cy="200" r="150" fill="{INK}"/>
<g fill="none" stroke="#3a2b2d" stroke-width="2">{_grooves}</g><path d="M380 90A150 150 0 0 1 560 90" fill="none" stroke="{BONE}" stroke-opacity=".25" stroke-width="6"/>
<circle cx="470" cy="200" r="52" fill="{BLOOD}"/>{skull(470, 200, .3, BONE, BLOOD)}<circle cx="470" cy="200" r="4" fill="{INK}"/>
<g transform="rotate(-4 290 200)"><rect x="170" y="70" width="250" height="260" fill="{INK}" stroke="{BONE}" stroke-width="3"/>
<path d="M190 300 295 120 400 300Z" fill="none" stroke="{HOT}" stroke-width="6"/><circle cx="295" cy="235" r="24" fill="{HOT}"/>
<path d="M170 70h250v14H170z" fill="{BLOOD}"/></g>""")

# Arizona: saguaros and a steer skull in the desert under a huge striped sun.
_stripes = "".join(f'<rect x="250" y="{y}" width="300" height="{h}" fill="{INK}"/>' for y, h in ((176, 6), (196, 9), (218, 12), (242, 16)))


def saguaro(x, base, h, flip=1):
    w = 22
    return (f'<g transform="translate({x} {base}) scale({flip} 1)" fill="{INK}"><rect x="{-w / 2}" y="{-h}" width="{w}" height="{h}" rx="11"/>'
            f'<path d="M-11 {-h * .45}H-38V{-h * .8}a11 11 0 0 1 22 0V{-h * .6}H-11Z"/><path d="M11 {-h * .55}H34V{-h * .9}a11 11 0 0 0-22 0V{-h * .7}H11Z" transform="translate(4 0)"/></g>')


ART["arizona"] = frame(rays(400, 260, op=.18) + f"""<circle cx="400" cy="230" r="150" fill="{HOT}"/>{_stripes}
<path d="M0 290 90 250H190L230 290H340L360 270H470L500 290H610L640 255H740L800 290V400H0Z" fill="#2a1012"/>
<path d="M0 320H800V400H0Z" fill="{INK}"/>{saguaro(120, 330, 190)}{saguaro(690, 330, 160, -1)}{saguaro(600, 330, 90)}
""", glow_y="65%")

# Throwback: a cassette with its tape spilling out, over a retro sunburst.
_tape = f'<path d="M330 236C300 300 210 270 180 330S90 380 40 360" fill="none" stroke="#5a3a2a" stroke-width="7"/><path d="M470 236C520 300 600 250 640 320S730 360 780 330" fill="none" stroke="#5a3a2a" stroke-width="7"/>'
ART["throwback"] = frame(rays(400, 200, op=.2) + _tape + f"""<g transform="rotate(-5 400 200)"><rect x="230" y="96" width="340" height="208" rx="16" fill="{BONE}"/>
<rect x="256" y="116" width="288" height="78" fill="{BLOOD}"/><path d="M256 140H544M256 166H544" stroke="{INK}" stroke-opacity=".35" stroke-width="3"/>
<rect x="296" y="202" width="208" height="62" rx="31" fill="{INK}"/><circle cx="340" cy="233" r="22" fill="{BONE}"/><circle cx="460" cy="233" r="22" fill="{BONE}"/>
<g fill="{INK}"><circle cx="340" cy="233" r="8"/><circle cx="460" cy="233" r="8"/></g><rect x="372" y="218" width="56" height="30" fill="#3a2b2d"/>
<path d="M290 304 310 278H490L510 304Z" fill="#d4cab5"/><circle cx="330" cy="292" r="5" fill="{INK}"/><circle cx="470" cy="292" r="5" fill="{INK}"/></g>""")

# Everything else: the amp wall on stage, beams and a crowd with horns up.
_amps = "".join(f'<g transform="translate({x} {y})"><rect width="96" height="74" fill="{INK}" stroke="#3a2b2d" stroke-width="3"/><rect x="10" y="10" width="76" height="54" fill="url(#d)" stroke="#2a1e20"/><path d="M8 4h20v3H8z" fill="{BONE}" opacity=".6"/></g>'
                for x in (130, 232, 474, 576) for y in (120, 198))
_crowd = []
for i, x in enumerate(range(-10, 820, 46)):
    h = 22 + (i * 37) % 26
    _crowd.append(f'<circle cx="{x}" cy="{352 - h}" r="17"/><rect x="{x - 22}" y="{352 - h + 12}" width="44" height="80" rx="18"/>')
    if i % 3 == 1:   # horns up
        ax, ay = x + 16, 352 - h + 16
        _crowd.append(f'<g transform="rotate(18 {ax} {ay})"><rect x="{ax - 5}" y="{ay - 62}" width="11" height="64" rx="5"/><rect x="{ax - 8}" y="{ay - 74}" width="17" height="15" rx="4"/>'
                      f'<rect x="{ax - 8}" y="{ay - 90}" width="5" height="18" rx="2"/><rect x="{ax + 4}" y="{ay - 90}" width="5" height="18" rx="2"/></g>')
ART["default"] = frame(f"""<path d="M240 0 140 400H300Z" fill="{HOT}" opacity=".18"/><path d="M560 0 500 400H660Z" fill="{HOT}" opacity=".18"/><path d="M400 0 330 400H470Z" fill="{BONE}" opacity=".08"/>
<rect x="100" y="276" width="600" height="14" fill="#2a1e20"/>{_amps}{skull(400, 190, .9)}{bolt(320, 70, .9)}{bolt(450, 70, .9)}
<g fill="#050405">{''.join(_crowd)}</g>""", glow_y="40%")

if __name__ == "__main__":
    for name, svg in ART.items():
        svg = "\n".join(line.strip() for line in svg.splitlines())
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg)
        print(name, len(svg), "bytes")
