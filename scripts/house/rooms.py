"""The six rooms of the house. Each function fills the current Blender scene."""
from props import *

RED2 = "#6E1026"

WATER = 0.8  # pool water level


def boxes_at(z0, z1):
    """Furniture pieces whose top sits between two heights (cloth colliders)."""
    bpy.context.view_layer.update()
    out = []
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith("box"):
            t = o.location.z + o.dimensions.z / 2
            if z0 <= t <= z1:
                out.append(o)
    return out


# ---------------------------------------------------------------- massage
def massage():
    wall = plaster("#E8DFD3")
    shell(plain("#8A6A48", 0.7), wall, wall, plaster("#F0EBE3"), plaster("#F5F2ED"))
    board_floor(oak(0.95), 0.2)
    slats(-1.35, 1.35, 0.0, 2.42, Y - 0.06, oak(0.92), backing=plain("#3B2B1E", 0.8))
    box(2.78, 0.1, 0.05, oak(0.9), 0, Y - 0.08, 2.42, r=0.006)
    led(-1.3, 1.3, Y - 0.1, 2.48, 14, "#FFDDB8", down=False)
    led(-1.3, 1.3, Y - 0.16, 2.4, 12, "#FFDDB8", down=True)

    L, B, TH = 2.0, 0.78, 0.66
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(0.07, 0.07, TH - 0.06, oak(), sx * (L / 2 - 0.18), sy * (B / 2 - 0.06), 0, r=0.01)
    box(L - 0.2, B - 0.04, 0.07, oak(), 0, 0, TH - 0.07, r=0.01)
    box(L - 0.34, B - 0.12, 0.03, oak(), 0, 0, 0.16, r=0.006)
    cream = leather("#F2ECE2")
    pad = box(L, B, 0.11, cream, 0, 0, TH, r=0.045, seg=5)
    tube([(-L / 2 - 0.2 + 0.137 * cos(a * 2 * pi / 40), 0.15 * sin(a * 2 * pi / 40), TH + 0.07) for a in range(40)], 0.055, cream, seg=24, closed=True)
    sheet = drape(1.72, 1.36, 110, 90, (0.16, 0, TH + 0.16), [pad], linen("#F8F5EE"), 0.006, mass=0.25, bend=0.25, frames=60)
    drape(0.52, 1.25, 26, 60, (0.66, 0, TH + 0.2), [pad, sheet], terry(RED2), 0.016, bend=3.0, mass=0.5, smooth=10)

    top = TH + 0.135
    towel_roll(0.085, 0.46, terry(), -0.62, 0, top + 0.08, rot=(0, 0, pi / 2))
    for i, (px, s) in enumerate(((-0.2, 0.062), (-0.02, 0.055), (0.14, 0.05))):
        pebble(s, plain("#2B2D30", 0.5, bump=0.2, bscale=40), px, -0.02 + 0.02 * (i % 2), top + s * 0.3, seed=i + 3, rot=i)
    for i, px in enumerate((-0.55, -0.18, 0.2)):
        folded(0.3, 0.36, terry(["#FAF8F4", "#F2EDE4", "#FAF8F4"][i]), px, -0.05, 0.19, layers=3 + i % 2, t=0.04, seed=i)
    model("wicker_basket_01", (0.6, 0, 0.19), 0.0, height=0.17)

    cz = 0.7
    box(0.95, 0.42, 0.52, pale_oak(0.95), 1.42, Y - 0.42, 0.18, r=0.008)
    for k in (-1, 1):
        box(0.455, 0.012, 0.47, pale_oak(), 1.42 + k * 0.235, Y - 0.635, 0.205, r=0.004)
        cyl(0.012, 0.02, brass(), 1.42 + k * 0.05, Y - 0.64, 0.52, rot=(pi / 2, 0, 0), seg=16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.014, 0.18, brass(), 1.42 + sx * 0.42, Y - 0.42 + sy * 0.16, 0, seg=16)
    bottle(1.12, Y - 0.45, cz, 0.2, 0.036)
    bottle(1.22, Y - 0.37, cz, 0.16, 0.034, "#7A4A20")
    bottle(1.3, Y - 0.5, cz, 0.13, 0.03, "#3F2412")
    candle(1.5, Y - 0.5, cz, 0.12, 0.04, 1.6)
    candle(1.6, Y - 0.4, cz, 0.08, 0.04, 1.2)
    model("ceramic_vase_01", (1.75, Y - 0.38, cz), 0.4, height=0.26)
    candle(-1.5, -1.05, 0, 0.16, 0.05, 1.6)
    candle(-1.36, -1.15, 0, 0.1, 0.045, 1.2)
    model("wooden_stool_01", (-0.95, -0.85, 0), 0.5, height=0.46)
    plant_pot(-1.6, Y - 0.48, "pachira_aquatica_01", 1.5, 0.42, 0.21, "#F1EDE6", only=["bark_d", "leaves_d"], dec=0.5)
    curtain(1.5, 2.66, linen("#F3EDE4"), -X + 0.14, -0.45, 0.02, folds=10, depth=0.055, rot=(0, 0, pi / 2))
    rattan(0.0, -0.1, 1.86, 0.34, 0.28, 0.62, 20)
    art(1, -0.2, 1.1, 0.7, 0.9, [(0, 0.36, 0.16, RED2, 5), (0.08, 0.6, 0.11, "#9DD0C8", 9)])
    spot(0.1, -0.6, 2.75, 60, 80, 0.8, "#FFEBD4", rot=(radians(-8), 0, 0))
    area(0, 0, H - 0.04, 2.6, 1.4, 14, "#FFF1E2")
    front_fill(135)
    world(0.3, "#FFF6EA")


