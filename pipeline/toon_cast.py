"""The 2D cast for toon2d (Dec 2 2026). Each character is a function that draws them at a seat point with a pose
dict, so lip-sync, blinks and gestures are numbers per frame. Original designs in the adult-sitcom genre, not any
show's characters:

- chad: our series guy in 2D. Chin-length wavy blond hair off a middle part with curtain bangs, black sunglasses,
  big square jaw with a cleft, light stubble, black tee, black track pants with a white stripe, white sneakers
  (the same traits as the MakeHuman `uncle` spec, so he stays the same person).
- gp: a tired family doctor in his sixties. Bald crown with white tufts, big ears and nose, round glasses, droopy
  lids, lab coat, blue shirt, maroon tie, stethoscope, clipboard.

Local coordinates: origin at the seat point, y down, one unit = one pixel in the wide shot.
"""
import math
import numpy as np
import skia
from toon2d import (smooth, poly, ellipse, rrect, moved, minus, inter, union, mouth, lin, lin_a, radial, rgb,
                    shade_of, lift, mix, col, INK, LIGHT, VIS, ik2, capsule)

SKIN_T = "#e7b48c"      # chad, tanned
SKIN_G = "#f1c9a8"      # gp, paler

# Chad's arm gestures (Dec 3): wrist targets in his local coordinates and the hand shape. L is screen left.
# The episode names one per beat ("arms"); toon_episode blends the wrists between them with an overshoot.
GEST = {
    "rest":   {"L": (-228, -16, "fist"), "R": (228, -16, "fist"), "shrug": 0.0},
    "shrug":  {"L": (-300, -228, "open"), "R": (300, -228, "open"), "shrug": 1.0},
    "chest":  {"L": (-36, -232, "flat"), "R": (228, -16, "fist"), "shrug": 0.0},
    "scroll": {"L": (-70, -190, "phone"), "R": (228, -16, "fist"), "shrug": 0.0},
    "wave":   {"L": (-228, -16, "fist"), "R": (250, -300, "open"), "shrug": 0.0},
    # Dec 6: behind a cart (Poinsettia) and at a library table (All-Nighter)
    "cart":   {"L": (-196, -122, "fist"), "R": (196, -122, "fist"), "shrug": 0.0},
    "leaf":   {"L": (-196, -122, "fist"), "R": (195, -330, "leaf"), "shrug": 0.0},
    "cart_shrug": {"L": (-196, -122, "fist"), "R": (300, -250, "open"), "shrug": 0.6},
    "chips":  {"L": (-110, -200, "chips"), "R": (228, -16, "fist"), "shrug": 0.0},
    "eat":    {"L": (-110, -200, "chips"), "R": (-10, -372, "fist"), "shrug": 0.0},
    "two":    {"L": (-110, -200, "chips"), "R": (230, -300, "open"), "shrug": 0.3},
    # Dec 7 (Mistletoe): behind the party table, one finger-up "that's how it grows"
    "up":     {"L": (-196, -122, "fist"), "R": (172, -560, "open"), "shrug": 0.0},
    # Dec 15 (Breakup Season): a diner booth, a plate of fries in front of him
    "fries":  {"L": (-196, -122, "fist"), "R": (196, -150, "fry"), "shrug": 0.0},
    "eat_fry": {"L": (-196, -122, "fist"), "R": (-10, -372, "fry"), "shrug": 0.0},
    "fry_point": {"L": (-196, -122, "fist"), "R": (250, -300, "fry"), "shrug": 0.2},
    "slide":  {"L": (-330, -110, "flat"), "R": (196, -150, "fist"), "shrug": 0.0},   # pushes his plate across
    # Dec 15 (Too Cold To Snow): standing on the driveway with a mug of coffee
    "mug":    {"L": (-228, -16, "fist"), "R": (150, -300, "mug"), "shrug": 0.0},
    "mug_sip": {"L": (-228, -16, "fist"), "R": (-6, -380, "mug"), "shrug": 0.0},
    "mug_shrug": {"L": (-300, -228, "open"), "R": (200, -260, "mug"), "shrug": 0.8},
    "mug_scroll": {"L": (-70, -190, "phone"), "R": (170, -280, "mug"), "shrug": 0.0},
    # Dec 23 (Jingle Bells In Space): driving, the wheel in front of him at about -220
    "wheel":    {"L": (-170, -230, "fist"), "R": (170, -230, "fist"), "shrug": 0.0},
    "wheel_one": {"L": (-170, -230, "fist"), "R": (250, -320, "open"), "shrug": 0.2},
    "wheel_shrug": {"L": (-170, -230, "fist"), "R": (290, -260, "open"), "shrug": 0.7},
}


def hand(ink, wx, wy, ang, kind, skin, sgn, t=0.0):
    """A hand at the wrist, pointing along the forearm (ang, degrees). sgn mirrors it so the thumb is on the
    body's side. Kinds: fist (resting on the table edge), open (palm up), flat (on the chest), phone, and fists that
    hold a prop (Dec 6): chips (a foil snack bag), can (an energy drink), leaf (one red poinsettia leaf)."""
    if kind in ("text", "text_buzz"):                         # Dec 15: a phone held up with its screen to us
        hand(ink, wx, wy, ang, "fist", skin, sgn, t)
        jx = 5 * math.sin(t * 90) if kind == "text_buzz" else 0.0
        c = ink.c
        c.save()
        c.translate(wx, wy)
        c.scale(1.35, 1.35)
        c.translate(-wx, -wy)
        px, py = wx + 6 + jx, wy - 40
        ph = rrect(px - 46, py - 150, px + 46, py + 10, 14)
        ink.part(ph, "#24262e", k=0.8, shade=0.06, hi=0.05)
        scr = rrect(px - 38, py - 140, px + 38, py, 9)
        ink.fill(scr, "#f4f6fb")
        ink.fill(ellipse(px, py - 70, 120, 140), "#cfe4ff", a=0.22, blur=30)      # its glow
        ink.fill(rrect(px - 38, py - 140, px + 38, py - 118, 9), "#dfe3ec")
        ink.fill(ellipse(px - 22, py - 129, 6, 6), "#9aa3b5")
        bub = rrect(px - 32, py - 104, px + 24, py - 66, 12)
        ink.fill(bub, "#e3e6ee")
        for j, w_ in enumerate((40, 28)):
            ink.fill(rrect(px - 26, py - 97 + j * 14, px - 26 + w_, py - 91 + j * 14, 3), "#6f7686")
        if kind == "text_buzz":                                # the second text lands
            ink.fill(rrect(px - 32, py - 58, px + 18, py - 30, 11), "#e3e6ee")
            ink.fill(rrect(px - 26, py - 48, px + 8, py - 42, 3), "#6f7686")
            for sx in (-1, 1):
                ink.line(smooth([(px + sx * 58, py - 110), (px + sx * 66, py - 80), (px + sx * 58, py - 50)],
                                closed=False), 0.5, "#ffffff", a=0.8)
        c.restore()
        hand(ink, wx, wy, ang, "fist", skin, sgn, t)
        return
    if kind in ("fry", "mug"):                                 # Dec 15: a single fry; a coffee mug
        a = math.radians(ang)
        fx, fy = wx + 30 * math.cos(a), wy + 30 * math.sin(a)
        if kind == "fry":
            ink.part(rrect(fx - 7, fy - 78, fx + 7, fy + 6, 4), "#f2c45a", k=0.5, shade=0.12, hi=0.08)
        else:
            body = rrect(fx - 44, fy - 96, fx + 44, fy + 24, 12)
            ink.part(body, "#c8452f", k=0.8, shade=0.12, hi=0.06)
            ink.part(ellipse(fx, fy - 96, 44, 10), "#5a3420", k=0.5, shade=0.0)
            ink.fill(rrect(fx - 30, fy - 60, fx + 30, fy - 40, 4), "#f2e8d5", a=0.9)
            for k in range(3):                                 # steam
                ph = (t * 0.6 + k / 3) % 1
                ink.line(smooth([(fx - 16 + k * 16, fy - 110 - ph * 90), (fx - 4 + k * 16 + 10 * math.sin(t * 2 + k),
                                 fy - 140 - ph * 90), (fx - 14 + k * 16, fy - 170 - ph * 90)], closed=False),
                         0.6, "#ffffff", a=0.45 * (1 - ph))
        hand(ink, wx, wy, ang, "fist", skin, sgn, t)
        return
    if kind in ("chips", "can", "leaf"):
        a = math.radians(ang)
        fx, fy = wx + 30 * math.cos(a), wy + 30 * math.sin(a)
        if kind == "chips":
            bag = smooth([(fx - 58, fy - 120), (fx + 58, fy - 126), (fx + 64, fy + 40), (fx - 62, fy + 46)],
                         corners={0, 1, 2, 3})
            ink.part(bag, "#e8762c", k=0.8, shade=0.1, hi=0.08)
            ink.fill(ellipse(fx, fy - 30, 40, 30), "#f6d24a")
            ink.part(poly([(fx - 60, fy - 132), (fx + 60, fy - 138), (fx + 58, fy - 116), (fx - 58, fy - 112)]),
                     "#c95a1c", k=0.5, shade=0.0)
            for k in range(-2, 3):
                ink.line(poly([(fx + k * 22, fy - 108), (fx + k * 20 + 4, fy - 80)], closed=False), 0.25, "#a84a14")
        elif kind == "can":
            ink.part(rrect(fx - 30, fy - 150, fx + 30, fy + 10, 10), "#2b5ad6", k=0.7, shade=0.12, hi=0.08)
            ink.fill(poly([(fx - 30, fy - 110), (fx + 30, fy - 90), (fx + 30, fy - 76), (fx - 30, fy - 96)]), "#c7f04a")
            ink.part(ellipse(fx, fy - 150, 28, 7), "#c9ccd2", k=0.4, shade=0.1)
        hand(ink, wx, wy, ang, "fist", skin, sgn, t)
        if kind == "leaf":
            from toon_rooms import bract
            bract(ink, fx + 8, fy - 22, rot=8 + 6 * math.sin(t * 2.0), s=1.15)
        return
    c = ink.c
    c.save()
    c.translate(wx, wy)
    c.rotate(ang)
    c.scale(1, -sgn)
    if kind in ("fist", "phone"):
        p = smooth([(-4, -24), (30, -27), (52, -14), (54, 13), (34, 26), (-4, 23)])
        ink.part(p, skin, shade=0.12)
        for k in range(3):
            ink.line(poly([(42, -12 + k * 11), (53, -10 + k * 11)], closed=False), 0.4)
    elif kind == "open":
        for k in range(4):                                    # fingers fan out past the palm
            ink.part(capsule((44, -16 + k * 11), (74 + 3 * (1.5 - abs(k - 1.5)), -24 + k * 16), 6.5, 5.5), skin,
                     k=0.6, shade=0.1)
        ink.part(smooth([(-4, -22), (28, -27), (50, -20), (52, 22), (28, 27), (-4, 22)]), skin, shade=0.12)
        ink.part(capsule((14, -22), (30, -48), 8, 6.5), skin, k=0.6, shade=0.1)
    elif kind == "flat":
        ink.part(smooth([(-4, -22), (62, -22), (84, -10), (82, 10), (62, 20), (-4, 22)]), skin, shade=0.12)
        for k in range(3):
            ink.line(poly([(56, -10 + k * 9), (78, -8 + k * 8)], closed=False), 0.35)
        ink.part(capsule((16, -20), (44, -30), 8, 6.5), skin, k=0.6, shade=0.1)
    c.restore()
    if kind == "phone":                                       # phone held upright, screen toward him; the thumb flicks
        ph = rrect(wx - 26, wy - 118, wx + 26, wy - 14, 9)
        ink.part(ph, "#2b2d36", shade=0.08, hi=0.05)
        ink.fill(rrect(wx - 14, wy - 108, wx + 2, wy - 88, 5), "#14151a")
        ink.fill(ellipse(wx + 2, wy - 60, 60, 70), "#9fd2ff", a=0.18, blur=22)     # screen glow on his chest
        flick = 14 * abs(math.sin(t * 6.0))
        ink.part(capsule((wx + 20 * sgn * -1, wy - 30), (wx - 6 * sgn, wy - 106 + flick), 9, 7.5), skin, k=0.7,
                 shade=0.1)


