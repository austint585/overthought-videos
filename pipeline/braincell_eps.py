"""The pictures and the sound for each One Brain Cell episode (see braincell.py). ep1_3 is episode 1, line 3."""
import math
import numpy as np
import skia
import common
from braincell import *   # noqa: F401,F403
from braincell import P, glow, text, cell, pal, light_map, stage, cam, bubble, at, ease, back, ramp, spring, kick, lerp, clamp
from braincell import fonts, YOU, PAL, GLOW, TAU, SR, poly, smooth, rrect, ellipse, lin, radial

FLOOR = 1290
LX, RX = 312, 768                          # where the two of them stand
S = 1.12
DIM = (.30, .27, .46)


def hop(t, t0, a, b, d=.42, h=230):
    """The cell's flight from dome to dome. Returns (x, y, rotation, squash) or None when it isn't in the air."""
    u = (t - t0) / d
    if not 0 <= u <= 1: return None
    return lerp(a[0], b[0], u), lerp(a[1], b[1], u) - 4 * h * u * (1 - u), 360 * u, -.16 * math.sin(u * math.pi)

DOME = {"you": (LX, FLOOR - (60 + 250 + 148 + 70) * S), "pal": (RX, FLOOR - (60 + 205 + 148 + 70) * S)}


def duo(c, t, who, t_hop=None, to=None, y_kw=None, p_kw=None, ambient=DIM, bg=("#2b2257", "#4a3a86"), extra=(), z=(540, 900, 1.0), shake=0,
        behind=None, front=None, after=None, floor=FLOOR):
    """Both of them on the bare stage. who has the cell, and at t_hop it jumps to `to`."""
    c.save(); cam(c, *z, shake, t)
    stage(c, *bg, floor=floor)
    if behind: behind(c)
    y_kw, p_kw = dict(y_kw or {}), dict(p_kw or {})
    air = hop(t, t_hop, DOME[who], DOME[to]) if t_hop else None
    landed = t_hop is not None and t > t_hop + .42
    owner = None if air else (to if landed else who)
    spots = {}
    for w, x, kw in (("you", LX, y_kw), ("pal", RX, p_kw)):
        on = 1.0 if owner == w else 0.0
        if t_hop:
            if w == who: on = 1 - ramp(t, t_hop, .22)
            if w == to: on = back(ramp(t, t_hop + .42, .3))
        fl = max(0, 1 - abs(t - t_hop) / .3) if t_hop and w == who else max(0, 1 - abs(t - t_hop - .42) / .3) if t_hop and w == to else 0
        sq = .10 * kick(t, t_hop + .42) if t_hop and w == to else -.05 * kick(t, t_hop) if t_hop and w == who else 0
        d = dict(on=clamp(on, 0, 1.1), has=owner == w, flip_lid=fl, sq=sq, mouth="smile" if on > .5 else "slack")
        d.update({k: v for k, v in kw.items() if v is not None})
        spots[w] = pal(c, w, x, floor, S, t, **d)
    if front: front(c)
    m = c.getTotalMatrix()
    if air:
        q = m.mapPoints([skia.Point(air[0], air[1])])[0]; lamp = (q.x(), q.y())
    elif owner: lamp = spots[owner]
    else: lamp = None
    lamps = list(extra)
    if lamp: lamps += [(lamp[0], lamp[1], 760 * z[2], "#ffe2a0", .95), (lamp[0], lamp[1], 300 * z[2], "#fff3d0", .8)]
    light_map(c, ambient, lamps)
    if lamp: glow(c, *(m_inv(m, lamp)), 330, GLOW, .30)
    if air: cell(c, air[0], air[1], 1.05, t, mood="shock", rot=air[2], squash=air[3])
    if after: after(c)
    c.restore()

def m_inv(m, p):
    inv = skia.Matrix(); m.invert(inv); q = inv.mapPoints([skia.Point(*p)])[0]; return q.x(), q.y()


# ---------------------------------------------------------------- 1. You and your best friend share one brain cell.
def ep1_1(c, t, L, lines, end):
    one = at(L, "one")
    u = ramp(t, 0, one)
    duo(c, t, "you", z=(540, 895, lerp(1.0, 1.07, ease(u)) + .05 * back(ramp(t, one, .3))),
        y_kw=dict(look=(.55, -.5 if t < one else 0), aL=(-128, -92), aR=(120 + 14 * math.sin(t * 7), -250 - 12 * math.sin(t * 7)), mouth="grin",
                  cellkw=dict(mood="tired" if t < one else "shock", look=(math.sin(t * 2), .2))),
        p_kw=dict(aL=(-138, -80), aR=(138, -80), look=(math.sin(t * .8) * .5, 0)))

