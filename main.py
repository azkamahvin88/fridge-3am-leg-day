#!/usr/bin/env python3
"""Leg Day at 3 A.M. — one image for make.fun's fridge bounty.

A leftover chicken drumstick secretly overhead-presses a barbell whose
weights are olives, inside a dark fridge lit by its bulb, clock at 3.
Pure standard library: a tiny shape rasterizer rendered at 2x and
box-downscaled, plus a hand-rolled PNG encoder, so the grader sandbox
needs nothing installed. Deterministic, no network, no model calls.
Writes /output/entry.png (1024x1024); locally falls back to ./entry.png
when /output is not writable.
"""

import math
from array import array
import os
import struct
import zlib

SIZE = 1024
SS = 2  # supersampling factor for smooth edges
W = SIZE * SS
H = SIZE * SS


def rgb(hex_color):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


class Canvas:
    """RGBA byte canvas; shapes fill whole row spans (slice assignment and
    bytes.translate do the per-pixel work in C, keeping runtime seconds)."""

    def __init__(self):
        self.px = bytearray(W * H * 4)
        self._tables = {}

    def _span(self, y, x0, x1, color, alpha=1.0):
        if y < 0 or y >= H:
            return
        x0, x1 = max(0, x0), min(W - 1, x1)
        if x1 < x0:
            return
        start, end = (y * W + x0) * 4, (y * W + x1 + 1) * 4
        if alpha >= 1.0:
            self.px[start:end] = bytes(color + (255,)) * (x1 - x0 + 1)
            return
        key = (color, round(alpha, 3))
        tables = self._tables.get(key)
        if tables is None:
            tables = tuple(
                bytes(int(i * (1 - alpha) + color[k] * alpha)
                      for i in range(256)) for k in range(3))
            self._tables[key] = tables
        seg = bytes(self.px[start:end])
        out = bytearray(seg)
        for k in range(3):
            out[k::4] = seg[k::4].translate(tables[k])
        self.px[start:end] = out

    def vertical_gradient(self, top, bottom):
        for y in range(H):
            t = y / (H - 1)
            c = tuple(int(top[k] * (1 - t) + bottom[k] * t)
                       for k in range(3))
            self.px[y * W * 4:(y + 1) * W * 4] = bytes(c + (255,)) * W

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(int(y0 * SS), int(y1 * SS)):
            self._span(y, int(x0 * SS), int(x1 * SS) - 1, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rot:
            # Small rotated accents only; hero shapes stay axis-aligned.
            reach = int(max(rx, ry)) + 2
            cosr, sinr = math.cos(rot), math.sin(rot)
            for y in range(int(cy - reach), int(cy + reach) + 1):
                xs = []
                for x in range(int(cx - reach), int(cx + reach) + 1):
                    dx, dy = x - cx, y - cy
                    u = dx * cosr + dy * sinr
                    v = -dx * sinr + dy * cosr
                    if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                        xs.append(x)
                if xs:
                    self._span(y, xs[0], xs[-1], color, alpha)
            return
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1.0:
                continue
            half = rx * math.sqrt(1.0 - t * t)
            self._span(y, int(cx - half), int(cx + half), color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def ring(self, cx, cy, r, width, color, alpha=1.0,
             start=0.0, end=2 * math.pi):
        steps = max(12, int(r * abs(end - start) / max(2.0, width / 3)))
        for i in range(steps + 1):
            a = start + (end - start) * i / steps
            self.circle(cx + r * math.cos(a), cy + r * math.sin(a),
                        width / 2, color, alpha)

    def polygon(self, points, color, alpha=1.0):
        pts = [(x * SS, y * SS) for x, y in points]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._span(y, int(nodes[i]), int(nodes[i + 1]), color, alpha)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist / max(2.0, width / 3)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color, alpha)

    def rounded_rect(self, x0, y0, x1, y1, r, color, alpha=1.0):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color, alpha)

    def glow(self, cx, cy, r, color, strength=0.55):
        layers = 36
        for i in range(layers, 0, -1):
            self.circle(cx, cy, r * i / layers, color,
                        alpha=strength / layers)


