"""One Brain Cell (Dec 22 2026): two best friends with glass heads and one glowing, overworked brain cell between them.

The cell is the light: every frame is drawn fully lit, then multiplied by a light map made of the cell's glow plus the
scene's own practical (a phone, a candle, a sign), so whoever has the cell lights up and the other one goes dark. No
blur filters, only gradients, so a frame takes well under a tenth of a second and an episode renders in about a minute.

    python braincell.py ep1 at 0 3.5 ...    frames at those times -> out/braincell/ep1_at.png (contact sheet)
    python braincell.py ep1                 the video -> out/braincell/ep1.mp4
"""
import json, math, os, re, subprocess, sys
for _k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_k, "1")   # 0.5 GB less per worker
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import skia
import common
from toon2d import smooth, poly, ellipse, rrect, lin, radial, col, mix, xf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "braincell")
W, H, FPS, SR = 1080, 1920, 30, common.SR
YOU, PAL, CELL, GLOW = "#ff6a2b", "#25b8a6", "#ffb3c7", "#ffd45e"
NIGHT = "#1b1636"
TAU = 2 * math.pi


# ------------------------------------------------------------------ motion
def clamp(u, a=0.0, b=1.0): return max(a, min(b, u))
def lerp(a, b, u): return a + (b - a) * u
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u, s=1.9): u = clamp(u) - 1; return u * u * ((s + 1) * u + s) + 1
def ramp(t, t0, d): return clamp((t - t0) / d)
def spring(t, t0, f=3.2, k=6.0):
    """0 before t0, then settles at 1 with a wobble."""
    return 0.0 if t < t0 else 1 - math.exp(-k * (t - t0)) * math.cos(TAU * f * (t - t0))
def kick(t, t0, f=4.0, k=7.0):
    """A one-off jolt at t0 that dies away."""
    return 0.0 if t < t0 else math.exp(-k * (t - t0)) * math.sin(TAU * f * (t - t0))


# ------------------------------------------------------------------ paint
def P(c, a=1.0, sw=None, shader=None, mode=None):
    p = skia.Paint(AntiAlias=True, Color4f=col(c, a))
    if sw:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(sw)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if shader is not None: p.setShader(shader)
    if mode is not None: p.setBlendMode(mode)
    return p

def glow(c, x, y, r, color, a):
    c.drawCircle(x, y, r, P("#ffffff", shader=radial(x, y, r, [(color, a), (color, a * 0.32), (color, 0)], [0, 0.4, 1]),
                            mode=skia.BlendMode.kPlus))

def fonts(name, size, _c={}):
    k = (name, size)
    if k not in _c: _c[k] = common.font(name, size)
    return _c[k]

def text(c, s, x, y, size, color="#ffffff", a=1.0, font="Bricolage-800", align="c"):
    f = fonts(font, size)
    w = f.measureText(s)
    c.drawString(s, x - (w / 2 if align == "c" else w if align == "r" else 0), y, f, P(color, a))
    return w


