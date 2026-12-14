"""Make docs/assets/banner.gif, the animated banner of the README.

The pixel art is original and uses no external files. The canvas is 480x160, shown at 2x. The loop
is 6 seconds long, with no visible start. The trucks and their risk labels are invented. Pillow is
necessary:

    python -m pip install pillow
    python scripts/make_banner.py
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

W, H, N, MS = 480, 160, 100, 60
OUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "banner.gif"

BG, INK, MUTED = (11, 14, 26), (232, 236, 245), (138, 147, 173)
AMBER, RED, GREEN, TEAL = (255, 176, 32), (229, 72, 77), (63, 182, 139), (54, 197, 214)
VIOLET, SLATE, DARK = (124, 108, 240), (93, 105, 138), (22, 27, 46)

_GLYPHS = """
A .###./#...#/#...#/#####/#...#/#...#/#...#
B ####./#...#/#...#/####./#...#/#...#/####.
C .###./#...#/#..../#..../#..../#...#/.###.
D ####./#...#/#...#/#...#/#...#/#...#/####.
E #####/#..../#..../####./#..../#..../#####
F #####/#..../#..../####./#..../#..../#....
G .###./#...#/#..../#.###/#...#/#...#/.###.
H #...#/#...#/#...#/#####/#...#/#...#/#...#
I #####/..#../..#../..#../..#../..#../#####
J ..###/...#./...#./...#./...#./#..#./.##..
K #...#/#..#./#.#../##.../#.#../#..#./#...#
L #..../#..../#..../#..../#..../#..../#####
M #...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#
N #...#/##..#/#.#.#/#..##/#...#/#...#/#...#
O .###./#...#/#...#/#...#/#...#/#...#/.###.
P ####./#...#/#...#/####./#..../#..../#....
Q .###./#...#/#...#/#...#/#.#.#/#..#./.##.#
R ####./#...#/#...#/####./#.#../#..#./#...#
S .####/#..../#..../.###./....#/....#/####.
T #####/..#../..#../..#../..#../..#../..#..
U #...#/#...#/#...#/#...#/#...#/#...#/.###.
V #...#/#...#/#...#/#...#/#...#/.#.#./..#..
W #...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#
X #...#/#...#/.#.#./..#../.#.#./#...#/#...#
Y #...#/#...#/.#.#./..#../..#../..#../..#..
Z #####/....#/...#./..#../.#.../#..../#####
0 .###./#...#/#..##/#.#.#/##..#/#...#/.###.
1 ..#../.##../..#../..#../..#../..#../.###.
2 .###./#...#/....#/...#./..#../.#.../#####
3 ####./....#/....#/.###./....#/....#/####.
4 ...#./..##./.#.#./#..#./#####/...#./...#.
5 #####/#..../####./....#/....#/#...#/.###.
6 .###./#..../#..../####./#...#/#...#/.###.
7 #####/....#/...#./..#../.#.../.#.../.#...
8 .###./#...#/#...#/.###./#...#/#...#/.###.
9 .###./#...#/#...#/.####/....#/....#/.###.
% ##..#/##.#./...#./..#../.#.../.#.##/#..##
. ...../...../...../...../...../.##../.##..
: ...../.##../.##../...../.##../.##../.....
- ...../...../...../#####/...../...../.....
> .#.../..#../...#./....#/...#./..#../.#...
? .###./#...#/....#/...#./..#../...../..#..
, ...../...../...../...../.##../..#../.#...
= ...../...../#####/...../#####/...../.....
+ ...../..#../..#../#####/..#../..#../.....
"""
FONT = {line[0]: line[2:].split("/") for line in _GLYPHS.strip().splitlines()}


def width(text, scale=1, gap=1):
    return len(text) * (5 + gap) * scale - gap * scale


def text(d, x, y, s, color, scale=1, shadow=None, colors=None, dy=None, gap=1):
    """Write text with the built-in font. ``colors`` and ``dy`` can use the letter index."""
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        ox = x + i * (5 + gap) * scale
        oy = y + (dy(i) if dy else 0)
        ink = colors(i) if colors else color
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "#":
                    px, py = ox + c * scale, oy + r * scale
                    if shadow:
                        off = max(1, scale // 2)
                        d.rectangle(
                            [px + off, py + off, px + off + scale - 1, py + off + scale - 1],
                            fill=shadow,
                        )
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "#":
                    px, py = ox + c * scale, oy + r * scale
                    d.rectangle([px, py, px + scale - 1, py + scale - 1], fill=ink)


def center(d, y, s, color, scale=1, **kw):
    text(d, (W - width(s, scale)) // 2, y, s, color, scale, **kw)


def mix(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def stars(d, t, count, bottom, seed=3):
    rng = random.Random(seed)
    for _ in range(count):
        x, y = rng.randrange(W), rng.randrange(bottom)
        phase, speed = rng.random(), rng.choice((1, 2, 3))
        glow = 0.5 + 0.5 * math.sin(2 * math.pi * (speed * t + phase))
        d.point((x, y), fill=mix(BG, INK, 0.15 + 0.65 * glow))
        if glow > 0.93 and rng.random() < 0.35:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                d.point((nx, ny), fill=mix(BG, INK, 0.45))


def semi(d, x, y, trailer, cab, spin=0):
    """A side view of a truck and trailer that points right. ``y`` is the road line."""
    d.rectangle([x, y - 18, x + 31, y - 5], fill=trailer)
    d.rectangle([x, y - 18, x + 31, y - 17], fill=mix(trailer, INK, 0.45))
    for k in range(x + 5, x + 30, 6):
        d.line([k, y - 15, k, y - 7], fill=mix(trailer, BG, 0.3))
    d.rectangle([x, y - 5, x + 44, y - 4], fill=SLATE)
    d.rectangle([x + 34, y - 15, x + 42, y - 5], fill=cab)
    d.rectangle([x + 43, y - 10, x + 45, y - 5], fill=cab)
    d.rectangle([x + 37, y - 13, x + 41, y - 10], fill=(150, 214, 232))
    d.point((x + 45, y - 6), fill=(255, 244, 190))
    d.rectangle([x, y - 8, x, y - 7], fill=RED)
    for wx in (x + 2, x + 9, x + 30, x + 39):
        d.rectangle([wx + 1, y - 5, wx + 4, y], fill=(5, 6, 12))
        d.rectangle([wx, y - 4, wx + 5, y - 1], fill=(5, 6, 12))
        hx, hy = ((2, 2), (3, 2), (3, 3), (2, 3))[spin % 4]
        d.point((wx + hx, y - 5 + hy), fill=MUTED)


def night_highway(i):
    t = i / N
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    horizon = 94
    bands = [(11, 14, 30), (17, 18, 42), (27, 22, 56), (45, 28, 70), (78, 36, 78), (128, 52, 76)]
    for k, c in enumerate(bands):
        d.rectangle([0, 40 + k * 9, W, 40 + k * 9 + 9], fill=c)
    d.rectangle([0, 0, W, 40], fill=bands[0])
    stars(d, t, 90, 62)
    d.ellipse([418, 10, 438, 30], fill=(244, 232, 196))
    d.ellipse([425, 7, 443, 25], fill=bands[0])

    rng = random.Random(11)
    pts = [(0, horizon)]
    x = 0
    while x < W:
        x += rng.randrange(18, 34)
        pts.append((x, horizon - rng.randrange(6, 24)))
    pts += [(W, horizon)]
    d.polygon(pts, fill=(24, 17, 44))
    for _ in range(90):
        cx, cy = rng.randrange(W), rng.randrange(horizon - 7, horizon)
        lit = math.sin(2 * math.pi * (rng.choice((1, 2)) * t + rng.random())) > -0.6
        d.point((cx, cy), fill=(255, 201, 92) if lit else (70, 52, 70))

    d.rectangle([0, horizon, W, horizon + 2], fill=(60, 64, 86))
    d.rectangle([0, horizon + 3, W, 147], fill=(24, 27, 40))
    for k in range(0, W, 24):
        d.line(
            [k - int(t * 48) % 24, horizon - 4, k - int(t * 48) % 24, horizon], fill=(60, 64, 86)
        )
    d.line([0, horizon - 4, W, horizon - 4], fill=(90, 96, 122))
    for k in range(-1, W // 40 + 2):
        x0 = k * 40 - int(t * 360) % 40
        d.rectangle([x0, 121, x0 + 18, 122], fill=(226, 196, 96))
    d.rectangle([0, 146, W, 147], fill=(200, 204, 220))

    # The title, with a light that moves across it.
    title = "HAMMERLANE"
    tx = (W - width(title, 5)) // 2
    text(d, tx, 14, title, AMBER, 5, shadow=(92, 30, 40))
    sweep = tx - 60 + ease((t * 1.6) % 1.6) * (width(title, 5) + 120)
    px = im.load()
    for y in range(14, 49):
        for x in range(tx, tx + width(title, 5)):
            if px[x, y] == AMBER and 0 <= x + (y - 14) // 2 - sweep < 12:
                px[x, y] = (255, 240, 196)

    gantry = 330
    lane_top, lane_bottom = 119, 143
    fleet = [
        (lane_top, 0, 1, (78, 92, 140), TEAL, ("LOW", GREEN)),
        (lane_top, 270, 1, (120, 84, 120), AMBER, ("HIGH", RED)),
        (lane_bottom, 120, 2, (196, 202, 220), RED, ("LOW", GREEN)),
        (lane_bottom, 400, 2, (58, 122, 118), VIOLET, ("MEDIUM", AMBER)),
    ]
    span = W + 70
    for y, x0, laps, trailer, cab, tag in fleet:
        x = (x0 + laps * span * t) % span - 56
        xi = int(x)
        semi(d, xi, y, trailer, cab, spin=i)
        if x + 45 > gantry:
            label, color = tag
            w = width(label) + 7
            near = y == lane_bottom
            bx, by = (xi + 49, y - 13) if near else (xi + 22 - w // 2, y - 31)
            d.rectangle([bx, by, bx + w - 1, by + 10], fill=color)
            if near:
                d.polygon([(bx - 1, by + 3), (bx - 1, by + 7), (bx - 3, by + 5)], fill=color)
            else:
                tip = bx + w // 2
                d.polygon([(tip - 2, by + 11), (tip + 2, by + 11), (tip, by + 13)], fill=color)
            text(d, bx + 4, by + 2, label, BG)

    # The scanner frame in front of the lanes.
    d.rectangle([gantry, 66, gantry + 2, 146], fill=(120, 128, 158))
    d.rectangle([gantry - 18, 62, gantry + 20, 70], fill=(120, 128, 158))
    d.rectangle([gantry - 16, 64, gantry + 18, 68], fill=DARK)
    for k in range(6):
        on = (i // 4 + k) % 6 < 2
        d.rectangle(
            [gantry - 13 + k * 6, 65, gantry - 11 + k * 6, 67], fill=TEAL if on else (40, 70, 84)
        )
    scan = 71 + (i * 3) % 75
    for k in range(0, 8):
        d.point((gantry - 2 - (k * 2), scan), fill=mix(TEAL, (24, 27, 40), k / 8))
        d.point((gantry + 4 + (k * 2), scan), fill=mix(TEAL, (24, 27, 40), k / 8))

    d.rectangle([0, 148, W, H], fill=(8, 9, 17))
    center(d, 151, "WHICH CARRIERS WILL CRASH NEXT YEAR?", INK)
    return im


def main():
    frames = [night_highway(i) for i in range(N)]
    # All frames use one palette, so the flat colors stay stable.
    strip = Image.new("RGB", (W, H * (N // 4)))
    for k in range(N // 4):
        strip.paste(frames[k * 4], (0, k * H))
    palette = strip.quantize(colors=255, dither=Image.Dither.NONE)
    out = [
        f.quantize(palette=palette, dither=Image.Dither.NONE).resize(
            (W * 2, H * 2), Image.Resampling.NEAREST
        )
        for f in frames
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out[0].save(OUT, save_all=True, append_images=out[1:], duration=MS, loop=0, disposal=1)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