# ---------------------------------------------------------------- 2. Only one of you can use it at a time.
def ep1_2(c, t, L, lines, end):
    j = at(L, "use", -.05)
    duo(c, t, "you", j, "pal", z=(540, 895, 1.06),
        y_kw=dict(aL=(-128, -80), aR=(128, -80 - 90 * (1 - ramp(t, j, .25)))),
        p_kw=dict(aL=(-138, -80), aR=(150, -80 - 200 * back(ramp(t, j + .5, .3))), look=(0, -.6 if j + .4 < t else 0),
                  mouth="o" if j + .42 < t < j + .8 else None, cellkw=dict(mood="tired")))

# ---------------------------------------------------------------- 3. When it's your turn, you give incredible advice.
def ep1_3(c, t, L, lines, end):
    a, b, d = L["s0"] + .30, at(L, "give"), at(L, "incredible", .25)
    def after(c):
        bubble(c, "drink water", 640, 262, ramp(t, a, .22), 54); bubble(c, "go to bed", 700, 376, ramp(t, b, .22), 54)
        bubble(c, "you deserve better", 640, 492, ramp(t, d, .22), 60, fill=GLOW)
    talk = .5 + .5 * math.sin(t * 19) if t < L["w"][-1][2] else 0
    duo(c, t, "you", z=(540, 850, 1.0), after=after,
        y_kw=dict(look=(1, .05), talk=max(.05, talk), brow=.5, aL=(-120, -110), aR=(170 + 22 * math.sin(t * 9), -240 + 16 * math.sin(t * 6)), lean=.35,
                  cellkw=dict(mood="awake", wear=("tie",), look=(.6, 0))),
        p_kw=dict(look=(-1, 0), mouth="frown", aL=(-60, -150), aR=(60, -150), lid=.3, tilt=-4))

# ---------------------------------------------------------------- 4. Then it's their turn, and you text your ex.
def ep1_4(c, t, L, lines, end):
    j, tx, ex = L["s0"] + .12, at(L, "text"), at(L, "ex")
    if t < tx - .12:
        duo(c, t, "you", j, "pal", z=(540, 895, 1.06), y_kw=dict(aL=(-128, -80), aR=(128, -80)), p_kw=dict(aL=(-138, -80), aR=(138, -80)))
        return
    # close on you: nobody home, lit from below by the phone; the friend finally has the cell and sees it
    u = ramp(t, tx - .12, L["s1"] - tx)
    c.save(); cam(c, 445, lerp(800, 780, u), lerp(1.42, 1.52, ease(u)), 0, t)
    stage(c, "#141233", "#241d52", floor=FLOOR)
    ax = 950 - 25 * back(ramp(t, ex, .3))
    sp = pal(c, "pal", ax, FLOOR, S, t, on=1, has=True, look=(-1, .3), mouth="o" if t > ex else "flat", brow=1.0, lid=0, aL=(-190 if t > ex else -130, -210 if t > ex else -90), aR=(120, -90),
             cellkw=dict(mood="shock" if t > ex else "awake", look=(-1, .3)))
    def phone(c, x, y):
        c.drawPath(rrect(x - 44, y - 84, x + 44, y + 58, 14), P("#0e0b1c")); c.drawPath(rrect(x - 36, y - 74, x + 36, y + 48, 8), P("#cfe4ff"))
    pal(c, "you", 400, FLOOR, S, t, on=0, look=(.2, .8), lid=.34, aL=(-44, -205 + 4 * math.sin(t * 23)), aR=(52, -205), hold=(1, phone), mouth="smile" if t > ex else "slack")
    px, py = c.getTotalMatrix().mapPoints([skia.Point(440, 985)])[0]
    light_map(c, (.20, .19, .36), [(px, py, 640, "#9cc6ff", .95), (sp[0], sp[1], 640, "#ffe2a0", .9)])
    glow(c, 455, 985, 190, "#8fbcff", .35)
    c.restore()
    msg = "hey stranger"
    n = int(len(msg) * ramp(t, tx, max(.2, ex - tx - .02)))
    s = msg[:n] if t < ex else msg
    k = 1 + .14 * kick(t, ex)
    c.save(); c.translate(560, 420); c.scale(k, k)
    if n:
        w = fonts("Inter-700", 62).measureText(s)
        c.drawPath(rrect(300 - w - 60, -66, 300, 40, 50), P("#3478ff" if t >= ex else "#5b6a94")); text(c, s, 270, 8, 62, align="r", font="Inter-700")
        if t >= ex + .1: text(c, "Delivered 2:47 AM", 290, 90, 34, "#c6cdf0", align="r", font="Inter-700")
    c.restore()

