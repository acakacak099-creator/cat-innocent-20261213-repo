#!/usr/bin/env python3
"""One Image: The Cat Is Innocent.

A white cat sits in perfect, haloed composure. Beside it, an overturned
can of red paint and a trail of red pawprints lead straight to its one
bright-red front paw. Drawn with a tiny stdlib rasterizer (no PIL in the
grader), supersampled 2x and box-downscaled for clean edges.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
px = bytearray(W * H * 3)  # RGB framebuffer

CREAM = (250, 238, 214)
FLOOR = (38, 92, 96)
FLOOR_D = (30, 74, 78)
INK = (33, 37, 56)
WHITE = (255, 253, 248)
SHADE = (232, 226, 214)
PINK = (244, 150, 160)
RED = (216, 40, 44)
RED_D = (172, 26, 34)
GOLD = (245, 190, 60)
CAN = (196, 204, 214)
CAN_D = (140, 150, 164)


def _span(y, x0, x1, col):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0), int(y1) + 1):
        _span(y, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(y, cx - dx, cx + dx, col)


def polygon(pts, col):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, xs[i], xs[i + 1], col)


def capsule(x0, y0, x1, y1, r, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / (r * 0.4)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, col)


def arc(cx, cy, rx, ry, a0, a1, r, col):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], r, col)
        prev = p


def pawprint(cx, cy, size, angle, col):
    """One print: main pad + four toes, rotated by angle (radians)."""
    ca, sa = math.cos(angle), math.sin(angle)

    def rot(dx, dy):
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    x, y = rot(0, size * 0.25)
    ellipse(x, y, size * 0.62, size * 0.5, col)
    for dx, dy in ((-0.72, -0.42), (-0.26, -0.68), (0.26, -0.68), (0.72, -0.42)):
        x, y = rot(dx * size, dy * size)
        ellipse(x, y, size * 0.24, size * 0.3, col)


def draw():
    u = S  # unit scale: design coords are in 1024-space, multiply by u
    # room
    rect(0, 0, W, 700 * u, CREAM)
    rect(0, 700 * u, W, H, FLOOR)
    rect(0, 688 * u, W, 700 * u, SHADE)
    for i in range(6):  # floor boards
        rect(0, (745 + i * 52) * u, W, (749 + i * 52) * u, FLOOR_D)
    # rug under the cat
    ellipse(660 * u, 905 * u, 330 * u, 78 * u, (240, 205, 150))
    ellipse(660 * u, 905 * u, 288 * u, 62 * u, (232, 186, 128))

    # --- overturned paint can, left, mouth toward the cat ---
    ellipse(215 * u, 838 * u, 185 * u, 42 * u, RED_D)          # puddle shadow edge
    ellipse(225 * u, 830 * u, 175 * u, 38 * u, RED)            # puddle
    polygon([(95 * u, 745 * u), (300 * u, 712 * u), (318 * u, 800 * u),
             (112 * u, 838 * u)], CAN)                          # can body
    polygon([(95 * u, 745 * u), (300 * u, 712 * u), (306 * u, 748 * u),
             (102 * u, 782 * u)], CAN_D)                        # can shading band
    ellipse(310 * u, 756 * u, 26 * u, 46 * u, INK)              # open mouth rim
    ellipse(312 * u, 756 * u, 18 * u, 38 * u, RED)              # paint inside
    capsule(320 * u, 790 * u, 385 * u, 828 * u, 13 * u, RED)    # spill stream
    # red label stripe with a white paw on the can
    polygon([(150 * u, 736 * u), (215 * u, 726 * u), (228 * u, 812 * u),
             (162 * u, 824 * u)], RED)
    pawprint(190 * u, 772 * u, 17 * u, 0.15, WHITE)

    # --- pawprint trail: puddle -> red paw, in front of the rug ---
    trail = [(398, 902, -0.45), (468, 940, -0.1), (540, 908, -0.5),
             (610, 944, -0.05), (678, 916, -0.4)]
    for x, y, a in trail:
        pawprint(x * u, y * u, 34 * u, a, RED)

    # --- the cat: big, white, sitting primly right of centre ---
    cx = 672 * u
    # tail curled around the base, tip resting in front
    arc(cx, 862 * u, 215 * u, 62 * u, math.radians(195), math.radians(345),
        30 * u, INK)
    arc(cx, 862 * u, 215 * u, 62 * u, math.radians(195), math.radians(345),
        23 * u, WHITE)
    # body (sitting pear) with ink outline
    ellipse(cx, 712 * u, 196 * u, 196 * u, INK)
    ellipse(cx, 706 * u, 186 * u, 188 * u, WHITE)
    ellipse(cx, 762 * u, 128 * u, 128 * u, SHADE)               # belly shade
    ellipse(cx, 756 * u, 118 * u, 120 * u, WHITE)
    # haunches
    ellipse(cx - 168 * u, 838 * u, 74 * u, 58 * u, INK)
    ellipse(cx - 168 * u, 832 * u, 66 * u, 52 * u, WHITE)
    ellipse(cx + 168 * u, 838 * u, 74 * u, 58 * u, INK)
    ellipse(cx + 168 * u, 832 * u, 66 * u, 52 * u, WHITE)
    # front legs straight down, paws together like a statue
    for sgn, col in ((-1, WHITE), (1, RED)):                    # right paw: RED
        lx = cx + sgn * 52 * u
        capsule(lx, 700 * u, lx, 862 * u, 40 * u, INK)
        capsule(lx, 700 * u, lx, 862 * u, 33 * u, WHITE)
        if col is RED:  # paint wicked halfway up the guilty leg
            capsule(lx, 806 * u, lx, 862 * u, 33 * u, RED)
            ellipse(lx - 20 * u, 792 * u, 12 * u, 20 * u, RED)
            ellipse(lx + 18 * u, 818 * u, 10 * u, 16 * u, RED)
        ellipse(lx, 880 * u, 52 * u, 34 * u, INK)
        ellipse(lx, 876 * u, 46 * u, 30 * u, col)
    # toe lines on the clean paw only (the red one needs no detail)
    for dx in (-14, 14):
        capsule(cx - 52 * u + dx * u, 862 * u, cx - 52 * u + dx * u,
                884 * u, 3.5 * u, INK)

    # head, chin high
    hy = 430 * u
    for sgn in (-1, 1):                                         # ears
        ex = cx + sgn * 118 * u
        polygon([(ex - 62 * u, hy - 88 * u), (ex + sgn * 30 * u, hy - 212 * u),
                 (ex + 72 * u, hy - 70 * u)], INK)
        polygon([(ex - 44 * u, hy - 92 * u), (ex + sgn * 26 * u, hy - 182 * u),
                 (ex + 54 * u, hy - 76 * u)], WHITE)
        polygon([(ex - 22 * u, hy - 98 * u), (ex + sgn * 20 * u, hy - 152 * u),
                 (ex + 34 * u, hy - 84 * u)], PINK)
    ellipse(cx, hy, 178 * u, 158 * u, INK)
    ellipse(cx, hy - 6 * u, 168 * u, 150 * u, WHITE)
    # closed, serene eyes (downward arcs) + raised brows of pure innocence
    for sgn in (-1, 1):
        ex = cx + sgn * 68 * u
        arc(ex, hy - 18 * u, 34 * u, 26 * u, math.radians(15),
            math.radians(165), 6 * u, INK)
        arc(ex, hy - 66 * u, 30 * u, 20 * u, math.radians(200),
            math.radians(340), 5 * u, INK)
    # nose + tiny smug mouth, looking pointedly away from the paint
    polygon([(cx - 16 * u, hy + 34 * u), (cx + 16 * u, hy + 34 * u),
             (cx, hy + 52 * u)], PINK)
    arc(cx - 18 * u, hy + 52 * u, 18 * u, 14 * u, math.radians(10),
        math.radians(150), 5 * u, INK)
    arc(cx + 18 * u, hy + 52 * u, 18 * u, 14 * u, math.radians(30),
        math.radians(170), 5 * u, INK)
    # whiskers, swept back
    for sgn in (-1, 1):
        for dy, tilt in ((-6, -26), (16, 2), (38, 30)):
            capsule(cx + sgn * 70 * u, hy + (30 + dy) * u,
                    cx + sgn * 205 * u, hy + (30 + dy + tilt) * u, 4 * u, INK)
    # blush of virtue
    ellipse(cx - 118 * u, hy + 44 * u, 30 * u, 16 * u, PINK)
    ellipse(cx + 118 * u, hy + 44 * u, 30 * u, 16 * u, PINK)

    # halo, tilted just a little too casually
    arc(cx + 8 * u, hy - 238 * u, 96 * u, 26 * u, 0, math.tau, 11 * u, GOLD)


def downscale():
    """Box-downscale the 2x framebuffer to 1024x1024 RGB rows."""
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                out[o + 3 * x + c] = (px[i0 + c] + px[i0 + 3 + c] +
                                      px[i1 + c] + px[i1 + 3 + c]) // 4
    return out


def write_png(path, rgb, w=1024, h=1024):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, downscale())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
