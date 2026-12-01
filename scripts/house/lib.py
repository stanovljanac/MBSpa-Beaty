"""Shared Blender helpers for the 3D house and the cover objects (bpy 4.5).

Everything is built in metres. A room spans x -2..2, y -1.6 (open front) .. 1.6, z 0..2.8.
"""
import bpy, bmesh, math, random, os, glob
from mathutils import Vector, Matrix, Euler, noise
from math import pi, sin, cos, radians

ASSETS = os.environ["SPA_ASSETS"]
W, D, H = 4.0, 3.2, 2.8
X, Y = W / 2, D / 2
RED, BLUE, WHITE, INK = "#6E1026", "#9DD0C8", "#F6F5F2", "#26282B"


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _M.clear()
    random.seed(seed)
    noise.seed_set(seed)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- materials
_M = {}


def _bsdf(m):
    return m.node_tree.nodes["Principled BSDF"]


def plain(color, rough=0.5, metal=0.0, coat=0.0, emit=0.0, name=None, sheen=0.0, sss=0.0, bump=0.0, bscale=30, trans=0.0, alpha=1.0):
    key = ("plain", color, rough, metal, coat, emit, sheen, sss, bump, bscale, trans, alpha)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(name or f"plain_{color}")
    m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Alpha"].default_value = alpha
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.02, 0.015, 0.012)
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bscale
        n.inputs["Detail"].default_value = 6
        g = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(g.outputs["Position"], n.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.01
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    _M[key] = m
    return m


_MEAN = {}


def mean_lum(path):
    """Average linear luminance of a texture, so tints come out as the colour asked for."""
    if path not in _MEAN:
        im = bpy.data.images.load(path, check_existing=True)
        import numpy as np
        a = np.empty(len(im.pixels), dtype=np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[::37, :3]
        a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        _MEAN[path] = float(a.max(1).mean())
    return _MEAN[path]


def tex(tid, scale=1.0, tint=None, mix=0.0, rough=None, bump=0.6, sat=1.0, val=1.0, var=0.0, sheen=0.0, coat=0.0):
    """Poly Haven texture on metric UVs. `tint`+`mix` recolours, `var` jitters brightness per object."""
    key = ("tex", tid, scale, tint, mix, rough, bump, sat, val, var, sheen, coat)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(f"tex_{tid}")
    m.use_nodes = True
    nt = m.node_tree
    b = _bsdf(m)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1 / scale)
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"])

    def img(kind, data):
        p = f"{ASSETS}/t/{tid}/{kind}.jpg"
        if not os.path.exists(p):
            return None
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(p, check_existing=True)
        if data:
            n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n

    d = img("Diffuse", False)
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    nt.links.new(d.outputs["Color"], hsv.inputs["Color"])
    out = hsv.outputs["Color"]
    if var:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "var"
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY_ADD"
        mm.inputs[1].default_value = var
        mm.inputs[2].default_value = val
        nt.links.new(at.outputs["Fac"], mm.inputs[0])
        nt.links.new(mm.outputs[0], hsv.inputs["Value"])
    if tint:
        if mix >= 1:
            hsv.inputs["Value"].default_value = val / mean_lum(f"{ASSETS}/t/{tid}/Diffuse.jpg")
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        lum = nt.nodes.new("ShaderNodeHueSaturation")
        lum.inputs["Saturation"].default_value = 1 - mix
        lum.inputs["Value"].default_value = 1.0
        nt.links.new(out, lum.inputs["Color"])
        nt.links.new(lum.outputs["Color"], mx.inputs["A"])
        mx.inputs["B"].default_value = lin(tint)
        out = mx.outputs["Result"]
    nt.links.new(out, b.inputs["Base Color"])
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Coat Weight"].default_value = coat
    if rough is not None:
        b.inputs["Roughness"].default_value = rough
    else:
        r = img("Rough", True)
        if r:
            nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    n = img("nor_gl", True)
    if n and bump:
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.uv_map = "UVMap"
        nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    _M[key] = m
    return m


def tiles(colors, size=(0.1, 0.1), grout="#E9EFEE", gap=0.006, rough=0.18, offset=0.0, bump=0.5, coat=0.4):
    """Handmade glazed tiles: per-tile tone from a short palette, soft grout."""
    key = ("tiles", tuple(colors), size, grout, gap, rough, offset)
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new("tiles")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = _bsdf(m)
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(uv.outputs["UV"], sep.inputs[0])

    def math_(op, a, bb=None, c=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, bb, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    v = math_("DIVIDE", sep.outputs["Y"], size[1])
    row = math_("FLOOR", v)
    u0 = math_("DIVIDE", sep.outputs["X"], size[0])
    u = math_("ADD", u0, math_("MULTIPLY", math_("MODULO", row, 2.0), offset))
    col = math_("FLOOR", u)
    fu, fv = math_("FRACT", u), math_("FRACT", v)
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L(col, comb.inputs[0])
    L(row, comb.inputs[1])
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "2D"
    L(comb.outputs[0], wn.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    while len(els) < len(colors):
        els.new(0.5)
    for i, c in enumerate(colors):
        els[i].position = i / len(colors)
        els[i].color = lin(c)
    L(wn.outputs["Value"], ramp.inputs["Fac"])
    gx, gy = gap / size[0], gap / size[1]

    def edge(f, g):
        d = math_("MINIMUM", f, math_("SUBTRACT", 1.0, f))
        n = nt.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs["From Min"].default_value = g * 0.5
        n.inputs["From Max"].default_value = g * 1.3
        L(d, n.inputs["Value"])
        return n.outputs[0]

    mask = math_("MULTIPLY", edge(fu, gx), edge(fv, gy))
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L(mask, mx.inputs["Factor"])
    mx.inputs["A"].default_value = lin(grout)
    L(ramp.outputs["Color"], mx.inputs["B"])
    L(mx.outputs["Result"], b.inputs["Base Color"])
    rr = math_("SUBTRACT", 0.85, math_("MULTIPLY", mask, 0.85 - rough))
    L(rr, b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = coat
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18
    L(uv.outputs["UV"], nz.inputs["Vector"])
    ht = math_("ADD", mask, math_("MULTIPLY", nz.outputs["Fac"], 0.5))
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.003
    L(ht, bp.inputs["Height"])
    L(bp.outputs["Normal"], b.inputs["Normal"])
    _M[key] = m
    return m


# the house palette
def plaster(c="#F4F2EE"): return plain(c, 0.88, bump=0.12, bscale=9)
def oak(v=1.0): return tex("oak_veneer_01", 0.9, rough=0.5, bump=0.25, val=1.12 * v, sat=0.92, var=0.22)
def pale_oak(v=1.0): return tex("white_oak_veneer", 0.9, rough=0.5, bump=0.25, val=1.1 * v, sat=0.85, var=0.2)
def hinoki(v=1.0): return tex("hinoki_planks", 1.4, rough=0.6, bump=0.3, val=v, sat=0.95, var=0.2)
def linen(c="#F1EEE8"): return tex("rough_linen", 0.35, tint=c, mix=1.0, rough=0.9, bump=0.7, sheen=0.1)
def terry(c="#F3F1EC"): return tex("terry_cloth", 0.3, tint=c, mix=1.0, rough=0.95, bump=1.0, sheen=0.1)
def boucle(c="#F1EEE8"): return plain(c, 0.95, sheen=0.3, bump=0.9, bscale=95)
def leather(c="#EFEBE4"): return tex("leather_white", 0.7, tint=c, mix=1.0, rough=0.42, bump=0.4)
def stone(c="#E7E4DE"): return tex("marble_01", 1.2, tint=c, mix=1.0, rough=0.35, bump=0.2)
def brass(): return plain("#C9A469", 0.28, 1.0)
def chrome(): return plain("#DADDE0", 0.14, 1.0)
def glow(c="#FFE3B8", s=8.0): return plain(c, 0.5, emit=s)


# ---------------------------------------------------------------- geometry
def finish(o, mat=None, smooth=True, angle=40, grain=None, uv=True):
    me = o.data
    if mat:
        me.materials.clear()
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        bm = bmesh.new()
        bm.from_mesh(me)
        lim = radians(angle)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                e.smooth = e.calc_face_angle(0) < lim
        bm.to_mesh(me)
        bm.free()
    if uv:
        uvbox(o, grain)
    a = me.attributes.get("var") or me.attributes.new("var", "FLOAT", "POINT")
    r = random.uniform(-0.5, 0.5)
    a.data.foreach_set("value", [r] * len(me.vertices))
    return o


def uvbox(o, grain=None):
    """Metric box UVs in local space; V runs along `grain` (longest side by default)."""
    me = o.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    if grain is None:
        co = [v.co for v in me.vertices]
        ext = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
        grain = max(range(3), key=lambda i: ext[i])
    ou, ov = random.uniform(0, 5), random.uniform(0, 5)
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [i for i in range(3) if i != ax]
        if grain == a:
            a, b = b, a
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (c[a] + ou, c[b] + ov)


def from_bm(bm, name="m"):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def put(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    o.location = loc
    o.rotation_euler = rot
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def box(w, d, h, mat, x=0, y=0, z=0, r=0.006, seg=2, rot=(0, 0, 0), grain=None, center=False):
    """Box sitting on z (or centred), bevelled."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    r = min(r, w * 0.45, d * 0.45, h * 0.45)
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=0.5, affect="EDGES")
    o = from_bm(bm, "box")
    finish(o, mat, angle=35, grain=grain)
    return put(o, (x, y, z if center else z + h / 2), rot)


def lathe(pts, mat, x=0, y=0, z=0, seg=48, rot=(0, 0, 0), smooth_pts=0, cap=True):
    """Surface of revolution from (radius, height) points."""
    if smooth_pts:
        pts = spline(pts, smooth_pts)
    bm = bmesh.new()
    rings = []
    for r, h in pts:
        if r < 1e-5:
            rings.append([bm.verts.new((0, 0, h))])
        else:
            rings.append([bm.verts.new((r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), h)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap:
        for ring in (rings[0], rings[-1]):
            if len(ring) > 1:
                try:
                    bm.faces.new(ring)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, "lathe")
    finish(o, mat, angle=38)
    return put(o, (x, y, z), rot)


def spline(pts, n):
    """Catmull-Rom through points."""
    P = [Vector((*p, 0)) if len(p) == 2 else Vector(p) for p in pts]
    P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n
            a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return [tuple(v[:len(pts[0])]) for v in out]


def cyl(r, h, mat, x=0, y=0, z=0, seg=40, bevel=0.004, rot=(0, 0, 0), r2=None):
    r2 = r if r2 is None else r2
    b = min(bevel, r * 0.4, h * 0.4, max(r2, 0.001) * 0.4)
    return lathe([(0, 0), (r - b, 0), (r, b), (r2, h - b), (max(r2 - b, 0.0), h), (0, h)], mat, x, y, z, seg, rot)


def tube(pts, r, mat, seg=12, smooth_pts=8, closed=False):
    """Pipe through 3D points."""
    path = spline(pts, smooth_pts) if smooth_pts and not closed else pts
    c = bpy.data.curves.new("tube", "CURVE")
    c.dimensions = "3D"
    s = c.splines.new("POLY")
    s.points.add(len(path) - 1)
    for p, q in zip(s.points, path):
        p.co = (*q, 1)
    s.use_cyclic_u = closed
    c.bevel_depth = r
    c.bevel_resolution = max(2, seg // 4)
    c.use_fill_caps = True
    tmp = link(bpy.data.objects.new("tube", c))
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    o = link(bpy.data.objects.new("tube", me))
    return finish(o, mat, angle=50)


def sphere(r, mat, x=0, y=0, z=0, sub=4, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    o = from_bm(bm, "sphere")
    finish(o, mat, angle=80)
    return put(o, (x, y, z))


def pebble(size, mat, x=0, y=0, z=0, flat=0.45, seed=0, sub=4, rot=0):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        n = noise.noise(v.co * 0.9 + Vector((seed * 7.3, seed, 0)))
        v.co *= 1 + 0.18 * n
        v.co.x *= size
        v.co.y *= size * 0.82
        v.co.z *= size * flat
    o = from_bm(bm, "pebble")
    finish(o, mat, angle=80)
    return put(o, (x, y, z), (0, 0, rot))


def grid(w, d, nx, ny):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
    bmesh.ops.scale(bm, vec=(w, d, 1), verts=bm.verts)
    return bm


def noise_disp(o, amp, scale, seed=0, axis=None):
    for v in o.data.vertices:
        n = noise.fractal(v.co * scale + Vector((seed, seed * 2, 0)), 0.6, 2, 3)
        if axis is None:
            v.co += v.normal * n * amp
        else:
            v.co[axis] += n * amp
    return o


def pillow(w, d, h, mat, x=0, y=0, z=0, rot=(0, 0, 0), n=36, seed=0, pinch=0.07, p=3.0):
    bm = bmesh.new()
    vs = {}
    for side in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = i / n * 2 - 1, j / n * 2 - 1
                edge = i in (0, n) or j in (0, n)
                if side < 0 and edge:
                    vs[side, i, j] = vs[1, i, j]
                    continue
                k = max(0, (1 - abs(u) ** p) * (1 - abs(v) ** p)) ** 0.5
                px = u * w / 2 * (1 - pinch * (1 - v * v) * abs(u) ** 2)
                py = v * d / 2 * (1 - pinch * (1 - u * u) * abs(v) ** 2)
                wr = 0.06 * noise.fractal(Vector((u * 2.2, v * 2.2, seed + side)), 0.7, 2, 4)
                vs[side, i, j] = bm.verts.new((px, py, side * h / 2 * k * (1 + wr * 2)))
    for side in (1, -1):
        for i in range(n):
            for j in range(n):
                q = [vs[side, i, j], vs[side, i + 1, j], vs[side, i + 1, j + 1], vs[side, i, j + 1]]
                bm.faces.new(q if side > 0 else q[::-1])
    o = from_bm(bm, "pillow")
    finish(o, mat, angle=70)
    return put(o, (x, y, z), rot)


def towel_roll(r, l, mat, x=0, y=0, z=0, rot=(0, 0, 0), t=0.016, seed=0):
    """Rolled towel: a real spiral with soft thickness."""
    turns = r / (t * 1.12)
    n = int(turns * 26)
    prof = []
    for i in range(n + 1):
        a = i / n * turns * 2 * pi
        prof.append((0.012 + (r - 0.012) * (i / n), a))
    nl = 26
    bm = bmesh.new()
    rows = []
    for k in range(nl + 1):
        u = k / nl
        xx = (u - 0.5) * l
        endr = min(1, min(u, 1 - u) * l / 0.02)
        row = []
        for side in (0, 1):
            seq = prof if side == 0 else prof[::-1]
            for rr, a in seq:
                th = t * 0.98 * (0.55 + 0.45 * endr ** 0.5)
                q = rr + (th * 0.5 if side == 0 else -th * 0.5) + 0.0025 * noise.noise(Vector((xx * 22, a * 2.2, seed)))
                row.append(bm.verts.new((xx + (0.004 * noise.noise(Vector((a * 1.4, seed, side))) if endr < 1 else 0), q * cos(a), q * sin(a))))
        rows.append(row)
    m = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for row in (rows[0], rows[-1]):
        half = m // 2
        for i in range(half - 1):
            bm.faces.new((row[i], row[i + 1], row[m - 2 - i], row[m - 1 - i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, "roll")
    finish(o, mat, angle=60, grain=0)
    return put(o, (x, y, z), rot)


def folded(w, d, mat, x=0, y=0, z=0, layers=3, t=0.022, rot=(0, 0, 0), seed=0):
    """Folded towel: stacked layers with round folded fronts."""
    objs = []
    for k in range(layers):
        rr = t * 0.5
        prof = []
        for a in range(9):
            q = -pi / 2 + pi * a / 8
            prof.append((-d / 2 - cos(q) * rr, rr + sin(q) * rr))
        ring = prof[::-1] + [(d / 2, t * 0.06), (d / 2, t * 0.94)]
        nx = 24
        bm = bmesh.new()
        rows = []
        for i in range(nx + 1):
            u = i / nx
            xx = (u - 0.5) * w
            endr = min(1.0, min(u, 1 - u) * w / 0.018)
            row = []
            for (yy, zz) in ring:
                z0 = t / 2 + (zz - t / 2) * (0.5 + 0.5 * endr ** 0.5)
                sag = 0.004 * noise.noise(Vector((xx * 6, yy * 6, seed + k * 3)))
                row.append(bm.verts.new((xx, yy + 0.004 * noise.noise(Vector((xx * 9, k, seed))), k * t * 0.93 + z0 + sag)))
            rows.append(row)
        m = len(ring)
        for a, b in zip(rows, rows[1:]):
            for i in range(m):
                j = (i + 1) % m
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        objs.append(finish(from_bm(bm, "fold"), mat, angle=50))
    return put(join(objs), (x, y, z), rot)


def curtain(w, h, mat, x=0, y=0, z=0, folds=14, depth=0.05, rot=(0, 0, 0), seed=0):
    nx, nz = folds * 12, 24
    bm = bmesh.new()
    rows = []
    for k in range(nz + 1):
        t = k / nz
        row = []
        for i in range(nx + 1):
            u = i / nx
            ph = u * folds * 2 * pi + 0.9 * noise.noise(Vector((u * 5, seed, t * 0.5)))
            amp = depth * (0.65 + 0.35 * (1 - t)) * (1 + 0.5 * noise.noise(Vector((u * 7, seed + 4, 0))))
            row.append(bm.verts.new(((u - 0.5) * w + 0.25 * depth * cos(ph * 2), amp * sin(ph), t * h)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(nx):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = from_bm(bm, "curtain")
    finish(o, mat, angle=70)
    return put(o, (x, y, z), rot)


def join(objs):
    objs = [o for o in objs if o]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0], selected_objects=objs):
        bpy.ops.object.join()
    return objs[0]


def group(objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Move a list of objects together."""
    M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = M @ o.matrix_world
    return objs


def model(mid, loc=(0, 0, 0), rot=0.0, height=None, scale=1.0, only=None, recolor=None, decimate=None):
    """Import a Poly Haven glTF, optionally normalised to `height`; returns one joined mesh."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{ASSETS}/m/{mid}/{mid}.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH" and (only is None or any(k in o.name for k in only))]
    bpy.context.view_layer.update()
    for o in meshes:
        M = o.matrix_world.copy()
        o.parent = None
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.transform(M)
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o not in meshes:
            bpy.data.objects.remove(o)
    o = join(meshes) if len(meshes) > 1 else meshes[0]
    if o.data.uv_layers:
        o.data.uv_layers[0].name = "UVMap"
    co = [v.co for v in o.data.vertices]
    mn = Vector([min(c[i] for c in co) for i in range(3)])
    mx = Vector([max(c[i] for c in co) for i in range(3)])
    mid_ = (mn + mx) / 2
    o.data.transform(Matrix.Translation((-mid_.x, -mid_.y, -mn.z)))
    if height:
        scale = height / (mx.z - mn.z)
    o.data.transform(Matrix.Scale(scale, 4))
    if decimate:
        md = o.modifiers.new("d", "DECIMATE")
        md.ratio = decimate
        apply_mods(o)
    if recolor:
        for s in o.material_slots:
            nm = s.material.name.lower()
            for k, mat in recolor.items():
                if k == "*" or k in nm:
                    s.material = mat
                    break
    put(o, loc, (0, 0, rot))
    return o


def tint_model(o, key, color, mix=1.0, val=1.0):
    """Recolour an imported material by multiplying its desaturated base texture."""
    for s in o.material_slots:
        if key != "*" and key not in s.material.name.lower():
            continue
        m = s.material = s.material.copy()
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        inp = b.inputs["Base Color"]
        if not inp.links:
            inp.default_value = lin(color)
            continue
        src = inp.links[0].from_socket
        h = nt.nodes.new("ShaderNodeHueSaturation")
        h.inputs["Saturation"].default_value = 1 - mix
        h.inputs["Value"].default_value = val
        nt.links.new(src, h.inputs["Color"])
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type = "RGBA"
        x.blend_type = "MULTIPLY"
        x.inputs["Factor"].default_value = 1
        nt.links.new(h.outputs["Color"], x.inputs["A"])
        x.inputs["B"].default_value = lin(color)
        nt.links.new(x.outputs["Result"], inp)
    return o


def cloth(sheet, colliders, frames=70, mass=0.3, stiff=8, bend=0.6, quality=8, pin=None, gravity=1.0):
    """Drop a sheet mesh on colliders and freeze the result."""
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    for c in colliders:
        c.modifiers.new("Collision", "COLLISION")
        c.collision.thickness_outer = 0.006
        c.collision.cloth_friction = 12
    md = sheet.modifiers.new("Cloth", "CLOTH")
    s = md.settings
    s.quality = quality
    s.mass = mass
    s.tension_stiffness = s.compression_stiffness = stiff
    s.shear_stiffness = stiff * 0.6
    s.bending_stiffness = bend
    s.air_damping = 1.5
    s.effector_weights.gravity = gravity
    md.collision_settings.distance_min = 0.005
    md.collision_settings.collision_quality = 4
    md.collision_settings.use_self_collision = False
    md.point_cache.frame_start, md.point_cache.frame_end = 1, frames
    if pin:
        g = sheet.vertex_groups.new(name="pin")
        g.add(pin, 1.0, "ADD")
        s.vertex_group_mass = "pin"
    for f in range(1, frames + 1):
        sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(sheet.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    sheet.modifiers.clear()
    sheet.data = me
    for c in colliders:
        for m in list(c.modifiers):
            if m.type == "COLLISION":
                c.modifiers.remove(m)
    sc.frame_set(1)
    return sheet


def apply_mods(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me
    return o


def solidify(o, t):
    m = o.modifiers.new("s", "SOLIDIFY")
    m.thickness = t
    m.offset = 1
    return apply_mods(o)


def subsurf(o, n=1):
    m = o.modifiers.new("ss", "SUBSURF")
    m.levels = m.render_levels = n
    return apply_mods(o)


# ---------------------------------------------------------------- lights
def area(x, y, z, sx, sy, power, color="#FFFFFF", rot=(0, 0, 0), spread=pi):
    l = bpy.data.lights.new("area", "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = sx, sy
    l.energy = power
    l.color = lin(color)[:3]
    l.spread = spread
    return put(link(bpy.data.objects.new("area", l)), (x, y, z), rot)


def point(x, y, z, power, color="#FFD9A8", r=0.05):
    l = bpy.data.lights.new("pt", "POINT")
    l.energy = power
    l.color = lin(color)[:3]
    l.shadow_soft_size = r
    return put(link(bpy.data.objects.new("pt", l)), (x, y, z))


def spot(x, y, z, power, angle=60, blend=0.6, color="#FFE8C8", rot=(0, 0, 0), r=0.04):
    l = bpy.data.lights.new("sp", "SPOT")
    l.energy = power
    l.color = lin(color)[:3]
    l.spot_size = radians(angle)
    l.spot_blend = blend
    l.shadow_soft_size = r
    return put(link(bpy.data.objects.new("sp", l)), (x, y, z), rot)


def world(strength=0.35, color="#FFFFFF"):
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = lin(color)
    bg.inputs[1].default_value = strength
    bpy.context.scene.world = w


# ---------------------------------------------------------------- render
def setup(samples=64, w=1000, h=720, look="AgX - Medium High Contrast", exposure=0.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "CUDA"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "CUDA"
    c = sc.cycles
    c.device = "GPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 8
    c.diffuse_bounces = 5
    c.glossy_bounces = 3
    c.transmission_bounces = 6
    c.transparent_max_bounces = 8
    c.sample_clamp_indirect = 6
    c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = look
    sc.view_settings.exposure = exposure
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"


def camera(loc=(0, -11.4, 1.95), target=(0, 0, 1.38), lens_fov=22):
    c = bpy.data.cameras.new("cam")
    c.sensor_fit = "HORIZONTAL"
    c.angle = radians(lens_fov)
    c.clip_end = 400
    o = link(bpy.data.objects.new("cam", c))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    return o


def shot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- room shell
T = 0.12


def shell(floor, back, left, right, ceil, back_parts=True):
    """Open-front box. Cut faces at the front stay plain white like a section model."""
    cut = plain("#FFFFFE", 0.9, emit=0.38, name="plain_#FFFFFF_cut")
    out = {}
    out["floor"] = box(W, D, 0.04, floor, 0, 0, -0.06, r=0)
    box(W + T, D, 0.12, cut, 0, 0, -0.18, r=0)
    out["ceil"] = box(W, D, 0.02, ceil, 0, 0, H, r=0)
    box(W + T, D, 0.12, cut, 0, 0, H + 0.02, r=0)
    if back_parts:
        out["back"] = box(W, 0.05, H, back, 0, Y - 0.025, 0, r=0)
    out["left"] = box(0.02, D, H, left, -X + 0.01, 0, 0, r=0)
    out["right"] = box(0.02, D, H, right, X - 0.01, 0, 0, r=0)
    for s in (-1, 1):
        box(T / 2, D, H + 0.08, cut, s * (X + T / 4), 0, -0.06, r=0)
    return out


def front_fill(power=60):
    """Soft studio light through the open front."""
    area(0, -4.2, 3.4, 5.0, 2.4, power, "#FFFFFF", rot=(radians(62), 0, 0))