# ---------------------------------------------------------------- 5. At restaurants, neither of you has it.
def ep1_5(c, t, L, lines, end):
    nb = at(L, "neither")
    c.save(); cam(c, 540, 830, lerp(1.0, 1.06, ramp(t, L["s0"], 2.4)), 0, t)
    stage(c, "#5a1f2e", "#7c2f35", floor=1500)
    for k in range(5):                                                        # framed pictures and a pendant lamp
        c.drawPath(rrect(20 + k * 225, 330, 160 + k * 225, 500, 8), P("#8d4a3c")); c.drawPath(rrect(36 + k * 225, 346, 144 + k * 225, 484, 4), P("#c98f62"))
    c.drawLine(540, -400, 540, 210, P("#2a1016", sw=8)); c.drawPath(poly([(430, 320), (650, 320), (590, 210), (490, 210)]), P("#ffb84d"))
    def menu(sgn, eat):
        def d(c, x, y):
            c.save(); c.translate(x - sgn * 58, y - 30); c.rotate(180 + sgn * 4)                  # upside down
            c.drawPath(rrect(-92, -112, 92, 112, 10), P("#f6ead2")); c.drawPath(rrect(-92, -112, 92, 112, 10), P("#8c5b33", sw=9))
            text(c, "MENU", 0, -62, 42, "#7a2a1a")
            for k in range(5): c.drawRect(skia.Rect(-62, -30 + k * 26, 62 - 26 * (k % 2), -22 + k * 26), P("#b08a63"))
            c.restore()
        return d
    chew = abs(math.sin(t * 9))
    pal(c, "you", 300, 1380, S, t, on=0, aL=(-120, -130), aR=(110, -150), hold=(1, menu(1, 0)), look=(.7, .5), legs=False, lid=.3)
    pal(c, "pal", 780, 1380, S, t, on=0, aL=(-110, -205 - 26 * chew), aR=(130, -130), hold=(-1, menu(-1, 1)), look=(-.5, .7), legs=False, lid=.3, mouth="o" if chew > .5 else "flat")
    c.drawPath(rrect(-60, 1290, 1140, 1360, 20), P("#e9dcc6")); c.drawRect(skia.Rect(-60, 1345, 1140, 2400), P("#c9b494"))
    c.drawPath(rrect(505, 1200, 575, 1296, 10), P("#fff7e8")); fl = 1 + .12 * math.sin(t * 17)
    c.drawPath(smooth([(540, 1200 - 74 * fl), (560, 1168), (540, 1196), (520, 1168)], corners={0}), P("#ffd45e"))
    for x in (250, 830): c.drawOval(skia.Rect(x - 90, 1292, x + 90, 1326), P("#ffffff"))
    light_map(c, (.42, .34, .44), [(540, 330, 900, "#ffd9a0", .75), (540, 1150, 620, "#ffc27a", .55 + .05 * math.sin(t * 13))])
    glow(c, 540, 1150, 200, "#ffb84d", .35); glow(c, 540, 320, 240, "#ffd27a", .3)
    c.restore()
    mins = int(lerp(4, 47, ease(ramp(t, L["s0"] + .2, nb + .5 - L["s0"]))))
    u = back(ramp(t, L["s0"] + .1, .25))
    c.save(); c.translate(540, 420); c.scale(u, u); c.drawPath(rrect(-265, -62, 265, 52, 57), P("#12101f", .92))
    text(c, f"still deciding: {mins} min", 0, 14, 48, GLOW if mins == 47 else "#ffffff"); c.restore()