def chad_arm(ink, sgn, sh, wrist, kind, t=0.0, lean=0.0):
    """Two-bone arm from the shoulder to the wrist target: bicep in a black sleeve, forearm, hand."""
    S = (sgn * 165 + lean, sh + 42)
    e, w = ik2(S[0], S[1], wrist[0], wrist[1], 128, 182, sgn)
    upper = capsule(S, e, 60, 40, bulge=1.22)
    fore = capsule(e, w, 41, 27, bulge=1.12)
    ink.part(upper, SKIN_T, shade=0.12, hi=0.05)
    # the tee sleeve ends square across the bicep, 45% of the way to the elbow
    ux, uy = e[0] - S[0], e[1] - S[1]
    L = math.hypot(ux, uy) or 1.0
    ux, uy = ux / L, uy / L
    nx, ny = -uy, ux
    px, py = S[0] + ux * L * 0.45, S[1] + uy * L * 0.45
    band = poly([(S[0] - ux * 120 + nx * 120, S[1] - uy * 120 + ny * 120), (px + nx * 120 + ux * 6, py + ny * 120 + uy * 6),
                 (px - nx * 120 - ux * 6, py - ny * 120 - uy * 6), (S[0] - ux * 120 - nx * 120, S[1] - uy * 120 - ny * 120)])
    sleeve = inter(upper, band)
    ink.fill(sleeve, "#1c1c21")
    ink.line(sleeve, 0.9)
    mx, my = (S[0] + e[0]) / 2, (S[1] + e[1]) / 2
    ink.line(smooth([(mx + sgn * 8, my - 14), (mx + sgn * 16, my + 16)], closed=False), 0.5, "#9b6447")
    ink.part(fore, SKIN_T, shade=0.12, hi=0.05)
    hand(ink, w[0], w[1], math.degrees(math.atan2(w[1] - e[1], w[0] - e[0])), kind, SKIN_T, sgn, t)


def _rot(cx, cy, deg):
    m = skia.Matrix()
    m.setRotate(deg, cx, cy)
    return m


def viseme(pose):
    o, r, w = VIS.get(pose.get("vis", "rest"), VIS["rest"])
    o = pose.get("open", o)
    return o, pose.get("round", r), w


# ------------------------------------------------------------------ chad

def chad(ink, x, y, pose=None, s=1.0):
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    breathe = pose.get("breathe", 0.0)
    ink.fill(ellipse(0, 300, 190, 26), "#000000", a=0.18, blur=16)        # contact shadow under the feet

    # shins hang down the front of the table, then the sneakers
    for sgn in (-1, 1):
        shin = smooth([(sgn * 40, 30), (sgn * 150, 30), (sgn * 142, 262), (sgn * 70, 262)], corners={0, 1})
        ink.part(shin, "#25252b", shade=0.10)
        ink.line(poly([(sgn * 144, 50), (sgn * 138, 256)], closed=False), 1.5, "#efefef")
        shoe = smooth([(sgn * 62, 250), (sgn * 150, 248), (sgn * 166, 282), (sgn * 140, 304), (sgn * 64, 302),
                       (sgn * 54, 280)])
        ink.part(shoe, "#f4f3ee", shade=0.10)
        ink.line(smooth([(sgn * 58, 286), (sgn * 110, 292), (sgn * 160, 284)], closed=False), 0.5, "#b9b6ad")

    # lap: thighs come toward us over the shirt hem
    for sgn in (-1, 1):
        thigh = smooth([(sgn * 6, -30), (sgn * 120, -34), (sgn * 158, 0), (sgn * 150, 46), (sgn * 96, 60),
                        (sgn * 30, 54), (sgn * 4, 20)])
        ink.part(thigh, "#25252b", shade=0.08, hi=0.03)

    # the upper body squashes down on a crouch (the wind-up before the stunt)
    crouch = pose.get("crouch", 0.0)
    c.save()
    c.translate(0, 30 * crouch)
    c.scale(1 + 0.10 * crouch, 1 - 0.18 * crouch)
    # torso: a V in a black tee; breathing lifts the shoulders a touch, a shrug lifts them more
    sh = -330 - breathe * 4 - 18 * pose.get("shrug", 0.0)
    lean = pose.get("lean", 0.0) * 14
    torso = smooth([(-96, 0), (-112 + lean * 0.3, -110), (-168 + lean * 0.6, -230), (-198 + lean, sh + 34),
                    (-150 + lean, sh), (-60 + lean, sh - 12), (60 + lean, sh - 12), (150 + lean, sh),
                    (198 + lean, sh + 34), (168 + lean * 0.6, -230), (112 + lean * 0.3, -110), (96, 0)], corners={0, 11})
    ink.part(torso, "#1c1c21", shade=0.07, hi=0.025)
    ink.line(smooth([(-118 + lean * 0.6, -232), (-60 + lean * 0.6, -196), (-8 + lean * 0.6, -222)], closed=False), 0.55,
             "#3d3d46")       # pecs
    ink.line(smooth([(8 + lean * 0.6, -222), (60 + lean * 0.6, -196), (118 + lean * 0.6, -232)], closed=False), 0.55,
             "#3d3d46")
    ink.line(smooth([(lean * 0.4, -160), (lean * 0.2, -80)], closed=False), 0.45, "#34343c")

    # neck
    neck = poly([(-56 + lean, sh + 2), (-50 + lean, sh - 64), (50 + lean, sh - 64), (56 + lean, sh + 2)])
    ink.part(neck, SKIN_T, shade=0.22, outline=False)
    ink.line(smooth([(-50 + lean, sh - 62), (-56 + lean, sh + 2)], closed=False))
    ink.line(smooth([(50 + lean, sh - 62), (56 + lean, sh + 2)], closed=False))
    ink.line(smooth([(-70 + lean, sh - 4), (lean, sh + 24), (70 + lean, sh - 4)], closed=False), 0.9)

    # arms: two-bone, wrists from the gesture (hands on the table edge at rest)
    for sgn, side in ((-1, "L"), (1, "R")):
        g = GEST["rest"][side]
        wx, wy = pose.get("w" + side, g[:2])
        chad_arm(ink, sgn, sh, (wx, wy), pose.get("h" + side, g[2]), pose.get("t", 0.0), lean)

    head(ink, lean * 1.3, sh - 168, pose, chad_face)
    c.restore()
    c.restore()


def head(ink, hx, hy, pose, face):
    c = ink.c
    c.save()
    c.translate(hx + pose.get("head_dx", 0), hy + pose.get("head_dy", 0))
    c.rotate(pose.get("tilt", 0))
    face(ink, pose)
    c.restore()


def _waves(x0, y0, x1, y1, n, amp, sgn):
    """Points along a hair edge with n soft bumps."""
    pts = []
    for i in range(n * 2 + 1):
        u = i / (n * 2)
        bump = amp * (1 if i % 2 else 0) * sgn
        pts.append((x0 + (x1 - x0) * u + bump, y0 + (y1 - y0) * u))
    return pts