# ------------------------------------------------------------------ the brain cell
def cell(c, x, y, s=1.0, t=0.0, mood="tired", look=(0, 0), wear=(), squash=0.0, rot=0.0):
    """The brain cell: a pink blob with wiggly dendrites, bags under its eyes and no days off."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s * (1 + squash), s * (1 - squash))
    for k in range(7):                                                      # dendrites
        a = k / 7 * TAU + 0.35 + 0.10 * math.sin(t * 2.2 + k)
        L = 30 + 7 * math.sin(t * 3.1 + k * 1.9)
        x0, y0 = 30 * math.cos(a), 28 * math.sin(a)
        b = a + 0.35 * math.sin(t * 4 + k * 2.3)
        x1, y1 = x0 + L * math.cos(b), y0 + L * math.sin(b)
        q = skia.Path(); q.moveTo(x0, y0); q.quadTo(x0 + L * .6 * math.cos(a), y0 + L * .6 * math.sin(a), x1, y1)
        c.drawPath(q, P("#ff93b0", sw=11)); c.drawCircle(x1, y1, 7.5, P("#ffc9d8"))
    body = ellipse(0, 0, 44 + 1.5 * math.sin(t * 3), 41 - 1.5 * math.sin(t * 3))
    c.drawPath(body, P(CELL, shader=radial(-13, -16, 66, [("#ffeef3", 1), (CELL, 1), ("#f07f9f", 1)], [0, .5, 1])))
    lid = {"tired": .5, "awake": 0.0, "shock": -.2, "done": .72, "happy": .1}[mood]
    blink = 1.0 if (t * 0.41) % 1 > 0.965 else 0.0
    for sg in (-1, 1):
        ex = sg * 15
        c.drawCircle(ex, -3, 12.5 if mood != "shock" else 15, P("#ffffff"))
        c.drawCircle(ex + 4.5 * look[0], -3 + 4.5 * look[1], 6 if mood != "shock" else 4, P("#231a33"))
        L_ = max(lid, blink)
        if L_ > 0:
            c.save(); c.clipPath(ellipse(ex, -3, 13.2, 13.2), doAntiAlias=True)
            c.drawRect(skia.Rect(ex - 15, -18, ex + 15, -17 + 28 * L_), P("#f79ab3")); c.restore()
        if mood in ("tired", "done"):
            q = skia.Path(); q.moveTo(ex - 10, 14); q.quadTo(ex, 20, ex + 10, 14); c.drawPath(q, P("#d9648a", sw=3.4))
    q = skia.Path()
    if mood == "shock": c.drawOval(skia.Rect(-6, 19, 6, 33), P("#7a2145"))
    else:
        b = {"happy": 9, "awake": 3, "tired": -3, "done": -6}[mood]
        q.moveTo(-9, 25); q.quadTo(0, 25 + b, 9, 25); c.drawPath(q, P("#7a2145", sw=4))
    if "scarf" in wear:
        c.drawPath(rrect(-41, 30, 41, 49, 9), P("#4f7cff")); c.drawPath(poly([(18, 44), (36, 44), (33, 84), (16, 80)]), P("#3c62d8"))
    if "hat" in wear:
        c.drawPath(smooth([(-38, -31), (-30, -66), (0, -78), (30, -66), (38, -31)], corners={0, 4}), P("#4f7cff"))
        c.drawPath(rrect(-43, -41, 43, -25, 8), P("#dfe7ff")); c.drawCircle(0, -80, 10, P("#dfe7ff"))
    if "case" in wear:
        c.drawPath(rrect(46, 24, 96, 62, 6), P("#8a5630")); c.drawPath(rrect(62, 14, 80, 26, 5), P("#5b371d", sw=5))
        c.drawRect(skia.Rect(46, 40, 96, 45), P("#5b371d"))
    if "tie" in wear:
        c.drawPath(poly([(-6, 38), (6, 38), (9, 66), (0, 76), (-9, 66)]), P("#4f7cff"))
    c.restore()


# ------------------------------------------------------------------ the friends
def limb(c, x0, y0, x1, y1, bend, color, w=30):
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    d = math.hypot(x1 - x0, y1 - y0) or 1
    q = skia.Path(); q.moveTo(x0, y0)
    q.quadTo(mx - (y1 - y0) / d * bend, my + (x1 - x0) / d * bend, x1, y1)
    c.drawPath(q, P(color, sw=w))

def fly(c, x, y, t):
    fx, fy = x + 74 * math.sin(t * 2.3), y + 34 * math.sin(t * 3.7 + 1)
    fl = 9 * abs(math.sin(t * 60))
    c.drawOval(skia.Rect(fx - 13, fy - 6 - fl, fx - 1, fy + 1), P("#ffffff", .55))
    c.drawOval(skia.Rect(fx + 1, fy - 6 - fl, fx + 13, fy + 1), P("#ffffff", .55))
    c.drawOval(skia.Rect(fx - 7, fy - 5, fx + 7, fy + 6), P("#0d0a18"))

def pal(c, who, x, y, s=1.0, t=0.0, on=1.0, has=False, look=(0, 0), mouth="flat", aL=(-120, -120), aR=(120, -120), lean=0.0,
        tilt=0.0, sq=0.0, brow=0.0, bug=True, lid=None, wear=(), flip_lid=0.0, legs=True, cellkw=None, hold=None, talk=0.0, base=None):
    """One friend, origin at the feet. on: 1 = the lights are on upstairs, 0 = nobody home. has: draw the cell inside.
    aL/aR are hand positions in local units. Returns the cell's spot in world units (for the light map)."""
    you = who == "you"
    base = base or (YOU if you else PAL)
    dark = mix(base, "#1a1030", .42)
    bh, bw = (250, 92) if you else (205, 118)                               # tall and thin, or short and wide
    slump = (1 - on)
    c.save(); c.translate(x, y); c.scale(s * (1 + sq * .6), s * (1 - sq))
    c.drawOval(skia.Rect(-150, -16, 150, 22), P("#000000", .30))
    if legs:
        for sg in (-1, 1):
            limb(c, sg * 38, -78, sg * 44, -14, 0, dark, 32); c.drawPath(rrect(sg * 48 - 38, -26, sg * 48 + 38, 4, 14), P("#f4efe6"))
    c.save(); c.translate(0, -60); c.rotate(lean * 7 + slump * 1.5 * math.sin(t * 1.3))
    shy = -bh + 52
    for sg, h in ((-1, aL), (1, aR)):                                        # far part of the arms sits behind the body
        limb(c, sg * (bw - 20), shy, h[0], h[1] + 60, sg * 26, dark, 31)
    body = smooth([(-bw * .72, -bh), (bw * .72, -bh), (bw, -bh * .55), (bw * 1.04, -18), (bw * .7, 8), (-bw * .7, 8), (-bw * 1.04, -18), (-bw, -bh * .55)])
    c.drawPath(body, P(base, shader=lin(-bw, 0, bw, 0, [mix(base, "#ffffff", .20), base, mix(base, "#1a1030", .22)])))
    if you:                                                                  # a hoodie pocket and strings
        c.drawPath(rrect(-52, -100, 52, -46, 20), P(mix(base, "#1a1030", .20)))
        for sg in (-1, 1): c.drawLine(sg * 17, -bh + 12, sg * 20, -bh + 72 + 4 * math.sin(t * 2 + sg), P("#fff2e6", sw=6))
    else:                                                                    # stripes
        c.save(); c.clipPath(body, doAntiAlias=True)
        for k in range(3): c.drawRect(skia.Rect(-150, -160 + k * 52, 150, -138 + k * 52), P("#e9fff9", .85))
        c.restore()
    # ---- the head
    hy = -bh - 148 + 26 * slump
    c.save(); c.translate(0, -bh); c.rotate(tilt + slump * (7 if you else -8)); c.translate(0, bh)
    c.drawPath(rrect(-84, -bh - 16 + 6 * slump, 84, -bh + 20 + 6 * slump, 15), P("#cfd4e6", shader=lin(-84, 0, 84, 0, ["#f3f5ff", "#a9b0cc"])))
    R = 160
    dome = ellipse(0, hy, R, R * .98) if you else rrect(-168, hy - 142, 168, hy + 150, 92)
    c.drawPath(dome, P("#ffffff", shader=radial(-40, hy - 50, 230, [("#cfe0ff", .16), ("#aebfff", .22), ("#e8f0ff", .42)], [0, .72, 1])))
    if on > .05: c.drawPath(dome, P("#ffffff", shader=radial(0, hy - 50, 210, [("#fff0b8", .62 * on), ("#ffd45e", .20 * on), ("#ffd45e", 0)], [0, .5, 1])))
    if not has and bug: 
        c.save(); c.clipPath(dome, doAntiAlias=True); fly(c, 0, hy - 76, t + (0 if you else 5)); c.restore()
    if has: cell(c, 0, hy - 70 + 5 * math.sin(t * 2.4), 1.02, t, **(cellkw or {}))
    # face on the front of the glass
    ink = "#171127"
    lid_ = lid if lid is not None else lerp(.42, .06, on)
    bl = 1.0 if ((t + (0 if you else 1.3)) * .31) % 1 > .965 else 0.0
    for sg in (-1, 1):
        ex, ey = sg * 50, hy + 30
        c.drawOval(skia.Rect(ex - 32, ey - 35, ex + 32, ey + 35), P("#ffffff"))
        drift = slump * (sg * 11, 7 * sg)[0], slump * 8 * sg                # nobody home: the eyes wander apart
        px, py = ex + 13 * look[0] * on + drift[0] + 9 * look[0] * slump, ey + 14 * look[1] + drift[1]
        c.drawCircle(px, py, 14.5, P(ink)); c.drawCircle(px - 5, py - 5, 4.6, P("#ffffff"))
        L_ = max(lid_, bl)
        if L_ > 0:
            c.save(); c.clipPath(ellipse(ex, ey, 33, 36), doAntiAlias=True)
            c.drawRect(skia.Rect(ex - 36, ey - 40, ex + 36, ey - 37 + 72 * L_), P(mix(base, "#ffffff", .28))); c.restore()
        by = ey - 52 - 14 * max(0, brow)
        c.drawLine(ex - 24, by + sg * brow * -7 * (1 if brow < 0 else .2), ex + 24, by + sg * brow * 7 * (1 if brow < 0 else .2), P(ink, sw=9))
    my = hy + 88
    if talk > 0: mouth = "talk"
    q = skia.Path()
    if mouth == "talk": c.drawPath(ellipse(0, my, 17, 4 + 17 * talk), P("#5c1530")); 
    elif mouth == "smile": q.moveTo(-28, my - 6); q.quadTo(0, my + 24, 28, my - 6); c.drawPath(q, P(ink, sw=9))
    elif mouth == "grin":
        q = smooth([(-38, my - 10), (38, my - 10), (24, my + 24), (-24, my + 24)], corners={0, 1}); c.drawPath(q, P("#5c1530"))
        c.drawRect(skia.Rect(-31, my - 9, 31, my), P("#ffffff"))
    elif mouth == "frown": q.moveTo(-24, my + 10); q.quadTo(0, my - 14, 24, my + 10); c.drawPath(q, P(ink, sw=9))
    elif mouth == "o": c.drawOval(skia.Rect(-15, my - 15, 15, my + 19), P("#5c1530"))
    elif mouth == "slack":
        c.drawPath(smooth([(-19, my - 6), (19, my - 9), (15, my + 17), (-12, my + 19)]), P("#5c1530"))
        c.drawPath(ellipse(3, my + 13, 11, 7), P("#ff7d92"))
        dl = 16 + 12 * (0.5 + 0.5 * math.sin(t * 1.7)); c.drawLine(15, my + 12, 15, my + 12 + dl, P("#bfe6ff", .9, sw=6))
    else: c.drawLine(-18, my, 18, my, P(ink, sw=9))
    # glass highlights, rim, and the lid on top
    c.drawPath(dome, P("#ffffff", .75, sw=6))
    q = skia.Path(); q.addArc(skia.Rect(-R + 26, hy - R + 26, R - 26, hy + R - 26), 196, 52); c.drawPath(q, P("#ffffff", .8, sw=13))
    top = hy - (R * .98 if you else 142)
    c.save(); c.translate(-44, top + 4); c.rotate(-105 * flip_lid)
    c.drawPath(rrect(0, -16, 88, 9, 9), P("#cfd4e6")); c.drawCircle(44, -20, 10, P("#eef1ff")); c.restore()
    if "party" in wear:
        c.drawPath(poly([(-46, top - 8), (46, top - 8), (0, top - 126)]), P("#ff4f87" if you else "#7a5cff"))
        for k in range(3): c.drawLine(-36 + k * 11, top - 30 - k * 27, 36 - k * 11, top - 18 - k * 27, P("#ffe27a", sw=8))
        c.drawCircle(0, top - 128, 14, P("#ffe27a"))
    if "sleuth" in wear:                                                       # a detective's deerstalker
        c.drawPath(smooth([(-96, top + 18), (-80, top - 40), (-30, top - 78), (30, top - 78), (80, top - 40), (96, top + 18)], corners={0, 5}), P("#a77b4a"))
        for k in (-1, 0, 1): c.drawLine(k * 38, top - 66 + 10 * abs(k), k * 50, top + 14, P("#7c5630", sw=6))
        c.drawPath(rrect(-140, top + 6, 140, top + 28, 11), P("#8b6239")); c.drawCircle(0, top - 80, 11, P("#7c5630"))
    if "santa" in wear:
        c.drawPath(smooth([(-84, top + 6), (-50, top - 70), (30, top - 104), (112, top - 40), (66, top - 46), (84, top + 6)], corners={0, 3, 5}), P("#e5383b"))
        c.drawPath(rrect(-96, top - 6, 96, top + 26, 16), P("#ffffff")); c.drawCircle(114, top - 34, 20, P("#ffffff"))
    if "cap" in wear:                                                          # a shower cap
        c.drawPath(smooth([(-122, top + 20), (-140, top - 36), (-84, top - 92), (0, top - 108), (84, top - 92), (140, top - 36), (122, top + 20)], corners={0, 6}), P("#ff9ec4"))
        for k in range(7): c.drawCircle(-84 + k * 28, top - 44 + 22 * (k % 2) - 14 * (k in (2, 4)), 9, P("#ffffff", .85))
        for k in range(9): c.drawCircle(-124 + k * 31, top + 20, 16, P("#ffd0e2"))
    if "night" in wear:                                                        # a sleeping cap
        c.drawPath(smooth([(-92, top + 14), (-60, top - 62), (20, top - 98), (150, top - 10), (74, top - 34), (92, top + 14)], corners={0, 3, 5}), P("#5b6ee0"))
        c.drawPath(rrect(-102, top, 102, top + 32, 16), P("#dfe7ff")); c.drawCircle(152, top + 4, 19, P("#dfe7ff"))
    if "bun" in wear:                                                          # somebody's aunt, somebody's grandma
        h_ = "#e9e6f2" if "grey" in wear else "#6b3a2a"
        c.drawCircle(0, top - 50, 46, P(h_)); c.drawPath(smooth([(-132, top + 66), (-104, top + 4), (0, top - 24), (104, top + 4), (132, top + 66), (0, top + 26)], corners={0, 4}), P(h_))
    if "specs" in wear:
        for sg in (-1, 1): c.drawCircle(sg * 50, hy + 30, 45, P("#3a2140", sw=8))
        c.drawLine(-7, hy + 24, 7, hy + 24, P("#3a2140", sw=8))
    if "bow" in wear:                                                          # dressed up
        for sg in (-1, 1): c.drawPath(poly([(0, -bh + 30), (sg * 50, -bh + 4), (sg * 50, -bh + 58)]), P("#ff4f87" if you else "#7a5cff"))
        c.drawCircle(0, -bh + 31, 13, P("#ffe27a"))
    if "shades" in wear:
        for sg in (-1, 1): c.drawPath(rrect(sg * 50 - 46, hy - 4, sg * 50 + 46, hy + 60, 18), P("#0d0a18"))
        c.drawLine(-20, hy + 14, 20, hy + 14, P("#0d0a18", sw=13))
    if "phones" in wear:
        q = skia.Path(); q.addArc(skia.Rect(-R - 14, hy - R - 20, R + 14, hy + R), 188, 164); c.drawPath(q, P("#2b2740", sw=20))
        for sg in (-1, 1): c.drawPath(rrect(sg * (R + 6) - 24, hy - 26, sg * (R + 6) + 24, hy + 66, 20), P("#ff4b4b"))
    m = c.getTotalMatrix()
    spot = m.mapPoints([skia.Point(0, hy - 60)])[0]
    c.restore()
    for sg, h in ((-1, aL), (1, aR)):                                        # hands in front
        if hold and hold[0] == sg: hold[1](c, h[0], h[1] + 60)
        c.drawCircle(h[0], h[1] + 60, 25, P(mix(base, "#ffffff", .30)))
    c.restore(); c.restore()
    return spot.x(), spot.y()