# ---------------------------------------------------------------- 6. It's still in the car.
def ep1_6(c, t, L, lines, end):
    c.save(); u = ramp(t, L["s0"], L["s1"] - L["s0"]); cam(c, 540, 850, lerp(1.0, 1.13, ease(u)), 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1300, ["#0b1230", "#27376f"])))
    c.drawRect(skia.Rect(-600, 1240, 1700, 2600), P("#39456f"))
    for k in range(4): c.drawPath(poly([(-60 + k * 340, 1240), (-44 + k * 340, 1240), (-110 + k * 400, 1900), (-150 + k * 400, 1900)]), P("#8792bd"))
    c.drawLine(925, 1240, 925, 330, P("#1a2247", sw=16)); c.drawPath(rrect(800, 318, 950, 346, 10), P("#1a2247"))
    # a small hatchback, side on
    b = "#c33d5a"
    c.drawOval(skia.Rect(90, 1215, 1000, 1290), P("#000000", .35))
    c.drawPath(smooth([(110, 1200), (105, 1010), (250, 960), (365, 740), (690, 730), (850, 960), (985, 1010), (985, 1200)], corners={0, 7}, t=.32), P(b, shader=lin(0, 730, 0, 1200, ["#e8627b", b, "#8e2742"])))
    win = smooth([(320, 955), (410, 785), (650, 778), (768, 955)], corners={0, 1, 2, 3}, t=.2)
    c.drawPath(win, P("#ffffff", shader=lin(0, 780, 0, 955, ["#1d2a55", "#33457e"])))
    c.save(); c.clipPath(win, doAntiAlias=True)
    c.drawPath(rrect(455, 820, 640, 1100, 40), P("#5a4668"))                                      # the seat
    look = (math.sin(t * 1.6), -.1)
    cell(c, 545, 890 + 3 * math.sin(t * 2), 1.18, t, mood="done", look=look)
    c.drawLine(470, 800, 640, 965, P("#1a1428", sw=17))                                            # buckled in
    c.restore()
    c.drawPath(win, P("#51142a", sw=12)); c.drawLine(395, 955, 395, 806, P("#51142a", sw=12))
    c.drawLine(545, 965, 545, 1190, P("#8e2742", sw=5)); c.drawPath(rrect(580, 1005, 640, 1022, 8), P("#f7c3ce"))
    for x in (270, 820):
        c.drawCircle(x, 1210, 82, P("#14121f")); c.drawCircle(x, 1210, 40, P("#b9c1dc"))
    lampx = 875
    light_map(c, (.34, .36, .58), [(545, 890, 560, "#ffe2a0", 1.0), (545, 890, 230, "#fff3d0", .8), (lampx, 420, 760, "#ffe8c0", .55)])
    glow(c, 545, 890, 260, GLOW, .42); glow(c, lampx, 352, 240, "#ffe2a0", .5)
    rng = np.random.default_rng(4)
    for k in range(70):
        x, y0, v, r = rng.uniform(-80, 1160), rng.uniform(0, 1500), rng.uniform(70, 150), rng.uniform(2.5, 6)
        c.drawCircle(x + 18 * math.sin(t + k), (y0 + v * t) % 1500, r, P("#ffffff", .8))
    c.restore()

# ---------------------------------------------------------------- 7. Once, by accident, you each got one.
def ep1_7(c, t, L, lines, end):
    e = at(L, "each", -.05)
    c.save(); cam(c, 540, 880, lerp(1.0, 1.08, ramp(t, L["s0"], e - L["s0"])) + .08 * back(ramp(t, e, .3)), 1.6 * max(0, 1 - abs(t - e - .1) / .35), t)
    stage(c, "#2b2257", "#4a3a86", floor=FLOOR)
    if t > e:                                                                  # rays behind them
        for k in range(18):
            a = k / 18 * TAU + t * .25
            c.drawPath(poly([(540, 760), (540 + 1500 * math.cos(a), 760 + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + .17), 760 + 1500 * math.sin(a + .17))]), P("#ffd45e", .20 * ramp(t, e, .2)))
    sp = []
    for w, x in (("you", LX), ("pal", RX)):
        has = w == "you" or t > e
        on = 1.0 if w == "you" else back(ramp(t, e, .25))
        sg = 1 if w == "you" else -1
        hit = t > e + .1
        sp.append((*pal(c, w, x, FLOOR, S, t, on=clamp(on, 0, 1.1), has=has, look=(sg if hit else 0, -.2 if hit else -.6), mouth="o" if hit else ("smile" if w == "you" else "slack"), brow=1.0 if hit else 0, lid=0 if hit else None,
                  aL=(-150, -90 - 190 * back(ramp(t, e + .1, .3))), aR=(150, -90 - 190 * back(ramp(t, e + .1, .3))), sq=.09 * kick(t, e), flip_lid=max(0, 1 - abs(t - e) / .3) if w == "pal" else 0,
                  cellkw=dict(mood="shock" if hit else "tired", look=(sg, 0) if hit else (0, 0))), has))
    light_map(c, lerp3(DIM, (.72, .66, .74), ramp(t, e, .2)), [(x, y, 760, "#ffe2a0", .9) for x, y, h in sp if h])
    for x, y, h in sp:
        if h: glow(c, *m_inv(c.getTotalMatrix(), (x, y)), 330, GLOW, .32)
    c.restore()