def downscale(canvas):
    """Box-downscale the supersampled RGBA canvas to SIZE x SIZE RGB."""
    arr = array("I")
    arr.frombytes(bytes(canvas.px))
    out = array("I", bytes(4 * SIZE * SIZE))
    for y in range(SIZE):
        base = y * SS * W
        row = y * SIZE
        for x in range(SIZE):
            i = base + x * SS
            p00, p01 = arr[i], arr[i + 1]
            p10, p11 = arr[i + W], arr[i + W + 1]
            r = ((p00 & 255) + (p01 & 255) + (p10 & 255)
                 + (p11 & 255)) // 4
            g = (((p00 >> 8) & 255) + ((p01 >> 8) & 255)
                 + ((p10 >> 8) & 255) + ((p11 >> 8) & 255)) // 4
            b = (((p00 >> 16) & 255) + ((p01 >> 16) & 255)
                 + ((p10 >> 16) & 255) + ((p11 >> 16) & 255)) // 4
            out[row + x] = r | (g << 8) | (b << 16) | (255 << 24)
    raw = bytearray(out.tobytes())
    del raw[3::4]
    return bytes(raw)


def write_png(path, pixels):
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2,
                                         0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# Palette: cold dark fridge blues against one warm golden hero.
NAVY_TOP = rgb("#1b3a5c")
NAVY_BOT = rgb("#0a1a30")
WALL = rgb("#24466b")
WALL_DARK = rgb("#132c49")
SHELF = rgb("#9fc3dd")
SHELF_EDGE = rgb("#d7ecf7")
BULB = rgb("#ffd873")
BULB_CORE = rgb("#fff3c4")
MEAT = rgb("#c96f2e")
MEAT_LIGHT = rgb("#e59a4c")
MEAT_DARK = rgb("#8f4a1c")
OUTLINE = rgb("#3d2210")
BONE = rgb("#f7ecd4")
BAND = rgb("#d92b3a")
BAND_DARK = rgb("#a31524")
OLIVE = rgb("#5d8a2a")
OLIVE_LIGHT = rgb("#84b73e")
PIMENTO = rgb("#d92b3a")
BAR = rgb("#e8dcc0")
SWEAT = rgb("#7fd4ff")
INK = rgb("#241207")
WHITE = rgb("#ffffff")
MUTED_JAR = rgb("#33506e")
MUTED_FOOD = rgb("#47637f")


def draw_fridge(c):
    c.vertical_gradient(rgb("#050d1a"), rgb("#050d1a"))
    # Fridge cavity with softly lit back wall.
    c.rounded_rect(46, 36, 978, 988, 56, WALL_DARK)
    c.rounded_rect(74, 62, 950, 962, 44, WALL)
    # Cavity gradient by hand: lighter near the bulb, darker low.
    for i in range(28):
        t = i / 27
        col = tuple(int(NAVY_TOP[k] * (1 - t) + NAVY_BOT[k] * t)
                    for k in range(3))
        y0 = 62 + i * 32
        c.rect(96, y0, 928, min(962, y0 + 34), col)
    c.rounded_rect(74, 62, 950, 150, 44, WALL)  # top inner lip
    # Side walls catching a little light.
    c.rect(74, 120, 112, 962, rgb("#2c5278"))
    c.rect(912, 120, 950, 962, rgb("#1d3d5f"))
    # Shelf floor the hero stands on.
    c.rect(74, 936, 950, 962, rgb("#173453"))
    c.rect(74, 922, 950, 942, SHELF)
    c.rect(74, 922, 950, 930, SHELF_EDGE)
    # Bulb and its warm pool of light.
    c.glow(512, 150, 520, BULB, 0.34)
    c.rounded_rect(462, 66, 562, 104, 16, rgb("#c9d8e4"))
    c.circle(512, 138, 44, BULB)
    c.circle(512, 138, 30, BULB_CORE)
    # Clock on the back wall, hands at exactly 3.
    c.circle(676, 156, 60, rgb("#0d2138"))
    c.circle(676, 156, 53, rgb("#eef6fb"))
    for k in range(12):
        a = k * math.pi / 6
        c.circle(676 + 42 * math.cos(a), 156 + 42 * math.sin(a),
                 5 if k % 3 == 0 else 3, rgb("#33506e"))
    c.line(676, 156, 676, 118, 9, INK)           # minute hand up
    c.line(676, 156, 710, 156, 11, INK)          # hour hand at 3
    c.circle(676, 156, 7, BAND)


