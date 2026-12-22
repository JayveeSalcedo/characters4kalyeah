"""
C02_Jumong — Skill 2: Jump Rope Snare (Luksong Lubid)
OPTION D (AAA POLISH — ALL 4 UPGRADES):
  1. Flying Wooden Handle Launch (f66..77): Both painted Narra jump-rope handles rocket straight out of
     Jumong's exact whip-crack release palms (+-0.34, -0.34, 0.44) spinning like twin boomerangs down the
     street to (+-2.55, -5.80, 0.64), physically stretching the braided abaca rope (0.68m -> 5.10m) with
     twin spiral cyan-gold flight ribbons -> Mid-Air Kinetic Brake Shock-Rings at f77!
  2. Real Heavy Counter-Rotating Double-Dutch Physics + Asphalt Slap FX (f78..136):
     True Egg-Beater Double-Dutch (Rope A spins inward +theta, Rope B counter-rotates outward -theta + 90deg)
     with gravity whip-acceleration, travelling S-wave whip lag, asphalt-slap flattening (Z=0.036m),
     chalk slap-dust puffs, and golden ground-friction sparks on every street strike!
  3. Self-Contained Figure-8 Criss-Cross Braided Ankle Knot (COL_FX_Shared_TargetSnare — ALL 12 KIDS!):
     32-bone continuous braided rope looping around BOTH live ankles in a true Figure-8 X-bind with two
     short lively knotted tails bouncing off the center knot (ZERO floating entry strand!) + pulsing
     cyan-gold elastic tension strands between the shins + comic 4-point snap sparks + sleek ground swirl!
  4. Subtle Manila Street Chalk Slap Line etched across the lane at f78!
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

FPS = 30
END_FRAME = 164
WALL_Y = -5.80
HANDLE_HALF_X = 2.55
HANDLE_CENTER_Z = 0.64
CRANK_RADIUS = 0.135
ROPE_ORBIT_RY = 0.57
ROPE_ORBIT_RZ = 0.60
ROPE_SPEED_DEG = 16.5       # ~1.38 heavy Double-Dutch revolutions/sec @ 30fps!
TARGET_X = 0.18
TARGET_RUN_START_Y = -8.15
HOBBLE_END_Y = WALL_Y + 1.35


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_out_back(t, s=1.6):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def clear_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        return ensure_collection(name)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    return col


def key_tr(obj, f, loc, rot_deg, scale):
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    obj.scale = Vector(scale)
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_euler", frame=f)
    obj.keyframe_insert("scale", frame=f)


def set_bezier_handles(action):
    if action is None:
        return
    fcurves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        fcurves = list(action.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = 'AUTO_CLAMPED'
            kp.handle_right_type = 'AUTO_CLAMPED'


def mesh_census(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    tris = sum(max(1, len(f.verts) - 2) for f in bm.faces)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    fl = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    ls = sum(1 for v in bm.verts if not v.link_faces)
    dgf = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
    bm.free()
    ev.to_mesh_clear()
    return tris, nm, fl, ls, dgf


# ---------------------------------------------------------------------------
# Materials (AgX-Tuned Vibrant Fiesta Colors + Authentic Abaca Hemp + Narra Wood)
# ---------------------------------------------------------------------------
def build_abaca_rope_material():
    mat = bpy.data.materials.get("MAT_FX_AbacaRope_OptionD")
    if mat is None:
        mat = bpy.data.materials.new("MAT_FX_AbacaRope_OptionD")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    bsdf.inputs["Roughness"].default_value = 0.78
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-860, 0)
    mapping = nt.nodes.new("ShaderNodeMapping"); mapping.location = (-640, 0)
    mapping.inputs["Scale"].default_value = (3.0, 26.0, 1.0)
    mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(34.0))
    nt.links.new(uv.outputs["UV"], mapping.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave"); wave.location = (-400, 140)
    wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 4.2
    wave.inputs["Distortion"].default_value = 2.4
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-120, 180)
    ce = ramp.color_ramp.elements
    ce[0].position = 0.12; ce[0].color = (0.20, 0.12, 0.05, 1.0)
    ce[1].position = 0.58; ce[1].color = (0.58, 0.41, 0.20, 1.0)
    c2 = ramp.color_ramp.elements.new(0.92); c2.color = (0.82, 0.66, 0.38, 1.0)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-400, -140)
    lw.inputs["Blend"].default_value = 0.30
    em_ramp = nt.nodes.new("ShaderNodeValToRGB"); em_ramp.location = (-120, -140)
    ee = em_ramp.color_ramp.elements
    ee[0].position = 0.55; ee[0].color = (0.0, 0.0, 0.0, 1.0)
    ee[1].position = 0.96; ee[1].color = (0.95, 0.72, 0.22, 1.0)
    nt.links.new(lw.outputs["Fresnel"], em_ramp.inputs["Fac"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(em_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.42

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (60, -240)
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_painted_handle_material():
    mat = bpy.data.materials.get("MAT_FX_DD_Handle_OptionD")
    if mat is None:
        mat = bpy.data.materials.new("MAT_FX_DD_Handle_OptionD")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (660, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-840, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-620, 0)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    col_ramp = nt.nodes.new("ShaderNodeValToRGB"); col_ramp.location = (-280, 220)
    col_ramp.color_ramp.interpolation = 'CONSTANT'
    ce = col_ramp.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (0.64, 0.11, 0.09, 1.0)
    ce[1].position = 0.13; ce[1].color = (0.94, 0.68, 0.14, 1.0)
    e2 = col_ramp.color_ramp.elements.new(0.21); e2.color = (0.48, 0.21, 0.08, 1.0)
    e3 = col_ramp.color_ramp.elements.new(0.75); e3.color = (0.72, 0.14, 0.10, 1.0)
    e4 = col_ramp.color_ramp.elements.new(0.82); e4.color = (0.58, 0.72, 0.80, 1.0)
    nt.links.new(sep.outputs["Y"], col_ramp.inputs["Fac"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-560, 340)
    noise.inputs["Scale"].default_value = 18.0; noise.inputs["Detail"].default_value = 4.0
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    mix_wood = nt.nodes.new("ShaderNodeMix"); mix_wood.data_type = 'RGBA'; mix_wood.blend_type = 'MULTIPLY'
    mix_wood.location = (40, 220); mix_wood.inputs["Factor"].default_value = 0.22
    nt.links.new(col_ramp.outputs["Color"], mix_wood.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix_wood.inputs["B"])
    nt.links.new(mix_wood.outputs["Result"], bsdf.inputs["Base Color"])

    met_ramp = nt.nodes.new("ShaderNodeValToRGB"); met_ramp.location = (-240, -40)
    met_ramp.color_ramp.interpolation = 'CONSTANT'
    me = met_ramp.color_ramp.elements
    me[0].position = 0.00; me[0].color = (0, 0, 0, 1); me[1].position = 0.82; me[1].color = (0.88, 0.88, 0.88, 1)
    nt.links.new(sep.outputs["Y"], met_ramp.inputs["Fac"]); nt.links.new(met_ramp.outputs["Color"], bsdf.inputs["Metallic"])

    rgh_ramp = nt.nodes.new("ShaderNodeValToRGB"); rgh_ramp.location = (-240, -240)
    rgh_ramp.color_ramp.interpolation = 'CONSTANT'
    re = rgh_ramp.color_ramp.elements
    re[0].position = 0.00; re[0].color = (0.34, 0.34, 0.34, 1); re[1].position = 0.82; re[1].color = (0.20, 0.20, 0.20, 1)
    nt.links.new(sep.outputs["Y"], rgh_ramp.inputs["Fac"]); nt.links.new(rgh_ramp.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ribbon_mat(name, col_rgb, core_rgb, emit_strength=1.35, max_alpha=0.82):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (620, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-740, -100)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-540, -100)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-240, 200)
    ce = cr.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (*col_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr.color_ramp.elements.new(1.00); c2.color = (*col_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-260, -40)
    ue = ru.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.14; ue[1].color = (1, 1, 1, 1)
    u2 = ru.color_ramp.elements.new(0.86); u2.color = (1, 1, 1, 1)
    u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ru.inputs["Fac"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-260, -280)
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (20, -140)
    nt.links.new(ru.outputs["Color"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (160, -180)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_chalk_line_mat(name):
    """Weathered warm-cream Manila street chalk play-line with organic grainy breakup!"""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    bsdf.inputs["Base Color"].default_value = (0.95, 0.91, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (0.95, 0.91, 0.80, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.22

    uv = nt.nodes.new("ShaderNodeTexCoord"); uv.location = (-780, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-560, -140)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-560, 140)
    noise.inputs["Scale"].default_value = 42.0; noise.inputs["Detail"].default_value = 6.0; noise.inputs["Roughness"].default_value = 0.72
    nt.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    nr = nt.nodes.new("ShaderNodeValToRGB"); nr.location = (-300, 140)
    ne = nr.color_ramp.elements
    ne[0].position = 0.36; ne[0].color = (0.18, 0.18, 0.18, 1)
    ne[1].position = 0.68; ne[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(noise.outputs["Fac"], nr.inputs["Fac"])

    ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-300, -80)
    ue = ru.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1); ue[1].position = 0.08; ue[1].color = (1, 1, 1, 1)
    u2 = ru.color_ramp.elements.new(0.92); u2.color = (1, 1, 1, 1)
    u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ru.inputs["Fac"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-300, -280)
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1); ve[1].position = 0.48; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-40, -120)
    nt.links.new(ru.outputs["Color"], m1.inputs[0]); nt.links.new(rv.outputs["Color"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (110, -60)
    nt.links.new(m1.outputs["Value"], m2.inputs[0]); nt.links.new(nr.outputs["Color"], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.location = (220, -100)
    m3.inputs[1].default_value = 0.62
    nt.links.new(m2.outputs["Value"], m3.inputs[0]); nt.links.new(m3.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_mat(name, col_rgb, rough=0.32, emit_rgb=None, emit_strength=1.35, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if alpha < 0.99 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (380, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (100, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        ec = emit_rgb if emit_rgb else col_rgb
        bsdf.inputs["Emission Color"].default_value = (*ec, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_soft_dust_mat(name, col_rgb=(0.91, 0.83, 0.69), max_alpha=0.34):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (220, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.96
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.35
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-440, -160)
    lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.location = (-240, -160)
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.location = (-80, -160)
    pw.inputs[1].default_value = 2.1
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.location = (70, -160)
    mul.inputs[1].default_value = max_alpha
    nt.links.new(pw.outputs["Value"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_fx_obj(col, name, mesh, mat, parent=None, cast_shadow=False):
    o = bpy.data.objects.new(name, mesh)
    col.objects.link(o)
    if parent is not None:
        o.parent = parent
    if not o.data.materials:
        o.data.materials.append(mat)
    if hasattr(o, "visible_shadow"):
        o.visible_shadow = cast_shadow
    return o


# ---------------------------------------------------------------------------
# Procedural Watertight Meshes & Skinned Spline Ropes
# ---------------------------------------------------------------------------
def build_turned_handle_mesh(name):
    profile = [
        (-0.200, 0.012, 0.00),
        (-0.185, 0.044, 0.06),
        (-0.155, 0.056, 0.13),
        (-0.125, 0.042, 0.21),
        (-0.065, 0.052, 0.38),
        ( 0.045, 0.055, 0.62),
        ( 0.115, 0.046, 0.75),
        ( 0.145, 0.049, 0.82),
        ( 0.205, 0.036, 0.92),
        ( 0.240, 0.022, 1.00),
    ]
    segs = 20
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    for x, r, v_uv in profile:
        ring = []
        for i in range(segs):
            th = (i / segs) * 2.0 * math.pi
            ring.append(bm.verts.new(Vector((x, math.cos(th) * r, math.sin(th) * r))))
        rings.append((ring, v_uv))
    for j in range(len(rings) - 1):
        r0, v0 = rings[j]; r1, v1 = rings[j + 1]
        for i in range(segs):
            inext = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i])); f.smooth = True
            f.loops[0][uv_layer].uv = (i / segs, v0); f.loops[1][uv_layer].uv = ((i + 1) / segs, v0)
            f.loops[2][uv_layer].uv = ((i + 1) / segs, v1); f.loops[3][uv_layer].uv = (i / segs, v1)
    vc_b = bm.verts.new(Vector((-0.206, 0.0, 0.0)))
    vc_f = bm.verts.new(Vector(( 0.246, 0.0, 0.0)))
    for i in range(segs):
        inext = (i + 1) % segs
        fb = bm.faces.new((vc_b, rings[0][0][inext], rings[0][0][i])); fb.smooth = True
        for l in fb.loops: l[uv_layer].uv = (0.5, 0.0)
        ff = bm.faces.new((vc_f, rings[-1][0][i], rings[-1][0][inext])); ff.smooth = True
        for l in ff.loops: l[uv_layer].uv = (0.5, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_skinned_braided_rope(col, mesh_name, arm_name, n_bones=26, rest_len=5.0, radius=0.027, mat=None):
    seg_u = 14
    seg_v = n_bones * 2
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rings = []
    for j in range(seg_v + 1):
        s = j / seg_v
        x = s * rest_len
        taper = 0.72 + 0.28 * math.sin(clamp(s, 0.0, 1.0) * math.pi) ** 0.35
        ring = []
        for i in range(seg_u):
            th = (i / seg_u) * 2.0 * math.pi
            braid = 1.0 + 0.16 * math.sin(th * 3.0 + s * rest_len * 18.0)
            r = radius * taper * braid
            ring.append(bm.verts.new(Vector((x, math.cos(th) * r, math.sin(th) * r))))
        rings.append((ring, s))
    for j in range(seg_v):
        r0, s0 = rings[j]; r1, s1 = rings[j + 1]
        for i in range(seg_u):
            inext = (i + 1) % seg_u
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i])); f.smooth = True
            f.loops[0][uv_layer].uv = (i / seg_u, s0); f.loops[1][uv_layer].uv = ((i + 1) / seg_u, s0)
            f.loops[2][uv_layer].uv = ((i + 1) / seg_u, s1); f.loops[3][uv_layer].uv = (i / seg_u, s1)
    vc0 = bm.verts.new(Vector((-0.008, 0.0, 0.0)))
    vc1 = bm.verts.new(Vector((rest_len + 0.008, 0.0, 0.0)))
    for i in range(seg_u):
        inext = (i + 1) % seg_u
        f0 = bm.faces.new((vc0, rings[0][0][inext], rings[0][0][i])); f0.smooth = True
        for l in f0.loops: l[uv_layer].uv = (0.5, 0.0)
        f1 = bm.faces.new((vc1, rings[-1][0][i], rings[-1][0][inext])); f1.smooth = True
        for l in f1.loops: l[uv_layer].uv = (0.5, 1.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(mesh_name); bm.to_mesh(me); bm.free()

    arm_data = bpy.data.armatures.new(arm_name)
    arm_obj = bpy.data.objects.new(arm_name, arm_data)
    col.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    seg_len = rest_len / n_bones
    for bi in range(n_bones):
        eb = arm_data.edit_bones.new(f"rope_{bi:02d}")
        eb.head = Vector((bi * seg_len, 0.0, 0.0))
        eb.tail = Vector(((bi + 1) * seg_len, 0.0, 0.0))
        eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')

    mesh_obj = bpy.data.objects.new(mesh_name, me)
    col.objects.link(mesh_obj)
    mesh_obj.parent = arm_obj
    if mat:
        mesh_obj.data.materials.append(mat)
    mod = mesh_obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_obj

    vgs = [mesh_obj.vertex_groups.new(name=f"rope_{bi:02d}") for bi in range(n_bones)]
    for v in me.vertices:
        t = clamp(v.co.x / rest_len, 0.0, 1.0) * (n_bones - 1)
        i0 = int(math.floor(t))
        i1 = min(n_bones - 1, i0 + 1)
        frac = t - i0
        if i0 == i1:
            vgs[i0].add([v.index], 1.0, 'REPLACE')
        else:
            vgs[i0].add([v.index], 1.0 - frac, 'REPLACE')
            vgs[i1].add([v.index], frac, 'REPLACE')
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    return arm_obj, mesh_obj


def pose_spline_rope_bones(arm_obj, pts, vis_scale=1.0):
    n_bones = len(arm_obj.pose.bones)
    rest_len = (arm_obj.data.bones[0].tail_local - arm_obj.data.bones[0].head_local).length
    prev_up = Vector((0.0, 0.0, 1.0))
    for bi in range(n_bones):
        pb = arm_obj.pose.bones[f"rope_{bi:02d}"]
        p0, p1 = pts[bi], pts[bi + 1]
        seg = p1 - p0
        seg_l = max(1e-4, seg.length)
        y_dir = seg / seg_l
        up = prev_up - y_dir * prev_up.dot(y_dir)
        if up.length < 1e-5:
            up = Vector((0.0, 1.0, 0.0)) - y_dir * y_dir.y
        if up.length < 1e-5:
            up = Vector((1.0, 0.0, 0.0))
        up.normalize()
        prev_up = up
        x_dir = y_dir.cross(up).normalized()
        z_dir = x_dir.cross(y_dir).normalized()
        want_rot = Matrix((x_dir, y_dir, z_dir)).transposed()
        rest_mat = pb.bone.matrix_local.to_3x3().normalized()
        pb.location = rest_mat.inverted() @ (p0 - pb.bone.head_local)
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (rest_mat.inverted() @ want_rot).to_quaternion().normalized()
        pb.scale = Vector((vis_scale, max(0.001, (seg_l / rest_len) * vis_scale), vis_scale))


def build_spin_arc_mesh(name, radius=0.24, width=0.068, span_deg=235.0, plane='YZ'):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    rings = []
    for i in range(segs + 1):
        u = i / segs
        th = math.radians(u * span_deg)
        w = width * (0.28 + 0.72 * math.sin(u * math.pi))
        ri, ro = radius - w * 0.5, radius + w * 0.5
        if plane == 'YZ':
            v0 = bm.verts.new(Vector((0.0, math.cos(th) * ri, math.sin(th) * ri)))
            v1 = bm.verts.new(Vector((0.0, math.cos(th) * ro, math.sin(th) * ro)))
        else:
            v0 = bm.verts.new(Vector((math.cos(th) * ri, math.sin(th) * ri, 0.016)))
            v1 = bm.verts.new(Vector((math.cos(th) * ro, math.sin(th) * ro, 0.016)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]; b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0); f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0); f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_flight_spiral_mesh(name, length=1.65, radius=0.14, turns=1.4, width=0.085):
    """Corkscrew glowing spiral ribbon streaking directly behind each flying wooden handle!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 36
    rings = []
    for i in range(segs + 1):
        u = i / segs
        y = u * length  # trails backward along +Y from flying handle!
        r = radius * (0.35 + 0.65 * (1.0 - u))
        th = u * turns * 2.0 * math.pi
        w = width * math.sin(u * math.pi)
        cx, cz = math.cos(th) * r, math.sin(th) * r
        v0 = bm.verts.new(Vector((cx, y, cz - w * 0.5)))
        v1 = bm.verts.new(Vector((cx, y, cz + w * 0.5)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]; b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0); f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0); f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_air_brake_ring_mesh(name, r_in=0.16, r_out=0.30):
    """Crisp YZ-plane kinetic shock-ring bursting outward when a flying handle air-brakes!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    ri, ro = [], []
    for i in range(segs):
        th = (i / segs) * 2.0 * math.pi
        ri.append(bm.verts.new(Vector((0.0, math.cos(th) * r_in,  math.sin(th) * r_in))))
        ro.append(bm.verts.new(Vector((0.0, math.cos(th) * r_out, math.sin(th) * r_out))))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((ri[i], ro[i], ro[inext], ri[inext])); f.smooth = True
        f.loops[0][uv_layer].uv = (0.5, 0.0); f.loops[1][uv_layer].uv = (0.5, 1.0)
        f.loops[2][uv_layer].uv = (0.5, 1.0); f.loops[3][uv_layer].uv = (0.5, 0.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_tension_band_mesh(name, length=0.16, width=0.022):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hx = length * 0.5
    v0 = bm.verts.new(Vector((-hx, 0.0, -width * 0.5)))
    v1 = bm.verts.new(Vector(( hx, 0.0, -width * 0.5)))
    v2 = bm.verts.new(Vector(( hx, 0.0,  width * 0.5)))
    v3 = bm.verts.new(Vector((-hx, 0.0,  width * 0.5)))
    f = bm.faces.new((v0, v1, v2, v3))
    f.loops[0][uv_layer].uv = (0.0, 0.0); f.loops[1][uv_layer].uv = (1.0, 0.0)
    f.loops[2][uv_layer].uv = (1.0, 1.0); f.loops[3][uv_layer].uv = (0.0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_comic_spark_mesh(name, size=0.082):
    bm = bmesh.new()
    c_f = bm.verts.new(Vector((0.0, -0.010, 0.0)))
    c_b = bm.verts.new(Vector((0.0,  0.010, 0.0)))
    pts = [
        Vector((0.0, 0.0,  size)), Vector((size * 0.22, 0.0,  size * 0.22)),
        Vector((size * 0.72, 0.0, 0.0)), Vector((size * 0.22, 0.0, -size * 0.22)),
        Vector((0.0, 0.0, -size)), Vector((-size * 0.22, 0.0, -size * 0.22)),
        Vector((-size * 0.72, 0.0, 0.0)), Vector((-size * 0.22, 0.0,  size * 0.22)),
    ]
    ring = [bm.verts.new(p) for p in pts]
    for i in range(len(ring)):
        inext = (i + 1) % len(ring)
        bm.faces.new((c_f, ring[i], ring[inext]))
        bm.faces.new((c_b, ring[inext], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_flat_strip_mesh(name, size_x, size_y, z=0.014):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hx, hy = size_x * 0.5, size_y * 0.5
    v0 = bm.verts.new(Vector((-hx, -hy, z)))
    v1 = bm.verts.new(Vector(( hx, -hy, z)))
    v2 = bm.verts.new(Vector(( hx,  hy, z)))
    v3 = bm.verts.new(Vector((-hx,  hy, z)))
    f = bm.faces.new((v0, v1, v2, v3))
    f.loops[0][uv_layer].uv = (0.0, 0.0); f.loops[1][uv_layer].uv = (1.0, 0.0)
    f.loops[2][uv_layer].uv = (1.0, 1.0); f.loops[3][uv_layer].uv = (0.0, 1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def build_soft_puff_mesh(name, radius=0.16):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        lump = 1.0 + 0.10 * math.sin(v.co.x * 18.0 + v.co.y * 15.0) + 0.08 * math.cos(v.co.z * 20.0)
        v.co *= lump
        v.co.z *= 0.78
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return me


def remove_old_objects():
    for name in ["SM_FX_SnareStake_L", "SM_FX_SnareStake_R", "Dummy_SnaredTarget_Ref"]:
        o = bpy.data.objects.get(name)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def update_target_kid_path():
    t_arm = bpy.data.objects.get("C04_Jopay_Armature")
    if t_arm is None:
        return None
    act_show = bpy.data.actions.get("AN_Shared_Target_LuksongLubid_Showcase")
    if act_show:
        t_arm.animation_data.action = act_show
        if hasattr(act_show, "layers"):
            for layer in act_show.layers:
                for strip in layer.strips:
                    if hasattr(strip, "channelbags"):
                        for bag in strip.channelbags:
                            for fc in list(bag.fcurves):
                                if fc.data_path in ("location", "rotation_euler"):
                                    bag.fcurves.remove(fc)

    t_arm.rotation_mode = 'XYZ'
    for f, y_pos, rz_deg in [
        (  1, TARGET_RUN_START_Y, 180.0),
        ( 76, WALL_Y - 0.04,      180.0),
        ( 79, WALL_Y + 0.14,      186.0),
        ( 86, WALL_Y,             178.0),
        (116, WALL_Y,             178.0),
        (END_FRAME, HOBBLE_END_Y, 180.0),   # hobbles slowly forward out of the wall at ~45% speed!
    ]:
        t_arm.location = Vector((TARGET_X, y_pos, 0.0))
        t_arm.rotation_euler = Euler((0.0, 0.0, math.radians(rz_deg)), 'XYZ')
        t_arm.keyframe_insert("location", frame=f)
        t_arm.keyframe_insert("rotation_euler", frame=f)

    if act_show and hasattr(act_show, "layers"):
        for layer in act_show.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "location":
                                for kp in fc.keyframe_points:
                                    if kp.co.x <= 77 or kp.co.x >= 116:
                                        kp.interpolation = 'LINEAR'
    return t_arm


def run():
    remove_old_objects()
    col_wall = clear_collection("COL_FX_LuksongLubid_Wall")
    col_tgt  = clear_collection("COL_FX_Shared_TargetSnare")

    mat_abaca   = build_abaca_rope_material()
    mat_handle  = build_painted_handle_material()
    mat_cyan    = make_ribbon_mat("MAT_FX_DD_Cyan",      (0.01, 0.64, 1.00), (0.38, 0.95, 1.00), emit_strength=1.35, max_alpha=0.84)
    mat_gold    = make_ribbon_mat("MAT_FX_DD_Gold",      (1.00, 0.52, 0.04), (1.00, 0.85, 0.28), emit_strength=1.30, max_alpha=0.80)
    mat_aim     = make_ribbon_mat("MAT_FX_DD_Aim",       (0.02, 0.72, 1.00), (0.38, 0.94, 1.00), emit_strength=1.05, max_alpha=0.46)
    mat_trail_c = make_ribbon_mat("MAT_FX_DD_TrailCyan", (0.02, 0.66, 1.00), (0.42, 0.94, 1.00), emit_strength=1.20, max_alpha=0.38)
    mat_trail_g = make_ribbon_mat("MAT_FX_DD_TrailGold", (1.00, 0.54, 0.04), (1.00, 0.84, 0.28), emit_strength=1.15, max_alpha=0.34)
    mat_chalk   = make_chalk_line_mat("MAT_FX_DD_ChalkSlap")
    mat_spark_g = make_solid_mat("MAT_FX_DD_SparkGold",  (1.00, 0.54, 0.02), rough=0.30, emit_rgb=(1.00, 0.58, 0.04), emit_strength=1.35)
    mat_spark_c = make_solid_mat("MAT_FX_DD_SparkCyan",  (0.02, 0.70, 1.00), rough=0.30, emit_rgb=(0.04, 0.78, 1.00), emit_strength=1.35)
    mat_dust    = make_soft_dust_mat("MAT_FX_DD_Dust",   (0.91, 0.83, 0.69), max_alpha=0.32)

    # -----------------------------------------------------------------------
    # 1. CLEAN GROUND AIM TELEGRAPH (f17..64) + MANILA CHALK SLAP LINE (f78..136)
    # -----------------------------------------------------------------------
    me_lane = build_flat_strip_mesh("ME_FX_DD_AimLane", 0.72, 5.3, z=0.014)
    aim_lane = make_fx_obj(col_wall, "FX_DD_AimLane", me_lane, mat_aim)
    key_tr(aim_lane, 14, (0, -3.1, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(aim_lane, 19, (0, -3.1, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_lane, 64, (0, -3.1, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_lane, 68, (0, -3.1, 0), (0, 0, 0), (0.001, 0.001, 1))

    me_bar = build_flat_strip_mesh("ME_FX_DD_AimBar", HANDLE_HALF_X * 2.05, 0.32, z=0.015)
    aim_bar = make_fx_obj(col_wall, "FX_DD_AimSnapBar", me_bar, mat_aim)
    key_tr(aim_bar, 14, (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(aim_bar, 20, (0, WALL_Y, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_bar, 64, (0, WALL_Y, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_bar, 69, (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))

    # Upgrade 4B: Subtle weathered Manila street chalk slap line etched right where the Double-Dutch ropes hit!
    me_chalk = build_flat_strip_mesh("ME_FX_DD_ChalkSlapLine", HANDLE_HALF_X * 1.96, 0.24, z=0.013)
    chalk_line = make_fx_obj(col_wall, "FX_DD_ChalkSlapLine", me_chalk, mat_chalk)
    key_tr(chalk_line, 76,  (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(chalk_line, 79,  (0, WALL_Y, 0), (0, 0, 0), (1.04, 1.15, 1))
    key_tr(chalk_line, 84,  (0, WALL_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(chalk_line, END_FRAME, (0, WALL_Y, 0), (0, 0, 0), (1.00, 1.00, 1))

    # -----------------------------------------------------------------------
    # 2. UPGRADE 1: FLYING WOODEN HANDLES LAUNCH (f66..77) -> AIR-BRAKE -> SELF-TURNING CRANK (f78..136)!
    # -----------------------------------------------------------------------
    me_handle = build_turned_handle_mesh("ME_FX_DD_Handle")
    h_l = make_fx_obj(col_wall, "SM_FX_DD_Handle_L", me_handle, mat_handle, cast_shadow=True)
    h_r = make_fx_obj(col_wall, "SM_FX_DD_Handle_R", me_handle, mat_handle, cast_shadow=True)

    me_flight_sp = build_flight_spiral_mesh("ME_FX_DD_FlightSpiral", length=1.55, radius=0.13, turns=1.4, width=0.085)
    fl_l = make_fx_obj(col_wall, "FX_DD_FlightSpiral_L", me_flight_sp, mat_cyan)
    fl_r = make_fx_obj(col_wall, "FX_DD_FlightSpiral_R", me_flight_sp, mat_gold)

    me_brake = build_air_brake_ring_mesh("ME_FX_DD_AirBrakeRing", r_in=0.14, r_out=0.28)
    bk_l = make_fx_obj(col_wall, "FX_DD_AirBrakeRing_L", me_brake, mat_cyan)
    bk_r = make_fx_obj(col_wall, "FX_DD_AirBrakeRing_R", me_brake, mat_gold)

    me_arc_c = build_spin_arc_mesh("ME_FX_DD_HandleSpinArc_Cyan", radius=0.24, width=0.068, span_deg=235.0, plane='YZ')
    me_arc_g = build_spin_arc_mesh("ME_FX_DD_HandleSpinArc_Gold", radius=0.31, width=0.052, span_deg=210.0, plane='YZ')
    sp_lc = make_fx_obj(col_wall, "FX_DD_HandleSpin_L_Cyan", me_arc_c, mat_cyan)
    sp_lg = make_fx_obj(col_wall, "FX_DD_HandleSpin_L_Gold", me_arc_g, mat_gold)
    sp_rc = make_fx_obj(col_wall, "FX_DD_HandleSpin_R_Cyan", me_arc_c, mat_cyan)
    sp_rg = make_fx_obj(col_wall, "FX_DD_HandleSpin_R_Gold", me_arc_g, mat_gold)

    def eval_handle_pose(f, side):
        """
        Continuous physical trajectory straight out of Jumong's palms at f66!
          f1..65  : hidden (scale 0.001) while Jumong holds his personal jump rope
          f66..76 : ROCKETS forward from (+-0.34, -0.34, 0.44) -> (+-2.55, -5.80, 0.64),
                    spinning like twin boomerangs widening smoothly across the lane!
          f77..79 : Mid-air kinetic slam-brake with elastic overshoot pop!
          f80..136: Continuous brisk self-turning Double-Dutch crank circle!
        """
        if f <= 65:
            return Vector((side * 0.34, -0.34, 0.44)), (0.0, 0.0, 180.0 if side > 0 else 0.0), 0.001
        elif f <= 77:
            t = (f - 66) / 11.0
            ts = ease_out_cubic(t)
            # Arcing boomerang outward curve as both handles zip down the lane!
            x = lerp(side * 0.34, side * HANDLE_HALF_X, ts ** 0.82)
            y = lerp(-0.34, WALL_Y, t ** 0.92)
            z = lerp(0.44, HANDLE_CENTER_Z + CRANK_RADIUS, ts) + 0.24 * math.sin(t * math.pi)
            # Crisp end-over-end boomerang spin settling into exact inward ferrule orientation at f77!
            base_rz = 180.0 if side > 0 else 0.0
            spin_rz = base_rz + side * (1.0 - ts) * 720.0
            spin_ry = 18.0 * math.sin(t * math.pi * 2.0) * side
            sc = lerp(0.55, 1.0, smoothstep(t * 2.2)) * (1.0 + 0.22 * math.sin(clamp((t - 0.82) / 0.18) * math.pi))
            return Vector((x, y, z)), (0.0, spin_ry, spin_rz), sc
        else:
            ang = math.radians((f - 77) * ROPE_SPEED_DEG)
            # Gravity-weighted Double-Dutch wrist crank rhythm!
            ang_w = ang + 0.18 * math.cos(ang)
            cy = math.cos(ang_w) * CRANK_RADIUS
            cz = math.sin(ang_w) * CRANK_RADIUS
            brake_pop = 1.0 + 0.18 * math.sin(clamp((f - 77) / 3.5) * math.pi) if f <= 81 else 1.0
            pos = Vector((side * HANDLE_HALF_X, WALL_Y + cy, HANDLE_CENTER_Z + cz))
            ry = -16.0 * math.sin(ang_w) * side
            rz = (180.0 if side > 0 else 0.0) + 14.0 * math.cos(ang_w) * side
            rx = (f - 77) * ROPE_SPEED_DEG * 0.6 * side
            return pos, (rx, ry, rz), brake_pop

    def ferrule_tip_world(pos, rot_deg, scale):
        rot_m = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ').to_matrix()
        return pos + rot_m @ Vector((0.24 * scale, 0.0, 0.0))

    tip_r_by_f, tip_l_by_f = {}, {}
    for f in range(1, END_FRAME + 1):
        pl, rl, scl = eval_handle_pose(f, +1.0)
        pr, rr, scr = eval_handle_pose(f, -1.0)
        tip_l_by_f[f] = ferrule_tip_world(pl, rl, scl)
        tip_r_by_f[f] = ferrule_tip_world(pr, rr, scr)

        # Flight phase (f65..80) keyed every frame for razor-sharp boomerang launch!
        if f == 1 or (65 <= f <= 82) or (f > 82 and (f - 82) % 2 == 0) or f == END_FRAME:
            key_tr(h_l, f, pl, rl, (scl, scl, scl))
            key_tr(h_r, f, pr, rr, (scr, scr, scr))

            # Corkscrew flight trails directly behind flying handles (f66..79)!
            if f <= 65 or f >= 80:
                fsc = 0.001
            elif f <= 76:
                fsc = smoothstep((f - 65) / 2.5)
            else:
                fsc = max(0.001, 1.0 - (f - 76) / 3.5)
            fl_spin = (f - 66) * 42.0
            key_tr(fl_l, f, pl, (0,  fl_spin,  14), (fsc, fsc, fsc))
            key_tr(fl_r, f, pr, (0, -fl_spin, -14), (fsc, fsc, fsc))

            # Mid-Air Kinetic Brake Shock-Rings right at f77..84!
            if f <= 76 or f >= 85:
                bsc = 0.001
            else:
                bt = (f - 76) / 8.0
                bsc = lerp(0.55, 2.35, ease_out_cubic(bt)) * (1.0 - smoothstep((bt - 0.55) / 0.45))
            key_tr(bk_l, f, ( HANDLE_HALF_X, WALL_Y, HANDLE_CENTER_Z), ((f - 76) * 18,  10, 0), (1, max(0.001, bsc), max(0.001, bsc)))
            key_tr(bk_r, f, (-HANDLE_HALF_X, WALL_Y, HANDLE_CENTER_Z), (-(f - 76) * 18, -10, 0), (1, max(0.001, bsc), max(0.001, bsc)))

            # Spinning handle crank arcs (f77..136)!
            arc_sc = 0.001 if f <= 76 else (smoothstep((f - 76) / 2.5) if f <= 79 else 1.0)
            spin_a = (f - 77) * ROPE_SPEED_DEG * 1.15
            c_l = Vector(( HANDLE_HALF_X - 0.04, WALL_Y, HANDLE_CENTER_Z))
            c_r = Vector((-HANDLE_HALF_X + 0.04, WALL_Y, HANDLE_CENTER_Z))
            key_tr(sp_lc, f, c_l, ( spin_a,        14, 0), (1, arc_sc, arc_sc))
            key_tr(sp_lg, f, c_l, (-spin_a * 0.8 + 140, -14, 0), (1, arc_sc, arc_sc))
            key_tr(sp_rc, f, c_r, ( spin_a + 60,  -14, 0), (1, arc_sc, arc_sc))
            key_tr(sp_rg, f, c_r, (-spin_a * 0.8 + 200,  14, 0), (1, arc_sc, arc_sc))

    # -----------------------------------------------------------------------
    # 3. UPGRADE 2: HEAVY COUNTER-ROTATING DOUBLE-DUTCH ROPES + ASPHALT SLAP DUST/SPARKS!
    # -----------------------------------------------------------------------
    N_DD_BONES = 26
    arm_ra, mesh_ra = build_skinned_braided_rope(col_wall, "SM_FX_DD_Rope_A", "ARM_FX_DD_Rope_A", n_bones=N_DD_BONES, rest_len=4.6, radius=0.028, mat=mat_abaca)
    arm_rb, mesh_rb = build_skinned_braided_rope(col_wall, "SM_FX_DD_Rope_B", "ARM_FX_DD_Rope_B", n_bones=N_DD_BONES, rest_len=4.6, radius=0.026, mat=mat_abaca)

    # Rope A spins INWARD (+1 direction) & connects the flying handles right from f66!
    # Rope B counter-rotates OUTWARD (-1 direction, +90deg Egg-Beater offset!) splitting out at f72!
    for rope_arm, spin_dir, phase_deg, start_f in [
        (arm_ra, +1.0,  0.0, 66),
        (arm_rb, -1.0, 90.0, 72),
    ]:
        act_name = f"AN_{rope_arm.name}_DoubleDutch"
        old = bpy.data.actions.get(act_name)
        if old:
            bpy.data.actions.remove(old)
        act = bpy.data.actions.new(act_name)
        act.use_fake_user = True
        rope_arm.animation_data_create()
        rope_arm.animation_data.action = act

        for f in range(1, END_FRAME + 1):
            if f > 1 and f < start_f - 1:
                continue
            p0 = tip_r_by_f[f]
            p1 = tip_l_by_f[f]
            if f < start_f:
                vis = 0.001
            elif f <= 77:
                # FLIGHT STRETCH PHASE: living braided rope whips violently forward between flying handles!
                ft = (f - start_f) / max(1.0, 77.0 - start_f)
                vis = smoothstep(ft * 2.4)
            else:
                vis = 1.0

            pts = []
            if f <= 77:
                ft = clamp((f - start_f) / max(1.0, 77.0 - start_f))
                for k in range(N_DD_BONES + 1):
                    u = k / N_DD_BONES
                    base = p0.lerp(p1, u)
                    arch = math.sin(u * math.pi) ** 0.85
                    # Forward-bowing elastic whip snap wave as handles rocket down the lane!
                    fwd_bow = -0.52 * arch * math.sin(ft * math.pi * 0.85)
                    z_wave = (0.28 * math.sin(ft * math.pi * 2.0 + u * math.pi * 2.0) * spin_dir) * arch
                    p = base + Vector((0.0, fwd_bow, z_wave))
                    p.z = max(0.055, p.z)
                    pts.append(p)
            else:
                # TRUE COUNTER-ROTATING HEAVY DOUBLE-DUTCH EGG-BEATER PHYSICS!
                raw_th = math.radians((f - 77) * ROPE_SPEED_DEG) * spin_dir + math.radians(phase_deg)
                # Gravity whip-acceleration: rope whips faster downward into the asphalt slap!
                th = raw_th + 0.24 * math.cos(raw_th) * spin_dir
                for k in range(N_DD_BONES + 1):
                    u = k / N_DD_BONES
                    base = p0.lerp(p1, u)
                    arch = math.sin(u * math.pi) ** 0.84
                    # Travelling S-wave whip lag along the braided rope length!
                    travel_lag = 0.14 * math.sin(u * 2.0 * math.pi - raw_th * 1.4)
                    dy = (ROPE_ORBIT_RY * math.cos(th) + travel_lag) * arch
                    dz = (ROPE_ORBIT_RZ * math.sin(th) + 0.07 * math.sin(u * 3.0 * math.pi + raw_th)) * arch
                    p = base + Vector((0.0, dy, dz))
                    # Realistic ASPHALT SLAP FLATTENING when rope strikes the street!
                    if p.z < 0.075:
                        slap_t = clamp((0.075 - p.z) / 0.075)
                        p.z = lerp(p.z, 0.036, smoothstep(slap_t))
                    pts.append(p)

            pose_spline_rope_bones(rope_arm, pts, vis_scale=vis)
            if f == 1 or (start_f - 1 <= f <= 82) or (f > 82 and (f - 82) % 2 == 0) or f == END_FRAME:
                for pb in rope_arm.pose.bones:
                    pb.keyframe_insert("location", frame=f)
                    pb.keyframe_insert("rotation_quaternion", frame=f)
                    pb.keyframe_insert("scale", frame=f)
        set_bezier_handles(act)

    # Subtle trailing kinetic air-whip ribbons synced to BOTH counter-rotating ropes!
    bm_tr = bmesh.new()
    uv_l = bm_tr.loops.layers.uv.new("UVMap")
    segs_t = 36
    rings_t = []
    for i in range(segs_t + 1):
        u = i / segs_t
        x = (u - 0.5) * (HANDLE_HALF_X * 1.88)
        arch = math.sin(u * math.pi) ** 0.85
        z = ROPE_ORBIT_RZ * arch
        w = 0.12 * (0.25 + 0.75 * arch)
        v0 = bm_tr.verts.new(Vector((x, -w * 0.5, z - w * 0.45)))
        v1 = bm_tr.verts.new(Vector((x,  w * 0.5, z + w * 0.45)))
        rings_t.append((v0, v1, u))
    for i in range(segs_t):
        a0, a1, u0 = rings_t[i]; b0, b1, u1 = rings_t[i + 1]
        f_t = bm_tr.faces.new((a0, b0, b1, a1)); f_t.smooth = True
        f_t.loops[0][uv_l].uv = (u0, 0.0); f_t.loops[1][uv_l].uv = (u1, 0.0)
        f_t.loops[2][uv_l].uv = (u1, 1.0); f_t.loops[3][uv_l].uv = (u0, 1.0)
    me_dd_trail = bpy.data.meshes.new("ME_FX_DD_AirWhipTrail")
    bm_tr.to_mesh(me_dd_trail); bm_tr.free()
    tr_a = make_fx_obj(col_wall, "FX_DD_AirWhipTrail_Cyan", me_dd_trail, mat_trail_c)
    tr_b = make_fx_obj(col_wall, "FX_DD_AirWhipTrail_Gold", me_dd_trail, mat_trail_g)
    for trobj, s_dir, ph_deg in [(tr_a, +1.0, -18.0), (tr_b, -1.0, 108.0)]:
        key_tr(trobj, 76, (0, WALL_Y, HANDLE_CENTER_Z), (0, 0, 0), (0.001, 0.001, 0.001))
        for f in range(79, END_FRAME + 1, 2):
            ang_x = 90.0 - ((f - 77) * ROPE_SPEED_DEG * s_dir + ph_deg)
            key_tr(trobj, f, (0, WALL_Y, HANDLE_CENTER_Z), (ang_x, 0, 0), (1.0, 0.94, 0.94))

    # ASPHALT SLAP DUST PUFFS & GOLDEN FRICTION SPARKS on rhythmic street hits!
    me_puff = build_soft_puff_mesh("ME_FX_DD_DustPuff", radius=0.14)
    me_comic_sp = build_comic_spark_mesh("ME_FX_DD_SparkStar", size=0.078)
    rng_slap = random.Random(20288)
    slap_frames = [78, 89, 100, 111, 122, 133, 144, 155]
    for idx in range(6):
        px = lerp(-1.85, 1.85, idx / 5.0) + rng_slap.uniform(-0.18, 0.18)
        pf = make_fx_obj(col_wall, f"FX_DD_AsphaltSlapDust_{idx:02d}", me_puff, mat_dust)
        key_tr(pf, 1, (px, WALL_Y, 0.05), (0, 0, 0), (0.001, 0.001, 0.001))
        for sf in slap_frames:
            if sf + 8 > END_FRAME:
                continue
            sc = rng_slap.uniform(0.68, 1.05)
            dy_out = rng_slap.uniform(-0.35, 0.35)
            key_tr(pf, sf - 1, (px, WALL_Y, 0.04), (0, 0, idx * 55), (0.001, 0.001, 0.001))
            key_tr(pf, sf + 2, (px, WALL_Y + dy_out * 0.6, 0.13), (22, -16, idx * 55 + 30), (sc, sc, sc * 0.72))
            key_tr(pf, sf + 8, (px, WALL_Y + dy_out * 1.1, 0.22), (45, -30, idx * 55 + 65), (0.001, 0.001, 0.001))

    for k in range(6):
        px = lerp(-1.65, 1.65, k / 5.0) + rng_slap.uniform(-0.15, 0.15)
        sp = make_fx_obj(col_wall, f"FX_DD_AsphaltSlapSpark_{k:02d}", me_comic_sp, mat_spark_g if k % 2 == 0 else mat_spark_c)
        key_tr(sp, 1, (px, WALL_Y, 0.05), (0, 0, 0), (0.001, 0.001, 0.001))
        for sf in slap_frames:
            if sf + 6 > END_FRAME:
                continue
            vx = rng_slap.uniform(-0.22, 0.22)
            vy = rng_slap.uniform(-0.32, 0.32)
            vz = rng_slap.uniform(0.18, 0.38)
            key_tr(sp, sf - 1, (px, WALL_Y, 0.04), (0, 0, k * 45), (0.001, 0.001, 0.001))
            key_tr(sp, sf + 2, (px + vx * 0.6, WALL_Y + vy * 0.6, vz), (15, 25, k * 45 + 30), (0.72, 0.72, 0.72))
            key_tr(sp, sf + 6, (px + vx * 1.1, WALL_Y + vy * 1.1, 0.06), (35, 55, k * 45 + 60), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 4. UPGRADE 3B: SELF-CONTAINED FIGURE-8 BRAIDED ANKLE KNOT (ALL 12 KALYEAH KIDS!)
    # -----------------------------------------------------------------------
    t_arm = update_target_kid_path()

    root = bpy.data.objects.new("FX_Shared_TargetSnare_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.25
    col_tgt.objects.link(root)
    # Root tracks Jopay 1:1 even as she hobbles slowly forward out of the Double-Dutch wall (f116..164)!
    key_tr(root, 1,         (TARGET_X, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 76,        (TARGET_X, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 79,        (TARGET_X, WALL_Y + 0.14, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 86,        (TARGET_X, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, 116,       (TARGET_X, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(root, END_FRAME, (TARGET_X, HOBBLE_END_Y, 0.0), (0, 0, 0), (1, 1, 1))
    if root.animation_data and root.animation_data.action and hasattr(root.animation_data.action, "layers"):
        for layer in root.animation_data.action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "location":
                                for kp in fc.keyframe_points:
                                    if kp.co.x >= 116:
                                        kp.interpolation = 'LINEAR'

    # 32-Bone Continuous Self-Contained Figure-8 Criss-Cross Braided Ankle Knot (ZERO floating entry strand!)
    N_KNOT_BONES = 32
    arm_lasso, mesh_lasso = build_skinned_braided_rope(
        col_tgt, "SM_FX_Shared_RopeLasso", "ARM_FX_Shared_RopeLasso",
        n_bones=N_KNOT_BONES, rest_len=2.1, radius=0.017, mat=mat_abaca,
    )
    arm_lasso.parent = root

    act_l_name = "AN_Shared_Target_RopeLasso_Wrap"
    old_l = bpy.data.actions.get(act_l_name)
    if old_l:
        bpy.data.actions.remove(old_l)
    act_l = bpy.data.actions.new(act_l_name)
    act_l.use_fake_user = True
    arm_lasso.animation_data_create()
    arm_lasso.animation_data.action = act_l

    # Sample Jopay's ACTUAL live ankle positions in root-local space on every frame f76..END_FRAME!
    ankle_l_by_f, ankle_r_by_f = {}, {}
    for f in range(76, END_FRAME + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        if t_arm:
            inv_r = root.matrix_world.inverted()
            # Shin/ankle height = 5cm above foot bone head!
            fl_w = t_arm.matrix_world @ t_arm.pose.bones["foot_l"].head + Vector((0, 0, 0.055))
            fr_w = t_arm.matrix_world @ t_arm.pose.bones["foot_r"].head + Vector((0, 0, 0.055))
            ankle_l_by_f[f] = inv_r @ fl_w
            ankle_r_by_f[f] = inv_r @ fr_w
        else:
            ankle_l_by_f[f] = Vector((-0.08, 0.0, 0.13))
            ankle_r_by_f[f] = Vector(( 0.08, 0.0, 0.13))

    def eval_figure8_knot_pts(f):
        """
        100% Self-Contained Figure-8 Criss-Cross Braided Ankle Knot:
          u = 0.00..0.14 : Short lively knotted rope tail #1 springing playfully off the front center knot
          u = 0.14..0.50 : Snug 1.15-turn wrap around Ankle A -> tight center X-bridge crossover
          u = 0.50..0.86 : Center X-bridge crossover -> snug 1.15-turn wrap around Ankle B -> front knot
          u = 0.86..1.00 : Short lively knotted rope tail #2 springing off the opposite side of the front knot
        Tracks BOTH ankles live frame-by-frame -> stretches taut whenever the kid tugs or hops!
        """
        if f <= 76:
            cinch = 0.0
            vis = 0.001
            al = ankle_l_by_f.get(77, Vector((-0.08, 0.0, 0.13)))
            ar = ankle_r_by_f.get(77, Vector(( 0.08, 0.0, 0.13)))
        else:
            cinch = ease_out_cubic((f - 76) / 4.5) if f <= 80 else 1.0
            vis = smoothstep((f - 76) / 2.0) if f <= 78 else 1.0
            al = ankle_l_by_f[f]
            ar = ankle_r_by_f[f]

        mid = (al + ar) * 0.5
        # Direction from ankle A to ankle B in XY
        axis = (ar - al)
        axis.z = 0.0
        sep_d = max(0.11, axis.length)
        ax_u = axis.normalized() if axis.length > 1e-4 else Vector((1.0, 0.0, 0.0))
        fwd_u = Vector((-ax_u.y, ax_u.x, 0.0)).normalized()
        if fwd_u.y < 0.0:
            fwd_u = -fwd_u  # faces +Y toward Jumong / front of kid!

        # Snug individual-ankle loop radius expands wide on f77 whip-in then cinches TIGHT!
        r_loop = lerp(0.16, 0.068, cinch)
        phase = (f - 77) * 0.45
        bounce = math.sin(phase)

        knot_front = mid + fwd_u * (r_loop * 0.92) + Vector((0, 0, 0.015))
        pts = []
        for k in range(N_KNOT_BONES + 1):
            u = k / N_KNOT_BONES
            if u < 0.14:
                # Lively short curled rope tail #1 (17cm) springing off front-left of knot!
                s = 1.0 - (u / 0.14)  # 1 at tip -> 0 at knot_front
                ang = s * 1.1 * math.pi
                p = knot_front - ax_u * (0.03 + 0.14 * s) + fwd_u * (0.04 + 0.11 * math.sin(ang * 0.8)) + Vector((0, 0, 0.03 * s + 0.035 * math.sin(ang) + 0.018 * bounce * s))
            elif u <= 0.50:
                # Wrap snugly around Ankle L (al) starting from knot_front -> outer side -> back -> X-center!
                s = (u - 0.14) / 0.36
                # Smooth lemniscate/loop around al: th goes from 0 (front-inner) -> 2pi (back-inner X-cross)
                th = s * 2.0 * math.pi
                # Center smoothly blends from knot_front -> al loop -> mid X-bridge
                c_a = al + Vector((0, 0, lerp(0.03, -0.025, s)))
                p_loop = c_a + ax_u * (math.cos(th - 0.35) * r_loop) + fwd_u * (math.sin(th - 0.35) * r_loop)
                # Blend start cleanly into knot_front & end into center X-bridge
                if s < 0.18:
                    p = knot_front.lerp(p_loop, smoothstep(s / 0.18))
                elif s > 0.82:
                    p = p_loop.lerp(mid + Vector((0, 0, -0.01)), smoothstep((s - 0.82) / 0.18))
                else:
                    p = p_loop
            elif u <= 0.86:
                # Figure-8 opposite loop around Ankle R (ar): X-center -> outer side -> front knot!
                s = (u - 0.50) / 0.36
                th = -s * 2.0 * math.pi
                c_b = ar + Vector((0, 0, lerp(-0.02, 0.035, s)))
                p_loop = c_b - ax_u * (math.cos(th - 0.35) * r_loop) + fwd_u * (math.sin(th - 0.35) * r_loop)
                if s < 0.18:
                    p = (mid + Vector((0, 0, -0.01))).lerp(p_loop, smoothstep(s / 0.18))
                elif s > 0.82:
                    p = p_loop.lerp(knot_front + Vector((0, 0, 0.015)), smoothstep((s - 0.82) / 0.18))
                else:
                    p = p_loop
            else:
                # Lively short curled rope tail #2 (17cm) springing off front-right of knot!
                s = (u - 0.86) / 0.14
                ang = s * 1.15 * math.pi
                p = knot_front + Vector((0, 0, 0.015)) + ax_u * (0.03 + 0.15 * s) + fwd_u * (0.04 + 0.10 * math.sin(ang * 0.8)) + Vector((0, 0, 0.045 * s + 0.04 * math.sin(ang) - 0.018 * bounce * s))
            p.z = max(0.042, p.z)
            pts.append(p)
        return pts, vis

    for f in range(1, END_FRAME + 1):
        if f > 1 and f < 76:
            continue
        pts, vis = eval_figure8_knot_pts(f)
        pose_spline_rope_bones(arm_lasso, pts, vis_scale=vis)
        if f == 1 or (76 <= f <= 83) or (f > 83 and (f - 83) % 2 == 0) or f == END_FRAME:
            for pb in arm_lasso.pose.bones:
                pb.keyframe_insert("location", frame=f)
                pb.keyframe_insert("rotation_quaternion", frame=f)
                pb.keyframe_insert("scale", frame=f)
    set_bezier_handles(act_l)

    # 2 Glowing Cyan-Gold Elastic Tension Bands pulsing right across the center X-bridge between both ankles!
    me_tband = build_tension_band_mesh("ME_FX_Target_TensionBand", length=0.18, width=0.024)
    tb_c = make_fx_obj(col_tgt, "FX_Target_AnkleTension_Cyan", me_tband, mat_cyan, parent=root)
    tb_g = make_fx_obj(col_tgt, "FX_Target_AnkleTension_Gold", me_tband, mat_gold, parent=root)
    key_tr(tb_c, 76, (0, 0, 0.14), (0, 0, 0), (0.001, 0.001, 0.001))
    key_tr(tb_g, 76, (0, 0, 0.16), (0, 0, 0), (0.001, 0.001, 0.001))
    for f in range(78, END_FRAME + 1, 2):
        al, ar = ankle_l_by_f[f], ankle_r_by_f[f]
        mid = (al + ar) * 0.5
        sep = max(0.10, (ar - al).length)
        sx = sep / 0.16
        pulse = 1.0 + 0.35 * max(0.0, (sep - 0.15) * 8.0)
        rz = math.degrees(math.atan2(ar.y - al.y, ar.x - al.x))
        key_tr(tb_c, f, mid + Vector((0, 0.02,  0.015)), (12, 0, rz), (sx, 1.0, pulse))
        key_tr(tb_g, f, mid + Vector((0, 0.02, -0.015)), (-12, 0, rz), (sx, 1.0, pulse))

    # Clean Panel-D Ground Motion Swirl Arcs under tripping & hobbling tsinelas!
    me_swirl_c = build_spin_arc_mesh("ME_FX_Target_GroundSwirl_Cyan", radius=0.33, width=0.052, span_deg=210.0, plane='XY')
    me_swirl_g = build_spin_arc_mesh("ME_FX_Target_GroundSwirl_Gold", radius=0.25, width=0.038, span_deg=185.0, plane='XY')
    sw_c = make_fx_obj(col_tgt, "FX_Target_GroundSwirl_Cyan", me_swirl_c, mat_cyan, parent=root)
    sw_g = make_fx_obj(col_tgt, "FX_Target_GroundSwirl_Gold", me_swirl_g, mat_gold, parent=root)
    for sw, sp_dir, ph0 in [(sw_c, 1.0, 20.0), (sw_g, -1.25, 190.0)]:
        key_tr(sw, 76,  (0, 0, 0), (0, 0, ph0), (0.001, 0.001, 1))
        key_tr(sw, 80,  (0, 0, 0), (0, 0, ph0 + 45 * sp_dir), (1.12, 1.12, 1))
        key_tr(sw, 86,  (0, 0, 0), (0, 0, ph0 + 95 * sp_dir), (1.00, 1.00, 1))
        key_tr(sw, END_FRAME, (0, 0, 0), (0, 0, ph0 + 680 * sp_dir), (1.00, 1.00, 1))

    # Crisp Panel-D Comic 4-Point Snap Sparks around the Figure-8 knot on trip & hop tugs!
    rng = random.Random(20274)
    for k in range(10):
        th = (k / 10.0) * 2.0 * math.pi + rng.uniform(-0.2, 0.2)
        dist = rng.uniform(0.22, 0.42)
        zh = rng.uniform(0.14, 0.42)
        sp_mat = mat_spark_g if (k % 2 == 0) else mat_spark_c
        sp = make_fx_obj(col_tgt, f"FX_Target_ComicSpark_{k:02d}", me_comic_sp, sp_mat, parent=root)
        rz = math.degrees(th) + 90.0
        key_tr(sp, 76, (math.cos(th) * 0.12, math.sin(th) * 0.12, 0.16), (0, 0, rz), (0.001, 0.001, 0.001))
        key_tr(sp, 79, (math.cos(th) * dist, math.sin(th) * dist, zh), (0, 18, rz), (1.10, 1.10, 1.10))
        key_tr(sp, 85, (math.cos(th) * (dist + 0.14), math.sin(th) * (dist + 0.14), zh + 0.08), (0, 35, rz), (0.001, 0.001, 0.001))
        if k < 4:
            f_pop = 96 + k * 9
            key_tr(sp, f_pop - 1, (math.cos(th) * 0.16, math.sin(th) * 0.16, 0.18), (0, 0, rz), (0.001, 0.001, 0.001))
            key_tr(sp, f_pop + 2, (math.cos(th) * 0.28, math.sin(th) * 0.28, 0.26), (0, 15, rz), (0.76, 0.76, 0.76))
            key_tr(sp, f_pop + 7, (math.cos(th) * 0.36, math.sin(th) * 0.36, 0.32), (0, 30, rz), (0.001, 0.001, 0.001))

    # 4 Soft Fresnel Stumble Dust Puffs under tripping tsinelas
    for d in range(4):
        th = (d / 4.0) * 2.0 * math.pi + 0.4
        pf = make_fx_obj(col_tgt, f"FX_Target_TripDust_{d:02d}", me_puff, mat_dust, parent=root)
        key_tr(pf, 76, (math.cos(th) * 0.10, math.sin(th) * 0.10, 0.05), (0, 0, d * 90), (0.001, 0.001, 0.001))
        key_tr(pf, 81, (math.cos(th) * 0.34, math.sin(th) * 0.34, 0.14), (20, -14, d * 90 + 35), (0.85, 0.85, 0.72))
        key_tr(pf, 91, (math.cos(th) * 0.52, math.sin(th) * 0.52, 0.24), (42, -28, d * 90 + 75), (0.001, 0.001, 0.001))

    # -----------------------------------------------------------------------
    # 5. MESH CENSUS ASSERTIONS ON ALL 5 SOLID OPTION-D PROPS!
    # -----------------------------------------------------------------------
    for prop in [h_l, h_r, mesh_ra, mesh_rb, mesh_lasso]:
        tris, nm, fl, ls, dgf = mesh_census(prop)
        print(f"[CENSUS] {prop.name:24s}: tris={tris:4d}, nm={nm}, flipped={fl}, loose={ls}, degen={dgf}")
        assert (nm, fl, ls, dgf) == (0, 0, 0, 0), f"Mesh census failed on {prop.name}"

    # Extend camera target gracefully to follow Jopay hobbling forward across f116..164!
    cam_obj = bpy.data.objects.get("CAM_LuksongLubid_Showcase")
    tgt_obj = bpy.data.objects.get("EMPTY_CamTarget_Lubid")
    if cam_obj and tgt_obj:
        tgt_obj.location = Vector((-0.10, -3.25, 0.56))
        tgt_obj.keyframe_insert("location", frame=END_FRAME)
        cam_obj.location = Vector((2.65, 1.95, 2.05))
        cam_obj.keyframe_insert("location", frame=END_FRAME)

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = END_FRAME
    bpy.context.scene.frame_set(138)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
                    space.overlay.show_bones = False
                    space.region_3d.view_perspective = 'CAMERA'
    bpy.ops.wm.save_mainfile()
    print(f"[OPTION D MOVEMENT-AWARE COMPLETE] 1..{END_FRAME}f Showcase + Live Hobble Figure-8 Knot saved!")
    return {"handles": 2, "dd_ropes": 2, "knot_bones": N_KNOT_BONES, "end_frame": END_FRAME}


if __name__ == "__main__":
    run()
