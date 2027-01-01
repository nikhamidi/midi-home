#!/usr/bin/env python3
"""Photo-real pictures with Blender Cycles: a 360 photo per room plus the front and a cut-away from above.
Usage: render.py house.json -o out [--quality draft|good] [--rooms living,kitchen] [--no-rooms] [--no-outside]
Needs `pip install bpy` (GPL-3.0, about 400 MB, only for matching Python versions). CPU only is fine but slow:
on 2 cores roughly 1 minute per room in draft and 8 to 10 minutes per room in good. Finished pictures are kept,
so run it again to continue; use --force to redo. Then run viewer.py to put the photos in the page."""
import argparse, json, math, os, random, sys, time, warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
import numpy as np
try: import bpy
except ImportError: sys.exit("Blender's Python module is missing. Try: pip install bpy   (it needs the exact Python version of the wheel, see references/rendering.md)")
from mathutils import Vector
from build import safe
from house import load as load_house, photo_eye, bounds
WOOD = ("oak", "walnut", "plank")


def node(T, t, **kw):
    n = T.nodes.new(t)
    for a, v in kw.items():
        if a in n.inputs: n.inputs[a].default_value = v
        else: setattr(n, a, v)
    return n


def uv(o, k):
    """Grain direction: along the longest side of every wooden part, with a random offset per part."""
    me = o.data; n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get("co", co); M = np.array(o.matrix_world); w = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    L = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", L); P = w[L]; lay = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="G")
    nr = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", nr); N = np.abs(nr.reshape(-1, 3) @ np.linalg.inv(M[:3, :3])); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", lt); nl = np.repeat(N.argmax(1), lt)
    ax = int((w.max(0) - w.min(0)).argmax()); oth = [i for i in range(3) if i != ax]; r = random.Random(o.name); off = np.array([r.random() * 20, r.random() * 20])
    cr = np.where(nl == oth[0], P[:, oth[1]], P[:, oth[0]]); al = np.where(nl == ax, P[:, oth[1]], P[:, ax]); lay.data.foreach_set("uv", (np.c_[al, cr] + off).astype(np.float32).ravel())