def lerp3(a, b, u): return tuple(lerp(a[k], b[k], u) for k in range(3))

# ---------------------------------------------------------------- 8. You started a podcast.
def ep1_8(c, t, L, lines, end):
    c.save(); cam(c, 540, 860, 1.02 + .04 * ramp(t, L["s0"], 2), 0, t)
    stage(c, "#1c2340", "#2a3560", floor=1500)
    for j in range(5):                                                         # foam wall
        for k in range(8): c.drawPath(poly([(-60 + k * 160, 230 + j * 160), (90 + k * 160, 230 + j * 160), (15 + k * 160, 370 + j * 160)]), P("#33406f" if (j + k) % 2 else "#263159"))
    k_ = 1 + .05 * math.sin(t * 8)
    c.drawPath(rrect(390, 290, 690, 386, 20), P("#2a0d14")); c.drawPath(rrect(390, 290, 690, 386, 20), P("#ff4b4b", sw=9)); text(c, "ON AIR", 540, 360, 62, "#ff6b6b")
    sp = []
    turn = int(t * 2.6) % 2
    for w, x, i in (("you", 285, 0), ("pal", 795, 1)):
        sg = 1 if i == 0 else -1
        nod = math.sin(t * 7 + i)
        sp.append(pal(c, w, x, 1390, S, t, on=1, has=True, legs=False, wear=("phones",), look=(sg, .1), brow=.6, talk=(.35 + .65 * abs(math.sin(t * 17))) if turn == i else 0, mouth="smile", tilt=3 * nod,
                      aL=(-130, -150 - (46 * abs(math.sin(t * 5)) if i == 0 else 0)), aR=(130, -150 - (46 * abs(math.sin(t * 5 + 1)) if i else 0)), cellkw=dict(mood="happy", look=(sg, 0))))
    c.drawPath(rrect(-60, 1300, 1140, 1360, 16), P("#8a5a3a")); c.drawRect(skia.Rect(-60, 1345, 1140, 2400), P("#6b432b"))
    for x, sg in ((452, -1), (628, 1)):
        c.drawLine(x + sg * -30, 1300, x + sg * 10, 1110, P("#10101c", sw=13)); c.drawPath(rrect(x + sg * 10 - 31, 1010, x + sg * 10 + 31, 1120, 31), P("#454c66")); c.drawRect(skia.Rect(x + sg * 10 - 31, 1066, x + sg * 10 + 31, 1076), P("#ff4b4b"))
    light_map(c, (.50, .48, .66), [(x, y, 700, "#ffe2a0", .8) for x, y in sp] + [(540, 350, 520, "#ff7a7a", .6)])
    for x, y in sp: glow(c, *m_inv(c.getTotalMatrix(), (x, y)), 290, GLOW, .26)
    glow(c, 540, 350, 330, "#ff3b3b", .34 * k_)
    c.restore()
    p = at(L, "podcast")
    u = back(ramp(t, p, .25))
    if u > 0:
        c.save(); c.translate(540, 478); c.scale(u, u); c.drawPath(rrect(-330, -56, 330, 52, 26), P("#12101f", .94))
        text(c, "214 episodes. 3 listeners.", 0, 16, 47, "#ffffff"); c.restore()

# ---------------------------------------------------------------- 9. On New Year's Eve, it goes home at eleven.
def party(c, t, clock, year="2027", fx=0.0):
    stage(c, "#2a1452", "#57267d", floor=FLOOR)
    for k in range(9):                                                         # string lights
        x = -20 + k * 135; y = 330 + 46 * math.sin(k / 8 * math.pi); on = (int(t * 3) + k) % 3 != 0
        c.drawCircle(x, y, 15, P(["#ff5d8f", "#ffd45e", "#5ce1e6"][k % 3], 1 if on else .4))
    q = skia.Path(); q.moveTo(-60, 318); q.quadTo(520, 400, 1140, 318); c.drawPath(q, P("#120a28", sw=5))
    c.drawCircle(540, 560, 104, P("#fff7ea")); c.drawCircle(540, 560, 104, P("#c9a24a", sw=15))
    for k in range(12): a = k / 12 * TAU; c.drawCircle(540 + 82 * math.sin(a), 560 - 82 * math.cos(a), 5.5, P("#3a2a55"))
    h, m = clock; a = (h + m / 60) / 12 * TAU; c.drawLine(540, 560, 540 + 47 * math.sin(a), 560 - 47 * math.cos(a), P("#241a3d", sw=13))
    a = m / 60 * TAU; c.drawLine(540, 560, 540 + 72 * math.sin(a), 560 - 72 * math.cos(a), P("#241a3d", sw=8))

