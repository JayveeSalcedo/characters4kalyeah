"""
C02_Jumong — Skill 2: Jump Rope Snare (Luksong Lubid — McGinnis Spectral Wall inspired)
Complete Stylized VFX + Barangay Lane Stage + Dynamic Showcase Camera (Blender 5.3 EEVEE / AgX).

Timeline Sync (Frames 1..136 @ 30fps):
  f1..16   : Equip wooden jump-rope handles & flick braided cord ready
  f17..64  : Playful twirl HoldLoop + crisp Sky-Cyan Ground Lane Aim Indicator (6.0m lane + 5.8m snap bar)
  f65..77  : Double-Whip Crack! Blazing horizontal Sky-Cyan/Gold Travelling Snap-Wave zips from Y=-0.7 -> -5.8m
  f77..136 : BOOM! Luksong Lubid Snare Wall snaps 5.8m wide across the path:
               - Twin painted Fiesta Jump-Rope Stakes slam into asphalt (X = +-2.90m, Y = -5.80m)
               - Vibrating glowing Braided Hero Snare Rope + 2 Double-Dutch Spinning Sky-Cyan Wind Arcs!
               - Chalk impact cracks, Fresnel-feathered sunlit dust clouds, 24 snap sparks
               - Caught target witness wrapped in glowing sky-cyan ankle snare coils (slow/snare read!)
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

FPS = 30
WALL_Y = -5.80
WALL_HALF_W = 2.85     # 5.7m total barrier span across lane!
STAKE_TILT_DEG = 13.0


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


def make_ribbon_mat(name, col_rgb, core_rgb=(0.94, 0.99, 1.0), emit_strength=2.1, max_alpha=0.58):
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
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (620, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (320, 0)
    bsdf.inputs["Roughness"].default_value = 0.5
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord")
    uv.location = (-740, -100)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-540, -100)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Center bright core -> vivid sky-cyan edge across V
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.location = (-240, 200)
    ce = col_ramp.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (*col_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = col_ramp.color_ramp.elements.new(1.00); c2.color = (*col_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Taper along U (0 -> 1)
    ramp_u = nt.nodes.new("ShaderNodeValToRGB")
    ramp_u.location = (-260, -40)
    ue = ramp_u.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.10; ue[1].color = (1, 1, 1, 1)
    u2 = ramp_u.color_ramp.elements.new(0.90); u2.color = (1, 1, 1, 1)
    u3 = ramp_u.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ramp_u.inputs["Fac"])

    # Feathered cross-section across V
    ramp_v = nt.nodes.new("ShaderNodeValToRGB")
    ramp_v.location = (-260, -280)
    ve = ramp_v.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = ramp_v.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], ramp_v.inputs["Fac"])

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = 'MULTIPLY'
    mul1.location = (20, -140)
    nt.links.new(ramp_u.outputs["Color"], mul1.inputs[0])
    nt.links.new(ramp_v.outputs["Color"], mul1.inputs[1])

    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = 'MULTIPLY'
    mul2.location = (160, -180)
    mul2.inputs[1].default_value = max_alpha
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(mul2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_woven_veil_mat(name, col_cyan=(0.02, 0.72, 1.0), col_gold=(1.0, 0.60, 0.06), emit_strength=1.15, max_alpha=0.34):
    """
    Translucent Woven Luksong-Lubid Energy Barrier Veil (McGinnis Spectral Wall x Filipino Jump Rope!).
    Soft feathered edges on all 4 sides + crisp diagonal woven rope-lattice shimmer (ZERO harsh box!).
    """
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
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (460, 0)
    bsdf.inputs["Roughness"].default_value = 0.45
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    uv = nt.nodes.new("ShaderNodeTexCoord")
    uv.location = (-960, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-740, -140)
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Diagonal woven diamond rope lattice using two crossed Wave Textures in UV space
    m_a = nt.nodes.new("ShaderNodeMapping")
    m_a.location = (-740, 260)
    m_a.inputs["Scale"].default_value = (14.0, 4.0, 1.0)
    m_a.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(38.0))
    nt.links.new(uv.outputs["UV"], m_a.inputs["Vector"])
    w_a = nt.nodes.new("ShaderNodeTexWave")
    w_a.location = (-520, 260)
    w_a.wave_type = 'BANDS'
    w_a.inputs["Scale"].default_value = 2.6
    w_a.inputs["Distortion"].default_value = 0.6
    nt.links.new(m_a.outputs["Vector"], w_a.inputs["Vector"])

    m_b = nt.nodes.new("ShaderNodeMapping")
    m_b.location = (-740, 20)
    m_b.inputs["Scale"].default_value = (14.0, 4.0, 1.0)
    m_b.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-38.0))
    nt.links.new(uv.outputs["UV"], m_b.inputs["Vector"])
    w_b = nt.nodes.new("ShaderNodeTexWave")
    w_b.location = (-520, 20)
    w_b.wave_type = 'BANDS'
    w_b.inputs["Scale"].default_value = 2.6
    w_b.inputs["Distortion"].default_value = 0.6
    nt.links.new(m_b.outputs["Vector"], w_b.inputs["Vector"])

    lattice = nt.nodes.new("ShaderNodeMath")
    lattice.operation = 'MAXIMUM'
    lattice.location = (-280, 140)
    nt.links.new(w_a.outputs["Fac"], lattice.inputs[0])
    nt.links.new(w_b.outputs["Fac"], lattice.inputs[1])

    lat_ramp = nt.nodes.new("ShaderNodeValToRGB")
    lat_ramp.location = (-80, 220)
    le = lat_ramp.color_ramp.elements
    le[0].position = 0.55; le[0].color = (*col_cyan, 1.0)
    le[1].position = 0.94; le[1].color = (*col_gold, 1.0)
    nt.links.new(lattice.outputs["Value"], lat_ramp.inputs["Fac"])
    nt.links.new(lat_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(lat_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Horizontal fade at stakes (U)
    ramp_u = nt.nodes.new("ShaderNodeValToRGB")
    ramp_u.location = (-440, -180)
    ue = ramp_u.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.06; ue[1].color = (1, 1, 1, 1)
    u2 = ramp_u.color_ramp.elements.new(0.94); u2.color = (1, 1, 1, 1)
    u3 = ramp_u.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ramp_u.inputs["Fac"])

    # Vertical fade: brighter near ground + hero rope (V=0.65), silky feather to top (V=1.0)
    ramp_v = nt.nodes.new("ShaderNodeValToRGB")
    ramp_v.location = (-440, -400)
    ve = ramp_v.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.14; ve[1].color = (0.95, 0.95, 0.95, 1)
    v2 = ramp_v.color_ramp.elements.new(0.70); v2.color = (0.72, 0.72, 0.72, 1)
    v3 = ramp_v.color_ramp.elements.new(1.00); v3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], ramp_v.inputs["Fac"])

    # Modulate alpha by lattice lines so the veil reads as airy woven energy threads!
    lat_alpha = nt.nodes.new("ShaderNodeMapRange")
    lat_alpha.location = (-120, -40)
    lat_alpha.inputs["From Min"].default_value = 0.0
    lat_alpha.inputs["From Max"].default_value = 1.0
    lat_alpha.inputs["To Min"].default_value = 0.35
    lat_alpha.inputs["To Max"].default_value = 1.00
    nt.links.new(lattice.outputs["Value"], lat_alpha.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-120, -260)
    nt.links.new(ramp_u.outputs["Color"], m1.inputs[0])
    nt.links.new(ramp_v.outputs["Color"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (80, -200)
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(lat_alpha.outputs["Result"], m2.inputs[1])

    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.location = (260, -200)
    m3.inputs[1].default_value = max_alpha
    nt.links.new(m2.outputs["Value"], m3.inputs[0])
    nt.links.new(m3.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_wall_veil_mesh(name, span_x=5.65, height_z=0.86):
    """Graceful gently scalloped vertical Luksong Lubid Spectral Wall energy veil between the two stakes."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    cols = []
    for i in range(segs + 1):
        u = i / segs
        x = (u - 0.5) * span_x
        arch = math.sin(u * math.pi)
        z_top = height_z * (0.72 + 0.28 * arch)
        v0 = bm.verts.new(Vector((x, 0.0, 0.02)))
        v1 = bm.verts.new(Vector((x, 0.0, z_top)))
        cols.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = cols[i]
        b0, b1, u1 = cols[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_banderita_mesh(name, w=0.14, h=0.18):
    """Stylized Filipino Fiesta pennant triangle hanging playfully beneath the hero snare rope!"""
    bm = bmesh.new()
    v0 = bm.verts.new(Vector((-w * 0.5, 0.0, 0.0)))
    v1 = bm.verts.new(Vector(( w * 0.5, 0.0, 0.0)))
    v2 = bm.verts.new(Vector(( 0.0, -0.025, -h)))
    bm.faces.new((v0, v1, v2))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def make_soft_dust_mat(name, col_rgb=(0.91, 0.83, 0.69), max_alpha=0.36):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.96
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.35

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.location = (-440, -160)
    lw.inputs["Blend"].default_value = 0.45
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = 'SUBTRACT'
    inv.location = (-240, -160)
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = 'POWER'
    pw.location = (-80, -160)
    pw.inputs[1].default_value = 2.1
    nt.links.new(inv.outputs["Value"], pw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = 'MULTIPLY'
    mul.location = (70, -160)
    mul.inputs[1].default_value = max_alpha
    nt.links.new(pw.outputs["Value"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_mat(name, col_rgb, rough=0.82, emit_rgb=None, emit_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    if alpha < 0.99 and hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (380, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (100, 0)
    bsdf.inputs["Base Color"].default_value = (*col_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Emission Color" in bsdf.inputs:
        ec = emit_rgb if emit_rgb is not None else col_rgb
        bsdf.inputs["Emission Color"].default_value = (*ec, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_fx_obj(col, name, mesh, mat):
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if not obj.data.materials:
        obj.data.materials.append(mat)
    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = False
    return obj


def key_tr(obj, f, loc, rot_deg, scale):
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
    obj.scale = Vector(scale)
    obj.keyframe_insert("location", frame=f)
    obj.keyframe_insert("rotation_euler", frame=f)
    obj.keyframe_insert("scale", frame=f)


# ---------------------------------------------------------------------------
# Procedural Stylized VFX Meshes
# ---------------------------------------------------------------------------
def build_bow_arc_ribbon_mesh(name, span_x=5.70, bow_z=0.82, width=0.14):
    """Build a silky Double-Dutch spinning jump-rope energy ribbon arching smoothly across X=[-span/2..+span/2]!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 44
    rings = []
    for i in range(segs + 1):
        u = i / segs
        x = (u - 0.5) * span_x
        arch = math.sin(u * math.pi)
        z = bow_z * (arch ** 0.85)
        w = width * (0.35 + 0.65 * arch)
        v0 = bm.verts.new(Vector((x, -w * 0.45, z - w * 0.55)))
        v1 = bm.verts.new(Vector((x,  w * 0.45, z + w * 0.55)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_hero_snare_rope_mesh(name, span_x=5.65, radius=0.026):
    """Build a thick braided hero snare rope spanning the two stakes (with glowing rope energy shader + shape keys!)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_u = 16
    seg_v = 48
    rings = []
    for j in range(seg_v + 1):
        s = j / seg_v
        x = (s - 0.5) * span_x
        r = radius * (0.90 + 0.16 * math.sin(s * math.pi))
        ring = []
        for i in range(seg_u):
            th = (i / seg_u) * 2.0 * math.pi
            braid = 1.0 + 0.14 * math.sin(th * 3.0 + s * 64.0)
            ring.append(bm.verts.new(Vector((x, math.cos(th) * r * braid, math.sin(th) * r * braid))))
        rings.append((ring, s))
    for j in range(seg_v):
        r0, s0 = rings[j]
        r1, s1 = rings[j + 1]
        for i in range(seg_u):
            inext = (i + 1) % seg_u
            u0 = 0.02 + (i / seg_u) * 0.46
            u1 = 0.02 + ((i + 1) / seg_u) * 0.46
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, s0 * 4.0)
            f.loops[1][uv_layer].uv = (u1, s0 * 4.0)
            f.loops[2][uv_layer].uv = (u1, s1 * 4.0)
            f.loops[3][uv_layer].uv = (u0, s1 * 4.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_travel_wave_mesh(name, width_x=3.2, depth_y=0.85, height_z=0.38):
    """Build a sleek glowing forward-bowed Luksong Lubid travelling snap-wave chevron ribbon!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 32
    rings = []
    for i in range(segs + 1):
        u = i / segs
        s = (u - 0.5) * 2.0  # [-1..+1]
        x = s * width_x * 0.5
        # Forward-pointing parabolic wave crest along -Y!
        y = (s * s) * depth_y
        arch = max(0.0, 1.0 - s * s)
        z_top = 0.03 + height_z * (arch ** 0.7)
        v0 = bm.verts.new(Vector((x, y + 0.14, 0.015)))
        v1 = bm.verts.new(Vector((x, y - 0.04, z_top)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_flat_strip_mesh(name, size_x, size_y, z=0.012):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hx, hy = size_x * 0.5, size_y * 0.5
    v0 = bm.verts.new(Vector((-hx, -hy, z)))
    v1 = bm.verts.new(Vector(( hx, -hy, z)))
    v2 = bm.verts.new(Vector(( hx,  hy, z)))
    v3 = bm.verts.new(Vector((-hx,  hy, z)))
    f = bm.faces.new((v0, v1, v2, v3))
    f.loops[0][uv_layer].uv = (0.0, 0.0)
    f.loops[1][uv_layer].uv = (1.0, 0.0)
    f.loops[2][uv_layer].uv = (1.0, 1.0)
    f.loops[3][uv_layer].uv = (0.0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_ring_mesh(name, r_in=0.28, r_out=0.40, z=0.015):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 36
    ri, ro = [], []
    for i in range(segs):
        th = (i / segs) * 2.0 * math.pi
        ri.append(bm.verts.new(Vector((math.cos(th) * r_in, math.sin(th) * r_in, z))))
        ro.append(bm.verts.new(Vector((math.cos(th) * r_out, math.sin(th) * r_out, z))))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((ri[i], ro[i], ro[inext], ri[inext]))
        f.smooth = True
        f.loops[0][uv_layer].uv = (0.5, 0.0)
        f.loops[1][uv_layer].uv = (0.5, 1.0)
        f.loops[2][uv_layer].uv = (0.5, 1.0)
        f.loops[3][uv_layer].uv = (0.5, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_snare_coil_mesh(name, radius=0.28, height=0.22, turns=1.6, width=0.045):
    """Spiraling sky-cyan ankle-snare coil wrapping tightly around caught enemies!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 44
    rings = []
    for i in range(segs + 1):
        u = i / segs
        th = u * turns * 2.0 * math.pi
        z = u * height
        r = radius * (1.0 + 0.08 * math.sin(u * math.pi))
        v0 = bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z - width * 0.5)))
        v1 = bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z + width * 0.5)))
        rings.append((v0, v1, u))
    for i in range(segs):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_soft_puff_mesh(name, radius=0.18):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        lump = 1.0 + 0.10 * math.sin(v.co.x * 18.0 + v.co.y * 15.0) + 0.08 * math.cos(v.co.z * 20.0)
        v.co *= lump
        v.co.z *= 0.78
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_spark_mesh(name, length=0.14, width=0.022):
    bm = bmesh.new()
    v0 = bm.verts.new(Vector((0.0, -width * 0.5, 0.0)))
    v1 = bm.verts.new(Vector((0.0,  width * 0.5, 0.0)))
    v2 = bm.verts.new(Vector((0.0,  0.0, length)))
    v3 = bm.verts.new(Vector((0.0,  0.0, -length * 0.35)))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v1, v0, v3))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_target_witness_dummy(col):
    """Stylized translucent crimson practice-target mannequin standing at the snap line (shows snare catch!)."""
    mat_dummy = make_solid_mat("MAT_FX_SnaredWitness", (0.86, 0.24, 0.24), rough=0.55, emit_rgb=(0.95, 0.28, 0.24), emit_strength=0.32, alpha=0.82)
    bm = bmesh.new()
    # Simple readable stylized kid-height capsule + head silhouette (0.98m tall)
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.115, matrix=Matrix.Translation((0, 0, 0.85)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.11, radius2=0.14, depth=0.38, matrix=Matrix.Translation((0, 0, 0.52)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.052, radius2=0.068, depth=0.36, matrix=Matrix.Translation((-0.075, 0, 0.18)))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=16, radius1=0.052, radius2=0.068, depth=0.36, matrix=Matrix.Translation(( 0.075, 0, 0.18)))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("ME_Dummy_SnaredWitness")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Dummy_SnaredTarget_Ref", me)
    o.data.materials.append(mat_dummy)
    col.objects.link(o)
    # Stand right in the path at (X=0.55, Y=-5.80) -> gets jolted & snared when wall erupts at f77!
    key_tr(o, 1,   (0.55, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(o, 76,  (0.55, WALL_Y, 0.0), (0, 0, 0), (1, 1, 1))
    key_tr(o, 79,  (0.55, WALL_Y - 0.18, 0.12), (-16, 8, -10), (1, 1, 1))  # damage stagger hop!
    key_tr(o, 85,  (0.55, WALL_Y - 0.24, 0.0), (-5, 4, -6), (1, 1, 1))
    key_tr(o, 136, (0.55, WALL_Y - 0.24, 0.0), (-4, 3, -5), (1, 1, 1))
    return o


def build_vfx_and_stakes():
    col = clear_collection("COL_FX_LuksongLubid_Wall")

    # AgX-tuned VIVID Fiesta Sky-Cyan & Sunlit Marigold Gold (rich saturation, never blown out to flat white!)
    mat_cyan   = make_ribbon_mat("MAT_FX_Lubid_Cyan",   (0.01, 0.62, 1.00), (0.34, 0.94, 1.00), emit_strength=1.35, max_alpha=0.80)
    mat_gold   = make_ribbon_mat("MAT_FX_Lubid_Gold",   (1.00, 0.48, 0.02), (1.00, 0.82, 0.24), emit_strength=1.25, max_alpha=0.76)
    mat_aim    = make_ribbon_mat("MAT_FX_Lubid_Aim",    (0.02, 0.72, 1.00), (0.40, 0.94, 1.00), emit_strength=1.10, max_alpha=0.52)
    mat_chalk  = make_ribbon_mat("MAT_FX_Lubid_Chalk",  (0.10, 0.76, 0.96), (0.98, 0.92, 0.64), emit_strength=0.95, max_alpha=0.56)
    mat_veil   = make_woven_veil_mat("MAT_FX_Lubid_WallVeil", (0.02, 0.72, 1.00), (0.36, 0.94, 1.00), emit_strength=0.95, max_alpha=0.22)
    mat_dust   = make_soft_dust_mat("MAT_FX_Lubid_Dust", (0.91, 0.83, 0.69), max_alpha=0.34)
    mat_spark  = make_solid_mat("MAT_FX_Lubid_Spark",   (1.00, 0.64, 0.08), rough=0.3, emit_rgb=(1.00, 0.68, 0.10), emit_strength=2.2)
    mat_pen_c  = make_solid_mat("MAT_FX_Banderita_Cyan",  (0.04, 0.76, 1.00), rough=0.45, emit_rgb=(0.04, 0.76, 1.00), emit_strength=0.65, alpha=0.88)
    mat_pen_g  = make_solid_mat("MAT_FX_Banderita_Gold",  (1.00, 0.62, 0.06), rough=0.45, emit_rgb=(1.00, 0.62, 0.06), emit_strength=0.65, alpha=0.88)
    mat_pen_r  = make_solid_mat("MAT_FX_Banderita_Coral", (0.96, 0.24, 0.22), rough=0.45, emit_rgb=(0.96, 0.24, 0.22), emit_strength=0.65, alpha=0.88)
    mat_rope_base = bpy.data.materials.get("MAT_Prop_JumpRope")

    # 1. GROUND LANE AIM TELEGRAPH (f17..64 during Playful Twirl HoldLoop!)
    me_lane = build_flat_strip_mesh("ME_FX_Lubid_AimLane", 0.78, 5.4, z=0.014)
    aim_lane = make_fx_obj(col, "FX_Lubid_AimLane", me_lane, mat_aim)
    key_tr(aim_lane, 14, (0, -3.1, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(aim_lane, 19, (0, -3.1, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_lane, 64, (0, -3.1, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_lane, 68, (0, -3.1, 0), (0, 0, 0), (0.001, 0.001, 1))

    me_bar = build_flat_strip_mesh("ME_FX_Lubid_AimBar", 5.8, 0.38, z=0.016)
    aim_bar = make_fx_obj(col, "FX_Lubid_AimSnapBar", me_bar, mat_aim)
    key_tr(aim_bar, 14, (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(aim_bar, 20, (0, WALL_Y, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_bar, 40, (0, WALL_Y, 0), (0, 0, 0), (1.05, 1.15, 1))
    key_tr(aim_bar, 64, (0, WALL_Y, 0), (0, 0, 0), (1.0, 1.0, 1))
    key_tr(aim_bar, 69, (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))

    # Crisp end-post landing rings on aim telegraph showing exact stake drop spots!
    me_aim_ring = build_ring_mesh("ME_FX_Lubid_AimRing", r_in=0.22, r_out=0.34, z=0.017)
    for rname, rx in [("AimStakeRing_L", WALL_HALF_W), ("AimStakeRing_R", -WALL_HALF_W)]:
        ar = make_fx_obj(col, f"FX_{rname}", me_aim_ring, mat_gold)
        key_tr(ar, 14, (rx, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
        key_tr(ar, 20, (rx, WALL_Y, 0), (0, 0, 0), (1.0, 1.0, 1))
        key_tr(ar, 64, (rx, WALL_Y, 0), (0, 0, 140), (1.0, 1.0, 1))
        key_tr(ar, 69, (rx, WALL_Y, 0), (0, 0, 160), (0.001, 0.001, 1))

    # 2. TRAVELLING SNAP-WAVE PROJECTILE (f65..77 — vibrant cyan + gold energy jump-rope wave!)
    me_wave = build_travel_wave_mesh("ME_FX_Lubid_TravelWave", width_x=3.2, depth_y=0.82, height_z=0.40)
    wave_cyan = make_fx_obj(col, "FX_Lubid_TravelWave_Cyan", me_wave, mat_cyan)
    wave_gold = make_fx_obj(col, "FX_Lubid_TravelWave_Gold", me_wave, mat_gold)
    for wobj, z_off, sc_m in [(wave_cyan, 0.0, 1.0), (wave_gold, 0.10, 0.84)]:
        key_tr(wobj, 64, (0, -0.65, z_off), (0, 0, 0), (0.001, 0.001, 0.001))
        key_tr(wobj, 66, (0, -1.05, z_off), (0, 0, 0), (0.55 * sc_m, 0.78 * sc_m, 0.85 * sc_m))
        key_tr(wobj, 76, (0, WALL_Y + 0.15, z_off), (0, 0, 0), (1.75 * sc_m, 1.18 * sc_m, 1.18 * sc_m))
        key_tr(wobj, 79, (0, WALL_Y - 0.15, z_off), (0, 0, 0), (0.001, 0.001, 0.001))

    # 3. GROUND-SLAMMED PAINTED WOODEN SNARE STAKES (f77..136 — SLAM into asphalt at X = +-2.85m!)
    st_l = bpy.data.objects.get("SM_FX_SnareStake_L")
    st_r = bpy.data.objects.get("SM_FX_SnareStake_R")
    for st, sx, tilt in [(st_l, WALL_HALF_W, -STAKE_TILT_DEG), (st_r, -WALL_HALF_W, STAKE_TILT_DEG)]:
        if st is None:
            continue
        if st.animation_data:
            st.animation_data_clear()
        key_tr(st, 75,  (sx, WALL_Y, 1.45), (0, tilt * 1.4, 0), (0.001, 0.001, 0.001))
        key_tr(st, 77,  (sx, WALL_Y, 0.35), (0, tilt * 1.1, 0), (1.0, 1.0, 1.15))
        key_tr(st, 79,  (sx, WALL_Y, -0.05), (0, tilt, 0), (1.16, 1.16, 0.86))   # juicy slam squash!
        key_tr(st, 83,  (sx, WALL_Y, -0.03), (0, tilt * 0.95, 0), (1.0, 1.0, 1.0))
        key_tr(st, 136, (sx, WALL_Y, -0.03), (0, tilt * 0.95, 0), (1.0, 1.0, 1.0))

    # 4. HERO TAUT BRAIDED SNARE ROPE + WOVEN ENERGY VEIL + FIESTA BANDERITAS + DOUBLE-DUTCH ARCS!
    me_hrope = build_hero_snare_rope_mesh("ME_FX_SnareWall_HeroRope", span_x=WALL_HALF_W * 2.0, radius=0.028)
    hrope = make_fx_obj(col, "FX_SnareWall_HeroRope", me_hrope, mat_rope_base if mat_rope_base else mat_gold)
    key_tr(hrope, 76, (0, WALL_Y, 0.56), (0, 0, 0), (0.001, 0.001, 0.001))
    key_tr(hrope, 78, (0, WALL_Y, 0.62), (0, 0, 0), (1.0, 1.55, 1.55))
    for f in range(80, 137, 4):
        t = (f - 80) / 56.0
        vib = math.sin((f - 80) * 1.25) * (0.08 * (1.0 - t * 0.6) + 0.02)
        key_tr(hrope, f, (0, WALL_Y + vib, 0.58 + vib * 0.6), (vib * 180.0, 0, 0), (1.0, 1.05, 1.05))

    # Translucent Woven Luksong-Lubid Spectral Wall Veil (instant lane-block silhouette!)
    me_veil = build_wall_veil_mesh("ME_FX_SnareWall_WovenVeil", span_x=WALL_HALF_W * 1.98, height_z=0.92)
    veil = make_fx_obj(col, "FX_SnareWall_WovenVeil", me_veil, mat_veil)
    key_tr(veil, 76,  (0, WALL_Y, 0.0), (0, 0, 0), (1.0, 1.0, 0.001))
    key_tr(veil, 79,  (0, WALL_Y, 0.0), (0, 0, 0), (1.0, 1.0, 1.12))   # snaps upward from street!
    key_tr(veil, 84,  (0, WALL_Y, 0.0), (0, 0, 0), (1.0, 1.0, 1.00))
    key_tr(veil, 136, (0, WALL_Y, 0.0), (0, 0, 0), (1.0, 1.0, 1.00))

    # 9 Playful Filipino Fiesta Banderitas fluttering along the taut snare rope!
    me_pen = build_banderita_mesh("ME_FX_SnareWall_Banderita", w=0.18, h=0.22)
    pen_mats = [mat_pen_c, mat_pen_g, mat_pen_r]
    for p_idx in range(9):
        u = (p_idx + 1) / 10.0
        px = (u - 0.5) * (WALL_HALF_W * 1.88)
        pen = make_fx_obj(col, f"FX_SnareWall_Banderita_{p_idx:02d}", me_pen, pen_mats[p_idx % 3])
        key_tr(pen, 76, (px, WALL_Y, 0.56), (0, 0, 0), (0.001, 0.001, 0.001))
        for f in range(79, 137, 6):
            flut = 22.0 * math.sin((f - 79) * 0.42 + p_idx * 0.85)
            key_tr(pen, f, (px, WALL_Y, 0.57), (flut, 0, 0), (1.0, 1.0, 1.0))

    # Twin Vivid Counter-Spinning Double-Dutch Electric Sky-Cyan & Fiesta Gold Energy Arcs!
    me_arc_a = build_bow_arc_ribbon_mesh("ME_FX_DoubleDutch_ArcA", span_x=WALL_HALF_W * 2.0, bow_z=0.84, width=0.16)
    me_arc_b = build_bow_arc_ribbon_mesh("ME_FX_DoubleDutch_ArcB", span_x=WALL_HALF_W * 2.0, bow_z=0.70, width=0.13)
    arc_a = make_fx_obj(col, "FX_SnareWall_DoubleDutch_Cyan", me_arc_a, mat_cyan)
    arc_b = make_fx_obj(col, "FX_SnareWall_DoubleDutch_Gold", me_arc_b, mat_gold)
    for aobj, phase_deg, speed_deg in [(arc_a, 10.0, 22.0), (arc_b, 175.0, -19.0)]:
        key_tr(aobj, 76, (0, WALL_Y, 0.58), (phase_deg, 0, 0), (0.001, 0.001, 0.001))
        for f in range(78, 137, 3):
            ang = phase_deg + (f - 78) * speed_deg
            sc_pulse = 1.0 + 0.08 * math.sin((f - 78) * 0.35)
            key_tr(aobj, f, (0, WALL_Y, 0.58), (ang, 0, 0), (1.0, sc_pulse, sc_pulse))

    # Ground Danger-Zone Cyan-Gold Chalk Strip under the Snare Wall (f77..136!)
    me_zone = build_flat_strip_mesh("ME_FX_SnareWall_ZoneStrip", WALL_HALF_W * 2.15, 0.92, z=0.015)
    zone_strip = make_fx_obj(col, "FX_SnareWall_DangerZone", me_zone, mat_chalk)
    key_tr(zone_strip, 76,  (0, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
    key_tr(zone_strip, 79,  (0, WALL_Y, 0), (0, 0, 0), (1.05, 1.15, 1))
    key_tr(zone_strip, 85,  (0, WALL_Y, 0), (0, 0, 0), (1.00, 1.00, 1))
    key_tr(zone_strip, 136, (0, WALL_Y, 0), (0, 0, 0), (1.00, 1.00, 1))

    # 5. CHALK STAKE RINGS + SILKY FRESNEL DUST PUFFS + 24 GOLDEN SNAP SPARKS AT ERUPTION (f77!)
    me_ring = build_ring_mesh("ME_FX_Lubid_StakeRing", r_in=0.22, r_out=0.36)
    me_puff = build_soft_puff_mesh("ME_FX_Lubid_DustPuff", radius=0.19)
    me_spark = build_spark_mesh("ME_FX_Lubid_SnapSpark", length=0.16, width=0.024)
    rng = random.Random(20262)

    for sname, sx in [("StakeL", WALL_HALF_W), ("StakeR", -WALL_HALF_W)]:
        r = make_fx_obj(col, f"FX_ImpactRing_{sname}", me_ring, mat_chalk)
        key_tr(r, 76, (sx, WALL_Y, 0), (0, 0, 0), (0.001, 0.001, 1))
        key_tr(r, 79, (sx, WALL_Y, 0), (0, 0, 12), (1.15, 1.15, 1))
        key_tr(r, 88, (sx, WALL_Y, 0), (0, 0, 26), (2.25, 2.25, 1))
        key_tr(r, 96, (sx, WALL_Y, 0), (0, 0, 36), (0.001, 0.001, 1))

    # 14 Silky Sunlit Dust Puffs erupting cleanly along the entire 5.7m snap line!
    for idx in range(14):
        u = idx / 13.0
        px = (u - 0.5) * WALL_HALF_W * 2.05
        py = WALL_Y + rng.uniform(-0.22, 0.22)
        puff = make_fx_obj(col, f"FX_SnapDust_{idx:02d}", me_puff, mat_dust)
        sc = rng.uniform(0.75, 1.25)
        dy_out = rng.uniform(-0.42, 0.42)
        dz_out = rng.uniform(0.24, 0.52)
        key_tr(puff, 76, (px, py, 0.06), (0, 0, rng.uniform(0, 360)), (0.001, 0.001, 0.001))
        key_tr(puff, 80, (px, py + dy_out * 0.6, dz_out * 0.65), (25, -20, rng.uniform(0, 360)), (sc, sc, sc * 0.85))
        key_tr(puff, 89, (px, py + dy_out * 1.15, dz_out * 1.15), (55, -35, rng.uniform(0, 360)), (sc * 1.22, sc * 1.22, sc * 0.90))
        key_tr(puff, 98, (px, py + dy_out * 1.30, dz_out * 1.30), (80, -50, rng.uniform(0, 360)), (0.001, 0.001, 0.001))

    # 24 Bright Golden-Cyan Snap Sparks bursting up across the whole 5.7m rope snap!
    for k in range(24):
        u = k / 23.0
        px = (u - 0.5) * WALL_HALF_W * 1.95
        sp = make_fx_obj(col, f"FX_SnapSpark_{k:02d}", me_spark, mat_spark)
        vx = rng.uniform(-0.35, 0.35)
        vy = rng.uniform(-0.45, 0.45)
        vz = rng.uniform(0.65, 1.55)
        rot0 = (rng.uniform(-45, 45), rng.uniform(-45, 45), rng.uniform(0, 360))
        key_tr(sp, 76, (px, WALL_Y, 0.35), rot0, (0.001, 0.001, 0.001))
        key_tr(sp, 79, (px + vx * 0.4, WALL_Y + vy * 0.4, 0.35 + vz * 0.65), (rot0[0] + 60, rot0[1] + 50, rot0[2]), (1.2, 1.2, 1.3))
        key_tr(sp, 87, (px + vx * 1.0, WALL_Y + vy * 1.0, 0.35 + vz * 0.95), (rot0[0] + 150, rot0[1] + 120, rot0[2]), (0.85, 0.85, 0.95))
        key_tr(sp, 94, (px + vx * 1.3, WALL_Y + vy * 1.3, 0.15), (rot0[0] + 220, rot0[1] + 180, rot0[2]), (0.001, 0.001, 0.001))

    # 6. Target witness & shared target snare VFX are authored by build_luksong_lubid_target.py on a real KALYEAH kid!


def build_stage_and_camera():
    col = clear_collection("COL_Stage_LuksongLubid")

    # Sunlit Manila Barangay street lane (Z = 0.000m!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=10.5)
    me_gnd = bpy.data.meshes.new("ME_Stage_LubidStreet")
    bm.to_mesh(me_gnd)
    bm.free()
    gnd = bpy.data.objects.new("BG_Barangay_Lubid_Street", me_gnd)
    gnd.location = Vector((0.0, -3.4, 0.0))
    gnd.data.materials.append(make_solid_mat("MAT_Stage_LubidStreet", (0.34, 0.32, 0.30), rough=0.86))
    col.objects.link(gnd)

    # Subtle street curb border lines flanking the 6.2m Manila lane
    mat_curb = make_solid_mat("MAT_Stage_CurbLine", (0.88, 0.85, 0.78), rough=0.90, emit_strength=0.08, alpha=0.72)
    for cname, cloc, cdim in [
        ("Lane_Curb_L", ( 3.15, -3.4, 0.004), (0.08, 9.2, 0.002)),
        ("Lane_Curb_R", (-3.15, -3.4, 0.004), (0.08, 9.2, 0.002)),
    ]:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(cdim), verts=bm.verts)
        me = bpy.data.meshes.new(f"ME_{cname}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(cname, me)
        o.location = Vector(cloc)
        o.data.materials.append(mat_curb)
        if hasattr(o, "visible_shadow"):
            o.visible_shadow = False
        col.objects.link(o)

    # Golden Manila Afternoon 3-Point Lighting
    def add_light(name, ltype, loc, rot_deg, color, energy, size=2.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.color = color
        ld.energy = energy
        if ltype == 'AREA':
            ld.size = size
        elif ltype == 'SUN':
            ld.angle = math.radians(2.5)
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
        col.objects.link(lo)

    add_light("LGT_Key_ManilaSun",  'SUN',  ( 5.0, -4.0, 7.0), (46, 12, 34),  (1.00, 0.90, 0.76), 3.6)
    add_light("LGT_Fill_SkyBounce", 'AREA', (-4.2, -3.0, 3.6), (60,  0, -56), (0.68, 0.84, 1.00), 85.0, size=4.0)
    add_light("LGT_Rim_JumongCyan", 'AREA', ( 2.5,  2.2, 2.4), (66,  0, 148), (0.32, 0.88, 1.00), 90.0, size=3.0)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World_Barangay_Lubid")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.28, 0.36, 0.48, 1.0)
        bg.inputs["Strength"].default_value = 0.72

    # Dynamic Showcase Camera: starts close on Jumong's playful jump-rope twirl & cast,
    # then pulls gracefully up/back over Jumong's shoulder to reveal the ENTIRE 5.7m Double-Dutch Snare Wall!
    cam_data = bpy.data.cameras.new("CAM_LuksongLubid_Showcase")
    cam_data.lens = 32.0
    cam_obj = bpy.data.objects.new("CAM_LuksongLubid_Showcase", cam_data)
    col.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    tgt = bpy.data.objects.new("EMPTY_CamTarget_Lubid", None)
    col.objects.link(tgt)
    tr = cam_obj.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis = 'TRACK_NEGATIVE_Z'
    tr.up_axis = 'UP_Y'

    for f, tpos, cpos in [
        (  1, ( 0.00, -0.35, 0.54), ( 1.48, -1.78, 1.02)),
        ( 56, ( 0.00, -0.35, 0.54), ( 1.58, -1.82, 1.06)),
        ( 66, ( 0.00, -1.35, 0.56), ( 2.25,  0.65, 1.38)),
        ( 79, (-0.15, -3.55, 0.58), ( 2.95,  2.15, 2.25)),
        (136, (-0.15, -3.65, 0.58), ( 2.75,  2.05, 2.15)),
    ]:
        tgt.location = Vector(tpos)
        tgt.keyframe_insert("location", frame=f)
        cam_obj.location = Vector(cpos)
        cam_obj.keyframe_insert("location", frame=f)

    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(bpy.context.scene.view_settings, "view_transform"):
        bpy.context.scene.view_settings.view_transform = 'AgX'


def run():
    build_vfx_and_stakes()
    build_stage_and_camera()

    # Keep Showcase active on f1..136 and jump to f81 (Peak Double-Dutch Snare Wall eruption!)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 136
    bpy.context.scene.frame_set(81)

    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
                    space.overlay.show_bones = False
                    space.region_3d.view_perspective = 'CAMERA'

    bpy.ops.wm.save_mainfile()
    print("[LUKSONG LUBID VFX] Built Aim Track, Travelling Wave, 5.7m Double-Dutch Snare Wall, Caught Target Coils & Camera!")
    return {"frames": 136}


if __name__ == "__main__":
    run()
