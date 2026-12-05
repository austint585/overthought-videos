"""2D cartoon kit (Dec 2 2026). Austin: our MakeHuman people "look like they are out of garys mod"; he wants the look of
@imeatproxy (adult-sitcom 2D: round shapes, thick dark outlines, flat colour with one cel-shadow step, warm motivated
light, painted rooms) but not generated. His reels are AI stills with puppet motion: mouth flaps, blinks, small head
turns, a loop in the window (vidIQ breakdown, research_notes/2026-12-02_Cartoon_Look_And_Voices.md). That is classic
cut-out animation, so this kit draws everything as vector shapes in code with skia and animates the parts.

Pieces:
- smooth(): a closed or open curve through control points (Catmull-Rom to cubic Bezier), corners where marked. Every
  shape is a handful of points, so a pose is a set of numbers.
- Ink: fill, a cel shadow cut automatically from the light direction (the shape minus itself shifted toward the
  light, so the far side darkens), an optional highlight, then the outline. Line width stays the same on screen at
  any camera zoom.
- Mouth: one parametric mouth (open, wide, round) so lip-sync is a curve of numbers, not a drawing per phoneme.

Renders 1080 x 1920 at about 40 ms a frame on the CPU, so a 20 s episode draws in well under a minute.
"""
import math
import numpy as np
import skia

W, H = 1080, 1920
INK = (0.12, 0.08, 0.07)
LIGHT = (-0.75, -0.55)            # direction the light comes FROM (window, upper left)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def col(c, a=1.0):
    if isinstance(c, str):
        c = rgb(c)
    return skia.Color4f(c[0], c[1], c[2], a)


def mix(a, b, t):
    a = rgb(a) if isinstance(a, str) else a
    b = rgb(b) if isinstance(b, str) else b
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade_of(c, k=0.66, warm=(0.90, 0.78, 0.88)):
    """The cel-shadow colour: multiplied toward a cool purple so shadows read as light, not dirt."""
    c = rgb(c) if isinstance(c, str) else c
    return tuple(c[i] * k * warm[i] for i in range(3))


def lift(c, k=0.22):
    c = rgb(c) if isinstance(c, str) else c
    return tuple(c[i] + (1 - c[i]) * k for i in range(3))


# ------------------------------------------------------------------ line boil

# Dec 3 (Austin: "keep improving that 2d animation"). Hand-drawn animation never holds perfectly still: every drawing
# is traced again, so the lines shimmer a little ("boil"). Every point of every shape gets a small offset that is
# fixed for one drawing and changes on twos, cycling through three drawings like a traced hold. The offset comes
# from the shape's place in the draw order and the point's index, so a moving part keeps the same wobble pattern.
BOIL = {"amp": 0.0, "key": 0, "n": 0}


def boil(key, amp):
    """Start a drawing: key picks the tracing (0..2), amp is the wobble in local units."""
    BOIL["key"], BOIL["amp"], BOIL["n"] = key, amp, 0


def _jit(pts):
    a = BOIL["amp"]
    if not a:
        return pts
    BOIL["n"] += 1
    s = BOIL["n"] * 7.31 + BOIL["key"] * 113.7
    out = []
    for i, q in enumerate(pts):
        u = math.sin(s + i * 12.9898) * 43758.5453
        v = math.sin(s * 1.7 + i * 78.233 + 3.1) * 24634.6345
        out.append((q[0] + a * (2 * (u - math.floor(u)) - 1), q[1] + a * (2 * (v - math.floor(v)) - 1)))
    return out


# ------------------------------------------------------------------ paths

def smooth(pts, closed=True, corners=(), t=0.5):
    """Catmull-Rom through pts (list of (x, y)); indices in corners get sharp joins."""
    p = skia.Path()
    n = len(pts)
    if n < 2:
        return p
    P = [np.array(q, float) for q in _jit(pts)]
    p.moveTo(*P[0])
    segs = n if closed else n - 1
    for i in range(segs):
        a, b = P[i], P[(i + 1) % n]
        pa = P[(i - 1) % n] if (closed or i > 0) else a
        pb = P[(i + 2) % n] if (closed or i + 2 < n) else b
        if i in corners:
            pa = a
        if (i + 1) % n in corners:
            pb = b
        c1 = a + (b - pa) * t / 3 * 2
        c2 = b - (pb - a) * t / 3 * 2
        p.cubicTo(c1[0], c1[1], c2[0], c2[1], b[0], b[1])
    if closed:
        p.close()
    return p