def confetti(c, t, n=80, seed=3):
    rng = np.random.default_rng(seed)
    for k in range(n):
        x, y0, v, ph = rng.uniform(0, 1080), rng.uniform(0, 1500), rng.uniform(130, 300), rng.uniform(0, 6)
        y = (y0 + v * t) % 1500 - 50; w = 13 * abs(math.cos(t * 5 + ph)) + 2
        c.drawRect(skia.Rect(x - w, y - 8, x + w, y + 8), P(["#ff5d8f", "#ffd45e", "#5ce1e6", "#9d7bff"][k % 4], .95))

def ep1_9(c, t, L, lines, end):
    g = at(L, "goes", -.15)
    mn = lerp(38, 60, ease(ramp(t, L["s0"], g - L["s0"])))
    u = ramp(t, g + .35, L["s1"] - g - .35)
    c.save(); cam(c, 540, 895, 1.0, 0, t)
    party(c, t, (10, mn))
    out = t > g
    dance = math.sin(t * 9)
    fl = max(0, 1 - abs(t - g) / .3)
    sp = pal(c, "you", LX, FLOOR, S, t, on=1 - ramp(t, g, .25), has=not out, wear=("party",), flip_lid=fl, mouth="grin", aL=(-160, -240 + 40 * dance), aR=(150, -240 - 40 * dance), tilt=4 * dance, look=(0, -.3), cellkw=dict(mood="done", wear=("hat", "scarf")))
    pal(c, "pal", RX, FLOOR, S, t, on=0, wear=("party",), mouth="grin", aL=(-165, -240 - 40 * dance), aR=(165, -240 + 40 * dance), tilt=-4 * dance)
    if out:                                                                    # down the arc to the floor, then walks off with its case
        v = ramp(t, g, .42)
        if v < 1: cx, cy, rot = lerp(DOME["you"][0], 520, v), lerp(DOME["you"][1], FLOOR - 30, v) - 4 * 130 * v * (1 - v), 0
        else: cx, cy, rot = lerp(520, 1190, u), FLOOR - 30 - 30 * abs(math.sin(t * 11)), 9 * math.sin(t * 11)
        lamp = c.getTotalMatrix().mapPoints([skia.Point(cx, cy)])[0]; lamp = (lamp.x(), lamp.y())
    else: lamp = sp
    light_map(c, (.46, .38, .66), [(*lamp, 640, "#ffe2a0", .95), (540, 420, 700, "#ff9ad0", .35)])
    glow(c, *m_inv(c.getTotalMatrix(), lamp), 280, GLOW, .34)
    if out: cell(c, cx, cy, 1.35, t, mood="done", look=(1, 0), wear=("hat", "scarf", "case"), rot=rot)
    confetti(c, t, 46)
    c.restore()

# ---------------------------------------------------------------- 10. After that, you're on your own.
def ep1_10(c, t, L, lines, end):
    c.save(); cam(c, 540, 880, 1.03, .5, t)
    party(c, t, (12, 0))
    c.drawPath(rrect(130, 196, 950, 298, 12), P("#ffd45e")); text(c, "HAPPY 2025", 540, 274, 84, "#7a1f4d", font="Bricolage-800")
    bounce = abs(math.sin(t * 8))
    def horn(sgn):
        def d(c, x, y): c.drawPath(poly([(x - 8, y), (x + 8, y), (x + 30, y - 100), (x - 30, y - 100)]), P("#5ce1e6"))
        return d
    pal(c, "you", LX, FLOOR - 60 * bounce, S, t, on=0, wear=("party",), mouth="grin", look=(0, -.8), lid=.1, aL=(-150, -330), aR=(150, -330), tilt=7 * math.sin(t * 8), hold=(-1, horn(1)))
    pal(c, "pal", RX, FLOOR - 60 * abs(math.cos(t * 8)), S, t + 3, on=0, wear=("party",), mouth="grin", look=(0, -.8), lid=.1, aL=(-160, -330), aR=(160, -330), tilt=-7 * math.sin(t * 8), hold=(1, horn(1)))
    fl = .5 + .5 * math.sin(t * 13)
    light_map(c, (.50, .42, .70), [(200, 380, 800, "#ff8ac0", .5 * fl), (880, 380, 800, "#7ad8ff", .5 * (1 - fl)), (540, 1000, 700, "#ffd9a0", .35)])
    confetti(c, t * 1.3, 120, 8)
    c.restore()

