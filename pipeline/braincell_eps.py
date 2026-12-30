"""The pictures and the sound for each One Brain Cell episode (see braincell.py). ep1_3 is episode 1, line 3."""
import math
import numpy as np
import skia
import common
from braincell import *   # noqa: F401,F403
from braincell import P, glow, text, cell, pal, light_map, stage, cam, bubble, at, ease, back, ramp, spring, kick, lerp, clamp
from braincell import mix, fonts, YOU, PAL, GLOW, TAU, SR, poly, smooth, rrect, ellipse, lin, radial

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
    off = min(3.0, lines[0]["s1"])
    if t < off or loop:
        a = 1.0 if loop else min(1, (off - t) / .2)
        text(c, E["title"][0], 540, 318, 70, "#ffffff", a)
        text(c, E["title"][1], 540, 428, min(116, 116 * 930 / fonts("Bricolage-800", 116).measureText(E["title"][1])), GLOW, a)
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
    if ep != 'ep1': return sound2(ep, E, lines, v, end)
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


# ================================================================ episode 2: the investigation
A2, B2 = "#9a6bff", "#ffc12e"                # the other pair, across town

def phone_msg(c, s, x, y, u=1.0, mine=False, size=96, sub=None):
    """One chat bubble, theirs grey on the left, mine blue on the right. x, y is its middle."""
    if u <= 0: return
    f = fonts("Inter-700", size); w = f.measureText(s); k = back(u)
    c.save(); c.translate(x, y); c.scale(k, k)
    c.drawPath(rrect(-w / 2 - 50, -size * .92, w / 2 + 50, size * .56, size * .62), P("#3478ff" if mine else "#e6e7ef"))
    sg = 1 if mine else -1
    c.drawPath(smooth([(sg * (w / 2 + 14), size * .5), (sg * (w / 2 + 46), size * .1), (sg * (w / 2 + 66), size * .74)], corners={0, 1, 2}), P("#3478ff" if mine else "#e6e7ef"))
    text(c, s, 0, size * .22, size, "#ffffff" if mine else "#17131f", font="Inter-700")
    if sub: text(c, sub, 0, size * 1.12, 36, "#cdd3f2", font="Inter-700")
    c.restore()

def a_phone(tint="#dfeaff"):
    def d(c, x, y):
        y -= 46
        c.drawPath(rrect(x - 40, y - 78, x + 40, y + 54, 13), P("#0e0b1c")); c.drawPath(rrect(x - 33, y - 69, x + 33, y + 45, 7), P(tint))
        c.drawPath(rrect(x - 26, y - 40, x + 16, y - 18, 11), P("#9aa3bd"))
    return d

def crush(c, t, L, u, colors=(None, None), bg=("#2b2257", "#4a3a86"), z=1.05):
    """Frame one: both of them staring at one phone that says haha."""
    c.save(); cam(c, 540, 880, z, 0, t); stage(c, *bg, floor=FLOOR)
    sp = pal(c, "you", 330, FLOOR, S, t, on=1, has=True, look=(.7, .7), mouth="o", brow=1, lid=0, base=colors[0], aL=(-128, -90), aR=(128, -170 + 5 * math.sin(t * 21)), hold=(1, a_phone()),
             cellkw=dict(mood="shock", look=(.6, .8)))
    pal(c, "pal", 760, FLOOR, S, t, on=0, look=(-.9, .4), mouth="o", lid=.12, base=colors[1], lean=-.5, tilt=4, aL=(-150, -190), aR=(130, -90), bug=True)
    light_map(c, DIM, [(*sp, 780, "#ffe2a0", .95), (480, 1120, 460, "#b9d4ff", .75)])
    glow(c, *m_inv(c.getTotalMatrix(), sp), 330, GLOW, .3); glow(c, 484, 1075, 170, "#a8c8ff", .4)
    c.restore()
    phone_msg(c, "haha", 540, 610, u, size=110)

def ep2_1(c, t, L, lines, end):
    h = at(L, "haha")
    crush(c, t, L, 1.0, z=1.03 + .03 * ramp(t, 0, h) + .06 * back(ramp(t, h, .3)))

def office(c, t):
    """The evidence wall: cork, photos, red string, one swinging lamp."""
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1500, ["#1c2230", "#2f3a4c"])))
    c.drawPath(rrect(40, 250, 1040, 900, 12), P("#7a5230")); c.drawPath(rrect(64, 274, 1016, 876, 6), P("#c4935d"))
    rng = np.random.default_rng(6)
    for k in range(160): c.drawCircle(rng.uniform(70, 1010), rng.uniform(280, 870), rng.uniform(1.5, 4), P("#9d7040", .7))

def card(c, x, y, w, h, rot, draw, fill="#fffdf6"):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawPath(rrect(-w / 2 + 8, -h / 2 + 10, w / 2 + 8, h / 2 + 10, 6), P("#000000", .3)); c.drawPath(rrect(-w / 2, -h / 2, w / 2, h / 2, 6), P(fill)); draw(c)
    c.drawCircle(0, -h / 2 + 14, 13, P("#e5383b")); c.drawCircle(-4, -h / 2 + 10, 4, P("#ffffff", .8)); c.restore()

def string(c, *pts):
    for a, b in zip(pts, pts[1:]): c.drawLine(a[0], a[1], b[0], b[1], P("#e5383b", sw=7))

