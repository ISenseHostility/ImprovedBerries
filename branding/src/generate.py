"""Generates every Improved Berries branding image into ../ (the branding folder).

Run from anywhere:  python3 branding/src/generate.py [image ...]
Name images (paths under branding/, for example badges/minecraft.png) to redraw only those.
Needs Pillow. Everything is drawn at 1x and saved scaled up with nearest-neighbour (crisp pixels).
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


def stars(cv, x, y, w, h, n, seed):
    rnd = random.Random(seed)
    for _ in range(n):
        sx, sy = rnd.randrange(x, x + w), rnd.randrange(y, y + h)
        cv.put(sx, sy, C("ffe8f0", rnd.choice((110, 160, 220))))


def sparkle(cv, x, y, big=False, color=C("fff2d6")):
    cv.put(x, y, color)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.put(x + d[0], y + d[1], mix(color, C("ffd27a"), 0.3)[:3] + (200,))
    if big:
        for d in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            cv.put(x + d[0], y + d[1], color[:3] + (120,))


def firefly(cv, x, y):
    cv.glow(x, y, (255, 230, 120), 0.9)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        cv.glow(x + d[0], y + d[1], (255, 190, 80), 0.28)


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


def ground(cv, x, y, w, h, seed=1):
    rnd = random.Random(seed)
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
            cv.put(xx, top - 1, GRASS[1])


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

def banner():
    W, H = 320, 100
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H - 18)
    stars(cv, 0, 0, W, 34, 60, seed=4)
    sun(cv, 92, 42, 26)
    treeline(cv, 0, W, 78, FAR_TREES, seed=11, hmin=10, hmax=20)
    treeline(cv, 0, W, 86, NEAR_TREES, seed=23, hmin=8, hmax=16, step=(4, 8))
    ground(cv, 0, 88, W, 12)

    # left illustration
    cv.paste(S.bush(46, 30, seed=5, berries=10), 64, 60)
    cv.paste(S.bush(72, 46, seed=7, berries=20), 4, 46)
    for (vx, vlen, seed) in ((12, 24, 3), (34, 34, 8), (58, 20, 5), (104, 28, 13)):
        S.vine(cv, vx, 0, vlen, seed=seed, berries=2)
    cv.paste(S.pie(34, 17), 56, 76)
    cv.paste(S.bottle(S.BERRY), 90, 66)
    cv.paste(S.bottle(S.GLOW), 102, 68)
    for (fx, fy) in ((80, 58), (116, 60), (24, 40), (114, 30), (70, 30), (46, 24)):
        S.glow_halo(cv, fx - 1, fy - 1, 3, 0.7)
        firefly(cv, fx, fy)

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

ICON_FRAMES = 24


def icon(at=0):
    """Frame 0 is the still icon, the others are only for icon.gif."""
    turn = at / ICON_FRAMES * math.tau
    glow = round(3 * (1 - math.cos(turn)) / 2) / 3  # the glow berries light up in three steps
    sway = [round(1.3 * math.sin(turn - lag) + 1.3 * math.sin(lag)) for lag in (0.0, 0.5)]

    def hop(first):
        """How far something on the pie is up, if it hops in this frame."""
        return {0: 1, 1: 1, 2: 2, 3: 1, 4: 1}.get((at - first) % ICON_FRAMES, 0)
    N = 32
    cv = Canvas(N, N)
    sky(cv, 0, 0, N, N, [C(h) for h in ("3a1b45", "5a2459", "7f3262", "a64665", "cc6163", "e7845f")])
    clear = cv.img.copy()
    stars(cv, 2, 2, 28, 10, 7, seed=9)
    lit = [(x, y) for y in range(N) for x in range(N) if cv.get(x, y) != clear.getpixel((x, y))]
    for i, star in enumerate(lit):
        if at and (at + i * 7) % ICON_FRAMES < 5:
            cv.put(*star, clear.getpixel(star))
    # the sparkles go out in turns, by way of a single dot
    for x, y, out in ((26, 6, 6), (5, 13, 15)):
        since = (at - out) % ICON_FRAMES
        if since in (0, 1, 6, 7):
            cv.put(x, y, C("fff2d6"))
        elif since > 7:
            sparkle(cv, x, y)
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
    S.berry(cv, 7, 12 - hop(4), 6)
    S.berry(cv, 13, 13 - hop(7), 6)
    S.berry(cv, 10, 16 - hop(10), 5)
    frame(cv, 0, 0, N, N, r=3, inner=C("ffd2b0", 110))
    return cv


# ---------------------------------------------------------------------------------------------
# Section headers
# ---------------------------------------------------------------------------------------------

def header(title, icon_cv, seed):
    W, H = 320, 28
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H, SKY[1:9:2] + [SKY[8]])
    stars(cv, 120, 2, 196, 14, 26, seed=seed)
    rnd = random.Random(seed)
    for _ in range(3):
        sparkle(cv, rnd.randint(150, 300), rnd.randint(4, 14), big=rnd.random() < 0.4)
    treeline(cv, 150, W, 26, mix(FAR_TREES, SKY[7], 0.25), seed=seed + 1, hmin=5, hmax=10)
    for i, bx in enumerate(range(236, 320, 26)):
        cv.paste(S.bush(30, 14, seed=seed + i, berries=3), bx, 17)
    S.vine(cv, 300 - (seed % 3) * 9, 0, 12 + seed % 6, seed=seed, berries=1)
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


# small 16x16 header icons drawn here --------------------------------------------------------

def icon_grid():
    cv = Canvas(16, 16)
    wood = dict(out=C("3a2014"), base=C("a8703e"), light=C("cf9a5c"), dark=C("7a4c28"))
    cv.rect(1, 1, 14, 14, wood["out"])
    cv.rect(2, 2, 12, 12, wood["base"])
    for i in range(3):
        for j in range(3):
            cv.rect(3 + i * 4, 3 + j * 4, 3, 3, wood["dark"])
            cv.put(3 + i * 4, 3 + j * 4, C("5a3820"))
    cv.hline(2, 2, 12, wood["light"])
    cv.put(4, 4, S.BERRY["base"])
    cv.put(8, 8, S.GLOW["base"])
    cv.put(12, 4, C("f2ddb0"))
    return cv


def icon_download():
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
    cv.sprite(rows, {"k": S.LEAF["out"], "G": S.LEAF["light"], "g": S.LEAF["base"], "L": S.LEAF["spec"],
                     "b": C("d6dae2"), "B": C("8f96a6")}, 0, 0)
    return cv


def icon_puzzle():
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
    cv.sprite(rows, {"k": S.GLOW["out"], "O": S.GLOW["base"], "Y": S.GLOW["light"]}, 0, 0)
    return cv


def icon_question():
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
    cv.sprite(rows, {"k": C("3a2a4a"), "W": C("fff6ee"), "T": C("d9c9e0")}, 0, 0)
    return cv


def icon_heart():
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
    cv.sprite(rows, {"k": S.BERRY["out"], "H": S.BERRY["spec"], "h": S.BERRY["light"], "R": S.BERRY["base"],
                     "r": S.BERRY["dark"]}, 0, 0)
    return cv


def icon_scroll():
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
    cv.sprite(rows, {"k": C("5a3d22"), "P": C("f2ddb0"), "p": C("c9a46e"), "l": C("b08a5a")}, 0, 0)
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


def icon_book():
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
    return cv


def icon_tooltip():
    """An item tooltip: the name, then a harmful (red) and a beneficial (blue) effect line."""
    cv = Canvas(16, 16)
    inner = ["dddddddddd", "dWWWWWWWdd", "dddddddddd", "dRRRRRdddd", "dddddddddd", "dUUUUUUUdd", "dddddddddd"]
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
    return cv


def icon_composter():
    """A wooden composter, filled with compost."""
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
    return cv


def icon_advancement():
    """A completed advancement frame with a star."""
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
    return cv


def icon_glow_light():
    """Glow berries giving off light, for the dynamic lights row."""
    cv = Canvas(16, 16)
    S.glow_halo(cv, 5, 9, 6, strength=0.8)
    S.glow_halo(cv, 11, 11, 6, strength=0.8)
    cv.paste(S.icon_glow_berries(), 0, 0)
    sparkle(cv, 13, 3)
    sparkle(cv, 2, 2)
    return cv


def icon_chest():
    """A village chest with sweet berries on the lid."""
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
    cv.sprite(rows, {"k": C("2a1a0c"), "L": C("c08a48"), "P": C("9a6a32"), "D": C("6a4520"), "G": C("e0e0e0"),
                     "g": C("8a8a8a"), "r": C("b4203a"), "R": C("ff6e6e")}, 0, 0)
    return cv


def icon_minecart():
    """A chest minecart with glow berries on the lid, for the mineshaft loot row."""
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
    return cv


def icon_thirst():
    """A water drop, for the thirst mods row."""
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
    return cv


def icon_trader():
    """A wandering trader's face under its blue hood, for the trades row."""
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
    return cv


