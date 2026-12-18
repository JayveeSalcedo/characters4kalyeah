"""
C02_Jumong — Skill 1: Sack Race Dash (Karera ng Sako)
Refined Stylized Valorant-Tailwind x Filipino Fiesta Sack-Race VFX + Barangay Chalk Track Stage & Lighting.
Blender 5.3 Data API + bmesh (EEVEE / AgX ready, zero shadow-casting boulders, zero opaque fog walls!).

FX Layers (synced 1:1 to Showcase Frames 1..152):
  1. Sleek Valorant-Style Sky-Cyan & White Aerodynamic Wind-Streak Ribbons (razor-clean tapered arcs!)
  2. Crisp Translucent Launch Gust Shock-Ring (quick 7-frame directional burst behind launch — never obscures!)
  3. Golden Palay Rice-Straw & Chaff Flakes (38 curved golden straw blades bursting on sack open, hops & bounces!)
  4. Silky Fresnel-Feathered Warm Sunlit Street Dust Puffs (soft cloud edge falloff, zero rock outlines, zero shadows!)
  5. Crisp Chalk + Sky-Cyan Ground Hop Rings & Barangay Fiesta Chalk Track Stage
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector, Euler

FPS = 30
MM = 0.001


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


def make_wind_streak_mat(name, col_rgb, core_rgb=(0.94, 0.99, 1.0), emit_strength=1.8, max_alpha=0.52):
    """Crisp translucent Valorant-style wind streak shader: bright tapered leading edge, silky feathered tail."""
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

    # Color gradient from bright airy core at leading tip (U~0.2) to crisp Jumong sky-cyan tail!
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.location = (-240, 200)
    ce = col_ramp.color_ramp.elements
    ce[0].position = 0.12; ce[0].color = (*core_rgb, 1.0)
    ce[1].position = 0.65; ce[1].color = (*col_rgb, 1.0)
    nt.links.new(sep.outputs["X"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Sharp-snappy front, long wispy fade along tail (U)
    ramp_u = nt.nodes.new("ShaderNodeValToRGB")
    ramp_u.location = (-260, -40)
    ue = ramp_u.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.18; ue[1].color = (1, 1, 1, 1)
    u2 = ramp_u.color_ramp.elements.new(0.62); u2.color = (0.45, 0.45, 0.45, 1)
    u3 = ramp_u.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ramp_u.inputs["Fac"])

    # Feathered thin cross-section across ribbon width (V)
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


def make_soft_dust_cloud_mat(name, col_rgb=(0.91, 0.83, 0.69), max_alpha=0.38):
    """
    Silky Pixar-stylized sunlit powdery dust cloud material!
    Uses Layer Weight (Facing) so silhouette rims feather softly to alpha=0 -> ZERO hard polygon rock edges!
    """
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


def make_matte_fx_mat(name, col_rgb, rough=0.88, emit_strength=0.12, alpha=1.0):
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
        bsdf.inputs["Emission Color"].default_value = (*col_rgb, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    bsdf.inputs["Alpha"].default_value = alpha
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_wind_ribbon_mesh(name, length=1.35, width=0.068, twist_deg=110.0, arc_rad=0.24, y_start=0.0):
    """Build a razor-sleek tapered curved Valorant wind-streak ribbon with soft U/V UVs."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 28
    rings = []
    for i in range(segs + 1):
        u = i / segs
        ang = math.radians(twist_deg) * u
        y = y_start + u * length
        env = math.sin(u * math.pi)
        x = math.sin(ang) * arc_rad * (0.28 + 0.72 * env)
        z = math.cos(ang) * arc_rad * 0.42 * env
        w = width * (env ** 0.65)
        side = Vector((math.cos(ang * 0.65), 0.0, math.sin(ang * 0.65))).normalized() * (w * 0.5)
        v0 = bm.verts.new(Vector((x, y, z)) - side)
        v1 = bm.verts.new(Vector((x, y, z)) + side)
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


