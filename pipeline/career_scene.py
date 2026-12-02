"""Career day classroom (Nov 27, from Austin's @unemployed_corp DM "like this" / "same dialogue pacing"): the
game-cutscene kit's MakeHuman people (cutscene_scene.py) in a code-built classroom, in the look of that reel and
@retirdclub's: full-resolution renders of mid-poly people with crunchy low-resolution textures (nearest-neighbour,
no smoothing), warm window light, and our pixel UI on top.

Run by render_cutscene.py for episodes with "scene": "career_scene.py":
blender -b --factory-startup -P career_scene.py -- timing.json out_dir MODE    (MODE: 'all' or 1-based frames)

Layout (metres): kids at desks face -y toward the teacher at the front (y = -3); the career-day parents stand along
the back wall (y = +3.75) facing the class; the uncle sits at the end of their row on a kid's chair with chips.
Windows on the left wall (x = -4.2) let the low sun in.
"""
import json, math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cutscene_scene as CS        # reads argv (timing.json, out dir, mode) and clears the scene
import cutscene_hair as CH
import bkit as B
import lowpoly_cast as LC
import lowpoly_sets as LS

T, NF, FPS, OUT, MODE = CS.T, CS.NF, CS.FPS, CS.OUT, CS.MODE
scene = B.scene
hexc = CS.hexc
RX, RY, RZ = 4.2, 4.6, 3.1                     # half width, half depth, height of the room

LS.FONT.update({
    "H": "#...##...##...#######...##...##...#", "P": "####.#...##...#####.#....#....#....",
    "N": "#...###..##.#.##..###...##...##...#", "M": "#...###.###.#.##...##...##...##...#",
    "G": ".###.#...##....#.####...##...#.###.", "W": "#...##...##...##.#.##.#.###.###...#",
    "V": "#...##...##...##...##...#.#.#...#..", "!": "..#....#....#....#....#.........#..",
    "B": "####.#...##...#####.#...##...#####.", "&": ".##..#..#..##...##.#.#..#.#..#..##.#",
})


# ------------------------------------------------------------------ texture helpers

def tex_mat(name, arr, rough=0.7, spec=0.35, repeat=False, emit=0.0):
    m = LC.material(name, LC.image(name, np.asarray(arr, np.float32)), emit=emit)
    b = CS._bsdf(m)
    if not emit:
        b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = spec
    if repeat:
        m.node_tree.nodes[m["tex"]].extension = "REPEAT"
    return m


def speck(a, amt, seed):
    r = np.random.default_rng(seed)
    return np.clip(a + r.normal(0, amt, a.shape[:2])[..., None], 0, 255)