# ---------------------------------------------------------------- 11. Right now, one of you has it.
def ep1_11(c, t, L, lines, end):
    # back on the stage in the dark; the glow jumps from head to head, faster and faster
    u = ramp(t, L["s0"], L["s1"] - L["s0"])
    who = int(1.5 + 9 * u ** 1.6) % 2
    c.save(); cam(c, 540, lerp(880, 840, u), lerp(1.0, 1.12, ease(u)), 0, t)
    stage(c, "#151030", "#241b4d", floor=FLOOR)
    sp = []
    for i, (w, x) in enumerate((("you", LX), ("pal", RX))):
        sp.append(pal(c, w, x, FLOOR, S, t, on=1.0 if who == i else 0.0, has=who == i, look=((1 if i == 0 else -1), 0), mouth="flat", lid=.1, bug=False, aL=(-125, -85), aR=(125, -85), cellkw=dict(mood="shock")))
    light_map(c, (.13, .12, .24), [(*sp[who], 620, "#ffe2a0", 1.0)])
    glow(c, *m_inv(c.getTotalMatrix(), sp[who]), 330, GLOW, .36)
    c.restore()

# ---------------------------------------------------------------- 12. It's whoever sends this first.
def ep1_12(c, t, L, lines, end):
    # the cell, face to face with you, holding a paper plane; then it drops back into your head: frame one again
    snd = at(L, "sends"); back_t = end - .62
    if t > back_t:
        duo(c, t, "you", z=(540, 895, 1.0 + .5 * (1 - ease(ramp(t, back_t, .5)))),
            y_kw=dict(look=(.55, -.5), aL=(-128, -92), aR=(120 + 14 * math.sin((t - end) * 7), -250), mouth="grin", sq=.08 * kick(t, back_t), cellkw=dict(mood="tired")),
            p_kw=dict(aL=(-138, -80), aR=(138, -80)))
        return
    c.save(); cam(c, 540, 880, 1.0, 0, t)
    c.drawRect(skia.Rect(-100, -100, 1200, 2100), P("#ffffff", shader=radial(540, 840, 1000, [("#4b3a92", 1), ("#241b52", 1), ("#120d2c", 1)], [0, .55, 1])))
    glow(c, 540, 840, 760, GLOW, .42)
    k = back(ramp(t, L["s0"], .35))
    cell(c, 540, 860 + 10 * math.sin(t * 3), 5.0 * max(.05, k), t, mood="awake" if t < snd else "happy", look=(0, 0), squash=.05 * kick(t, snd))
    if t > snd - .1:                                                           # off goes the plane
        u = ramp(t, snd - .1, .9)
        x, y = lerp(700, 1220, u ** 1.4), lerp(1020, 330, u) - 90 * math.sin(u * math.pi)
        c.save(); c.translate(x, y); c.rotate(-38); s = 1.7
        c.drawPath(poly([(-70 * s, -10 * s), (80 * s, -46 * s), (4 * s, 44 * s), (-14 * s, 8 * s)]), P("#ffffff")); c.drawPath(poly([(-14 * s, 8 * s), (80 * s, -46 * s), (4 * s, 44 * s)]), P("#c4d2ff")); c.restore()
    c.restore()


# ---------------------------------------------------------------- titles and captions
def over(ep, c, t, i, L, lines, end):
    from braincell import caption
    from braincell_scripts import EPISODES
    E = EPISODES[ep]
    loop = t > end - .62
    if t < 3.0 or loop:
        a = 1.0 if loop else min(1, (3.0 - t) / .2)
        text(c, "you and your best friend", 540, 318, 70, "#ffffff", a)
        text(c, "ONE BRAIN CELL", 540, 428, 116, GLOW, a)
    if i == 0 and t < lines[0]["s1"]:
        a = min(1, (lines[0]["s1"] - t) / .15)
    if not loop: caption(c, L, t, set(E["keys"]))


