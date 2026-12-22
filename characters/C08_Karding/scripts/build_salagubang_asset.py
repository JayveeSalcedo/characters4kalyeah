"""
Build C08 Karding Skill 1 Hero Sidekick: Authentic Glossy Black Salagubang (Option A — V2 Polished)
and Classic Turned-Wood Karete Thread Spool in Blender 5.3.

Visual polish pass addressing every lookdev critique against Option A reference:
1. True deep polished jet-black obsidian shell (crisp Fresnel rim, not washed-out grey).
2. Properly splayed outward/upward gull-wing elytra with zero interpenetration + full dorsal coverage when closed.
3. Solid, charming DIY kraft-cardboard superhero domino mask with almond eye cutouts & full nose bridge.
4. Sculpted dark espresso-mahogany segmented scarab sternites + articulated spiny legs w/ cute forked tarsal claws.
5. Delicate authentic thin cotton sinulid waist tie hugging tightly to the body contour with zero gap.
6. Rich AgX-safe saturated honey-gold puffy pollen orb + floating stardust motes + sleek golden sonar rings.
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector, Euler

MM = 0.001
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KARDING_DIR = os.path.dirname(SCRIPT_DIR)
OUT_BLEND = os.path.join(KARDING_DIR, "SK_Prop_Salagubang.blend")
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/salagubang_lookdev"

SPOOL_H = 62.0 * MM
SPOOL_R_FLANGE = 25.0 * MM
SPOOL_R_CORE = 16.5 * MM


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = 30
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = 0.05


def ensure_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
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


def make_mat_obsidian():
    """Deep polished jet-black obsidian Salagubang carapace with crisp edge sheen & subtle micro-pits."""
    mat = bpy.data.materials.new("MAT_Salagubang_ObsidianShell")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14

    pow_node = nt.nodes.new("ShaderNodeMath")
    pow_node.operation = "POWER"
    pow_node.inputs[1].default_value = 3.2
    nt.links.new(lw.outputs["Facing"], pow_node.inputs[0])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (0.004, 0.0045, 0.006, 1.0)  # true obsidian black!
    mix_col.inputs["B"].default_value = (0.055, 0.068, 0.090, 1.0)   # crisp narrow sky rim
    nt.links.new(pow_node.outputs["Value"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 55.0
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.30
    ramp_r.color_ramp.elements[0].color = (0.11, 0.11, 0.11, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.80
    ramp_r.color_ramp.elements[1].color = (0.22, 0.22, 0.22, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.045
    bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Specular IOR Level"].default_value = 0.75
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.05
    return mat


def make_mat_mahogany():
    """Rich dark espresso-mahogany segmented scarab underbelly, spiny legs & fan antennae."""
    mat = bpy.data.materials.new("MAT_Salagubang_MahoganyChitin")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.015

    # Procedural subtle belly-segment banding along Y so abdominal plates pop cleanly
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 26.0
    wave.inputs["Distortion"].default_value = 0.3
    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])

    mix_band = nt.nodes.new("ShaderNodeMix")
    mix_band.data_type = "RGBA"
    mix_band.inputs["A"].default_value = (0.026, 0.008, 0.004, 1.0)  # deep espresso segment crevice
    mix_band.inputs["B"].default_value = (0.095, 0.032, 0.014, 1.0)  # rich warm mahogany chitin
    nt.links.new(wave.outputs["Fac"], mix_band.inputs["Factor"])

    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.65
    nt.links.new(mix_band.outputs["Result"], mix_ao.inputs["A"])
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Metallic"].default_value = 0.08
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.72
    bsdf.inputs["Coat Roughness"].default_value = 0.10
    return mat


def make_mat_cardboard_mask():
    """Warm hand-cut tan kraft-cardboard superhero domino mask matching Karding."""
    mat = bpy.data.materials.new("MAT_Salagubang_CardboardMask")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 95.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.38, 0.23, 0.11, 1.0)
    mix.inputs["B"].default_value = (0.54, 0.35, 0.18, 1.0)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0012
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Specular IOR Level"].default_value = 0.22
    return mat


def make_mat_rubber_strap():
    mat = bpy.data.materials.new("MAT_Salagubang_RubberStrap")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.10, 0.055, 0.030, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
    return mat


def make_mat_eye_iris():
    mat = bpy.data.materials.new("MAT_Salagubang_EyeDark")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.008, 0.005, 0.004, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.015
    return mat


def make_mat_eye_catchlight():
    mat = bpy.data.materials.new("MAT_Salagubang_EyeSpark")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.99, 0.95, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.98, 0.92, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.2
    bsdf.inputs["Roughness"].default_value = 0.05
    return mat


def make_mat_hindwing():
    """Translucent warm smoky-amber scarab flight wing membrane."""
    mat = bpy.data.materials.new("MAT_Salagubang_Hindwing")
    mat.surface_render_method = "BLENDED"
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.68, 0.42, 0.14, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Specular IOR Level"].default_value = 0.78
    bsdf.inputs["Alpha"].default_value = 0.50
    bsdf.inputs["Emission Color"].default_value = (0.95, 0.62, 0.18, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.22
    return mat


def make_mat_wing_vein():
    mat = bpy.data.materials.new("MAT_Salagubang_WingVein")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.12, 0.050, 0.015, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.32
    return mat


def make_mat_sinulid():
    """Warm natural cream-ivory cotton sinulid thread."""
    mat = bpy.data.materials.new("MAT_Salagubang_Sinulid")
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.71, 0.57, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Sheen Weight"].default_value = 0.35
    return mat


def make_mat_wood_spool():
    """Warm natural turned-wood Filipino karete thread spool matching Option A."""
    mat = bpy.data.materials.new("MAT_Karete_Wood")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (3.0, 3.0, 14.0)
    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = "Z"
    wave.inputs["Scale"].default_value = 8.0
    wave.inputs["Distortion"].default_value = 3.5
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.20, 0.11, 0.048, 1.0)
    mix.inputs["B"].default_value = (0.44, 0.27, 0.12, 1.0)
    nt.links.new(wave.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Roughness"].default_value = 0.56
    return mat


def make_mat_pollen_orb():
    """AgX-calibrated lush fluffy honey-gold pollen cloud with visible sunlit shading & warm glow."""
    mat = bpy.data.materials.new("MAT_FX_Salagubang_PollenOrb")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (1.0, 0.52, 0.03, 1.0)   # rich warm honey-gold core
    mix.inputs["B"].default_value = (1.0, 0.85, 0.18, 1.0)   # bright sunlit buttercup rim
    nt.links.new(lw.outputs["Facing"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Emission Color"])

    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Emission Strength"].default_value = 0.65
    return mat


def make_mat_sonar_ring():
    """Warm golden-amber glowing sonar ping ring matching Option A."""
    mat = bpy.data.materials.new("MAT_FX_Salagubang_SonarRing")
    mat.surface_render_method = "BLENDED"
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.65, 0.08, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.68, 0.10, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.6
    bsdf.inputs["Alpha"].default_value = 0.78
    bsdf.inputs["Roughness"].default_value = 0.20
    return mat


def add_tube_segment(bm, pts, radii, segs=8, cap_start=True, cap_end=True, mat_idx=0):
    """Build a clean manifold quad-strip tube along 3D points."""
    rings = []
    n_pts = len(pts)
    prev_up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        if i == 0:
            tangent = (pts[1] - pts[0]).normalized()
        elif i == n_pts - 1:
            tangent = (pts[-1] - pts[-2]).normalized()
        else:
            tangent = (pts[i + 1] - pts[i - 1]).normalized()
        ref = Vector((1, 0, 0)) if abs(tangent.dot(prev_up)) > 0.96 else prev_up
        side = tangent.cross(ref).normalized()
        up = side.cross(tangent).normalized()
        prev_up = up

        r = radii[i]
        ring = []
        for s in range(segs):
            ang = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(p + (math.cos(ang) * side + math.sin(ang) * up) * r))
        rings.append(ring)

    for i in range(n_pts - 1):
        r0, r1 = rings[i], rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_idx

    if cap_start:
        c = bm.verts.new(pts[0] - (pts[1] - pts[0]).normalized() * (radii[0] * 0.45))
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[0][sn], rings[0][s], c))
            f.material_index = mat_idx

    if cap_end:
        c = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * (radii[-1] * 0.45))
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[-1][s], rings[-1][sn], c))
            f.material_index = mat_idx


def create_ellipsoid_part(name, rx, ry, rz, center, segs=20, rings=14, deform_fn=None, mat=None, col=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co.x * rx, v.co.y * ry, v.co.z * rz
        if deform_fn:
            x, y, z = deform_fn(x, y, z, v.co.x, v.co.y, v.co.z)
        v.co = Vector((x, y, z)) + Vector(center)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    obj = bpy.data.objects.new(name, me)
    if mat:
        obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_salagubang_parts(col, mats):
    """
    Build all anatomical parts of Option A Glossy Black Salagubang (V2).
    Beetle faces -Y, +Z up, centered around Z=0.052m.
    """
    parts = {}

    # 1. STOUT PEAR-SHAPED SEGMENTED MAHOGANY ABDOMEN (sits cleanly beneath closed elytra!)
    def deform_abdomen(x, y, z, ux, uy, uz):
        # Authentic pear widening slightly toward back (+Y)
        pear = 1.0 + 0.12 * uy - 0.08 * (uy ** 2)
        x *= pear
        # Sculpted horizontal overlapping scarab sternite grooves on sides & belly!
        if uz < 0.35:
            groove = abs(math.sin((uy + 0.65) * 8.5))
            indent = (1.0 - groove ** 0.35) * (2.4 * MM)
            r_xy = max(1e-5, math.hypot(x, z))
            scale_in = max(0.82, 1.0 - indent / r_xy)
            x *= scale_in
            z *= scale_in
        if uz < 0.0:
            z *= 0.88
        # Slight upward curve at pygidium tail (+Y)
        z += max(0.0, uy) * (6.0 * MM)
        return x, y, z

    abdomen = create_ellipsoid_part(
        "SM_Salagubang_Abdomen",
        rx=42.5 * MM, ry=61.0 * MM, rz=35.5 * MM,
        center=(0.0, 20.0 * MM, 47.0 * MM),
        segs=24, rings=16, deform_fn=deform_abdomen,
        mat=mats["mahogany"], col=col,
    )
    parts["body"] = [abdomen]

    # 2. GLOSSY JET-BLACK PRONOTUM (broad domed scarab thorax armor behind head)
    def deform_pronotum(x, y, z, ux, uy, uz):
        taper = 1.0 + 0.16 * uy - 0.14 * max(0.0, -uy)
        x *= taper
        if uz > 0:
            z *= 1.12
        else:
            z *= 0.66
        if uy < 0:
            z -= (-uy) * (6.5 * MM)
        return x, y, z

    pronotum = create_ellipsoid_part(
        "SM_Salagubang_Pronotum",
        rx=43.5 * MM, ry=33.0 * MM, rz=32.0 * MM,
        center=(0.0, -32.0 * MM, 60.0 * MM),
        segs=22, rings=14, deform_fn=deform_pronotum,
        mat=mats["obsidian"], col=col,
    )
    parts["body"].append(pronotum)

    # 3. GLOSSY BLACK SCUTELLUM V-SHIELD (authentic scarab triangle between elytra roots)
    def deform_scutellum(x, y, z, ux, uy, uz):
        x *= max(0.20, 1.0 - max(0.0, uy) * 0.78)
        return x, y, z

    scutellum = create_ellipsoid_part(
        "SM_Salagubang_Scutellum",
        rx=12.0 * MM, ry=13.5 * MM, rz=7.0 * MM,
        center=(0.0, -2.0 * MM, 82.0 * MM),
        segs=12, rings=8, deform_fn=deform_scutellum,
        mat=mats["obsidian"], col=col,
    )
    parts["body"].append(scutellum)

    # 4. COMPACT GLOSSY BLACK HEAD + CUTE CLYPEUS SNOUT + EXPRESSIVE PIXAR EYES + SOLID DOMINO MASK
    def deform_head(x, y, z, ux, uy, uz):
        if uy < -0.2:
            x *= 0.90
            z *= 0.88
        return x, y, z

    head_mesh = create_ellipsoid_part(
        "SM_Salagubang_Head",
        rx=30.0 * MM, ry=26.5 * MM, rz=25.5 * MM,
        center=(0.0, -61.0 * MM, 55.0 * MM),
        segs=18, rings=12, deform_fn=deform_head,
        mat=mats["obsidian"], col=col,
    )

    snout = create_ellipsoid_part(
        "SM_Salagubang_Clypeus",
        rx=16.0 * MM, ry=12.0 * MM, rz=8.5 * MM,
        center=(0.0, -81.5 * MM, 43.5 * MM),
        segs=14, rings=10,
        mat=mats["mahogany"], col=col,
    )

    # Cute curved maxillary palps beneath snout (matching Option A)
    bm_palp = bmesh.new()
    for sgn in (-1.0, 1.0):
        pts = [
            Vector((sgn * 9.0 * MM, -84.0 * MM, 42.0 * MM)),
            Vector((sgn * 15.0 * MM, -90.0 * MM, 40.5 * MM)),
            Vector((sgn * 19.5 * MM, -93.0 * MM, 41.8 * MM)),
        ]
        add_tube_segment(bm_palp, pts, [2.3 * MM, 1.8 * MM, 1.2 * MM], segs=8)
    bmesh.ops.recalc_face_normals(bm_palp, faces=bm_palp.faces[:])
    me_palp = bpy.data.meshes.new("SM_Salagubang_Palps")
    bm_palp.to_mesh(me_palp)
    bm_palp.free()
    set_smooth_mesh(me_palp)
    palps = bpy.data.objects.new("SM_Salagubang_Palps", me_palp)
    palps.data.materials.append(mats["mahogany"])
    link_obj(palps, col)

    # Expressive Pixar Eyes + crisp dual catchlights
    eye_objs = []
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        eye = create_ellipsoid_part(
            f"SM_Salagubang_Eye_{side}",
            rx=9.4 * MM, ry=8.5 * MM, rz=9.8 * MM,
            center=(sgn * 15.2 * MM, -79.5 * MM, 57.5 * MM),
            segs=16, rings=12,
            mat=mats["eye_dark"], col=col,
        )
        spark1 = create_ellipsoid_part(
            f"SM_Salagubang_EyeSpark1_{side}",
            rx=2.7 * MM, ry=2.0 * MM, rz=2.9 * MM,
            center=(sgn * 15.2 * MM + 2.8 * MM, -86.6 * MM, 60.8 * MM),
            segs=10, rings=8,
            mat=mats["eye_spark"], col=col,
        )
        spark2 = create_ellipsoid_part(
            f"SM_Salagubang_EyeSpark2_{side}",
            rx=1.2 * MM, ry=1.1 * MM, rz=1.2 * MM,
            center=(sgn * 15.2 * MM - 2.3 * MM, -86.8 * MM, 54.8 * MM),
            segs=8, rings=6,
            mat=mats["eye_spark"], col=col,
        )
        eye_objs.extend([eye, spark1, spark2])

    mask_obj = build_cardboard_domino_mask(col, mats["cardboard"])
    strap_obj = build_mask_rubber_strap(col, mats["strap"])
    parts["head"] = [head_mesh, snout, palps, mask_obj, strap_obj] + eye_objs

    # 5. FLARED 3-BLADE LAMELLATE ANTENNAE (L & R)
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        parts[f"antenna_{side}"] = [build_lamellate_antenna(f"SM_Salagubang_Antenna_{side.upper()}", sgn, col, mats["mahogany"])]

    # 6. GLOSSY JET-BLACK OUTER WING SHELLS (ELYTRA L & R — full clean wrap over abdomen!)
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        parts[f"elytron_{side}"] = [build_elytron_shell(f"SM_Salagubang_Elytron_{side.upper()}", sgn, col, mats["obsidian"])]

    # 7. TRANSLUCENT AMBER-BROWN VEINED HINDWINGS (L & R)
    for side, sgn in (("l", 1.0), ("r", -1.0)):
        w_mem, w_veins = build_hindwing(f"SM_Salagubang_Hindwing_{side.upper()}", sgn, col, mats["hindwing"], mats["wing_vein"])
        parts[f"wing_{side}"] = [w_mem, w_veins]

    # 8. SIX ARTICULATED SPINY MAHOGANY SCARAB LEGS WITH CUTE FORKED TARSAL FEET
    leg_configs = [
        ("leg_f_l",  1.0, Vector(( 22*MM, -40*MM, 33*MM)), Vector(( 39*MM, -62*MM, 25*MM)), Vector(( 35*MM, -78*MM,  9*MM)), Vector(( 30*MM, -88*MM,  2*MM))),
        ("leg_f_r", -1.0, Vector((-22*MM, -40*MM, 33*MM)), Vector((-39*MM, -62*MM, 25*MM)), Vector((-35*MM, -78*MM,  9*MM)), Vector((-30*MM, -88*MM,  2*MM))),
        ("leg_m_l",  1.0, Vector(( 30*MM,  -4*MM, 27*MM)), Vector(( 50*MM, -10*MM, 18*MM)), Vector(( 45*MM,  -6*MM,  1*MM)), Vector(( 49*MM,  -1*MM, -7*MM))),
        ("leg_m_r", -1.0, Vector((-30*MM,  -4*MM, 27*MM)), Vector((-50*MM, -10*MM, 18*MM)), Vector((-45*MM,  -6*MM,  1*MM)), Vector((-49*MM,  -1*MM, -7*MM))),
        ("leg_b_l",  1.0, Vector(( 28*MM,  34*MM, 28*MM)), Vector(( 52*MM,  52*MM, 19*MM)), Vector(( 48*MM,  72*MM,  3*MM)), Vector(( 54*MM,  86*MM, -5*MM))),
        ("leg_b_r", -1.0, Vector((-28*MM,  34*MM, 28*MM)), Vector((-52*MM,  52*MM, 19*MM)), Vector((-48*MM,  72*MM,  3*MM)), Vector((-54*MM,  86*MM, -5*MM))),
    ]
    for bname, sgn, p0, p1, p2, p3 in leg_configs:
        parts[bname] = [build_scarab_leg(f"SM_Salagubang_{bname}", sgn, p0, p1, p2, p3, col, mats["mahogany"])]

    # 9. DELICATE AUTHENTIC THIN COTTON SINULID WAIST TIE HUGGING BODY CONTOUR
    parts["body"].append(build_waist_sinulid_knot(col, mats["sinulid"]))

    return parts


def build_cardboard_domino_mask(col, mat):
    """
    Solid, heroic hand-cut kraft-cardboard superhero domino mask (Option A match!) with:
    - Smooth wide forehead & cheek body (NOT skinny glasses rings!),
    - Clean nose bridge (zero collapsed/degenerate verts!),
    - Crisp almond eye cutouts framing the glossy Pixar eyes!
    """
    bm = bmesh.new()
    eye_cx = 15.2 * MM
    eye_cz = 57.5 * MM
    r_in_x = 9.0 * MM
    r_in_z = 8.4 * MM

    def wrap_to_face(u, v_z, thick_off=0.0):
        ang = u / (34.5 * MM)
        rad = 32.5 * MM + thick_off
        dz = v_z - 56.0 * MM
        rad -= (dz * dz) / (175.0 * MM)
        x = math.sin(ang) * rad
        y = -57.2 * MM - math.cos(ang) * rad
        return Vector((x, y, v_z))

    # 24 smooth steps around one eye hole; outer edge traces a wide classic superhero domino mask half (u >= 0)
    n_seg = 24
    inner_l = []
    outer_l = []
    for i in range(n_seg):
        a = 2.0 * math.pi * i / n_seg
        ca, sa = math.cos(a), math.sin(a)
        iu = eye_cx + ca * r_in_x
        iz = eye_cz + sa * r_in_z

        # Broad heroic domino mask silhouette with solid thick brow, temple wings & cheek wrap!
        ou = eye_cx + ca * (22.5 * MM)
        oz = eye_cz + sa * (17.5 * MM)

        # Upward superhero temple flare on outer-upper corner
        if ca > 0.15 and sa > -0.15:
            ou += ca * (3.0 * MM)
            oz += max(0.0, sa) * ca * (3.2 * MM)

        # Clean nose-bridge centerline (u = 0) with strictly monotonic Z spacing (zero degenerate faces!)
        if ou < 0.0:
            ou = 0.0
            # Wide solid bridge: spans roughly [48.5mm .. 69.5mm] with gentle nose dip at bottom
            oz = eye_cz + sa * (11.5 * MM) + (1.2 * MM if sa < 0 else 0.0)

        inner_l.append((iu, iz))
        outer_l.append((ou, oz))

    def build_half(sgn):
        f_in = [bm.verts.new(wrap_to_face(sgn * u, z, 2.3 * MM)) for (u, z) in inner_l]
        f_out = [bm.verts.new(wrap_to_face(sgn * u, z, 2.3 * MM)) for (u, z) in outer_l]
        b_in = [bm.verts.new(wrap_to_face(sgn * u, z, -0.4 * MM)) for (u, z) in inner_l]
        b_out = [bm.verts.new(wrap_to_face(sgn * u, z, -0.4 * MM)) for (u, z) in outer_l]

        for i in range(n_seg):
            jn = (i + 1) % n_seg
            on_bridge = (outer_l[i][0] < 1e-5 and outer_l[jn][0] < 1e-5)
            if sgn > 0:
                bm.faces.new((f_in[i], f_out[i], f_out[jn], f_in[jn]))
                bm.faces.new((b_in[jn], b_out[jn], b_out[i], b_in[i]))
                bm.faces.new((f_in[jn], b_in[jn], b_in[i], f_in[i]))
                if not on_bridge:
                    bm.faces.new((f_out[i], b_out[i], b_out[jn], f_out[jn]))
            else:
                bm.faces.new((f_in[jn], f_out[jn], f_out[i], f_in[i]))
                bm.faces.new((b_in[i], b_out[i], b_out[jn], b_in[jn]))
                bm.faces.new((f_in[i], b_in[i], b_in[jn], f_in[jn]))
                if not on_bridge:
                    bm.faces.new((f_out[jn], b_out[jn], b_out[i], f_out[i]))

    build_half(1.0)
    build_half(-1.0)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.25 * MM)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

    me = bpy.data.meshes.new("SM_Salagubang_CardboardMask")
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me, angle_deg=42.0)
    obj = bpy.data.objects.new("SM_Salagubang_CardboardMask", me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_mask_rubber_strap(col, mat):
    bm = bmesh.new()
    pts = []
    n = 24
    for i in range(n):
        t = i / (n - 1)
        ang = math.radians(66.0) + t * math.radians(228.0)
        x = math.sin(ang) * (33.5 * MM)
        y = -59.5 * MM - math.cos(ang) * (29.5 * MM)
        z = 59.0 * MM + math.sin(t * math.pi) * (2.5 * MM)
        pts.append(Vector((x, y, z)))
    add_tube_segment(bm, pts, [1.4 * MM] * len(pts), segs=8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("SM_Salagubang_MaskStrap")
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    obj = bpy.data.objects.new("SM_Salagubang_MaskStrap", me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_lamellate_antenna(name, sgn, col, mat):
    """Authentic Philippine Salagubang curved stalk with wide charming 3-blade fan tip."""
    bm = bmesh.new()
    base = Vector((sgn * 13.0 * MM, -73.0 * MM, 72.5 * MM))
    mid = Vector((sgn * 20.5 * MM, -83.5 * MM, 84.0 * MM))
    tip = Vector((sgn * 26.5 * MM, -89.5 * MM, 92.5 * MM))
    add_tube_segment(bm, [base, mid, tip], [2.2 * MM, 1.8 * MM, 1.6 * MM], segs=8)

    # Wide charming 3-blade lamellate June beetle fan!
    for fa in (-0.42, 0.0, 0.42):
        d = Vector((sgn * 0.92, -0.45 - abs(fa) * 0.15, 0.42 + fa * 0.85)).normalized()
        p1 = tip + d * (6.8 * MM)
        p2 = tip + d * (14.2 * MM)
        add_tube_segment(bm, [tip, p1, p2], [1.3 * MM, 2.7 * MM, 1.4 * MM], segs=8)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_elytron_shell(name, sgn, col, mat):
    """
    Full-coverage glossy obsidian outer wing shell (elytron) covering the entire dorsal
    abdomen cleanly when closed, and lifting outward into Option A gull-wings in flight!
    """
    bm = bmesh.new()
    nu, nv = 12, 16
    top_grid, bot_grid = [], []
    shell_thick = 2.8 * MM

    for j in range(nv + 1):
        v = j / nv
        row_t, row_b = [], []
        # Smooth continuous organic almond-oval width envelope (zero rectangular corner step!)
        w_env = (math.sin(v * math.pi) ** 0.52) * (0.85 + 0.15 * math.sin(v * math.pi))
        if v == 0.0 or v == 1.0:
            w_env = 0.18 if v == 0.0 else 0.12
        y = -6.0 * MM + v * (96.0 * MM)
        z_spine = 84.5 * MM + math.sin(v * math.pi) * (8.5 * MM) - (v ** 2.1) * (36.0 * MM)

        for i in range(nu + 1):
            u = i / nu
            ang = u * math.radians(88.0)
            lat = math.sin(ang) * (48.0 * MM) * w_env
            drop = (1.0 - math.cos(ang)) * (41.0 * MM) * (0.48 + 0.52 * w_env)
            # Subtle authentic scarab longitudinal ridges
            striation = math.sin(u * math.pi * 7.0) * (0.38 * MM) * math.sin(v * math.pi)
            x = sgn * (0.8 * MM + lat)
            z = z_spine - drop + striation

            nrm = Vector((sgn * math.sin(ang), (v - 0.35) * 0.32, math.cos(ang))).normalized()
            pt_top = Vector((x, y, z))
            pt_bot = pt_top - nrm * shell_thick
            row_t.append(bm.verts.new(pt_top))
            row_b.append(bm.verts.new(pt_bot))
        top_grid.append(row_t)
        bot_grid.append(row_b)

    for j in range(nv):
        for i in range(nu):
            a, b, c, d = top_grid[j][i], top_grid[j][i + 1], top_grid[j + 1][i + 1], top_grid[j + 1][i]
            ba, bb, bc, bd = bot_grid[j][i], bot_grid[j][i + 1], bot_grid[j + 1][i + 1], bot_grid[j + 1][i]
            if sgn > 0:
                bm.faces.new((a, d, c, b))
                bm.faces.new((ba, bb, bc, bd))
            else:
                bm.faces.new((a, b, c, d))
                bm.faces.new((ba, bd, bc, bb))

    for i in range(nu):
        t0, t1, b0, b1 = top_grid[0][i], top_grid[0][i + 1], bot_grid[0][i], bot_grid[0][i + 1]
        bm.faces.new((t0, t1, b1, b0) if sgn > 0 else (t1, t0, b0, b1))
        t0, t1, b0, b1 = top_grid[nv][i], top_grid[nv][i + 1], bot_grid[nv][i], bot_grid[nv][i + 1]
        bm.faces.new((t1, t0, b0, b1) if sgn > 0 else (t0, t1, b1, b0))
    for j in range(nv):
        t0, t1, b0, b1 = top_grid[j][0], top_grid[j + 1][0], bot_grid[j][0], bot_grid[j + 1][0]
        bm.faces.new((t1, t0, b0, b1) if sgn > 0 else (t0, t1, b1, b0))
        t0, t1, b0, b1 = top_grid[j][nu], top_grid[j + 1][nu], bot_grid[j][nu], bot_grid[j + 1][nu]
        bm.faces.new((t0, t1, b1, b0) if sgn > 0 else (t1, t0, b0, b1))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me, angle_deg=55.0)
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_hindwing(name, sgn, col, mat_mem, mat_vein):
    """Graceful translucent warm-amber veined scarab flight wing."""
    hinge = Vector((sgn * 16.0 * MM, -4.0 * MM, 76.0 * MM))
    wing_len = 136.0 * MM
    wing_chord = 52.0 * MM

    bm = bmesh.new()
    nu, nv = 14, 7
    top_g, bot_g = [], []
    for i in range(nu + 1):
        u = i / nu
        lead_y = -6.0 * MM * math.sin(u * math.pi * 0.85) + u * (24.0 * MM)
        chord = wing_chord * (math.sin(max(0.06, u) * math.pi) ** 0.55)
        span_x = sgn * (u * wing_len)
        arch_z = math.sin(u * math.pi * 0.85) * (9.0 * MM) - (u ** 1.8) * (4.0 * MM)

        rt, rb = [], []
        for j in range(nv + 1):
            v = j / nv
            y = hinge.y + lead_y + v * chord
            x = hinge.x + span_x
            camber = math.sin(v * math.pi) * (3.5 * MM) * math.sin(u * math.pi)
            z = hinge.z + arch_z + camber
            thick = 0.55 * MM * (1.0 - 0.50 * u)
            rt.append(bm.verts.new(Vector((x, y, z + thick))))
            rb.append(bm.verts.new(Vector((x, y, z - thick))))
        top_g.append(rt)
        bot_g.append(rb)

    for i in range(nu):
        for j in range(nv):
            a, b, c, d = top_g[i][j], top_g[i + 1][j], top_g[i + 1][j + 1], top_g[i][j + 1]
            ba, bb, bc, bd = bot_g[i][j], bot_g[i + 1][j], bot_g[i + 1][j + 1], bot_g[i][j + 1]
            if sgn > 0:
                bm.faces.new((a, d, c, b))
                bm.faces.new((ba, bb, bc, bd))
            else:
                bm.faces.new((a, b, c, d))
                bm.faces.new((ba, bd, bc, bb))

    for i in range(nu):
        for edge_j, flip in ((0, True), (nv, False)):
            t0, t1, b0, b1 = top_g[i][edge_j], top_g[i + 1][edge_j], bot_g[i][edge_j], bot_g[i + 1][edge_j]
            bm.faces.new((t0, t1, b1, b0) if (sgn > 0) == flip else (t1, t0, b0, b1))
    for j in range(nv):
        for edge_i, flip in ((0, False), (nu, True)):
            t0, t1, b0, b1 = top_g[edge_i][j], top_g[edge_i][j + 1], bot_g[edge_i][j], bot_g[edge_i][j + 1]
            bm.faces.new((t0, t1, b1, b0) if (sgn > 0) == flip else (t1, t0, b0, b1))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    wing_mem = bpy.data.objects.new(name, me)
    wing_mem.data.materials.append(mat_mem)
    wing_mem.visible_shadow = False
    link_obj(wing_mem, col)

    bm_v = bmesh.new()
    def wing_pt(u, v):
        lead_y = -6.0 * MM * math.sin(u * math.pi * 0.85) + u * (24.0 * MM)
        chord = wing_chord * (math.sin(max(0.06, u) * math.pi) ** 0.55)
        span_x = sgn * (u * wing_len)
        arch_z = math.sin(u * math.pi * 0.85) * (9.0 * MM) - (u ** 1.8) * (4.0 * MM)
        camber = math.sin(v * math.pi) * (3.5 * MM) * math.sin(u * math.pi)
        return Vector((hinge.x + span_x, hinge.y + lead_y + v * chord, hinge.z + arch_z + camber + 0.4 * MM))

    vein_paths = [
        [(0.02, 0.05), (0.28, 0.06), (0.58, 0.09), (0.86, 0.18), (0.96, 0.34)],
        [(0.18, 0.12), (0.44, 0.34), (0.72, 0.56), (0.88, 0.72)],
        [(0.10, 0.25), (0.34, 0.56), (0.56, 0.82)],
        [(0.05, 0.42), (0.22, 0.75), (0.34, 0.92)],
    ]
    for vp in vein_paths:
        pts = [wing_pt(u, v) for (u, v) in vp]
        rads = [1.35 * MM * (1.0 - 0.55 * (k / max(1, len(vp) - 1))) for k in range(len(vp))]
        add_tube_segment(bm_v, pts, rads, segs=6)
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces[:])
    me_v = bpy.data.meshes.new(name + "_Veins")
    bm_v.to_mesh(me_v)
    bm_v.free()
    set_smooth_mesh(me_v)
    wing_veins = bpy.data.objects.new(name + "_Veins", me_v)
    wing_veins.data.materials.append(mat_vein)
    wing_veins.visible_shadow = False
    link_obj(wing_veins, col)

    return wing_mem, wing_veins


def build_scarab_leg(name, sgn, p0, p1, p2, p3, col, mat):
    """Articulated mahogany scarab leg with bulbous femur, distinct knee, spiny tibia & cute forked tarsus."""
    bm = bmesh.new()
    # Femur (plump scarab thigh) -> knee pinch -> tibia -> slender tarsus
    m01 = p0.lerp(p1, 0.52) + Vector((0, 0, 3.2 * MM))
    knee = p1
    m12 = p1.lerp(p2, 0.50) + Vector((sgn * 2.5 * MM, 0, 0))
    pts = [p0, m01, knee, m12, p2, p2.lerp(p3, 0.55), p3]
    rads = [5.2 * MM, 6.4 * MM, 3.9 * MM, 4.4 * MM, 2.8 * MM, 1.8 * MM, 1.2 * MM]
    add_tube_segment(bm, pts, rads, segs=8)

    # 3 crisp scarab outer tibia digging spurs
    tibia_dir = (p2 - p1).normalized()
    out_dir = Vector((sgn * 0.88, 0.20, 0.30)).normalized()
    for frac in (0.28, 0.56, 0.80):
        sp_base = p1.lerp(p2, frac)
        sp_tip = sp_base + (out_dir * 0.72 + tibia_dir * 0.45).normalized() * (6.2 * MM)
        add_tube_segment(bm, [sp_base, sp_tip], [1.8 * MM, 0.65 * MM], segs=6)

    # Cute tiny forked scarab tarsal grip claws at tip!
    tip_dir = (p3 - p2).normalized()
    for c_sgn in (-1.0, 1.0):
        claw_dir = (tip_dir + Vector((c_sgn * 0.45, 0.15, -0.25))).normalized()
        add_tube_segment(bm, [p3, p3 + claw_dir * (5.2 * MM)], [1.1 * MM, 0.45 * MM], segs=6)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    obj = bpy.data.objects.new(name, me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_waist_sinulid_knot(col, mat):
    """Delicate authentic thin cream-cotton sinulid thread loop hugging tightly around the body waist!"""
    bm = bmesh.new()
    # Two thin crossed wraps (1.2mm radius — true string look, ZERO gap under belly!)
    for idx, (y_off, tilt) in enumerate(((-0.8 * MM, 0.04), (1.0 * MM, -0.04))):
        n = 32
        segs = 8
        pts = []
        for i in range(n):
            a = 2.0 * math.pi * i / n  # 0=top(+Z), pi=bottom(-Z)
            x = math.sin(a) * (42.8 * MM)
            # Smooth true ellipse hugging abdomen & pronotum seam (center z=50mm, rz=33.5mm -> bottom at z=16.5mm!)
            z = 50.0 * MM + math.cos(a) * (33.5 * MM)
            if math.cos(a) < 0:
                # Hug belly closely at z ~ 16..18mm!
                z = 50.0 * MM + math.cos(a) * (31.5 * MM)
            y = -8.5 * MM + y_off + math.sin(a) * (tilt * 35.0 * MM) + math.cos(a) * (3.0 * MM)
            pts.append(Vector((x, y, z)))
        rings = []
        for i in range(n):
            p = pts[i]
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
            ref = Vector((0, 1, 0))
            side = t.cross(ref).normalized()
            up = side.cross(t).normalized()
            ring = []
            for s in range(segs):
                ang = 2.0 * math.pi * s / segs
                ring.append(bm.verts.new(p + (math.cos(ang) * side + math.sin(ang) * up) * (1.25 * MM)))
            rings.append(ring)
        for i in range(n):
            r0, r1 = rings[i], rings[(i + 1) % n]
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    # Cute tiny hand-tied reef knot right under chest (Z = 18.0mm)
    knot_pts = [
        Vector((-3.2 * MM, -11.0 * MM, 18.5 * MM)),
        Vector((0.0, -11.5 * MM, 16.8 * MM)),
        Vector((3.2 * MM, -11.0 * MM, 18.5 * MM)),
    ]
    add_tube_segment(bm, knot_pts, [1.8 * MM, 2.4 * MM, 1.8 * MM], segs=8)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("SM_Salagubang_WaistSinulid")
    bm.to_mesh(me)
    bm.free()
    set_smooth_mesh(me)
    obj = bpy.data.objects.new("SM_Salagubang_WaistSinulid", me)
    obj.data.materials.append(mat)
    link_obj(obj, col)
    return obj


def build_karete_spool(col, mats):
    """Classic natural turned-wood karete spool with densely wound cream sinulid coils."""
    bm = bmesh.new()
    segs = 32
    h = SPOOL_H
    rf = SPOOL_R_FLANGE
    rc = SPOOL_R_CORE
    rh = 6.2 * MM

    profile = [
        (rh, 0.0), (rf - 2.2 * MM, 0.0), (rf, 2.0 * MM), (rf, 8.2 * MM),
        (rf - 1.5 * MM, 10.2 * MM), (rc, 12.2 * MM), (rc, h - 12.2 * MM),
        (rf - 1.5 * MM, h - 10.2 * MM), (rf, h - 8.2 * MM), (rf, h - 2.0 * MM),
        (rf - 2.2 * MM, h), (rh, h), (rh, h - 4.0 * MM), (rh, 4.0 * MM),
    ]
    n_p = len(profile)
    rings = []
    for s in range(segs):
        a = 2.0 * math.pi * s / segs
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(Vector((ca * r, sa * r, z))) for (r, z) in profile])
    for s in range(segs):
        sn = (s + 1) % segs
        for k in range(n_p):
            kn = (k + 1) % n_p
            bm.faces.new((rings[s][k], rings[sn][k], rings[sn][kn], rings[s][kn]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me_wood = bpy.data.meshes.new("SM_Prop_KareteSpool_Wood")
    bm.to_mesh(me_wood)
    bm.free()
    set_smooth_mesh(me_wood, angle_deg=45.0)
    spool = bpy.data.objects.new("SM_Prop_KareteSpool", me_wood)
    spool.data.materials.append(mats["wood"])
    link_obj(spool, col)

    bm_t = bmesh.new()
    z_bot = 11.4 * MM
    z_top = h - 11.4 * MM
    n_coils = 18
    thread_rings = []
    for i in range(n_coils * 2 + 1):
        t = i / (n_coils * 2)
        z = z_bot + t * (z_top - z_bot)
        barrel = math.sin(t * math.pi) * (2.6 * MM)
        rib = (0.75 * MM) if (i % 2 == 1) else 0.0
        r = rc + 3.4 * MM + barrel + rib
        if i in (0, n_coils * 2):
            r = rc + 0.4 * MM
        thread_rings.append([
            bm_t.verts.new(Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)))
            for s in range(segs)
        ])

    for i in range(len(thread_rings) - 1):
        r0, r1 = thread_rings[i], thread_rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            bm_t.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    for idx, flip in ((0, True), (-1, False)):
        c_v = bm_t.verts.new(Vector((0.0, 0.0, z_bot if idx == 0 else z_top)))
        for s in range(segs):
            sn = (s + 1) % segs
            bm_t.faces.new((thread_rings[idx][sn], thread_rings[idx][s], c_v) if flip else (thread_rings[idx][s], thread_rings[idx][sn], c_v))

    bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces[:])
    me_t = bpy.data.meshes.new("SM_Prop_KareteSpool_Thread")
    bm_t.to_mesh(me_t)
    bm_t.free()
    set_smooth_mesh(me_t, angle_deg=60.0)
    thread_obj = bpy.data.objects.new("SM_Prop_KareteSpool_Thread", me_t)
    thread_obj.data.materials.append(mats["sinulid"])
    thread_obj.parent = spool
    link_obj(thread_obj, col)

    return spool, thread_obj


def build_pollen_vfx_preview(col, mats):
    """Build Option A lush puffy multi-puff golden pollen cloud orb + sleek concentric double sonar ping rings."""
    bm = bmesh.new()
    # Core + 12 distinct plump billowing pollen puffs matching Option A's cloud-ball silhouette!
    puff_specs = [
        (Vector((0.0, 0.0, 0.0)), 18.0 * MM),
        (Vector(( 13.5*MM,   3.0*MM,  10.5*MM)), 11.5*MM),
        (Vector((-13.0*MM,   5.0*MM,  11.0*MM)), 12.0*MM),
        (Vector((  4.0*MM, -13.0*MM, -10.5*MM)), 12.0*MM),
        (Vector((-12.5*MM,  -9.0*MM,  -7.5*MM)), 11.5*MM),
        (Vector(( 14.0*MM,   8.0*MM,  -8.5*MM)), 11.5*MM),
        (Vector((  0.0*MM,  14.0*MM,   5.5*MM)), 11.0*MM),
        (Vector((  0.0*MM, -14.0*MM,   8.5*MM)), 11.0*MM),
        (Vector((  6.0*MM,   2.0*MM,  16.5*MM)), 10.5*MM),
        (Vector(( -5.5*MM,  -3.5*MM, -15.5*MM)), 10.5*MM),
        (Vector(( 16.5*MM,  -5.5*MM,   1.5*MM)), 10.0*MM),
        (Vector((-16.0*MM,   1.0*MM,  -1.5*MM)), 10.0*MM),
    ]
    for center, rad in puff_specs:
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad)
        bmesh.ops.translate(bm, verts=ret["verts"], vec=center)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me_orb = bpy.data.meshes.new("FX_Salagubang_PollenOrb")
    bm.to_mesh(me_orb)
    bm.free()
    set_smooth_mesh(me_orb)
    orb = bpy.data.objects.new("FX_Salagubang_PollenOrb", me_orb)
    orb.data.materials.append(mats["pollen"])
    orb.visible_shadow = False
    link_obj(orb, col)

    # Twin sleek glowing golden concentric sonar ping rings (facing -Y)
    rings = []
    for idx, (maj_r, min_r) in enumerate(((40.0 * MM, 1.55 * MM), (56.0 * MM, 1.25 * MM)), start=1):
        bm_r = bmesh.new()
        n_maj, n_min = 40, 10
        vgrid = []
        for i in range(n_maj):
            a = 2.0 * math.pi * i / n_maj
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(n_min):
                b = 2.0 * math.pi * j / n_min
                cb, sb = math.cos(b), math.sin(b)
                r = maj_r + cb * min_r
                ring.append(bm_r.verts.new(Vector((ca * r, sb * min_r, sa * r))))
            vgrid.append(ring)
        for i in range(n_maj):
            inext = (i + 1) % n_maj
            for j in range(n_min):
                jnext = (j + 1) % n_min
                bm_r.faces.new((vgrid[i][j], vgrid[inext][j], vgrid[inext][jnext], vgrid[i][jnext]))
        bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces[:])
        me_r = bpy.data.meshes.new(f"FX_Salagubang_SonarRing_{idx}")
        bm_r.to_mesh(me_r)
        bm_r.free()
        set_smooth_mesh(me_r)
        ro = bpy.data.objects.new(f"FX_Salagubang_SonarRing_{idx}", me_r)
        ro.data.materials.append(mats["sonar"])
        ro.visible_shadow = False
        link_obj(ro, col)
        rings.append(ro)

    return orb, rings


def build_salagubang_armature_and_skin(col, parts):
    arm_data = bpy.data.armatures.new("ARM_Salagubang_Data")
    arm_obj = bpy.data.objects.new("ARM_Salagubang", arm_data)
    link_obj(arm_obj, col)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, roll=0.0):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.roll = roll
        if parent:
            b.parent = eb[parent]
        return b

    add_bone("root", (0, 0, 0), (0, -35 * MM, 0))
    add_bone("body", (0, 0, 50 * MM), (0, -45 * MM, 54 * MM), "root")
    add_bone("head", (0, -54 * MM, 55 * MM), (0, -86 * MM, 55 * MM), "body")
    add_bone("antenna_l", (13 * MM, -73 * MM, 72.5 * MM), (26.5 * MM, -89.5 * MM, 92.5 * MM), "head")
    add_bone("antenna_r", (-13 * MM, -73 * MM, 72.5 * MM), (-26.5 * MM, -89.5 * MM, 92.5 * MM), "head")

    # Elytra hinged cleanly at dorsal shoulders (pointing +Y back, roll=0 -> +X lifts up, -Z splays L outward!)
    add_bone("elytron_l", (14 * MM, -5 * MM, 84 * MM), (24 * MM, 78 * MM, 70 * MM), "body")
    add_bone("elytron_r", (-14 * MM, -5 * MM, 84 * MM), (-24 * MM, 78 * MM, 70 * MM), "body")
    add_bone("wing_l", (16 * MM, -4 * MM, 76 * MM), (146 * MM, 18 * MM, 79 * MM), "body")
    add_bone("wing_r", (-16 * MM, -4 * MM, 76 * MM), (-146 * MM, 18 * MM, 79 * MM), "body")

    add_bone("leg_f_l", (22 * MM, -40 * MM, 33 * MM), (30 * MM, -88 * MM, 2 * MM), "body")
    add_bone("leg_f_r", (-22 * MM, -40 * MM, 33 * MM), (-30 * MM, -88 * MM, 2 * MM), "body")
    add_bone("leg_m_l", (30 * MM, -4 * MM, 27 * MM), (49 * MM, -1 * MM, -7 * MM), "body")
    add_bone("leg_m_r", (-30 * MM, -4 * MM, 27 * MM), (-49 * MM, -1 * MM, -7 * MM), "body")
    add_bone("leg_b_l", (28 * MM, 34 * MM, 28 * MM), (54 * MM, 86 * MM, -5 * MM), "body")
    add_bone("leg_b_r", (-28 * MM, 34 * MM, 28 * MM), (-54 * MM, 86 * MM, -5 * MM), "body")

    add_bone("socket_string_knot", (0, -11.5 * MM, 16.8 * MM), (0, -11.5 * MM, 0), "body")
    add_bone("socket_pollen_muzzle", (0, -96 * MM, 48 * MM), (0, -124 * MM, 48 * MM), "head")

    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    all_objs = []
    for bname, obj_list in parts.items():
        for obj in obj_list:
            vg = obj.vertex_groups.new(name=bname)
            vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
            all_objs.append(obj)

    with bpy.context.temp_override(active_object=all_objs[0], selected_objects=all_objs, selected_editable_objects=all_objs):
        bpy.ops.object.join()

    hero_mesh = all_objs[0]
    hero_mesh.name = "SK_Prop_Salagubang"
    hero_mesh.data.name = "SK_Prop_Salagubang_Mesh"
    hero_mesh.parent = arm_obj
    mod = hero_mesh.modifiers.new("Armature", "ARMATURE")
    mod.object = arm_obj
    return arm_obj, hero_mesh


def run_mesh_census(obj, allow_open=False):
    dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg)
    me = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    flipped = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-10)
    bm.free()
    eo.to_mesh_clear()
    stats = {
        "name": obj.name, "tris": tris, "ngons": ngons,
        "nonmanifold": nonmanifold, "flipped": flipped, "loose": loose,
        "degenerate": degen, "dims_mm": tuple(round(d * 1000.0, 1) for d in obj.dimensions),
    }
    print("MESH_CENSUS:", stats)
    assert ngons == 0 and flipped == 0 and loose == 0, f"Mesh error on {obj.name}: {stats}"
    if not allow_open:
        assert nonmanifold == 0, f"{obj.name} has {nonmanifold} non-manifold edges!"
    return stats


def set_bone_world_delta_euler(pb, world_euler_deg):
    """Apply clean world-space XYZ Euler rotation around the bone's pivot (zero bone-axis sign confusion!)."""
    rot_w = Euler(tuple(math.radians(a) for a in world_euler_deg), "XYZ").to_matrix()
    bone_m = pb.bone.matrix_local.to_3x3()
    local_m = bone_m.transposed() @ rot_w @ bone_m
    pb.rotation_euler = local_m.to_euler("XYZ")


