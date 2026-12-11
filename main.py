#!/usr/bin/env python3
"""One image: the fridge at 3 a.m.

The leftovers are holding their secret meeting around a plate-table when the
fridge light catches them: every food character freezes and stares at the
viewer. The cheese chairman still points at the escape-route chart, the milk
carton stands guard with a flashlight, and the cake (one slice missing)
wears a halo and looks the other way.

Rendered with a tiny deterministic rasterizer (no assets, no randomness) and
written as a PNG with only the standard library.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        elif alpha > 0:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            cx = min(max(x, x0 + r), x1 - r)
            cy = min(max(y, y0 + r), y1 - r)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    r = max(1, width // 2)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        circle(x, y, r, color, alpha)


def eyes(cx, cy, gap, r, look_x=0, look_y=0, scared=True):
    for dx in (-gap, gap):
        circle(cx + dx, cy, r, (255, 255, 255))
        circle(cx + dx + look_x, cy + look_y, max(3, r // 2), (25, 25, 35))
        circle(cx + dx + look_x + 2, cy + look_y - 2, max(1, r // 6), (255, 255, 255))
    if scared:  # raised brows
        line(cx - gap - r, cy - r - 8, cx - gap + r // 2, cy - r - 14, 5, (40, 35, 40))
        line(cx + gap + r, cy - r - 8, cx + gap - r // 2, cy - r - 14, 5, (40, 35, 40))


def mouth_o(cx, cy, r):
    ellipse(cx, cy, r, int(r * 1.25), (70, 35, 40))


# ---------- fridge interior ----------
for y in range(H):  # cold dark gradient, lighter near the bulb at top
    t = y / H
    rect(0, y, W, y + 1, (int(28 + 30 * (1 - t)), int(48 + 44 * (1 - t)), int(78 + 60 * (1 - t))))
# door frame glow edges
rect(0, 0, 26, H, (210, 225, 235))
rect(W - 26, 0, W, H, (210, 225, 235))
rect(0, 0, W, 22, (225, 238, 245))
# bulb + glow
for r, a in ((330, 0.10), (240, 0.14), (160, 0.20), (95, 0.30)):
    circle(512, 92, r, (255, 236, 170), a)
rrect(462, 34, 562, 66, 12, (120, 130, 145))
circle(512, 96, 42, (255, 244, 190))
circle(512, 96, 27, (255, 252, 225))
# light cone onto the meeting
poly([(470, 120), (554, 120), (860, 760), (164, 760)], (255, 240, 180), 0.13)

# wall clock showing 3:00
circle(150, 150, 62, (235, 240, 245))
circle(150, 150, 52, (250, 252, 255))
for k in range(12):
    a = k * math.pi / 6
    circle(int(150 + 42 * math.sin(a)), int(150 - 42 * math.cos(a)), 4, (60, 70, 90))
line(150, 150, 150, 112, 8, (40, 45, 60))   # minute hand up
line(150, 150, 184, 150, 10, (40, 45, 60))  # hour hand at 3
circle(150, 150, 7, (200, 60, 60))

# back shelf silhouettes (jars and bottles, dim)
for x, w, h, c in ((250, 64, 170, (70, 105, 95)), (330, 52, 135, (95, 80, 110)),
                   (660, 56, 150, (110, 85, 70)), (862, 80, 205, (75, 100, 120))):
    rrect(x, 330 - h, x + w, 330, 14, c)
    rect(x + 8, 330 - h - 18, x + w - 8, 330 - h + 4, (160, 165, 170))
rect(46, 330, 978, 348, (150, 175, 195))
rect(46, 348, 978, 358, (90, 115, 140))

# ---------- the meeting table (a big plate on the main shelf) ----------
rect(46, 806, 978, 828, (150, 175, 195))
rect(46, 828, 978, 840, (90, 115, 140))
ellipse(512, 800, 330, 62, (60, 75, 100), 0.55)          # shadow
ellipse(512, 786, 322, 58, (232, 238, 244))               # plate rim
ellipse(512, 780, 272, 46, (205, 218, 230))               # plate well
# tiny papers / map on the table
poly([(430, 762), (540, 748), (566, 786), (452, 800)], (250, 246, 225))
line(452, 786, 512, 766, 5, (210, 70, 70))
line(512, 766, 548, 780, 5, (210, 70, 70))
circle(548, 780, 7, (210, 70, 70))
circle(452, 786, 6, (70, 110, 200))

# ---------- cheese chairman (center, pointing at the map) ----------
poly([(512, 392), (392, 700), (632, 700)], (250, 196, 64))          # wedge
poly([(512, 392), (632, 700), (560, 700), (512, 470)], (238, 172, 44))  # side shade
for cx, cy, r in ((470, 560, 30), (548, 620, 24), (492, 662, 19), (520, 500, 16)):
    circle(cx, cy, r, (232, 164, 40))
    circle(cx - r // 3, cy - r // 3, r // 2, (222, 150, 32))
eyes(512, 512, 40, 21)
mouth_o(512, 566, 13)
line(596, 620, 668, 700, 17, (250, 196, 64))   # pointing arm
circle(672, 704, 15, (250, 205, 90))
line(428, 620, 372, 688, 17, (250, 196, 64))   # other arm, caught mid-gesture
circle(368, 692, 15, (250, 205, 90))
# chairman's tiny tie
poly([(512, 596), (502, 616), (512, 650), (522, 616)], (190, 45, 60))

# ---------- leftover container, left of table (lid ajar like a hat) ----------
rrect(150, 600, 338, 788, 26, (120, 190, 215))
rrect(150, 600, 338, 660, 26, (150, 212, 232))
ellipse(244, 618, 74, 30, (232, 150, 90))      # pasta inside
for cx, cy in ((205, 612), (244, 604), (282, 614), (226, 626), (264, 626)):
    circle(cx, cy, 15, (245, 180, 105))
poly([(150, 606), (338, 560), (352, 596), (166, 640)], (90, 160, 195))  # lid tilted
eyes(244, 692, 34, 18)
mouth_o(244, 738, 11)
line(330, 716, 402, 756, 14, (120, 190, 215))  # arm on table
circle(406, 758, 13, (150, 212, 232))

# ---------- milk carton guard, right, with flashlight ----------
poly([(706, 560), (758, 496), (810, 560)], (240, 244, 248))   # gable top
rrect(706, 556, 810, 788, 10, (245, 248, 250))
rect(706, 640, 810, 716, (70, 130, 210))                        # label band
circle(758, 678, 26, (255, 255, 255))
poly([(758, 656), (776, 690), (740, 690)], (70, 130, 210))      # droplet-ish mark
eyes(758, 596, 27, 15)
mouth_o(758, 630, 9)
# guard cap
poly([(716, 540), (800, 540), (786, 512), (730, 512)], (45, 70, 130))
rect(700, 536, 816, 550, 7 and (45, 70, 130) or (45, 70, 130))
# flashlight in hand, beam toward viewer-left
line(712, 700, 648, 736, 15, (245, 248, 250))
rrect(606, 722, 656, 756, 8, (60, 65, 80))
circle(612, 739, 13, (255, 246, 190))
poly([(606, 724), (606, 754), (400, 880), (400, 620)], (255, 240, 170), 0.22)

# ---------- cake with a missing slice, far right, halo, looking away ----------
ellipse(902, 796, 86, 20, (225, 232, 240))                       # its plate
rrect(826, 656, 978, 788, 16, (250, 240, 235))                   # sponge
rect(826, 656, 978, 700, (250, 170, 195))                        # icing
for x in range(838, 972, 26):                                    # icing drips
    ellipse(x, 702, 11, 17, (250, 170, 195))
poly([(902, 656), (978, 700), (978, 788), (902, 788)], (238, 222, 205))  # cut face
poly([(902, 656), (978, 700), (902, 700)], (250, 190, 205))
for cx, cy in ((858, 640), (902, 628), (946, 640)):              # cherries
    circle(cx, cy, 17, (215, 45, 70))
    circle(cx - 5, cy - 5, 5, (255, 150, 165))
# the missing slice: a dark notch bitten out of the top corner, crumbs below
poly([(918, 650), (982, 650), (982, 726)], (38, 62, 96))
poly([(918, 650), (982, 726), (946, 726)], (244, 226, 205))
for cx, cy in ((936, 792), (958, 798), (920, 800)):
    circle(cx, cy, 5, (240, 205, 160))
eyes(884, 736, 26, 14, look_x=8, look_y=-4, scared=False)        # innocent sideways look
line(866, 768, 902, 762, 5, (120, 80, 80))                       # flat guilty mouth
for r in range(34, 46):                                          # halo
    for a in range(0, 360, 3):
        t = math.radians(a)
        blend(int(902 + r * 1.5 * math.cos(t)), int(596 + r * 0.42 * math.sin(t)), (255, 225, 110))

# ---------- pickle jar poker player, far left ----------
rrect(56, 612, 168, 788, 20, (170, 215, 205))
rrect(60, 584, 164, 622, 8, (200, 70, 70))                       # lid, screwed on crooked
for cx, cy, tilt in ((92, 700, -8), (128, 688, 6), (110, 742, 0)):  # pickles
    ellipse(cx, cy, 17, 52, (95, 160, 80))
    for dy in (-30, -8, 14, 34):
        circle(cx + (dy // 6), cy + dy, 4, (125, 190, 105))
eyes(112, 652, 22, 13)
mouth_o(112, 684, 8)
# playing cards fanned in front of the jar
for i, dx in enumerate((-26, 0, 26)):
    poly([(112 + dx - 17, 800), (112 + dx + 17, 800), (112 + dx + 22, 752), (112 + dx - 12, 752)],
         (252, 252, 252))
    circle(112 + dx + 4, 776, 6, (215, 45, 70) if i != 1 else (45, 45, 60))

# ---------- egg twins peeking from the door shelf, bottom ----------
rrect(120, 884, 904, 976, 18, (105, 135, 165))
rect(120, 884, 904, 904, (140, 170, 200))
for cx in (300, 420, 604, 724):
    ellipse(cx, 902, 44, 54, (250, 246, 238))
    eyes(cx, 892, 17, 10)
    mouth_o(cx, 922, 7)
# one egg asleep, nightcap, Zzz by shape only
ellipse(512, 906, 44, 52, (250, 246, 238))
poly([(478, 872), (546, 872), (560, 812), (512, 838)], (90, 110, 200))
circle(562, 810, 13, (255, 255, 255))
line(486, 900, 506, 900, 5, (60, 55, 60))
line(518, 900, 538, 900, 5, (60, 55, 60))
ellipse(512, 926, 9, 7, (70, 35, 40))

# cold mist at the bottom
for cx, cy, rx in ((220, 856, 190), (540, 868, 240), (840, 856, 180)):
    ellipse(cx, cy, rx, 26, (220, 238, 250), 0.16)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = "/output/entry.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    write_png(out)


if __name__ == "__main__":
    main()