def dog(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sg in (-1, 1): c.drawPath(smooth([(sg * 38, -52), (sg * 78, -44), (sg * 84, 22), (sg * 54, 32)]), P("#8a5a34"))
    c.drawOval(skia.Rect(-58, -62, 58, 54), P("#d99a5b")); c.drawOval(skia.Rect(-30, -2, 30, 48), P("#fff1dc"))
    for sg in (-1, 1): c.drawCircle(sg * 24, -14, 8, P("#1b1424"))
    c.drawOval(skia.Rect(-13, 2, 13, 18), P("#1b1424")); c.drawPath(smooth([(-9, 28), (9, 28), (7, 50), (-7, 50)]), P("#ff7d92")); c.restore()

def ep2_2(c, t, L, lines, end):
    o = at(L, "opened")
    c.save(); cam(c, 540, 860, lerp(1.0, 1.05, ramp(t, L["s0"], 3)) + .05 * back(ramp(t, o, .25)), 0, t); office(c, t)
    string(c, (230, 420), (540, 400), (850, 440), (540, 640), (230, 420))
    card(c, 230, 430, 230, 190, -5, lambda c: text(c, "haha", 0, 26, 74, "#17131f", font="Inter-700"))
    card(c, 540, 400, 210, 190, 3, lambda c: text(c, "?", 0, 52, 150, "#e5383b"))
    card(c, 850, 440, 220, 220, 5, lambda c: dog(c, 0, 14, 1.0))
    card(c, 540, 640, 300, 120, -2, lambda c: text(c, "9:41 PM", 0, 24, 60, "#17131f", font="Inter-700"))
    hat = ("sleuth",) if t > o - .1 else ()
    sp = pal(c, "you", 310, 1400, S, t, on=1, has=True, wear=hat, look=(.3, -.7), brow=-.7, mouth="flat", aL=(-120, -120), aR=(140, -150), sq=.09 * kick(t, o), cellkw=dict(mood="awake"))
    pal(c, "pal", 770, 1400, S, t, on=0, wear=hat, look=(-.4, -.6), mouth="slack", aL=(-140, -110), aR=(150, -300 + 10 * math.sin(t * 5)), sq=.09 * kick(t, o))
    sw = 540 + 150 * math.sin(t * 1.9)
    light_map(c, (.30, .31, .44), [(*sp, 640, "#ffe2a0", .85), (sw, 480, 760, "#ffe6b8", .85)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 300, GLOW, .28); c.restore()

def ep2_3(c, t, L, lines, end):
    n = at(L, "up"); u = ramp(t, L["s0"], L["s1"] - L["s0"])
    c.save(); cam(c, 540, 860, lerp(1.0, 1.1, ease(u)), 0, t)
    c.drawRect(skia.Rect(-100, -100, 1200, 2100), P("#ffffff", shader=radial(540, 800, 1000, [("#4a4570", 1), ("#231f42", 1), ("#0f0c20", 1)], [0, .55, 1])))
    glow(c, 540, 830, 640, GLOW, .34)
    c.drawPath(rrect(-100, 1230, 1200, 1300, 10), P("#6d4a30")); c.drawRect(skia.Rect(-100, 1290, 1200, 2200), P("#4e3421"))
    for k in range(6 if t > n - .2 else 3):                                    # the coffees stack up
        x, y = (170, 850)[k % 2] + 14 * math.sin(k * 3), 1232 - 96 * (k // 2)
        c.drawPath(rrect(x - 50, y - 92, x + 50, y, 12), P("#f3efe6")); q = skia.Path(); q.addArc(skia.Rect(x + 32, y - 74, x + 78, y - 22), -90, 180); c.drawPath(q, P("#f3efe6", sw=12)); c.drawOval(skia.Rect(x - 42, y - 95, x + 42, y - 80), P("#5a3420"))
    j = 6 * math.sin(t * 43)                                                    # too much coffee
    cell(c, 540 + j, 960 + 8 * math.sin(t * 3), 4.4, t * 1.6, mood="done" if t > n - .2 else "tired", look=(.4 * math.sin(t * 5), .2))
    c.restore()
    hr = lerp(22, 28.2, ease(ramp(t, L["s0"] + .3, n + .3 - L["s0"]))); h = int(hr) % 24; m = int((hr % 1) * 60)
    u = back(ramp(t, L["s0"], .25)); c.save(); c.translate(540, 400); c.scale(u, u); c.drawPath(rrect(-330, -92, 330, 62, 24), P("#0c0a16"))
    text(c, f"{(h - 1) % 12 + 1}:{m:02d} {'PM' if h >= 12 else 'AM'}", 0, 30, 116, "#ff5a5a", font="JetBrainsMono-800"); c.restore()

def exhibit(c, t, L, letter, draw, big=1.0):
    u = back(ramp(t, L["s0"], .3)); v = ramp(t, L["s0"], L["s1"] - L["s0"])
    c.save(); cam(c, 540, lerp(840, 820, v), lerp(1.02, 1.12, ease(v)), 0, t); office(c, t)
    c.save(); c.translate(540, 610); c.rotate(lerp(-10, -2, u)); c.scale(lerp(1.5, 1, u), lerp(1.5, 1, u))
    card(c, 0, 0, 800, 560, 0, draw); c.restore()
    sp = pal(c, "you", 270, 1690, S, t, on=1, has=True, wear=("sleuth",), look=(.5, -.9), brow=-.6, mouth="flat", aL=(-120, -120), aR=(170, -330), cellkw=dict(mood="awake", look=(.3, -.8)))
    pal(c, "pal", 820, 1690, S, t, on=0, wear=("sleuth",), look=(-.4, -.9), mouth="o" if letter == "C" else "slack", aL=(-150, -200), aR=(130, -110))
    light_map(c, (.42, .41, .54), [(*sp, 560, "#ffe2a0", .7), (540, 600, 1000, "#ffeccb", .50)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 260, GLOW, .26); c.restore()
    c.save(); c.translate(540, 262); c.rotate(-3); k = back(ramp(t, L["s0"] + .05, .25)); c.scale(k, k)
    c.drawPath(rrect(-235, -64, 235, 46, 10), P("#e5383b")); text(c, f"EXHIBIT {letter}", 0, 22, 82); c.restore()

def ep2_4(c, t, L, lines, end):
    a, b, m = at(L, "one"), at(L, "two"), at(L, "marriage")
    def d(c):
        def row(y, s, lab, u, col_):
            if u <= 0: return
            c.save(); c.translate(0, y); c.scale(back(u), back(u)); text(c, s, -345, 30, 100, "#17131f", font="Inter-700", align="l"); text(c, lab, 345, 26, 78, col_, align="r"); c.restore()
        row(-110, "ha", "polite", ramp(t, a, .2), "#7b7f92"); row(110, "haha", "", ramp(t, b, .2), "#e5383b")
        if t > m - .1:
            k = back(ramp(t, m - .1, .25)); c.save(); c.translate(225, 110); c.scale(k, k)
            for sg in (-1, 1): c.drawCircle(sg * 40, 0, 56, P("#e0a92e", sw=17))
            c.drawPath(poly([(40 - 22, -72), (40 + 22, -72), (40 + 30, -94), (40, -116), (40 - 30, -94)]), P("#7fdcff")); c.restore()
    exhibit(c, t, L, "A", d)

def ep2_5(c, t, L, lines, end):
    p, n = at(L, "period"), at(L, "nervous")
    def d(c):
        text(c, "haha", -60, 60, 210, "#17131f", font="Inter-700")
        u = back(ramp(t, p - .15, .3))
        if u > 0:
            x, y = 218, 32; c.save(); c.translate(x, y); c.scale(u, u); c.drawCircle(0, 0, 78, P("#cfe9ff", .5)); c.drawCircle(0, 0, 78, P("#3a3550", sw=18)); c.drawLine(56, 56, 128, 128, P("#3a3550", sw=30))
            text(c, "?", 0, 28, 80, "#e5383b"); c.restore()
        if t > n - .1: c.save(); c.translate(0, 200); c.rotate(-3); text(c, "NERVOUS", 0, 24, 96, "#e5383b"); c.restore()
        if t > n - .1: c.drawLine(-230, 246, 230, 226, P("#e5383b", sw=11))
    exhibit(c, t, L, "B", d)

def ep2_6(c, t, L, lines, end):
    k_ = at(L, "liked"); y_ = at(L, "also")
    def d(c):
        c.drawPath(rrect(-350, -190, 0, 200, 10), P("#9fd8ff")); c.drawRect(skia.Rect(-350, 90, 0, 200), P("#8fd28a")); dog(c, -175, 60, 2.1)
        u = back(ramp(t, k_, .25)); c.save(); c.translate(-40, 190); c.scale(u * .9, u * .9)
        c.drawPath(smooth([(0, 58), (-66, -6), (-42, -58), (0, -28), (42, -58), (66, -6)], corners={0, 3}), P("#ff3b5c")); c.restore()
        if t > y_ - .1:
            q = back(ramp(t, y_ - .1, .25)); c.save(); c.translate(190, 0); c.scale(q, q)
            text(c, "you", 0, -90, 72, "#17131f"); text(c, "also", 0, -14, 72, "#17131f"); text(c, "like dogs", 0, 62, 62, "#17131f"); text(c, "100% match", 12, 158, 46, "#1a9d5a"); c.restore()
    exhibit(c, t, L, "C", d)

def ep2_7(c, t, L, lines, end):
    n, r = at(L, "nine"), at(L, "ready"); u = ramp(t, L["s0"], L["s1"] - L["s0"])
    c.save(); cam(c, 540, 880, lerp(1.0, 1.08, ease(u)), 0, t); stage(c, "#1d2036", "#343a5e", floor=FLOOR)
    rng = np.random.default_rng(9)
    for k in range(int(34 * ramp(t, L["s0"], r - L["s0"])) + 4):                # a snowdrift of drafts
        x, y, q = rng.uniform(20, 1060), FLOOR + rng.uniform(-10, 150), rng.uniform(34, 58)
        c.drawPath(smooth([(x + q * (1 + .22 * math.sin(k + i * 2.4)) * math.cos(i / 7 * TAU), y + q * (1 + .22 * math.sin(k * 2 + i * 1.7)) * math.sin(i / 7 * TAU)) for i in range(7)]), P(["#f4f1ea", "#e4dfd2", "#ffffff"][k % 3]))
    ty = 6 * math.sin(t * 37) if t < r else 0
    sp = pal(c, "you", 320, FLOOR, S, t, on=1, has=True, wear=("sleuth",), look=(.5, .8), brow=-.5, mouth="flat", aL=(-40, -190 + ty), aR=(70, -190 - ty), hold=(1, a_phone()), cellkw=dict(mood="done"))
    pal(c, "pal", 770, FLOOR, S, t, on=0, wear=("sleuth",), look=(-.8, .5), mouth="slack", aL=(-160, -240), aR=(130, -90))
    light_map(c, (.32, .31, .48), [(*sp, 720, "#ffe2a0", .95), (400, 1100, 420, "#b9d4ff", .7)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 300, GLOW, .28); c.restore()
    drafts = ["hey haha", "haha hey", "LOL", "who is this", "haha same", "I love dogs", "marry me", "haha??", "k"]
    i = min(8, int(9 * ramp(t, L["s0"], r - .1 - L["s0"])))
    if t < r: phone_msg(c, drafts[i], 540, 470, .6 + .4 * ((t * 6) % 1), mine=True, size=84, sub=f"draft {i + 1}"); c.drawLine(360, 445, 720, 445, P("#e5383b", sw=12))

def ep2_8(c, t, L, lines, end):
    h = at(L, "haha")
    c.save(); cam(c, 440, 830, 1.35 + .1 * back(ramp(t, h, .3)), .8 * max(0, 1 - abs(t - h) / .3), t); stage(c, "#2b2257", "#4a3a86", floor=FLOOR)
    sp = pal(c, "you", 420, FLOOR, S, t, on=1, has=True, wear=("sleuth",), look=(0, .8 if t < h else -.6), brow=-.6 if t < h else 1, mouth="flat" if t < h else "grin", aL=(-60, -190), aR=(90, -190), hold=(1, a_phone()), cellkw=dict(mood="awake" if t < h else "happy"))
    light_map(c, DIM, [(*sp, 900, "#ffe2a0", .95)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 300, GLOW, .3); c.restore()
    if t > h - .05: phone_msg(c, "haha", 600, 340, ramp(t, h - .05, .22), mine=True, size=130, sub="Delivered")

def ep2_9(c, t, L, lines, end):
    # the city at night; push toward the one lit window with two silhouettes and one glow
    u = ease(ramp(t, L["s0"], L["s1"] - L["s0"]))
    c.save(); cam(c, lerp(540, 700, u), lerp(900, 760, u), lerp(1.0, 2.1, u), 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1500, ["#0b1030", "#2c2f6b"])))
    rng = np.random.default_rng(12)
    for k in range(60): c.drawCircle(rng.uniform(-100, 1180), rng.uniform(-50, 700), rng.uniform(1.5, 4), P("#ffffff", .7))
    for k, (x, y, w) in enumerate(((-60, 760, 210), (165, 900, 190), (370, 700, 170), (560, 560, 280), (860, 840, 260))):
        c.drawRect(skia.Rect(x, y, x + w, 2400), P(["#1a1d46", "#202452", "#161a3f", "#262a5e", "#1b1f4a"][k]))
        for i in range(int(w // 58)):
            for j in range(16):
                lit = rng.random() < .22
                if not (k == 3 and 1 <= j <= 3): c.drawRect(skia.Rect(x + 18 + i * 58, y + 34 + j * 80, x + 48 + i * 58, y + 78 + j * 80), P("#ffd98a" if lit else "#11143a", .85 if lit else 1))
    c.drawRect(skia.Rect(588, 660, 812, 850), P("#4a3a86")); c.save(); c.clipRect(skia.Rect(588, 660, 812, 850))
    for w, x, b in (("you", 655, A2), ("pal", 748, B2)): pal(c, w, x, 868, .30, t, on=1 if w == "you" else 0, has=w == "you", base=b, look=(0, .6), mouth="o")
    c.restore(); c.drawRect(skia.Rect(588, 660, 812, 850), P("#0d1030", sw=9)); glow(c, 660, 745, 330, GLOW, .5)
    x = lerp(-80, 660, ease(ramp(t, L["s0"], .9)));                               # the message flies over the roofs
    if t < L["s0"] + .95: c.save(); c.translate(x, 720 - 260 * math.sin(ramp(t, L["s0"], .9) * math.pi)); c.scale(.5, .5); phone_msg(c, "haha", 0, 0, 1, mine=True, size=90); c.restore()
    c.restore()

def ep2_10(c, t, L, lines, end):
    # the other pair, in exactly frame one's pose, then it really is frame one
    if t > end - .62: crush(c, t - end, L, 1.0, z=1.03 + .3 * (1 - ease(ramp(t, end - .62, .45))))
    else: crush(c, t, L, ramp(t, L["s0"], .25), colors=(A2, B2), bg=("#143a4a", "#1f6470"), z=1.03 + .05 * ramp(t, L["s0"], 1.4))


# ================================================================ episode 3: no gifts this year
def xmas(c, t, x=960, tree=True):
    stage(c, "#123a35", "#1d5a4c", floor=FLOOR)
    c.drawPath(rrect(70, 520, 330, 860, 10), P("#6b4630")); c.drawRect(skia.Rect(88, 538, 312, 842), P("#22356b")); c.drawLine(200, 538, 200, 842, P("#6b4630", sw=12)); c.drawLine(88, 690, 312, 690, P("#6b4630", sw=12))
    rng = np.random.default_rng(3)
    for k in range(26): c.drawCircle(rng.uniform(92, 308), 540 + (rng.uniform(0, 300) + 60 * t) % 300, rng.uniform(2, 5), P("#ffffff", .85))
    if tree:
        c.drawRect(skia.Rect(520, 1200, 570, FLOOR), P("#5b3a24"))
        for k in range(4): c.drawPath(poly([(545, 560 + k * 130), (545 - 120 - k * 46, 790 + k * 142), (545 + 120 + k * 46, 790 + k * 142)]), P(["#2f8f5b", "#2a8252", "#25754a", "#206842"][k]))
        for k in range(24):
            v = (k + .5) / 24; w = (60 + 250 * v) * .8; q = math.sin(k * 2.4) * w; on = (int(t * 3) + k) % 3
            c.drawCircle(545 + q, 680 + 520 * v, 11, P(["#ffd45e", "#ff5d6c", "#6fd3ff"][k % 3], 1 if on else .45))
        c.drawPath(poly([(545 + (48 if i % 2 == 0 else 20) * math.sin(i / 10 * TAU), 556 - (48 if i % 2 == 0 else 20) * math.cos(i / 10 * TAU)) for i in range(10)]), P("#ffd45e"))

def pact(c, t, z, u=1.0, year=None):
    """Frame one: hand in hand on a signed NO GIFTS deal, both sweating."""
    c.save(); cam(c, 540, 880, z, 0, t); xmas(c, t)
    sh = 16 * math.sin(t * 9)
    sp = pal(c, "you", 270, FLOOR, S, t, on=1, has=True, wear=("santa",), look=(.8, 0), mouth="grin", aL=(-130, -90), aR=(196, -170 + sh), cellkw=dict(mood="tired", look=(.8, 0)))
    pal(c, "pal", 810, FLOOR, S, t, on=0, wear=("santa",), look=(-.6, 0), mouth="grin", aL=(-216, -170 + sh), aR=(140, -90))
    light_map(c, (.42, .40, .52), [(*sp, 700, "#ffe2a0", .9), (545, 900, 720, "#ffdca0", .6)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 300, GLOW, .3)
    c.restore()

def ep3_1(c, t, L, lines, end):
    n = at(L, "no"); pact(c, t, 1.02 + .04 * ramp(t, 0, n) + .05 * back(ramp(t, n, .3)))

def ep3_2(c, t, L, lines, end):
    p = at(L, "panics"); a = max(0, ramp(t, p - .3, .3))
    c.save(); cam(c, lerp(540, 300, ease(ramp(t, L["s0"], 1.4))), lerp(880, 760, ease(ramp(t, L["s0"], 1.4))), lerp(1.05, 1.75, ease(ramp(t, L["s0"], 1.4))), 1.2 * a, t); xmas(c, t)
    sp = pal(c, "you", 300, FLOOR, S, t, on=1, has=True, wear=("santa",), look=(.3 * math.sin(t * 13) if a else .5, 0), mouth="flat" if not a else "o", brow=a, lid=.06, aL=(-130, -90), aR=(130, -90), cellkw=dict(mood="shock" if a else "tired", look=(math.sin(t * 17), 0), rot=18 * a * math.sin(t * 31)))
    light_map(c, (.40, .38, .52), [(*sp, 900, "#ffe2a0", .95), (*sp, 700, "#ff5a5a", .5 * a * (.5 + .5 * math.sin(t * 22)))]); glow(c, *m_inv(c.getTotalMatrix(), sp), 260, GLOW, .3); c.restore()

def ep3_3(c, t, L, lines, end):
    ly = at(L, "lying")
    def after(c): bubble(c, "THEY'RE LYING", 420, 380, ramp(t, ly - .2, .22), 78, fill="#e5383b", ink="#ffffff")
    duo(c, t, "you", z=(500, 830, 1.08 + .05 * back(ramp(t, ly, .3))), bg=("#123a35", "#1d5a4c"), after=after, y_kw=dict(wear=("santa",), look=(1, 0), mouth="o", brow=1, lid=0, aL=(-130, -90), aR=(60, -210), cellkw=dict(mood="shock", look=(1, 0))),
        p_kw=dict(wear=("santa",), mouth="smile", look=(math.sin(t * 1.3), 0), aL=(-138, -80), aR=(150, -260 + 12 * math.sin(t * 7))))

def giftbox(col1, col2, s=1.0):
    def d(c, x, y):
        c.save(); c.translate(x, y - 40); c.scale(s, s); c.drawPath(rrect(-74, -58, 74, 66, 8), P(col1)); c.drawRect(skia.Rect(-15, -58, 15, 66), P(col2)); c.drawPath(rrect(-84, -78, 84, -44, 7), P(col1)); c.drawRect(skia.Rect(-17, -78, 17, -44), P(col2))
        for sg in (-1, 1): c.drawOval(skia.Rect(min(0, sg * 58), -118, max(0, sg * 58), -78), P(col2, sw=13))
        c.restore()
    return d

def shop(c, t, L, who, cols, mins):
    u = ramp(t, L["s0"], L["s1"] - L["s0"]); x = lerp(300, 800, u) if who == "you" else lerp(780, 280, u)
    c.save(); cam(c, 540, 870, 1.03, 0, t); c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1300, ["#7a1f33", "#a8324a"]))); c.drawRect(skia.Rect(-600, FLOOR, 1700, 2600), P("#d9c7b4"))
    rng = np.random.default_rng(5 if who == "you" else 8); off = (t * (330 if who == "you" else -330)) % 260
    for r in range(3):
        yy = 640 + r * 210; c.drawRect(skia.Rect(-100, yy, 1200, yy + 20), P("#5e2a24"))
        for k in range(-1, 6): 
            h = 70 + 50 * ((k * 7 + r * 5) % 3) / 2; xx = k * 260 - off + 60
            for m in range(2): c.drawPath(rrect(xx + m * 118, yy - h, xx + m * 118 + 88, yy, 8), P(["#ffd45e", "#5ce1e6", "#ff9f7a", "#b59bff", "#8fe08a"][(m + r * 2) % 5], .9))
    run = math.sin(t * 17); sg = 1 if who == "you" else -1
    pal(c, who, x, FLOOR - 26 * abs(run), S, t, on=1 if who == "you" else 1, has=True, wear=("santa",), look=(sg, 0), mouth="o", brow=.9, lid=0, tilt=5 * run, lean=.9 * sg, aL=(-120 if sg > 0 else -150, -200 + 20 * run), aR=(150 if sg > 0 else 120, -200 - 20 * run), hold=(sg, giftbox(*cols)), cellkw=dict(mood="shock", look=(sg, 0)))
    light_map(c, (.74, .66, .66), [(540, 500, 1000, "#ffe9c8", .5)]); c.restore()
    k = 1 + .05 * math.sin(t * 14); c.save(); c.translate(540, 390); c.scale(k, k); c.drawPath(rrect(-330, -66, 330, 52, 16), P("#12101f")); text(c, f"CLOSING IN {mins} MIN", 0, 20, 70, "#ff5a5a"); c.restore()

def ep3_4(c, t, L, lines, end): shop(c, t, L, "you", ("#25b8a6", "#ffffff"), 9)
def ep3_6(c, t, L, lines, end): shop(c, t, L, "pal", ("#ff6a2b", "#ffffff"), 2)

def ep3_5(c, t, L, lines, end):
    j, sm = at(L, "went", -.1), at(L, "same")
    def after(c): bubble(c, "THEY'RE LYING", 660, 380, ramp(t, sm - .5, .22), 78, side=-1, fill="#e5383b", ink="#ffffff")
    duo(c, t, "you", j, "pal", z=(560, 830, 1.08), bg=("#123a35", "#1d5a4c"), after=after, y_kw=dict(wear=("santa",), aL=(-130, -90), aR=(130, -90), mouth="smile"),
        p_kw=dict(wear=("santa",), look=(-1, 0) if t > sm - .4 else (0, -.5), mouth="o" if t > sm - .4 else None, brow=1 if t > sm - .4 else 0, aL=(-60, -210) if t > sm - .4 else (-138, -80), aR=(138, -80), cellkw=dict(mood="shock", look=(-1, 0))))

def candle(c, x, y, t=0.0, s=1.0):
    c.save(); c.translate(x, y - 30); c.scale(s, s); c.drawPath(rrect(-54, -78, 54, 62, 14), P("#f7e3cf")); c.drawPath(rrect(-54, -78, 54, 62, 14), P("#ffffff", .7, sw=6)); c.drawRect(skia.Rect(-46, -34, 46, 34), P("#ffffff")); text(c, "CALM", 0, 0, 30, "#7a4a3a"); text(c, "vanilla", 0, 26, 22, "#a8806c", font="Bricolage-700")
    c.drawLine(0, -78, 0, -96, P("#3b2a24", sw=6)); f = 1 + .15 * math.sin(t * 17); c.drawPath(smooth([(0, -96 - 58 * f), (17, -114), (0, -92), (-17, -114)], corners={0}), P("#ffb52e")); c.restore()

def swap(c, t, L, y_c, p_c, smile, z, freeze=False, tag=None):
    """The exchange: whoever has given holds out the candle."""
    c.save(); cam(c, 540, 880, z, 0, t); xmas(c, t); tt = 0 if freeze else t
    h = lambda c, x, y: candle(c, x, y - 40, t, 1.05)
    m1, m2 = smile
    pal(c, "you", 265, FLOOR, S, tt, on=1, has=False, bug=True, wear=("santa",), look=(.9, .2), mouth=m1, lid=.08, aL=(-130, -90), aR=(178, -210) if y_c else (130, -90), hold=(1, h) if y_c else None)
    pal(c, "pal", 815, FLOOR, S, tt, on=1, has=False, bug=True, wear=("santa",), look=(-.9, .2), mouth=m2, lid=.08, aL=(-196, -210) if p_c else (-138, -90), aR=(138, -90), hold=(-1, h) if p_c else None)
    lam = [(545, 880, 800, "#ffdca0", .75)] + ([(465, 950, 460, "#ffc27a", .8)] if y_c else []) + ([(600, 950, 460, "#ffc27a", .8)] if p_c else [])
    light_map(c, (.42, .40, .52), lam)
    if y_c: glow(c, 466, 880, 150, "#ffb84d", .4)
    if p_c: glow(c, 597, 880, 150, "#ffb84d", .4)
    c.restore()

def ep3_7(c, t, L, lines, end): swap(c, t, L, t > L["s0"] + .15, False, ("grin", "o"), 1.03 + .03 * ramp(t, L["s0"], 1.5))
def ep3_8(c, t, L, lines, end):
    s_ = at(L, "same"); swap(c, t, L, True, t > L["s0"] + .1, ("grin", "grin") if t < s_ else ("flat", "flat"), 1.06 + .12 * back(ramp(t, s_, .3)), freeze=t > s_)
def ep3_9(c, t, L, lines, end): swap(c, t, L, True, True, ("grin", "grin"), 1.1)
def ep3_10(c, t, L, lines, end):
    r = at(L, "really"); swap(c, t, L, True, True, ("flat", "flat"), 1.1 + .1 * ramp(t, L["s0"], 2), freeze=True)
    u = back(ramp(t, r - .1, .25))
    if u > 0:
        c.save(); c.translate(540, 410); c.scale(u, u); c.drawPath(rrect(-420, -96, 420, 84, 36), P("#f4f5fb")); c.drawPath(rrect(-390, -62, -276, 50, 26), P("#1a9d5a")); text(c, "$", -333, 26, 84)
        text(c, "Your bank", -246, -14, 44, "#6d7186", align="l", font="Inter-700"); text(c, "Balance: $1.12", -246, 46, 58, "#17131f", align="l", font="Inter-700"); c.restore()

def ep3_11(c, t, L, lines, end):
    u = ramp(t, L["s0"], L["s1"] - L["s0"]); c.save(); cam(c, lerp(540, 600, ease(u)), lerp(900, 1130, ease(u)), lerp(1.1, 2.0, ease(u)), 0, t); xmas(c, t)
    x, y = 640, FLOOR - 48
    c.drawPath(rrect(700, FLOOR - 62, 790, FLOOR + 4, 6), P("#8a6a4a")); c.drawRect(skia.Rect(712, FLOOR - 52, 778, FLOOR - 30), P("#2a1c12"))      # an empty box
    light_map(c, (.26, .26, .40), [(*[(q.x(), q.y()) for q in [c.getTotalMatrix().mapPoints([skia.Point(x, y)])[0]]][0], 620, "#ffe2a0", .95), (540, 700, 600, "#9fc0ff", .3)])
    glow(c, x, y, 230, GLOW, .4); cell(c, x, y + 2 * math.sin(t * 2), 1.25, t, mood="done", look=(.8, .5), wear=("hat", "scarf")); c.restore()

def ep3_12(c, t, L, lines, end):
    pact(c, t - end, 1.02 + .3 * (1 - ease(ramp(t, L["s0"], .5))))


# ================================================================ episode 4: on my way
def dial(c, x, y, r, h, m, rim="#c9a24a"):
    c.drawCircle(x, y, r, P("#fff7ea")); c.drawCircle(x, y, r, P(rim, sw=r * .15))
    for k in range(12): a = k / 12 * TAU; c.drawCircle(x + r * .78 * math.sin(a), y - r * .78 * math.cos(a), r * .05, P("#3a2a55"))
    for a, q, w in (((h + m / 60) / 12 * TAU, .45, .12), (m / 60 * TAU, .68, .08)): c.drawLine(x, y, x + r * q * math.sin(a), y - r * q * math.cos(a), P("#241a3d", sw=r * w))

def chip(c, s, x, y, u, size=62, color=GLOW):
    if u <= 0: return
    w = fonts("Bricolage-800", size).measureText(s); k = back(u)
    c.save(); c.translate(x, y); c.scale(k, k); c.drawPath(rrect(-w / 2 - 38, -size * 1.0, w / 2 + 38, size * .68, 24), P("#12101f", .94)); text(c, s, 0, size * .2, size, color); c.restore()

def shower(c, t, z, cx=540, cy=880, sent=1.0, phone_up=1.0):
    """The friend, cap on, water running, phone in hand."""
    c.save(); cam(c, cx, cy, z, 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#8fd3de"))
    for j in range(-4, 16):
        for k in range(-3, 10): c.drawPath(rrect(k * 130 + 5, j * 130 + 5, k * 130 + 125, j * 130 + 125, 8), P("#b7e8ee" if (j + k) % 5 else "#a2dce5"))
    c.drawRect(skia.Rect(-600, 1400, 1700, 2600), P("#5b8fa8"))
    c.drawPath(rrect(-200, 505, 1300, 525, 8), P("#dfe6f2"))                       # rod and a pulled-back curtain
    for k in range(5): c.drawPath(rrect(-70 + k * 46, 515, -16 + k * 46, 1330, 24), P("#ff7fa8" if k % 2 else "#ff96b8"))
    c.drawLine(905, 640, 905, 1000, P("#d5dce8", sw=16)); c.drawLine(905, 640, 700, 600, P("#d5dce8", sw=16)); c.drawPath(poly([(630, 612), (770, 612), (735, 575), (665, 575)]), P("#eef2f8"))
    sp = pal(c, "pal", 560, FLOOR, S, t, on=1, has=True, wear=("cap",), look=(-.7, .5), mouth="grin", aL=(-165, -215 + 5 * math.sin(t * 19)), aR=(150, -190 + 26 * math.sin(t * 6)), hold=(-1, a_phone()), tilt=3 * math.sin(t * 3), cellkw=dict(mood="happy", look=(-.5, .5)))
    rng = np.random.default_rng(2)
    for k in range(46):
        x, y0, v = rng.uniform(560, 850), rng.uniform(0, 640), rng.uniform(1100, 1500); y = 620 + (y0 + v * t) % 560
        c.drawLine(x, y, x + 1, y + 42, P("#eafcff", .75, sw=6))
    c.drawPath(rrect(170, 1130, 960, 1390, 70), P("#ffffff", shader=lin(0, 1130, 0, 1390, ["#ffffff", "#c9d6e6"]))); c.drawPath(rrect(140, 1112, 990, 1164, 26), P("#ffffff"))
    for k in range(24): c.drawCircle(190 + k * 33, 1112 + 13 * math.sin(k * 2.1 + t), 24 + 9 * math.sin(k * 1.7), P("#f3fbff", .96))
    m = c.getTotalMatrix(); q = m.mapPoints([skia.Point(380, 985)])[0]
    light_map(c, (.56, .60, .74), [(*sp, 760 * z, "#ffe2a0", .85), (q.x(), q.y(), 320 * z, "#cfe4ff", .5)]); glow(c, *m_inv(m, sp), 290, GLOW, .28); c.restore()

def ep4_1(c, t, L, lines, end):
    u = ramp(t, 0, L["s1"]); shower(c, t, lerp(1.42, 1.5, u), 545, 800)
    phone_msg(c, "on my way", 540, 580, 1.0, size=96)
def ep4_2(c, t, L, lines, end):
    s_ = at(L, "shower"); shower(c, t, lerp(1.5, 1.0, back(ramp(t, L["s0"], .5), 1.1)) + .04 * back(ramp(t, s_, .3)), 545, lerp(800, 880, ease(ramp(t, L["s0"], .5))))

def bedroom(c, t, z, cx, cy, mouth="flat"):
    """You, in bed, not on your way anywhere."""
    c.save(); cam(c, cx, cy, z, 0, t); stage(c, "#1a2450", "#33407c", floor=1420)
    c.drawPath(rrect(70, 470, 330, 760, 10), P("#0e1534")); c.drawCircle(245, 570, 40, P("#ffeec2")); c.drawRect(skia.Rect(194, 470, 206, 760), P("#51629f")); c.drawPath(rrect(70, 470, 330, 760, 10), P("#51629f", sw=14))
    dial(c, 890, 590, 84, 7, 52)
    c.drawPath(rrect(110, 800, 970, 1500, 60), P("#7a4a36")); c.drawPath(rrect(200, 880, 880, 1240, 90), P("#f1f3ff"))
    sp = pal(c, "you", 540, FLOOR + 40, S, t, on=0, wear=("night",), legs=False, look=(.4, .7), mouth=mouth, lid=.4, aL=(-120, -150), aR=(96, -215 + 4 * math.sin(t * 23)), hold=(1, a_phone()))
    c.drawPath(smooth([(60, 1190), (300, 1160), (540, 1176), (800, 1156), (1020, 1190), (1050, 1700), (30, 1700)], corners={0, 4, 5, 6}), P("#4f63d2"))
    c.drawPath(smooth([(60, 1190), (300, 1160), (540, 1176), (800, 1156), (1020, 1190), (1020, 1246), (540, 1236), (60, 1246)], corners={0, 4, 5, 7}), P("#dfe5ff"))
    for k in range(4): c.drawCircle(170 + k * 245, 1370 + 40 * (k % 2), 34, P("#7f90ee"))
    q = c.getTotalMatrix().mapPoints([skia.Point(650, 1050)])[0]
    light_map(c, (.36, .37, .58), [(q.x(), q.y(), 600 * z, "#b9d4ff", .95), (890, 590, 380, "#ffe2a0", .3)]); glow(c, 650, 1030, 180, "#a8c8ff", .4); c.restore()

def ep4_3(c, t, L, lines, end):
    s_ = at(L, "same"); bedroom(c, t, 1.5, 560, 815, "smile" if t > s_ else "flat")
    phone_msg(c, "same", 610, 470, ramp(t, s_ - .05, .22), mine=True, size=110, sub="Delivered")
def ep4_4(c, t, L, lines, end):
    u = ramp(t, L["s0"], .5); bedroom(c, t, lerp(1.5, 1.0, back(u, 1.1)), lerp(560, 540, u), lerp(815, 900, u), "smile")

def close_cell(c, t, bg=("#4b3a92", "#241b52", "#120d2c")):
    c.drawRect(skia.Rect(-100, -100, 1200, 2100), P("#ffffff", shader=radial(540, 840, 1000, [(bg[0], 1), (bg[1], 1), (bg[2], 1)], [0, .55, 1]))); glow(c, 540, 860, 720, GLOW, .38)

def ep4_5(c, t, L, lines, end):
    k_ = at(L, "can't"); u = ramp(t, L["s0"], L["s1"] - L["s0"])
    c.save(); cam(c, 540, 860, lerp(1.0, 1.08, ease(u)), 0, t); close_cell(c, t)
    spin = 9 * max(0, t - k_); q = back(ramp(t, k_ - .15, .3))
    cell(c, 430, 960 + 8 * math.sin(t * 3), 4.1, t, mood="tired" if t < k_ else "shock", look=(.9, -.1))
    if q > 0:
        c.save(); c.translate(845, 700); c.rotate(12 + 5 * math.sin(t * 20)); c.scale(q, q); dial(c, 0, 0, 165, 7 + spin, (spin * 60) % 60)
        for sg in (-1, 1): c.drawCircle(sg * 82, -178, 46, P("#e5383b"))
        c.restore()
    c.restore()

def ep4_6(c, t, L, lines, end):
    f = at(L, "five"); th = L["s0"] + .15
    c.save(); cam(c, 540, 860, 1.02 + .05 * back(ramp(t, f, .3)), 0, t); office(c, t)
    def d(c):
        text(c, "GETTING READY", 0, -170, 76, "#17131f")
        rows = (("shower", "1 min"), ("hair", "1 min"), ("clothes", "1 min"), ("shoes", "2 min"))
        for k, (a, b) in enumerate(rows):
            if t > th + k * (f - .2 - th) / 4: text(c, a, -330, -82 + k * 72, 58, "#4a4660", align="l"); text(c, b, 330, -82 + k * 72, 58, "#1a9d5a", align="r")
        if t > f - .08: c.save(); c.translate(0, 222); c.rotate(-3); text(c, "5 MINUTES", 0, 18, 92, "#e5383b"); c.restore()
    card(c, 540, 580, 800, 580, -1, d)
    cell(c, 540, 1130 + 6 * math.sin(t * 3), 2.9, t, mood="happy", look=(.2, -.9))
    light_map(c, (.42, .41, .54), [(540, 1150, 720, "#ffe2a0", .85), (540, 580, 900, "#ffeccb", .55)]); glow(c, 540, 1150, 380, GLOW, .25); c.restore()

def ep4_7(c, t, L, lines, end):
    u = ramp(t, L["s0"], L["s1"] - L["s0"]); m_ = at(L, "met")
    c.save(); cam(c, 540, 900, lerp(1.0, 1.1, ease(u)), 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1300, ["#7cc4f2", "#cdeaf7"]))); c.drawRect(skia.Rect(-600, 1240, 1700, 2600), P("#86c078"))
    c.drawRect(skia.Rect(90, 560, 990, 1250), P("#c96a4b")); c.drawPath(poly([(50, 570), (1030, 570), (900, 470), (180, 470)]), P("#8a3f30"))
    for x in (150, 780): c.drawPath(rrect(x, 780, x + 150, 960, 8), P("#ffeebd")); c.drawLine(x + 75, 780, x + 75, 960, P("#8a3f30", sw=9))
    c.drawPath(rrect(390, 850, 690, 1250, 10), P("#4f6d8c")); c.drawLine(540, 850, 540, 1250, P("#2f4560", sw=8)); dial(c, 540, 700, 86, 10, 45)
    text(c, "FIRST DAY OF SCHOOL", 540, 545, 48, "#ffffff")
    c.save(); c.translate(540, 846); c.rotate(-3); c.drawPath(rrect(-190, -46, 190, 40, 8), P("#fffdf6")); text(c, "STARTED AT 8:00", 0, 13, 42, "#e5383b"); c.restore()
    for w, x, b in (("you", 335, "#4f7cff"), ("pal", 745, "#e5383b")):          # kid size, with backpacks bigger than they are
        c.drawPath(rrect(x - 102, 1085, x + 102, 1262, 34), P(b))
    sp = pal(c, "you", 335, FLOOR + 20, .62, t, on=1, has=True, look=(.9, 0), mouth="grin", aL=(-128, -90), aR=(165, -290 + 26 * math.sin(t * 10)), cellkw=dict(mood="happy"))
    pal(c, "pal", 745, FLOOR + 20, .62, t, on=0, look=(-.9, 0), mouth="grin", aL=(-175, -270 + 26 * math.sin(t * 9 + 1)), aR=(138, -80))
    light_map(c, (.80, .78, .84), [(*sp, 520, "#ffe2a0", .5)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 170, GLOW, .3); c.restore()

FITS = ["#e5383b", "#4f7cff", "#8fe08a", "#ff9ec4", "#b59bff", "#ffd45e", "#5ce1e6", "#f3efe6"]
def closet(c, t, L, h, base, piles, y_kw):
    c.save(); u = ramp(t, L["s0"], L["s1"] - L["s0"]); cam(c, 540, 880, lerp(1.0, 1.07, ease(u)), 0, t); stage(c, "#3b2a5e", "#5d4690", floor=FLOOR)
    c.drawPath(rrect(50, 560, 350, FLOOR, 12), P("#7a4a36")); c.drawRect(skia.Rect(72, 584, 328, FLOOR - 10), P("#2c1a24")); c.drawLine(72, 640, 328, 640, P("#cfd4e6", sw=9))
    for k in range(max(0, 5 - piles // 5)): c.drawPath(rrect(88 + k * 48, 650, 128 + k * 48, 900, 12), P(FITS[k]))
    dial(c, 880, 640, 92, h, 0)
    sp = pal(c, "you", 560, FLOOR, S, t, base=base, **y_kw)
    rng = np.random.default_rng(14)
    for k in range(piles):                                                         # the reject pile
        x = 560 + rng.normal(0, 270); lift = 150 * math.exp(-((x - 560) / 260) ** 2) * min(1, piles / 26); y = FLOOR + 70 - rng.uniform(0, 1) * lift; w = rng.uniform(70, 120)
        c.save(); c.translate(x, y); c.rotate(rng.uniform(-40, 40)); c.drawPath(smooth([(-w, 0), (-w * .5, -38), (w * .3, -30), (w, -6), (w * .6, 34), (-w * .4, 30)]), P(FITS[k % 8])); c.drawPath(smooth([(-w * .5, -10), (0, 4), (w * .5, -8)], closed=False) if False else rrect(-w * .4, -6, w * .4, 0, 3), P("#000000", .14)); c.restore()
    light_map(c, (.44, .40, .60), [(*sp, 760, "#ffe2a0", .92), (880, 640, 420, "#ffe2a0", .35)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 290, GLOW, .28); c.restore()

def ep4_8(c, t, L, lines, end):
    n = int((t - L["s0"]) / .26); q = ((t - L["s0"]) % .26) / .26
    closet(c, t, L, 8, FITS[n % 8] if n else None, 4 + 3 * n, dict(on=1, has=True, look=(0, .8), mouth=("o", "flat", "frown")[n % 3], wear=((), ("santa",), ("party",), ("sleuth",))[n % 4], sq=.10 * (1 - q), aL=(-165, -210 + 60 * q), aR=(165, -150 - 60 * q), cellkw=dict(mood="shock")))
    chip(c, f"outfit {n + 1}", 540, 420, 1.0)
def ep4_9(c, t, L, lines, end):
    f = at(L, "first"); closet(c, t, L, 9, None, 38, dict(on=1, has=True, look=(0, .7) if t < f else (0, 0), mouth="flat", lid=.35, aL=(-128, -90), aR=(128, -90) if t < f else (150, -270), cellkw=dict(mood="done")))
    chip(c, "outfit 1", 540, 420, ramp(t, f - .05, .2))

def outside(c, t, z, cx, cy, kw):
    c.save(); cam(c, cx, cy, z, 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1300, ["#0b1230", "#2a3a76"]))); c.drawRect(skia.Rect(-600, 1240, 1700, 2600), P("#a9b7dc"))
    c.drawRect(skia.Rect(520, 640, 1300, 1260), P("#3f8f86")); c.drawPath(poly([(460, 660), (1360, 660), (1200, 440), (640, 440)]), P("#274f57")); c.drawPath(rrect(470, 640, 1360, 672, 12), P("#eef3ff"))
    c.drawPath(rrect(640, 860, 840, 1256, 12), P("#ffb84d")); c.drawCircle(810, 1070, 12, P("#7a4a1a")); c.drawPath(rrect(610, 1244, 880, 1276, 8), P("#dfe5f5"))
    c.drawPath(rrect(900, 800, 1060, 980, 8), P("#bfeef2")); c.drawPath(rrect(900, 800, 1060, 980, 8), P("#eef3ff", sw=12))          # the bathroom, still steaming
    for k in range(4): u = (t * .5 + k / 4) % 1; c.drawCircle(980 + 30 * math.sin(k * 2 + t), 790 - 190 * u, 26 + 34 * u, P("#e8f6ff", .5 * (1 - u)))
    sp = pal(c, "you", 330, FLOOR + 10, S, t, on=1, has=True, **kw)
    m = c.getTotalMatrix(); q = m.mapPoints([skia.Point(980, 890)])[0]; d = m.mapPoints([skia.Point(740, 850)])[0]
    light_map(c, (.38, .40, .62), [(*sp, 700 * z, "#ffe2a0", .95), (q.x(), q.y(), 380 * z, "#c9f4ff", .9), (d.x(), d.y(), 420 * z, "#ffd9a0", .7)]); glow(c, *m_inv(m, sp), 290, GLOW, .3)
    rng = np.random.default_rng(4)
    for k in range(60): c.drawCircle(rng.uniform(-80, 1160) + 18 * math.sin(t + k), (rng.uniform(0, 1500) + rng.uniform(70, 150) * t) % 1500, rng.uniform(2.5, 6), P("#ffffff", .8))
    c.restore()

def ep4_10(c, t, L, lines, end):
    f = at(L, "finally"); outside(c, t, 1.0 + .06 * ramp(t, L["s0"], 2.4), 540, 890, dict(look=(.9, -.1), mouth="grin", brow=.5, aL=(-128, -90), aR=(165, -300 + 20 * math.sin(t * 9)), sq=.06 * kick(t, f), cellkw=dict(mood="tired")))
    chip(c, "10:00 PM", 540, 370, ramp(t, L["s0"] + .05, .22))
def ep4_11(c, t, L, lines, end):
    h = at(L, "here"); outside(c, t, 1.32, 430, 830, dict(look=(.3, .8), mouth="smile", aL=(-60, -190), aR=(90, -200), hold=(1, a_phone()), cellkw=dict(mood="done")))
    phone_msg(c, "I'm here", 610, 400, ramp(t, h - .25, .22), mine=True, size=110, sub="Delivered")
def ep4_12(c, t, L, lines, end):
    m_ = at(L, "on"); shower(c, t - end, 1.42 + .04 * (1 - ease(ramp(t, L["s0"], .8))), 545, 800); phone_msg(c, "on my way", 540, 580, ramp(t, m_ - .05, .22), size=96)


# ================================================================ episode 5: two dinners
def houses(c, t, who, y_kw=None, p_kw=None, z=(540, 900, 1.0), t_hop=None, to=None, mid=None, after=None, night=0.0):
    """Two houses side by side with the fronts off, one friend at each dinner, and the snow between them."""
    c.save(); cam(c, *z, 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1330, ["#3d5fa8", "#a9c6ea"]))); c.drawRect(skia.Rect(-600, 1330, 1700, 2600), P("#eef4ff"))
    A, B, spots = (262, 1330), (818, 1330), {}
    dome = {"you": (A[0], A[1] - 508 * .94), "pal": (B[0], B[1] - 463 * .94)}
    air = hop(t, t_hop, dome[who], dome[to], .5, 90) if t_hop else None
    owner = None if air else (to if t_hop and t > t_hop + .5 else who)
    for w, (x, y), wall, wall2, roof, kw in (("you", A, "#b8475a", "#8f3247", "#6b2436", y_kw), ("pal", B, "#3f9a78", "#2c7560", "#1f5548", p_kw)):
        c.drawPath(poly([(x - 272, 690), (x + 272, 690), (x, 520)]), P(roof)); c.drawPath(poly([(x - 272, 690), (x, 520), (x + 272, 690), (x + 250, 655), (x, 498), (x - 250, 655)]), P("#ffffff"))
        c.drawRect(skia.Rect(x - 236, 690, x + 236, 1335), P(roof)); c.drawRect(skia.Rect(x - 222, 700, x + 222, 1322), P("#ffffff", shader=lin(0, 700, 0, 1322, [wall, wall2])))
        q = skia.Path(); q.moveTo(x - 222, 712); q.quadTo(x, 790, x + 222, 712); c.drawPath(q, P("#2f8f5b", sw=13))
        for k in range(7): v = (k + .5) / 7; c.drawCircle(x - 222 + 444 * v, 712 + 156 * v * (1 - v) + 8, 9, P(["#ffd45e", "#ff5d6c", "#6fd3ff"][k % 3], 1 if (int(t * 3) + k) % 3 else .5))
        c.save(); c.clipRect(skia.Rect(x - 222, 640, x + 222, 1322))
        on = owner == w
        d = dict(on=1.0 if on else 0.0, has=on, legs=False, mouth="smile" if on else "slack", wear=(), look=(.4 if w == "you" else -.4, 0), aL=(-118, -110), aR=(118, -110)); d.update(kw or {})
        spots[w] = pal(c, w, x, y, .94, t, **d)
        c.restore()
        c.drawPath(rrect(x - 214, 1222, x + 214, 1256, 10), P("#fff4e2")); c.drawRect(skia.Rect(x - 204, 1250, x + 204, 1322), P("#e8d3b8"))
        c.drawOval(skia.Rect(x - 190, 1204, x - 80, 1232), P("#ffffff")); c.drawPath(smooth([(x - 176, 1214), (x - 135, 1172), (x - 94, 1214)], corners={0, 2}), P("#c9803f"))
        c.drawPath(rrect(x + 118, 1150, x + 142, 1226, 6), P("#fff7e8")); fl = 1 + .15 * math.sin(t * 17 + x); c.drawPath(smooth([(x + 130, 1150 - 40 * fl), (x + 141, 1132), (x + 130, 1146), (x + 119, 1132)], corners={0}), P("#ffb52e"))
    if mid: mid(c)
    m = c.getTotalMatrix(); lamp = None
    if air: q = m.mapPoints([skia.Point(air[0], air[1])])[0]; lamp = (q.x(), q.y())
    elif owner: lamp = spots[owner]
    light_map(c, (.50, .50, .66), ([(*lamp, 520 * z[2], "#ffe2a0", .95)] if lamp else []) + [(262, 1140, 300, "#ffc27a", .3), (818, 1140, 300, "#ffc27a", .3)])
    if lamp: glow(c, *m_inv(m, lamp), 270, GLOW, .32)
    if air: cell(c, air[0], air[1], 1.1, t, mood="shock", rot=air[2])
    rng = np.random.default_rng(4)
    for k in range(60):
        x, y = rng.uniform(-80, 1160) + 18 * math.sin(t + k), (rng.uniform(0, 1500) + rng.uniform(70, 150) * t) % 1500; r = rng.uniform(2.5, 6)
        if y < 640 or 488 < x < 592: c.drawCircle(x, y, r, P("#ffffff", .9))
    if after: after(c)
    c.restore()

FORK = lambda c, x, y: (c.drawLine(x, y + 30, x, y - 60, P("#e9edf7", sw=9)), [c.drawLine(x + k * 11, y - 60, x + k * 11, y - 92, P("#e9edf7", sw=6)) for k in (-1, 0, 1)])
def frame5(c, t, z):
    houses(c, t, "you", dict(look=(.8, 0), mouth="grin", aR=(120, -190 + 20 * math.sin(t * 7)), hold=(1, FORK), cellkw=dict(mood="tired", look=(.8, 0))),
           dict(look=(-.8, 0), mouth="grin", aL=(-130, -190 + 20 * math.sin(t * 6)), hold=(-1, FORK)), z=(540, 900, z))

def ep5_1(c, t, L, lines, end): frame5(c, t, 1.0 + .05 * ramp(t, 0, L["s1"]))
def ep5_2(c, t, L, lines, end):
    o = at(L, "one"); u = ease(ramp(t, L["s0"], o - L["s0"]))
    houses(c, t, "you", dict(look=(0, -.7), mouth="o" if t > o else "flat", brow=.8 if t > o else 0, cellkw=dict(mood="shock" if t > o else "tired")), dict(look=(-.9, -.1)), z=(lerp(540, 330, u), lerp(900, 890, u), lerp(1.05, 1.6, u) + .1 * back(ramp(t, o, .3))))
def ep5_3(c, t, L, lines, end):
    u = ramp(t, L["s0"], L["s1"] - L["s0"]); k_ = at(L, "commute"); c.save(); cam(c, 540, 900, 1.03, 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1250, ["#2d4684", "#8fb0de"]))); off = t * 260
    for r, (v, y, w, col1) in enumerate(((.25, 900, 260, "#5674ad"), (.6, 1020, 330, "#3c5690"))):
        for k in range(-1, 7):
            x = (k * w - off * v) % (w * 7) - w; c.drawRect(skia.Rect(x, y - 60 * (k % 3), x + w * .7, 1260), P(col1)); c.drawPath(poly([(x - 18, y - 60 * (k % 3)), (x + w * .7 + 18, y - 60 * (k % 3)), (x + w * .35, y - 60 * (k % 3) - 90)]), P("#eef4ff"))
            c.drawRect(skia.Rect(x + w * .25, y + 40, x + w * .42, y + 100), P("#ffd98a"))
    c.drawRect(skia.Rect(-600, 1240, 1700, 2600), P("#eef4ff")); 
    for k in range(9): x = (k * 190 - off) % 1500 - 200; c.drawPath(rrect(x, 1330, x + 100, 1346, 8), P("#c5d3ee"))
    run = t * 11; y = 1085 - 34 * abs(math.sin(run))
    c.drawOval(skia.Rect(400, 1225, 680, 1262), P("#6f86b8", .5))
    for sg in (-1, 1): c.drawLine(530 + sg * 30, y + 80, 530 + sg * 30 + 44 * math.sin(run + (sg > 0) * math.pi), 1238, P("#ff93b0", sw=20))
    light_map(c, (.62, .62, .80), [(540, 1060, 760, "#ffe2a0", .8)]); glow(c, 540, y, 420, GLOW, .34)
    cell(c, 540, y, 2.5, t, mood="done", look=(1, 0), wear=("hat", "scarf", "case"), rot=5 * math.sin(run))
    rng = np.random.default_rng(4)
    for k in range(70): c.drawCircle((rng.uniform(0, 1300) - 420 * t) % 1300 - 100, (rng.uniform(0, 1500) + rng.uniform(120, 220) * t) % 1500, rng.uniform(3, 7), P("#ffffff", .85))
    c.restore(); chip(c, "3rd trip today", 540, 440, ramp(t, k_ - .05, .22))

def dinner(c, t, L, who, h, main, rel, wall=("#8f3247", "#b8475a"), z=1.03, cx=540, cy=860, after=None, lampat=None, shake=0):
    """Close at one of the tables. main is the friend, rel a list of (shape, x, base, kw) relatives."""
    c.save(); cam(c, cx, cy, z, shake, t); stage(c, *wall, floor=1500)
    q = skia.Path(); q.moveTo(-60, 470); q.quadTo(540, 640, 1140, 470); c.drawPath(q, P("#2f8f5b", sw=22))
    for k in range(11): v = (k + .5) / 11; c.drawCircle(-60 + 1200 * v, 470 + 340 * v * (1 - v) + 12, 13, P(["#ffd45e", "#ff5d6c", "#6fd3ff"][k % 3], 1 if (int(t * 3) + k) % 3 else .5))
    if h != 12: dial(c, 540, 700, 80, h, 0)
    sps = []
    for w, x, b, kw in rel: pal(c, w, x, 1390, S, t, base=b, on=.7, has=False, bug=False, legs=False, **kw)
    w, x, kw = main; sp = pal(c, w, x, 1390, S, t, legs=False, **kw)
    c.drawPath(rrect(-80, 1290, 1160, 1356, 20), P("#fff4e2")); c.drawRect(skia.Rect(-80, 1340, 1160, 2400), P("#e0c8a8"))
    c.drawOval(skia.Rect(420, 1262, 660, 1312), P("#ffffff")); c.drawPath(smooth([(445, 1285), (470, 1205), (560, 1185), (630, 1225), (640, 1285)], corners={0, 4}), P("#c9803f")); c.drawLine(630, 1225, 672, 1196, P("#e6a868", sw=20)); c.drawCircle(676, 1192, 13, P("#fff4e2"))
    m = c.getTotalMatrix(); lam = [(540, 560, 900, "#ffd9a0", .5), (540, 1180, 640, "#ffc27a", .4)]
    if kw.get("has"): lam.append((*sp, 640 * z, "#ffe2a0", .9))
    light_map(c, (.54, .49, .60), lam)
    if kw.get("has"): glow(c, *m_inv(m, sp), 280, GLOW, .3)
    if after: after(c, sp)
    c.restore()

AUNT, UNC, GRAN = "#b06ce8", "#6d8ae0", "#e58fb0"
def ep5_4(c, t, L, lines, end):
    lv = at(L, "loves"); ha = abs(math.sin(t * 11))
    def after(c, sp):
        for k in range(8):
            u = (t * .7 + k / 8) % 1
            if t > lv - .2: c.save(); c.translate(150 + k * 112, 900 - 420 * u); s = .45 * (1 - u * .5); c.scale(s, s); c.drawPath(smooth([(0, 58), (-66, -6), (-42, -58), (0, -28), (42, -58), (66, -6)], corners={0, 3}), P("#ff5d8f", 1 - u)); c.restore()
    dinner(c, t, L, "you", 12, ("you", 540, dict(on=1, has=True, look=(math.sin(t * 2), 0), talk=.3 + .6 * abs(math.sin(t * 15)) if t < lv else 0, mouth="grin", brow=.5, aL=(-165, -200), aR=(165, -200 - 40 * math.sin(t * 6)), cellkw=dict(mood="awake", wear=("tie",)))),
           [("pal", 170, AUNT, dict(wear=("bun", "specs"), look=(.9, 0), mouth="grin", tilt=5 * ha, aL=(-130, -100), aR=(110, -210))), ("pal", 915, UNC, dict(look=(-.9, 0), mouth="grin", tilt=-5 * ha, aL=(-110, -210), aR=(130, -100)))], after=after, z=1.0)
    chip(c, "12:00", 540, 400, ramp(t, L["s0"] + .05, .2))
def auntside(c, t, L, on, has, q=1.0, **k):
    lean = 1.0 * q
    dinner(c, t, L, "you", 1, ("you", 320, dict(on=on, has=has, look=(.9, 0), **k)), [("pal", lerp(860, 790, q), AUNT, dict(wear=("bun", "specs"), look=(-1, 0), mouth="smile", brow=.8, lean=-lean, aL=(-150, -190), aR=(130, -110)))], z=1.03 + .05 * q)
def ep5_5(c, t, L, lines, end):
    j, a = at(L, "leaves", -.05), at(L, "asks"); u = ramp(t, j, .55); gone = t > j
    auntside(c, t, L, 1 - ramp(t, j, .25), not gone, ease(ramp(t, a - .3, .35)), mouth="smile" if not gone else "slack", flip_lid=max(0, 1 - abs(t - j) / .3), aL=(-128, -110), aR=(128, -110))
    if gone and u < 1: x, y = lerp(320, 60, u), lerp(800, 330, u) - 160 * math.sin(u * math.pi); glow(c, x, y, 260, GLOW, .5); cell(c, x, y, 1.3, t, mood="done", wear=("hat", "scarf", "case"), rot=-20 * u)
    chip(c, "1:00", 540, 300, ramp(t, L["s0"] + .05, .2) * (1 if t < a else 0)); bubble(c, "seeing anyone?", 650, 400, ramp(t, at(L, "seeing") - .1, .22), 76, side=-1)
def ep5_6(c, t, L, lines, end):
    o = at(L, "too") - .25; fz = L["w"][-1][1] + .1; tt = min(t, fz)
    dinner(c, tt, L, "you", 1, ("you", 320, dict(on=0, has=False, look=(.6, .1), mouth="grin" if t > o else "slack", aL=(-128, -110), aR=(150, -260) if t > o else (128, -110))), [("pal", 790, AUNT, dict(wear=("bun", "specs"), look=(-1, 0), mouth="flat" if t > fz else "smile", brow=0 if t < fz else 1, lid=.3 if t > fz else None, lean=-1, aL=(-150, -190), aR=(130, -110)))], z=1.08 + .16 * ramp(t, fz, .7), cx=520)
    bubble(c, "you too", 400, 400, ramp(t, o, .2), 96, side=1, fill=GLOW)
def ep5_7(c, t, L, lines, end):
    b = at(L, "bro") - .08; fz = t > b + .3
    dinner(c, t, L, "pal", 2, ("pal", 770, dict(on=0, has=False, look=(-.7, .1), mouth="grin" if t > b else "slack", tilt=-5 if t > b else 0, aL=(-190, -240) if t > b - .3 else (-138, -110), aR=(138, -110))),
           [("pal", 300, GRAN, dict(wear=("bun", "grey", "specs"), look=(1, 0), mouth="o" if t > b else "smile", brow=1 if t > b else .2, lid=0 if t > b else .2, aL=(-130, -110), aR=(140, -150)))], wall=("#2c7560", "#3f9a78"), z=1.03 + .1 * back(ramp(t, b, .3)))
    chip(c, "2:00", 540, 300, ramp(t, L["s0"] + .05, .2) * (1 if t < b else 0)); bubble(c, "thanks bro", 640, 400, ramp(t, b, .2), 96, side=-1, fill=GLOW)

def auto(c, x, y, s, b, t, drv=False):
    c.save(); c.translate(x, y); c.scale(s, s); c.drawOval(skia.Rect(-250, -8, 250, 34), P("#000000", .3))
    c.drawPath(smooth([(-240, 0), (-244, -110), (-160, -130), (-96, -250), (90, -254), (176, -130), (240, -104), (240, 0)], corners={0, 7}, t=.32), P(b)); win = smooth([(-128, -132), (-78, -226), (74, -230), (136, -132)], corners={0, 1, 2, 3}, t=.2)
    c.drawPath(win, P("#26355f")); c.drawPath(rrect(-112, -262, 104, -246, 8), P("#ffffff"))
    c.drawPath(rrect(-246, -92, -222, -56, 6), P("#ff3b3b"))
    for q in (-140, 140): c.drawCircle(q, 4, 44, P("#14121f")); c.drawCircle(q, 4, 21, P("#b9c1dc"))
    c.restore()
def ep5_8(c, t, L, lines, end):
    st = at(L, "stuck"); u = ramp(t, L["s0"], L["s1"] - L["s0"]); mv = 60 * ease(ramp(t, L["s0"], st - L["s0"]))
    c.save(); cam(c, 540, 900, lerp(1.0, 1.1, ease(u)), 0, t); c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1000, ["#33477f", "#9a9fcf"]))); c.drawRect(skia.Rect(-600, 940, 1700, 2600), P("#4a5478"))
    c.drawPath(rrect(150, 560, 930, 730, 14), P("#1f7a4d")); c.drawPath(rrect(166, 576, 914, 714, 8), P("#ffffff", sw=6)); text(c, "BEST FRIEND'S HOUSE", 540, 634, 54); text(c, "4 HOURS", 540, 700, 56, GLOW)
    for x in (260, 820): c.drawLine(x, 730, x, 960, P("#b9c1dc", sw=14))
    for k in range(5): auto(c, -40 + k * 300 + mv * .5, 1040, .52, ["#5c7bd9", "#d9a441", "#7c5bbf", "#4fa17e", "#c96a4b"][k], t)
    auto(c, -40 + mv, 1310, 1.02, "#5b8f6a", t); auto(c, 1110 + mv, 1310, 1.02, "#8a6fd0", t); X = 535 + mv
    auto(c, X, 1310, 1.02, "#d8425f", t); c.save(); c.translate(X, 1310); c.scale(1.02, 1.02); c.clipPath(smooth([(-128, -132), (-78, -226), (74, -230), (136, -132)], corners={0, 1, 2, 3}, t=.2), doAntiAlias=True)
    cell(c, 0, -172, 1.15, t, mood="done", look=(.8, .1), wear=("hat",)); c.restore()
    q = c.getTotalMatrix().mapPoints([skia.Point(X, 1135)])[0]; light_map(c, (.50, .50, .68), [(q.x(), q.y(), 520, "#ffe2a0", 1.0), (540, 640, 560, "#ffffff", .5)] + [(x, 1260, 200, "#ff5a5a", .5) for x in (290, 860)]); glow(c, X, 1135, 230, GLOW, .42)
    rng = np.random.default_rng(4)
    for k in range(70): c.drawCircle(rng.uniform(-80, 1160) + 18 * math.sin(t + k), (rng.uniform(0, 1500) + rng.uniform(70, 150) * t) % 1500, rng.uniform(2.5, 6), P("#ffffff", .85))
    c.restore()
    k = kick(t, st + .1) + kick(t, st + .6); c.save(); c.rotate(0); bubble(c, "honk", 800, 850, ramp(t, st + .1, .15), 52, side=1); bubble(c, "HONK", 230, 880, ramp(t, st + .55, .15), 64, side=-1); c.restore()

