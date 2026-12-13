"""Realistische Domino-Kettenreaktion (Blender/bpy, Cycles CPU).
Aufruf: blend-venv/bin/python tools/blender/domino.py <out_dir> [test]
Fakt: Ein Dominostein kann einen ca. 1,5-mal größeren umwerfen (L. Whitehead, 1983)."""
import bpy, math, sys, os
from mathutils import Vector

OUT = sys.argv[1]; TEST = len(sys.argv) > 2 and sys.argv[2] == "test"
FPS, SECONDS = 24, 34.4
F_P = 180  # Stoß bei 7,5 s
N, H0, R = 8, 0.20, 1.5

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = 12 if TEST else int(os.environ.get("SAMPLES", 16))
sc.cycles.max_bounces = int(os.environ.get("BOUNCES", 12)); sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = int(FPS * SECONDS)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"

# Welt: dunkles Studio
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.012, 0.014, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0

def wood(name, light, dark, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    bs = n["Principled BSDF"]; bs.inputs["Roughness"].default_value = 0.42
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale * 0.15, scale)
    wv = n.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
    ns = n.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 40.0
    mix = n.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"; mix.inputs[1].default_value = 0.25
    cr = n.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*dark, 1); cr.color_ramp.elements[1].color = (*light, 1)
    l.new(tc.outputs["Object"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], wv.inputs["Vector"]); l.new(mp.outputs["Vector"], ns.inputs["Vector"])
    l.new(wv.outputs["Fac"], mix.inputs[0]); l.new(ns.outputs["Fac"], mix.inputs[2]); l.new(mix.outputs[0], cr.inputs["Fac"]); l.new(cr.outputs["Color"], bs.inputs["Base Color"])
    bump = n.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; l.new(wv.outputs["Fac"], bump.inputs["Height"]); l.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m

mBlock = wood("Block", (0.83, 0.66, 0.45), (0.62, 0.43, 0.25), 6)
mTable = wood("Table", (0.16, 0.10, 0.06), (0.07, 0.04, 0.025), 1.2)
mTable.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3

# Tisch
bpy.ops.mesh.primitive_plane_add(size=60, location=(10, 0, 0)); table = bpy.context.object; table.data.materials.append(mTable)
bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.time_scale = 0.28; rw.substeps_per_frame = 20; rw.solver_iterations = 30
rw.point_cache.frame_start = 1; rw.point_cache.frame_end = sc.frame_end
bpy.ops.rigidbody.object_add(); table.rigid_body.type = "PASSIVE"; table.rigid_body.friction = 0.6

# Dominosteine (Höhe h, Breite .5h, Dicke .17h), Abstand .6h
blocks, x = [], 0.0
for k in range(N):
    h = H0 * R ** k; t = 0.12 * h; wdt = 0.5 * h
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x + t / 2, 0, h / 2)); b = bpy.context.object
    b.scale = (t, wdt, h); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = b.modifiers.new("bev", "BEVEL"); bev.width = 0.004 * h / H0 * 0.6; bev.segments = 3
    b.data.materials.append(mBlock)
    bpy.ops.rigidbody.object_add(); rb = b.rigid_body; rb.mass = 600 * t * wdt * h; rb.friction = 0.35; rb.restitution = 0.0
    rb.collision_shape = "BOX"; rb.use_margin = True; rb.collision_margin = 0.0005 * h / H0
    b.rotation_euler.y = math.radians(2.5)
    blocks.append((b, h, x)); x += t + 0.5 * h

# Schubser (Finger-Stab), kinematisch
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.25, location=(-0.12, 0, H0 * 0.85), rotation=(0, math.radians(90), 0)); pin = bpy.context.object
pm = bpy.data.materials.new("Pin"); pm.use_nodes = True; pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1); pin.data.materials.append(pm)
bpy.ops.rigidbody.object_add(); pin.rigid_body.type = "ACTIVE"; pin.rigid_body.kinematic = True
pin.location.x = -0.16; pin.keyframe_insert("location", frame=1); pin.keyframe_insert("location", frame=F_P - 14)
pin.location.x = -0.02; pin.keyframe_insert("location", frame=F_P); pin.location.x = -0.10; pin.keyframe_insert("location", frame=F_P + 24)

# Licht: große Softbox + Kante
bpy.ops.object.light_add(type="AREA", location=(1.5, -3.5, 4.5)); L1 = bpy.context.object; L1.data.energy = 2200; L1.data.size = 5
L1.rotation_euler = (math.radians(50), 0, math.radians(-20))
bpy.ops.object.light_add(type="AREA", location=(3, 5, 3)); L2 = bpy.context.object; L2.data.energy = 900; L2.data.size = 3
L2.rotation_euler = (math.radians(-55), 0, math.radians(170))
bpy.ops.object.light_add(type="POINT", location=(0, -0.6, 0.35)); L3 = bpy.context.object; L3.data.energy = 25

# Kamera
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.2

# Simulation backen, dann Kamera der fallenden Front folgen lassen
bpy.ops.ptcache.bake_all(bake=True)
fronts = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); k = 0
    for i, (b, h, bx) in enumerate(blocks):
        up = b.matrix_world.to_3x3() @ Vector((0, 0, 1))
        if up.z < 0.97: k = i
    fronts.append(k)
def frame_cam(sv):
    i0 = int(sv); fr = sv - i0; i1 = min(N - 1, i0 + 1)
    h = blocks[i0][1] * (1 - fr) + blocks[i1][1] * fr; bx = blocks[i0][2] * (1 - fr) + blocks[i1][2] * fr
    tgt = Vector((bx + 0.1 * h, 0, h * 0.55))
    return tgt, tgt + Vector((-1.3 * h - 0.15, -3.3 * h - 0.3, 0.45 * h + 0.06))
ease = lambda u: u * u * (3 - 2 * u)
F_ALL = next((f for f, k in zip(range(sc.frame_start, sc.frame_end + 1), fronts) if k >= N - 1), sc.frame_end) + 36
mid = Vector((blocks[-1][2] * 0.55, 0, blocks[-1][1] * 0.15)); wideL = mid + Vector((-blocks[-1][1] * 0.6, -blocks[-1][1] * 3.2, blocks[-1][1] * 1.6))
sm = 0.0
for f in range(sc.frame_start, sc.frame_end + 1):
    k = fronts[f - 1]
    if f < F_P - 24:
        sv = (N - 1) * (1 - ease(min(1, (f - 1) / (F_P - 40)))); sm = sv
    elif f < F_P:
        sv = 0.0; sm = 0.0
    else:
        sm += (min(N - 1, k + 1) - sm) * 0.03; sv = sm
    tgt, loc = frame_cam(sv)
    if f > F_ALL:
        u = ease(min(1, (f - F_ALL) / 90)); tgt = tgt.lerp(mid, u); loc = loc.lerp(wideL, u)
    cam.location = loc; d = tgt - loc; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.dof.focus_distance = d.length
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.dof.keyframe_insert("focus_distance", frame=f)
print("F_ALL", F_ALL, "FRONTS", fronts[::24])

os.makedirs(OUT, exist_ok=True)
if TEST:
    for f in (1, 120, 200, 420, 680, 800):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"test_{f:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    sc.frame_start = int(os.environ.get("START", 1)); sc.render.use_overwrite = False
    sc.render.filepath = os.path.join(OUT, "f_"); bpy.ops.render.render(animation=True)
print("done")
