"""Exam room for "Checkup" (Dec 1, Austin's Nov 25 DM of @calisthenics_arc_'s doctor's-appointment reel): the career
day kit's MakeHuman people (career_scene.py: full-resolution render, crunchy unsmoothed textures) in a code-built GP
exam room under one fluorescent panel. The old doctor sits on a stool with a clipboard; our chad (the "uncle" spec)
sits on the exam table; from the "flag" event on he is in a human flag on the balance scale's height rod, the
doctor's papers in the air and a nurse frozen in the doorway.

Run by render_cutscene.py for episodes with "scene": "checkup_scene.py":
blender -b --factory-startup -P checkup_scene.py -- timing.json out_dir MODE    (MODE: 'all' or 1-based frames)

Layout (metres): the doctor's stool at (0.3, 0.85) faces -y toward the exam table along the front wall; the chad sits
on the table's back edge at (0, -0.72) facing +y. The counter, CRT and cabinets are on the back wall (y = +2) with the
doorway at its right end; the scale stands against the left wall at (-1.62, 0.12).

The chad loads twice (seated, and in the flag) because strand hair is unparented at one base pose per character
(cutscene_scene._base); each copy is only visible on its side of the flag event.
"""
import copy, json, math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import career_scene as K           # imports cutscene_scene, which reads argv and clears the scene

CS, CH, B, LC, LS = K.CS, K.CH, K.B, K.LC, K.LS
T, NF, FPS, OUT, MODE = CS.T, CS.NF, CS.FPS, CS.OUT, CS.MODE
scene = B.scene
hexc = CS.hexc
tex_mat, speck, boxm, panel, line, disc = K.tex_mat, K.speck, K.boxm, K.panel, K.line, K.disc
RX, RY, RZ = 1.9, 2.0, 2.7
EVENTS = {name: t for t, name in T.get("events", [])}
T_FLAG = EVENTS.get("flag", 1e9)
POLE = Vector((-1.62, 0.12, 0.0))     # the scale's column
DOC = (0.3, 0.85)
UNC = (0.0, -0.72)
DOOR = (0.95, 1.8)                    # doorway in the back wall, x from .. to
NURSE = (1.36, RY - 0.12)

LS.FONT.update({
    "Z": "#####....#...#...#...#...#....#####", "X": "#...##...#.#.#...#...#.#.#...##...#",
    "1": "..#...##....#....#....#....#...###.", "2": ".###.#...#....#...#...#...#...#####",
    "3": "####.....#....#.###.....#....#####.", "4": "...#...##..#.#.#..#.#####...#....#.",
    "5": "######....####.....#....##...#.###.", "7": "#####....#...#...#....#....#....#..",
    "8": ".###.#...##...#.###.#...##...#.###.", "9": ".###.#...##...#.####....#...#.###.",
    ":": "......##...##.......##...##........", "/": "....#...#....#...#...#....#...#....",
    ".": "..............................##.##",
})


# ------------------------------------------------------------------ small builders

def cyl(name, cx, cy, z0, z1, r0, r1=None, mat=None, seg=14):
    r1 = r0 if r1 is None else r1
    ring = lambda z, r: [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), z)
                         for k in range(seg)]
    return LC.to_object(name, LC.loft([ring(z0, r0), ring(z1, r1)]), [mat])


def emit_mat(name, arr, strength):
    return tex_mat(name, arr, emit=strength)


def anatomy():
    """A wall chart of the muscles: a salmon figure with red muscle lines on cream, 48 x 72."""
    a = LC.canvas(48, 72, (238, 232, 214))
    skin, mus = (226, 150, 128), (176, 52, 44)
    disc(a, 24, 9, 6, skin)
    a[15:40, 15:33] = skin                                  # torso
    for x0, x1 in ((9, 14), (34, 39)):                      # arms
        a[16:42, x0:x1] = skin
    for x0, x1 in ((16, 23), (25, 32)):                     # legs
        a[40:68, x0:x1] = skin
    for y in (20, 25, 30, 35):
        line(a, 16, y, 32, y + 1, mus)
    line(a, 24, 16, 24, 39, mus)
    for x in (11, 36, 19, 28):
        line(a, x, 18 if x in (11, 36) else 42, x + 1, 40 if x in (11, 36) else 66, mus)
    a[0, :] = a[-1, :] = a[:, 0] = a[:, -1] = (120, 120, 126)
    return speck(a, 4, 31)


def bmi_chart():
    """Height against weight in coloured bands, green to red, with BMI on top: 64 x 48."""
    a = LC.canvas(64, 48, (244, 242, 236))
    cols = [(120, 186, 230), (110, 190, 110), (240, 210, 70), (240, 150, 60), (214, 70, 56)]
    for y in range(12, 46):
        for x in range(4, 62):
            band = int(np.clip((x - 4) / 58 * 4.4 + (45 - y) / 34 * -1.2 + 0.6, 0, 4))
            a[y, x] = cols[band]
    for x in range(4, 62, 6):
        a[12:46, x] = (230, 230, 226)
    for y in range(12, 46, 5):
        a[y, 4:62] = (230, 230, 226)
    LS.paint_text(a, "BMI", 22, 2, (40, 44, 56), 1)
    return speck(a, 3, 32)