def chad_face(ink, pose):
    turn = pose.get("turn", 0.0)          # -1 looks to his right (screen left), 1 to screen right
    fx = turn * 20
    # hair behind: falls to the jaw, wavy hem
    hem = [(146 - 8 * i, 96 + (12 if i % 2 else 0)) for i in range(0, 37, 6)]
    back = smooth([(-124, -118), (-60, -170), (60, -170), (124, -118), (142, -30), (138, 40), (150, 96)] +
                  [(146 - 49 * i, 108 + (14 if i % 2 else 0)) for i in range(1, 6)] +
                  [(-150, 96), (-138, 40), (-142, -30)])
    ink.part(back, "#c39340", shade=0.04)
    face = smooth([(-98, -110), (-60, -150), (0, -158), (60, -150), (98, -110), (106, -30), (100, 40),
                   (78, 102), (32, 132), (6, 128), (0, 120), (-6, 128), (-32, 132), (-78, 102), (-100, 40),
                   (-106, -30)], corners={10})
    ink.part(face, SKIN_T, shade=0.07, hi=0.03)
    jaw = inter(face, smooth([(-110, 44), (-60, 30), (0, 54), (60, 30), (110, 44), (90, 150), (-90, 150)]))
    ink.fill(jaw, "#9b6f52", a=0.20)
    rng = np.random.default_rng(3)
    dots = skia.Path()
    for _ in range(150):
        px, py = rng.uniform(-96, 96), rng.uniform(40, 128)
        if jaw.contains(px, py) and abs(px - fx) > 30 or (jaw.contains(px, py) and py > 112):
            dots.addCircle(px, py, 1.25)
    ink.fill(dots, "#6d4a37", a=0.5)
    ink.line(smooth([(-6 + fx * 0.5, 120), (fx * 0.5, 112), (6 + fx * 0.5, 120)], closed=False), 0.6)   # cleft
    ink.line(smooth([(-4 + fx, -10), (-12 + fx * 1.4, 32), (-2 + fx * 1.4, 44), (12 + fx, 40)], closed=False), 0.7)
    o, r, w = viseme(pose)
    mouth(ink, fx * 0.9, 82, 50 * w, o, r, smile=pose.get("smile", -0.25), k=0.75)
    br = pose.get("brow", 0.0) * 10
    for sgn in (-1, 1):
        ink.fill(smooth([(sgn * 18 + fx, -46 - br), (sgn * 52 + fx, -56 - br * 1.2), (sgn * 86 + fx, -50 - br),
                         (sgn * 84 + fx, -42 - br), (sgn * 50 + fx, -46 - br * 1.2), (sgn * 20 + fx, -38 - br)]),
                 "#a87a35")
    for sgn in (-1, 1):
        far = 1 - 0.18 * max(0, -sgn * turn)          # the far lens narrows a little in a 3/4 turn
        lens = smooth([(sgn * 10 * far + fx, -40), (sgn * 96 * far + fx, -42), (sgn * 98 * far + fx, -20),
                       (sgn * 84 * far + fx, 4), (sgn * 26 * far + fx, 4), (sgn * 12 * far + fx, -16)], corners={0, 1})
        ink.fill(lens, "#101014", shader=lin(0, -40, 0, 6, ["#454a5e", "#0c0c10"]))
        glint = poly([(sgn * 30 + 8 + fx, -36), (sgn * 30 + 22 + fx, -36), (sgn * 30 + 2 + fx, -2), (sgn * 30 - 10 + fx, -2)])
        ink.fill(inter(glint, lens), "#ffffff", a=0.32)
        ink.line(lens, 0.9)
    ink.line(poly([(-12 + fx, -30), (12 + fx, -30)], closed=False), 0.9)
    # front hair: middle part, curtain bangs past the cheekbones, a wave in the outer edge, ends tucked down
    px = fx * 0.6
    for sgn in (-1, 1):
        outer = [(sgn * 70, -174), (sgn * 126, -142), (sgn * 150, -84), (sgn * 134, -40), (sgn * 156, 6),
                 (sgn * 138, 50), (sgn * 158, 92)]
        tip = [(sgn * 150, 122), (sgn * 124, 116)]
        inner = [(sgn * 116, 84), (sgn * 110, 40), (sgn * 112, -10), (sgn * 98, -62), (sgn * 66, -96),
                 (sgn * 30 + px, -110), (sgn * 6 + px, -120)]
        bang = smooth([(sgn * 2 + px, -156)] + outer + tip + inner, corners={0, 9})
        ink.part(bang, "#e8c36a", shade=0.05, hi=0.05, light=(LIGHT[0], LIGHT[1]))
        for k in range(4):
            ink.line(smooth([(sgn * (28 + 22 * k) + px * (1 - k / 4), -152 + 5 * k), (sgn * (74 + 16 * k), -116 + 6 * k),
                             (sgn * (98 + 12 * k), -64 + 8 * k), (sgn * (112 + 6 * k) - sgn * 8 * (k % 2), -14 + 14 * k),
                             (sgn * (120 + 6 * k), 30 + 16 * k)], closed=False), 0.4, "#b4843a")
        ink.line(smooth([(sgn * 136, 64), (sgn * 146, 96), (sgn * 138, 112)], closed=False), 0.4, "#b4843a")
    ink.line(smooth([(px, -166), (px, -124)], closed=False), 0.5, "#b98a3c")


# ------------------------------------------------------------------ gp

def gp(ink, x, y, pose=None, s=1.0):
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    # stool under him
    ink.part(rrect(-120, 10, 120, 52, 20), "#2b2c31", shade=0.1)
    ink.part(poly([(-10, 52), (10, 52), (10, 170), (-10, 170)]), "#9aa0a6", shade=0.2)
    for dx in (-130, -60, 60, 130):
        ink.line(poly([(0, 170), (dx, 200)], closed=False), 1.5, "#4a4c52")
        ink.part(ellipse(dx, 206, 14, 10), "#1c1c20", shade=0.1)
    ink.fill(ellipse(0, 210, 190, 24), "#000000", a=0.18, blur=16)
    for sgn in (-1, 1):
        shin = smooth([(sgn * 70, 40), (sgn * 140, 40), (sgn * 146, 186), (sgn * 92, 186)], corners={0, 1})
        ink.part(shin, "#6d6f78", shade=0.12)
        ink.part(smooth([(sgn * 84, 178), (sgn * 150, 176), (sgn * 172, 206), (sgn * 80, 212)], corners={3}), "#5a3a26",
                 shade=0.12, hi=0.04)
    # neck (Dec 3: the head used to float over the collar with the wall showing through)
    nd = 40 * pose.get("down", 0.0)
    ink.part(poly([(-40, -410 + nd), (40, -410 + nd), (46, -340), (-46, -340)]), SKIN_G, shade=0.25, k=0.9)
    ink.part(poly([(-50, -362), (0, -330), (50, -362), (54, -340), (0, -312), (-54, -340)]), "#a7c2e2", k=0.8, shade=0.1)
    # body: lab coat over a round belly
    coat = smooth([(-164, 30), (-172, -120), (-160, -260), (-128, -330), (-60, -350), (60, -350), (128, -330),
                   (160, -260), (172, -120), (164, 30)], corners={0, 9})
    ink.part(coat, "#f3f2ec", shade=0.08, sk=0.8)
    shirt = poly([(-48, -348), (48, -348), (12, -150), (-12, -150)])
    ink.part(shirt, "#a7c2e2", shade=0.0)
    tie = smooth([(-12, -330), (12, -330), (20, -200), (0, -170), (-20, -200)], corners={0, 1, 3})
    ink.part(tie, "#8b2f3b", shade=0.12)
    for sgn in (-1, 1):
        ink.line(smooth([(sgn * 52, -350), (sgn * 30, -260), (sgn * 6, -150), (sgn * 4, 10)], closed=False), 0.9)
        ink.part(poly([(sgn * 52, -350), (sgn * 82, -300), (sgn * 30, -250)]), "#f3f2ec", k=0.8, shade=0.0)
    ink.part(rrect(-130, -250, -86, -222, 4), "#f3f2ec", k=0.6, shade=0)      # breast pocket
    ink.line(poly([(-118, -262), (-118, -236)], closed=False), 0.9, "#2a5ca8")
    # stethoscope round the neck
    ink.line(smooth([(-60, -350), (-70, -300), (-46, -230), (-30, -200)], closed=False), 1.1, "#2f3035")
    ink.line(smooth([(60, -350), (70, -300), (50, -238), (38, -214)], closed=False), 1.1, "#2f3035")
    ink.part(ellipse(-28, -192, 14, 14), "#b9bec4", k=0.8, shade=0.2)
    for sgn in (-1, 1):                        # the lap, over the coat hem
        thigh = smooth([(sgn * 4, -40), (sgn * 118, -44), (sgn * 156, -4), (sgn * 146, 44), (sgn * 96, 58),
                        (sgn * 26, 50), (sgn * 4, 14)])
        ink.part(thigh, "#6d6f78", shade=0.08, hi=0.03)

    look_down = pose.get("down", 0.0)
    if pose.get("drop"):
        _gp_hands_up(ink, pose)
        head(ink, 0, -505 + 40 * look_down, pose, gp_face)
        c.restore()
        return
    # arms + clipboard
    board_y = -150 - 30 * (1 - look_down)
    for sgn in (-1, 1):
        arm = smooth([(sgn * 130, -320), (sgn * 172, -250), (sgn * 168, -150), (sgn * 120, board_y + 30),
                      (sgn * 90, board_y + 10), (sgn * 126, -170), (sgn * 124, -280)])
        ink.part(arm, "#f3f2ec", shade=0.1, sk=0.8)
    board = poly([(-96, board_y - 110), (96, board_y - 118), (104, board_y + 40), (-90, board_y + 48)])
    ink.part(board, "#9a6b3f", shade=0.04)
    paper = poly([(-80, board_y - 96), (82, board_y - 102), (88, board_y + 30), (-74, board_y + 36)])
    ink.part(paper, "#fbfaf4", k=0.6, shade=0.0)
    for i in range(5):
        yy = board_y - 70 + i * 20
        ink.line(poly([(-60, yy), (60 - (i % 2) * 30, yy - 2)], closed=False), 0.35, "#8c8c8c")
    ink.part(rrect(-30, board_y - 124, 30, board_y - 100, 4), "#b5b9be", k=0.7, shade=0.2)
    pen = pose.get("pen", 0.0)
    for sgn in (-1, 1):
        hx = sgn * 92 + (pen * 10 * math.sin(pen * 9) if sgn > 0 else 0)
        hand = ellipse(hx, board_y + 8, 26, 22)
        ink.part(hand, SKIN_G, shade=0.12)
    ink.line(poly([(92 + pen * 6, board_y + 4), (70 + pen * 6, board_y - 34)], closed=False), 1.3, "#2a5ca8")

    head(ink, 0, -505 + 40 * look_down, {**pose, "tilt": pose.get("tilt", 0) + 0}, gp_face)
    c.restore()


