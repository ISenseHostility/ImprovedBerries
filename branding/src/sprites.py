"""Sprites for the Improved Berries branding: berries, bushes, vines, pies, bottles and small icons."""
import math
import random

from pixelkit import Canvas, hex_rgba as C, mix, TRANSPARENT

# ---------------------------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------------------------
INK = C("1e0c1a")            # darkest outline used everywhere
BERRY = dict(out=C("4a0d1f"), dark=C("8e1730"), base=C("cf3040"), light=C("f0605e"), spec=C("ffd3cc"))
BERRY_LIT = dict(out=C("4a0d1f"), dark=C("cf3040"), base=C("f0605e"), light=C("ffa79c"), spec=C("ffffff"))
GLOW = dict(out=C("7a3a08"), dark=C("d9750f"), base=C("ffa42b"), light=C("ffd45c"), spec=C("fffbe0"))
LEAF = dict(out=C("173a1c"), dark=C("2a5e2a"), base=C("3f8a36"), light=C("6cbf48"), spec=C("a6e06a"))
CRUST = dict(out=C("4a2412"), dark=C("a45a22"), base=C("dc9845"), light=C("f3c46c"), spec=C("ffe6a6"))
TIN = dict(out=C("2c2f3a"), dark=C("6f7584"), base=C("a3a9b6"), light=C("d6dae2"))
GLASS = dict(out=C("23364d"), edge=C("6fa8d6", 230), body=C("cfe9ff", 120), light=C("ffffff", 230))
CREAM = dict(out=C("5a3d22"), dark=C("c9a46e"), base=C("f2ddb0"), light=C("fff4dc"))


# ---------------------------------------------------------------------------------------------
# Procedural shapes
# ---------------------------------------------------------------------------------------------

def disc_mask(d):
    """Pixel circle of diameter d (pixel-art friendly)."""
    c = (d - 1) / 2
    r2 = (d / 2) ** 2
    pts = set()
    for y in range(d):
        for x in range(d):
            if (x - c) ** 2 + (y - c) ** 2 <= r2 - (0.3 if d >= 7 else 0):
                pts.add((x, y))
    return pts


def ellipse_mask(w, h):
    cx, cy = (w - 1) / 2, (h - 1) / 2
    a, b = w / 2, h / 2
    return {(x, y) for y in range(h) for x in range(w) if ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2 <= 1.0}


