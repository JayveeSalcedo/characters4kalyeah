"""
C02_Jumong — Skill 1: Sack Race Dash (Karera ng Sako)
Hero Prop Builder: SM_Prop_Sako + ARM_Prop_Sako (11-bone rig) + 1024px Filipino Palay Sako Textures.
Blender 5.3 Data API + bmesh + numpy (zero bpy.ops mesh stacking, manifold watertight mesh census verified).
"""
import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MM = 0.001

# Named Parametric Constants (1 Blender unit = 1 metre, grounded at Z = 0.000m)
SAKO_HEIGHT = 0.515            # Natural waist/hip height (keeps PALAWAN shirt & Good Morning towel 100% visible!)
SAKO_INNER_DROP = 0.14         # Thick folded inner lining throat depth
SAKO_WALL_THICK = 0.009        # Soft padded burlap thickness at rolled lip
SAKO_BASE_RX = 0.164           # Half-width X at lower belly (plenty of room for tucked knees & tsinelas!)
SAKO_BASE_RY = 0.148           # Half-depth Y at lower belly
SAKO_RIM_RX = 0.142            # Half-width X at open mouth
SAKO_RIM_RY = 0.122            # Half-depth Y at open mouth
SAKO_GRIP_X = 0.146            # L/R gathered hand-grip ear X offset
SAKO_GRIP_Y = -0.025           # Slightly forward (-Y = Jumong forward)
SAKO_GRIP_Z = 0.535            # Raised cloth ear crest where hands clench cleanly at waist
SAKO_CORNER_FLARE = 0.044      # Iconic floppy triangular bottom corners on X sides

SEG_U = 48                     # Circumferential quad segments (smooth silhouette, ~2.8k tris)
SEG_V_OUTER = 22               # Vertical rings from bottom center -> belly -> rolled rim
SEG_V_INNER = 6                # Inner cuff throat rings down inside sack

TEX_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C02_Jumong/Textures"


def ensure_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


def remove_existing_sako():
    for name in ["SM_Prop_Sako", "ARM_Prop_Sako"]:
        obj = bpy.data.objects.get(name)
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
    for m in list(bpy.data.meshes):
        if m.name.startswith("ME_Prop_Sako"):
            bpy.data.meshes.remove(m)
    for a in list(bpy.data.armatures):
        if a.name.startswith("ARM_Prop_Sako"):
            bpy.data.armatures.remove(a)