# ---------------------------------------------------------------- sound
POPS = "Cinematic Sound Design - Cartoon Impacts/Cartoon Pops Random Sequence Reverb.wav"
POP1 = "Cinematic Sound Design - Interface & Infographics/Interface Pop High Short.wav"
SWSH = "Cinematic Sound Design - Ultra Transitions & Impacts/Woosh Sweep Slide Infographics Basic.wav"
CARD = "SoundBits - Cars - Mad Mustang Mercury/VEHDoor_Car Foley Car Door Open and Close Exterior 04 Perspective A_SNDBTS_CRS-MMM.wav"
WALLA = "Sonik Sound Library - Spanish Wallas/CRWDWalla_Dinner Party Crowd in Terrace, Walla, Toast with Pomada, Mixed Group of Adults, Men and Women, Spanish, Catalan Language, Menorcan Language-Atmos_KSL_KS014.wav"

def pluck(f, d=.5, a=.5):
    """A soft pizzicato: a decaying string with a little body. Our own bed, so nobody else's audio is in the reel."""
    n = int(SR * d); t = np.arange(n) / SR
    x = sum(np.sin(TAU * f * k * t) * np.exp(-t * (7 + 5 * k)) / k ** 1.4 for k in range(1, 6))
    return a * x * np.minimum(1, t / .003)

def bed(end, stops=(), bpm=112):
    """Sneaky pizzicato bass and off-beat chords in D minor; drops out where a line needs the room."""
    tr = common.new_track(end + 1); b = 60 / bpm
    bass = [38, 38, 45, 41, 36, 36, 43, 40]; ch = [(62, 65, 69), (62, 65, 69), (60, 64, 67), (60, 64, 67)]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    k = 0; t = .1
    while t < end:
        if not any(a <= t < z for a, z in stops):
            common.add(tr, t, pluck(hz(bass[k % 8]), .55, .50))
            for m in ch[(k // 2) % 4]: common.add(tr, t + b / 2, pluck(hz(m), .28, .13))
            if k % 4 == 3: common.add(tr, t + b * .75, pluck(hz(bass[k % 8] + 7), .3, .26))
        t += b; k += 1
    return tr[:int(end * SR)]

def sound(ep, E, lines, v, end):
    import sfx
    from scipy import signal
    v = signal.sosfilt(signal.butter(2, 75, "highpass", fs=SR, output="sos"), v); v = v / np.abs(v).max() * .5
    L = lines
    j2, j4, e7, g9 = at(L[1], "use", -.05), L[3]["s0"] + .12, at(L[6], "each", -.05), at(L[8], "goes", -.15)
    m = bed(end, stops=[(at(L[3], "ex"), L[4]["s0"] + .1), (L[5]["s0"], L[6]["s0"]), (L[10]["s0"], end - .7)])
    # duck the bed under the voice
    env = signal.sosfiltfilt(signal.butter(1, 5, fs=SR, output="sos"), np.abs(v)); env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
    n = min(len(m), len(v)); mix_ = v.copy(); mix_[:n] += .16 * m[:n] * (1 - .5 * env[:n])
    tr = common.new_track(end + 1); tr[:len(mix_)] += mix_
    def fx(rel, t, g, a=0.0, d=None, **k): common.add(tr, max(0, t), sfx.clip(rel, start=a, dur=d, gain=g, **k), 1.0)
    for j in (j2, j4): fx(SWSH, j - .05, .10, 0, .5); fx(POP1, j + .40, .16, 0, .3)
    for t_ in (L[2]["s0"] + .30, at(L[2], "give"), at(L[2], "incredible", .25)): fx(POP1, t_, .11, 0, .3, rate=1.15)
    fx(SWSH, at(L[3], "ex"), .16, 0, .5, rate=1.5)
    fx(WALLA, L[4]["s0"], .055, 20, L[4]["s1"] - L[4]["s0"], fade=.12)
    fx(CARD, L[5]["s0"] - .02, .15, 0, .9)
    fx(POP1, e7, .22, 0, .3); fx(SWSH, e7 - .1, .13, 0, .5)
    fx(POP1, at(L[7], "podcast"), .12, 0, .3)
    fx(WALLA, L[8]["s0"], .06, 60, L[9]["s1"] - L[8]["s0"], fade=.12); fx(POP1, g9, .16, 0, .3)
    fx(SWSH, at(L[11], "sends") - .1, .20, 0, .8); fx(POP1, end - .62, .20, 0, .3)
    return tr[:int(end * SR)]