def gp_face(ink, pose):
    down = pose.get("down", 0.0)
    turn = pose.get("turn", 0.0)
    fx = turn * 22
    ec = 1 - 0.25 * abs(turn)
    # ears (they slide toward the middle in a 3/4 turn; the far one ends up behind the face)
    for sgn in (-1, 1):
        ex0 = (sgn * 96) * ec - 96 * sgn
        ear = smooth([(sgn * 96 + ex0, -40), (sgn * 128 + ex0, -52), (sgn * 136 + ex0, -10), (sgn * 120 + ex0, 30),
                      (sgn * 98 + ex0, 26)])
        ink.part(ear, SKIN_G, shade=0.12)
        ink.line(smooth([(sgn * 108 + ex0, -30), (sgn * 124 + ex0, -22), (sgn * 116 + ex0, 10)], closed=False), 0.5)
    face = smooth([(-100, -60), (-84, -130), (-40, -162), (0, -168), (40, -162), (84, -130), (100, -60), (104, 10),
                   (94, 66), (62, 112), (0, 130), (-62, 112), (-94, 66), (-104, 10)])
    ink.part(face, SKIN_G, shade=0.07)
    # white tufts over the ears, bald crown with a shine
    for sgn in (-1, 1):
        tuft = smooth([(sgn * 78, -116), (sgn * 104, -110), (sgn * 120, -76), (sgn * 116, -40), (sgn * 98, -34),
                       (sgn * 96, -70), (sgn * 84, -90)])
        ink.part(tuft, "#eeede8", shade=0.12, sk=0.8)
    ink.fill(ellipse(-26, -136, 30, 12), "#ffffff", a=0.45)
    ink.c.save()
    ink.c.translate(fx, 0)
    # wrinkles
    for i in range(3):
        ink.line(smooth([(-46, -118 + i * 12), (0, -122 + i * 12), (46, -118 + i * 12)], closed=False), 0.35, "#b98b6e")
    # eyes behind round glasses, heavy lids
    lid = min(1.0, pose.get("lid", 0.45) + pose.get("blink", 0.0))
    lx, ly = pose.get("look", (0, 0))
    ly += 4 * down
    for sgn in (-1, 1):
        ex, ey = sgn * 40, -40
        eye = ellipse(ex, ey, 22, 25)
        ink.fill(eye, "#fbfbf7")
        ink.fill(ellipse(ex + lx * 8, ey + 4 + ly * 6, 6.5, 7.5), "#1a1412")
        lidp = inter(eye, poly([(ex - 40, ey - 40), (ex + 40, ey - 40), (ex + 40, ey - 25 + 50 * lid),
                                (ex - 40, ey - 25 + 50 * lid)]))
        ink.fill(lidp, mix(SKIN_G, "#c98e74", 0.35))
        ink.line(poly([(ex - 23, ey - 25 + 50 * lid), (ex + 23, ey - 25 + 50 * lid)], closed=False), 0.7)
        ink.line(eye, 0.7)
        ink.line(smooth([(ex - 18, ey + 30), (ex, ey + 36), (ex + 18, ey + 30)], closed=False), 0.35, "#b98b6e")   # bags
        # bushy white brows
        bb = pose.get("brow", 0.0) * 8
        ink.part(smooth([(ex - 30, ey - 34 - bb), (ex, ey - 46 - bb), (ex + 30, ey - 36 - bb), (ex + 26, ey - 26 - bb),
                         (ex - 26, ey - 26 - bb)]), "#eeede8", k=0.6, shade=0.15)
    gy = 18 * pose.get("peer", 0.0)          # glasses slide down his nose when he peers over them
    for sgn in (-1, 1):                      # glasses
        ink.line(ellipse(sgn * 40, -38 + gy, 34, 31), 0.95, "#3a2c22")
        ink.fill(ellipse(sgn * 40 - 12, -54 + gy, 10, 5), "#ffffff", a=0.5)
    ink.line(smooth([(-8, -44 + gy), (0, -50 + gy), (8, -44 + gy)], closed=False), 0.9, "#3a2c22")
    ink.line(poly([(-74, -42 + gy), (-100, -46)], closed=False), 0.8, "#3a2c22")
    ink.line(poly([(74, -42 + gy), (100, -46)], closed=False), 0.8, "#3a2c22")
    # big nose
    nose = smooth([(-6, -30), (12, 0), (26, 30), (16, 46), (-4, 48), (-20, 40), (-14, 20)])
    ink.part(nose, SKIN_G, k=0.8, shade=0.14)
    # jowls + mouth
    ink.line(smooth([(-58, 50), (-66, 84), (-52, 108)], closed=False), 0.4, "#b98b6e")
    ink.line(smooth([(58, 50), (66, 84), (52, 108)], closed=False), 0.4, "#b98b6e")
    o, r, w = viseme(pose)
    mouth(ink, 0, 82, 46 * w, o, r, smile=pose.get("smile", -0.35), k=0.75)
    ink.c.restore()


def _gp_hands_up(ink, pose):
    """Shock: the clipboard is gone and both hands come up level with the jaw."""
    u = pose.get("up", 1.0)
    for sgn in (-1, 1):
        hx, hy = sgn * (150 + 10 * u), -300 - 150 * u
        arm = smooth([(sgn * 124, -330), (sgn * 172, -270), (sgn * 182, -200), (sgn * 160, -170), (sgn * 140, -220),
                      (hx + sgn * 14, hy + 40), (hx - sgn * 14, hy + 30)])
        ink.part(arm, "#f3f2ec", shade=0.1)
        palm = smooth([(hx - 26, hy + 20), (hx - 30, hy - 30), (hx - 14, hy - 50), (hx + 4, hy - 52), (hx + 20, hy - 46),
                       (hx + 30, hy - 20), (hx + 26, hy + 22)])
        ink.part(palm, SKIN_G, shade=0.12)
        for k in (-14, -2, 10):
            ink.line(poly([(hx + k, hy - 44), (hx + k + 1, hy - 26)], closed=False), 0.4)


def _sheet(ink, cx, cy, rot, color="#fbfaf4"):
    m = skia.Matrix()
    m.setRotate(rot, cx, cy)
    p = poly([(cx - 50, cy - 18), (cx + 50, cy - 22), (cx + 54, cy + 14), (cx - 46, cy + 18)])
    p.transform(m)
    ink.part(p, color, k=0.6, shade=0.0)


def _board(ink, cx, cy, rot):
    m = skia.Matrix()
    m.setRotate(rot, cx, cy)
    p = poly([(cx - 80, cy - 26), (cx + 84, cy - 30), (cx + 92, cy + 22), (cx - 74, cy + 28)])
    p.transform(m)
    ink.part(p, "#9a6b3f", shade=0.06)


def falling_board(ink, sx, sy, x, y, u):
    """The clipboard drops out of his hands at (sx, sy) and lands where dropped_board draws it (x, y); the two
    sheets slip off and see-saw down after it. u runs 0..1 over about a second."""
    for dx, dy, rot, ph in ((-120, 30, -18, 0.0), (150, 10, 24, 1.7)):
        v = min(1.0, u / 0.95)
        k = 1 - v
        cx = sx + (x + dx - sx) * v + 46 * math.sin(v * 8 + ph) * k
        cy = sy - 70 * math.sin(math.pi * min(1, v * 1.6)) * k + (y + dy - sy) * v ** 1.4
        _sheet(ink, cx, cy, rot * v + 35 * math.sin(v * 9 + ph) * k)
    v = min(1.0, u / 0.32) ** 2                       # the board itself just drops
    _board(ink, sx + (x + 5 - sx) * v, sy + (y - sy) * v, 10 * v)


def impact(ink, x, y, u, n=8, r0=30, r1=110):
    """A burst of short strokes where something hits (u 0..1 over its life)."""
    if u >= 1:
        return
    a = 1 - u
    for i in range(n):
        ang = i / n * 2 * math.pi + 0.3
        ra, rb = r0 + (r1 - r0) * u, r0 + (r1 - r0) * min(1, u + 0.35)
        p = poly([(x + ra * math.cos(ang), y + ra * math.sin(ang)), (x + rb * math.cos(ang), y + rb * math.sin(ang))],
                 closed=False)
        ink.line(p, 2.4 * a + 0.6, INK, a=a)
        ink.line(p, 1.3 * a + 0.3, "#fff3cf", a=a)


def dropped_board(ink, x, y, t=1.0):
    """The clipboard face down on the floor with two loose sheets."""
    for i, (dx, dy, rot) in enumerate([(-120, 30, -18), (150, 10, 24)]):
        m = skia.Matrix()
        m.setRotate(rot, x + dx, y + dy)
        sheet = poly([(x + dx - 50, y + dy - 18), (x + dx + 50, y + dy - 22), (x + dx + 54, y + dy + 14),
                      (x + dx - 46, y + dy + 18)])
        sheet.transform(m)
        ink.part(sheet, "#fbfaf4", k=0.6, shade=0.0)
    board = poly([(x - 80, y - 26), (x + 84, y - 30), (x + 92, y + 22), (x - 74, y + 28)])
    ink.part(board, "#9a6b3f", shade=0.06)


def chad_flag(ink, rod_x, y, pose=None, s=0.72):
    """The human flag: both hands on the height rod, body straight out to the right, face turned to us, deadpan.
    Built as a standing figure (shoulders at the origin, feet down +y) and turned -90 degrees, so +y points right."""
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(rod_x + 42 * s, y)
    c.scale(s, s)
    c.rotate(-90)
    wob = pose.get("wobble", 0.0)
    c.rotate(wob)
    # legs straight together, track pants, sneakers
    for sgn in (-1, 1):
        leg = smooth([(sgn * 6, 250), (sgn * 92, 246), (sgn * 82, 470), (sgn * 70, 640), (sgn * 16, 640), (sgn * 8, 470)])
        ink.part(leg, "#25252b", shade=0.08, light=(-0.55, 0.75))
        ink.line(poly([(sgn * 84, 270), (sgn * 72, 630)], closed=False), 1.4, "#efefef")
        shoe = smooth([(sgn * 12, 628), (sgn * 76, 628), (sgn * 86, 690), (sgn * 52, 704), (sgn * 10, 690)])
        ink.part(shoe, "#f4f3ee", shade=0.1, light=(-0.55, 0.75))
    torso = smooth([(-84, 270), (-100, 160), (-150, 60), (-176, 20), (-130, -6), (-56, -16), (56, -16), (130, -6),
                    (176, 20), (150, 60), (100, 160), (84, 270)], corners={0, 11})
    ink.part(torso, "#1c1c21", shade=0.07, light=(-0.55, 0.75))
    ink.line(smooth([(-110, 70), (-56, 104), (-6, 80)], closed=False), 0.55, "#3d3d46")
    ink.line(smooth([(6, 80), (56, 104), (110, 70)], closed=False), 0.55, "#3d3d46")
    # arms straight out to the sides of the standing figure, so once turned they run up and down the rod
    for sgn in (1, -1):
        arm = smooth([(sgn * 130, -24), (sgn * 210, -44), (sgn * 330, -62), (sgn * 338, -24), (sgn * 210, 14),
                      (sgn * 140, 34)])
        ink.part(arm, SKIN_T, shade=0.12, light=(-0.55, 0.75))
        sleeve = inter(arm, poly([(sgn * 110, -90), (sgn * 210, -90), (sgn * 210, 60), (sgn * 110, 60)]))
        ink.fill(sleeve, "#1c1c21")
        ink.line(sleeve, 0.9)
        ink.part(ellipse(sgn * 352, -42, 28, 32), SKIN_T, shade=0.12)
    # neck and head, turned back toward us so the face reads
    ink.part(poly([(-46, -10), (-40, -70), (40, -70), (46, -10)]), SKIN_T, shade=0.2)
    c.save()
    c.translate(0, -160)
    c.rotate(pose.get("head_rot", 80))
    chad_face(ink, pose)
    c.restore()
    c.restore()


# ------------------------------------------------------------------ mom (Dec 3)

SKIN_M = "#efc3a0"