def eye_chart():
    a = LC.canvas(40, 64, (248, 248, 244))
    k = (24, 24, 28)
    LS.paint_text(a, "E", 15, 3, k, 2)
    LS.paint_text(a, "FP", 14, 22, k, 1)
    LS.paint_text(a, "TOZ", 11, 33, k, 1)
    LS.paint_text(a, "LPED", 8, 44, k, 1)
    a[56, 6:34] = (214, 70, 56)
    return speck(a, 2, 33)


def calendar():
    a = LC.canvas(44, 52, (248, 246, 240))
    a[:12] = (200, 56, 48)
    LS.paint_text(a, "DEC", 13, 3, (250, 250, 246), 1)
    for r in range(5):
        for c in range(7):
            x, y = 3 + c * 6, 16 + r * 7
            a[y:y + 5, x:x + 5] = (226, 224, 218) if (r * 7 + c) % 7 not in (0, 6) else (214, 212, 206)
    a[16:21, 21:26] = (200, 56, 48)                       # today circled
    return speck(a, 2, 34)


def crt_screen():
    a = LC.canvas(48, 36, (18, 44, 40))
    g = (110, 230, 170)
    LS.paint_text(a, "PATIENT", 3, 3, g, 1)
    for y in (14, 19, 24, 29):
        a[y:y + 2, 3:3 + (40 - (y * 7) % 19)] = g
    return a


def sign(text, bg=(244, 242, 236), fg=(40, 64, 120)):
    w = LS.text_width(text) + 6
    a = LC.canvas(w, 13, bg)
    LS.paint_text(a, text, 3, 3, fg, 1)
    return speck(a, 2, 35)


def panel_door(name, hinge, length, height, angle_deg, mat, thick=0.04):
    bm = LC.box(-length, 0, -thick / 2, thick / 2, 0, height)
    LC.uv_box(bm, 1.0)
    ob = LC.to_object(name, bm, [mat])
    ob.location = hinge
    ob.rotation_euler = (0, 0, math.radians(angle_deg))
    return ob


# ------------------------------------------------------------------ the room