def poly(pts, closed=True):
    p = skia.Path()
    pts = _jit(pts)
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def ellipse(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def rrect(x0, y0, x1, y1, r):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
    return p


def moved(path, dx, dy):
    q = skia.Path(path)
    q.offset(dx, dy)
    return q


def xf(path, m):
    q = skia.Path(path)
    q.transform(m)
    return q


def op(a, b, kind):
    return skia.Op(a, b, kind) or skia.Path()


def minus(a, b):
    return op(a, b, skia.PathOp.kDifference_PathOp)


def inter(a, b):
    return op(a, b, skia.PathOp.kIntersect_PathOp)


def union(*ps):
    out = ps[0]
    for q in ps[1:]:
        out = op(out, q, skia.PathOp.kUnion_PathOp)
    return out


# ------------------------------------------------------------------ drawing

class Ink:
    """A canvas wrapper that knows the camera zoom, so outlines stay one width on screen."""

    def __init__(self, canvas, zoom=1.0, lw=6.0):
        self.c = canvas
        self.zoom = zoom
        self.lw = lw

    def w(self, k=1.0):
        return self.lw * k / self.zoom ** 0.85

    def fill(self, path, color, a=1.0, blur=0.0, mode=None, shader=None):
        pt = skia.Paint(AntiAlias=True, Color4f=col(color, a))
        if shader is not None:
            pt.setShader(shader)
        if blur:
            pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur / self.zoom ** 0.5))
        if mode is not None:
            pt.setBlendMode(mode)
        self.c.drawPath(path, pt)

    def line(self, path, k=1.0, color=INK, a=1.0, cap=True):
        pt = skia.Paint(AntiAlias=True, Color4f=col(color, a), Style=skia.Paint.kStroke_Style,
                        StrokeWidth=self.w(k), StrokeJoin=skia.Paint.kRound_Join,
                        StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
        self.c.drawPath(path, pt)

    def part(self, path, color, k=1.0, shade=0.06, light=LIGHT, hi=0.0, sk=0.66, outline=True, line_color=INK):
        """Fill, cel shadow on the side away from the light, optional highlight on the lit side, outline.
        shade and hi are offsets as a fraction of the shape's size. The fill itself is a soft gradient across the
        shape (lighter toward the light, deeper away from it), so flat colour reads as painted volume."""
        b = path.getBounds()
        s = max(b.width(), b.height())
        cx, cy = b.centerX(), b.centerY()
        r = s * 0.6
        self.fill(path, color, shader=lin(cx + light[0] * r, cy + light[1] * r, cx - light[0] * r, cy - light[1] * r,
                                          [lift(color, 0.10), color, shade_of(color, 0.90, (0.97, 0.92, 0.96))],
                                          [0.0, 0.5, 1.0]))
        if shade:
            d = s * shade
            sh = minus(path, moved(path, light[0] * d, light[1] * d))
            self.fill(sh, shade_of(color, sk))
        if hi:
            d = s * hi
            hl = minus(path, moved(path, -light[0] * d, -light[1] * d))
            self.fill(hl, lift(color, 0.28), a=0.8)
        if outline:
            self.line(path, k, line_color)


def surface():
    return skia.Surface(W, H)


def to_array(surf):
    img = surf.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]


def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)],
                                          [col(c).toColor() for c in cols], pos)


def lin_a(x0, y0, x1, y1, cols, pos=None):
    """Like lin but cols are (rgb, alpha) pairs."""
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)],
                                          [col(c, a).toColor() for c, a in cols], pos)


def radial(cx, cy, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [col(c, a).toColor() for c, a in cols], pos)


# ------------------------------------------------------------------ limbs