# Mom's gestures: wrist targets in her local coordinates (origin on the floor between her feet), the hand shape,
# and whether that hand holds the beanie.
GEST_MOM = {
    "offer": {"L": (-172, -470, "fist"), "R": (235, -620, "hold")},     # hat held out, other fist on her hip
    "hip":   {"L": (-172, -470, "fist"), "R": (178, -470, "hold")},     # both on her hips, the hat in one
    "point": {"L": (-172, -470, "fist"), "R": (215, -720, "hold")},     # hat raised, about to make her point
    # Dec 6 (Poinsettia): the pot in her right hand
    "snatch":  {"L": (-80, -560, "fist"), "R": (40, -590, "pot")},     # hugged to her chest
    "pot_hip": {"L": (-172, -470, "fist"), "R": (190, -520, "pot")},
    "pot_up":  {"L": (-172, -470, "fist"), "R": (200, -700, "pot")},
    "pot_out": {"L": (-172, -470, "fist"), "R": (270, -640, "pot")},    # held out to him: you go first
    # Dec 8 (Spiked Cocoa): a travel thermos of cocoa "with a little something"
    "cocoa_out":   {"L": (-172, -470, "fist"), "R": (275, -650, "thermos")},   # held out to him
    "cocoa_hip":   {"L": (-172, -470, "fist"), "R": (190, -520, "thermos")},
    "cocoa_chest": {"L": (-80, -560, "fist"), "R": (40, -590, "thermos")},     # pulled back: more for me
    "cocoa_up":    {"L": (-172, -470, "fist"), "R": (215, -760, "thermos")},   # raised to the tree
    # Dec 15 (Too Cold To Snow): an ice scraper in her left hand, the car's windshield on her left
    "scrape":       {"L": (-250, -800, "scraper"), "R": (172, -470, "fist")},
    "scrape_hip":   {"L": (-190, -520, "scraper"), "R": (172, -470, "fist")},
    "scrape_point": {"L": (-190, -520, "scraper"), "R": (240, -700, "fist")},
    "scrape_up":    {"L": (-220, -780, "scraper"), "R": (172, -470, "fist")},
    # Dec 18 (Light Bill): the tree's plug in her left hand, the outlet on the wall to her left
    "plug_in":  {"L": (-80, -600, "plug"), "R": (172, -470, "fist")},      # at the outlet
    "plug":     {"L": (-210, -640, "plug"), "R": (172, -470, "fist")},     # pulled, held at her side
    "plug_up":  {"L": (-200, -790, "plug"), "R": (172, -470, "fist")},     # held up: this
    "fists":    {"L": (-172, -470, "fist"), "R": (178, -470, "fist")},
    # Dec 19 (Airport Gravy): standing behind the belt, so her hands stay above it; a quart jar of gravy
    "jar_hug":  {"L": (-62, -690, "fist"), "R": (62, -700, "jar")},        # clutched to her chest
    "jar_up":   {"L": (-150, -640, "fist"), "R": (200, -800, "jar")},      # held up: exhibit A
    "jar_point": {"L": (-210, -800, "open"), "R": (70, -690, "jar")},
    "chug":     {"L": (-172, -600, "fist"), "R": (118, -846, "fist")},     # one hand under the tipped jar (the episode draws it)
    # Dec 23 (Grandma's Tinsel): behind the open XMAS box in the attic, a fistful of old silver tinsel in her right hand
    "tinsel_up":    {"L": (-150, -700, "fist"), "R": (215, -900, "tinsel")},    # lifted out: look at this
    "tinsel_fond":  {"L": (-62, -700, "fist"), "R": (110, -790, "tinsel")},     # held close, admiring it
    "tinsel_flat":  {"L": (-150, -700, "fist"), "R": (190, -870, "tinsel")},
    "tinsel_freeze": {"L": (-150, -700, "fist"), "R": (250, -920, "tinsel")},  # frozen beside her face
    "tinsel_out":   {"L": (-220, -760, "open"), "R": (300, -780, "tinsel")},    # held out at arm's length
}


def beanie(ink, cx, cy, s=1.0, color="#b83a3a", stripe="#f2e8d5", rot=0.0):
    """A knit beanie with a folded cuff, a stripe and a pom-pom. (cx, cy) is the top of the cuff."""
    c = ink.c
    c.save()
    c.translate(cx, cy)
    c.rotate(rot)
    c.scale(s, s)
    dome = smooth([(-92, 4), (-88, -60), (-50, -104), (0, -116), (50, -104), (88, -60), (92, 4)])
    ink.part(dome, color, shade=0.08, hi=0.04)
    ink.fill(inter(dome, poly([(-130, -62), (130, -62), (130, -40), (-130, -40)])), stripe)
    for k in range(-3, 4):
        ink.line(smooth([(k * 25, 0), (k * 22, -50), (k * 14, -98)], closed=False), 0.3, shade_of(color, 0.7))
    cuff = rrect(-98, -14, 98, 34, 14)
    ink.part(cuff, color, shade=0.12)
    for k in range(-8, 9):
        ink.line(poly([(k * 11, -8), (k * 11, 28)], closed=False), 0.25, shade_of(color, 0.65))
    pts = [((34 + 5 * (i % 2)) * math.cos(i / 14 * 2 * math.pi), -140 + (34 + 5 * (i % 2)) * math.sin(i / 14 * 2 * math.pi))
           for i in range(14)]
    ink.part(smooth(pts), stripe, shade=0.12)
    c.restore()


def mom_face(ink, pose):
    turn = pose.get("turn", 0.0)
    fx = turn * 18
    hair = "#7a5a45"
    back = smooth([(-134, -96), (-80, -160), (0, -172), (80, -160), (134, -96), (146, 0), (142, 80), (118, 118),
                   (60, 104), (-60, 104), (-118, 118), (-142, 80), (-146, 0)])
    ink.part(back, hair, shade=0.05)
    face = smooth([(-96, -80), (-70, -130), (0, -148), (70, -130), (96, -80), (100, 0), (84, 70), (46, 116), (0, 130),
                   (-46, 116), (-84, 70), (-100, 0)])
    ink.part(face, SKIN_M, shade=0.07, hi=0.03)
    for sgn in (-1, 1):                                    # little gold earrings
        ink.part(ellipse(sgn * 98, 58, 7, 7), "#e0b54a", k=0.5, shade=0.2)
    ink.c.save()
    ink.c.translate(fx, 0)
    for sgn in (-1, 1):
        ink.fill(ellipse(sgn * 58, 42, 22, 12), "#e58a83", a=0.22, blur=6)       # cheeks
    lid = min(1.0, pose.get("lid", 0.15) + pose.get("blink", 0.0))
    lx, ly = pose.get("look", (0, 0))
    bb = pose.get("brow", 0.0) * 9
    for sgn in (-1, 1):
        ex, ey = sgn * 38, -22
        eye = ellipse(ex, ey, 19, 21)
        ink.fill(eye, "#fbfbf7")
        ink.fill(ellipse(ex + lx * 7, ey + 2 + ly * 5, 8, 9), "#4a2f22")
        ink.fill(ellipse(ex + lx * 7 + 2, ey - 2 + ly * 5, 2.5, 2.5), "#ffffff")
        lidp = inter(eye, poly([(ex - 30, ey - 30), (ex + 30, ey - 30), (ex + 30, ey - 21 + 42 * lid),
                                (ex - 30, ey - 21 + 42 * lid)]))
        ink.fill(lidp, mix(SKIN_M, "#c98e74", 0.3))
        ink.line(poly([(ex - 20, ey - 21 + 42 * lid), (ex + 20, ey - 21 + 42 * lid)], closed=False), 1.0)
        ink.line(eye, 0.6)
        ink.line(poly([(ex + sgn * 17, ey - 14 + 30 * lid), (ex + sgn * 27, ey - 22 + 30 * lid)], closed=False), 0.8)  # lash
        tilt_in = pose.get("frown", 0.0) * 8
        ink.line(smooth([(ex - 22, ey - 32 - bb + (tilt_in if sgn < 0 else 0) * 0), (ex, ey - 40 - bb),
                         (ex + 22, ey - 34 - bb)], closed=False), 1.2, "#5a3f30")
    ink.line(smooth([(-2, -6), (-8, 30), (2, 38), (12, 34)], closed=False), 0.6)          # nose
    o, r, w = viseme(pose)
    mouth(ink, 0, 76, 44 * w, o, r, smile=pose.get("smile", -0.12), lip="#b5525a", k=0.75)
    ink.c.restore()
    # bangs swept to one side off a part, sides down to the jaw
    ink.part(smooth([(-40, -158), (40, -160), (104, -128), (122, -70), (98, -40), (84, -92), (30, -112), (-34, -104),
                     (-88, -64), (-112, -40), (-118, -98)]), hair, shade=0.06, hi=0.05)
    for sgn in (-1, 1):
        ink.part(smooth([(sgn * 96, -120), (sgn * 140, -40), (sgn * 140, 60), (sgn * 120, 112), (sgn * 96, 96),
                         (sgn * 104, 20), (sgn * 96, -60)]), hair, shade=0.06)
    for k in range(3):
        ink.line(smooth([(-20 + k * 30, -150), (40 + k * 24, -128), (90 + k * 8, -86)], closed=False), 0.35,
                 shade_of(hair, 0.75))
    # reading glasses pushed up into her hair
    for sgn in (-1, 1):
        ink.line(ellipse(sgn * 30, -150, 26, 16), 0.8, "#7a2632")
    ink.line(poly([(-6, -152), (6, -152)], closed=False), 0.8, "#7a2632")


def mom_arm(ink, sgn, wrist, kind, cardigan):
    S = (sgn * 148, -770)
    e, w = ik2(S[0], S[1], wrist[0], wrist[1], 190, 180, sgn)
    ink.part(capsule(S, e, 42, 32, bulge=1.05), cardigan, shade=0.1, hi=0.03)
    ink.part(capsule(e, w, 32, 25, bulge=1.02), cardigan, shade=0.1, hi=0.03)
    ang = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ink.part(capsule((w[0] - ux * 22, w[1] - uy * 22), (w[0] - ux * 4, w[1] - uy * 4), 27, 27, cap=0.3), shade_of(cardigan, 0.9),
             k=0.7, shade=0.0)                                                        # ribbed cuff
    if kind == "hold":                                       # the beanie hangs from her fist by its cuff
        beanie(ink, w[0] + ux * 40, w[1] + uy * 40 + 10, 0.62, rot=ang - 90 if wrist[1] > -520 else 0)
    if kind == "thermos":                                    # a red travel thermos, steel cap, a wisp of steam
        fx, fy = w[0] + ux * 26, w[1] + uy * 26
        ink.part(rrect(fx - 34, fy - 190, fx + 34, fy + 30, 14), "#b8323b", k=0.8, shade=0.12, hi=0.08)
        ink.fill(rrect(fx - 34, fy - 120, fx + 34, fy - 104, 2), "#f2e8d5")
        ink.part(rrect(fx - 30, fy - 236, fx + 30, fy - 186, 10), "#c9ccd2", k=0.6, shade=0.12, hi=0.1)
        ink.part(rrect(fx - 22, fy + 26, fx + 22, fy + 40, 4), "#c9ccd2", k=0.4, shade=0.1)
    if kind == "scraper":                                    # a blue ice scraper, blade out past her fist
        fx, fy = w[0] + ux * 20, w[1] + uy * 20
        ink.part(capsule((fx - ux * 30, fy - uy * 30), (fx + ux * 40, fy + uy * 40), 16, 16), "#2f6fd1", k=0.7,
                 shade=0.12, hi=0.06)
        bx, by = fx + ux * 70, fy + uy * 70
        nx, ny = -uy, ux
        ink.part(poly([(bx - nx * 52, by - ny * 52), (bx + nx * 52, by + ny * 52),
                       (bx + nx * 46 + ux * 40, by + ny * 46 + uy * 40), (bx - nx * 46 + ux * 40, by - ny * 46 + uy * 40)]),
                 "#4a8cf0", k=0.7, shade=0.1, hi=0.1)
    if kind == "plug":                                       # a two-prong plug, prongs out of her fist
        fx, fy = w[0] + ux * 18, w[1] + uy * 18
        ink.part(rrect(fx - 18, fy - 22, fx + 18, fy + 22, 6), "#2a5a34", k=0.6, shade=0.1, hi=0.08)
        for d in (-8, 8):
            ink.part(poly([(fx + d - 3, fy - 22), (fx + d + 3, fy - 22), (fx + d + 3, fy - 46), (fx + d - 3, fy - 46)]),
                     "#d8dce4", k=0.3, shade=0.1)
    if kind == "tinsel":                                     # Dec 23: strands hang straight down from her fist
        from toon_rooms import tinsel_strands
        tinsel_strands(ink, w[0], w[1] + 18, n=40, length=270, seed=5, spread=60)
    if kind == "jar":                                        # Dec 19: her fist goes around the middle of the jar
        from toon_rooms import gravy_jar
        gravy_jar(ink, w[0] - 10, w[1] - 172, 1.0, 4)
    if kind == "pot":                                        # a potted poinsettia sitting in her hand
        from toon_rooms import poinsettia
        poinsettia(ink, w[0] + ux * 30, w[1] + uy * 30 + 44, 0.92, foil="#b8323b", seed=77)
    hand(ink, w[0], w[1], ang, "fist", SKIN_M, sgn)