def shader(m, k):
    """Turn the plain colours of the model into real-looking materials. k is the first word of the material name."""
    m.use_nodes = True; T = m.node_tree; b = next((n for n in T.nodes if n.type == "BSDF_PRINCIPLED"), None); I = b.inputs; ln = T.links.new; c = list(I["Base Color"].default_value); ro = I["Roughness"].default_value; me = I["Metallic"].default_value
    for s in ("Base Color", "Alpha", "Roughness"):
        for l in list(I[s].links): T.links.remove(l)
    co = lambda f=1: tuple(min(1, max(0, v * f)) for v in c[:3]) + (1,)

    def pos(scale=(1, 1, 1), src="pos"):
        mp = node(T, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; t = node(T, "ShaderNodeUVMap" if src == "uv" else "ShaderNodeNewGeometry"); ln(t.outputs[0], mp.inputs[0]); return mp.outputs[0]

    def noise(v, s, d=4, r=.55): n = node(T, "ShaderNodeTexNoise", Scale=s, Detail=d, Roughness=r); ln(v, n.inputs["Vector"]); return n.outputs[0]

    def ramp(f, stops):
        r = node(T, "ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, cc) in zip(e, stops): q.position = p; q.color = cc
        ln(f, r.inputs[0]); return r.outputs[0]

    def bump(h, st, dist): u = node(T, "ShaderNodeBump", Strength=st, Distance=dist); ln(h, u.inputs["Height"]); ln(u.outputs[0], I["Normal"])

    def mul(a, b_, f): x = node(T, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); x.inputs[0].default_value = f; ln(a, x.inputs[6]); ln(b_, x.inputs[7]); return x.outputs[2]
    I["Alpha"].default_value = 1
    if k in WOOD:
        a = noise(pos((.9, 16, 1), "uv"), 1.6, 5, .6); g = noise(pos((3, 190, 1), "uv"), 1.3, 3, .6); d, u = {"oak": (.8, 1.1), "plank": (.82, 1.06), "walnut": (.55, 1.45)}[k]
        ln(mul(ramp(a, [(.28, co(d)), (.5, co(1)), (.72, co(u))]), ramp(g, [(.33, (.72, .68, .63, 1)), (.52, (1, 1, 1, 1))]), .5), I["Base Color"]); I["Roughness"].default_value = .42; bump(g, .12, .0004)
    elif k in ("fabric", "rug"):
        p = pos(); s = (420 if k == "fabric" else 130) / 6.28; hs = None
        for d in "XYZ":
            w = node(T, "ShaderNodeTexWave", Scale=s, Distortion=1.2); w.bands_direction = d; ln(p, w.inputs["Vector"])
            if hs: ad = node(T, "ShaderNodeMath"); ad.operation = "ADD"; ln(hs, ad.inputs[0]); ln(w.outputs[1], ad.inputs[1]); hs = ad.outputs[0]
            else: hs = w.outputs[1]
        ln(ramp(noise(p, 90 if k == "fabric" else 45, 5, .7), [(.3, co(.86)), (.7, co(1.06))]), I["Base Color"]); I["Roughness"].default_value = .95; I["Sheen Weight"].default_value = .25; bump(hs, *((.35, .0009) if k == "fabric" else (.7, .004)))
    elif k == "concrete": p = pos(); f = noise(p, 60, 4, .6); ln(mul(ramp(noise(p, 2.2, 8, .65), [(.3, co(.84)), (.7, co(1.1))]), ramp(f, [(.35, (.85, .85, .85, 1)), (.6, (1, 1, 1, 1))]), .5), I["Base Color"]); I["Roughness"].default_value = .65; bump(f, .15, .0008)
    elif k == "sintered": ln(ramp(noise(pos(), 1.8, 9, .62), [(.3, co(.84)), (.48, co(1.04)), (.52, co(.93)), (.7, co(1.1))]), I["Base Color"]); I["Roughness"].default_value = .28
    elif k in ("tile", "grout"): ln(ramp(noise(pos(), 5, 6, .6), [(.3, co(.93)), (.7, co(1.05))]), I["Base Color"]); I["Roughness"].default_value = .26 if k == "tile" else .95
    elif k == "roof":                                       # tile courses as a bump pattern
        g = node(T, "ShaderNodeNewGeometry"); x = node(T, "ShaderNodeSeparateXYZ"); ln(g.outputs["Position"], x.inputs[0]); M = lambda op, a, b_: (lambda n: (setattr(n, "operation", op), ln(a, n.inputs[0]), setattr(n.inputs[1], "default_value", b_) if isinstance(b_, (int, float)) else ln(b_, n.inputs[1]), n.outputs[0])[-1])(node(T, "ShaderNodeMath"))
        sn = M("SINE", M("MULTIPLY", x.outputs[0], math.pi * 2 / .18), 0); st = M("MULTIPLY", M("FRACT", M("MULTIPLY", x.outputs[2], 1 / .11), 0), -1.0); bump(M("ADD", M("MULTIPLY", sn, .35), st), 1, .03); ln(ramp(noise(pos(), 3, 7, .7), [(.3, co(.8)), (.7, co(1.1))]), I["Base Color"]); I["Roughness"].default_value = .85
    elif k == "metal": I["Metallic"].default_value = 1; I["Roughness"].default_value = max(.12, min(ro, .4))
    elif k == "mirror": I["Base Color"].default_value = (.86, .88, .88, 1); I["Metallic"].default_value = 1; I["Roughness"].default_value = .02
    elif k == "glass":
        T.nodes.clear(); o = node(T, "ShaderNodeOutputMaterial"); mx = node(T, "ShaderNodeMixShader"); tr = node(T, "ShaderNodeBsdfTransparent"); gl = node(T, "ShaderNodeBsdfGlossy", Roughness=.01); fr = node(T, "ShaderNodeFresnel", IOR=1.45); tr.inputs[0].default_value = (.94, .965, .955, 1); ge = node(T, "ShaderNodeNewGeometry"); nb = node(T, "ShaderNodeMath"); nb.operation = "SUBTRACT"; nb.inputs[0].default_value = 1; ln(ge.outputs["Backfacing"], nb.inputs[1]); fm = node(T, "ShaderNodeMath"); fm.operation = "MULTIPLY"; ln(fr.outputs[0], fm.inputs[0]); ln(nb.outputs[0], fm.inputs[1]); ln(fm.outputs[0], mx.inputs[0]); ln(tr.outputs[0], mx.inputs[1]); ln(gl.outputs[0], mx.inputs[2]); ln(mx.outputs[0], o.inputs[0])
    elif k == "glow":
        for l in list(I["Emission Color"].links): T.links.remove(l)
        I["Emission Color"].default_value = (1, .9, .77, 1); I["Emission Strength"].default_value = 5
    elif ro > .8: bump(noise(pos(), 140, 3, .6), .05, .0006); I["Roughness"].default_value = .88


def scene(glb, h, elev=38, az=-28):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb)); sc = bpy.context.scene; done = set()
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.data.materials and o.data.materials[0]]:
        m = o.data.materials[0]; k = m.name.split("_")[0]
        if k in WOOD:
            if o.data.users > 1: o.data = o.data.copy()
            uv(o, k)
        if m.name not in done: done.add(m.name); shader(m, k)
    w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; T = w.node_tree; s = T.nodes.new("ShaderNodeTexSky"); types = [i.identifier for i in s.bl_rna.properties["sky_type"].enum_items]; s.sky_type = next(t for t in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING") if t in types); s.sun_disc = False; s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(180 - az)
    bg = next(n for n in T.nodes if n.type == "BACKGROUND"); T.links.new(s.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .03
    L = bpy.data.lights.new("Sun", "SUN"); L.energy = 6; L.angle = math.radians(1.2); L.color = (1, .93, .82); o = bpy.data.objects.new("Sun", L); sc.collection.objects.link(o); o.rotation_euler = (math.radians(90 - elev), 0, math.radians(az))
    x0, y0, x1, y1 = bounds(h); cx, front, back = (x0 + x1) / 2, -y1, -y0

    def slab(n, kind, a, b, c, d, z, col):
        me = bpy.data.meshes.new(n); me.from_pydata([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new("site_" + n, me); sc.collection.objects.link(o); m = bpy.data.materials.new(f"{kind}_{n}"); m.use_nodes = True; next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*col, 1); shader(m, kind); me.materials.append(m)
    slab("grass", "rug", cx - 80, cx + 80, front - 80, back + 80, -.17, (.10, .16, .05)); slab("pavement", "concrete", cx - 80, cx + 80, front - 2.6, front, -.16, (.32, .31, .29)); slab("road", "concrete", cx - 80, cx + 80, front - 9, front - 2.6, -.165, (.10, .10, .105))
    for a in ((-80, front - 24), (-80, back + 9)):             # a hedge line so windows do not look at an empty horizon
        slab(f"hedge{a[1]:.0f}", "rug", cx - 80, cx + 80, a[1], a[1] + .1, 0, (.05, .11, .03)); q = bpy.data.objects[f"site_hedge{a[1]:.0f}"]; me = q.data
        for v, zz in zip(me.vertices, (-.2, -.2, 2.6, 2.6)): v.co.z = zz
    if h.get("terrace"):                                      # same house on both sides, as in a real row
        for o in [o for o in bpy.data.objects if o.type == "MESH" and (o.name.split("_")[0] in ("structure", "roof", "openings") or any(f"_{safe(r['id'])}_" in o.name for r in h["rooms"] if r.get("outdoor")))]:
            for dx in (-(x1 - x0) - .004, x1 - x0 + .004): c = o.copy(); mw = o.matrix_world.copy(); c.parent = None; mw.translation.x += dx; c.matrix_world = mw; c.name = "next_" + o.name; sc.collection.objects.link(c)
    return sc


def setup(sc, w, h, spp):
    r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = True; c = sc.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 6; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6


def camera(sc, eye, to, fov=None):
    d = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", d); sc.collection.objects.link(o); sc.camera = o; o.location = eye; d.clip_start = .02
    if fov: d.angle = math.radians(fov); o.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); return
    d.type = "PANO"
    try: d.panorama_type = "EQUIRECTANGULAR"
    except Exception: d.cycles.panorama_type = "EQUIRECTANGULAR"
    o.rotation_euler = (math.pi / 2, 0, math.atan2(-(to[0] - eye[0]), to[1] - eye[1]))


def shot(sc, out, balance):
    """Render, then set brightness and white balance from the picture itself and save a JPEG."""
    t = time.time(); exr = os.path.abspath(out[:-4] + ".exr"); i = sc.render.image_settings; i.file_format = "OPEN_EXR"; sc.render.filepath = exr; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(exr); v = sc.view_settings; v.view_transform = "AgX"
    try: v.look = "AgX - Medium High Contrast"
    except Exception: pass
    a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); l = a[:, :3] @ np.array([.2126, .7152, .0722]); v.exposure = float(min(4.3, math.log2((.55 if balance else .36) / max(np.median(l), 1e-4))))
    if balance: lo, hi = np.percentile(l, (60, 95)); g = a[(l > lo) & (l < hi), :3].mean(0); a[:, :3] *= (g.mean() / g) ** .5; im.pixels.foreach_set(a.ravel())
    i.file_format = "JPEG"; i.quality = 90; im.save_render(os.path.abspath(out), scene=sc); bpy.data.images.remove(im); os.remove(exr); v.exposure = 0; print(f"{out}: {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("house"); ap.add_argument("-o", "--out", default="out"); ap.add_argument("--quality", choices=("draft", "good"), default="draft"); ap.add_argument("--rooms"); ap.add_argument("--no-rooms", action="store_true"); ap.add_argument("--no-outside", action="store_true"); ap.add_argument("--force", action="store_true"); a = ap.parse_args()
    h = load_house(a.house); pd = os.path.join(a.out, "photos"); os.makedirs(pd, exist_ok=True); pj = os.path.join(pd, "photos.json"); J = json.load(open(pj)) if os.path.exists(pj) else {}; sc = scene(os.path.join(a.out, "house.glb"), h, h.get("sun", {}).get("elevation", 38), h.get("sun", {}).get("angle", -28)); q = a.quality == "good"
    want = a.rooms.split(",") if a.rooms else None; todo = lambda n: a.force or not os.path.exists(os.path.join(pd, n + ".jpg")); save = lambda: json.dump(J, open(pj, "w"), indent=1)
    if not a.no_rooms:
        setup(sc, *((3584, 1792, 10) if q else (1536, 768, 8)))
        for r in h["rooms"]:
            if r.get("outdoor") or r.get("no_view") or (want and r["id"] not in want) or not todo(r["id"]): continue
            e, t = photo_eye(h, r); camera(sc, (e[0], -e[1], 1.5), (t[0], -t[1], 1.5)); shot(sc, os.path.join(pd, r["id"] + ".jpg"), True); J[r["id"]] = f"photos/{r['id']}.jpg"; save()
    if not a.no_outside:
        setup(sc, *((1800, 1350, 20) if q else (1000, 750, 10))); x0, y0, x1, y1 = bounds(h); cx, W, D = (x0 + x1) / 2, x1 - x0, y1 - y0; fy = -max(w[k][1] for w in h["walls"] for k in "ab"); big = max(W, D); J["_outside"] = J.get("_outside", [])
        def out(n, title, *cam):
            if not todo(n): return
            camera(sc, *cam); shot(sc, os.path.join(pd, n + ".jpg"), False); J["_outside"] = [x for x in J["_outside"] if x["name"] != title] + [{"name": title, "src": f"photos/{n}.jpg"}]; save()
        out("front", "Front", (x0 - W * .35, fy - max(9, W * 1.6), 1.75), (cx + .2, fy, 2.0), 62)
        for o in bpy.data.objects:
            if o.name.split("_")[0] in ("roof", "ceilings", "next") or o.name.startswith("site_hedge"): o.hide_render = True
        out("cutaway", "Photo from above", (cx + big * .55, -(y0 + y1) / 2 - big * .8, big * 1.0), (cx, -(y0 + y1) / 2 - big * .05, .4), 50)