def generate_sako_textures():
    """
    Generate hand-painted stylized 1024x1024 Filipino Palay/Fiesta Burlap Sako texture set:
      - T_Prop_Sako_Albedo.png   (woven golden jute + crimson/sky fiesta stripes + palay sun emblem + wear)
      - T_Prop_Sako_Normal.png   (woven burlap crosshatch bump + stitched seam ridge)
      - T_Prop_Sako_Roughness.png (matte dry cloth 0.80..0.94 with dusty bottom)
    Uses pure numpy + bpy.data.images (zero external library assumptions).
    """
    os.makedirs(TEX_DIR, exist_ok=True)
    S = 1024
    # UV grid: u in [0,1] around circumference (u=0.25 front -Y, u=0.75 back +Y), v in [0,1] bottom->top
    u = np.linspace(0.0, 1.0, S, endpoint=False)[None, :]   # (1, S)
    v = np.linspace(0.0, 1.0, S, endpoint=False)[:, None]   # (S, 1)

    # 1. Warm woven burlap jute crosshatch (coarse tactile Filipino sako weave)
    freq_u = 112.0 * 2.0 * np.pi
    freq_v = 96.0 * 2.0 * np.pi
    # Over-under plain weave alternation
    warp = 0.5 + 0.5 * np.sin(u * freq_u)
    weft = 0.5 + 0.5 * np.sin(v * freq_v)
    checker = np.sin(u * freq_u * 0.5) * np.sin(v * freq_v * 0.5)
    weave_h = np.where(checker >= 0.0, warp * 0.72 + weft * 0.28, weft * 0.72 + warp * 0.28)

    # Subtle hand-painted organic slub & painterly brush wash (no harsh digital noise)
    slub_u = 0.045 * np.sin(u * 29.0 * 2.0 * np.pi + 0.8 * np.sin(v * 7.0 * np.pi))
    slub_v = 0.040 * np.sin(v * 33.0 * 2.0 * np.pi + 0.6 * np.cos(u * 9.0 * np.pi))
    macro_wash = 0.055 * np.sin(u * 4.0 * np.pi + 0.5) * np.cos(v * 3.0 * np.pi) + 0.035 * np.sin(v * 8.0 * np.pi)

    # Warm golden jute palette (Pixar sunlit warmth, harmonizing with Jumong's charcoal/cyan/orange)
    base_r = np.clip(0.77 + (weave_h - 0.5) * 0.14 + slub_u + slub_v + macro_wash, 0.0, 1.0)
    base_g = np.clip(0.61 + (weave_h - 0.5) * 0.12 + slub_u * 0.85 + slub_v * 0.85 + macro_wash * 0.8, 0.0, 1.0)
    base_b = np.clip(0.39 + (weave_h - 0.5) * 0.09 + slub_u * 0.65 + slub_v * 0.65 + macro_wash * 0.5, 0.0, 1.0)

    # Subtle vertical cloth crease AO near top grips (u near 0.0 and 0.5 = +X and -X sides)
    side_dist = np.minimum(np.abs(u - 0.0), np.minimum(np.abs(u - 0.5), np.abs(u - 1.0)))
    grip_folds = np.exp(-((side_dist / 0.11) ** 2)) * np.clip((v - 0.45) / 0.45, 0.0, 1.0)
    fold_ripples = 0.5 + 0.5 * np.sin(u * 38.0 * 2.0 * np.pi + v * 4.0)
    fold_ao = 1.0 - grip_folds * (0.12 + 0.10 * fold_ripples)
    base_r *= fold_ao
    base_g *= fold_ao
    base_b *= fold_ao

    # 2. Classic Filipino Rice Sack Fiesta Stripes (Upper & Lower bands: Fiesta Crimson + Jumong Sky-Cyan!)
    # Slight hand-printed textile ink bleed into weave fibers
    ink_grain = 0.84 + 0.16 * weave_h

    def paint_band(v0, v1, col_rgb, alpha=0.88):
        nonlocal base_r, base_g, base_b
        # Soft anti-aliased edge
        edge = np.clip((v - v0) * 260.0, 0.0, 1.0) * np.clip((v1 - v) * 260.0, 0.0, 1.0)
        # Only paint on outer wall (v < 0.82)
        m = edge * alpha * ink_grain
        base_r = base_r * (1.0 - m) + col_rgb[0] * m
        base_g = base_g * (1.0 - m) + col_rgb[1] * m
        base_b = base_b * (1.0 - m) + col_rgb[2] * m

    crimson = (0.78, 0.18, 0.15)
    sky_cyan = (0.14, 0.66, 0.82)
    forest_grn = (0.17, 0.48, 0.27)
    deep_navy = (0.12, 0.24, 0.36)
    warm_gold = (0.92, 0.68, 0.20)

    # Lower double fiesta stripe (v = 0.20..0.28)
    paint_band(0.205, 0.238, crimson, 0.86)
    paint_band(0.248, 0.274, sky_cyan, 0.88)
    # Upper double fiesta stripe near waist/mouth (v = 0.65..0.72)
    paint_band(0.655, 0.682, sky_cyan, 0.88)
    paint_band(0.692, 0.722, crimson, 0.86)

    # Red cotton overlock stitch cord along top rolled lip (v = 0.785..0.805)
    stitch_dash = (np.sin(u * 140.0 * 2.0 * np.pi) > -0.15).astype(np.float32)
    stitch_m = np.clip((v - 0.786) * 320.0, 0.0, 1.0) * np.clip((0.802 - v) * 320.0, 0.0, 1.0) * stitch_dash * 0.90
    base_r = base_r * (1.0 - stitch_m) + 0.82 * stitch_m
    base_g = base_g * (1.0 - stitch_m) + 0.16 * stitch_m
    base_b = base_b * (1.0 - stitch_m) + 0.14 * stitch_m

    # 3. Iconic Vintage Filipino Palay Sun & Rice-Stalk Stencil Emblem on Front (u=0.25) AND Back (u=0.75)
    for center_u in (0.25, 0.75):
        # Aspect-corrected local coords in emblem box
        du = ((u - center_u + 0.5) % 1.0 - 0.5) * 2.85
        dv = (v - 0.465) * 3.15
        r_dist = np.sqrt(du * du + dv * dv)
        ang = np.arctan2(dv, du)

        # Outer retro stamped oval border ring
        ell_r = np.sqrt((du / 0.44) ** 2 + (dv / 0.36) ** 2)
        ring_m = np.clip(1.0 - np.abs(ell_r - 0.95) * 24.0, 0.0, 1.0) * 0.82 * ink_grain
        base_r = base_r * (1.0 - ring_m) + deep_navy[0] * ring_m
        base_g = base_g * (1.0 - ring_m) + deep_navy[1] * ring_m
        base_b = base_b * (1.0 - ring_m) + deep_navy[2] * ring_m

        # Inner dashed fiesta ring
        dash = (np.sin(ang * 24.0) > 0.0).astype(np.float32)
        inner_ring = np.clip(1.0 - np.abs(ell_r - 0.83) * 30.0, 0.0, 1.0) * dash * 0.75 * ink_grain
        base_r = base_r * (1.0 - inner_ring) + crimson[0] * inner_ring
        base_g = base_g * (1.0 - inner_ring) + crimson[1] * inner_ring
        base_b = base_b * (1.0 - inner_ring) + crimson[2] * inner_ring

        # Stylized 8-ray Philippine Sun disc in upper-center of emblem!
        sun_dv = dv - 0.075
        sun_r = np.sqrt(du * du + sun_dv * sun_dv)
        sun_ang = np.arctan2(sun_dv, du)
        sun_core = np.clip((0.095 - sun_r) * 65.0, 0.0, 1.0)
        ray_wave = np.clip(np.cos(sun_ang * 8.0) - 0.48, 0.0, 1.0) * 2.0
        sun_rays = np.clip((0.185 - sun_r) * 35.0, 0.0, 1.0) * np.clip((sun_r - 0.085) * 45.0, 0.0, 1.0) * ray_wave
        sun_m = np.clip(sun_core + sun_rays, 0.0, 1.0) * 0.88 * ink_grain
        base_r = base_r * (1.0 - sun_m) + warm_gold[0] * sun_m
        base_g = base_g * (1.0 - sun_m) + warm_gold[1] * sun_m
        base_b = base_b * (1.0 - sun_m) + warm_gold[2] * sun_m

        # Twin curved Palay (rice) stalks flanking the sun + stylized bold banner stripe below ("50KG" feel)
        for sgn in (-1.0, 1.0):
            s_du = du * sgn
            # Curved arc from bottom-center out and up
            stalk_x = 0.08 + 0.18 * np.sin(np.clip((dv + 0.16) / 0.34, 0.0, 1.0) * np.pi * 0.85)
            in_v = ((dv > -0.17) & (dv < 0.19)).astype(np.float32)
            stem = np.clip(1.0 - np.abs(s_du - stalk_x) * 45.0, 0.0, 1.0) * in_v
            # Little golden rice grains along upper stalk
            grain_wave = np.clip(np.sin(dv * 65.0), 0.0, 1.0)
            grains = np.clip(1.0 - np.abs(s_du - stalk_x - 0.025) * 32.0, 0.0, 1.0) * in_v * grain_wave
            stalk_m = np.clip(stem + grains * 0.85, 0.0, 1.0) * 0.85 * ink_grain
            base_r = base_r * (1.0 - stalk_m) + forest_grn[0] * stalk_m
            base_g = base_g * (1.0 - stalk_m) + forest_grn[1] * stalk_m
            base_b = base_b * (1.0 - stalk_m) + forest_grn[2] * stalk_m

        # Bold crimson ribbon bar across lower emblem + cream/gold stencil bars
        bar_m = (np.clip((dv + 0.195) * 110.0, 0.0, 1.0) * np.clip((-0.095 - dv) * 110.0, 0.0, 1.0) *
                 np.clip((0.28 - np.abs(du)) * 80.0, 0.0, 1.0)) * 0.88 * ink_grain
        base_r = base_r * (1.0 - bar_m) + crimson[0] * bar_m
        base_g = base_g * (1.0 - bar_m) + crimson[1] * bar_m
        base_b = base_b * (1.0 - bar_m) + crimson[2] * bar_m

        # Stencil block-lettering graphic motif inside ribbon ("KALYEAH / 50KG" crisp silhouette blocks)
        in_txt = (np.clip((dv + 0.172) * 150.0, 0.0, 1.0) * np.clip((-0.118 - dv) * 150.0, 0.0, 1.0) *
                  np.clip((0.23 - np.abs(du)) * 120.0, 0.0, 1.0))
        letter_blocks = (np.sin(du * 72.0) > -0.15).astype(np.float32) * (
            1.0 - 0.55 * ((np.abs(dv + 0.145) < 0.010) & (np.sin(du * 36.0) > 0.2))
        )
        txt_m = in_txt * letter_blocks * 0.90 * ink_grain
        base_r = base_r * (1.0 - txt_m) + 0.97 * txt_m
        base_g = base_g * (1.0 - txt_m) + 0.92 * txt_m
        base_b = base_b * (1.0 - txt_m) + 0.78 * txt_m

    # 4. Ground dust wear near bottom pouch (v < 0.16) + darkened inner throat shadow (v > 0.84)
    dust_m = np.clip((0.165 - v) / 0.165, 0.0, 1.0) ** 1.4
    dust_var = 0.75 + 0.25 * np.sin(u * 13.0 * np.pi + v * 9.0)
    dust = dust_m * dust_var * 0.42
    base_r = base_r * (1.0 - dust) + 0.52 * dust
    base_g = base_g * (1.0 - dust) + 0.42 * dust
    base_b = base_b * (1.0 - dust) + 0.30 * dust

    # Darkened interior sack cavity (v > 0.83) so looking down into mouth reads deep & grounded!
    inner_ao = 1.0 - 0.65 * np.clip((v - 0.83) / 0.16, 0.0, 1.0)
    base_r *= inner_ao
    base_g *= inner_ao
    base_b *= inner_ao

    # Save Albedo PNG (sRGB)
    albedo_path = os.path.join(TEX_DIR, "T_Prop_Sako_Albedo.png")
    img_alb = bpy.data.images.get("T_Prop_Sako_Albedo.png")
    if img_alb:
        bpy.data.images.remove(img_alb)
    img_alb = bpy.data.images.new("T_Prop_Sako_Albedo.png", width=S, height=S, alpha=False)
    rgba = np.ones((S, S, 4), dtype=np.float32)
    rgba[:, :, 0] = np.clip(base_r, 0.0, 1.0)
    rgba[:, :, 1] = np.clip(base_g, 0.0, 1.0)
    rgba[:, :, 2] = np.clip(base_b, 0.0, 1.0)
    img_alb.pixels.foreach_set(rgba.ravel())
    img_alb.filepath_raw = albedo_path
    img_alb.file_format = 'PNG'
    img_alb.save()
    img_alb.reload()

    # 5. Tangent-space Normal Map from burlap weave + stitched cord + side seam!
    height = weave_h * 0.65 + stitch_m * 0.45 + fold_ripples * grip_folds * 0.35
    dh_du = np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)
    dh_dv = np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)
    strength = 2.4
    nx = -dh_du * strength
    ny = -dh_dv * strength
    nz = np.ones_like(nx)
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= nlen; ny /= nlen; nz /= nlen

    normal_path = os.path.join(TEX_DIR, "T_Prop_Sako_Normal.png")
    img_nrm = bpy.data.images.get("T_Prop_Sako_Normal.png")
    if img_nrm:
        bpy.data.images.remove(img_nrm)
    img_nrm = bpy.data.images.new("T_Prop_Sako_Normal.png", width=S, height=S, alpha=False, is_data=True)
    nrgba = np.ones((S, S, 4), dtype=np.float32)
    nrgba[:, :, 0] = np.clip(nx * 0.5 + 0.5, 0.0, 1.0)
    nrgba[:, :, 1] = np.clip(ny * 0.5 + 0.5, 0.0, 1.0)
    nrgba[:, :, 2] = np.clip(nz * 0.5 + 0.5, 0.0, 1.0)
    img_nrm.pixels.foreach_set(nrgba.ravel())
    img_nrm.filepath_raw = normal_path
    img_nrm.file_format = 'PNG'
    img_nrm.save()
    img_nrm.reload()
    img_nrm.colorspace_settings.name = 'Non-Color'

    # 6. Roughness Map (matte coarse burlap 0.84..0.94, slightly smoother ink bands 0.76)
    rough = np.clip(0.88 - (weave_h - 0.5) * 0.08 + dust * 0.08, 0.74, 0.96)
    rough_path = os.path.join(TEX_DIR, "T_Prop_Sako_Roughness.png")
    img_rgh = bpy.data.images.get("T_Prop_Sako_Roughness.png")
    if img_rgh:
        bpy.data.images.remove(img_rgh)
    img_rgh = bpy.data.images.new("T_Prop_Sako_Roughness.png", width=S, height=S, alpha=False, is_data=True)
    rrgba = np.ones((S, S, 4), dtype=np.float32)
    rrgba[:, :, 0] = rough
    rrgba[:, :, 1] = rough
    rrgba[:, :, 2] = rough
    img_rgh.pixels.foreach_set(rrgba.ravel())
    img_rgh.filepath_raw = rough_path
    img_rgh.file_format = 'PNG'
    img_rgh.save()
    img_rgh.reload()
    img_rgh.colorspace_settings.name = 'Non-Color'

    return img_alb, img_nrm, img_rgh


