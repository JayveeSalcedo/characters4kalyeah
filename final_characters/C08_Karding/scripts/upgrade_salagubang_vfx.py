"""
AAA Pixar x Overwatch VFX Overhaul for C08 Karding Skill 1 — Beetle Scout (Salagubang, Option A)
Runs directly inside the live Blender 5.3 scene (C08_Karding_Skill1_Salagubang.blend) via MCP
or headless bpy without modifying any character or beetle skeletal animations.

Upgrades all VFX in COL_FX_Salagubang into 6 layered, game-ready, soft-rounded stylized systems:
1. Equip Swirl & Takeoff Dust Ring + Curved Tapered Golden Flight Pollen Ribbon + 10 Wake Stardust Sparkles
2. Upgraded Sinulid Tension Wave Shader + 3 Luminous Signal Beads zipping from Karete Spool -> Beetle on fire trigger
3. Muzzle Charge Halo + Recoil Puff Ring + 3-Layer Hero Pollen Dart (Sculpted Core + Helix Swirl Ribbons + Tapered Comet Tail)
4. Translucent Fresnel Impact Shock-Dome + Twin Crossed Splash Brushstroke Ribbons + 8 Varied Multi-Lobe Pollen Cloud Puffs + 10 Clinging Orbiting Sparkle Stars on Jumong
5. 3x Overwatch/Valorant-Style Feathered Radial Ground Sonar Waves + Segmented Outer Radar Arcs + Vertical Fresnel Body Reveal Scan Sweep
6. Handcrafted Compact Salagubang Beetle-Wing Diamond Tag Crest (replaces giant generic "!" circle!)
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

MM = 0.001
OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_salagubang_vfx_v2"


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth_mesh(mesh, angle_deg=60.0):
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "set_sharp_from_angle"):
        mesh.set_sharp_from_angle(angle=math.radians(angle_deg))
    mesh.update()


def make_mat_reset(name):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    return bpy.data.materials.new(name)


# ==============================================================================
# AAA PIXAR x OVERWATCH STYLIZED VFX SHADERS (Blender 5.3 EEVEE + Unity URP Ready)
# ==============================================================================
def build_vfx_materials():
    mats = {}

    # 1. Lush Billowy Honey-Gold Pollen Cloud (plush Pixar form shading + warm sunlit Fresnel rim!)
    m = make_mat_reset("MAT_FX_V2_PollenCloud")
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.38
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (1.0, 0.44, 0.015, 1.0)  # deep saturated honey-tangerine core
    mix.inputs["B"].default_value = (1.0, 0.88, 0.28, 1.0)   # glowing sunlit buttercup rim
    nt.links.new(lw.outputs["Facing"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    bsdf.inputs["Emission Strength"].default_value = 0.92
    bsdf.inputs["Alpha"].default_value = 0.94
    mats["pollen_cloud"] = m

    # 2. Translucent Feathered Brushstroke Ribbon (UV V fades smoothly at both ends & edges!)
    m = make_mat_reset("MAT_FX_V2_GoldenRibbon")
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    # Color ramp along ribbon length U (0=tail mint-gold -> 1=head warm amber-cream)
    cr_col = nt.nodes.new("ShaderNodeValToRGB")
    cr_col.color_ramp.elements[0].position = 0.0
    cr_col.color_ramp.elements[0].color = (0.36, 0.94, 0.78, 1.0)  # crisp mint-gold tail hint
    e_mid = cr_col.color_ramp.elements.new(0.45)
    e_mid.color = (1.0, 0.72, 0.10, 1.0)                            # warm sunlit amber mid
    cr_col.color_ramp.elements[2].position = 1.0
    cr_col.color_ramp.elements[2].color = (1.0, 0.95, 0.68, 1.0)   # luminous cream leading edge
    nt.links.new(sep.outputs["X"], cr_col.inputs["Fac"])
    nt.links.new(cr_col.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(cr_col.outputs["Color"], bsdf.inputs["Emission Color"])

    # Soft feathered alpha along U (fades completely to 0 at tail u=0 and leading tip u=1) * across V (0 and 1 edges!)
    cr_u = nt.nodes.new("ShaderNodeValToRGB")
    cr_u.color_ramp.elements[0].position = 0.0
    cr_u.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e1 = cr_u.color_ramp.elements.new(0.28)
    e1.color = (0.68, 0.68, 0.68, 1.0)
    e2 = cr_u.color_ramp.elements.new(0.84)
    e2.color = (0.85, 0.85, 0.85, 1.0)
    cr_u.color_ramp.elements[3].position = 1.0
    cr_u.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["X"], cr_u.inputs["Fac"])

    cr_v = nt.nodes.new("ShaderNodeValToRGB")
    cr_v.color_ramp.elements[0].position = 0.0
    cr_v.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ev = cr_v.color_ramp.elements.new(0.50)
    ev.color = (1.0, 1.0, 1.0, 1.0)
    cr_v.color_ramp.elements[2].position = 1.0
    cr_v.color_ramp.elements[2].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Y"], cr_v.inputs["Fac"])

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"
    nt.links.new(cr_u.outputs["Color"], mul_a.inputs[0])
    nt.links.new(cr_v.outputs["Color"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], bsdf.inputs["Alpha"])

    bsdf.inputs["Emission Strength"].default_value = 2.1
    bsdf.inputs["Roughness"].default_value = 0.25
    mats["ribbon_gold"] = m

    # 3. Twinkling Concave 4-Point Pixar Star Sparkles (AgX-rich vibrant honey-gold — never bleaches flat white!)
    m = make_mat_reset("MAT_FX_V2_SparkleStar")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.60, 0.02, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.58, 0.02, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.65
    bsdf.inputs["Roughness"].default_value = 0.15
    mats["sparkle"] = m

    # 4. Crisp Mint-Teal Accent Sparkle (AgX-rich warm-cool Overwatch visual contrast!)
    m = make_mat_reset("MAT_FX_V2_SparkleMint")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.88, 0.68, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.08, 0.90, 0.72, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.55
    bsdf.inputs["Roughness"].default_value = 0.15
    mats["sparkle_mint"] = m

    # 5. Translucent Fresnel Shockwave Impact Dome (crystal-clear center, lush golden rim glow!)
    m = make_mat_reset("MAT_FX_V2_FresnelDome")
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.30
    pow_n = nt.nodes.new("ShaderNodeMath")
    pow_n.operation = "POWER"
    pow_n.inputs[1].default_value = 2.8
    nt.links.new(lw.outputs["Facing"], pow_n.inputs[0])

    mul_d = nt.nodes.new("ShaderNodeMath")
    mul_d.operation = "MULTIPLY"
    mul_d.inputs[1].default_value = 0.58
    nt.links.new(pow_n.outputs["Value"], mul_d.inputs[0])
    nt.links.new(mul_d.outputs["Value"], bsdf.inputs["Alpha"])

    bsdf.inputs["Base Color"].default_value = (1.0, 0.52, 0.02, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.58, 0.04, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.85
    bsdf.inputs["Roughness"].default_value = 0.15
    mats["fresnel_dome"] = m

    # 6. Overwatch / Valorant Sleek Radial Ground Sonar Wave (crisp golden leading edge + airy mint wash, never milky!)
    m = make_mat_reset("MAT_FX_V2_SonarGroundWave")
    m.surface_render_method = "BLENDED"
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.20
    cr_c.color_ramp.elements[0].color = (0.08, 0.84, 0.68, 1.0)  # clean tactical mint-teal wash
    cm = cr_c.color_ramp.elements.new(0.78)
    cm.color = (1.0, 0.50, 0.01, 1.0)                             # rich vibrant honey-amber band
    cr_c.color_ramp.elements[2].position = 0.93
    cr_c.color_ramp.elements[2].color = (1.0, 0.82, 0.22, 1.0)   # crisp sunlit gold rim
    nt.links.new(sep.outputs["Y"], cr_c.inputs["Fac"])
    nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Emission Color"])

    cr_a = nt.nodes.new("ShaderNodeValToRGB")
    cr_a.color_ramp.elements[0].position = 0.0
    cr_a.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    a1 = cr_a.color_ramp.elements.new(0.60)
    a1.color = (0.09, 0.09, 0.09, 1.0)
    a2 = cr_a.color_ramp.elements.new(0.89)
    a2.color = (0.58, 0.58, 0.58, 1.0)
    cr_a.color_ramp.elements[3].position = 1.0
    cr_a.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Y"], cr_a.inputs["Fac"])
    nt.links.new(cr_a.outputs["Color"], bsdf.inputs["Alpha"])

    bsdf.inputs["Emission Strength"].default_value = 1.75
    bsdf.inputs["Roughness"].default_value = 0.20
    mats["sonar_wave"] = m

    # 7. Razor-Sleek Ethereal Vertical Body Reveal Scan Band (100% transparent center, delicate glowing golden rim!)
    m = make_mat_reset("MAT_FX_V2_BodyScan")
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    uv = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.40

    cr_va = nt.nodes.new("ShaderNodeValToRGB")
    cr_va.color_ramp.elements[0].position = 0.0
    cr_va.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    v1 = cr_va.color_ramp.elements.new(0.45)
    v1.color = (0.14, 0.14, 0.14, 1.0)
    v2 = cr_va.color_ramp.elements.new(0.88)
    v2.color = (0.52, 0.52, 0.52, 1.0)
    cr_va.color_ramp.elements[3].position = 1.0
    cr_va.color_ramp.elements[3].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Y"], cr_va.inputs["Fac"])

    mul_scan = nt.nodes.new("ShaderNodeMath")
    mul_scan.operation = "MULTIPLY"
    nt.links.new(cr_va.outputs["Color"], mul_scan.inputs[0])
    nt.links.new(lw.outputs["Facing"], mul_scan.inputs[1])
    nt.links.new(mul_scan.outputs["Value"], bsdf.inputs["Alpha"])

    bsdf.inputs["Base Color"].default_value = (1.0, 0.54, 0.02, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.62, 0.04, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.0
    mats["body_scan"] = m

    # 8. Compact Handcrafted Salagubang Tag Crest (deep vibrant honey-gold + sunlit rim)
    m = make_mat_reset("MAT_FX_V2_TagCrest")
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.98, 0.42, 0.01, 1.0)
    mix.inputs["B"].default_value = (1.0, 0.82, 0.16, 1.0)
    nt.links.new(lw.outputs["Facing"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.55
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["tag_crest"] = m

    # 9. Sleek Glowing Amber Signal Energy Capsule Beads racing along the sinulid string!
    m = make_mat_reset("MAT_FX_V2_StringSignal")
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.56, 0.02, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.64, 0.05, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.4
    bsdf.inputs["Roughness"].default_value = 0.12
    mats["string_signal"] = m

    return mats


# ==============================================================================
# PROCEDURAL STYLIZED VFX MESH GENERATORS (Clean Quads + Proper UVs!)
# ==============================================================================
def create_pixar_star4(name, radius, mat, col):
    """True concave 4-point Pixar/Overwatch sparkle star (✦) with pinched curved waist & soft rounded tips!"""
    bm = bmesh.new()
    # 8 alternating outer tips & pinched inner corners in X-Z plane, lofted cleanly to front/back center apex!
    pts_2d = []
    for i in range(8):
        a = i * (math.pi / 4.0)
        r = radius * (1.25 if i % 2 == 0 else 0.28)
        pts_2d.append((math.cos(a) * r, math.sin(a) * r))
    ring = [bm.verts.new(Vector((x, 0.0, z))) for (x, z) in pts_2d]
    v_f = bm.verts.new(Vector((0.0, -radius * 0.22, 0.0)))
    v_b = bm.verts.new(Vector((0.0,  radius * 0.22, 0.0)))
    for i in range(8):
        inext = (i + 1) % 8
        bm.faces.new((ring[i], ring[inext], v_f))
        bm.faces.new((ring[inext], ring[i], v_b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me, 35.0)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_signal_capsule(name, radius, length, mat, col):
    """Sleek streamlined golden energy bead aligned cleanly along the sinulid string (replaces blocky squares!)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radius, v.co.y * length, v.co.z * radius))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_multi_lobe_pollen_puff(name, base_r, seed_idx, mat, col):
    """Organic multi-lobe Pixar cloud puff (5 merged plump sub-spheres — NEVER a plain smooth sphere!)."""
    bm = bmesh.new()
    offsets = [
        (Vector((0.0, 0.0, 0.0)), 1.0),
        (Vector(( 0.62,  0.18,  0.36)), 0.72),
        (Vector((-0.58, -0.22,  0.30)), 0.68),
        (Vector(( 0.16, -0.58, -0.34)), 0.70),
        (Vector((-0.24,  0.55, -0.28)), 0.64),
    ]
    rot_m = Euler((seed_idx * 0.9, seed_idx * 1.3, seed_idx * 0.7), "XYZ").to_matrix()
    for off, rm in offsets:
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=base_r * rm)
        bmesh.ops.translate(bm, verts=ret["verts"], vec=(rot_m @ off) * base_r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_uv_ribbon_arc(name, radius, half_w, arc_deg, twist_deg, lift_z, mat, col):
    """Curved tapered brushstroke swirl ribbon with exact [0..1] UVs for feathered glow shaders!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_u = 28
    verts_a, verts_b = [], []
    for i in range(n_u + 1):
        u = i / n_u
        ang = math.radians(-arc_deg * 0.5 + arc_deg * u)
        ca, sa = math.cos(ang), math.sin(ang)
        taper = math.sin(u * math.pi) ** 0.7
        tw = math.radians(twist_deg * u)
        rad = Vector((ca, sa, 0.0))
        up = Vector((0.0, 0.0, 1.0))
        w_dir = (rad * math.sin(tw) + up * math.cos(tw)) * (half_w * taper)
        center = Vector((ca * radius, sa * radius, (u - 0.5) * lift_z))
        verts_a.append(bm.verts.new(center - w_dir))
        verts_b.append(bm.verts.new(center + w_dir))

    for i in range(n_u):
        u0, u1 = i / n_u, (i + 1) / n_u
        f = bm.faces.new((verts_a[i], verts_a[i + 1], verts_b[i + 1], verts_b[i]))
        uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
        for loop, uv_co in zip(f.loops, uvs):
            loop[uv_layer].uv = uv_co

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_radial_sonar_disc(name, r_inner, r_outer, dome_h, mat, col):
    """
    Overwatch/Valorant-style radial feathered sonar wave disc (UV Y: 0 at inner edge -> 1 at outer leading rim!)
    Gently curved upward saucer profile so it reads cleanly from BOTH elevated Hero cam & horizontal TPS cam!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_seg = 48
    n_rad = 6
    grid = []
    for j in range(n_rad + 1):
        v = j / n_rad
        r = lerp(r_inner, r_outer, v)
        # Gentle shallow bowl/ridge so leading wave catches eye cleanly in 3D space!
        z = math.sin(v * math.pi) * dome_h
        row = []
        for i in range(n_seg + 1):
            u = i / n_seg
            a = 2.0 * math.pi * u
            row.append(bm.verts.new(Vector((math.cos(a) * r, math.sin(a) * r, z))))
        grid.append(row)

    for j in range(n_rad):
        v0, v1 = j / n_rad, (j + 1) / n_rad
        for i in range(n_seg):
            u0, u1 = i / n_seg, (i + 1) / n_seg
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for loop, uv_co in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv_co

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_body_scan_cylinder(name, radius, height, mat, col):
    """Translucent tapered vertical scan halo sweeping upward over tagged enemy (UV Y=0 bottom -> 1 top)."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    n_seg = 36
    n_h = 5
    grid = []
    for j in range(n_h + 1):
        v = j / n_h
        r = radius * (1.0 + 0.14 * math.sin(v * math.pi))
        z = (v - 0.5) * height
        row = []
        for i in range(n_seg + 1):
            u = i / n_seg
            a = 2.0 * math.pi * u
            row.append(bm.verts.new(Vector((math.cos(a) * r, math.sin(a) * r, z))))
        grid.append(row)

    for j in range(n_h):
        v0, v1 = j / n_h, (j + 1) / n_h
        for i in range(n_seg):
            u0, u1 = i / n_seg, (i + 1) / n_seg
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for loop, uv_co in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv_co

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_salagubang_tag_crest(name, mat_crest, mat_spark, col):
    """
    Compact, iconic handcrafted Salagubang Beetle-Wing Diamond Tag Crest (~22cm wide):
    - Center 4-point glowing honey-gold Pixar star diamond,
    - Left & Right curved miniature beetle-wing chevron arcs flanking the star,
    - Delicate 3-arc segmented tactical lock-on halo!
    Replaces the giant generic "!" road sign!
    """
    bm = bmesh.new()

    # 1. Crisp slim 4-point center sparkle star (leaves clear silhouette gap around gull-wing chevrons!)
    pts_2d = []
    for i in range(8):
        a = i * (math.pi / 4.0)
        r_x = 0.046 if i % 2 == 0 else 0.012
        r_z = 0.062 if i % 2 == 0 else 0.014
        pts_2d.append((math.cos(a) * r_x, math.sin(a) * r_z))
    s_ring = [bm.verts.new(Vector((x, 0.0, z))) for (x, z) in pts_2d]
    sf = bm.verts.new(Vector((0.0, -0.014, 0.0)))
    sb = bm.verts.new(Vector((0.0,  0.014, 0.0)))
    for i in range(8):
        inext = (i + 1) % 8
        f1 = bm.faces.new((s_ring[i], s_ring[inext], sf))
        f2 = bm.faces.new((s_ring[inext], s_ring[i], sb))
        f1.material_index = 1
        f2.material_index = 1

    # 2. Twin adorable curved Salagubang gull-wing chevrons flanking the star (wider clear wing silhouette!)
    for sgn in (-1.0, 1.0):
        n_s = 12
        pts = []
        rads = []
        for i in range(n_s):
            t = i / (n_s - 1)
            x = sgn * (0.044 + t * 0.095)
            z = -0.008 + math.sin(t * math.pi * 0.88) * 0.064 + t * 0.022
            pts.append(Vector((x, 0.0, z)))
            rads.append(0.012 * (0.35 + 0.85 * math.sin(t * math.pi)))
        rings = []
        for i, p in enumerate(pts):
            tang = (pts[min(n_s - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
            side = tang.cross(Vector((0, 1, 0))).normalized()
            up = Vector((0, 1, 0))
            ring = [bm.verts.new(p + (math.cos(2 * math.pi * k / 8) * side + math.sin(2 * math.pi * k / 8) * up) * rads[i]) for k in range(8)]
            rings.append(ring)
        for i in range(n_s - 1):
            for k in range(8):
                kn = (k + 1) % 8
                f = bm.faces.new((rings[i][k], rings[i][kn], rings[i + 1][kn], rings[i + 1][k]))
                f.material_index = 0
        # Cap ends cleanly
        for idx, flip in ((0, True), (-1, False)):
            c = bm.verts.new(pts[idx])
            for k in range(8):
                kn = (k + 1) % 8
                f = bm.faces.new((rings[idx][kn], rings[idx][k], c) if flip else (rings[idx][k], rings[idx][kn], c))
                f.material_index = 0

    # 3. Delicate lower downward pointer pip (aims cleanly at tagged enemy's head!)
    ret_pip = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in ret_pip["verts"]:
        taper = max(0.25, 0.65 + 0.55 * v.co.z)
        v.co = Vector((v.co.x * 0.024 * taper, v.co.y * 0.016, v.co.z * 0.032 - 0.095))
        for f in v.link_faces:
            f.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(mat_crest)
    ob.data.materials.append(mat_spark)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def create_curved_flight_ribbon_mesh(name, n_segs, mat, col):
    """
    Create a UV-mapped tapered flight pollen wake ribbon with n_segs longitudinal segments.
    We animate its vertices per frame via Shape Keys / direct evaluated ribbon curve!
    Even cleaner & 100% live-viewport smooth: a 3D Bevel-Tapered Curve with 14 control points!
    Wait: Curve taper + UV mapping gives buttery-smooth 3D Bezier interpolation between keyframes!
    """
    # Build a tapered UV-mapped Ribbon Curve using a thin flat bevel profile!
    prof_data = bpy.data.curves.new(name + "_Profile", type="CURVE")
    prof_data.dimensions = "2D"
    ps = prof_data.splines.new("POLY")
    ps.points.add(1)
    ps.points[0].co = (-0.042, 0.0, 0.0, 1.0)
    ps.points[1].co = ( 0.042, 0.0, 0.0, 1.0)
    prof_obj = bpy.data.objects.new(name + "_Profile", prof_data)
    prof_obj.hide_viewport = True
    prof_obj.hide_render = True
    link_obj(prof_obj, col)

    c_data = bpy.data.curves.new(name + "_Curve", type="CURVE")
    c_data.dimensions = "3D"
    c_data.resolution_u = 8
    c_data.bevel_mode = "OBJECT"
    c_data.bevel_object = prof_obj
    c_data.use_map_taper = True
    sp = c_data.splines.new("POLY")
    sp.points.add(n_segs - 1)
    for i, pt in enumerate(sp.points):
        t = i / (n_segs - 1)
        pt.co = (0.0, 0.0, 0.5, 1.0)
        # Smooth taper: razor-soft tail (0.04) -> lush mid (1.0) -> clean snug behind beetle (0.55)
        pt.radius = 0.05 + 0.95 * (math.sin(t * math.pi) ** 0.75)

    ob = bpy.data.objects.new(name, c_data)
    ob.data.materials.append(mat)
    ob.visible_shadow = False
    ob.scale = (0.0001, 0.0001, 0.0001)
    link_obj(ob, col)
    return ob


def upgrade_scene_vfx():
    scene = bpy.context.scene
    col_fx = ensure_collection("COL_FX_Salagubang")

    # 1. Remove V1 basic FX objects (KEEP FX_Salagubang_StringTether & FX_Salagubang_WingBlur_L/R!)
    keep_names = {"FX_Salagubang_StringTether", "FX_Salagubang_WingBlur_L", "FX_Salagubang_WingBlur_R"}
    for ob in list(col_fx.objects):
        if ob.name not in keep_names:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Ensure core actors exist
    arm_b = bpy.data.objects["ARM_Salagubang"]
    spool = bpy.data.objects["SM_Prop_KareteSpool"]
    tether = bpy.data.objects["FX_Salagubang_StringTether"]
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    k_arm = bpy.data.objects["C08_Karding_Armature"]

    mats = build_vfx_materials()

    # Upgrade existing WingBlur material to warm luminous feathered golden shimmer!
    mat_wb = bpy.data.materials.get("MAT_FX_Salagubang_WingBlur")
    if mat_wb:
        bsdf_wb = next(n for n in mat_wb.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf_wb.inputs["Base Color"].default_value = (1.0, 0.80, 0.25, 1.0)
        bsdf_wb.inputs["Emission Color"].default_value = (1.0, 0.82, 0.28, 1.0)
        bsdf_wb.inputs["Emission Strength"].default_value = 2.0
        bsdf_wb.inputs["Alpha"].default_value = 0.36

    # Upgrade String Tether shader with sleeker cream-gold tension shimmer!
    tether.data.bevel_depth = 0.0028
    mat_teth = tether.data.materials[0] if tether.data.materials else None
    if mat_teth:
        bsdf_t = next(n for n in mat_teth.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf_t.inputs["Base Color"].default_value = (0.96, 0.90, 0.74, 1.0)
        bsdf_t.inputs["Emission Color"].default_value = (1.0, 0.74, 0.16, 1.0)

    # ==========================================================================
    # SAMPLE LIVE EVALUATED TRAJECTORIES (100% LOCKED TO EXISTING ANIMATIONS!)
    # ==========================================================================
    beetle_pos = {}
    beetle_fwd = {}
    palm_pos = {}
    spool_pos = {}
    tether_pts_by_f = {}

    for f in range(1, 301):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        beetle_pos[f] = arm_b.matrix_world.translation.copy()
        beetle_fwd[f] = (arm_b.matrix_world.to_3x3() @ Vector((0.0, -1.0, 0.0))).normalized()
        palm_pos[f] = k_arm.matrix_world @ k_arm.pose.bones["hand_r"].tail + Vector((0.0, -0.02, 0.02))
        spool_pos[f] = spool.matrix_world.translation.copy()
        if 170 <= f <= 190:
            tether_pts_by_f[f] = [Vector((p.co.x, p.co.y, p.co.z)) for p in tether.data.splines[0].points]

    jumong_pos = j_arm.matrix_world.translation.copy()
    jumong_chest = jumong_pos + Vector((0.0, 0.08, 0.56))
    jumong_ground = jumong_pos + Vector((0.0, 0.0, 0.025))
    jumong_overhead = jumong_pos + Vector((0.0, 0.0, 1.15))  # snugger, sleeker height above Jumong's hair!

    # ==========================================================================
    # BUILD ALL 6 UPGRADED VFX SYSTEMS
    # ==========================================================================
    # SYSTEM 1: Equip Swirl + Compact Open-Air Takeoff Ring + Curved Flight Pollen Ribbon + 10 Wake Stardust Sparkles
    equip_swirl = create_uv_ribbon_arc("FX_V2_EquipSwirl", 0.14, 0.020, 230.0, 35.0, 0.06, mats["ribbon_gold"], col_fx)
    takeoff_ring = create_radial_sonar_disc("FX_V2_TakeoffRing", 0.04, 0.14, 0.014, mats["sonar_wave"], col_fx)
    takeoff_puffs = [create_multi_lobe_pollen_puff(f"FX_V2_TakeoffPuff_{k}", 0.017, k, mats["pollen_cloud"], col_fx) for k in range(1, 6)]
    flight_ribbon = create_curved_flight_ribbon_mesh("FX_V2_FlightPollenRibbon", 14, mats["ribbon_gold"], col_fx)
    wake_sparks = [
        create_pixar_star4(f"FX_V2_WakeSpark_{k}", 0.018 + (k % 3) * 0.005, mats["sparkle"] if k % 3 != 0 else mats["sparkle_mint"], col_fx)
        for k in range(1, 11)
    ]

    # SYSTEM 2: 3 Sleek Streamlined Signal Capsule Beads zipping along the curved sinulid string (F175-F186)
    signal_beads = [create_signal_capsule(f"FX_V2_StringSignal_{k}", 0.012 - k * 0.0018, 0.052 - k * 0.008, mats["string_signal"], col_fx) for k in range(3)]

    # SYSTEM 3: Compact Crisp Muzzle Pop Ring + 3-Layer Hero Pollen Dart (Core + Twin Helix Swirls + Comet Tail)
    muzzle_ring = create_radial_sonar_disc("FX_V2_MuzzlePopRing", 0.028, 0.088, 0.010, mats["sonar_wave"], col_fx)
    dart_core = create_multi_lobe_pollen_puff("FX_V2_PollenDart_Core", 0.034, 11, mats["pollen_cloud"], col_fx)
    dart_swirl_a = create_uv_ribbon_arc("FX_V2_PollenDart_SwirlA", 0.062, 0.018, 250.0, 60.0, 0.08, mats["ribbon_gold"], col_fx)
    dart_swirl_b = create_uv_ribbon_arc("FX_V2_PollenDart_SwirlB", 0.072, 0.014, 210.0, -55.0, -0.07, mats["ribbon_gold"], col_fx)
    dart_sparks = [
        create_pixar_star4(f"FX_V2_DartSpark_{k}", 0.018 + (k % 2) * 0.007, mats["sparkle"] if k % 2 == 0 else mats["sparkle_mint"], col_fx)
        for k in range(1, 7)
    ]

    # SYSTEM 4: Fresnel Impact Shock-Dome + Twin Crossed Splash Brushstroke Ribbons + 8 Varied Multi-Lobe Pollen Puffs + 10 Orbiting Tag Sparkles
    bm_dome = bmesh.new()
    bmesh.ops.create_icosphere(bm_dome, subdivisions=3, radius=0.14)
    bmesh.ops.recalc_face_normals(bm_dome, faces=bm_dome.faces[:])
    me_dome = bpy.data.meshes.new("FX_V2_ImpactFresnelDome")
    bm_dome.to_mesh(me_dome)
    bm_dome.free()
    set_smooth_mesh(me_dome)
    impact_dome = bpy.data.objects.new("FX_V2_ImpactFresnelDome", me_dome)
    impact_dome.data.materials.append(mats["fresnel_dome"])
    impact_dome.visible_shadow = False
    impact_dome.scale = (0.0001, 0.0001, 0.0001)
    link_obj(impact_dome, col_fx)

    splash_swirl_a = create_uv_ribbon_arc("FX_V2_ImpactSwirlA", 0.24, 0.048, 240.0, 42.0, 0.16, mats["ribbon_gold"], col_fx)
    splash_swirl_b = create_uv_ribbon_arc("FX_V2_ImpactSwirlB", 0.28, 0.042, 220.0, -45.0, -0.14, mats["ribbon_gold"], col_fx)
    splash_puffs = [
        create_multi_lobe_pollen_puff(f"FX_V2_SplashPuff_{k}", 0.026 + (k % 4) * 0.008, k * 3, mats["pollen_cloud"], col_fx)
        for k in range(1, 9)
    ]
    tag_sparkles = [
        create_pixar_star4(f"FX_V2_TagSparkle_{k}", 0.022 + (k % 3) * 0.006, mats["sparkle"] if k % 3 != 0 else mats["sparkle_mint"], col_fx)
        for k in range(1, 11)
    ]

    # SYSTEM 5: 3x Sleek Overwatch/Valorant Ground & Waist Radial Sonar Waves + Razor-Sleek Vertical Body Scan Band!
    sonar_ground_waves = [create_radial_sonar_disc(f"FX_V2_SonarGroundWave_{k}", 0.22, 0.50, 0.032, mats["sonar_wave"], col_fx) for k in range(1, 4)]
    sonar_waist_waves = [create_radial_sonar_disc(f"FX_V2_SonarWaistWave_{k}", 0.26, 0.44, 0.024, mats["sonar_wave"], col_fx) for k in range(1, 4)]
    body_scan_band = create_body_scan_cylinder("FX_V2_BodyRevealScan", 0.30, 0.085, mats["body_scan"], col_fx)

    # SYSTEM 6: Handcrafted Compact Salagubang Beetle-Wing Diamond Tag Crest!
    tag_crest = create_salagubang_tag_crest("FX_V2_SalagubangTagCrest", mats["tag_crest"], mats["sparkle"], col_fx)
    crest_halo_arcs = [create_uv_ribbon_arc(f"FX_V2_TagCrestHalo_{k}", 0.16, 0.015, 130.0, 0.0, 0.0, mats["ribbon_gold"], col_fx) for k in range(2)]

    # ==========================================================================
    # KEYFRAME EVERY VFX SYSTEM CLEANLY ACROSS F001..F300
    # ==========================================================================
    key_frames = sorted(set(list(range(1, 301, 2)) + list(range(94, 114)) + list(range(174, 214)) + [1, 55, 56, 96, 97, 184, 185, 198, 199, 217, 235, 258, 282, 300]))

    launch_origin = beetle_pos[185] + beetle_fwd[185] * 0.12 + Vector((0.0, 0.0, 0.01))
    # Clear open-air origin 18cm ahead of Karding's launch palm so Takeoff Ring NEVER clips his cape/shoulder!
    takeoff_origin = palm_pos[98] + Vector((0.05, -0.18, 0.14))

    def hide_obj(ob, f):
        ob.scale = (0.0001, 0.0001, 0.0001)
        ob.keyframe_insert("scale", frame=f)

    def eval_polyline(pts, u):
        u = max(0.0, min(1.0, u))
        n = len(pts)
        scaled = u * (n - 1)
        idx = min(n - 2, int(scaled))
        frac = scaled - idx
        return pts[idx].lerp(pts[idx + 1], frac)

    for f in key_frames:
        # ----------------------------------------------------------------------
        # 1A. Equip Swirl Ribbon (F056-F096 around hovering palm Salagubang)
        # ----------------------------------------------------------------------
        if 56 <= f <= 96:
            fade = smoothstep((f - 56) / 8.0) * (1.0 - smoothstep((f - 90) / 6.0))
            equip_swirl.location = beetle_pos[f] + Vector((0.0, 0.0, -0.01))
            equip_swirl.rotation_euler = (math.radians(16.0), math.radians(12.0), f * 0.24)
            s = max(0.0001, fade)
            equip_swirl.scale = (s, s, s)
            equip_swirl.keyframe_insert("location", frame=f)
            equip_swirl.keyframe_insert("rotation_euler", frame=f)
            equip_swirl.keyframe_insert("scale", frame=f)
        else:
            hide_obj(equip_swirl, f)

        # ----------------------------------------------------------------------
        # 1B. Launch Takeoff Sunlit Ring & Pollen Dust Burst (F097-F114)
        # ----------------------------------------------------------------------
        if 97 <= f <= 112:
            t = (f - 97) / 15.0
            takeoff_ring.location = takeoff_origin
            takeoff_ring.rotation_euler = (math.radians(16.0), math.radians(-10.0), f * 0.18)
            sr = max(0.0001, lerp(0.40, 1.35, ease_out_cubic(t)) * (1.0 - smoothstep((t - 0.62) / 0.38)))
            takeoff_ring.scale = (sr, sr, sr)
            takeoff_ring.keyframe_insert("location", frame=f)
            takeoff_ring.keyframe_insert("rotation_euler", frame=f)
            takeoff_ring.keyframe_insert("scale", frame=f)
            for idx, tp in enumerate(takeoff_puffs):
                ang = idx * (2.0 * math.pi / len(takeoff_puffs)) + 0.4
                r = 0.04 + ease_out_cubic(t) * 0.18
                tp.location = takeoff_origin + Vector((math.cos(ang) * r, math.sin(ang) * r * 0.65, ease_out_cubic(t) * 0.14 + (idx % 2) * 0.035))
                sp = max(0.0001, (1.10 - t * 0.3) * (1.0 - smoothstep((t - 0.55) / 0.45)))
                tp.scale = (sp, sp, sp)
                tp.keyframe_insert("location", frame=f)
                tp.keyframe_insert("scale", frame=f)
        else:
            hide_obj(takeoff_ring, f)
            for tp in takeoff_puffs:
                hide_obj(tp, f)

        # ----------------------------------------------------------------------
        # 1C. Live Curved Tapered Flight Pollen Ribbon + 10 Twinkling Wake Sparkles (F098-F278)
        # ----------------------------------------------------------------------
        if 98 <= f <= 278:
            # Show ribbon dynamically while beetle is moving fast (outbound F098-F186 & recall F248-F278),
            # shrinking smoothly into a gentle golden hover-trail swirl while stationary!
            speed = (beetle_pos[min(300, f + 2)] - beetle_pos[max(1, f - 2)]).length
            ribbon_vis = smoothstep((speed - 0.015) / 0.055)
            if ribbon_vis > 0.02:
                flight_ribbon.scale = (1.0, 1.0, 1.0)
                flight_ribbon.keyframe_insert("scale", frame=f)
                r_pts = flight_ribbon.data.splines[0].points
                n_r = len(r_pts)
                for i in range(n_r):
                    # Point 0 = oldest tail (18 frames behind!), point n_r-1 = right behind beetle's tail!
                    frac_back = (n_r - 1 - i) / (n_r - 1)
                    lag_f = max(97, int(round(f - frac_back * 20.0)))
                    p_lag = beetle_pos[lag_f] - beetle_fwd[lag_f] * 0.07 + Vector((0.0, 0.0, 0.025 + math.sin(f * 0.35 + i * 0.6) * 0.012 * frac_back))
                    r_pts[i].co = (p_lag.x, p_lag.y, p_lag.z, 1.0)
                    r_pts[i].radius = (0.04 + 0.96 * (math.sin((i / (n_r - 1)) * math.pi) ** 0.7)) * ribbon_vis
                    r_pts[i].keyframe_insert("co", frame=f)
                    r_pts[i].keyframe_insert("radius", frame=f)
            else:
                hide_obj(flight_ribbon, f)

            # 10 twinkling golden & mint wake sparkles trailing cleanly behind moving Salagubang
            # (fades gently when hovering stationary so Beetle POV stays 100% clear during Pollen Dart shot!)
            hover_clear = smoothstep((speed - 0.012) / 0.045)
            for idx, ws in enumerate(wake_sparks):
                lag_f = max(97, f - (idx + 1) * 3)
                phase = f * 0.28 + idx * 1.4
                jitter = Vector((math.sin(phase) * 0.08, math.cos(phase * 0.8) * 0.06, math.sin(phase * 1.2) * 0.05 + 0.02))
                ws.location = beetle_pos[lag_f] - beetle_fwd[lag_f] * 0.09 + jitter
                ws.rotation_euler = (0.0, 0.0, phase)
                twinkle = 0.45 + 0.65 * abs(math.sin(f * 0.42 + idx * 0.95))
                fade_w = smoothstep((f - 98) / 8.0) * (1.0 - smoothstep((f - 270) / 8.0)) * hover_clear
                s = max(0.0001, twinkle * fade_w)
                ws.scale = (s, s, s)
                ws.keyframe_insert("location", frame=f)
                ws.keyframe_insert("rotation_euler", frame=f)
                ws.keyframe_insert("scale", frame=f)
        else:
            hide_obj(flight_ribbon, f)
            for ws in wake_sparks:
                hide_obj(ws, f)

        # ----------------------------------------------------------------------
        # 2. Luminous Signal Pulse Beads zipping along the Sinulid String (F175-F186)
        # ----------------------------------------------------------------------
        if 175 <= f <= 186 and f in tether_pts_by_f:
            t_pts = tether_pts_by_f[f]
            base_u = (f - 175) / 10.0
            for idx, sb in enumerate(signal_beads):
                u = base_u - idx * 0.14
                if 0.0 <= u <= 1.0:
                    p_now = eval_polyline(t_pts, u)
                    p_nxt = eval_polyline(t_pts, min(1.0, u + 0.03))
                    tang = (p_nxt - p_now)
                    sb.location = p_now
                    if tang.length > 1e-4:
                        sb.rotation_euler = tang.normalized().to_track_quat("Y", "Z").to_euler()
                    sc = 1.0 + 0.30 * math.sin(u * math.pi)
                    sb.scale = (sc, sc, sc)
                    sb.keyframe_insert("location", frame=f)
                    sb.keyframe_insert("rotation_euler", frame=f)
                    sb.keyframe_insert("scale", frame=f)
                else:
                    hide_obj(sb, f)
        else:
            for sb in signal_beads:
                hide_obj(sb, f)

        # ----------------------------------------------------------------------
        # 3. Muzzle Pop Ring + 3-Layer Hero Pollen Dart Projectile (F183-F199)
        # ----------------------------------------------------------------------
        if 185 <= f <= 192:
            mt = (f - 185) / 7.0
            muzzle_ring.location = launch_origin
            shot_dir = (jumong_chest - launch_origin).normalized()
            muzzle_ring.rotation_euler = shot_dir.to_track_quat("Z", "Y").to_euler()
            ms = max(0.0001, lerp(0.35, 1.35, ease_out_cubic(mt)) * (1.0 - smoothstep((mt - 0.50) / 0.50)))
            muzzle_ring.scale = (ms, ms, ms)
            muzzle_ring.keyframe_insert("location", frame=f)
            muzzle_ring.keyframe_insert("rotation_euler", frame=f)
            muzzle_ring.keyframe_insert("scale", frame=f)
        else:
            hide_obj(muzzle_ring, f)

        if 185 <= f <= 198:
            t = (f - 185) / 13.0
            arc = math.sin(t * math.pi) * 0.13
            pos = launch_origin.lerp(jumong_chest, t) + Vector((0.0, 0.0, arc))
            sc_d = lerp(0.65, 1.35, smoothstep(t * 2.2))

            dart_core.location = pos
            dart_core.rotation_euler = (f * 0.28, f * 0.35, f * 0.22)
            dart_core.scale = (sc_d, sc_d, sc_d)
            dart_core.keyframe_insert("location", frame=f)
            dart_core.keyframe_insert("rotation_euler", frame=f)
            dart_core.keyframe_insert("scale", frame=f)

            # Twin spiraling golden-mint swirl ribbons hugging the flying pollen dart!
            for sw, sgn_r, tilt in ((dart_swirl_a, 1.0, 32.0), (dart_swirl_b, -1.0, -38.0)):
                sw.location = pos
                sw.rotation_euler = (math.radians(tilt), math.radians(18.0 * sgn_r), f * 0.52 * sgn_r)
                sw.scale = (sc_d, sc_d, sc_d)
                sw.keyframe_insert("location", frame=f)
                sw.keyframe_insert("rotation_euler", frame=f)
                sw.keyframe_insert("scale", frame=f)

            # 6 sparkling comet-tail diamonds streaking behind the Pollen Dart!
            for idx, ds in enumerate(dart_sparks):
                lag = max(0.0, t - (idx + 1) * 0.075)
                p_l = launch_origin.lerp(jumong_chest, lag) + Vector((
                    math.sin(idx * 2.3 + f * 0.6) * 0.055,
                    math.cos(idx * 1.9 + f * 0.5) * 0.045,
                    math.sin(lag * math.pi) * 0.13 + math.cos(idx * 2.1 + f * 0.5) * 0.05,
                ))
                ds.location = p_l
                ds.rotation_euler = (f * 0.3, idx, f * 0.5)
                dss = max(0.0001, (1.25 - idx * 0.15) * (1.0 if lag > 0.005 else 0.0001))
                ds.scale = (dss, dss, dss)
                ds.keyframe_insert("location", frame=f)
                ds.keyframe_insert("rotation_euler", frame=f)
                ds.keyframe_insert("scale", frame=f)
        else:
            hide_obj(dart_core, f)
            hide_obj(dart_swirl_a, f)
            hide_obj(dart_swirl_b, f)
            for ds in dart_sparks:
                hide_obj(ds, f)

        # ----------------------------------------------------------------------
        # 4. Fresnel Shock-Dome + Twin Crossed Splash Ribbons + 8 Varied Pollen Cloud Puffs + 10 Clinging Sparkles!
        # ----------------------------------------------------------------------
        if 198 <= f <= 214:
            dt = (f - 198) / 16.0
            impact_dome.location = jumong_chest
            ds = max(0.0001, lerp(0.55, 3.65, ease_out_cubic(dt)) * (1.0 - smoothstep((dt - 0.58) / 0.42)))
            impact_dome.scale = (ds, ds, ds)
            impact_dome.keyframe_insert("location", frame=f)
            impact_dome.keyframe_insert("scale", frame=f)
        else:
            hide_obj(impact_dome, f)

        if 198 <= f <= 224:
            dt = (f - 198) / 26.0
            fade_s = 1.0 - smoothstep((dt - 0.55) / 0.45)
            for sw, tilt_x, tilt_y, sgn_r in ((splash_swirl_a, 24.0, -18.0, 1.0), (splash_swirl_b, -28.0, 22.0, -1.0)):
                sw.location = jumong_chest + Vector((0.0, 0.0, dt * 0.14))
                sw.rotation_euler = (math.radians(tilt_x), math.radians(tilt_y), dt * 3.8 * sgn_r)
                sc_sw = max(0.0001, lerp(0.45, 1.55, ease_out_cubic(dt)) * fade_s)
                sw.scale = (sc_sw, sc_sw, sc_sw)
                sw.keyframe_insert("location", frame=f)
                sw.keyframe_insert("rotation_euler", frame=f)
                sw.keyframe_insert("scale", frame=f)

            # 8 organic multi-lobe golden pollen cloud puffs billowing playfully up & out around Jumong!
            for idx, sp in enumerate(splash_puffs):
                ang = idx * (2.0 * math.pi / len(splash_puffs)) + 0.35
                rad = 0.08 + ease_out_cubic(dt) * (0.28 + (idx % 3) * 0.09)
                rise = ease_out_cubic(dt) * (0.22 + (idx % 2) * 0.14) - 0.04
                sp.location = jumong_chest + Vector((math.cos(ang) * rad, math.sin(ang) * rad * 0.72, rise))
                sp.rotation_euler = (f * 0.08 + idx, f * 0.11, idx * 0.7)
                sc_p = max(0.0001, (0.85 + (idx % 3) * 0.25) * smoothstep(dt * 4.5) * (1.0 - smoothstep((dt - 0.52) / 0.48)))
                sp.scale = (sc_p, sc_p, sc_p)
                sp.keyframe_insert("location", frame=f)
                sp.keyframe_insert("rotation_euler", frame=f)
                sp.keyframe_insert("scale", frame=f)
        else:
            hide_obj(splash_swirl_a, f)
            hide_obj(splash_swirl_b, f)
            for sp in splash_puffs:
                hide_obj(sp, f)

        # 10 clinging sparkling golden & mint stardust motes orbiting Jumong for the ENTIRE tag window (F199-F258)!
        if 199 <= f <= 258:
            fade_t = smoothstep((f - 199) / 6.0) * (1.0 - smoothstep((f - 246) / 12.0))
            for idx, ts in enumerate(tag_sparkles):
                ang = idx * (2.0 * math.pi / len(tag_sparkles)) + (f - 199) * (0.075 if idx % 2 == 0 else -0.06)
                rad = 0.24 + (idx % 3) * 0.075
                z_off = 0.28 + (idx / len(tag_sparkles)) * 0.62 + math.sin(f * 0.22 + idx) * 0.05
                ts.location = jumong_pos + Vector((math.cos(ang) * rad, math.sin(ang) * rad, z_off))
                ts.rotation_euler = (0.0, 0.0, f * 0.18 + idx)
                tw = 0.55 + 0.55 * abs(math.sin(f * 0.36 + idx * 1.1))
                sc_t = max(0.0001, tw * fade_t)
                ts.scale = (sc_t, sc_t, sc_t)
                ts.keyframe_insert("location", frame=f)
                ts.keyframe_insert("rotation_euler", frame=f)
                ts.keyframe_insert("scale", frame=f)
        else:
            for ts in tag_sparkles:
                hide_obj(ts, f)

        # ----------------------------------------------------------------------
        # 5. 3x Overwatch/Valorant Radial Ground & Waist Sonar Waves + Vertical Body Reveal Scan!
        # ----------------------------------------------------------------------
        ping_starts = (199, 217, 235)
        for idx, (gw, ww, p_start) in enumerate(zip(sonar_ground_waves, sonar_waist_waves, ping_starts)):
            if p_start <= f <= p_start + 22:
                pt = (f - p_start) / 22.0
                fade_p = smoothstep(pt * 6.0) * (1.0 - smoothstep((pt - 0.68) / 0.32))
                # Expanding radial ground tactical wave (0.30m -> 2.10m!)
                gw.location = jumong_ground + Vector((0.0, 0.0, 0.015))
                gw.rotation_euler = (0.0, 0.0, f * 0.06 + idx)
                gs = max(0.0001, lerp(0.55, 3.85, ease_out_cubic(pt)) * (1.0 if pt < 0.95 else 0.001))
                gw.scale = (gs, gs, max(0.0001, fade_p * 1.15))
                gw.keyframe_insert("location", frame=f)
                gw.keyframe_insert("rotation_euler", frame=f)
                gw.keyframe_insert("scale", frame=f)

                # Secondary lifted waist sonar ripple (offset by 3 frames for lush layered echo!)
                wt = max(0.0, min(1.0, (f - p_start - 2) / 18.0))
                fade_w = smoothstep(wt * 5.0) * (1.0 - smoothstep((wt - 0.62) / 0.38))
                ww.location = jumong_chest + Vector((0.0, 0.0, lerp(-0.08, 0.22, wt)))
                ww.rotation_euler = (math.radians(8.0), math.radians(-6.0), -f * 0.08)
                ws = max(0.0001, lerp(0.45, 2.55, ease_out_cubic(wt)) * (1.0 if wt > 0.01 and wt < 0.96 else 0.0001))
                ww.scale = (ws, ws, max(0.0001, fade_w * 1.1))
                ww.keyframe_insert("location", frame=f)
                ww.keyframe_insert("rotation_euler", frame=f)
                ww.keyframe_insert("scale", frame=f)
            else:
                hide_obj(gw, f)
                hide_obj(ww, f)

        # Vertical Golden Fresnel Body Reveal Scan Band sweeping up Jumong on EVERY ping pulse!
        active_scan = None
        for p_start in ping_starts:
            if p_start <= f <= p_start + 15:
                active_scan = (f - p_start) / 15.0
                break
        if active_scan is not None:
            st = active_scan
            body_scan_band.location = jumong_pos + Vector((0.0, 0.0, lerp(0.12, 0.96, ease_out_cubic(st))))
            body_scan_band.rotation_euler = (0.0, 0.0, f * 0.16)
            sb_s = max(0.0001, (1.05 - 0.15 * st) * smoothstep(st * 5.0) * (1.0 - smoothstep((st - 0.65) / 0.35)))
            body_scan_band.scale = (sb_s, sb_s, sb_s)
            body_scan_band.keyframe_insert("location", frame=f)
            body_scan_band.keyframe_insert("rotation_euler", frame=f)
            body_scan_band.keyframe_insert("scale", frame=f)
        else:
            hide_obj(body_scan_band, f)

        # ----------------------------------------------------------------------
        # 6. Handcrafted Compact Salagubang Beetle-Wing Diamond Tag Crest (F199-F258)
        # ----------------------------------------------------------------------
        if 199 <= f <= 258:
            pop_in = ease_out_cubic(min(1.0, (f - 199) / 6.0))
            fade_c = 1.0 - smoothstep((f - 246) / 12.0)
            pulse_c = 1.0 + 0.18 * abs(math.sin((f - 199) * (math.pi / 18.0)))
            bob_c = math.sin(f * 0.24) * 0.032

            tag_crest.location = jumong_overhead + Vector((0.0, 0.0, bob_c))
            # Face gently toward Hero showcase camera (+X/+Y) with proud slow subtle sway (never awkwardly edge-on!)
            tag_crest.rotation_euler = (0.0, 0.0, math.radians(26.0) + math.sin(f * 0.12) * math.radians(16.0))
            cs = max(0.0001, 1.05 * pop_in * fade_c * pulse_c)
            tag_crest.scale = (cs, cs, cs)
            tag_crest.keyframe_insert("location", frame=f)
            tag_crest.keyframe_insert("rotation_euler", frame=f)
            tag_crest.keyframe_insert("scale", frame=f)

            # Twin delicate orbiting golden lock-on arcs around the Salagubang Crest!
            for idx, ha in enumerate(crest_halo_arcs):
                ha.location = tag_crest.location
                ha.rotation_euler = (math.radians(78.0), math.radians(idx * 25.0), f * (0.14 if idx == 0 else -0.11) + idx * math.pi)
                hs = max(0.0001, 0.92 * pop_in * fade_c * pulse_c)
                ha.scale = (hs, hs, hs)
                ha.keyframe_insert("location", frame=f)
                ha.keyframe_insert("rotation_euler", frame=f)
                ha.keyframe_insert("scale", frame=f)
        else:
            hide_obj(tag_crest, f)
            for ha in crest_halo_arcs:
                hide_obj(ha, f)

    # Save updated scene cleanly!
    scene.frame_set(202)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    # Render 6 crisp EEVEE verification shots covering every upgraded VFX beat!
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    orig_cam = scene.camera
    orig_rx, orig_ry = scene.render.resolution_x, scene.render.resolution_y
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("v2_01_f102_takeoff_burst.png",     102, "CAM_Karding_CasterPOV"),
        ("v2_02_f148_flight_ribbon_hero.png",148, "CAM_Showcase_Hero"),
        ("v2_03_f182_string_signal_hero.png",182, "CAM_Showcase_Hero"),
        ("v2_04_f190_pollen_dart_beetle.png",190, "CAM_Beetle_POV"),
        ("v2_05_f202_impact_dome_splash.png",202, "CAM_Target_TaggedPOV"),
        ("v2_06_f222_sonar_waves_crest.png", 222, "CAM_Showcase_Hero"),
    ]
    for fname, frame, cname in shots:
        scene.frame_set(frame)
        scene.camera = bpy.data.objects[cname]
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    scene.camera = orig_cam
    scene.render.resolution_x = orig_rx
    scene.render.resolution_y = orig_ry
    scene.frame_set(202)
    bpy.context.view_layer.update()
    print("VFX_V2_UPGRADE_COMPLETE:", len(col_fx.objects), "FX objects saved to", OUT_BLEND)


if __name__ == "__main__":
    upgrade_scene_vfx()