def nobody(c, t, z, **k):
    houses(c, t, None, dict(look=(.3, .7), aR=(60, -200), aL=(-118, -110), hold=(1, a_phone()), **k), dict(look=(-.3, .7), aL=(-70, -200), hold=(-1, a_phone()), **k), z=(540, 900, z))
def ep5_9(c, t, L, lines, end):
    h = at(L, "help") - .15; nobody(c, t, 1.04); u = ramp(t, h, .22)
    phone_msg(c, "help", 300, 440, u, mine=True, size=92); phone_msg(c, "help", 780, 440, u, size=92)
def ep5_10(c, t, L, lines, end):
    nobody(c, t, 1.04 + .1 * ramp(t, L["s0"], 1.4), mouth="flat")
    for x, m in ((300, True), (780, False)):
        phone_msg(c, "help", x, 440, 1, mine=m, size=92)
    text(c, "Read 3:14 PM", 540, 560, 44, "#ffffff", font="Inter-700")
def ep5_11(c, t, L, lines, end):
    s_ = at(L, "send"); pr = ramp(t, s_, .12) * (1 - .6 * ramp(t, s_ + .14, .2)); c.save(); cam(c, 540, 860, 1.0 + .05 * ramp(t, L["s0"], 1.6), 0, t); close_cell(c, t, ("#2f6ad8", "#1b2f78", "#0d1438"))
    c.save(); c.translate(540, 1180 + 26 * pr); c.drawOval(skia.Rect(-250, -40, 250, 190), P("#0f1f5a")); c.drawOval(skia.Rect(-250, -90 + 40 * pr, 250, 140), P("#3478ff")); text(c, "SEND", 0, 60 + 16 * pr, 110); c.restore()
    cell(c, 540, 830 + 60 * pr - 90 * (1 - ramp(t, L["s0"], s_ - L["s0"])), 3.6, t, mood="shock" if t < s_ + .1 else "happy", look=(0, .9), squash=.12 * pr); c.restore()