def line(a, x0, y0, x1, y1, col, w=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / max(1, n))
        y = round(y0 + (y1 - y0) * i / max(1, n))
        a[max(0, y - w // 2):y + (w + 1) // 2, max(0, x - w // 2):x + (w + 1) // 2] = col


def disc(a, cx, cy, r, col, ring=False):
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    a[(d <= r) & ((d >= r - 1.2) if ring else True)] = col


def drawing(seed):
    """A kid's crayon drawing on cream paper, 40 x 52."""
    r = np.random.default_rng(seed)
    a = LC.canvas(40, 52, (244, 238, 222))
    pal = [(222, 60, 52), (240, 170, 40), (60, 150, 70), (60, 100, 210), (150, 80, 180), (230, 110, 150)]
    kind = seed % 4
    if kind == 0:                                     # house, roof, sun
        c = pal[r.integers(6)]
        for y in range(26, 44):
            line(a, 9, y, 30, y, c) if y in (26, 43) else (line(a, 9, y, 9, y, c), line(a, 30, y, 30, y, c))
        line(a, 9, 26, 19, 15, pal[0]); line(a, 19, 15, 30, 26, pal[0])
        line(a, 17, 34, 17, 43, pal[3]); line(a, 22, 34, 22, 43, pal[3]); line(a, 17, 34, 22, 34, pal[3])
        disc(a, 33, 7, 4, pal[1])
        for k in range(8):
            ang = k * math.pi / 4
            line(a, 33 + 5 * math.cos(ang), 7 + 5 * math.sin(ang), 33 + 7 * math.cos(ang), 7 + 7 * math.sin(ang), pal[1])
        line(a, 2, 46, 38, 46, pal[2])
    elif kind == 1:                                   # stick family
        for i, x in enumerate((10, 20, 30)):
            c = pal[(seed + i) % 6]
            disc(a, x, 16 + i % 2 * 4, 3.5, c, ring=True)
            line(a, x, 20 + i % 2 * 4, x, 34, c); line(a, x, 34, x - 4, 42, c); line(a, x, 34, x + 4, 42, c)
            line(a, x - 5, 25, x + 5, 25, c)
        line(a, 2, 44, 38, 44, pal[2])
    elif kind == 2:                                   # flowers
        for i, x in enumerate((9, 20, 31)):
            c = pal[(seed + 2 * i) % 6]
            line(a, x, 26, x, 44, pal[2])
            disc(a, x, 20, 5, c)
            disc(a, x, 20, 2, pal[1])
        line(a, 2, 45, 38, 45, pal[2], 2)
    else:                                             # rainbow and a cloud
        for k, c in enumerate(pal[:5]):
            rr = 16 - 2.2 * k
            for j in range(40):
                ang = math.pi * j / 39
                x, y = 20 - rr * math.cos(ang), 32 - rr * math.sin(ang)
                a[int(y), int(x)] = c
        disc(a, 10, 34, 4, (250, 250, 250)); disc(a, 15, 33, 5, (250, 250, 250))
    return speck(a, 5, seed)


def banner(text, scale=3):
    w = LS.text_width(text) * scale + 8
    a = LC.canvas(w, 7 * scale + 8, (250, 246, 236))
    cols = [(222, 60, 52), (240, 150, 30), (60, 150, 70), (50, 100, 210), (150, 80, 180)]
    x = 4
    for i, ch in enumerate(text):
        LS.paint_text(a, ch, x, 4, cols[i % len(cols)], scale)
        x += 6 * scale
    return speck(a, 4, 3)


# ------------------------------------------------------------------ the room

def boxm(name, x0, x1, y0, y1, z0, z1, mat, uv=2.0):
    bm = LC.box(x0, x1, y0, y1, z0, z1)
    LC.uv_box(bm, uv)
    return LC.to_object(name, bm, [mat])


def panel(name, cx, cy, cz, w, h, mat, facing):
    """A flat picture of size w x h centred at (cx, cy, cz), facing 'x+', 'x-', 'y+' or 'y-'."""
    hw, hh = w / 2, h / 2
    if facing == "y-":
        c = [(cx - hw, cy, cz - hh), (cx + hw, cy, cz - hh), (cx + hw, cy, cz + hh), (cx - hw, cy, cz + hh)]
    elif facing == "y+":
        c = [(cx + hw, cy, cz - hh), (cx - hw, cy, cz - hh), (cx - hw, cy, cz + hh), (cx + hw, cy, cz + hh)]
    elif facing == "x+":
        c = [(cx, cy - hw, cz - hh), (cx, cy + hw, cz - hh), (cx, cy + hw, cz + hh), (cx, cy - hw, cz + hh)]
    else:
        c = [(cx, cy + hw, cz - hh), (cx, cy - hw, cz - hh), (cx, cy - hw, cz + hh), (cx, cy + hw, cz + hh)]
    return LS.quad(name, c, mat)


def room():
    # floor: big cream linoleum tiles with flecks
    t = LC.canvas(32, 32, (196, 180, 150))
    t[:16, :16] = t[16:, 16:] = (184, 168, 138)
    t[0, :] = t[:, 0] = t[16, :] = t[:, 16] = (160, 144, 118)
    floor = tex_mat("floor", speck(t, 6, 1), rough=0.35, spec=0.5, repeat=True)
    boxm("floor", -RX, RX, -RY, RY, -0.05, 0.0, floor, uv=1.6)
    ceil = CS.plain("ceiling", hexc("ece8de"), rough=0.9)
    boxm("ceiling", -RX, RX, -RY, RY, RZ, RZ + 0.05, ceil)
    for i, (x, y) in enumerate([(-1.6, -2.4), (1.6, -2.4), (-1.6, 0.4), (1.6, 0.4), (-1.6, 3.0), (1.6, 3.0)]):
        lamp = CS.plain(f"lamp{i}", (1, 1, 1))
        CS._bsdf(lamp).inputs["Emission Color"].default_value = (1.0, 0.97, 0.9, 1)
        CS._bsdf(lamp).inputs["Emission Strength"].default_value = 6.0
        boxm(f"lamp{i}", x - 0.6, x + 0.6, y - 0.18, y + 0.18, RZ - 0.03, RZ, lamp)
        if i % 2 == 0:
            B.area(f"ceil{i}", (0.0, y, RZ - 0.06), (0.0, y, 0), 2.6, 70, color=hexc("fff1dc"), size_y=0.4)

    green = speck(LC.canvas(16, 16, (112, 128, 104)), 3, 2)
    cream = speck(LC.canvas(16, 16, (232, 222, 196)), 3, 3)
    m_low = tex_mat("wainscot", green, rough=0.6, spec=0.4, repeat=True)
    m_up = tex_mat("wall", cream, rough=0.85, spec=0.2, repeat=True)
    wood = tex_mat("rail", speck(LC.canvas(16, 16, (150, 104, 62)), 8, 4), rough=0.5, repeat=True)

    def wall_x(x, y0, y1, z0, z1):          # left/right wall piece, lower green, upper cream
        zc = 1.0
        if z0 < zc:
            boxm("w", x - 0.05, x + 0.05, y0, y1, z0, min(z1, zc), m_low)
        if z1 > zc:
            boxm("w", x - 0.05, x + 0.05, y0, y1, max(z0, zc), z1, m_up)

    def wall_y(y, x0, x1, gap=None):
        boxm("w", x0, x1, y - 0.05, y + 0.05, 0, min(1.0, gap[2]) if gap else 1.0, m_low)
        if gap:
            boxm("w", x0, gap[0], y - 0.05, y + 0.05, 0.95, RZ, m_up)
            boxm("w", gap[1], x1, y - 0.05, y + 0.05, 0.95, RZ, m_up)
            boxm("w", gap[0], gap[1], y - 0.05, y + 0.05, gap[3], RZ, m_up)
        else:
            boxm("w", x0, x1, y - 0.05, y + 0.05, 1.0, RZ, m_up)
        s = 1 if y < 0 else -1
        boxm("rail", x0, x1, y + s * 0.05, y + s * 0.08, 0.98, 1.04, wood)

    FW = (-3.95, -2.7, 0.95, 2.65)                     # the front window, behind the teacher's close-ups
    wall_y(-RY, -RX, RX, gap=FW)
    wall_y(RY, -RX, RX)
    wall_x(RX, -RY, RY, 0, RZ)
    boxm("rail", RX - 0.08, RX - 0.05, -RY, RY, 0.98, 1.04, wood)
    # left wall with three windows (the sun comes in through them)
    wins = [(-4.3, -3.0), (-1.7, -0.3), (1.1, 2.5)]
    wall_x(-RX, -RY, RY, 0, 0.95)
    wall_x(-RX, -RY, RY, 2.65, RZ)
    edges = [-RY] + [v for w in wins for v in w] + [RY]
    for y0, y1 in zip(edges[::2], edges[1::2]):
        wall_x(-RX, y0, y1, 0.95, 2.65)
    boxm("rail", -RX + 0.05, -RX + 0.08, -RY, RY, 0.98, 1.04, wood)
    frame = CS.plain("winframe", hexc("f2efe6"), rough=0.5)
    sky = np.zeros((64, 96, 3), np.float32)
    for yy in range(64):
        sky[yy] = np.array((150, 196, 236)) + (np.array((236, 244, 250)) - np.array((150, 196, 236))) * (yy / 63)
    for k in range(9):                                    # tree tops outside
        disc(sky, 6 + k * 11, 52 + (k % 3) * 3, 9 + (k % 2) * 3, (92 + k % 3 * 14, 140 + k % 2 * 12, 80))
    sky[58:] = (110, 150, 84)
    out = tex_mat("outside", speck(sky, 3, 9), emit=2.2)
    o = panel("outside", -RX - 2.0, 0.0, 1.8, 10.0, 6.0, out, "x+")
    o.visible_shadow = False
    o2 = panel("outside2", -3.3, -RY - 1.5, 1.8, 5.0, 5.0, out, "y+")
    o2.visible_shadow = False
    x0, x1 = FW[0], FW[1]
    xc = (x0 + x1) / 2
    for z in (0.92, 2.63):
        boxm("wf", x0, x1, -RY - 0.06, -RY + 0.06, z, z + 0.05, frame)
    for xa, xb in ((x0, x0 + 0.05), (x1 - 0.05, x1), (xc - 0.025, xc + 0.025)):
        boxm("wf", xa, xb, -RY - 0.06, -RY + 0.06, 0.95, 2.65, frame)
    for z in (1.55, 2.1):
        boxm("wf", x0, x1, -RY - 0.04, -RY + 0.04, z - 0.02, z + 0.02, frame)
    for y0, y1 in wins:
        yc = (y0 + y1) / 2
        boxm("wf", -RX - 0.06, -RX + 0.06, y0, y1, 0.92, 0.97, frame)          # sill
        boxm("wf", -RX - 0.06, -RX + 0.06, y0, y1, 2.63, 2.68, frame)
        boxm("wf", -RX - 0.06, -RX + 0.06, y0, y0 + 0.05, 0.95, 2.65, frame)
        boxm("wf", -RX - 0.06, -RX + 0.06, y1 - 0.05, y1, 0.95, 2.65, frame)
        boxm("wf", -RX - 0.04, -RX + 0.04, yc - 0.025, yc + 0.025, 0.95, 2.65, frame)
        for z in (1.55, 2.1):
            boxm("wf", -RX - 0.04, -RX + 0.04, y0, y1, z - 0.02, z + 0.02, frame)

    # front: chalkboard, the alphabet, the teacher's desk
    cb = speck(LC.canvas(256, 104, (46, 74, 58)), 4, 5)
    LS.paint_text(cb, "WELCOME", 20, 18, (226, 230, 222), 2)
    LS.paint_text(cb, "PARENTS!", 20, 38, (226, 230, 222), 2)
    LS.paint_text(cb, "A B C", 160, 70, (210, 214, 206), 1)
    for k in range(5):
        line(cb, 150 + k * 8, 14 + k * 9, 236, 16 + k * 9, (190, 196, 188))
    m_cb = tex_mat("chalkboard", cb, rough=0.8, spec=0.2)
    boxm("cbframe", -2.45, 2.45, -RY + 0.05, -RY + 0.09, 0.88, 2.22, wood)
    panel("chalkboard", 0, -RY + 0.095, 1.55, 4.7, 1.24, m_cb, "y+")
    abc = LC.canvas(160, 14, (250, 246, 236))
    LS.paint_text(abc, "A B C D E F G H I", 3, 3, (50, 90, 200), 1)
    panel("abc", 0, -RY + 0.07, 2.45, 4.6, 0.36, tex_mat("abc", speck(abc, 3, 6)), "y+")
    desk_wood = tex_mat("deskwood", speck(LC.canvas(16, 16, (160, 112, 66)), 9, 7), rough=0.45, repeat=True)
    boxm("tdesk", 1.2, 2.6, -4.05, -3.35, 0.72, 0.77, desk_wood)
    boxm("tdesk", 1.2, 2.6, -4.0, -3.4, 0.0, 0.72, desk_wood)

    # back wall: cork board with drawings, the banner, lockers
    cork = speck(LC.canvas(32, 32, (182, 140, 86)), 14, 8)
    m_cork = tex_mat("cork", cork, rough=0.9, spec=0.1, repeat=True)
    boxm("corkframe", -3.7, 1.7, RY - 0.09, RY - 0.05, 1.12, 2.38, wood)
    boxm("cork", -3.65, 1.65, RY - 0.1, RY - 0.08, 1.16, 2.34, m_cork, uv=2.5)
    k = 0
    for row, z in enumerate((1.48, 2.02)):
        for col in range(9):
            x = -3.35 + col * 0.6 + (row * 0.22)
            if x > 1.45:
                continue
            m = tex_mat(f"drawing{k}", drawing(k + 11), rough=0.9, spec=0.1)
            panel(f"drawing{k}", x, RY - 0.105, z + 0.04 * ((k * 7) % 3 - 1), 0.36, 0.46, m, "y-")
            k += 1
    panel("banner", -1.0, RY - 0.06, 2.72, 1.8, 0.33, tex_mat("banner", banner("CAREER DAY")), "y-")
    lk = LC.canvas(24, 64, (96, 118, 140))
    for y in (6, 9, 12):
        LC.hline(lk, 6, 17, y, (60, 76, 92))
    lk[30:36, 18:20] = (190, 196, 204)
    lk[:, 0] = lk[:, -1] = (70, 86, 104)
    m_lk = tex_mat("locker", speck(lk, 4, 10), rough=0.4, spec=0.6)
    for i in range(5):
        x0 = 2.0 + i * 0.42
        boxm("locker", x0, x0 + 0.42, RY - 0.5, RY - 0.05, 0.0, 1.9, m_lk, uv=1.0)
        panel(f"lockdoor{i}", x0 + 0.21, RY - 0.505, 0.95, 0.40, 1.88, m_lk, "y-")

    # right wall: a door, a map, a clock
    door = LC.canvas(32, 64, (150, 104, 62))
    door[8:28, 8:24] = (200, 220, 232)
    door[34:38, 24:28] = (210, 200, 160)
    panel("door", RX - 0.06, -2.6, 1.05, 0.95, 2.1, tex_mat("door", speck(door, 6, 12)), "x-")
    mp = LC.canvas(64, 40, (90, 150, 210))
    for cx, cy, r in ((14, 14, 7), (20, 26, 5), (36, 12, 6), (40, 22, 7), (52, 28, 4)):
        disc(mp, cx, cy, r, (110, 170, 90))
    panel("map", RX - 0.06, 0.6, 1.75, 1.6, 1.0, tex_mat("map", speck(mp, 4, 13)), "x-")
    clk = LC.canvas(24, 24, (232, 222, 196))
    disc(clk, 11.5, 11.5, 11, (40, 40, 40)); disc(clk, 11.5, 11.5, 10, (250, 250, 246))
    line(clk, 12, 12, 12, 4, (30, 30, 30)); line(clk, 12, 12, 17, 13, (30, 30, 30))
    panel("clock", RX - 0.06, 2.6, 2.5, 0.38, 0.38, tex_mat("clock", clk), "x-")


SEAT_KID, SEAT_TOP_KID = 0.36, 0.60


def kid_desk(x, y, chair_col="2f62b8"):
    """A student desk in front of (x, y) (the kid faces -y) and the chair at (x, y)."""
    top = tex_mat("dtop", speck(LC.canvas(16, 16, (206, 170, 112)), 6, 14), rough=0.4, spec=0.5, repeat=True)
    metal = CS.plain("metal", hexc("9aa0a8"), rough=0.35, metal=0.8)
    plastic = CS.plain(f"chair_{chair_col}", hexc(chair_col), rough=0.35)
    dy = y - 0.36
    boxm("dtop", x - 0.32, x + 0.32, dy - 0.24, dy + 0.2, SEAT_TOP_KID, SEAT_TOP_KID + 0.03, top)
    boxm("dbox", x - 0.28, x + 0.28, dy - 0.2, dy + 0.16, SEAT_TOP_KID - 0.12, SEAT_TOP_KID - 0.1, metal)
    for sx in (-0.28, 0.28):
        for sy in (-0.2, 0.16):
            boxm("dleg", x + sx - 0.015, x + sx + 0.015, dy + sy - 0.015, dy + sy + 0.015, 0, SEAT_TOP_KID, metal)
    chair(x, y, plastic, metal)


def chair(x, y, plastic, metal, seat=SEAT_KID):
    boxm("cseat", x - 0.19, x + 0.19, y - 0.17, y + 0.2, seat - 0.03, seat, plastic)
    boxm("cback", x - 0.19, x + 0.19, y + 0.2, y + 0.23, seat + 0.08, seat + 0.36, plastic)
    for sx in (-0.17, 0.17):
        for sy in (-0.15, 0.2):
            boxm("cleg", x + sx - 0.012, x + sx + 0.012, y + sy - 0.012, y + sy + 0.012, 0, seat - 0.03, metal)


# ------------------------------------------------------------------ people

PIX = int(os.environ.get("CAREER_PIX", "128"))          # clothes and hair texture size: the console-era crunch


def _base_color_src(m):
    b = CS._bsdf(m)
    l = next((l for l in m.node_tree.links if l.to_node == b and l.to_socket.name == "Base Color"), None)
    return (l.from_socket if l else None), b


def recolor(m, hexs=None, tint=None, lo=0.5, hi=1.25):
    """Flat colour (hexs) shaded by the texture's own folds, or the texture desaturated and tinted (tint)."""
    src, b = _base_color_src(m)
    if src is None:
        if hexs:
            b.inputs["Base Color"].default_value = (*hexc(hexs), 1)
        return
    nt = m.node_tree
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(src, bw.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 0.8
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = lo, hi
    nt.links.new(bw.outputs[0], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    col = hexc(hexs) if hexs else tuple(tint)
    mix.inputs[7].default_value = (*col, 1)
    comb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(mr.outputs[0], comb.inputs[i])
    nt.links.new(comb.outputs[0], mix.inputs[6])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])


def pixelate(m, size):
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
            if n.image.size[0] > size:
                img = n.image.copy()
                w, h = n.image.size
                img.scale(size, max(1, int(size * h / w)))
                n.image = img
            n.interpolation = "Closest"


def paint_legs(ch, kind):
    """Trousers painted onto bare legs: black track pants with a white side stripe, or dark slacks."""
    body, rig = ch["body"], ch["rig"]
    co = CH.mixed_coords(body)
    hip = rig.data.bones["upperleg01.L"].head_local.z
    k = hip / 0.95
    waist = hip + 0.16 * k
    col = {"track": "141416", "slacks": "3a3430", "jeans": "2e4470", "scrubs": "8fb4d6", "teal": "3a767e"}[kind]
    dark = CS.plain(f"{ch['name']}_pants", hexc(col), rough=0.6)
    stripe = CS.plain(f"{ch['name']}_stripe", hexc("e8e8e6"), rough=0.5)
    me = body.data
    me.materials.append(dark)
    me.materials.append(stripe)
    i_dark, i_str = len(me.materials) - 2, len(me.materials) - 1
    xw = 0.3 * k
    legs = []
    for p in me.polygons:
        c = co[list(p.vertices)].mean(axis=0)
        if c[2] > waist or abs(c[0]) > xw:
            continue
        p.material_index = i_dark
        legs.append((p, c))
    if kind == "track":                                  # a stripe down the outside of each leg
        legv = (co[:, 2] < waist) & (np.abs(co[:, 0]) < 0.2 * k) & (co[:, 2] > 0.06 * k)
        band = np.floor(co[:, 2] / 0.02).astype(int)
        cen = {}
        for i in np.nonzero(legv)[0]:
            cen.setdefault((co[i, 0] > 0, band[i]), []).append(i)
        val = np.zeros(len(co), np.float32)
        for (side, bnd), idx in cen.items():
            c = co[idx, :2].mean(axis=0)
            d = co[idx, :2] - c
            n = np.linalg.norm(d, axis=1) + 1e-9
            out = (d[:, 0] / n) * (1 if side else -1)          # cosine to straight out from the body
            val[idx] = (out - 0.75) / 0.25
        val[co[:, 2] > waist - 0.05 * k] = 0.0
        at = me.attributes.new("stripe", "FLOAT", "POINT")
        at.data.foreach_set("value", np.clip(val, 0, 1))
        nt = dark.node_tree
        b = CS._bsdf(dark)
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_type = "GEOMETRY"
        a.attribute_name = "stripe"
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.55
        nt.links.new(a.outputs["Fac"], gt.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value = (*hexc("141416"), 1)
        mx.inputs[7].default_value = (*hexc("e6e6e2"), 1)
        nt.links.new(gt.outputs[0], mx.inputs["Factor"])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])


def career_style(ch):
    st = ch["style"]
    hair_names = ("hair", "short0", "bob0", "afro", "ponytail", "braid", "long0")
    for ob in [ch["body"]] + ch["parts"]:
        low = ob.name.lower()
        for slot in ob.material_slots:
            m = slot.material
            if not m or not m.node_tree:
                continue
            if ob is ch["body"]:
                pixelate(m, 256)
                continue
            if "low-poly" in low or "eyebrow" in low or "eyelash" in low or "teeth" in low or "tongue" in low:
                continue
            is_hair = any(h in low for h in hair_names) and "shirt" not in low
            if is_hair:
                if st.get("hair_colors"):
                    CS._chestnut(m, st["hair_colors"])
                pixelate(m, 256)
            elif "shoes" in low:
                pixelate(m, PIX)
            else:
                if "t-shirt" in low and st.get("tee") == "black":
                    recolor(m, "1a1a1c", lo=0.55, hi=1.3)
                elif st.get("cloth_flat"):
                    recolor(m, st["cloth_flat"])
                elif st.get("cloth_tint"):
                    recolor(m, tint=st["cloth_tint"], lo=0.45, hi=1.2)
                pixelate(m, PIX)
    if st.get("pants"):
        paint_legs(ch, st["pants"])


def face_points(ch):
    """Rest-pose landmarks in world space: eye centres, nose tip, head top, chin, forward axis."""
    body = ch["body"]
    co = CH.mixed_coords(body)
    mw = body.matrix_world
    wl = CH.group_weights(body, "joint-l-eye")
    wr = CH.group_weights(body, "joint-r-eye")
    el = Vector(co[wl > 0.5].mean(axis=0))
    er = Vector(co[wr > 0.5].mean(axis=0))
    mid = (el + er) / 2
    near = co[(np.abs(co[:, 0] - mid.x) < 0.012) & (co[:, 2] < mid.z - 0.01) & (co[:, 2] > mid.z - 0.07)]
    nose = Vector(near[np.argmin(near[:, 1])]) if len(near) else mid + Vector((0, -0.09, -0.04))
    headpts = co[np.abs(co[:, 0] - mid.x) < 0.1]
    top = Vector((mid.x, mid.y + 0.02, float(headpts[:, 2].max())))
    return {k: mw @ v for k, v in (("el", el), ("er", er), ("mid", mid), ("nose", nose), ("top", top))}


def attach(ob, rig, bone):
    bpy.context.view_layer.update()
    mw = ob.matrix_world.copy()
    ob.parent = rig
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = mw
    bpy.context.view_layer.update()


def glasses(ch, kind):
    """Sunglasses ('shades'), cat-eye reading glasses ('cat') or a kid's round frames ('kid') on the head bone."""
    P = face_points(ch)
    el, er = P["el"], P["er"]
    span = (el - er).length
    eye_z = (el.z + er.z) / 2
    s = span / 0.064
    co = CH.mixed_coords(ch["body"])                    # in front of the brow and cheeks, not the eyeball centres
    mw = ch["body"].matrix_world
    near = co[((np.abs(co[:, 0] - el.x) < 0.03 * s) | (np.abs(co[:, 0] - er.x) < 0.03 * s)) &
              (co[:, 2] > eye_z - 0.022 * s) & (co[:, 2] < eye_z + 0.026 * s)]
    front = (mw @ Vector((0, float(near[:, 1].min()), 0))).y - (0.009 if kind == "shades" else 0.007) * s
    bm = bmesh.new()
    mats = []
    if kind == "shades":
        lens_m = CS.plain("shades_lens", hexc("050506"), rough=0.22, coat=0.25)
        frame_m = CS.plain("shades_frame", hexc("101012"), rough=0.3)
        mats = [lens_m, frame_m]
    else:
        frame_m = CS.plain(f"{ch['name']}_frames", hexc({"cat": "1c1410", "rect": "5a5650"}.get(kind, "283a78")),
                           rough=0.3, metal=0.6 if kind == "rect" else 0.0)
        mats = [frame_m]
    for e in (el, er):
        sgn = 1 if e.x > (el.x + er.x) / 2 else -1
        pts = []
        for k in range(20):
            a = 2 * math.pi * k / 20
            w, h = (0.03 * s, 0.022 * s) if kind == "shades" else (0.026 * s, 0.018 * s)
            x, z = w * math.cos(a), h * math.sin(a)
            if kind == "cat" and z > 0 and x * sgn > 0:      # the upswept outer corner
                z += 0.012 * s * (x * sgn / w) ** 3
                x += 0.004 * s * (x * sgn / w) ** 2 * sgn
            if kind == "shades":                               # a wayfarer: flat top, rounded bottom
                z = min(z, 0.014 * s)
                x += 0.003 * s * sgn
            if kind == "kid":
                x, z = 0.021 * s * math.cos(a), 0.019 * s * math.sin(a)
            if kind == "rect":                                 # thin metal reading glasses, a soft rectangle
                c, sn = math.cos(a), math.sin(a)
                x = 0.025 * s * math.copysign(abs(c) ** 0.45, c)
                z = 0.0145 * s * math.copysign(abs(sn) ** 0.45, sn)
            pts.append((e.x + x, front, eye_z + z + 0.002))
        cxz = Vector((sum(p[0] for p in pts) / len(pts), 0, sum(p[2] for p in pts) / len(pts)))
        rim = {"shades": 0.003, "cat": 0.0075, "kid": 0.0055, "rect": 0.0032}[kind] * s
        inner_pts = []
        for p in pts:                                     # the rim: each point pulled toward the lens centre
            d = Vector((p[0] - cxz.x, 0, p[2] - cxz.z))
            q = Vector((p[0], p[1], p[2])) - d.normalized() * rim
            inner_pts.append((q.x, q.y, q.z))
        vo = [bm.verts.new(p) for p in pts]
        vi = [bm.verts.new(p) for p in inner_pts]
        n = len(pts)
        for i in range(n):
            fr = bm.faces.new((vo[i], vo[(i + 1) % n], vi[(i + 1) % n], vi[i]))
            fr.material_index = 1 if kind == "shades" else 0
        if kind == "shades":
            lens = bm.faces.new(vi)
            lens.material_index = 0
    fm = 1 if kind == "shades" else 0
    inner = (el.x + er.x) / 2
    bridge = LC.box(inner - 0.009 * s, inner + 0.009 * s, front - 0.001, front + 0.002, eye_z + 0.008 * s,
                    eye_z + 0.012 * s)
    for side in (el, er):
        sgn = 1 if side.x > inner else -1
        x = side.x + sgn * 0.029 * s
        arm = LC.box(x - 0.0015, x + 0.0015, front, front + 0.1 * s, eye_z + 0.006 * s, eye_z + 0.01 * s)
        _merge(bm, arm, fm)
    _merge(bm, bridge, fm)
    ob = LC.to_object(f"{ch['name']}_glasses", bm, mats)
    sol = ob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.005
    attach(ob, ch["rig"], "head")
    return ob


def _merge(bm, other, mat_index):
    """Copy the faces of bmesh `other` into `bm` with a material index; frees `other`."""
    me = bpy.data.meshes.new("tmp")
    other.to_mesh(me)
    other.free()
    nv = len(bm.verts)
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    for f in bm.faces:
        if all(v.index >= nv for v in f.verts):
            f.material_index = mat_index
    bpy.data.meshes.remove(me)


def cap(ch, scale=1.0, kid=False):
    """A police cap: navy crown flaring out, black band and visor, a gold badge."""
    P = face_points(ch)
    top, mid = P["top"], P["mid"]
    navy = CS.plain("cap_navy", hexc("1b2238"), rough=0.55)
    black = CS.plain("cap_black", hexc("0c0c0e"), rough=0.2, coat=0.6)
    gold = CS.plain("cap_gold", hexc("d8a838"), rough=0.25, metal=1.0)
    s = (top.z - mid.z) / 0.11 * scale
    cz = top.z - 0.05 * s
    cy = mid.y + 0.035 * s
    rings = []
    for z, rx, ry in ((cz - 0.035 * s, 0.098 * s, 0.112 * s), (cz + 0.01 * s, 0.1 * s, 0.116 * s),
                      (cz + 0.05 * s, 0.122 * s, 0.13 * s), (cz + 0.062 * s, 0.118 * s, 0.126 * s)):
        rings.append([(mid.x + rx * math.cos(a), cy + ry * math.sin(a), z)
                      for a in [2 * math.pi * k / 16 for k in range(16)]])
    bm = LC.loft(rings)
    for f in bm.faces:
        f.material_index = 0
    band = LC.loft([[(mid.x + 0.101 * s * math.cos(a), cy + 0.115 * s * math.sin(a), z)
                     for a in [2 * math.pi * k / 16 for k in range(16)]] for z in (cz - 0.036 * s, cz - 0.005 * s)])
    _merge(bm, band, 1)
    vis = []
    for k in range(9):
        a = math.pi + math.pi * k / 8
        vis.append((mid.x + 0.095 * s * math.cos(a), cy + 0.11 * s * math.sin(a), cz - 0.036 * s))
    for k in range(9):
        a = 2 * math.pi - math.pi * k / 8
        vis.append((mid.x + 0.1 * s * math.cos(a), cy + 0.2 * s * math.sin(a), cz - 0.056 * s))
    vb = bmesh.new()
    vb.faces.new([vb.verts.new(p) for p in vis])
    _merge(bm, vb, 1)
    bd = LC.box(mid.x - 0.016 * s, mid.x + 0.016 * s, cy - 0.118 * s, cy - 0.11 * s, cz - 0.0, cz + 0.035 * s)
    _merge(bm, bd, 2)
    ob = LC.to_object(f"{ch['name']}_cap", bm, [navy, black, gold])
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.004
    attach(ob, ch["rig"], "head")
    # the hair would poke through the crown: hide it under the cap
    for p in ch["parts"]:
        if any(h in p.name.lower() for h in ("short0", "hair")):
            p.hide_render = True
    return ob


def mustache(ch, hexs):
    P = face_points(ch)
    n = P["nose"]
    m = CS.plain("mustache", hexc(hexs), rough=0.8)
    rings = []
    for k in range(9):
        u = (k - 4) / 4
        x = n.x + u * 0.04
        y = n.y + 0.016 + 0.014 * u * u
        z = n.z - 0.024 - 0.008 * u * u
        h = 0.014 * (1 - 0.45 * u * u)
        rings.append([(x, y - 0.006, z - h), (x, y - 0.006, z + h * 0.6), (x, y + 0.006, z + h * 0.6),
                      (x, y + 0.006, z - h)])
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    for a, b in zip(vs, vs[1:]):
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = LC.to_object(f"{ch['name']}_mustache", bm, [m])
    attach(ob, ch["rig"], "head")
    return ob


def badge(ch):
    """A gold shield on the left of the chest, parented to the upper spine."""
    body = ch["body"]
    co = CH.mixed_coords(body)
    rig = ch["rig"]
    sh = rig.data.bones["upperarm01.L"].head_local
    bx, bz = sh.x * 0.55, sh.z - 0.15
    near = co[(np.abs(co[:, 0] - bx) < 0.02) & (np.abs(co[:, 2] - bz) < 0.02)]
    by = float(near[:, 1].min()) - 0.018 if len(near) else -0.14
    gold = CS.plain("badge_gold", hexc("e0b040"), rough=0.2, metal=1.0)
    pts = [(bx - 0.022, by, bz + 0.02), (bx, by, bz + 0.03), (bx + 0.022, by, bz + 0.02), (bx + 0.02, by, bz - 0.012),
           (bx, by, bz - 0.032), (bx - 0.02, by, bz - 0.012)]
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    ob = LC.to_object(f"{ch['name']}_badge", bm, [gold])
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.004
    attach(ob, rig, "spine03" if "spine03" in rig.data.bones else "spine02")
    return ob


def belt(ch):
    """A black duty belt with a holster and cuffs, parented to the lowest spine bone."""
    body, rig = ch["body"], ch["rig"]
    co = CH.mixed_coords(body)
    z = rig.data.bones["upperleg01.L"].head_local.z + 0.07
    ring_pts = co[(np.abs(co[:, 2] - z) < 0.025) & (np.abs(co[:, 0]) < 0.24)]
    cx, cy = float(ring_pts[:, 0].mean()), float((ring_pts[:, 1].min() + ring_pts[:, 1].max()) / 2)
    rx = float(np.abs(ring_pts[:, 0] - cx).max()) + 0.028
    ry = float((ring_pts[:, 1].max() - ring_pts[:, 1].min()) / 2) + 0.028
    blk = CS.plain("belt", hexc("0e0e10"), rough=0.3, coat=0.4)
    steel = CS.plain("cuffs", hexc("b8bcc4"), rough=0.2, metal=1.0)
    bm = LC.loft([[(cx + rx * math.cos(a), cy + ry * math.sin(a), zz) for a in [2 * math.pi * k / 20 for k in range(20)]]
                  for zz in (z - 0.025, z + 0.025)], cap_top=False, cap_bottom=False)
    ob_s = ob = None
    ob = LC.to_object(f"{ch['name']}_belt", bm, [blk, steel])
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.008
    attach(ob, rig, "spine05" if "spine05" in rig.data.bones else "root")
    return ob


def chip_bag(name="chips"):
    a = LC.canvas(40, 56, (214, 58, 36))
    a[18:38] = (248, 204, 52)
    LS.paint_text(a, "CHIPS", 5, 24, (190, 34, 24), 1)
    disc(a, 20, 46, 6, (236, 180, 90))
    a[:4] = a[-4:] = (180, 40, 26)
    m = tex_mat(name, speck(a, 5, 21), rough=0.25, spec=0.8)
    rings = []
    for k in range(7):
        u = k / 6
        z = -0.12 + 0.24 * u
        t = 0.004 + 0.03 * math.sin(math.pi * u) ** 0.6
        w = 0.085 - 0.006 * math.sin(math.pi * u)
        rings.append([(-w, -t, z), (w, -t, z), (w, t, z), (-w, t, z)])
    bm = LC.loft(rings)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            co = l.vert.co
            l[uv].uv = (1 - (co.x + 0.085) / 0.17, (co.z + 0.12) / 0.24)
    return LC.to_object(name, bm, [m])


def notepad():
    paper = CS.plain("pad_paper", hexc("f4f2ea"), rough=0.8)
    cover = CS.plain("pad_cover", hexc("2a2a30"), rough=0.5)
    bm = LC.box(-0.045, 0.045, -0.006, 0.006, -0.065, 0.065)
    for f in bm.faces:
        f.material_index = 0
    spiral = LC.box(-0.046, 0.046, -0.008, 0.008, 0.06, 0.07)
    _merge(bm, spiral, 1)
    return LC.to_object("notepad", bm, [paper, cover])


def pencil():
    y = CS.plain("pencil", hexc("e8b830"), rough=0.5)
    bm = LC.box(-0.004, 0.004, -0.004, 0.004, -0.07, 0.07, taper=0.6)
    return LC.to_object("pencil", bm, [y])


def hold(ob, ch, side, offset=(0, 0, 0), rot=(0, 0, 0)):
    """Put a prop in a hand: at the hand's palm, then parented to the wrist so it follows every gesture."""
    rig = ch["rig"]
    bpy.context.view_layer.update()
    pb = rig.pose.bones[f"wrist.{side}"]
    M = rig.matrix_world @ pb.matrix
    palm = rig.matrix_world @ (pb.tail + (pb.tail - pb.head) * 0.6)
    R = M.to_3x3() @ Matrix.Rotation(rot[0], 3, "X") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[2], 3, "Z")
    ob.matrix_world = Matrix.Translation(palm + M.to_3x3() @ Vector(offset)) @ R.to_4x4()
    attach(ob, rig, f"wrist.{side}")
    return ob