def draw_background_food(c):
    """Two muted neighbours so the hero reads as one of the fridge crowd."""
    # Pickle jar, back left.
    c.rounded_rect(128, 648, 262, 922, 26, MUTED_JAR)
    c.rounded_rect(120, 612, 270, 654, 14, rgb("#7a4a21"))
    for cx, cy in ((166, 770), (224, 756)):
        c.ellipse(cx, cy, 27, 96, rgb("#223c56"))
        c.ellipse(cx, cy, 21, 90, MUTED_FOOD)
        c.circle(cx - 6, cy - 40, 5, MUTED_JAR)
        c.circle(cx + 7, cy + 6, 5, MUTED_JAR)
        c.circle(cx - 5, cy + 48, 5, MUTED_JAR)
    # Cheese wedge, back right, asleep under the shelf shadow.
    c.polygon([(748, 922), (924, 922), (924, 742)], rgb("#8a6a2f"))
    c.polygon([(762, 922), (924, 922), (924, 766)], rgb("#a37f38"))
    for cx, cy, r in ((872, 856, 26), (820, 888, 16), (900, 800, 14)):
        c.circle(cx, cy, r, rgb("#7d5f28"))
    # Closed eye on the cheese: the whole fridge sleeps but one.
    c.ring(856, 830, 20, 6, rgb("#4d3a14"), start=0.15 * math.pi,
           end=0.85 * math.pi)


def draw_barbell(c):
    # Toothpick bar.
    c.line(178, 258, 846, 258, 17, rgb("#8a6a45"))
    c.line(178, 252, 846, 252, 7, BAR)
    # Olive weights: two each side, big enough to read at thumbnail size.
    for cx, r in ((238, 66), (330, 54), (694, 54), (786, 66)):
        c.circle(cx, 258, r + 7, rgb("#2e4a12"))
        c.circle(cx, 258, r, OLIVE)
        c.ellipse(cx - r * 0.34, 258 - r * 0.38, r * 0.34, r * 0.2,
                  OLIVE_LIGHT, rot=-0.6)
        c.circle(cx, 258, r * 0.3, PIMENTO)
        c.circle(cx, 258, r * 0.13, rgb("#8f1420"))
    # Strain arcs above the bar.
    for cx in (238, 786):
        c.ring(cx, 182, 40, 8, SWEAT, alpha=0.75,
               start=1.15 * math.pi, end=1.85 * math.pi)