def icon_languages():
    """Two speech bubbles, for the translations row."""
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
    cv.sprite(back, {"k": SHADOW, "R": C("e23a4c"), "W": C("ffb0a8")}, 0, 1)
    cv.sprite(front, {"k": SHADOW, "C": CREAM[0], "d": C("4f2154")}, 0, 5)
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
    ("Red Dye", ["sweet_berries"], "red_dye"),
]


def slot(cv, x, y, size=18, border=None):
    cv.rect(x, y, size, size, C("140812"))
    cv.hline(x, y, size, SHADOW)
    cv.vline(x, y, size, SHADOW)
    cv.hline(x + 1, y + size - 1, size - 1, border or C("6a3a64"))
    cv.vline(x + size - 1, y + 1, size - 1, border or C("6a3a64"))
    cv.rect(x + 1, y + 1, size - 2, size - 2, C("231024"))


def arrow(cv, x, y, color=CREAM[1]):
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


def recipe_icon(name):
    if name in S.INGREDIENTS:
        return S.INGREDIENTS[name]()
    return as_canvas(tex(name))


def recipes_card():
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
        for j, ing in enumerate(ingredients):
            slot(cv, x, y)
            cv.paste(recipe_icon(ing), x + 1, y + 1)
            x += 18
            if j < len(ingredients) - 1:
                plain_text(cv, "+", x + 2, y + 5, CREAM[1], shadow=SHADOW)
                x += 7
        ax = 8 + 4 * 18 + 3 * 7 + 6
        arrow(cv, ax, y + 5)
        rx = ax + 16
        gold_slot(cv, rx - 2, y - 2)
        cv.paste(recipe_icon(result), rx + 1, y + 1)
        plain_text(cv, title, rx + 26, y + 5, CREAM[0], shadow=SHADOW)
    frame(cv, 0, 0, W, H, r=2, inner=C("ffd2b0", 70))
    return cv