# ------------------------------------------------------------------ poses

ARM_BONES = ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist")
LEG_BONES = ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot")

# arm poses in the character's own frame (x to its left, -y forward): per side (upper arm, forearm, wrist)
def _sym(up, fore, wrist=None):
    def f(sx):
        u = (up[0] * sx, up[1], up[2])
        fo = (fore[0] * sx, fore[1], fore[2])
        w = (wrist[0] * sx, wrist[1], wrist[2]) if wrist else fo
        return (u, fo, w)
    return {"L": f(1), "R": f(-1)}


ARM_POSES = {
    "down": _sym((0.17, 0.04, -1), (0.1, -0.16, -1)),
    "desk": _sym((0.16, -0.42, -0.9), (-0.42, -0.9, -0.06), (-0.3, -0.95, -0.15)),
    "lap": _sym((0.14, -0.2, -1), (-0.05, -0.95, -0.35)),
    "hold": _sym((0.14, -0.15, -1), (-0.28, -0.94, 0.12), (-0.25, -0.95, 0.2)),
    "salute": {"R": ((-0.86, -0.38, 0.02), (0.74, -0.05, 0.67), (0.95, -0.15, 0.25))},
    "twofinger": {"R": ((-0.8, -0.5, -0.15), (0.75, -0.12, 0.65), (0.95, -0.2, 0.25))},
    "glasses": {"R": ((-0.3, -0.82, -0.35), (0.3, 0.2, 0.93), (0.42, 0.0, 0.91))},
    "notepad": {"L": ((0.2, -0.3, -1), (-0.32, -0.92, 0.25), (-0.25, -0.9, 0.35)),
                "R": ((-0.22, -0.32, -1), (0.48, -0.86, 0.2), (0.55, -0.8, 0.05))},
    "chips": {"L": ((0.32, -0.32, -0.9), (-0.55, -0.82, 0.12), (-0.5, -0.85, 0.2)),
              "R": ((-0.28, -0.15, -0.95), (-0.05, -0.95, -0.32), (-0.05, -0.95, -0.32))},
}