def ik2(sx, sy, wx, wy, l1, l2, out_sign):
    """Two-bone IK: elbow for a shoulder at (sx, sy) reaching (wx, wy). The elbow goes to the side whose x is
    furthest toward out_sign (arms bend outward). Returns (elbow, wrist); an out-of-reach wrist is pulled in."""
    dx, dy = wx - sx, wy - sy
    d = max(1e-3, min(l1 + l2 - 1.0, math.hypot(dx, dy)))
    a = math.atan2(dy, dx)
    A = math.acos(max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    cands = [(sx + l1 * math.cos(a + s * A), sy + l1 * math.sin(a + s * A)) for s in (1, -1)]
    e = max(cands, key=lambda q: out_sign * q[0] + 0.3 * q[1])
    return e, (sx + d * math.cos(a), sy + d * math.sin(a))


def capsule(p0, p1, w0, w1, bulge=1.0, cap=0.9):
    """A tapered limb from p0 to p1 (half-widths w0, w1) with a muscle bulge a little past the middle."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    wm = (w0 + w1) / 2 * bulge
    mx, my = x0 + dx * 0.42, y0 + dy * 0.42
    return smooth([(x0 + nx * w0, y0 + ny * w0), (mx + nx * wm, my + ny * wm), (x1 + nx * w1, y1 + ny * w1),
                   (x1 + ux * w1 * cap, y1 + uy * w1 * cap), (x1 - nx * w1, y1 - ny * w1),
                   (mx - nx * wm, my - ny * wm), (x0 - nx * w0, y0 - ny * w0), (x0 - ux * w0 * cap, y0 - uy * w0 * cap)])


def back(u, s=1.70158):
    """Ease out with an overshoot: a pose lands a touch past its mark and settles, like a drawn key."""
    u = min(1.0, max(0.0, u)) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


# ------------------------------------------------------------------ face parts

def mouth(ink, cx, cy, w, open_, round_=0.0, smile=0.0, lip="#b8635a", teeth=True, tongue=True, k=0.8):
    """A parametric cartoon mouth. open_ 0 is a closed line, 1 is wide open; round_ pulls the corners in (O/U);
    smile bends the corners up (negative turns them down)."""
    ww = w * (1 - 0.45 * round_)
    hh = w * 0.62 * open_ * (1 + 0.35 * round_)
    if open_ < 0.06:
        p = smooth([(cx - ww / 2, cy - smile * w * 0.12), (cx, cy + smile * w * 0.05 + 2), (cx + ww / 2, cy - smile * w * 0.12)],
                   closed=False)
        ink.line(p, k)
        return
    top = cy - hh * 0.30
    bot = cy + hh * 0.70
    pts = [(cx - ww / 2, cy - smile * w * 0.10), (cx - ww * 0.28, top), (cx + ww * 0.28, top),
           (cx + ww / 2, cy - smile * w * 0.10), (cx + ww * 0.25, bot), (cx - ww * 0.25, bot)]
    p = smooth(pts, corners={0, 3} if round_ < 0.5 else ())
    ink.fill(p, "#3a1418")
    ink.c.save()
    ink.c.clipPath(p, doAntiAlias=True)
    if teeth and open_ > 0.15:
        ink.fill(rrect(cx - ww * 0.42, top - hh * 0.2, cx + ww * 0.42, top + hh * 0.26, 3), "#fbf6ea")
    if tongue and open_ > 0.35:
        ink.fill(ellipse(cx, bot + hh * 0.05, ww * 0.30, hh * 0.32), "#d9636b")
    ink.c.restore()
    ink.line(p, k)


# visemes -> (open, round, wide-scale). Families of the Preston Blair set, enough for a sitcom cut-out.
VIS = {"rest": (0.0, 0.0, 1.0), "mbp": (0.0, 0.0, 0.9), "ah": (0.85, 0.0, 1.0), "ee": (0.35, 0.0, 1.15),
       "oh": (0.7, 0.75, 1.0), "oo": (0.35, 1.0, 1.0), "fv": (0.18, 0.0, 1.0), "l": (0.5, 0.1, 1.0),
       "etc": (0.4, 0.1, 1.0)}


# ------------------------------------------------------------------ grade

_GRAIN = None


def grade(rgb_u8, sat=1.16, contrast=0.10, grain=0.035):
    """Per-frame finish on the RGB array: a touch more saturation, a gentle S-curve, and a fixed paper grain so
    the flat vector fills read as painted (the grain doesn't move, like texture on a cel, not film noise)."""
    global _GRAIN
    x = rgb_u8.astype(np.float32) / 255.0
    lum = x @ np.array([0.299, 0.587, 0.114], np.float32)
    x = lum[..., None] + (x - lum[..., None]) * sat
    x = np.clip(x, 0, 1)
    x = x + contrast * (x - 0.5) * (1 - np.abs(2 * x - 1))
    if _GRAIN is None or _GRAIN.shape[:2] != x.shape[:2]:
        rng = np.random.default_rng(7)
        g = rng.normal(0, 1, (x.shape[0] // 2, x.shape[1] // 2)).astype(np.float32)
        g = np.kron(g, np.ones((2, 2), np.float32))[:x.shape[0], :x.shape[1]]
        _GRAIN = g[..., None]
    x = x * (1 + grain * _GRAIN)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)
