#!/usr/bin/env python3
"""Draw the Cutest Puppy — a program that draws ONE cute puppy image with code.

Pure Python standard library. Renders a 1024x1024 cartoon puppy (big head,
floppy ears, oversized sparkly eyes, pink tongue, little paws) with a tiny
vector rasterizer (rotated ellipses and polygons with edge anti-aliasing)
and writes a PNG to /output/entry.png.

No network, no files read, no randomness: the same input always produces
the same bytes.
"""

import math
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"

# ---------------------------------------------------------------- canvas ---
pix = bytearray(W * H * 3)


def _blend(px, py, r, g, b, a):
    """Blend one pixel. a is coverage*opacity in 0..1."""
    if a <= 0.0 or px < 0 or px >= W or py < 0 or py >= H:
        return
    i = (py * W + px) * 3
    if a >= 1.0:
        pix[i] = r
        pix[i + 1] = g
        pix[i + 2] = b
    else:
        ia = 1.0 - a
        pix[i] = int(r * a + pix[i] * ia + 0.5)
        pix[i + 1] = int(g * a + pix[i + 1] * ia + 0.5)
        pix[i + 2] = int(b * a + pix[i + 2] * ia + 0.5)


def _span(y, x1, x2, r, g, b, opacity):
    """Fill the horizontal span [x1, x2] on row y with fractional edge AA."""
    if y < 0 or y >= H or x2 < 0 or x1 >= W:
        return
    lo = math.floor(x1)
    hi = math.floor(x2)
    if lo == hi:
        _blend(lo, y, r, g, b, (x2 - x1) * opacity)
        return
    _blend(lo, y, r, g, b, (lo + 1 - x1) * opacity)
    _blend(hi, y, r, g, b, (x2 - hi) * opacity)
    base = y * W * 3
    if opacity >= 1.0:
        for x in range(max(lo + 1, 0), min(hi, W)):
            i = base + x * 3
            pix[i] = r
            pix[i + 1] = g
            pix[i + 2] = b
    else:
        ia = 1.0 - opacity
        for x in range(max(lo + 1, 0), min(hi, W)):
            i = base + x * 3
            pix[i] = int(r * opacity + pix[i] * ia + 0.5)
            pix[i + 1] = int(g * opacity + pix[i + 1] * ia + 0.5)
            pix[i + 2] = int(b * opacity + pix[i + 2] * ia + 0.5)


def ellipse(cx, cy, rx, ry, rot_deg, color, opacity=1.0):
    """Filled rotated ellipse with anti-aliased edges."""
    r, g, b = color
    rot = math.radians(rot_deg)
    co, si = math.cos(rot), math.sin(rot)
    irx2, iry2 = 1.0 / (rx * rx), 1.0 / (ry * ry)
    a = co * co * irx2 + si * si * iry2
    # bounding radius of the rotated ellipse
    br = math.sqrt(max(rx, ry) ** 2)
    y0 = max(0, int(math.floor(cy - br)))
    y1 = min(H - 1, int(math.ceil(cy + br)))
    for y in range(y0, y1 + 1):
        dy = y - cy
        bb = 2.0 * dy * co * si * (irx2 - iry2)
        cc = dy * dy * (si * si * irx2 + co * co * iry2) - 1.0
        disc = bb * bb - 4.0 * a * cc
        if disc <= 0.0:
            continue
        sq = math.sqrt(disc)
        t1 = (-bb - sq) / (2.0 * a)
        t2 = (-bb + sq) / (2.0 * a)
        _span(y, cx + t1, cx + t2, r, g, b, opacity)


def circle(cx, cy, rad, color, opacity=1.0):
    ellipse(cx, cy, rad, rad, 0.0, color, opacity)


