#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat — pure-stdlib 1024x1024 PNG renderer."""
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
ORANGE=(240,144,40); ORANGE_D=(196,102,22); ORANGE_L=(252,196,110); CREAM_FUR=(255,230,190)
DARK=(48,32,20); WHITE=(255,255,255); PINK=(240,120,130)
RED=(206,38,44); RED_D=(150,24,30); RED_L=(232,84,88)
COFFEE=(62,34,16); COFFEE_L=(96,56,28)
BLUE=(70,170,240); GRAY=(150,140,128)

# ---- background: cream wall / wooden table ----
rect(0, 0, W-1, 408, CREAM)
for x in range(0, W, 128):  # subtle tile seams
    rect(x, 0, x+2, 408, CREAM_D)
rect(0, 204, W-1, 206, CREAM_D)
rect(0, 408, W-1, 420, (210,180,130))
rect(0, 420, W-1, H-1, WOOD)
for i, y in enumerate(range(500, H, 88)):
    rect(0, y, W-1, y+4, WOOD_D)
    rect(0, y+4, W-1, y+7, WOOD_L)
    seam = (i * 317) % W
    rect(seam, y-84, seam+4, y, WOOD_D)
# a few wood knots
for kx, ky in ((140,640),(900,940),(80,960)):
    ellipse(kx, ky, 16, 7, WOOD_D); ellipse(kx, ky, 7, 3, WOOD)

# soft shadows
ellipse(370, 905, 250, 42, (146,94,50))
ellipse(790, 712, 190, 30, (146,94,50))

# ---- coffee puddle (foreground) ----
ellipse(730, 838, 275, 74, COFFEE)
ellipse(730, 838, 275, 74, COFFEE)
ellipse(560, 868, 90, 26, COFFEE)
ellipse(905, 862, 80, 24, COFFEE)
ellipse(700, 824, 150, 30, COFFEE_L)  # sheen
ellipse(650, 818, 60, 12, (130,82,44))
# stray splatter around puddle
for sx, sy, sr in ((470,800,7),(980,790,9),(520,920,6),(950,930,7),(430,760,5)):
    circle(sx, sy, sr, COFFEE)

