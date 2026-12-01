"""Furniture and small props shared by the rooms."""
from lib import *


def board_floor(mat, bw=0.2):
    """Real boards with joints, so every plank catches light differently."""
    n = int(round(D / bw))
    for i in range(n):
        y = -Y + (i + 0.5) * D / n
        cut = random.uniform(-1.2, 1.2)
        for a, b in ((-X, cut), (cut, X)):
            box(b - a - 0.003, D / n - 0.003, 0.02, mat, (a + b) / 2, y, -0.02, r=0.002, seg=1, grain=0)


def slats(x0, x1, z0, z1, y, mat, w=0.045, gap=0.03, d=0.035, backing=None):
    n = int((x1 - x0 + gap) / (w + gap))
    tot = n * (w + gap) - gap
    x = (x0 + x1) / 2 - tot / 2 + w / 2
    for i in range(n):
        box(w, d, z1 - z0, mat, x + i * (w + gap), y - d / 2, z0, r=0.004)
    if backing:
        box(x1 - x0, 0.01, z1 - z0, backing, (x0 + x1) / 2, y, z0, r=0)


def candle(x, y, z, h=0.1, r=0.036, power=1.2):
    cyl(r, h, plain("#F7EBD8", 0.55, sss=0.4), x, y, z, bevel=0.008)
    lathe([(0, 0), (0.0055, 0.006), (0.0065, 0.014), (0.003, 0.028), (0, 0.036)], glow("#FFC56B", 60), x, y, z + h + 0.004, seg=12, smooth_pts=4)
    point(x, y, z + h + 0.03, power, "#FFB765", 0.02)


def bottle(x, y, z, h=0.16, r=0.032, color="#6B3A16", cap="#1E1E20"):
    lathe([(0, 0), (r * 0.94, 0), (r, 0.006), (r, h * 0.62), (r * 0.9, h * 0.7), (r * 0.38, h * 0.78), (r * 0.38, h * 0.82)],
          plain(color, 0.08, coat=1.0), x, y, z, seg=28, smooth_pts=3)
    cyl(r * 0.45, h * 0.18, plain(cap, 0.35), x, y, z + h * 0.82, seg=24)


def jar(x, y, z, r=0.04, h=0.05, color="#F7F5F1", lid="#C9A469", metal=True):
    cyl(r, h * 0.68, plain(color, 0.25, coat=0.6), x, y, z, seg=32)
    cyl(r * 1.02, h * 0.32, plain(lid, 0.3, 1.0 if metal else 0.0), x, y, z + h * 0.68, seg=32)


def pump(x, y, z, h=0.17, r=0.033, color="#F4F1EC"):
    cyl(r, h * 0.68, plain(color, 0.3, coat=0.4), x, y, z, seg=28, bevel=0.008)
    k = brass()
    cyl(r * 0.42, h * 0.1, k, x, y, z + h * 0.68, seg=20)
    cyl(r * 0.14, h * 0.14, k, x, y, z + h * 0.78, seg=12)
    tube([(x, y, z + h * 0.92), (x, y, z + h * 0.96), (x - r * 0.4, y, z + h * 0.97), (x - r * 1.1, y, z + h * 0.94)], r * 0.16, k, smooth_pts=4)


def rattan(x, y, z, r=0.32, h=0.26, drop=0.4, power=18, color="#C79A5C"):
    """Woven pendant: a lathed dome turned into strands."""
    m = plain(color, 0.6)
    o = lathe(spline([(0.05, h), (r * 0.55, h * 0.93), (r * 0.9, h * 0.6), (r, h * 0.2), (r * 0.86, 0)], 5), m, x, y, z, seg=56, cap=False)
    md = o.modifiers.new("w", "WIREFRAME")
    md.thickness = 0.008
    md.use_even_offset = False
    apply_mods(o)
    finish(o, m, angle=60)
    tube([(x + r * 0.86 * cos(a * pi / 24), y + r * 0.86 * sin(a * pi / 24), z) for a in range(48)], 0.009, m, closed=True)
    cyl(0.004, drop, plain(INK, 0.5), x, y, z + h, seg=10)
    cyl(0.05, 0.02, brass(), x, y, z + h + drop - 0.02, seg=28)
    sphere(0.05, glow("#FFE2AE", 22), x, y, z + h * 0.5, sub=3)
    point(x, y, z + h * 0.42, power, "#FFD39A", 0.06)