def edge_of(pts):
    return {(x, y) for (x, y) in pts
            if any((x + dx, y + dy) not in pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def shade_blob(cv, pts, pal, ox=0, oy=0, outline=True, spec=True):
    """Fills a blob with light from the top-left: outline, shade, base, light and one specular pixel."""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1)
    edge = edge_of(pts) if outline else set()
    for (x, y) in pts:
        if (x, y) in edge:
            c = pal["out"]
        else:
            t = ((x - cx) + (y - cy)) / span
            if t < -0.28:
                c = pal["light"]
            elif t > 0.22:
                c = pal["dark"]
            else:
                c = pal["base"]
        cv.put(x + ox, y + oy, c)
    if spec and "spec" in pal:
        inner = [p for p in pts if p not in edge]
        if inner:
            sx, sy = min(inner, key=lambda p: (p[0] - cx) * 1.0 + (p[1] - cy) * 1.2)
            cv.put(sx + ox + (1 if span > 4 else 0), sy + oy + (1 if span > 4 else 0), pal["spec"])


def berry(cv, x, y, d=5, pal=BERRY):
    shade_blob(cv, disc_mask(d), pal, x, y)


def glow_halo(cv, x, y, d, strength=1.0):
    """Soft pixel halo around a glow berry: additive light in two rings."""
    m = disc_mask(d)
    ring1 = {(px + dx, py + dy) for (px, py) in m for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - m
    ring2 = {(px + dx, py + dy) for (px, py) in ring1 for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - m - ring1
    for (px, py) in ring2:
        if (px + py) % 2 == 0:
            cv.glow(px + x, py + y, (255, 200, 90), 0.16 * strength)
    for (px, py) in ring1:
        cv.glow(px + x, py + y, (255, 190, 70), 0.34 * strength)


def glow_berry(cv, x, y, d=5, halo=1.0):
    if halo:
        glow_halo(cv, x, y, d, halo)
    shade_blob(cv, disc_mask(d), GLOW, x, y)


def leaf(cv, x, y, flip=False, pal=LEAF):
    rows = ["..oo..",
            ".olLo.",
            "olLbbo",
            "obbbdo",
            ".oddo.",
            "..oo.."]
    cv.sprite(rows, {"o": pal["out"], "l": pal["spec"], "L": pal["light"], "b": pal["base"], "d": pal["dark"]},
              x, y, flip=flip)


def bush(w, h, seed=7, berries=22, lit=()):
    """A round sweet berry bush with leafy texture and clusters of berries. The berries in `lit` (numbers) shine."""
    rnd = random.Random(seed)
    cv = Canvas(w, h)
    pts = set()
    # union of overlapping leaf clumps
    clumps = []
    for i in range(14):
        d = rnd.randint(h // 3, h // 2 + 4)
        cx = rnd.randint(d // 2, w - d // 2 - 1)
        cy = rnd.randint(h // 3, h - d // 2 - 1)
        clumps.append((cx - d // 2, cy - d // 2, d))
    clumps.append((w // 2 - h // 3, 0, (h * 2) // 3))
    for (cx, cy, d) in clumps:
        for (px, py) in disc_mask(d):
            if 0 <= cx + px < w and 0 <= cy + py < h:
                pts.add((cx + px, cy + py))
    edge = edge_of(pts)
    ys = [p[1] for p in pts]
    top, bottom = min(ys), max(ys)
    for (x, y) in pts:
        if (x, y) in edge:
            cv.put(x, y, LEAF["out"])
            continue
        t = (y - top) / max(1, bottom - top) + (x / w - 0.5) * 0.35
        if t < 0.30:
            c = LEAF["light"]
        elif t < 0.62:
            c = LEAF["base"]
        else:
            c = LEAF["dark"]
        r = rnd.random()
        if r < 0.10:
            c = LEAF["dark"] if c != LEAF["dark"] else LEAF["out"]
        elif r < 0.17 and c != LEAF["light"]:
            c = LEAF["light"]
        elif r < 0.21 and c == LEAF["light"]:
            c = LEAF["spec"]
        cv.put(x, y, c)
    # little leaf tips poking out of the outline
    for _ in range(w // 3):
        (x, y) = rnd.choice(sorted(edge))
        if y < bottom - 2:
            cv.put(x, y - 1, LEAF["out"])
    inner = sorted(p for p in pts if p not in edge)
    placed = []
    tries = 0
    while len(placed) < berries and tries < 2000:
        tries += 1
        (x, y) = rnd.choice(inner)
        d = rnd.choice((4, 5, 5))
        if any(abs(x - px) < 5 and abs(y - py) < 5 for (px, py) in placed):
            continue
        if not all((x + dx, y + dy) in pts and (x + dx, y + dy) not in edge for (dx, dy) in disc_mask(d)):
            continue
        berry(cv, x, y, d, BERRY_LIT if len(placed) in lit else BERRY)
        placed.append((x, y))
    return cv


def vine(cv, x, y, length, seed=3, berries=3, sway=1, swing=0.0, shine=lambda number: 0.0):
    """A hanging cave vine with leaves and glowing berries. The wind moves its tip `swing` pixels to the side, and
    shine(0, 1, ...) says how much brighter than usual each berry is, from the top down."""
    rnd = random.Random(seed)
    xs = []
    cx = x
    for i in range(length):
        if i % 5 == 4:
            cx += rnd.choice((-sway, 0, sway))
        xs.append(cx + round(swing * i / length))
        cv.put(xs[i], y + i, LEAF["dark"])
        cv.put(xs[i] + 1, y + i, LEAF["base"] if i % 3 else LEAF["light"])
    for i in range(3, length - 2, 4):
        side = 1 if (i // 4) % 2 == 0 else -1
        lx = xs[i] + (2 if side > 0 else -2)
        cv.put(lx, y + i, LEAF["light"])
        cv.put(lx + side, y + i - 1, LEAF["base"])
        cv.put(lx - side if side < 0 else lx, y + i + 1, LEAF["dark"])
    spots = sorted(rnd.sample(range(6, max(7, length - 4)), min(berries, max(1, length - 10))))
    for number, i in enumerate(spots):
        glow_berry(cv, xs[i] - 2 + rnd.choice((-1, 1)), y + i - 2, d=5, halo=1 + shine(number))
    glow_berry(cv, xs[-1] - 2, y + length - 2, d=6, halo=1 + shine(len(spots)))


def pie(w=32, h=17, filling=BERRY):
    """A lattice-top pie in a tin, seen from slightly above."""
    cv = Canvas(w, h)
    top_h = h - 6
    top = ellipse_mask(w - 2, top_h)
    # tin and crust side
    for x in range(1, w - 1):
        for y in range(top_h // 2, h):
            inside = ((x - (w - 1) / 2) / ((w - 2) / 2)) ** 2 <= 1.0
            if not inside:
                continue
            if y >= h - 3:
                cv.put(x, y, TIN["base"] if y < h - 1 else TIN["dark"])
            else:
                cv.put(x, y, CRUST["dark"] if (x + y) % 4 else CRUST["base"])
    # tin outline + highlight
    bottom = {(x, y) for x in range(w) for y in range(h) if cv.get(x, y)[3]}
    for (x, y) in edge_of(bottom):
        if y >= top_h // 2 + 1:
            cv.put(x, y, TIN["out"] if y >= h - 3 else CRUST["out"])
    for x in range(3, w - 3):
        cv.put(x, h - 3, TIN["light"] if x % 3 else TIN["base"])
    # top: crust rim, filling and lattice
    edge = edge_of(top)
    rim = {(x, y) for (x, y) in top if any((x + dx, y + dy) not in top for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1))}
    for (x, y) in top:
        px, py = x + 1, y
        if (x, y) in edge:
            c = CRUST["out"]
        elif (x, y) in rim:
            c = CRUST["light"] if y < top_h / 2 else CRUST["base"]
            if (x + y) % 5 == 0:
                c = CRUST["spec"] if y < top_h / 2 else CRUST["dark"]
        else:
            c = filling["base"] if (x * 3 + y * 5) % 7 else filling["light"]
            if (x + 2 * y) % 9 == 0:
                c = filling["dark"]
            lattice_v = (x % 6) in (0, 1)
            lattice_h = y in (top_h // 2 - 2, top_h // 2 + 2)
            if lattice_v or lattice_h:
                c = CRUST["light"] if (lattice_h and not lattice_v) else CRUST["base"]
                if lattice_v and x % 6 == 1:
                    c = CRUST["dark"]
        cv.put(px, py, c)
    return cv


FOX = dict(k=C("3a1a10"), O=C("e27c21"), D=C("b85a1e"), W=C("fff4dc"), w=C("e3cfae"), n=C("1e0c1a"))


def fox(blink=False, look=0, twitch=False):
    """The head of a fox. `look` moves its eyes to the side."""
    cv = Canvas(15, 12)
    rows = ["..k.........k..",
            ".kDk.......kDk.",
            ".kWDk.....kDWk.",
            ".kOODkkkkkDOOk.",
            "kOOOOOOOOOOOOOk",
            "kOOOOOOOOOOOOOk",
            "kDOOOOOOOOOOODk",
            "kWWOOOOOOOOOWWk",
            ".kWWWOnnnOWWWk.",
            "..kwWWWnWWWwk..",
            "...kkwWWWwkk...",
            ".....kkkkk....."]
    if twitch:
        rows[0], rows[1] = "............k..", ".kk........kDk."
    cv.sprite(rows, FOX, 0, 0)
    for x in (4, 10):
        if blink:
            cv.hline(x - 1, 6, 2, FOX["D"])
        else:
            cv.vline(x + look, 5, 2, FOX["n"])
            cv.put(x + look - 1, 5, FOX["W"])
    return cv


def bottle(liquid, w=12, h=26, label=True, at=0):
    """A wine bottle with a cork, coloured liquid and a small label. In later frames bubbles rise, then a gleam runs
    over the glass."""
    cv = Canvas(w, h)
    cx = w // 2
    shape = set()
    for y in range(h):
        if y < 3:
            half = 2
        elif y < 8:
            half = 1.5
        elif y < 11:
            half = 1.5 + (y - 7) * 1.4
        else:
            half = w / 2 - 1
        for x in range(w):
            if abs(x + 0.5 - cx) <= half:
                shape.add((x, y))
    edge = edge_of(shape)
    for (x, y) in shape:
        if (x, y) in edge:
            c = GLASS["out"] if y >= 3 else CRUST["out"]
        elif y < 3:
            c = CREAM["dark"] if x % 2 else C("b07a45")   # cork
        elif y < 12:
            c = mix(liquid["dark"], C("101020"), 0.35)      # dark glass neck
        else:
            c = liquid["base"] if x > cx else liquid["dark"]
            if x == cx + 2 or x == cx + 3:
                c = liquid["light"]
        cv.put(x, y, c)
    # glass highlight
    for y in range(5, h - 3):
        if (2, y) in shape and (2, y) not in edge:
            cv.put(2 if y > 11 else cx - 1, y, GLASS["light"] if y % 7 else GLASS["edge"])
    for first, x in ((2, cx + 1), (6, cx - 2), (11, cx), (17, cx + 2)):
        y = h - 3 - (at - first)
        if at >= first and y > 11:
            cv.put(x, y, mix(liquid["light"], C("ffffff"), 0.35))
    if label:
        for y in range(15, 21):
            for x in range(2, w - 2):
                c = CREAM["base"] if 15 < y < 20 else CREAM["dark"]
                cv.put(x, y, c)
        cv.put(cx - 1, 17, liquid["base"])
        cv.put(cx, 17, liquid["base"])
        cv.put(cx - 1, 18, liquid["dark"])
        cv.put(cx, 16, LEAF["base"])
    glint(cv, at - 20, keep=edge)
    return cv


def glint(cv, step, keep=(), color=C("ffffff"), strength=0.5):
    """A slanted line of light runs over a sprite, two pixels per step. Pixels in `keep` stay as they are."""
    for y in range(cv.h):
        for x in (2 * step - y, 2 * step - y + 1):
            c = cv.get(x, y)
            if c[3] == 255 and (x, y) not in keep:
                cv.put(x, y, mix(c, color, strength))


def paste_leaning(cv, sprite, x, y, lean):
    """Pastes a sprite with its top moved `lean` pixels to the side and its foot in place."""
    for row in range(sprite.h):
        cv.paste(sprite.img.crop((0, row, sprite.w, row + 1)), x + round(lean * (1 - (row + 1) / sprite.h)), y + row)


def outline(cv):
    """The outermost pixels of a sprite."""
    return edge_of({(x, y) for x in range(cv.w) for y in range(cv.h) if cv.get(x, y)[3]})


def hop(at, first, high=2):
    """How far something is up that hops from frame `first` on."""
    return {0: 1, 1: 1, 2: high, 3: 1, 4: 1}.get(at - first, 0)


# ---------------------------------------------------------------------------------------------
# 16x16 ingredient icons (drawn for the recipe cards). Frame 0 is the still icon, and they come to rest again within
# 24 frames.
# ---------------------------------------------------------------------------------------------

def icon_sweet_berries(at=0):
    """The leaves flutter and the berries hop, one after another."""
    cv = Canvas(16, 16)
    # stems
    for (x, y) in [(8, 3), (8, 4), (7, 5), (7, 6), (9, 5), (10, 6), (6, 7), (11, 7)]:
        cv.put(x, y, LEAF["dark"])
    leaf(cv, 2, 1 - (1 if 3 <= at < 8 else 0))
    leaf(cv, 9 + (1 if 5 <= at < 10 else 0), 0, flip=True)
    berry(cv, 2, 7 - hop(at, 2), 6)
    berry(cv, 9, 7 - hop(at, 5), 6)
    berry(cv, 5, 10 - hop(at, 8), 6)
    return cv


def icon_glow_berries(at=0):
    """The berries swing to one side, then to the other, and light up."""
    cv = Canvas(16, 16)
    swing = 1 if 3 <= at < 7 else -1 if 9 <= at < 13 else 0
    light = {2: 0.4, 3: 0.8, 10: 0.8, 11: 0.4}.get(at, 1.2 if 4 <= at < 10 else 0)
    for y in range(0, 7):
        lean = (1 if y > 3 else 0) + (swing if y > 4 else 0)
        cv.put(7 + lean, y, LEAF["dark"])
        cv.put(8 + lean, y, LEAF["base"])
    cv.put(10, 2, LEAF["light"])
    cv.put(11, 1, LEAF["base"])
    cv.put(5, 4, LEAF["light"])
    cv.put(6, 3, LEAF["base"])
    glow_berry(cv, 2 + swing, 6, 6, halo=light)
    glow_berry(cv, 8 + swing, 8, 6, halo=light)
    return cv


def icon_egg(at=0):
    """The egg wobbles."""
    cv = Canvas(16, 16)
    m = ellipse_mask(9, 12)
    shade_blob(cv, m, dict(out=C("6b5030"), dark=C("cbb08a"), base=C("efdcb8"), light=C("fff6e2"), spec=C("ffffff")), 3, 2)
    for (x, y) in [(8, 7), (6, 10), (9, 11), (10, 6)]:
        cv.put(x, y, C("b99a72"))
    leaning = Canvas(16, 16)
    paste_leaning(leaning, cv, 0, 0, {2: 1, 3: 2, 4: 2, 5: 1, 7: -1, 8: -2, 9: -2, 10: -1, 12: 1, 13: 1}.get(at, 0))
    return leaning


def icon_sugar(at=0):
    """Two crystals sparkle."""
    cv = Canvas(16, 16)
    rows = ["................",
            "................",
            "................",
            "................",
            "................",
            ".......kkk......",
            "......kSSTk.....",
            ".....kSWSTtk....",
            "....kSSSTTtk....",
            "...kSWSSTTttk...",
            "..kSSSSTTTttqk..",
            ".kSSWSSTTTtttqk.",
            ".kTSSSTTTttttqk.",
            "..kkTTTtttqqkk..",
            "....kkkkkkkk....",
            "................"]
    cv.sprite(rows, {"k": C("5a6378"), "S": C("ffffff"), "W": C("dff3ff"), "T": C("e3e8f1"), "t": C("c3cad8"),
                     "q": C("9aa3b8")}, 0, 0)
    for x, y, first in ((4, 7, 2), (12, 6, 6)):
        reach = {0: 0, 1: 1, 2: 2, 3: 2, 4: 1, 5: 0}.get(at - first, -1)
        for d in range(reach + 1):
            for px, py in ((x + d, y), (x - d, y), (x, y + d), (x, y - d)):
                cv.put(px, py, C("ffffff") if d == 0 else C("bfe6ff"))
    return cv


def icon_bottle(at=0):
    """A light runs along the glass."""
    cv = Canvas(16, 16)
    rows = ["................",
            ".....kkkkkk.....",
            ".....kcBBak.....",
            "......kBak......",
            "......kBak......",
            ".....kcBBak.....",
            "....kcBBBBak....",
            "...kcBBBBBBak...",
            "..kcBBBBBBBBak..",
            "..kcBBBBBBBBak..",
            "..kBBBBBBBBBak..",
            "..kBBBBBBBBBak..",
            "..kaBBBBBBBaak..",
            "...kaaaaaaaak...",
            "....kkkkkkkk....",
            "................"]
    cv.sprite(rows, {"k": GLASS["out"], "c": GLASS["light"], "B": GLASS["body"], "a": GLASS["edge"]}, 0, 0)
    # once around, starting at the bottom left
    glass = [(x, y) for y in range(16) for x in range(16) if cv.get(x, y)[3] == GLASS["edge"][3]]
    glass.sort(key=lambda p: (math.atan2(p[1] - 8, p[0] - 7.5) - 2.2) % math.tau)
    for i, (x, y) in enumerate(glass):
        behind = 2 * (at - 2) - i
        if at and 0 <= behind < 5:
            cv.put(x, y, mix(cv.get(x, y), C("ffffff"), 1 - behind * 0.2))
    return cv


def icon_red_dye(at=0):
    """A ripple goes down the drop, then a gleam."""
    cv = Canvas(16, 16)
    rows = ["................",
            ".......kk.......",
            "......khRk......",
            "......khRk......",
            ".....khRRrk.....",
            ".....kHRRrk.....",
            "....khRRRRrk....",
            "....khRRRRrk....",
            "...khRRRRRRrk...",
            "...kHRRRRRRrk...",
            "...khRRRRRRrk...",
            "...khRRRRRrrk...",
            "....krRRRrrk....",
            ".....krrrrk.....",
            "......kkkk......",
            "................"]
    cv.sprite(rows, {"k": BERRY["out"], "h": BERRY["light"], "H": BERRY["spec"], "R": BERRY["base"], "r": BERRY["dark"]}, 0, 0)
    for y in range(2, 14):
        for x in range(16):
            down = at - 1 - y + abs(x - 8) // 3
            if at and cv.get(x, y) == BERRY["base"] and down in (0, 1, 2):
                cv.put(x, y, (BERRY["light"], mix(BERRY["base"], BERRY["light"], 0.5), BERRY["dark"])[down])
    glint(cv, at - 10, keep=outline(cv))
    return cv


def icon_bowl(at=0):
    """The bowl rocks, then a gleam runs over the wood."""
    cv = Canvas(16, 16)
    rows = ["................",
            "................",
            "................",
            "................",
            "................",
            "...kkkkkkkkkk...",
            "..kLLddddddLLk..",
            ".kLddddddddddLk.",
            ".kLLLddddddLMDk.",
            ".kLLMLLLLLLMMDk.",
            "..kLMMMMMMMDDk..",
            "..kLMMMMMMDDDk..",
            "...kMMMMMDDDk...",
            "....kkMDDDkk....",
            "......kkkk......",
            "................"]
    cv.sprite(rows, {"k": C("3a230f"), "L": C("b98a58"), "M": C("8a5f34"), "D": C("6a4522"), "d": C("54351a")}, 0, 0)
    glint(cv, at - 7, keep=outline(cv), strength=0.35)
    rocking = Canvas(16, 16)
    paste_leaning(rocking, cv, 0, 0, {2: 1, 3: 1, 5: -1, 6: -1}.get(at, 0))
    return rocking


def icon_snowball(at=0):
    """The snowball hops, and snow glitters on it."""
    cv = Canvas(16, 16)
    snow = dict(out=C("6f86a8"), dark=C("b4cbe4"), base=C("e2eefa"), light=C("ffffff"), spec=C("ffffff"))
    up = hop(at, 2)
    shade_blob(cv, disc_mask(11), snow, 3, 3 - up)
    for (x, y) in [(9, 6), (6, 9), (10, 10), (8, 12)]:
        cv.put(x, y - up, C("9db8d6"))
    for x, y, first in ((7, 6, 8), (10, 8, 11), (7, 10, 14)):
        if at - first in (0, 1, 2):
            cv.put(x, y, C("8fd0ff") if at - first == 1 else C("c4e6ff"))
    return cv


INGREDIENTS = {
    "sweet_berries": icon_sweet_berries,
    "glow_berries": icon_glow_berries,
    "egg": icon_egg,
    "sugar": icon_sugar,
    "glass_bottle": icon_bottle,
    "bowl": icon_bowl,
    "snowball": icon_snowball,
    "red_dye": icon_red_dye,
}