def ep5_12(c, t, L, lines, end):
    if t > end - .62: frame5(c, t - end, 1.0 + .2 * (1 - ease(ramp(t, end - .62, .45)))); return
    h = at(L, "have") - .5
    houses(c, t, "you", dict(look=(.9, 0), mouth="slack" if t > h else "smile"), dict(look=(-.4, .4) if t < h + .5 else (-.9, 0), aL=(-70, -200), hold=(-1, a_phone()), mouth="grin" if t > h + .5 else "slack", sq=.09 * kick(t, h + .5), cellkw=dict(mood="awake")), t_hop=h, to="pal", z=(lerp(540, 610, ease(ramp(t, h, .6))), 900, 1.02 + .2 * ease(ramp(t, h, .6))))


def sound2(ep, E, lines, v, end):
    """Voice, our own pizzicato bed, and one recorded effect per visible event."""
    import sfx
    from scipy import signal
    v = signal.sosfilt(signal.butter(2, 75, "highpass", fs=SR, output="sos"), v); v = v / np.abs(v).max() * .5; L = lines
    if ep == "ep2": stops = [(at(L[7], "haha"), L[8]["s0"] + .1)]; bpm = 104
    elif ep == "ep4": stops = [(L[1]["s0"], L[2]["s0"]), (L[3]["s0"], L[4]["s0"]), (L[10]["s0"], L[11]["s0"])]; bpm = 110
    elif ep == "ep5": stops = [(at(L[5], "too"), L[6]["s0"]), (L[9]["s0"], L[10]["s0"])]; bpm = 120
    elif ep == "ep6": stops = [(at(L[7], "over"), L[8]["s0"]), (at(L[9], "hung"), L[10]["s0"])]; bpm = 100
    elif ep == "ep7": stops = [(at(L[5], "outside"), L[6]["s0"]), (at(L[7], "we'll"), L[8]["s0"]), (at(L[10], "opposite"), L[11]["s0"])]; bpm = 114
    elif ep == "ep8": stops = [(at(L[5], "love"), L[6]["s0"]), (at(L[7], "point"), at(L[8], "grandma") - .15), (at(L[10], "goose"), L[11]["s0"])]; bpm = 116
    elif ep == "ep9": stops = [(L[4]["s0"], L[5]["s0"]), (at(L[8], "wish"), L[9]["s0"] + .1), (at(L[11], "down"), end - .7)]; bpm = 114
    else: stops = [(at(L[7], "same"), L[10]["s0"] - .05)]; bpm = 118
    m = bed(end, stops, bpm)
    env = signal.sosfiltfilt(signal.butter(1, 5, fs=SR, output="sos"), np.abs(v)); env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
    n = min(len(m), len(v)); mx = v.copy(); mx[:n] += .16 * m[:n] * (1 - .5 * env[:n]); tr = common.new_track(end + 1); tr[:len(mx)] += mx
    def fx(rel, t, g, a=0.0, d=None, **k): common.add(tr, max(0, t), sfx.clip(rel, start=a, dur=d, gain=g, **k), 1.0)
    pop = lambda t, g=.13, r=1.0: fx(POP1, t, g, 0, .3, rate=r)
    sw = lambda t, g=.12, r=1.0: fx(SWSH, t, g, 0, .5, rate=r)
    if ep == "ep2":
        pop(at(L[0], "haha"), .18); pop(at(L[1], "opened") - .1, .18, .8)
        for k in (3, 4, 5): sw(L[k]["s0"], .15, 1.3); pop(L[k]["s0"] + .08, .14, .7)
        for t_ in (at(L[3], "one"), at(L[3], "two"), at(L[3], "marriage") - .1, at(L[4], "period") - .15, at(L[4], "nervous") - .1, at(L[5], "liked"), at(L[5], "also") - .1): pop(t_, .11, 1.15)
        r = at(L[6], "ready") - .1 - L[6]["s0"]
        for k in range(9): pop(L[6]["s0"] + r * k / 9, .08, .9 + .05 * k)
        sw(at(L[7], "haha") - .05, .2, 1.5); sw(L[8]["s0"], .13, .8); pop(L[9]["s0"], .16); pop(end - .62, .16)
    elif ep == "ep4":
        pop(.06, .16); sw(L[1]["s0"], .14); pop(at(L[2], "same") - .05, .16, .9); sw(L[3]["s0"], .14); pop(at(L[4], "can't") - .15, .13)
        for k in range(4): pop(L[5]["s0"] + .15 + k * (at(L[5], "five") - .35 - L[5]["s0"]) / 4, .09, 1.1 + .06 * k)
        pop(at(L[5], "five") - .08, .16, .75)
        for k in range(1, int((L[7]["s1"] - L[7]["s0"]) / .26) + 1): sw(L[7]["s0"] + k * .26 - .05, .06, 1.7)
        pop(at(L[8], "first") - .05, .14, .8); pop(L[9]["s0"] + .05, .13); pop(at(L[10], "here") - .25, .16, .9); pop(at(L[11], "on") - .05, .17)
    elif ep == "ep5":
        pop(at(L[1], "one"), .15); sw(L[2]["s0"], .12); pop(at(L[2], "commute") - .05, .12)
        for k in (3, 4, 6): pop(L[k]["s0"] + .05, .11, .9)
        j = at(L[4], "leaves", -.05); pop(j, .15); sw(j, .12); pop(at(L[4], "seeing") - .1, .13, .85); pop(at(L[5], "too") - .25, .17, .8); pop(at(L[6], "bro") - .08, .17, .8)
        s_ = at(L[7], "stuck"); pop(s_ + .1, .10, .6); pop(s_ + .55, .12, .5); pop(at(L[8], "help") - .15, .16); pop(at(L[10], "send"), .20, .6); j = at(L[11], "have") - .5; sw(j, .12); pop(j + .5, .16); pop(end - .62, .15)
    elif ep == "ep6":
        for k in range(int(at(L[0], "what") * 4.5)): sw(k / 4.5, .05, 1.8)
        pop(at(L[0], "what"), .15, .8); sw(L[1]["s0"], .12, .8); pop(at(L[1], "vacation") - .1, .13); pop(at(L[2], "sunday") - .08, .14, .85); pop(at(L[3], "next") - .08, .16, 1.15)
        for k in (4, 5, 6, 7): pop(L[k]["s0"] + .05, .10, .9)
        pop(at(L[4], "cheese"), .11); pop(at(L[5], "same"), .13, .8); j = at(L[6], "real"); sw(j - .35, .14, 1.3); pop(j - .1, .16); j = at(L[7], "that"); sw(j, .13); sw(j + .15, .11, .8)
        for k in range(5): pop(L[8]["s0"] + .1 + .16 * k, .07, 1.5 + .2 * (k % 2))
        pop(at(L[8], "real") - .15, .13); j = at(L[9], "hung"); pop(j, .18, .6); sw(j + .05, .15); pop(at(L[10], "send"), .15); pop(at(L[10], "what") - .1, .14, .9); pop(at(L[11], "say") - .15, .13); j = at(L[11], "that's"); sw(j - .05, .12); pop(j + .03, .18, .7); pop(end - .62, .13)
    elif ep == "ep7":
        pop(at(L[0], "dating"), .15); j = at(L[1], "went", -.12); sw(j - .05, .12); pop(j + .40, .16); pop(L[2]["s0"] + .55, .13); pop(L[3]["s0"] + .1, .10)
        j = at(L[3], "pushing") - .3
        for k in range(4): pop(j + k * .52, .10, .5)
        pop(at(L[3], "pull"), .15, .75); pop(at(L[4], "we") - .08, .17); pop(at(L[5], "never"), .13, .8)
        for k in range(3): pop(L[6]["s0"] + .08 + k * .2, .11, .45)
        pop(at(L[6], "brain") - .1, .13); pop(at(L[7], "we'll") - .06, .17); pop(at(L[8], "fight") - .15, .18, .5); j = at(L[8], "you", -.12); sw(j - .05, .13); pop(j + .4, .17)
        for k in range(3): pop(L[9]["s0"] + .15 + .32 * k, .11, 1 + .12 * k)
        for k in range(3): sw(L[10]["s0"] + .1 + .24 * k, .08, 1.7)
        pop(at(L[10], "opposite"), .16, .6); pop(at(L[11], "send"), .16); pop(at(L[11], "we") - .08, .17); pop(end - .62, .15)
    elif ep == "ep8":
        pop(at(L[0], "no"), .15); pop(at(L[1], "only"), .13); pop(at(L[1], "talk") - .35, .13, .8); pop(at(L[2], "it") - .06, .16); pop(at(L[3], "what's") - .06, .15, .8)
        j = at(L[4], "jumps", -.05); sw(j - .05, .13); pop(j + .4, .17); pop(at(L[5], "nothing") - .06, .15, 1.1); pop(at(L[5], "we") - .06, .17, 1.2); pop(at(L[6], "who") - .06, .15, .7)
        j = at(L[7], "point") - .12; sw(j - .04, .15, 1.5); pop(j + .05, .18, .7); j = at(L[8], "grandma") - .15; sw(j, .13, .7); pop(j + .25, .17, .5)
        pop(at(L[9], "came") - .1, .15); pop(at(L[9], "second"), .13, .8); j = at(L[10], "goose") - .08; pop(j, .16, .9); pop(j + .28, .16, .75)
        pop(at(L[11], "send"), .15); pop(at(L[11], "trying") - .1, .16, .8); pop(end - .62, .15)
    elif ep == "ep9":
        pop(at(L[0], "no"), .15); sw(at(L[0], "no") - .1, .09, 1.4)
        r = at(L[1], "year") - L[1]["s0"]
        for k in range(11): sw(L[1]["s0"] + r * k / 11, .05, 1.8)
        pop(at(L[1], "year"), .17, .6); pop(at(L[2], "what") - .1, .16)
        for k in range(9): pop(L[3]["s0"] + .08 + k * .13, .09, .8 + .07 * k)
        pop(at(L[3], "down") - .08, .16, .8); pop(at(L[4], "whatever"), .16, .5)
        fx(WALLA, L[5]["s0"], .05, 40, L[5]["s1"] - L[5]["s0"], fade=.12); pop(at(L[5], "eighty") - .08, .18, .6); pop(at(L[5], "stand") - .08, .14, .8)
        fx(CARD, L[6]["s0"] - .02, .13, 0, .9); pop(at(L[6], "best"), .11)
        for d_ in (.05, .5, .95): pop(L[7]["s0"] + d_, .13, .45)
        pop(at(L[7], "split"), .17, .9); pop(at(L[8], "wish"), .13, 1.3); sw(at(L[8], "wish") + .1, .10, .8)
        sw(L[9]["s0"] + .1, .12, .7); pop(at(L[9], "second"), .16, 1.2)
        pop(at(L[10], "send"), .15); pop(at(L[10], "ask"), .14, .9); pop(at(L[11], "down") - .1, .17, .8); pop(end - .62, .15)
    else:
        pop(at(L[0], "no"), .15); pop(at(L[2], "lying") - .2, .17, .8)
        sw(L[3]["s0"], .13); j = at(L[4], "went", -.1); sw(j - .05, .10); pop(j + .4, .16); pop(at(L[4], "same") - .5, .17, .8); sw(L[5]["s0"], .13)
        pop(L[6]["s0"] + .15, .14); pop(L[7]["s0"] + .1, .14); pop(at(L[9], "really") - .1, .16, .8); sw(L[10]["s0"], .08, .7); pop(L[11]["s0"], .13)
    return tr[:int(end * SR)]