def globe(x, y, z, r=0.14, drop=0.5, power=14, color="#FFE6C2", strength=5):
    sphere(r, glow(color, strength), x, y, z, sub=4)
    cyl(r * 0.28, 0.03, brass(), x, y, z + r * 0.94, seg=24)
    cyl(0.005, drop, brass(), x, y, z + r, seg=10)
    cyl(0.05, 0.018, brass(), x, y, z + r + drop - 0.018, seg=28)
    point(x, y, z - r * 1.3, power, color, r)


def led(x0, x1, y, z, power=10, color="#FFD6A0", down=True):
    """Hidden strip: a thin emitter plus a light that washes the wall."""
    w = x1 - x0
    box(w, 0.012, 0.008, glow(color, 12), (x0 + x1) / 2, y, z, r=0)
    area((x0 + x1) / 2, y - 0.02, z - 0.02 if down else z + 0.03, w, 0.04, power, color, rot=(radians(20) if down else radians(160), 0, 0))


def plant_pot(x, y, kind="pachira_aquatica_01", h=1.5, pot_h=0.42, pot_r=0.2, pot="#F2F0EC", only=None, rot=0.0, z=0.0, dec=None):
    """Tall plant in a smooth tapered pot."""
    lathe([(0, 0), (pot_r * 0.72, 0), (pot_r * 0.76, 0.01), (pot_r, pot_h - 0.01), (pot_r * 0.98, pot_h), (pot_r * 0.9, pot_h), (pot_r * 0.88, pot_h - 0.05), (0, pot_h - 0.05)],
          plain(pot, 0.55, bump=0.1), x, y, z, seg=56)
    cyl(pot_r * 0.87, 0.02, plain("#3A2E25", 0.95, bump=1.0, bscale=60), x, y, z + pot_h - 0.06, seg=32)
    return model(kind, (x, y, z + pot_h - 0.06), rot, height=h, only=only, decimate=dec)


def arch_prism(w, h, d, mat, x, y, z, seg=40):
    """Solid with a round top (niches, windows)."""
    bm = bmesh.new()
    r = w / 2
    prof = [(-r, 0), (r, 0)] + [(r * cos(pi * i / seg), h - r + r * sin(pi * i / seg)) for i in range(seg + 1)]
    a = [bm.verts.new((px, 0, pz)) for px, pz in prof]
    b = [bm.verts.new((px, d, pz)) for px, pz in prof]
    bm.faces.new(a)
    bm.faces.new(b[::-1])
    for i in range(len(a)):
        j = (i + 1) % len(a)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, "arch")
    finish(o, mat, angle=30)
    return put(o, (x, y, z))


def wall_with_niches(w, h, t, niches, mat, inner, y, z=0.0, x=0.0):
    """Wall with arched openings. niches: (x, z, w, h) with the arch on top."""
    bm = bmesh.new()
    seg = 40
    # build the face as a filled curve with holes, then extrude
    loops = [[(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]]
    for nx, nz, nw, nh in niches:
        r = nw / 2
        nz = max(nz, 0.001)
        loops.append([(nx - r, nz), (nx + r, nz)] + [(nx + r * cos(pi * i / seg), nz + nh - r + r * sin(pi * i / seg)) for i in range(1, seg)][:seg - 1])
    edges = []
    for lp in loops:
        vs = [bm.verts.new((px, 0, pz)) for px, pz in lp]
        edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    faces = list(bm.faces)
    ext = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=(0, t, 0), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, "wall")
    finish(o, mat, angle=30, grain=2)
    o.data.materials.append(inner)
    for p in o.data.polygons:
        c = p.center
        if abs(p.normal.y) < 0.5 and 0.002 < c.z < h - 0.002 and abs(c.x) < w / 2 - 0.002:
            p.material_index = 1
    return put(o, (x, y - t / 2, z))


