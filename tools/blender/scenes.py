"""Realistische Kurzszenen (≈6,6 s) für den Wissensteil. Schnellmodus (wenig Samples, Entrauschen).
Aufruf: blend-venv/bin/python tools/blender/scenes.py <paper|bamboo|diamond> <out_dir> [test]"""
import bpy, math, sys, os, random
from mathutils import Vector
KIND, OUT = sys.argv[1], sys.argv[2]; TEST = len(sys.argv) > 3
FPS, SECONDS = 24, 6.7; NF = int(FPS * SECONDS)
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8 if TEST else 6; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.transmission_bounces = 8 if KIND == "diamond" else 4
sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.012, 0.014, 1)

def mat(name, color, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m, b

def noise_color(m, b, c1, c2, scale=8.0, bump=0.2):
    nt = m.node_tree; n = nt.nodes; l = nt.links
    ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = scale; ns.inputs["Detail"].default_value = 8
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    l.new(ns.outputs["Fac"], cr.inputs["Fac"]); l.new(cr.outputs["Color"], b.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; l.new(ns.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs["Normal"], b.inputs["Normal"])

def area(loc, rot, energy, size, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc); L = bpy.context.object; L.data.energy = energy; L.data.size = size
    L.rotation_euler = [math.radians(a) for a in rot]; L.data.color = color; return L

def camera(lens=35, fstop=2.8):
    bpy.ops.object.camera_add(); c = bpy.context.object; sc.camera = c; c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; return c

def look(cam, loc, tgt, f):
    cam.location = loc; d = Vector(tgt) - Vector(loc); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = d.length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f)

ease = lambda u: u * u * (3 - 2 * u)

if KIND == "paper":
    # Holztisch, Blatt Papier, dann wachsender Papierstapel (Verdopplung) – Kamera fährt nach oben/hinten
    bpy.ops.mesh.primitive_plane_add(size=40); t = bpy.context.object
    m, b = mat("Desk", (0.2, 0.12, 0.07), 0.35); noise_color(m, b, (0.08, 0.045, 0.025), (0.24, 0.14, 0.08), 3, 0.05); t.data.materials.append(m)
    m2, b2 = mat("Paper", (0.92, 0.92, 0.9), 0.6)
    nt = m2.node_tree; wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 60
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.78, 0.78, 0.76, 1); cr.color_ramp.elements[1].color = (0.95, 0.95, 0.93, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b2.inputs["Base Color"])
    bpy.ops.mesh.primitive_cube_add(size=1); st = bpy.context.object; st.data.materials.append(m2)
    bev = st.modifiers.new("b", "BEVEL"); bev.width = 0.002; bev.segments = 2
    for f in range(1, NF + 1):
        u = (f - 1) / (NF - 1)
        folds = 42 * ease(min(1, u * 1.05)) ** 1.6
        h = min(0.0001 * 2 ** folds, 40.0)  # sichtbare Höhe (Meter) – oben abgeschnitten
        k = min(1, folds / 4); st.scale = (0.297 + (0.08 - 0.297) * k, 0.21 + (0.06 - 0.21) * k, max(h, 0.0001))
        st.location = (0, 0, max(h, 0.0001) / 2); st.keyframe_insert("scale", frame=f); st.keyframe_insert("location", frame=f)
    area((0.5, -0.7, 1.0), (50, 0, 30), 110, 0.8); area((-0.7, 0.5, 2.5), (-30, 0, 200), 70, 1.5); area((0.0, -0.3, 6.0), (10, 0, 0), 160, 2.0)
    cam = camera(24, 4)
    for f in range(1, NF + 1):
        u = (f - 1) / (NF - 1); e = ease(u)
        top = min(0.0001 * 2 ** (42 * ease(min(1, u * 1.05)) ** 1.6), 6.0)
        look(cam, (0.30 - e * 0.05, -0.48 + e * 0.12, 0.30 - e * 0.27), (0, 0, min(top * 0.6, 3.0) + 0.01), f)

elif KIND == "bamboo":
    # Zeitraffer: Bambus schießt aus dem Boden, Sonne wandert
    bpy.ops.mesh.primitive_plane_add(size=40); g = bpy.context.object
    mo = g.modifiers.new("s", "SUBSURF"); mo.levels = 3; mo.render_levels = 3
    d = g.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("n", "CLOUDS"); tx.noise_scale = 0.4; d.texture = tx; d.strength = 0.08
    m, b = mat("Soil", (0.1, 0.07, 0.04), 0.95); noise_color(m, b, (0.02, 0.015, 0.01), (0.08, 0.06, 0.035), 20, 0.5); g.data.materials.append(m)
    mb, bb = mat("Bamboo", (0.22, 0.42, 0.12), 0.35)
    nt = mb.node_tree; wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 3.2; wv.wave_profile = "SAW"
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.05, 0.13, 0.02, 1); cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.08; cr.color_ramp.elements[1].color = (0.13, 0.32, 0.05, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bb.inputs["Base Color"])
    culms = []
    for i in range(26):
        x, y = random.uniform(-2.2, 2.2), random.uniform(0.3, 5.0); r = random.uniform(0.045, 0.075)
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=1, vertices=24, location=(x, y, 0.5)); c = bpy.context.object
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR"); c.location = (x, y, 0); c.data.materials.append(mb)
        delay = random.uniform(0, 0.35); hmax = random.uniform(5, 9); culms.append((c, delay, hmax))
    for f in range(1, NF + 1):
        u = (f - 1) / (NF - 1)
        for c, dl, hm in culms:
            k = max(0, (u - dl) / (1 - dl)); h = max(0.02, hm * k ** 1.6); c.scale = (1, 1, h); c.keyframe_insert("scale", frame=f)
    sun = bpy.ops.object.light_add(type="SUN", location=(0, 0, 10)); S = bpy.context.object; S.data.energy = 2.2
    for f, a in ((1, -60), (NF, 60)): S.rotation_euler = (math.radians(55), 0, math.radians(a)); S.keyframe_insert("rotation_euler", frame=f)
    sky = w.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    try: sky.sun_elevation = math.radians(25); sky.sun_rotation = math.radians(200); sky.air_density = 1.2; sky.dust_density = 2.0
    except Exception: pass
    w.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs[1].default_value = 0.12
    cam = camera(28, 4)
    for f in range(1, NF + 1):
        u = ease((f - 1) / (NF - 1))
        look(cam, (0.4, -2.2 - u * 1.5, 0.25 + u * 1.2), (0, 1.2, 0.2 + u * 3.2), f)