def draw_drumstick(c):
    # Ground shadow on the shelf.
    c.ellipse(512, 918, 248, 34, rgb("#081627"), alpha=0.55)
    # Arms up to the bar, drawn before the meat so shoulders tuck under.
    for sx, hx in ((386, 362), (638, 662)):
        c.line(sx, 500, hx, 272, 46, OUTLINE)
        c.line(sx, 500, hx, 272, 34, MEAT)
        c.circle(hx, 262, 30, OUTLINE)
        c.circle(hx, 262, 23, MEAT_LIGHT)
    # Legs and sneakers under the bone.
    c.line(492, 872, 424, 898, 26, OUTLINE)
    c.line(532, 872, 602, 898, 26, OUTLINE)
    for cx, flip in ((398, -1), (628, 1)):
        c.ellipse(cx, 906, 66, 28, OUTLINE)
        c.ellipse(cx, 900, 60, 24, BAND)
        c.ellipse(cx + flip * 34, 906, 30, 16, WHITE)
        c.rect(cx - 58, 918, cx + 58, 930, WHITE)
    # The bone: the drumstick's own handle, doubling as its body.
    c.polygon([(460, 716), (564, 716), (538, 884), (486, 884)], OUTLINE)
    c.polygon([(473, 722), (551, 722), (531, 874), (493, 874)], BONE)
    c.circle(486, 882, 37, OUTLINE)
    c.circle(540, 882, 37, OUTLINE)
    c.circle(486, 882, 30, BONE)
    c.circle(540, 882, 30, BONE)
    # The meat: a drumstick teardrop, fat at the top, tapering to the bone,
    # so the silhouette reads chicken leg, not potato.
    c.polygon([(352, 520), (672, 520), (570, 772), (454, 772)], OUTLINE)
    c.polygon([(364, 526), (660, 526), (562, 762), (462, 762)], MEAT)
    c.ellipse(512, 758, 62, 34, OUTLINE)
    c.ellipse(512, 756, 54, 28, MEAT)
    c.ellipse(512, 528, 206, 212, OUTLINE)
    c.ellipse(512, 528, 194, 200, MEAT)
    c.ellipse(440, 448, 82, 108, MEAT_LIGHT, alpha=0.55)
    c.ellipse(512, 706, 132, 58, MEAT_DARK, alpha=0.4)
    # Crispy speckles.
    for cx, cy, r in ((404, 560, 10), (628, 520, 12), (586, 646, 9),
                      (438, 660, 8), (660, 612, 8), (378, 470, 8)):
        c.circle(cx, cy, r, MEAT_DARK, alpha=0.55)
    # Red sweatband with a knot flying off to the right.
    c.polygon([(336, 430), (688, 398), (700, 462), (348, 496)], BAND_DARK)
    c.polygon([(344, 424), (684, 394), (694, 448), (354, 480)], BAND)
    c.polygon([(688, 404), (772, 372), (748, 438), (694, 446)], BAND)
    c.polygon([(692, 438), (764, 452), (724, 508), (688, 466)], BAND_DARK)
    # Face: squeezed-shut eyes, gritted teeth. Maximum effort.
    c.line(398, 540, 452, 566, 15, INK)
    c.line(398, 592, 452, 566, 15, INK)
    c.line(626, 540, 572, 566, 15, INK)
    c.line(626, 592, 572, 566, 15, INK)
    c.line(392, 512, 456, 532, 14, INK)
    c.line(632, 512, 568, 532, 14, INK)
    c.rounded_rect(448, 622, 576, 682, 22, INK)
    c.rounded_rect(458, 630, 566, 674, 16, WHITE)
    for x in (486, 512, 538):
        c.line(x, 632, x, 672, 6, rgb("#b9c4cc"))
    c.line(460, 652, 564, 652, 6, rgb("#b9c4cc"))
    # Blush of effort on both cheeks.
    c.ellipse(392, 626, 34, 20, BAND, alpha=0.4)
    c.ellipse(632, 626, 34, 20, BAND, alpha=0.4)
    # Sweat drops flying off.
    for cx, cy, s in ((300, 430, 26), (724, 540, 30), (268, 590, 20),
                      (752, 392, 20), (512, 330, 18)):
        c.polygon([(cx, cy - s * 1.5), (cx - s * 0.72, cy + s * 0.4),
                   (cx + s * 0.72, cy + s * 0.4)], SWEAT)
        c.circle(cx, cy + s * 0.42, s * 0.72, SWEAT)
        c.circle(cx - s * 0.24, cy + s * 0.2, s * 0.2, WHITE)


def draw_scene():
    c = Canvas()
    draw_fridge(c)
    draw_background_food(c)
    draw_drumstick(c)
    draw_barbell(c)
    # A small towel and a spare olive dumbbell on the shelf.
    c.rounded_rect(282, 894, 356, 920, 10, rgb("#d7ecf7"))
    c.rect(282, 903, 356, 910, SWEAT)
    c.line(676, 902, 736, 902, 10, BAR)
    c.circle(668, 902, 22, OLIVE)
    c.circle(744, 902, 22, OLIVE)
    c.circle(668, 902, 8, PIMENTO)
    c.circle(744, 902, 8, PIMENTO)
    # Vignette: darken the corners so the bulb pool owns the frame.
    for cx, cy in ((0, 0), (SIZE, 0), (0, SIZE), (SIZE, SIZE)):
        c.glow(cx, cy, 560, rgb("#02070f"), 0.5)
    return c


def main():
    pixels = downscale(draw_scene())
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out, pixels)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        size = write_png(out, pixels)
    print(f"wrote {out} {SIZE}x{SIZE} {size} bytes")


if __name__ == "__main__":
    main()
