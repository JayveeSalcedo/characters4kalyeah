"""
AAA Heroic Action Overhaul for C08 Karding's Ultimate: Seeker's Count (Tagu-Taguan).
Runs cleanly on C08_Karding_Ult_SeekersCount.blend in Blender 5.3!

User-Approved Creative Direction:
  1. NO BIG PROPS — Strips the giant hanging Parol Moon-Lantern, overhead star garland, dangling stars, and fairy sparkles.
  2. Heroic Dusk Action Palette — Deep Midnight Navy + Blazing Sunset-Orange/Gold + crisp Cyan-White radar accents!
  3. Hero Stomp & Action Crouch — Keeps the iconic eyes-covered 3-2-1 peek, then upgrades F094-F132 into an explosive
     high-knee Superhero Foot-Stomp slam (F100) kicking up stylized concrete dust puffs, radial kinetic speed-streaks,
     violent floral kumot cape-snap, and landing into a fierce chase-ready hunter crouch!
  4. Sleek 7-System Tactical Superhero VFX:
     - Segmented Midnight-Navy & Cyan Street-Radar Compass Base w/ sweeping 120-deg countdown wedge
     - Single punchy angled 3 -> 2 -> 1 impact numerals (one at a time, zero clutter!) + comic energy shards
     - 10 sculpted stylized Overwatch/Pixar concrete dust puffs + 12 radial ground speed-streaks on F100 stomp!
     - 3x razor-crisp Cyan-Navy Fresnel Recon Domes + dual-band Sunset-Orange & Cyan ground radar waves (F100/F146/F192)
     - 14 directional streaking energy sparks (zero fairy stars!)
     - High-contrast Blazing Sunset-Orange & Electric-Gold through-wall silhouettes w/ scrolling tactical scanlines
     - Snapping Cyan-Gold 4-corner Target-Lock Brackets framing a compact sleek Superhero Mask Lock Icon + narrow Recon Beam!

Blender 5.3 APIs used:
  - scene.render.engine = 'BLENDER_EEVEE'
  - scene.compositing_node_group + NodeGroupOutput + CompositorNodeGlare Type='Fog Glow'
  - mesh.set_sharp_from_angle(angle=...)
  - mat.surface_render_method = 'BLENDED'
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

ULT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Ult_SeekersCount.blend"
OUT_QA_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_ult_action_qa"

FPS = 30
FRAME_END = 270


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def snap_pop(t):
    """Crisp punchy comic-action pop (0 -> 1.32 -> 1.0) over t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    if t < 0.42:
        return smoothstep(t / 0.42) * 1.32
    return lerp(1.32, 1.0, smoothstep((t - 0.42) / 0.58))


# ---------------------------------------------------------------------------
# 1. Clean Manifold bmesh FX Generators (Mesh-Census Verified!)
# ---------------------------------------------------------------------------

def finalize_fx_mesh(name, bm, col, mat, smooth_deg=48.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(smooth_deg))
    ob = bpy.data.objects.new(name, me)
    if mat:
        ob.data.materials.append(mat)
    col.objects.link(ob)
    return ob


def build_dust_puff_mesh(name):
    """
    Single-shell smooth organic Overwatch/Pixar dust puff (ZERO internal overlapping bubble seams!).
    Uses subdiv-3 icosphere with gentle tri-frequency cloud-lobe displacement so Fresnel alpha is buttery smooth!
    """
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.11)
    for v in bm.verts:
        p = v.co
        # Smooth organic puffy billow lobes (still 100% closed single-shell manifold -> zero internal alpha overlap!)
        lobe = (1.0
                + 0.18 * math.sin(p.x * 26.0 + 0.5) * math.cos(p.y * 22.0)
                + 0.14 * math.sin(p.z * 28.0 - p.x * 16.0))
        v.co.x *= lobe * 1.18
        v.co.y *= lobe * 1.12
        v.co.z = (v.co.z * lobe * 0.78) + 0.03
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_speed_streak_mesh(name, length=0.55, width=0.036, height=0.018):
    """Razor-sleek tapered diamond-cross-section comic speed-streak / kinetic spark shard (along +Y)."""
    bm = bmesh.new()
    # 5 cross-section stations along Y: tip_back (0) -> shoulder (0.28) -> mid (0.62) -> tip_front (1.0)
    v_back = bm.verts.new((0.0, 0.0, 0.0))
    v_front = bm.verts.new((0.0, length, 0.0))
    stations = [
        (0.24, width * 0.95, height * 0.95),
        (0.58, width * 0.65, height * 0.70),
    ]
    rings = []
    for uy, w, h in stations:
        y = uy * length
        rings.append([
            bm.verts.new(( w, y,  0.0)),
            bm.verts.new(( 0.0, y,  h)),
            bm.verts.new((-w, y,  0.0)),
            bm.verts.new(( 0.0, y, -h)),
        ])
    for i in range(4):
        inext = (i + 1) % 4
        bm.faces.new((v_back, rings[0][inext], rings[0][i]))
        bm.faces.new((rings[0][i], rings[0][inext], rings[1][inext], rings[1][i]))
        bm.faces.new((rings[1][i], rings[1][inext], v_front))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(38.0))
    return me


def build_radar_compass_ticks_mesh(name, r_in=0.84, r_out=1.04, count=12):
    """12 crisp beveled tactical compass tick blocks ringing Karding's Street-Radar Seeker Base!"""
    bm = bmesh.new()
    for i in range(count):
        ang = 2.0 * math.pi * i / count
        is_cardinal = (i % 3 == 0)
        len_r = (r_out - r_in) * (1.35 if is_cardinal else 0.78)
        w = 0.036 if is_cardinal else 0.022
        r_mid = r_in + len_r * 0.5
        mat_t = Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation((r_mid, 0.0, 0.008)) @ Matrix.Diagonal((len_r, w, 0.012, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_t)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(35.0))
    return me


def build_target_lock_brackets_mesh(name, half_w=0.22, half_h=0.14, arm_len=0.068, thick=0.016):
    """4 sharp tactical L-shaped corner brackets framing the sleek Domino-Mask Lock Icon (XZ plane facing -Y)."""
    bm = bmesh.new()
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            # Horizontal bar of L
            hx = sx * (half_w - arm_len * 0.5)
            hz = sz * (half_h - thick * 0.5)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((hx, 0.0, hz)) @ Matrix.Diagonal((arm_len, thick, thick, 1.0)))
            # Vertical bar of L
            vx = sx * (half_w - thick * 0.5)
            vz = sz * (half_h - arm_len * 0.5)
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((vx, 0.0, vz)) @ Matrix.Diagonal((thick, thick, arm_len, 1.0)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(35.0))
    return me


def build_sleek_mask_lock_icon_mesh(name):
    """
    Sleek, sharp, angular Superhero Domino Mask Lock Emblem (ZERO dainty ribbons, ZERO fairy stars!):
    bold graphic comic-action silhouette that reads instantly inside the 4 Cyan Target-Lock Brackets!
    """
    import build_buwan_lantern_props as bp
    bm = bmesh.new()
    # Sharp heroic angular brow wings (Bat/Robin/Spider-Verse superhero mask silhouette!)
    right_half = [
        (0.000,  0.020),
        (0.048,  0.046),
        (0.118,  0.062),
        (0.155,  0.058),
        (0.142,  0.004),
        (0.105, -0.034),
        (0.056, -0.036),
        (0.022, -0.016),
        (0.000, -0.008),
    ]
    outer_pts = [Vector((x, 0.0, z)) for x, z in right_half]
    for x, z in reversed(right_half[1:-1]):
        outer_pts.append(Vector((-x, 0.0, z)))
    bp.add_tube_polyline(bm, outer_pts, 0.013, segs=8, closed_loop=True)

    # Sharp fierce angled eye slits (iconic heroic comic mask eyes!)
    for sx in (-1.0, 1.0):
        slit = [
            Vector((sx * 0.036, 0.0, -0.002)),
            Vector((sx * 0.072, 0.0,  0.024)),
            Vector((sx * 0.118, 0.0,  0.034)),
            Vector((sx * 0.096, 0.0,  0.000)),
            Vector((sx * 0.064, 0.0, -0.010)),
        ]
        bp.add_tube_polyline(bm, slit, 0.0085, segs=6, closed_loop=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(40.0))
    return me


