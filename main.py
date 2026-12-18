"""Brewed to Perfection: A Sleepy Owl Barista's First Latte Art.

Draws one 1024x1024 picture procedurally -- a tiny, sleepy owl
barista in a cafe apron, one eye half-shut, feathers ruffled,
pouring steamed milk into a ceramic mug to reveal a hilariously
crooked heart -- and writes it as a PNG to /output/entry.png.

Everything is computed from shapes (ellipses, polygons, capsules
and an implicit heart curve) with a small scanline rasterizer,
then encoded as PNG with zlib/struct from the standard library.
No image assets, no embedded data: same picture every run.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    """A tiny RGB rasterizer: spans in, PNG bytes out."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.px = bytearray(width * height * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(round(x0)))
        x1 = min(self.w - 1, int(round(x1)))
        if x1 < x0:
            return
        row = y * self.w * 3
        r, g, b = color
        for x in range(x0, x1 + 1):
            i = row + x * 3
            self.px[i] = r
            self.px[i + 1] = g
            self.px[i + 2] = b

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            self.span(y, x0, x1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, nodes[i], nodes[i + 1], color)

    def capsule(self, x0, y0, x1, y1, r, color):
        """Thick line segment with round caps."""
        lo_x, hi_x = min(x0, x1) - r, max(x0, x1) + r
        lo_y, hi_y = min(y0, y1) - r, max(y0, y1) + r
        dx, dy = x1 - x0, y1 - y0
        length2 = dx * dx + dy * dy or 1.0
        for y in range(int(lo_y), int(hi_y) + 1):
            for x in range(int(lo_x), int(hi_x) + 1):
                t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
                px, py = x0 + t * dx, y0 + t * dy
                if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                    self.span(y, x, x, color)

    def heart(self, cx, cy, size, color, tilt=0.0, lopsided=1.0,
              squash=1.0):
        """Implicit heart curve, tilted / lopsided / squashed flat
        (squash < 1 lays it on a latte surface in perspective)."""
        cos_t, sin_t = math.cos(tilt), math.sin(tilt)
        reach = int(size * 1.6)
        for y in range(int(cy - reach), int(cy + reach) + 1):
            for x in range(int(cx - reach), int(cx + reach) + 1):
                dy = (y - cy) / squash
                u = ((x - cx) * cos_t + dy * sin_t) / size
                v = (-(x - cx) * sin_t + dy * cos_t) / size
                v = -v  # heart points down in picture space
                if u > 0:
                    u *= lopsided
                if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0:
                    self.span(y, x, x, color)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


# Palette: warm morning cafe, cream and cocoa, teal accents.
WALL_TOP = (250, 226, 188)
WALL_BOT = (243, 196, 150)
WINDOW = (255, 244, 214)
WOOD = (146, 94, 58)
WOOD_DARK = (110, 68, 40)
OWL = (150, 104, 72)
OWL_DARK = (116, 76, 50)
CREAM = (255, 240, 214)
APRON = (64, 128, 122)
APRON_DARK = (46, 99, 94)
MUG = (214, 84, 74)
MUG_DARK = (176, 62, 54)
COFFEE = (122, 72, 40)
MILK = (255, 250, 238)
INK = (52, 36, 28)
PINK = (244, 160, 150)
STEEL = (188, 198, 206)
STEEL_DARK = (140, 152, 164)