def room():
    t = LC.canvas(32, 32, (180, 186, 190))
    t[:16, :16] = t[16:, 16:] = (168, 174, 180)
    t[0, :] = t[:, 0] = t[16, :] = t[:, 16] = (150, 156, 162)
    floor = tex_mat("floor", speck(t, 7, 1), rough=0.3, spec=0.55, repeat=True)
    boxm("floor", -RX, RX, -RY, RY + 1.6, -0.05, 0.0, floor, uv=1.3)
    ceil = CS.plain("ceiling", hexc("e4e4de"), rough=0.9)
    boxm("ceiling", -RX, RX, -RY, RY + 1.6, RZ, RZ + 0.05, ceil)
    lamp = CS.plain("panel", (1, 1, 1))
    CS._bsdf(lamp).inputs["Emission Color"].default_value = (0.94, 0.97, 1.0, 1)
    CS._bsdf(lamp).inputs["Emission Strength"].default_value = 5.0
    boxm("panel", -0.65, 0.65, -0.25, 0.45, RZ - 0.025, RZ, lamp)

    wall = tex_mat("wall", speck(LC.canvas(16, 16, (192, 202, 208)), 3, 2), rough=0.85, spec=0.2, repeat=True)
    base = CS.plain("baseboard", hexc("5e6a72"), rough=0.5)
    W = 0.05
    boxm("wl", -RX - W, -RX + W, -RY, RY, 0, RZ, wall)
    boxm("wr", RX - W, RX + W, -RY, RY, 0, RZ, wall)
    boxm("wf", -RX, RX, -RY - W, -RY + W, 0, RZ, wall)
    boxm("wb", -RX, DOOR[0] - 0.06, RY - W, RY + W, 0, RZ, wall)
    boxm("wb", DOOR[1] + 0.06, RX, RY - W, RY + W, 0, RZ, wall)
    boxm("wb", DOOR[0] - 0.06, DOOR[1] + 0.06, RY - W, RY + W, 2.16, RZ, wall)
    boxm("bb", -RX + W, -RX + W + 0.015, -RY, RY, 0, 0.1, base)
    boxm("bb", RX - W - 0.015, RX - W, -RY, RY, 0, 0.1, base)
    boxm("bb", -RX, RX, -RY + W, -RY + W + 0.015, 0, 0.1, base)
    boxm("bb", -RX, DOOR[0] - 0.06, RY - W - 0.015, RY - W, 0, 0.1, base)

    # the hallway through the door: a warm corridor, so the doorway reads as a way out
    hall = tex_mat("hall", speck(LC.canvas(16, 16, (210, 202, 182)), 3, 5), rough=0.8, repeat=True)
    boxm("hallback", DOOR[0] - 1.2, DOOR[1] + 1.2, RY + 1.35, RY + 1.45, 0, RZ, hall)
    boxm("hallside", DOOR[0] - 1.25, DOOR[0] - 1.15, RY, RY + 1.4, 0, RZ, hall)
    boxm("hallside", DOOR[1] + 1.15, DOOR[1] + 1.25, RY, RY + 1.4, 0, RZ, hall)
    B.area("hall_light", ((DOOR[0] + DOOR[1]) / 2, RY + 0.75, RZ - 0.1), ((DOOR[0] + DOOR[1]) / 2, RY + 0.75, 0),
           0.9, 55, color=hexc("ffe6c2"))
    frame = CS.plain("doorframe", hexc("7c8a94"), rough=0.4)
    boxm("df", DOOR[0] - 0.06, DOOR[0], RY - 0.07, RY + 0.07, 0, 2.16, frame)
    boxm("df", DOOR[1], DOOR[1] + 0.06, RY - 0.07, RY + 0.07, 0, 2.16, frame)
    boxm("df", DOOR[0] - 0.06, DOOR[1] + 0.06, RY - 0.07, RY + 0.07, 2.1, 2.16, frame)
    d = LC.canvas(32, 64, (128, 150, 168))
    d[8:24, 9:23] = (196, 214, 224)
    d[34:37, 3:7] = (206, 200, 170)
    panel_door("doorleaf", (DOOR[1] - 0.02, RY - 0.06, 0.0), 0.83, 2.08, 92, tex_mat("door", speck(d, 4, 12)))

    # back wall: counter, cabinets, CRT, gloves, sharps box, the muscle chart
    cab = LC.canvas(32, 32, (132, 148, 160))
    cab[:, 15:17] = (104, 118, 130)
    cab[2:4, 4:12] = cab[2:4, 20:28] = (196, 200, 204)
    m_cab = tex_mat("cabinet", speck(cab, 3, 6), rough=0.45, spec=0.5)
    top = CS.plain("countertop", hexc("d6d2c6"), rough=0.4)
    boxm("cab", -0.95, 0.75, RY - 0.6, RY - W, 0, 0.86, m_cab, uv=1.1)
    boxm("top", -0.97, 0.77, RY - 0.62, RY - W, 0.86, 0.9, top)
    boxm("ucab", -0.95, 0.75, RY - 0.36, RY - W, 1.52, 2.22, m_cab, uv=1.1)
    beige = CS.plain("beige", hexc("cfc6ae"), rough=0.5)
    boxm("crt", 0.08, 0.5, RY - 0.52, RY - 0.12, 0.9, 1.28, beige)
    boxm("crtfoot", 0.18, 0.4, RY - 0.42, RY - 0.2, 0.9, 0.93, beige)
    scr = panel("crtscreen", 0.29, RY - 0.525, 1.1, 0.32, 0.25, emit_mat("crtscreen", crt_screen(), 1.6), "y-")
    scr.visible_shadow = False
    boxm("kb", 0.06, 0.5, RY - 0.62, RY - 0.53, 0.9, 0.915, beige)
    for i, c in enumerate(("6a86d6", "9a72c8", "f2f2ee")):
        m = CS.plain(f"gloves{i}", hexc(c), rough=0.6)
        boxm("gloves", -0.72 + i * 0.15, -0.6 + i * 0.15, RY - 0.3, RY - 0.08, 0.9, 1.0, m)
    sharps = CS.plain("sharps", hexc("c8322a"), rough=0.35)
    boxm("sharps", -0.92, -0.78, RY - 0.25, RY - 0.08, 0.9, 1.15, sharps)
    panel("anatomy", -1.38, RY - W - 0.006, 1.62, 0.62, 0.92, tex_mat("anatomy", anatomy(), rough=0.8), "y-")

    # left wall: the BMI chart (behind the flag) and a hand sanitiser
    panel("bmi", -RX + W + 0.006, 0.95, 1.62, 0.72, 0.54, tex_mat("bmi", bmi_chart(), rough=0.7), "x+")
    boxm("sanitiser", -RX + W, -RX + W + 0.1, -0.7, -0.58, 1.15, 1.38, CS.plain("sanit", hexc("eeeeea"), rough=0.4))

    # right wall: eye chart, a blood pressure cuff on its wall mount
    panel("eyechart", RX - W - 0.006, -0.25, 1.55, 0.42, 0.68, tex_mat("eyechart", eye_chart(), rough=0.8), "x-")
    boxm("bpmount", RX - W - 0.06, RX - W, 0.55, 0.8, 1.3, 1.55, CS.plain("bp", hexc("3c4c66"), rough=0.5))

    # front wall (behind the chad): the calendar on December, a wash-your-hands sign, a paper towel box
    panel("calendar", -0.85, -RY + W + 0.006, 1.66, 0.44, 0.52, tex_mat("calendar", calendar(), rough=0.8), "y+")
    panel("wash", 0.02, -RY + W + 0.006, 2.08, 0.6, 0.2, tex_mat("wash", sign("WASH HANDS"), rough=0.8), "y+")
    boxm("towels", 0.32, 0.62, -RY + W, -RY + W + 0.12, 1.25, 1.55, CS.plain("towelbox", hexc("e8e8e4"), rough=0.4))

    # exam table along the front wall: beige base, pale blue vinyl pad, the paper strip, a step
    vinyl = CS.plain("vinyl", hexc("8fb8c8"), rough=0.3, coat=0.2)
    paper = tex_mat("tablepaper", speck(LC.canvas(16, 16, (240, 238, 232)), 3, 7), rough=0.9, repeat=True)
    boxm("tbase", -0.8, 0.8, -1.28, -0.6, 0, 0.6, CS.plain("tbase", hexc("bdb7a4"), rough=0.5))
    boxm("tpad", -0.86, 0.86, -1.32, -0.56, 0.6, 0.78, vinyl)
    boxm("tpaper", -0.86, 0.86, -1.22, -0.6, 0.78, 0.786, paper)
    boxm("step", -0.28, 0.28, -0.56, -0.32, 0, 0.2, CS.plain("step", hexc("a8a294"), rough=0.5))

    # the doctor's stool: black seat, chrome post, a round base
    chrome = CS.plain("chrome", hexc("c8ccd2"), rough=0.2, metal=0.9)
    seatm = CS.plain("stoolseat", hexc("1c1c20"), rough=0.4)
    cyl("stoolseat", DOC[0], DOC[1], 0.48, 0.55, 0.2, mat=seatm)
    cyl("stoolpost", DOC[0], DOC[1], 0.06, 0.48, 0.025, mat=chrome)
    cyl("stoolbase", DOC[0], DOC[1], 0.02, 0.06, 0.28, 0.24, mat=chrome)

    # the balance scale against the left wall: platform, column, beam with its weight, height rod and headpiece
    white = CS.plain("scale_white", hexc("e4e4e0"), rough=0.35, metal=0.3)
    steel = CS.plain("scale_steel", hexc("aab0b6"), rough=0.25, metal=0.85)
    px, py = POLE.x, POLE.y
    boxm("platform", px - 0.12, px + 0.32, py - 0.2, py + 0.2, 0, 0.08, white)
    boxm("column", px - 0.022, px + 0.022, py - 0.022, py + 0.022, 0.08, 1.42, white)
    boxm("beam", px - 0.012, px + 0.012, py - 0.34, py + 0.08, 1.36, 1.41, steel)
    boxm("weight", px - 0.02, px + 0.02, py - 0.2, py - 0.16, 1.35, 1.42, steel)
    boxm("rod", px - 0.009, px + 0.009, py + 0.025, py + 0.043, 1.0, 2.04, steel)
    boxm("headpiece", px - 0.01, px + 0.2, py + 0.02, py + 0.05, 2.02, 2.04, steel)