def create_sako_material(img_alb, img_nrm, img_rgh):
    mat = bpy.data.materials.get("MAT_Prop_Sako")
    if mat is None:
        mat = bpy.data.materials.new("MAT_Prop_Sako")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (480, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.32
    if "Sheen Roughness" in bsdf.inputs:
        bsdf.inputs["Sheen Roughness"].default_value = 0.65

    tex_alb = nt.nodes.new("ShaderNodeTexImage")
    tex_alb.image = img_alb
    tex_alb.location = (-260, 220)

    tex_rgh = nt.nodes.new("ShaderNodeTexImage")
    tex_rgh.image = img_rgh
    tex_rgh.location = (-260, -40)

    tex_nrm = nt.nodes.new("ShaderNodeTexImage")
    tex_nrm.image = img_nrm
    tex_nrm.location = (-260, -320)

    nrm_map = nt.nodes.new("ShaderNodeNormalMap")
    nrm_map.location = (0, -300)
    nrm_map.inputs["Strength"].default_value = 0.65

    nt.links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tex_nrm.outputs["Color"], nrm_map.inputs["Color"])
    nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def eval_sako_profile(theta, s, is_inner=False):
    """
    Parametric Pixar-stylized Filipino Rice Sack profile (clean, plump, zero stiff box!):
      theta in [0, 2*pi): 0 = +X (left), pi/2 = +Y (back), pi = -X (right), 3pi/2 = -Y (front)
      s in [0, 1]: 0 = bottom pouch perimeter, 1 = top mouth cuff crest
    Returns (x, y, z) in metres.
    """
    ca = math.cos(theta)
    sa = math.sin(theta)
    side_mask = abs(ca) ** 2.6              # peaks at left/right sides (+X / -X)
    front_back_mask = abs(sa) ** 2.0        # peaks at front/back (-Y / +Y)

    # Plump pillowy rice-sack silhouette: wide rounded bottom pouch, gentle waist cinch, lively flared mouth
    belly = math.sin(s * math.pi) * 0.024
    cinch = -math.exp(-((s - 0.80) / 0.18) ** 2) * 0.012
    lip_curl = math.exp(-((s - 0.97) / 0.07) ** 2) * 0.011

    # Bottom triangular rice-sack corner ears flaring outward at s ~ 0.04..0.22!
    corner_bump = math.exp(-((s - 0.08) / 0.11) ** 2) * SAKO_CORNER_FLARE * (abs(ca) ** 4.0)

    # Organic horizontal gravity folds near lower third + radial hand-grip pinch folds near top ears
    grav_fold = math.sin(s * 16.0 + 0.4 * ca) * 0.0045 * (1.0 - s) * (0.4 + 0.6 * front_back_mask)
    grip_pinch = math.sin(theta * 10.0) * 0.0055 * (s ** 2.2) * (0.35 + 0.65 * side_mask)

    rx = (SAKO_BASE_RX * (1.0 - s) + SAKO_RIM_RX * s) + belly + cinch + lip_curl + corner_bump + grav_fold + grip_pinch
    ry = (SAKO_BASE_RY * (1.0 - s) + SAKO_RIM_RY * s) + belly * 1.15 + cinch * 0.6 + lip_curl + grav_fold - grip_pinch * 0.5

    # Slight forward offset (-Y = Jumong's facing) to center nicely around legs/hips
    y_center = -0.018

    # Height profile with raised L/R gathered hand-grip ears & slight front/back cloth dip!
    ear_lift = (s ** 3.0) * (side_mask * 0.036 - front_back_mask * 0.014)
    z = s * SAKO_HEIGHT + ear_lift

    # Bottom pillow rounding near floor (s = 0..0.06)
    if s < 0.08:
        t = s / 0.08
        floor_round = math.sin(t * math.pi * 0.5)
        rx *= (0.72 + 0.28 * floor_round)
        ry *= (0.70 + 0.30 * floor_round)
        z = (1.0 - math.cos(t * math.pi * 0.5)) * 0.048

    if is_inner:
        rx -= SAKO_WALL_THICK
        ry -= SAKO_WALL_THICK

    x = ca * rx
    y = y_center + sa * ry
    return Vector((x, y, z))