elif KIND == "diamond":
    # Dunkles Studio: Graphitblock wird zusammengepresst → Blitz → geschliffener Diamant dreht sich
    bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object; m, b = mat("Floor", (0.02, 0.02, 0.022), 0.25); fl.data.materials.append(m)
    steel, _ = mat("Steel", (0.6, 0.6, 0.62), 0.25, 1.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.05)); P0 = bpy.context.object; P0.scale = (0.8, 0.8, 0.1); P0.data.materials.append(steel)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 1.2)); P1 = bpy.context.object; P1.scale = (0.8, 0.8, 0.1); P1.data.materials.append(steel)
    gr, gb = mat("Graphite", (0.03, 0.03, 0.035), 0.45, 0.3); noise_color(gr, gb, (0.015, 0.015, 0.02), (0.08, 0.08, 0.09), 30, 0.6)
    bpy.ops.mesh.primitive_cube_add(size=0.3, location=(0, 0, 0.25)); G = bpy.context.object; G.data.materials.append(gr)
    dm, db = mat("Diamond", (1, 1, 1), 0.0, 0.0, **{"Transmission Weight": 1.0, "IOR": 2.42})
    # Brillant: Krone (Tafel) + Pavillon (Spitze)
    import bmesh
    bm = bmesh.new(); n = 16; R = 0.18; T = 0.10
    top = [bm.verts.new((T * math.cos(2 * math.pi * i / n), T * math.sin(2 * math.pi * i / n), 0.06)) for i in range(n)]
    gir = [bm.verts.new((R * math.cos(2 * math.pi * (i + .5) / n), R * math.sin(2 * math.pi * (i + .5) / n), 0.0)) for i in range(n)]
    tip = bm.verts.new((0, 0, -0.19)); bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((top[i], gir[i], top[j])); bm.faces.new((gir[i], gir[j], top[j])); bm.faces.new((gir[j], gir[i], tip))
    me = bpy.data.meshes.new("D"); bm.to_mesh(me); D = bpy.data.objects.new("D", me); sc.collection.objects.link(D); D.data.materials.append(dm)
    D.location = (0, 0, 0.45)
    C = int(NF * 0.5)
    for f in range(1, NF + 1):
        u = (f - 1) / (NF - 1); press = min(1, max(0, (f - 10) / (C - 10)))
        P1.location.z = 1.2 - press ** 2 * 0.82; P1.keyframe_insert("location", frame=f)
        s = 1 - press ** 2 * 0.55; G.scale = (1 + press * .2, 1 + press * .2, s); G.location.z = 0.1 + 0.15 * s; G.keyframe_insert("scale", frame=f); G.keyframe_insert("location", frame=f)
        show = f > C
        for o in (G,): o.hide_render = show; o.keyframe_insert("hide_render", frame=f)
        for o in (P0, P1): o.hide_render = show; o.keyframe_insert("hide_render", frame=f)
        D.hide_render = not show; D.keyframe_insert("hide_render", frame=f)
        D.rotation_euler = (math.radians(15), 0, u * 4.5); D.keyframe_insert("rotation_euler", frame=f)
    area((0.8, -1.2, 2.0), (45, 0, 30), 260, 0.6); area((-1.2, 0.8, 1.5), (-50, 0, 210), 180, 0.4); area((0, 0, 3), (0, 0, 0), 120, 0.3)
    bpy.ops.object.light_add(type="POINT", location=(0.3, -0.5, 0.6)); Lp = bpy.context.object; Lp.data.energy = 0
    for f, e in ((C, 0), (C + 2, 600), (C + 12, 40)): Lp.data.energy = e; Lp.data.keyframe_insert("energy", frame=f)
    cam = camera(55, 2.0)
    for f in range(1, NF + 1):
        u = (f - 1) / (NF - 1)
        if f <= C: look(cam, (0.9 - u * .3, -2.1 + u * .5, 0.75), (0, 0, 0.45), f)
        else:
            v = ease((f - C) / (NF - C)); look(cam, (0.45 - v * .2, -1.05 + v * .35, 0.62 - v * .1), (0, 0, 0.45), f)

os.makedirs(OUT, exist_ok=True)
if TEST:
    for f in (1, NF // 2, NF - 5):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"test_{f:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(OUT, "f_"); bpy.ops.render.render(animation=True)
print("done", KIND)
