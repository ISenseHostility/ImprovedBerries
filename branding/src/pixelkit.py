"""Tiny pixel-art toolkit: a canvas with exact-pixel drawing, two hand-made bitmap fonts and text effects.

Everything is drawn at 1 logical pixel = 1 image pixel and scaled up with nearest-neighbour at the end,
so the art stays crisp at any size.
"""
import itertools
import math

from PIL import Image

# ---------------------------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------------------------


def hex_rgba(value, alpha=255):
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha)


def mix(a, b, t):
    """Linear blend between two RGBA tuples."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(4))


TRANSPARENT = (0, 0, 0, 0)

# ---------------------------------------------------------------------------------------------
# Fonts. "#" = ink. Glyphs share a baseline at row 6; rows 7-8 hold descenders.
# ---------------------------------------------------------------------------------------------

_BIG = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["....#", "....#", "....#", "....#", "#...#", "#...#", ".###."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####"],
    "b": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."],
    "c": ["....", "....", ".###", "#...", "#...", "#...", ".###"],
    "d": ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."],
    "f": ["..##", ".#..", "###.", ".#..", ".#..", ".#..", ".#.."],
    "g": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "h": ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "i": ["#", ".", "#", "#", "#", "#", "#"],
    "j": ["..#", "...", "..#", "..#", "..#", "..#", "..#", "#.#", ".#."],
    "k": ["#...", "#...", "#..#", "#.#.", "##..", "#.#.", "#..#"],
    "l": ["#.", "#.", "#.", "#.", "#.", "#.", ".#"],
    "m": [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."],
    "p": [".....", ".....", "####.", "#...#", "#...#", "#...#", "####.", "#....", "#...."],
    "q": [".....", ".....", ".####", "#...#", "#...#", "#...#", ".####", "....#", "....#"],
    "r": ["....", "....", "#.##", "##..", "#...", "#...", "#..."],
    "s": [".....", ".....", ".####", "#....", ".###.", "....#", "####."],
    "t": [".#..", ".#..", "####", ".#..", ".#..", ".#..", "..##"],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"],
    "v": [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "w": [".....", ".....", "#...#", "#...#", "#.#.#", "#.#.#", ".#.#."],
    "x": [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "y": [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####", "....#", ".###."],
    "z": [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": [".#.", "##.", ".#.", ".#.", ".#.", ".#.", "###"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": ["..", "..", "..", "..", "..", "..", ".#", "#."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    ":": [".", ".", ".", "#", ".", ".", "#"],
    "-": ["...", "...", "...", "###", "...", "...", "..."],
    "+": ["...", "...", ".#.", "###", ".#.", "...", "..."],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "(": [".#", "#.", "#.", "#.", "#.", "#.", ".#"],
    ")": ["#.", ".#", ".#", ".#", ".#", ".#", "#."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "·": [".", ".", ".", "#", ".", ".", "."],
    "•": ["...", "...", "...", ".#.", "...", "...", "..."],  # separator with breathing room
}

_SMALL = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".##", "#..", "#.#", "#.#", ".##"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "O": [".#.", "#.#", "#.#", "#.#", ".#."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "Q": [".#.", "#.#", "#.#", "##.", ".##"],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "Z": ["###", "..#", ".#.", "#..", "###"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["##.", "..#", ".#.", "#..", "###"],
    "3": ["##.", "..#", ".#.", "..#", "##."],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "##.", "..#", "##."],
    "6": [".##", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "##."],
    ".": [".", ".", ".", ".", "#"],
    "-": ["...", "...", "###", "...", "..."],
    "·": [".", ".", "#", ".", "."],
    ":": [".", "#", ".", "#", "."],
    "+": ["...", ".#.", "###", ".#.", "..."],
    "/": ["..#", "..#", ".#.", "#..", "#.."],
}


class Font:
    def __init__(self, glyphs, space, spacing, height):
        self.glyphs = glyphs
        self.space = space
        self.spacing = spacing
        self.height = height  # cap height, the baseline is at row height - 1

    def glyph(self, ch):
        if ch == " ":
            return None
        g = self.glyphs.get(ch)
        if g is None:
            g = self.glyphs.get(ch.upper())
        if g is None:
            raise KeyError(f"no glyph for {ch!r}")
        return g

    def width(self, text, scale=1, spacing=None):
        spacing = self.spacing if spacing is None else spacing
        w = 0
        for i, ch in enumerate(text):
            g = self.glyph(ch)
            w += (self.space if g is None else len(g[0])) * scale
            if i < len(text) - 1:
                w += spacing * scale
        return w

    def mask(self, text, scale=1, spacing=None):
        """Returns a set of (x, y) ink pixels for the text; y = 0 is the top of the cap height."""
        spacing = self.spacing if spacing is None else spacing
        pts = set()
        x = 0
        for i, ch in enumerate(text):
            g = self.glyph(ch)
            if g is None:
                x += self.space * scale
            else:
                for gy, row in enumerate(g):
                    for gx, c in enumerate(row):
                        if c == "#":
                            for sy in range(scale):
                                for sx in range(scale):
                                    pts.add((x + gx * scale + sx, gy * scale + sy))
                x += len(g[0]) * scale
            if i < len(text) - 1:
                x += spacing * scale
        return pts


BIG = Font(_BIG, space=3, spacing=1, height=7)
SMALL = Font(_SMALL, space=2, spacing=1, height=5)

# ---------------------------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------------------------


def save_gif(frames, path, scale, delay):
    """Saves RGBA images as an endless GIF, scaled up. All frames share one palette, or colours would flicker."""
    # A GIF only knows solid and see-through.
    for f in frames:
        f.putalpha(f.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
    seen, still = {}, 0
    for f in frames:
        for count, c in f.getcolors(f.width * f.height):
            if c[3]:
                seen[c] = seen.get(c, 0) + count
        still = still or len(seen)
    # The colours of the still picture come first, because those have to stay as they are.
    first = {c: i for i, c in enumerate(seen)}
    palette, index = shared_palette(sorted(seen, key=lambda c: (first[c] >= still, -seen[c], c)), still)
    # 0 is see-through: the corners, and in later frames also whatever did not change.
    indexed = [[index.get(p, 0) for p in zip(*[iter(f.tobytes())] * 4)] for f in frames]
    out = []
    for i, pixels in enumerate(indexed):
        if i:
            pixels = [0 if p == before else p for p, before in zip(pixels, indexed[i - 1])]
        image = Image.frombytes("P", frames[i].size, bytes(pixels))
        image.putpalette([0, 0, 0] + [v for c in palette for v in c[:3]])
        out.append(image.resize((image.width * scale, image.height * scale), Image.NEAREST))
    out[0].save(path, save_all=True, append_images=out[1:], duration=delay, loop=0, transparency=0, disposal=1,
                optimize=False)


def shared_palette(colors, still):
    """At most 255 colours, and the entry (from 1) of each of the given ones. If there are more, colours after the first
    `still` share the entry of an earlier one that looks nearly the same."""
    for apart in itertools.count(0, 2):
        same, palette = {}, []
        for i, c in enumerate(colors):
            near = min(palette, key=lambda p: math.dist(p, c)) if apart and (i >= still or still > 255) else None
            if near and math.dist(near, c) <= apart:
                same[c] = near
            else:
                same[c] = c
                palette.append(c)
        if len(palette) < 256:
            palette.sort()
            return palette, {c: palette.index(near) + 1 for c, near in same.items()}


class Canvas:
    def __init__(self, w, h, fill=TRANSPARENT):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w, h), fill)
        self.px = self.img.load()

    # --- basic pixels -------------------------------------------------------------------------
    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            if len(c) == 4 and c[3] < 255:
                base = self.px[x, y]
                a = c[3] / 255
                self.px[x, y] = (round(base[0] * (1 - a) + c[0] * a), round(base[1] * (1 - a) + c[1] * a),
                                 round(base[2] * (1 - a) + c[2] * a), max(base[3], c[3]))
            else:
                self.px[x, y] = c

    def glow(self, x, y, rgb, strength):
        """Additive light: brightens what is already there (used for glowing berries and fireflies)."""
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        base = self.px[x, y]
        if base[3] == 0:
            self.put(x, y, (rgb[0], rgb[1], rgb[2], int(255 * min(1.0, strength))))
            return
        self.px[x, y] = tuple(min(255, base[i] + int(rgb[i] * strength)) for i in range(3)) + (base[3],)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def points(self, pts, c, dx=0, dy=0):
        for (x, y) in pts:
            self.put(x + dx, y + dy, c)

    # --- sprites ------------------------------------------------------------------------------
    def sprite(self, rows, palette, x, y, flip=False):
        """Draws a character-grid sprite. Characters missing from the palette (or ".") are transparent."""
        for sy, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for sx, ch in enumerate(row):
                c = palette.get(ch)
                if c is not None:
                    self.put(x + sx, y + sy, c)

    def paste(self, other, x, y):
        """Alpha-composites another canvas (or PIL image) at (x, y)."""
        img = other.img if isinstance(other, Canvas) else other
        layer = Image.new("RGBA", self.img.size, TRANSPARENT)
        layer.paste(img, (x, y))
        self.img.alpha_composite(layer)
        self.px = self.img.load()

    # --- shapes -------------------------------------------------------------------------------
    def rounded_mask(self, x, y, w, h, r):
        """Pixel set of a rounded rectangle with a stepped (pixel-art) corner of radius r (0-3)."""
        cuts = {0: [], 1: [1], 2: [2, 1], 3: [3, 1, 1]}[r]
        pts = set()
        for yy in range(h):
            inset = 0
            if yy < len(cuts):
                inset = cuts[yy]
            elif h - 1 - yy < len(cuts):
                inset = cuts[h - 1 - yy]
            for xx in range(inset, w - inset):
                pts.add((x + xx, y + yy))
        return pts

    def vgradient(self, pts, stops, dither=True):
        """Fills a pixel set with banded vertical colour stops, with a checker dither row between bands."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        y0, y1 = min(ys), max(ys)
        n = len(stops)
        span = max(1, y1 - y0 + 1)
        for (x, y) in pts:
            t = (y - y0) / span * n
            band = min(n - 1, int(t))
            c = stops[band]
            frac = t - band
            if dither and band < n - 1 and frac > 0.82 and (x + y) % 2 == 0:
                c = stops[band + 1]
            self.put(x, y, c)

    def scaled(self, factor):
        return self.img.resize((self.w * factor, self.h * factor), Image.NEAREST)

    def save(self, path, factor=1):
        self.scaled(factor).save(path, optimize=True)