def draw_scene(c):
    # Wall: vertical morning gradient.
    for y in range(H):
        t = y / H
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        c.span(y, 0, W - 1, color)

    # Arched window behind the owl, sun disc inside. The frame
    # bars stay inside the arch so nothing pokes through it.
    c.rect(112, 300, 512, 760, WINDOW)
    c.ellipse(312, 300, 200, 190, WINDOW)
    c.circle(240, 300, 74, (255, 205, 110))
    c.rect(300, 185, 324, 760, WOOD)
    c.rect(112, 500, 512, 524, WOOD)
    c.ellipse(312, 300, 200, 190, WINDOW)  # re-soften arch top
    c.circle(240, 300, 74, (255, 205, 110))
    c.rect(300, 118, 324, 760, WOOD)  # frame meets the arch

    # Hanging cafe lamp and a little menu board, top right.
    c.capsule(852, 0, 852, 128, 6, INK)
    c.polygon([(782, 205), (922, 205), (878, 128), (826, 128)], APRON)
    c.circle(852, 218, 26, (255, 214, 120))
    c.rect(688, 84, 796, 238, WOOD_DARK)
    c.rect(700, 96, 784, 226, (74, 58, 48))
    for i, wdt in enumerate((58, 40, 64, 34)):
        c.rect(712, 116 + i * 28, 712 + wdt, 124 + i * 28, CREAM)
    c.heart(742, 196, 13, PINK, tilt=0.3, lopsided=1.3)

    # Counter the owl stands behind.
    c.rect(0, 780, W - 1, H - 1, WOOD)
    c.rect(0, 780, W - 1, 812, WOOD_DARK)
    for x in range(60, W, 170):
        c.rect(x, 830, x + 8, H - 1, WOOD_DARK)

    # Owl body and belly.
    c.ellipse(430, 640, 215, 235, OWL)
    c.ellipse(430, 700, 140, 165, CREAM)
    # Apron over the belly, with straps.
    c.polygon([(330, 560), (530, 560), (565, 850), (295, 850)], APRON)
    c.capsule(345, 470, 360, 575, 17, APRON_DARK)
    c.capsule(515, 470, 500, 575, 17, APRON_DARK)
    c.rect(385, 720, 475, 800, APRON_DARK)

    # Head, ear tufts, face discs.
    c.polygon([(285, 300), (330, 175), (385, 275)], OWL_DARK)
    c.polygon([(575, 300), (530, 175), (475, 275)], OWL_DARK)
    c.ellipse(430, 385, 205, 185, OWL)
    c.ellipse(362, 385, 88, 95, CREAM)
    c.ellipse(498, 385, 88, 95, CREAM)

    # Eyes: left wide and trying hard, right half-shut -- a heavy
    # lid covers the top two thirds, leaving a sleepy crescent
    # with a drooping lash line. A tiny "z" drifts off the tuft.
    c.circle(362, 385, 34, INK)
    c.circle(374, 372, 11, MILK)
    c.ellipse(498, 398, 34, 26, INK)
    c.ellipse(498, 372, 42, 28, CREAM)  # lid, face-disc coloured
    c.capsule(460, 394, 536, 390, 8, INK)
    c.capsule(536, 390, 550, 402, 6, INK)  # one droopy lash
    for (zx, zy, zs) in ((618, 238, 26), (656, 196, 36)):
        c.capsule(zx, zy, zx + zs, zy, 7, APRON_DARK)
        c.capsule(zx + zs, zy, zx, zy + zs, 7, APRON_DARK)
        c.capsule(zx, zy + zs, zx + zs, zy + zs, 7, APRON_DARK)

    # Beak and blush.
    c.polygon([(408, 432), (452, 432), (430, 468)], (240, 164, 64))
    c.ellipse(300, 462, 34, 20, PINK)
    c.ellipse(560, 462, 34, 20, PINK)

    # Ruffled feathers: uneven zigzag tufts sticking out of the
    # cheeks and chest, like it slept in them. Which it did.
    for (x, y, flip) in ((238, 420, -1), (252, 492, -1), (622, 420, 1),
                         (608, 492, 1)):
        c.polygon([(x, y), (x + 52 * flip, y + 16), (x + 6 * flip, y + 34),
                   (x + 46 * flip, y + 52), (x, y + 66)], OWL_DARK)
    for i, x in enumerate(range(352, 500, 34)):
        drop = 16 if i % 2 else 0
        c.polygon([(x, 528 + drop), (x + 32, 528 + drop),
                   (x + 16, 566 + drop)], OWL_DARK)

    # Left wing resting on the counter.
    c.ellipse(235, 660, 62, 130, OWL_DARK)

    # Right wing raised, holding a tilted steel milk pitcher.
    c.capsule(600, 600, 700, 520, 46, OWL_DARK)
    c.polygon([(668, 430), (812, 478), (778, 612), (650, 566)], STEEL)
    c.polygon([(668, 430), (812, 478), (800, 512), (660, 466)], STEEL_DARK)
    c.capsule(800, 500, 852, 548, 13, STEEL_DARK)

    # The milk stream, arcing down into the mug and landing
    # just off-centre, which is where the trouble starts.
    for t in [i / 48 for i in range(49)]:
        x = 668 + (758 - 668) * t
        y = 470 + (736 - 470) * t * t
        c.circle(x, y, 9 - 4 * t, MILK)

    # Saucer, then the big ceramic mug in the foreground.
    c.ellipse(735, 978, 168, 30, CREAM)
    c.ellipse(735, 972, 128, 22, (232, 214, 188))
    c.ellipse(872, 838, 78, 92, MUG_DARK)
    c.ellipse(872, 838, 52, 66, WOOD)
    c.polygon([(618, 742), (852, 742), (828, 968), (642, 968)], MUG)
    c.ellipse(735, 742, 117, 34, MUG_DARK)
    c.ellipse(735, 742, 104, 28, COFFEE)

    # The latte art: a heart lying flat on the coffee, poured
    # with great confidence and very little accuracy -- tilted,
    # one lobe much bigger than the other, drifting right.
    c.heart(748, 742, 64, MILK, tilt=0.42, lopsided=1.55, squash=0.52)
    c.circle(668, 752, 7, MILK)   # stray splashes
    c.circle(690, 726, 5, MILK)

    # Steam curls (pale and thin, so they never read as a second
    # milk stream) and a few coffee beans on the counter.
    for base_x in (664, 812):
        for t in [i / 30 for i in range(31)]:
            x = base_x + 16 * math.sin(t * 5.2)
            y = 700 - 96 * t
            c.circle(x, y, 5, (242, 222, 196))
    for (bx, by) in ((560, 962), (600, 986), (920, 976)):
        c.ellipse(bx, by, 20, 14, COFFEE)
        c.capsule(bx - 12, by, bx + 12, by, 4, WOOD_DARK)


def main():
    canvas = Canvas(W, H)
    draw_scene(canvas)
    data = canvas.png_bytes()
    assert len(data) <= 1024 * 1024, f"PNG is {len(data)} bytes"
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    target = Path(override) / "entry.png" if override else Path("/output/entry.png")
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    except OSError:
        target = Path("entry.png")
        target.write_bytes(data)
    print(f"sleepy owl barista, crooked heart: {W}x{H} PNG, "
          f"{len(data)} bytes -> {target}")


if __name__ == "__main__":
    main()