def polygon(points, color, opacity=1.0):
    """Filled polygon (even-odd scanline) with fractional edge AA."""
    r, g, b = color
    ys = [p[1] for p in points]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(points)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                xs.append(x1 + (yc - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            _span(y, xs[k], xs[k + 1], r, g, b, opacity)


def heart(cx, cy, s, color, opacity=1.0):
    """Small heart from two circles and a triangle."""
    circle(cx - 0.45 * s, cy - 0.15 * s, 0.5 * s, color, opacity)
    circle(cx + 0.45 * s, cy - 0.15 * s, 0.5 * s, color, opacity)
    polygon([(cx - 0.9 * s, cy - 0.05 * s), (cx + 0.9 * s, cy - 0.05 * s),
             (cx, cy + 0.95 * s)], color, opacity)


# ------------------------------------------------------------------ palette --
CREAM_TOP = (255, 246, 232)
CREAM_BOT = (255, 227, 194)
FUR = (233, 169, 92)          # golden puppy fur
FUR_DARK = (196, 128, 58)     # shading / ears
EAR = (138, 90, 51)           # floppy ears
EAR_IN = (176, 118, 70)
MUZZLE = (255, 244, 224)      # cream muzzle + chest
DARK = (43, 27, 18)           # eyes / nose / outlines
PINK = (245, 140, 168)        # tongue, blush, bow
PINK_SOFT = (250, 178, 196)
RED = (214, 69, 84)           # bow
WHITE = (255, 255, 255)


def background():
    """Soft vertical cream gradient + faint polka dots."""
    for y in range(H):
        t = y / (H - 1)
        r = int(CREAM_TOP[0] + (CREAM_BOT[0] - CREAM_TOP[0]) * t)
        g = int(CREAM_TOP[1] + (CREAM_BOT[1] - CREAM_TOP[1]) * t)
        b = int(CREAM_TOP[2] + (CREAM_BOT[2] - CREAM_TOP[2]) * t)
        base = y * W * 3
        for x in range(W):
            i = base + x * 3
            pix[i] = r
            pix[i + 1] = g
            pix[i + 2] = b
    # faint polka dots, fixed positions
    dots = [(90, 120, 26), (930, 100, 30), (120, 900, 28), (910, 880, 34),
            (180, 300, 18), (850, 320, 20), (60, 560, 22), (965, 560, 18),
            (300, 80, 16), (700, 90, 18), (80, 760, 16), (940, 700, 16)]
    for (x, y, rad) in dots:
        circle(x, y, rad, (250, 200, 170), 0.35)


def draw_puppy():
    # soft ground shadow + rug
    ellipse(512, 905, 360, 62, 0, (232, 180, 130), 0.55)
    ellipse(512, 905, 300, 48, 0, (120, 70, 40), 0.14)

    # ---- floppy ears (behind the head) ----
    ellipse(292, 430, 92, 195, 24, EAR, 1.0)
    ellipse(732, 430, 92, 195, -24, EAR, 1.0)
    ellipse(305, 445, 58, 150, 24, EAR_IN, 1.0)
    ellipse(719, 445, 58, 150, -24, EAR_IN, 1.0)

    # ---- body / chest (below the head, so the paws connect) ----
    ellipse(512, 812, 218, 128, 0, FUR, 1.0)
    ellipse(512, 820, 138, 88, 0, MUZZLE, 1.0)

    # ---- head ----
    ellipse(512, 500, 252, 238, 0, FUR, 1.0)
    # forehead tuft highlight
    ellipse(512, 330, 120, 62, 0, (240, 188, 120), 1.0)
    ellipse(455, 300, 26, 46, -18, (240, 188, 120), 1.0)
    ellipse(512, 292, 26, 52, 0, (240, 188, 120), 1.0)
    ellipse(569, 300, 26, 46, 18, (240, 188, 120), 1.0)

    # ---- muzzle + cheeks ----
    ellipse(512, 625, 152, 96, 0, MUZZLE, 1.0)
    circle(338, 585, 34, PINK_SOFT, 0.55)   # blush
    circle(686, 585, 34, PINK_SOFT, 0.55)

    # ---- eyes: big, round, sparkly ----
    for ex in (420, 604):
        circle(ex, 468, 44, DARK, 1.0)
        circle(ex - 13, 452, 15, WHITE, 1.0)   # main sparkle
        circle(ex + 12, 484, 7, WHITE, 0.9)    # small sparkle
    # happy eyebrow dots
    ellipse(420, 408, 34, 12, -8, (240, 188, 120), 1.0)
    ellipse(604, 408, 34, 12, 8, (240, 188, 120), 1.0)

    # ---- nose ----
    polygon([(470, 560), (554, 560), (536, 596), (488, 596)], DARK, 1.0)
    ellipse(512, 572, 42, 26, 0, DARK, 1.0)
    ellipse(498, 562, 12, 7, -18, WHITE, 0.85)  # nose shine

    # ---- mouth + tongue ----
    ellipse(478, 612, 20, 9, 30, DARK, 1.0)
    ellipse(546, 612, 20, 9, -30, DARK, 1.0)
    ellipse(512, 668, 46, 52, 0, PINK, 1.0)     # tongue
    ellipse(512, 640, 46, 26, 0, PINK, 1.0)
    ellipse(512, 690, 3, 22, 0, (214, 96, 128), 1.0)  # tongue line

    # ---- front paws (resting on the body, overlapping its base) ----
    ellipse(398, 878, 88, 62, 0, FUR, 1.0)
    ellipse(626, 878, 88, 62, 0, FUR, 1.0)
    ellipse(398, 878, 58, 38, 0, MUZZLE, 1.0)
    ellipse(626, 878, 58, 38, 0, MUZZLE, 1.0)
    for px in (378, 418):
        ellipse(px, 874, 4, 20, 0, FUR_DARK, 0.7)   # toe lines
    for px in (606, 646):
        ellipse(px, 874, 4, 20, 0, FUR_DARK, 0.7)

    # ---- little red bow on the right ear ----
    polygon([(688, 268), (640, 238), (640, 298)], RED, 1.0)
    polygon([(700, 268), (748, 238), (748, 298)], RED, 1.0)
    circle(694, 268, 14, (178, 48, 62), 1.0)

    # ---- floating hearts ----
    heart(150, 470, 26, PINK, 0.85)
    heart(880, 430, 20, PINK, 0.85)
    heart(830, 700, 16, PINK_SOFT, 0.8)


# ---------------------------------------------------------------------- PNG --
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += pix[y * W * 3:(y + 1) * W * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    draw_puppy()
    write_png(OUT)


if __name__ == "__main__":
    main()