def create_gust_ring_mesh(name, r_front=0.22, r_back=0.38, length=0.26):
    """Compact sleek Valorant launch shock-ring (short translucent collar, never an opaque cone wall!)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_u = 36
    seg_v = 8
    rings = []
    for j in range(seg_v + 1):
        v = j / seg_v
        y = v * length
        r = r_front + (r_back - r_front) * (v ** 0.8)
        ring = []
        for i in range(seg_u):
            th = (i / seg_u) * 2.0 * math.pi
            flute = 1.0 + 0.06 * math.sin(th * 6.0)
            ring.append(bm.verts.new(Vector((math.cos(th) * r * flute, y, math.sin(th) * r * flute))))
        rings.append((ring, v))

    for j in range(seg_v):
        r0, v0 = rings[j]
        r1, v1 = rings[j + 1]
        for i in range(seg_u):
            inext = (i + 1) % seg_u
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            # Map axial progress v -> UV.y so BOTH front and back rims feather softly to alpha=0!
            f.loops[0][uv_layer].uv = (0.35, v0)
            f.loops[1][uv_layer].uv = (0.35, v0)
            f.loops[2][uv_layer].uv = (0.35, v1)
            f.loops[3][uv_layer].uv = (0.35, v1)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def create_chalk_ring_mesh(name, r_inner=0.24, r_outer=0.33):
    """Crisp thin white-chalk ground hop ring with feathered inner/outer edges."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 40
    ring_in, ring_out = [], []
    for i in range(segs):
        th = (i / segs) * 2.0 * math.pi
        wobble = 1.0 + 0.04 * math.sin(th * 7.0)
        ring_in.append(bm.verts.new(Vector((math.cos(th) * r_inner * wobble, math.sin(th) * r_inner * wobble, 0.010))))
        ring_out.append(bm.verts.new(Vector((math.cos(th) * r_outer * wobble, math.sin(th) * r_outer * wobble, 0.010))))
    for i in range(segs):
        inext = (i + 1) % segs
        f = bm.faces.new((ring_in[i], ring_out[i], ring_out[inext], ring_in[inext]))
        f.smooth = True
        f.loops[0][uv_layer].uv = (0.35, 0.0)
        f.loops[1][uv_layer].uv = (0.35, 1.0)
        f.loops[2][uv_layer].uv = (0.35, 1.0)
        f.loops[3][uv_layer].uv = (0.35, 0.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def create_straw_blade_mesh(name, length=0.11, width=0.015):
    """Crisp slightly arched golden palay rice-straw stalk."""
    bm = bmesh.new()
    pts = [
        (-length * 0.50, 0.0, 0.000, width * 0.25),
        (-length * 0.18, 0.0, 0.009, width * 0.55),
        ( length * 0.18, 0.0, 0.011, width * 0.50),
        ( length * 0.50, 0.0, 0.002, width * 0.18),
    ]
    rows = []
    for x, y, z, hw in pts:
        rows.append((bm.verts.new(Vector((x, y - hw, z))), bm.verts.new(Vector((x, y + hw, z)))))
    for i in range(len(rows) - 1):
        f = bm.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def create_soft_cloud_puff_mesh(name, radius=0.14):
    """High-smoothness rounded cloud puff (subdiv 3 -> silky smooth Fresnel falloff, zero faceted rock edges!)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    for v in bm.verts:
        co = v.co
        lump = 1.0 + 0.10 * math.sin(co.x * 20.0 + co.y * 16.0) + 0.08 * math.cos(co.z * 22.0)
        v.co *= lump
        v.co.z *= 0.78
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def make_fx_obj(col, name, mesh, mat):
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if not obj.data.materials:
        obj.data.materials.append(mat)
    # CRITICAL: VFX must NEVER cast opaque shadow silhouettes onto the street or Jumong!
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


def animate_burst_events(col, mat_cyan, mat_white, mat_gust, mat_straw, mat_dust, mat_chalk):
    """Build & keyframe sleek directional wind streaks, quick gust rings, golden palay straw & soft dust clouds."""
    me_rib_a = create_wind_ribbon_mesh("ME_FX_SackWindRibbon_A", length=1.35, width=0.072, twist_deg=115.0, arc_rad=0.25)
    me_rib_b = create_wind_ribbon_mesh("ME_FX_SackWindRibbon_B", length=1.15, width=0.052, twist_deg=-130.0, arc_rad=0.21)
    me_rib_c = create_wind_ribbon_mesh("ME_FX_SackWindRibbon_C", length=0.95, width=0.042, twist_deg=55.0,  arc_rad=0.16)
    me_gust  = create_gust_ring_mesh("ME_FX_SackGustRing", r_front=0.20, r_back=0.38, length=0.24)
    me_ring  = create_chalk_ring_mesh("ME_FX_SackHopRing", r_inner=0.24, r_outer=0.33)
    me_straw = create_straw_blade_mesh("ME_FX_PalayStraw", length=0.115, width=0.015)
    me_dust  = create_soft_cloud_puff_mesh("ME_FX_SackDustPuff", radius=0.145)

    # 1. SLEEK DIRECTIONAL WIND STREAKS + COMPACT LAUNCH GUST RINGS (Synced 1:1 to Option 1 104f Showcase!)
    hop_events = [
        ("DashFwd_Hop1",   22,  35, Vector(( 0.00, -0.25, 0.42)), Vector(( 0.00, -1.85, 0.22)),   0.0, 1.08),
        ("DashFwd_Hop2",   35,  46, Vector(( 0.00, -2.15, 0.40)), Vector(( 0.00, -1.65, 0.18)),   0.0, 0.98),
        ("DashRight_Hop1", 70,  83, Vector((-0.14, -3.95, 0.40)), Vector((-1.00,  0.00, 0.20)), -90.0, 0.96),
        ("DashRight_Hop2", 83,  95, Vector((-1.16, -3.95, 0.38)), Vector((-0.96,  0.00, 0.16)), -90.0, 0.90),
    ]

    for ename, f0, f1, p0, delta, yaw, sc_m in hop_events:
        # Compact crisp launch gust shock-ring (pops & dissipates fast in 8 frames right behind launch!)
        gust = make_fx_obj(col, f"FX_GustRing_{ename}", me_gust, mat_gust)
        key_tr(gust, f0 - 1, p0, (0, 0, yaw), (0.001, 0.001, 0.001))
        key_tr(gust, f0 + 2, p0 + delta * 0.08, (0, 0, yaw), (0.85 * sc_m, 0.85 * sc_m, 0.85 * sc_m))
        key_tr(gust, f0 + 6, p0 + delta * 0.22, (0, 0, yaw), (1.30 * sc_m, 1.15 * sc_m, 1.25 * sc_m))
        key_tr(gust, f0 + 9, p0 + delta * 0.32, (0, 0, yaw), (0.001, 0.001, 0.001))

        # 3 Sleek Spiraling Valorant Wind Streaks flanking Jumong's shoulders & waist!
        for r_idx, (me_r, mat_r, roll_off, z_off, sc_r) in enumerate([
            (me_rib_a, mat_cyan,   20.0,  0.10, 1.05),
            (me_rib_b, mat_white, 175.0, -0.06, 0.92),
            (me_rib_c, mat_cyan,  285.0,  0.22, 0.82),
        ]):
            rib = make_fx_obj(col, f"FX_WindStreak_{ename}_{r_idx}", me_r, mat_r)
            key_tr(rib, f0 - 1, p0, (0, roll_off, yaw), (0.001, 0.001, 0.001))
            key_tr(rib, f0 + 2, p0 + delta * 0.25 + Vector((0, 0, z_off)), (0, roll_off + 70.0, yaw), (sc_r * sc_m, sc_r * sc_m * 0.90, sc_r * sc_m))
            key_tr(rib, f0 + 7, p0 + delta * 0.72 + Vector((0, 0, z_off + 0.06)), (0, roll_off + 185.0, yaw), (sc_r * sc_m * 1.10, sc_r * sc_m * 1.18, sc_r * sc_m))
            key_tr(rib, f1,     p0 + delta * 1.00 + Vector((0, 0, z_off)), (0, roll_off + 275.0, yaw), (0.001, 0.001, 0.001))

    # 2. THIN CHALK HOP-IMPACT RINGS & SILKY SOFT FRESNEL DUST CLOUDS (Synced to 104f Option 1 Showcase!)
    impact_events = [
        ("FwdLaunch",   21, 35, Vector(( 0.00, -0.22, 0.00)), 1.25),
        ("FwdBounce",   33, 46, Vector(( 0.00, -2.08, 0.00)), 1.15),
        ("FwdEject",    43, 56, Vector(( 0.00, -3.85, 0.00)), 1.10),
        ("LatLaunch",   69, 82, Vector((-0.14, -3.95, 0.00)), 1.15),
        ("LatBounce",   81, 93, Vector((-1.12, -3.95, 0.00)), 1.05),
        ("LatEject",    91, 103, Vector((-2.08, -3.95, 0.00)), 1.02),
    ]

    rng = random.Random(2026)
    for ename, f0, f1, pos, sc in impact_events:
        ring = make_fx_obj(col, f"FX_HopRing_{ename}", me_ring, mat_chalk)
        key_tr(ring, f0 - 1, pos, (0, 0, 0), (0.001, 0.001, 0.001))
        key_tr(ring, f0 + 2, pos, (0, 0, 10), (0.85 * sc, 0.85 * sc, 1.0))
        key_tr(ring, f0 + 7, pos, (0, 0, 22), (1.60 * sc, 1.60 * sc, 1.0))
        key_tr(ring, f1,     pos, (0, 0, 35), (0.001, 0.001, 0.001))

        # 6 Silky Warm Sunlit Street Dust Puffs expanding softly outward!
        for p_idx in range(6):
            ang = (p_idx / 6.0) * 2.0 * math.pi + rng.uniform(-0.22, 0.22)
            r_out = rng.uniform(0.30, 0.52) * sc
            z_rise = rng.uniform(0.11, 0.24) * sc
            p_sc = rng.uniform(0.58, 0.95) * sc
            puff = make_fx_obj(col, f"FX_Dust_{ename}_{p_idx}", me_dust, mat_dust)

            p_start = pos + Vector((math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0.05))
            p_mid   = pos + Vector((math.cos(ang) * r_out * 0.72, math.sin(ang) * r_out * 0.72, z_rise))
            p_end   = pos + Vector((math.cos(ang) * r_out * 1.18, math.sin(ang) * r_out * 1.18, z_rise * 1.32))
            r_spin  = (rng.uniform(-40, 40), rng.uniform(-40, 40), rng.uniform(0, 360))
            key_tr(puff, f0 - 1, p_start, r_spin, (0.001, 0.001, 0.001))
            key_tr(puff, f0 + 3, p_mid,   (r_spin[0] + 35, r_spin[1] - 25, r_spin[2] + 45), (p_sc, p_sc, p_sc * 0.82))
            key_tr(puff, f0 + 9, p_end,   (r_spin[0] + 75, r_spin[1] - 45, r_spin[2] + 95), (p_sc * 1.18, p_sc * 1.18, p_sc * 0.85))
            key_tr(puff, f1,     p_end + Vector((0, 0, 0.05)), (r_spin[0] + 100, r_spin[1], r_spin[2] + 140), (0.001, 0.001, 0.001))

    # 3. GOLDEN PALAY RICE-STRAW & CHAFF FLAKES (Popping on instant sack snap-open, hops & eject!)
    straw_bursts = [
        ("FwdPop",    16, 33, Vector(( 0.00, -0.10, 0.42)), 10, 0.85),
        ("FwdBounce", 33, 48, Vector(( 0.00, -2.08, 0.28)),  8, 0.88),
        ("FwdEject",  43, 58, Vector(( 0.00, -3.75, 0.35)),  8, 0.88),
        ("LatPop",    64, 80, Vector((-0.05, -3.95, 0.42)),  9, 0.85),
        ("LatEject",  91, 104, Vector((-2.05, -3.95, 0.35)), 7, 0.85),
    ]
    for bname, f0, f1, origin, count, spread in straw_bursts:
        for k in range(count):
            ang = (k / count) * 2.0 * math.pi + rng.uniform(-0.3, 0.3)
            spd = rng.uniform(0.45, 1.05) * spread
            vz = rng.uniform(0.35, 0.78) * spread
            blade = make_fx_obj(col, f"FX_Straw_{bname}_{k:02d}", me_straw, mat_straw)

            p_mid = origin + Vector((math.cos(ang) * spd * 0.60, math.sin(ang) * spd * 0.60, vz))
            p_end = origin + Vector((math.cos(ang) * spd * 1.15, math.sin(ang) * spd * 1.15, 0.02))
            sc_b = rng.uniform(0.90, 1.40)
            r0 = (rng.uniform(0, 180), rng.uniform(0, 180), rng.uniform(0, 360))
            key_tr(blade, f0 - 1, origin, r0, (0.001, 0.001, 0.001))
            key_tr(blade, f0 + 2, origin + (p_mid - origin) * 0.35, (r0[0] + 80, r0[1] + 110, r0[2] + 90), (sc_b, sc_b, sc_b))
            key_tr(blade, (f0 + f1) // 2, p_mid, (r0[0] + 220, r0[1] + 260, r0[2] + 210), (sc_b, sc_b, sc_b))
            key_tr(blade, f1 - 2, p_end, (r0[0] + 360, r0[1] + 380, r0[2] + 340), (sc_b * 0.85, sc_b * 0.85, sc_b * 0.85))
            key_tr(blade, f1,     p_end, (r0[0] + 390, r0[1] + 400, r0[2] + 360), (0.001, 0.001, 0.001))


def build_barangay_track_stage_and_lights():
    """Sunlit Manila Barangay Sack-Race chalk track stage + 3-point Pixar lighting + Showcase Camera."""
    col = clear_collection("COL_Stage_SackRace")

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=7.5)
    me_gnd = bpy.data.meshes.new("ME_Stage_BarangayStreet")
    bm.to_mesh(me_gnd)
    bm.free()
    gnd = bpy.data.objects.new("BG_Barangay_SackRace_Street", me_gnd)
    gnd.location = Vector((-0.8, -2.0, 0.0))
    col.objects.link(gnd)
    mat_street = make_matte_fx_mat("MAT_Stage_Street", (0.35, 0.33, 0.30), rough=0.86, emit_strength=0.0, alpha=1.0)
    gnd.data.materials.append(mat_street)

    mat_lane = make_matte_fx_mat("MAT_Stage_ChalkLane", (0.94, 0.92, 0.86), rough=0.92, emit_strength=0.14, alpha=0.82)
    chalk_strips = [
        ("Chalk_StartLine",  ( 0.0,  0.22, 0.004), (1.30, 0.055, 0.002)),
        ("Chalk_Mark2m",     ( 0.0, -2.00, 0.004), (1.10, 0.045, 0.002)),
        ("Chalk_FinishLine", (-0.8, -3.95, 0.004), (2.90, 0.055, 0.002)),
        ("Chalk_LaneL",      ( 0.65,-1.88, 0.004), (0.04, 4.25,  0.002)),
        ("Chalk_LaneR",      (-0.65,-1.88, 0.004), (0.04, 4.25,  0.002)),
    ]
    for cname, cloc, cdim in chalk_strips:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(cdim), verts=bm.verts)
        me = bpy.data.meshes.new(f"ME_{cname}")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(cname, me)
        o.location = Vector(cloc)
        o.data.materials.append(mat_lane)
        if hasattr(o, "visible_shadow"):
            o.visible_shadow = False
        col.objects.link(o)

    def add_light(name, ltype, loc, rot_deg, color, energy, size=1.5):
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
        return lo

    add_light("LGT_Key_ManilaSun",  'SUN',  (4.0, -4.0, 6.0), (48, 12, 34),  (1.00, 0.90, 0.76), 3.6)
    add_light("LGT_Fill_SkyBounce", 'AREA', (-3.5, -1.5, 2.8),(62, 0, -58),  (0.68, 0.84, 1.00), 55.0, size=3.2)
    add_light("LGT_Rim_JumongCyan", 'AREA', ( 2.2,  2.8, 2.2),(68, 0, 148),  (0.35, 0.88, 1.00), 75.0, size=2.4)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World_Barangay")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.28, 0.36, 0.48, 1.0)
        bg.inputs["Strength"].default_value = 0.72

    cam_data = bpy.data.cameras.new("CAM_SackRace_Showcase")
    cam_data.lens = 42.0
    cam_obj = bpy.data.objects.new("CAM_SackRace_Showcase", cam_data)
    col.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    tgt = bpy.data.objects.new("EMPTY_CamTarget_Jumong", None)
    col.objects.link(tgt)
    cam_track = cam_obj.constraints.new('TRACK_TO')
    cam_track.target = tgt
    cam_track.track_axis = 'TRACK_NEGATIVE_Z'
    cam_track.up_axis = 'UP_Y'

    for f, tpos, cpos in [
        (  1, ( 0.00,  0.00, 0.56), ( 1.85, -1.75, 1.08)),
        ( 15, ( 0.00,  0.00, 0.56), ( 1.95, -1.80, 1.10)),
        ( 33, ( 0.00, -2.05, 0.62), ( 2.50, -3.55, 1.24)),
        ( 48, ( 0.00, -3.95, 0.56), ( 2.20, -5.75, 1.15)),
        ( 63, ( 0.00, -3.95, 0.56), ( 1.55, -6.25, 1.16)),
        ( 98, (-2.15, -3.95, 0.56), (-0.95, -6.45, 1.16)),
    ]:
        tgt.location = Vector(tpos)
        tgt.keyframe_insert("location", frame=f)
        cam_obj.location = Vector(cpos)
        cam_obj.keyframe_insert("location", frame=f)

    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(bpy.context.scene.view_settings, "view_transform"):
        bpy.context.scene.view_settings.view_transform = 'AgX'


def run():
    col_fx = clear_collection("COL_FX_Jumong_SackRace")

    mat_cyan  = make_wind_streak_mat("MAT_FX_SackWind_Cyan",  (0.24, 0.86, 0.98), (0.94, 0.99, 1.0), emit_strength=1.9, max_alpha=0.56)
    mat_white = make_wind_streak_mat("MAT_FX_SackWind_White", (0.82, 0.95, 1.00), (1.00, 1.00, 1.0), emit_strength=1.6, max_alpha=0.46)
    mat_gust  = make_wind_streak_mat("MAT_FX_SackGustRing",   (0.32, 0.88, 0.98), (0.95, 0.99, 1.0), emit_strength=1.7, max_alpha=0.34)
    mat_chalk = make_wind_streak_mat("MAT_FX_SackChalk_Ring", (0.96, 0.94, 0.86), (1.00, 0.99, 0.94), emit_strength=1.1, max_alpha=0.50)
    mat_straw = make_matte_fx_mat("MAT_FX_PalayStraw",        (0.96, 0.77, 0.26), rough=0.62, emit_strength=0.25, alpha=1.0)
    mat_dust  = make_soft_dust_cloud_mat("MAT_FX_StreetDust", (0.91, 0.83, 0.69), max_alpha=0.36)

    animate_burst_events(col_fx, mat_cyan, mat_white, mat_gust, mat_straw, mat_dust, mat_chalk)
    build_barangay_track_stage_and_lights()

    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    j_mesh = bpy.data.objects["C02_Jumong_LOD0"]
    s_arm = bpy.data.objects["ARM_Prop_Sako"]
    s_mesh = bpy.data.objects["SM_Prop_Sako"]

    j_arm.animation_data.action = bpy.data.actions["AN_C02_Jumong_SackRace_Showcase"]
    s_arm.animation_data.action = bpy.data.actions["AN_Prop_Sako_Showcase"]
    j_mesh.data.shape_keys.animation_data.action = bpy.data.actions["SK_AN_C02_Jumong_SackRace_Showcase"]
    s_mesh.data.shape_keys.animation_data.action = bpy.data.actions["SK_AN_Prop_Sako_Showcase"]

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 104
    bpy.context.scene.frame_set(26)

    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            for space in area.spaces:
                if space.type == 'VIEW_3D':
                    space.shading.type = 'MATERIAL'
                    space.overlay.show_bones = False
                    space.region_3d.view_perspective = 'CAMERA'

    bpy.ops.wm.save_mainfile()
    print(f"[SACK RACE VFX] Refined {len(col_fx.objects)} sleek wind/gust/straw/dust/ring VFX objects + Stage + Camera!")
    return {"fx_objects": len(col_fx.objects)}


if __name__ == "__main__":
    run()