def pose_flight_hero(arm_obj):
    """Option A heroic mid-flight pose: glossy obsidian elytra splayed WIDE outward & up (ZERO collision!)."""
    pb = arm_obj.pose.bones
    for b in pb:
        b.rotation_euler = (0.0, 0.0, 0.0)
        b.location = (0.0, 0.0, 0.0)
        b.scale = (1.0, 1.0, 1.0)

    # Slight heroic forward tilt
    set_bone_world_delta_euler(pb["body"], (12.0, 0.0, 0.0))
    set_bone_world_delta_euler(pb["head"], (-10.0, 0.0, 0.0))

    # WORLD-SPACE ELYTRA SPLAY:
    # Beetle faces -Y; elytra extend toward +Y.
    # Pitch +X lifts tail UP (+Z)!
    # Roll around Y tilts outer rim outward; Yaw around Z swings tail (+Y) OUTWARD:
    # For Left (+X side): swing +Y tail toward +X => negative Z yaw (-38 deg)! Roll outward => -22 deg Y!
    # For Right (-X side): swing +Y tail toward -X => positive Z yaw (+38 deg)! Roll outward => +22 deg Y!
    set_bone_world_delta_euler(pb["elytron_l"], (48.0, -24.0, -40.0))
    set_bone_world_delta_euler(pb["elytron_r"], (48.0,  24.0,  40.0))

    # Translucent amber hindwings swept gracefully slightly upward & back
    set_bone_world_delta_euler(pb["wing_l"], (8.0, -10.0, 14.0))
    set_bone_world_delta_euler(pb["wing_r"], (8.0,  10.0, -14.0))

    # Perky flared fan antennae
    set_bone_world_delta_euler(pb["antenna_l"], (-8.0, 0.0, 10.0))
    set_bone_world_delta_euler(pb["antenna_r"], (-8.0, 0.0, -10.0))

    # Playful curled flight legs
    set_bone_world_delta_euler(pb["leg_f_l"], (14.0, 0.0, -8.0))
    set_bone_world_delta_euler(pb["leg_f_r"], (14.0, 0.0,  8.0))
    set_bone_world_delta_euler(pb["leg_b_l"], (-12.0, 0.0, 10.0))
    set_bone_world_delta_euler(pb["leg_b_r"], (-12.0, 0.0, -10.0))