# ================================================================ episode 6: what day is it
def wallcal(c, x, y, s, label, u=0.0, size=70, head="DECEMBER?"):
    """A tear-off wall calendar. u: 0..1 the top page tearing away."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(rrect(-142, -118, 158, 142, 12), P("#000000", .28)); c.drawPath(rrect(-150, -128, 150, 132, 12), P("#fffdf6")); c.drawPath(rrect(-150, -128, 150, -66, 12), P("#e5383b"))
    text(c, head, 0, -82, 38); text(c, label, 0, 32 + size * .35, size, "#17131f")
    for sg in (-1, 1): c.drawCircle(sg * 80, -128, 10, P("#cfd4e6"))
    if 0 < u < 1: c.save(); c.translate(90 * u, 260 * u); c.rotate(50 * u); c.drawPath(rrect(-150, -62, 150, 132, 10), P("#fffdf6", 1 - u)); c.restore()
    c.restore()

def pants(c, x, y, s=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawPath(poly([(-70, -90), (70, -90), (84, 100), (18, 100), (0, -14), (-18, 100), (-84, 100)]), P("#3f6fc4")); c.drawPath(rrect(-73, -96, 73, -70, 6), P("#2d5299"))
    for sg in (-1, 1): c.drawLine(sg * 50, -66, sg * 60, 94, P("#e8b45a", sw=4))
    c.restore()

def jeans(c, x, w):
    """Worn: drawn over the legs of a friend standing at x."""
    c.save(); c.translate(x, FLOOR); c.scale(S, S)
    c.drawPath(smooth([(-w, -122), (w, -122), (w * 1.02, -70), (w * .7, -50), (-w * .7, -50), (-w * 1.02, -70)], corners={0, 1}), P("#3f6fc4"))
    for sg in (-1, 1): c.drawPath(rrect(sg * 42 - 27, -80, sg * 42 + 27, -20, 8), P("#3f6fc4"))
    c.drawPath(rrect(-w, -130, w, -108, 6), P("#2d5299")); c.drawCircle(0, -118, 9, P("#e8b45a")); c.restore()

def cheese(c, x, y, s=1.0, bites=0):
    c.save(); c.translate(x, y); c.scale(s, s); w = 190 - 44 * bites; c.saveLayer(None, None)
    c.drawPath(poly([(-150, 0), (-150, -56), (w - 40, -130), (w, -100), (w, 0)]), P("#f5b92e")); c.drawPath(poly([(-150, -56), (w - 40, -130), (w, -100)]), P("#ffdc73"))
    for a, b, r in ((-90, -22, 14), (-30, -42, 20), (40, -26, 17), (100, -60, 19)):
        if a + r < w: c.drawOval(skia.Rect(a - r, b - r * .8, a + r, b + r * .8), P("#d6951a"))
    for k in range(bites and 3): c.drawCircle(w + 4, -16 - 42 * k, 27, P("#000000", mode=skia.BlendMode.kClear))
    c.restore(); c.restore()

def couch(c, t, z, cx, cy, y_kw=None, p_kw=None, cal="?", tear=0.0, calsize=130, back=None, after=None, shake=0, throw=0):
    """The living room nobody has left since the 25th. Nobody in here has the cell."""
    c.save(); cam(c, cx, cy, z, shake, t); stage(c, "#40306a", "#7a5486", floor=1330)
    for k in range(12): c.drawRect(skia.Rect(-200 + k * 130, -400, -160 + k * 130, 1330), P("#ffffff", .035))
    c.drawPath(rrect(60, 500, 270, 770, 10), P("#f3e3cf")); c.drawRect(skia.Rect(78, 518, 252, 752), P("#8fb4e0"))      # a grey nothing of a day outside
    for k in range(3): c.drawCircle(110 + 50 * k, 690 + 12 * (k % 2), 40, P("#dfe9f7"))
    c.drawLine(165, 518, 165, 752, P("#f3e3cf", sw=9))
    c.drawLine(945, 720, 945, 1330, P("#3a2650", sw=14)); c.drawPath(poly([(860, 720), (1030, 720), (995, 590), (895, 590)]), P("#ffcf7a"))
    if cal: wallcal(c, 540, 580, .86, cal, tear, calsize)
    if back: back(c)
    c.drawPath(rrect(40, 930, 1040, 1480, 70), P("#2f7f78", shader=lin(0, 930, 0, 1480, ["#3d9a90", "#22605c"]))); c.drawLine(540, 950, 540, 1300, P("#1f5a55", sw=8))
    br = 5 * math.sin(t * 1.7)
    for w, x, kw in (("you", 318, y_kw), ("pal", 762, p_kw)):
        d = dict(on=0, has=False, legs=False, mouth="slack", aL=(-110, -110), aR=(110, -110), look=(0, 0)); d.update(kw or {}); pal(c, w, x, 1400, S, t, **d)
    for x in (-10, 940): c.drawPath(rrect(x, 1080, x + 150, 1560, 60), P("#2a716b"))
    c.drawPath(smooth([(90, 1262), (320, 1225 + br), (540, 1262), (760, 1222 - br), (990, 1262), (1030, 2200), (50, 2200)], corners={0, 4, 5, 6}), P("#d8565f"))
    c.save(); c.clipPath(smooth([(90, 1262), (320, 1225 + br), (540, 1262), (760, 1222 - br), (990, 1262), (1030, 2200), (50, 2200)], corners={0, 4, 5, 6}), doAntiAlias=True)
    for k in range(8): c.drawRect(skia.Rect(100 + k * 125, 1200, 134 + k * 125, 2200), P("#ffffff", .22))
    for k in range(8): c.drawRect(skia.Rect(60, 1310 + k * 110, 1020, 1340 + k * 110), P("#7c1f35", .35))
    c.restore()
    for x, y, col_ in ((210, 1330, "#5ce1e6"), (430, 1370, "#ffd45e"), (640, 1345, "#8fe08a"), (880, 1372, "#ff9ec4")):    # wrappers
        c.drawPath(smooth([(x - 32, y), (x - 12, y - 20), (x + 14, y - 15), (x + 34, y + 3), (x + 8, y + 18), (x - 18, y + 14)]), P(col_))
    tv = .55 + .12 * math.sin(t * 9) + .08 * math.sin(t * 23)
    m = c.getTotalMatrix(); q = lambda x, y: (lambda p: (p.x(), p.y()))(m.mapPoints([skia.Point(x, y)])[0])
    light_map(c, (.56, .50, .66), [(*q(540, 1300), 900 * z, "#9fc4ff", tv), (*q(945, 690), 560 * z, "#ffd9a0", .7), (*q(540, 580), 330 * z, "#fff0d8", .5)]); glow(c, 945, 670, 210, "#ffd27a", .3)
    if after: after(c)
    c.restore()

WEEK = ["MON", "FRI", "SUN", "TUE", "SAT", "WED", "THU"]
def ep6_1(c, t, L, lines, end):
    d = at(L, "what") if t >= 0 else 9; k = int(t * 4.5)
    spin = 0 <= t < d; look = dict(look=(.35, -.8), lid=.25)
    couch(c, t, 1.02 + .05 * ramp(t, 0, 2.6) + .04 * back(ramp(t, d, .3)), 540, 890, dict(**look, tilt=0), dict(look=(-.4, -.8), lid=.25, aR=(120, -240 + 20 * math.sin(t * 5))), cal=WEEK[k % 7] if spin else "?", calsize=105 if spin else 150, tear=(t * 4.5) % 1 if spin else 0)

def shades(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sg in (-1, 1): c.drawPath(rrect(sg * 16 - 15, -15, sg * 16 + 15, 9, 7), P("#17131f")); c.drawLine(sg * 16 - 8, -9, sg * 16 - 1, -9, P("#ffffff", .7, sw=3))
    c.drawLine(-32, -12, 32, -12, P("#17131f", sw=5)); c.restore()

def beach(c, t, z=1.0, cx=540, cy=880, phone=None, sip=0.0, sun=(830, 560)):
    """Where the brain cell went. phone: None, 'ring', or (x, y, rot) once it has been thrown."""
    c.save(); cam(c, cx, cy, z, 0, t)
    c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 100, 0, 980, ["#2aa6e0", "#9fe6f2"]))); glow(c, *sun, 420, "#fff0a8", .7); c.drawCircle(*sun, 86, P("#fff3b0"))
    c.drawRect(skia.Rect(-600, 900, 1700, 1130), P("#ffffff", shader=lin(0, 900, 0, 1130, ["#1188b8", "#3fd0d0"])))
    for k in range(9): x = (k * 190 + 30 * math.sin(t * 1.2 + k)) - 200; c.drawLine(x, 940 + 26 * (k % 4), x + 80, 940 + 26 * (k % 4), P("#ffffff", .6, sw=6))
    c.drawPath(smooth([(-600, 1110 + 9 * math.sin(t * 1.5)), (200, 1128), (640, 1106 + 9 * math.sin(t * 1.5 + 1)), (1700, 1124), (1700, 2600), (-600, 2600)], corners={0, 3, 4, 5}), P("#f6dca0"))
    c.drawLine(190, 1330, 250, 640, P("#e9edf7", sw=17))                                       # umbrella
    c.save(); c.translate(256, 640); c.rotate(5)
    for k in range(6):
        a0, a1 = math.pi + k * math.pi / 6, math.pi + (k + 1) * math.pi / 6
        c.drawPath(poly([(0, -20)] + [(270 * math.cos(a0 + (a1 - a0) * j / 5), 170 * math.sin(a0 + (a1 - a0) * j / 5)) for j in range(6)]), P("#ff5d6c" if k % 2 else "#fffdf6"))
    c.restore()
    c.drawOval(skia.Rect(210, 1330, 960, 1400), P("#c79a55", .5))
    c.drawLine(330, 1235, 300, 1370, P("#b9793f", sw=20)); c.drawLine(800, 1255, 830, 1370, P("#b9793f", sw=20))           # the lounger
    c.drawPath(poly([(250, 900), (330, 880), (440, 1200), (900, 1225), (900, 1275), (390, 1262)]), P("#ffffff")); c.drawPath(poly([(262, 940), (346, 926), (356, 956), (272, 972)]), P("#36b5c9"))
    for k in range(3): c.drawPath(poly([(520 + k * 130, 1205 + k * 6), (580 + k * 130, 1208 + k * 6), (580 + k * 130, 1268), (520 + k * 130, 1266)]), P("#36b5c9"))
    yb = 1045 + 6 * math.sin(t * 1.8); cell(c, 545, yb, 3.4, t * .7, mood="happy", look=(0, 0), rot=-9)
    c.save(); c.translate(545, yb); c.rotate(-9); shades(c, 0, -3, 3.5); c.restore()
    dx, dy = lerp(745, 690, sip), lerp(1090, 1075, sip)                                          # a drink with an umbrella in it
    c.save(); c.translate(dx, dy); c.drawPath(poly([(-52, -70), (52, -70), (34, 62), (-34, 62)]), P("#ffb03a")); c.drawPath(poly([(-52, -70), (52, -70), (48, -40), (-48, -40)]), P("#ff7a5c")); c.drawLine(8, -40, -34, -132, P("#ffffff", sw=9)); c.drawPath(poly([(14, -92), (88, -80), (58, -132)]), P("#e94f9b")); c.drawLine(56, -90, 38, -56, P("#8a5630", sw=5)); c.restore()
    if phone:
        px, py, pr = (330, 1090 + 7 * math.sin(t * 60), 9 * math.sin(t * 55)) if phone == "ring" else phone
        c.save(); c.translate(px, py); c.rotate(pr); c.drawPath(rrect(-46, -82, 46, 82, 14), P("#12101f")); c.drawPath(rrect(-37, -70, 37, 70, 7), P("#2fbf6b" if phone == "ring" else "#e5383b")); c.restore()
        if phone == "ring":
            for sg in (-1, 1): q = skia.Path(); q.addArc(skia.Rect(px - 100, py - 100, px + 100, py + 100), 0 - 28 if sg > 0 else 152, 56); c.drawPath(q, P("#ffffff", .5 + .5 * math.sin(t * 20), sw=10))
    c.restore()

def ep6_2(c, t, L, lines, end):
    v = at(L, "vacation"); beach(c, t, 1.0 + .08 * ramp(t, L["s0"], 3.2), sip=ease(ramp(t, v, .4)))
    chip(c, "OUT OF OFFICE", 540, 370, ramp(t, v - .1, .22), 76)

def ep6_3(c, t, L, lines, end):
    s_ = at(L, "sunday"); couch(c, t, 1.42 + .05 * back(ramp(t, s_, .3)), 400, 880, dict(wear=("night",), look=(.2, -.2), mouth="o" if t > s_ else "slack", aR=(125, -245) if t > s_ - .1 else (110, -110)), dict(look=(-.5, .4)), cal=None)
    bubble(c, "Sunday.", 600, 420, ramp(t, s_ - .08, .2), 100)

def ep6_4(c, t, L, lines, end):
    s_ = at(L, "next"); on = t > s_ - .05
    couch(c, t, 1.42 + .05 * back(ramp(t, s_, .3)), 690, 880, dict(look=(.8, .1)), dict(wear=("party",), look=(-.3, -.6), mouth="grin" if on else "slack", aL=(-170, -290 + 24 * math.sin(t * 14)) if on else (-110, -110), aR=(170, -290 - 24 * math.sin(t * 14)) if on else (110, -110), sq=.08 * kick(t, s_)), cal=None)
    bubble(c, "happy 2027!", 500, 420, ramp(t, s_ - .08, .2), 92, side=-1, fill=GLOW)
    if on: confetti(c, t, 60, 5)

def kitchen(c, t, who, night, bites, z, kw):
    c.save(); cam(c, 540, 880, z, 0, t); stage(c, *(("#1f2a55", "#38427a") if night else ("#f0b56a", "#ffdca0")), floor=1500)
    for j in range(5):
        for k in range(10): c.drawPath(rrect(-90 + k * 130, 850 + j * 100, 30 + k * 130, 940 + j * 100, 6), P("#ffffff", .10 if night else .30))
    c.drawPath(rrect(330, 500, 750, 800, 10), P("#fff7e8")); c.drawRect(skia.Rect(350, 520, 730, 780), P("#0f1738" if night else "#8fd6ff"))
    if night: c.drawCircle(620, 610, 44, P("#ffeec2")); c.drawCircle(640, 598, 40, P("#0f1738"))
    else: c.drawCircle(610, 640, 58, P("#fff3b0"))
    c.drawLine(540, 520, 540, 780, P("#fff7e8", sw=12))
    c.drawPath(rrect(20, 560, 230, 1330, 18), P("#dfe5f0")); c.drawLine(20, 850, 230, 850, P("#aab3c8", sw=8)); c.drawLine(200, 900, 200, 1040, P("#8892ab", sw=14))   # the fridge
    pal(c, who, 560, 1390, S, t, on=0, has=False, legs=False, **kw)
    c.drawPath(rrect(-80, 1290, 1160, 1350, 20), P("#b9793f")); c.drawRect(skia.Rect(-80, 1335, 1160, 2400), P("#8f5a2d"))
    c.drawOval(skia.Rect(620, 1262, 1030, 1316), P("#ffffff")); cheese(c, 815, 1286, 1.0, bites)
    light_map(c, (.46, .46, .66) if night else (.86, .80, .78), [(560, 1000, 900, "#ffe2b0", .55 if night else .35)] + ([(815, 1220, 380, "#ffe2a0", .5)] if night else []))
    c.restore()

def bitepiece(c, x, y): c.drawPath(poly([(x - 40, y - 6), (x + 38, y - 48), (x + 44, y - 4)]), P("#ffdc73")); c.drawCircle(x + 14, y - 16, 7, P("#d6951a"))
def ep6_5(c, t, L, lines, end):
    ch = at(L, "cheese"); m = abs(math.sin(t * 9)) if t > ch else 0
    kitchen(c, t, "you", False, 0 if t < ch else 1, 1.0 + .06 * ramp(t, L["s0"], 2), dict(look=(.8, .6) if t < ch else (0, 0), mouth="o" if m > .5 else "flat", aL=(-120, -110), aR=(120, -130) if t < ch else (52, -262 - 14 * m), hold=(1, bitepiece) if t > ch else None))
    chip(c, "8:00 AM", 540, 390, ramp(t, L["s0"] + .05, .2), 76)
def ep6_6(c, t, L, lines, end):
    s_ = at(L, "same"); m = abs(math.sin(t * 9))
    kitchen(c, t, "pal", True, 1 if t < s_ else 3, 1.0 + .06 * ramp(t, L["s0"], 2) + .08 * back(ramp(t, s_, .3)), dict(look=(.8, .6) if t < s_ else (0, 0), mouth="o" if m > .5 and t > s_ else "flat", aL=(-138, -110), aR=(138, -130) if t < s_ else (60, -230 - 14 * m), hold=(1, bitepiece) if t > s_ else None))
    chip(c, "8:00 PM", 540, 390, ramp(t, L["s0"] + .05, .2), 76)

def ep6_7(c, t, L, lines, end):
    r = at(L, "real"); on = t > r - .1; k = back(ramp(t, r - .1, .28)); d = 1290 - (1 - ramp(t, r - .3, .25)) * 900
    def behind(c):
        c.drawPath(rrect(400, 600, 680, 1240, 140), P("#c9a24a")); c.drawPath(rrect(420, 620, 660, 1220, 120), P("#bfe3f2"))    # the hall mirror
        if on:
            for j in range(16): a = j / 16 * TAU + t * .4; c.drawPath(poly([(540, 850), (540 + 1500 * math.cos(a), 850 + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + .19), 850 + 1500 * math.sin(a + .19))]), P("#ffd45e", .22))
    def front(c):
        if on: jeans(c, LX, 92); jeans(c, RX, 118)
        elif t > r - .35: pants(c, LX, d - 120, 1.1); pants(c, RX, d - 120, 1.3)
    c0 = (.80, .74, .80) if on else (.58, .54, .68)
    arms = dict(aL=(-150, -150), aR=(150, -330)) if on else dict(aL=(-120, -85), aR=(120, -85))
    duo(c, t, None, z=(540, 880, 1.02 + .05 * k), ambient=c0, bg=("#8a4a6a", "#c9788a"), behind=behind, front=front, extra=[(540, 700, 900, "#ffe9c0", .5)],
        y_kw=dict(mouth="grin" if on else "slack", sq=.09 * kick(t, r), lid=.12 if on else None, **arms), p_kw=dict(mouth="grin" if on else "slack", sq=.09 * kick(t, r), lid=.12 if on else None, aL=(-160, -330) if on else (-138, -85), aR=(160, -150) if on else (138, -85)))
    chip(c, "3:00 PM", 540, 390, ramp(t, L["s0"] + .05, .2), 76)

def ep6_8(c, t, L, lines, end):
    o = at(L, "that"); u = ramp(t, o, .55); v = ramp(t, o + .15, .55)
    def after(c):
        if u > 0: pants(c, lerp(300, 945, u), lerp(1150, 690, u) - 420 * u * (1 - u), .95, 300 * u + 15)
        if v > 0: pants(c, lerp(760, 170, v), lerp(1150, 640, v) - 420 * v * (1 - v), 1.0, -345 * v - 8)
    ov = at(L, "over"); couch(c, t, 1.03 + .06 * ramp(t, L["s0"], 2), 540, 890, dict(lid=.55 if t > ov else .3, tilt=-3), dict(lid=.55 if t > ov else .3, tilt=3), after=after)
    chip(c, "4:00 PM", 540, 390, ramp(t, L["s0"] + .05, .2), 76)

def ep6_9(c, t, L, lines, end):
    w = at(L, "real") - .15
    c.save(); c.clipRect(skia.Rect(0, 0, 1080, 850)); c.translate(0, -485); beach(c, t, 1.0, 540, 880, phone="ring", sun=(840, 700)); c.restore()
    c.save(); c.clipRect(skia.Rect(0, 850, 1080, 1920)); c.translate(0, 360)
    couch(c, t, 1.15, 440, 950, dict(look=(.6, -.3), talk=.3 + .5 * abs(math.sin(t * 15)) if t > w - .8 else 0, aR=(150, -245), hold=(1, a_phone())), dict(look=(-.7, .1)), cal=None)
    c.restore()
    c.drawRect(skia.Rect(0, 842, 1080, 858), P("#ffffff"))
    bubble(c, "when does real life start?", 560, 960, ramp(t, w, .2), 58, side=1)

def ep6_10(c, t, L, lines, end):
    h = at(L, "hung"); u = ramp(t, h, .7); ph = "ring" if t < h else (lerp(330, -160, u), lerp(1090, 820, u) - 500 * u * (1 - u), -700 * u)
    beach(c, t, 1.08 + .06 * ramp(t, L["s0"], 1.4), phone=ph, sip=ease(ramp(t, h + .3, .35)))
    if t > h: chip(c, "CALL ENDED  0:01", 540, 370, ramp(t, h, .2), 70, "#ff7a7a")

def minivid(c, x, y, w, h):
    """This very reel, as it looks in a chat."""
    c.save(); c.clipPath(rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 34), doAntiAlias=True)
    c.drawRect(skia.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), P("#ffffff", shader=lin(0, y - h / 2, 0, y + h / 2, ["#2b2257", "#4a3a86"])))
    glow(c, x - w * .2, y, w * .5, GLOW, .5); pal(c, "you", x - w * .22, y + h * .46, .40, 0, on=1, has=True, mouth="grin"); pal(c, "pal", x + w * .24, y + h * .46, .40, 0, on=0, bug=False)
    c.restore(); c.drawCircle(x, y, 46, P("#000000", .55)); c.drawPath(poly([(x - 15, y - 23), (x - 15, y + 23), (x + 25, y)]), P("#ffffff"))

def bigchat(c, t, draw, name="bestie", bg=("#5a3f9a", "#2a1f5a", "#120d2c")):
    c.drawRect(skia.Rect(-100, -100, 1200, 2100), P("#ffffff", shader=radial(540, 840, 1000, [(bg[0], 1), (bg[1], 1), (bg[2], 1)], [0, .55, 1])))
    c.drawPath(rrect(130, 290, 950, 1410, 80), P("#0c0a16")); c.drawPath(rrect(152, 312, 928, 1388, 62), P("#f7f8fc"))
    c.drawPath(rrect(152, 312, 928, 450, 62), P("#e9ebf4")); c.drawRect(skia.Rect(152, 400, 928, 450), P("#e9ebf4")); c.drawCircle(238, 382, 42, P(PAL)); text(c, "b", 238, 398, 48); text(c, name, 300, 399, 50, "#17131f", align="l", font="Inter-700")
    draw(c)

def dots(c, x, y, t):
    c.drawPath(rrect(x - 82, y - 44, x + 82, y + 44, 44), P("#e6e7ef"))
    for k in range(3): c.drawCircle(x - 38 + k * 38, y - 9 * max(0, math.sin(t * 8 - k * .8)), 12, P("#8b90a5"))

def ep6_11(c, t, L, lines, end):
    s_, d = at(L, "send"), at(L, "what") - .1
    def draw(c):
        k = back(ramp(t, s_, .25))
        if k > 0: c.save(); c.translate(690, 690); c.scale(k, k); minivid(c, 0, 0, 400, 400); c.restore()
        phone_msg(c, "what day is it", 640, 1010, ramp(t, d, .22), mine=True, size=58)
        if t > d + .5: dots(c, 290, 1180, t)
    c.save(); cam(c, 540, 960, 1.0 + .03 * ramp(t, L["s0"], 2.5), 0, t); bigchat(c, t, draw); c.restore()

def ep6_12(c, t, L, lines, end):
    if t > end - .62: ep6_1(c, t - end, L, lines, end); return
    s_, n = at(L, "say") - .15, at(L, "that's"); on = t > n
    couch(c, t, 1.05 + .16 * back(ramp(t, n, .3)), 540, lerp(890, 850, ramp(t, n, .3)), dict(look=(.8, 0) if not on else (.35, -.8), mouth="grin" if on else "slack", aL=(-120, -110), aR=(150, -300) if on else (110, -110)), dict(look=(-.7, 0) if not on else (-.4, -.8), mouth="grin" if on else "o" if t > s_ else "slack"),
          cal="?" if not on else "CHEESE DAY", calsize=150 if not on else 41, tear=ramp(t, n, .4), shake=1.2 * max(0, 1 - abs(t - n - .05) / .25))
    if not on: bubble(c, "cheese?", 640, 420, ramp(t, s_, .2), 100, side=-1)
    else: confetti(c, t, 50, 7)


# ================================================================ episode 7: your best friend is dating someone
DATE = "#e8578f"
HEART = [(0, 58), (-66, -6), (-42, -58), (0, -28), (42, -58), (66, -6)]
def heart(c, x, y, s, a=1.0, color="#ff5d8f"):
    c.save(); c.translate(x, y); c.scale(s, s); c.drawPath(smooth(HEART, corners={0, 3}), P(color, a)); c.restore()
def hearts(c, t, x, y, n=6, w=120, h=360):
    for k in range(n): u = (t * .55 + k / n) % 1; heart(c, x + w * math.sin(k * 2.4 + t), y - h * u, .5 * (1 - .4 * u), 1 - u)
def date(c, x, y, s, t, **kw):
    d = dict(on=.75, has=False, bug=False, base=DATE, mouth="smile", look=(-1, 0)); d.update(kw); return pal(c, "you", x, y, s, t, **d)
def seen(c, *pts):
    m = c.getTotalMatrix(); return [(q.x(), q.y()) for q in m.mapPoints([skia.Point(*p) for p in pts])]

def popcorn(c, x, y):
    c.drawPath(poly([(x - 66, y - 90), (x + 66, y - 90), (x + 48, y + 66), (x - 48, y + 66)]), P("#ffffff"))
    for k in range(3): c.drawPath(poly([(x - 52 + k * 42, y - 90), (x - 32 + k * 42, y - 90), (x - 28 + k * 32, y + 66), (x - 42 + k * 32, y + 66)]), P("#e5383b"))
    for k in range(9): c.drawCircle(x - 56 + k * 14, y - 96 - 16 * (k % 2) - 8 * (k % 3), 19, P("#ffeeb0"))

def movies(c, t, z):
    """Frame one: movie night for two, and you."""
    c.save(); cam(c, 540, 900, z, 0, t); stage(c, "#24102e", "#4a1c3e", floor=1500)
    for k in range(9): c.drawPath(rrect(-60 + k * 140, 200, 60 + k * 140, 1000, 40), P("#6d1f3a" if k % 2 else "#5a1832"))
    for k in range(6): c.drawPath(rrect(-90 + k * 220, 870, 110 + k * 220, 1300, 50), P("#8a2436"))
    c.drawPath(poly([(1000, 330), (-300, 560), (-300, 1500), (1000, 350)]), P("#dfe8ff", .06 + .02 * math.sin(t * 19)))
    pal(c, "you", 205, 1420, .98, t, on=0, legs=False, look=(.9, .2), mouth="slack", aL=(-90, -130), aR=(60, -140), hold=(1, popcorn))
    sp = pal(c, "pal", 580, 1420, .98, t, on=1, has=True, legs=False, look=(.9, 0), mouth="grin", tilt=7 + math.sin(t * 2), lean=.5, aL=(-130, -110), aR=(130, -160), cellkw=dict(mood="happy", look=(.9, 0)))
    date(c, 885, 1420, .92, t, legs=False, tilt=-8 - math.sin(t * 2), lean=-.4, aL=(-125, -160), aR=(110, -110), mouth="grin")
    for k in range(6): c.drawPath(rrect(-130 + k * 225, 1290, 85 + k * 225, 2200, 54), P("#b3303f", shader=lin(0, 1290, 0, 1700, ["#c43a48", "#6d1826"])))
    light_map(c, (.38, .34, .52), [(*sp, 700 * z, "#ffe2a0", .95), (*seen(c, (885, 950))[0], 420, "#ffb0cf", .5)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 300, GLOW, .3)
    hearts(c, t, 740, 840, 7, 110, 280); c.restore()

def ep7_1(c, t, L, lines, end):
    d = at(L, "dating"); movies(c, t, 1.0 + .04 * ramp(t, 0, d) + .05 * back(ramp(t, d, .3)))

def ep7_2(c, t, L, lines, end):
    w = at(L, "went", -.12)
    def behind(c):
        c.drawPath(rrect(400, 620, 680, 1292, 12), P("#ffb84d")); c.drawPath(rrect(430, 660, 650, 860, 8), P("#ffe9b8")); c.drawCircle(650, 990, 13, P("#7a4a1a"))
        c.drawPath(rrect(60, 640, 260, 880, 8), P("#ffe9b8")); c.drawPath(rrect(820, 640, 1020, 880, 8), P("#ffe9b8"))
        for x in (160, 920): c.drawLine(x, 640, x, 880, P("#6a3d58", sw=9))
    duo(c, t, "you", w, "pal", z=(lerp(540, 640, ease(ramp(t, w, .6))), 880, 1.03 + .16 * ease(ramp(t, w, .6))), bg=("#5a3a66", "#8a5a78"), behind=behind,
        y_kw=dict(aL=(-128, -85), aR=(150, -260) if t > w else (128, -85), look=(1, 0), cellkw=dict(mood="awake", wear=("case",), look=(1, 0))), p_kw=dict(aL=(-138, -85), aR=(165, -290 + 22 * math.sin(t * 9)) if t > w + .5 else (138, -85), mouth="grin" if t > w + .4 else None, look=(1, -.1), cellkw=dict(mood="happy", wear=("case",), look=(1, 0))))
    if t > w + .45: hearts(c, t, 900, 760, 6, 80, 330)

def ep7_3(c, t, L, lines, end):
    h = at(L, "charming") - .15
    c.save(); cam(c, 540, 870, 1.0 + .06 * ramp(t, L["s0"], 2.4), 0, t); stage(c, "#0f1f3f", "#1f3a66", floor=1500)
    for k in range(3): x = 60 + k * 360; c.drawPath(rrect(x, 520, x + 250, 900, 120), P("#0a1430")); [c.drawCircle(x + 30 + 37 * j, 700 + 60 * ((j * 7 + k) % 3), 7, P("#ffd98a", .8)) for j in range(6)]
    sp = pal(c, "pal", 285, 1390, S, t, on=1, has=True, legs=False, look=(1, 0), talk=.3 + .6 * abs(math.sin(t * 15)) if t < h + .6 else 0, mouth="grin", brow=.5, aL=(-140, -110), aR=(165, -220 + 18 * math.sin(t * 7)), cellkw=dict(mood="awake", wear=("tie",), look=(1, 0)))
    date(c, 800, 1390, S, t, legs=False, mouth="grin", tilt=-4 * abs(math.sin(t * 9)), aL=(-60, -190), aR=(110, -110), lid=.2)
    c.drawPath(rrect(-80, 1290, 1160, 1350, 20), P("#ffffff")); c.drawRect(skia.Rect(-80, 1335, 1160, 2400), P("#dfe5f5"))
    for k in range(9): c.drawPath(poly([(-60 + k * 130, 1335), (70 + k * 130, 1335), (5 + k * 130, 1420)]), P("#ffffff"))
    f = 1 + .13 * math.sin(t * 17); c.drawPath(rrect(526, 1130, 554, 1292, 8), P("#fff7e8")); c.drawPath(smooth([(540, 1130 - 62 * f), (558, 1102), (540, 1124), (522, 1102)], corners={0}), P("#ffb52e"))
    light_map(c, (.46, .46, .62), [(*sp, 640, "#ffe2a0", .9), (540, 1080, 560, "#ffc27a", .7)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 290, GLOW, .3); glow(c, 540, 1085, 170, "#ffb84d", .4)
    if t > h: hearts(c, t, 780, 780, 7, 120, 300)
    c.restore(); bubble(c, "tell me about YOU", 440, 410, ramp(t, L["s0"] + .55, .22), 78, side=1, fill=GLOW)

def ep7_4(c, t, L, lines, end):
    p, pl = at(L, "pushing"), at(L, "pull"); push = abs(math.sin(t * 6)) if t > p - .3 else 0
    c.save(); cam(c, 540, 890, 1.0 + .10 * back(ramp(t, pl, .3)), .5 * push, t); stage(c, "#35506a", "#56788f", floor=FLOOR)
    c.drawPath(rrect(560, 480, 1010, 1296, 14), P("#e9e2d2")); c.drawPath(rrect(590, 510, 980, 1292, 8), P("#8f4a34"))
    for y in (560, 960): c.drawPath(rrect(640, y, 930, y + 280, 10), P("#7a3c2a"))
    c.drawCircle(628, 930, 24, P("#e0b34a"))
    c.save(); c.translate(790, 700); c.rotate(-3); c.drawPath(rrect(-150, -96, 150, 110, 6), P("#ffe45e")); text(c, "PULL", 0, 22, 112, "#e5383b"); text(c, "(you wrote this)", 0, 80, 35, "#6a5a1a", font="Bricolage-700"); c.restore()
    c.drawPath(rrect(520, 1282, 1050, 1306, 8), P("#c94f5c"))
    pal(c, "you", 330 + 12 * push, FLOOR, S, t, on=0, look=(.8, 0), mouth="frown" if push > .5 else "slack", lean=1.6 + .5 * push, tilt=5, aL=(190, -190), aR=(212, -260), sq=.05 * push)
    light_map(c, (.60, .60, .72), [(790, 700, 520, "#fff0c8", .7), (330, 900, 520, "#cfe0ff", .3)]); c.restore()
    chip(c, f"{int(1 + 10 * ramp(t, L['s0'] + .3, pl - L['s0']))} min", 330, 390, ramp(t, L["s0"] + .1, .2), 80)

def ep7_5(c, t, L, lines, end):
    w = at(L, "we") - .08
    c.save(); cam(c, lerp(540, 610, ease(ramp(t, w, .5))), 900, 1.0 + .12 * back(ramp(t, w, .35)), 0, t); stage(c, "#1f5a58", "#3a8a7c", floor=FLOOR)
    for k in range(3): x = 120 + 330 * k; c.drawPath(rrect(x, 560, x + 200, 720, 8), P("#e9e2d2")); c.drawRect(skia.Rect(x + 16, 576, x + 184, 704), P("#9fd8ff")); c.drawPath(poly([(x + 16, 704), (x + 80, 610), (x + 120, 660), (x + 150, 625), (x + 184, 704)]), P("#4f8f62"))
    pal(c, "you", 190, FLOOR, .98, t, on=0, look=(.9, 0), mouth="slack", aL=(-120, -85), aR=(120, -85))
    b = 6 * abs(math.sin(t * 8)) if t > w else 0
    sp = pal(c, "pal", 575, FLOOR - b, .98, t, on=1, has=True, look=(-.8, 0), mouth="grin", talk=.3 + .5 * abs(math.sin(t * 15)) if t > w else 0, tilt=5, aL=(-140, -240) if t > w else (-138, -90), aR=(140, -170), cellkw=dict(mood="happy"))
    date(c, 885, FLOOR - b, .94, t, look=(-.8, 0), tilt=-5, talk=.3 + .5 * abs(math.sin(t * 15)) if t > w else 0, aL=(-125, -170), aR=(130, -240) if t > w else (120, -90))
    light_map(c, (.50, .50, .60), [(*sp, 700, "#ffe2a0", .92), (*seen(c, (885, 860))[0], 420, "#ffc9dc", .5)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 290, GLOW, .3); c.restore()
    bubble(c, "WE love hiking!", 620, 420, ramp(t, w, .22), 100, side=-1, fill=GLOW)

def ep7_6(c, t, L, lines, end):
    n = at(L, "never"); u = ramp(t, L["s0"], L["s1"] - L["s0"])
    c.save(); cam(c, 540, 890, lerp(1.0, 1.12, ease(u)), 0, t); stage(c, "#171331", "#2a2350", floor=1500)
    c.drawPath(rrect(620, 500, 980, 860, 8), P("#fff3c0"))                                              # the outside, behind the blinds
    for k in range(12): c.drawPath(rrect(608, 494 + k * 31, 992, 520 + k * 31, 4), P("#4a4276"))
    c.drawPath(rrect(330, 900, 750, 1400, 90), P("#d8425f")); c.drawPath(rrect(372, 930, 708, 1400, 70), P("#2b2740"))                     # gaming chair
    pal(c, "pal", 540, 1390, S, t, on=.35, has=False, legs=False, wear=("phones",), look=(0, .5), lid=.4, mouth="flat", aL=(-90, -120 - 10 * abs(math.sin(t * 13))), aR=(90, -120 - 10 * abs(math.cos(t * 11))))
    c.drawPath(rrect(-80, 1290, 1160, 1350, 14), P("#5b4a86")); c.drawRect(skia.Rect(-80, 1340, 1160, 2400), P("#41346a"))
    for k in range(5): x = 110 + 60 * k + (560 if k > 2 else 0); c.drawPath(rrect(x, 1180, x + 48, 1292, 8), P(["#7dff9a", "#ff9a3a", "#5ce1e6"][k % 3])); c.drawRect(skia.Rect(x, 1210, x + 48, 1250), P("#12101f"))
    c.drawPath(rrect(420, 1262, 660, 1294, 8), P("#12101f"))
    fl = .8 + .1 * math.sin(t * 11); light_map(c, (.34, .32, .52), [(540, 1150, 720, "#8fb0ff", fl), (800, 680, 330, "#ffe2a0", .5)]); glow(c, 540, 1230, 300, "#7fa4ff", .22); c.restore()
    chip(c, "steps today: 14", 540, 390, ramp(t, n, .22), 80)

def porch(c, t, z, cx, open_, y_kw, pair=None, after=None):
    c.save(); cam(c, cx, 890, z, 0, t); c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#ffffff", shader=lin(0, 0, 0, 1300, ["#101a3c", "#2f4378"])))
    c.drawRect(skia.Rect(400, -600, 1700, 1300), P("#a8584a"))
    for j in range(24):
        for k in range(8): c.drawPath(rrect(404 + k * 120 + 60 * (j % 2), -300 + j * 68, 514 + k * 120 + 60 * (j % 2), -240 + j * 68, 5), P("#b8675a"))
    c.drawRect(skia.Rect(-600, FLOOR - 6, 1700, 2600), P("#5f6b8f")); c.drawPath(rrect(400, FLOOR - 20, 1200, FLOOR + 40, 8), P("#8892b5"))
    c.drawPath(rrect(490, 500, 1050, FLOOR, 10), P("#f3ead8"))
    sp = None
    if open_:
        c.drawRect(skia.Rect(520, 530, 1020, FLOOR - 10), P("#ffcf8a")); c.save(); c.clipRect(skia.Rect(520, 530, 1020, FLOOR - 10)); sp = pair(c); c.restore()
    else:
        c.drawPath(rrect(520, 530, 1020, FLOOR - 10, 6), P("#2f7f78")); c.drawPath(rrect(590, 600, 950, 850, 8), P("#ffdf9a")); c.drawCircle(570, 960, 20, P("#e0b34a"))
        for sg, w in ((-1, 700), (1, 840)): c.drawCircle(w, 760, 62, P("#7a4a3a", .75)); c.drawPath(rrect(w - 70, 810, w + 70, 850, 20), P("#7a4a3a", .75))   # the two of them, behind the glass
        heart(c, 770, 668, .5, .9)
    c.drawPath(rrect(560, FLOOR + 4, 980, FLOOR + 36, 8), P("#c94f5c"))
    pal(c, "you", 225, FLOOR + 20, S, t, on=0, **y_kw)
    m = seen(c, (770, 760), (225, 900)); lam = [(*m[0], 820 * z, "#ffd9a0", .85), (*m[1], 420 * z, "#9fb8ff", .35)]
    if sp: lam.append((*sp, 560 * z, "#ffe2a0", .9))
    light_map(c, (.40, .41, .60), lam)
    if sp: glow(c, *m_inv(c.getTotalMatrix(), sp), 230, GLOW, .3)
    rng = np.random.default_rng(8)
    for k in range(60): x, y0, v = rng.uniform(-150, 400), rng.uniform(0, 1500), rng.uniform(1000, 1500); y = (y0 + v * t) % 1500 - 100; c.drawLine(x, y, x - 5, y + 44, P("#cfe4ff", .45, sw=4))
    c.restore()

def ep7_7(c, t, L, lines, end):
    b = at(L, "brain") - .1; kn = abs(math.sin(t * 11)) if t < b else 0
    porch(c, t, 1.0 + .05 * ramp(t, L["s0"], 2), 540, False, dict(look=(.9, -.1), mouth="slack" if t < b else "o", aL=(-120, -95) if t < b else (60, -170), aR=(190 + 18 * kn, -265) if t < b else (150, -170), brow=1 if t > b else 0))
    bubble(c, "can I have it back?", 480, 400, ramp(t, b, .22), 80, side=1)

def ep7_8(c, t, L, lines, end):
    w = at(L, "we'll") - .06; tk = .3 + .5 * abs(math.sin(t * 15)) if t > w and t < L["w"][-1][2] else 0
    def pair(c):
        sp = pal(c, "pal", 650, FLOOR, .86, t, on=1, has=True, look=(-.9, 0), mouth="smile", talk=tk, tilt=6, aL=(-130, -110), aR=(130, -200), cellkw=dict(mood="happy", look=(-.6, 0)))
        date(c, 895, FLOOR, .84, t, look=(-.9, 0), talk=tk, tilt=-6, aL=(-120, -200), aR=(110, -110)); return sp
    porch(c, t, 1.02 + .10 * back(ramp(t, w, .3)), 570, True, dict(look=(.9, 0), mouth="slack", aL=(-60, -170), aR=(110, -170)), pair)
    bubble(c, "WE'LL think about it", 560, 400, ramp(t, w, .22), 82, side=-1, fill=GLOW)

def ep7_9(c, t, L, lines, end):
    f, g = at(L, "fight"), at(L, "you", -.12)
    if t < g - .1:
        k = ramp(t, f - .15, .18)
        c.save(); cam(c, 540, 890, 1.02 + .08 * back(k), 1.3 * max(0, 1 - abs(t - f) / .4), t); stage(c, "#3a1430", "#6d2440", floor=FLOOR)
        sp = pal(c, "pal", 290 - 20 * k, FLOOR, S, t, on=1, has=True, look=(-.9 if k else .6, 0), mouth="frown", brow=-1, tilt=-5 * k, aL=(-60, -170), aR=(60, -170), cellkw=dict(mood="shock"))
        date(c, 800 + 20 * k, FLOOR, S, t, look=(.9 if k else -.6, 0), mouth="frown", brow=-1, tilt=5 * k, aL=(-50, -180), aR=(50, -180))
        light_map(c, (.46, .40, .54), [(*sp, 640, "#ffe2a0", .9), (540, 700, 700, "#ff6a6a", .5 * k)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 290, GLOW, .3)
        if k > 0:
            c.save(); c.translate(540, 620); s = back(k) * 1.9; c.rotate(5 * math.sin(t * 25)); c.scale(s, s)
            for sg in (-1, 1): c.save(); c.translate(sg * 13, 0); c.rotate(sg * 9); c.clipPath(poly([(0, -90), (-14, -30), (12, 0), (-12, 30), (0, 90), (sg * 120, 90), (sg * 120, -90)]), doAntiAlias=True); c.drawPath(smooth(HEART, corners={0, 3}), P("#ff3b5c")); c.restore()
            c.restore()
        c.restore(); return
    duo(c, t, "pal", g, "you", z=(lerp(540, 450, ease(ramp(t, g + .2, .5))), 870, 1.03 + .16 * ease(ramp(t, g + .2, .5))), bg=("#2b3a6a", "#4a6296"),
        y_kw=dict(aL=(-150, -90 - 220 * back(ramp(t, g + .42, .3))), aR=(150, -90 - 220 * back(ramp(t, g + .42, .3))), look=(.2, -.4), mouth="grin" if t > g + .42 else None, cellkw=dict(mood="done", wear=("case", "hat"))), p_kw=dict(aL=(-138, -85), aR=(138, -85), mouth="frown", look=(-.8, .3)))

PLAN = (("1. talk", "yelled"), ("2. say sorry", "posted it"), ("3. go to sleep", "4 AM"))
def ep7_10(c, t, L, lines, end):
    p = at(L, "perfect"); t0 = L["s0"] + .15
    c.save(); cam(c, 540, 880, 1.0 + .05 * ramp(t, L["s0"], 2), 0, t); stage(c, "#dfe6ea", "#c2ced6", floor=1330)
    c.save(); c.translate(0, -110)
    c.drawPath(rrect(110, 470, 970, 960, 14), P("#7a879a")); c.drawPath(rrect(130, 490, 950, 940, 8), P("#ffffff"))
    text(c, "THE PLAN", 540, 575, 80, "#e5383b")
    for k, (a, b) in enumerate(PLAN):
        if t > t0 + k * .32: text(c, a, 190, 680 + k * 92, 68, "#22305a", align="l"); q = back(ramp(t, t0 + k * .32, .2)); c.save(); c.translate(860, 658 + k * 92); c.scale(q, q); c.drawLine(-24, 0, -6, 20, P("#1a9d5a", sw=13)); c.drawLine(-6, 20, 28, -24, P("#1a9d5a", sw=13)); c.restore()
    c.restore()
    sp = pal(c, "you", 270, 1560, S, t, on=1, has=True, look=(.8, -.2), talk=.25 + .5 * abs(math.sin(t * 15)), brow=.5, aL=(-120, -110), aR=(150, -330 + 20 * math.sin(t * 6)), hold=(1, lambda c, x, y: c.drawLine(x, y, x + 60, y - 170, P("#8a5630", sw=11))), cellkw=dict(mood="awake", wear=("tie",)))
    pal(c, "pal", 810, 1560, S, t, on=0, look=(-.5, -.6), mouth="slack", tilt=4 * math.sin(t * 5), aL=(-130, -110), aR=(130, -110))
    light_map(c, (.60, .60, .70), [(*sp, 620, "#ffe2a0", .85), (540, 700, 800, "#ffffff", .5)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 270, GLOW, .25); c.restore()

def ep7_11(c, t, L, lines, end):
    o = at(L, "opposite"); t0 = L["s0"] + .1
    c.save(); cam(c, 540, 880, 1.05 + .08 * back(ramp(t, o, .3)), .8 * max(0, 1 - abs(t - o) / .3), t); stage(c, "#5a1c2c", "#8a2f3c", floor=1330)
    c.save(); c.translate(0, -110)
    c.drawPath(rrect(110, 470, 970, 960, 14), P("#7a879a")); c.drawPath(rrect(130, 490, 950, 940, 8), P("#ffffff"))
    text(c, "THE PLAN", 540, 575, 80, "#e5383b")
    for k, (a, b) in enumerate(PLAN):
        y = 680 + k * 92; w = text(c, a, 180, y, 56, "#9aa3bd", align="l"); q = ramp(t, t0 + k * .24, .15)
        if q > 0: c.drawLine(174, y - 18, 174 + (w + 12) * q, y - 18, P("#e5383b", sw=10)); text(c, b, 900, y, 66, "#e5383b", align="r", a=q)
    c.restore()
    sp = pal(c, "pal", 330, 1560, S, t, on=0, look=(.8, -.2), mouth="grin", tilt=6, aL=(-160, -300 + 20 * math.sin(t * 9)), aR=(130, -190))
    date(c, 790, 1560, S, t, mouth="grin", look=(-.8, -.2), tilt=-6, aL=(-120, -190), aR=(160, -320 - 20 * math.sin(t * 9)))
    light_map(c, (.62, .54, .62), [(540, 700, 900, "#ffe9d8", .6), (540, 1200, 600, "#ffb0cf", .4)]); hearts(c, t, 560, 1080, 8, 130, 330); c.restore()

def ep7_12(c, t, L, lines, end):
    if t > end - .62: movies(c, t - end, 1.0 + .2 * (1 - ease(ramp(t, end - .62, .45)))); return
    s_, w = at(L, "send"), at(L, "we") - .08
    def draw(c):
        k = back(ramp(t, s_, .25))
        if k > 0: c.save(); c.translate(690, 700); c.scale(k, k); minivid(c, 0, 0, 400, 400); c.restore()
        if s_ + .6 < t < w: dots(c, 290, 1060, t)
        phone_msg(c, "WE loved it", 460, 1070, ramp(t, w, .22), size=76)
        if t > w + .35: heart(c, 760, 1050, .8 * back(ramp(t, w + .35, .25)), 1, "#ff3b5c")
    c.save(); cam(c, 540, 960, 1.0 + .03 * ramp(t, L["s0"], 2.5), 0, t); bigchat(c, t, draw, "bestie + 1", ("#a03a6a", "#4a1c42", "#1a0d24")); c.restore()


# ================================================================ episode 8: returning a gift with no receipt
CASH, GRAN = "#8d6bff", "#e58fb0"
CTR = 1290                                                                  # the counter top
def goose(c, x, y, s=1.0, lit=0.0, t=0.0):
    """The gift: a goose, standing, wearing a lampshade. Origin at its feet."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in (-14, 16): c.drawLine(k, -34, k, -4, P("#ff9a3a", sw=8)); c.drawPath(rrect(k - 18, -9, k + 12, 0, 4), P("#ff9a3a"))
    c.drawPath(smooth([(-46, -92), (-10, -110), (40, -100), (84, -122), (66, -56), (20, -28), (-36, -40)], corners={3}), P("#ffffff", shader=lin(0, -120, 0, -28, ["#ffffff", "#c9d3e6"])))
    c.drawPath(smooth([(0, -82), (44, -88), (58, -66), (22, -54)]), P("#dde4f1"))
    q = skia.Path(); q.moveTo(-26, -80); q.quadTo(-58, -130, -30, -176); c.drawPath(q, P("#ffffff", sw=30))
    c.drawPath(poly([(-46, -184), (-92, -170), (-46, -162)]), P("#ff9a3a")); c.drawCircle(-38, -178, 5.5, P("#171127"))
    c.drawPath(poly([(-62, -262), (6, -262), (36, -192), (-92, -192)]), P("#ffd45e" if lit else "#e0a44a")); c.drawRect(skia.Rect(-90, -202, 34, -191), P("#b9733a"))
    for k in range(4): c.drawLine(-46 + k * 14, -258, -64 + k * 24, -204, P("#b9733a", .5, sw=4))
    c.restore()