def fluted(r, h, mat, x, y, z, n=22, depth=0.06):
    seg = n * 6
    bm = bmesh.new()
    rings = []
    for zz, s in ((0, 0.97), (0.01, 1), (h - 0.01, 1), (h, 0.97)):
        ring = []
        for i in range(seg):
            q = r * s * (1 + depth - depth * abs(sin(pi * n * i / seg)) ** 0.6)
            ring.append(bm.verts.new((q * cos(2 * pi * i / seg), q * sin(2 * pi * i / seg), zz)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = from_bm(bm, "fluted")
    finish(o, mat, angle=45, grain=2)
    return put(o, (x, y, z))


def barrel(x, y, rot, mat, seat_z=0.4, r=0.36, t=0.1, back=0.36, span=118):
    """Channel-tufted tub chair; open side faces -y before rotation."""
    n, m = 108, 22
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = radians(-span + 2 * span * u)
        hgt = back * (1 - 0.34 * abs(2 * u - 1) ** 3) + 0.22
        chan = abs(sin(u * pi * 13)) ** 0.5
        endk = min(1.0, min(u, 1 - u) * 30)
        row = []
        for k in range(m):
            q = 2 * pi * k / m
            cx, cz = cos(q), sin(q)
            px = math.copysign(abs(cx) ** 0.45, cx) * t / 2 * (0.35 + 0.65 * endk ** 0.5)
            pz = math.copysign(abs(cz) ** 0.3, cz) * hgt / 2
            if cx < 0:
                px -= 0.016 * chan
            rr = r + px
            row.append(bm.verts.new((rr * sin(a), rr * cos(a), seat_z - 0.16 + hgt / 2 + pz)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    objs = [finish(from_bm(bm, "tub"), mat, angle=60)]
    objs.append(lathe(spline([(0, 0), (r * 0.8, 0), (r * 0.9, 0.04), (r * 0.9, 0.11), (r * 0.7, 0.15), (0, 0.165)], 5), mat, 0, -0.02, seat_z - 0.06, seg=56))
    objs.append(cyl(r * 0.82, 0.14, mat, 0, 0, seat_z - 0.17, seg=56, bevel=0.03))
    for a in range(4):
        q = pi / 4 + a * pi / 2
        objs.append(cyl(0.013, seat_z - 0.15, brass(), r * 0.66 * cos(q), r * 0.66 * sin(q), 0, seg=16, r2=0.016))
    return group(objs, (x, y, 0), (0, 0, rot))


def rug(r, mat, x, y, sx=1.0, sy=1.0, h=0.018):
    o = lathe([(0, 0), (r, 0), (r + 0.008, h * 0.5), (r, h), (0, h)], mat, x, y, 0.001, seg=90)
    o.scale = (sx, sy, 1)
    return o


def petals(x, y, z, r, n, seed=0, colors=("#6E1026", "#B7435A", "#6E1026")):
    rnd = random.Random(seed)
    for i in range(n):
        a, q = rnd.uniform(0, 2 * pi), r * rnd.uniform(0, 1) ** 0.5
        bm = grid(0.05, 0.038, 8, 8)
        for v in bm.verts:
            u, w = v.co.x / 0.025, v.co.y / 0.019
            l = (u * u + w * w) ** 0.5
            if l > 1:
                v.co.x /= l
                v.co.y /= l
            v.co.z = 0.012 * min(1, u * u + w * w)
        o = finish(from_bm(bm, "petal"), plain(rnd.choice(colors), 0.55, sheen=0.2), angle=180)
        put(o, (x + q * cos(a), y + q * sin(a), z), (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6)))


def upholstered(w, d, h, mat, x, y, z, r=0.06, rot=(0, 0, 0), crown=0.018, seed=0):
    """Soft pad with a slight crown and hand-made wrinkles."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, h * 0.48), segments=5, profile=0.55, affect="EDGES")
    for _ in range(3):
        big = [e for e in bm.edges if e.calc_length() > 0.14]
        if not big:
            break
        bmesh.ops.subdivide_edges(bm, edges=big, cuts=1, use_grid_fill=True)
    for v in bm.verts:
        u, q = v.co.x / (w / 2), v.co.y / (d / 2)
        k = max(0, 1 - u * u) * max(0, 1 - q * q)
        v.co.z += math.copysign(crown * k, v.co.z) + 0.004 * noise.fractal(Vector((v.co.x * 6, v.co.y * 6, seed)), 0.6, 2, 3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = finish(from_bm(bm, "pad"), mat, angle=60)
    return put(o, (x, y, z + h / 2), rot)


def drape(w, d, nx, ny, loc, colliders, mat, thick=0.012, mass=0.3, bend=0.6, frames=55, rotz=0.0, smooth=6):
    o = from_bm(grid(w, d, nx, ny), "drape")
    put(o, loc, (0, 0, rotz))
    bpy.context.view_layer.update()
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    fl = box(8, 8, 0.1, plain("#000000"), 0, 0, -0.1, r=0)
    cloth(o, list(colliders) + [fl], frames, mass=mass, bend=bend)
    bpy.data.objects.remove(fl)
    sm = o.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.5, smooth
    apply_mods(o)
    finish(o, mat, angle=180)
    o = solidify(o, thick)
    return o


def window_light(x, z, w, h, y, power=120, color="#EAF4FF", arch=False, frame="#FFFFFF", bars=2):
    """Bright daylight opening at the back wall, with a slim frame."""
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1
    g = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = z
    mr.inputs["From Max"].default_value = z + h * 0.75
    rp = nt.nodes.new("ShaderNodeValToRGB")
    e = rp.color_ramp.elements
    e[0].color = lin("#A9C7A6")
    e[1].color = lin("#E3F1FA")
    e.new(0.3).color = lin("#DCEAE2")
    nt.links.new(g.outputs["Position"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.6
    if arch:
        arch_prism(w, h, 0.01, m, x, y, z)
    else:
        box(w, 0.01, h, m, x, y, z, r=0)
        fr = plain(frame, 0.5)
        for s in (-1, 1):
            box(0.045, 0.06, h, fr, x + s * (w / 2), y - 0.02, z, r=0.004)
        for zz in (z, z + h):
            box(w + 0.045, 0.06, 0.045, fr, x, y - 0.02, zz - 0.022, r=0.004)
        for i in range(1, bars):
            box(0.03, 0.05, h, fr, x - w / 2 + i * w / bars, y - 0.02, z, r=0.004)
    area(x, y - 0.1, z + h / 2, w * 0.9, h * 0.9, power, color, rot=(radians(-90), 0, 0))


def polish(x, y, z, color, s=1.0):
    """Nail polish bottle."""
    lathe([(0, 0), (0.026 * s, 0), (0.029 * s, 0.004 * s), (0.029 * s, 0.045 * s), (0.024 * s, 0.056 * s), (0.012 * s, 0.062 * s)],
          plain(color, 0.12, coat=1.0), x, y, z, seg=18)
    cyl(0.0125 * s, 0.052 * s, plain("#1D1D1F", 0.25, coat=0.5), x, y, z + 0.062 * s, seg=14, r2=0.0105 * s)


def art(side, y, z, w, h, blobs):
    """Framed abstract on a side wall (side=1 right) or the back wall (side=0, y is x)."""
    frame, paper = pale_oak(0.9), plain("#F8F5EF", 0.9)
    if side:
        x = side * (X - 0.035)
        box(0.03, w, h, frame, x, y, z, r=0.004)
        box(0.034, w - 0.07, h - 0.07, paper, x - side * 0.002, y, z + 0.035, r=0)
        for by, bz, s, c, sd in blobs:
            o = pebble(s, plain(c, 0.9), x - side * 0.02, y + by, z + bz, flat=0.9, seed=sd)
            o.scale = (0.02, 1, 1)
    else:
        yy = Y - 0.335
        box(w, 0.03, h, frame, y, yy, z, r=0.004)
        box(w - 0.07, 0.034, h - 0.07, paper, y, yy - 0.002, z + 0.035, r=0)
        for bx, bz, s, c, sd in blobs:
            o = pebble(s, plain(c, 0.9), y + bx, yy - 0.02, z + bz, flat=0.9, seed=sd)
            o.scale = (1, 0.02, 1)
