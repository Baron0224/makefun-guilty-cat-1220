import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - half), int(cx + half) + 1):
            set_px(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, rx, ry, wdt, c):
    for y in range(int(cy - ry - wdt), int(cy + ry + wdt) + 1):
        for x in range(int(cx - rx - wdt), int(cx + rx + wdt) + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if 1 - wdt / max(rx, ry) <= d <= 1 + wdt / max(rx, ry):
                set_px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if not 0 <= y < H:
            continue
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                set_px(x, y, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(int(abs(x2 - x1)), int(abs(y2 - y1)), 1)
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = 72
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def wavy_steam(x, y0, y1, c):
    prev = None
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        y = y0 + (y1 - y0) * t
        xx = x + 16 * math.sin(t * 5.2)
        if prev:
            line(prev[0], prev[1], xx, y, 9, c)
        prev = (xx, y)


# ---- palette ----
INK = (58, 34, 20)
WALL_TOP = (242, 228, 198)
WALL_BOT = (233, 211, 176)
WOOD = (176, 118, 70)
WOOD_DARK = (140, 90, 50)
FUR = (238, 144, 52)
FUR_DARK = (205, 108, 32)
FUR_LIGHT = (252, 186, 110)
CREAM = (255, 238, 214)
PINK = (244, 128, 140)
MUG_RED = (206, 48, 44)
MUG_DARK = (158, 32, 30)
COFFEE = (74, 40, 18)
COFFEE_LIGHT = (122, 76, 36)
WHITE = (255, 255, 255)

# ---- wall ----
for y in range(0, 404):
    t = y / 404
    c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
    for x in range(W):
        set_px(x, y, c)
# a plain picture frame on the wall, far right, keeps the room readable
rect(806, 84, 972, 252, (120, 84, 48))
rect(820, 98, 958, 238, (250, 244, 226))
circle(889, 152, 30, (250, 196, 84))
poly([(820, 238), (872, 178), (918, 214), (946, 190), (958, 238)], (120, 160, 96))

# ---- table ----
for y in range(404, H):
    t = (y - 404) / (H - 404)
    c = tuple(int(WOOD[i] + (WOOD_DARK[i] - WOOD[i]) * t * 0.55) for i in range(3))
    for x in range(W):
        set_px(x, y, c)
rect(0, 398, W, 412, (120, 76, 42))
for py in (540, 682, 824, 952):
    rect(0, py, W, py + 5, (146, 94, 52))
seed = 17
for _ in range(46):
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    gy = 430 + seed % 560
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    gx = seed % 860
    line(gx, gy, gx + 90 + seed % 90, gy + 3, 3, (152, 100, 56))

# soft shadow under the cat only, so the spill stays readable
ellipse(420, 946, 380, 56, (126, 80, 44))

# ---- coffee puddle, spread wide into the foreground where it can be seen ----
ellipse(776, 892, 246, 54, COFFEE)
ellipse(668, 868, 140, 36, COFFEE)
ellipse(896, 874, 110, 30, COFFEE)
ellipse(776, 882, 186, 34, COFFEE_LIGHT)
arc(740, 888, 92, 0.2, 2.6, 7, (160, 108, 58))
arc(830, 900, 60, 3.4, 5.6, 6, (160, 108, 58))
# splash crown where the stream lands
poly([(700, 862), (720, 822), (738, 858), (756, 818), (772, 860), (796, 830), (802, 866)], COFFEE)
for dx, dy, dr in [(648, 834, 9), (684, 812, 7), (812, 820, 8), (852, 842, 6), (618, 858, 6), (902, 856, 7)]:
    circle(dx, dy, dr, COFFEE)

# ---- the knocked-over mug (right, lying on its side, mouth toward the cat) ----
# handle first, behind the body
arc(940, 716, 54, -1.9, 1.9, 26, MUG_DARK)
arc(940, 716, 54, -1.9, 1.9, 15, MUG_RED)
# body
poly([(748, 648), (928, 630), (940, 780), (758, 812)], MUG_RED)
poly([(748, 648), (928, 630), (932, 678), (752, 700)], (232, 92, 78))
poly([(758, 778), (940, 748), (940, 780), (758, 812)], MUG_DARK)
line(748, 648, 928, 630, 7, INK)
line(928, 630, 940, 780, 7, INK)
line(940, 780, 758, 812, 7, INK)
# white stripes so the mug reads as a mug at a glance
line(800, 644, 808, 800, 16, WHITE)
line(882, 638, 890, 786, 16, WHITE)
# mouth: rim ring + dark coffee inside, fully visible
ellipse(750, 730, 36, 84, INK)
ellipse(750, 730, 29, 76, (244, 232, 218))
ellipse(752, 730, 20, 62, COFFEE)
ellipse(756, 712, 9, 32, COFFEE_LIGHT)
# coffee stream pouring from the mouth down into the puddle
poly([(736, 768), (768, 782), (772, 862), (722, 862)], COFFEE)
poly([(744, 776), (758, 784), (758, 852), (736, 852)], COFFEE_LIGHT)
# rocking motion marks above the mug: it has only just gone over
arc(790, 612, 44, 3.6, 5.4, 7, (90, 60, 36))
arc(790, 612, 70, 3.7, 5.3, 6, (90, 60, 36))
# steam: the coffee is still hot, the spill is seconds old
wavy_steam(726, 700, 566, (252, 250, 244))
wavy_steam(788, 690, 546, (252, 250, 244))
wavy_steam(848, 700, 580, (240, 236, 226))

# ---- cat tail curling round the left side ----
arc(300, 856, 168, 0.4, 3.6, 52, FUR_DARK)
arc(300, 856, 168, 0.4, 3.6, 40, FUR)
for ang in (1.0, 1.7, 2.4, 3.1):
    tx = 300 + 168 * math.cos(ang)
    ty = 856 + 168 * math.sin(ang)
    line(tx - 16, ty - 10, tx + 16, ty + 10, 12, FUR_DARK)
circle(300 + 168 * math.cos(0.4), 856 + 168 * math.sin(0.4), 27, FUR_LIGHT)

# ---- cat body, sitting upright ----
ellipse(404, 768, 238, 208, INK)
ellipse(404, 762, 230, 200, FUR)
ellipse(404, 792, 132, 148, CREAM)
# haunches
ellipse(232, 872, 108, 76, INK)
ellipse(232, 868, 100, 69, FUR)
ellipse(576, 872, 108, 76, INK)
ellipse(576, 868, 100, 69, FUR)
for sx, sy in [(232, 846), (576, 846)]:
    line(sx - 34, sy, sx + 34, sy + 6, 10, FUR_DARK)
# body stripes
for sx, sy, ln in [(252, 700, 44), (248, 752, 48), (560, 700, 44), (564, 752, 48)]:
    line(sx - ln // 2, sy, sx + ln // 2, sy + 8, 11, FUR_DARK)
# left front leg planted on the table
line(332, 790, 322, 922, 72, INK)
line(332, 790, 322, 922, 60, FUR)
ellipse(322, 940, 58, 32, INK)
ellipse(322, 936, 51, 26, FUR_LIGHT)
line(306, 922, 304, 946, 5, FUR_DARK)
line(330, 922, 330, 948, 5, FUR_DARK)
# right front leg stretched out to the mug: the paw is still on it
line(486, 796, 726, 676, 72, INK)
line(486, 796, 726, 676, 60, FUR)
line(580, 730, 614, 704, 11, FUR_DARK)
# coffee splatter on the guilty arm
circle(668, 700, 7, COFFEE)
circle(642, 716, 5, COFFEE)
circle(692, 688, 5, COFFEE)

# coffee paw prints: a trail of evidence across the foreground, puddle to cat
for pxp, pyp, sc, al in [(872, 932, 1.25, 0.95), (782, 958, 1.18, 0.85), (694, 978, 1.1, 0.7)]:
    for yy in range(int(pyp - 16 * sc), int(pyp + 16 * sc) + 1):
        for xx in range(int(pxp - 20 * sc), int(pxp + 20 * sc) + 1):
            if ((xx - pxp) / (20 * sc)) ** 2 + ((yy - pyp) / (15 * sc)) ** 2 <= 1:
                blend_px(xx, yy, COFFEE, al)
    for txo, tyo in [(-22, -16), (-8, -22), (8, -22), (22, -16)]:
        circle(pxp + txo * sc, pyp + tyo * sc, 6 * sc, COFFEE)

# ---- head: turned away from the mug, eyes sneaking back ----
# flattened airplane ears
poly([(248, 362), (118, 318), (196, 446), (262, 420)], INK)
poly([(248, 364), (134, 328), (200, 436), (254, 416)], FUR)
poly([(230, 372), (162, 344), (204, 414)], PINK)
poly([(552, 352), (684, 322), (602, 442), (540, 414)], INK)
poly([(550, 356), (668, 332), (596, 432), (544, 410)], FUR)
poly([(560, 364), (638, 344), (592, 412)], PINK)
# head
ellipse(402, 436, 216, 192, INK)
ellipse(402, 430, 208, 184, FUR)
# forehead stripes
for sx in (356, 402, 448):
    line(sx, 262, sx - 4, 316, 13, FUR_DARK)
line(238, 452, 292, 460, 11, FUR_DARK)
line(240, 492, 292, 496, 11, FUR_DARK)
# cheeks
ellipse(268, 520, 52, 34, FUR_LIGHT)
ellipse(536, 520, 52, 34, FUR_LIGHT)
# muzzle shifted left: the face is turned away from the mug
ellipse(368, 528, 116, 74, CREAM)
ellipse(368, 512, 60, 34, WHITE)
# nose and a small, flat, nervous mouth
poly([(352, 496), (386, 496), (369, 516)], PINK)
line(369, 516, 369, 530, 5, INK)
arc(352, 532, 18, 0.15 * math.pi, 0.8 * math.pi, 5, INK)
arc(388, 532, 18, 0.2 * math.pi, 0.85 * math.pi, 5, INK)
circle(402, 556, 7, INK)  # tiny guilty "o" beside the mouth
# drooping whiskers
for wy, tilt in [(516, 14), (538, 22), (560, 30)]:
    line(292, wy, 196, wy + tilt, 5, (120, 84, 52))
    line(448, wy, 548, wy + tilt - 6, 5, (120, 84, 52))
# eyes: half-lidded, pupils slid hard toward the mug
for ex in (302, 456):
    ellipse(ex, 434, 50, 60, INK)
    ellipse(ex, 434, 43, 53, WHITE)
    circle(ex + 20, 448, 27, (64, 140, 76))
    circle(ex + 22, 450, 16, (24, 20, 16))
    circle(ex + 28, 440, 6, WHITE)
    # heavy upper lid
    poly([(ex - 46, 434), (ex + 46, 434), (ex + 40, 398), (ex - 40, 398)], FUR)
    line(ex - 46, 434, ex + 46, 434, 7, INK)
# worried brows, inner ends lifted
line(258, 366, 340, 348, 11, INK)
line(500, 348, 416, 366, 11, INK)
# one sweat drop flying off: caught in the act
poly([(652, 272), (670, 314), (634, 314)], (110, 180, 240))
circle(652, 316, 17, (110, 180, 240))
circle(646, 310, 5, WHITE)
line(614, 266, 598, 250, 6, (90, 60, 36))
line(686, 260, 702, 244, 6, (90, 60, 36))

# ---- the guilty paw, still resting on the mug's top rim ----
ellipse(752, 656, 56, 38, INK)
ellipse(752, 652, 49, 32, FUR_LIGHT)
line(728, 634, 726, 660, 6, FUR_DARK)
line(752, 630, 752, 658, 6, FUR_DARK)
line(776, 634, 778, 660, 6, FUR_DARK)
# coffee on the paw, and one drip about to fall down the mug's side
ellipse(736, 668, 16, 9, COFFEE)
poly([(764, 684), (776, 712), (752, 712)], COFFEE)
circle(764, 714, 9, COFFEE)

# ---- speech bubble: the denial ----
# tail first, pointing at the mouth
poly([(330, 214), (398, 214), (372, 300)], INK)
poly([(338, 208), (390, 208), (372, 288)], WHITE)
# rounded box
rect(70, 56, 596, 216, INK)
rect(78, 64, 588, 208, WHITE)
circle(78, 64, 8, INK)
circle(588, 64, 8, INK)
circle(78, 208, 8, INK)
circle(588, 208, 8, INK)

FONT = {
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "D": ["01100", "01010", "01001", "01001", "01001", "01010", "01100"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000"] * 7,
}


def draw_text(text, cx, y, scale, c):
    char_w = 5 * scale
    gap = scale + 1
    total = len(text) * char_w + (len(text) - 1) * gap
    x = int(cx - total / 2)
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += char_w + gap


draw_text("I DON'T EVEN", 333, 84, 6, (40, 26, 18))
draw_text("DRINK COFFEE.", 333, 140, 6, (40, 26, 18))

# ---- write PNG ----
raw = b""
stride = W * 3
for y in range(H):
    raw += b"\x00" + bytes(px[y * stride:(y + 1) * stride])


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")

os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
os.chmod("/output/entry.png", 0o644)
