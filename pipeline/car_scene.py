"""A car at night for "Wrapped" (Dec 2, ops/director.md): the career-day kit's people (career_scene.py look) in a
code-built cabin. The employed friend drives, the chad rides shotgun. The car stands still and the world moves past it
at about 50 km/h: sodium streetlights on poles cross the cabin every `period` seconds (the same timing as the road sound
in render_cutscene.road_sound), lit city blocks slide by, and following cars' headlights sit in the rear window. Light
sweeps through the windows across both faces, the dash and the phone glow from below, and Eevee motion blur streaks
everything outside.

Run by render_cutscene.py for episodes with "scene": "car_scene.py":
blender -b --factory-startup -P car_scene.py -- timing.json out_dir MODE    (MODE: 'all' or 1-based frames)

Car coordinates (metres): the car faces -y, the cabin floor is z = 0 and the road is z = -0.36. Seen from inside facing
forward, +x is the left: the driver sits at x = +0.38 (US left-hand drive), the chad at x = -0.38.
"""
import json, math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import career_scene as K           # imports cutscene_scene, which reads argv and clears the scene

CS, CH, B, LC, LS = K.CS, K.CH, K.B, K.LC, K.LS
T, NF, FPS, OUT, MODE = CS.T, CS.NF, CS.FPS, CS.OUT, CS.MODE
scene = B.scene
hexc = CS.hexc
tex_mat, speck, boxm, panel = K.tex_mat, K.speck, K.boxm, K.panel
EVENTS = {name: t for t, name in T.get("events", [])}
SL = T.get("streetlights", {})
PERIOD, PHASE = SL.get("period", 1.45), SL.get("phase", 0.35)
SPEED = 14.0                                  # m/s, about 50 km/h
ROAD = -0.36
DRIVER, SHOTGUN = (0.38, 0.06), (-0.38, 0.06)
LS.FONT.update({
    "1": "..#...##....#....#....#....#...###.", "2": ".###.#...#....#...#...#...#...#####",
    "3": "####.....#....#.###.....#....#####.", "4": "...#...##..#.#.#..#.#####...#....#.",
    "5": "######....####.....#....##...#.###.", "7": "#####....#...#...#....#....#....#..",
    "8": ".###.#...##...#.###.#...##...#.###.", "9": ".###.#...##...#.####....#...#.###.",
})