# ------------------------------------------------------------------ the doctor's coat, tie and stethoscope

INCLUDE = ("spine", "clavicle", "shoulder", "upperarm", "lowerarm", "breast", "pelvis", "root", "upperleg")


def labcoat(ch):
    """A white coat as a shell over the doctor's own body: a copy of the body mesh masked to the torso, arms and upper
    thighs, pushed out along the normals after the armature, so it bends with every pose. Open in a V at the front."""
    body, rig = ch["body"], ch["rig"]
    co = CH.mixed_coords(body)
    names = {vg.index: vg.name for vg in body.vertex_groups}
    dom = np.full(len(co), "", dtype=object)
    best = np.zeros(len(co))
    for v in body.data.vertices:
        for g in v.groups:
            nm = names.get(g.group, "")
            if not nm or nm in ("body", "Left", "Right", "Mid", "HelperGeometry", "JointCubes") or nm.startswith(
                    ("Delete", "joint", "helper")):
                continue
            if g.weight > best[v.index]:
                best[v.index], dom[v.index] = g.weight, nm
    bones = rig.data.bones
    hip = bones["upperleg01.L"].head_local.z
    knee = bones["lowerleg01.L"].head_local.z
    neck = bones["neck01"].head_local.z
    waist = hip + 0.12
    keep = np.zeros(len(co), bool)
    for i, nm in enumerate(dom):
        if nm.startswith(INCLUDE):
            keep[i] = True
    keep &= co[:, 2] > knee + 0.5 * (hip - knee)
    keep &= co[:, 2] < neck - 0.02
    cy = float(np.median(co[(co[:, 2] > waist) & (co[:, 2] < neck) & (np.abs(co[:, 0]) < 0.05), 1]))
    u = np.clip((co[:, 2] - waist) / max(0.05, neck - waist), 0, 1)
    vee = (co[:, 1] < cy) & (np.abs(co[:, 0]) < 0.012 + 0.058 * u ** 1.3) & (co[:, 2] > waist)
    slit = (co[:, 1] < cy) & (np.abs(co[:, 0]) < 0.012) & (co[:, 2] <= waist)
    keep &= ~(vee | slit)
    print("labcoat: keeping", int(keep.sum()), "of", len(co), "verts; groups e.g.", sorted(set(dom[keep][:2000]))[:8])
    coat = body.copy()
    coat.data = body.data.copy()
    coat.name = f"{ch['name']}_coat"
    scene.collection.objects.link(coat)
    for m in list(coat.modifiers):
        if m.type == "MASK" and m.vertex_group != "body":
            coat.modifiers.remove(m)
    vg = coat.vertex_groups.new(name="coat")
    vg.add([int(i) for i in np.nonzero(keep)[0]], 1.0, "REPLACE")
    mk = coat.modifiers.new("coat", "MASK")
    mk.vertex_group = "coat"
    dsp = coat.modifiers.new("puff", "DISPLACE")
    dsp.direction = "NORMAL"
    dsp.mid_level = 0.0
    dsp.strength = 0.026
    sol = coat.modifiers.new("cloth", "SOLIDIFY")
    sol.thickness = 0.008
    sol.offset = 1.0
    white = K.tex_mat("labcoat", speck(LC.canvas(16, 16, (236, 236, 232)), 5, 41), rough=0.85, spec=0.25)
    coat.data.materials.clear()
    coat.data.materials.append(white)
    for p in coat.data.polygons:
        p.material_index = 0
    bpy.context.view_layer.update()
    ev = coat.evaluated_get(bpy.context.evaluated_depsgraph_get())
    print("labcoat: evaluated verts", len(ev.data.vertices), "mods", [m.type for m in coat.modifiers],
          "hide", coat.hide_render, "dims", tuple(round(x, 2) for x in coat.dimensions))
    ch["parts"].append(coat)
    return coat