def mom(ink, x, y, pose=None, s=1.0):
    """Mom, standing (origin on the floor between her feet): ash-brown bob, plum cardigan over a cream turtleneck,
    jeans, fuzzy slippers, reading glasses pushed up into her hair. pose["wL"/"wR"] wrists, "hL"/"hR" hands."""
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    cardigan = "#9c5f6e"
    ink.fill(ellipse(0, 6, 150, 20), "#000000", a=0.2, blur=14)
    for sgn in (-1, 1):
        ink.part(smooth([(sgn * 8, -490), (sgn * 98, -480), (sgn * 90, -250), (sgn * 74, -40), (sgn * 22, -40),
                         (sgn * 20, -250)]), "#3c4a63", shade=0.08, hi=0.03)
        ink.part(smooth([(sgn * 12, -50), (sgn * 86, -54), (sgn * 104, -16), (sgn * 82, 6), (sgn * 8, 4)]), "#d8cfc6",
                 shade=0.1)
    sway = pose.get("lean", 0.0) * 12
    c.save()
    c.translate(sway, 0)
    ink.part(poly([(-44, -812), (44, -812), (34, -420), (-34, -420)]), "#efe6d2", shade=0.04)     # turtleneck body
    for sgn in (-1, 1):
        half = smooth([(sgn * 40, -818), (sgn * 150, -792), (sgn * 176, -700), (sgn * 166, -560), (sgn * 176, -420),
                       (sgn * 120, -404), (sgn * 36, -402), (sgn * 30, -600)], corners={0, 6, 7})
        ink.part(half, cardigan, shade=0.07, hi=0.03)
        ink.line(smooth([(sgn * 120, -404), (sgn * 128, -440), (sgn * 36, -438)], closed=False), 0.3,
                 shade_of(cardigan, 0.7))
    for k in range(4):
        ink.part(ellipse(-48, -720 + k * 80, 7, 7), "#e8dcc4", k=0.4, shade=0.2)
    ink.part(rrect(-60, -862, 60, -806, 22), "#efe6d2", shade=0.1)                                # rolled collar
    for k in range(-4, 5):
        ink.line(poly([(k * 12, -856), (k * 12, -812)], closed=False), 0.25, "#cfc4ad")
    for sgn, side in ((-1, "L"), (1, "R")):
        g = GEST_MOM["offer"][side]
        mom_arm(ink, sgn, pose.get("w" + side, g[:2]), pose.get("h" + side, g[2]), cardigan)
    head(ink, sway * 1.2, -982, pose, mom_face)
    c.restore()
    c.restore()


# ------------------------------------------------------------------ friend (Dec 5, toon_treelot)

# The employed friend (the Wrapped driver, now in 2D): short dark hair with a side part, a trimmed beard, rectangular
# glasses, an olive puffer over a grey hoodie, a charcoal scarf, dark jeans, brown boots. Standing; origin on the
# ground between his feet. Wrist targets in local coordinates, L is screen left.
SKIN_F = "#d9a27c"
GEST_FRIEND = {
    "tag":   {"L": (-150, -520, "fist"), "R": (240, -650, "fist")},    # holding the price tag up to read it
    "palms": {"L": (-250, -640, "open"), "R": (250, -640, "open")},    # "it's a tree"
    "rest":  {"L": (-160, -470, "fist"), "R": (160, -470, "fist")},
    "point": {"L": (-160, -470, "fist"), "R": (300, -760, "open")},    # at the chad, palm out
    # Dec 6 (All-Nighter): seated behind the table and his laptop
    "type":     {"L": (-110, -690, "fist"), "R": (110, -690, "fist")},
    "can":      {"L": (-110, -690, "fist"), "R": (160, -830, "can")},
    "hands_up": {"L": (-280, -900, "open"), "R": (280, -900, "open")},
    "point_up": {"L": (-110, -690, "fist"), "R": (300, -820, "open")},
    # Dec 15 (Breakup Season): his phone held up, screen to us
    "phone":    {"L": (-110, -690, "fist"), "R": (70, -730, "text")},
    "phone_low": {"L": (-110, -690, "fist"), "R": (110, -680, "text")},
    "phone_buzz": {"L": (-110, -690, "fist"), "R": (70, -740, "text_buzz")},
    "phone_up": {"L": (-280, -900, "open"), "R": (90, -720, "text")},
    # Dec 18 (Itchy Sweater): standing behind the party desk in the ugly sweater
    "scratch":  {"L": (-70, -880, "fist"), "R": (80, -870, "fist")},      # both hands at his neck (jittered)
    "scratch1": {"L": (-160, -470, "fist"), "R": (60, -880, "fist")},     # one hand at his neck
    "label":    {"L": (-40, -860, "fist"), "R": (60, -720, "label")},     # collar pulled out, reading the tag
}


def friend_face(ink, pose):
    turn = pose.get("turn", 0.0)
    fx = turn * 18
    hair = "#3a2a22"
    ink.part(smooth([(-112, -96), (-70, -150), (0, -160), (70, -150), (112, -96), (118, -30), (-118, -30)]), hair,
             shade=0.05)
    face = smooth([(-98, -96), (-64, -140), (0, -150), (64, -140), (98, -96), (104, -10), (96, 56), (70, 104),
                   (28, 124), (-28, 124), (-70, 104), (-96, 56), (-104, -10)])
    ink.part(face, SKIN_F, shade=0.07, hi=0.03)
    for sgn in (-1, 1):                                                      # ears
        ink.part(ellipse(sgn * 104, -4, 16, 26), SKIN_F, k=0.7, shade=0.15)
    beard = inter(face, smooth([(-110, 0), (-80, 30), (-40, 44), (40, 44), (80, 30), (110, 0), (100, 150), (-100, 150)]))
    ink.fill(beard, "#3a2a22", a=0.9)
    ink.c.save()
    ink.c.translate(fx, 0)
    o, r, w = viseme(pose)
    ink.fill(ellipse(0, 76, 40 * w + 14, 22 + 26 * o), SKIN_F)               # lips area cut out of the beard
    mouth(ink, 0, 76, 40 * w, o, r, smile=pose.get("smile", -0.1), lip="#a5604f", k=0.75)
    lid = min(1.0, pose.get("lid", 0.2) + pose.get("blink", 0.0))
    lx, ly = pose.get("look", (0, 0))
    bb = pose.get("brow", 0.0) * 10
    for sgn in (-1, 1):
        ex, ey = sgn * 40, -26
        eye = ellipse(ex, ey, 17, 18)
        ink.fill(eye, "#fbfbf7")
        ink.fill(ellipse(ex + lx * 6, ey + 2 + ly * 5, 7.5, 8.5), "#3b2a1e")
        ink.fill(ellipse(ex + lx * 6 + 2, ey - 2 + ly * 5, 2.4, 2.4), "#ffffff")
        lidp = inter(eye, poly([(ex - 30, ey - 30), (ex + 30, ey - 30), (ex + 30, ey - 18 + 36 * lid),
                                (ex - 30, ey - 18 + 36 * lid)]))
        ink.fill(lidp, mix(SKIN_F, "#a8735a", 0.3))
        ink.line(poly([(ex - 17, ey - 18 + 36 * lid), (ex + 17, ey - 18 + 36 * lid)], closed=False), 0.9)
        ink.line(eye, 0.6)
        ink.fill(smooth([(ex - 24, ey - 34 - bb), (ex, ey - 44 - bb * 1.2), (ex + 24, ey - 36 - bb),
                         (ex + 22, ey - 29 - bb), (ex, ey - 36 - bb * 1.2), (ex - 22, ey - 27 - bb)]), "#2e211a")
        ink.line(rrect(ex - 30, ey - 22, ex + 30, ey + 20, 8), 1.0, "#1d1d22")   # rectangular frames
    ink.line(poly([(-10, -12), (10, -12)], closed=False), 1.0, "#1d1d22")
    ink.line(smooth([(-2, -8), (-10, 26), (0, 34), (12, 30)], closed=False), 0.6)     # nose
    ink.c.restore()
    # short hair on top, a side part on his left (screen right), swept over
    ink.part(smooth([(-110, -70), (-104, -128), (-50, -176), (30, -182), (96, -150), (116, -96), (100, -84),
                     (60, -128), (34, -132), (-40, -122), (-90, -94)]), hair, shade=0.06, hi=0.05)
    for k in range(4):
        ink.line(smooth([(40 - k * 34, -170 + 4 * k), (-10 - k * 30, -140 + 4 * k), (-60 - k * 12, -108 + 6 * k)],
                        closed=False), 0.35, "#5a4436")