def tag(c, x, y, s_, rot=-6):
    c.save(); c.translate(x, y); c.rotate(rot); c.drawPath(rrect(-62, -26, 62, 26, 6), P("#ffffff")); text(c, s_, 0, 11, 32, "#e5383b"); c.restore()

RY, RP, RC = 205, 545, 890                                                   # you, your friend, the cashier
def returns(c, t, who, z=1.0, cx=540, cy=890, y=None, p=None, k=None, t_hop=None, to=None, gran=0.0, hide=False, shake=0, num=84, gx=722, wob=0.0):
    """The returns desk. who has the cell; hide puts it inside the lampshade; gran is how far your grandma has come up behind you."""
    s = .96; fl = 1430
    c.save(); cam(c, cx, cy, z, shake, t); stage(c, "#24506b", "#4d8ba0", floor=1500)
    for j in range(3):                                                         # shelves of other people's gifts
        yy = 690 + j * 190; c.drawRect(skia.Rect(-120, yy, 1200, yy + 18), P("#1c3d52"))
        for q in range(9): h = 60 + 28 * ((q * 5 + j * 3) % 4); xx = -100 + q * 145; c.drawPath(rrect(xx, yy - h, xx + 104, yy, 7), P(["#d9637a", "#e0a44a", "#6bb58a", "#8a7ad0"][(q + 2 * j) % 4], .75)); c.drawRect(skia.Rect(xx + 44, yy - h, xx + 60, yy), P("#ffffff", .55))
    if z < 1.4: c.drawPath(rrect(735, 520, 1045, 650, 14), P("#12101f")); text(c, "RETURNS", 890, 580, 52, "#ff8a8a"); text(c, f"now serving {num}", 890, 628, 32, "#ffffff")
    if gran > 0:
        g = back(gran); pal(c, "pal", 375, 1085 + 700 * (1 - min(1.06, g)), .80, t, on=.8, bug=False, base=GRAN, wear=("bun", "grey", "specs"), look=(0, .1), mouth="smile", lid=.05, legs=False, aL=(-90, -150), aR=(90, -150))
    owner = who; air = None
    dy, dp = (RY, fl - 518 * s), (RP, fl - 473 * s); D = {"you": dy, "pal": dp}
    if t_hop:
        air = hop(t, t_hop, D[who], D[to], .42, 150); owner = None if air else (to if t > t_hop + .42 else who)
    sp = {}
    for w, x, kw in (("you", RY, y), ("pal", RP, p)):
        has = owner == w and not hide
        d = dict(on=1.0 if has else 0.0, has=has, legs=False, look=(.8, 0), mouth="smile" if has else "slack", aL=(-105, -120), aR=(105, -120)); d.update(kw or {})
        sp[w] = pal(c, w, x, fl, s, t, **d)
    d = dict(on=.7, has=False, bug=False, base=CASH, look=(-.9, 0), mouth="flat", lid=.42, legs=False, aL=(-105, -120), aR=(105, -120)); d.update(k or {})
    pal(c, "you", RC, fl, s, t, **d)
    c.drawPath(rrect(RC - 62, 1196, RC + 62, 1240, 8), P("#ffffff")); text(c, "GARY", RC, 1230, 32, "#4a3a86")
    c.drawPath(rrect(-300, CTR, 1400, CTR + 60, 16), P("#e8d3b0")); c.drawRect(skia.Rect(-300, CTR + 46, 1400, 2600), P("#b07a4a", shader=lin(0, CTR, 0, 1800, ["#c48d58", "#7a4d2c"])))
    c.save(); c.translate(gx, CTR + 8); c.rotate(wob); goose(c, 0, 0, 1.0, 1.0 if hide else 0.0, t); tag(c, 34, -64, "?"); c.restore()
    if hide: cell(c, gx - 28, CTR - 236, .62, t, mood="shock", look=(math.sin(t * 3), -.1))
    m = c.getTotalMatrix(); lamp = None
    if air: q = m.mapPoints([skia.Point(air[0], air[1])])[0]; lamp = (q.x(), q.y())
    elif hide: lamp = seen(c, (gx - 28, CTR - 230))[0]
    elif owner: lamp = sp[owner]
    lamps = [(*seen(c, (890, 700))[0], 640 * z, "#ffeccb", .55)]
    if lamp: lamps.append((*lamp, 640 * z, "#ffe2a0", .95))
    if gran > 0: lamps.append((*seen(c, (375, 740))[0], 460 * z, "#ffd9e6", .7 * min(1, gran)))
    light_map(c, (.50, .49, .62), lamps)
    if lamp: glow(c, *m_inv(m, lamp), 280, GLOW, .32)
    if air: cell(c, air[0], air[1], 1.0, t, mood="shock", rot=air[2], squash=air[3])
    c.restore()

