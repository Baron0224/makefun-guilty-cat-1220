#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat v2 — the freeze-frame.

Mechanism change from v1 (2733/3132): v1's cat looked sad with its paw
still resting on the mug. v2 freezes the half-second after the push:
paw hanging in the air where the mug was, huge round eyes locked on
the viewer, free paw up in a "stop" gesture, coffee still mid-pour.
The joke is timing + eye contact, not a denial caption.
"""
import math, os, struct, zlib

W = H = 1024
fb = bytearray(W * H * 3)

def px(x, y, c):
    x = int(x); y = int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        fb[i], fb[i+1], fb[i+2] = c

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W-1, int(x1))
    y0, y1 = max(0, int(y0)), min(H-1, int(y1))
    for y in range(y0, y1+1):
        base = (y * W + x0) * 3
        for x in range(x0, x1+1):
            i = base + (x - x0) * 3
            fb[i], fb[i+1], fb[i+2] = c

def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    for y in range(cy-ry, cy+ry+1):
        if y < 0 or y >= H: continue
        t = (y - cy) / ry if ry else 0
        if abs(t) > 1: continue
        dx = int(rx * math.sqrt(1 - t*t))
        x0, x1 = max(0, cx-dx), min(W-1, cx+dx)
        base = (y * W + x0) * 3
        for x in range(x0, x1+1):
            i = base + (x - x0) * 3
            fb[i], fb[i+1], fb[i+2] = c

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(points, c):
    ys = [p[1] for p in points]
    y0, y1 = max(0, int(min(ys))), min(H-1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1+1):
        xs = []
        for i in range(n):
            x1, yy1 = points[i]; x2, yy2 = points[(i+1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            rect(int(xs[k]), y, int(xs[k+1]), y, c)

def line(x0, y0, x1, y1, c, w=3):
    steps = max(2, int(math.hypot(x1-x0, y1-y0)) + 1)
    r = max(1, w // 2)
    for s in range(steps+1):
        t = s / steps
        circle(x0 + (x1-x0)*t, y0 + (y1-y0)*t, r, c)

def polyline(pts, c, w=3):
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], c, w)

def arc(cx, cy, r, a0, a1, c, w=4):
    steps = max(8, int(abs(a1-a0) * r / 4))
    prev = None
    for s in range(steps+1):
        a = a0 + (a1-a0) * s / steps
        p = (cx + r*math.cos(a), cy + r*math.sin(a))
        if prev: line(prev[0], prev[1], p[0], p[1], c, w)
        prev = p

def rounded_rect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c)
    rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in ((x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)):
        circle(cx, cy, r, c)

# ---- palette ----
CREAM=(250,232,200); CREAM_D=(238,214,170)
WOOD=(176,118,66); WOOD_D=(140,90,48); WOOD_L=(196,138,80)
ORANGE=(240,144,40); ORANGE_D=(196,102,22); CREAM_FUR=(255,230,190)
DARK=(48,32,20); WHITE=(255,255,255); PINK=(240,120,130); PINK_D=(214,92,106)
RED=(206,38,44); RED_D=(150,24,30); RED_L=(232,84,88)
COFFEE=(62,34,16); COFFEE_L=(96,56,28)
BLUE=(70,170,240)

# ---- background: cream wall / wooden table ----
rect(0, 0, W-1, 408, CREAM)
for x in range(0, W, 128):
    rect(x, 0, x+2, 408, CREAM_D)
rect(0, 204, W-1, 206, CREAM_D)
rect(0, 408, W-1, 420, (210,180,130))
rect(0, 420, W-1, H-1, WOOD)
for i, y in enumerate(range(500, H, 88)):
    rect(0, y, W-1, y+4, WOOD_D)
    rect(0, y+4, W-1, y+7, WOOD_L)
    seam = (i * 317) % W
    rect(seam, y-84, seam+4, y, WOOD_D)
for kx, ky in ((140,640),(900,940),(80,960)):
    ellipse(kx, ky, 16, 7, WOOD_D); ellipse(kx, ky, 7, 3, WOOD)

# soft shadows
ellipse(360, 912, 260, 44, (146,94,50))
ellipse(800, 724, 200, 30, (146,94,50))

# ---- coffee puddle (foreground, still spreading) ----
ellipse(745, 848, 285, 78, COFFEE)
ellipse(560, 878, 95, 26, COFFEE)
ellipse(915, 872, 85, 24, COFFEE)
ellipse(715, 832, 155, 30, COFFEE_L)
ellipse(660, 826, 62, 12, (130,82,44))
for sx, sy, sr in ((470,812,7),(985,800,9),(520,930,6),(955,940,7),(435,770,5)):
    circle(sx, sy, sr, COFFEE)

def pawprint(cx, cy, s, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy): return (cx + dx*ca - dy*sa, cy + dx*sa + dy*ca)
    p = rot(0, 6*s); ellipse(p[0], p[1], 13*s, 10*s, COFFEE)
    for dx, dy in ((-15,-6),(0,-11),(15,-6)):
        p = rot(dx*s, dy*s); ellipse(p[0], p[1], 5.5*s, 7*s, COFFEE)

# ---- steam: two short pale curls rising off the fresh puddle ----
# (v3 polish: v2's long white curls hid behind the mug and read as string;
#  short, thin, blue-grey wisps beside the pour read as steam at a glance)
for sx, phase, top in ((690,0.0,668),(726,1.9,646)):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((sx + 13*math.sin(phase + t*6.0), 802 - t*(802-top)))
    lx, ly = pts[-1]
    pts += [(lx+9, ly-8), (lx+6, ly-18), (lx-3, ly-23)]
    polyline(pts, (196,204,212), 8)
    polyline(pts, (228,233,238), 4)

# ---- knocked-over mug (right, mouth facing cat/left, still rocking) ----
arc(820, 708, 52, math.radians(0), math.radians(180), RED_D, 20)
arc(820, 708, 52, math.radians(4), math.radians(176), RED, 12)
rect(704, 568, 906, 712, RED)
ellipse(906, 640, 36, 72, RED_D)
ellipse(906, 640, 25, 58, RED)
rect(704, 568, 906, 596, RED_L)
rect(772, 568, 792, 712, WHITE)
rect(840, 568, 860, 712, WHITE)
rect(704, 686, 906, 712, RED_D)
ellipse(704, 640, 42, 74, RED_D)
ellipse(704, 640, 40, 72, WHITE)
ellipse(704, 640, 30, 60, COFFEE)
ellipse(700, 656, 20, 38, COFFEE_L)
ellipse(696, 630, 10, 18, (140,92,52))

# coffee still pouring: arc stream + frozen droplets + splash crown
poly([(672,684),(714,690),(742,812),(694,812)], COFFEE)
poly([(686,688),(704,692),(718,806),(702,806)], COFFEE_L)
for dx, dy, r in ((-26,-64,7),(18,-88,8),(52,-52,6),(-52,-30,6),(70,-96,5)):
    circle(716+dx, 812+dy, r, COFFEE_L)
cx0, cy0 = 718, 814
spikes = []
for i in range(9):
    a = math.pi + i * math.pi / 8
    r1 = 66 if i % 2 == 0 else 28
    spikes.append((cx0 + r1*math.cos(a), cy0 + r1*math.sin(a)*0.75))
spikes += [(cx0+62, cy0+8), (cx0-62, cy0+8)]
poly(spikes, COFFEE_L)

# rocking motion arcs
arc(720, 624, 102, math.radians(198), math.radians(252), (90,60,34), 6)
arc(720, 624, 128, math.radians(205), math.radians(245), (90,60,34), 6)

# ---- the cat (center-left, leaning back, frozen mid-act) ----
# tail puffed and stiff, sticking out behind
arc(200, 845, 96, math.radians(20), math.radians(215), ORANGE_D, 40)
arc(200, 845, 96, math.radians(26), math.radians(208), ORANGE, 28)
for a in (1.8, 2.35, 2.9):
    line(200+96*math.cos(a), 845+96*math.sin(a)-13, 200+96*math.cos(a), 845+96*math.sin(a)+13, ORANGE_D, 7)
# body leaning away from the mug
ellipse(352, 728, 188, 192, ORANGE_D)
ellipse(352, 724, 181, 186, ORANGE)
ellipse(358, 778, 102, 120, CREAM_FUR)
for yy in (648, 698, 748):
    line(202, yy, 254, yy+14, ORANGE_D, 9)
    line(502, yy, 452, yy+14, ORANGE_D, 9)
# sitting feet
ellipse(228, 894, 78, 36, ORANGE_D); ellipse(228, 890, 72, 32, ORANGE)
ellipse(484, 894, 78, 36, ORANGE_D); ellipse(484, 890, 72, 32, ORANGE)
for fx in (203, 228, 253, 459, 484, 509):
    line(fx, 878, fx, 898, ORANGE_D, 4)

# ---- head (bigger: the face is the joke) ----
HX, HY, HR = 352, 428, 172
# ears flattened hard back, low and wide
poly([(HX-128,HY-112),(HX-248,HY-42),(HX-252,HY+14),(HX-138,HY-12)], ORANGE_D)
poly([(HX-134,HY-102),(HX-224,HY-44),(HX-228,HY+2),(HX-144,HY-20)], ORANGE)
poly([(HX-150,HY-84),(HX-202,HY-44),(HX-154,HY-32)], PINK)
poly([(HX+128,HY-112),(HX+248,HY-42),(HX+252,HY+14),(HX+138,HY-12)], ORANGE_D)
poly([(HX+134,HY-102),(HX+224,HY-44),(HX+228,HY+2),(HX+144,HY-20)], ORANGE)
poly([(HX+150,HY-84),(HX+202,HY-44),(HX+154,HY-32)], PINK)
circle(HX, HY, HR+6, ORANGE_D)
circle(HX, HY, HR, ORANGE)
for dx in (-50, 0, 50):
    line(HX+dx, HY-HR+18, HX+dx, HY-HR+66, ORANGE_D, 10)
line(HX-152, HY+34, HX-114, HY+44, ORANGE_D, 8)
line(HX-150, HY+68, HX-115, HY+72, ORANGE_D, 8)
line(HX+152, HY+34, HX+114, HY+44, ORANGE_D, 8)
line(HX+150, HY+68, HX+115, HY+72, ORANGE_D, 8)

# brows shot up high, small arcs of alarm
arc(HX-74, HY-72, 44, math.radians(200), math.radians(335), DARK, 9)
arc(HX+74, HY-72, 44, math.radians(205), math.radians(340), DARK, 9)

# HUGE round eyes, tiny pupils locked on the viewer
for ex in (HX-74, HX+74):
    circle(ex, HY-24, 47, DARK)
    circle(ex, HY-24, 43, WHITE)
    circle(ex-4, HY-18, 13, DARK)          # small pupil, staring out
    circle(ex-8, HY-24, 4, WHITE)          # glint
    circle(ex+5, HY-11, 2, WHITE)

# muzzle: tiny frozen 'o' gasp
MX, MY = HX, HY+72
ellipse(MX, MY+10, 66, 44, CREAM_FUR)
poly([(MX-15,MY-6),(MX+15,MY-6),(MX,MY+10)], PINK)
line(MX, MY+10, MX, MY+18, DARK, 4)
ellipse(MX, MY+34, 11, 14, DARK)           # the little o
ellipse(MX, MY+40, 6, 5, PINK_D)           # tongue hint
# whiskers stiff straight out, startled
for sgn in (-1, 1):
    for i, dy in enumerate((-10, 4, 18)):
        line(MX + sgn*44, MY+8+i*9, MX + sgn*158, MY+2+i*14, (90,70,50), 4)

# sweat drops flying off both sides of the head
for SX, SY, sgn in ((HX+222, HY-128, 1), (HX-222, HY-104, -1)):
    poly([(SX,SY-46),(SX-20,SY+8),(SX+20,SY+8)], BLUE)
    circle(SX, SY+14, 21, BLUE)
    circle(SX-7, SY+8, 6, WHITE)
    line(SX+sgn*36, SY-32, SX+sgn*54, SY-52, BLUE, 5)

# ---- left paw UP toward the viewer: "stop" (pad + toe beans facing out) ----
line(258, 742, 196, 640, ORANGE_D, 50)
line(258, 740, 198, 642, ORANGE, 38)
ellipse(188, 618, 46, 54, ORANGE_D)
ellipse(188, 616, 42, 50, ORANGE)
ellipse(188, 632, 22, 17, PINK)            # main pad
for tx, ty in ((160,592),(178,582),(198,582),(216,592)):
    ellipse(tx, ty, 9, 12, PINK)           # toe beans

# ---- right paw frozen in the air just past where the mug stood ----
line(448, 672, 626, 540, ORANGE_D, 52)
line(448, 669, 626, 538, ORANGE, 40)
# paw hanging open, toes spread, clear air between paw and mug rim
ellipse(644, 528, 40, 24, ORANGE_D)
ellipse(644, 524, 36, 21, ORANGE)
for fx, fy in ((618,512),(636,506),(654,506),(670,514)):
    line(fx, fy, fx-4, fy-16, ORANGE_D, 6)  # toes up, mid-recoil
    circle(fx-4, fy-18, 5, ORANGE)
# coffee droplets falling from the paw, frozen mid-air: a short drip
# trail from paw to puddle, so the eye reads "just now" at a glance
circle(640, 566, 6, COFFEE)
circle(636, 592, 5, COFFEE)
circle(641, 620, 4, COFFEE_L)
circle(635, 650, 3, COFFEE_L)
# motion ticks: the paw just recoiled
line(592, 492, 572, 472, (90,60,34), 6)
line(620, 482, 608, 458, (90,60,34), 6)

# paw-print trail across the foreground: puddle -> cat
pawprint(624, 958, 1.15, -0.35)
pawprint(512, 984, 1.1, 0.25)
pawprint(404, 956, 1.05, -0.2)
pawprint(300, 984, 1.0, 0.2)

# ---- speech bubble ----
BX0, BY0, BX1, BY1 = 96, 36, 608, 188
poly([(400,182),(460,182),(372,262)], DARK)
poly([(408,176),(448,176),(378,246)], WHITE)
rounded_rect(BX0, BY0, BX1, BY1, 34, DARK)
rounded_rect(BX0+6, BY0+6, BX1-6, BY1-6, 28, WHITE)

FONT = {
 'I':[".###.","..#..","..#..","..#..","..#..","..#..",".###."],
 'D':["####.","#...#","#...#","#...#","#...#","#...#","####."],
 'O':[".###.","#...#","#...#","#...#","#...#","#...#",".###."],
 'N':["#...#","##..#","#.#.#","#..##","#...#","#...#","#...#"],
 "'":["..#..","..#..",".#...",".....",".....",".....","....."],
 'T':["#####","..#..","..#..","..#..","..#..","..#..","..#.."],
 'E':["#####","#....","#....","####.","#....","#....","#####"],
 'V':["#...#","#...#","#...#","#...#","#...#",".#.#.","..#.."],
 'R':["####.","#...#","#...#","####.","#.#..","#..#.","#...#"],
 'K':["#...#","#..#.","#.#..","##...","#.#..","#..#.","#...#"],
 'C':[".###.","#...#","#....","#....","#....","#...#",".###."],
 'F':["#####","#....","#....","####.","#....","#....","#...."],
 'Y':["#...#","#...#",".#.#.","..#..","..#..","..#..","..#.."],
 'U':["#...#","#...#","#...#","#...#","#...#","#...#",".###."],
 'S':[".####","#....","#....",".###.","....#","....#","####."],
 'A':[".###.","#...#","#...#","#####","#...#","#...#","#...#"],
 'W':["#...#","#...#","#...#","#.#.#","#.#.#","##.##","#...#"],
 'H':["#...#","#...#","#...#","#####","#...#","#...#","#...#"],
 'G':[".###.","#...#","#....","#.###","#...#","#...#",".###."],
 '.':[".....",".....",".....",".....",".....",".....","..#.."],
 ' ':[".....",".....",".....",".....",".....",".....","....."],
}
def text(s, cx, y, scale=5, c=DARK):
    wch = 5*scale + scale
    total = wch*len(s) - scale
    x = int(cx - total/2)
    for ch in s:
        g = FONT[ch]
        for r, row in enumerate(g):
            for cc, bit in enumerate(row):
                if bit == '#':
                    rect(x+cc*scale, y+r*scale, x+cc*scale+scale-1, y+r*scale+scale-1, c)
        x += wch

text("YOU SAW", (BX0+BX1)//2, 62, 5)
text("NOTHING.", (BX0+BX1)//2, 116, 5)

# ---- write PNG ----
def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += fb[y*W*3:(y+1)*W*3]
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
os.chmod("/output/entry.png", 0o644)
print("wrote", len(png), "bytes")
