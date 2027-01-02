"""Generates every Improved Berries branding image into ../ (the branding folder).

Run from anywhere:  python3 branding/src/generate.py [image ...]
Name images (paths under branding/, for example badges/minecraft.png) to redraw only those.
Needs Pillow. Everything is drawn at 1x and saved scaled up with nearest-neighbour (crisp pixels).
What moves is saved as a PNG and as a GIF. `at` is the number of the frame everywhere: frame 0 is the PNG, so whatever
is not in it (steam, the fox) has to be out of sight then, and a whole loop later as well.
"""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pixelkit import BIG, SMALL, Canvas, dilate, fancy_text, hex_rgba as C, mix, plain_text, save_gif, shift  # noqa: E402
import sprites as S  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
REPO = os.path.dirname(OUT)
# The item textures and the in-game mod icon are shared by every Gradle build.
SHARED = os.path.join(REPO, "shared", "resources")
TEXTURES = os.path.join(SHARED, "assets", "improved_berries", "textures", "item")
# The images to redraw, from the command line; empty means all of them.
ONLY = set()

sys.path.insert(0, os.path.join(REPO, "tools"))
import versions  # noqa: E402

SCALE = 4  # output pixels per art pixel
FRAMES = 24  # in the GIFs of the icon, the headers and the features
LONG = 48  # in the wider ones: banner, footer and (with two more) recipes
FRAME_TIME = 80  # milliseconds

# ---------------------------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------------------------
SKY = [C(h) for h in ("2a1636", "3a1b45", "4f2154", "68295d", "843363", "a34264", "c05663", "d96f62", "eb8e66",
                      "f5ae70")]
NIGHT = [C(h) for h in ("2a1636", "351a42", "432050", "52265a")]
FAR_TREES = C("7c3462")
NEAR_TREES = C("4d1f47")
GRASS = [C("8fd45a"), C("5aa53c"), C("3f8a36")]
DIRT = [C("7a4a2e"), C("5e3622"), C("44261a")]
CREAM = [C("fffaf0"), C("ffeccc"), C("f6d3a6")]
BERRY_TEXT = [C("ffb0a8"), C("ff6e6e"), C("e23a4c"), C("b4203a")]
GOLD = C("ffd45c")
WHITE = C("fff6ee")
SHADOW = C("1e0c1a")
PANEL = C("2b1530")
PANEL_LIGHT = C("45224a")
BORDER_LIGHT = C("ffb9a0")


def tex(name):
    return Image.open(os.path.join(TEXTURES, f"{name}.png")).convert("RGBA")


def save(cv, rel, factor=SCALE, path=None):
    if ONLY and rel not in ONLY:
        return None
    path = path or os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv.save(path, factor)
    return path


def save_moving(draw, name, frames, factor=SCALE):
    """Saves frame 0 as a PNG and all of them as a GIF. draw(at) returns the canvas of one frame."""
    written = [save(draw(0), f"{name}.png", factor)]
    if not ONLY or f"{name}.gif" in ONLY:
        written.append(os.path.join(OUT, f"{name}.gif"))
        save_gif([draw(at).img for at in range(frames)], written[-1], factor, FRAME_TIME)
    return written


# ---------------------------------------------------------------------------------------------
# Movement
# ---------------------------------------------------------------------------------------------

def swing(at, frames, reach, lag=0.0):
    """Goes to and fro once per loop. It is 0 in frame 0, also for things that lag behind the others."""
    return reach * math.sin(at / frames * math.tau - lag) + reach * math.sin(lag)


def fade(at, first, steps):
    """1 most of the time, but from frame `first` on one after another of `steps`."""
    return steps[at - first] if 0 <= at - first < len(steps) else 1


# ---------------------------------------------------------------------------------------------
# Scenery helpers
# ---------------------------------------------------------------------------------------------

def frame(cv, x, y, w, h, r=3, inner=None):
    """Dark rounded outline (and an optional light inner line) around the whole image."""
    outer = cv.rounded_mask(x, y, w, h, r)
    inside = cv.rounded_mask(x + 1, y + 1, w - 2, h - 2, max(0, r - 1))
    # clear outside the rounded corners
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if (xx, yy) not in outer:
                cv.px[xx, yy] = (0, 0, 0, 0)
    for p in outer - inside:
        cv.put(*p, SHADOW)
    if inner is not None:
        inside2 = cv.rounded_mask(x + 2, y + 2, w - 4, h - 4, max(0, r - 2))
        for p in inside - inside2:
            cv.put(*p, inner)


def sky(cv, x, y, w, h, stops=SKY):
    cv.vgradient({(xx, yy) for xx in range(x, x + w) for yy in range(y, y + h)}, stops)


def stars(cv, x, y, w, h, n, seed, at=0, frames=FRAMES):
    """Every star goes out once per loop, each at its own time."""
    rnd = random.Random(seed)
    for i in range(n):
        sx, sy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        light = fade(at, 1 + i * 7 % (frames - 6), (0.5, 0, 0, 0, 0.5))
        cv.put(sx, sy, C("ffe8f0", round(rnd.choice((110, 160, 220)) * light)))


def sparkle(cv, x, y, big=False, color=C("fff2d6")):
    cv.put(x, y, color)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.put(x + d[0], y + d[1], mix(color, C("ffd27a"), 0.3)[:3] + (200,))
    if big:
        for d in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            cv.put(x + d[0], y + d[1], color[:3] + (120,))


def twinkle(cv, x, y, since, big=False):
    """A sparkle that went out `since` frames ago, by way of a single dot, and comes back the same way."""
    if since in (0, 1, 6, 7):
        cv.put(x, y, C("fff2d6"))
    elif not 2 <= since <= 5:
        sparkle(cv, x, y, big=big)


def firefly(cv, x, y, light=1.0):
    cv.glow(x, y, (255, 230, 120), 0.9 * light)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.glow(x + d[0], y + d[1], (255, 190, 80), 0.28 * light)


def fireflies(cv, places, halo, at):
    """They wander around their place, and every one goes out for a moment."""
    for i, (x, y) in enumerate(places, 1):
        x += round(swing(at, LONG, 2.6, i * 1.9))
        y += round(swing(at * 2, LONG, 1.6, i * 2.3))
        light = fade(at, 4 + i * 17 % 30, (0.7, 0.4, 0.2, 0, 0, 0, 0.2, 0.4, 0.7))
        S.glow_halo(cv, x - 1, y - 1, 3, halo * light)
        firefly(cv, x, y, light)


def bush(cv, x, y, w, h, seed, berries, at=0, frames=FRAMES):
    """A sweet berry bush that leans in the wind. Its berries shine in turns."""
    lit = [i for i in range(berries) if 0 <= at - (2 + i * 11 % (frames - 6)) < 4]
    S.paste_leaning(cv, S.bush(w, h, seed=seed, berries=berries, lit=lit), x, y, swing(at, frames, 0.9, x / 60))


def vine(cv, x, length, seed, berries, at=0, frames=FRAMES):
    """A glow berry vine that sways in the wind, while a light runs down its berries."""
    S.vine(cv, x, 0, length, seed=seed, berries=berries, swing=swing(at, frames, 1.4, x / 40),
           shine=lambda number: 1 - fade(at, 3 + (x * 5 + number * 4) % (frames - 14), (0.7, 0.4, 0, 0, 0, 0, 0.4, 0.7)))


def steam(cv, x, y, w, at, wisps, frames=LONG, high=14, length=7):
    """Wavy wisps of steam, one after another, rise from the `w` pixels to the right of (x, y). None is left at the
    end."""
    for i in range(wisps):
        top = at - 1 - i * (frames - high - length - 1) // max(1, wisps - 1)
        for up in range(max(0, top - length + 1), min(top, high) + 1):
            px = x + i * 9 % w + round(1.3 * math.sin(up / 2 + i * 2))
            thick = min(top - up, up - top + length - 1)  # 0 at both ends
            light = (0.35 + 0.2 * min(2, thick)) * (1 - up / (high + 3))
            cv.rect(px, y - up, 2 if thick else 1, 1, C("fff2e0", round(210 * light)))