def friend_arm(ink, sgn, wrist, kind, coat, puffer=True, t=0.0):
    S = (sgn * 150, -790)
    e, w = ik2(S[0], S[1], wrist[0], wrist[1], 190, 180, sgn)
    ink.part(capsule(S, e, 60 if puffer else 48, 50 if puffer else 40, bulge=1.08), coat, shade=0.1, hi=0.04)
    ink.part(capsule(e, w, 50 if puffer else 40, 40 if puffer else 32, bulge=1.06), coat, shade=0.1, hi=0.04)
    for u in ((0.35, 0.7) if puffer else ()):                               # puffer baffles across the sleeve
        for a, b in ((S, e), (e, w)):
            mx, my = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * 42, dx / L * 42
            ink.line(smooth([(mx - nx, my - ny), (mx + dx / L * 6, my + dy / L * 6), (mx + nx, my + ny)], closed=False),
                     0.35, shade_of(coat, 0.7))
    ang = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    if not puffer:                                                           # ribbed hoodie cuff
        ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        ink.part(capsule((w[0] - ux * 20, w[1] - uy * 20), (w[0] - ux * 2, w[1] - uy * 2), 33, 33, cap=0.3),
                 shade_of(coat, 0.9), k=0.7, shade=0.0)
    if kind == "label":                                     # Dec 18: the sweater's care label, held up to read
        label(ink, w[0] - 10, w[1] - 70)
        kind = "fist"
    hand(ink, w[0], w[1], ang, kind, SKIN_F, sgn, t)


_LABEL_FONT = {}


def label(ink, x, y, text=("100%", "ACRYLIC")):
    """A white satin care label on a thread, the text big enough to read in the push-in."""
    if not _LABEL_FONT:
        import common
        _LABEL_FONT["f"] = common.font("Bricolage-800", 27)
    ink.line(smooth([(x - 20, y - 150), (x - 10, y - 90), (x, y - 56)], closed=False), 0.3, "#e9e6df")
    ink.part(rrect(x - 78, y - 60, x + 78, y + 60, 4), "#fbfaf6", k=0.6, shade=0.05, hi=0.04)
    ink.line(rrect(x - 70, y - 52, x + 70, y + 52, 3), 0.25, "#c9c4b4")
    f = _LABEL_FONT["f"]
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.15, 0.12, 0.12, 1))
    for i, ln in enumerate(text):
        w = f.measureText(ln)
        ink.c.drawString(ln, x - w / 2, y - 8 + i * 36, f, p)


def rosette(ink, x, y, text="1ST", color="#e8c04a", s=1.0):
    """A contest rosette: pleated ring, two ribbon tails, the place in the middle."""
    if "r" not in _LABEL_FONT:
        import common
        _LABEL_FONT["r"] = common.font("Bricolage-800", 34)
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for sgn in (-1, 1):
        ink.part(poly([(sgn * 10, 20), (sgn * 44, 20), (sgn * 56, 130), (sgn * 34, 112), (sgn * 18, 136)]),
                 shade_of(color, 0.85), k=0.6, shade=0.08)
    pts = [((62 + 8 * (i % 2)) * math.cos(i / 24 * 2 * math.pi), (62 + 8 * (i % 2)) * math.sin(i / 24 * 2 * math.pi))
           for i in range(24)]
    ink.part(poly(pts), color, k=0.7, shade=0.08, hi=0.08)
    ink.part(ellipse(0, 0, 42, 42), "#fbfaf6", k=0.5, shade=0.05)
    f = _LABEL_FONT["r"]
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.15, 0.12, 0.12, 1))
    w = f.measureText(text)
    c.drawString(text, -w / 2, 12, f, p)
    c.restore()


def friend(ink, x, y, pose=None, s=1.0):
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    coat = "#5f6b3c"
    ink.fill(ellipse(0, 6, 160, 22), "#000000", a=0.22, blur=14)
    for sgn in (-1, 1):
        ink.part(smooth([(sgn * 8, -470), (sgn * 104, -470), (sgn * 96, -250), (sgn * 82, -50), (sgn * 24, -50),
                         (sgn * 22, -250)]), "#2c3446", shade=0.08, hi=0.03)                     # jeans
        ink.part(smooth([(sgn * 14, -80), (sgn * 92, -86), (sgn * 116, -30), (sgn * 112, 4), (sgn * 10, 6),
                         (sgn * 6, -40)]), "#6b4428", shade=0.12)                                 # boots
        ink.line(poly([(sgn * 12, -10), (sgn * 112, -10)], closed=False), 0.4, "#3b2414")
    sway = pose.get("lean", 0.0) * 12
    breathe = pose.get("breathe", 0.0) * 4
    c.save()
    c.translate(sway, -breathe)
    hoodie = pose.get("top") in ("hoodie", "sweater")   # Dec 6: a grey hoodie; Dec 18: the ugly sweater
    if pose.get("top") == "sweater":
        coat = "#c2283a"
        body = smooth([(-140, -830), (-168, -770), (-160, -560), (-150, -420), (-120, -400), (120, -400), (150, -420),
                       (160, -560), (168, -770), (140, -830), (60, -846), (-60, -846)])
        ink.part(body, coat, shade=0.07, hi=0.04)
        band = inter(body, poly([(-200, -720), (200, -720), (200, -600), (-200, -600)]))
        ink.fill(band, "#1f7a43")
        for k in range(-7, 8):                                  # white zigzag rows above and below the band
            for yy, d in ((-736, 14), (-584, -14)):
                ink.line(poly([(k * 22 - 11, yy), (k * 22, yy + d), (k * 22 + 11, yy)], closed=False), 0.4, "#f4efe2")
        for k in range(-3, 4):                                  # snowflakes in the band
            fx, fy = k * 44, -660
            for a in range(3):
                ang = a * math.pi / 3
                ink.line(poly([(fx - 14 * math.cos(ang), fy - 14 * math.sin(ang)),
                               (fx + 14 * math.cos(ang), fy + 14 * math.sin(ang))], closed=False), 0.35, "#f4efe2")
        # a reindeer face on the belly with a red pom-pom nose
        ink.part(ellipse(0, -500, 50, 44), "#8a5a34", k=0.6, shade=0.08)
        for sgn in (-1, 1):
            ink.line(smooth([(sgn * 30, -536), (sgn * 54, -590), (sgn * 80, -600)], closed=False), 0.6, "#5a3a20")
            ink.line(smooth([(sgn * 50, -578), (sgn * 70, -560)], closed=False), 0.5, "#5a3a20")
            ink.fill(ellipse(sgn * 18, -510, 6, 7), "#1d1d22")
        ink.part(ellipse(0, -480, 16, 15), "#ff3048", k=0.5, shade=0.1, hi=0.3)
        ink.fill(ellipse(0, -480, 30, 30), "#ff3048", a=0.35, blur=10)
        for k in range(-6, 7):                                  # ribbed hem
            ink.line(poly([(k * 22, -432), (k * 22, -404)], closed=False), 0.25, shade_of(coat, 0.7))
        ink.part(poly([(-50, -890), (50, -890), (44, -846), (-44, -846)]), SKIN_F, k=0.0, shade=0.2, outline=False)
        ink.part(smooth([(-72, -852), (0, -824), (72, -852), (66, -832), (0, -800), (-66, -832)]), "#1f7a43", k=0.6,
                 shade=0.06)                                    # ribbed crew collar
        if pose.get("first", 0.0) > 0:
            rosette(ink, 96, -770, "1ST", s=0.9 * min(1.0, pose["first"]))
    elif hoodie:
        coat = "#7b818d"
        body = smooth([(-140, -830), (-168, -770), (-160, -560), (-150, -420), (-120, -400), (120, -400), (150, -420),
                       (160, -560), (168, -770), (140, -830), (60, -846), (-60, -846)])
        ink.part(body, coat, shade=0.07, hi=0.04)
        ink.part(smooth([(-96, -846), (-60, -900), (60, -900), (96, -846), (40, -820), (-40, -820)]), shade_of(coat, 0.85),
                 k=0.8, shade=0.06)                                                            # the hood behind his neck
        ink.part(poly([(-50, -890), (50, -890), (44, -846), (-44, -846)]), SKIN_F, k=0.0, shade=0.2, outline=False)
        ink.line(smooth([(-70, -850), (0, -812), (70, -850)], closed=False), 0.8)
        for sgn in (-1, 1):                                                                     # drawstrings
            ink.line(smooth([(sgn * 24, -824), (sgn * 28, -760), (sgn * 22, -716)], closed=False), 0.5, "#e9e6df")
        ink.part(rrect(-110, -560, 110, -470, 20), shade_of(coat, 0.92), k=0.5, shade=0.0)      # front pocket
    else:
        body = smooth([(-150, -820), (-190, -760), (-186, -560), (-170, -420), (-130, -400), (130, -400), (170, -420),
                       (186, -560), (190, -760), (150, -820), (60, -840), (-60, -840)])
        ink.part(body, coat, shade=0.07, hi=0.04)
        for k in range(5):                                                       # quilted baffles
            yy = -780 + k * 76
            ink.line(smooth([(-182, yy), (0, yy + 10), (182, yy)], closed=False), 0.4, shade_of(coat, 0.7))
        ink.line(poly([(0, -830), (0, -404)], closed=False), 0.6, shade_of(coat, 0.55))             # zip
        ink.part(rrect(-70, -880, 70, -808, 26), "#4b4d55", shade=0.12)                            # scarf
        ink.part(poly([(28, -822), (74, -818), (80, -716), (34, -720)]), "#4b4d55", k=0.8, shade=0.1)            # scarf end
        for k in range(3):
            ink.line(poly([(36, -740 + k * 8), (78, -738 + k * 8)], closed=False), 0.3, "#2f3036")
    for sgn, side in ((-1, "L"), (1, "R")):
        g = GEST_FRIEND["rest"][side]
        friend_arm(ink, sgn, pose.get("w" + side, g[:2]), pose.get("h" + side, g[2]), coat, not hoodie,
                   pose.get("t", 0.0))
    head(ink, sway * 1.2, -1010, pose, friend_face)
    c.restore()
    c.restore()


def price_tag(ink, x, y, rot, text="$90", font=None):
    """A manila tag on a string, hand-written price."""
    c = ink.c
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    ink.line(poly([(0, -70), (0, -4)], closed=False), 0.5, "#c9c2b0")
    tag = smooth([(-40, 0), (40, 0), (48, 16), (48, 110), (-48, 110), (-48, 16)], corners={2, 3, 4, 5})
    ink.part(tag, "#e9d39a", k=0.8, shade=0.08)
    ink.fill(ellipse(0, 18, 7, 7), "#7a6a4a")
    if font is not None:
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.62, 0.1, 0.1, 1))
        wdt = font.measureText(text)
        c.drawString(text, -wdt / 2, 86, font, p)
    c.restore()


# ------------------------------------------------------------------ girlfriend (Dec 7, toon_mistletoe)