def front_points(ch, z0, z1, n=10, extra=0.0):
    """Points down the front of the chest (rest pose, world), just outside the shirt."""
    co = CH.mixed_coords(ch["body"])
    mw = ch["body"].matrix_world
    pts = []
    for k in range(n):
        z = z1 + (z0 - z1) * k / (n - 1)
        band = co[(np.abs(co[:, 2] - z) < 0.01) & (np.abs(co[:, 0]) < 0.02)]
        y = float(band[:, 1].min()) if len(band) else pts[-1][1]
        pts.append((0.0, y - 0.02 - extra, z))
    return [mw @ Vector(p) for p in pts]


def tie(ch, color="5a2a1c"):
    rig = ch["rig"]
    neck = rig.data.bones["neck01"].head_local.z
    hip = rig.data.bones["upperleg01.L"].head_local.z
    pts = front_points(ch, hip + 0.2, neck - 0.035, n=9)
    m = CS.plain("tie", hexc(color), rough=0.55)
    bm = bmesh.new()
    rows = []
    for k, p in enumerate(pts):
        w = 0.012 if k == 0 else 0.015 + 0.017 * k / (len(pts) - 1)
        rows.append([bm.verts.new((p.x - w, p.y, p.z)), bm.verts.new((p.x + w, p.y, p.z))])
    tip = bm.verts.new((pts[-1].x, pts[-1].y, pts[-1].z - 0.035))
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], a[1], b[1], b[0]))
    bm.faces.new((rows[-1][0], rows[-1][1], tip))
    ob = LC.to_object(f"{ch['name']}_tie", bm, [m])
    sol = ob.modifiers.new("thick", "SOLIDIFY")
    sol.thickness = 0.004
    K.attach(ob, rig, "spine01")
    return ob


