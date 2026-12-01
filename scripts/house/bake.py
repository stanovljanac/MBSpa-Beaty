"""python bake.py <room> [size] [samples]

Builds a room, bakes the path-traced light into one texture and exports
<room>.glb (geometry + one UV set) and <room>.png / <room>_a.png (alpha).
"""
import sys, time
import numpy as np
from lib import *
import rooms

OUT = os.environ["SPA_OUT"]
MARGIN = 96  # wide, so mipmaps never pick up black
# the cover objects change these: they are seen from one side, close up
BUDGET, PACK, EXPOSURE, PLANAR = 1.0, 0.0009, 0.0, False


def select(objs, active=None):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]


def tri_count(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def flatten():
    """Apply modifiers and transforms, cap the triangle budget of every prop."""
    bpy.context.view_layer.update()
    out = []
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        if not o.data.polygons:
            bpy.data.objects.remove(o)
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        mw = o.matrix_world.copy()
        o.modifiers.clear()
        o.data = me
        me.transform(mw)
        if mw.determinant() < 0:
            me.flip_normals()
        o.parent = None
        o.matrix_world = Matrix.Identity(4)
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        diag = float(np.linalg.norm(co.max(0) - co.min(0)))
        budget = (260 + 4200 * diag) * BUDGET
        n = tri_count(me)
        if n > budget * 1.25:
            md = o.modifiers.new("d", "DECIMATE")
            md.ratio = budget / n
            apply_mods(o)
        out.append(o)
    return out


def hidden_faces(me, normal_limit=-0.42):
    """Faces the visitor can never see: turned away, or on the outside of the box."""
    n = len(me.polygons)
    nor = np.empty(n * 3, dtype=np.float32)
    cen = np.empty(n * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", nor)
    me.polygons.foreach_get("center", cen)
    nor, cen = nor.reshape(-1, 3), cen.reshape(-1, 3)
    h = -nor[:, 1] < normal_limit
    if PLANAR:
        return h
    h |= (np.abs(cen[:, 0]) > X + 0.045) & (np.abs(nor[:, 0]) > 0.9)
    h |= (cen[:, 2] > H + 0.1) & (nor[:, 2] > 0.9)
    h |= (cen[:, 2] < -0.1) & (nor[:, 2] < -0.9)
    h |= (cen[:, 1] > Y + 0.02)
    return h


def split_large(o, limit=0.3):
    """Cut big flat faces so the parts covered by furniture can be dropped."""
    me = o.data
    if len(me.polygons) > 400:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(5):
        es = [e for e in bm.edges if e.calc_length() > limit]
        if not es:
            break
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=1, use_grid_fill=True, use_only_quads=False)
    bm.to_mesh(me)
    bm.free()


def strip_big(o, hid):
    """Walls that are largely covered: separate strips, so the gaps can be packed."""
    me = o.data
    if len(me.polygons) > 4000 or not 0.18 < hid.mean() < 0.97:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    co = [v.co for v in bm.verts]
    ext = [max(c[i] for c in co) - min(c[i] for c in co) for i in range(3)]
    big = [i for i in range(3) if ext[i] > 1.4]
    if len(big) >= 2:
        ax = big[-1]
        es = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).normalized()[ax]) > 0.99]
        bmesh.ops.split_edges(bm, edges=es)
        bm.to_mesh(me)
    bm.free()


DIRS = [Vector((sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e)))) for a in (-26, -13, 0, 13, 26) for e in (0, 9, 18)]