# ---------------------------------------------------------------- thermal pool
def pool():
    tone = ["#A9D4CE", "#9DD0C8", "#B7DCD6", "#8FC5BD", "#C3E2DD", "#A2CEC8"]
    wall = tiles(tone, (0.1, 0.1), grout="#EAF2F0")
    bot = tiles(["#8CC6C0", "#9DD0C8", "#7FBCB6", "#A9D6D0"], (0.055, 0.055), grout="#DDEBE8", gap=0.004)
    pl = plaster("#F5F3EE")
    shell(bot, wall, pl, pl, plaster("#F8F7F4"), back_parts=False)
    wall_with_niches(W, H, 0.3, [(-1.25, 1.06, 0.62, 1.15), (0, 0.98, 1.2, 1.62), (1.25, 1.06, 0.62, 1.15)], wall, pl, Y - 0.15)
    box(W, 0.02, H, plaster("#F2EEE6"), 0, Y + 0.0, 0, r=0)
    window_light(0, 0.98, 1.2, 1.62, Y - 0.06, 70, "#EEF6FF", arch=True)
    for s in (-1, 1):
        point(s * 1.25, Y - 0.14, 2.02, 4, "#FFD2A0", 0.05)
        box(0.6, 0.18, 0.03, stone("#F1EEE8"), s * 1.25, Y - 0.12, 1.045, r=0.004)
    st = tex("terrazzo_tiles", 1.6, tint="#EFECE6", mix=1.0, rough=0.45, bump=0.1)
    box(W - 0.04, 0.98, 0.1, st, 0, Y - 0.77, WATER + 0.06, r=0.025, seg=4)
    box(W - 0.04, 0.92, WATER + 0.06, bot, 0, Y - 0.76, 0, r=0)
    top = WATER + 0.16
    for i in range(3):
        box(0.95, 0.34, WATER - 0.16 - i * 0.22, bot, X - 0.5, 0.19 - i * 0.34, 0, r=0.01)
    for sx in (X - 0.98, X - 0.06):
        tube([(sx, 0.62, top), (sx, 0.6, top + 0.55), (sx, 0.42, top + 0.72), (sx, 0.1, top + 0.64), (sx, -0.35, top + 0.3), (sx, -0.42, WATER - 0.2)], 0.021, chrome(), smooth_pts=10)
    for i in range(2):
        towel_roll(0.075, 0.3, terry(["#FAF9F6", RED2][i]), -1.25 + (i - 0.5) * 0.17, Y - 0.16, 1.15, rot=(0, 0, pi / 2), seed=i)
    towel_roll(0.075, 0.3, terry(), -1.25, Y - 0.16, 1.28, rot=(0, 0, pi / 2), seed=5)
    candle(1.14, Y - 0.14, 1.076, 0.14, 0.042, 0.8)
    candle(1.3, Y - 0.14, 1.076, 0.09, 0.042, 0.8)
    model("ceramic_vase_04", (1.42, Y - 0.14, 1.076), 0, height=0.16)
    base = []
    for i in range(22):
        xx = -0.78 + i * 0.072
        back = xx < -0.2
        zz = 0.26 + ((-(xx + 0.2)) ** 1.3 * 0.75 if back else 0)
        base.append(box(0.058, 0.58, 0.022, oak(), xx, 0, zz, r=0.004, rot=(0, 0.62 if back else 0, 0), grain=1))
    for s in (-1, 1):
        base.append(box(1.25, 0.035, 0.05, oak(0.9), 0.22, s * 0.24, 0.205, r=0.006))
        for lx in (-0.3, 0.72):
            base.append(box(0.045, 0.045, 0.22, oak(0.9), lx, s * 0.24, 0, r=0.006))
    base.append(pillow(0.36, 0.46, 0.13, terry(), -0.5, 0, 0.55, rot=(0, 0.62, 0), seed=2))
    base.append(folded(0.3, 0.4, terry(RED2), 0.55, 0, 0.285, layers=2, t=0.03))
    group(base, (-0.85, 0.82, top), (0, 0, 0.06), 0.9)
    plant_pot(-1.74, 1.02, "pachira_aquatica_01", 0.95, 0.3, 0.15, "#F4F2EE", only=["bark_c", "leaves_c"], z=top, dec=0.6)
    plant_pot(1.74, 1.08, "anthurium_botany_01", 0.5, 0.26, 0.14, "#F4F2EE", only=["botany_01_b"], z=top, dec=0.5)
    model("wooden_stool_01", (0.42, 0.95, top), 0.3, height=0.4)
    folded(0.24, 0.24, terry(), 0.42, 0.95, top + 0.4, layers=3, t=0.035)
    globe(-1.25, 0.1, 2.2, 0.11, 0.49, 10, "#FFEFD8", 3.5)
    globe(0.0, -0.1, 2.28, 0.13, 0.39, 12, "#FFEFD8", 3.5)
    globe(1.25, 0.1, 2.2, 0.11, 0.49, 10, "#FFEFD8", 3.5)
    # light ripples: a patterned spot over the basin
    l = spot(0, -0.5, 2.7, 300, 100, 0.5, "#F4FFFD").data
    l.use_nodes = True
    nt = l.node_tree
    em = nt.nodes["Emission"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    mv = nt.nodes.new("ShaderNodeVectorMath")
    mv.operation = "MULTIPLY_ADD"
    mv.inputs[1].default_value = (0.35, 0.35, 0.35)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 9
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.interpolation_type = "SMOOTHERSTEP"
    mr.inputs["From Max"].default_value = 0.16
    mr.inputs["To Min"].default_value = 2.6
    mr.inputs["To Max"].default_value = 0.25
    L = nt.links.new
    L(tc.outputs["Normal"], nz.inputs["Vector"])
    L(nz.outputs["Color"], mv.inputs[0])
    L(tc.outputs["Normal"], mv.inputs[2])
    L(mv.outputs[0], vor.inputs["Vector"])
    L(vor.outputs["Distance"], mr.inputs["Value"])
    L(mr.outputs[0], em.inputs["Strength"])
    front_fill(80)
    world(0.32, "#F4FAFF")


# ---------------------------------------------------------------- sauna
def sauna():
    ben = pale_oak(1.02)
    wood = oak(1.02)
    shell(plain("#55524E", 0.6), wood, plain("#5A3C22", 0.8), plain("#5A3C22", 0.8), plain("#5A3C22", 0.8), back_parts=False)
    box(W, 0.02, H, plain("#5A3C22", 0.8), 0, Y - 0.01, 0, r=0)
    n = 24
    hh = H / n
    for i in range(n):
        box(W - 0.03, 0.02, hh - 0.006, wood, 0, Y - 0.03, i * hh, r=0.004, grain=0)
        for s in (-1, 1):
            box(0.02, D - 0.02, hh - 0.006, wood, s * (X - 0.03), 0, i * hh, r=0.004, grain=1)
    for i in range(16):
        box(W - 0.06, D / 16 - 0.006, 0.02, oak(0.95), 0, -Y + (i + 0.5) * D / 16, H - 0.025, r=0.004, grain=0)
    fl = tiles(["#6A6966", "#73726E", "#62615E", "#6E6D69"], (0.4, 0.4), grout="#4E4D4A", gap=0.008, rough=0.55, coat=0.0)
    box(W - 0.05, D, 0.02, fl, 0, 0, -0.02, r=0)
    for i in range(7):
        box(1.9, 0.075, 0.025, ben, -0.75, -1.42 + i * 0.1, 0.03, r=0.005, grain=0)
    for xx in (-1.5, 0.0):
        box(0.05, 0.66, 0.03, ben, xx, -1.12, 0.0, r=0.004)

    def bench(x0, x1, y0, y1, z):
        m = int((y1 - y0) / 0.105)
        step = (y1 - y0) / m
        for i in range(m):
            box(x1 - x0, step - 0.012, 0.035, ben, (x0 + x1) / 2, y0 + (i + 0.5) * step, z - 0.035, r=0.007, grain=0)
        k = int(z / 0.11)
        for i in range(k):
            box(x1 - x0 - 0.12, 0.02, z / k - 0.045, oak(0.95), (x0 + x1) / 2, y0 + 0.09, 0.01 + i * z / k, r=0.004, grain=0)
        box(x1 - x0 - 0.2, 0.012, 0.008, glow("#FFB565", 14), (x0 + x1) / 2, y0 + 0.07, z - 0.05, r=0)
        area((x0 + x1) / 2, y0 + 0.03, z - 0.06, x1 - x0 - 0.2, 0.03, 10, "#FFB969", rot=(radians(-12), 0, 0))

    bench(-X + 0.06, 1.0, -0.35, 0.5, 0.5)
    bench(-X + 0.06, 1.0, 0.5, Y - 0.06, 0.98)
    for zz in (1.36, 1.52, 1.68):
        box(2.7, 0.03, 0.1, ben, -0.5, Y - 0.12, zz, r=0.01, grain=0)
    for xx in (-1.6, -0.5, 0.6):
        box(0.05, 0.06, 0.5, oak(0.9), xx, Y - 0.08, 1.32, r=0.006)
    led(-1.8, 0.82, Y - 0.07, 1.3, 12, "#FFC07C", down=True)
    led(-1.8, 0.82, Y - 0.07, 1.86, 16, "#FFC07C", down=False)
    towel_roll(0.085, 0.42, terry(), -1.55, 1.2, 1.07, rot=(0, 0, 0.1))
    folded(0.34, 0.3, terry(), -0.55, 1.15, 0.98, layers=3, t=0.04)
    folded(0.34, 0.3, terry(RED2), -0.55, 1.15, 1.092, layers=1, t=0.04, seed=3)
    drape(0.5, 1.0, 40, 70, (0.35, 0.72, 1.12), boxes_at(0.97, 0.99) + boxes_at(0.49, 0.51), terry(), 0.014, bend=1.0)

    def tub(x, y, z, r=0.14, h=0.2):
        k = 16
        for i in range(k):
            a = 2 * pi * i / k
            box(2 * pi * r / k * 0.97, 0.016, h, oak(0.95), x + r * cos(a), y + r * sin(a), z, r=0.003, rot=(0, 0, a + pi / 2))
        for zz in (0.04, h - 0.06):
            tube([(x + (r + 0.01) * cos(q * pi / 20), y + (r + 0.01) * sin(q * pi / 20), z + zz) for q in range(40)], 0.006, brass(), closed=True)
        cyl(r * 0.95, 0.01, plain("#7FA9A6", 0.08, coat=1), x, y, z + h * 0.7, seg=32)
        tube([(x - r, y, z + h), (x - r * 0.95, y, z + h + 0.1), (x, y, z + h + 0.16), (x + r * 0.95, y, z + h + 0.1), (x + r, y, z + h)], 0.008, brass())

    tub(0.15, 0.02, 0.5)
    tube([(0.18, 0.0, 0.58), (0.3, -0.05, 0.78), (0.42, -0.1, 0.96)], 0.012, oak(0.9))
    hx, hy = 1.48, 0.25
    box(0.78, 0.72, 0.1, plain("#1F2022", 0.5), hx, hy, 0.0, r=0.01)
    body = plain("#2A2B2D", 0.45, 0.6)
    for i in range(15):
        box(0.02, 0.012, 0.66, body, hx - 0.34 + i / 14 * 0.68, hy - 0.34, 0.1, r=0.003)
    box(0.7, 0.62, 0.62, plain("#1B1B1C", 0.7), hx, hy, 0.1, r=0.01)
    box(0.6, 0.01, 0.12, glow("#FF6A2A", 5), hx, hy - 0.318, 0.16, r=0)
    point(hx, hy - 0.4, 0.22, 3, "#FF7A35", 0.1)
    rnd = random.Random(4)
    for k in range(64):
        s = rnd.uniform(0.055, 0.085)
        lay = k // 24
        pebble(s, plain(rnd.choice(["#5E5C59", "#6B6864", "#4D4C4A", "#777370"]), 0.75, bump=0.5, bscale=50),
               hx + rnd.uniform(-0.29, 0.29) * (1 - lay * 0.14), hy + rnd.uniform(-0.28, 0.28) * (1 - lay * 0.14), 0.74 + lay * 0.07, flat=0.75, seed=k, sub=3, rot=rnd.uniform(0, 6))
    for sx in (-1, 1):
        box(0.04, 0.04, 0.9, ben, hx + sx * 0.44, hy - 0.46, 0, r=0.006)
    for zz in (0.62, 0.82):
        box(0.92, 0.03, 0.06, ben, hx, hy - 0.46, zz, r=0.006, grain=0)
    for i in range(5):
        box(0.028, 0.02, 0.6, ben, -X + 0.1 + i * 0.07, Y - 0.4 + i * 0.07, 1.95, r=0.004, rot=(0, 0, radians(45)))
    sphere(0.07, glow("#FFC27A", 12), -X + 0.14, Y - 0.14, 2.25, sub=3)
    point(-X + 0.2, Y - 0.2, 2.25, 8, "#FFC080", 0.1)
    box(0.12, 0.03, 0.34, ben, 1.5, Y - 0.06, 1.45, r=0.01)
    lathe(spline([(0.032, 0), (0.034, 0.05), (0.006, 0.1), (0.034, 0.15), (0.032, 0.2)], 5), plain("#F2E6D4", 0.15, coat=1), 1.5, Y - 0.1, 1.52, seg=24)
    spot(0.0, -0.7, 2.7, 110, 110, 0.9, "#FFE0B8")
    spot(1.4, -0.2, 2.7, 45, 70, 0.9, "#FFD9A8")
    front_fill(165)
    world(0.34, "#FFF0DC")


# ---------------------------------------------------------------- face
def face():
    blue = plaster("#A9D2CC")
    shell(plain("#CDB48F", 0.6), blue, plaster("#F6F4F0"), plaster("#F6F4F0"), plaster("#FAF9F7"))
    board_floor(pale_oak(1.05), 0.2)
    box(2.4, 0.9, 0.02, plain("#FFFFFF", 0.4), 0, -0.2, H - 0.03, r=0.01)
    box(2.2, 0.7, 0.012, glow("#FFF4E4", 2.6), 0, -0.2, H - 0.042, r=0)
    area(0, -0.2, H - 0.06, 2.2, 0.7, 48, "#FFF4E6")
    box(2.5, 0.46, 0.09, stone("#F3F0EB"), 0.35, Y - 0.28, 0.82, r=0.012, seg=3)
    box(2.4, 0.42, 0.3, pale_oak(0.96), 0.35, Y - 0.26, 0.52, r=0.006, grain=0)
    for i in range(3):
        box(0.785, 0.012, 0.27, pale_oak(1.0), -0.445 + i * 0.795, Y - 0.475, 0.535, r=0.004, grain=0)
        box(0.2, 0.014, 0.012, brass(), -0.445 + i * 0.795, Y - 0.484, 0.77, r=0.003)
    mx, mz = 0.35, 1.68
    up = (pi / 2, 0, 0)
    cyl(0.56, 0.012, glow("#FFE9CC", 6), mx, Y - 0.055, mz, seg=90, rot=up)
    cyl(0.5, 0.03, brass(), mx, Y - 0.07, mz, seg=90, rot=up)
    cyl(0.485, 0.034, plain("#CFE0E0", 0.12, coat=1.0), mx, Y - 0.07, mz, seg=90, rot=up, bevel=0.001)
    area(mx, Y - 0.14, mz, 1.1, 1.1, 14, "#FFEBD0", rot=(radians(-90), 0, 0))
    lathe(spline([(0.09, 0), (0.17, 0.03), (0.2, 0.1), (0.205, 0.12), (0.19, 0.12), (0.15, 0.04), (0, 0.025)], 5), plain("#FBFAF8", 0.2, coat=0.8), 0.35, Y - 0.3, 0.91, seg=64)
    tube([(0.35, Y - 0.09, 0.91), (0.35, Y - 0.09, 1.14), (0.35, Y - 0.13, 1.2), (0.35, Y - 0.2, 1.18)], 0.012, brass())
    pump(0.82, Y - 0.25, 0.91, 0.2, 0.036)
    pump(0.93, Y - 0.2, 0.91, 0.16, 0.032, RED2)
    jar(1.06, Y - 0.28, 0.91, 0.046, 0.06)
    jar(1.17, Y - 0.22, 0.91, 0.038, 0.05, "#9DD0C8")
    jar(1.28, Y - 0.3, 0.91, 0.05, 0.055, "#F7F5F1", "#FFFFFF", False)
    for i in range(3):
        towel_roll(0.05, 0.22, terry(), -0.62 + i * 0.11, Y - 0.26, 0.96, rot=(0, 0, pi / 2), seed=i)
    towel_roll(0.05, 0.22, terry(RED2), -0.565, Y - 0.26, 1.045, rot=(0, 0, pi / 2), seed=8)
    model("ceramic_vase_02", (-0.2, Y - 0.27, 0.91), 0.2, height=0.24)
    for zz in (1.35, 1.75):
        box(0.95, 0.2, 0.03, pale_oak(0.98), -1.4, Y - 0.15, zz, r=0.005, grain=0)
        box(0.9, 0.01, 0.006, glow("#FFE5C0", 8), -1.4, Y - 0.06, zz - 0.012, r=0)
        area(-1.4, Y - 0.1, zz - 0.02, 0.9, 0.03, 2.0, "#FFE2B8", rot=(radians(15), 0, 0))
        rnd = random.Random(int(zz * 10))
        xx = -1.8
        while xx < -1.02:
            k = rnd.choice("pjbv")
            if k == "p":
                pump(xx, Y - 0.15, zz + 0.03, rnd.uniform(0.15, 0.19), 0.03, rnd.choice(["#F6F3EE", "#F6F3EE", "#9DD0C8"]))
            elif k == "j":
                jar(xx, Y - 0.15, zz + 0.03, 0.036, rnd.uniform(0.045, 0.06), rnd.choice(["#F6F3EE", RED2, "#DCEBE9"]))
            else:
                bottle(xx, Y - 0.15, zz + 0.03, rnd.uniform(0.11, 0.17), 0.026, rnd.choice(["#7A4A20", "#EAF0EE", RED2]), "#C9A469")
            xx += rnd.uniform(0.085, 0.13)
    lw = leather("#F7F4EE")
    wh = plain("#F7F6F3", 0.3, coat=0.4)
    base = [cyl(0.36, 0.05, wh, 0, 0, 0, seg=64, bevel=0.02), cyl(0.11, 0.36, wh, 0, 0, 0.05, seg=40), box(1.0, 0.5, 0.07, wh, 0.05, 0, 0.4, r=0.03, seg=4)]
    seat = upholstered(0.74, 0.68, 0.14, lw, 0.16, 0, 0.47, r=0.05, seed=1)
    bk = upholstered(0.86, 0.66, 0.13, lw, -0.53, 0, 0.64, r=0.05, rot=(0, radians(32), 0), seed=2)
    lg = upholstered(0.66, 0.6, 0.12, lw, 0.82, 0, 0.42, r=0.05, rot=(0, radians(13), 0), seed=3)
    base += [seat, bk, lg, pillow(0.26, 0.44, 0.14, lw, -0.78, 0, 0.97, rot=(0, radians(32), 0), seed=4, p=4)]
    for s in (-1, 1):
        base.append(box(0.56, 0.1, 0.06, lw, -0.02, s * 0.4, 0.72, r=0.028, seg=4))
        base.append(cyl(0.02, 0.2, brass(), 0.1, s * 0.4, 0.53, seg=16))
    base.append(towel_roll(0.06, 0.34, terry(), -0.6, 0.0, 0.96, rot=(0, 0, pi / 2)))
    group(base, (-0.1, -0.32, 0), (0, 0, radians(-9)))
    bpy.context.view_layer.update()
    drape(0.62, 1.0, 50, 80, (0.52, -0.42, 0.82), [seat, lg, base[2]], terry(RED2), 0.014, bend=0.9, rotz=radians(-9))
    lx, ly = -1.35, -0.1
    cyl(0.19, 0.03, wh, lx, ly, 0, seg=48)
    tube([(lx, ly, 0.02), (lx, ly, 1.3), (lx + 0.08, ly, 1.62), (lx + 0.36, ly - 0.06, 1.74)], 0.013, brass())
    for rr, zz, m in ((0.024, 1.7, plain("#FFFFFF", 0.3)), (0.016, 1.684, glow("#FFF6E8", 10))):
        tube([(lx + 0.5 + 0.15 * cos(a * pi / 24), ly - 0.08 + 0.15 * sin(a * pi / 24), zz - 0.05 * cos(a * pi / 24)) for a in range(48)], rr, m, closed=True)
    spot(lx + 0.5, ly - 0.08, 1.66, 10, 80, 0.8, "#FFF4E2")
    tx, ty = 1.42, -0.55
    for zz in (0.12, 0.45, 0.78):
        box(0.48, 0.36, 0.02, plain("#FBFAF8", 0.3, coat=0.4), tx, ty, zz, r=0.008)
        for s in (-1, 1):
            tube([(tx - 0.23, ty + s * 0.17, zz + 0.06), (tx + 0.23, ty + s * 0.17, zz + 0.06)], 0.006, brass(), smooth_pts=0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(0.01, 0.84, brass(), tx + sx * 0.22, ty + sy * 0.16, 0.06, seg=14)
            sphere(0.032, plain("#3A3A3C", 0.4), tx + sx * 0.22, ty + sy * 0.16, 0.032, sub=3)
    lathe(spline([(0.05, 0), (0.1, 0.02), (0.115, 0.07), (0.105, 0.07), (0.08, 0.03), (0, 0.02)], 5), plain("#9DD0C8", 0.25, coat=0.7), tx - 0.1, ty, 0.8, seg=48)
    cyl(0.095, 0.004, plain("#E9C9BE", 0.5), tx - 0.1, ty, 0.85, seg=32, bevel=0.001)
    tube([(tx - 0.05, ty, 0.87), (tx + 0.1, ty + 0.05, 0.92)], 0.007, oak(0.9), smooth_pts=0)
    jar(tx + 0.12, ty - 0.08, 0.8, 0.036, 0.05)
    folded(0.3, 0.26, terry(), tx, ty, 0.47, layers=4, t=0.035)
    bottle(tx - 0.12, ty, 0.14, 0.2, 0.036, "#EAF0EE", "#C9A469")
    bottle(tx, ty + 0.04, 0.14, 0.17, 0.034)
    jar(tx + 0.12, ty, 0.14, 0.05, 0.07)
    plant_pot(1.64, 0.55, "pachira_aquatica_01", 1.2, 0.4, 0.2, "#F4F2EE", only=["bark_c", "leaves_c"], rot=1.2, dec=0.6)
    barrel(-1.3, -0.95, radians(150), boucle("#F3EFE8"), 0.42, 0.25, 0.07, 0.16, span=90)
    globe(1.5, 0.4, 2.1, 0.12, 0.56, 10, "#FFF0DA")
    front_fill(84)
    world(0.32, "#FFFFFF")


# ---------------------------------------------------------------- nails
def nails():
    shell(plain("#E9E5DE", 0.5), plaster("#F3EFE9"), plaster("#F6F3EE"), plaster("#F6F3EE"), plaster("#FAF9F7"), back_parts=False)
    box(W, D, 0.02, tex("terrazzo_tiles", 2.0, tint="#E9E4DC", mix=1.0, rough=0.4, bump=0.05), 0, 0, -0.02, r=0)
    nx, nw, nh = -0.62, 2.1, 2.28
    red = plaster(RED2)
    wall_with_niches(W, H, 0.3, [(nx, 0.0, nw, nh)], plaster("#F4F0EA"), red, Y - 0.15)
    arch_prism(nw + 0.02, nh + 0.01, 0.02, red, nx, Y - 0.025, 0.0)
    cols = ["#6E1026", RED2, "#B32442", "#D34B63", "#E48C98", "#F0B9BC", "#F6D7D2", "#F3E4DA", "#E9CDBB", "#D8A48F", "#9DD0C8", "#6FA9A3", "#2F4858", "#26282B", "#F7F5F1", "#C9A469", "#A24C63", "#5B0D1F"]
    for r_, zz in enumerate((0.9, 1.22, 1.54, 1.86)):
        half = nw / 2 - 0.02
        dz = zz + 0.16 - (nh - nw / 2)
        if dz > 0:
            half = max(0.2, max(0, (nw / 2) ** 2 - dz ** 2) ** 0.5 - 0.05)
        box(half * 2, 0.16, 0.022, pale_oak(1.0), nx, Y - 0.11, zz, r=0.004, grain=0)
        box(half * 2 - 0.06, 0.01, 0.006, glow("#FFE2BC", 10), nx, Y - 0.04, zz - 0.008, r=0)
        area(nx, Y - 0.08, zz - 0.012, half * 2 - 0.06, 0.03, 2.6, "#FFE2BC", rot=(radians(12), 0, 0))
        n = int(half * 2 / 0.088)
        for i in range(n):
            polish(nx - half + 0.05 + i * (half * 2 - 0.1) / max(1, n - 1), Y - 0.12, zz + 0.022, cols[(i * 5 + r_ * 4) % len(cols)])
    box(nw - 0.02, 0.26, 0.04, stone("#F3F0EB"), nx, Y - 0.16, 0.6, r=0.01)
    box(nw - 0.04, 0.22, 0.58, pale_oak(0.96), nx, Y - 0.15, 0.02, r=0.005, grain=2)
    for i in range(27):
        box(0.03, 0.02, 0.55, pale_oak(1.02), nx - 1.0 + i * 0.0769, Y - 0.268, 0.035, r=0.006)
    for i in range(3):
        towel_roll(0.05, 0.2, terry(["#FAF9F6", "#FAF9F6", "#9DD0C8"][i]), nx + 0.55 + i * 0.11, Y - 0.17, 0.69, rot=(0, 0, pi / 2), seed=i)
    model("ceramic_vase_02", (nx - 0.75, Y - 0.17, 0.64), 0.2, height=0.2)
    tx, ty = -0.55, -0.35
    prof = []
    for i in range(48):
        a = 2 * pi * i / 48
        prof.append((math.copysign(abs(cos(a)) ** 0.5, cos(a)) * 0.78, math.copysign(abs(sin(a)) ** 0.5, sin(a)) * 0.36))
    bm = bmesh.new()
    lo = [bm.verts.new((px, py, 0)) for px, py in prof]
    hi = [bm.verts.new((px, py, 0.045)) for px, py in prof]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    for i in range(48):
        j = (i + 1) % 48
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-5], offset=0.01, segments=3, affect="EDGES")
    put(finish(from_bm(bm, "top"), pale_oak(1.06), angle=40, grain=0), (tx, ty, 0.71))
    for s in (-1, 1):
        fluted(0.2, 0.71, plain("#F8F6F2", 0.5), tx + s * 0.42, ty, 0, n=20)
    z = 0.755
    pillow(0.3, 0.16, 0.09, leather(RED2), tx, ty - 0.06, z + 0.04, seed=3, p=5)
    folded(0.26, 0.2, terry(), tx - 0.36, ty + 0.05, z, layers=2, t=0.03)
    box(0.22, 0.2, 0.1, plain("#FBFAF8", 0.25, coat=0.6), tx + 0.34, ty + 0.08, z, r=0.04, seg=5)
    box(0.15, 0.02, 0.05, glow("#CFE2FF", 3), tx + 0.34, ty - 0.015, z + 0.015, r=0.008)
    for i, c in enumerate((RED2, "#E48C98", "#9DD0C8")):
        polish(tx + 0.56 + 0.07 * (i % 2), ty - 0.12 + 0.09 * i, z, c)
    cyl(0.07, 0.015, brass(), tx - 0.62, ty + 0.1, z, seg=32)
    tube([(tx - 0.62, ty + 0.1, z), (tx - 0.62, ty + 0.1, z + 0.36), (tx - 0.54, ty + 0.06, z + 0.46), (tx - 0.4, ty + 0.02, z + 0.46)], 0.008, brass())
    lathe(spline([(0.02, 0.1), (0.05, 0.085), (0.1, 0.02), (0.105, 0)], 5), plain(RED2, 0.35, coat=0.6), tx - 0.37, ty + 0.01, z + 0.37, seg=40, cap=False)
    sphere(0.03, glow("#FFE2B4", 16), tx - 0.37, ty + 0.01, z + 0.41, sub=3)
    point(tx - 0.37, ty + 0.01, z + 0.37, 3, "#FFDDA8", 0.03)
    barrel(tx, ty + 0.66, 0, boucle("#F5F1EA"), 0.45, 0.33, 0.09, 0.3)
    barrel(tx - 0.92, ty - 0.5, radians(125), leather("#EFE9DF"), 0.45, 0.31, 0.09, 0.22)
    px = 1.28
    box(1.15, 1.55, 0.14, pale_oak(0.98), px, 0.3, 0.0, r=0.012, grain=0)
    model("modern_arm_chair_01", (px, 0.56, 0.14), 0, height=0.92, recolor={"pillow": leather("#F3EEE6")})
    pillow(0.42, 0.32, 0.13, linen(RED2), px, 0.62, 0.14 + 0.62, rot=(radians(62), 0, 0), seed=6)
    by = -0.2
    lathe(spline([(0.16, 0), (0.23, 0.02), (0.275, 0.12), (0.285, 0.19), (0.265, 0.19), (0.24, 0.1), (0.18, 0.05), (0, 0.045)], 5), plain("#F8F6F2", 0.2, coat=0.8), px, by, 0.14, seg=64)
    cyl(0.258, 0.004, plain("#BFDEDA", 0.05, coat=1), px, by, 0.29, seg=48, bevel=0.001)
    petals(px, by, 0.298, 0.22, 16, 5)
    folded(0.3, 0.24, terry(), px + 0.4, by, 0.14, layers=3, t=0.035)
    plant_pot(1.7, 1.08, "pachira_aquatica_01", 1.35, 0.36, 0.17, "#F4F2EE", only=["bark_d", "leaves_d"], rot=2.0, dec=0.5)
    art(0, 1.05, 1.35, 0.62, 0.8, [(-0.04, 0.46, 0.17, "#9DD0C8", 2), (0.1, 0.26, 0.11, RED2, 11)])
    rattan(tx, ty, 1.95, 0.3, 0.24, 0.6, 14)
    globe(1.28, 0.0, 2.15, 0.13, 0.5, 10, "#FFF0DA")
    area(0, -0.2, H - 0.03, 2.6, 1.2, 34, "#FFF4E6")
    front_fill(92)
    world(0.34, "#FFFFFF")