def build_sako_mesh(col, mat):
    """Build watertight manifold quad-dominant rice sack mesh + 2 expressive shape keys."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    rings = []
    ring_vs = []

    # 1. Outer bottom-to-rim rings (s from 0.008 -> 1.0)
    # Add 2 concentric bottom floor rings so floor cap is clean concentric quads (zero fan pole ugliness!)
    s_bottom_rings = [0.002, 0.005]
    for idx, sb in enumerate(s_bottom_rings):
        scale = 0.22 if idx == 0 else 0.54
        ring = []
        for i in range(SEG_U):
            theta = (i / SEG_U) * 2.0 * math.pi
            p = eval_sako_profile(theta, 0.006, is_inner=False)
            p.x *= scale
            p.y = -0.018 + (p.y + 0.018) * scale
            p.z = 0.001 + idx * 0.001
            ring.append(bm.verts.new(p))
        rings.append(ring)
        ring_vs.append(0.01 + idx * 0.025)

    for j in range(SEG_V_OUTER + 1):
        s = j / SEG_V_OUTER
        ring = []
        for i in range(SEG_U):
            theta = (i / SEG_U) * 2.0 * math.pi
            p = eval_sako_profile(theta, s, is_inner=False)
            ring.append(bm.verts.new(p))
        rings.append(ring)
        ring_vs.append(0.06 + s * 0.74)  # outer UV v in [0.06, 0.80]

    # 2. Rolled top cuff crest ring (thick hemmed burlap rim!)
    crest_ring = []
    for i in range(SEG_U):
        theta = (i / SEG_U) * 2.0 * math.pi
        p_out = eval_sako_profile(theta, 1.0, is_inner=False)
        p_in = eval_sako_profile(theta, 1.0, is_inner=True)
        mid = (p_out + p_in) * 0.5
        mid.z += 0.007
        crest_ring.append(bm.verts.new(mid))
    rings.append(crest_ring)
    ring_vs.append(0.815)

    # 3. Inner throat lining going down inside sack + sealed inner bottom floor (watertight manifold solid!)
    for j in range(SEG_V_INNER + 1):
        u_in = j / SEG_V_INNER
        s_eq = max(0.04, 1.0 - u_in * 0.94)
        ring = []
        for i in range(SEG_U):
            theta = (i / SEG_U) * 2.0 * math.pi
            p = eval_sako_profile(theta, s_eq, is_inner=True)
            p.z = max(0.018, p.z)
            ring.append(bm.verts.new(p))
        rings.append(ring)
        ring_vs.append(0.83 + u_in * 0.14)

    # Inner bottom cap rings (clean watertight manifold interior)
    for idx, scale in enumerate([0.52, 0.20]):
        ring = []
        for i in range(SEG_U):
            theta = (i / SEG_U) * 2.0 * math.pi
            p = eval_sako_profile(theta, 0.04, is_inner=True)
            p.x *= scale
            p.y = -0.018 + (p.y + 0.018) * scale
            p.z = 0.016 - idx * 0.001
            ring.append(bm.verts.new(p))
        rings.append(ring)
        ring_vs.append(0.98 + idx * 0.01)

    # Connect consecutive rings with clean quads and assign continuous cylindrical UVs
    for r in range(len(rings) - 1):
        r0 = rings[r]
        r1 = rings[r + 1]
        v0 = ring_vs[r]
        v1 = ring_vs[r + 1]
        for i in range(SEG_U):
            inext = (i + 1) % SEG_U
            u0 = i / SEG_U
            u1 = (i + 1) / SEG_U
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    # Close outer bottom & inner bottom centers cleanly with quad-friendly polar tris (pole at exact center)
    v_bot_center = bm.verts.new(Vector((0.0, -0.018, 0.000)))
    for i in range(SEG_U):
        inext = (i + 1) % SEG_U
        f = bm.faces.new((v_bot_center, rings[0][inext], rings[0][i]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.5, 0.005)

    v_in_center = bm.verts.new(Vector((0.0, -0.018, 0.015)))
    last_r = rings[-1]
    for i in range(SEG_U):
        inext = (i + 1) % SEG_U
        f = bm.faces.new((v_in_center, last_r[i], last_r[inext]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.5, 0.995)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Programmatic Mesh Census Gate (Rule 6: Measure First!)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    flipped = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    degenerate = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
    tree = BVHTree.FromBMesh(bm, epsilon=1e-5)
    selfhit = len(tree.overlap(tree))
    tri_count = sum(len(f.verts) - 2 for f in bm.faces)
    print(f"[SAKO CENSUS] tris={tri_count} nonmanifold={nonmanifold} flipped={flipped} loose={loose} degen={degenerate} selfhit={selfhit}")
    assert (nonmanifold, flipped, loose, degenerate, selfhit) == (0, 0, 0, 0, 0), \
        f"Mesh census failed: {(nonmanifold, flipped, loose, degenerate, selfhit)}"

    me = bpy.data.meshes.new("ME_Prop_Sako")
    bm.to_mesh(me)
    bm.free()

    obj = bpy.data.objects.new("SM_Prop_Sako", me)
    col.objects.link(obj)
    obj.data.materials.append(mat)

    # Add 2 expressive Shape Keys (SquashWide for bouncy impact, AirBillow for gust launch!)
    sk_basis = obj.shape_key_add(name="Basis", from_mix=False)
    sk_squash = obj.shape_key_add(name="Sako_SquashWide", from_mix=False)
    sk_billow = obj.shape_key_add(name="Sako_AirBillow", from_mix=False)
    sk_squash.value = 0.0
    sk_billow.value = 0.0

    for idx, v in enumerate(me.vertices):
        co = v.co
        # SquashWide: plump horizontal ballooning in lower-mid belly while compressing Z
        z_t = max(0.0, min(1.0, co.z / SAKO_HEIGHT))
        bulge = math.sin(z_t * math.pi) ** 0.85
        sq_x = co.x * (1.0 + 0.24 * bulge)
        sq_y = -0.018 + (co.y + 0.018) * (1.0 + 0.24 * bulge)
        sq_z = co.z * (1.0 - 0.14 * (1.0 - abs(z_t - 0.5)))
        sk_squash.data[idx].co = Vector((sq_x, sq_y, max(0.0, sq_z)))

        # AirBillow: wind catches inside sack -> belly puffs out & back (+Y) and stretches slightly down
        bil = math.sin(z_t * math.pi)
        bi_x = co.x * (1.0 + 0.16 * bil)
        bi_y = -0.018 + (co.y + 0.018) * (1.0 + 0.18 * bil) + 0.042 * bil
        bi_z = co.z - 0.025 * (1.0 - z_t)
        sk_billow.data[idx].co = Vector((bi_x, bi_y, bi_z))

    return obj


def build_sako_armature(col, sako_obj):
    """Build 11-bone expressive cloth/squash rig for SM_Prop_Sako with smooth normalized skin weights."""
    arm_data = bpy.data.armatures.new("ARM_Prop_Sako")
    arm_obj = bpy.data.objects.new("ARM_Prop_Sako", arm_data)
    col.objects.link(arm_obj)
    arm_obj.show_in_front = True

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, connected=False):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = eb[parent]
            b.use_connect = connected
        return b

    # Spine chain (root -> base -> mid -> rim) matched to SAKO_HEIGHT = 0.515m
    add_bone("sako_root",       (0.0,  0.000, 0.000), (0.0,  0.000, 0.070), None)
    add_bone("sako_base",       (0.0, -0.018, 0.035), (0.0, -0.018, 0.190), "sako_root")
    add_bone("sako_mid",        (0.0, -0.018, 0.190), (0.0, -0.018, 0.370), "sako_base", connected=True)
    add_bone("sako_rim",        (0.0, -0.018, 0.370), (0.0, -0.018, 0.515), "sako_mid",  connected=True)

    # L/R Hand-Grip Cloth Ears (where Jumong's hands physically clench!)
    add_bone("sako_grip_l",     ( SAKO_GRIP_X, SAKO_GRIP_Y, 0.490), ( SAKO_GRIP_X, SAKO_GRIP_Y, 0.565), "sako_rim")
    add_bone("sako_grip_r",     (-SAKO_GRIP_X, SAKO_GRIP_Y, 0.490), (-SAKO_GRIP_X, SAKO_GRIP_Y, 0.565), "sako_rim")

    # Front & Back Mouth Flaps (overlap & wind flutter!)
    add_bone("sako_flap_front", (0.0, -0.138, 0.465), (0.0, -0.148, 0.535), "sako_rim")
    add_bone("sako_flap_back",  (0.0,  0.105, 0.465), (0.0,  0.118, 0.535), "sako_rim")

    # Floppy Bottom Triangular Sack Ears (whip, kick & trail behind every hop!)
    add_bone("sako_corner_l",   ( 0.145, -0.018, 0.060), ( 0.220, -0.018, 0.040), "sako_base")
    add_bone("sako_corner_r",   (-0.145, -0.018, 0.060), (-0.220, -0.018, 0.040), "sako_base")

    # Rear Wind Billow bone
    add_bone("sako_belly_back", (0.0,  0.115, 0.260), (0.0,  0.190, 0.260), "sako_mid")

    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'

    # Parent & add Armature modifier
    sako_obj.parent = arm_obj
    mod = sako_obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_obj

    # Clean smooth analytical vertex skinning (guaranteed sum == 1.0, zero harsh creases!)
    vgroups = {b.name: sako_obj.vertex_groups.new(name=b.name) for b in arm_data.bones}

    for v in sako_obj.data.vertices:
        co = v.co
        x, y, z = co.x, co.y + 0.018, co.z
        zn = max(0.0, min(1.0, z / SAKO_HEIGHT))

        # Primary vertical spine weights (smooth Gaussian blend)
        w_base = math.exp(-((zn - 0.12) / 0.28) ** 2)
        w_mid  = math.exp(-((zn - 0.50) / 0.28) ** 2)
        w_rim  = math.exp(-((zn - 0.92) / 0.24) ** 2)

        # Secondary expressive controls
        w_grip_l = math.exp(-(((x - SAKO_GRIP_X) / 0.11) ** 2 + ((zn - 0.95) / 0.22) ** 2)) * (1.25 if x > 0.04 else 0.0)
        w_grip_r = math.exp(-(((x + SAKO_GRIP_X) / 0.11) ** 2 + ((zn - 0.95) / 0.22) ** 2)) * (1.25 if x < -0.04 else 0.0)

        w_flap_f = math.exp(-(((y + 0.13) / 0.10) ** 2 + ((zn - 0.94) / 0.20) ** 2)) * (0.95 if y < -0.03 else 0.0)
        w_flap_b = math.exp(-(((y - 0.13) / 0.10) ** 2 + ((zn - 0.94) / 0.20) ** 2)) * (0.95 if y > 0.03 else 0.0)

        w_cor_l  = math.exp(-(((x - 0.185) / 0.085) ** 2 + ((zn - 0.10) / 0.16) ** 2)) * (1.20 if x > 0.09 else 0.0)
        w_cor_r  = math.exp(-(((x + 0.185) / 0.085) ** 2 + ((zn - 0.10) / 0.16) ** 2)) * (1.20 if x < -0.09 else 0.0)

        w_bback  = math.exp(-(((y - 0.13) / 0.12) ** 2 + ((zn - 0.48) / 0.24) ** 2)) * (0.70 if y > 0.04 else 0.0)

        weights = {
            "sako_base": w_base,
            "sako_mid": w_mid,
            "sako_rim": w_rim,
            "sako_grip_l": w_grip_l,
            "sako_grip_r": w_grip_r,
            "sako_flap_front": w_flap_f,
            "sako_flap_back": w_flap_b,
            "sako_corner_l": w_cor_l,
            "sako_corner_r": w_cor_r,
            "sako_belly_back": w_bback,
        }
        tot = sum(weights.values())
        if tot < 1e-6:
            vgroups["sako_base"].add([v.index], 1.0, 'REPLACE')
        else:
            for bname, w in weights.items():
                nw = w / tot
                if nw > 0.005:
                    vgroups[bname].add([v.index], nw, 'REPLACE')

    return arm_obj


def run():
    col = ensure_collection("COL_Prop_Sako")
    remove_existing_sako()
    img_alb, img_nrm, img_rgh = generate_sako_textures()
    mat = create_sako_material(img_alb, img_nrm, img_rgh)
    sako_obj = build_sako_mesh(col, mat)
    arm_obj = build_sako_armature(col, sako_obj)

    # Save progress safely
    bpy.ops.wm.save_mainfile()
    print(f"[SAKO BUILDER] Created {sako_obj.name} ({len(sako_obj.data.polygons)} polys) + {arm_obj.name} ({len(arm_obj.data.bones)} bones). Dim={tuple(round(v, 3) for v in sako_obj.dimensions)}")
    return {"mesh": sako_obj.name, "armature": arm_obj.name}


if __name__ == "__main__":
    run()