def pose_shoulder_perch(arm_obj):
    """Perched resting pose: obsidian elytra closed seamless down back, wings tucked hidden inside."""
    pb = arm_obj.pose.bones
    for b in pb:
        b.rotation_euler = (0.0, 0.0, 0.0)
        b.location = (0.0, 0.0, 0.0)
        b.scale = (1.0, 1.0, 1.0)
    set_bone_world_delta_euler(pb["wing_l"], (-10.0, 0.0, 82.0))
    set_bone_world_delta_euler(pb["wing_r"], (-10.0, 0.0, -82.0))
    pb["wing_l"].scale = (0.35, 0.35, 0.35)
    pb["wing_r"].scale = (0.35, 0.35, 0.35)
    set_bone_world_delta_euler(pb["head"], (-5.0, 6.0, -8.0))


def setup_studio_lookdev(col_lgt):
    """Clean warm cream studio matching Option A concept backdrop with crisp specular contrast on obsidian."""
    world = bpy.data.worlds.new("WLD_Salagubang_Studio")
    bpy.context.scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.85, 0.78, 0.66, 1.0)
    bg.inputs["Strength"].default_value = 0.52

    def add_light(name, ltype, loc, rot_deg, energy, color, size=0.45):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        link_obj(lo, col_lgt)
        return lo

    # Crisp focused warm sunlight key (tight specular highlight on glossy obsidian, never washes black grey!)
    add_light("LGT_Key", "AREA", (-0.50, -0.58, 0.62), (50, 0, -40), 26.0, (1.0, 0.94, 0.84), size=0.28)
    # Soft sky blue rim fill
    add_light("LGT_SkyFill", "AREA", (0.58, -0.25, 0.32), (68, 0, 58), 10.0, (0.72, 0.86, 1.0), size=0.55)
    # Warm golden wing backlight
    add_light("LGT_WingRim", "AREA", (0.12, 0.58, 0.42), (120, 0, 12), 20.0, (1.0, 0.80, 0.45), size=0.40)