def pose_dirs(ch, dirs):
    rig = ch["rig"]
    R = Matrix.Rotation(ch["rot"], 3, "Z")
    for s, (up, fore, wr) in dirs.items():
        CS.point_bone(rig, f"upperarm01.{s}", R @ Vector(up))
        CS.point_bone(rig, f"upperarm02.{s}", R @ Vector(up))
        CS.point_bone(rig, f"lowerarm01.{s}", R @ Vector(fore))
        CS.point_bone(rig, f"lowerarm02.{s}", R @ Vector(fore))
        CS.point_bone(rig, f"wrist.{s}", R @ Vector(wr))


def arm_quats(ch):
    rig = ch["rig"]
    return {f"{b}.{s}": rig.pose.bones[f"{b}.{s}"].rotation_quaternion.copy() for b in ARM_BONES for s in "LR"}


def set_arm_quats(ch, q):
    for k, v in q.items():
        ch["rig"].pose.bones[k].rotation_quaternion = v


def place(ch, x, y, rot_deg, lift=0.0):
    rig = ch["rig"]
    ch["rot"] = math.radians(rot_deg)
    rig.location = (x, y, lift)
    rig.rotation_euler = (0, 0, ch["rot"])


def stand(ch, x, y, rot_deg=0.0, arms="down"):
    place(ch, x, y, rot_deg, lift=0.015)
    ch["default_arms"] = arms
    pose_dirs(ch, ARM_POSES["down"])
    if arms != "down":
        pose_dirs(ch, ARM_POSES[arms])
    CS.relax_hands(ch["rig"])
    bpy.context.view_layer.update()