def occluded(objs):
    """Ray test per face against the open front: True where no allowed view can reach it."""
    from mathutils.bvhtree import BVHTree
    verts, polys, base = [], [], 0
    for o in objs:
        me = o.data
        masked = [bool(m and m.get("mask")) for m in me.materials] or [False]
        verts += [v.co.copy() for v in me.vertices]
        for p in me.polygons:
            if not masked[min(p.material_index, len(masked) - 1)]:
                polys.append([base + i for i in p.vertices])
        base += len(me.vertices)
    tree = BVHTree.FromPolygons(verts, polys)
    rnd = random.Random(1)
    res = []
    for o in objs:
        me = o.data
        h = np.zeros(len(me.polygons), dtype=bool)
        mask_obj = any(m and m.get("mask") for m in me.materials)
        for p in me.polygons:
            if mask_obj:
                continue
            c = p.center
            vs = [me.vertices[i].co for i in p.vertices]
            pts = [c] + [c.lerp(v, 0.82) for v in vs]
            if p.area > 0.0015:
                # thin gaps (slats, boards) need a finer look
                for k in range(26):
                    wts = [rnd.random() ** 0.7 for _ in vs]
                    tot = sum(wts)
                    q = Vector()
                    for w_, v in zip(wts, vs):
                        q += v * (w_ / tot)
                    pts.append(q)
            seen = False
            nrm = p.normal
            for d in DIRS:
                if nrm.dot(d) <= 0.0:
                    continue
                for q in pts:
                    if tree.ray_cast(q + nrm * 0.0015 + d * 0.001, d, 12)[0] is None:
                        seen = True
                        break
                if seen:
                    break
            h[p.index] = not seen
        res.append(h)
    return res


def facing(me):
    """Faces with a free straight view to the visitor; nothing of the same object in front."""
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [list(p.vertices) for p in me.polygons])
    d = Vector((0, -1, 0))
    res = np.zeros(len(me.polygons), dtype=bool)
    for p in me.polygons:
        if p.normal.y > -0.1:
            continue
        pts = [p.center] + [p.center.lerp(me.vertices[i].co, 0.9) for i in p.vertices]
        res[p.index] = all(tree.ray_cast(q + p.normal * 0.002 + d * 0.002, d, 12)[0] is None for q in pts)
    return res


def unwrap(o, weight, occ):
    me = o.data
    uv = me.uv_layers.get("bake") or me.uv_layers.new(name="bake")
    me.uv_layers.active = uv
    hid = hidden_faces(me) | occ
    if PLANAR and not hid.all():
        # keep one ring of faces past the last visible one, so tilting never opens a gap
        seen = {i for p in me.polygons if not hid[p.index] for i in p.vertices}
        for p in me.polygons:
            if hid[p.index] and any(i in seen for i in p.vertices):
                hid[p.index] = False
    if not me.uv_layers.get("UVMap"):
        me.uv_layers.new(name="UVMap")
        me.uv_layers.active = me.uv_layers["bake"]
    me.uv_layers["UVMap"].active_render = True
    select([o])
    if hid.all():
        return hid
    two_sided = any(m and m.get("mask") for m in me.materials)
    if two_sided:
        hid[:] = False
    strip_big(o, hid)
    front = facing(me) & ~hid if PLANAR else np.zeros(len(me.polygons), dtype=bool)
    me.polygons.foreach_set("select", ~hid & ~front)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.uv.smart_project(angle_limit=radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    # equal texel density, then weight
    me.calc_loop_triangles()
    nl = len(me.loops)
    u = np.empty(nl * 2, dtype=np.float32)
    me.uv_layers["bake"].data.foreach_get("uv", u)
    u = u.reshape(-1, 2)
    nt = len(me.loop_triangles)
    lt = np.empty(nt * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("loops", lt)
    lt = lt.reshape(-1, 3)
    pi_ = np.empty(nt, dtype=np.int32)
    me.loop_triangles.foreach_get("polygon_index", pi_)
    ar = np.empty(nt, dtype=np.float32)
    me.loop_triangles.foreach_get("area", ar)
    vis = ~hid[pi_] & ~front[pi_]
    a, b, c = u[lt[:, 0]], u[lt[:, 1]], u[lt[:, 2]]
    uva = 0.5 * np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]))
    s = (ar[vis].sum() / max(uva[vis].sum(), 1e-12)) ** 0.5 * weight
    u *= s * (0.06 if PLANAR else 0.1)
    if front.any():
        # seen straight on: one seamless piece, projected from the visitor
        vi = np.empty(nl, dtype=np.int32)
        me.loops.foreach_get("vertex_index", vi)
        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)[vi]
        ls, lt2 = np.empty(len(me.polygons), dtype=np.int32), np.empty(len(me.polygons), dtype=np.int32)
        me.polygons.foreach_get("loop_start", ls)
        me.polygons.foreach_get("loop_total", lt2)
        on = np.zeros(nl, dtype=bool)
        for i in np.nonzero(front)[0]:
            on[ls[i]:ls[i] + lt2[i]] = True
        u[on] = co[on][:, [0, 2]] * 0.1 * weight
    me.uv_layers["bake"].data.foreach_set("uv", u.reshape(-1))
    return hid