def stethoscope(ch):
    """Black tubing around the back of the neck and down both sides of the coat, a steel chest piece on one end."""
    rig = ch["rig"]
    co = CH.mixed_coords(ch["body"])
    mw = ch["body"].matrix_world
    zn = rig.data.bones["neck01"].head_local.z - 0.02
    ring = co[np.abs(co[:, 2] - zn) < 0.012]
    c = ring.mean(axis=0)
    r = float(np.percentile(np.linalg.norm(ring[:, :2] - c[:2], axis=1), 90)) + 0.035
    path = []
    for k in range(13):                                  # from the front left, round the back, to the front right
        a = math.radians(-60 + 300 * k / 12)
        path.append((c[0] + r * math.cos(a) * 1.15, c[1] + r * math.sin(a), zn - 0.01 + 0.012 * math.sin(math.pi * k / 12)))
    path = path[::-1]
    front = float(co[(np.abs(co[:, 2] - (zn - 0.15)) < 0.02) & (np.abs(co[:, 0]) < 0.12), 1].min()) - 0.035
    left = [(0.075, front, zn - 0.08), (0.08, front - 0.005, zn - 0.2)]
    right = [(-0.075, front, zn - 0.08), (-0.07, front - 0.005, zn - 0.17)]
    pts = right[::-1] + path + left
    cu = bpy.data.curves.new("steth", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.0045
    cu.bevel_resolution = 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        w = mw @ Vector(q)
        p.co = (w.x, w.y, w.z, 1)
    ob = bpy.data.objects.new(f"{ch['name']}_steth", cu)
    scene.collection.objects.link(ob)
    ob.data.materials.append(CS.plain("tubing", hexc("16161a"), rough=0.45))
    steel = CS.plain("stethsteel", hexc("c8ccd0"), rough=0.2, metal=0.9)
    end = mw @ Vector(left[-1])
    bell = cyl("stethbell", 0, 0, -0.008, 0.008, 0.02, mat=steel)
    bell.location = end + Vector((0, -0.005, -0.015))
    bell.rotation_euler = (math.radians(90), 0, 0)
    for o in (ob, bell):
        K.attach(o, rig, "spine01")
    return ob


def clipboard():
    board = CS.plain("clipboard", hexc("7a5a38"), rough=0.5)
    pap = LC.canvas(24, 32, (246, 244, 238))
    for y in range(6, 30, 3):
        pap[y, 3:3 + 12 + (y * 5) % 8] = (150, 156, 176)
    pm = tex_mat("cbpaper", pap, rough=0.9, spec=0.1)
    clip = CS.plain("clip", hexc("b8bcc2"), rough=0.25, metal=0.9)
    bm = LC.box(-0.115, 0.115, -0.004, 0.004, -0.155, 0.155)
    for f in bm.faces:
        f.material_index = 0
    sheet = bmesh.new()
    vs = [sheet.verts.new(p) for p in ((-0.105, -0.0045, -0.145), (0.105, -0.0045, -0.145), (0.105, -0.0045, 0.13),
                                        (-0.105, -0.0045, 0.13))]
    f = sheet.faces.new(vs)
    uv = sheet.loops.layers.uv.verify()
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    K._merge(bm, sheet, 1)
    K._merge(bm, LC.box(-0.04, 0.04, -0.012, 0.004, 0.125, 0.16), 2)
    return LC.to_object("clipboard", bm, [board, pm, clip])


def pen():
    m = CS.plain("pen", hexc("1c2a5a"), rough=0.3)
    return LC.to_object("pen", LC.box(-0.0045, 0.0045, -0.0045, 0.0045, -0.07, 0.07, taper=0.5), [m])


def papers():
    """Five loose sheets that fly off the doctor's lap on the flag, then settle on the floor."""
    pap = LC.canvas(24, 32, (246, 244, 238))
    for y in range(5, 30, 3):
        pap[y, 3:3 + 10 + (y * 7) % 9] = (150, 156, 176)
    m = tex_mat("loosepaper", pap, rough=0.9, spec=0.1)
    obs = []
    for i in range(5):
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in ((-0.105, -0.145, 0), (0.105, -0.145, 0), (0.105, 0.145, 0), (-0.105, 0.145, 0))]
        f = bm.faces.new(vs)
        uv = bm.loops.layers.uv.verify()
        for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            l[uv].uv = c
        ob = LC.to_object(f"paper{i}", bm, [m])
        sol = ob.modifiers.new("t", "SOLIDIFY")
        sol.thickness = 0.001
        obs.append(ob)
    return obs


PAPER_FLIGHT = [  # start offset from the lap, velocity (m/s), spin (rad/s), flutter phase
    ((-0.05, -0.1, 0.1), (-0.5, -0.35, 1.7), (5.0, 2.0, 3.0), 0.0),
    ((0.05, -0.05, 0.12), (0.35, -0.55, 2.0), (-4.0, 3.0, -2.0), 1.3),
    ((0.0, -0.15, 0.08), (-0.15, -0.75, 1.4), (3.0, -5.0, 1.0), 2.1),
    ((-0.1, 0.0, 0.14), (-0.8, -0.1, 1.2), (-2.5, -3.0, 4.0), 0.7),
    ((0.1, -0.08, 0.1), (0.7, -0.25, 1.55), (4.5, 1.5, -3.0), 2.8),
]


def paper_at(ob, i, t, origin):
    if t < 0:
        ob.hide_render = True
        return
    ob.hide_render = False
    off, v, w, ph = PAPER_FLIGHT[i]
    k, g = 1.6, 3.4                                       # air drag and the slow fall of a sheet
    e = (1 - math.exp(-k * t)) / k
    x = origin.x + off[0] + v[0] * e + 0.06 * math.sin(3.1 * t + ph)
    y = origin.y + off[1] + v[1] * e
    z = origin.z + off[2] + v[2] * e - g * (t / k - e / k)
    rest = z <= 0.004
    z = max(0.002 + 0.0015 * i, z)
    damp = math.exp(-0.8 * t)
    if rest:
        rot = (0.0, 0.0, w[2] * 0.4 + ph)
    else:
        rot = (w[0] * e * damp + 0.6 * math.sin(4 * t + ph), w[1] * e * damp, w[2] * e)
    ob.location = (x, y, z)
    ob.rotation_euler = rot


# ------------------------------------------------------------------ people

K.ARM_POSES.update({
    "shock": K._sym((0.72, -0.42, -0.55), (0.55, -0.62, 0.56), (0.5, -0.5, 0.7)),
    "lap2": K._sym((0.16, -0.25, -1), (-0.05, -0.95, -0.4)),
})
CS.EXPRESSIONS.update({
    "shock": {"jawOpen": 0.45, "mouthFunnel": 0.3, "eyeWideLeft": 0.9, "eyeWideRight": 0.9, "browInnerUp": 0.85,
              "browOuterUpLeft": 0.7, "browOuterUpRight": 0.7},
})