# ------------------------------------------------------------------ light
def light_map(c, ambient, lamps):
    """Multiply everything drawn so far by an ambient colour plus lamps (x, y, radius, colour, strength)."""
    c.save(); c.resetMatrix()
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kMultiply)
    c.saveLayer(None, p); c.clear(col(ambient))
    for x, y, r, color, a in lamps:
        if a > 0: glow(c, x, y, r, color, min(1.0, a))
    c.restore(); c.restore()

def stage(c, top, bottom, floor=1330, spot=None):
    c.drawRect(skia.Rect(-600, -600, W + 600, H + 600), P("#ffffff", shader=lin(0, 0, 0, floor, [top, bottom])))
    c.drawRect(skia.Rect(-600, floor, W + 600, H + 600), P("#ffffff", shader=lin(0, floor, 0, H, [mix(bottom, "#ffffff", .10), mix(top, "#000000", .25)])))

def cam(c, x, y, z, shake=0.0, t=0.0):
    c.translate(W / 2 + shake * 9 * math.sin(t * 61), H / 2 + shake * 9 * math.sin(t * 53 + 1)); c.scale(z, z); c.translate(-x, -y)

def bubble(c, s, x, y, u, size=50, side=1, fill="#ffffff", ink="#1b1636"):
    if u <= 0: return
    w = fonts("Bricolage-700", size).measureText(s)
    c.save(); c.translate(x, y); k = back(u); c.scale(k, k)
    c.drawPath(rrect(-w / 2 - 34, -size * .95, w / 2 + 34, size * .75, 34), P(fill))
    c.drawPath(poly([(side * -40, size * .6), (side * -4, size * .6), (side * -52, size * 1.35)]), P(fill))
    text(c, s, 0, size * .28, size, ink, font="Bricolage-700"); c.restore()


