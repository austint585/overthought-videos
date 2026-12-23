"""Rooms for toon2d (Dec 2 2026). Drawn in the wide shot's coordinates (1080 x 1920), lit from a source the audience
can name (ops/director.md): here a low evening sun through half-open blinds.
"""
import math
import numpy as np
import skia
from toon2d import (smooth, poly, ellipse, rrect, moved, minus, inter, union, lin, lin_a, radial, col, mix,
                    shade_of, lift, INK)

LINE_BG = (0.30, 0.22, 0.20)      # background linework is brown and thinner than the characters'
ROD_X = 262                       # the height rod (the human-flag gag hangs off it)


def exam_room(ink, t=0.0):
    c = ink.c
    bl = lambda p, k=0.55: ink.line(p, k, LINE_BG)
    FLOOR = 1180
    # back wall, warm mint, darker toward the corners
    ink.fill(poly([(-400, -400), (1480, -400), (1480, FLOOR), (-400, FLOOR)]), "#cbd6bf",
             shader=lin(0, 0, 1080, 0, ["#aebda7", "#d6dfc8", "#cdd7c0", "#a9b6a2"], [0, 0.4, 0.62, 1]))
    # wainscot + chair rail
    ink.fill(poly([(-400, 900), (1480, 900), (1480, FLOOR), (-400, FLOOR)]), "#93a990",
             shader=lin(0, 900, 0, FLOOR, ["#9db29a", "#7f957d"]))
    ink.part(poly([(-400, 884), (1480, 884), (1480, 906), (-400, 906)]), "#e8e2cf", k=0.5, shade=0.0, line_color=LINE_BG)
    # floor: speckled vinyl tiles in perspective
    ink.fill(poly([(-400, FLOOR), (1480, FLOOR), (1480, 2400), (-400, 2400)]), "#d8d0bd",
             shader=lin(0, FLOOR, 0, 1920, ["#c7bea9", "#ddd5c2"]))
    vx, vy = 540, 640
    for i in range(-14, 15):
        x0 = 540 + i * 150
        ink.line(poly([(vx + (x0 - vx) * 0.0 + (x0 - vx) * (FLOOR - vy) / (2400 - vy), FLOOR), (x0, 2400)], closed=False),
                 0.3, "#b3a991")
    y = FLOOR
    step = 40
    while y < 2000:
        ink.line(poly([(-400, y), (1480, y)], closed=False), 0.3, "#b3a991")
        step *= 1.32
        y += step
    ink.fill(poly([(-400, FLOOR), (1480, FLOOR), (1480, FLOOR + 14), (-400, FLOOR + 14)]), "#6f6656")   # baseboard

    # window with the evening outside
    wx0, wy0, wx1, wy1 = 300, 250, 720, 760
    sky = poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)])
    ink.fill(sky, "#f3b46b", shader=lin(0, wy0, 0, wy1, ["#e98d6a", "#f5b66d", "#fbd99a"], [0, 0.55, 1]))
    ink.fill(ellipse(560, 690, 70, 70), "#fff1c4", blur=30)
    ink.fill(ellipse(560, 690, 34, 34), "#fff6da")
    c.save()
    c.clipPath(sky, doAntiAlias=True)
    roofs = poly([(wx0, 700), (360, 700), (360, 640), (430, 600), (500, 640), (500, 690), (610, 690), (610, 620),
                  (660, 620), (660, 600), (700, 600), (700, 650), (wx1, 650), (wx1, wy1), (wx0, wy1)])
    ink.fill(roofs, "#8a5a62")
    tree = smooth([(640, 760), (622, 560), (650, 470), (700, 430), (760, 470), (770, 560), (740, 760)])
    ink.fill(tree, "#6d4b57")
    # leaves drift down past the window on a loop
    rng = np.random.default_rng(5)
    for i in range(7):
        ph = (t * 0.08 + i / 7) % 1
        lx = wx0 + 40 + rng.uniform(0, 340) + 20 * math.sin(t * 1.3 + i)
        ly = wy0 + ph * (wy1 - wy0)
        leaf = ellipse(lx, ly, 7, 4)
        m = skia.Matrix()
        m.setRotate(t * 90 + i * 40, lx, ly)
        leaf.transform(m)
        ink.fill(leaf, ["#c4572e", "#d9822b", "#a8432f"][i % 3])
    c.restore()
    # blinds: the top third drawn down, slats tilted open
    for i in range(9):
        yy = wy0 + 8 + i * 20
        ink.part(poly([(wx0 - 4, yy), (wx1 + 4, yy), (wx1 + 4, yy + 11), (wx0 - 4, yy + 11)]), "#efe8d6", k=0.35,
                 shade=0.0, line_color=LINE_BG)
    ink.part(poly([(wx0 - 10, wy0 + 186), (wx1 + 10, wy0 + 186), (wx1 + 10, wy0 + 200), (wx0 - 10, wy0 + 200)]),
             "#e2dac6", k=0.5, shade=0.0, line_color=LINE_BG)
    ink.line(poly([(wx1 - 30, wy0 + 200), (wx1 - 30, wy0 + 330)], closed=False), 0.4, LINE_BG)
    # frame
    frame = minus(poly([(wx0 - 22, wy0 - 22), (wx1 + 22, wy0 - 22), (wx1 + 22, wy1 + 30), (wx0 - 22, wy1 + 30)]), sky)
    ink.part(frame, "#f2ede0", k=0.6, shade=0.0, line_color=LINE_BG)
    ink.line(poly([(510, wy0), (510, wy1)], closed=False), 1.6, "#f2ede0")
    ink.line(poly([(510 - 7, wy0 + 200), (510 - 7, wy1)], closed=False), 0.35, LINE_BG)
    ink.part(poly([(wx0 - 40, wy1 + 20), (wx1 + 40, wy1 + 20), (wx1 + 40, wy1 + 44), (wx0 - 40, wy1 + 44)]), "#f2ede0",
             k=0.6, shade=0.0, line_color=LINE_BG)
    ink.part(rrect(560, wy1 - 34, 600, wy1 + 20, 6), "#c77d52", k=0.5, shade=0.15, line_color=LINE_BG)     # a little pot
    ink.part(smooth([(566, wy1 - 34), (560, wy1 - 80), (580, wy1 - 60), (596, wy1 - 92), (594, wy1 - 34)]), "#6f9a5a",
             k=0.5, shade=0.15, line_color=LINE_BG)

    # upper cabinets, right
    ink.part(poly([(760, 210), (1180, 210), (1180, 520), (760, 520)]), "#ece4d0", k=0.6, shade=0.0, line_color=LINE_BG)
    for x in (760, 900, 1040):
        bl(poly([(x + 10, 222), (x + 130, 222), (x + 130, 508), (x + 10, 508)]), 0.45)
        ink.part(rrect(x + 112, 440, x + 120, 480, 3), "#9a9a9a", k=0.4, shade=0.2, line_color=LINE_BG)
    ink.fill(poly([(760, 520), (1180, 520), (1180, 546), (760, 546)]), "#000000", a=0.12, blur=10)
    # counter behind the table
    ink.part(poly([(820, 860), (1180, 860), (1180, FLOOR), (820, FLOOR)]), "#e3dac4", k=0.6, shade=0.0, line_color=LINE_BG)
    ink.part(poly([(800, 840), (1180, 840), (1180, 866), (800, 866)]), "#c9bfa6", k=0.6, shade=0.0, line_color=LINE_BG)
    ink.part(rrect(860, 760, 940, 842, 8), "#e9eef2", k=0.5, shade=0.12, line_color=LINE_BG)            # glove box
    for i in range(3):
        ink.fill(ellipse(886 + i * 16, 776, 8, 5), "#7fb0d8")
    ink.part(rrect(966, 770, 1000, 842, 10), "#d8ecf0", k=0.5, shade=0.15, line_color=LINE_BG)          # swab jar
    for i in range(5):
        ink.line(poly([(974 + i * 6, 774), (972 + i * 6, 746)], closed=False), 0.35, "#f6f3ea")
        ink.fill(ellipse(972 + i * 6, 744, 3.5, 3.5), "#ffffff")

    # left wall: BMI chart, a framed diploma, the height rod, sanitizer
    ink.part(poly([(40, 300), (250, 296), (252, 620), (42, 624)]), "#fbf7ea", k=0.6, shade=0.0, line_color=LINE_BG)
    bands = ["#7fb6d9", "#8cc47a", "#f1cf5f", "#ef9a52", "#d9604e"]
    for i, b in enumerate(bands):
        ink.fill(poly([(60, 380 + i * 44), (232, 380 + i * 44), (232, 418 + i * 44), (60, 418 + i * 44)]), b)
    ink.fill(rrect(66, 322, 226, 360, 4), "#3c5a7a")
    ink.part(poly([(70, 680), (230, 680), (230, 800), (70, 800)]), "#5a3d2b", k=0.5, shade=0.0, line_color=LINE_BG)
    ink.part(poly([(84, 694), (216, 694), (216, 786), (84, 786)]), "#f4ecd5", k=0.3, shade=0.0, line_color=LINE_BG)
    for i in range(4):
        ink.line(poly([(100, 720 + i * 16), (200, 720 + i * 16)], closed=False), 0.3, "#9b8b70")
    rod_x = ROD_X
    ink.part(poly([(rod_x - 9, 290), (rod_x + 9, 290), (rod_x + 9, FLOOR), (rod_x - 9, FLOOR)]), "#c8cdd2", k=0.5,
             shade=0.25, line_color=LINE_BG)
    ink.part(poly([(rod_x - 10, 330), (rod_x + 110, 330), (rod_x + 110, 344), (rod_x - 10, 344)]), "#aeb4bb", k=0.5,
             shade=0.2, line_color=LINE_BG)
    ink.part(rrect(rod_x - 60, FLOOR - 16, rod_x + 60, FLOOR + 20, 6), "#555a60", k=0.5, shade=0.2, line_color=LINE_BG)
    ink.part(rrect(16, 520, 60, 600, 8), "#dfe9ef", k=0.5, shade=0.15, line_color=LINE_BG)

    sun_stripes(ink, t)
    # exam table: cabinet base, teal pad, paper roll
    ink.part(poly([(560, 1230), (1010, 1230), (1010, 1470), (560, 1470)]), "#ebe5d8", k=0.6, shade=0.0, line_color=LINE_BG)
    for x in (580, 800):
        bl(poly([(x, 1250), (x + 200, 1250), (x + 200, 1360), (x, 1360)]), 0.4)
        ink.part(rrect(x + 80, 1296, x + 120, 1306, 3), "#9a9a9a", k=0.35, shade=0.2, line_color=LINE_BG)
    ink.fill(poly([(560, 1470), (1010, 1470), (1030, 1500), (540, 1500)]), "#000000", a=0.22, blur=14)
    pad = rrect(530, 1160, 1040, 1240, 26)
    ink.part(pad, "#5f8aa3", k=0.8, shade=0.10, line_color=INK)
    paper = poly([(640, 1160), (930, 1160), (950, 1240), (620, 1240)])
    ink.fill(inter(paper, pad), "#f8f5ec")
    ink.line(inter(paper, pad), 0.4, LINE_BG)
    # step stool in front of the table
    ink.part(poly([(640, 1470), (880, 1470), (900, 1560), (620, 1560)]), "#dcd5c6", k=0.6, shade=0.06, line_color=LINE_BG)
    ink.part(poly([(620, 1548), (900, 1548), (900, 1566), (620, 1566)]), "#3b3b40", k=0.5, shade=0.0, line_color=LINE_BG)


def sun_stripes(ink, t=0.0, strength=1.0):
    """Sun through the half-open blinds lands on the right wall, the cabinets and the floor in slanted stripes."""
    for i in range(7):
        y0 = 470 + i * 38
        shaft = poly([(780, y0 - 60), (1180, y0 - 140), (1180, y0 - 118), (780, y0 - 42)])
        ink.fill(shaft, "#ffd596", a=0.55 * strength, blur=5, mode=skia.BlendMode.kScreen)
    for i in range(5):
        x0 = 520 + i * 70
        patch = poly([(x0, 1200), (x0 + 36, 1200), (x0 + 120, 1500), (x0 + 60, 1500)])
        ink.fill(patch, "#ffd596", a=0.35 * strength, blur=6, mode=skia.BlendMode.kScreen)


def evening_light(ink, t=0.0, strength=1.0):
    """After the characters: warm bloom round the window, and the room falls off into cool shadow at the edges."""
    ink.fill(poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)]), "#ffd9a0", a=0.0,
             shader=radial(510, 520, 620, [("#ffd9a0", 0.28 * strength), ("#ffd9a0", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)]), "#000000", a=0.0,
             shader=radial(560, 820, 1150, [("#000000", 0.0), ("#20122a", 0.55)], [0.35, 1.0]))
    # the room is lit by the low sun: amber multiply everywhere, deeper away from the window
    ink.fill(poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)]), "#ffffff", a=1.0,
             shader=radial(520, 560, 1400, [("#fff1dc", 1.0), ("#f2c99a", 1.0), ("#c48f7a", 1.0)], [0.0, 0.55, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ front entry at night (Dec 3, toon_hat)

DOOR = (410, 300, 670, 1180)       # the front door in the back wall; its glass shows the snow outside
LAMP = (880, 360)                  # warm wall lamp, right


def _snow(ink, t, x0, y0, x1, y1, n=60, seed=9, size=(2.5, 6.0), speed=(60, 140), a=0.9):
    rng = np.random.default_rng(seed)
    for i in range(n):
        sx, ph, sp, r = rng.uniform(x0, x1), rng.uniform(0, 1), rng.uniform(*speed), rng.uniform(*size)
        y = y0 + ((ph * (y1 - y0) + t * sp) % (y1 - y0))
        x = sx + 14 * math.sin(t * 0.9 + i)
        ink.fill(ellipse(x, y, r, r), "#f4f7ff", a=a)


def entryway(ink, t=0.0):
    """A front hall at night: green front door with snow falling past its glass, coat hooks, a bench, a runner,
    and a warm wall lamp. The cold door light and the warm lamp are the two named sources."""
    bl = lambda p, k=0.55: ink.line(p, k, LINE_BG)
    FLOOR = 1180
    ink.fill(poly([(-400, -400), (1480, -400), (1480, FLOOR), (-400, FLOOR)]), "#e6d6b8",
             shader=lin(0, 0, 1080, 0, ["#cdb999", "#ead9bb", "#e2cfae", "#c5b090"], [0, 0.45, 0.7, 1]))
    for i in range(-6, 22):                                            # wallpaper stripes
        x = i * 64
        ink.fill(poly([(x, -400), (x + 22, -400), (x + 22, FLOOR), (x, FLOOR)]), "#d9c39f", a=0.35)
    ink.fill(poly([(-400, 860), (1480, 860), (1480, FLOOR), (-400, FLOOR)]), "#f1ebdd",
             shader=lin(0, 860, 0, FLOOR, ["#f3eee2", "#ddd4c2"]))                    # wainscot
    for x in range(-380, 1480, 150):
        bl(rrect(x + 14, 890, x + 136, FLOOR - 20, 6), 0.35)
    ink.part(poly([(-400, 846), (1480, 846), (1480, 866), (-400, 866)]), "#efe7d4", k=0.5, shade=0.0, line_color=LINE_BG)
    # wood floor in perspective, a runner to the door
    ink.fill(poly([(-400, FLOOR), (1480, FLOOR), (1480, 2400), (-400, 2400)]), "#9a6a45",
             shader=lin(0, FLOOR, 0, 1920, ["#83583a", "#a97650"]))
    vx, vy = 540, 640
    for i in range(-12, 13):
        x0 = 540 + i * 120
        ink.line(poly([(vx + (x0 - vx) * (FLOOR - vy) / (2400 - vy), FLOOR), (x0, 2400)], closed=False), 0.3, "#6f4a31")
    rug = poly([(470, FLOOR + 4), (610, FLOOR + 4), (760, 1920), (320, 1920)])
    ink.part(rug, "#7d2f36", k=0.5, shade=0.0, line_color=LINE_BG)
    ink.line(poly([(500, FLOOR + 20), (580, FLOOR + 20), (700, 1900), (380, 1900)]), 0.5, "#d8b26a")
    ink.fill(poly([(-400, FLOOR), (1480, FLOOR), (1480, FLOOR + 16), (-400, FLOOR + 16)]), "#5b4330")
    # the door
    dx0, dy0, dx1, dy1 = DOOR
    ink.part(poly([(dx0 - 26, dy0 - 26), (dx1 + 26, dy0 - 26), (dx1 + 26, dy1), (dx0 - 26, dy1)]), "#f3ede0", k=0.6,
             shade=0.0, line_color=LINE_BG)
    ink.part(poly([(dx0, dy0), (dx1, dy0), (dx1, dy1), (dx0, dy1)]), "#2f5148", k=0.8, shade=0.05)
    gx0, gy0, gx1, gy1 = dx0 + 40, dy0 + 40, dx1 - 40, dy0 + 300
    glass = poly([(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)])
    ink.fill(glass, "#1d2b4a", shader=lin(0, gy0, 0, gy1, ["#16203a", "#2c4068", "#4d6491"]))
    c = ink.c
    c.save()
    c.clipPath(glass, doAntiAlias=True)
    ink.fill(ellipse(gx1 - 30, gy0 + 60, 70, 70), "#ffbf6b", a=0.55, blur=26)          # a streetlight far off
    ink.fill(poly([(gx0, gy1 - 50), (gx1, gy1 - 80), (gx1, gy1), (gx0, gy1)]), "#dfe8f6")  # snow on the yard
    ink.fill(smooth([(gx0 + 10, gy1 - 40), (gx0 + 40, gy1 - 150), (gx0 + 70, gy1 - 45)]), "#1a2540")    # a pine
    _snow(ink, t, gx0, gy0, gx1, gy1, n=40, size=(1.5, 3.5))
    c.restore()
    ink.line(glass, 0.8)
    ink.line(poly([((gx0 + gx1) / 2, gy0), ((gx0 + gx1) / 2, gy1)], closed=False), 1.2, "#f3ede0")
    ink.line(poly([(gx0, (gy0 + gy1) / 2), (gx1, (gy0 + gy1) / 2)], closed=False), 1.2, "#f3ede0")
    for (a0, b0, a1, b1) in ((dx0 + 40, dy0 + 360, dx1 - 40, dy0 + 600), (dx0 + 40, dy0 + 640, dx1 - 40, dy1 - 40)):
        ink.part(poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)]), "#2a483f", k=0.5, shade=0.12)
    ink.part(ellipse(dx1 - 34, dy0 + 520, 13, 13), "#d4a84a", k=0.6, shade=0.2, hi=0.1)          # brass knob
    ink.part(rrect(dx1 - 40, dy0 + 470, dx1 - 28, dy0 + 500, 4), "#d4a84a", k=0.4, shade=0.2)
    # coat hooks, left: a puffer and a scarf
    ink.part(poly([(20, 470), (330, 470), (330, 500), (20, 500)]), "#7a5236", k=0.5, shade=0.1, line_color=LINE_BG)
    for hx in (70, 170, 270):
        ink.part(ellipse(hx, 512, 9, 9), "#c9a24a", k=0.4, shade=0.2)
    ink.part(smooth([(150, 508), (95, 540), (78, 700), (90, 830), (250, 830), (262, 700), (246, 540), (190, 508)]),
             "#2d3b5c", k=0.7, shade=0.08, hi=0.03)
    for k in range(5):
        ink.line(smooth([(84, 580 + k * 50), (170, 590 + k * 50), (256, 580 + k * 50)], closed=False), 0.35, "#1f2a44")
    ink.part(smooth([(262, 508), (248, 560), (256, 760), (286, 780), (300, 560), (280, 508)]), "#d9a441", k=0.6, shade=0.1)
    # wall lamp, right, and a little console with a key bowl
    lx, ly = LAMP
    ink.part(rrect(lx - 10, ly - 10, lx + 10, ly + 60, 4), "#3b3b40", k=0.5, shade=0.1)
    ink.fill(ellipse(lx, ly + 10, 90, 90), "#ffd08a", a=0.6, blur=30)
    ink.part(smooth([(lx - 44, ly + 20), (lx - 30, ly - 40), (lx + 30, ly - 40), (lx + 44, ly + 20)]), "#f6e2b8", k=0.6,
             shade=0.05)
    ink.part(poly([(760, 760), (1060, 760), (1060, 784), (760, 784)]), "#7a5236", k=0.5, shade=0.1, line_color=LINE_BG)
    ink.part(smooth([(860, 760), (874, 730), (940, 730), (954, 760)]), "#5f8aa3", k=0.5, shade=0.1)
    ink.line(smooth([(900, 736), (912, 716), (926, 734)], closed=False), 0.6, "#c9a24a")      # keys
    # the bench under the chad (seat at y 1190), shoes under it
    ink.part(poly([(560, 1186), (1040, 1186), (1040, 1226), (560, 1226)]), "#8a5c3c", k=0.8, shade=0.1, hi=0.03)
    for bx in (590, 1000):
        ink.part(poly([(bx - 14, 1226), (bx + 14, 1226), (bx + 14, 1490), (bx - 14, 1490)]), "#734b31", k=0.6, shade=0.15)