def sit(ch, x, y, rot_deg=0.0, hip=0.42, lean=0.08, arms="desk", legs="normal"):
    rig = ch["rig"]
    place(ch, x, y, rot_deg)
    rest_hip = rig.data.bones["upperleg01.L"].head_local.z
    rig.location.z = hip - rest_hip
    R = Matrix.Rotation(ch["rot"], 3, "Z")

    def d(v):
        return R @ Vector(v)
    for s in ("L", "R"):
        sx = 1 if s == "L" else -1
        if legs == "figure4" and s == "R":                         # right ankle over the left knee
            CS.point_bone(rig, "upperleg01.R", d((-0.42, -1, 0.16)))
            CS.point_bone(rig, "upperleg02.R", d((-0.38, -1, 0.18)))
            CS.point_bone(rig, "lowerleg01.R", d((0.96, -0.12, -0.22)))
            CS.point_bone(rig, "lowerleg02.R", d((0.96, -0.12, -0.22)))
            CS.point_bone(rig, "foot.R", d((0.6, -0.5, -0.6)))
            continue
        spread = 0.16 if legs == "figure4" else 0.08
        CS.point_bone(rig, f"upperleg01.{s}", d((spread * sx, -1, -0.1)))
        CS.point_bone(rig, f"upperleg02.{s}", d((spread * 0.8 * sx, -1, -0.04)))
        CS.point_bone(rig, f"lowerleg01.{s}", d((0.03 * sx, -0.22 if legs == "figure4" else -0.08, -1)))
        CS.point_bone(rig, f"lowerleg02.{s}", d((0.03 * sx, -0.22 if legs == "figure4" else -0.08, -1)))
        CS.point_bone(rig, f"foot.{s}", d((0, -1, -0.3)))
    for b, k in (("spine05", 0.4), ("spine04", 0.5), ("spine03", 1.0), ("spine02", 1.0), ("spine01", 0.6)):
        CS.point_bone(rig, b, d((0, -lean * k, 1)))
    for b in ("neck01", "neck02", "neck03"):
        CS.point_bone(rig, b, d((0, -0.08 - (0.12 if lean < 0 else 0), 1)))
    CS.point_bone(rig, "head", d((0, 0.02, 1)))
    ch["default_arms"] = arms
    pose_dirs(ch, ARM_POSES["down"])
    pose_dirs(ch, ARM_POSES[arms])
    CS.relax_hands(rig)
    bpy.context.view_layer.update()