def emit(name, color, strength):
    m = CS.plain(name, color)
    b = CS._bsdf(m)
    b.inputs["Emission Color"].default_value = (*color, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def beam(name, p0, p1, w, d, mat):
    """A box of width w and depth d along the segment p0 -> p1 (pillars, poles)."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    bm = LC.box(-w / 2, w / 2, -d / 2, d / 2, 0, L)
    ob = LC.to_object(name, bm, [mat])
    q = Vector((0, 0, 1)).rotation_difference((p1 - p0).normalized())
    ob.matrix_world = Matrix.Translation(p0) @ q.to_matrix().to_4x4()
    return ob


def cyl(name, z0, z1, r, mat, seg=16):
    ring = lambda z: [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)]
    return LC.to_object(name, LC.loft([ring(z0), ring(z1)]), [mat])


# ------------------------------------------------------------------ textures

def gauges():
    a = LC.canvas(64, 24, (6, 10, 18))
    cyan, amber = (90, 200, 255), (255, 170, 60)
    for cx in (14, 50):
        for k in range(28):
            ang = math.pi * (0.85 + 1.3 * k / 27)
            x, y = int(cx + 9 * math.cos(ang)), int(12 - 9 * math.sin(ang))
            if 0 <= x < 64 and 0 <= y < 24:
                a[y, x] = cyan
    K.line(a, 14, 12, 19, 6, amber)
    K.line(a, 50, 12, 46, 7, amber)
    LS.paint_text(a, "45", 26, 9, cyan, 1)
    return a


def nav_screen():
    a = LC.canvas(40, 26, (10, 16, 28))
    for y in range(0, 26, 5):
        a[y, :] = (22, 32, 50)
    for x in range(0, 40, 7):
        a[:, x] = (22, 32, 50)
    K.line(a, 4, 22, 18, 12, (70, 160, 255), w=2)
    K.line(a, 18, 12, 34, 4, (70, 160, 255), w=2)
    K.disc(a, 18, 12, 2, (255, 255, 255))
    return a


def city_windows(seed, w=24, h=64):
    r = np.random.default_rng(seed)
    a = LC.canvas(w, h, (8, 9, 14))
    warm, cool = (255, 196, 120), (160, 200, 255)
    for y in range(2, h - 2, 3):
        for x in range(1, w - 1, 3):
            if r.random() < 0.42:
                a[y:y + 2, x:x + 2] = warm if r.random() < 0.75 else cool
    return a


# ------------------------------------------------------------------ the car

def cabin():
    plastic = CS.plain("dashplastic", hexc("16171a"), rough=0.55)
    trim = CS.plain("trim", hexc("26272b"), rough=0.5)
    fabric = tex_mat("seatfabric", speck(LC.canvas(16, 16, (34, 34, 38)), 6, 51), rough=0.9, repeat=True)
    head = CS.plain("headliner", hexc("3a3a3e"), rough=0.95)
    chrome = CS.plain("carchrome", hexc("9aa0a8"), rough=0.25, metal=0.9)

    boxm("floor", -0.8, 0.8, -1.25, 1.35, -0.06, 0.0, CS.plain("carpet", hexc("111114"), rough=1.0))
    # dashboard, binnacle with gauges, centre screen, vents
    boxm("dash", -0.8, 0.8, -1.2, -0.8, 0.42, 0.8, plastic)
    boxm("dashtop", -0.8, 0.8, -1.25, -0.86, 0.8, 0.86, trim)
    boxm("binnacle", 0.18, 0.58, -0.9, -0.78, 0.8, 0.92, plastic)
    g = panel("gauges", 0.38, -0.775, 0.85, 0.34, 0.11, emit("gaugesm", (1, 1, 1), 0.0), "y+")
    g.data.materials[0] = tex_mat("gauges", gauges(), emit=2.2)
    g.visible_shadow = False
    nav = panel("nav", 0.0, -0.795, 0.7, 0.24, 0.15, tex_mat("nav", nav_screen(), emit=1.4), "y+")
    nav.visible_shadow = False
    for x in (-0.5, -0.07, 0.07):
        boxm("vent", x - 0.05, x + 0.05, -0.81, -0.79, 0.74, 0.78, chrome)
    # steering wheel and column
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.017, major_segments=40, minor_segments=10)
    wheel = bpy.context.active_object
    wheel.name = "wheel"
    wheel.data.materials.append(CS.plain("wheelm", hexc("101012"), rough=0.45))
    wheel.location = (DRIVER[0], -0.5, 0.86)
    wheel.rotation_euler = (math.radians(68), 0, 0)
    col = beam("column", (DRIVER[0], -0.84, 0.78), (DRIVER[0], -0.52, 0.85), 0.07, 0.07, plastic)
    boxm("hub", DRIVER[0] - 0.06, DRIVER[0] + 0.06, -0.53, -0.49, 0.82, 0.9, plastic)
    # seats: cushion, reclined back, headrest
    for name, x in (("drv", DRIVER[0]), ("pas", SHOTGUN[0])):
        boxm(f"{name}cush", x - 0.25, x + 0.25, -0.28, 0.3, 0.14, 0.28, fabric)
        back = boxm(f"{name}back", -0.25, 0.25, -0.06, 0.06, 0.0, 0.78, fabric)
        back.location = (x, 0.32, 0.26)
        back.rotation_euler = (math.radians(-14), 0, 0)
        hr = boxm(f"{name}hr", -0.13, 0.13, -0.05, 0.05, 0.0, 0.2, fabric)
        hr.location = (x, 0.5, 1.05)
        hr.rotation_euler = (math.radians(-10), 0, 0)
    boxm("console", -0.12, 0.12, -0.8, 0.42, 0.0, 0.48, plastic)
    boxm("shifter", -0.02, 0.02, -0.4, -0.36, 0.48, 0.6, chrome)
    # doors below the windows, armrests
    for s in (-1, 1):
        boxm("door", s * 0.8 - 0.03, s * 0.8 + 0.03, -0.85, 0.95, 0.0, 0.82, trim)
        boxm("arm", s * 0.74 - 0.04, s * 0.74 + 0.04, -0.3, 0.3, 0.55, 0.6, plastic)
        boxm("sill", s * 0.8 - 0.04, s * 0.8 + 0.04, -0.9, 1.3, 0.8, 0.84, plastic)
        # pillars: A (windscreen), B (behind the front seats), C (rear)
        beam("Apillar", (s * 0.76, -0.88, 0.83), (s * 0.68, -0.36, 1.4), 0.07, 0.06, trim)
        beam("Bpillar", (s * 0.78, 0.52, 0.83), (s * 0.72, 0.52, 1.4), 0.1, 0.12, trim)
        beam("Cpillar", (s * 0.78, 1.28, 0.83), (s * 0.66, 0.98, 1.4), 0.12, 0.1, trim)
    boxm("roof", -0.8, 0.8, -0.4, 1.05, 1.4, 1.45, head)
    boxm("rearshelf", -0.8, 0.8, 1.05, 1.32, 0.82, 0.86, plastic)
    boxm("rearbench", -0.75, 0.75, 0.72, 1.2, 0.2, 0.42, fabric)
    boxm("rearback", -0.75, 0.75, 1.12, 1.26, 0.42, 0.95, fabric)
    boxm("mirror", -0.11, 0.11, -0.42, -0.38, 1.24, 1.31, plastic)
    # outside: a glossy black hood and front fenders, so the hood-mount two-shot has a car under it and the
    # streetlights slide across the paint
    paint = CS.plain("paint", hexc("030304"), rough=0.3, metal=0.0, coat=0.6)
    boxm("hood", -0.84, 0.84, -2.5, -0.88, 0.74, 0.84, paint)
    for sx in (-1, 1):
        boxm("fender", sx * 0.8 - 0.04, sx * 0.8 + 0.04, -2.5, -0.88, 0.2, 0.86, paint)
    boxm("cowl", -0.8, 0.8, -0.95, -0.86, 0.8, 0.88, CS.plain("cowl", hexc("08090b"), rough=0.6))
    for x in (-0.32, 0.22):
        beam("wiper", (x, -0.93, 0.87), (x + 0.42, -0.9, 0.9), 0.015, 0.012, CS.plain("wiperm", hexc("050506"), rough=0.6))
    # windscreen and side glass: faint reflective panes, so the streetlights slide across them
    glass = CS.plain("glass", hexc("8ea4b8"), rough=0.04)
    b = CS._bsdf(glass)
    b.inputs["Alpha"].default_value = 0.07
    try:
        glass.surface_render_method = "BLENDED"
    except Exception:
        pass
    for o in (LS.quad("windscreen", [(-0.74, -0.87, 0.84), (0.74, -0.87, 0.84), (0.66, -0.37, 1.39), (-0.66, -0.37, 1.39)], glass),):
        o.visible_shadow = False


def world_outside():
    """Road, lane lines, streetlights, city blocks, following headlights. Returns per-frame updaters."""
    asphalt = tex_mat("asphalt", speck(LC.canvas(16, 16, (22, 22, 26)), 6, 61), rough=0.22, spec=0.6, repeat=True)
    boxm("road", -14, 14, -260, 140, ROAD - 0.05, ROAD, asphalt, uv=0.6)
    curb = CS.plain("curb", hexc("2c2c30"), rough=0.7)
    for s in (-1, 1):
        boxm("curb", s * 7.0 - 0.2, s * 7.0 + 0.2, -260, 140, ROAD, ROAD + 0.15, curb)
        boxm("walk", s * 7.2, s * 10.5, -260, 140, ROAD, ROAD + 0.14, CS.plain("walk", hexc("1e1e22"), rough=0.8))
    white = CS.plain("lane", hexc("c8c8c0"), rough=0.5)
    dashes = []
    for k in range(26):
        for x in (-1.85, 1.85):
            o = boxm("dash", x - 0.06, x + 0.06, -1.5, 1.5, ROAD + 0.002, ROAD + 0.006, white)
            dashes.append((o, k))
    sodium = hexc("ff9a3c")
    pole_m = CS.plain("pole", hexc("2a2a2e"), rough=0.6)
    lamp_m = emit("lamphead", (1.0, 0.72, 0.42), 40.0)
    lights = []
    for side, x, offs, power in ((-1, -5.6, 0.0, 1.0), (1, 5.6, 0.5, 0.55)):
        for k in range(7):
            pole = cyl(f"pole{side}{k}", ROAD, 6.4, 0.09, pole_m)
            arm = beam(f"arm{side}{k}", (0, 0, 6.3), (-side * 1.6, 0, 6.5), 0.08, 0.08, pole_m)
            arm.parent = pole
            head_ = boxm(f"lamp{side}{k}", -0.35, 0.35, -0.18, 0.18, 6.4, 6.5, lamp_m)
            head_.parent = pole
            head_.location = (-side * 1.55, 0, -ROAD * 0)
            ld = bpy.data.lights.new(f"sl{side}{k}", "POINT")
            ld.energy = 9000 * power
            ld.color = sodium
            ld.shadow_soft_size = 0.35
            try:
                ld.use_custom_distance = True
                ld.cutoff_distance = 40
            except Exception:
                pass
            lo = bpy.data.objects.new(f"sl{side}{k}", ld)
            scene.collection.objects.link(lo)
            lights.append({"pole": pole, "light": lo, "x": x, "lamp_x": x - side * 1.55, "offs": offs, "slot": k,
                           "power": power, "base": ld.energy})
    blocks = []
    for side in (-1, 1):
        r = np.random.default_rng(70 + side)
        y = -200.0
        i = 0
        while y < 120:
            d = float(r.uniform(14, 26))
            h = float(r.uniform(8, 30))
            m = tex_mat(f"win{side}{i}", city_windows(100 + i * 3 + side), emit=1.6, repeat=True)
            x0 = side * float(r.uniform(13, 17))
            o = boxm(f"block{side}{i}", min(x0, x0 + side * 10), max(x0, x0 + side * 10), 0, d - 2, ROAD, ROAD + h, m,
                     uv=0.12)
            blocks.append((o, y))
            y += d
            i += 1
    span = 320.0
    hl = emit("headlight", (1.0, 0.96, 0.9), 60.0)
    tl = emit("taillight", (1.0, 0.08, 0.06), 25.0)
    cars = []
    for k, (x, y0, m) in enumerate([(1.75, 26.0, hl), (-1.9, 48.0, hl), (1.8, -30.0, tl), (-4.6, -70.0, tl)]):
        pair = []
        for dx in (-0.65, 0.65):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, segments=12, ring_count=8, location=(x + dx, y0, ROAD + 0.75))
            o = bpy.context.active_object
            o.data.materials.append(m)
            o.visible_shadow = False
            pair.append(o)
        cars.append((pair, y0, x))

    def update(t):
        # lane dashes scroll back at road speed
        for o, k in dashes:
            yy = ((-120 + 9.0 * k + SPEED * t) % 234.0) - 120
            o.location = (0, yy, 0)
        # streetlights: the right-hand (chad's side) light k crosses the cabin at PHASE + k * PERIOD
        for L in lights:
            tc0 = PHASE + L["offs"] * PERIOD
            n = math.floor((t - tc0) / PERIOD)
            k = n + L["slot"] - 3                          # this pole's crossing number
            tc = tc0 + k * PERIOD
            yy = (t - tc) * SPEED
            L["pole"].location = (L["x"], yy, 0)
            L["light"].location = (L["lamp_x"], yy, ROAD + 6.35)
            boost = 1.0
            if "punch" in EVENTS and abs(tc - (EVENTS["punch"] + 0.3)) < PERIOD / 2 and L["offs"] == 0.0:
                boost = 1.7                                # the punchline light
            L["light"].data.energy = L["base"] * boost
        # city blocks
        for o, y0 in blocks:
            yy = ((y0 + SPEED * t + 200) % span) - 200
            o.location = (0, yy, 0)
        # following cars keep their distance with a little drift; the far taillights hold
        for pair, y0, x in cars:
            dy = 1.5 * math.sin(t * 0.4 + y0)
            for o, dx in zip(pair, (-0.65, 0.65)):
                o.location = (x + dx, y0 + dy, ROAD + 0.75)
    return update


# ------------------------------------------------------------------ people

K.ARM_POSES.update({
    "wheel": K._sym((0.22, -0.72, -0.66), (-0.18, -0.82, 0.55), (-0.25, -0.75, 0.6)),
    "phone": {"L": ((0.42, -0.62, -0.66), (0.6, -0.55, 0.58), (0.55, -0.35, 0.75)),
              "R": ((-0.14, -0.2, -1), (0.05, -0.95, -0.35), (0.05, -0.95, -0.35))},
    "lap2": K._sym((0.16, -0.25, -1), (-0.05, -0.95, -0.4)),
})


def car_legs(ch):
    rig = ch["rig"]
    R = Matrix.Rotation(ch["rot"], 3, "Z")
    for s in ("L", "R"):
        sx = 1 if s == "L" else -1
        CS.point_bone(rig, f"upperleg01.{s}", R @ Vector((0.07 * sx, -1, 0.14)))
        CS.point_bone(rig, f"upperleg02.{s}", R @ Vector((0.06 * sx, -1, 0.14)))
        CS.point_bone(rig, f"lowerleg01.{s}", R @ Vector((0.03 * sx, -0.7, -0.72)))
        CS.point_bone(rig, f"lowerleg02.{s}", R @ Vector((0.03 * sx, -0.7, -0.72)))
        CS.point_bone(rig, f"foot.{s}", R @ Vector((0, -0.85, -0.5)))
    bpy.context.view_layer.update()


def phone():
    body = CS.plain("phonebody", hexc("141416"), rough=0.3)
    screen = emit("phonescreen", (1.0, 0.45, 0.7), 3.0)
    bm = LC.box(-0.037, 0.037, -0.004, 0.004, -0.078, 0.078)
    for f in bm.faces:
        f.material_index = 0
    scr = bmesh.new()
    vs = [scr.verts.new(p) for p in ((-0.033, -0.0045, -0.072), (0.033, -0.0045, -0.072), (0.033, -0.0045, 0.072),
                                      (-0.033, -0.0045, 0.072))]
    scr.faces.new(vs)
    K._merge(bm, scr, 1)
    return LC.to_object("phone", bm, [body, screen])


def shot_cam(name, u, H):
    mid = (H["uncle"] + H["suit"]) / 2
    if name == "dash":            # hood mount: back through the windscreen at both of them, the dash low in frame
        tgt = mid + Vector((0.0, 0.0, 0.04))
        return Vector((0.0, -1.66, mid.z + 0.04)), tgt, 26, 4.0
    if name in ("unc", "unc_push"):   # from in front of the driver's seat, at his eye line
        tgt = H["uncle"] + Vector((0.0, 0.0, -0.01))
        loc = Vector((0.24, -0.42, H["uncle"].z + 0.03))
        push = 0.12 * u if name == "unc_push" else 0.0
        return loc + (tgt - loc) * push, tgt, 28, 2.2
    if name == "friend":
        tgt = H["suit"] + Vector((0.0, 0.0, -0.01))
        return Vector((-0.24, -0.42, H["suit"].z + 0.03)), tgt, 28, 2.2
    return Vector((0.0, -1.62, 1.1)), mid, 21, 4.0


def owned(ch):
    rig = ch["rig"]
    obs = [rig, ch["body"]] + ch["parts"] + [o for o, _ in ch.get("strands", [])]
    obs += [o for o in bpy.data.objects if o.parent == rig]
    return list(dict.fromkeys(obs))


def episode():
    cabin()
    update_world = world_outside()
    cast = list(T["cast"])
    chars = {c["name"]: K.load(c["name"]) for c in cast}
    K.sit(chars["suit"], DRIVER[0], DRIVER[1], 0, hip=0.37, lean=-0.06, arms="wheel")
    K.sit(chars["uncle"], SHOTGUN[0], SHOTGUN[1], 8, hip=0.36, lean=-0.1, arms="lap2")
    for ch in chars.values():
        car_legs(ch)
    H = {}
    for n, ch in chars.items():
        CS._base(ch)
        kb = ch["body"].data.shape_keys.key_blocks
        wanted = set(CS.MOUTH_KEYS) | {k for e in CS.EXPRESSIONS.values() for k in e} | {
            "eyeBlinkLeft", "eyeBlinkRight", "eyeLookOutLeft", "eyeLookInRight", "eyeLookInLeft", "eyeLookOutRight"}
        ch["face_keys"] = [k for k in wanted if k in kb]
        K.build_arm_table(ch)
        H[n] = CS.head_pos(ch)
    print("CARDBG heads", {n: tuple(round(v, 2) for v in h) for n, h in H.items()})
    ph = K.hold(phone(), chars["uncle"], "L", offset=(0.0, 0.0, 0.0), rot=(math.radians(-80), math.radians(90), 0))
    pglow = bpy.data.lights.new("phoneglow", "AREA")
    pglow.energy = 6.0
    pglow.size = 0.07
    pglow.color = (1.0, 0.6, 0.8)
    pg = bpy.data.objects.new("phoneglow", pglow)
    scene.collection.objects.link(pg)
    arm_ev = sorted(T["chars"]["uncle"].get("arms", []))
    t_phone = next((e[0] for e in arm_ev if e[1] == "phone"), 1e9)

    # light: a dark blue night, the dash glow from below, a faint interior fill so faces never go black
    CS.world(hexc("0a0f1e"), 0.35)
    B.area("dashglow", (0.0, -0.82, 0.9), (0.0, 0.1, 1.15), 1.2, 16, color=hexc("7fa8ff"), size_y=0.2)
    B.area("fill", (0.0, -0.4, 1.3), (0.0, 0.1, 1.0), 0.8, 3, color=hexc("c9d4ff"))
    # the city's cool light through the side windows: teal against the sodium orange
    B.area("cityR", (-1.5, -0.1, 1.35), (-0.38, 0.08, 1.15), 1.2, 30, color=hexc("5f9cff"))
    B.area("cityL", (1.5, -0.1, 1.35), (0.38, 0.06, 1.1), 1.2, 18, color=hexc("5f9cff"))
    B.render_settings(FPS, samples=int(T.get("samples", 32)), motion_blur=0.5, look="AgX - Medium High Contrast")
    scene.view_settings.exposure = 0.2
    try:
        scene.eevee.shadow_pool_size = "1024"
    except Exception as ex:
        print("shadow pool skipped:", ex)
    plan = CS.plan_motion(chars, cast)
    cam = B.camera(lens=30, fstop=2.2)
    shots = T["shots"]

    def cam_at(f):
        t = f / FPS
        si = max([i for i, s in enumerate(shots) if s["t0"] <= t] or [0])
        t1 = shots[si + 1]["t0"] if si + 1 < len(shots) else T["duration"]
        u = (t - shots[si]["t0"]) / max(0.3, t1 - shots[si]["t0"])
        return shot_cam(shots[si]["cam"], min(1.0, max(0.0, u)), H)

    def apply_all(f):
        f = max(0, min(NF - 1, f))
        t = f / FPS
        CS.apply_frame(chars, plan, f)
        for ch in chars.values():
            K.arm_frame(ch, t)
        up = t >= t_phone + 0.15
        ph.hide_render = not up
        pglow.energy = 6.0 if up else 0.0
        if up:                                            # the screen lights his face from below
            bpy.context.view_layer.update()
            pm = ph.matrix_world.translation
            pg.location = pm
            d = (H["uncle"] - pm).normalized()
            pg.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        update_world(t)
        si = max([i for i, s_ in enumerate(shots) if s_["t0"] <= t] or [0])
        ws = bpy.data.objects.get("windscreen")
        if ws:
            ws.hide_render = shots[si]["cam"] == "dash"     # from outside the glass only reflects the dash light
        loc, tgt, lens, fs = cam_at(f)
        shake = Vector((0.0015 * math.sin(t * 61), 0.0, 0.002 * math.sin(t * 43 + 1.1)))   # road texture
        CS.cam_on(cam, tgt, loc + shake - tgt, lens, fstop=fs)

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