# ---- paw-print trail: puddle -> cat (drawn in foreground, after the cat) ----
def pawprint(cx, cy, s, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    def rot(dx, dy): return (cx + dx*ca - dy*sa, cy + dx*sa + dy*ca)
    p = rot(0, 6*s); ellipse(p[0], p[1], 13*s, 10*s, COFFEE)
    for dx, dy in ((-15,-6),(0,-11),(15,-6)):
        p = rot(dx*s, dy*s); ellipse(p[0], p[1], 5.5*s, 7*s, COFFEE)

# ---- steam curls (drawn before mug so mug stays readable; spill is seconds old) ----
for sx, phase, top in ((612,0.0,580),(656,1.6,555),(700,3.1,590)):
    pts = []
    for i in range(29):
        t = i / 28
        pts.append((sx + 24*math.sin(phase + t*7.0), 772 - t*(772-top)))
    # little hook curl at the top
    lx, ly = pts[-1]
    pts += [(lx+14, ly-10), (lx+10, ly-24), (lx-4, ly-30)]
    polyline(pts, (205,192,172), 11)
    polyline(pts, WHITE, 7)

# ---- knocked-over mug (right, mouth facing cat/left) ----
# handle lying flat toward viewer, below the body
arc(806, 696, 52, math.radians(0), math.radians(180), RED_D, 20)
arc(806, 696, 52, math.radians(4), math.radians(176), RED, 12)
# body: horizontal cylinder
rect(690, 556, 892, 700, RED)
ellipse(892, 628, 36, 72, RED_D)          # base (right end)
ellipse(892, 628, 25, 58, RED)
rect(690, 556, 892, 584, RED_L)           # top highlight band
# white stripes across body
rect(758, 556, 778, 700, WHITE)
rect(826, 556, 846, 700, WHITE)
# bottom shading
rect(690, 674, 892, 700, RED_D)
# mouth (left end): white rim ring + dark coffee inside
ellipse(690, 628, 42, 74, RED_D)
ellipse(690, 628, 40, 72, WHITE)
ellipse(690, 628, 30, 60, COFFEE)
ellipse(686, 644, 20, 38, COFFEE_L)
ellipse(682, 618, 10, 18, (140,92,52))

# coffee stream from mouth down to puddle
poly([(660,672),(702,678),(728,800),(682,800)], COFFEE)
poly([(674,676),(692,680),(706,794),(690,794)], COFFEE_L)
# splash crown at impact
cx0, cy0 = 705, 802
spikes = []
for i in range(9):
    a = math.pi + i * math.pi / 8
    r1 = 62 if i % 2 == 0 else 26
    spikes.append((cx0 + r1*math.cos(a), cy0 + r1*math.sin(a)*0.75))
spikes += [(cx0+58, cy0+8), (cx0-58, cy0+8)]
poly(spikes, COFFEE_L)
for dx, dy, r in ((-68,-30,7),(70,-34,8),(0,-72,7),(-38,-54,6),(44,-58,6)):
    circle(cx0+dx, cy0+dy, r, COFFEE_L)

# rocking motion arcs at the mug's upper-left
arc(706, 612, 100, math.radians(198), math.radians(252), (90,60,34), 6)
arc(706, 612, 126, math.radians(205), math.radians(245), (90,60,34), 6)

# ---- the cat (center-left, sitting upright) ----
# tail curling around the left side
arc(215, 830, 88, math.radians(30), math.radians(210), ORANGE_D, 34)
arc(215, 830, 88, math.radians(35), math.radians(205), ORANGE, 24)
for a in (1.9, 2.4, 2.9):
    line(215+88*math.cos(a), 830+88*math.sin(a)-12, 215+88*math.cos(a), 830+88*math.sin(a)+12, ORANGE_D, 7)
# body
ellipse(365, 720, 185, 190, ORANGE_D)
ellipse(365, 716, 178, 184, ORANGE)
ellipse(372, 770, 100, 120, CREAM_FUR)   # belly
# body stripes
for yy in (640, 690, 740):
    line(215, yy, 265, yy+14, ORANGE_D, 9)
    line(515, yy, 465, yy+14, ORANGE_D, 9)
# haunches / sitting feet
ellipse(240, 888, 78, 36, ORANGE_D); ellipse(240, 884, 72, 32, ORANGE)
ellipse(495, 888, 78, 36, ORANGE_D); ellipse(495, 884, 72, 32, ORANGE)
for fx in (215, 240, 265, 470, 495, 520):
    line(fx, 872, fx, 892, ORANGE_D, 4)
# left front leg planted at the belly's left edge
line(272, 700, 268, 858, ORANGE_D, 46)
line(272, 700, 268, 854, ORANGE, 36)
ellipse(268, 870, 34, 20, ORANGE)
for fx in (255, 268, 281):
    line(fx, 860, fx, 878, ORANGE_D, 4)

# ---- head (large, face reads at a glance) ----
HX, HY, HR = 365, 425, 158
# flattened airplane ears (sideways, drooping)
poly([(HX-120,HY-105),(HX-225,HY-55),(HX-235,HY-5),(HX-130,HY-20)], ORANGE_D)
poly([(HX-125,HY-95),(HX-205,HY-55),(HX-210,HY-18),(HX-135,HY-28)], ORANGE)
poly([(HX-140,HY-80),(HX-185,HY-52),(HX-145,HY-40)], PINK)
poly([(HX+120,HY-105),(HX+225,HY-55),(HX+235,HY-5),(HX+130,HY-20)], ORANGE_D)
poly([(HX+125,HY-95),(HX+205,HY-55),(HX+210,HY-18),(HX+135,HY-28)], ORANGE)
poly([(HX+140,HY-80),(HX+185,HY-52),(HX+145,HY-40)], PINK)
# head
circle(HX, HY, HR+6, ORANGE_D)
circle(HX, HY, HR, ORANGE)
# forehead tabby stripes
for dx in (-46, 0, 46):
    line(HX+dx, HY-HR+16, HX+dx, HY-HR+62, ORANGE_D, 10)
# cheek stripes
line(HX-140, HY+30, HX-105, HY+40, ORANGE_D, 8)
line(HX-138, HY+62, HX-106, HY+66, ORANGE_D, 8)
line(HX+140, HY+30, HX+105, HY+40, ORANGE_D, 8)
line(HX+138, HY+62, HX+106, HY+66, ORANGE_D, 8)

# worried raised brows (inner ends high, steeply angled)
line(HX-112, HY-64, HX-34, HY-98, DARK, 12)
line(HX+112, HY-64, HX+34, HY-98, DARK, 12)

# eyes: half-lidded, pupils slid hard sideways toward the mug (right)
for ex in (HX-68, HX+68):
    ellipse(ex, HY-28, 40, 30, DARK)          # outline
    ellipse(ex, HY-28, 36, 26, WHITE)
    circle(ex+21, HY-21, 13, DARK)            # pupil hard right
    circle(ex+25, HY-26, 4, WHITE)            # glint
    # heavy eyelid over top half
    ellipse(ex, HY-52, 42, 26, ORANGE)
    rect(ex-42, HY-52, ex+42, HY-34, ORANGE)
    line(ex-38, HY-36, ex+38, HY-36, DARK, 6)  # lid line

# muzzle shifted AWAY from the mug (left of head center)
MX, MY = HX-54, HY+62
ellipse(MX, MY+8, 62, 40, CREAM_FUR)
poly([(MX-14,MY-6),(MX+14,MY-6),(MX,MY+10)], PINK)   # nose
line(MX, MY+10, MX, MY+20, DARK, 4)
# small nervous wavy mouth
pts = [(MX-26+i*6.5, MY+28 + (5 if i % 2 else -2)) for i in range(9)]
polyline(pts, DARK, 5)
# drooping whiskers
for sgn in (-1, 1):
    for i, dy in enumerate((-6, 8, 22)):
        line(MX + sgn*40, MY+6+i*8, MX + sgn*145, MY+44+i*18, (90,70,50), 4)

# sweat drop flying off beside the head (upper right)
SX, SY = HX+205, HY-120
poly([(SX,SY-46),(SX-20,SY+8),(SX+20,SY+8)], BLUE)
circle(SX, SY+14, 21, BLUE)
circle(SX-7, SY+8, 6, WHITE)
line(SX-40, SY-30, SX-58, SY-48, BLUE, 5)
line(SX+34, SY-38, SX+48, SY-58, BLUE, 5)

# ---- right front paw: stretched out, still resting on the mug's top rim ----
line(455, 665, 694, 570, ORANGE_D, 52)
line(455, 662, 694, 568, ORANGE, 40)
# coffee splatter on the arm
for sx, sy, sr in ((540,640,7),(590,622,5),(620,610,6),(565,652,4)):
    circle(sx, sy, sr, COFFEE)
# paw draped over the top rim, toes curling down the front of the rim
ellipse(710, 550, 42, 22, ORANGE_D)
ellipse(710, 546, 38, 19, ORANGE)
ellipse(720, 540, 20, 9, COFFEE)       # coffee on the paw
for fx in (692, 710, 728):
    line(fx, 546, fx, 572, ORANGE_D, 5)
    circle(fx, 574, 5, ORANGE)
# one drip falling from the paw, across the white rim
line(684, 580, 684, 606, COFFEE, 5)
circle(684, 616, 7, COFFEE)

# paw-print trail across the foreground: puddle -> cat
pawprint(618, 952, 1.15, -0.35)
pawprint(508, 978, 1.1, 0.25)
pawprint(402, 950, 1.05, -0.2)
pawprint(300, 978, 1.0, 0.2)

# ---- speech bubble ----
BX0, BY0, BX1, BY1 = 88, 42, 592, 196
# tail to the cat
poly([(420,190),(478,190),(400,268)], DARK)
poly([(428,184),(466,184),(404,252)], WHITE)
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

text("I DON'T EVEN", (BX0+BX1)//2, 68, 5)
text("DRINK COFFEE.", (BX0+BX1)//2, 122, 5)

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