def weight_for(o):
    me = o.data
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mn, mx = co.min(0), co.max(0)
    ext = mx - mn
    if ext[0] > 3.9 and mn[2] >= H - 0.05:
        return 0.35  # ceiling
    if ext[1] > 3.0 and abs(abs(mn[0] + mx[0]) / 2 - X) < 0.1:
        return 0.4  # side walls
    if any(m and "plain_#FFFFFF" in m.name for m in me.materials) and (ext[0] > 3 or ext[1] > 3):
        return 0.2  # cut slabs
    if any(m and ("bark" in m.name or "leaves" in m.name or "botany" in m.name) for m in me.materials):
        return 0.75
    if ext.max() < 0.4:
        return 1.35  # small props carry the detail
    return 1.0


def target(img, color_only=False):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        n = nt.nodes.get("BAKE") or nt.nodes.new("ShaderNodeTexImage")
        n.name = "BAKE"
        n.image = img
        for k in nt.nodes:
            k.select = False
        n.select = True
        nt.nodes.active = n


def mark_masks():
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and b.inputs["Alpha"].links:
            m["mask"] = True


def alpha_to_emission():
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not out:
            continue
        e = nt.nodes.new("ShaderNodeEmission")
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and b.inputs["Alpha"].links:
            nt.links.new(b.inputs["Alpha"].links[0].from_socket, e.inputs["Color"])
        nt.links.new(e.outputs[0], out.inputs["Surface"])


def save_look(img, path, denoise=True):
    """Denoise the float bake, apply the camera look, write an 8-bit PNG."""
    sc = bpy.context.scene
    w, h = img.size
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    i = nt.nodes.new("CompositorNodeImage")
    i.image = img
    c = nt.nodes.new("CompositorNodeComposite")
    if denoise:
        d = nt.nodes.new("CompositorNodeDenoise")
        d.use_hdr = True
        d.prefilter = "NONE"
        nt.links.new(i.outputs["Image"], d.inputs["Image"])
        mx = nt.nodes.new("CompositorNodeMixRGB")
        mx.inputs[0].default_value = 0.85
        nt.links.new(i.outputs["Image"], mx.inputs[1])
        nt.links.new(d.outputs["Image"], mx.inputs[2])
        nt.links.new(mx.outputs[0], c.inputs["Image"])
    else:
        nt.links.new(i.outputs["Image"], c.inputs["Image"])
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = path
    sc.render.use_compositing = True
    bpy.ops.render.render(write_still=True)
    sc.use_nodes = False