def yap(t, a, b): return .25 + .55 * abs(math.sin(t * 15)) if a < t < b else 0

def ep8_1(c, t, L, lines, end):
    n = at(L, "no"); returns(c, t, "you", 1.0 + .03 * ramp(t, 0, n) + .05 * back(ramp(t, n, .3)), y=dict(mouth="grin", aR=(165, -195 + 8 * math.sin(t * 6)), cellkw=dict(mood="tired", look=(.8, .2))), p=dict(look=(.7, .4)), wob=3 * math.sin(t * 5))

def ep8_2(c, t, L, lines, end):
    o, tk = at(L, "one"), at(L, "talk") - .1; o2 = at(L, "only")
    returns(c, t, "you", 1.42, 385, 960, y=dict(look=(.5, -.6 if t < o2 else 0), mouth="smile", talk=yap(t, o2, tk + .35), aL=(-105, -120), aR=(120, -200)), p=dict(look=(-.6, .3), mouth="slack", tilt=-6))
    if t > o2: chip(c, "TALKING", 285, 400, ramp(t, o2, .2), 70); chip(c, "DECORATION", 775, 400, ramp(t, tk - .25, .2), 58, "#9fb0d8")

def ep8_3(c, t, L, lines, end):
    w = at(L, "it") - .06
    returns(c, t, "you", 1.05 + .06 * ramp(t, L["s0"], 2), 520, 890, y=dict(mouth="grin", brow=.5, talk=yap(t, w, L["w"][-1][2]), aR=(165, -240), cellkw=dict(mood="awake", wear=("tie",), look=(.8, 0))), p=dict(look=(-.7, 0)))
    bubble(c, "it was a gift.", 390, 420, ramp(t, w, .22), 92, side=1, fill=GLOW)

def ep8_4(c, t, L, lines, end):
    w = at(L, "what's") - .06; r = at(L, "wrong")
    returns(c, t, "you", 1.12 + .06 * back(ramp(t, r, .3)), 560, 910, y=dict(mouth="smile" if t < r else "o", brow=0 if t < r else 1, lid=.06 if t < r else 0, cellkw=dict(mood="awake" if t < r else "shock", wear=("tie",), look=(.8, 0))), p=dict(look=(.8, .3)), k=dict(look=(-.9, .4), talk=yap(t, w, L["w"][-1][2]), aL=(-150, -190)))
    bubble(c, "what's wrong with it?", 600, 420, ramp(t, w, .22), 78, side=-1)

def ep8_5(c, t, L, lines, end):
    pa, j = at(L, "panics"), at(L, "jumps", -.05)
    returns(c, t, "you", 1.40, 375, 950, t_hop=j, to="pal", shake=.7 if pa < t < j else 0,
            y=dict(on=1 - ramp(t, j, .22), mouth="o" if t < j else "slack", brow=1 if t < j else 0, look=(0, -.8) if t < j else (.7, 0), flip_lid=max(0, 1 - abs(t - j) / .3), cellkw=dict(mood="shock", look=(math.sin(t * 22), 0))),
            p=dict(on=clamp(back(ramp(t, j + .42, .3)), 0, 1), look=(-.5, 0) if t < j + .4 else (.8, -.3), mouth="slack" if t < j + .42 else "o", lid=None if t < j + .42 else 0, brow=0 if t < j + .42 else 1, flip_lid=max(0, 1 - abs(t - j - .42) / .3), sq=.09 * kick(t, j + .42), cellkw=dict(mood="shock")))

def ep8_6(c, t, L, lines, end):
    n, w = at(L, "nothing") - .06, at(L, "we") - .06
    returns(c, t, "pal", 1.08 + .07 * back(ramp(t, w, .3)), 600, 900, y=dict(look=(.9, -.1), mouth="slack" if t < w else "frown"), p=dict(look=(.8, 0), mouth="grin", talk=yap(t, n, L["w"][-1][2]), aR=(140, -150) if t < w else (190, -200), aL=(-110, -200), cellkw=dict(mood="happy", look=(.8, 0))), k=dict(lid=.42 if t < w else .1, brow=0 if t < w else .9))
    if t < w: bubble(c, "nothing!", 560, 420, ramp(t, n, .2), 96, side=1, fill=GLOW)
    else: bubble(c, "we LOVE it!", 560, 420, ramp(t, w, .2), 104, side=1, fill=GLOW)

def ep8_7(c, t, L, lines, end):
    w = at(L, "who") - .06
    returns(c, t, "pal", 1.42 + .10 * ease(ramp(t, w, 1.0)), 760, 960, p=dict(look=(.8, 0), mouth="smile" if t < w else "o", brow=0 if t < w else 1, cellkw=dict(mood="happy" if t < w else "shock", look=(.8, 0))), k=dict(look=(-.8, 0), lid=.5, tilt=-5, lean=-.7, brow=-.6, talk=yap(t, w, L["w"][-1][2]), aL=(-125, -190)))
    bubble(c, "who gave it to you?", 600, 400, ramp(t, w, .22), 80, side=-1)

def ep8_8(c, t, L, lines, end):
    p_ = at(L, "point") - .12; k = back(ramp(t, p_, .22)); tip = lambda sg: (lambda c, x, y: c.drawLine(x, y, x + sg * 46, y, P("#ffc9a8" if sg > 0 else "#a8e8dc", sw=17)))
    returns(c, t, None, 1.28 + .08 * k, 400, 950, hide=True, shake=1.0 * max(0, 1 - abs(t - p_ - .05) / .25),
            y=dict(look=(.2, -.2) if t < p_ else (1, 0), mouth="slack" if t < p_ else "o", lid=.3 if t < p_ else 0, brow=1 if t > p_ else 0, aR=(100, -120 - 95 * k), hold=(1, tip(1)) if t > p_ else None),
            p=dict(look=(-.2, -.2) if t < p_ else (-1, 0), mouth="slack" if t < p_ else "o", lid=.3 if t < p_ else 0, brow=1 if t > p_ else 0, aL=(-100, -120 - 75 * k), hold=(-1, tip(-1)) if t > p_ else None))

def ep8_9(c, t, L, lines, end):
    g, b = at(L, "grandma") - .15, at(L, "behind")
    returns(c, t, None, 1.12 + .10 * ease(ramp(t, g, .9)), 440, 870, hide=True, gran=ramp(t, g, .4),
            y=dict(look=(.8, 0) if t < b else (.9, -.7), mouth="slack" if t < b else "o", lid=.3 if t < b else 0, brow=0 if t < b else 1), p=dict(look=(.8, 0) if t < b else (-.9, -.7), mouth="slack" if t < b else "o", lid=.3 if t < b else 0, brow=0 if t < b else 1))

def ep8_10(c, t, L, lines, end):
    w = at(L, "came") - .1; s_ = at(L, "second")
    returns(c, t, "you", 1.12 + .06 * back(ramp(t, s_, .3)), 440, 870, gran=1.0, y=dict(look=(.9, -.5), mouth="grin", talk=yap(t, w, L["w"][-1][2]), aL=(-150, -230 + 16 * math.sin(t * 8)), cellkw=dict(mood="shock", wear=("tie",), look=(.8, -.4))), p=dict(look=(-.8, 0), mouth="slack" if t < s_ else "frown"), k=dict(lid=.1, brow=.9, mouth="flat"))
    bubble(c, "we want ANOTHER one!", 520, 330, ramp(t, w, .22), 78, side=1, fill=GLOW)

def ep8_11(c, t, L, lines, end):
    e_ = at(L, "each"); g = at(L, "goose") - .08
    for w, y0, kw, bg, x in (("you", 0, dict(look=(.8, -.1)), ("#2b2257", "#5a3f86"), 330), ("pal", 850, dict(look=(-.8, -.1)), ("#123a45", "#1f6070"), 750)):
        on = t > (g if w == "you" else g + .28)
        c.save(); c.clipRect(skia.Rect(0, y0, 1080, y0 + 850 if y0 == 0 else 1920)); c.translate(0, y0 + (60 if y0 == 0 else -80))
        stage(c, *bg, floor=760)
        sg = 1 if w == "you" else -1; lx = 540 + sg * 230
        pal(c, w, x, 960 if w == "you" else 900, S, t, on=0, legs=False, mouth="slack", lid=.42, aL=(-110, -90), aR=(110, -90), **kw)
        c.drawPath(rrect(lx - 150, 700, lx + 150, 726, 8), P("#b9793f")); c.drawLine(lx, 720, lx, 1000, P("#8f5a2d", sw=26))
        goose(c, lx + 12, 702, 1.45, 1.0 if on else 0.0, t)
        px, py = seen(c, (lx - 25, 390))[0]
        light_map(c, (.34, .33, .52), [(px, py, 760, "#ffe2a0", 1.0)] if on else [(px, py, 500, "#8fa8e0", .35)])
        if on: glow(c, lx - 25, 390, 300, GLOW, .42)
        c.restore()
    c.drawRect(skia.Rect(0, 842, 1080, 858), P("#ffffff"))

def ep8_12(c, t, L, lines, end):
    if t > end - .62: returns(c, t, "you", 1.0 + .2 * (1 - ease(ramp(t, end - .62, .45))), y=dict(mouth="grin", aR=(165, -195 + 8 * math.sin((t - end) * 6)), cellkw=dict(mood="tired", look=(.8, .2))), p=dict(look=(.7, .4)), wob=3 * math.sin((t - end) * 5)); return
    s_, w = at(L, "send"), at(L, "trying") - .1
    c.save(); cam(c, 540, 890, 1.0 + .05 * ramp(t, L["s0"], 3), 0, t); stage(c, "#0f1838", "#2a3a70", floor=FLOOR)
    c.drawRect(skia.Rect(-100, 540, 1200, FLOOR), P("#6d4258")); c.drawPath(rrect(330, 640, 750, FLOOR, 8), P("#2a1a2c")); c.drawPath(rrect(352, 662, 728, FLOOR, 6), P("#46608f")); c.drawLine(540, 662, 540, FLOOR, P("#2a1a2c", sw=14))
    for k in range(10): c.drawPath(poly([(-80 + k * 130, 540), (50 + k * 130, 540), (50 + k * 130, 632), (-80 + k * 130, 632)]), P("#e5525f" if k % 2 else "#ffffff"))
    c.save(); c.translate(540, 760); c.rotate(-3); c.drawPath(rrect(-150, -62, 150, 62, 8), P("#ffffff")); text(c, "CLOSED", 0, 2, 66, "#e5383b"); text(c, "opens 9 AM", 0, 44, 36, "#22305a"); c.restore()
    gz = lambda c, x, y: goose(c, x + 8, y + 22, .95, 1.0, t)
    pal(c, "you", 270, FLOOR, S, t, on=0, look=(.6, -.5), mouth="slack" if t < w else "grin", aL=(-120, -90), aR=(125, -120), hold=(1, gz))
    pal(c, "pal", 815, FLOOR, S, t, on=0, look=(-.6, -.5), mouth="slack" if t < w else "grin", aL=(-140, -110), aR=(135, -90), hold=(-1, gz))
    a, b = seen(c, (410, 960), (660, 960)); light_map(c, (.44, .44, .66), [(*a, 520, "#ffe2a0", .8), (*b, 520, "#ffe2a0", .8)]); glow(c, 390, 960, 170, GLOW, .3); glow(c, 640, 960, 170, GLOW, .3); c.restore()
    if t < w: chip(c, "send it to the other goose", 540, 400, ramp(t, s_, .22), 62)
    else: chip(c, "ATTEMPT 2", 540, 400, ramp(t, w, .22), 92)


