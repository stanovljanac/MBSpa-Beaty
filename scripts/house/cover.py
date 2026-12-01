"""The four floating objects on the cover, seen from above (z points at the visitor).

python cover.py preview <name>      quick still
python cover.py bake <name> [size] [samples]
"""
import sys
from props import *
import numpy as np

RED2 = "#6E1026"
SKIN = lambda: plain("#E2BDA6", 0.48, sss=0.1)


def human(name, levels=1):
    f = glob.glob(f"{ASSETS}/human/*/*.blend")[0]
    with bpy.data.libraries.load(f) as (a, b):
        b.objects = [name]
    o = link(b.objects[0])
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    sets = [d.value for d in o.data.attributes[".sculpt_face_set"].data]
    a = o.data.attributes.new("fset", "INT", "FACE")
    a.data.foreach_set("value", sets)
    for m in o.modifiers:
        if m.type == "MULTIRES":
            m.levels = m.render_levels = min(levels, m.total_levels)
    apply_mods(o)
    o.data.materials.clear()
    o.data.materials.append(SKIN())
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    return o


def to_mesh_space(o):
    bpy.context.view_layer.update()
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    return o


def band(points, w, t, mat, seg=40, taper=True, twist=0.0):
    """Soft towel strip: an elliptical tube along a spline."""
    path = spline(points, seg // max(1, len(points) - 1))
    n = len(path)
    P = [Vector(p) for p in path]
    bm = bmesh.new()
    rows = []
    m = 20
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        out = Vector((p.x, p.y * 0.4, p.z)).normalized() if p.length > 0 else Vector((0, 0, 1))
        side = d.cross(out).normalized()
        up = side.cross(d).normalized()
        k = i / (n - 1)
        s = (max(0.02, sin(pi * k)) ** 0.35) if taper else 1.0
        row = []
        for q in range(m):
            a = 2 * pi * q / m + twist * k
            cx, cy = cos(a), sin(a)
            fold = 1 + 0.07 * sin(3 * a + k * 9)
            row.append(bm.verts.new(p + side * (cx * w / 2 * s * fold) + up * (cy * t / 2 * s * fold)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for q in range(m):
            j = (q + 1) % m
            bm.faces.new((a[q], a[j], b[j], b[q]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(from_bm(bm, "band"), mat, angle=80)


def face_material():
    """Skin, clay and lips in one material; the borders are painted per vertex, so they stay smooth."""
    m = plain("#E2BDA6", 0.48, sss=0.1).copy()
    m.name = "face"
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    prev = None
    for name, color, w in (("clay", "#8DC3BC", 0.03), ("lip", "#B23A50", 0.06)):
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = name
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs[1].default_value, mr.inputs[2].default_value = -w, w
        nt.links.new(at.outputs["Fac"], mr.inputs[0])
        mx = nt.nodes.new("ShaderNodeMixRGB")
        mx.inputs[1].default_value = lin("#E2BDA6")
        mx.inputs[2].default_value = lin(color)
        nt.links.new(mr.outputs[0], mx.inputs[0])
        if prev:
            nt.links.new(prev.outputs[0], mx.inputs[1])
        else:
            rg = nt.nodes.new("ShaderNodeMapRange")
            rg.inputs[3].default_value, rg.inputs[4].default_value = 0.46, 0.8
            nt.links.new(mr.outputs[0], rg.inputs[0])
            nt.links.new(rg.outputs[0], b.inputs["Roughness"])
        prev = mx
    nt.links.new(prev.outputs[0], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- face
def face():
    h = human("GEO-head_sculpting_realistic", 1)
    put(h, (0, 0, 0), (-pi / 2, 0, 0))
    to_mesh_space(h)  # face looks at +z, crown at +y
    # clay mask over cheeks, forehead, nose and chin
    h.data.materials.clear()
    h.data.materials.append(face_material())
    subsurf(h, 2)
    me = h.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 0.04], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    val = {"clay": [], "lip": []}
    for v in me.vertices:
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        wob = 0.05 * sin(v.co.x * 130 + 2 * sin(y * 70)) + 0.04 * sin(y * 150 + v.co.x * 60)
        eye = ((x - 0.033) / 0.027) ** 2 + ((y - 0.295) / 0.016) ** 2 - 1
        mouth = (x / 0.033) ** 2 + ((y - 0.2215) / 0.0155) ** 2 - 1
        oval = 1 - abs(x / 0.072) ** 2.4 - abs((y - 0.272) / 0.1) ** 2.6 + wob
        val["clay"].append(min(oval, eye, mouth, (v.normal.z - 0.1) * 2, (z - 0.06) * 20))
        val["lip"].append(min(1 - (x / 0.0265) ** 2 - ((y - 0.2215) / 0.0092) ** 2, (z - 0.11) * 20))
    for n_ in val:
        me.attributes.new(n_, "FLOAT", "POINT").data.foreach_set("value", val[n_])
    # cucumber slices
    for s in (-1, 1):
        o = cucumber()
        zt = max(v.co.z for v in h.data.vertices if (Vector((s * 0.034, 0.296)) - v.co.xy).length < 0.014)
        put(o, (s * 0.0345, 0.296, zt + 0.0085), (radians(4), radians(s * 13), s * 0.4))
    # turban
    red = terry(RED2)
    sphere(0.1, red, 0, 0.335, -0.015, sub=5, scale=(1.02, 1.0, 1.22))
    for k, (off, w, zz, peak) in enumerate(((0.0, 0.062, 0.0, 0.0), (0.03, 0.06, -0.022, 0.012), (0.06, 0.055, -0.055, 0.02))):
        pts = []
        for i in range(9):
            a = radians(-12 + 204 * i / 8)
            pts.append((cos(a) * (0.092 + off * 0.1), 0.3 + sin(a) * (0.083 + off * 0.75) + peak * sin(a), 0.05 + zz + 0.045 * sin(a) ** 2))
        band(pts, w, 0.044, red, seg=56)
    band([(-0.06, 0.4, 0.06), (-0.02, 0.425, 0.095), (0.035, 0.42, 0.1), (0.085, 0.375, 0.06)], 0.05, 0.05, red, seg=40, twist=1.2)
    band([(0.07, 0.4, 0.05), (0.02, 0.43, 0.088), (-0.04, 0.44, 0.06)], 0.044, 0.04, red, seg=36, twist=-1.0)
    # towel over the shoulders
    wh = terry("#F6F4EF")
    for yy, w, zz in ((0.024, 0.2, -0.006),):
        pts = [(-0.185, yy + 0.02, -0.075 + zz), (-0.15, yy + 0.02, 0.018 + zz), (-0.07, yy + 0.004, 0.066 + zz), (0.0, yy, 0.074 + zz), (0.07, yy + 0.004, 0.066 + zz), (0.15, yy + 0.02, 0.018 + zz), (0.185, yy + 0.02, -0.075 + zz)]
        band(pts, w, 0.06, wh, seg=84, taper=False)
    pillow(0.5, 0.36, 0.13, linen("#FBFAF7"), 0, 0.3, -0.12, n=44, seed=3)
    return (0, 0.215, 0), 0.272


def cucumber(r=0.0255, t=0.006):
    bm = bmesh.new()
    seg, rings = 56, 18
    prev = None
    vs = []
    for k in range(rings + 1):
        q = r * k / rings
        if k == 0:
            vs.append([bm.verts.new((0, 0, t / 2))])
            continue
        row = []
        for i in range(seg):
            a = 2 * pi * i / seg
            row.append(bm.verts.new((q * cos(a), q * sin(a), t / 2 - (0.0012 if k == rings else 0))))
        vs.append(row)
    bot = [bm.verts.new((r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), -t / 2)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((vs[0][0], vs[1][i], vs[1][j]))
        for k in range(1, rings):
            bm.faces.new((vs[k][i], vs[k + 1][i], vs[k + 1][j], vs[k][j]))
        bm.faces.new((vs[-1][i], bot[i], bot[j], vs[-1][j]))
    o = from_bm(bm, "cuke")
    skin, flesh, core, seed = plain("#2F5A2C", 0.4, coat=0.3), plain("#D7E7B4", 0.25, coat=0.5), plain("#C4DB98", 0.2, coat=0.6), plain("#F1EEC9", 0.3)
    finish(o, flesh, angle=40)
    for m in (skin, core, seed):
        o.data.materials.append(m)
    for p in o.data.polygons:
        c = p.center
        q, a = (c.x ** 2 + c.y ** 2) ** 0.5 / r, math.atan2(c.y, c.x)
        if q > 0.93 or c.z < t / 2 - 0.0015:
            p.material_index = 1
        elif q < 0.62:
            p.material_index = 2
            f = (a / (2 * pi) * 9) % 1
            if 0.3 < q < 0.55 and 0.3 < f < 0.7:
                p.material_index = 3
    return o


# ---------------------------------------------------------------- nails
def nails():
    h = human("Hand  - Realistic", 1)
    put(h, (0, 0, 0), (-pi / 2, 0, 0))  # back of the hand (-y) -> +z
    to_mesh_space(h)
    h.data.transform(Matrix.Rotation(pi, 4, "Z"))  # fingers up the screen
    me = h.data
    fs = [d.value for d in me.attributes["fset"].data]
    polys = [p for p in me.polygons if fs[p.index] == 10]
    centre = {}
    for k in set(fs):
        cs = [p.center for p in me.polygons if fs[p.index] == k]
        centre[k] = sum(cs, Vector()) / len(cs)
    # cluster the five nail beds
    groups = []
    for p in polys:
        for g in groups:
            if (g[0].center - p.center).length < 0.016:
                g.append(p)
                break
        else:
            groups.append([p])
    polish_m = plain("#74081F", 0.1, coat=1.0)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons])
    for g in groups:
        c = sum((p.center for p in g), Vector()) / len(g)
        n = sum((p.normal for p in g), Vector()).normalized()
        # finger direction: middle phalanx to tip
        tips = {3: 16, 4: 15, 5: 14, 11: 12, 21: 22}
        t = min(tips, key=lambda k: (centre[k] - c).length)
        d = centre[t] - centre[tips[t]]
        L, Wd = 0.027, 0.0142
        n = (n + Vector((0, 0, 0.8))).normalized()
        d = (d - n * d.dot(n)).normalized()
        s = n.cross(d).normalized()
        bm = bmesh.new()
        nu, nv = 14, 24
        rows, lift, slope = [], 0.0, 0.0
        for j in range(nv + 1):
            v = j / nv
            hw = Wd / 2 * (min(1.0, (v / 0.14) ** 0.5) if v < 0.14 else 1) * (1 if v < 0.5 else max(0.02, 1 - ((v - 0.5) / 0.5) ** 2.2) ** 0.62)
            base = c + d * (-0.0105 + v * L)
            hit = tree.ray_cast(base + n * 0.03, -n, 0.06)[0]
            if hit is not None and v < 0.62:
                new = (hit - base).dot(n)
                slope = new - lift if j else 0.0
                lift = new
            else:
                lift += max(-0.0004, min(0.0002, slope))
            row = []
            for i in range(nu + 1):
                u = i / nu * 2 - 1
                row.append(bm.verts.new(base + s * (u * hw) + n * (lift + 0.0016 - u * u * 0.0022 * (hw / (Wd / 2)) ** 2)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(nu):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = finish(from_bm(bm, "nail"), polish_m, angle=180)
        if o.data.polygons[0].normal.dot(n) < 0:
            o.data.flip_normals()
        md = o.modifiers.new("s", "SOLIDIFY")
        md.thickness = 0.0014
        md.offset = 0
        apply_mods(o)
        finish(o, polish_m, angle=60)
    subsurf(h, 1)
    # sleeve, cushion and board
    wh = terry("#F6F4EF")
    lathe(spline([(0.034, 0.0), (0.041, 0.004), (0.044, 0.03), (0.046, 0.075), (0.04, 0.08)], 5), wh, 0.003, -0.07, 0.002, seg=64, rot=(pi / 2, 0, 0)).scale = (1.0, 0.82, 1.0)
    lathe([(0.0, 0.0), (0.045, 0.0)], wh, 0.003, -0.148, 0.002, seg=48, rot=(pi / 2, 0, 0))
    board = lathe([(0, -0.012), (0.19, -0.012), (0.198, -0.006), (0.198, 0.004), (0.192, 0.008), (0.184, 0.008), (0.178, 0.002), (0, 0.002)], oak(1.0), 0.01, 0.04, -0.046, seg=110)
    board.scale = (0.92, 1.12, 1)
    folded(0.16, 0.14, wh, 0.004, -0.03, -0.045, layers=2, t=0.013, seed=3)
    for x, y, rz, c in ((-0.118, 0.06, 0.35, "#74081F"), (0.118, -0.005, -2.7, "#E7B6B0")):
        objs = [lathe([(0, 0), (0.0185, 0), (0.0215, 0.003), (0.0215, 0.036), (0.018, 0.044), (0.0085, 0.049)], plain(c, 0.08, coat=1.0), 0, 0, 0, seg=40, smooth_pts=3),
                cyl(0.0095, 0.048, plain("#F4F1EC", 0.25, coat=0.6), 0, 0, 0.049, seg=32, r2=0.0078)]
        group(objs, (x, y, -0.022), (0, 0, 0))
        M = Matrix.Translation((x, y, -0.02)) @ Euler((radians(-88), 0, rz)).to_matrix().to_4x4() @ Matrix.Translation((-x, -y, 0.022))
        bpy.context.view_layer.update()
        for o in objs:
            o.matrix_world = M @ o.matrix_world
    return (0.01, 0.042, 0), 0.224


# ---------------------------------------------------------------- pool
def pool():
    R, r = 0.72, 0.27
    red, wh = plain("#5C0618", 0.22, coat=0.7), plain("#FBFAF7", 0.25, coat=0.7)
    nu, nv = 256, 56
    bm = bmesh.new()
    rows = []
    for i in range(nu):
        a = 2 * pi * i / nu
        pan = (i / nu * 10) % 1
        row = []
        for j in range(nv):
            b = 2 * pi * j / nv
            inner = max(0, -cos(b))
            seam = 1 - 0.055 * math.exp(-((min(pan, 1 - pan)) / 0.035) ** 2)
            wr = 0.012 * inner * sin(a * 60 + 2 * sin(a * 7)) + 0.006 * inner * sin(a * 110)
            q = r * seam * (1 + wr * 1.6) * (0.96 if sin(b) < 0 else 1)
            row.append(bm.verts.new(((R + q * cos(b)) * cos(a), (R + q * cos(b)) * sin(a), q * sin(b) * 0.92)))
        rows.append(row)
    for i in range(nu):
        a, b = rows[i], rows[(i + 1) % nu]
        for j in range(nv):
            k = (j + 1) % nv
            bm.faces.new((a[j], b[j], b[k], a[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = finish(from_bm(bm, "ring"), wh, angle=180)
    o.data.materials.append(red)
    for p in o.data.polygons:
        a = math.atan2(p.center.y, p.center.x) / (2 * pi) % 1
        p.material_index = int(a * 10 + 1e-6) % 2
    # welded seam lines and valve
    tube([((R + r * 1.0) * cos(t * pi / 64), (R + r * 1.0) * sin(t * pi / 64), 0.02) for t in range(128)], 0.009, wh, closed=True)
    vx, vy = (R + 0.12) * cos(0.9), (R + 0.12) * sin(0.9)
    cyl(0.04, 0.03, wh, vx, vy, r * 0.8, seg=32, bevel=0.01)
    cyl(0.022, 0.035, wh, vx, vy, r * 0.8 + 0.03, seg=28, bevel=0.01)
    # folded towel and sunglasses resting on the ring
    return (0, 0, 0), 1.0


# ---------------------------------------------------------------- massage
def massage():
    cream = leather("#F6F2EB")
    y0, y1, B = -0.93, 0.56, 0.9
    pad = box(B, y1 - y0, 0.13, cream, 0, (y0 + y1) / 2, -0.13, r=0.06, seg=6)
    box(B * 0.94, (y1 - y0) * 0.96, 0.1, oak(1.0), 0, (y0 + y1) / 2, -0.24, r=0.02)
    tube([(0.155 * cos(a * 2 * pi / 48), 0.71 + 0.17 * sin(a * 2 * pi / 48), -0.055) for a in range(48)], 0.062, cream, seg=24, closed=True)
    b = human("GEO-body_female_realistic", 2)
    put(b, (0, 0, 0), (pi / 2, 0, 0))  # back (+y) -> +z, crown (+z) -> -y
    to_mesh_space(b)
    b.data.transform(Matrix.Rotation(pi, 4, "Z"))
    ys = [v.co.y for v in b.data.vertices]
    zs = sorted(v.co.z for v in b.data.vertices if abs(v.co.x) < 0.2)
    b.data.transform(Matrix.Translation((0, 0.83 - max(ys), -zs[len(zs) // 50] - 0.012)))
    b.data.polygons.foreach_set("use_smooth", [True] * len(b.data.polygons))
    bpy.context.view_layer.update()
    # sheet under the guest, towel across hips and legs
    box(B * 0.99, 1.2, 0.012, linen("#FBFAF7"), 0, -0.32, -0.003, r=0.005)
    drape(0.84, 0.92, 72, 78, (0, -0.31, 0.3), [pad, b], terry(RED2), 0.016, mass=0.4, bend=1.2, frames=70, smooth=4)
    # hair
    hair = plain("#3B1A1A", 0.42, bump=0.6, bscale=70, sheen=0.3)
    hy, hz = 0.725, 0.0
    tops = [v.co for v in b.data.vertices if v.co.y > 0.64 and abs(v.co.x) < 0.1]
    hz = max(v.z for v in tops)
    sphere(0.088, hair, 0, hy + 0.012, hz - 0.074, sub=5, scale=(0.98, 1.3, 1.0))
    for k in range(3):
        rr = 0.042 - k * 0.013
        tube([(rr * cos(a * pi / 16), hy + 0.02 + rr * sin(a * pi / 16), hz + 0.022 + k * 0.012) for a in range(32)], 0.016, hair, closed=True)
    # warm stones along the spine
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in b.data.vertices], [list(p.vertices) for p in b.data.polygons])
    for k, (yy, sz) in enumerate(((0.45, 0.046), (0.345, 0.052), (0.24, 0.048))):
        hit = tree.ray_cast(Vector((0.0, yy, 1)), Vector((0, 0, -1)))[0]
        if hit:
            pebble(sz, plain("#2C2E31", 0.38, bump=0.15, bscale=60, coat=0.3), 0.004 * (-1) ** k, yy, hit.z + sz * 0.3, seed=k + 2, rot=k * 0.8)
    return (0, -0.03, 0), 0.95


OBJ = {"face": face, "nails": nails, "pool": pool, "massage": massage}


EXPOSURE = 0.3
YAW = {"massage": 0.3, "face": -0.14, "nails": 0.2, "pool": 0.25}


def stage(name):
    c, r = OBJ[name]()
    bpy.context.view_layer.update()
    # centre, scale to radius 1, then stand it up so the visitor looks along +y
    M = Euler((pi / 2, 0, 0)).to_matrix().to_4x4() @ Matrix.Rotation(YAW[name], 4, "Z") @ Matrix.Scale(1 / r, 4) @ Matrix.Translation((-c[0], -c[1], -c[2]))
    for o in [o for o in bpy.data.objects if o.parent is None]:
        o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update()
    # sun from the upper left, as on the cover
    area(-4.2, -6.5, 5.2, 2.6, 2.6, 760, "#FFF6EA", rot=(radians(52), 0, radians(-33)))
    area(3.6, -5.5, -1.0, 4, 4, 110, "#EAF6F5", rot=(radians(98), 0, radians(33)))
    world(0.62, "#F2FAFA")


def cam():
    c = bpy.data.cameras.new("cam")
    c.type = "ORTHO"
    c.ortho_scale = 2.5
    o = link(bpy.data.objects.new("cam", c))
    o.location = (0, -10, 0)
    o.rotation_euler = (pi / 2, 0, 0)
    bpy.context.scene.camera = o


if __name__ == "__main__":
    mode, nm = sys.argv[1], sys.argv[2]
    if mode == "preview":
        reset(3)
        stage(nm)
        cam()
        setup(40, 700, 700, exposure=EXPOSURE)
        shot(os.path.join(os.environ["SPA_OUT"], f"cov_{nm}.png"))
    else:
        import bake
        bake.X, bake.Y = 50, 50
        bake.BUDGET, bake.PACK, bake.EXPOSURE, bake.PLANAR = 3.0, 0.003, EXPOSURE, True
        # they rock on the water, so a little of every side shows
        bake.DIRS = [Vector((sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e)))) for a in (-22, -10, 0, 10, 22) for e in (-22, -10, 0, 10, 22)]
        bake.bake_scene("cover_" + nm, int(sys.argv[3]) if len(sys.argv) > 3 else 2048, int(sys.argv[4]) if len(sys.argv) > 4 else 256, lambda: stage(nm), cam)