def bake_scene(name, size, samples, build, cam=None):
    t0 = time.time()
    reset(7)
    build()
    (cam or camera)()
    setup(samples, 1000, 720, exposure=EXPOSURE)
    mark_masks()
    objs = flatten()
    cap = [m for m in bpy.data.materials if m.name.startswith("plain_#FFFFFF_cut")]
    n0 = sum(tri_count(o.data) for o in objs)
    for o in objs:
        split_large(o)
    occ = occluded(objs)
    print("visibility", round(time.time() - t0))
    for o, oc in zip(objs, occ):
        hid = unwrap(o, weight_for(o), oc)
        a = o.data.attributes.get("hid") or o.data.attributes.new("hid", "BOOLEAN", "FACE")
        a.data.foreach_set("value", hid)
    print(name, "objects", len(objs), "tris", n0, "unwrap", round(time.time() - t0))
    select(objs)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    me = o.data
    me.uv_layers.active = me.uv_layers["bake"]
    me.uv_layers["UVMap"].active_render = True
    hid = np.empty(len(me.polygons), dtype=bool)
    me.attributes["hid"].data.foreach_get("value", hid)
    # park hidden faces in a corner texel
    ls = np.empty(len(me.polygons), dtype=np.int32)
    lt = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    me.polygons.foreach_set("select", ~hid)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=PACK, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    u = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers["bake"].data.foreach_get("uv", u)
    u = u.reshape(-1, 2)
    for s, n in zip(ls[hid], lt[hid]):
        u[s:s + n] = (0.0002, 0.0002)
    me.uv_layers["bake"].data.foreach_set("uv", u.reshape(-1))
    print("packed", round(time.time() - t0), "uv max", u.max(0))

    img = bpy.data.images.new("bake", size, size, float_buffer=True, alpha=False)
    target(img)
    sc = bpy.context.scene
    sc.render.bake.view_from = "ACTIVE_CAMERA"
    sc.render.bake.margin = MARGIN
    sc.render.bake.margin_type = "EXTEND"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.012
    select([o])
    bpy.ops.object.bake(type="COMBINED", uv_layer="bake", margin=MARGIN, use_clear=True)
    print("baked", round(time.time() - t0))
    save_look(img, f"{OUT}/{name}.png")
    masked = any(m and m.get("mask") for m in me.materials)
    if masked:
        al = bpy.data.images.new("alpha", size, size, alpha=False)
        al.colorspace_settings.name = "Non-Color"
        target(al)
        alpha_to_emission()
        sc.cycles.samples = 8
        select([o])
        bpy.ops.object.bake(type="EMIT", uv_layer="bake", margin=MARGIN, use_clear=True)
        al.filepath_raw = f"{OUT}/{name}_a.png"
        al.file_format = "PNG"
        al.save()
    # export visible faces only, as two groups: opaque and cut-out leaves
    mi = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("material_index", mi)
    flag = [bool(m and m.get("mask")) for m in me.materials]
    cut = np.array([flag[i] if i < len(flag) else False for i in mi])
    op, mk = bpy.data.materials.new("opaque"), bpy.data.materials.new("cutout")
    me.materials.clear()
    me.materials.append(op)
    me.materials.append(mk)
    me.polygons.foreach_set("material_index", cut.astype(np.int32))
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f, h in zip(list(bm.faces), hid) if h], context="FACES")
    bm.to_mesh(me)
    bm.free()
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(next(l for l in me.uv_layers if l.name != "bake"))
    for a in [a.name for a in me.attributes if a.name in ("var", "hid")]:
        me.attributes.remove(me.attributes[a])
    o.name = me.name = name
    select([o])
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_normals=False, export_materials="PLACEHOLDER",
                              export_texcoords=True, export_attributes=False, export_animations=False, export_yup=True)
    print(name, "done", round(time.time() - t0), "tris", tri_count(me))


if __name__ == "__main__":
    nm = sys.argv[1]
    if nm == "terrace":
        X, Y = 50, 50
        # the roof is above eye level, so the parasol is seen from below
        DIRS = [Vector((sin(radians(a)) * cos(radians(e)), -cos(radians(a)) * cos(radians(e)), sin(radians(e)))) for a in (-20, -8, 0, 8, 20) for e in (-5, -1, 6)]
    bake_scene(nm, int(sys.argv[2]) if len(sys.argv) > 2 else 2048, int(sys.argv[3]) if len(sys.argv) > 3 else 128, rooms.ROOMS[nm])