def build_arm_table(ch):
    """Quaternions for every arm pose this character uses, so frames can blend between them."""
    base = arm_quats(ch)
    names = {ch["default_arms"]} | {e[1] for e in T["chars"][ch["name"]].get("arms", [])}
    table = {}
    for n in names:
        set_arm_quats(ch, base)
        if n != ch["default_arms"]:
            pose_dirs(ch, ARM_POSES[n])
        table[n] = arm_quats(ch)
    set_arm_quats(ch, base)
    ch["arm_table"] = table


def arm_frame(ch, t):
    ev = [[0.0, ch["default_arms"]]] + sorted(T["chars"][ch["name"]].get("arms", []))
    cur, prev = ev[0], ev[0]
    for e in ev:
        if e[0] <= t:
            prev, cur = cur, e
    u = min(1.0, max(0.0, (t - cur[0]) / 0.38))
    u = u * u * (3 - 2 * u)
    qa, qb = ch["arm_table"][prev[1]], ch["arm_table"][cur[1]]
    for k in qa:
        ch["rig"].pose.bones[k].rotation_quaternion = qa[k].slerp(qb[k], u)
    return cur[1], u


# ------------------------------------------------------------------ the episode

CS.EXPRESSIONS.update({
    "stern": {"browDownLeft": 0.45, "browDownRight": 0.45, "mouthPressLeft": 0.4, "mouthPressRight": 0.4,
              "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15},
    "squint": {"eyeSquintLeft": 0.75, "eyeSquintRight": 0.75, "browDownLeft": 0.65, "browDownRight": 0.65,
               "mouthPressLeft": 0.35, "mouthPressRight": 0.35, "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3},
    "wow": {"jawOpen": 0.32, "mouthFunnel": 0.55, "eyeWideLeft": 0.75, "eyeWideRight": 0.75, "browInnerUp": 0.75,
            "browOuterUpLeft": 0.55, "browOuterUpRight": 0.55},
    "proud": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.55, "browInnerUp": 0.25, "cheekSquintLeft": 0.2,
              "cheekSquintRight": 0.2},
    "cool": {"mouthSmileLeft": 0.3, "mouthPressLeft": 0.25, "mouthPressRight": 0.25, "jawForward": 0.1},
})

# where everyone is (x, y, facing in degrees: 0 faces -y toward the front, 180 faces +y)
LAYOUT = {
    "teacher": ("stand", -2.3, -2.8, 143, "hold"),
    "kid_a": ("sit", -0.75, -1.65, 0, "desk"),
    "kid_b": ("sit", 0.75, -1.65, 0, "desk"),
    "kid_f": ("sit", -2.25, -1.65, 0, "desk"),
    "kid_g": ("sit", 2.25, -1.65, 0, "desk"),
    "kid_c": ("sit", -0.75, -0.45, 0, "desk"),
    "kid_h": ("sit", 0.75, -0.45, 0, "desk"),
    "kid_d": ("sit", 2.25, -0.45, 0, "desk"),
    "kid_e": ("sit", -2.25, 0.75, 0, "desk"),
    "kid_i": ("sit", -0.75, 0.75, 0, "desk"),
    "kid_j": ("sit", 2.25, 0.75, 0, "desk"),
    "kid_k": ("sit", -2.25, 1.95, 0, "desk"),
    "kid_l": ("sit", -0.75, 1.95, 0, "desk"),
    "kid_m": ("sit", 0.75, 1.95, 0, "desk"),
    "kid_n": ("sit", 2.25, 1.95, 0, "desk"),
    "nephew": ("stand", 0.85, 0.95, -12, "down"),
    "doctor": ("stand", -2.05, 3.75, 6, "down"),
    "lawyer": ("stand", -1.2, 3.78, 3, "down"),
    "cop": ("stand", -0.3, 3.75, -6, "down"),
    "uncle": ("sit", 0.42, 3.84, -18, "chips"),
}
DESKS = [(x, y) for y in (-1.65, -0.45, 0.75, 1.95) for x in (-2.25, -0.75, 0.75, 2.25)]


def shot_cam(name, u, chars, H):
    """(location, target, lens) for a shot; u runs 0..1 through it (slow pushes and the pan)."""
    if name.startswith("kid_"):
        tgt = H[name] + Vector((0, 0, -0.07))
        side = 0.16 if name == "kid_a" else -0.14
        return tgt + Vector((side, -0.8 + 0.06 * u, 0.07)), tgt, 38
    if name == "salute":
        tgt = H["cop"] + Vector((0, 0, -0.16))
        return tgt + Vector((0.38, -1.75 + 0.08 * u, -0.12)), tgt, 38
    if name == "over":
        ch = chars["teacher"]
        tgt = H["nephew"] + Vector((-0.1, 0, -0.3))
        loc = H["teacher"] - ch["fwd"] * (0.6 - 0.12 * u) + ch["right"] * 0.3 + Vector((0, 0, 0.05))
        return loc, tgt, 36
    if name == "teacher":
        ch = chars["teacher"]
        tgt = H["teacher"] + Vector((0, 0, -0.07))
        return tgt + ch["fwd"] * (0.95 - 0.07 * u) + ch["right"] * 0.12 + Vector((0, 0, -0.02)), tgt, 40
    if name == "pan":
        e = u * u * (3 - 2 * u)
        x = -2.5 + 2.45 * e
        return Vector((x, 1.95, 1.5)), Vector((x + 0.3, 3.8, 1.3)), 28
    if name in ("uncle2", "cop2"):
        mid = (H["cop"] + H["uncle"]) / 2
        if name == "uncle2":
            tgt = mid + Vector((0.05, 0, -0.42))
            return tgt + Vector((0.3, -2.05 + 0.1 * u, -0.02)), tgt, 30
        tgt = mid + Vector((-0.1, 0, -0.3))
        return tgt + Vector((0.18, -1.8 + 0.08 * u, 0.0)), tgt, 30
    if name == "wide":
        return Vector((1.95, -2.55, 1.6)) + Vector((-0.1, 0.18, -0.03)) * u, Vector((-0.45, 1.3, 0.85)), 24
    tgt = H.get(name, H["teacher"])
    return tgt + Vector((0.3, -1.4, 0)), tgt, 35


def episode():
    room()
    for i, (x, y) in enumerate(DESKS):
        kid_desk(x, y, chair_col=["2f62b8", "2f62b8", "3a8c4a", "2f62b8"][i % 4])
    plastic = CS.plain("chair_red", hexc("c83a2a"), rough=0.35)
    metal = CS.plain("metal2", hexc("9aa0a8"), rough=0.35, metal=0.8)
    chair(0.42, 3.84, plastic, metal, seat=0.38)

    cast = T["cast"]
    chars = {}
    for c in cast:
        n = c["name"]
        ch = load(n)
        chars[n] = ch
    H = {}
    for n, ch in chars.items():
        kind, x, y, rot, arms = LAYOUT[n]
        if kind == "stand":
            stand(ch, x, y, rot, arms)
        elif n == "uncle":
            sit(ch, x, y, rot, hip=0.47, lean=-0.18, arms=arms, legs="figure4")
        else:
            sit(ch, x, y, rot, hip=0.42, lean=0.1, arms=arms)
        CS._base(ch)
        kb = ch["body"].data.shape_keys.key_blocks
        wanted = set(CS.MOUTH_KEYS) | {k for e in CS.EXPRESSIONS.values() for k in e} | {
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookOutLeft", "eyeLookInRight", "eyeLookInLeft", "eyeLookOutRight"}
        ch["face_keys"] = [k for k in wanted if k in kb]
        build_arm_table(ch)
        H[n] = CS.head_pos(ch)
    props = {}
    if "uncle" in chars:
        props["chips"] = hold(chip_bag(), chars["uncle"], "L", offset=(0.0, 0.02, -0.02), rot=(0, 0, 0))
    if "cop" in chars:
        props["pad"] = hold(notepad(), chars["cop"], "L", offset=(0, 0.0, 0.0), rot=(math.radians(-60), 0, 0))
        props["pencil"] = hold(pencil(), chars["cop"], "R", offset=(0, 0, 0), rot=(math.radians(40), 0, 0))

    # light: the low sun through the left windows, warm bounce, ceiling panels (in room()), a soft front fill
    CS.world(hexc("dcc6a0"), 0.25)
    B.sun("sun", azimuth_deg=200, elevation_deg=24, strength=6.0, color=hexc("ffc27a"), angle_deg=1.2)
    B.area("fill", (2.6, -2.6, 2.2), (0, 0.5, 1.0), 2.0, 140, color=hexc("f6eee4"))
    B.area("backfill", (0.0, 1.4, 2.6), (-0.6, 3.8, 1.3), 2.5, 170, color=hexc("ffe8cc"))
    B.area("teacherkey", (-0.9, -1.6, 2.3), (-2.3, -2.8, 1.5), 1.2, 60, color=hexc("fff0dc"))
    B.render_settings(FPS, samples=int(T.get("samples", 24)), motion_blur=0, look="AgX - Medium High Contrast")
    scene.view_settings.exposure = -0.38
    try:
        scene.eevee.shadow_pool_size = "1024"
    except Exception as ex:
        print("shadow pool skipped:", ex)
    plan = CS.plan_motion(chars, cast)
    cam = B.camera(lens=35, fstop=4.0)
    shots = T["shots"]

    def cam_at(f):
        t = f / FPS
        si = max([i for i, s in enumerate(shots) if s["t0"] <= t] or [0])
        t1 = shots[si + 1]["t0"] if si + 1 < len(shots) else T["duration"]
        u = (t - shots[si]["t0"]) / max(0.3, t1 - shots[si]["t0"])
        return shot_cam(shots[si]["cam"], min(1.0, max(0.0, u)), chars, H)

    def apply_all(f):
        f = max(0, min(NF - 1, f))
        CS.apply_frame(chars, plan, f)
        t = f / FPS
        for n, ch in chars.items():
            pose, u = arm_frame(ch, t)
            if n == "cop":
                show = pose == "notepad" and u > 0.25
                props["pad"].hide_render = props["pencil"].hide_render = not show
        loc, tgt, lens = cam_at(f)
        CS.cam_on(cam, tgt, loc - tgt, lens, fstop=4.0)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "anchors.json"), "w") as fh:
        json.dump({}, fh)

    def on_frame(scn, depsgraph=None):
        apply_all(scn.frame_current - 1)
    bpy.app.handlers.frame_change_pre.append(on_frame)
    apply_all(0)
    if MODE != "anchors":
        # with twenty people the shaders are still compiling when the first frame renders, which comes out washed
        # out or black (Nov 27): render one throwaway still first
        scene.render.filepath = os.path.join(OUT, "warmup.png")
        bpy.ops.render.render(write_still=False)
        B.render(OUT, MODE, NF)


def load(n):
    ch = CS.load_char(n)
    CS.restyle(ch)
    career_style(ch)
    st = ch["style"]
    if st.get("shades"):
        glasses(ch, "shades")
    if st.get("catglasses"):
        glasses(ch, "cat")
    if st.get("kidglasses"):
        glasses(ch, "kid")
    if st.get("rectglasses"):
        glasses(ch, "rect")
    if st.get("cap"):
        cap(ch, kid=n.startswith("kid"))
    if st.get("mustache"):
        mustache(ch, st["mustache"])
    if st.get("badge"):
        badge(ch)
        belt(ch)
    return ch


if __name__ == "__main__":
    episode()