def feature_icon(icon_cv):
    cv = Canvas(16, 16)
    cv.paste(icon_cv, 0, 0)
    return cv


# ---------------------------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------------------------

def footer():
    W, H = 320, 44
    cv = Canvas(W, H)
    sky(cv, 0, 0, W, H - 10, [C(h) for h in ("2a1636", "3a1b45", "4f2154", "68295d", "843363")])
    stars(cv, 0, 0, W, 22, 40, seed=31)
    treeline(cv, 0, W, 34, NEAR_TREES, seed=41, hmin=6, hmax=12)
    ground(cv, 0, 34, W, 10, seed=5)
    cv.paste(S.bush(40, 20, seed=12, berries=6), 6, 16)
    cv.paste(S.bush(40, 20, seed=13, berries=6), 274, 16)
    cv.paste(S.pie(26, 13), 48, 24)
    cv.paste(S.bottle(S.GLOW, w=10, h=20), 248, 16)
    cv.paste(S.bottle(S.BERRY, w=10, h=20), 260, 18)
    for (fx, fy) in ((90, 12), (230, 10), (150, 6), (200, 18), (110, 22)):
        S.glow_halo(cv, fx - 1, fy - 1, 3, 0.6)
        firefly(cv, fx, fy)
    text = "Happy baking!"
    tw = BIG.width(text, 2)
    fancy_text(cv, text, (W - tw) // 2, 10, CREAM, SHADOW, shadow=C("3a1030"), highlight=C("ffffff"))
    frame(cv, 0, 0, W, H, r=3, inner=C("ffd2b0", 70))
    return cv


# ---------------------------------------------------------------------------------------------

def main():
    ONLY.update(sys.argv[1:])
    written = []
    written.append(save(banner(), "banner.png"))
    ic = icon()
    written.append(save(ic, "icon.png", 16))  # 512x512 for CurseForge
    if not ONLY or "icon.gif" in ONLY:
        written.append(os.path.join(OUT, "icon.gif"))
        save_gif([icon(i).img for i in range(ICON_FRAMES)], written[-1], 16, 80)
    # 128x128 in-game logo (Mod Menu / Forge mod list)
    written.append(save(ic, "improved_berries.png", 4, path=os.path.join(SHARED, "improved_berries.png")))
    written.append(save(footer(), "footer.png"))
    written.append(save(recipes_card(), "recipes.png"))

    headers = {
        "about": ("About", S.icon_sweet_berries()),
        "features": ("Features", as_canvas(tex("glow_berry_pie"))),
        "recipes": ("Recipes", icon_grid()),
        "food-and-effects": ("Food & Effects", as_canvas(tex("glow_berry_wine"))),
        "installation": ("Installation", icon_download()),
        "compatibility": ("Compatibility", icon_puzzle()),
        "faq": ("FAQ", icon_question()),
        "support": ("Support", icon_heart()),
        "changelog": ("Changelog", icon_scroll()),
    }
    for i, (key, (title, ic_)) in enumerate(headers.items()):
        written.append(save(header(title, ic_, seed=50 + i * 7), f"headers/{key}.png"))

    badges = {
        # The Minecraft versions come from the Gradle builds, like every other version list (see tools/versions.py).
        "minecraft": label_badge("MINECRAFT", versions.badge_label(versions.targets()), C("7fd35a")),
        "loaders": label_badge("LOADERS", "FABRIC · FORGE · NEOFORGE", GOLD),
        "license": label_badge("LICENSE", "MIT", C("c9a2ff")),
        "requires-fabric-api": button_badge("REQUIRES ON FABRIC", "Fabric API", icon_spool(), C("6a3a64")),
        "source-github": button_badge("SOURCE CODE", "GitHub", icon_code(), C("3d4a7a")),
        "download-curseforge": button_badge("DOWNLOAD ON", "CurseForge", icon_download(), C("7a3a1e")),
        "runs-on-fabric": button_badge("RUNS ON", "Fabric", icon_check(C("d8c9a0"), C("f2e8cc"), C("a8976c")), PANEL_LIGHT),
        "runs-on-forge": button_badge("RUNS ON", "Forge", icon_check(C("8794aa"), C("b6c0d2"), C("5a667c")), PANEL_LIGHT),
        "runs-on-neoforge": button_badge("RUNS ON", "NeoForge", icon_check(C("f08a3c"), C("ffb878"), C("b85a1e")), PANEL_LIGHT),
    }
    for key, cv in badges.items():
        written.append(save(cv, f"badges/{key}.png"))

    features = {
        "sweet-berry-pie": as_canvas(tex("sweet_berry_pie")),
        "glow-berry-pie": as_canvas(tex("glow_berry_pie")),
        "mixed-berry-pie": as_canvas(tex("mixed_berry_pie")),
        "sweet-berry-wine": as_canvas(tex("sweet_berry_wine")),
        "glow-berry-wine": as_canvas(tex("glow_berry_wine")),
        "sweet-berry-juice": as_canvas(tex("sweet_berry_juice")),
        "red-dye": S.icon_red_dye(),
        "glass-bottle": S.icon_bottle(),
        "tooltip": icon_tooltip(),
        "composter": icon_composter(),
        "advancement": icon_advancement(),
        "dynamic-lights": icon_glow_light(),
        "recipe-book": icon_book(),
        "village-chest": icon_chest(),
        "mineshaft-minecart": icon_minecart(),
        "wandering-trader": icon_trader(),
        "thirst": icon_thirst(),
        "translations": icon_languages(),
        "loaders": icon_check(C("f08a3c"), C("ffb878"), C("b85a1e")),
    }
    for key, cv in features.items():
        written.append(save(feature_icon(cv), f"features/{key}.png"))

    unknown = ONLY - {os.path.relpath(p, OUT) for p in written if p and p.startswith(OUT + os.sep)} \
        - {"improved_berries.png"}
    if unknown:
        sys.exit(f"Unknown images: {', '.join(sorted(unknown))}")
    for p in written:
        if p:
            print(os.path.relpath(p, REPO))


if __name__ == "__main__":
    main()