# ---------------------------------------------------------------------------------------------
# Mask helpers
# ---------------------------------------------------------------------------------------------


def dilate(pts, diagonal=True):
    out = set(pts)
    for (x, y) in pts:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if not diagonal and dx and dy:
                    continue
                out.add((x + dx, y + dy))
    return out


def shift(pts, dx, dy):
    return {(x + dx, y + dy) for (x, y) in pts}


def fancy_text(canvas, text, x, y, fill_stops, outline, shadow=None, scale=2, font=BIG, highlight=None,
               spacing=None, shadow_offset=(1, 2)):
    """Title text: gradient fill, 1px outline and an optional drop shadow, like the user's other banners."""
    m = shift(font.mask(text, scale, spacing), x, y)
    ring = dilate(m)
    if shadow is not None:
        canvas.points(shift(ring, *shadow_offset), shadow)
    canvas.points(ring, outline)
    canvas.vgradient(m, fill_stops, dither=False)
    if highlight is not None:
        # light top edge on every stroke
        for (px_, py_) in m:
            if (px_, py_ - 1) not in m:
                canvas.put(px_, py_, highlight)
    return font.width(text, scale, spacing)


def plain_text(canvas, text, x, y, color, font=BIG, scale=1, shadow=None, spacing=None, outline=None):
    m = shift(font.mask(text, scale, spacing), x, y)
    if outline is not None:
        canvas.points(dilate(m, diagonal=False), outline)
    if shadow is not None:
        canvas.points(shift(m, 0, 1), shadow)
    canvas.points(m, color)
    return font.width(text, scale, spacing)