def build_narrow_beam_mesh(name, r_bot=0.44, r_top=0.18, height=2.9):
    bm = bmesh.new()
    segs = 32
    rings = []
    for k in range(7):
        t = k / 6.0
        r = lerp(r_bot, r_top, t)
        z = t * height
        rings.append([bm.verts.new((math.cos(2.0 * math.pi * i / segs) * r,
                                    math.sin(2.0 * math.pi * i / segs) * r, z)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_scan_ring_mesh(name, radius=0.44, tube_r=0.012):
    import build_buwan_lantern_props as bp
    bm = bmesh.new()
    pts = [Vector((math.cos(2.0 * math.pi * i / 36) * radius,
                   math.sin(2.0 * math.pi * i / 36) * radius, 0.0)) for i in range(36)]
    bp.add_tube_polyline(bm, pts, tube_r, segs=8, closed_loop=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


# ---------------------------------------------------------------------------
# 2. Heroic Dusk Action Shaders (Midnight Navy + Sunset-Orange/Gold + Cyan-White!)
# ---------------------------------------------------------------------------

def make_dust_puff_mat(name):
    """Silky soft-feathered Overwatch/Pixar concrete dust puff via (1 - Facing)^1.6 edge-feathering!"""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Base Color"].default_value = (0.72, 0.74, 0.80, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.68, 0.34, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.45

    # Soft center-opaque, feather-soft outer edge (`(1 - Facing)^1.7`) -> zero hard potato outline!
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    pow_f = nt.nodes.new("ShaderNodeMath")
    pow_f.operation = "POWER"
    pow_f.inputs[1].default_value = 1.7

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
    nt.links.new(inv_f.outputs["Value"], pow_f.inputs[0])
    nt.links.new(pow_f.outputs["Value"], mul.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_emissive_fade_mat(name, rgb, emit_str=3.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*rgb, 1.0)
    emit.inputs["Strength"].default_value = emit_str
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 1.0
    nt.links.new(val_op.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_dual_radar_ground_mat(name):
    """
    Razor-sharp Heroic Dusk Dual-Band Ground Recon Wave:
    Deep Midnight-Navy wake -> Blazing Sunset-Orange inner band -> Crisp Electric Cyan-White leading scanner edge!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 3.8

    tc = nt.nodes.new("ShaderNodeTexCoord")
    vlen = nt.nodes.new("ShaderNodeVectorMath")
    vlen.operation = "LENGTH"

    # Crisp double-peak alpha profile (inner amber ring at 0.76 + razor cyan scanner edge at 0.94!)
    ramp_a = nt.nodes.new("ShaderNodeValToRGB")
    cra = ramp_a.color_ramp
    cra.interpolation = "LINEAR"
    cra.elements[0].position = 0.56
    cra.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = cra.elements.new(0.76)
    e1.color = (0.72, 0.72, 0.72, 1.0)
    e2 = cra.elements.new(0.84)
    e2.color = (0.28, 0.28, 0.28, 1.0)
    e3 = cra.elements.new(0.94)
    e3.color = (1.0, 1.0, 1.0, 1.0)
    cra.elements[4].position = 1.0
    cra.elements[4].color = (0.0, 0.0, 0.0, 1.0)

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    crc = ramp_c.color_ramp
    crc.elements[0].position = 0.60
    crc.elements[0].color = (0.04, 0.08, 0.34, 1.0)  # deep midnight navy wake
    c1 = crc.elements.new(0.77)
    c1.color = (1.0, 0.36, 0.02, 1.0)                # blazing sunset orange-gold band!
    crc.elements[2].position = 0.92
    crc.elements[2].color = (0.22, 0.92, 1.0, 1.0)   # crisp electric cyan-white scanner edge!

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], vlen.inputs[0])
    nt.links.new(vlen.outputs["Value"], ramp_a.inputs["Fac"])
    nt.links.new(vlen.outputs["Value"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], emit.inputs["Color"])
    nt.links.new(ramp_a.outputs["Color"], mul.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul.inputs[1])
    nt.links.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_heroic_scanline_silhouette_mat(name):
    """
    AAA Tactical Superhero Through-Wall Silhouette:
    Blazing Sunset-Orange core + Electric Honey-Gold razor Fresnel outline + subtle horizontal radar scanlines!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.44
    pow_r = nt.nodes.new("ShaderNodeMath")
    pow_r.operation = "POWER"
    pow_r.inputs[1].default_value = 1.65

    # Horizontal tactical radar scanline bands via Object Z sine wave!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul_z = nt.nodes.new("ShaderNodeMath")
    mul_z.operation = "MULTIPLY"
    mul_z.inputs[1].default_value = 115.0  # crisp fine tactical radar lines!
    sin_z = nt.nodes.new("ShaderNodeMath")
    sin_z.operation = "SINE"
    map_s = nt.nodes.new("ShaderNodeMapRange")
    map_s.inputs["From Min"].default_value = -1.0
    map_s.inputs["From Max"].default_value = 1.0
    map_s.inputs["To Min"].default_value = 0.72
    map_s.inputs["To Max"].default_value = 1.15

    # Color: blazing fiery sunset-orange inner -> electric amber-gold outer contour!
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs[6].default_value = (1.0, 0.22, 0.01, 1.0)   # intense sunset orange core!
    mix_c.inputs[7].default_value = (1.0, 0.72, 0.04, 1.0)   # electric gold razor contour!

    map_a = nt.nodes.new("ShaderNodeMapRange")
    map_a.inputs["To Min"].default_value = 0.56
    map_a.inputs["To Max"].default_value = 1.0

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    val_str = nt.nodes.new("ShaderNodeValue")
    val_str.name = "FX_Strength"
    val_str.outputs[0].default_value = 2.6

    mul_str = nt.nodes.new("ShaderNodeMath")
    mul_str.operation = "MULTIPLY"
    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], pow_r.inputs[0])
    nt.links.new(pow_r.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], emit.inputs["Color"])

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mul_z.inputs[0])
    nt.links.new(mul_z.outputs["Value"], sin_z.inputs[0])
    nt.links.new(sin_z.outputs["Value"], map_s.inputs["Value"])
    nt.links.new(val_str.outputs["Value"], mul_str.inputs[0])
    nt.links.new(map_s.outputs["Result"], mul_str.inputs[1])
    nt.links.new(mul_str.outputs["Value"], emit.inputs["Strength"])

    nt.links.new(pow_r.outputs["Value"], map_a.inputs["Value"])
    nt.links.new(map_a.outputs["Result"], mul_a.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_tactical_beam_mat(name):
    """Focused, sleek Golden-Amber & Cyan-tinted Target-Lock Column (crisp tactical spotlight, zero bulky fog cone!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.9

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    pow_e = nt.nodes.new("ShaderNodeMath")
    pow_e.operation = "POWER"
    pow_e.inputs[1].default_value = 2.4

    # Color shifts subtly from electric amber core -> crisp cyan-white outer shimmer!
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs[6].default_value = (0.28, 0.88, 1.0, 1.0)
    mix_c.inputs[7].default_value = (1.0, 0.48, 0.04, 1.0)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.0
    map_z.inputs["From Max"].default_value = 2.9
    ramp_z = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_z.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.18, 0.18, 0.18, 1.0)
    e1 = cr.elements.new(0.22)
    e1.color = (0.48, 0.48, 0.48, 1.0)
    cr.elements[2].position = 1.0
    cr.elements[2].color = (0.0, 0.0, 0.0, 1.0)

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
    nt.links.new(inv_f.outputs["Value"], pow_e.inputs[0])
    nt.links.new(pow_e.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], emit.inputs["Color"])

    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])
    nt.links.new(map_z.outputs["Result"], ramp_z.inputs["Fac"])
    nt.links.new(pow_e.outputs["Value"], mul1.inputs[0])
    nt.links.new(ramp_z.outputs["Color"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul2.inputs[1])
    nt.links.new(mul2.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# 3. Upgrade Karding's Animation: Eyes-Covered Peek -> HERO STOMP & ACTION CROUCH!
# ---------------------------------------------------------------------------

def upgrade_karding_hero_stomp_animation(k_arm):
    import build_karding_ult_seekers_count as base

    act = base.clear_all_pose_keys(k_arm, "AN_C08_Karding_Ult_SeekersCount_Showcase")

    k_mesh = bpy.data.objects["C08_Karding_LOD0"]
    sk_l = k_mesh.data.shape_keys.key_blocks.get("eyeBlinkLeft")
    sk_r = k_mesh.data.shape_keys.key_blocks.get("eyeBlinkRight")
    if k_mesh.data.shape_keys and k_mesh.data.shape_keys.animation_data:
        k_mesh.data.shape_keys.animation_data_clear()

    foot_l_rest = k_arm.data.bones["foot_l"].head_local.copy()
    foot_r_rest = k_arm.data.bones["foot_r"].head_local.copy()
    head_rest_inv = k_arm.data.bones["head"].matrix_local.inverted()
    mask_l_in_head = head_rest_inv @ Vector(( 0.044, -0.218, 0.818))
    mask_r_in_head = head_rest_inv @ Vector((-0.044, -0.218, 0.818))

    def pose_fingers(side, style, peek_crack=0.0, f=1):
        sgn = -1.0 if side == "l" else 1.0
        if style == "cover_eyes":
            for fn in ("index", "middle", "ring", "pinky"):
                ez = 0.0
                ex = 0.0
                if side == "r" and peek_crack > 0.01:
                    if fn == "index":
                        ez, ex = 16.0 * peek_crack, -8.0 * peek_crack
                    elif fn == "middle":
                        ez, ex = -16.0 * peek_crack, -6.0 * peek_crack
                base.set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * (14.0 + ex), 0.0, sgn * ez), f)
                base.set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * (22.0 + ex * 0.5), 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 14.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 6.0, 0.0, sgn * 8.0), f)
            base.set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 8.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 5.0, 0.0, 0.0), f)
        elif style == "hero_fist":
            # Tight determined superhero fist with cleanly tucked thumb!
            for fn in ("index", "middle", "ring", "pinky"):
                base.set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * 58.0, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * 74.0, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 46.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 6.0, 0.0, sgn * -2.0), f)
            base.set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 16.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 12.0, 0.0, 0.0), f)
        elif style == "tactical_claw":
            # Fierce open superhero action-crouch hand (tense forward reach!)
            for fn, c1, c2 in (("index", 24.0, 32.0), ("middle", 28.0, 36.0), ("ring", 34.0, 42.0), ("pinky", 40.0, 46.0)):
                base.set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * c1, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * c2, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 22.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 10.0, 0.0, sgn * 6.0), f)
            base.set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 14.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 8.0, 0.0, 0.0), f)
        else:
            for fn, c1, c2 in (("index", 16.0, 22.0), ("middle", 20.0, 26.0), ("ring", 24.0, 30.0), ("pinky", 28.0, 32.0)):
                base.set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * c1, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * c2, 0.0, 0.0), f)
                base.set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 14.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 6.0, 0.0, sgn * 4.0), f)
            base.set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 6.0, 0.0, 0.0), f)
            base.set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 4.0, 0.0, 0.0), f)

    pb_pelvis = k_arm.pose.bones["pelvis"]

    key_frames = sorted(set(list(range(1, FRAME_END + 1, 2)) + [
        1, 14, 20, 24, 34, 46, 48, 58, 70, 72, 78, 86, 92, 94, 96, 98, 99, 100, 101, 102, 104, 108, 114, 122, 146, 150, 192, 196, 236, 255, 270
    ]))

    for f in key_frames:
        t = (f - 1) / float(FPS)

        pelvis_dx = 0.0
        pelvis_dy = 0.0
        pelvis_dz = 0.0
        spine_pitch_fwd = 0.0
        spine_sway_x = 0.0
        spine_yaw = 0.0
        head_pitch_fwd = 0.0
        head_yaw = 0.0
        head_tilt = 0.0
        blink_l = 0.0
        blink_r = 0.0
        peek_crack = 0.0
        cape_billow = 0.0
        foot_l_off = Vector((0.0, 0.0, 0.0))
        foot_r_off = Vector((0.0, 0.0, 0.0))
        foot_r_pitch = 4.0

        if f <= 20:
            u = smoothstep((f - 1) / 19.0)
            pelvis_dz = lerp(0.0, -0.048, u)
            spine_pitch_fwd = lerp(5.0, 14.0, u)
            head_pitch_fwd = lerp(2.0, 8.0, u)
            cape_billow = 8.0 + 4.0 * math.sin(t * 4.0)

        elif f <= 93:
            # EYES-COVERED COUNTDOWN ("3..." F24, "2..." F48, "1..." F72 + CHEEKY PEEK F78-F93!)
            blink_l = 1.0
            blink_r = 1.0
            beat_bounce = 0.0
            for bf in (24, 48, 72):
                if bf - 2 <= f <= bf + 9:
                    bu = (f - (bf - 2)) / 11.0
                    beat_bounce += math.sin(bu * math.pi) * (-0.028)

            if f <= 46:
                u = smoothstep((f - 20) / 10.0)
                pelvis_dz = -0.048 + beat_bounce
                pelvis_dx = 0.018 * u
                spine_pitch_fwd = 15.0
                spine_sway_x = 6.5 * u
                spine_yaw = 8.0 * u
                head_pitch_fwd = 10.0
                head_tilt = 7.0 * u
                cape_billow = 10.0 + 4.0 * math.sin(t * 4.5)
            elif f <= 70:
                u = smoothstep((f - 46) / 10.0)
                pelvis_dz = -0.048 + beat_bounce
                pelvis_dx = lerp(0.018, -0.020, u)
                spine_pitch_fwd = 15.0
                spine_sway_x = lerp(6.5, -7.0, u)
                spine_yaw = lerp(8.0, -8.0, u)
                head_pitch_fwd = 10.0
                head_tilt = lerp(7.0, -7.5, u)
                cape_billow = 12.0 + 5.0 * math.sin(t * 5.0)
            else:
                # CHEEKY PEEK + WEIGHT SHIFT TO LEFT LEG PREPARING FOR HERO STOMP!
                u_c = smoothstep((f - 70) / 10.0)
                pelvis_dz = -0.048 + beat_bounce - 0.026 * smoothstep((f - 82) / 11.0)
                pelvis_dx = lerp(-0.020, 0.045, smoothstep((f - 80) / 13.0))  # shifts weight onto left foot!
                spine_pitch_fwd = lerp(15.0, 18.0, u_c)
                spine_sway_x = lerp(-7.0, 5.0, u_c)
                spine_yaw = lerp(-8.0, 10.0, u_c)
                head_pitch_fwd = 4.0
                head_tilt = 5.0
                peek_crack = smoothstep((f - 76) / 5.0)
                blink_r = 1.0 - smoothstep((f - 78) / 4.0)
                cape_billow = lerp(14.0, 24.0, u_c)

        elif f <= 99:
            # HIGH-KNEE SUPERHERO STOMP WINDUP (F94-F99)!
            u = smoothstep((f - 93) / 5.0)
            pelvis_dx = 0.055 * u
            pelvis_dz = lerp(-0.070, 0.020, u)  # rises sharply on planted left foot!
            spine_pitch_fwd = lerp(18.0, -6.0, u)  # chest coils up/back before slamming down!
            spine_yaw = lerp(10.0, -18.0, u)       # right hip & shoulder wind back!
            head_yaw = lerp(0.0, 16.0, u)          # eyes stay locked forward on target!
            head_pitch_fwd = 4.0
            # RIGHT KNEE & FOOT LIFT HIGH (+24cm!) ready to SMASH the concrete!
            foot_r_off = Vector((-0.04, -0.14 * u, 0.23 * u))
            foot_r_pitch = 22.0 * u
            cape_billow = lerp(24.0, 38.0, u)

        elif f <= 116:
            # F100 "HULI KA!" SUPERHERO FOOT-STOMP IMPACT -> EXPLOSIVE LOW ACTION CROUCH!
            if f <= 101:
                u_slam = smoothstep((f - 99) / 1.5)
                pelvis_dx = lerp(0.055, -0.025, u_slam)
                pelvis_dy = lerp(0.0, -0.085, u_slam)
                pelvis_dz = lerp(0.020, -0.135, u_slam)  # DEEP punchy superhero stomp crouch!
                spine_pitch_fwd = lerp(-6.0, 30.0, u_slam)
                spine_yaw = lerp(-18.0, 24.0, u_slam)    # right shoulder drives forward aggressively!
                head_yaw = lerp(16.0, -22.0, u_slam)     # fierce locked gaze straight ahead!
                head_pitch_fwd = lerp(4.0, -24.0, u_slam) # chin tucked, glaring up under cardboard mask!
                foot_r_off = Vector((-0.06, -0.18, lerp(0.23, 0.0, u_slam)))
                foot_l_off = Vector((0.04, 0.07, 0.0))
                cape_billow = lerp(38.0, 92.0, u_slam)   # VIOLENT SUPERHERO CAPE SHOCKWAVE SNAP!
            else:
                # 2-frame hold + crisp shockwave settle into low chase-ready hunter crouch!
                u_set = smoothstep((f - 101) / 15.0)
                pelvis_dx = lerp(-0.025, -0.015, u_set)
                pelvis_dy = lerp(-0.085, -0.065, u_set)
                pelvis_dz = lerp(-0.135, -0.095, u_set)
                spine_pitch_fwd = lerp(30.0, 22.0, u_set)
                spine_yaw = lerp(24.0, 18.0, u_set)
                head_yaw = lerp(-22.0, -16.0, u_set)
                head_pitch_fwd = lerp(-24.0, -16.0, u_set)
                foot_r_off = Vector((-0.06, -0.18, 0.0))
                foot_l_off = Vector((0.04, 0.07, 0.0))
                cape_billow = lerp(92.0, 36.0, u_set)

        elif f <= 234:
            # AGGRESSIVE CHASE-READY ACTION CROUCH (w/ subtle energetic pulse surges at F146 & F192!)
            pulse_kick = 0.0
            for pf in (146, 192):
                if pf <= f <= pf + 12:
                    pulse_kick += math.sin(((f - pf) / 12.0) * math.pi)
            pelvis_dx = -0.015
            pelvis_dy = -0.065
            pelvis_dz = -0.095 - 0.018 * pulse_kick + math.sin(t * 4.2) * 0.008
            spine_pitch_fwd = 22.0 + 4.0 * pulse_kick + math.sin(t * 4.2) * 1.5
            spine_yaw = 18.0
            head_yaw = -16.0
            head_pitch_fwd = -16.0
            foot_r_off = Vector((-0.06, -0.18, 0.0))
            foot_l_off = Vector((0.04, 0.07, 0.0))
            cape_billow = 26.0 + 34.0 * pulse_kick + math.sin(t * 6.0) * 7.0

        else:
            # CRISP RECOVERY TO COMBAT-READY IDLE (F235-F270)
            u_end = smoothstep((f - 234) / 30.0)
            pelvis_dx = lerp(-0.015, 0.0, u_end)
            pelvis_dy = lerp(-0.065, 0.0, u_end)
            pelvis_dz = lerp(-0.095, -0.016, u_end) + math.sin(t * 3.4) * 0.007
            spine_pitch_fwd = lerp(22.0, 5.0, u_end)
            spine_yaw = lerp(18.0, 0.0, u_end)
            head_yaw = lerp(-16.0, 0.0, u_end)
            head_pitch_fwd = lerp(-16.0, 2.0, u_end)
            foot_r_off = Vector((-0.06, -0.18, 0.0)).lerp(Vector((0.0, 0.0, 0.0)), u_end)
            foot_l_off = Vector((0.04, 0.07, 0.0)).lerp(Vector((0.0, 0.0, 0.0)), u_end)
            cape_billow = lerp(26.0, 9.0, u_end) + math.sin(t * 4.2) * 4.5

        pb_pelvis.location = Vector((-pelvis_dy, pelvis_dz, -pelvis_dx))
        pb_pelvis.keyframe_insert("location", frame=f)

        base.set_euler_q(k_arm, "pelvis",   (spine_sway_x * 0.25, spine_yaw * 0.35, -spine_pitch_fwd * 0.25), f)
        base.set_euler_q(k_arm, "spine_01", (spine_sway_x * 0.25, spine_yaw * 0.25, -spine_pitch_fwd * 0.25), f)
        base.set_euler_q(k_arm, "spine_02", (spine_sway_x * 0.25, spine_yaw * 0.20, -spine_pitch_fwd * 0.25), f)
        base.set_euler_q(k_arm, "spine_03", (spine_sway_x * 0.25, spine_yaw * 0.20, -spine_pitch_fwd * 0.25), f)
        base.set_euler_q(k_arm, "neck_01",  (head_tilt * 0.35, head_yaw * 0.40, -head_pitch_fwd * 0.35), f)
        base.set_euler_q(k_arm, "head",     (head_tilt * 0.65, head_yaw * 0.60, -head_pitch_fwd * 0.65), f)
        bpy.context.view_layer.update()

        if sk_l and sk_r:
            sk_l.value = blink_l
            sk_r.value = blink_r
            sk_l.keyframe_insert("value", frame=f)
            sk_r.keyframe_insert("value", frame=f)

        # Grounded / High-Knee Stomp 2-Bone Leg IK!
        foot_l_tgt = Vector(( 0.125, foot_l_rest.y - 0.015, foot_l_rest.z)) + foot_l_off
        foot_r_tgt = Vector((-0.125, foot_r_rest.y + 0.015, foot_r_rest.z)) + foot_r_off
        knee_l_pole = Vector(( 0.22, -0.48, 0.26))
        knee_r_pole = Vector((-0.24, -0.56, 0.34 + foot_r_off.z))

        base.solve_2bone_ik(k_arm, "thigh_l", "calf_l", foot_l_tgt, knee_l_pole)
        base.solve_2bone_ik(k_arm, "thigh_r", "calf_r", foot_r_tgt, knee_r_pole)
        base.set_euler_q(k_arm, "foot_l", (4.0, 0.0, 0.0), f)
        base.set_euler_q(k_arm, "foot_r", (foot_r_pitch, 0.0, 0.0), f)
        for bn in ("thigh_l", "calf_l", "thigh_r", "calf_r"):
            k_arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

        # Arms: Eyes-Covered Count -> High-Knee Coil -> Explosive Hero Stomp Drive -> Fierce Hunter Action Crouch!
        head_m = k_arm.pose.bones["head"].matrix.copy()
        eye_l_arm = head_m @ mask_l_in_head
        eye_r_arm = head_m @ mask_r_in_head

        w_cover_l = eye_l_arm + Vector(( 0.022, -0.016, -0.014))
        w_cover_r = eye_r_arm + Vector((-0.022 - 0.022 * peek_crack, -0.016 - 0.012 * peek_crack, -0.014 - 0.026 * peek_crack))
        w_idle_l = Vector(( 0.19, -0.15, 0.44 + pelvis_dz))
        w_idle_r = Vector((-0.19, -0.15, 0.44 + pelvis_dz))
        # Windup coil fists pulled tight into chest!
        w_coil_l = Vector(( 0.15, -0.22, 0.62 + pelvis_dz))
        w_coil_r = Vector((-0.15, -0.20, 0.64 + pelvis_dz))
        # Explosive Stomp Impact & Hunter Action Crouch:
        # Left fist driven sharp back-out for balance + Right arm thrust fiercely low-forward ready to sprint/strike!
        w_stomp_l = Vector(( 0.28,  0.04, 0.48 + pelvis_dz))
        w_stomp_r = Vector((-0.14, -0.34, 0.42 + pelvis_dz))
        # Hunter crouch ready pose (both arms athletic & aggressive, zero jazz-hands!)
        w_hunt_l  = Vector(( 0.24, -0.06, 0.46 + pelvis_dz))
        w_hunt_r  = Vector((-0.12, -0.32, 0.50 + pelvis_dz))

        elbow_l = Vector(( 0.28, -0.18, 0.50 + pelvis_dz))
        elbow_r = Vector((-0.28, -0.18, 0.50 + pelvis_dz))

        if f <= 24:
            u = smoothstep((f - 4) / 20.0)
            wl = w_idle_l.lerp(w_cover_l, u)
            wr = w_idle_r.lerp(w_cover_r, u)
            yl = Vector((0.0, -0.3, -1.0)).lerp(Vector((-0.20, 0.10, 0.97)), u)
            yr = Vector((0.0, -0.3, -1.0)).lerp(Vector(( 0.20, 0.10, 0.97)), u)
            pl = Vector((-1.0, 0.0, 0.0)).lerp(Vector((-0.25, 0.96, -0.10)), u)
            pr = Vector(( 1.0, 0.0, 0.0)).lerp(Vector(( 0.25, 0.96, -0.10)), u)
            f_style_l = "cover_eyes" if u > 0.4 else "idle"
            f_style_r = "cover_eyes" if u > 0.4 else "idle"
        elif f <= 93:
            wl = w_cover_l
            wr = w_cover_r
            yl = Vector((-0.20, 0.10, 0.97))
            yr = Vector(( 0.22 - 0.15 * peek_crack, 0.06, 0.96))
            pl = Vector((-0.22, 0.97, -0.08))
            pr = Vector(( 0.22, 0.97, -0.08))
            elbow_l = Vector(( 0.24, -0.26, 0.56 + pelvis_dz))
            elbow_r = Vector((-0.24, -0.26, 0.56 + pelvis_dz))
            f_style_l, f_style_r = "cover_eyes", "cover_eyes"
        elif f <= 99:
            u = smoothstep((f - 93) / 5.0)
            wl = w_cover_l.lerp(w_coil_l, u)
            wr = w_cover_r.lerp(w_coil_r, u)
            yl = Vector((-0.20, 0.10, 0.97)).lerp(Vector((-0.40, -0.60, 0.68)), u)
            yr = Vector(( 0.10, 0.06, 0.96)).lerp(Vector(( 0.40, -0.60, 0.68)), u)
            pl = Vector((-0.22, 0.97, -0.08)).lerp(Vector((-0.85, 0.45, -0.25)), u)
            pr = Vector(( 0.22, 0.97, -0.08)).lerp(Vector(( 0.85, 0.45, -0.25)), u)
            elbow_l = Vector(( 0.26, -0.02, 0.48 + pelvis_dz))
            elbow_r = Vector((-0.26, -0.02, 0.48 + pelvis_dz))
            f_style_l, f_style_r = "hero_fist", "hero_fist"
        elif f <= 116:
            if f <= 101:
                u = smoothstep((f - 99) / 1.5)
                wl = w_coil_l.lerp(w_stomp_l, u)
                wr = w_coil_r.lerp(w_stomp_r, u)
            else:
                u = smoothstep((f - 101) / 15.0)
                wl = w_stomp_l.lerp(w_hunt_l, u)
                wr = w_stomp_r.lerp(w_hunt_r, u)
            yl = Vector(( 0.58,  0.48, -0.66))
            yr = Vector(( 0.18, -0.92, -0.35))
            pl = Vector((-0.80, -0.20, -0.56))
            pr = Vector(( 0.45, -0.20, -0.87))
            elbow_l = Vector(( 0.34,  0.14, 0.54 + pelvis_dz))
            elbow_r = Vector((-0.30, -0.14, 0.48 + pelvis_dz))
            f_style_l, f_style_r = "hero_fist", "tactical_claw"
        elif f <= 234:
            wl = w_hunt_l + Vector((0.0, 0.0, math.sin(t * 4.2) * 0.010))
            wr = w_hunt_r + Vector((0.0, 0.0, math.cos(t * 4.2) * 0.010))
            yl = Vector(( 0.35, -0.15, -0.92))
            yr = Vector(( 0.18, -0.94, -0.26))
            pl = Vector((-0.92, 0.25, -0.28))
            pr = Vector(( 0.55, 0.15, -0.82))
            elbow_l = Vector(( 0.32,  0.08, 0.50 + pelvis_dz))
            elbow_r = Vector((-0.30, -0.14, 0.48 + pelvis_dz))
            f_style_l, f_style_r = "hero_fist", "tactical_claw"
        else:
            u = smoothstep((f - 234) / 30.0)
            wl = w_hunt_l.lerp(w_idle_l, u)
            wr = w_hunt_r.lerp(w_idle_r, u)
            yl = Vector(( 0.35, -0.15, -0.92)).lerp(Vector(( 0.15, -0.35, -0.92)), u)
            yr = Vector(( 0.18, -0.94, -0.26)).lerp(Vector((-0.15, -0.35, -0.92)), u)
            pl = Vector((-0.92, 0.25, -0.28)).lerp(Vector((-0.92, 0.25, 0.0)), u)
            pr = Vector(( 0.55, 0.15, -0.82)).lerp(Vector(( 0.92, 0.25, 0.0)), u)
            elbow_l = Vector(( 0.26, 0.02, 0.50 + pelvis_dz))
            elbow_r = Vector((-0.26, 0.02, 0.50 + pelvis_dz))
            f_style_l, f_style_r = "idle", "idle"

        base.solve_arm_and_wrist(k_arm, "l", wl, elbow_l, yl, pl)
        base.solve_arm_and_wrist(k_arm, "r", wr, elbow_r, yr, pr)
        for bn in ("upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r"):
            k_arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

        pose_fingers("l", f_style_l, 0.0, f)
        pose_fingers("r", f_style_r, peek_crack, f)

        # VIOLENT HEROIC CAPE SNAP & WIND FLUTTER!
        base.set_euler_q(k_arm, "cape_root", (cape_billow * 0.28, 0.0, 0.0), f)
        for strand, phase, flare_z in (
            ("cape_c",       0.0,  0.0),
            ("cape_mid_l",   0.5,  0.24),
            ("cape_mid_r",   0.7, -0.24),
            ("cape_outer_l", 1.0,  0.46),
            ("cape_outer_r", 1.2, -0.46),
        ):
            for seg in range(1, 5):
                wave = math.sin(t * 9.5 - seg * 0.90 + phase) * (5.0 + cape_billow * 0.18)
                lift = (cape_billow * (0.35 if seg == 1 else 0.20)) + wave
                flare = flare_z * cape_billow * (0.32 if seg <= 2 else 0.14)
                base.set_euler_q(k_arm, f"{strand}_{seg:02d}", (lift, 0.0, flare), f)

        pouch_swing = math.sin(t * 8.5) * (5.0 + cape_billow * 0.22)
        base.set_euler_q(k_arm, "pouch_swing", (pouch_swing, 0.0, pouch_swing * 0.5), f)

    base.slice_unity_actions(k_arm, act)
    return act


# ---------------------------------------------------------------------------
# 4. Overhaul VFX: Strip Big Props & Build Sleek 7-System Heroic Dusk Action VFX!
# ---------------------------------------------------------------------------

def overhaul_heroic_action_vfx():
    import build_karding_ult_seekers_count as base

    bpy.ops.wm.open_mainfile(filepath=ULT_BLEND)
    scene = bpy.context.scene
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    kik_arm = bpy.data.objects["C07_Kikay_Armature"]
    col_ult = bpy.data.collections["COL_Ult_SeekersCount"]
    col_reveal = bpy.data.collections["COL_Ult_MoonlightReveal"]

    # 1. STRIP ALL BIG/DAINTY PROPS (Moon-Lantern, Star Garland, Drop Stars, Fairy Star Motes, Curly Arrows, Old Bubble/Crests)!
    strip_keywords = (
        "BuwanLantern", "BuwanGarland", "BuwanDropStars", "LGT_Ult_MoonLanternGlow",
        "ChalkArrow_", "StarMote_", "SparkleStar4", "CountTwilightBubble",
        "ReconDome_", "ReconGround_", "MoonBaseRing", "MoonBeam_", "MaskCrest_", "MoonPool_",
        "DominoMaskCrest",
        # Idempotent cleanup of previous heroic-action pass FX:
        "RadarBaseRing", "RadarCompassTicks", "LGT_Ult_StompFlash",
        "StompDust_", "KineticStreak_", "HeroicReconDome_", "HeroicReconGround_",
        "LockBeam_", "TargetScanRing_", "MaskLockIcon_", "TargetBrackets_",
    )
    for ob in list(bpy.data.objects):
        if any(k in ob.name for k in strip_keywords):
            bpy.data.objects.remove(ob, do_unlink=True)

    # Keep SM_Prop_ChalkNum_3 / 2 / 1 and restyle them to blazing Heroic Dusk Sunset-Orange/Gold!
    m_chalk = bpy.data.materials.get("MAT_Ult_ChalkGlow")
    if m_chalk and m_chalk.use_nodes:
        bsdf = m_chalk.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (1.0, 0.54, 0.04, 1.0)
            bsdf.inputs["Emission Color"].default_value = (1.0, 0.48, 0.02, 1.0)
            bsdf.inputs["Emission Strength"].default_value = 3.6

    # Deepen Dusk Sky & Lighting slightly for rich Midnight-Navy vs Blazing Sunset-Orange heroic contrast!
    if scene.world and scene.world.use_nodes:
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.065, 0.095, 0.19, 1.0)  # deep heroic midnight-navy dusk!
            bg.inputs[1].default_value = 0.72

    # Add punchy orange-gold dynamic Stomp Flash light right at Karding's feet (flashes sharply on F100/F146/F192!)
    ld_stomp = bpy.data.lights.new("LGT_Ult_StompFlash", type="POINT")
    ld_stomp.color = (1.0, 0.56, 0.14)
    ld_stomp.energy = 0.0
    ld_stomp.shadow_soft_size = 0.35
    l_stomp = bpy.data.objects.new("LGT_Ult_StompFlash", ld_stomp)
    l_stomp.location = (-0.12, -0.22, 0.28)
    col_ult.objects.link(l_stomp)

    # 2. RE-ANIMATE KARDING WITH HERO STOMP & ACTION CROUCH!
    upgrade_karding_hero_stomp_animation(k_arm)

    # 3. SYSTEM 1 — SLEEK STREET-RADAR COMPASS BASE (Midnight-Navy + Cyan-White Ticks + Amber Sweep!)
    mat_base = make_dual_radar_ground_mat("MAT_Ult_HeroicBaseRing")
    base_ring = bpy.data.objects.new("FX_Ult_RadarBaseRing", base.create_ground_disk_mesh("ME_Ult_RadarBase", 1.0))
    base_ring.data.materials.append(mat_base)
    base_ring.location = (0.0, -0.06, 0.015)
    col_ult.objects.link(base_ring)
    v_base_op = mat_base.node_tree.nodes["FX_Opacity"].outputs[0]

    mat_ticks = make_emissive_fade_mat("MAT_Ult_RadarTicks", (0.24, 0.90, 1.0), emit_str=3.4)
    ticks_obj = bpy.data.objects.new("FX_Ult_RadarCompassTicks", build_radar_compass_ticks_mesh("ME_Ult_RadarTicks", 0.82, 1.02, 12))
    ticks_obj.data.materials.append(mat_ticks)
    ticks_obj.location = (0.0, -0.06, 0.018)
    col_ult.objects.link(ticks_obj)
    v_ticks_op = mat_ticks.node_tree.nodes["FX_Opacity"].outputs[0]

    for f in range(1, FRAME_END + 1):
        t = (f - 1) / float(FPS)
        if f < 10 or f > 246:
            sc, op, yaw = 0.0001, 0.0, 0.0
        elif f <= 22:
            u = smoothstep((f - 10) / 12.0)
            sc, op, yaw = lerp(0.35, 0.86, u), u * 0.92, u * 45.0
        elif f <= 98:
            # Snappy tactical radar tick rotation on 3 (F24), 2 (F48), 1 (F72)!
            step_rot = 45.0 + 30.0 * smoothstep((f - 24) / 6.0) + 30.0 * smoothstep((f - 48) / 6.0) + 30.0 * smoothstep((f - 72) / 6.0)
            pulse = 0.0
            for bf in (24, 48, 72):
                if bf <= f <= bf + 8:
                    pulse += math.sin(((f - bf) / 8.0) * math.pi) * 0.14
            sc, op, yaw = 0.86 + pulse, 0.88 + pulse * 0.6, step_rot
        elif f <= 230:
            # Stomp recoil expansion on F100/F146/F192!
            p_k = 0.0
            for pf in (100, 146, 192):
                if pf <= f <= pf + 12:
                    p_k += math.sin(((f - pf) / 12.0) * math.pi)
            sc, op = 1.02 + 0.24 * p_k, 0.72 + 0.28 * p_k
            yaw = 135.0 + (f - 98) * 1.4
        else:
            u = smoothstep((f - 230) / 16.0)
            sc, op, yaw = lerp(1.02, 0.45, u), lerp(0.72, 0.0, u), 135.0 + (f - 98) * 1.4

        base_ring.scale = (sc, sc, 1.0)
        base_ring.keyframe_insert("scale", frame=f)
        v_base_op.default_value = op
        v_base_op.keyframe_insert("default_value", frame=f)

        ticks_obj.scale = (sc, sc, 1.0)
        ticks_obj.rotation_euler = (0.0, 0.0, math.radians(yaw))
        ticks_obj.keyframe_insert("scale", frame=f)
        ticks_obj.keyframe_insert("rotation_euler", frame=f)
        v_ticks_op.default_value = op * 0.90
        v_ticks_op.keyframe_insert("default_value", frame=f)

        # Dynamic orange-gold Stomp Flash point light!
        flash = 0.0
        for pf, peak_e in ((100, 260.0), (146, 140.0), (192, 120.0)):
            if pf <= f <= pf + 14:
                flash += math.sin(((f - pf) / 14.0) * math.pi) * peak_e
        l_stomp.data.energy = flash
        l_stomp.data.keyframe_insert("energy", frame=f)

    # 4. SYSTEM 2 — SINGLE PUNCHY COMIC-IMPACT NUMERALS (3 -> 2 -> 1 ONE AT A TIME — ZERO CLUTTER!)
    num_beats = [
        ("SM_Prop_ChalkNum_3", 24, 46, Vector((-0.26, -0.14, 1.04)), -8.0),
        ("SM_Prop_ChalkNum_2", 48, 70, Vector(( 0.24, -0.14, 1.08)),  7.0),
        ("SM_Prop_ChalkNum_1", 72, 97, Vector(( 0.00, -0.16, 1.14)),  0.0),
    ]
    for cname, f_in, f_out, base_pos, tilt_y in num_beats:
        ob = bpy.data.objects[cname]
        if ob.animation_data:
            ob.animation_data_clear()
        for f in range(1, FRAME_END + 1):
            if f < f_in or f > f_out + 4:
                sc, dz = 0.0001, 0.0
            elif f <= f_in + 6:
                u = (f - f_in) / 6.0
                sc = snap_pop(u) * 0.95
                dz = lerp(-0.06, 0.0, smoothstep(u))
            elif f <= f_out:
                sc = 0.95
                dz = math.sin((f - f_in) * 0.35) * 0.010
            else:
                u = (f - f_out) / 4.0
                sc = lerp(1.18, 0.0001, smoothstep(u))
                dz = lerp(0.0, 0.12, smoothstep(u))
            ob.location = base_pos + Vector((0.0, 0.0, dz))
            ob.rotation_euler = (0.0, math.radians(tilt_y), math.radians(-18.0))
            ob.scale = (sc, sc, sc)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)

    # 5. SYSTEM 3 — HERO STOMP CONCRETE DUST BURST (10 Stylized Puffs!) + 12 RADIAL COMIC SPEED-STREAKS!
    dust_mesh = build_dust_puff_mesh("ME_Ult_StompDust")
    mat_dust = make_dust_puff_mat("MAT_Ult_StompDust")
    v_dust_op = mat_dust.node_tree.nodes["FX_Opacity"].outputs[0]

    stomp_origin = Vector((-0.10, -0.22, 0.04))
    dust_objs = []
    for i in range(10):
        ang = (2.0 * math.pi * i) / 10.0 + (0.18 if i % 2 else -0.10)
        ob = bpy.data.objects.new(f"FX_Ult_StompDust_{i:02d}", dust_mesh)
        ob.data.materials.append(mat_dust)
        col_ult.objects.link(ob)
        dust_objs.append((ob, ang, 0.85 + (i % 3) * 0.22))

    # Fast, crisp ground-stomp dust burst (F100-F113 -> dissipates cleanly before F114 so hero reveal stays razor-clear!)
    for f in range(1, FRAME_END + 1):
        if 100 <= f <= 113:
            u = (f - 100) / 13.0
            op = smoothstep(min(1.0, u / 0.15)) * (1.0 - smoothstep((u - 0.30) / 0.70)) * 0.85
            v_dust_op.default_value = op
            for idx, (ob, ang, sz) in enumerate(dust_objs):
                rad = lerp(0.14, 0.68, 1.0 - (1.0 - u) ** 2.2) * (0.88 + (idx % 3) * 0.12)
                z_lift = lerp(0.02, 0.18, u ** 0.85) * (0.85 + (idx % 2) * 0.28)
                sc = lerp(0.45, 1.05, smoothstep(u)) * sz
                ob.location = stomp_origin + Vector((math.cos(ang) * rad, math.sin(ang) * rad, z_lift))
                ob.rotation_euler = (u * 0.6, u * 0.4, ang + u * 0.5)
                ob.scale = (sc, sc, sc * 0.72)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)
        else:
            v_dust_op.default_value = 0.0
            for ob, _, _ in dust_objs:
                ob.scale = (0.0001, 0.0001, 0.0001)
                ob.keyframe_insert("scale", frame=f)
        v_dust_op.keyframe_insert("default_value", frame=f)

    # 14 Razor-Sleek Comic Impact Speed-Streaks & Kinetic Sparks shooting outward on F100/F146/F192!
    streak_mesh = build_speed_streak_mesh("ME_Ult_KineticStreak", length=0.52, width=0.015, height=0.009)
    mat_streak_gold = make_emissive_fade_mat("MAT_Ult_StreakGold", (1.0, 0.56, 0.04), emit_str=4.5)
    mat_streak_cyan = make_emissive_fade_mat("MAT_Ult_StreakCyan", (0.24, 0.92, 1.0), emit_str=4.5)

    streaks = []
    for i in range(14):
        ang = (2.0 * math.pi * i) / 14.0
        ob = bpy.data.objects.new(f"FX_Ult_KineticStreak_{i:02d}", streak_mesh)
        ob.data.materials.append(mat_streak_gold if i % 2 == 0 else mat_streak_cyan)
        col_ult.objects.link(ob)
        streaks.append((ob, ang, 0.08 + (i % 4) * 0.16))

    for f in range(1, FRAME_END + 1):
        active_pulse = None
        for pf in (100, 146, 192):
            if pf <= f <= pf + 16:
                active_pulse = (f - pf) / 16.0
                break
        for idx, (ob, ang, z_h) in enumerate(streaks):
            if active_pulse is not None:
                u = active_pulse
                rad = lerp(0.32, 3.60, 1.0 - (1.0 - u) ** 1.8) * (0.85 + (idx % 3) * 0.14)
                sc_len = lerp(1.35, 0.25, smoothstep(u)) * (1.0 if f < 130 else 0.72)
                sc_w = lerp(1.15, 0.10, smoothstep(u))
                ob.location = Vector((math.cos(ang) * rad, math.sin(ang) * rad, z_h + u * 0.38))
                ob.rotation_euler = (math.radians(8.0), 0.0, ang - math.pi * 0.5)
                ob.scale = (sc_w, sc_len, sc_w)
            else:
                ob.scale = (0.0001, 0.0001, 0.0001)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)

    # 6. SYSTEM 4 — 3x RAZOR-CRISP HEROIC DUSK RECON DOMES & DUAL-BAND RADAR GROUND WAVES (F100/F146/F192)!
    dome_mesh = base.create_hemisphere_dome_mesh("ME_Ult_HeroicReconDome", 1.0)
    gwave_mesh = base.create_ground_disk_mesh("ME_Ult_HeroicGroundWave", 1.0)
    pulse_starts = (100, 146, 192)

    for idx, pf in enumerate(pulse_starts):
        # Razor-sharp Cyan-White leading rim + Deep Midnight-Navy edge (`fresnel_pow=5.4`, crystal-clear `core_alpha=0.006`!)
        mat_d = base.make_fresnel_dome_mat(f"MAT_Ult_HeroicDome_{idx}", (0.28, 0.92, 1.0), (0.05, 0.12, 0.48),
                                           edge_alpha=0.92, core_alpha=0.006, emit_str=3.4, fresnel_pow=5.4)
        dome = bpy.data.objects.new(f"FX_Ult_HeroicReconDome_{idx}", dome_mesh)
        dome.data.materials.append(mat_d)
        dome.location = (-0.08, -0.18, 0.0)
        col_ult.objects.link(dome)
        v_dop = mat_d.node_tree.nodes["FX_Opacity"].outputs[0]

        mat_g = make_dual_radar_ground_mat(f"MAT_Ult_HeroicGround_{idx}")
        gw = bpy.data.objects.new(f"FX_Ult_HeroicReconGround_{idx}", gwave_mesh)
        gw.data.materials.append(mat_g)
        gw.location = (-0.08, -0.18, 0.020 + idx * 0.002)
        col_ult.objects.link(gw)
        v_gop = mat_g.node_tree.nodes["FX_Opacity"].outputs[0]

        dur = 34
        for f in range(1, FRAME_END + 1):
            if pf <= f <= pf + dur:
                u = (f - pf) / float(dur)
                r_now = lerp(0.55, 7.20, 1.0 - (1.0 - u) ** 2.15)
                fade = smoothstep(min(1.0, u / 0.08)) * (1.0 - smoothstep((u - 0.50) / 0.50))
                dome.scale = (r_now, r_now, r_now * 0.78)
                gw.scale = (r_now, r_now, 1.0)
                v_dop.default_value = fade * 0.95
                v_gop.default_value = fade * 0.98
            else:
                dome.scale = (0.0001, 0.0001, 0.0001)
                gw.scale = (0.0001, 0.0001, 0.0001)
                v_dop.default_value = 0.0
                v_gop.default_value = 0.0
            dome.keyframe_insert("scale", frame=f)
            gw.keyframe_insert("scale", frame=f)
            v_dop.keyframe_insert("default_value", frame=f)
            v_gop.keyframe_insert("default_value", frame=f)

    # 7. SYSTEMS 5, 6, 7 — UPGRADE THROUGH-WALL REVEAL (Sunset-Orange Scanline Silhouette + Snapping Cyan Target-Lock Brackets + Sleek Mask Emblem + Focused Lock Beam!)
    beam_mesh = build_narrow_beam_mesh("ME_Ult_HeroicLockBeam", r_bot=0.42, r_top=0.16, height=2.9)
    brackets_mesh = build_target_lock_brackets_mesh("ME_Ult_TargetLockBrackets")
    mask_icon_mesh = build_sleek_mask_lock_icon_mesh("ME_Ult_SleekMaskLock")
    scan_ring_mesh = build_scan_ring_mesh("ME_Ult_TargetScanRing", radius=0.42, tube_r=0.011)

    mat_bracket_cyan = make_emissive_fade_mat("MAT_Ult_BracketCyan", (0.22, 0.92, 1.0), emit_str=3.8)
    mat_mask_amber = make_emissive_fade_mat("MAT_Ult_MaskLockAmber", (1.0, 0.44, 0.02), emit_str=3.6)
    mat_ring_cyan = make_emissive_fade_mat("MAT_Ult_ScanRingCyan", (0.28, 0.92, 1.0), emit_str=3.6)

    for idx, (ename, e_arm, h1, h2, h3) in enumerate((
        ("Jumong", j_arm,   110, 156, 202),
        ("Kikay",  kik_arm, 114, 160, 206),
    )):
        # Upgrade existing skinned overlay mesh to our Heroic Dusk Sunset-Orange Scanline Silhouette!
        ov = bpy.data.objects[f"FX_Ult_MoonReveal_{ename}"]
        mat_sil = make_heroic_scanline_silhouette_mat(f"MAT_Ult_HeroicSil_{ename}")
        ov.data.materials.clear()
        ov.data.materials.append(mat_sil)
        ov.show_in_front = True
        v_sil_op = mat_sil.node_tree.nodes["FX_Opacity"].outputs[0]
        v_sil_str = mat_sil.node_tree.nodes["FX_Strength"].outputs[0]

        # Narrow focused Tactical Lock Beam
        mat_beam = make_tactical_beam_mat(f"MAT_Ult_TacticalBeam_{ename}")
        beam = bpy.data.objects.new(f"FX_Ult_LockBeam_{ename}", beam_mesh)
        beam.data.materials.append(mat_beam)
        beam.location = (e_arm.location.x, e_arm.location.y, 0.0)
        beam.show_in_front = True
        beam.visible_shadow = False
        col_reveal.objects.link(beam)
        v_beam_op = mat_beam.node_tree.nodes["FX_Opacity"].outputs[0]

        # Sleek Rising Tactical Scan Ring around caught enemy!
        sring = bpy.data.objects.new(f"FX_Ult_TargetScanRing_{ename}", scan_ring_mesh)
        sring.data.materials.append(mat_ring_cyan)
        sring.show_in_front = True
        sring.visible_shadow = False
        col_reveal.objects.link(sring)

        # Compact Sleek Superhero Mask Lock Icon + 4 Snapping Cyan Target-Lock Brackets!
        m_icon = bpy.data.objects.new(f"FX_Ult_MaskLockIcon_{ename}", mask_icon_mesh)
        m_icon.data.materials.append(mat_mask_amber)
        m_icon.show_in_front = True
        m_icon.visible_shadow = False
        col_reveal.objects.link(m_icon)

        brack = bpy.data.objects.new(f"FX_Ult_TargetBrackets_{ename}", brackets_mesh)
        brack.data.materials.append(mat_bracket_cyan)
        brack.show_in_front = True
        brack.visible_shadow = False
        col_reveal.objects.link(brack)

        yaw_face = math.radians(-16.0 if idx == 0 else 18.0)

        for f in range(1, FRAME_END + 1):
            t = (f - 1) / float(FPS)
            if f < h1 or f > 246:
                op, str_m = 0.0, 0.0
                b_sc, i_sc, br_sc, br_roll = 0.0001, 0.0001, 0.0001, 0.0
                sr_sc, sr_z = 0.0001, 0.10
            elif f <= 230:
                fi = smoothstep((f - h1) / 3.5)
                ping = 0.0
                for hf in (h1, h2, h3):
                    if hf <= f <= hf + 12:
                        ping += math.sin(((f - hf) / 12.0) * math.pi)
                op = fi * (0.92 + 0.08 * ping)
                str_m = 2.4 + 1.5 * ping
                b_sc = fi * (1.0 + 0.08 * ping)
                # Sleek Mask Icon snaps in crisply
                i_sc = snap_pop(min(1.0, (f - h1) / 7.0)) * (0.85 + 0.14 * ping)
                # 4 Cyan Brackets SLAM INWARD from 1.85x -> 1.0x with a 45-deg tactical lock twist!!
                u_lock = smoothstep(min(1.0, (f - h1) / 6.0))
                br_sc = lerp(1.85, 0.96, u_lock) * (1.0 + 0.15 * ping)
                br_roll = lerp(45.0, 0.0, u_lock)
                # Rising horizontal Cyan scan ring sweeping bottom -> top on every pulse!
                sr_u = ((f - h1) % 46) / 18.0
                if sr_u <= 1.0:
                    sr_z = lerp(0.06, 1.05, smoothstep(sr_u))
                    sr_sc = lerp(1.12, 0.85, smoothstep(sr_u))
                else:
                    sr_z = 0.06
                    sr_sc = 0.0001
            else:
                uo = smoothstep((f - 230) / 16.0)
                op = lerp(0.92, 0.0, uo)
                str_m = lerp(2.4, 0.0, uo)
                b_sc = lerp(1.0, 0.0001, uo)
                i_sc = lerp(0.85, 0.0001, uo)
                br_sc = lerp(0.96, 0.0001, uo)
                br_roll = uo * 35.0
                sr_sc, sr_z = 0.0001, 0.10

            v_sil_op.default_value = op
            v_sil_op.keyframe_insert("default_value", frame=f)
            v_sil_str.default_value = str_m
            v_sil_str.keyframe_insert("default_value", frame=f)

            v_beam_op.default_value = op * 0.58
            v_beam_op.keyframe_insert("default_value", frame=f)
            beam.scale = (b_sc, b_sc, 1.0)
            beam.keyframe_insert("scale", frame=f)

            sring.location = (e_arm.location.x, e_arm.location.y, sr_z)
            sring.scale = (sr_sc, sr_sc, 1.0)
            sring.keyframe_insert("location", frame=f)
            sring.keyframe_insert("scale", frame=f)

            hud_z = 1.20 + math.sin(t * 4.5 + idx) * 0.025
            m_icon.location = (e_arm.location.x, e_arm.location.y, hud_z)
            m_icon.rotation_euler = (0.0, 0.0, yaw_face)
            m_icon.scale = (i_sc, i_sc, i_sc)
            m_icon.keyframe_insert("location", frame=f)
            m_icon.keyframe_insert("rotation_euler", frame=f)
            m_icon.keyframe_insert("scale", frame=f)

            brack.location = (e_arm.location.x, e_arm.location.y, hud_z)
            brack.rotation_euler = (0.0, math.radians(br_roll), yaw_face)
            brack.scale = (br_sc, br_sc, br_sc)
            brack.keyframe_insert("location", frame=f)
            brack.keyframe_insert("rotation_euler", frame=f)
            brack.keyframe_insert("scale", frame=f)

    # 8. ENSURE CLEAN 2-VIEW-LAYER RENDERING (Exclude COL_Ult_MoonlightReveal during EEVEE render so Compositor draws cleanly once!)
    vl_main = scene.view_layers["ViewLayer"]
    vl_rev = scene.view_layers["VL_MoonlightReveal"]
    for lc in vl_main.layer_collection.children:
        lc.exclude = (lc.collection == col_reveal)
    for lc in vl_rev.layer_collection.children:
        lc.exclude = (lc.collection != col_reveal)

    # Tighten Camera Framing slightly now that giant overhead lantern is gone (pure sleek superhero action staging!)
    c_hero = bpy.data.objects["CAM_Ult_Hero"]
    c_hero.location = Vector((-0.95, -3.30, 1.18))
    c_hero.rotation_euler = (Vector((0.68, 0.42, 0.68)) - c_hero.location).to_track_quat("-Z", "Y").to_euler()
    c_hero.data.lens = 35.0

    c_wall = bpy.data.objects["CAM_Ult_ThroughWall"]
    c_wall.location = Vector((-0.60, -2.75, 1.15))
    c_wall.rotation_euler = (Vector((0.62, 0.85, 0.72)) - c_wall.location).to_track_quat("-Z", "Y").to_euler()

    c_close = bpy.data.objects["CAM_Ult_CountCloseup"]
    c_close.location = Vector((-0.55, -2.15, 0.86))
    c_close.rotation_euler = (Vector((0.02, -0.05, 0.72)) - c_close.location).to_track_quat("-Z", "Y").to_euler()
    c_close.data.lens = 42.0

    # 9. RENDER 6 MULTI-ANGLE QA SHOTS COVERING EVERY BEAT!
    os.makedirs(OUT_QA_DIR, exist_ok=True)
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("a01_f052_count_2.png",       c_close, 52),   # Count "2" — single punchy numeral, eyes covered, street radar base!
        ("a02_f086_cheeky_peek.png",   c_close, 86),   # Count "1" — fierce cheeky one-eyed peek!
        ("a03_f097_stomp_windup.png",  c_close, 97),   # High-knee Superhero Stomp windup!
        ("a04_f101_stomp_impact.png",  c_hero,  101),  # F101 "HULI KA!" STOMP IMPACT — dust burst + speed streaks + cape snap + dual-band radar launch!
        ("a05_f116_action_reveal.png", c_hero,  116),  # Heroic Action Crouch + BOTH hidden enemies blazing Sunset-Orange w/ snapping Cyan Target-Lock Brackets!
        ("a06_f118_wall_tactical.png", c_wall,  118),  # Tactical Through-Wall check — crisp scanline silhouettes, rising scan rings, focused beams & lock brackets!
    ]
    for fname, cam, frame in shots:
        scene.camera = cam
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(OUT_QA_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Re-enable COL_Ult_MoonlightReveal on ViewLayer so live interactive Material Preview shows X-Ray through walls cleanly!
    for lc in vl_main.layer_collection.children:
        if lc.collection == col_reveal:
            lc.exclude = False

    scene.camera = c_hero
    scene.frame_set(116)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=ULT_BLEND)
    print("HEROIC_ACTION_ULT_UPGRADED_AND_SAVED:", ULT_BLEND)


if __name__ == "__main__":
    overhaul_heroic_action_vfx()