def load(n):
    ch = K.load(n)
    if n == "gp":
        labcoat(ch)
        tie(ch)
        stethoscope(ch)
    return ch


def flag_pose(ch):
    """A human flag on the scale's height rod: the body horizontal, chest to the camera (-y), head toward the pole,
    left side up; top (left) arm up the rod, bottom (right) arm locked down it; hands gripping."""
    rig = ch["rig"]
    ch["rot"] = 0.0
    rig.rotation_mode = "XYZ"
    rig.rotation_euler = (0, math.radians(-90), 0)
    rig.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for s, d in (("L", (-0.5, 0.0, 0.87)), ("R", (-0.52, 0.0, -0.85))):
        for b in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02"):
            CS.point_bone(rig, f"{b}.{s}", d)
        CS.point_bone(rig, f"wrist.{s}", (d[0] * 0.3, -0.2, d[2]))
    for s in ("L", "R"):                                 # legs together, straight out
        for b in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02"):
            CS.point_bone(rig, f"{b}.{s}", (1.0, 0.0, 0.03 if s == "L" else -0.03))
        CS.point_bone(rig, f"foot.{s}", (0.55, -0.83, 0.0))
    CS.point_bone(rig, "head", (-1.0, -0.12, 0.0))
    CS.relax_hands(rig, amount=1.25)
    bpy.context.view_layer.update()
    hands = [rig.matrix_world @ rig.pose.bones[f"wrist.{s}"].tail for s in "LR"]
    mid = (hands[0] + hands[1]) / 2
    rig.location = (POLE.x - mid.x + 0.03, POLE.y - mid.y + 0.035, 1.02 - mid.z)
    bpy.context.view_layer.update()
    ch["default_arms"] = "flag"
    ch["arm_table"] = {}


def shot_cam(name, u, H, F):
    """(location, target, lens) per shot; u runs 0..1 through it for slow pushes."""
    if name == "open":            # the "pov" of the hook: from the chad's eyes on the table, down at the doctor
        tgt = Vector((DOC[0], DOC[1], 1.08))
        return Vector((0.08, -0.42 + 0.06 * u, 1.56)), tgt, 30
    if name == "unc":             # over the doctor's right shoulder onto the chad on the table
        tgt = H["uncle"] + Vector((0, 0, -0.05))
        return Vector((0.62, 1.05, 1.42)), tgt, 40
    if name == "doc":
        tgt = H["gp"] + Vector((0, 0, -0.07))         # from chest height: his face reads even while he reads
        return tgt + Vector((-0.22, -1.15 + 0.08 * u, -0.1)), tgt, 40
    if name == "doc_write":
        tgt = H["gp"] + Vector((0.02, 0, -0.14))
        return tgt + Vector((0.16, -1.0, -0.08)), tgt, 38
    if name == "flag_wide":       # the big moment: the room, the flag across it, papers, the nurse in the door
        tgt = Vector((0.0, 0.64, 1.05))
        return Vector((1.72, -1.82, 1.3)) + Vector((-0.06, 0.08, -0.01)) * u, tgt, 18
    if name == "doc_up":          # from the doorway side, clear of the flag, looking a little up at him
        tgt = H["gp"] + Vector((0, 0, -0.06))
        return tgt + Vector((0.75, -0.7, -0.14)), tgt, 40
    if name == "flag_med":        # his face at the rod end, the BMI chart behind him
        tgt = Vector((-1.08, 0.16, 1.0))
        return Vector((-1.08, -1.88 + 0.08 * u, 1.1)), tgt, 28
    return Vector((0, -1.8, 1.4)), H.get("gp", Vector((0, 0, 1))), 30


def hide(objs, flag):
    for o in objs:
        o.hide_render = flag


def owned(ch):
    rig = ch["rig"]
    obs = [rig, ch["body"]] + ch["parts"] + [o for o, _ in ch.get("strands", [])]
    obs += [o for o in bpy.data.objects if o.parent == rig]
    return list(dict.fromkeys(obs))