# The chad's girlfriend: mid twenties, long dark-brown hair off a centre part past her shoulders, small gold hoops, a
# camel wool coat open over a deep red sweater, a cream knit scarf, dark jeans, black ankle boots. Standing; origin on
# the floor between her feet. Wrist targets in local coordinates, L is screen left.
SKIN_GF = "#efc3a0"
GEST_GF = {
    "rest":     {"L": (-168, -470, "fist"), "R": (168, -470, "fist")},
    "point_up": {"L": (-168, -470, "fist"), "R": (170, -1110, "open")},    # "look up": at the mistletoe
    "palm":     {"L": (-168, -470, "fist"), "R": (260, -650, "open")},     # "what?"
    "hip":      {"L": (-176, -490, "fist"), "R": (182, -480, "fist")},     # hands on her hips
    "clasp":    {"L": (-34, -560, "fist"), "R": (34, -560, "fist")},       # hands together in front
    # Dec 19 (Bad Wrapping): standing behind the kitchen table, so her hands stay above it
    "aghast":   {"L": (-250, -800, "open"), "R": (250, -790, "open")},
    "one_palm": {"L": (-250, -780, "open"), "R": (150, -640, "fist")},     # at the thing on the table
    "cross":    {"L": (70, -690, "fist"), "R": (-70, -720, "fist")},       # arms folded
    "cheeks":   {"L": (-74, -850, "fist"), "R": (74, -850, "fist")},       # hands up under her chin: she loves it
    # Dec 23 (Jingle Bells In Space): the passenger seat, hands above the dashboard
    "sing":     {"L": (-150, -780, "fist"), "R": (150, -800, "fist")},     # conducting along (the episode sways it)
    "bells":    {"L": (-150, -720, "fist"), "R": (190, -900, "bells")},    # a strap of sleigh bells, shaken at him
}


def gf_face(ink, pose):
    turn = pose.get("turn", 0.0)
    fx = turn * 16
    hair = "#3b2620"
    ink.part(smooth([(-128, -100), (-76, -160), (0, -170), (76, -160), (128, -100), (136, 40), (-136, 40)]), hair,
             shade=0.05)                                                   # the crown (the long back is behind the body)
    face = smooth([(-92, -84), (-64, -132), (0, -146), (64, -132), (92, -84), (96, -6), (80, 62), (44, 108), (0, 122),
                   (-44, 108), (-80, 62), (-96, -6)])
    ink.part(face, SKIN_GF, shade=0.07, hi=0.03)
    for sgn in (-1, 1):                                                    # small gold hoops
        ink.line(ellipse(sgn * 96, 62, 9, 12), 0.7, "#d9ae45")
    ink.c.save()
    ink.c.translate(fx, 0)
    for sgn in (-1, 1):
        ink.fill(ellipse(sgn * 56, 40, 22, 12), "#ee8a86", a=0.28, blur=6)      # cheeks (it's cold in the hall)
    lid = min(1.0, pose.get("lid", 0.1) + pose.get("blink", 0.0))
    lx, ly = pose.get("look", (0, 0))
    bb = pose.get("brow", 0.0) * 9
    for sgn in (-1, 1):
        ex, ey = sgn * 37, -22
        eye = ellipse(ex, ey, 19, 22)
        ink.fill(eye, "#fbfbf7")
        ink.fill(ellipse(ex + lx * 7, ey + 2 + ly * 6, 9, 10), "#4a2c1c")
        ink.fill(ellipse(ex + lx * 7 + 2.5, ey - 2 + ly * 6, 2.8, 2.8), "#ffffff")
        lidp = inter(eye, poly([(ex - 30, ey - 30), (ex + 30, ey - 30), (ex + 30, ey - 22 + 44 * lid),
                                (ex - 30, ey - 22 + 44 * lid)]))
        ink.fill(lidp, mix(SKIN_GF, "#c98e74", 0.3))
        ink.line(poly([(ex - 20, ey - 22 + 44 * lid), (ex + 20, ey - 22 + 44 * lid)], closed=False), 1.1)
        ink.line(eye, 0.6)
        for k in (0, 1):                                                   # two lashes at the outer corner
            ink.line(poly([(ex + sgn * (14 + 4 * k), ey - 16 + 32 * lid - 3 * k),
                           (ex + sgn * (26 + 4 * k), ey - 24 + 32 * lid - 3 * k)], closed=False), 0.75)
        ink.line(smooth([(ex - 22, ey - 33 - bb), (ex, ey - 41 - bb), (ex + 22, ey - 35 - bb)], closed=False), 1.15,
                 "#3b2620")
    ink.line(smooth([(-2, -4), (-7, 28), (2, 35), (10, 31)], closed=False), 0.55)          # nose
    o, r, w = viseme(pose)
    mouth(ink, 0, 74, 40 * w, o, r, smile=pose.get("smile", 0.0), lip="#c0505e", k=0.75)
    ink.c.restore()
    # centre part, hair falling either side of the face to past the shoulders
    for sgn in (-1, 1):
        ink.part(smooth([(sgn * 4, -152), (sgn * 70, -150), (sgn * 118, -110), (sgn * 140, -20), (sgn * 146, 120),
                         (sgn * 152, 250), (sgn * 112, 270), (sgn * 104, 120), (sgn * 98, 0), (sgn * 84, -82),
                         (sgn * 40, -118)]), hair, shade=0.06, hi=0.05)
        for k in range(3):
            ink.line(smooth([(sgn * (20 + k * 22), -146), (sgn * (90 + k * 14), -96), (sgn * (118 + k * 8), 60 + k * 50)],
                            closed=False), 0.35, shade_of(hair, 0.7))


def gf_arm(ink, sgn, wrist, kind, coat):
    S = (sgn * 140, -770)
    e, w = ik2(S[0], S[1], wrist[0], wrist[1], 190, 180, sgn)
    ink.part(capsule(S, e, 40, 31, bulge=1.05), coat, shade=0.1, hi=0.03)
    ink.part(capsule(e, w, 31, 24, bulge=1.02), coat, shade=0.1, hi=0.03)
    ang = math.degrees(math.atan2(w[1] - e[1], w[0] - e[0]))
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ink.part(capsule((w[0] - ux * 14, w[1] - uy * 14), (w[0] - ux * 2, w[1] - uy * 2), 25, 25, cap=0.3), "#8a2232",
             k=0.6, shade=0.0)                                             # the sweater cuff peeking out
    if kind == "bells":                                      # Dec 23: a leather strap of gold sleigh bells
        for k in range(5):
            bx, by = w[0] - 10 + k * 8, w[1] + 30 + k * 34
            ink.part(ellipse(bx, by, 17, 17), "#e0b43a", k=0.6, shade=0.15, hi=0.2)
            ink.line(poly([(bx - 8, by + 4), (bx + 8, by + 4)], closed=False), 0.3, "#6a4a10")
        ink.part(capsule((w[0], w[1] + 10), (w[0] + 32, w[1] + 180), 9, 9), "#7a3a22", k=0.5, shade=0.1)
        kind = "fist"
    hand(ink, w[0], w[1], ang, kind, SKIN_GF, sgn)


def gf(ink, x, y, pose=None, s=1.0):
    """The girlfriend, standing (origin on the floor between her feet). pose["wL"/"wR"] wrists, "hL"/"hR" hands,
    "walk" (0..1 phase while she walks, 0 standing)."""
    pose = pose or {}
    c = ink.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    home = pose.get("top") == "home"                # Dec 19: indoors, a green cardigan and no scarf
    coat = "#4f7a63" if home else "#c39566"
    ink.fill(ellipse(0, 6, 140, 20), "#000000", a=0.2, blur=14)
    walk = pose.get("walk", 0.0)
    for sgn in (-1, 1):
        dx = 26 * math.sin(walk * 2 * math.pi) * sgn
        ink.part(smooth([(sgn * 8 + dx * 0.3, -470), (sgn * 90 + dx * 0.3, -470), (sgn * 82 + dx, -250),
                         (sgn * 66 + dx, -60), (sgn * 20 + dx, -60), (sgn * 18 + dx * 0.5, -250)]), "#2a3142",
                 shade=0.08, hi=0.03)                                               # jeans
        ink.part(smooth([(sgn * 16 + dx, -110), (sgn * 74 + dx, -110), (sgn * 92 + dx, -20), (sgn * 76 + dx, 6),
                         (sgn * 10 + dx, 6), (sgn * 12 + dx, -60)]), "#1e1c20", shade=0.12, hi=0.05)  # ankle boots
    sway = pose.get("lean", 0.0) * 12
    breathe = pose.get("breathe", 0.0) * 4
    bob = 8 * abs(math.sin(walk * 2 * math.pi))
    c.save()
    c.translate(sway, -breathe - bob)
    c.save()                                                                                    # long hair, behind
    c.translate(sway * 1.2 + pose.get("head_dx", 0), -978 + pose.get("head_dy", 0))
    c.rotate(pose.get("tilt", 0) * 0.5)
    ink.part(smooth([(-140, -60), (140, -60), (158, 80), (170, 230), (156, 300), (60, 290), (-60, 290), (-156, 300),
                     (-170, 230), (-158, 80)]), "#3b2620", shade=0.05)
    c.restore()
    ink.part(poly([(-46, -812), (46, -812), (40, -470), (-40, -470)]), "#8a2232", shade=0.05)     # red sweater
    for k in range(6):
        ink.line(poly([(-38 + k * 15, -790), (-34 + k * 14, -480)], closed=False), 0.25, "#6e1a27")
    for sgn in (-1, 1):                                                                         # open camel coat
        half = smooth([(sgn * 40, -818), (sgn * 140, -796), (sgn * 166, -700), (sgn * 158, -560), (sgn * 172, -330),
                       (sgn * 118, -316), (sgn * 30, -318), (sgn * 36, -600)], corners={0, 6, 7})
        ink.part(half, coat, shade=0.07, hi=0.03)
        ink.part(poly([(sgn * 40, -818), (sgn * 86, -808), (sgn * 54, -700), (sgn * 36, -700)]), shade_of(coat, 0.88),
                 k=0.6, shade=0.0)                                                              # lapel
        ink.part(ellipse(sgn * 70, -520, 7, 7), "#4a3524", k=0.4, shade=0.2)                    # button
    if home:
        ink.part(poly([(-34, -900), (34, -900), (40, -812), (-40, -812)]), SKIN_GF, k=0.0, shade=0.2, outline=False)
        ink.part(smooth([(-56, -836), (0, -812), (56, -836), (50, -806), (0, -784), (-50, -806)]), "#8a2232", k=0.6, shade=0.06)
    else:
        ink.part(rrect(-66, -870, 66, -800, 26), "#efe7d6", shade=0.1)                          # knit scarf
        ink.part(poly([(-30, -812), (8, -812), (2, -660), (-34, -664)]), "#efe7d6", k=0.8, shade=0.1)
    for k in range(-4, 5) if not home else ():
        ink.line(poly([(k * 13, -864), (k * 13, -806)], closed=False), 0.25, "#cfc4ad")
    for sgn, side in ((-1, "L"), (1, "R")):
        g = GEST_GF["rest"][side]
        gf_arm(ink, sgn, pose.get("w" + side, g[:2]), pose.get("h" + side, g[2]), coat)
    head(ink, sway * 1.2, -978, pose, gf_face)
    c.restore()
    c.restore()