# ------------------------------------------------------------------ captions
def caption(c, line, t, key, y=1525):
    """Two or three words at a time, on the word. The key word takes the cell's yellow."""
    ch = next((h for h in line["chunks"] if h[0][1] - .04 <= t < h[-1][3]), None)
    if not ch: return
    s = " ".join(w[0] for w in ch)
    size = 92
    f = fonts("Bricolage-800", size)
    while f.measureText(s) > 900: size -= 4; f = fonts("Bricolage-800", size)
    k = .86 + .14 * back((t - ch[0][1] + .04) / .14)
    c.save(); c.translate(W / 2, y); c.scale(k, k)
    x = -f.measureText(s) / 2
    for w in ch:
        hot = re.sub(r"[^a-z']", "", w[0].lower()) in key
        c.drawString(w[0], x, 5, f, P("#0c0919", .75, sw=20))
        c.drawString(w[0], x, 0, f, P(GLOW if hot else "#ffffff"))
        x += f.measureText(w[0] + " ")
    c.restore()


# ------------------------------------------------------------------ timeline
def build(ep):
    from braincell_scripts import EPISODES
    E = EPISODES[ep]
    import soundfile as sf
    x, sr = sf.read(os.path.join(OUT, f"{ep}_{E['take']}.wav"))
    ws = json.load(open(os.path.join(OUT, f"{ep}_{E['take']}.json")))
    from scipy.signal import resample_poly
    g = math.gcd(sr, SR); x = resample_poly(x, SR // g, sr // g)
    lines, k = [], 0
    for s in E["lines"]:
        n = len(s.split()); lines.append({"text": s, "w": [[a, w[1], w[2]] for a, w in zip(s.split(), ws[k:k + n])]}); k += n
    assert k <= len(ws) <= k + 1, (k, len(ws))
    if len(ws) > k:                                                        # a stray breath-word after the script: cut it
        x = x[:int((ws[k - 1][2] + .12) * SR)]
    # tighten the air between lines: find each line's real end from the audio
    hop = SR // 100
    env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    th = .035 * np.percentile(env, 95)
    out, pos, shift = [], 0, 0.0
    LEAD = .10
    st = max(0, int((lines[0]["w"][0][1]) * 100))
    while env[st] < th: st += 1
    pos = max(0, st * hop - int(.03 * SR)); shift = -pos / SR + LEAD
    out.append(np.zeros(int(LEAD * SR)))
    for i, L in enumerate(lines):
        for w in L["w"]: w[1] += shift; w[2] += shift
        if i + 1 == len(lines): out.append(x[pos:]); break
        b = int(lines[i + 1]["w"][0][1] * 100) + 12
        lastw = int((L["w"][-1][1] - shift) * 100)
        q = [j for j in range(lastw + 8, min(b, len(env))) if env[j] < th]
        runs, best = [], None                                              # the longest quiet run before the next line
        for j in q:
            if runs and j == runs[-1][1] + 1: runs[-1][1] = j
            else: runs.append([j, j])
        best = max(runs, key=lambda r: r[1] - r[0]) if runs else None
        want = E.get("gap", {}).get(i, .26)
        if best and (best[1] - best[0]) / 100 > want:
            a_ = best[0] * hop + int(want * .6 * SR); b_ = best[1] * hop - int(want * .4 * SR)
            if b_ > a_: out.append(x[pos:a_]); pos = b_; shift -= (b_ - a_) / SR
    v = np.concatenate(out)
    for i, L in enumerate(lines):
        L["t0"] = L["w"][0][1]
        L["s0"] = 0.0 if i == 0 else L["t0"] - .06
    end = lines[-1]["w"][-1][2] + E.get("tail", .9)
    for i, L in enumerate(lines):
        L["s1"] = lines[i + 1]["s0"] if i + 1 < len(lines) else end
        ch, cur = [], []
        for j, w in enumerate(L["w"]):
            cur.append([w[0], w[1], w[2], 0])
            if len(cur) == 3 or w[0][-1] in ",." or sum(len(z[0]) + 1 for z in cur) > 14: ch.append(cur); cur = []
        if cur: ch.append(cur)
        for j, h in enumerate(ch):
            e_ = ch[j + 1][0][1] - .04 if j + 1 < len(ch) else min(L["s1"], h[-1][2] + .5)
            for z in h: z[3] = e_
        L["chunks"] = ch
    v = np.concatenate([v, np.zeros(max(0, int(end * SR) - len(v)))])[:int(end * SR)]
    return E, lines, v, end

def at(L, word, d=0.0):
    """When a word of the line is said."""
    return next(w[1] for w in L["w"] if re.sub(r"[^a-z']", "", w[0].lower()) == word) + d


# ------------------------------------------------------------------ render
def frame(ep, tl, t, surf):
    import braincell_eps
    E, lines, end = tl
    i = next((k for k, L in enumerate(lines) if L["s0"] <= t < L["s1"]), len(lines) - 1)
    c = surf.getCanvas(); c.resetMatrix(); c.clear(col(NIGHT))
    getattr(braincell_eps, f"{ep}_{i + 1}")(c, t, lines[i], lines, end)
    c.resetMatrix()
    # vignette, then the captions on top of the light
    c.drawRect(skia.Rect(0, 0, W, H), P("#000000", shader=radial(W / 2, 880, 1180, [("#000000", 0), ("#000000", 0), ("#05030f", .62)], [0, .5, 1])))
    braincell_eps.over(ep, c, t, i, lines[i], lines, end)

def _chunk(a):
    ep, f0, f1, tl, path = a
    surf = skia.Surface(W, H)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-threads", "1", "-x264-params", "rc-lookahead=10", "-pix_fmt", "yuv420p", "-bf", "0", path], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        frame(ep, tl, f / FPS, surf)
        enc.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    enc.stdin.close(); enc.wait()
    return path

def main():
    ep = sys.argv[1]
    E, lines, v, end = build(ep)
    tl = (E, lines, end)
    if len(sys.argv) > 2 and sys.argv[2] == "at":
        from PIL import Image
        ts = [float(a) for a in sys.argv[3:]] or [(L["s0"] * .35 + L["s1"] * .65) for L in lines]
        surf = skia.Surface(W, H); ims = []
        for t in ts:
            frame(ep, tl, t, surf)
            ims.append(Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]))
        n = min(6, len(ims)); k = 1080 if len(ims) == 1 else 320
        sh = Image.new("RGB", (n * k, math.ceil(len(ims) / n) * k * 16 // 9))
        for j, im in enumerate(ims): sh.paste(im.resize((k, k * 16 // 9)), ((j % n) * k, (j // n) * k * 16 // 9))
        sh.save(os.path.join(OUT, f"{ep}_at.png")); print("lines", [round(L["s0"], 2) for L in lines], "end", round(end, 2)); return
    n = int(end * FPS); N = 4                                          # more ran the laptop out of commit memory (Dec 23)
    cuts = [n * k // N for k in range(N + 1)]
    wav = os.path.join(OUT, f"{ep}.wav")
    import braincell_eps
    common.master_wav(braincell_eps.sound(ep, E, lines, v, end), wav, end)
    jobs = [(ep, cuts[k], cuts[k + 1], tl, os.path.join(OUT, f"{ep}_part{k}.mp4")) for k in range(N)]
    parts, left = [j[4] for j in jobs], jobs
    for go in range(3):                                                    # a chunk that ran out of memory gets another go, alone
        bad = []
        with ProcessPoolExecutor(N if go == 0 else 1) as ex:
            for j, f in [(j, ex.submit(_chunk, j)) for j in left]:
                try: f.result()
                except Exception as e: print("retry", os.path.basename(j[4]), repr(e)[:90]); bad.append(j)
        left = bad
        if not left: break
    assert not left, "render failed"
    lst = os.path.join(OUT, f"{ep}_parts.txt"); open(lst, "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    mp4 = os.path.join(OUT, f"{ep}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", "-shortest", mp4], check=True)
    print(mp4, f"{end:.1f} s, {n} frames, {os.path.getsize(mp4) / 1e6:.1f} MB")

if __name__ == "__main__":
    main()