def entry_light(ink, t=0.0):
    """Warm lamp pool on the right, cold snow light through the door glass onto the runner, cool falloff at the
    edges, then a warm-to-cool multiply over everything."""
    lx, ly = LAMP
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(lx, ly + 40, 700, [("#ffcf8a", 0.30), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    dx0, dy0, dx1, dy1 = DOOR
    ink.fill(poly([(dx0 + 40, 1186), (dx1 - 40, 1186), (dx1 + 120, 1700), (dx0 - 120, 1700)]), "#8fb0e8", a=0.22,
             blur=18, mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(600, 900, 1150, [("#000000", 0.0), ("#141a33", 0.55)], [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#b9c4e6", "#efe3d6", "#ffe7c4"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


def porch_night(ink, t=0.0):
    """Outside the front door: blue-grey siding, the porch light overhead, snow coming down and on the rail."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#3c4d6b", shader=lin(0, 0, 0, 1920, ["#2b3954", "#4a5d80", "#36465f"], [0, 0.5, 1]))
    for i in range(30):                                             # clapboard siding
        y = -100 + i * 70
        ink.line(poly([(-400, y), (1480, y)], closed=False), 0.45, "#26324a")
        ink.fill(poly([(-400, y), (1480, y), (1480, y + 10), (-400, y + 10)]), "#ffffff", a=0.05)
    ink.part(poly([(-260, 300), (330, 300), (330, 2400), (-260, 2400)]), "#2f5148", k=0.8, shade=0.0)  # the door, left
    ink.part(poly([(-200, 380), (270, 380), (270, 700), (-200, 700)]), "#202c44", k=0.6, shade=0.0)       # its glass
    ink.fill(poly([(-200, 380), (270, 380), (270, 700), (-200, 700)]), "#ffcf8a", a=0.35)                 # warm hall
    ink.part(poly([(330, 290), (372, 290), (372, 2400), (330, 2400)]), "#e9e4d8", k=0.6, shade=0.1)       # trim
    lx, ly = 770, 600
    ink.part(rrect(lx - 30, ly - 60, lx + 30, ly + 40, 10), "#2a2a2e", k=0.7, shade=0.1)
    ink.fill(ellipse(lx, ly, 26, 30), "#fff0c9")
    ink.fill(ellipse(lx, ly, 170, 170), "#ffd08a", a=0.5, blur=40)
    for k in range(3):                                              # snow piled on the porch rail
        ink.part(rrect(330, 1260 + k * 4, 1300, 1300, 10), "#e8eefa", k=0.5, shade=0.0)
    _snow(ink, t, -200, -200, 1300, 2200, n=70, seed=3, size=(2, 4.5), speed=(50, 110), a=0.75)


def porch_light(ink, t=0.0):
    """Over the chad: the porch light's warm cone from the upper right, snow in front of him, blue falloff."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(770, 600, 700, [("#ffcf8a", 0.38), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    _snow(ink, t, -200, -200, 1300, 2200, n=40, seed=12, size=(6, 11), speed=(90, 170), a=0.85)   # near flakes
    ink.fill(full, "#000000", a=0.0, shader=radial(560, 980, 1000, [("#000000", 0.0), ("#0c1430", 0.6)], [0.3, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#a9b8e0", "#d9dcef", "#ffe2bf"], [0.0, 0.55, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ Christmas tree lot at night (Dec 5, toon_treelot)

LOT_GROUND = 1150
STRINGS = [   # bulb strings overhead: (x0, y0, x1, y1, sag, bulbs, phase)
    (-300, 150, 1400, 210, 150, 16, 0.0),
    (-300, 420, 1400, 360, 120, 15, 1.3),
    (-200, 640, 1300, 680, 90, 13, 2.1),
]
BULB_COLS = ["#ffd27a", "#ffb35c", "#ffe7a8", "#ff9f6b"]


def _fir(ink, x, y, h, w, color="#2f5a3d", netted=False, snow=True):
    """A fir: three stacked tiers, or a netted one (narrow, wrapped, criss-cross twine)."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    ink.part(poly([(x - 10, y), (x + 10, y), (x + 10, y + 40), (x - 10, y + 40)]), "#5a3c26", k=0.5, shade=0.1,
             line_color=LINE_BG)
    if netted:
        body = smooth([(x, y - h), (x + w * 0.22, y - h * 0.7), (x + w * 0.3, y - h * 0.3), (x + w * 0.26, y),
                       (x - w * 0.26, y), (x - w * 0.3, y - h * 0.3), (x - w * 0.22, y - h * 0.7)], corners={0})
        ink.part(body, color, k=0.6, shade=0.1, line_color=LINE_BG)
        c = ink.c
        c.save()
        c.clipPath(body, doAntiAlias=True)
        for k in range(-8, 9):
            ink.line(poly([(x + k * 26 - 120, y - h), (x + k * 26 + 120, y)], closed=False), 0.25, "#d8cfb8")
            ink.line(poly([(x + k * 26 + 120, y - h), (x + k * 26 - 120, y)], closed=False), 0.25, "#d8cfb8")
        c.restore()
        return
    for i in range(3):
        top = y - h + i * h * 0.27
        bot = top + h * 0.45
        ww = w * (0.45 + 0.3 * i) / 1.05
        tier = smooth([(x, top), (x + ww * 0.5, bot - 10), (x + ww * 0.52, bot), (x - ww * 0.52, bot),
                       (x - ww * 0.5, bot - 10)], corners={0, 2, 3})
        ink.part(tier, color, k=0.6, shade=0.12, line_color=LINE_BG)
        if snow:
            ink.fill(smooth([(x - ww * 0.12, top + h * 0.12), (x, top + 4), (x + ww * 0.18, top + h * 0.1),
                             (x + ww * 0.05, top + h * 0.16)]), "#eef3fb", a=0.85)


def bulb_sway(t, gust=0.0):
    return 10 * math.sin(t * 1.3) + 34 * gust * math.sin(t * 5.0)


def _strings(ink, t, gust, glow_only=False):
    for (x0, y0, x1, y1, sag, n, ph) in STRINGS:
        sw = bulb_sway(t + ph, gust)
        pts = []
        for i in range(41):
            u = i / 40
            x = x0 + (x1 - x0) * u + sw * math.sin(math.pi * u)
            y = y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)
            pts.append((x, y))
        if not glow_only:
            ink.line(smooth(pts, closed=False), 0.5, "#1a1a1e")
        for j in range(1, n):
            u = j / n
            k = int(u * 40)
            bx, by = pts[k]
            cl = BULB_COLS[j % len(BULB_COLS)]
            if glow_only:
                ink.fill(ellipse(bx, by + 16, 60, 60), cl, a=0.22, blur=30, mode=skia.BlendMode.kScreen)
            else:
                ink.fill(ellipse(bx, by + 14, 9, 13), cl)
                ink.fill(ellipse(bx, by + 14, 22, 22), cl, a=0.6, blur=10)


def tree_lot(ink, t=0.0, gust=0.0, font=None):
    """An outdoor tree lot at night: navy sky, a far row of firs, rows of netted trees leaning on wooden rails, a hut
    with a glowing hand-painted price board, packed snow, bare-bulb strings overhead (the named, moving light)."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#16203a", shader=lin(0, -400, 0, LOT_GROUND, ["#0b1126", "#1c2a4d", "#3a3f5e"], [0, 0.7, 1]))
    ink.fill(ellipse(540, LOT_GROUND, 900, 180), "#e59a5a", a=0.18, blur=60)          # far town glow
    for i in range(14):                                                               # the far row, dark
        _fir(ink, -340 + i * 140, LOT_GROUND + 10, 300 + 40 * math.sin(i * 1.7), 220, "#152a26", snow=False)
    # ground: packed snow, trodden paths
    ink.fill(poly([(-400, LOT_GROUND), (1480, LOT_GROUND), (1480, 2400), (-400, 2400)]), "#cfd8ea",
             shader=lin(0, LOT_GROUND, 0, 1920, ["#a9b4cc", "#dfe6f3"]))
    ink.fill(poly([(400, LOT_GROUND), (680, LOT_GROUND), (900, 1920), (180, 1920)]), "#9aa3b8", a=0.35, blur=20)
    # the hut, back right: plank walls, a window and the price board lit by a bulb
    hx0, hy0, hx1, hy1 = 760, 760, 1140, LOT_GROUND + 20
    ink.part(poly([(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1)]), "#7a4a2e", k=0.6, shade=0.06, line_color=LINE_BG)
    for k in range(1, 8):
        ink.line(poly([(hx0 + k * 52, hy0), (hx0 + k * 52, hy1)], closed=False), 0.3, "#553220")
    ink.part(poly([(hx0 - 30, hy0), (hx1 + 30, hy0), (hx1 + 10, hy0 - 70), (hx0 - 10, hy0 - 70)]), "#e9eef8", k=0.6,
             shade=0.0, line_color=LINE_BG)                                             # snowy roof
    bx0, by0, bx1, by1 = hx0 + 30, hy0 + 40, hx1 - 40, hy0 + 250
    ink.part(poly([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)]), "#26402f", k=0.7, shade=0.0, line_color=LINE_BG)
    ink.fill(ellipse((bx0 + bx1) / 2, by0 - 10, 220, 120), "#ffd08a", a=0.35, blur=40)
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.96, 0.93, 0.84, 1))
        for j, row in enumerate(("FRASER FIR  $90", "DOUGLAS  $75", "WREATHS  $30")):
            ink.c.drawString(row, bx0 + 22, by0 + 64 + j * 66, font, p)
    # rows of netted trees leaning on rails, left and right of the path
    for side, xs in ((-1, (-260, -120, 20, 160)), (1, (600, 720))):
        ink.part(poly([(xs[0] - 90, 980), (xs[-1] + 90, 980), (xs[-1] + 90, 1004), (xs[0] - 90, 1004)]), "#8a5c3c",
                 k=0.6, shade=0.1, line_color=LINE_BG)
        for k, x in enumerate(xs):
            c = ink.c
            c.save()
            c.rotate(-6 * side + 3 * (k % 2), x, LOT_GROUND + 40)
            _fir(ink, x, LOT_GROUND + 40, 470 + 30 * (k % 3), 260, ["#2f5a3d", "#36654a", "#2a503a"][k % 3], netted=True)
            c.restore()
    _strings(ink, t, gust)
    for x in (-160, 1240):                                                            # string poles
        ink.part(poly([(x - 14, 100), (x + 14, 100), (x + 14, LOT_GROUND + 60), (x - 14, LOT_GROUND + 60)]), "#5a3c26",
                 k=0.6, shade=0.12, line_color=LINE_BG)
    # hay bale the chad sits on (seat at y 1220)
    ink.part(rrect(560, 1214, 1040, 1500, 26), "#d6b25e", k=0.9, shade=0.1, hi=0.04)
    rng = np.random.default_rng(4)
    for _ in range(70):
        sx, sy = rng.uniform(580, 1020), rng.uniform(1230, 1490)
        ink.line(poly([(sx, sy), (sx + rng.uniform(-20, 20), sy + rng.uniform(6, 24))], closed=False), 0.3, "#a7843c")
    for yy in (1290, 1430):
        ink.line(poly([(560, yy), (1040, yy)], closed=False), 0.6, "#7a5a2a")
    # a fresh-cut tree propped beside the friend, the tag hangs off its branch
    _fir(ink, 60, 1600, 820, 420, "#30623f")


def tree_lot_light(ink, t=0.0, gust=0.0):
    """After the characters: bulb glow (swaying with the strings), cold sky falloff at the edges, warm-to-cool grade."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    _strings(ink, t, gust, glow_only=True)
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(540 + bulb_sway(t, gust) * 2, 500, 900,
                                                   [("#ffcf8a", 0.20), ("#ffcf8a", 0.0)]), mode=skia.BlendMode.kScreen)
    _snow(ink, t, -200, -200, 1300, 2200, n=60, seed=21, size=(2.5, 6), speed=(50, 110), a=0.8)
    ink.fill(full, "#000000", a=0.0, shader=radial(560, 980, 1100, [("#000000", 0.0), ("#0a1230", 0.6)], [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 0, 1920, ["#c7cfee", "#fff0dc", "#e3e3f2"], [0.0, 0.45, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ props shared by the Dec 6 episodes

def poinsettia(ink, x, y, s=1.0, foil="#c9a640", rot=0.0, seed=0):
    """A potted poinsettia: a foil-wrapped pot with (x, y) at its base, green leaves under a star of red bracts,
    little yellow buds in the middle."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    pot = smooth([(-52, 0), (-64, -96), (-78, -112), (-40, -104), (0, -118), (40, -104), (78, -112), (64, -96), (52, 0)],
                 corners={0, 2, 6, 8})
    ink.part(pot, foil, k=0.7, shade=0.1, hi=0.06)
    for k in range(-2, 3):                                            # foil crinkles
        ink.line(smooth([(k * 22, -8), (k * 18 + 6, -50), (k * 24, -100)], closed=False), 0.25, shade_of(foil, 0.7))
    rng = np.random.default_rng(seed)
    for i in range(6):                                                # green leaves peeking out
        a = math.radians(-180 + i * 36 + rng.uniform(-8, 8))
        c.save()
        c.translate(0, -126)
        c.rotate(math.degrees(a) + 90)
        ink.part(smooth([(0, 0), (16, -40), (0, -96), (-16, -40)], corners={0, 2}), "#2f6a3a", k=0.5, shade=0.12)
        c.restore()
    for ring, (n, L, w, cl) in enumerate(((7, 104, 30, "#c4202f"), (6, 76, 24, "#d93240"), (5, 46, 16, "#e8495a"))):
        for i in range(n):
            a = i * 360 / n + ring * 23 + rng.uniform(-6, 6)
            c.save()
            c.translate(0, -150)
            c.rotate(a)
            br = smooth([(0, 0), (w, -L * 0.42), (0, -L), (-w, -L * 0.42)], corners={0, 2})
            ink.part(br, cl, k=0.5, shade=0.12, hi=0.05)
            ink.line(poly([(0, -6), (0, -L * 0.85)], closed=False), 0.2, shade_of(cl, 0.6))
            c.restore()
    for i in range(5):
        ink.part(ellipse(-12 + (i % 3) * 12, -156 + (i // 3) * 12, 5, 5), "#e7c43a", k=0.3, shade=0.2)
    c.restore()


def bract(ink, x, y, rot=0.0, s=1.0):
    """One red poinsettia leaf held up by its stem at (x, y)."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    ink.line(poly([(0, 0), (0, -26)], closed=False), 0.5, "#3c6a2f")
    br = smooth([(0, -20), (34, -70), (0, -150), (-34, -70)], corners={0, 2})
    ink.part(br, "#d22b3a", k=0.7, shade=0.12, hi=0.06)
    ink.line(poly([(0, -26), (0, -136)], closed=False), 0.3, "#8e1824")
    for k in (-1, 1):
        for j in range(3):
            ink.line(poly([(0, -50 - j * 28), (k * 22, -72 - j * 26)], closed=False), 0.2, "#8e1824")
    c.restore()


# ------------------------------------------------------------------ grocery store front, holiday flowers (Dec 6, toon_poinsettia)

STORE_FLOOR = 1180
SLIDE = (360, 520, 740, STORE_FLOOR)      # the automatic doors, back wall


def grocery_front(ink, t=0.0, door=0.0, font=None):
    """Inside a grocery store's front doors in December: fluorescent ceiling panels, the automatic sliding doors
    with a snowy parking lot at dusk behind them (they slide open on the tag), a tiered stand of poinsettias in
    foil pots on the left, checkout lanes on the right, a glossy tile floor. door: 0 shut, 1 open."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    # ceiling: acoustic tiles and light panels in perspective
    ink.fill(full, "#e4e2da")
    vx, vy = 540, 700
    for r in range(5):
        y0, y1 = -360 + r * 140, -300 + r * 140
        for k in range(-3, 4):
            cx = 540 + k * (380 - r * 46)
            w = 120 - r * 14
            pnl = poly([(cx - w, y0), (cx + w, y0), (cx + w * 0.95, y1), (cx - w * 0.95, y1)])
            ink.fill(pnl, "#fbfbf3")
            ink.fill(pnl, "#ffffff", a=0.7, blur=18)
            bl(pnl, 0.3)
    # back wall: pale sage, a red seasonal banner, then the front windows and doors
    ink.fill(poly([(-400, 300), (1480, 300), (1480, STORE_FLOOR), (-400, STORE_FLOOR)]), "#d9dcc8",
             shader=lin(0, 300, 0, STORE_FLOOR, ["#cfd3bd", "#e3e4d3"]))
    ink.part(poly([(-400, 300), (1480, 300), (1480, 330), (-400, 330)]), "#bfc3ad", k=0.4, shade=0.0, line_color=LINE_BG)
    ink.part(smooth([(120, 360), (960, 360), (940, 450), (540, 470), (140, 450)], corners={0, 1}), "#b8323b", k=0.6,
             shade=0.06, line_color=LINE_BG)
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.98, 0.95, 0.86, 1))
        txt = "HOLIDAY FLOWERS"
        ink.c.drawString(txt, 540 - font.measureText(txt) / 2, 432, font, p)
    # front windows either side of the doors: dusk outside
    dx0, dy0, dx1, dy1 = SLIDE
    for (a, b) in ((-400, dx0 - 30), (dx1 + 30, 1480)):
        win = poly([(a, 500), (b, 500), (b, 1000), (a, 1000)])
        ink.fill(win, "#2a3a5e", shader=lin(0, 500, 0, 1000, ["#1b2648", "#3d5583", "#8fa6c8"]))
        ink.c.save()
        ink.c.clipPath(win, doAntiAlias=True)
        ink.fill(poly([(a, 930), (b, 910), (b, 1000), (a, 1000)]), "#dfe6f2")                 # snow in the lot
        for lx in range(a + 60, b, 260):                                                    # lot lamps
            ink.fill(ellipse(lx, 620, 40, 40), "#ffcf86", a=0.7, blur=18)
            ink.line(poly([(lx, 630), (lx, 930)], closed=False), 0.5, "#141c33")
        _snow(ink, t, a, 500, b, 1000, n=20, seed=int(a) & 7, size=(1.5, 3), a=0.7)
        ink.c.restore()
        ink.line(win, 0.6, LINE_BG)
        for xm in range(int(a) + 200, int(b), 200):
            ink.line(poly([(xm, 500), (xm, 1000)], closed=False), 0.6, "#3a3d44")
    # the doorway: dark frame, outside view, two glass panels that part
    out = poly([(dx0, dy0), (dx1, dy0), (dx1, dy1), (dx0, dy1)])
    ink.fill(out, "#2a3a5e", shader=lin(0, dy0, 0, dy1, ["#18223f", "#3a507c", "#9db0d0"]))
    ink.c.save()
    ink.c.clipPath(out, doAntiAlias=True)
    ink.fill(poly([(dx0, 1040), (dx1, 1020), (dx1, dy1), (dx0, dy1)]), "#e2e8f3")
    ink.part(rrect(dx0 + 60, 960, dx0 + 260, 1050, 26), "#7b2e33", k=0.5, shade=0.1)          # a parked car
    ink.fill(ellipse(dx0 + 250, 1000, 30, 14), "#ffd9a0", a=0.8, blur=8)
    _snow(ink, t, dx0, dy0, dx1, dy1, n=28, seed=5, size=(1.5, 3.5), a=0.8)
    ink.c.restore()
    half = (dx1 - dx0) / 2
    for sgn, x0 in ((-1, dx0), (1, dx0 + half)):
        off = sgn * door * (half - 20)
        g = poly([(x0 + off, dy0), (x0 + half + off, dy0), (x0 + half + off, dy1), (x0 + off, dy1)])
        ink.fill(g, "#bfd3ea", a=0.22)
        ink.line(g, 0.9, "#4a4f58")
        ink.line(poly([(x0 + off + 30, dy0 + 40), (x0 + off + 70, dy0 + 140)], closed=False), 0.6, "#ffffff", a=0.6)
    ink.part(poly([(dx0 - 30, dy0 - 40), (dx1 + 30, dy0 - 40), (dx1 + 30, dy0), (dx0 - 30, dy0)]), "#4a4f58", k=0.6,
             shade=0.0)                                                                       # door header
    ink.fill(ellipse((dx0 + dx1) / 2, dy0 - 20, 14, 8), "#7dff9a" if door < 0.05 else "#ffb35c")  # sensor light
    # checkout lanes, right: conveyor, register screen, lane light (soft, out of focus)
    for k, lx in enumerate((860, 1160)):
        ink.part(poly([(lx - 90, 900), (lx + 70, 900), (lx + 70, STORE_FLOOR), (lx - 90, STORE_FLOOR)]), "#8b8f98", k=0.5,
                 shade=0.08, line_color=LINE_BG)
        ink.part(poly([(lx - 100, 880), (lx + 80, 880), (lx + 80, 904), (lx - 100, 904)]), "#2c2d33", k=0.5, shade=0.0)
        ink.part(rrect(lx + 10, 790, lx + 70, 850, 6), "#26272d", k=0.5, shade=0.0)
        ink.fill(rrect(lx + 18, 798, lx + 62, 842, 4), "#7fd0ff", a=0.9)
        ink.line(poly([(lx - 60, 900), (lx - 60, 640)], closed=False), 0.7, "#55585f")
        ink.part(rrect(lx - 86, 600, lx - 34, 650, 10), "#f2f2f2", k=0.5, shade=0.05)
        ink.fill(ellipse(lx - 60, 625, 50, 50), "#fff5c8", a=0.5, blur=20)
        for j in range(4):                                                                   # candy rack
            ink.fill(rrect(lx - 150, 940 + j * 50, lx - 96, 980 + j * 50, 4),
                     ["#e8564b", "#f2c14e", "#4b8fe8", "#7bd36b"][(j + k) % 4], a=0.85)
    # floor: glossy white tiles, perspective joints, reflections of the panels
    fl = poly([(-400, STORE_FLOOR), (1480, STORE_FLOOR), (1480, 2400), (-400, 2400)])
    ink.fill(fl, "#e9e7df", shader=lin(0, STORE_FLOOR, 0, 1920, ["#d6d4ca", "#f1efe8"]))
    for i in range(-14, 15):
        x0 = 540 + i * 160
        ink.line(poly([(vx + (x0 - vx) * (STORE_FLOOR - vy) / (2400 - vy), STORE_FLOOR), (x0, 2400)], closed=False), 0.25,
                 "#c4c1b6")
    for j in range(8):
        yy = STORE_FLOOR + (j + 1) ** 1.7 * 22
        ink.line(poly([(-400, yy), (1480, yy)], closed=False), 0.25, "#c4c1b6")
    ink.fill(poly([(dx0 + 20, STORE_FLOOR), (dx1 - 20, STORE_FLOOR), (dx1 + 160, 1750), (dx0 - 160, 1750)]), "#ffffff",
             a=0.25, blur=30)                                                                # door light on the tiles
    ink.part(poly([(dx0 - 10, STORE_FLOOR + 4), (dx1 + 10, STORE_FLOOR + 4), (dx1 + 60, 1290), (dx0 - 60, 1290)]),
             "#3d4047", k=0.4, shade=0.0, line_color=LINE_BG)                                # entry mat
    # the poinsettia stand, left: three green-skirted tiers stepping back
    for tier, (ty, x0, x1, n) in enumerate(((930, -360, 300, 5), (1060, -380, 360, 5), (1190, -400, 420, 6))):
        ink.part(poly([(x0, ty), (x1, ty), (x1 + 10, ty + 140), (x0 - 10, ty + 140)]), "#2d5a3a", k=0.6, shade=0.06,
                 line_color=LINE_BG)
        for k in range(1, 9):
            xk = x0 + (x1 - x0) * k / 9
            ink.line(smooth([(xk, ty + 6), (xk - 4, ty + 80), (xk + 2, ty + 136)], closed=False), 0.25, "#1f412a")
        ink.part(poly([(x0, ty - 10), (x1, ty - 10), (x1, ty + 6), (x0, ty + 6)]), "#e9e2cf", k=0.4, shade=0.0,
                 line_color=LINE_BG)
        for k in range(n):
            px = x0 + 50 + (x1 - x0 - 100) * k / max(1, n - 1)
            if tier == 2 and k == n - 1:
                continue                         # the gap mom took hers from
            poinsettia(ink, px, ty - 6, 0.78 + 0.08 * tier, foil=["#c9a640", "#b8323b", "#c9a640"][(k + tier) % 3],
                       seed=tier * 10 + k)
    # price sign on a stake
    ink.part(rrect(330, 1080, 470, 1160, 8), "#fdfbf3", k=0.6, shade=0.04)
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.72, 0.12, 0.14, 1))
        ink.c.drawString("$12.99", 344, 1134, font, p)


def grocery_light(ink, t=0.0, door=0.0):
    """Cool-white fluorescent wash from overhead, cold dusk light through the doors (stronger when they part),
    falloff at the edges, a cool-to-warm multiply."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffffff", a=0.0, shader=radial(540, -100, 1400, [("#f4fbff", 0.16), ("#f4fbff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    dx0, dy0, dx1, dy1 = SLIDE
    ink.fill(poly([(dx0, 600), (dx1, 600), (dx1 + 420, 1920), (dx0 - 420, 1920)]), "#8fb4ee", a=0.10 + 0.22 * door,
             blur=40, mode=skia.BlendMode.kScreen)
    if door > 0:
        _snow(ink, t, dx0 - 200 * door, 700, dx1 + 200 * door, 1700, n=int(40 * door), seed=31, size=(3, 6),
              speed=(120, 220), a=0.8 * door)
    ink.fill(full, "#000000", a=0.0, shader=radial(560, 960, 1150, [("#000000", 0.0), ("#1a2030", 0.5)], [0.4, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffe9e0", "#f4f1ea", "#dfe6f6"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ library study room at 3:40 am (Dec 6, toon_allnighter)

DESK_Y = 1320
LAMP_AT = (560, DESK_Y + 10)          # banker's lamp base on the table


def study_room(ink, t=0.0, font=None):
    """A campus library study room in the middle of the night: dark wood panelling, two tall black windows with a
    far campus lamp and light snow, a wall clock at 3:40, bookshelves, and through the glass door on the right the
    hallway with a vending machine glowing at its end."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#4a5a52", shader=lin(0, -400, 0, DESK_Y, ["#2e3a36", "#4f6058", "#3f4d47"], [0, 0.6, 1]))
    ink.fill(poly([(-400, 840), (1480, 840), (1480, DESK_Y + 40), (-400, DESK_Y + 40)]), "#4a2f22",
             shader=lin(0, 840, 0, DESK_Y, ["#5a3a28", "#3e271c"]))                       # panelling
    for x in range(-380, 1480, 170):
        bl(rrect(x + 14, 870, x + 150, DESK_Y + 20, 6), 0.35)
    ink.part(poly([(-400, 826), (1480, 826), (1480, 848), (-400, 848)]), "#6b4630", k=0.5, shade=0.0, line_color=LINE_BG)
    # two tall windows, night
    for wx in (-60, 640):
        win = smooth([(wx, 800), (wx, 300), (wx + 60, 200), (wx + 160, 170), (wx + 260, 200), (wx + 320, 300),
                      (wx + 320, 800)], corners={0, 6})
        ink.part(win, "#e9e1cf", k=0.7, shade=0.0, line_color=LINE_BG)
        glass = moved(xf_scale(win, wx + 160, 500, 0.86, 0.94), 0, 10)
        ink.fill(glass, "#0e1426", shader=lin(0, 170, 0, 800, ["#070b18", "#141d38", "#1f2a48"]))
        ink.c.save()
        ink.c.clipPath(glass, doAntiAlias=True)
        ink.fill(ellipse(wx + 220, 560, 26, 26), "#ffcf86", a=0.8, blur=10)
        ink.fill(ellipse(wx + 220, 560, 70, 70), "#ffcf86", a=0.25, blur=26)
        ink.fill(poly([(wx, 740), (wx + 320, 720), (wx + 320, 800), (wx, 800)]), "#1c2540")
        _snow(ink, t, wx, 170, wx + 320, 800, n=16, seed=wx & 15, size=(1.2, 2.6), speed=(30, 60), a=0.55)
        ink.c.restore()
        ink.line(poly([(wx + 160, 190), (wx + 160, 800)], closed=False), 0.9, "#e9e1cf")
        ink.line(poly([(wx + 20, 480), (wx + 300, 480)], closed=False), 0.9, "#e9e1cf")
    # wall clock between them: 3:40
    cx, cy = 450, 470
    ink.part(ellipse(cx, cy, 78, 78), "#f6f2e6", k=0.8, shade=0.05)
    ink.line(ellipse(cx, cy, 70, 70), 0.4, "#9a9586")
    for i in range(12):
        a = math.radians(i * 30)
        ink.line(poly([(cx + 58 * math.sin(a), cy - 58 * math.cos(a)), (cx + 66 * math.sin(a), cy - 66 * math.cos(a))],
                      closed=False), 0.5)
    hm = math.radians((3 + 40 / 60) * 30)
    mm = math.radians(40 * 6 + t * 0.1)
    ink.line(poly([(cx, cy), (cx + 36 * math.sin(hm), cy - 36 * math.cos(hm))], closed=False), 1.2)
    ink.line(poly([(cx, cy), (cx + 56 * math.sin(mm), cy - 56 * math.cos(mm))], closed=False), 0.8)
    ink.fill(ellipse(cx, cy, 5, 5), INK)
    # bookshelf, far left, and the glass door with the hallway, right
    ink.part(poly([(-400, 220), (-80, 220), (-80, DESK_Y + 40), (-400, DESK_Y + 40)]), "#3b2519", k=0.6, shade=0.0,
             line_color=LINE_BG)
    rng = np.random.default_rng(8)
    for sy in (300, 480, 660, 840, 1020, 1200):
        ink.fill(poly([(-400, sy), (-80, sy), (-80, sy + 14), (-400, sy + 14)]), "#2a1a12")
        x = -390
        while x < -100:
            w = rng.uniform(16, 30)
            h = rng.uniform(110, 160)
            ink.fill(poly([(x, sy), (x + w, sy), (x + w, sy - h), (x, sy - h)]),
                     ["#6b2d2d", "#2d4a6b", "#5f5a2a", "#3d5a3a", "#7a5a3a"][int(rng.integers(5))], a=0.85)
            x += w + 2
    gx0, gx1 = 980, 1480
    ink.part(poly([(gx0 - 20, 200), (gx1, 200), (gx1, DESK_Y + 40), (gx0 - 20, DESK_Y + 40)]), "#3a2a20", k=0.6,
             shade=0.0, line_color=LINE_BG)
    hall = poly([(gx0, 230), (gx1, 230), (gx1, DESK_Y + 40), (gx0, DESK_Y + 40)])
    ink.fill(hall, "#1a2226", shader=lin(gx0, 0, gx1, 0, ["#141b1f", "#233036"]))
    ink.c.save()
    ink.c.clipPath(hall, doAntiAlias=True)
    ink.fill(poly([(gx0, 1000), (gx1, 960), (gx1, 1400), (gx0, 1400)]), "#20292c")          # hallway floor
    vm = rrect(1150, 640, 1290, 990, 8)                                                       # the vending machine
    ink.fill(vm, "#1d1f24")
    ink.fill(rrect(1166, 660, 1250, 940, 4), "#bff0ff", a=0.85)
    for j in range(6):
        ink.line(poly([(1170, 690 + j * 42), (1246, 690 + j * 42)], closed=False), 0.4, "#5b8fa8")
    ink.fill(ellipse(1220, 820, 260, 300), "#9fe6ff", a=0.35, blur=50)
    ink.fill(poly([(1120, 1000), (1320, 980), (1420, 1300), (1040, 1320)]), "#9fe6ff", a=0.12, blur=30)
    ink.c.restore()
    ink.fill(hall, "#c9e4ee", a=0.10)
    ink.line(poly([(gx0 + 40, 300), (gx0 + 120, 520)], closed=False), 0.6, "#ffffff", a=0.35)
    ink.part(rrect(gx0 + 30, 760, gx0 + 46, 860, 6), "#c9a24a", k=0.4, shade=0.2)               # door handle


def xf_scale(path, cx, cy, sx, sy):
    m = skia.Matrix()
    m.setScale(sx, sy, cx, cy)
    q = skia.Path(path)
    q.transform(m)
    return q


def banker_lamp(ink, x, y, on=1.0):
    """A brass banker's lamp with a green glass shade; (x, y) is its base on the table."""
    ink.part(ellipse(x, y, 90, 22), "#b08a3c", k=0.6, shade=0.15, hi=0.08)
    ink.part(poly([(x - 10, y - 10), (x + 10, y - 10), (x + 10, y - 150), (x - 10, y - 150)]), "#b08a3c", k=0.5,
             shade=0.15)
    shade = smooth([(x - 120, y - 120), (x - 96, y - 180), (x + 96, y - 180), (x + 120, y - 120)], corners={0, 3})
    ink.part(shade, "#1f6b45", k=0.8, shade=0.08, hi=0.10)
    ink.fill(ellipse(x, y - 160, 70, 10), "#ffffff", a=0.18)
    if on > 0:
        ink.fill(poly([(x - 116, y - 120), (x + 116, y - 120), (x + 106, y - 110), (x - 106, y - 110)]), "#fff1c2",
                 a=on)
        ink.fill(ellipse(x, y - 100, 160, 40), "#ffd88a", a=0.6 * on, blur=20)
    ink.line(poly([(x + 60, y - 120), (x + 60, y - 60)], closed=False), 0.3, "#b08a3c")       # pull chain
    ink.fill(ellipse(x + 60, y - 56, 5, 5), "#b08a3c")


def study_table(ink, t=0.0, lamp=1.0, lid=1.0, laptop_x=300, font=None):
    """The table in the foreground (it hides everyone from the chest down): dark oak with grain, textbooks, the
    laptop seen from behind (lid: 1 open, 0 shut), energy drink cans, highlighters, the banker's lamp."""
    top = poly([(-400, DESK_Y), (1480, DESK_Y), (1480, 2400), (-400, 2400)])
    ink.fill(top, "#5a3a26", shader=lin(0, DESK_Y, 0, 1920, ["#6e472d", "#4a2f1f"]))
    rng = np.random.default_rng(2)
    for _ in range(26):
        y0 = rng.uniform(DESK_Y + 20, 1920)
        x0 = rng.uniform(-300, 1300)
        ink.line(smooth([(x0, y0), (x0 + 220, y0 + rng.uniform(-6, 6)), (x0 + 460, y0 + rng.uniform(-8, 8))],
                        closed=False), 0.25, "#3c2618", a=0.7)
    ink.line(poly([(-400, DESK_Y), (1480, DESK_Y)], closed=False), 0.8)
    # lamp light pooled on the table
    if lamp > 0:
        ink.fill(ellipse(LAMP_AT[0], DESK_Y + 120, 420, 160), "#ffcf86", a=0.35 * lamp, blur=60,
                 mode=skia.BlendMode.kScreen)
    # textbooks stacked at left, an open one in front of the friend
    for k, (h, cl) in enumerate(((44, "#7a1f2b"), (36, "#2a4d7a"), (52, "#d9b44a"), (40, "#3d6b4a"))):
        y1 = DESK_Y + 40 - sum((44, 36, 52, 40)[:k])
        ink.part(poly([(-120 + k * 6, y1 - h), (130 + k * 6, y1 - h), (140 + k * 6, y1), (-110 + k * 6, y1)]), cl, k=0.6,
                 shade=0.1, hi=0.05)
        ink.fill(poly([(-104 + k * 6, y1 - h + 8), (124 + k * 6, y1 - h + 8), (128 + k * 6, y1 - 6), (-100 + k * 6, y1 - 6)]),
                 "#efe8d6", a=0.0)
    ink.part(poly([(200, 1520), (640, 1500), (660, 1640), (180, 1660)]), "#f4efe2", k=0.6, shade=0.04)  # open book
    ink.line(poly([(420, 1508), (420, 1650)], closed=False), 0.4, "#b9b09a")
    for j in range(5):
        ink.line(poly([(220, 1540 + j * 20), (400, 1534 + j * 20)], closed=False), 0.2, "#8a8370")
        ink.fill(poly([(440, 1530 + j * 20), (620, 1524 + j * 20), (620, 1532 + j * 20), (440, 1538 + j * 20)]),
                 "#f6e94a", a=0.55 if j % 2 == 0 else 0.0)                                   # highlighter stripes
    ink.part(rrect(660, 1560, 820, 1584, 10), "#f6e94a", k=0.5, shade=0.1)                     # highlighter
    ink.part(rrect(660, 1560, 700, 1584, 8), "#2b2b2b", k=0.4, shade=0.0)
    # energy drink cans: one standing, one crushed on its side
    for cx, cy, crushed in ((880, DESK_Y + 70, False), (1010, DESK_Y + 110, True)):
        if crushed:
            ink.part(smooth([(cx - 60, cy - 24), (cx - 10, cy - 30), (cx + 10, cy - 14), (cx + 60, cy - 26),
                             (cx + 62, cy + 18), (cx - 58, cy + 20)]), "#2b5ad6", k=0.6, shade=0.1, hi=0.05)
        else:
            ink.part(rrect(cx - 30, cy - 130, cx + 30, cy, 10), "#2b5ad6", k=0.7, shade=0.12, hi=0.08)
            ink.fill(poly([(cx - 30, cy - 90), (cx + 30, cy - 70), (cx + 30, cy - 56), (cx - 30, cy - 76)]), "#c7f04a")
            ink.part(ellipse(cx, cy - 130, 28, 7), "#c9ccd2", k=0.4, shade=0.1)
    # the laptop, seen from behind, its screen glow spilling over the lid onto him
    lx = laptop_x
    ink.part(poly([(lx - 150, DESK_Y + 30), (lx + 150, DESK_Y + 30), (lx + 170, DESK_Y + 60), (lx - 170, DESK_Y + 60)]),
             "#8d9199", k=0.6, shade=0.1)                                                     # base
    if lid > 0.02:
        lh = 200 * lid
        lidp = poly([(lx - 148, DESK_Y + 32 - lh), (lx + 148, DESK_Y + 32 - lh), (lx + 150, DESK_Y + 34),
                     (lx - 150, DESK_Y + 34)])
        ink.part(lidp, "#aab0b9", k=0.8, shade=0.06, hi=0.06)
        ink.part(ellipse(lx, DESK_Y + 32 - lh * 0.55, 22 * lid + 4, 22 * lid + 4), "#d8dce2", k=0.4, shade=0.0)
        ink.part(rrect(lx + 60, DESK_Y + 32 - lh * 0.8, lx + 120, DESK_Y + 32 - lh * 0.8 + 40 * lid, 6), "#e86a4b",
                 k=0.4, shade=0.0)                                                             # a sticker
    # banker's lamp, center
    banker_lamp(ink, LAMP_AT[0], LAMP_AT[1], lamp)


def study_light(ink, t=0.0, lamp=1.0, screen=1.0, laptop_x=300):
    """After everything: the lamp's warm pool, the laptop's cold glow on the friend's face (a slow flicker as he
    scrolls), the vending machine's cyan from the right, then darkness. With the lamp and screen off only the
    vending machine is left."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(LAMP_AT[0], LAMP_AT[1] - 120, 650,
                                                   [("#ffcf8a", 0.30 * lamp), ("#ffcf8a", 0.0)]), mode=skia.BlendMode.kScreen)
    fl = 0.85 + 0.15 * math.sin(t * 7.0) * math.sin(t * 2.3)
    ink.fill(full, "#9fd2ff", a=0.0, shader=radial(laptop_x, DESK_Y - 260, 380,
                                                   [("#a9d8ff", 0.30 * screen * fl), ("#a9d8ff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#9fe6ff", a=0.0, shader=radial(1300, 820, 700, [("#9fe6ff", 0.10), ("#9fe6ff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    dark = 0.55 + 0.30 * (1 - lamp)
    ink.fill(full, "#000000", a=0.0, shader=radial(LAMP_AT[0], 1000, 1000, [("#000000", 0.0), ("#05070f", dark)],
                                                   [0.25 if lamp > 0.5 else 0.0, 1.0]))
    if lamp < 1:
        ink.fill(full, "#04060c", a=0.62 * (1 - lamp))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffe2c4", "#f2e6da", "#cfe6ef"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ Mistletoe (Dec 7): an apartment hallway, holiday party

PARTY_DOOR = (150, 250, 600, 1180)        # the doorway into the party room (x0, y0, x1, y1)
STAIR_WIN = (800, 270, 1040, 690)         # frosted window to the stairwell, cold light
MISTLE_AT = (390, 252)                    # where the ribbon hangs from the top of the door frame
HALL_FLOOR = 1180
BULB_COLS = ["#ffcf6b", "#ff6b5e", "#7fe0a0", "#7fb8ff", "#ffcf6b", "#ff9f5e"]


def _bulbs_on(t, i):
    """String lights around the doorway: a slow chase, two out of three on at any time."""
    return 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t * 1.6 - i * 0.9))


def mistletoe(ink, x, y, t=0.0, s=1.0):
    """A sprig hanging on a red ribbon from (x, y): paired leathery leaves, white berries, a bow on top."""
    sw = 4 * math.sin(t * 1.3)                    # a slow swing in the draught from the stairwell
    c = ink.c
    c.save()
    c.translate(x, y)
    c.rotate(sw)
    c.scale(s, s)
    ink.line(poly([(0, 0), (0, 120)], closed=False), 1.0, "#b8232f")
    for sgn in (-1, 1):                                                   # the bow
        ink.part(smooth([(0, 120), (sgn * 34, 100), (sgn * 40, 128), (0, 130)]), "#c42a36", k=0.6, shade=0.1)
    ink.part(poly([(-6, 126), (-16, 168), (-4, 164)]), "#c42a36", k=0.5, shade=0.0)
    ink.part(poly([(6, 126), (16, 170), (4, 166)]), "#c42a36", k=0.5, shade=0.0)
    for k, (ang, ln) in enumerate(((-58, 110), (-22, 130), (14, 128), (52, 108), (90, 96), (-95, 92))):
        a = math.radians(ang + 90)
        ex, ey = 110 * 0 + ln * math.cos(a) * 0.9, 130 + ln * math.sin(a) * 0.9
        ink.line(smooth([(0, 132), (ex * 0.5, 132 + (ey - 132) * 0.55 + 6), (ex, ey)], closed=False), 0.55, "#7d8a44")
        for sgn in (-1, 1):                                               # a pair of long leaves at each tip
            la = a + sgn * 0.5
            lx, ly = ex + 46 * math.cos(la), ey + 46 * math.sin(la)
            mx, my = (ex + lx) / 2, (ey + ly) / 2
            nx, ny = -(ly - ey) / 46 * 13, (lx - ex) / 46 * 13
            ink.part(smooth([(ex, ey), (mx + nx, my + ny), (lx, ly), (mx - nx, my - ny)], corners={0, 2}),
                     "#8a9b4a", k=0.55, shade=0.12, hi=0.06)
        for j in range(3):                                                # berries in the fork
            bx = ex * 0.85 + (j - 1) * 9
            by = ey * 0.85 + 132 * 0.15 + (j % 2) * 8
            ink.part(ellipse(bx, by, 8, 8), "#f4f1e2", k=0.45, shade=0.15, hi=0.2)
    c.restore()


def party_hall(ink, t=0.0, door=0.0):
    """An apartment hallway during a holiday party: the open doorway into the party room on the left (warm light,
    blurred guests, a tree), string lights chasing around its frame, the mistletoe on a ribbon at the top of the
    frame, coats piled on hooks, and a frosted window to the stairwell on the right letting in cold blue light.
    door 0..1 swings the party door shut."""
    bl = lambda p, k=0.55: ink.line(p, k, LINE_BG)
    F = HALL_FLOOR
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(poly([(-400, -400), (1480, -400), (1480, F), (-400, F)]), "#7d8f8c",
             shader=lin(0, 0, 1080, 0, ["#8b8a76", "#7f8f8a", "#6b7f86"], [0, 0.5, 1]))
    for i in range(-6, 24):                                               # faint damask stripes
        x = i * 58
        ink.fill(poly([(x, -400), (x + 4, -400), (x + 4, F), (x, F)]), "#5f6f6c", a=0.35)
    ink.fill(poly([(-400, F - 120), (1480, F - 120), (1480, F), (-400, F)]), "#e9e2d2")     # baseboard band
    ink.part(poly([(-400, F - 128), (1480, F - 128), (1480, F - 112), (-400, F - 112)]), "#f3eddf", k=0.4, shade=0.0,
             line_color=LINE_BG)
    # floor: worn hardwood in perspective
    ink.fill(poly([(-400, F), (1480, F), (1480, 2400), (-400, 2400)]), "#8a5f40",
             shader=lin(0, F, 0, 1920, ["#6f4a31", "#9c6c48"]))
    vx, vy = 540, 600
    for i in range(-12, 13):
        x0 = 540 + i * 120
        ink.line(poly([(vx + (x0 - vx) * (F - vy) / (2400 - vy), F), (x0, 2400)], closed=False), 0.3, "#5a3a26")
    ink.fill(poly([(-400, F), (1480, F), (1480, F + 14), (-400, F + 14)]), "#4a3324")
    # the party room through the doorway
    x0, y0, x1, y1 = PARTY_DOOR
    ink.part(poly([(x0 - 30, y0 - 30), (x1 + 30, y0 - 30), (x1 + 30, y1), (x0 - 30, y1)]), "#efe8d8", k=0.6, shade=0.0,
             line_color=LINE_BG)
    room = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    ink.fill(room, "#c98a4a", shader=lin(0, y0, 0, y1, ["#8a5a32", "#e0a45c", "#b27840"], [0, 0.55, 1]))
    c = ink.c
    c.save()
    c.clipPath(room, doAntiAlias=True)
    ink.fill(ellipse(x0 + 120, y0 + 380, 160, 220), "#ffd89a", a=0.55, blur=40)          # a lamp in the room
    tx = x1 - 110                                                                      # a tree, soft and far
    ink.fill(smooth([(tx, y0 + 260), (tx + 90, y1 - 200), (tx - 90, y1 - 200)]), "#2f5a3d", a=0.85, blur=6)
    for k in range(9):
        ink.fill(ellipse(tx - 60 + (k * 37) % 120, y0 + 380 + (k * 53) % 360, 9, 9), BULB_COLS[k % 6], a=0.9, blur=4)
    for k, (gx, gh, gc) in enumerate(((x0 + 70, 520, "#3a2b30"), (x0 + 200, 560, "#2c3346"), (x0 + 330, 500, "#43302a"))):
        bob = 6 * math.sin(t * 1.1 + k * 2)                                           # guests, out of focus
        ink.fill(ellipse(gx, y1 - gh + 60 + bob, 44, 54), gc, a=0.75, blur=12)
        ink.fill(smooth([(gx - 80, y1), (gx - 70, y1 - gh + 160), (gx, y1 - gh + 110), (gx + 70, y1 - gh + 160),
                         (gx + 80, y1)]), gc, a=0.7, blur=12)
    ink.fill(room, "#ffcf8a", a=0.12)
    c.restore()
    ink.line(room, 0.8, LINE_BG)
    # the door itself, hinged on the left jamb: a sliver flat to the room when open, across the opening when shut
    w = (x1 - x0) * max(0.03, door)
    dpoly = poly([(x0, y0 + 4), (x0 + w, y0 + 4 + 18 * (1 - door)), (x0 + w, y1 - 18 * (1 - door)), (x0, y1)])
    ink.part(dpoly, "#e6dfcf", k=0.8, shade=0.06, line_color=LINE_BG)
    if door > 0.3:
        for (a0, b0, a1, b1) in ((0.12, 60, 0.88, 420), (0.12, 470, 0.88, 860)):
            bl(rrect(x0 + w * a0, y0 + b0, x0 + w * a1, y0 + b1, 6), 0.4)
        ink.part(ellipse(x0 + w - 40, y0 + 500, 13, 13), "#c9a24a", k=0.5, shade=0.2, hi=0.1)
    # string lights stapled around the frame
    pts = [(x0 - 24, y1 - 40 - k * 80) for k in range(11)] + [(x0 + k * 82, y0 - 26) for k in range(6)] + \
          [(x1 + 24, y0 + 40 + k * 80) for k in range(11)]
    ink.line(smooth([(x0 - 24, y1 - 40), (x0 - 24, y0 - 26), (x1 + 24, y0 - 26), (x1 + 24, y1 - 40)], closed=False),
             0.35, "#2a3a2a")
    for i, (bx, by) in enumerate(pts):
        on = _bulbs_on(t, i)
        colr = BULB_COLS[i % 6]
        ink.fill(ellipse(bx, by, 22, 22), colr, a=0.35 * on, blur=10)
        ink.part(ellipse(bx, by + 6, 7, 10), mix("#5a5a5a", colr, on), k=0.35, shade=0.0)
    # coat hooks between the doorway and the window, coats piled on them
    ink.part(poly([(660, 560), (1060, 560), (1060, 588), (660, 588)]), "#6e4a30", k=0.5, shade=0.1, line_color=LINE_BG)
    for k, (cx_, colr) in enumerate(((710, "#2f3b55"), (800, "#7a2e2e"), (890, "#4a4f3a"), (975, "#2a2a30"))):
        ink.part(smooth([(cx_, 596), (cx_ - 70, 640), (cx_ - 84, 820), (cx_ - 60, 940), (cx_ + 60, 940), (cx_ + 84, 820),
                         (cx_ + 70, 640)]), colr, k=0.7, shade=0.1, hi=0.03)
        ink.line(smooth([(cx_ - 20, 610), (cx_ + 4, 760), (cx_ - 8, 930)], closed=False), 0.35, shade_of(colr, 0.6))
    ink.part(smooth([(860, 600), (842, 680), (850, 900), (880, 912), (892, 680)]), "#e0b23e", k=0.6, shade=0.1)  # scarf
    # the stairwell window, frosted, cold light behind it
    a0, b0, a1, b1 = STAIR_WIN
    ink.part(poly([(a0 - 18, b0 - 18), (a1 + 18, b0 - 18), (a1 + 18, b1 + 18), (a0 - 18, b1 + 18)]), "#efe8d8", k=0.5,
             shade=0.0, line_color=LINE_BG)
    win = poly([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
    ink.fill(win, "#bcd6f2", shader=lin(0, b0, 0, b1, ["#e3f0ff", "#9fbfe6", "#7898c8"]))
    ink.line(poly([((a0 + a1) / 2, b0), ((a0 + a1) / 2, b1)], closed=False), 1.0, "#efe8d8")
    ink.line(poly([(a0, (b0 + b1) / 2), (a1, (b0 + b1) / 2)], closed=False), 1.0, "#efe8d8")
    ink.line(win, 0.6, LINE_BG)
    # mistletoe on its ribbon from the top of the frame
    mistletoe(ink, MISTLE_AT[0], MISTLE_AT[1], t)


def party_table(ink, x, y, t=0.0):
    """A folding table along the right wall with the party's drinks: red cups, a punch bowl, a bowl of chips, a
    tub of ice with bottles. (x, y) is the middle of the near edge of the top."""
    ink.part(poly([(x - 300, y - 40), (x + 330, y - 40), (x + 330, y), (x - 300, y)]), "#d9d2c2", k=0.8, shade=0.06,
             hi=0.04)                                                             # tabletop
    cloth = poly([(x - 310, y - 6), (x + 340, y - 6), (x + 340, y + 760), (x - 310, y + 760)])
    ink.part(cloth, "#9e2a33", k=0.9, shade=0.06, hi=0.03)                       # a red cloth to the floor
    for k in range(-5, 7):
        ink.line(smooth([(x + k * 54, y + 10), (x + k * 54 + 8, y + 380), (x + k * 54 - 4, y + 750)], closed=False),
                 0.3, "#7a1d26")
    ink.part(poly([(x - 310, y - 6), (x + 340, y - 6), (x + 340, y + 40), (x - 310, y + 40)]), "#f2ead8", k=0.5,
             shade=0.0)                                                          # white trim with a snowflake print
    for k in range(-5, 7):
        ink.line(poly([(x + k * 54 - 8, y + 17), (x + k * 54 + 8, y + 17)], closed=False), 0.4, "#9e2a33")
    # punch bowl
    ink.part(smooth([(x - 230, y - 60), (x - 70, y - 60), (x - 90, y + 4), (x - 210, y + 4)], corners={0, 1}),
             "#e9f2f4", k=0.7, shade=0.08, hi=0.15)
    ink.fill(ellipse(x - 150, y - 60, 80, 14), "#c8324a")
    ink.line(smooth([(x - 120, y - 64), (x - 96, y - 150), (x - 80, y - 150)], closed=False), 0.8, "#8a8d94")  # ladle
    for k in range(4):                                                            # red cups, a stack and singles
        cx_ = x - 20 + k * 70
        ink.part(poly([(cx_ - 24, y - 92), (cx_ + 24, y - 92), (cx_ + 18, y - 4), (cx_ - 18, y - 4)]), "#d22f3c",
                 k=0.6, shade=0.1, hi=0.08)
        ink.fill(ellipse(cx_, y - 92, 24, 5), "#f2ece2")
    ink.part(smooth([(x + 250, y - 40), (x + 260, y - 80), (x + 330, y - 84), (x + 340, y - 40)]), "#e9a63a", k=0.5,
             shade=0.1)                                                           # a bowl of chips at the end


def party_light(ink, t=0.0, door=0.0):
    """After everything: the party's warm light spilling out of the doorway across the floor and the left side of
    everyone (gone when the door shuts), the string lights' coloured glow, the stairwell's cold blue from the right,
    then darkness at the edges."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    x0, y0, x1, y1 = PARTY_DOOR
    warm = 1.0 - door
    ink.fill(full, "#ffd59a", a=0.0, shader=radial((x0 + x1) / 2, y1 - 200, 900,
                                                   [("#ffc983", 0.34 * warm), ("#ffc983", 0.0)]), mode=skia.BlendMode.kScreen)
    ink.fill(poly([(x0, y1), (x1, y1), (x1 + 260, 1920), (x0 - 200, 1920)]), "#ffcf8a", a=0.20 * warm, blur=24,
             mode=skia.BlendMode.kScreen)
    pulse = 0.5 + 0.5 * math.sin(t * 1.6)
    ink.fill(full, "#ff8a6b", a=0.0, shader=radial(x0, y0 + 200, 420, [("#ff7a6b", 0.08 + 0.05 * pulse), ("#ff7a6b", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#7fe0a0", a=0.0, shader=radial(x1, y0 + 300, 420, [("#7fe0a0", 0.10 - 0.04 * pulse), ("#7fe0a0", 0.0)]),
             mode=skia.BlendMode.kScreen)
    a0, b0, a1, b1 = STAIR_WIN
    ink.fill(full, "#9fc0ff", a=0.0, shader=radial((a0 + a1) / 2, (b0 + b1) / 2 + 200, 820,
                                                   [("#9fc0ff", 0.22 + 0.08 * door), ("#9fc0ff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    dark = 0.50 + 0.25 * door
    ink.fill(full, "#000000", a=0.0, shader=radial(500, 950, 1150, [("#000000", 0.0), ("#0a0c18", dark)], [0.3, 1.0]))
    if door > 0:
        ink.fill(full, "#060a18", a=0.38 * door)
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, [mix("#ffe0bf", "#c9d6f0", door), "#f2e8e0", "#cad8f0"],
                                         [0.0, 0.5, 1.0]), mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ Santa's Red Suit (Dec 7): the mall Santa line

SANTA_AT = (540, 905)                     # Santa's lap on the throne, far back on the stage
MALL_FLOOR = 1030


def flash_level(t, tag_at=None):
    """The photographer's flash at the throne: a pop every ~3.4 s (the light that moves), and the big one in the tag."""
    v = 0.0
    ph = (t + 1.3) % 3.4
    if ph < 0.18:
        v = 0.55 * (1 - ph / 0.18)
    if tag_at is not None and t >= tag_at:
        u = t - tag_at
        v = max(v, 1.0 * max(0.0, 1 - u / 0.35))
    return v


def santa_far(ink, x, y, t=0.0, wave=0.0):
    """A mall Santa on his throne, small and far: red suit, white fur trim and beard, black belt and boots. A costume
    drawn from scratch, no character art. wave 0..1 raises his right glove."""
    ink.part(smooth([(x - 70, y + 20), (x - 80, y - 120), (x - 40, y - 190), (x + 40, y - 190), (x + 80, y - 120),
                     (x + 70, y + 20)]), "#7a1e28", k=0.6, shade=0.05)                          # throne back
    ink.part(rrect(x - 84, y - 10, x + 84, y + 40, 10), "#c9a24a", k=0.5, shade=0.1)              # gold seat
    ink.part(smooth([(x - 48, y - 4), (x - 52, y - 92), (x, y - 108), (x + 52, y - 92), (x + 48, y - 4)]), "#c8262f",
             k=0.55, shade=0.08)                                                                  # coat
    ink.fill(rrect(x - 50, y - 46, x + 50, y - 34, 3), "#1b1b1f")                                  # belt
    ink.fill(rrect(x - 8, y - 48, x + 8, y - 32, 2), "#d8b24a")
    for sgn in (-1, 1):
        ink.part(poly([(x + sgn * 10, y), (x + sgn * 38, y), (x + sgn * 36, y + 56), (x + sgn * 12, y + 56)]),
                 "#c8262f", k=0.5, shade=0.08)                                                    # legs
        ink.part(rrect(x + sgn * 6 - (14 if sgn < 0 else 0), y + 52, x + sgn * 6 + (14 if sgn > 0 else 0) + sgn * 28,
                       y + 72, 6), "#1b1b1f", k=0.4, shade=0.1)                                   # boots
    ink.part(ellipse(x, y - 128, 24, 24), "#f1c9a8", k=0.5, shade=0.1)                           # face
    ink.part(smooth([(x - 28, y - 126), (x - 30, y - 90), (x, y - 66), (x + 30, y - 90), (x + 28, y - 126),
                     (x, y - 112)]), "#f6f4ee", k=0.5, shade=0.08)                               # beard
    ink.part(smooth([(x - 28, y - 140), (x - 10, y - 176), (x + 34, y - 168), (x + 46, y - 140)]), "#c8262f", k=0.5,
             shade=0.05)                                                                          # hat
    ink.part(rrect(x - 30, y - 148, x + 30, y - 136, 5), "#f6f4ee", k=0.4, shade=0.0)
    ink.part(ellipse(x + 48, y - 140, 8, 8), "#f6f4ee", k=0.4, shade=0.0)
    ink.fill(rrect(x - 50, y - 10, x + 50, y - 2, 3), "#f6f4ee")                                  # coat hem trim
    # arms: left glove on his knee, right one lifts to wave
    ink.line(smooth([(x + 46, y - 84), (x + 60, y - 40), (x + 38, y - 12)], closed=False), 2.6, "#c8262f")
    ink.fill(ellipse(x + 36, y - 10, 9, 8), "#f6f4ee")
    wy = y - 40 - 100 * wave
    wx = x - 60 + 6 * math.sin(t * 14) * wave
    ink.line(smooth([(x - 46, y - 84), (x - 66, y - 70 - 40 * wave), (wx, wy)], closed=False), 2.6, "#c8262f")
    ink.fill(ellipse(wx, wy - 4, 9, 9), "#f6f4ee")


def mall_concourse(ink, t=0.0, flash=0.0, wave=0.0):
    """A mall at dusk: skylights going dark overhead, dark glass storefronts on two levels, a big ornament tree, and
    at the back a fake-snow stage with Santa's throne behind a velvet-rope line. A small photo booth light stand next
    to the throne fires the flash."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    F = MALL_FLOOR
    ink.fill(poly([(-400, -400), (1480, -400), (1480, F), (-400, F)]), "#4b4a5c",
             shader=lin(0, -400, 0, F, ["#1d2340", "#3a3f5e", "#57546a"], [0, 0.45, 1]))
    # the skylight: a long glass vault, dusk outside
    for k in range(-3, 9):
        x0 = k * 150
        ink.fill(poly([(x0, -100), (x0 + 140, -100), (x0 + 130, 120), (x0 + 10, 120)]), "#3a4c86",
                 shader=lin(0, -100, 0, 120, ["#1c2a5a", "#5a5f9a", "#c98a7a"]))
    ink.fill(poly([(-400, 120), (1480, 120), (1480, 140), (-400, 140)]), "#2a2a36")
    # upper level: storefronts behind a glass rail
    for k in range(-2, 8):
        x0 = k * 200 - 60
        ink.fill(rrect(x0 + 10, 170, x0 + 190, 360, 4), "#1e2230")
        ink.fill(rrect(x0 + 24, 200, x0 + 176, 350, 3), ["#f2d39a", "#a8d0f2", "#f2a6a6", "#c8f2b0"][k % 4], a=0.35)
        ink.fill(rrect(x0 + 40, 176, x0 + 160, 196, 3), "#f6efe0", a=0.75)                       # shop sign, no names
    ink.fill(poly([(-400, 360), (1480, 360), (1480, 400), (-400, 400)]), "#d8d4cc")
    ink.fill(poly([(-400, 400), (1480, 400), (1480, 440), (-400, 440)]), "#9fb8c8", a=0.35)
    # ground level storefronts, dark glass with warm displays
    for k in range(-2, 8):
        x0 = k * 220 - 80
        ink.fill(rrect(x0 + 10, 470, x0 + 210, F - 10, 4), "#232637")
        ink.fill(rrect(x0 + 26, 500, x0 + 194, F - 30, 3), ["#e8c48a", "#9ec4e8", "#e89e9e", "#b8e0a0"][(k + 1) % 4],
                 a=0.22)
        ink.fill(rrect(x0 + 50, 478, x0 + 170, 494, 3), "#f6efe0", a=0.6)
    # polished floor
    ink.fill(poly([(-400, F), (1480, F), (1480, 2400), (-400, 2400)]), "#cfc6b8",
             shader=lin(0, F, 0, 1920, ["#a9a294", "#ddd4c4"]))
    for i in range(-10, 11):
        ink.line(poly([(540 + (i * 160) * 0.25, F), (540 + i * 160, 2400)], closed=False), 0.25, "#9c9486")
    for j, yy in enumerate((1080, 1170, 1300, 1480, 1720)):
        ink.line(poly([(-400, yy), (1480, yy)], closed=False), 0.25, "#9c9486")
    # the big ornament tree, left back
    tx, ty = 130, 980
    ink.part(smooth([(tx, ty - 760), (tx + 230, ty), (tx - 230, ty)]), "#2b5a3e", k=0.8, shade=0.08)
    for k in range(22):
        ox = tx + ((k * 97) % 360 - 180) * (0.2 + 0.8 * ((k * 41) % 100) / 100)
        oy = ty - 60 - ((k * 61) % 640)
        if abs(ox - tx) < (ty - oy) * 0.28:
            ink.part(ellipse(ox, oy, 13, 13), ["#c8262f", "#e0b54a", "#f2f0e8", "#3a6ec8"][k % 4], k=0.35, shade=0.15,
                     hi=0.25)
    ink.part(poly([(tx - 30, ty), (tx + 30, ty), (tx + 30, ty + 40), (tx - 30, ty + 40)]), "#6b4428", k=0.5, shade=0.1)
    # the stage: fake snow, a backdrop of candy-striped arches, the throne
    sx = SANTA_AT[0]
    ink.part(smooth([(sx - 300, F + 30), (sx - 290, F - 30), (sx - 120, F - 50), (sx + 120, F - 48), (sx + 290, F - 30),
                     (sx + 300, F + 30)]), "#f4f6fb", k=0.6, shade=0.06, hi=0.05)
    ink.part(smooth([(sx - 260, F - 40), (sx - 250, 650), (sx, 560), (sx + 250, 650), (sx + 260, F - 40)],
                    corners={0, 4}), "#2a4a8a", k=0.6, shade=0.05)                              # backdrop
    for k in range(14):
        ink.fill(ellipse(sx - 220 + k * 34, 700 + 40 * abs(k - 6.5) ** 1.1 / 6, 4, 4), "#f6f4ee", a=0.8)
    for sgn in (-1, 1):                                                                         # candy-cane posts
        px = sx + sgn * 230
        ink.part(rrect(px - 12, 640, px + 12, F - 30, 6), "#f6f4ee", k=0.5, shade=0.1)
        for j in range(8):
            ink.fill(poly([(px - 12, 660 + j * 46), (px + 12, 648 + j * 46), (px + 12, 664 + j * 46),
                           (px - 12, 676 + j * 46)]), "#c8262f")
    # the photographer's light on a stand, right of the throne
    lx = sx + 170
    ink.line(poly([(lx, F - 40), (lx, 760)], closed=False), 0.7, "#2a2a30")
    ink.part(rrect(lx - 30, 720, lx + 30, 770, 6), "#2a2a30", k=0.5, shade=0.1)
    ink.fill(rrect(lx - 22, 728, lx + 22, 762, 4), "#ffffff", a=0.25 + 0.75 * min(1.0, flash * 2))
    santa_far(ink, sx, SANTA_AT[1], t, wave)
    # the velvet-rope line, mid ground
    posts = [(-200, 1150), (60, 1150), (320, 1150), (580, 1150), (840, 1150), (1100, 1150)]
    for i in range(len(posts) - 1):
        (a0, b0), (a1, b1) = posts[i], posts[i + 1]
        ink.line(smooth([(a0, b0 - 150), ((a0 + a1) / 2, b0 - 100), (a1, b1 - 150)], closed=False), 2.0, "#8a1424")
    for (px, py) in posts:
        ink.part(rrect(px - 8, py - 170, px + 8, py, 4), "#c9a24a", k=0.5, shade=0.12, hi=0.15)
        ink.part(ellipse(px, py - 174, 14, 14), "#d8b24a", k=0.4, shade=0.15, hi=0.2)
        ink.part(ellipse(px, py, 34, 9), "#b8923a", k=0.4, shade=0.1)


def mall_planter(ink, x, y):
    """A long planter ledge the chad sits on: a tiled box with a hedge of poinsettias behind him. (x, y) is the
    middle of the ledge top."""
    ink.part(smooth([(x - 300, y - 10), (x - 280, y - 140), (x - 160, y - 190), (x, y - 170), (x + 160, y - 200),
                     (x + 290, y - 150), (x + 300, y - 10)]), "#2f5a3d", k=0.6, shade=0.08)
    for k in range(9):
        bx, by = x - 260 + k * 65, y - 150 + 24 * math.sin(k * 1.7)
        for j in range(5):
            a = j / 5 * 2 * math.pi + k
            ink.part(smooth([(bx, by), (bx + 30 * math.cos(a - 0.3), by + 30 * math.sin(a - 0.3)),
                             (bx + 48 * math.cos(a), by + 48 * math.sin(a)),
                             (bx + 30 * math.cos(a + 0.3), by + 30 * math.sin(a + 0.3))], corners={0, 2}),
                     "#c42a36", k=0.4, shade=0.1)
        ink.fill(ellipse(bx, by, 6, 6), "#e0c040")


def mall_planter_front(ink, x, y):
    """The planter's front face, drawn over everything below the ledge."""
    ink.part(rrect(x - 320, y - 14, x + 320, y + 18, 6), "#a89c88", k=0.7, shade=0.05, hi=0.05)
    face = poly([(x - 310, y + 18), (x + 310, y + 18), (x + 310, y + 500), (x - 310, y + 500)])
    ink.part(face, "#5f564a", k=0.8, shade=0.04)
    ink.fill(face, "#000000", shader=lin_a(0, y + 18, 0, y + 500, [("#000000", 0.0), ("#000000", 0.4)]))
    for k in range(-5, 6):
        ink.line(poly([(x + k * 56, y + 18), (x + k * 56, y + 500)], closed=False), 0.3, "#4a4238")
    for j in range(1, 6):
        ink.line(poly([(x - 310, y + 18 + j * 80), (x + 310, y + 18 + j * 80)], closed=False), 0.3, "#4a4238")


def mall_light(ink, t=0.0, flash=0.0):
    """Cool dusk from the skylight, warm shop light from the storefronts, the stage's spot, the flash from the
    throne (white, washing everything for a frame), then dark edges."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    sx, sy = SANTA_AT
    ink.fill(full, "#ffe2b0", a=0.0, shader=radial(sx, sy - 60, 520, [("#ffe2b0", 0.30), ("#ffe2b0", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#ffffff", a=1.0, shader=radial(sx + 170, 745, 1500, [("#ffffff", 0.85 * flash), ("#ffffff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#ffcf8a", a=0.0, shader=radial(130, 700, 520, [("#ffcf8a", 0.12), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(560, 1000, 1150, [("#000000", 0.0), ("#0b0d1c", 0.5 * (1 - flash))],
                                                   [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, -400, 0, 1920, ["#b8c0e8", "#f4e8dc", "#f0e4d8"], [0.0, 0.45, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ Spiked Cocoa (Dec 8): the town tree lighting

SQ_GROUND = 1080
TOWN_TREE = (560, SQ_GROUND)          # base of the big tree, centre back
SQ_LAMP = (70, 470)                   # the old iron street lamp, left: the warm named source before the lighting
TREE_BULBS = ["#ff5a5a", "#ffd35a", "#6ad0ff", "#8cff8a", "#ffffff", "#ff9a3c"]


def _tree_pts(x, y, h, w):
    """The town tree's outline: five stacked tiers, widest at the bottom."""
    pts_l, pts_r = [], []
    for k in range(5):
        top = y - h + k * h * 0.19
        half = w * (0.22 + 0.17 * k)
        pts_l += [(x - half * 0.55, top + h * 0.06), (x - half, top + h * 0.21)]
        pts_r += [(x + half * 0.55, top + h * 0.06), (x + half, top + h * 0.21)]
    return [(x, y - h)] + pts_r + list(reversed(pts_l))


def tree_bulbs(x, y, h, w, n=70):
    """Bulb positions on the tree, seeded so they stay put frame to frame."""
    rng = np.random.default_rng(11)
    out = []
    while len(out) < n:
        v = rng.uniform(0.05, 0.98)
        half = w * (0.15 + 0.85 * v) * 0.95
        out.append((x + rng.uniform(-half, half) * 0.92, y - h + v * h * 0.97, len(out) % len(TREE_BULBS)))
    return out


def town_square(ink, t=0.0, lit=0.0, font=None):
    """A town square at night before the tree lighting: navy sky, brick shopfronts with warm windows and wreaths, a
    banner, the big town tree still dark (lit 0..1 switches its bulbs and star on: the one big moment), a dark crowd
    with a few phone screens up, snowy cobbles, the iron street lamp, and the park bench the chad sits on (the bench's
    back only: the seat's front is drawn over him by square_bench_front)."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    G = SQ_GROUND
    ink.fill(full, "#141c36", shader=lin(0, -400, 0, G, ["#070b1c", "#18224a", "#2e3560"], [0, 0.6, 1]))
    rng = np.random.default_rng(5)
    for _ in range(40):                                                    # a few stars
        ink.fill(ellipse(rng.uniform(-300, 1380), rng.uniform(-300, 250), 2, 2), "#e8ecff", a=rng.uniform(0.3, 0.8))
    # brick shopfronts along the back, gabled, with lit windows and wreaths
    fronts = [(-360, 260, "#6a2f2a"), (-120, 330, "#5a3a32"), (180, 230, "#713a2c"), (720, 300, "#5e332e"),
              (1000, 250, "#6b3b2a"), (1240, 320, "#58302c")]
    for i, (x0, top, colr) in enumerate(fronts):
        x1 = x0 + 250
        ink.part(poly([(x0, G), (x0, top + 60), ((x0 + x1) / 2, top), (x1, top + 60), (x1, G)]), colr, k=0.6,
                 shade=0.04, line_color=LINE_BG)
        ink.part(poly([(x0 - 10, top + 64), ((x0 + x1) / 2, top - 6), (x1 + 10, top + 64), (x1 + 10, top + 76),
                       ((x0 + x1) / 2, top + 8), (x0 - 10, top + 76)]), "#e9eef8", k=0.4, shade=0.0, line_color=LINE_BG)
        for r_ in range(2):
            for c_ in range(2):
                wx, wy = x0 + 40 + c_ * 110, top + 120 + r_ * 170
                if wy + 110 > G - 200:
                    continue
                on = ((i * 3 + r_ * 2 + c_) % 4) != 0
                ink.part(rrect(wx, wy, wx + 70, wy + 110, 4), "#ffcf7a" if on else "#232a48", k=0.4, shade=0.0,
                         line_color=LINE_BG)
                if on:
                    bl(poly([(wx + 35, wy), (wx + 35, wy + 110)], closed=False), 0.3)
        ink.part(rrect(x0 + 20, G - 190, x1 - 20, G - 10, 4), "#2a2230", k=0.5, shade=0.0, line_color=LINE_BG)  # shop
        ink.fill(rrect(x0 + 34, G - 176, x1 - 34, G - 20, 3), "#ffc77a", a=0.45)
        ink.part(ellipse((x0 + x1) / 2, G - 230, 34, 34), "#2f5a3d", k=0.45, shade=0.1, line_color=LINE_BG)  # wreath
        ink.fill(ellipse((x0 + x1) / 2, G - 230, 16, 16), colr)
        ink.fill(poly([((x0 + x1) / 2 - 8, G - 200), ((x0 + x1) / 2 + 8, G - 200), ((x0 + x1) / 2, G - 186)]), "#c42f37")
    # the big tree, dark until it's lit
    x, y = TOWN_TREE
    h, w = 900, 300
    ink.part(poly([(x - 26, y - 40), (x + 26, y - 40), (x + 26, y + 10), (x - 26, y + 10)]), "#4a3020", k=0.5, shade=0.1)
    tree = smooth(_tree_pts(x, y - 30, h, w), corners=set(range(21)))
    ink.part(tree, mix("#1d3a2c", "#2f6a45", lit), k=0.8, shade=0.07, line_color=LINE_BG)
    for (bx, by_, ci) in tree_bulbs(x, y - 30, h, w):
        ink.fill(ellipse(bx, by_, 7, 7), mix("#2a2d38", TREE_BULBS[ci], lit))
    for k in range(4):                                                     # the unlit garland swags
        yy = y - 30 - h * (0.25 + 0.17 * k)
        half = w * (0.25 + 0.17 * (3 - k) * 0.9)
        bl(smooth([(x - half * 0.8, yy), (x, yy + 40), (x + half * 0.8, yy + 10)], closed=False), 0.5)
    star = [(x + (46 if i % 2 == 0 else 20) * math.sin(i * math.pi / 5),
             y - 30 - h - 10 - (46 if i % 2 == 0 else 20) * math.cos(i * math.pi / 5)) for i in range(10)]
    ink.part(poly(star), mix("#6a6040", "#ffe27a", lit), k=0.6, shade=0.05, line_color=LINE_BG)
    # the banner strung between two shopfronts
    by = 250
    ban = smooth([(250, by), (540, by + 26), (830, by), (830, by + 86), (540, by + 112), (250, by + 86)], corners={0, 2, 3, 5})
    ink.part(ban, "#b8323b", k=0.6, shade=0.06, line_color=LINE_BG)
    bl(smooth([(120, by - 30), (250, by + 4)], closed=False), 0.4)
    bl(smooth([(830, by + 4), (960, by - 30)], closed=False), 0.4)
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.97, 0.94, 0.86, 1))
        txt = "TREE LIGHTING TONIGHT"
        w_ = font.measureText(txt)
        ink.c.drawString(txt, 540 - w_ / 2, by + 72, font, p)
    # snowy cobbles
    ink.fill(poly([(-400, G), (1480, G), (1480, 2400), (-400, 2400)]), "#b9c2d8",
             shader=lin(0, G, 0, 1920, ["#8e98b4", "#d4dbea"]))
    for j, yy in enumerate((1110, 1160, 1230, 1330, 1470, 1660, 1900)):
        bl(poly([(-400, yy), (1480, yy)], closed=False), 0.22)
        for i in range(-8, 12):
            xx = i * (60 + j * 30) + (j % 2) * (30 + j * 15)
            bl(poly([(xx, yy), (xx - 4, yy + 30 + j * 20)], closed=False), 0.18)
    # the crowd: dark heads and shoulders across the middle, a few hats, a few phones up
    rng = np.random.default_rng(8)
    for row, (yy, sc, colr) in enumerate(((1120, 0.55, "#1b1f33"), (1180, 0.7, "#151829"))):
        for i in range(-4, 20):
            cx_ = i * 70 * sc / 0.55 + rng.uniform(-20, 20) - 40 * row
            if 380 < cx_ < 740 and row == 0:
                cx_ += 0                                                     # the tree's base shows between heads
            hy = yy - 120 * sc + rng.uniform(-10, 10)
            ink.fill(smooth([(cx_ - 60 * sc, yy + 80), (cx_ - 58 * sc, yy - 30 * sc), (cx_, yy - 60 * sc),
                             (cx_ + 58 * sc, yy - 30 * sc), (cx_ + 60 * sc, yy + 80)]), colr)
            ink.fill(ellipse(cx_, hy, 36 * sc, 40 * sc), colr)
            if rng.uniform() < 0.25:
                ink.fill(smooth([(cx_ - 38 * sc, hy - 10 * sc), (cx_, hy - 70 * sc), (cx_ + 38 * sc, hy - 10 * sc)]),
                         ["#7a2630", "#2b4a6a", "#5a5a2a"][i % 3])
            if rng.uniform() < 0.18:                                          # a phone up for the lighting
                px_, py_ = cx_ + 30 * sc, hy - 90 * sc
                ink.fill(rrect(px_ - 12 * sc, py_ - 22 * sc, px_ + 12 * sc, py_ + 22 * sc, 4), "#cfe8ff",
                         a=0.55 + 0.4 * abs(math.sin(t * 1.3 + i)))
    # the iron street lamp, left
    lx, ly = SQ_LAMP
    ink.part(poly([(lx - 12, ly + 40), (lx + 12, ly + 40), (lx + 20, 1500), (lx - 20, 1500)]), "#1c1e26", k=0.6, shade=0.1)
    ink.part(rrect(lx - 44, 1480, lx + 44, 1530, 8), "#1c1e26", k=0.6, shade=0.1)
    ink.part(poly([(lx - 50, ly - 70), (lx + 50, ly - 70), (lx + 34, ly + 44), (lx - 34, ly + 44)]), "#1c1e26", k=0.7,
             shade=0.1)
    ink.fill(poly([(lx - 38, ly - 58), (lx + 38, ly - 58), (lx + 26, ly + 34), (lx - 26, ly + 34)]), "#ffe6a8")
    ink.part(poly([(lx - 62, ly - 70), (lx, ly - 118), (lx + 62, ly - 70)]), "#1c1e26", k=0.6, shade=0.1)
    ink.fill(ellipse(lx, ly - 120, 60, 14), "#e9eef8")                          # snow on the cap
    _snow(ink, t, -200, -300, 1300, 1300, n=60, seed=31, size=(2, 4.5), speed=(40, 90), a=0.6)


SQ_BENCH = (810, 1260)


def square_bench(ink, x, y):
    """The park bench's back slats and iron arms, behind the chad. (x, y) is the middle of the seat."""
    for k in range(3):
        yy = y - 330 + k * 70
        ink.part(rrect(x - 330, yy, x + 330, yy + 46, 8), "#6b4a30", k=0.7, shade=0.08, hi=0.05)
        ink.fill(rrect(x - 330, yy, x + 330, yy + 10, 5), "#eef2fb", a=0.9)           # snow on each slat
    for sgn in (-1, 1):
        ink.part(rrect(x + sgn * 330 - 16, y - 360, x + sgn * 330 + 16, y + 20, 8), "#1c1e26", k=0.6, shade=0.1)


def square_bench_front(ink, x, y):
    """The seat's front edge and the cast-iron legs, drawn over the chad's lap so he sits on it."""
    ink.part(rrect(x - 350, y + 40, x + 350, y + 78, 10), "#7a5636", k=0.8, shade=0.08, hi=0.06)
    ink.fill(rrect(x - 350, y + 40, x + 350, y + 50, 5), "#eef2fb", a=0.9)
    for sgn in (-1, 1):
        lx = x + sgn * 300
        ink.part(smooth([(lx - 20, y + 78), (lx + 20, y + 78), (lx + 26 * sgn + 16, y + 300), (lx + 26 * sgn - 16, y + 300)],
                        corners={0, 1, 2, 3}), "#1c1e26", k=0.7, shade=0.1)
        ink.line(smooth([(lx, y + 120), (lx - sgn * 40, y + 170), (lx, y + 220)], closed=False), 0.6, "#1c1e26")
    for k in range(2):                                                     # snow piled against the legs
        ink.fill(ellipse(x + (k * 2 - 1) * 300, y + 300, 90, 22), "#e4e9f5")


def square_light(ink, t=0.0, lit=0.0):
    """Warm street-lamp pool from the left; when the tree lights, its glow fills the frame from behind (the big
    change); cold sky falloff at the edges; near snow."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    lx, ly = SQ_LAMP
    ink.fill(full, "#ffffff", shader=radial(lx, ly, 820, [("#ffcf8a", 0.30), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    if lit > 0:
        x, y = TOWN_TREE
        ink.fill(full, "#ffffff", shader=radial(x, y - 500, 1100, [("#ffd890", 0.40 * lit), ("#ff9a6a", 0.12 * lit),
                                                                   ("#ff9a6a", 0.0)], [0.0, 0.5, 1.0]),
                 mode=skia.BlendMode.kScreen)
        for (bx, by_, ci) in tree_bulbs(x, y - 30, 900, 300):                # bulb bloom
            ink.fill(ellipse(bx, by_, 18, 18), TREE_BULBS[ci], a=0.35 * lit, blur=10)
        ink.fill(ellipse(x, y - 30 - 900 - 10, 120, 120), "#ffe9a0", a=0.45 * lit, blur=40)
    _snow(ink, t, -200, -200, 1300, 2200, n=40, seed=17, size=(5, 10), speed=(80, 150), a=0.8)
    ink.fill(full, "#ffffff", shader=radial(560, 980, 1150, [("#000000", 0.0), ("#0a1230", 0.55 * (1 - 0.4 * lit))],
                                            [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffe0b8", "#d8dcf0", "#b4c0e6"], [0.0, 0.45, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ Santa's Reindeer (Dec 8): the market reindeer pen

PEN_GROUND = 1000
DEER_AT = (330, 1100)                 # the big reindeer's feet, behind the fence; its head ends up between them
BARREL = (-10, 1320)                  # the fire barrel, front left: the flickering named light
PEN_LOG = (810, 1260)


def fire_level(t):
    """The barrel fire's flicker, 0.75..1.0, a few incommensurate wobbles (the light that moves)."""
    return 0.86 + 0.06 * math.sin(t * 7.3) + 0.05 * math.sin(t * 13.1 + 1.2) + 0.03 * math.sin(t * 23.7 + 0.4)


def _antler(ink, x, y, sgn, s=1.0):
    """One antler from its base at (x, y): a main beam sweeping up and back, a brow tine, three points on top.
    Drawn as a thick dark stroke with a lighter one over it, so it reads as velvet bone with an outline."""
    beam = [(x, y), (x + sgn * 30 * s, y - 70 * s), (x + sgn * 70 * s, y - 150 * s), (x + sgn * 70 * s, y - 230 * s),
            (x + sgn * 40 * s, y - 300 * s)]
    tines = [[(x + sgn * 22 * s, y - 50 * s), (x - sgn * 6 * s, y - 92 * s), (x - sgn * 24 * s, y - 104 * s)],
             [(x + sgn * 62 * s, y - 130 * s), (x + sgn * 110 * s, y - 170 * s), (x + sgn * 128 * s, y - 214 * s)],
             [(x + sgn * 72 * s, y - 210 * s), (x + sgn * 118 * s, y - 250 * s)],
             [(x + sgn * 56 * s, y - 266 * s), (x + sgn * 78 * s, y - 320 * s)]]
    for k, colr in ((3.6, "#2a1c14"), (2.4, "#a8896a")):
        ink.line(smooth(beam, closed=False), k * s, colr)
        for tn in tines:
            ink.line(smooth(tn, closed=False), k * s * 0.8, colr)


def reindeer(ink, x, y, s=1.0, t=0.0, lean=0.0, look=0.0, tongue=0.0, blink=0.0, flip=False):
    """A reindeer standing side-on, head toward screen right (flip turns it left). (x, y) is the ground under its
    body. lean 0..1 stretches the neck forward and down (over the fence); look turns the eye; tongue 0..1 licks."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(-s if flip else s, s)
    coat, belly, mane = "#7a5638", "#c9ab86", "#ece3d2"
    ink.fill(ellipse(0, 4, 210, 22), "#000000", a=0.2, blur=12)
    for lx, ph in ((-130, 0.0), (-90, 1.0), (110, 0.5), (150, 1.5)):                # legs
        ink.part(smooth([(lx - 16, -260), (lx + 16, -260), (lx + 12, -60), (lx + 10, -14), (lx - 10, -14), (lx - 12, -60)]),
                 coat, k=0.7, shade=0.1)
        ink.part(smooth([(lx - 16, -26), (lx + 18, -26), (lx + 22, 2), (lx - 18, 2)], corners={0, 1, 2, 3}), "#2a2420",
                 k=0.6, shade=0.1)
    body = smooth([(-200, -300), (-150, -390), (40, -400), (170, -390), (220, -320), (210, -240), (120, -210),
                   (-120, -210), (-205, -240)])
    ink.part(body, coat, k=0.9, shade=0.07, hi=0.04)
    ink.fill(inter(body, poly([(-220, -250), (230, -250), (230, -200), (-220, -200)])), belly)
    ink.part(smooth([(-206, -320), (-232, -350), (-226, -300)]), mane, k=0.5, shade=0.1)          # tail tuft
    # neck and head, reaching forward and down with lean
    nx, ny = 210 + 150 * lean, -470 - 70 * lean
    neck = smooth([(110, -385), (nx - 50, ny - 40), (nx + 30, ny - 20), (nx + 20, ny + 60), (205, -265), (150, -250)])
    ink.part(neck, coat, k=0.8, shade=0.08)
    bib = smooth([(176, -300), (nx - 4, ny + 44), (nx + 20, ny + 66), (nx - 4, ny + 96), (nx - 30, ny + 84),
                  (200, -238)])
    ink.part(bib, mane, k=0.6, shade=0.08)                                                     # the white shaggy bib
    for k in range(4):
        u = (k + 1) / 5
        bx_, by_ = 186 + (nx - 186) * u, -280 + (ny + 70 + 280) * u
        ink.line(smooth([(bx_ - 6, by_), (bx_ + 2, by_ + 26)], closed=False), 0.3, "#b9ad98")
    hx, hy = nx + 40, ny - 20
    c.save()
    c.translate(hx, hy)
    c.rotate(10 + 35 * lean)
    for sgn in (-1, 1):                                                       # antlers, behind and in front
        if sgn < 0:
            _antler(ink, -10, -50, -1, 0.95)
    ink.part(smooth([(-40, -60), (-60, -20), (-30, 40)]), coat, k=0.6, shade=0.1)               # far ear
    head = smooth([(-50, -50), (10, -60), (70, -30), (130, 0), (150, 30), (130, 56), (60, 50), (-30, 50), (-60, 10)])
    ink.part(head, coat, k=0.8, shade=0.08, hi=0.04)
    ink.part(smooth([(90, 0), (140, 6), (156, 32), (138, 56), (92, 52)]), "#4a3628", k=0.6, shade=0.1)   # dark muzzle
    ink.part(ellipse(146, 22, 14, 11), "#141012", k=0.5, shade=0.1, hi=0.2)                      # nose
    if tongue > 0:
        ink.part(smooth([(120, 50), (150, 52 + 40 * tongue), (130, 60 + 50 * tongue), (104, 56)]), "#d9636b", k=0.6,
                 shade=0.1)
    ink.line(smooth([(100, 52), (130, 56)], closed=False), 0.6)
    ex, ey = 22, -14
    ink.fill(ellipse(ex, ey, 15, 13), "#1a1210")
    ink.fill(ellipse(ex + 4 + 5 * look, ey - 4, 4, 4), "#ffffff")
    if blink > 0:
        ink.fill(ellipse(ex, ey, 17, 15 * blink), coat)
    ink.line(smooth([(ex - 18, ey - 16), (ex + 4, ey - 24), (ex + 20, ey - 16)], closed=False), 0.7)
    ear = math.sin(t * 1.7) * 6
    ink.part(smooth([(-30, -40), (-96, -70 + ear), (-70, -30 + ear * 0.5)]), coat, k=0.7, shade=0.1)  # near ear
    _antler(ink, 6, -52, 1, 1.0)
    c.restore()
    # a thin red strap round the neck with one brass bell
    ink.line(smooth([(nx - 52, ny - 18), (nx - 30, ny + 30), (nx + 6, ny + 62)], closed=False), 1.8, "#8a1e28")
    ink.line(smooth([(nx - 52, ny - 18), (nx - 30, ny + 30), (nx + 6, ny + 62)], closed=False), 1.0, "#c8323b")
    ink.part(ellipse(nx - 2, ny + 74, 13, 13), "#d8b24a", k=0.5, shade=0.15, hi=0.25)
    c.restore()


def big_reindeer(ink, t=0.0, lean=0.0, lick=0.0):
    """The pen's big reindeer. In the tag its neck reaches over the fence to the chad's hair, so render_reindeer
    draws it a second time over him, clipped to above the fence and right of its shoulders."""
    blink = 1.0 if (t % 4.3) < 0.12 else 0.0
    reindeer(ink, DEER_AT[0], DEER_AT[1], s=0.85, t=t, lean=lean, look=0.6 + 0.4 * lean, tongue=lick, blink=blink)


def reindeer_pen(ink, t=0.0, lean=0.0, lick=0.0):
    """A Christmas market at nightfall: wooden huts with lit counters and garlands, string lights, a straw-floored
    pen behind a split-rail fence with two reindeer (the big one in the middle leans over the fence in the tag), and
    a fire barrel front left whose flicker is the light that moves."""
    bl = lambda p, k=0.5: ink.line(p, k, LINE_BG)
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    G = PEN_GROUND
    ink.fill(full, "#2a2448", shader=lin(0, -400, 0, G, ["#120e2a", "#33285a", "#6a4a6a"], [0, 0.6, 1]))
    # market huts along the back
    for i, x0 in enumerate((-380, -60, 260, 580, 900, 1220)):
        x1 = x0 + 290
        top = 520 + 40 * (i % 2)
        ink.part(poly([(x0, G), (x0, top), (x1, top), (x1, G)]), ["#6a4228", "#5e3a24", "#734a2c"][i % 3], k=0.6,
                 shade=0.05, line_color=LINE_BG)
        for k in range(1, 6):
            bl(poly([(x0 + k * 48, top), (x0 + k * 48, G)], closed=False), 0.25)
        ink.part(poly([(x0 - 30, top + 6), ((x0 + x1) / 2, top - 120), (x1 + 30, top + 6)]), "#e9eef8", k=0.6,
                 shade=0.0, line_color=LINE_BG)                                     # snowy peaked roof
        ink.part(rrect(x0 + 24, top + 70, x1 - 24, top + 250, 4), "#2a1c18", k=0.5, shade=0.0, line_color=LINE_BG)
        ink.fill(rrect(x0 + 34, top + 80, x1 - 34, top + 240, 3), "#ffc070", a=0.55)  # lit counter
        ink.part(rrect(x0 + 14, top + 240, x1 - 14, top + 272, 4), "#8a5a34", k=0.5, shade=0.1, line_color=LINE_BG)
        for k in range(9):                                                        # garland along the eave
            ink.fill(ellipse(x0 + 10 + k * 34, top + 14 + 8 * math.sin(k), 20, 12), "#2f5a3d")
    # string lights zigzag over the market
    for j, (y0, y1) in enumerate(((180, 300), (300, 200), (430, 520))):
        pts = [(-300 + i * 170, (y0 if i % 2 else y1) + 30 * math.sin(i)) for i in range(11)]
        bl(smooth(pts, closed=False), 0.35)
        for i in range(len(pts) - 1):
            for u in (0.25, 0.5, 0.75):
                bx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * u
                by = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * u + 18 * math.sin(math.pi * u)
                ink.fill(ellipse(bx, by, 6, 6), "#ffe2a0")
    # the pen: trodden straw over snow
    ink.fill(poly([(-400, G), (1480, G), (1480, 2400), (-400, 2400)]), "#cdb98a",
             shader=lin(0, G, 0, 1920, ["#a8935e", "#d9c79a"]))
    rng = np.random.default_rng(14)
    for _ in range(160):
        sx, sy = rng.uniform(-300, 1380), rng.uniform(G + 10, 1900)
        ink.line(poly([(sx, sy), (sx + rng.uniform(-26, 26), sy + rng.uniform(-6, 10))], closed=False), 0.3, "#9a8450")
    # the far reindeer (small, left, grazing) and the big one in the middle
    reindeer(ink, 170, 1080, s=0.55, t=t + 2.0, flip=True)
    big_reindeer(ink, t, lean, lick)
    # split-rail fence across the middle ground, posts and two rails (covers the legs)
    for yy in (1020, 1100):
        ink.part(rrect(-400, yy, 1480, yy + 30, 10), "#8a6440", k=0.7, shade=0.12, hi=0.06)
        ink.fill(rrect(-400, yy, 1480, yy + 8, 4), "#eef2fb", a=0.9)
    for px in (-280, 60, 400, 740, 1080, 1420):
        ink.part(rrect(px - 18, 960, px + 18, 1190, 6), "#6e4e32", k=0.7, shade=0.1)
        ink.fill(ellipse(px, 962, 22, 8), "#eef2fb")
    # the fire barrel, front left
    bx, by = BARREL
    f = fire_level(t)
    for k in range(5):                                                        # flames
        ph = t * 6 + k * 1.3
        fh = (120 + 40 * math.sin(ph)) * f
        fx = bx - 70 + k * 35
        ink.fill(smooth([(fx - 26, by - 300), (fx + 6 * math.sin(ph * 1.3), by - 300 - fh), (fx + 26, by - 300)]),
                 "#ffb347")
        ink.fill(smooth([(fx - 12, by - 300), (fx + 4 * math.sin(ph * 1.7), by - 300 - fh * 0.6), (fx + 12, by - 300)]),
                 "#fff0a0")
    ink.part(poly([(bx - 110, by - 310), (bx + 110, by - 310), (bx + 100, by), (bx - 100, by)]), "#3a3634", k=0.8,
             shade=0.1, hi=0.04)
    for yy in (by - 230, by - 90):
        ink.line(poly([(bx - 106, yy), (bx + 104, yy)], closed=False), 0.6, "#24201e")
    ink.fill(ellipse(bx, by - 310, 110, 18), "#ff8a3a", a=0.8)


def pen_log_front(ink, x, y):
    """A big split log on its side that the chad sits on, drawn over his lap: bark, a cut end with rings, a dusting
    of snow on top."""
    ink.part(rrect(x - 330, y + 30, x + 300, y + 240, 60), "#5a3c26", k=0.9, shade=0.08, hi=0.04)
    for k in range(9):
        ink.line(smooth([(x - 300 + k * 70, y + 50), (x - 290 + k * 70, y + 140), (x - 300 + k * 70, y + 230)],
                        closed=False), 0.35, "#3a2618")
    ink.fill(rrect(x - 320, y + 30, x + 290, y + 48, 8), "#eef2fb", a=0.9)
    ink.part(ellipse(x + 300, y + 135, 60, 105), "#d8b07a", k=0.8, shade=0.08)               # cut end
    for r in (80, 56, 32):
        ink.line(ellipse(x + 300, y + 135, r * 0.55, r), 0.35, "#a07a48")


def pen_light(ink, t=0.0):
    """The fire barrel's warm, flickering pool from the front left; the huts' warm glow behind; cold dusk at the
    edges; flakes."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    f = fire_level(t)
    bx, by = BARREL
    ink.fill(full, "#ffffff", shader=radial(bx + 40, by - 360, 1050, [("#ffb05a", 0.34 * f), ("#ff9a4a", 0.10 * f),
                                                                     ("#ff9a4a", 0.0)], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#ffffff", shader=radial(560, 800, 900, [("#ffc070", 0.12), ("#ffc070", 0.0)]),
             mode=skia.BlendMode.kScreen)
    _snow(ink, t, -200, -200, 1300, 2200, n=40, seed=23, size=(4, 9), speed=(60, 120), a=0.75)
    ink.fill(full, "#ffffff", shader=radial(560, 980, 1150, [("#000000", 0.0), ("#140a26", 0.55)], [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffd8b0", "#e4dcf0", "#bcc0e8"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ late-night diner booth (Dec 15, toon_breakup)

DINER_TABLE = 1320
PENDANT = (560, 150)                      # the lamp shade over the table
NEON = (300, 690)                         # the OPEN sign in the window, behind the friend
DINER_BULBS = ["#ff5a5a", "#ffd35a", "#6ad0ff", "#8cff8a", "#ff9a3c"]


def diner_booth(ink, t=0.0, open_on=1.0, font=None):
    """A diner at about 1 am: a long red vinyl banquette, a wide window onto a snowy parking lot under one sodium
    light, a strip of Christmas lights taped around the frame, the OPEN sign hanging in it, a pendant lamp."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#e8dcc2", shader=lin(0, -400, 0, DINER_TABLE, ["#c9b48f", "#efe3c8", "#dccaa4"], [0, 0.5, 1]))
    # checker trim above the window
    for i in range(-10, 30):
        ink.fill(rrect(i * 60, 150, i * 60 + 30, 180, 2), "#2a2a2e" if i % 2 else "#f4efe2")
    # the window
    wx0, wy0, wx1, wy1 = -200, 200, 1280, 820
    win = poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)])
    ink.fill(win, "#0f1630", shader=lin(0, wy0, 0, wy1, ["#0a1024", "#18224a", "#26315a"]))
    ink.c.save()
    ink.c.clipPath(win, doAntiAlias=True)
    ink.fill(poly([(wx0, 690), (wx1, 660), (wx1, wy1), (wx0, wy1)]), "#cfd8ea")                 # snow on the lot
    ink.fill(poly([(wx0, 690), (wx1, 660), (wx1, 700), (wx0, 730)]), "#8e9cbc", a=0.6)
    for k in range(5):                                                                              # parking lines
        ink.line(poly([(80 + k * 230, 700), (40 + k * 250, wy1)], closed=False), 0.5, "#f4f2e6", a=0.5)
    # the sodium pole, far right, and its cone of light
    ink.fill(poly([(1010, 260), (1022, 260), (1026, 700), (1006, 700)]), "#2b2f3d")
    ink.fill(poly([(960, 262), (1060, 262), (1050, 280), (970, 280)]), "#2b2f3d")
    ink.fill(ellipse(1012, 290, 60, 18), "#ffc46b", a=0.9, blur=8)
    ink.fill(poly([(970, 290), (1054, 290), (1220, 760), (800, 760)]), "#ffb35c", a=0.16, blur=24)
    ink.fill(ellipse(1012, 730, 260, 60), "#ffc46b", a=0.35, blur=30)
    # a parked car under it, snow on its roof
    car = smooth([(760, 730), (790, 650), (860, 610), (1040, 610), (1110, 650), (1150, 700), (1150, 760), (760, 760)],
                 corners={0, 7})
    ink.fill(car, "#3a2730")
    ink.fill(smooth([(860, 612), (1040, 612), (1030, 598), (870, 598)]), "#eef2fa")
    ink.fill(poly([(880, 626), (950, 626), (950, 660), (850, 660)]), "#1b1f33")
    ink.fill(poly([(970, 626), (1030, 626), (1080, 660), (970, 660)]), "#1b1f33")
    _snow(ink, t, wx0, wy0, wx1, wy1, n=40, seed=21, size=(1.6, 3.2), speed=(40, 80), a=0.7)
    ink.c.restore()
    # mullions and the frame
    for x in (300, 820):
        ink.part(poly([(x - 10, wy0), (x + 10, wy0), (x + 10, wy1), (x - 10, wy1)]), "#c9ccd2", k=0.5, shade=0.1,
                 hi=0.1, line_color=LINE_BG)
    ink.part(minus(poly([(wx0 - 30, wy0 - 26), (wx1 + 30, wy0 - 26), (wx1 + 30, wy1 + 20), (wx0 - 30, wy1 + 20)]), win),
             "#c9ccd2", k=0.6, shade=0.1, hi=0.1, line_color=LINE_BG)
    ink.fill(win, "#ffffff", a=0.0, shader=lin(wx0, wy0, wx1, wy1, [col("#ffffff", 0.07), col("#ffffff", 0.0),
                                                                      col("#ffffff", 0.05)], [0, 0.5, 1]))
    # Christmas lights taped around the frame, every third one blinking
    pts = []
    n = 26
    for i in range(n):
        u = i / (n - 1)
        pts.append((wx0 + 40 + u * (wx1 - wx0 - 80), wy0 + 6 + 16 * math.sin(u * math.pi * 6) ** 2))
    ink.line(smooth(pts, closed=False), 0.35, "#1f3322")
    for i, (bx, by) in enumerate(pts):
        on = 1.0 if i % 3 else (0.35 + 0.65 * (math.sin(t * 3 + i) > 0))
        cl = DINER_BULBS[i % len(DINER_BULBS)]
        ink.fill(ellipse(bx, by + 14, 7, 11), cl, a=0.5 + 0.5 * on)
        ink.fill(ellipse(bx, by + 14, 20, 20), cl, a=0.35 * on, blur=10)
    for k in range(4):                                                                              # tape
        tx = wx0 + 120 + k * 380
        ink.fill(poly([(tx - 18, wy0 - 6), (tx + 18, wy0 - 10), (tx + 20, wy0 + 12), (tx - 16, wy0 + 16)]), "#efe6c8",
                 a=0.8)
    # the OPEN sign on two chains
    nx, ny = NEON
    for sx in (-1, 1):
        ink.line(poly([(nx + sx * 120, wy0), (nx + sx * 110, ny - 60)], closed=False), 0.4, "#8a8a92")
    ink.fill(rrect(nx - 150, ny - 64, nx + 150, ny + 64, 18), "#14151c", a=0.85)
    tube = "#ff4f6d"
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*[v / 255 for v in (
            (255, 79, 109) if open_on > 0.5 else (90, 40, 52))], 1.0))
        if open_on > 0.5:
            ink.fill(rrect(nx - 140, ny - 50, nx + 140, ny + 50, 30), tube, a=0.5 * open_on, blur=26)
        w = font.measureText("OPEN")
        ink.c.drawString("OPEN", nx - w / 2, ny + 30, font, p)
    ink.line(rrect(nx - 136, ny - 52, nx + 136, ny + 52, 26), 0.9, tube if open_on > 0.5 else "#5a2834",
             a=0.9 if open_on > 0.5 else 0.6)
    # the banquette: a long tufted red back
    back = smooth([(-400, 860), (1480, 860), (1480, DINER_TABLE + 40), (-400, DINER_TABLE + 40)], corners={2, 3})
    ink.part(back, "#b5262e", k=0.8, shade=0.1, hi=0.06, line_color=LINE_BG)
    for x in range(-380, 1480, 110):
        ink.line(smooth([(x, 880), (x + 4, 1100), (x, DINER_TABLE + 30)], closed=False), 0.5, "#7a141b")
        ink.fill(rrect(x + 12, 880, x + 36, DINER_TABLE + 30, 10), "#d8434b", a=0.25)
    ink.part(rrect(-400, 836, 1480, 872, 14), "#c9ccd2", k=0.5, shade=0.1, hi=0.12, line_color=LINE_BG)   # chrome cap
    # the pendant lamp
    px, py = PENDANT
    ink.line(poly([(px, -400), (px, py - 60)], closed=False), 0.5, "#2a2a2e")
    shade = smooth([(px - 110, py + 40), (px - 40, py - 60), (px + 40, py - 60), (px + 110, py + 40)], corners={0, 3})
    ink.part(shade, "#2f5a46", k=0.8, shade=0.1, hi=0.12)
    ink.fill(ellipse(px, py + 40, 100, 16), "#fff2c8")
    ink.fill(ellipse(px, py + 50, 160, 60), "#ffd88a", a=0.5, blur=26)


def diner_table(ink, t=0.0, slide=0.0):
    from toon2d import capsule
    """The table in front (it hides them from the chest down): pale formica with a chrome band, his plate of fries
    (slid across to the friend in the tag), the friend's untouched plate, ketchup, a napkin holder, salt."""
    top = poly([(-400, DINER_TABLE), (1480, DINER_TABLE), (1480, 2400), (-400, 2400)])
    ink.fill(top, "#bfe0d6", shader=lin(0, DINER_TABLE, 0, 1920, ["#cfe9e0", "#a9cfc4"]))
    rng = np.random.default_rng(4)
    for _ in range(40):                                                    # boomerang flecks
        x0, y0 = rng.uniform(-300, 1400), rng.uniform(DINER_TABLE + 40, 1900)
        a = rng.uniform(0, 6.28)
        ink.line(smooth([(x0, y0), (x0 + 20 * math.cos(a), y0 + 10 * math.sin(a)),
                         (x0 + 34 * math.cos(a + 0.8), y0 + 18 * math.sin(a + 0.8))], closed=False), 0.3,
                 ["#e86a6a", "#6a8ae8", "#2a2a2e"][int(rng.integers(3))], a=0.5)
    ink.part(rrect(-400, DINER_TABLE - 8, 1480, DINER_TABLE + 26, 8), "#d5d8de", k=0.6, shade=0.12, hi=0.18)
    ink.fill(ellipse(PENDANT[0], DINER_TABLE + 200, 560, 200), "#ffdca0", a=0.35, blur=60, mode=skia.BlendMode.kScreen)

    def plate(x, y, full=1.0, seed=0):
        ink.fill(ellipse(x, y + 12, 170, 40), "#000000", a=0.15, blur=10)
        ink.part(ellipse(x, y, 170, 46), "#f7f5ee", k=0.7, shade=0.08, hi=0.06)
        ink.line(ellipse(x, y, 130, 32), 0.3, "#c9c4b4")
        r = np.random.default_rng(seed)
        for i in range(int(22 * full)):
            fx, fy = x + r.uniform(-100, 100), y + r.uniform(-24, 14)
            a = r.uniform(-0.9, 0.9)
            L = r.uniform(60, 96)
            ink.part(capsule((fx - L / 2 * math.cos(a), fy - L / 2 * math.sin(a) * 0.4 - 10),
                             (fx + L / 2 * math.cos(a), fy + L / 2 * math.sin(a) * 0.4 - 10), 9, 8, cap=0.3),
                     "#f2c45a", k=0.45, shade=0.14, hi=0.08)
    plate(320, DINER_TABLE + 170, 1.0, seed=3)                             # his: untouched
    # ketchup, napkin holder, salt, center
    ink.part(rrect(560, DINER_TABLE - 120, 610, DINER_TABLE + 70, 16), "#c22a24", k=0.7, shade=0.12, hi=0.1)
    ink.part(poly([(572, DINER_TABLE - 120), (598, DINER_TABLE - 120), (590, DINER_TABLE - 160), (580, DINER_TABLE - 160)]),
             "#f4f1ea", k=0.5, shade=0.1)
    ink.part(rrect(640, DINER_TABLE - 60, 760, DINER_TABLE + 60, 6), "#d5d8de", k=0.7, shade=0.12, hi=0.2)
    ink.fill(poly([(652, DINER_TABLE - 90), (748, DINER_TABLE - 90), (744, DINER_TABLE - 50), (656, DINER_TABLE - 50)]),
             "#fbfbf7")
    ink.part(rrect(470, DINER_TABLE - 20, 510, DINER_TABLE + 60, 12), "#eef0f4", k=0.5, shade=0.1, hi=0.1)
    ink.part(rrect(470, DINER_TABLE - 30, 510, DINER_TABLE - 10, 6), "#c9ccd2", k=0.4, shade=0.1)
    # the chad's plate, half eaten; in the tag it slides over to the friend
    u = slide * slide * (3 - 2 * slide)
    plate(860 - 380 * u, DINER_TABLE + 150 + 40 * u, 0.55, seed=8)


def diner_light(ink, t=0.0, open_on=1.0):
    """After everything: the pendant's warm pool, the OPEN sign's pink on the friend (gone when it dies), the cold
    window behind, then darkness at the edges."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(PENDANT[0], 900, 760, [("#ffcf8a", 0.24), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    if open_on > 0:
        ink.fill(full, "#ff4f6d", a=0.0, shader=radial(NEON[0], NEON[1] + 300, 520,
                                                       [("#ff5a78", 0.22 * open_on), ("#ff5a78", 0.0)]),
                 mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(PENDANT[0], 1050, 1050, [("#000000", 0.0), ("#060812", 0.55)],
                                                   [0.3, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffe0e6", "#f4ebe0", "#e0e8f4"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ frosty driveway at 7 am (Dec 15, toon_toocold)

DW_GROUND = 900
DW_SUN = (860, 640)
CHAD_STEP = (830, 1330)                    # the chad's seat on the top step of the stoop
MOM_DW = (330, 1760)                       # mom's feet on the driveway
CAR_AT = (-40, 1560)                       # the car's front bumper, left


def _cloud(ink, x, y, s, color, a=1.0):
    blobs = [(-120, 10, 90, 50), (-40, -30, 100, 70), (60, -20, 110, 64), (140, 14, 80, 44), (0, 24, 200, 40)]
    p = union(*[ellipse(x + bx * s, y + by * s, rx * s, ry * s) for bx, by, rx, ry in blobs])
    ink.fill(p, color, a=a)
    return p


def driveway(ink, t=0.0, cover=0.0, snow=0.0):
    """A suburban street at sunrise in deep cold: a pale pink and gold sky, the sun just up behind bare trees, the
    houses across the street with frost on the roofs, a frosted lawn, the concrete driveway, and grey clouds that
    roll in from the left until they cover the sun (cover 0 to 1). snow 0 to 1 is the tag's snowfall."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    sky_cols = [mix("#9db3d6", "#8a93a6", cover), mix("#f2c7c4", "#a9aab3", cover), mix("#ffd79a", "#c4c0bc", cover)]
    ink.fill(full, "#f2c7c4", shader=lin(0, -400, 0, DW_GROUND, sky_cols, [0, 0.6, 1]))
    sx, sy = DW_SUN
    sun_a = 1 - 0.85 * cover
    ink.fill(ellipse(sx, sy, 260, 260), "#ffe2a0", a=0.45 * sun_a, blur=60)
    ink.fill(ellipse(sx, sy, 62, 62), "#fff4d2", a=sun_a)
    # the clouds, sliding in from the left as cover grows
    for k, (cx0, cy0, s) in enumerate(((-700, 520, 1.6), (-1000, 380, 2.0), (-500, 260, 1.3), (-1300, 600, 2.2))):
        cx = cx0 + cover * (sx - cx0 + 80 * k) + 10 * math.sin(t * 0.3 + k)
        _cloud(ink, cx, cy0 + 40 * k * cover, s, mix("#8f95a3", "#6f7584", k / 3), a=0.95)
    # houses across the street
    for k, (hx, w, h, wall, roof) in enumerate(((-300, 380, 200, "#c9b9a6", "#5a4a4a"), (150, 330, 230, "#a9b7c4", "#4a4f5a"),
                                               (560, 420, 190, "#d8c7a2", "#5c463c"), (1060, 380, 220, "#b5a5b8", "#4c4452"))):
        base = DW_GROUND - 20
        ink.part(poly([(hx, base), (hx + w, base), (hx + w, base - h), (hx, base - h)]), mix(wall, "#8a8f9e", 0.25 + 0.3 * cover),
                 k=0.5, shade=0.0, line_color=LINE_BG)
        rf = poly([(hx - 30, base - h), (hx + w / 2, base - h - 120), (hx + w + 30, base - h)])
        ink.part(rf, roof, k=0.5, shade=0.0, line_color=LINE_BG)
        ink.fill(inter(rf, poly([(hx - 40, base - h - 130), (hx + w + 40, base - h - 130), (hx + w + 40, base - h - 60),
                                 (hx - 40, base - h - 60)])), "#eef2f8", a=0.85)              # frost on the roof
        for j in range(2):
            ink.fill(rrect(hx + 50 + j * (w - 150), base - h + 60, hx + 110 + j * (w - 150), base - h + 130, 4),
                     "#ffd88a" if (k + j) % 3 == 0 else "#4a5266", a=0.9)
    # bare trees, the sun shows through the branches
    rng = np.random.default_rng(6)
    for tx, th in ((700, 520), (980, 460), (60, 420)):
        def branch(x, y, ang, L, w, d):
            x2, y2 = x + L * math.cos(ang), y - L * math.sin(ang)
            ink.line(poly([(x, y), (x2, y2)], closed=False), w, "#3a3236")
            if d > 0:
                for da in (-0.45, 0.38):
                    branch(x2, y2, ang + da + rng.uniform(-0.15, 0.15), L * 0.68, w * 0.66, d - 1)
        branch(tx, DW_GROUND - 10, math.pi / 2, th * 0.42, 3.2, 5)
    # lawn and frost
    ink.fill(poly([(-400, DW_GROUND - 20), (1480, DW_GROUND - 20), (1480, 2400), (-400, 2400)]), "#9aa89a",
             shader=lin(0, DW_GROUND, 0, 1920, ["#b9c4bf", "#8e9d93", "#a6b1ac"]))
    ink.fill(poly([(-400, DW_GROUND - 20), (1480, DW_GROUND - 20), (1480, DW_GROUND + 6), (-400, DW_GROUND + 6)]),
             "#5c6168")                                                                      # the street's far curb
    for _ in range(140):
        gx, gy = rng.uniform(-400, 1480), rng.uniform(DW_GROUND + 30, 1920)
        ink.line(poly([(gx, gy), (gx + rng.uniform(-6, 6), gy - rng.uniform(8, 18))], closed=False), 0.3, "#eef3f6", a=0.8)
    # the driveway: concrete running from the bottom left back toward the street
    drive = poly([(-400, 1100), (520, 1100), (760, 2400), (-400, 2400)])
    ink.fill(drive, "#c9ccd0", shader=lin(0, 1100, 0, 1920, ["#b8bcc4", "#d6d9de"]))
    for y in (1300, 1620):
        ink.line(poly([(-400, y), (560 + (y - 1100) * 0.19, y)], closed=False), 0.4, "#9ea2aa")
    ink.fill(drive, "#ffffff", a=0.18)                                                      # frost sheen
    # the stoop on the right: brick, three steps, an iron rail, the house wall with the porch light
    ink.part(poly([(1060, 400), (1480, 400), (1480, 1400), (1060, 1400)]), "#e9e2d2", k=0.6, shade=0.0, line_color=LINE_BG)
    for y in range(420, 1400, 34):
        ink.line(poly([(1060, y), (1480, y)], closed=False), 0.25, "#cfc6b2")
    ink.part(rrect(1110, 560, 1170, 640, 10), "#2a2a2e", k=0.5, shade=0.0)
    ink.fill(ellipse(1140, 610, 16, 16), "#ffe6a8", a=0.9)
    for k in range(3):
        y0 = CHAD_STEP[1] + k * 130
        ink.part(poly([(600 - k * 60, y0), (1480, y0), (1480, y0 + 130), (600 - k * 60, y0 + 130)]),
                 "#a85440", k=0.7, shade=0.0, line_color=LINE_BG)
        ink.part(poly([(590 - k * 60, y0 - 14), (1480, y0 - 14), (1480, y0 + 8), (590 - k * 60, y0 + 8)]), "#cfcac0",
                 k=0.5, shade=0.0, line_color=LINE_BG)
        for bx in range(600 - k * 60, 1480, 70):
            ink.line(poly([(bx + (k % 2) * 35, y0 + 10), (bx + (k % 2) * 35, y0 + 130)], closed=False), 0.2, "#7a3a2c")
        ink.line(poly([(600 - k * 60, y0 + 70), (1480, y0 + 70)], closed=False), 0.2, "#7a3a2c")
    ink.line(poly([(600, CHAD_STEP[1] - 300), (600, CHAD_STEP[1] - 14)], closed=False), 0.9, "#1f1f24")
    ink.line(smooth([(600, CHAD_STEP[1] - 300), (480, CHAD_STEP[1] - 60), (470, CHAD_STEP[1] + 380)], closed=False),
             0.9, "#1f1f24")
    if snow > 0:
        _snow(ink, t, -400, -400, 1480, 1900, n=int(120 * snow), seed=31, size=(3, 7), speed=(70, 150), a=0.95)


def frosty_car(ink, t=0.0, cleared=0.0):
    """Mom's hatchback, nose toward us on the left: frost over the windshield, a clear patch where she's scraped
    (cleared 0 to 1 grows it)."""
    x, y = CAR_AT
    body = smooth([(x - 300, y), (x - 330, y - 240), (x - 250, y - 360), (x + 460, y - 360), (x + 560, y - 250),
                   (x + 560, y), (x + 520, y + 40), (x - 270, y + 40)], corners={0, 5, 6, 7})
    ink.part(body, "#4f6f8f", k=0.9, shade=0.1, hi=0.06)
    ws = poly([(x - 200, y - 370), (x + 420, y - 370), (x + 340, y - 620), (x - 120, y - 620)])
    roof = smooth([(x - 140, y - 600), (x - 100, y - 650), (x + 360, y - 650), (x + 400, y - 600)], corners={0, 3})
    ink.part(roof, "#4f6f8f", k=0.8, shade=0.08)
    ink.fill(inter(roof, poly([(x - 200, y - 700), (x + 460, y - 700), (x + 460, y - 640), (x - 200, y - 640)])),
             "#f2f5fa")                                                                        # frost on the roof
    ink.part(ws, "#dfe8f2", k=0.8, shade=0.0)
    rng = np.random.default_rng(3)
    for _ in range(60):                                                                       # frost crystals
        fx, fy = rng.uniform(x - 160, x + 380), rng.uniform(y - 600, y - 380)
        ink.line(poly([(fx - 8, fy), (fx + 8, fy)], closed=False), 0.25, "#ffffff")
        ink.line(poly([(fx, fy - 8), (fx, fy + 8)], closed=False), 0.25, "#ffffff")
    if cleared > 0:
        cl = inter(ws, ellipse(x + 40, y - 470, 60 + 170 * cleared, 50 + 90 * cleared))
        ink.fill(cl, "#26344d", shader=lin(0, y - 620, 0, y - 370, ["#3a4a68", "#1c263a"]))
        ink.line(cl, 0.3, "#ffffff", a=0.7)
    ink.line(ws, 0.9)
    for sgn, hx in ((-1, x - 230), (1, x + 470)):                                            # headlights
        ink.part(ellipse(hx, y - 200, 60, 34), "#f4f1e6", k=0.6, shade=0.1, hi=0.2)
    ink.part(rrect(x - 120, y - 170, x + 360, y - 70, 20), "#2a2f3a", k=0.7, shade=0.0)       # grille
    ink.part(rrect(x - 290, y - 40, x + 540, y + 30, 14), "#c9ccd2", k=0.6, shade=0.1, hi=0.15)
    ink.part(rrect(x + 60, y - 40, x + 200, y, 4), "#f2efe2", k=0.4, shade=0.0)              # plate


def driveway_light(ink, t=0.0, cover=0.0):
    """The low sun from the right (warm, raking), going cold and flat as the clouds cover it."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffd59a", a=0.0, shader=radial(DW_SUN[0], DW_SUN[1], 1300,
                                                   [("#ffcf8a", 0.26 * (1 - cover)), ("#ffcf8a", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(540, 1100, 1200, [("#000000", 0.0), ("#0a0d18", 0.40)], [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, [mix("#e6ecf6", "#d9dee8", cover), "#f6f0ea",
                                                         mix("#ffe6c8", "#e3e6ee", cover)], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ office holiday party (Dec 18, toon_sweater)

OFFICE_DESK = 1320
PANEL = (540, 60)                         # the fluorescent ceiling panel over the desks
CHASE = ["#ff5a5a", "#ffd35a", "#6ad0ff", "#8cff8a", "#ff9a3c", "#c48cff"]


def chase_on(t, i, n=3):
    """The cheap string on the cubicle wall chases: one bulb in three lit, stepping 8 times a second."""
    return 1.0 if (i + int(t * 8)) % n == 0 else 0.25


def office_party(ink, t=0.0, font=None):
    """An office at about 6 pm on party day: grey-blue walls, a window onto the city at night (right), a cubicle
    partition across the back with a chasing string of coloured lights tacked along its top, a paper banner
    UGLY SWEATER CONTEST, a whiteboard with a sign-up list, a fluorescent panel overhead."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#9aa3b4", shader=lin(0, -400, 0, OFFICE_DESK, ["#7d8698", "#a7afbe", "#929bad"], [0, 0.55, 1]))
    # ceiling grid and the panel
    ink.fill(poly([(-400, -400), (1480, -400), (1480, 120), (-400, 120)]), "#c9ccd2")
    for x in range(-400, 1480, 220):
        ink.line(poly([(x, -400), (x, 120)], closed=False), 0.3, "#9a9ea8")
    ink.line(poly([(-400, 120), (1480, 120)], closed=False), 0.5, "#8a8e98")
    px, py = PANEL
    ink.part(rrect(px - 260, py - 50, px + 260, py + 40, 4), "#f4f8ff", k=0.5, shade=0.0, line_color=LINE_BG)
    for k in range(1, 6):
        ink.line(poly([(px - 260 + k * 87, py - 50), (px - 260 + k * 87, py + 40)], closed=False), 0.25, "#c9d2e0")
    ink.fill(ellipse(px, py + 60, 420, 90), "#eaf2ff", a=0.45, blur=40)
    # the window, right: the city at night
    wx0, wy0, wx1, wy1 = 760, 190, 1300, 760
    win = poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)])
    ink.fill(win, "#0f1630", shader=lin(0, wy0, 0, wy1, ["#0b1128", "#1c2550", "#3a3560"]))
    ink.c.save()
    ink.c.clipPath(win, doAntiAlias=True)
    rng = np.random.default_rng(12)
    for k in range(9):                                                        # towers with lit windows
        bx = wx0 - 20 + k * 66
        top = wy0 + 120 + int(rng.uniform(0, 260))
        ink.fill(poly([(bx, top), (bx + 58, top), (bx + 58, wy1), (bx, wy1)]), "#1a1f38")
        for yy in range(top + 16, wy1, 28):
            for xx in range(bx + 8, bx + 52, 14):
                if rng.uniform() < 0.45:
                    ink.fill(rrect(xx, yy, xx + 7, yy + 10, 1), "#ffd88a", a=0.75)
    _snow(ink, t, wx0, wy0, wx1, wy1, n=30, seed=41, size=(1.6, 3.0), speed=(40, 80), a=0.6)
    ink.c.restore()
    ink.part(minus(poly([(wx0 - 24, wy0 - 24), (wx1 + 24, wy0 - 24), (wx1 + 24, wy1 + 24), (wx0 - 24, wy1 + 24)]), win),
             "#d5d8de", k=0.6, shade=0.1, hi=0.1, line_color=LINE_BG)
    ink.part(poly([(wx0 + 260, wy0), (wx0 + 276, wy0), (wx0 + 276, wy1), (wx0 + 260, wy1)]), "#d5d8de", k=0.4,
             shade=0.1, line_color=LINE_BG)
    # whiteboard, left, with the sign-up list
    ink.part(rrect(-120, 260, 300, 600, 8), "#f6f7f9", k=0.7, shade=0.06, hi=0.05, line_color=LINE_BG)
    ink.part(rrect(-120, 590, 300, 612, 4), "#b8bcc6", k=0.5, shade=0.1, line_color=LINE_BG)
    for k in range(6):
        ink.line(smooth([(-60, 330 + k * 42), (40 + 30 * (k % 3), 326 + k * 42), (120 + 40 * (k % 2), 332 + k * 42)],
                        closed=False), 0.45, ["#2b5fd0", "#c23a3a", "#2b8a4a"][k % 3], a=0.8)
        ink.fill(ellipse(-84, 330 + k * 42, 5, 5), "#2a2a2e")
    # the banner, hung across the top on string, slightly sagging
    bx0, bx1, by = 40, 1040, 150
    ink.line(smooth([(bx0 - 40, by - 30), (540, by + 10), (bx1 + 40, by - 30)], closed=False), 0.35, "#6a6a70")
    letters = "UGLY SWEATER CONTEST"
    n = len(letters)
    for i, ch in enumerate(letters):
        u = (i + 0.5) / n
        x = bx0 + u * (bx1 - bx0)
        y = by + 34 * math.sin(u * math.pi)
        rot = 6 * math.sin(i * 2.1)
        if ch == " ":
            continue
        pen = ["#c23a3a", "#2b8a4a", "#e8c04a"][i % 3]
        ink.c.save()
        ink.c.translate(x, y)
        ink.c.rotate(rot)
        ink.part(poly([(-24, 0), (24, 0), (24, 56), (0, 70), (-24, 56)]), pen, k=0.5, shade=0.08, line_color=LINE_BG)
        if font is not None:
            p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1, 1, 1, 1))
            w = font.measureText(ch)
            ink.c.drawString(ch, -w / 2, 46, font, p)
        ink.c.restore()
    # the cubicle partition across the back, fabric with an aluminium cap
    cy0 = 820
    ink.part(poly([(-400, cy0), (1480, cy0), (1480, OFFICE_DESK + 40), (-400, OFFICE_DESK + 40)]), "#6f7b8f", k=0.7,
             shade=0.06, line_color=LINE_BG)
    rng2 = np.random.default_rng(3)
    for _ in range(260):                                                      # fabric fleck
        x0, y0 = rng2.uniform(-380, 1460), rng2.uniform(cy0 + 30, OFFICE_DESK + 30)
        ink.fill(ellipse(x0, y0, 2.2, 2.2), "#5c677a", a=0.6)
    for x in (120, 760):
        ink.line(poly([(x, cy0 + 20), (x, OFFICE_DESK + 40)], closed=False), 0.4, "#56617a")
    ink.part(rrect(-400, cy0 - 18, 1480, cy0 + 14, 6), "#c9ccd2", k=0.5, shade=0.1, hi=0.15, line_color=LINE_BG)
    # a sticky note and a pinned printout
    ink.part(poly([(180, 900), (250, 896), (254, 964), (184, 968)]), "#ffe66b", k=0.4, shade=0.06, line_color=LINE_BG)
    ink.part(poly([(940, 900), (1060, 904), (1056, 1060), (936, 1056)]), "#f6f4ee", k=0.4, shade=0.05, line_color=LINE_BG)
    for k in range(5):
        ink.line(poly([(956, 930 + k * 22), (1036, 932 + k * 22)], closed=False), 0.3, "#8a8e98")
    # the chasing string tacked along the partition cap
    pts = []
    m = 30
    for i in range(m):
        u = i / (m - 1)
        pts.append((-360 + u * 1800, cy0 + 22 + 18 * math.sin(u * math.pi * 7) ** 2))
    ink.line(smooth(pts, closed=False), 0.35, "#1f3322")
    for i, (bx, by2) in enumerate(pts):
        on = chase_on(t, i)
        cl = CHASE[i % len(CHASE)]
        ink.fill(ellipse(bx, by2 + 12, 7, 11), cl, a=0.45 + 0.55 * on)
        ink.fill(ellipse(bx, by2 + 12, 24, 24), cl, a=0.45 * (on - 0.25), blur=12)


def office_desk(ink, t=0.0, font=None):
    """The desk cluster in front (it hides them from the chest down): grey laminate with a dark edge, the punch bowl
    with a ladle, a sad desk plant wearing tinsel, a plate of cookies, a keyboard, paper cups."""
    from toon2d import capsule
    top = poly([(-400, OFFICE_DESK), (1480, OFFICE_DESK), (1480, 2400), (-400, 2400)])
    ink.fill(top, "#c9c6bf", shader=lin(0, OFFICE_DESK, 0, 1920, ["#d6d3cc", "#aeaaa2"]))
    ink.part(rrect(-400, OFFICE_DESK - 8, 1480, OFFICE_DESK + 22, 6), "#5d5f66", k=0.6, shade=0.1, hi=0.1)
    ink.fill(ellipse(PANEL[0], OFFICE_DESK + 220, 620, 200), "#eef4ff", a=0.25, blur=60, mode=skia.BlendMode.kScreen)
    # punch bowl, centre
    bx, by = 560, OFFICE_DESK + 40
    ink.fill(ellipse(bx, by + 30, 150, 26), "#000000", a=0.15, blur=10)
    bowl = smooth([(bx - 130, by - 90), (bx + 130, by - 90), (bx + 100, by - 10), (bx + 40, by + 20), (bx - 40, by + 20),
                   (bx - 100, by - 10)], corners={0, 1})
    ink.part(bowl, "#c4e0ea", k=0.7, shade=0.08, hi=0.2)
    ink.fill(inter(bowl, poly([(bx - 140, by - 70), (bx + 140, by - 70), (bx + 140, by + 30), (bx - 140, by + 30)])),
             "#d2304a", a=0.85)
    ink.fill(ellipse(bx, by - 86, 130, 16), "#e2506a", a=0.9)
    ink.line(smooth([(bx + 40, by - 86), (bx + 80, by - 170), (bx + 110, by - 190)], closed=False), 0.8, "#c9ccd2")
    # paper cups
    for k, cx in enumerate((760, 820)):
        ink.part(poly([(cx - 24, by - 70), (cx + 24, by - 70), (cx + 18, by + 4), (cx - 18, by + 4)]),
                 ["#e84a4a", "#3a9a5a"][k], k=0.6, shade=0.12, hi=0.06)
    # cookies on a paper plate, left of the bowl
    ink.part(ellipse(300, by + 10, 120, 30), "#f7f5ee", k=0.6, shade=0.08)
    rng = np.random.default_rng(6)
    for i in range(6):
        x0, y0 = 300 + rng.uniform(-70, 70), by + rng.uniform(-6, 18)
        ink.part(ellipse(x0, y0, 30, 12), "#c98b4a", k=0.4, shade=0.12)
        for _ in range(3):
            ink.fill(ellipse(x0 + rng.uniform(-18, 18), y0 + rng.uniform(-5, 5), 3, 2), ["#e84a4a", "#3a9a5a", "#ffffff"][i % 3])
    # the sad plant in tinsel, far right
    px, py = 1010, OFFICE_DESK + 20
    ink.part(poly([(px - 50, py - 80), (px + 50, py - 80), (px + 40, py + 10), (px - 40, py + 10)]), "#b86a44", k=0.6,
             shade=0.12)
    for a, L in ((-0.5, 150), (-0.1, 190), (0.3, 130), (0.7, 100)):
        tip = (px + L * math.sin(a), py - 80 - L * math.cos(a) * 0.9)
        ink.line(smooth([(px, py - 80), ((px + tip[0]) / 2 + 20, (py - 80 + tip[1]) / 2), tip], closed=False), 0.6, "#4a6a2a")
        ink.part(smooth([tip, (tip[0] + 30, tip[1] + 34), (tip[0] + 6, tip[1] + 50), (tip[0] - 14, tip[1] + 20)]),
                 "#7a8a3a", k=0.4, shade=0.12)
    tin = [(px - 70 + k * 14, py - 140 + 30 * math.sin(k * 0.8)) for k in range(11)]
    ink.line(smooth(tin, closed=False), 1.2, "#e8c04a", a=0.9)
    for k, (x0, y0) in enumerate(tin):
        ink.fill(ellipse(x0, y0, 5, 5), "#fff3b0", a=0.5 + 0.5 * (math.sin(t * 6 + k) > 0))
    # a keyboard, front left
    ink.part(poly([(-60, OFFICE_DESK + 220), (260, OFFICE_DESK + 210), (270, OFFICE_DESK + 300), (-60, OFFICE_DESK + 312)]),
             "#2f3036", k=0.6, shade=0.1, hi=0.06)


def office_light(ink, t=0.0):
    """After everything: the cool fluorescent wash from the panel, the chasing bulbs' colour stepping across the
    partition behind them, dark at the edges."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#e8f0ff", a=0.0, shader=radial(PANEL[0], 700, 900, [("#e6eeff", 0.18), ("#e6eeff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    step = int(t * 8) % 3
    for k in range(3):
        x = -300 + (k * 3 + step) * 200
        cl = CHASE[(k * 2 + step) % len(CHASE)]
        ink.fill(full, cl, a=0.0, shader=radial(x, 860, 260, [(cl, 0.10), (cl, 0.0)]), mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(540, 1000, 1080, [("#000000", 0.0), ("#060812", 0.5)], [0.35, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#eef0ff", "#f4f0ea", "#eaf0fa"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ living room lit by the tree (Dec 18, toon_lightbill)

LR_FLOOR = 1290
LR_TREE = (90, 1290)                      # base of the 6 foot tree, left
LR_TREE_HW = (1050, 240)
LR_OUTLET = (350, 1150)                    # the wall outlet between the tree and mom
LR_WIN = (600, 300, 1020, 820)             # the window behind the couch: snow, moonlight
MOM_LR = (520, 1760)
CHAD_LR = (960, 1480)
LED_COLS = ["#ff4a5a", "#ffd34a", "#4ac8ff", "#6aff8a", "#ffffff", "#ff8a3c", "#c48cff"]


def living_room(ink, t=0.0, lit=1.0):
    """A small living room at night. The tree's LED string is the only light that's on; with it off the room drops
    to the cold blue of the snow outside. Wallpaper with a faint stripe, a framed photo, the couch, a rug."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    wall_on, wall_off = "#c9a98a", "#3a4258"
    ink.fill(poly([(-400, -400), (1480, -400), (1480, LR_FLOOR), (-400, LR_FLOOR)]), mix(wall_off, wall_on, lit))
    for x in range(-400, 1480, 70):
        ink.fill(poly([(x, -400), (x + 22, -400), (x + 22, LR_FLOOR), (x, LR_FLOOR)]), "#000000", a=0.05)
    ink.part(rrect(-400, LR_FLOOR - 40, 1480, LR_FLOOR + 6, 2), mix("#2a2e3c", "#f0e6d6", lit), k=0.5, shade=0.05,
             line_color=LINE_BG)                                                           # baseboard
    ink.fill(poly([(-400, LR_FLOOR), (1480, LR_FLOOR), (1480, 2400), (-400, 2400)]), mix("#262a38", "#8a5a3a", lit))
    for k in range(10):                                                                     # floorboards
        yy = LR_FLOOR + 30 + k * (40 + k * 8)
        ink.line(poly([(-400, yy), (1480, yy)], closed=False), 0.25, "#000000", a=0.35)
    ink.part(ellipse(560, 1780, 620, 150), mix("#3a3048", "#8a3a3a", lit), k=0.6, shade=0.05, line_color=LINE_BG)  # rug
    ink.line(ellipse(560, 1780, 560, 124), 0.3, mix("#5a5068", "#d8b88a", lit))
    # the window: snow under a moon, frost in the corners
    x0, y0, x1, y1 = LR_WIN
    win = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    ink.fill(win, "#16204a", shader=lin(0, y0, 0, y1, ["#0e1636", "#24306a", "#4a5a90"]))
    ink.c.save()
    ink.c.clipPath(win, doAntiAlias=True)
    ink.fill(ellipse(930, 400, 40, 40), "#f4f6ff")
    ink.fill(ellipse(930, 400, 110, 110), "#c8d4ff", a=0.3, blur=30)
    ink.fill(smooth([(x0 - 20, 700), (720, 660), (880, 690), (x1 + 20, 650), (x1 + 20, y1 + 20), (x0 - 20, y1 + 20)],
                    corners={4, 5}), "#cfd8f0")
    for k, (fx, fh) in enumerate(((660, 220), (760, 160), (980, 260))):                    # pines outside
        ink.fill(smooth(_tree_pts(fx, 700, fh, fh * 0.35), corners=set(range(21))), "#1a2a3a")
    _snow(ink, t, x0, y0, x1, y1, n=50, seed=61, size=(1.8, 3.6), speed=(40, 90), a=0.85)
    ink.c.restore()
    for xx in ((x0 + x1) / 2,):
        ink.part(poly([(xx - 9, y0), (xx + 9, y0), (xx + 9, y1), (xx - 9, y1)]), mix("#4a5068", "#f2ece0", lit), k=0.5,
                 shade=0.1, line_color=LINE_BG)
    ink.part(minus(poly([(x0 - 26, y0 - 26), (x1 + 26, y0 - 26), (x1 + 26, y1 + 30), (x0 - 26, y1 + 30)]), win),
             mix("#4a5068", "#f2ece0", lit), k=0.6, shade=0.1, hi=0.08, line_color=LINE_BG)
    for sx in (x0 - 90, x1 + 10):                                                          # curtains
        ink.part(smooth([(sx, y0 - 50), (sx + 80, y0 - 50), (sx + 70, y1 + 120), (sx + 10, y1 + 140)], corners={0, 1}),
                 mix("#3a3050", "#7a2a34", lit), k=0.6, shade=0.1, line_color=LINE_BG)
    # a framed photo on the wall, left of the window
    ink.part(rrect(410, 420, 530, 560, 4), mix("#2a2a34", "#5a3a24", lit), k=0.6, shade=0.08, line_color=LINE_BG)
    ink.fill(rrect(426, 436, 514, 544, 2), mix("#4a5068", "#d8c8a8", lit))
    ink.fill(ellipse(470, 480, 18, 20), mix("#3a3a44", "#a87858", lit))
    ink.fill(ellipse(470, 540, 34, 24), mix("#3a3a44", "#4a6a8a", lit))
    # the wall outlet, and the tree's cord from the floor to it (drawn by the episode when unplugged)
    ox, oy = LR_OUTLET
    ink.part(rrect(ox - 26, oy - 40, ox + 26, oy + 40, 6), mix("#8a8e9a", "#f4f0e8", lit), k=0.5, shade=0.08,
             line_color=LINE_BG)
    for dy in (-16, 16):
        ink.fill(rrect(ox - 10, oy + dy - 8, ox + 10, oy + dy + 8, 3), "#1d1d22", a=0.8)
    # the couch behind the chad
    cx = CHAD_LR[0]
    back = smooth([(cx - 300, 1500), (cx - 290, 1120), (cx - 240, 1080), (cx + 400, 1080), (cx + 440, 1120),
                   (cx + 450, 1500)], corners={0, 5})
    ink.part(back, mix("#2a3448", "#4a6a6a", lit), k=0.8, shade=0.08, hi=0.04, line_color=LINE_BG)
    ink.line(smooth([(cx + 60, 1100), (cx + 64, 1300), (cx + 60, 1460)], closed=False), 0.4, "#000000", a=0.3)
    ink.part(rrect(cx - 300, 1460, cx + 450, 1600, 30), mix("#2e3a50", "#557878", lit), k=0.8, shade=0.08,
             line_color=LINE_BG)                                                           # seat
    ink.part(rrect(cx - 360, 1260, cx - 240, 1640, 40), mix("#26304a", "#4a6a6a", lit), k=0.8, shade=0.1, hi=0.05,
             line_color=LINE_BG)                                                           # arm
    ink.part(rrect(cx - 220, 1180, cx - 90, 1330, 30), mix("#3a3040", "#a84a3a", lit), k=0.6, shade=0.1,
             line_color=LINE_BG)                                                           # throw pillow


def led_tree(ink, t=0.0, lit=1.0):
    """The 6 foot tree: dark green, a string of small LEDs, a star; each bulb twinkles a little when it's on."""
    x, y = LR_TREE
    h, w = LR_TREE_HW
    ink.part(poly([(x - 90, y - 10), (x + 90, y - 10), (x + 70, y + 60), (x - 70, y + 60)]), "#7a2a2a", k=0.6,
             shade=0.1)                                                                    # the pot wrap
    tree = smooth(_tree_pts(x, y - 20, h, w), corners=set(range(21)))
    ink.part(tree, mix("#14241e", "#2a5a3c", lit), k=0.8, shade=0.08)
    rng = np.random.default_rng(23)
    for k in range(60):                                                                    # needle tufts
        v = rng.uniform(0.08, 0.98)
        half = w * (0.15 + 0.85 * v) * 0.8
        px, py = x + rng.uniform(-half, half), y - 20 - h + v * h
        ink.line(smooth([(px - 18, py), (px, py + 10), (px + 18, py)], closed=False), 0.3, "#0e1a14", a=0.6)
    for i, (bx, by, ci) in enumerate(tree_bulbs(x, y - 20, h, w, n=110)):
        tw = 0.8 + 0.2 * math.sin(t * 5 + i * 1.7)
        c = LED_COLS[i % len(LED_COLS)]
        ink.fill(ellipse(bx, by, 5.5, 5.5), mix("#1e2228", c, lit * tw))
    star = [(x + (54 if i % 2 == 0 else 22) * math.sin(i * math.pi / 5),
             y - 20 - h - 14 - (54 if i % 2 == 0 else 22) * math.cos(i * math.pi / 5)) for i in range(10)]
    ink.part(poly(star), mix("#4a4632", "#ffe27a", lit), k=0.6, shade=0.05)


def lr_cord(ink, plug, lit=1.0):
    """The tree's green cord from the trunk to the plug (in the outlet or in mom's hand)."""
    x, y = LR_TREE
    px, py = plug
    sag = max(py, y) + 120
    ink.line(smooth([(x + 40, y + 20), (x + 120, y + 40), ((x + px) / 2 + 40, sag), (px - 10, py + 40), (px, py + 10)],
                    closed=False), 0.55, "#1f4a2a")


def living_light(ink, t=0.0, lit=1.0, phone=0.0):
    """The tree's warm-and-coloured glow when on, bulb bloom, and the cold moonlight from the window when off."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    x, y = LR_TREE
    h, w = LR_TREE_HW
    if lit > 0:
        ink.fill(full, "#ffffff", shader=radial(x, y - 450, 1250, [("#ffd890", 0.42 * lit), ("#ff8a7a", 0.12 * lit),
                                                                   ("#ff8a7a", 0.0)], [0.0, 0.5, 1.0]),
                 mode=skia.BlendMode.kScreen)
        for i, (bx, by, ci) in enumerate(tree_bulbs(x, y - 20, h, w, n=110)):
            ink.fill(ellipse(bx, by, 16, 16), LED_COLS[i % len(LED_COLS)], a=0.4 * lit, blur=9)
        ink.fill(ellipse(x, y - 20 - h - 14, 120, 120), "#ffe9a0", a=0.45 * lit, blur=40)
    x0, y0, x1, y1 = LR_WIN
    ink.fill(full, "#ffffff", shader=radial((x0 + x1) / 2, 700, 900, [("#9ab0ff", 0.22 * (1 - 0.6 * lit)),
                                                                      ("#9ab0ff", 0.0)]), mode=skia.BlendMode.kScreen)
    if phone > 0:
        ink.fill(full, "#ffffff", shader=radial(CHAD_LR[0] - 60, CHAD_LR[1] - 220, 420,
                                                [("#bfe0ff", 0.25 * phone), ("#bfe0ff", 0.0)]),
                 mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", a=0.0, shader=radial(540 - 200 * lit, 1000, 1150,
                                                   [("#000000", 0.0), ("#05070f", 0.55 + 0.2 * (1 - lit))], [0.3, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, [mix("#c8d4ff", "#ffe2c0", lit), "#e8e4f0", "#c8d0f0"],
                                         [0.0, 0.5, 1.0]), mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ kitchen table, wrapping day (Dec 19, toon_wrap)

KT_TABLE = 1320
KT_WIN = (350, 330, 760, 830)             # the window over the sink: snowy daylight, the named light
LUMP_AT = (545, KT_TABLE + 70)
NEAT_AT = (965, KT_TABLE + 60)
_WRAP_FONT = {}


def _wf(size):
    if size not in _WRAP_FONT:
        import common
        _WRAP_FONT[size] = common.font("Bricolage-800", size)
    return _WRAP_FONT[size]


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _say(ink, text, cx, y, size, color="#ffffff", a=1.0):
    f = _wf(size)
    c = _hex(color)
    ink.c.drawString(text, cx - f.measureText(text) / 2, y, f,
                     skia.Paint(AntiAlias=True, Color4f=skia.Color4f(c[0], c[1], c[2], a)))


def kitchen(ink, t=0.0):
    """A lived-in kitchen on a snowy Saturday around noon: sage cabinets, cream tile, a window over the sink with snow
    coming down, a kettle steaming on the stove, a fridge with magnets and a kid's drawing."""
    ink.fill(poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)]), "#e9dcc0",
             shader=lin(0, -200, 0, KT_TABLE, ["#cdbd9c", "#eadfc6", "#d8c8a6"], [0, 0.5, 1]))
    for k in range(9):                                                        # tile splashback
        ink.line(poly([(-400, 850 + k * 34), (1480, 850 + k * 34)], closed=False), 0.22, "#b9a57e", a=0.6)
    for k in range(34):
        ink.line(poly([(-400 + k * 56, 850), (-400 + k * 56, 1120)], closed=False), 0.2, "#b9a57e", a=0.5)
    sage = "#6f8a72"
    for x0, x1 in ((-400, -130), (-124, 146), (150, 318), (792, 900)):        # wall cabinets either side of the window
        ink.part(rrect(x0, 120, x1, 780, 6), sage, k=0.6, shade=0.04, hi=0.02, line_color=LINE_BG)
        ink.line(rrect(x0 + 26, 150, x1 - 26, 750, 4), 0.35, "#4f6a54")
        ink.part(ellipse(x1 - 16, 700, 8, 8), "#d9b45a", k=0.4, shade=0.15, line_color=LINE_BG)
    ink.part(poly([(-400, 90), (900, 90), (900, 126), (-400, 126)]), "#58725c", k=0.5, shade=0.05, line_color=LINE_BG)
    # the window
    x0, y0, x1, y1 = KT_WIN
    win = poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    ink.fill(win, "#cfe3f4", shader=lin(0, y0, 0, y1, ["#b9d4ec", "#e4f0fa", "#fbfdff"]))
    ink.c.save()
    ink.c.clipPath(win, doAntiAlias=True)
    for fx, fh in ((390, 250), (470, 330), (640, 280), (730, 360)):
        ink.fill(smooth(_tree_pts(fx, 770, fh, fh * 0.36), corners=set(range(21))), "#8fa9b4")
    ink.fill(smooth([(x0 - 20, 760), (500, 735), (650, 765), (x1 + 20, 730), (x1 + 20, y1 + 20), (x0 - 20, y1 + 20)],
                    corners={4, 5}), "#ffffff")
    _snow(ink, t, x0, y0, x1, y1, n=60, seed=88, size=(2.2, 5.0), speed=(60, 130), a=0.95)
    ink.c.restore()
    mx = (x0 + x1) / 2
    ink.part(poly([(mx - 8, y0), (mx + 8, y0), (mx + 8, y1), (mx - 8, y1)]), "#f6f1e6", k=0.4, shade=0.1, line_color=LINE_BG)
    ink.part(minus(poly([(x0 - 24, y0 - 24), (x1 + 24, y0 - 24), (x1 + 24, y1 + 24), (x0 - 24, y1 + 24)]), win), "#f6f1e6",
             k=0.6, shade=0.08, line_color=LINE_BG)
    for i in range(12):                                                       # gingham valance
        c = "#c9463e" if i % 2 == 0 else "#f6e9dc"
        u0 = x0 - 24 + i * (x1 - x0 + 48) / 12
        u1 = u0 + (x1 - x0 + 48) / 12
        ink.part(smooth([(u0, y0 - 40), (u1, y0 - 40), (u1, y0 + 48), ((u0 + u1) / 2, y0 + 66), (u0, y0 + 48)],
                        corners={0, 1, 2, 4}), c, k=0.35, shade=0.04, line_color=LINE_BG)
    # counter, tap, kettle on the stove
    ink.part(poly([(-400, 1100), (920, 1100), (920, 1150), (-400, 1150)]), "#f2ede2", k=0.6, shade=0.05, line_color=LINE_BG)
    ink.part(poly([(-400, 1150), (920, 1150), (920, KT_TABLE + 60), (-400, KT_TABLE + 60)]), sage, k=0.5, shade=0.03,
             line_color=LINE_BG)
    tap = smooth([(555, 1100), (555, 960), (600, 925), (640, 960), (640, 990)], closed=False)
    ink.line(tap, 4.2, LINE_BG)
    ink.line(tap, 3.0, "#b4bbc5")
    ink.part(smooth([(30, 1096), (20, 1020), (60, 960), (130, 960), (172, 1020), (160, 1096)], corners={0, 5}), "#c9463e",
             k=0.7, shade=0.1, hi=0.06, line_color=LINE_BG)
    ink.line(smooth([(50, 968), (95, 910), (142, 968)], closed=False), 1.3, "#2a2a2e")
    for k in range(3):
        ph = (t * 0.5 + k / 3) % 1
        ink.fill(ellipse(188 + 14 * math.sin(t + k), 1000 - ph * 170, 16 + 24 * ph, 14 + 20 * ph), "#ffffff",
                 a=0.35 * (1 - ph), blur=10)
    # the fridge, right, with magnets and a drawing
    ink.part(rrect(912, 250, 1480, KT_TABLE + 80, 26), "#e8ebee", k=0.8, shade=0.05, hi=0.03, line_color=LINE_BG)
    ink.line(poly([(914, 620), (1480, 620)], closed=False), 0.6, "#8f959c")
    for ya, yb in ((440, 590), (660, 900)):
        ink.part(rrect(936, ya, 954, yb, 8), "#b9bec5", k=0.5, shade=0.12, line_color=LINE_BG)
    ink.part(poly([(1000, 690), (1150, 680), (1158, 850), (1006, 858)]), "#fffdf4", k=0.4, shade=0.03, line_color=LINE_BG)
    ink.line(smooth([(1030, 820), (1050, 750), (1078, 820)], closed=False), 0.6, "#3a9a5a")
    ink.line(ellipse(1112, 780, 18, 18), 0.6, "#e84a4a")
    ink.fill(ellipse(1078, 692, 10, 10), "#e84a4a")


def neat_gift(ink, x, y, w=210, h=150, paper="#24513f", ribbon="#e8c04a", bow=True):
    """Her kind of present: square corners, a satin ribbon, a full bow. x, y is the bottom centre."""
    ink.fill(ellipse(x, y + 4, w * 0.6, 16), "#000000", a=0.22, blur=9)
    ink.part(poly([(x - w / 2, y - h), (x + w / 2, y - h), (x + w / 2, y), (x - w / 2, y)]), paper, k=0.8, shade=0.05, hi=0.03)
    for i in range(4):
        for j in range(3):
            ink.fill(ellipse(x - w * 0.38 + i * w * 0.25, y - h * 0.82 + j * h * 0.32, 5, 5), "#d8e6c8", a=0.6)
    ink.part(poly([(x - 13, y - h), (x + 13, y - h), (x + 13, y), (x - 13, y)]), ribbon, k=0.5, shade=0.1)
    ink.part(poly([(x - w / 2, y - h * 0.58), (x + w / 2, y - h * 0.58), (x + w / 2, y - h * 0.42),
                   (x - w / 2, y - h * 0.42)]), ribbon, k=0.5, shade=0.1)
    if not bow:
        return
    for sg in (-1, 1):
        ink.part(smooth([(x, y - h), (x + sg * 34, y - h - 54), (x + sg * 80, y - h - 46), (x + sg * 66, y - h - 8)],
                        corners={0}), ribbon, k=0.7, shade=0.12, hi=0.08)
        ink.part(poly([(x, y - h), (x + sg * 20, y - h), (x + sg * 54, y - h + 46), (x + sg * 34, y - h + 44)]), ribbon,
                 k=0.5, shade=0.12)
    ink.part(ellipse(x, y - h - 6, 17, 15), ribbon, k=0.7, shade=0.14, hi=0.1)


def lump_gift(ink, x, y, s=1.0, puff=0.0):
    """His: no corners anywhere, a window torn through to the cardboard, brown tape in every direction, a shoelace
    for ribbon, marker on a sticky note. puff (0..1) swells it just before it gives way."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s * (1 + 0.12 * puff), s * (1 + 0.16 * puff))
    ink.fill(ellipse(0, 4, 150, 18), "#000000", a=0.24, blur=9)
    body = smooth([(-120, 0), (-146, -60), (-118, -118), (-142, -168), (-80, -158), (-38, -196), (14, -168), (66, -204),
                   (92, -160), (146, -152), (122, -98), (150, -44), (118, 2), (30, -8)], corners={0, 3, 7, 9, 11, 12})
    ink.part(body, "#cf3a3a", k=1.0, shade=0.08, hi=0.04)
    c.save()
    c.clipPath(body, doAntiAlias=True)
    for px, py, r in ((-100, -40, 20), (-60, -110, -35), (0, -50, 50), (60, -130, 10), (104, -60, -60),
                      (-20, -150, 80), (40, -20, -15), (-120, -130, 5)):
        c.save()                                                              # the print: white trees, every way up
        c.translate(px, py)
        c.rotate(r)
        ink.fill(poly([(0, -22), (16, 10), (-16, 10)]), "#f6ece0", a=0.9)
        c.restore()
    for a, b in (((-140, -70), (-60, -90)), ((-40, -190), (-10, -120)), ((70, -200), (50, -140)), ((140, -50), (80, -70)),
                 ((-110, 0), (-70, -40)), ((20, -8), (36, -60))):
        ink.line(poly([a, b], closed=False), 0.5, "#8f2226")                  # creases
    c.restore()
    hole = smooth([(-34, -96), (4, -112), (34, -92), (44, -60), (10, -44), (-28, -54)], corners={0, 1, 2, 3, 4, 5})
    ink.part(hole, "#b98a55", k=0.6, shade=0.1)
    ink.line(poly([(-20, -70), (30, -78)], closed=False), 0.3, "#8a6236")
    for tx, ty, r, L in ((-82, -70, -28, 150), (84, -96, 36, 170), (-10, -146, 8, 190), (30, -26, -12, 180), (-100, -130, 70, 90)):
        c.save()
        c.translate(tx, ty)
        c.rotate(r)
        ink.part(poly([(-L / 2, -13), (L / 2, -15), (L / 2 - 5, 0), (L / 2, 14), (-L / 2, 13), (-L / 2 + 6, 2)]), "#c9a066",
                 k=0.45, shade=0.06, hi=0.06)
        c.restore()
    ink.line(smooth([(-150, -92), (-60, -128), (30, -120), (148, -116)], closed=False), 1.3, "#f4f3ee")     # the shoelace
    for sg in (-1, 1):
        ink.line(smooth([(16, -122), (16 + sg * 44, -172), (16 + sg * 62, -130), (16, -122)], closed=False), 1.1, "#f4f3ee")
    c.save()
    c.translate(-78, -22)
    c.rotate(-9)
    ink.part(poly([(-44, -34), (44, -34), (44, 34), (-44, 34)]), "#ffe66b", k=0.5, shade=0.05)
    _say(ink, "TO:", 0, -6, 24, "#26262c")
    _say(ink, "BABE", 0, 22, 27, "#26262c")
    c.restore()
    c.restore()


def okayest_mug(ink, x, y, s=1.0):
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ink.fill(ellipse(0, 2, 100, 14), "#000000", a=0.22, blur=8)
    handle = smooth([(84, -130), (138, -122), (136, -52), (84, -36)], closed=False)
    ink.line(handle, 4.4)
    ink.line(handle, 2.8, "#fbfaf6")
    ink.part(smooth([(-92, -170), (92, -170), (86, -10), (70, 0), (-70, 0), (-86, -10)], corners={0, 1}), "#fbfaf6", k=0.9,
             shade=0.07)
    ink.part(ellipse(0, -170, 92, 17), "#d8d4ca", k=0.8, shade=0.0)
    _say(ink, "WORLD'S", 0, -112, 30, "#26262c")
    _say(ink, "OKAYEST", 0, -74, 33, "#cf3a3a")
    _say(ink, "GIRLFRIEND", 0, -42, 24, "#26262c")
    c.restore()


def kitchen_table(ink, t=0.0, lump=1.0, puff=0.0, mug=0.0):
    """The table in front: oak, his crime scene on the left (paper scraps, tape), her neat stack on the right. lump 0
    hides his present; mug (0..1) is the mug standing in the torn paper."""
    top = poly([(-400, KT_TABLE), (1480, KT_TABLE), (1480, 2400), (-400, 2400)])
    ink.fill(top, "#9a6238", shader=lin(0, KT_TABLE, 0, 1960, ["#b0764a", "#7d4c2a"]))
    for k in range(7):
        yy = KT_TABLE + 60 + k * 62
        ink.line(smooth([(-400, yy), (200, yy + 8), (760, yy - 6), (1480, yy + 4)], closed=False), 0.3, "#6a3f22", a=0.5)
    ink.part(rrect(-400, KT_TABLE - 6, 1480, KT_TABLE + 14, 5), "#c08a5a", k=0.6, shade=0.1, hi=0.1)
    ink.fill(poly([(380, KT_TABLE + 20), (800, KT_TABLE + 20), (900, 1700), (300, 1700)]), "#eaf4ff", a=0.16, blur=30,
             mode=skia.BlendMode.kScreen)                                     # window light lying on the wood
    rng = np.random.default_rng(19)
    for i in range(13):                                                       # scraps and tape curls
        px, py = rng.uniform(40, 620), KT_TABLE + rng.uniform(50, 230)
        r = rng.uniform(18, 46)
        ink.part(poly([(px - r, py - r * 0.3), (px + r * 0.4, py - r * 0.5), (px + r, py + r * 0.2), (px - r * 0.2, py + r * 0.5)]),
                 ["#cf3a3a", "#cf3a3a", "#f6ece0", "#c9a066"][i % 4], k=0.45, shade=0.08)
    ink.part(rrect(-120, KT_TABLE + 96, 270, KT_TABLE + 150, 27), "#cf3a3a", k=0.8, shade=0.12, hi=0.06)       # the roll
    ink.part(ellipse(268, KT_TABLE + 123, 15, 27), "#f6ece0", k=0.6, shade=0.1)
    ink.part(ellipse(330, KT_TABLE + 190, 52, 34), "#c9a066", k=0.8, shade=0.12)                                # tape
    ink.fill(ellipse(330, KT_TABLE + 186, 24, 14), "#5a3a20")
    neat_gift(ink, NEAT_AT[0] + 40, NEAT_AT[1] - 4, 260, 120, paper="#b8323b", ribbon="#f4ead8", bow=False)
    neat_gift(ink, NEAT_AT[0] + 20, NEAT_AT[1] - 122, 190, 120)
    if lump > 0:
        lump_gift(ink, LUMP_AT[0], LUMP_AT[1], lump, puff)
    if mug > 0:
        for a in range(9):                                                    # the burst paper lies open around it
            an = math.pi * (a / 8)
            px, py = LUMP_AT[0] + 150 * math.cos(an), LUMP_AT[1] + 6 - 26 * math.sin(an)
            ink.part(poly([(LUMP_AT[0] - 30, LUMP_AT[1]), (px, py - 34), (px + 24, py + 12), (LUMP_AT[0] + 30, LUMP_AT[1] + 16)]),
                     "#cf3a3a" if a % 2 else "#f6ece0", k=0.6, shade=0.08)
        okayest_mug(ink, LUMP_AT[0], LUMP_AT[1], 1.12 * mug)


def kitchen_light(ink, t=0.0):
    """Cool snow light out of the window, drifting as clouds pass; warm edges; the corners go down."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    k = 0.8 + 0.2 * math.sin(t * 0.9)
    x0, y0, x1, y1 = KT_WIN
    ink.fill(full, "#ffffff", shader=radial((x0 + x1) / 2, 640, 950, [("#e6f2ff", 0.34 * k), ("#e6f2ff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(poly([(x0, y0), (x1, y0), (x1 + 260, 1700), (x0 - 200, 1700)]), "#ffffff", a=0.07 * k, blur=40,
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", shader=radial(555, 960, 1120, [("#000000", 0.0), ("#2a1608", 0.5)], [0.4, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#fff0dc", "#fbfaff", "#ffeedd"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ airport security (Dec 19, toon_gravy)

BELT = 1380
SCAN = (545, 600)                          # the X-ray monitor on its arm, between them


def gravy_jar(ink, x, y, s=1.0, rot=0.0, level=0.86, lid=True):
    """A quart jar whose mouth is at (x, y) and whose body hangs below it, turned by rot degrees about the mouth. The
    gravy stays level in the world however the jar is tipped."""
    p = poly([(-44, 0), (44, 0), (44, 22), (56, 32), (64, 46), (66, 60), (66, 176), (62, 187), (52, 192), (-52, 192),
              (-62, 187), (-66, 176), (-66, 60), (-64, 46), (-56, 32), (-44, 22)])
    m = skia.Matrix()
    m.setRotate(rot)
    m.postScale(s, s)
    m.postTranslate(x, y)
    jar = skia.Path(p)
    jar.transform(m)
    ink.fill(jar, "#dfeaf0", a=0.75)
    b = jar.getBounds()
    yl = b.bottom() - level * b.height()
    if level > 0.01:
        g = inter(jar, poly([(b.left() - 20, yl), (b.right() + 20, yl), (b.right() + 20, b.bottom() + 20),
                             (b.left() - 20, b.bottom() + 20)]))
        ink.fill(g, "#a8692f", shader=lin(b.left(), 0, b.right(), 0, ["#c58343", "#a8692f", "#7f4a1c"]))
    ink.line(jar, 1.0)
    ink.c.save()
    ink.c.translate(x, y)
    ink.c.rotate(rot)
    ink.c.scale(s, s)
    ink.line(poly([(-54, 62), (-54, 160)], closed=False), 0.9, "#ffffff", a=0.7)
    ink.part(rrect(-50, 78, 50, 146, 5), "#fbf4e2", k=0.6, shade=0.04)
    _say(ink, "GRAVY", 0, 121, 27, "#7a2a1a")
    if lid:
        ink.part(rrect(-50, -22, 50, 10, 6), "#d9b45a", k=0.8, shade=0.12, hi=0.1)
    ink.c.restore()


def a_pie(ink, x, y, s=1.0):
    """A lattice-top pie in a tin, seen from a little above; x, y is the bottom centre."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    ink.part(poly([(-116, -44), (116, -44), (88, 0), (-88, 0)]), "#b9bec5", k=0.8, shade=0.12, hi=0.08)
    top = ellipse(0, -52, 122, 34)
    ink.part(top, "#9c2f2a", k=0.8, shade=0.05)
    c.save()
    c.clipPath(top, doAntiAlias=True)
    for k in range(-3, 4):
        ink.part(poly([(k * 38 - 48, -92), (k * 38 - 30, -92), (k * 38 + 48, -12), (k * 38 + 28, -12)]), "#e0a458", k=0.4, shade=0.1)
        ink.part(poly([(k * 38 + 30, -92), (k * 38 + 48, -92), (k * 38 - 28, -12), (k * 38 - 48, -12)]), "#e0a458", k=0.4, shade=0.1)
    c.restore()
    for k in range(22):
        a = k / 22 * 2 * math.pi
        ink.part(ellipse(118 * math.cos(a), -52 + 32 * math.sin(a), 15, 10), "#d18f42", k=0.4, shade=0.15)
    c.restore()


def _bin(ink, x, y, what):
    ink.fill(ellipse(x, y + 6, 170, 14), "#000000", a=0.25, blur=8)
    if what == "bag":
        ink.part(smooth([(x - 100, y - 30), (x - 108, y - 130), (x - 60, y - 168), (x + 60, y - 168), (x + 108, y - 130),
                         (x + 100, y - 30)], corners={0, 5}), "#3f6f9a", k=0.8, shade=0.08, hi=0.04)
        ink.line(poly([(x - 80, y - 120), (x + 80, y - 120)], closed=False), 0.7, "#22405c")
    elif what == "pie":
        a_pie(ink, x, y - 62, 1.06)
    elif what == "bear":
        for sg in (-1, 1):
            ink.part(ellipse(x + sg * 40, y - 182, 18, 18), "#c08a5a", k=0.7, shade=0.1)
        ink.part(ellipse(x, y - 140, 58, 52), "#c08a5a", k=0.8, shade=0.08)
        ink.fill(ellipse(x - 20, y - 150, 6, 7), "#1d1d22")
        ink.fill(ellipse(x + 20, y - 150, 6, 7), "#1d1d22")
        ink.part(ellipse(x, y - 126, 18, 13), "#e8cfa8", k=0.4, shade=0.0)
    ink.part(smooth([(x - 170, y - 84), (x + 170, y - 84), (x + 148, y), (x - 148, y)], corners={0, 1, 2, 3}), "#8a939f", k=0.9,
             shade=0.06, hi=0.04)
    ink.part(rrect(x - 178, y - 96, x + 178, y - 74, 10), "#a5adb8", k=0.7, shade=0.1, hi=0.06)


def security_hall(ink, t=0.0, scan="bags"):
    """A checkpoint on the last Saturday before Christmas: a glass wall onto a blue snowy dawn with a parked jet, the
    departures board, the metal detector, the X-ray machine with its monitor up on an arm between them."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#8f9aa8", shader=lin(0, -400, 0, BELT, ["#59616e", "#8993a1", "#6b7482"], [0, 0.6, 1]))
    gx0, gy0, gx1, gy1 = -400, 330, 1480, 980
    g = poly([(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1)])
    ink.fill(g, "#6f8fc0", shader=lin(0, gy0, 0, gy1, ["#2f4a80", "#7f9aca", "#f0b48a"], [0, 0.62, 1]))
    ink.c.save()
    ink.c.clipPath(g, doAntiAlias=True)
    ink.fill(poly([(gx0, 880), (gx1, 880), (gx1, gy1), (gx0, gy1)]), "#dfe6f2")                      # snowy apron
    ink.part(smooth([(600, 800), (690, 760), (1300, 752), (1480, 770), (1480, 870), (720, 868), (620, 840)], corners={3, 4}),
             "#f1f4f8", k=0.6, shade=0.08, line_color=LINE_BG)                                         # the jet
    ink.part(poly([(1180, 760), (1270, 560), (1340, 560), (1330, 760)]), "#cf3a3a", k=0.6, shade=0.08, line_color=LINE_BG)
    for k in range(12):
        ink.fill(rrect(760 + k * 48, 796, 780 + k * 48, 818, 6), "#ffd88a", a=0.95)
    ink.fill(poly([(640, 792), (690, 778), (700, 800), (644, 808)]), "#26324a")
    for k in range(10):                                                                                  # runway lights
        on = 1.0 if (k + int(t * 3)) % 5 == 0 else 0.35
        ink.fill(ellipse(-340 + k * 96, 906, 6, 6), "#6ad0ff", a=on)
        ink.fill(ellipse(-340 + k * 96, 906, 22, 22), "#6ad0ff", a=0.35 * on, blur=8)
    _snow(ink, t, gx0, gy0, gx1, gy1, n=90, seed=63, size=(1.8, 4.2), speed=(70, 150), a=0.85)
    ink.c.restore()
    for x in range(-250, 1500, 300):
        ink.part(poly([(x - 10, gy0), (x + 10, gy0), (x + 10, gy1), (x - 10, gy1)]), "#3d4552", k=0.4, shade=0.08, line_color=LINE_BG)
    ink.part(poly([(gx0, gy1 - 12), (gx1, gy1 - 12), (gx1, gy1 + 16), (gx0, gy1 + 16)]), "#3d4552", k=0.4, shade=0.06, line_color=LINE_BG)
    ink.fill(poly([(-400, gy1 + 16), (1480, gy1 + 16), (1480, BELT + 60), (-400, BELT + 60)]), "#767f8d")
    for x in (-100, 420, 940):                                                                           # ceiling light troughs
        ink.part(rrect(x, 40, x + 380, 76, 8), "#f4f8ff", k=0.4, shade=0.0, line_color=LINE_BG)
        ink.fill(ellipse(x + 190, 90, 240, 50), "#eaf2ff", a=0.3, blur=30)
    # departures board
    ink.part(rrect(610, 130, 1180, 396, 10), "#14171e", k=0.7, shade=0.03, line_color=LINE_BG)
    rows = (("HOME", "8:15", "DELAYED"), ("MOM'S", "8:40", "DELAYED"), ("GRANDMA'S", "9:05", "ON TIME"), ("IN-LAWS", "9:30", "CANCELED"))
    f = _wf(31)
    for i, (a_, b_, s_) in enumerate(rows):
        yy = 186 + i * 56
        for tx, xx, cl in ((a_, 634, "#ffd35a"), (b_, 834, "#f3efe6"),
                           (s_, 930, {"DELAYED": "#ff9a3c", "ON TIME": "#7fe08a", "CANCELED": "#ff5a5a"}[s_])):
            rr = _hex(cl)
            blink = 0.45 if s_ == "DELAYED" and tx == s_ and int(t * 2 + i) % 4 == 0 else 1.0
            ink.c.drawString(tx, xx, yy, f, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(rr[0], rr[1], rr[2], blink)))
    # the metal detector, far left
    ink.part(minus(rrect(-150, 520, 150, BELT + 40, 16), rrect(-96, 580, 96, BELT + 60, 6)), "#c3cad4", k=0.8, shade=0.07,
             hi=0.04, line_color=LINE_BG)
    ink.fill(ellipse(0, 550, 12, 12), "#7fe08a")
    ink.fill(ellipse(0, 550, 40, 40), "#7fe08a", a=0.4, blur=14)
    # the X-ray machine behind them, its monitor on an arm
    ink.part(rrect(380, 1010, 720, BELT + 60, 14), "#aeb6c1", k=0.8, shade=0.06, hi=0.04, line_color=LINE_BG)
    ink.fill(rrect(430, 1090, 670, BELT + 20, 6), "#22262e")
    for k in range(7):
        ink.part(rrect(432 + k * 34, 1090, 464 + k * 34, 1290 + 6 * math.sin(t * 2 + k), 3), "#3a404b", k=0.35, shade=0.08, line_color=LINE_BG)
    ink.part(poly([(SCAN[0] - 12, SCAN[1] + 90), (SCAN[0] + 12, SCAN[1] + 90), (SCAN[0] + 12, 1012), (SCAN[0] - 12, 1012)]), "#5a6370",
             k=0.5, shade=0.1, line_color=LINE_BG)
    scan_monitor(ink, t, scan)


def scan_monitor(ink, t, scan="bags"):
    x, y = SCAN
    ink.part(rrect(x - 134, y - 104, x + 134, y + 104, 12), "#2a2e37", k=0.8, shade=0.05, line_color=LINE_BG)
    scr = rrect(x - 118, y - 88, x + 118, y + 88, 5)
    ink.fill(scr, "#eef6f4")
    ink.c.save()
    ink.c.clipPath(scr, doAntiAlias=True)
    if scan == "pie":                                                         # organics show orange on an X-ray screen
        ink.fill(ellipse(x, y - 14, 78, 56), "#f0953a", a=0.55)
        ink.fill(ellipse(x, y - 14, 63, 43), "#e27a22", a=0.5)
        ink.c.save()
        ink.c.clipPath(ellipse(x, y - 14, 68, 48), doAntiAlias=True)
        for k in range(-3, 4):
            ink.line(poly([(x + k * 26 - 40, y - 70), (x + k * 26 + 40, y + 46)], closed=False), 0.9, "#b85a12", a=0.7)
            ink.line(poly([(x + k * 26 + 40, y - 70), (x + k * 26 - 40, y + 46)], closed=False), 0.9, "#b85a12", a=0.7)
        ink.c.restore()
        ink.line(ellipse(x, y - 14, 78, 56), 0.9, "#2f7fd0")
        ink.fill(rrect(x - 118, y + 54, x + 118, y + 90, 0), "#2f9a4e")
        _say(ink, "PIE: OK", x, y + 81, 27, "#ffffff")
    else:
        for k in range(3):
            bx = x - 260 + ((t * 60 + k * 190) % 570)
            ink.fill(rrect(bx - 56, y - 40, bx + 56, y + 40, 14), "#3a8ad0", a=0.35)
            ink.fill(ellipse(bx - 14, y + 4, 22, 22), "#f0953a", a=0.6)
            ink.fill(rrect(bx + 12, y - 24, bx + 36, y + 26, 4), "#2fa86a", a=0.6)
    sy = y - 88 + ((t * 120) % 176)
    ink.fill(poly([(x - 118, sy), (x + 118, sy), (x + 118, sy + 5), (x - 118, sy + 5)]), "#ffffff", a=0.8)
    ink.c.restore()


def belt_front(ink, t=0.0, pie_t=15.0):
    """The belt in front of them, rolling left to right with the grey bins on it. The pie reaches x=560 at pie_t."""
    ink.fill(poly([(-400, BELT - 26), (1480, BELT - 26), (1480, BELT + 34), (-400, BELT + 34)]), "#23262d")
    off = (t * 45) % 60
    for k in range(34):
        ink.line(poly([(-440 + k * 60 + off, BELT - 24), (-452 + k * 60 + off, BELT + 32)], closed=False), 0.3, "#3b404a")
    px = 560 + 45 * (t - pie_t)
    for dx, what in ((1120, "bag"), (0, "pie"), (-440, "bear"), (-880, "bag")):
        bx = px + dx
        if -260 < bx < 1340:
            _bin(ink, bx, BELT + 12, what)
    ink.part(poly([(-400, BELT + 30), (1480, BELT + 30), (1480, 2400), (-400, 2400)]), "#4b525e", k=0.8, shade=0.0, outline=False)
    ink.part(rrect(-400, BELT + 22, 1480, BELT + 54, 8), "#9aa3af", k=0.7, shade=0.1, hi=0.12)
    for x in range(-300, 1480, 260):
        ink.part(rrect(x, BELT + 100, x + 220, 1860, 8), "#59616e", k=0.5, shade=0.03)
    ink.fill(poly([(-400, BELT + 100), (1480, BELT + 100), (1480, 2400), (-400, 2400)]), "#000000", a=0.16)


def gloved_hand(ink, x, y):
    """An officer's arm from off screen left: navy sleeve, blue nitrile glove, palm up. x, y is the palm."""
    from toon2d import capsule
    ink.part(capsule((x - 420, y + 70), (x - 70, y + 14), 62, 46), "#26355c", shade=0.1, hi=0.03)
    ink.part(capsule((x - 92, y + 18), (x - 40, y + 8), 40, 36, cap=0.4), "#4a9ad8", shade=0.1)
    for k in range(4):
        ink.part(capsule((x + 30, y - 22 + k * 15), (x + 92 - 6 * abs(k - 1.5), y - 34 + k * 17), 10, 8), "#5cb0ea", k=0.7, shade=0.1)
    ink.part(smooth([(x - 44, y - 30), (x + 10, y - 38), (x + 46, y - 26), (x + 48, y + 34), (x + 8, y + 42), (x - 44, y + 36)]),
             "#5cb0ea", shade=0.1, hi=0.05)
    ink.part(capsule((x - 8, y - 30), (x + 24, y - 72), 11, 9), "#5cb0ea", k=0.7, shade=0.1)


def security_light(ink, t=0.0, scan="bags"):
    """Cold troughs overhead, dawn from the glass, and the monitor's flicker on the two of them."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffffff", shader=radial(1080, 900, 900, [("#ffc49a", 0.26), ("#ffc49a", 0.0)]), mode=skia.BlendMode.kScreen)
    k = 0.75 + 0.25 * math.sin(t * 5.2) * math.sin(t * 1.7)
    cl = "#ffc07a" if scan == "pie" else "#9fe0e8"
    ink.fill(full, "#ffffff", shader=radial(SCAN[0], SCAN[1], 520, [(cl, 0.24 * k), (cl, 0.0)]), mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", shader=radial(540, 960, 1120, [("#000000", 0.0), ("#0a1020", 0.55)], [0.38, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#dfe9ff", "#f6f4fa", "#ffeadb"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ the attic, decoration boxes (Dec 23, toon_tinsel)

ATTIC_BOX = 1400                            # top edge of mom's open XMAS box (front layer)
ATTIC_TRUNK = 1380                          # top of the old trunk in front of the chad
ATTIC_WIN = (790, 520, 120)                 # the round gable window: centre and radius
BULB_PIVOT = (560, -60)                     # where the bulb's cord hangs from the ridge beam
BULB_LEN = 560


def bulb_at(t, swing):
    """The bare bulb's centre: it swings on its cord (mom bumped it), swing 0..1 is how far."""
    a = math.radians(16 * swing * math.sin(t * 2 * math.pi / 1.9))
    return BULB_PIVOT[0] + BULB_LEN * math.sin(a), BULB_PIVOT[1] + BULB_LEN * math.cos(a), a


def attic(ink, t=0.0, swing=1.0):
    """An attic under the roof at night: rafters in an A over pink insulation, a round window onto falling snow,
    stacked boxes and a rolled rug in the back, plywood floor, and a bare bulb on a cord that swings."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#6b4e3c", shader=lin(0, -400, 0, 1300, ["#3b2a22", "#6f513e", "#5a4232"], [0, 0.6, 1]))
    FL = 1180
    # the two roof slopes meeting at the ridge, insulation between the rafters
    for side in (-1, 1):
        for k in range(7):
            x0 = 540 + side * (60 + k * 170)
            bay = poly([(x0, 40 + k * 150), (x0 + side * 150, 40 + (k + 1) * 150 - 20), (x0 + side * 150, FL),
                        (x0, FL)])
            ink.fill(bay, "#c98f8a", shader=lin(x0, 0, x0 + side * 150, 0, ["#d6a39b", "#a86f6c"]))
            rng = np.random.default_rng(40 + k * 3 + side)
            for i in range(9):                                               # fluffy batts
                yy = 120 + k * 150 + i * 120 + rng.uniform(-20, 20)
                if yy < FL - 30:
                    ink.line(smooth([(x0 + side * 15, yy), (x0 + side * 60, yy - 18), (x0 + side * 110, yy + 8),
                                     (x0 + side * 140, yy - 10)], closed=False), 0.3, "#8e5656", a=0.8)
    for side in (-1, 1):
        for k in range(8):                                                   # rafters, darker toward the eaves
            x = 540 + side * (60 + k * 170)
            ink.part(poly([(x - 16, 40 + k * 150 - 10), (x + 16, 40 + k * 150 - 10), (x + 16, FL), (x - 16, FL)]),
                     shade_of("#8a6446", 1.0 - 0.06 * k), k=0.5, shade=0.12, hi=0.04, line_color=LINE_BG)
    ink.part(poly([(-400, -40), (1480, -40), (1480, 10), (-400, 10)]), "#6e4f37", k=0.5, shade=0.1, line_color=LINE_BG)  # ridge beam
    # the gable wall with the round window
    wx, wy, wr = ATTIC_WIN
    ink.part(ellipse(wx, wy, wr + 26, wr + 26), "#7b5a40", k=0.6, shade=0.1, line_color=LINE_BG)
    glass = ellipse(wx, wy, wr, wr)
    ink.fill(glass, "#2c3f6e", shader=lin(0, wy - wr, 0, wy + wr, ["#1a2650", "#3e5a94"]))
    ink.c.save()
    ink.c.clipPath(glass, doAntiAlias=True)
    ink.fill(ellipse(wx + 40, wy - 40, 22, 22), "#f4f1e0")                                  # the moon
    ink.fill(ellipse(wx + 40, wy - 40, 60, 60), "#dfe6ff", a=0.35, blur=20)
    ink.fill(poly([(wx - wr, wy + 60), (wx - 30, wy + 30), (wx + 40, wy + 70), (wx + wr, wy + 40), (wx + wr, wy + wr),
                   (wx - wr, wy + wr)]), "#dfe6f2")                                         # a snowy roof next door
    _snow(ink, t, wx - wr, wy - wr, wx + wr, wy + wr, n=30, seed=71, size=(1.5, 3.5), speed=(40, 90), a=0.9)
    ink.c.restore()
    ink.line(poly([(wx - wr, wy), (wx + wr, wy)], closed=False), 0.8, "#7b5a40")
    ink.line(poly([(wx, wy - wr), (wx, wy + wr)], closed=False), 0.8, "#7b5a40")
    # plywood floor
    ink.fill(poly([(-400, FL), (1480, FL), (1480, 2400), (-400, 2400)]), "#b58a5c",
             shader=lin(0, FL, 0, 1700, ["#8d6a46", "#b48b5e"]))
    for k in range(-6, 8):
        ink.line(poly([(540 + k * 60, FL), (540 + k * 240, 2400)], closed=False), 0.3, "#7a5a3a")
    # the stuff in the back: boxes, a rolled rug, a dress form, a rocking horse
    f = _wf(34)
    for (x0, y0, x1, lab) in ((-120, 900, 160, "DECOR"), (-60, 690, 150, "XMAS"), (880, 930, 1180, "BABY"),
                              (920, 760, 1140, "TAXES")):
        ink.part(poly([(x0, y0), (x1, y0), (x1, FL if y0 > 800 else 900 if x0 < 0 else 930), (x0, FL if y0 > 800 else 900 if x0 < 0 else 930)]),
                 "#b98c56", k=0.7, shade=0.1, hi=0.04, line_color=LINE_BG)
        ink.fill(poly([(x0, y0 + 30), (x1, y0 + 30), (x1, y0 + 48), (x0, y0 + 48)]), "#d8c59a", a=0.8)  # tape
        _say(ink, lab, (x0 + x1) / 2, y0 + 120, 34, "#3a2a1e", a=0.85)
    ink.part(capsule_r(200, 1090, 420, 1160, 36), "#7a3a32", k=0.6, shade=0.1, line_color=LINE_BG)           # rolled rug
    for k in range(5):
        ink.line(poly([(230 + k * 45, 1056), (230 + k * 45, 1124)], closed=False), 0.3, "#5a2a22")
    ink.part(smooth([(700, 760), (760, 740), (800, 780), (790, 900), (810, 1000), (690, 1000), (710, 900), (700, 800)]),
             "#c9b8a2", k=0.6, shade=0.1, line_color=LINE_BG)                                                # dress form
    ink.part(poly([(746, 1000), (756, 1000), (756, 1150), (746, 1150)]), "#5a4232", k=0.4, shade=0.1, line_color=LINE_BG)
    ink.part(poly([(700, 1150), (800, 1150), (790, 1166), (710, 1166)]), "#5a4232", k=0.4, shade=0.1, line_color=LINE_BG)
    # the cord and the bulb
    bx, by, _ = bulb_at(t, swing)
    ink.line(poly([BULB_PIVOT, (bx, by - 40)], closed=False), 0.7, "#1d1a18")
    ink.part(rrect(bx - 20, by - 52, bx + 20, by - 18, 4), "#9a8f7a", k=0.5, shade=0.1, hi=0.1)               # socket
    ink.line(poly([(bx + 14, by - 30), (bx + 22, by + 70)], closed=False), 0.4, "#c9c3b0")                   # pull chain
    ink.fill(ellipse(bx + 22, by + 74, 5, 5), "#c9c3b0")
    ink.fill(ellipse(bx, by, 30, 34), "#fff6d6")
    ink.fill(ellipse(bx, by, 80, 80), "#ffe9a8", a=0.55, blur=26)
    ink.fill(ellipse(bx, by, 14, 16), "#ffffff")


def capsule_r(x0, y0, x1, y1, r):
    return rrect(x0, y0 - r, x1, y1 + r - (y1 - y0), r)


def tinsel_strands(ink, x, y, n=26, length=190, seed=5, t=0.0, spread=36):
    """A fistful of old silver tinsel hanging from (x, y): thin crinkled strands that catch the bulb."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x0 = x + rng.uniform(-14, 14)
        L = length * rng.uniform(0.7, 1.15)
        sway = rng.uniform(-spread, spread)
        pts = [(x0 + sway * (j / 6) ** 1.4 + 3 * math.sin(j * 2.1 + i), y + L * j / 6) for j in range(7)]
        tone = ["#e9edf2", "#b9c0ca", "#ffffff", "#9aa3b0"][i % 4]
        ink.line(smooth(pts, closed=False), 0.45, tone)
        if (i + int(t * 6)) % 7 == 0:                                       # glints
            gx, gy = pts[3 + i % 3]
            ink.fill(ellipse(gx, gy, 5, 5), "#ffffff")
            ink.fill(ellipse(gx, gy, 16, 16), "#fff4d0", a=0.5, blur=6)


def attic_front(ink, t=0.0, flaps=0.0, puff=0.0):
    """Front layer: mom's open box marked XMAS 1965 (flaps up; flaps=1 folds them shut) and the old trunk at right."""
    x0, x1, top = 120, 560, ATTIC_BOX
    # back flap, behind the box mouth
    ink.part(poly([(x0 + 10, top), (x1 - 10, top), (x1 - 30 + 0 * flaps, top - 150 * (1 - flaps) + 4), (x0 + 30, top - 150 * (1 - flaps) + 4)]),
             "#a87a48", k=0.7, shade=0.1)
    ink.fill(poly([(x0, top), (x1, top), (x1 - 12, top + 40), (x0 + 12, top + 40)]), "#2a1c12")                # inside, dark
    tinsel_strands(ink, (x0 + x1) / 2 - 80, top + 6, n=14, length=30, seed=9, t=t, spread=120)                # more in the box
    box = poly([(x0, top), (x1, top), (x1 + 10, 2400), (x0 - 10, 2400)])
    ink.part(box, "#c29055", k=0.9, shade=0.08, hi=0.04)
    ink.fill(poly([(x0, top + 70), (x1, top + 70), (x1, top + 100), (x0, top + 100)]), "#e0cfa2", a=0.7)        # old tape
    ink.c.save()
    ink.c.translate((x0 + x1) / 2, top + 250)
    ink.c.rotate(-4)
    _say(ink, "XMAS", 0, 0, 92, "#2b1d14", a=0.9)
    _say(ink, "1965", 0, 96, 70, "#2b1d14", a=0.85)
    ink.c.restore()
    # side flaps: up and splayed when open, folded flat when shut
    for side, xa in ((-1, x0), (1, x1)):
        ang = math.radians(side * (28 + 60 * (1 - flaps)) * (1 - flaps))
        L = 170
        tipx, tipy = xa + side * L * math.sin(abs(ang)) * (1 if flaps < 1 else 0), top - L * math.cos(ang) * (1 - flaps)
        xm = (x0 + x1) / 2
        if flaps < 0.99:
            ink.part(poly([(xa, top), (xa + (xm - xa) * flaps, top), (tipx + (xm - tipx) * flaps, tipy), (tipx, tipy - 10)]),
                     "#b4844e", k=0.7, shade=0.1)
    if flaps > 0.0:                                                          # front flap closing over
        ink.part(poly([(x0, top), (x1, top), (x1 - 6, top + 6 - 150 * (1 - flaps)), (x0 + 6, top + 6 - 150 * (1 - flaps))]),
                 "#b88850", k=0.7, shade=0.1)
    if puff > 0:                                                             # a puff of attic dust
        rng = np.random.default_rng(12)
        for i in range(18):
            dx, r = rng.uniform(-260, 260), rng.uniform(30, 70)
            ink.fill(ellipse((x0 + x1) / 2 + dx * (0.5 + puff), top - 40 - 160 * puff * rng.uniform(0.4, 1.0), r * (0.6 + puff), r * (0.6 + puff)),
                     "#d9ccb8", a=0.42 * (1 - puff), blur=18)
    # the old trunk in front of the chad
    tx0, tx1, ty = 640, 1180, ATTIC_TRUNK
    ink.part(smooth([(tx0, ty + 40), (tx0 + 40, ty - 20), (tx1 - 40, ty - 20), (tx1, ty + 40), (tx1, 2400), (tx0, 2400)],
                    corners={4, 5}), "#3f5a4a", k=0.9, shade=0.08, hi=0.05)
    for xx in (tx0 + 90, tx1 - 90):
        ink.part(poly([(xx - 22, ty - 18), (xx + 22, ty - 18), (xx + 22, 2400), (xx - 22, 2400)]), "#7a5a36", k=0.6, shade=0.1, hi=0.05)
    ink.part(rrect(tx0, ty + 120, tx1, ty + 150, 4), "#7a5a36", k=0.6, shade=0.1)
    ink.part(rrect((tx0 + tx1) / 2 - 30, ty + 100, (tx0 + tx1) / 2 + 30, ty + 170, 8), "#c9a24a", k=0.6, shade=0.12, hi=0.15)


def attic_light(ink, t=0.0, swing=1.0):
    """The swinging bare bulb is the only warm light: its pool slides across them; moonlight from the round window."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    bx, by, _ = bulb_at(t, swing)
    ink.fill(full, "#ffffff", shader=radial(bx, by + 200, 1000, [("#ffd890", 0.34), ("#ffb070", 0.10), ("#ffb070", 0.0)],
                                            [0.0, 0.5, 1.0]), mode=skia.BlendMode.kScreen)
    wx, wy, wr = ATTIC_WIN
    ink.fill(full, "#ffffff", shader=radial(wx, wy, 500, [("#9ab0ff", 0.18), ("#9ab0ff", 0.0)]), mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", shader=radial(bx, by + 500, 1250, [("#000000", 0.0), ("#07050a", 0.88)], [0.12, 0.85]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffe4c4", "#f6ece0", "#d4dcf4"], [0.0, 0.55, 1.0]),
             mode=skia.BlendMode.kMultiply)


# ------------------------------------------------------------------ holiday traffic, inside the car (Dec 23, toon_jingle)

DASH = 1330                                 # top of the dashboard (front layer); they sit behind it
CAR_REAR = (250, 560, 830, 900)             # the rear window behind their heads


def brake_red(t, go_t):
    """How red the brake lights ahead are: they pulse as the line creeps, and all go out at go_t (the big moment)."""
    if t >= go_t:
        return max(0.0, 1.0 - (t - go_t) / 0.12) * 0.0
    return 0.7 + 0.3 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 2.3))


def car_inside(ink, t=0.0, roll=0.0):
    """The cabin seen from the hood: headliner, the two front seats' headrests, the back seat with a gift bag, and
    through the rear window a dusk highway jammed with headlights. roll (px) slides the traffic once it moves."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#2a2630", shader=lin(0, -400, 0, 1400, ["#1d1a22", "#35303a", "#25212a"], [0, 0.5, 1]))
    x0, y0, x1, y1 = CAR_REAR
    glass = smooth([(x0 + 40, y0), (x1 - 40, y0), (x1, y1), (x0, y1)], corners={2, 3})
    ink.part(minus(rrect(x0 - 60, y0 - 50, x1 + 60, y1 + 60, 40), glass), "#3c3742", k=0.6, shade=0.08, line_color=LINE_BG)
    ink.fill(glass, "#5a5a8a", shader=lin(0, y0, 0, y1, ["#2c3366", "#8a6a9a", "#f0a070"], [0, 0.6, 1]))
    ink.c.save()
    ink.c.clipPath(glass, doAntiAlias=True)
    ink.fill(poly([(x0, y1 - 90), (x1, y1 - 90), (x1, y1), (x0, y1)]), "#2a2430")                       # the road behind
    for k in range(6):                                                                              # overpass lamps
        lx = x0 - 200 + ((k * 170 + roll * 0.6) % 980)
        ink.fill(ellipse(lx, y0 + 70, 7, 7), "#ffd48a")
        ink.fill(ellipse(lx, y0 + 70, 26, 26), "#ffd48a", a=0.4, blur=10)
    rng = np.random.default_rng(23)
    for lane in range(3):                                                                           # headlights, bokeh
        for k in range(7):
            hx = x0 - 60 + k * 120 + lane * 40 + rng.uniform(-20, 20) + (roll * (0.2 + 0.15 * lane)) % 120
            hy = y1 - 120 + lane * 26
            r = 9 + lane * 4
            for dx in (-r * 1.6, r * 1.6):
                ink.fill(ellipse(hx + dx, hy, r * 2.2, r * 2.2), "#fff1c8", a=0.35, blur=8)
                ink.fill(ellipse(hx + dx, hy, r, r), "#fffbe8", a=0.95)
    ink.c.restore()
    # back seat and the gift bag between the headrests
    ink.part(smooth([(-200, 900), (1280, 900), (1280, 1500), (-200, 1500)], corners={0, 1, 2, 3}), "#4a4450", k=0.6, shade=0.06,
             line_color=LINE_BG)
    ink.part(poly([(470, 860), (650, 860), (672, 1080), (448, 1080)]), "#b8323b", k=0.7, shade=0.1, hi=0.05)
    ink.fill(poly([(470, 900), (650, 900), (654, 930), (466, 930)]), "#e8c04a")
    for sg in (-1, 1):
        ink.line(smooth([(560 + sg * 50, 862), (560 + sg * 40, 800), (560 + sg * 10, 790)], closed=False), 0.6, "#e8c04a")
    for k in range(5):
        ink.part(poly([(500 + k * 26, 860), (512 + k * 26, 800 - 12 * (k % 2)), (524 + k * 26, 860)]), "#f2ece0", k=0.4,
                 shade=0.05)                                                                       # tissue paper
    # headrests behind each of them
    for hx in (330, 850):
        ink.part(rrect(hx - 120, 720, hx + 120, 900, 50), "#57505e", k=0.7, shade=0.08, hi=0.04, line_color=LINE_BG)
        ink.part(poly([(hx - 20, 900), (hx - 10, 900), (hx - 10, 960), (hx - 20, 960)]), "#8a8a92", k=0.3, shade=0.1)
        ink.part(poly([(hx + 10, 900), (hx + 20, 900), (hx + 20, 960), (hx + 10, 960)]), "#8a8a92", k=0.3, shade=0.1)
        ink.part(smooth([(hx - 200, 940), (hx + 200, 940), (hx + 220, 1700), (hx - 220, 1700)], corners={2, 3}), "#4f4956",
                 k=0.7, shade=0.08, line_color=LINE_BG)                                            # seat backs


def car_front(ink, t=0.0):
    """Front layer: the dashboard, the steering wheel in front of the chad, the rear-view mirror with a pine tree
    air freshener, the A-pillars and the windshield's sheen we look through."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    # steering wheel (behind the dash top edge) in front of the chad
    wx, wy = 860, DASH - 40
    ink.part(minus(ellipse(wx, wy, 220, 150), ellipse(wx, wy, 186, 120)), "#1c1a20", k=0.9, shade=0.1, hi=0.06)
    ink.part(poly([(wx - 190, wy + 10), (wx + 190, wy + 10), (wx + 60, wy + 60), (wx - 60, wy + 60)]), "#1c1a20", k=0.6, shade=0.1)
    ink.part(ellipse(wx, wy + 40, 60, 40), "#24222a", k=0.6, shade=0.1, hi=0.06)
    # the dash
    ink.part(smooth([(-400, DASH + 40), (200, DASH - 10), (880, DASH - 10), (1480, DASH + 40), (1480, 2400), (-400, 2400)],
                    corners={4, 5}), "#26232b", k=0.9, shade=0.06, hi=0.05)
    ink.fill(rrect(420, DASH + 40, 660, DASH + 130, 10), "#0d1424")                                  # the screen
    ink.fill(rrect(430, DASH + 50, 650, DASH + 120, 6), "#3a8ad0", a=0.55)
    for sg in (-1, 1):
        ink.part(rrect(540 + sg * 200 - 40, DASH + 60, 540 + sg * 200 + 40, DASH + 110, 8), "#1a1820", k=0.5, shade=0.1)  # vents
    # windshield frame: A-pillars and the header, mirror and air freshener
    for sg, xx in ((-1, -60), (1, 1140)):
        ink.part(poly([(xx - 70, -400), (xx + 70, -400), (xx + 70 - sg * 120, DASH + 60), (xx - 70 - sg * 120, DASH + 60)]),
                 "#1a1820", k=0.8, shade=0.06)
    ink.part(poly([(-400, -400), (1480, -400), (1480, 300), (-400, 300)]), "#1a1820", k=0.8, shade=0.04)
    sw = 6 * math.sin(t * 2.4)
    ink.part(rrect(440, 300, 640, 360, 20), "#2a2830", k=0.7, shade=0.1, hi=0.08)
    ink.line(poly([(540, 360), (540 + sw * 0.3, 430)], closed=False), 0.4, "#d8d0b0")
    ink.part(poly([(540 + sw, 430), (580 + sw, 520), (556 + sw, 515), (586 + sw, 590), (494 + sw, 590), (524 + sw, 515),
                   (500 + sw, 520)]), "#2f8a4e", k=0.6, shade=0.1)
    # glass sheen
    for k in range(3):
        ink.fill(poly([(-200 + k * 520, 300), (-80 + k * 520, 300), (240 + k * 520, DASH), (120 + k * 520, DASH)]), "#ffffff",
                 a=0.035)


def car_light(ink, t=0.0, red=1.0, dash=1.0):
    """Brake lights from the jam ahead (the camera side) wash them red; the dash screen glows blue from below."""
    full = poly([(-400, -400), (1480, -400), (1480, 2400), (-400, 2400)])
    ink.fill(full, "#ffffff", shader=radial(540, 1500, 1200, [("#ff2a2a", 0.55 * red), ("#ff2a2a", 0.16 * red),
                                                               ("#ff2a2a", 0.0)], [0.0, 0.6, 1.0]), mode=skia.BlendMode.kScreen)
    ink.fill(full, "#ffffff", shader=radial(540, DASH + 80, 520, [("#7ab8ff", 0.16 * dash), ("#7ab8ff", 0.0)]),
             mode=skia.BlendMode.kScreen)
    ink.fill(full, "#000000", shader=radial(560, 1000, 1150, [("#000000", 0.0), ("#05040a", 0.8)], [0.25, 1.0]))
    ink.fill(full, "#ffffff", shader=lin(0, 0, 1080, 0, ["#ffd6d0", "#f4e8ec", "#d8d8f4"], [0.0, 0.5, 1.0]),
             mode=skia.BlendMode.kMultiply)