def episode():
    room()
    cast = list(T["cast"])
    chars = {}
    for c in cast:
        chars[c["name"]] = load(c["name"])
    chars["uncle_flag"] = load("uncle")
    T["chars"]["uncle_flag"] = copy.deepcopy(T["chars"]["uncle"])
    cast.append({"name": "uncle_flag"})
    # after the flag, whoever looked at the seated chad looks at the one on the rod
    for n, d in T["chars"].items():
        d["look"] = [[t, "uncle_flag" if (tg == "uncle" and t >= T_FLAG - 0.05) else tg] for t, tg in d.get("look", [])]

    K.sit(chars["gp"], DOC[0], DOC[1], 0, hip=0.64, lean=0.12, arms="notepad")
    K.sit(chars["uncle"], UNC[0], UNC[1], 180, hip=0.875, lean=-0.04, arms="lap2")
    K.stand(chars["nurse"], NURSE[0], NURSE[1], -35, "shock")
    flag_pose(chars["uncle_flag"])
    H = {}
    for n, ch in chars.items():
        CS._base(ch)
        kb = ch["body"].data.shape_keys.key_blocks
        wanted = set(CS.MOUTH_KEYS) | {k for e in CS.EXPRESSIONS.values() for k in e} | {
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookOutLeft", "eyeLookInRight", "eyeLookInLeft", "eyeLookOutRight"}
        ch["face_keys"] = [k for k in wanted if k in kb]
        if n != "uncle_flag":
            K.build_arm_table(ch)
        H[n] = CS.head_pos(ch)
    rig_f = chars["uncle_flag"]["rig"]
    if os.environ.get("FLAG_DEBUG"):
        for bn in ("root", "spine05", "spine01", "neck01", "head", "upperarm01.L", "wrist.L", "upperarm01.R", "wrist.R",
                   "upperleg01.L", "lowerleg01.L", "foot.L"):
            pb = rig_f.pose.bones[bn]
            print("FLAGDBG", bn, tuple(round(v, 2) for v in rig_f.matrix_world @ pb.head),
                  tuple(round(v, 2) for v in rig_f.matrix_world @ pb.tail))
        print("FLAGDBG rig", tuple(rig_f.location), tuple(rig_f.rotation_euler), rig_f.rotation_mode, rig_f.parent)
    F = {"flag": rig_f.matrix_world @ rig_f.pose.bones["spine03"].head}
    props = {"board": K.hold(clipboard(), chars["gp"], "L", offset=(0.0, 0.0, 0.0), rot=(math.radians(-70), 0, 0)),
             "pen": K.hold(pen(), chars["gp"], "R", offset=(0, 0, 0), rot=(math.radians(40), 0, 0))}
    sheets = papers()
    lap = H["gp"] + Vector((0.0, -0.32, -0.55))

    # light: one fluorescent panel overhead (the motivated source), a soft fill from the table side, the hallway
    CS.world(hexc("b4bec6"), 0.22)
    B.area("panel_key", (0.0, 0.1, RZ - 0.06), (0.0, 0.1, 0.0), 1.3, 210, color=hexc("eef3ff"), size_y=0.7)
    B.area("fill", (0.4, -1.7, 1.9), (0.2, 0.6, 1.1), 1.6, 70, color=hexc("f4f0ea"))
    B.area("rim", (-1.4, 1.8, 2.2), (-0.6, 0.0, 1.1), 1.2, 55, color=hexc("dfe8f4"))
    B.render_settings(FPS, samples=int(T.get("samples", 24)), motion_blur=0, look="AgX - Medium High Contrast")
    scene.view_settings.exposure = -0.3
    try:
        scene.eevee.shadow_pool_size = "1024"
    except Exception as ex:
        print("shadow pool skipped:", ex)
    plan = CS.plan_motion(chars, cast)
    for fr in plan["uncle_flag"]:                       # the flag holds still: face only, no head turns or sway
        fr["yaw"] = fr["pitch"] = fr["roll"] = fr["lean"] = 0.0
    cam = B.camera(lens=35, fstop=4.0)
    shots = T["shots"]
    own = {n: owned(ch) for n, ch in chars.items()}
    table = [o for o in bpy.data.objects if o.name.split(".")[0] in ("tbase", "tpad", "tpaper", "step")]

    def cam_at(f):
        t = f / FPS
        si = max([i for i, s in enumerate(shots) if s["t0"] <= t] or [0])
        t1 = shots[si + 1]["t0"] if si + 1 < len(shots) else T["duration"]
        u = (t - shots[si]["t0"]) / max(0.3, t1 - shots[si]["t0"])
        return shot_cam(shots[si]["cam"], min(1.0, max(0.0, u)), H, F)

    def apply_all(f):
        f = max(0, min(NF - 1, f))
        t = f / FPS
        flagged = t >= T_FLAG
        hide(own["uncle"], flagged)
        hide(own["uncle_flag"], not flagged)
        hide(own["nurse"], not flagged)
        CS.apply_frame(chars, plan, f)
        for n, ch in chars.items():
            if n != "uncle_flag":
                K.arm_frame(ch, t)
        for i, ob in enumerate(sheets):
            paper_at(ob, i, t - T_FLAG, lap)
        loc, tgt, lens = cam_at(f)
        si = max([i for i, s in enumerate(shots) if s["t0"] <= t] or [0])
        hide(table, shots[si]["cam"] == "flag_wide")
        CS.cam_on(cam, tgt, loc - tgt, lens, fstop=4.0)

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "anchors.json"), "w") as fh:
        json.dump({}, fh)

    def on_frame(scn, depsgraph=None):
        apply_all(scn.frame_current - 1)
    bpy.app.handlers.frame_change_pre.append(on_frame)
    apply_all(0)
    if MODE != "anchors":
        scene.render.filepath = os.path.join(OUT, "warmup.png")
        bpy.ops.render.render(write_still=False)
        B.render(OUT, MODE, NF)


if __name__ == "__main__":
    episode()