def spruce(cv, x, base, h, color):
    """Simple spruce silhouette: stacked triangles."""
    for i in range(h):
        y = base - i
        half = max(0, (h - i) // 3 + (1 if (i % 4) < 2 else 0))
        cv.hline(x - half, y, half * 2 + 1, color)
    cv.vline(x, base - h - 1, 2, color)


def treeline(cv, x0, x1, base, color, seed, hmin, hmax, step=(5, 9)):
    rnd = random.Random(seed)
    x = x0 - 4
    while x < x1 + 4:
        spruce(cv, x, base, rnd.randint(hmin, hmax), color)
        x += rnd.randint(*step)
    cv.rect(x0, base, x1 - x0, cv.h - base, color)


def ground(cv, x, y, w, h, seed=1, at=0):
    """A gust of wind runs through the blades of grass, once per loop."""
    rnd = random.Random(seed)
    gust = x - 15 + at * (w + 30) / LONG
    for xx in range(x, x + w):
        top = y + (1 if (xx * 7 + seed) % 11 == 0 else 0)
        for yy in range(top, y + h):
            d = yy - top
            if d == 0:
                c = GRASS[0] if rnd.random() < 0.55 else GRASS[1]
            elif d < 3:
                c = GRASS[1] if d == 1 else GRASS[2]
            else:
                c = DIRT[0] if d < 5 else DIRT[1] if d < 8 else DIRT[2]
                if rnd.random() < 0.08:
                    c = DIRT[2] if c != DIRT[2] else DIRT[1]
            cv.put(xx, yy, c)
        if rnd.random() < 0.25:
            cv.put(xx + (1 if abs(xx - gust) < 8 else 0), top - 1, GRASS[1])


def sun(cv, cx, cy, d):
    m = S.disc_mask(d)
    for (x, y) in m:
        t = (y - d / 2) / d
        c = C("fff1b8") if t < -0.25 else C("ffd884") if t < 0.1 else C("ffbd66")
        cv.put(cx + x - d // 2, cy + y - d // 2, c)
    halo = dilate(dilate(m)) - m
    for (x, y) in halo:
        cv.glow(cx + x - d // 2, cy + y - d // 2, (255, 200, 120), 0.18)


# ---------------------------------------------------------------------------------------------
# Banner
# ---------------------------------------------------------------------------------------------

def banner(at=0):
    W, H = 320, 100
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H - 18)
    stars(cv, 0, 0, W, 34, 60, seed=4, at=at, frames=LONG)
    sun(cv, 92, 42, 26)
    treeline(cv, 0, W, 78, FAR_TREES, seed=11, hmin=10, hmax=20)
    treeline(cv, 0, W, 86, NEAR_TREES, seed=23, hmin=8, hmax=16, step=(4, 8))
    ground(cv, 0, 88, W, 12, at=at)

    # left illustration
    peeking_fox(cv, 65, 56, at)
    bush(cv, 64, 60, 46, 30, seed=5, berries=10, at=at, frames=LONG)
    bush(cv, 4, 46, 72, 46, seed=7, berries=20, at=at, frames=LONG)
    for (vx, vlen, seed) in ((12, 24, 3), (34, 34, 8), (58, 20, 5), (104, 28, 13)):
        vine(cv, vx, vlen, seed=seed, berries=2, at=at, frames=LONG)
    cv.paste(S.pie(34, 17), 56, 76)
    steam(cv, 63, 76, 20, at, wisps=7, high=12)
    cv.paste(S.bottle(S.BERRY, at=at), 90, 66)
    cv.paste(S.bottle(S.GLOW, at=max(0, at - 6)), 102, 68)
    fireflies(cv, ((80, 58), (116, 60), (24, 40), (114, 30), (70, 30), (46, 24)), 0.7, at)

    # title block
    tx0, tx1 = 120, 316
    title_w = BIG.width("Improved", 2) + BIG.space * 2 + BIG.width("Berries", 2) + 2
    x = tx0 + (tx1 - tx0 - title_w) // 2
    y = 12
    x += fancy_text(cv, "Improved", x, y, CREAM, SHADOW, shadow=C("3a1030"), highlight=C("ffffff"))
    x += BIG.space * 2 + 2
    fancy_text(cv, "Berries", x, y, BERRY_TEXT, SHADOW, shadow=C("3a1030"), highlight=C("ffd0c8"))

    lines = [("Bake berries into pies and wine.", WHITE), ("Sweet or glowing, all delicious!", GOLD)]
    ly = 38
    for text, color in lines:
        lw = BIG.width(text)
        plain_text(cv, text, tx0 + (tx1 - tx0 - lw) // 2, ly, color, shadow=SHADOW)
        ly += 11

    # Minecraft versions are on the badge under the banner, so the banner needn't change with every port.
    pills = ["FABRIC", "FORGE", "NEOFORGE"]
    widths = [BIG.width(p) + 7 for p in pills]
    gap = 2
    total = sum(widths) + gap * (len(pills) - 1)
    px_ = tx0 + (tx1 - tx0 - total) // 2
    for p, w in zip(pills, widths):
        pill(cv, px_, 63, w, p)
        px_ += w + gap

    frame(cv, 0, 0, W, H, r=3, inner=C("ffd2b0", 90))
    return cv


def peeking_fox(cv, x, y, at):
    """Foxes love sweet berries: one looks out from behind the bush, and hides again."""
    down = {8: 9, 9: 5, 10: 2, 11: 0, 34: 2, 35: 5, 36: 9}.get(at, 0 if 11 < at < 34 else 14)
    look = -1 if 16 <= at < 20 else 1 if 24 <= at < 30 else 0
    if down < 14:
        cv.paste(S.fox(blink=at in (14, 15, 22, 23, 32, 33), look=look, twitch=at in (18, 19, 28, 29)), x, y + down)


def pill(cv, x, y, w, text, fill=PANEL, border=BORDER_LIGHT, color=CREAM[1]):
    h = 13
    m = cv.rounded_mask(x, y, w, h, 1)
    inner = cv.rounded_mask(x + 1, y + 1, w - 2, h - 2, 0)
    for p in m - inner:
        cv.put(*p, SHADOW)
    inner2 = cv.rounded_mask(x + 2, y + 2, w - 4, h - 4, 0)
    for p in inner - inner2:
        cv.put(*p, border)
    for p in inner2:
        cv.put(*p, fill)
    plain_text(cv, text, x + 4, y + 3, color)


def gold_slot(cv, x, y, size=22):
    slot(cv, x, y, size, border=GOLD)
    cv.hline(x, y, size, C("b8862a"))
    cv.vline(x, y, size, C("b8862a"))
    cv.rect(x + 1, y + 1, size - 2, size - 2, C("231024"))


# ---------------------------------------------------------------------------------------------
# Icon / logo
# ---------------------------------------------------------------------------------------------

def icon(at=0):
    """Frame 0 is the still icon, the others are only for icon.gif."""
    glow = round(3 * (1 - math.cos(at / FRAMES * math.tau)) / 2) / 3  # the glow berries light up in three steps
    sway = [round(swing(at, FRAMES, 1.3, lag)) for lag in (0.0, 0.5)]
    N = 32
    cv = Canvas(N, N)
    sky(cv, 0, 0, N, N, [C(h) for h in ("3a1b45", "5a2459", "7f3262", "a64665", "cc6163", "e7845f")])
    clear = cv.img.copy()
    stars(cv, 2, 2, 28, 10, 7, seed=9)
    lit = [(x, y) for y in range(N) for x in range(N) if cv.get(x, y) != clear.getpixel((x, y))]
    for i, star in enumerate(lit):
        if at and (at + i * 7) % FRAMES < 5:
            cv.put(*star, clear.getpixel(star))
    # the sparkles go out in turns, by way of a single dot
    for x, y, out in ((26, 6, 6), (5, 13, 15)):
        twinkle(cv, x, y, at - out)
    # hanging glow berries on the right, swaying on their vine
    for y in range(0, 9):
        dx = (1 if y > 4 else 0) + round(sway[0] * y / 8)
        cv.put(22 + dx, y, S.LEAF["dark"])
        cv.put(23 + dx, y, S.LEAF["base"])
    cv.put(25 + round(sway[0] * 3 / 8), 3, S.LEAF["light"])
    if glow:
        S.glow_halo(cv, 21 + sway[0], 8, 6, strength=glow)
    S.glow_berry(cv, 21 + sway[0], 8, 6, halo=False)
    S.glow_berry(cv, 25 + sway[1], 12, 4, halo=False)
    # pie
    cv.paste(S.pie(28, 15), 2, 16)
    # sweet berry sprig on the pie
    for (x, y) in ((11, 9), (12, 10), (13, 11), (10, 11), (14, 12)):
        cv.put(x, y, S.LEAF["dark"])
    S.leaf(cv, 5, 6 - (1 if 6 <= at < 11 else 0))
    S.leaf(cv, 12, 4 - (1 if 9 <= at < 14 else 0), flip=True)
    S.berry(cv, 7, 12 - S.hop(at, 4), 6)
    S.berry(cv, 13, 13 - S.hop(at, 7), 6)
    S.berry(cv, 10, 16 - S.hop(at, 10), 5)
    frame(cv, 0, 0, N, N, r=3, inner=C("ffd2b0", 110))
    return cv


# ---------------------------------------------------------------------------------------------
# Section headers
# ---------------------------------------------------------------------------------------------

def header(title, icon_cv, seed, at=0):
    W, H = 320, 28
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H, SKY[1:9:2] + [SKY[8]])
    stars(cv, 120, 2, 196, 14, 26, seed=seed, at=at)
    rnd = random.Random(seed)
    for i in range(3):
        twinkle(cv, rnd.randint(150, 300), rnd.randint(4, 14), at - 2 - i * 6, big=rnd.random() < 0.4)
    treeline(cv, 150, W, 26, mix(FAR_TREES, SKY[7], 0.25), seed=seed + 1, hmin=5, hmax=10)
    for i, bx in enumerate(range(236, 320, 26)):
        bush(cv, bx, 17, 30, 14, seed=seed + i, berries=3, at=at)
    vine(cv, 300 - (seed % 3) * 9, 12 + seed % 6, seed=seed, berries=1, at=at)
    # icon tile
    tile(cv, 5, 4, 20, icon_cv)
    fancy_text(cv, title, 32, 7, CREAM, SHADOW, shadow=C("3a1030"), highlight=C("ffffff"))
    frame(cv, 0, 0, W, H, r=2, inner=C("ffd2b0", 80))
    return cv


def tile(cv, x, y, size, icon_cv, fill=PANEL):
    m = cv.rounded_mask(x, y, size, size, 1)
    inner = cv.rounded_mask(x + 1, y + 1, size - 2, size - 2, 0)
    for p in m - inner:
        cv.put(*p, SHADOW)
    for p in inner:
        cv.put(*p, fill)
    for xx in range(x + 1, x + size - 1):
        cv.put(xx, y + 1, PANEL_LIGHT)
    off = (size - 16) // 2
    cv.paste(icon_cv, x + off, y + off)


def as_canvas(img):
    cv = Canvas(img.width, img.height)
    cv.paste(img, 0, 0)
    return cv


# small 16x16 icons drawn here ---------------------------------------------------------------
# Each one also moves, for 24 frames. In the feature icons only the inside changes and never the shape, because parts
# of a GIF cannot become see-through again.

# the colours of sweet berries and glow berries in the pies of the game
FILLING = {C(h) for h in ("a50700", "af1813", "af2d2d", "c43333", "d83838", "e23b3b", "f4c05e", "f7e26b", "ffe97c")}


def icon_pie(name, at=0):
    """A pie from the game: its filling simmers, then a gleam runs over it."""
    cv = as_canvas(tex(name))
    for y in range(16):
        for x in range(16):
            c = cv.get(x, y)
            if c in FILLING and 0 <= at - 1 - (x * 7 + y * 5) % 18 < 4:
                cv.put(x, y, mix(c, C("fffbe0"), 0.45))
    S.glint(cv, at - 8, keep=S.outline(cv), strength=0.35)
    return cv


def icon_potion(name, at=0):
    """A bottle from the game: bubbles rise in it, then a gleam runs over the glass."""
    cv = as_canvas(tex(name))
    liquid = {(x, y): cv.get(x, y) for x in range(16) for y in range(7, 16) if cv.get(x, y)[0] > cv.get(x, y)[2]}
    for x, first in ((8, 1), (6, 4), (9, 7), (7, 10)):
        spot = (x, 13 - (at - first))
        if at >= first and spot in liquid:
            cv.put(*spot, mix(liquid[spot], C("ffffff"), 0.65))
    S.glint(cv, at - 9)
    return cv


def icon_sorbet(name, at=0):
    """A sorbet from the game: a gleam runs over the bowl while ice crystals glitter in it."""
    cv = as_canvas(tex(name))
    S.glint(cv, at - 1, keep=S.outline(cv), strength=0.35)
    for x, y, first in ((5, 7, 3), (10, 8, 6), (7, 6, 9), (4, 9, 12), (11, 7, 14)):
        light = {0: 0.5, 1: 1, 2: 0.5}.get(at - first, 0)
        cv.put(x, y, mix(cv.get(x, y), C("ffffff"), light))
    return cv


def steaming_pie(at=0):
    cv = Canvas(16, 16, PANEL)
    cv.paste(icon_pie("glow_berry_pie", at), 0, 0)
    steam(cv, 5, 4, 6, at, wisps=5, frames=FRAMES, high=5, length=5)
    return cv


def fizzing_potion(at=0):
    """Glow berry wine with the swirls of an effect around it."""
    cv = Canvas(16, 16, PANEL)
    cv.paste(icon_potion("glow_berry_wine", at), 0, 0)
    for x, y, first, color in ((2, 9, 1, GOLD), (14, 11, 4, C("ffa0c8")), (3, 8, 9, C("ffa0c8")), (13, 9, 12, GOLD)):
        age = at - first
        if 0 <= age < 9:
            cv.put(x + (0, 0, 1, 1, 0, 0, -1, -1, 0)[age], y - age, color)
            if 1 < age < 7:
                cv.put(x + (0, 0, 1, 1, 0, 0, -1, -1, 0)[age - 1], y - age + 1, color[:3] + (110,))
    return cv


def icon_grid(at=0):
    """The ingredients are used up, and new ones are put in one by one."""
    cv = Canvas(16, 16)
    wood = dict(out=C("3a2014"), base=C("a8703e"), light=C("cf9a5c"), dark=C("7a4c28"))
    cv.rect(1, 1, 14, 14, wood["out"])
    cv.rect(2, 2, 12, 12, wood["base"])
    for i in range(3):
        for j in range(3):
            cv.rect(3 + i * 4, 3 + j * 4, 3, 3, wood["dark"])
            cv.put(3 + i * 4, 3 + j * 4, C("5a3820"))
    cv.hline(2, 2, 12, wood["light"])
    for i, (x, y, color) in enumerate(((4, 4, S.BERRY["base"]), (8, 8, S.GLOW["base"]), (12, 4, C("f2ddb0")))):
        since = at - 11 - i * 4  # it is put in when this is 0
        if since in (0, 1):
            cv.rect(x - 1, y - 1, 3, 3, mix(color, C("ffffff"), 0.35 if since else 0.6))
        if not 3 + i <= at < 11 + i * 4:
            cv.put(x, y, color)
    if 5 <= at < 9:
        cv.rect(2, 2, 12, 12, C("ffd45c", (60, 110, 70, 30)[at - 5]))
    return cv


def icon_download(at=0):
    """The arrow drops into the tray, and the next one comes from above."""
    cv = Canvas(16, 16)
    rows = ["................",
            "......kkkk......",
            "......kGGk......",
            "......kGgk......",
            "......kGgk......",
            "...kkkkGgkkkk...",
            "...kLGGGGGggk...",
            "....kLGGGGgk....",
            ".....kLGGgk.....",
            "......kLgk......",
            ".......kk.......",
            "..k..........k..",
            "..kbbbbbbbbbbk..",
            "..kBBBBBBBBBBk..",
            "...kkkkkkkkkk...",
            "................"]
    colors = {"k": S.LEAF["out"], "G": S.LEAF["light"], "g": S.LEAF["base"], "L": S.LEAF["spec"],
              "b": C("d6dae2"), "B": C("8f96a6")}
    down = {3: -1, 4: -1, 5: 0, 6: 2, 7: 4, 8: 7, 9: 11, 12: -11, 13: -7, 14: -4, 15: -2, 16: 0, 17: 1}.get(at, 0)
    if at not in (10, 11):
        arrow_only = Canvas(16, 13)
        arrow_only.sprite(rows[:11], colors, 0, down)
        cv.paste(arrow_only, 0, 0)
    cv.sprite(rows[11:], colors, 0, 11)
    if 10 <= at < 14:
        cv.hline(3, 12, 10, C("ffffff") if at < 12 else C("e9ffd8"))
    return cv


def icon_puzzle(at=0):
    """The piece is lifted, clicks back into place and shines."""
    cv = Canvas(16, 16)
    rows = ["................",
            "......kkk.......",
            ".....kOOOk......",
            ".kkkkkOOOkkkkk..",
            ".kYOOOOOOOOOOk..",
            ".kYOOOOOOOOOOkk.",
            ".kYOOOOOOOOOOOOk",
            ".kYOOOOOOOOOOOOk",
            ".kYOOOOOOOOOOkk.",
            ".kYOOOOOOOOOOk..",
            ".kYOOOkkkOOOOk..",
            ".kYOOk...kOOOk..",
            ".kYOOk...kOOOk..",
            ".kkkkk...kkkkk..",
            "................",
            "................"]
    up = 1 if 2 <= at < 9 else 0
    cv.sprite(rows, {"k": S.GLOW["out"], "O": S.GLOW["base"], "Y": S.GLOW["light"]}, -up, -up)
    S.glint(cv, at - 9, keep=S.outline(cv))
    return cv


def icon_question(at=0):
    """Three dots are typed, then the question mark is back."""
    cv = Canvas(16, 16)
    rows = ["................",
            "..kkkkkkkkkkk...",
            ".kWWWWWWWWWWWk..",
            ".kWWWkkkkWWWWk..",
            ".kWWkWWWWkWWWk..",
            ".kWWWWWWWkWWWk..",
            ".kWWWWWkkWWWWk..",
            ".kWWWWWkWWWWWk..",
            ".kWWWWWWWWWWWk..",
            ".kWWWWWkWWWWWk..",
            ".kTTTTTTTTTTTk..",
            "..kkkkTkkkkkk...",
            ".....kTk........",
            "......kk........",
            "................",
            "................"]
    ink, paper = C("3a2a4a"), C("fff6ee")
    cv.sprite(rows, {"k": ink, "W": paper, "T": C("d9c9e0")}, 0, 0)
    if 4 <= at < 19:
        cv.rect(4, 3, 7, 7, paper)
        for i in range(3):
            if at >= 6 + i * 3:
                cv.rect(3 + i * 3, 7 - (1 if at < 8 + i * 3 else 0), 2, 2, ink)
    return cv


def icon_heart(at=0):
    """It beats twice."""
    cv = Canvas(16, 16)
    rows = ["................",
            "................",
            "...kkk...kkk....",
            "..kHhRk.kRRRk...",
            ".khhRRRkRRRRrk..",
            ".khRRRRRRRRRrk..",
            ".kRRRRRRRRRRrk..",
            "..kRRRRRRRRrk...",
            "...kRRRRRRrk....",
            "....kRRRRrk.....",
            ".....kRRrk......",
            "......krk.......",
            ".......k........",
            "................",
            "................",
            "................"]
    if at in (4, 5, 6, 10, 11, 12):
        rows = ["................",
                "..kkkk...kkkk...",
                ".kHHhRk.kRRRrk..",
                "khHhRRRkRRRRRrk.",
                "khhRRRRRRRRRRrk.",
                "khRRRRRRRRRRRrk.",
                "khRRRRRRRRRRRrk.",
                ".kRRRRRRRRRRrk..",
                "..kRRRRRRRRrk...",
                "...kRRRRRRrk....",
                "....kRRRRrk.....",
                ".....kRRrk......",
                "......krk.......",
                ".......k........"]
    cv.sprite(rows, {"k": S.BERRY["out"], "H": S.BERRY["spec"], "h": S.BERRY["light"], "R": S.BERRY["base"],
                     "r": S.BERRY["dark"]}, 0, 0)
    return cv


def icon_scroll(at=0):
    """Its lines are written again."""
    cv = Canvas(16, 16)
    rows = ["................",
            "..kkkkkkkkkkk...",
            ".kPPPPPPPPPPPk..",
            ".kpkkkkkkkkkPk..",
            "..kPPPPPPPPPk...",
            "..kPllllllPPk...",
            "..kPPPPPPPPPk...",
            "..kPlllllllPk...",
            "..kPPPPPPPPPk...",
            "..kPllllPPPPk...",
            "..kPPPPPPPPPk...",
            ".kkkkkkkkkkPk...",
            ".kPPPPPPPPPPPk..",
            "..kkkkkkkkkkk...",
            "................",
            "................"]
    ink, paper = C("5a3d22"), C("f2ddb0")
    cv.sprite(rows, {"k": ink, "P": paper, "p": C("c9a46e"), "l": C("b08a5a")}, 0, 0)
    letters = [(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "l"]
    if at >= 3:
        for spot in letters[at - 3:]:
            cv.put(*spot, paper)
        if at - 3 < len(letters):
            x, y = letters[at - 3]
            for i in range(3):  # the pen
                cv.put(x + i, y - i, ink)
    return cv


def icon_spool():
    """A spool of thread (used on the 'Requires Fabric API' button)."""
    cv = Canvas(16, 16)
    rows = ["................",
            "..kkkkkkkkkkkk..",
            "..kWWWWWWWWWWk..",
            "..kkkkkkkkkkkk..",
            "...kTtTtTtTtk...",
            "...ktTtTtTtTk...",
            "...kTtTtTtTtk...",
            "...ktTtTtTtTk...",
            "...kTtTtTtTtk...",
            "...ktTtTtTtTk...",
            "...kTtTtTtTtk...",
            "..kkkkkkkkkkkk..",
            "..kWWWWWWWWWWk..",
            "..kkkkkkkkkkkk..",
            "................",
            "................"]
    cv.sprite(rows, {"k": C("3a2a20"), "W": C("dbc9a0"), "T": C("e8dcc0"), "t": C("c4b08a")}, 0, 0)
    return cv


def icon_code():
    cv = Canvas(16, 16)
    rows = ["................",
            "................",
            "................",
            "....k.....k.....",
            "...kW.....kW....",
            "..kW.....kW..k..",
            ".kW......kW...k.",
            "kW......kW.....k",
            ".kW.....kW....kW",
            "..kW...kW....kW.",
            "...kW..kW...kW..",
            "....k.kW...kW...",
            "......kW........",
            "................",
            "................",
            "................"]
    cv.sprite(rows, {"k": SHADOW, "W": CREAM[0]}, 0, 0)
    return cv


LOADER_COLORS = {
    "fabric": (C("d8c9a0"), C("f2e8cc"), C("a8976c")),
    "forge": (C("8794aa"), C("b6c0d2"), C("5a667c")),
    "neoforge": (C("f08a3c"), C("ffb878"), C("b85a1e")),
}


def icon_loaders(at=0):
    """The tick for NeoForge, then the one for Fabric and the one for Forge, each wiped over the one before."""
    cv = icon_check(*LOADER_COLORS["neoforge"])
    for first, loader in ((2, "fabric"), (9, "forge"), (16, "neoforge")):
        step = at - first
        after = icon_check(*LOADER_COLORS[loader])
        for y in range(16):
            for x in range(16):
                if step >= 0 and x + y < step * 5:
                    cv.put(x, y, after.get(x, y))
    return cv


def icon_check(fill, light, dark):
    cv = Canvas(16, 16)
    rows = ["................",
            "..kkkkkkkkkkk...",
            ".kLLLLLLLLLLLk..",
            ".kLFFFFFFFFFDk..",
            ".kLFFFFFFFFkDk..",
            ".kLFFFFFFFkWDk..",
            ".kLFkFFFFkWkDk..",
            ".kLFkWFFkWkFDk..",
            ".kLFFkWkWkFFDk..",
            ".kLFFFkWkFFFDk..",
            ".kLFFFFkFFFFDk..",
            ".kLFFFFFFFFFDk..",
            ".kDDDDDDDDDDDk..",
            "..kkkkkkkkkkk...",
            "................",
            "................"]
    cv.sprite(rows, {"k": SHADOW, "L": light, "F": fill, "D": dark, "W": C("ffffff")}, 0, 0)
    return cv


def icon_book(at=0):
    """The recipe on its cover changes: sweet berries, glow berries as well, the pie."""
    cv = Canvas(16, 16)
    rows = ["................",
            "..kkkkkkkkkkk...",
            ".kRRRRRRRRRRRk..",
            ".kRhhhhhhhhRRk..",
            ".kRhGGGGGGhRRk..",
            ".kRhGOOGGGhRRk..",
            ".kRhGOOGGGhRRk..",
            ".kRhGGGGGGhRRk..",
            ".kRhhhhhhhhRRk..",
            ".kRRRRRRRRRRRk..",
            ".kPPPPPPPPPPPk..",
            ".kpPPPPPPPPPPk..",
            "..kkkkkkkkkkk...",
            "................",
            "................",
            "................"]
    cv.sprite(rows, {"k": S.BERRY["out"], "R": S.BERRY["dark"], "h": S.BERRY["base"], "G": C("f2ddb0"),
                     "O": S.BERRY["light"], "P": C("fff4dc"), "p": C("c9a46e")}, 0, 0)
    if 4 <= at < 9:
        cv.rect(7, 6, 2, 2, S.GLOW["base"])
    elif 9 <= at < 19:
        cv.rect(4, 4, 6, 4, C("f2ddb0"))
        cv.hline(5, 5, 4, S.CRUST["base"])
        cv.hline(4, 6, 6, S.CRUST["dark"])
        cv.hline(5, 7, 4, S.CRUST["dark"])
        cv.put(6, 5, S.BERRY["light"])
        cv.put(8, 5, S.GLOW["dark"])
    if at in (9, 19):
        cv.rect(4, 4, 6, 4, C("ffffff"))
    S.glint(cv, at - 9, keep=S.outline(cv), strength=0.35)
    return cv


def icon_tooltip(at=0):
    """An item tooltip: the name, then a harmful (red) and a beneficial (blue) effect line. The effects are written
    again, and a light runs around the border."""
    cv = Canvas(16, 16)
    red, blue = (max(0, min(n, at - first)) if at >= 3 else n for n, first in ((5, 5), (7, 11)))
    inner = ["dddddddddd", "dWWWWWWWdd", "dddddddddd", "d" + ("R" * red).ljust(9, "d"), "dddddddddd",
             "d" + ("U" * blue).ljust(9, "d"), "dddddddddd"]
    rows = ["................",
            "................",
            ".kkkkkkkkkkkkkk.",
            "kddddddddddddddk",
            "kdBBBBBBBBBBBBdk"]
    rows += ["kdB" + r + "Bdk" for r in inner]
    rows += ["kdBBBBBBBBBBBBdk",
             "kddddddddddddddk",
             ".kkkkkkkkkkkkkk.",
             "................"]
    cv.sprite(rows, {"k": SHADOW, "d": C("170a24"), "B": C("4a1ea8"), "W": CREAM[0], "R": C("ff5555"),
                     "U": C("6f6fff")}, 0, 0)
    border = [(x, 4) for x in range(2, 14)] + [(13, y) for y in range(5, 13)] \
        + [(x, 12) for x in range(12, 1, -1)] + [(2, y) for y in range(11, 4, -1)]
    for behind in range(4):
        i = 2 * (at - 1) - behind
        if 0 <= i < len(border):
            cv.put(*border[i], mix(C("4a1ea8"), C("b79cff"), 1 - behind * 0.25))
    return cv


def icon_composter(at=0):
    """A wooden composter, filled with compost. It fills up until there is bone meal, which is taken out."""
    cv = Canvas(16, 16)
    rows = ["................",
            "................",
            ".kkkkkkkkkkkkkk.",
            ".kLLLLLLLLLLLLk.",
            ".kLkkkkkkkkkkLk.",
            ".kLkcCGCcCGCkLk.",
            ".kLkkkkkkkkkkLk.",
            ".kLPPPPPPPPPPLk.",
            ".kLppppppppppLk.",
            ".kLkkkkkkkkkkLk.",
            ".kLPPPPPPPPPPLk.",
            ".kLppppppppppLk.",
            ".kLkkkkkkkkkkLk.",
            ".kLPPPPPPPPPPLk.",
            ".kDppppppppppDk.",
            ".kkkkkkkkkkkkkk."]
    cv.sprite(rows, {"k": C("3b2a18"), "L": C("c9a46e"), "D": C("8a6a3e"), "P": C("b08a5a"), "p": C("8a6a3e"),
                     "c": C("4a3a1e"), "C": C("6b5a2a"), "G": C("6c9a32")}, 0, 0)
    compost = [C("6b5a2a"), C("4a3a1e"), C("6c9a32"), C("6b5a2a"), C("4a3a1e")]
    for y, first, last in ((12, 2, 20), (9, 5, 19), (6, 8, 18), (4, 10, 18)):
        for x in range(4, 12):
            if first + x % 2 <= at < last:
                cv.put(x, y, compost[(x * 3 + y) % 5])
    for x in range(4, 12):
        if 13 + x % 2 <= at < 18:
            cv.put(x, 4, C("ffffff") if x % 3 else C("d6dae2"))
            cv.put(x, 5, C("f4f4ee") if x % 4 else C("d6dae2"))
    return cv


def icon_advancement(at=0):
    """A completed advancement frame with a star, which flares up before a gleam runs over the frame."""
    cv = Canvas(16, 16)
    star = ["FFFWFFF", "FFWWWFF", "WWWWWWW", "FWWWWWF", "FFWWWFF", "FWWFWWF", "FWFFFWF"]
    rows = ["................",
            "..kkkkkkkkkkk...",
            ".kLLLLLLLLLLLk..",
            ".kLFFFFFFFFFDk.."]
    rows += [".kLF" + r + "FDk.." for r in star]
    rows += [".kLFFFFFFFFFDk..",
             ".kDDDDDDDDDDDk..",
             "..kkkkkkkkkkk...",
             "................",
             "................"]
    cv.sprite(rows, {"k": SHADOW, "L": C("ffe58a"), "F": C("d99a2b"), "D": C("9a6414"), "W": C("fff6d0")}, 0, 0)
    points = {(4 + x, 4 + y) for y, row in enumerate(star) for x, ch in enumerate(row) if ch == "W"}
    light = {2: 0.3, 3: 0.6, 4: 1, 5: 1, 6: 0.6, 7: 0.3}.get(at, 0)
    if light:
        for x, y in dilate(points) - points:
            cv.put(x, y, mix(cv.get(x, y), C("ffe58a"), light * 0.8))
        cv.points(points, mix(C("fff6d0"), C("ffffff"), light))
    S.glint(cv, at - 8, keep=S.outline(cv))
    return cv


def icon_glow_light(at=0):
    """Glow berries giving off light, for the dynamic lights row. The light swells and the sparkles flicker."""
    cv = Canvas(16, 16)
    S.glow_halo(cv, 5, 9, 6, strength=0.8)
    S.glow_halo(cv, 11, 11, 6, strength=0.8)
    cv.paste(S.icon_glow_berries(), 0, 0)
    brighter = dict(zip((S.GLOW[key] for key in ("out", "dark", "base", "light")),
                        (S.GLOW["dark"], S.GLOW["base"], S.GLOW["light"], S.GLOW["spec"])))
    for left, first in ((True, 2), (False, 8)):
        light = {0: 0.35, 1: 0.7, 9: 0.7, 10: 0.35}.get(at - first, 1 if 1 < at - first < 9 else 0)
        for y in range(6, 14):
            for x in range(2, 8) if left else range(8, 14):
                c = cv.get(x, y)
                if light and c in brighter:
                    cv.put(x, y, mix(c, brighter[c], light))
    sparkle(cv, 13, 3)
    sparkle(cv, 2, 2)
    for x, y, first in ((13, 3, 4), (2, 2, 14)):
        if first <= at < first + 5:
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cv.put(x + d[0], y + d[1], C("d9a05c") if at - first in (0, 4) else C("8a5a3c"))
    return cv


def icon_chest(at=0):
    """A village chest with sweet berries on the lid. The lid opens, and light and berries show."""
    cv = Canvas(16, 16)
    rows = ["................",
            "..........rR....",
            "..kkkkkkkkkkkk..",
            ".kLLLLLLLLLLLLk.",
            ".kLPPPPPPPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kkkkkkGGkkkkkk.",
            ".kLPPPPGgPPPPDk.",
            ".kLPPPPggPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kDDDDDDDDDDDDk.",
            "..kkkkkkkkkkkk..",
            "................",
            "................"]
    if at in (4, 5, 17, 18):
        rows[4:8] = [".kLPPPPGgPPPPDk.",
                     ".kkkkkkggkkkkkk.",
                     ".kyYYyYYYYyYYyk.",
                     ".kLPPPPPPPPPPDk."]
    elif 6 <= at < 17:
        rows[3:8] = [".kLLLLLGgLLLLLk.",
                     ".kkkkkkggkkkkkk.",
                     ".kyrRyYYyrRyYyk." if at % 4 < 2 else ".kYrRYyyYrRYyYk.",
                     ".krrrrYyrrrryYk.",
                     ".kLPPPPPPPPPPDk."]
    cv.sprite(rows, {"k": C("2a1a0c"), "L": C("c08a48"), "P": C("9a6a32"), "D": C("6a4520"), "G": C("e0e0e0"),
                     "g": C("8a8a8a"), "r": C("b4203a"), "R": C("ff6e6e"), "Y": C("ffe58a"), "y": C("ffb84a")}, 0, 0)
    return cv


def icon_snowy_chest(at=0):
    """A chest with snow on its lid, for the snowy village loot row. Snow glitters on it, and a gleam runs over the
    wood."""
    cv = Canvas(16, 16)
    rows = ["................",
            "....kkkkkkk.....",
            "..kkWWWWWWWkkk..",
            ".kWWWWWWWWWWWWk.",
            ".kWWsWWWWsWWWsk.",
            ".ksPsWWsPPsWsDk.",
            ".kkksskGGkkskkk.",
            ".kLPPPPGgPPPPDk.",
            ".kLPPPPggPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            ".kLPPPPPPPPPPDk.",
            "kWsDDDDDDDDDWWsk",
            "kWWskkkkkkkWWWsk",
            ".kkk.......kkkk.",
            "................"]
    cv.sprite(rows, {"k": C("2a1a0c"), "L": C("c08a48"), "P": C("9a6a32"), "D": C("6a4520"), "G": C("e0e0e0"),
                     "g": C("8a8a8a"), "W": C("f4faff"), "s": C("b4cbe4")}, 0, 0)
    S.glint(cv, at - 8, keep={(x, y) for x in range(16) for y in range(7)} | S.outline(cv), color=C("ffe58a"),
            strength=0.4)
    for x, y, first in ((5, 3, 2), (10, 3, 5), (7, 4, 8), (12, 4, 11), (1, 13, 14), (12, 13, 17)):
        light = {0: 0.5, 1: 1, 2: 0.5}.get(at - first, 0)
        cv.put(x, y, mix(cv.get(x, y), C("6fc4ff"), light))
    return cv


def icon_thermometer(at=0):
    """A thermometer next to a snowflake, for the cooling row. The red column sinks, then rises again."""
    cv = Canvas(16, 16)
    rows = ["..kkk...........",
            ".kwwwk...b......",
            ".kweek.b.b.b....",
            ".kwewk..bbb.....",
            ".kweek.bbBbb....",
            ".kwewk..bbb.....",
            ".kweek.b.b.b....",
            ".kwewk...b......",
            ".kweek..........",
            ".kwewk..........",
            "kkweekk.........",
            "krRrrrk.........",
            "kRhRrrk.........",
            "krRrrrk.........",
            ".krrrk..........",
            "..kkk..........."]
    cv.sprite(rows, {"k": C("2c2f3a"), "w": C("eaf3fb"), "e": C("9fb0c4"), "r": C("b4203a"), "R": C("e23a4c"),
                     "h": C("ffb0a8"), "b": C("8fd0ff"), "B": C("ffffff")}, 0, 0)
    top = 3 + {3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 18: 4, 19: 3, 20: 2, 21: 1}.get(at, 6 if 8 <= at < 18 else 0)
    for y in range(top, 11):
        cv.put(3, y, C("e23a4c"))
    for x, y in ((9, 1), (7, 2), (11, 2), (9, 7), (7, 6), (11, 6)):
        if 8 <= at < 18 and at % 4 < 2:
            cv.put(x, y, C("ffffff"))
    centered = Canvas(16, 16)
    centered.paste(cv, 2, 0)
    return centered


def icon_minecart(at=0):
    """A chest minecart with glow berries on the lid, for the mineshaft loot row. Its wheels turn, and it rolls past a
    light."""
    cv = Canvas(16, 16)
    rows = ["................",
            "....oO..........",
            "...kkkkkkkkkk...",
            "..kLLLLLLLLLLk..",
            "..kLPPPPPPPPDk..",
            "..kkkkkGGkkkkk..",
            "..kLPPPggPPPDk..",
            ".sskPPPPPPPPkss.",
            ".sTTTTTTTTTTTTs.",
            ".sTMMMMMMMMMMMs.",
            ".sTMMMMMMMMMMMs.",
            ".sMMMMMMMMMMMMs.",
            "..ssssssssssss..",
            "...sWs....sWs...",
            "....s......s....",
            "................"]
    cv.sprite(rows, {"k": C("2a1a0c"), "L": C("c08a48"), "P": C("9a6a32"), "D": C("6a4520"), "G": C("e0e0e0"),
                     "g": C("8a8a8a"), "o": C("d9750f"), "O": C("ffd45c"), "s": S.TIN["out"], "T": S.TIN["light"],
                     "M": S.TIN["dark"], "W": S.TIN["base"]}, 0, 0)
    for x in (3, 10):
        spoke = ((1, 0), (2, 0), (1, 1), (0, 0))[at % 4]
        cv.put(x + 1, 13, S.TIN["out"])
        cv.put(x + spoke[0], 13 + spoke[1], S.TIN["base"])
    if 9 <= at < 19:
        cv.put(4, 1, S.GLOW["light"])
        cv.put(5, 1, S.GLOW["spec"])
    S.glint(cv, at - 5, keep=S.outline(cv), color=C("ffe58a"), strength=0.4)
    return cv


def icon_sculk_chest(at=0):
    """A chest that sculk is growing over, with glow berries on the lid, for the ancient city loot row. A pulse of light
    runs through the sculk, and the berries light up as it passes."""
    cv = Canvas(16, 16)
    rows = ["................",
            "....oO..........",
            "..kkkkkkkkkkkk..",
            ".kLLLLLLLLLLssk.",
            ".kLPPPPPPPPPPsk.",
            ".kLPPPPPPPPPPDk.",
            ".kkkkkkGGkkkkkk.",
            ".kLPPPPGgPPPPDk.",
            ".ksPPPPggPPPPDk.",
            ".kssPPPPPPPPPsk.",
            ".ksSsPPPPPPPssk.",
            "ksssssPsPPssSsk.",
            "kssSsssssssssssk",
            "ksssssSssssSsssk",
            ".kkkkkkkkkkkkkk.",
            "................"]
    cv.sprite(rows, {"k": C("0a1a22"), "L": C("c08a48"), "P": C("9a6a32"), "D": C("6a4520"), "G": C("e0e0e0"),
                     "g": C("8a8a8a"), "o": C("d9750f"), "O": C("ffd45c"), "s": C("0f3a47"), "S": C("1f8a94")}, 0, 0)
    # The specks light up one after another, from left to right.
    for i, (x, y) in enumerate(((3, 10), (3, 12), (6, 13), (11, 13), (12, 11))):
        light = {0: 0.5, 1: 1, 2: 1, 3: 0.5}.get(at - 4 - i * 2, 0)
        cv.put(x, y, mix(C("1f8a94"), C("7ff5ea"), light))
    if 9 <= at < 19:
        cv.put(4, 1, S.GLOW["light"])
        cv.put(5, 1, S.GLOW["spec"])
    return cv


def icon_thirst(at=0):
    """A water drop, for the thirst mods row. It runs dry and fills up again."""
    cv = Canvas(16, 16)
    rows = ["................",
            ".......kk.......",
            "......kLLk......",
            "......kLBk......",
            ".....kLBBBk.....",
            "....kLBBBBBk....",
            "....kLBBBBBk....",
            "...kLBBBBBBBk...",
            "...kLBBBBBBDk...",
            "..kLWBBBBBBBDk..",
            "..kLWBBBBBBBDk..",
            "..kBWWBBBBBDDk..",
            "...kBBBBBBDDk...",
            "....kDDDDDDk....",
            ".....kkkkkk.....",
            "................"]
    cv.sprite(rows, {"k": C("14284a"), "L": C("8fd0ff"), "B": C("3f8fe0"), "D": C("2a62b0"), "W": C("e8f6ff")}, 0, 0)
    # the row the water comes up to
    level = at if at < 13 else 13 - (at - 13) * 2
    for y in range(2, 14):
        for x in range(16):
            top = level + (x + at) // 2 % 2
            if 2 <= at < 19 and rows[y][x] in "LBDW" and y <= top:
                cv.put(x, y, C("bfe6ff") if y == top else C("4a6288") if rows[y][x] in "LW" else C("22406e"))
    return cv


def icon_belt(at=0):
    """A wine and a juice standing on a mechanical belt, for the Create row. The belt runs under them and its shafts
    turn."""
    cv = Canvas(16, 16)
    rows = ["................",
            "...cc.....cc....",
            "...CC.....CC....",
            "..kGGk...kGGk...",
            "..kGgk...kGgk...",
            ".kGrrRk.kGoyYk..",
            ".kRrrrk.kYyoyk..",
            ".krrrdk.kyoydk..",
            ".kkkkkk.kkkkkk..",
            "ssssssssssssssss",
            "sTTTTTTTTTTTTTTs",
            "sMMMMMMMMMMMMMMs",
            "sMssMMMMMMMMssMs",
            "sMssMMMMMMMMssMs",
            "ssssssssssssssss",
            "................"]
    cv.sprite(rows, {"k": C("2a1830"), "c": C("8a5a30"), "C": C("b98148"), "G": C("dff0f4"), "g": C("a9c4cc"),
                     "R": C("ff6e6e"), "r": C("d83838"), "d": C("8c1c24"), "Y": C("ffe97c"), "y": C("f4c05e"),
                     "o": C("e59a35"), "s": C("1c1c22"), "T": C("6a6a74"), "M": C("3c3c46")}, 0, 0)
    cv.sprite(["d"], {"d": C("a8601c")}, 12, 7)
    for x in range(1, 15):  # the ribs of the belt go to the right on top and come back below
        if (x - at) % 4 == 0:
            cv.put(x, 10, C("9a9aa6"))
        if (x + at) % 4 == 0:
            cv.put(x, 11, C("2c2c34"))
    turn = ((0, 0), (1, 0), (1, 1), (0, 1))[at % 4]
    for x in (2, 12):
        cv.rect(x, 12, 2, 2, C("8c6a3c"))
        cv.put(x + turn[0], 12 + turn[1], C("e0b878"))
    S.glint(cv, at - 8, keep=S.outline(cv), strength=0.35)
    return cv


def icon_trader(at=0):
    """A wandering trader's face under its blue hood, for the trades row. He looks around, blinks and raises his brow."""
    cv = Canvas(16, 16)
    rows = ["................",
            "....kkkkkkkk....",
            "...kLBBBBBBBk...",
            "..kLBBYYYYBBBk..",
            "..kLBSSSSSSBDk..",
            "..kLBSSSSSSBDk..",
            "..kLBeeeeeeBDk..",
            "..kLBwgSSgwBDk..",
            "..kLBSSNNSSBDk..",
            "..kLBSSNNSSBDk..",
            "..kLBSsNNsSBDk..",
            "..kBBBSNNSBBDk..",
            "...kBBYnnYBDk...",
            "...kkBBYYBDkk...",
            ".....kkkkkk.....",
            "................"]
    cv.sprite(rows, {"k": C("14182e"), "L": C("5f7fd0"), "B": C("3a56a8"), "D": C("263c7c"), "Y": C("e0b040"),
                     "S": C("c89678"), "s": C("a87458"), "N": C("b07c60"), "n": C("8c5c44"), "e": C("4a2c20"),
                     "w": C("f4f4f4"), "g": C("3a9a4a")}, 0, 0)
    eyes = "gwSSgw" if 3 <= at < 8 else "wgSSwg" if 9 <= at < 14 else "wgSSgw"
    if at in (8, 14, 15, 21):
        eyes = "ssSSss"
    colors = {"S": C("c89678"), "s": C("a87458"), "w": C("f4f4f4"), "g": C("3a9a4a"), "e": C("4a2c20")}
    cv.sprite([eyes], colors, 5, 7)
    if 16 <= at < 21:
        cv.sprite(["SSSeee", "eeeSSS"], colors, 5, 5)
    return cv


def icon_languages(at=0):
    """Two speech bubbles, for the translations row. The letter changes: Latin, Cyrillic, Chinese, Japanese. Each time
    the lines on the other bubble are written again."""
    cv = Canvas(16, 16)
    back = ["......kkkkkkkkk.",
            ".....kRRRRRRRRRk",
            ".....kRWWWWWWWRk",
            ".....kRRRRRRRRRk",
            ".....kRWWWWWRRRk",
            ".....kRRRRRRRRRk",
            ".....kRWWWWWWWRk",
            ".....kRRRRRRRRRk",
            "......kkkkkkkkRk",
            "..............kk"]
    front = [".kkkkkkkkk.",
             "kCCCCCCCCCk",
             "kCCCCdCCCCk",
             "kCCCdCdCCCk",
             "kCCdCCCdCCk",
             "kCCdddddCCk",
             "kCCdCCCdCCk",
             "kCCCCCCCCCk",
             ".kkkkkkkkk.",
             ".kCk.......",
             ".kk........"]
    if at >= 6:
        written = 9 + at % 6 * 2
        back = [row[:written] + row[written:].replace("W", "R") for row in back]
    cv.sprite(back, {"k": SHADOW, "R": C("e23a4c"), "W": C("ffb0a8")}, 0, 1)
    cv.sprite(front, {"k": SHADOW, "C": CREAM[0], "d": C("4f2154")}, 0, 5)
    letters = [None,
               [".dddd", "d...d", ".dddd", ".d..d", "d...d"],
               ["..d..", "ddddd", "d.d.d", "ddddd", "..d.."],
               ["ddddd", "....d", "..dd.", "..d..", ".d..."]]
    if letters[at // 6]:
        cv.rect(1, 6, 9, 7, CREAM[0])
        cv.sprite(letters[at // 6], {"d": C("4f2154")}, 3, 7)
    return cv


# ---------------------------------------------------------------------------------------------
# Badges
# ---------------------------------------------------------------------------------------------

def label_badge(label, value, color, text_color=SHADOW):
    lw = BIG.width(label) + 8
    vw = BIG.width(value) + 8
    W, H = lw + vw + 1, 13
    cv = Canvas(W, H)
    outer = cv.rounded_mask(0, 0, W, H, 1)
    inner = cv.rounded_mask(1, 1, W - 2, H - 2, 0)
    for p in outer - inner:
        cv.put(*p, SHADOW)
    for (x, y) in inner:
        cv.put(x, y, PANEL if x < lw else color)
    for x in range(1, W - 1):
        cv.put(x, 1, PANEL_LIGHT if x < lw else mix(color, C("ffffff"), 0.45))
        cv.put(x, H - 2, mix(PANEL, SHADOW, 0.5) if x < lw else mix(color, SHADOW, 0.3))
    cv.vline(lw, 1, H - 2, SHADOW)
    plain_text(cv, label, 4, 3, CREAM[1])
    plain_text(cv, value, lw + 5, 3, text_color)
    return cv


def button_badge(caption, title, icon_cv, accent):
    tw = max(BIG.width(title, 2), SMALL.width(caption) )
    W, H = 28 + tw + 8, 28
    cv = Canvas(W, H)
    outer = cv.rounded_mask(0, 0, W, H, 2)
    inner = cv.rounded_mask(1, 1, W - 2, H - 2, 1)
    for p in outer - inner:
        cv.put(*p, SHADOW)
    for (x, y) in inner:
        cv.put(x, y, PANEL)
    for x in range(2, W - 2):
        cv.put(x, 1, PANEL_LIGHT)
        cv.put(x, H - 2, mix(PANEL, SHADOW, 0.5))
    tile(cv, 4, 4, 20, icon_cv, fill=accent)
    plain_text(cv, caption, 28, 4, BORDER_LIGHT, font=SMALL)
    fancy_text(cv, title, 28, 11, CREAM, SHADOW, highlight=C("ffffff"), shadow=None)
    return cv


# ---------------------------------------------------------------------------------------------
# Recipes and features
# ---------------------------------------------------------------------------------------------

RECIPES = [
    ("Sweet Berry Pie", ["sweet_berries", "egg", "sugar"], "sweet_berry_pie"),
    ("Glow Berry Pie", ["glow_berries", "egg", "sugar"], "glow_berry_pie"),
    ("Mixed Berry Pie", ["sweet_berries", "glow_berries", "egg", "sugar"], "mixed_berry_pie"),
    ("Sweet Berry Wine", ["glass_bottle", "sugar", "sweet_berries"], "sweet_berry_wine"),
    ("Glow Berry Wine", ["glass_bottle", "sugar", "glow_berries", "glow_berries"], "glow_berry_wine"),
    ("Sweet Berry Juice", ["glass_bottle", "sweet_berries", "sweet_berries"], "sweet_berry_juice"),
    ("Glow Berry Juice", ["glass_bottle", "glow_berries", "glow_berries"], "glow_berry_juice"),
    ("Sweet Berry Sorbet", ["bowl", "snowball", "sugar", "sweet_berries"], "sweet_berry_sorbet"),
    ("Red Dye", ["sweet_berries"], "red_dye"),
]


def slot(cv, x, y, size=18, border=None):
    cv.rect(x, y, size, size, C("140812"))
    cv.hline(x, y, size, SHADOW)
    cv.vline(x, y, size, SHADOW)
    cv.hline(x + 1, y + size - 1, size - 1, border or C("6a3a64"))
    cv.vline(x + size - 1, y + 1, size - 1, border or C("6a3a64"))
    cv.rect(x + 1, y + 1, size - 2, size - 2, C("231024"))


def arrow(cv, x, y, color=CREAM[1], light=0):
    rows = ["......#...",
            "......##..",
            "#########.",
            "##########",
            "#########.",
            "......##..",
            "......#..."]
    shadow_pts = {(x + i + 1, y + j + 1) for j, r in enumerate(rows) for i, c in enumerate(r) if c == "#"}
    cv.points(shadow_pts, SHADOW)
    cv.sprite(rows, {"#": color}, x, y)
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if light and ch == "#" and 0 <= 2 * light - i < 5:
                cv.put(x + i, y + j, GOLD)


def recipe_icon(name, at=0):
    if name in S.INGREDIENTS:
        return S.INGREDIENTS[name](at)
    if name.endswith("sorbet"):
        return icon_sorbet(name, at)
    return icon_pie(name, at) if name.endswith("pie") else icon_potion(name, at)


def recipes_card(at=0):
    """In every row the ingredients move one after another, then a light runs along the arrow and the result hops."""
    row_h = 24
    W, H = 272, 10 + row_h * len(RECIPES)
    cv = Canvas(W, H)
    cv.rect(0, 0, W, H, PANEL)
    for i in range(len(RECIPES)):
        if i % 2 == 1:
            cv.rect(2, 5 + i * row_h, W - 4, row_h, mix(PANEL, PANEL_LIGHT, 0.45))
    for i, (title, ingredients, result) in enumerate(RECIPES):
        y = 8 + i * row_h
        x = 8

        def since(first):
            """The frame of an icon that starts to move in frame `first` of the first row; the others follow."""
            step = at - first - i * 2
            return step if 0 <= step < FRAMES else 0

        for j, ing in enumerate(ingredients):
            slot(cv, x, y)
            cv.paste(recipe_icon(ing, since(j * 3)), x + 1, y + 1)
            x += 18
            if j < len(ingredients) - 1:
                plain_text(cv, "+", x + 2, y + 5, CREAM[1], shadow=SHADOW)
                x += 7
        ax = 8 + 4 * 18 + 3 * 7 + 6
        done = len(ingredients) * 3 + 3
        arrow(cv, ax, y + 5, light=since(done))
        rx = ax + 16
        gold_slot(cv, rx - 2, y - 2)
        moved = since(done + 3)
        cv.paste(recipe_icon(result, moved), rx + 1, y + 1 - S.hop(moved, 1))
        plain_text(cv, title, rx + 26, y + 5, CREAM[0], shadow=SHADOW)
    frame(cv, 0, 0, W, H, r=2, inner=C("ffd2b0", 70))
    return cv


# ---------------------------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------------------------

def footer(at=0):
    W, H = 320, 44
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H - 10, [C(h) for h in ("2a1636", "3a1b45", "4f2154", "68295d", "843363")])
    stars(cv, 0, 0, W, 22, 40, seed=31, at=at, frames=LONG)
    treeline(cv, 0, W, 34, NEAR_TREES, seed=41, hmin=6, hmax=12)
    ground(cv, 0, 34, W, 10, seed=5, at=at)
    bush(cv, 6, 16, 40, 20, seed=12, berries=6, at=at, frames=LONG)
    bush(cv, 274, 16, 40, 20, seed=13, berries=6, at=at, frames=LONG)
    cv.paste(S.pie(26, 13), 48, 24)
    steam(cv, 53, 24, 15, at, wisps=7)
    cv.paste(S.bottle(S.GLOW, w=10, h=20, at=at), 248, 16)
    cv.paste(S.bottle(S.BERRY, w=10, h=20, at=max(0, at - 6)), 260, 18)
    fireflies(cv, ((230, 10), (90, 12), (150, 6), (200, 18), (110, 22)), 0.6, at)
    text = "Happy baking!"
    tw = BIG.width(text, 2)
    fancy_text(cv, text, (W - tw) // 2, 10, CREAM, SHADOW, shadow=C("3a1030"), highlight=C("ffffff"))
    frame(cv, 0, 0, W, H, r=3, inner=C("ffd2b0", 70))
    return cv


# ---------------------------------------------------------------------------------------------

def main():
    ONLY.update(sys.argv[1:])
    written = save_moving(banner, "banner", LONG)
    written += save_moving(icon, "icon", FRAMES, 16)  # 512x512 for CurseForge
    # 128x128 in-game logo (Mod Menu / Forge mod list)
    written.append(save(icon(), "improved_berries.png", 4, path=os.path.join(SHARED, "improved_berries.png")))
    written += save_moving(footer, "footer", LONG)
    written += save_moving(recipes_card, "recipes", LONG + 2)  # so the gleam of the last bottle runs out

    headers = {
        "about": ("About", S.icon_sweet_berries),
        "features": ("Features", steaming_pie),
        "recipes": ("Recipes", icon_grid),
        "food-and-effects": ("Food & Effects", fizzing_potion),
        "installation": ("Installation", icon_download),
        "compatibility": ("Compatibility", icon_puzzle),
        "faq": ("FAQ", icon_question),
        "support": ("Support", icon_heart),
        "changelog": ("Changelog", icon_scroll),
    }
    for i, (key, (title, draw)) in enumerate(headers.items()):
        written += save_moving(lambda at: header(title, draw(at), 50 + i * 7, at), f"headers/{key}", FRAMES)

    badges = {
        # The Minecraft versions come from the Gradle builds, like every other version list (see tools/versions.py).
        "minecraft": label_badge("MINECRAFT", versions.badge_label(versions.targets()), C("7fd35a")),
        "loaders": label_badge("LOADERS", "FABRIC · FORGE · NEOFORGE", GOLD),
        "license": label_badge("LICENSE", "MIT", C("c9a2ff")),
        "requires-fabric-api": button_badge("REQUIRES ON FABRIC", "Fabric API", icon_spool(), C("6a3a64")),
        "source-github": button_badge("SOURCE CODE", "GitHub", icon_code(), C("3d4a7a")),
        "download-curseforge": button_badge("DOWNLOAD ON", "CurseForge", icon_download(), C("7a3a1e")),
        "runs-on-fabric": button_badge("RUNS ON", "Fabric", icon_check(*LOADER_COLORS["fabric"]), PANEL_LIGHT),
        "runs-on-forge": button_badge("RUNS ON", "Forge", icon_check(*LOADER_COLORS["forge"]), PANEL_LIGHT),
        "runs-on-neoforge": button_badge("RUNS ON", "NeoForge", icon_check(*LOADER_COLORS["neoforge"]), PANEL_LIGHT),
    }
    for key, cv in badges.items():
        written.append(save(cv, f"badges/{key}.png"))

    features = {
        "sweet-berry-pie": lambda at: icon_pie("sweet_berry_pie", at),
        "glow-berry-pie": lambda at: icon_pie("glow_berry_pie", at),
        "mixed-berry-pie": lambda at: icon_pie("mixed_berry_pie", at),
        "sweet-berry-wine": lambda at: icon_potion("sweet_berry_wine", at),
        "glow-berry-wine": lambda at: icon_potion("glow_berry_wine", at),
        "sweet-berry-juice": lambda at: icon_potion("sweet_berry_juice", at),
        "glow-berry-juice": lambda at: icon_potion("glow_berry_juice", at),
        "sweet-berry-sorbet": lambda at: icon_sorbet("sweet_berry_sorbet", at),
        "red-dye": S.icon_red_dye,
        "glass-bottle": S.icon_bottle,
        "tooltip": icon_tooltip,
        "composter": icon_composter,
        "advancement": icon_advancement,
        "dynamic-lights": icon_glow_light,
        "recipe-book": icon_book,
        "village-chest": icon_chest,
        "snowy-chest": icon_snowy_chest,
        "mineshaft-minecart": icon_minecart,
        "ancient-city-chest": icon_sculk_chest,
        "wandering-trader": icon_trader,
        "thirst": icon_thirst,
        "create-belt": icon_belt,
        "cooling": icon_thermometer,
        "translations": icon_languages,
        "loaders": icon_loaders,
    }
    for key, draw in features.items():
        written += save_moving(draw, f"features/{key}", FRAMES)

    unknown = ONLY - {os.path.relpath(p, OUT) for p in written if p and p.startswith(OUT + os.sep)} \
        - {"improved_berries.png"}
    if unknown:
        sys.exit(f"Unknown images: {', '.join(sorted(unknown))}")
    for p in written:
        if p:
            print(os.path.relpath(p, REPO))


if __name__ == "__main__":
    main()