# ---------------------------------------------------------------- lounge
def lounge():
    shell(plain("#B8966B", 0.6), plaster("#EFEAE2"), plaster("#EFEAE2"), plaster("#EFEAE2"), plaster("#F8F6F3"), back_parts=False)
    board_floor(oak(1.0), 0.18)
    ww, wh, wz = 2.7, 2.45, 0.06
    for bx, bw, bz, bh in ((0, W, 0, wz), (0, W, wz + wh, H - wz - wh), (-(X + ww / 2) / 2, X - ww / 2, wz, wh), ((X + ww / 2) / 2, X - ww / 2, wz, wh)):
        box(bw, 0.14, bh, plaster("#EFEAE2"), bx, Y - 0.07, bz, r=0)
    window_light(0, wz, ww, wh, Y - 0.02, 80, "#F2F7FF", bars=4)
    sheer = bpy.data.materials.new("sheer")
    sheer.use_nodes = True
    nt = sheer.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mx = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    df = nt.nodes.new("ShaderNodeBsdfDiffuse")
    tr.inputs[0].default_value = lin("#FFFFFF")
    df.inputs[0].default_value = lin("#FAF8F4")
    mx.inputs[0].default_value = 0.5
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(df.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    for s in (-1, 1):
        curtain(0.75, 2.6, sheer, s * 1.0, Y - 0.22, 0.02, folds=9, depth=0.045, seed=s + 2)
        curtain(0.5, 2.6, linen("#EDE6DB"), s * 1.6, Y - 0.24, 0.02, folds=6, depth=0.055, seed=s + 7)
    tube([(-X + 0.06, Y - 0.23, 2.64), (X - 0.06, Y - 0.23, 2.64)], 0.014, brass(), smooth_pts=0)
    bl = boucle("#F6F2EB")
    so = [upholstered(2.3, 0.92, 0.2, bl, 0, 0, 0.1, r=0.07, crown=0.0, seed=1)]
    for i in range(3):
        so.append(upholstered(0.72, 0.8, 0.17, bl, (i - 1) * 0.725, -0.05, 0.28, r=0.06, crown=0.03, seed=i + 2))
    so.append(upholstered(2.3, 0.2, 0.44, bl, 0, 0.4, 0.26, r=0.085, crown=0.0, seed=8))
    for s in (-1, 1):
        so.append(upholstered(0.2, 0.92, 0.32, bl, s * 1.1, 0, 0.22, r=0.085, crown=0.0, seed=9 + s))
        for sy in (-1, 1):
            so.append(cyl(0.02, 0.11, oak(0.8), s * 1.0, sy * 0.36, 0, seg=20, r2=0.028))
    so.append(pillow(0.56, 0.5, 0.2, linen(RED2), -0.78, 0.16, 0.68, rot=(radians(72), 0, 0.12), seed=1))
    so.append(pillow(0.5, 0.46, 0.18, linen("#A9D2CC"), -0.42, 0.12, 0.66, rot=(radians(68), 0, -0.1), seed=2))
    so.append(pillow(0.56, 0.5, 0.2, linen("#F6F2EA"), 0.72, 0.16, 0.68, rot=(radians(72), 0, -0.14), seed=3))
    so.append(pillow(0.5, 0.36, 0.16, linen(RED2), 0.42, 0.1, 0.62, rot=(radians(66), 0, 0.1), seed=4))
    group(so, (-0.2, 0.55, 0))
    bpy.context.view_layer.update()
    rug(1.1, boucle("#F0EADF"), -0.15, -0.5, 1.25, 0.75)
    cx, cy, ct = -0.15, -0.58, 0.38
    cyl(0.42, 0.04, stone("#F2EFEA"), cx, cy, 0.34, seg=80, bevel=0.012)
    fluted(0.24, 0.34, pale_oak(1.0), cx, cy, 0.0, n=24)
    cyl(0.19, 0.012, oak(0.8), cx + 0.06, cy, ct, seg=56)
    tube([(cx + 0.06 + 0.19 * cos(a * pi / 24), cy + 0.19 * sin(a * pi / 24), ct + 0.014) for a in range(48)], 0.008, oak(0.8), closed=True)
    white = plain("#FBFAF7", 0.22, coat=0.6)
    model("tea_set_01", (cx + 0.09, cy + 0.03, ct + 0.012), 0.6, height=0.15, only=["teapot"], recolor={"*": white})
    for qx, qy in ((-0.06, -0.07), (0.1, -0.12)):
        lathe(spline([(0.02, 0), (0.035, 0.015), (0.04, 0.05), (0.036, 0.05), (0.03, 0.015), (0, 0.01)], 5), white, cx + qx, cy + qy, ct + 0.012, seg=36)
        cyl(0.034, 0.002, plain("#B4682A", 0.08, coat=1), cx + qx, cy + qy, ct + 0.05, seg=28, bevel=0.0005)
    candle(cx - 0.24, cy + 0.08, ct, 0.09, 0.038, 0.8)
    for i, (w_, c) in enumerate(((0.24, RED2), (0.22, "#F2EEE6"), (0.2, "#9DD0C8"))):
        box(w_, w_ * 0.72, 0.025, plain(c, 0.7), cx - 0.18, cy - 0.16, ct + i * 0.026, r=0.003, rot=(0, 0, 0.2 + i * 0.15))
    barrel(1.3, -0.55, radians(-118), linen("#A9D2CC"), 0.42, 0.38, 0.1, 0.32)
    sphere(0.3, glow("#FFEBD0", 1.6), -1.55, 0.75, 1.5, sub=5, scale=(1, 1, 0.86))
    point(-1.55, 0.4, 1.45, 14, "#FFDDB0", 0.3)
    cyl(0.012, 1.25, brass(), -1.55, 0.75, 0, seg=16)
    cyl(0.17, 0.025, brass(), -1.55, 0.75, 0, seg=48)
    model("side_table_01", (1.6, 0.6, 0), 0.0, height=0.5)
    model("potted_plant_04", (1.6, 0.6, 0.5), 0.3, height=0.26)
    plant_pot(-1.66, -0.5, "pachira_aquatica_01", 1.2, 0.4, 0.2, "#F4F2EE", only=["bark_c", "leaves_c"], rot=0.8, dec=0.6)
    rattan(-0.15, -0.5, 2.02, 0.36, 0.26, 0.52, 12)
    art(1, -0.3, 1.3, 0.8, 0.6, [(-0.1, 0.32, 0.14, RED2, 2), (0.14, 0.22, 0.16, "#9DD0C8", 12)])
    area(0, -0.2, H - 0.03, 2.4, 1.2, 16, "#FFF4E6")
    front_fill(88)
    world(0.32, "#FFFAF2")


# ---------------------------------------------------------------- roof terrace
def terrace():
    """Stands on the roof. x -4.3..4.3, y -1.5..1.5, z 0 is the roof."""
    n = 18
    for i in range(n):
        y = -1.25 + (i + 0.5) * 2.6 / n
        x = -4.2
        while x < 4.2:
            l = min(random.uniform(1.4, 2.4), 4.2 - x)
            box(l - 0.004, 2.6 / n - 0.008, 0.05, oak(1.0), x + l / 2, y, 0, r=0.004, seg=1, grain=0)
            x += l
    pot = plain("#F4F2EE", 0.6, bump=0.1)
    soil = plain("#3A2E25", 0.95, bump=1.0, bscale=60)

    def planter(x, y, w, d, h):
        box(w, d, h, pot, x, y, 0.0, r=0.02, seg=3)
        box(w - 0.06, d - 0.06, 0.01, soil, x, y, h, r=0)

    # hedge along the back
    for x in (-3.3, -1.1, 1.1, 3.3):
        planter(x, 1.18, 2.0, 0.4, 0.4)
        for k in range(3):
            model("pachira_aquatica_01", (x - 0.62 + k * 0.62 + random.uniform(-0.06, 0.06), 1.18, 0.4), random.uniform(0, 6), height=random.uniform(0.85, 1.1),
                  only=["bark_c", "leaves_c"], decimate=0.22)
    # low greenery at the front corners
    for s in (-1, 1):
        planter(s * 3.55, -1.05, 1.2, 0.36, 0.3)
        for k in range(3):
            model("anthurium_botany_01", (s * 3.55 - 0.38 + k * 0.38, -1.05, 0.3), random.uniform(0, 6), height=0.42, only=["botany_01_b"], decimate=0.35)
        plant_pot(s * 4.0, 0.15, "pachira_aquatica_01", 1.6, 0.5, 0.26, "#F4F2EE", only=["bark_d", "leaves_d"], rot=s * 1.3, dec=0.45)
    # loungers
    for s in (-1, 1):
        base = []
        for i in range(22):
            xx = -0.78 + i * 0.072
            back = xx < -0.2
            zz = 0.26 + ((-(xx + 0.2)) ** 1.3 * 0.75 if back else 0)
            base.append(box(0.062, 0.62, 0.026, oak(1.02), xx, 0, zz, r=0.004, rot=(0, 0.62 if back else 0, 0), grain=1))
        for q in (-1, 1):
            base.append(box(1.25, 0.035, 0.05, oak(0.9), 0.22, q * 0.26, 0.205, r=0.006))
            for lx in (-0.3, 0.72):
                base.append(box(0.045, 0.045, 0.22, oak(0.9), lx, q * 0.26, 0, r=0.006))
        base.append(upholstered(1.0, 0.56, 0.07, linen("#F6F2EA"), 0.24, 0, 0.285, r=0.03, crown=0.01, seed=s + 3))
        base.append(upholstered(0.62, 0.56, 0.07, linen("#F6F2EA"), -0.5, 0, 0.5, r=0.03, rot=(0, 0.62, 0), crown=0.01, seed=s + 5))
        base.append(pillow(0.3, 0.46, 0.13, linen(RED2 if s > 0 else "#9DD0C8"), -0.62, 0, 0.71, rot=(0, 0.62, 0), seed=s + 2))
        base.append(towel_roll(0.06, 0.4, terry(RED2 if s < 0 else "#F3F1EC"), 0.62, 0, 0.41, rot=(0, 0, pi / 2)))
        group(base, (s * 1.35, 0.1, 0.05), (0, 0, 0 if s < 0 else pi), 1.05)
    # parasol with wide stripes
    cyl(0.28, 0.06, stone("#F2EFEA"), 0, 0.15, 0.05, seg=48, bevel=0.015)
    cyl(0.022, 2.25, oak(0.95), 0, 0.15, 0.1, seg=20)
    seg, rr = 96, 1.35
    bm = bmesh.new()
    top = bm.verts.new((0, 0, 0.52))
    rings = []
    for k, (q, z) in enumerate(((0.35, 0.42), (0.7, 0.28), (1.0, 0.1), (1.005, -0.06))):
        rings.append([bm.verts.new((rr * q * cos(2 * pi * i / seg), rr * q * sin(2 * pi * i / seg), z - (0.035 * abs(sin(pi * i * 8 / seg)) * q if k < 3 else 0.02 * abs(sin(pi * i * 8 / seg))))) for i in range(seg)])
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((top, rings[0][i], rings[0][j]))
        for a_, b_ in zip(rings, rings[1:]):
            bm.faces.new((a_[i], b_[i], b_[j], a_[j]))
    o = finish(from_bm(bm, "parasol"), linen("#F8F5EF"), angle=50)
    o.data.materials.append(linen(RED2))
    for f in o.data.polygons:
        a_ = math.atan2(f.center.y, f.center.x) / (2 * pi) % 1
        f.material_index = int(a_ * 16 + 1e-6) % 2
    put(o, (0, 0.15, 2.0))
    solidify(o, 0.012)
    # side table with a carafe
    cyl(0.24, 0.03, stone("#F2EFEA"), 0, -0.35, 0.47, seg=56, bevel=0.01)
    cyl(0.03, 0.42, brass(), 0, -0.35, 0.05, seg=20)
    cyl(0.14, 0.02, brass(), 0, -0.35, 0.05, seg=40)
    lathe(spline([(0.04, 0), (0.05, 0.03), (0.052, 0.12), (0.03, 0.18), (0.032, 0.22)], 5), plain("#DDEFEC", 0.05, coat=1), 0.05, -0.33, 0.5, seg=36)
    for k in (-1, 1):
        cyl(0.028, 0.075, plain("#EAF5F3", 0.08, coat=1), -0.07 + k * 0.05, -0.4, 0.5, seg=28)
    area(-5.5, -8, 9, 3, 3, 2300, "#FFF3E0", rot=(radians(44), 0, radians(-32)))
    world(0.85, "#EEF7F7")


ROOMS = {"pool": pool, "sauna": sauna, "massage": massage, "face": face, "nails": nails, "lounge": lounge, "terrace": terrace}