def render_lookdev_views(arm_obj, spool, orb, rings, col_cam):
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    cam_data = bpy.data.cameras.new("CAM_Lookdev")
    cam_data.lens = 64.0
    cam_obj = bpy.data.objects.new("CAM_Lookdev", cam_data)
    link_obj(cam_obj, col_cam)
    scene.camera = cam_obj

    def aim_cam(loc, target):
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    # Exact Option A framing: beetle center-left, wooden spool below-front, golden pollen orb + rings right!
    spool.location = Vector((-0.055, -0.140, -0.080))
    spool.rotation_euler = (math.radians(85.0), math.radians(10.0), math.radians(-26.0))
    orb.location = Vector((-0.205, -0.105, 0.088))
    for r in rings:
        r.location = orb.location
        r.rotation_euler = (0.0, 0.0, math.radians(-22.0))

    # Graceful curved cream sinulid from waist knot (0, -0.0115, 0.0168) down to wooden spool!
    bm_s = bmesh.new()
    s_pts = [
        Vector((0.0, -0.0115, 0.0168)),
        Vector((-0.008, -0.045, -0.036)),
        Vector((-0.028, -0.088, -0.068)),
        Vector((-0.048, -0.120, -0.052)),
    ]
    add_tube_segment(bm_s, s_pts, [1.15 * MM] * len(s_pts), segs=6)
    me_s = bpy.data.meshes.new("FX_Lookdev_String")
    bm_s.to_mesh(me_s)
    bm_s.free()
    set_smooth_mesh(me_s)
    str_obj = bpy.data.objects.new("FX_Lookdev_String", me_s)
    str_obj.data.materials.append(bpy.data.materials["MAT_Salagubang_Sinulid"])
    link_obj(str_obj, col_cam)

    # View 1: Option A Full Hero 3/4 Composition (Beetle + Spool + Pollen Orb + Rings!)
    pose_flight_hero(arm_obj)
    bpy.context.view_layer.update()
    aim_cam((-0.34, -0.58, 0.18), (-0.06, -0.02, 0.04))
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "01_option_a_hero_3q.png")
    bpy.ops.render.render(write_still=True)

    # View 2: Front-Close Mask, Eyes & Fan Antennae Check
    aim_cam((0.10, -0.36, 0.11), (0.0, -0.04, 0.055))
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "02_front_mask_closeup.png")
    bpy.ops.render.render(write_still=True)

    # View 3: Top-Back 3/4 (Gull-Wing Obsidian Elytra Splay + Veined Amber Wings + Segmented Belly!)
    aim_cam((0.30, 0.38, 0.34), (0.0, 0.01, 0.06))
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "03_top_back_wings.png")
    bpy.ops.render.render(write_still=True)

    # View 4: Perched Wings-Closed + Spool Side-by-Side
    pose_shoulder_perch(arm_obj)
    orb.hide_render = True
    for r in rings:
        r.hide_render = True
    str_obj.hide_render = True
    spool.location = Vector((-0.115, -0.035, 0.0))
    spool.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()
    aim_cam((-0.24, -0.36, 0.16), (-0.045, -0.005, 0.045))
    scene.render.filepath = os.path.join(OUT_RENDER_DIR, "04_perched_closed_and_spool.png")
    bpy.ops.render.render(write_still=True)

    # Reset clean neutral/flight hero state before saving master asset .blend
    pose_flight_hero(arm_obj)
    orb.hide_render = False
    for r in rings:
        r.hide_render = False
    bpy.data.objects.remove(str_obj, do_unlink=True)
    spool.location = Vector((0.0, 0.0, 0.0))
    spool.rotation_euler = (0.0, 0.0, 0.0)
    orb.location = Vector((0.0, 0.0, 0.0))
    for r in rings:
        r.location = Vector((0.0, 0.0, 0.0))
        r.rotation_euler = (0.0, 0.0, 0.0)