# ================================================================ episode 9: no plans for New Year's Eve
def fireworks(c, t, spots, a=1.0):
    """Far-off fireworks. spots: (x, y, size, colour, phase)."""
    for x, y, r, col_, ph in spots:
        u = (t * .75 + ph) % 1.0; k = 1 - (1 - u) ** 3; f = a * (1 - u) ** .8
        if u < .08: glow(c, x, y, r * 1.6, col_, .5 * a)
        for j in range(16):
            q = j / 16 * TAU; x1, y1 = x + r * k * math.cos(q), y + r * k * math.sin(q) + 40 * u * u
            x0, y0 = x + r * k * .62 * math.cos(q), y + r * k * .62 * math.sin(q) + 25 * u * u
            c.drawLine(x0, y0, x1, y1, P(col_, f, sw=6)); c.drawCircle(x1, y1, 6, P("#ffffff", f))

def hotdog(c, x, y, s=1.0, rot=0.0, part=0):
    """part 0 is a whole one, -1 the left half, 1 the right half."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if part: c.clipRect(skia.Rect(-200, -100, 0, 100) if part < 0 else skia.Rect(0, -100, 200, 100))
    c.drawPath(rrect(-112, -34, 112, 40, 36), P("#d99a4e")); c.drawPath(rrect(-134, -26, 134, 20, 23), P("#c8452f", shader=lin(0, -26, 0, 20, ["#e8694a", "#a8321f"])))
    c.drawPath(rrect(-110, 4, 110, 44, 20), P("#eeb566"))
    q = skia.Path(); q.moveTo(-108, -6)
    for k in range(8): q.quadTo(-95 + k * 27, -24 if k % 2 else 12, -81 + k * 27, -6)
    c.drawPath(q, P("#ffd93b", sw=8)); c.restore()

SKY9 = [(180, 640, 120, "#ff5d8f", .1), (900, 600, 140, "#5ce1e6", .55), (520, 700, 90, "#ffd45e", .8)]
FANCY = ("party", "bow")
def street(c, t, z=1.0, cx=540, cy=890, spin=0.0, sign="PARTY?", y=None, p=None, who="you"):
    """All dressed up on the pavement, under a signpost that does not know either."""
    c.save(); cam(c, cx, cy, z, 0, t); stage(c, "#0e1236", "#3a2f74", floor=FLOOR - 40)
    for k in range(13):                                                        # the city, where the parties are
        h = 210 + 150 * ((k * 7) % 5) / 4; x = -160 + k * 112; c.drawRect(skia.Rect(x, 1250 - h, x + 104, 1250), P("#1d1a4a"))
        for j in range(int(h // 52)):
            for q in range(3):
                if (k * 3 + j * 5 + q * 7) % 4: c.drawRect(skia.Rect(x + 14 + q * 28, 1268 - h + j * 52, x + 30 + q * 28, 1290 - h + j * 52), P("#ffd98a", .55))
    c.drawRect(skia.Rect(-600, 1250, 1700, 2600), P("#4a4a78")); c.drawRect(skia.Rect(-600, 1360, 1700, 1384), P("#7d7da8")); c.drawRect(skia.Rect(-600, 1384, 1700, 2600), P("#26264a"))
    c.drawPath(rrect(526, 500, 554, 1300, 8), P("#b7bdd6"))
    k = math.cos(spin); c.save(); c.translate(540, 552); c.scale(k if abs(k) > .06 else .06, 1)
    c.drawPath(poly([(-190, -52), (150, -52), (214, 0), (150, 52), (-190, 52)]), P("#2fa36b")); c.drawPath(poly([(-178, -40), (145, -40), (196, 0), (145, 40), (-178, 40)]), P("#ffffff", sw=5))
    if k > 0: z_ = min(68, 68 * 300 / fonts("Bricolage-800", 68).measureText(sign)); text(c, sign, -10, z_ * .35, z_, "#ffffff")
    c.restore()
    sp = {}
    for w, x, kw in (("you", 290, y), ("pal", 790, p)):
        has = w == who; d = dict(on=1.0 if has else 0.0, has=has, wear=FANCY, look=(.6 if w == "you" else -.6, -.7), mouth="flat" if has else "slack"); d.update(kw or {})
        sp[w] = pal(c, w, x, FLOOR + 20, .96, t, **d)
    light_map(c, (.46, .44, .66), [(*sp[who], 680 * z, "#ffe2a0", .95), (*seen(c, (540, 540))[0], 420 * z, "#e9f0ff", .6)])
    glow(c, *m_inv(c.getTotalMatrix(), sp[who]), 290, GLOW, .3); c.restore()

def ep9_1(c, t, L, lines, end):
    n = at(L, "no") if t >= 0 else 1
    street(c, t, 1.0 + .03 * ramp(t, 0, n) + .05 * back(ramp(t, n, .3)), spin=t * 5.5, y=dict(aR=(130, -95 + 4 * math.sin(t * 5)), cellkw=dict(mood="tired", look=(.6, -.4))), p=dict(tilt=4 * math.sin(t * 2)))

MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
def ep9_2(c, t, L, lines, end):
    y_ = at(L, "year"); u = ramp(t, L["s0"], y_ - L["s0"]); k = min(11, int(u * 11.99)); hit = t > y_ - .02
    c.save(); cam(c, 540, 860, 1.0 + .08 * back(ramp(t, y_, .3)), 1.0 * max(0, 1 - abs(t - y_) / .3), t); close_cell(c, t)
    f = (u * 12) % 1
    c.save(); c.translate(540, 600); c.rotate(-3)
    c.drawPath(rrect(-210, -190, 210, 190, 18), P("#ffffff")); c.drawPath(rrect(-210, -190, 210, -100, 18), P("#e5383b")); text(c, "2026", 0, -122, 62)
    text(c, MONTHS[k], 0, 40 if not hit else 10, 150, "#22305a"); 
    if hit: text(c, "31", 0, 150, 150, "#e5383b")
    elif f > .4: c.save(); c.translate(0, -100); c.rotate(-40 * (f - .4)); c.translate(-260 * (f - .4), -160 * (f - .4)); c.drawRect(skia.Rect(-206, 0, 206, 280), P("#ffffff", 1 - f)); c.restore()
    c.restore()
    cell(c, 540, 1130 + 8 * math.sin(t * 3), 3.6, t, mood="done" if not hit else "shock", look=(0, -.9), rot=-8 if not hit else 0)
    if not hit:
        for j in range(3): v = (t * .7 + j / 3) % 1; text(c, "z", 750 + 90 * v, 1040 - 190 * v, 60 + 50 * v, "#ffffff", 1 - v)
    c.restore()

def ep9_3(c, t, L, lines, end):
    g, w = at(L, "group"), at(L, "what") - .1
    def draw(c):
        c.drawPath(rrect(400, 480, 680, 530, 25), P("#dfe2ee")); text(c, "Dec 31, 8:02 PM", 540, 516, 32, "#6b7088", font="Inter-700")
        phone_msg(c, "what are we", 610, 660, ramp(t, w, .22), mine=True, size=80); phone_msg(c, "doing??", 672, 830, ramp(t, at(L, "doing") - .06, .22), mine=True, size=94)
        if t > at(L, "doing") + .25:
            for k in range(3): dots(c, 280, 1000 + k * 125, t + k * .3)
    c.save(); cam(c, 540, 900, 1.0 + .05 * ramp(t, L["s0"], 2.5), 0, t); bigchat(c, t, draw, "the group chat (9)", ("#2f6f9a", "#173a5e", "#0b1a30")); c.restore()

NINE = ["#e8578f", "#8d6bff", "#4f9dff", "#f2b134", "#5fc46b", "#e5624b", "#3fc6cf", "#b98055", "#c7cbe0"]
def nine(c, t, L, up, talk, lit, look=None, z=1.0):
    c.save(); cam(c, 540, 900, z, 0, t); c.drawRect(skia.Rect(-600, -600, 1700, 2600), P("#141230"))
    for k in range(9):
        u = up(k)
        if u <= 0: continue
        x, y = 210 + 330 * (k % 3), 595 + 312 * (k // 3); q = back(u)
        c.save(); c.translate(x, y); c.scale(q, q); c.clipPath(rrect(-154, -146, 154, 146, 34), doAntiAlias=True)
        c.drawRect(skia.Rect(-160, -160, 160, 160), P(mix(NINE[k], "#141230", .62)))
        pal(c, "you" if k % 2 else "pal", 0, 222, .58, t + k * 1.7, on=0, base=NINE[k], legs=False, look=look(k) if look else (0, 0), mouth="slack", talk=talk(k), tilt=5 * math.sin(t * 2 + k), aL=(-100, -100), aR=(100, -100))
        c.restore()
    light_map(c, (lit, lit, min(1, lit + .08)), []); c.restore()

def ep9_4(c, t, L, lines, end):
    w, e_ = at(L, "i'm") - .06, L["w"][-1][2]
    nine(c, t, L, lambda k: ramp(t, L["s0"] + .05 + k * .13, .22), lambda k: yap(t + k * .013, w, e_), .92, z=1.0 + .04 * back(ramp(t, w, .3)))
    bubble(c, "I'm down for whatever", 540, 330, ramp(t, w, .22), 84, side=1)

def ep9_5(c, t, L, lines, end):
    w = at(L, "whatever") - .06
    nine(c, t, L, lambda k: 1, lambda k: 0, lerp(.92, .55, ramp(t, L["s0"], .3)), look=lambda k: (.9 * (1 if math.sin(t * 2.2 + k * 2) > 0 else -1), 0), z=1.04)
    chip(c, "whatevers found: 0", 540, 345, ramp(t, w, .22), 82)

def ep9_6(c, t, L, lines, end):
    p_, e_, s_ = at(L, "party"), at(L, "eighty") - .08, at(L, "stand") - .08; beat = .5 + .5 * math.sin(t * 13)
    c.save(); cam(c, 540, 890, 1.0 + .04 * ramp(t, L["s0"], 3) + .05 * back(ramp(t, e_, .3)), .8 * max(0, 1 - abs(t - e_) / .3), t); stage(c, "#241038", "#4a1f5c", floor=FLOOR)
    for j in range(14):
        for k in range(12): c.drawPath(rrect(-120 + k * 120 + 60 * (j % 2), 340 + j * 68, -10 + k * 120 + 60 * (j % 2), 400 + j * 68, 5), P("#5a2a6e", .5))
    c.drawPath(rrect(600, 690, 1010, FLOOR, 12), P("#170a24")); c.drawRect(skia.Rect(626, 716, 984, FLOOR), P(mix("#ff4f87", "#7a5cff", beat)))
    c.drawPath(rrect(150, 330, 930, 672, 24), P("#12081f")); c.drawPath(rrect(162, 342, 918, 660, 18), P("#ff5d8f", .6 + .4 * beat, sw=8)); text(c, "NYE PARTY", 540, 450, 100, "#ffffff")
    k = back(ramp(t, e_, .22))
    if k > 0: c.save(); c.translate(540, 540); c.scale(k, k); text(c, "ENTRY $80", 0, 20, 92, GLOW); c.restore()
    if t > s_: text(c, "chairs not included", 540, 632, 50, "#ff9ec4", ramp(t, s_, .15))
    pal(c, "pal", 815, FLOOR, 1.02, t, on=.5, bug=False, base="#4a4668", wear=("shades",), mouth="flat", aL=(-60, -165), aR=(60, -165), tilt=-3)
    after = t > e_
    sp = pal(c, "you", 190, FLOOR + 30, .82, t, on=1, has=True, wear=FANCY, look=(.8, -.7), mouth="smile" if not after else "o", brow=1 if after else 0, lid=0 if after else None, cellkw=dict(mood="awake" if not after else "shock", look=(.8, -.5)))
    pal(c, "pal", 465, FLOOR + 30, .82, t, on=0, wear=FANCY, look=(.6, -.7), tilt=-5)
    for x in (610, 1010): c.drawPath(rrect(x - 9, 1130, x + 9, FLOOR + 50, 6), P("#e0b34a")); c.drawCircle(x, 1124, 17, P("#e0b34a"))
    q = skia.Path(); q.moveTo(610, 1140); q.quadTo(810, 1240, 1010, 1140); c.drawPath(q, P("#d1293d", sw=20))
    light_map(c, (.50, .42, .62), [(*sp, 560, "#ffe2a0", .9), (800, 950, 620, "#ff8ac0", .5 + .3 * beat), (540, 500, 620, "#ffffff", .7)]); glow(c, *m_inv(c.getTotalMatrix(), sp), 240, GLOW, .3); c.restore()

def gas(c, t, z=1.0, cx=540, cy=890, y=None, p=None, who="pal", mid=None, sky=0.0, shake=0):
    """The only place open. mid draws in front of them."""
    c.save(); cam(c, cx, cy, z, shake, t); stage(c, "#0a1230", "#24386a", floor=FLOOR - 30)
    if sky: fireworks(c, t, [(170, 330, 170, "#ff5d8f", .0), (880, 300, 190, "#5ce1e6", .4), (520, 260, 150, "#ffd45e", .7)], sky)
    c.drawPath(rrect(-80, 640, 1160, FLOOR - 30, 8), P("#33507a")); c.drawRect(skia.Rect(-40, 760, 1120, 1130), P("#cfeaf2"))
    for k in range(3): c.drawRect(skia.Rect(-40, 860 + k * 110, 1120, 870 + k * 110), P("#7d9fb5"))
    for k in range(26): h = 40 + 18 * (k * 7 % 3); r = k % 3; c.drawPath(rrect(-30 + (k // 3) * 132 + r * 34, 860 + r * 110 - h, 8 + (k // 3) * 132 + r * 34, 860 + r * 110, 6), P(["#d9637a", "#e0a44a", "#6bb58a", "#8a7ad0"][k % 4]))
    for x in (-10, 1090): c.drawRect(skia.Rect(x - 20, 560, x + 20, FLOOR), P("#dfe5f2"))
    c.drawPath(rrect(-120, 440, 1200, 580, 10), P("#f4f6ff")); c.drawRect(skia.Rect(-120, 552, 1200, 580), P("#e5383b")); text(c, "GAS  &  HOT DOGS", 540, 530, 82, "#22305a")
    c.drawPath(rrect(462, 830, 618, FLOOR + 6, 14), P("#e5383b")); c.drawPath(rrect(482, 856, 598, 930, 8), P("#12101f")); text(c, "$$$", 540, 908, 44, GLOW)
    q = skia.Path(); q.moveTo(618, 960); q.cubicTo(690, 1000, 660, 1210, 618, 1190); c.drawPath(q, P("#12101f", sw=12))
    sp = {}
    for w, x, kw in (("you", LX - 40, y), ("pal", RX + 40, p)):
        has = w == who; d = dict(on=1.0 if has else 0.0, has=has, wear=FANCY, mouth="flat" if has else "slack", look=(.4 if w == "you" else -.4, .2)); d.update(kw or {})
        sp[w] = pal(c, w, x, FLOOR + 20, 1.0, t, **d)
    if mid: mid(c)
    m = seen(c, (540, 620), (540, 1000)); light_map(c, (.50, .52, .70), [(*sp[who], 640 * z, "#ffe2a0", .9), (*m[0], 700 * z, "#e6f4ff", .55), (*m[1], 420 * z, "#ffffff", .35)])
    glow(c, *m_inv(c.getTotalMatrix(), sp[who]), 270, GLOW, .3); c.restore()

def ep9_7(c, t, L, lines, end):
    b = at(L, "best") - .1; k = back(ramp(t, b, .3)); up = -120 - 150 * k
    gas(c, t, 1.0 + .06 * ease(ramp(t, L["s0"], 2.6)), y=dict(aR=(118, -120), aL=(-120, up), mouth="slack" if t < b else "smile"), p=dict(aR=(138, up), aL=(-138, -120), mouth="flat" if t < b else "grin", cellkw=dict(mood="tired" if t < b else "happy", look=(-.4, .4))))
    if t < b + 99: chip(c, "11:00 PM", 540, 360, ramp(t, L["s0"] + .05, .2), 92)

def ep9_8(c, t, L, lines, end):
    s_ = at(L, "split"); k = back(ramp(t, s_, .25)); d = 50 + 82 * k
    def mid(c):
        if k <= 0: hotdog(c, 540, 1040 + 3 * math.sin(t * 20), 1.25)
        else: hotdog(c, 540 - 82 * k, 1040, 1.25, -14 * k, -1); hotdog(c, 540 + 82 * k, 1040, 1.25, 14 * k, 1)
        for sg, col_ in ((-1, YOU), (1, PAL)): c.drawCircle(540 + sg * (132 + 72 * k), 1052, 25, P(mix(col_, "#ffffff", .3)))
    x = 268 - 132 - 72 * k
    gas(c, t, 1.16 + .06 * back(ramp(t, s_, .3)), 540, 860, y=dict(aR=(x, -270), look=(.7, .8), mouth="o" if k <= 0 else "grin"), p=dict(aL=(-x, -270), look=(-.7, .8), mouth="o" if k <= 0 else "grin", cellkw=dict(mood="happy", look=(-.6, .9))), mid=mid, sky=1.0, shake=.8 * max(0, 1 - abs(t - s_) / .2))
    chip(c, "12:00 AM", 540, 300, ramp(t, L["s0"] + .05, .2), 92)

def ep9_9(c, t, L, lines, end):
    w = at(L, "wish"); out = ramp(t, w + .1, .15)
    c.save(); cam(c, 540, 880, 1.0 + .08 * ease(ramp(t, L["s0"], 1.8)), 0, t); close_cell(c, t, ("#3a3f92", "#1b2060", "#0b0e30"))
    fireworks(c, t, [(190, 470, 170, "#ff5d8f", .2), (890, 500, 170, "#5ce1e6", .6)], .5)
    cell(c, 540, 860 + 8 * math.sin(t * 3), 4.2, t, mood="happy", look=(0, .9), wear=())
    hotdog(c, 540, 1290, 1.7); c.drawPath(rrect(529, 1130, 551, 1262, 6), P("#5ce1e6"))
    for k in range(3): c.drawLine(529, 1160 + k * 36, 551, 1146 + k * 36, P("#ffffff", sw=6))
    if out < 1:
        f = (1 - out) * (1 + .12 * math.sin(t * 31)); glow(c, 540, 1100, 190, GLOW, .6 * (1 - out)); c.drawPath(smooth([(540, 1068 - 30 * f), (558, 1106), (540, 1128), (522, 1106)], corners={0}), P("#ffb13b", 1 - out))
    else:
        for j in range(3): v = clamp((t - w - .2 - j * .12) / .9); c.drawCircle(540 + 26 * math.sin(v * 7 + j), 1110 - 170 * v, 14 + 22 * v, P("#ffffff", .4 * (1 - v)))
    c.restore()

def ep9_10(c, t, L, lines, end):
    s_ = at(L, "second") - .1; u = ease(ramp(t, L["s0"] + .1, max(.4, s_ - L["s0"]))); y = lerp(150, 640, u) + 10 * math.sin(t * 3)
    c.save(); cam(c, 540, 880, 1.0 + .07 * back(ramp(t, s_, .3)), 0, t); close_cell(c, t, ("#3a3f92", "#1b2060", "#0b0e30"))
    for j in range(14): a = j / 14 * TAU + t * .35; c.drawPath(poly([(540, y), (540 + 1500 * math.cos(a), y + 1500 * math.sin(a)), (540 + 1500 * math.cos(a + .2), y + 1500 * math.sin(a + .2))]), P("#ffd45e", .20 * u))
    glow(c, 540, y, 420, GLOW, .5)
    for sg in (-1, 1):
        f = 12 * math.sin(t * 9); c.save(); c.translate(540 + sg * 165, y - 10); c.scale(sg, 1); c.rotate(-f)
        c.drawPath(smooth([(0, 20), (40, -60), (130, -100), (118, -40), (100, -8), (60, 30)], corners={0, 2}), P("#ffffff")); c.restore()
    c.drawOval(skia.Rect(470, y - 124, 610, y - 88), P(GLOW, sw=11)); hotdog(c, 540, y, 1.7)
    cell(c, 540, 1190 + 8 * math.sin(t * 3), 3.4, t, mood="awake" if t < s_ else "happy", look=(0, -1)); c.restore()

def ep9_11(c, t, L, lines, end):
    s_, d = at(L, "send"), at(L, "ask")
    def draw(c):
        k = back(ramp(t, s_, .25))
        if k > 0: c.save(); c.translate(690, 690); c.scale(k, k); minivid(c, 0, 0, 400, 400); c.restore()
        phone_msg(c, "what are we doing", 595, 1010, ramp(t, d, .22), mine=True, size=58)
        if t > d + .6: dots(c, 290, 1180, t)
    c.save(); cam(c, 540, 960, 1.0 + .03 * ramp(t, L["s0"], 2.5), 0, t); bigchat(c, t, draw); c.restore()

def ep9_12(c, t, L, lines, end):
    if t > end - .62: ep9_1(c, t - end, L, lines, end); return
    w = at(L, "i'm") - .06
    street(c, t, 1.24 + .06 * back(ramp(t, w, .3)), 610, 930, sign="WHATEVER", y=dict(on=0, has=False, look=(.9, 0), mouth="slack" if t < w + .7 else "frown"), who="pal",
           p=dict(look=(-.2, .8) if t < w else (-.9, -.1), mouth="smile", talk=yap(t, w, L["w"][-1][2]), aL=(-128, -170), hold=(-1, a_phone()), cellkw=dict(mood="happy", look=(-.6, 0))))
    bubble(c, "I'm down for whatever", 560, 285, ramp(t, w, .22), 82, side=-1, fill=GLOW)