def main():
    clear_scene()
    col_beetle = ensure_collection("COL_Salagubang_Hero")
    col_prop = ensure_collection("COL_Karete_Spool")
    col_fx = ensure_collection("COL_FX_Pollen")
    col_lgt = ensure_collection("COL_Lookdev_Stage")

    mats = {
        "obsidian": make_mat_obsidian(),
        "mahogany": make_mat_mahogany(),
        "cardboard": make_mat_cardboard_mask(),
        "strap": make_mat_rubber_strap(),
        "eye_dark": make_mat_eye_iris(),
        "eye_spark": make_mat_eye_catchlight(),
        "hindwing": make_mat_hindwing(),
        "wing_vein": make_mat_wing_vein(),
        "sinulid": make_mat_sinulid(),
        "wood": make_mat_wood_spool(),
        "pollen": make_mat_pollen_orb(),
        "sonar": make_mat_sonar_ring(),
    }

    parts = build_salagubang_parts(col_beetle, mats)
    arm_obj, hero_mesh = build_salagubang_armature_and_skin(col_beetle, parts)
    spool, thread_obj = build_karete_spool(col_prop, mats)
    orb, rings = build_pollen_vfx_preview(col_fx, mats)

    run_mesh_census(hero_mesh, allow_open=False)
    run_mesh_census(spool, allow_open=False)
    run_mesh_census(thread_obj, allow_open=False)
    run_mesh_census(orb, allow_open=False)
    for r in rings:
        run_mesh_census(r, allow_open=False)

    setup_studio_lookdev(col_lgt)
    render_lookdev_views(arm_obj, spool, orb, rings, col_lgt)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED_ASSET:", OUT_BLEND)


if __name__ == "__main__":
    main()
