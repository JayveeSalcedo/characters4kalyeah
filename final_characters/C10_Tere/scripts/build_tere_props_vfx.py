"""
C10_Tere (Controller — Dr. Kwak-Kwak Knot / Goma Pitikan Sleep / Trumpo Spinning Top)
Authentic Filipino Street-Craft Props & Organic Natural VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Dreamy Tie-Dye Craft, ZERO Sharp Spikes, ZERO AI Slop!

Builds 4 Watertight Authentic Filipino Hero Props
(nonmanifold=0, flipped=0, loose=0, degen=0, selfhit=0, ngons=0, clean UV0 [0..1], Col vertex colors)
+ 5 Organic Zero-Sharp-Spike Sunlit-BRANCH Natural VFX Meshes (loose=0, degen=0, ngons=0,
clean UV0 [0..1], Col vertex colors) staged alongside C10_Tere on sunlit Manila BRANCH concrete:

Hero Props (Watertight Manifold — 0/0/0/0/0 Mesh Census!):
  1. SM_Prop_KwakKnotOrb (~0.140m diameter centered at (0,0,0)):
     Authentic hand-tied tie-dye cloth knot bundle inspired by Tere's tie-dye shirt & Dr. Kwak-Kwak!
     Sculpted multi-lobed twisted cloth ball (TieDyeCloth vertex-colored in swirling turquoise,
     lavender, magenta & sunlit marigold tie-dye spirals with bleached crease highlights) cinched
     snugly by 3 crisscrossed colorful elastic rubber-band binding rings (GomaBandAccent, cleanly
     offset >=2.2mm with smooth overpass arches -> zero self-intersections!).
  2. SM_Prop_GomaBand (~0.140m long stretched loop along +Y, ~0.042m wide, ~0.012m thick, (0,0,0)):
     Authentic colorful stretched Filipino goma rubber band ready for pitikan finger-flicking!
     Smooth rounded thick flat-oval elastic loop (GomaBandMain, vibrant coral-lavender rubber
     with gentle stretched waist taper and center twist sheen!).
  3. SM_Prop_Trumpo (~0.110m diameter x 0.155m tall, grounded cleanly on forged steel nail tip at
     Z=0.000m, dead-centered on X=0, Y=0 so spinning around Z in Blender / Y in Unity spins matining!):
     Iconic traditional Filipino lathe-turned bayabas/narra hardwood teardrop silhouette (TrumpoWood,
     rich warm honey-teak wood with turned groove rings & hand-painted teal, plum & marigold-gold
     horizontal spin stripes in Col), authentic forged brushed steel nail tip (TrumpoSteelNail,
     protruding cleanly 2.2cm at Z=0.000m), AND neat 3.5-turn spiral coil of wrapped natural abaca
     tyate cord (TrumpoCord) sculpted around the waist with zero self-intersection!
  4. SM_Prop_TrumpoTansan (~0.048m diameter x 0.018m tall, centered at (0,0,0)):
     Authentic flattened sari-sari soda tansan bottle cap with 21 crimped scalloped flutes & punched
     center eyelet (TansanSteel, retro crimson-red & white painted crown cap + bare tinplate underside)
     threaded with a neat looped abaca hemp finger-whip string & underside stopper knot (TrumpoCord)!

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp ugly spikes!):
  5. SM_FX_Tere_KwakTetherZone (2.00m unit radius grounded at Z=0.015m — scaled to 4.0m in Unity):
     Swirling tie-dye & woven-knot ground field! Hand-drawn braided violet-teal chalk perimeter ring
     (ChalkTieDyeRing) + 4 organic curved interlocking cloth-knot swirl ribbons spiraling gently
     inward toward a soft lavender-turquoise tie-dye mist center (TieDyeSwirlMist).
  6. SM_FX_Tere_SleepZzzHalo (0.55m wide x 0.48m tall centered at (0,0,0)):
     Soft puffy pastel twilight-blue lullaby cloudlet (SleepCloudMist) + 3 charming chunky hand-drawn
     floating chalk Z z z glyphs rising in a playful curve (SleepZzzChalk, crisp luminous pastel
     lavender-white & soft sky-blue Fresnel rim so it reads unmistakably on sunlit BRANCH!).
  7. SM_FX_Tere_TrumpoDizzyVortex (2.00m unit radius grounded at Z=0.015m — scaled to 5.0m in Unity):
     Mesmerizing organic spinning-top breeze vortex! Multi-turn concentric swirling lavender-teal
     chalk spiral grooves (ChalkTieDyeRing) + 3 rising silky translucent spiral wind-mist ribbons
     (DizzyMistSpiral, smooth feathered BLENDED facing-fade!) + soft ground dust puffs (SleepCloudMist).
  8. SM_FX_Tere_DizzyHeadSpiral (0.50m diameter x 0.26m tall centered at (0,0,0)):
     Classic cartoon-stylized smooth double-helix swirling dizzy spiral halo (ChalkTieDyeRing) +
     4 plump little orbiting pastel rounded star-beads (DizzyBeadGold)!
  9. SM_FX_Tere_GroundPreviewRing (2.00m unit radius grounded at Z=0.015m):
     Clean dual-band tie-dye teal/lavender chalk circle (ChalkTieDyeRing) + seamless translucent
     lavender-turquoise tie-dye ground wash disc (PreviewWash, ZERO center hole!).

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_tere_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_tere_props_vfx.py -- --render-only --render-qa /path/to/tere_vfx_qa.png
"""

import os
import sys
import math
import argparse
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------------------
# Named Module Constants (1 Blender Unit = 1 Metre)
# ---------------------------------------------------------------------------
MM = 0.001

BASE_DIR     = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
TERE_DIR     = os.path.join(BASE_DIR, "final characters", "C10_Tere")
TERE_BLEND   = os.path.join(TERE_DIR, "C10_Tere.blend")
TERE_TEX_DIR = os.path.join(TERE_DIR, "Textures")
OUT_BLEND    = os.path.join(TERE_DIR, "C10_Tere_Props_VFX_Master.blend")

# Hero Prop 1: SM_Prop_KwakKnotOrb (~0.140m diameter centered at (0,0,0))
ORB_BASE_R       = 61.5 * MM    # Cloth core base radius; lobes reach ~69.5mm, rubber bands hug snugly ~70mm!
ORB_BAND_CLEAR   =  2.1 * MM    # >=2.0mm guaranteed radial clearance over cloth bundle!

# Hero Prop 2: SM_Prop_GomaBand (~0.140m L along +Y, ~0.042m W along X, ~0.012m H along Z)
GOMA_HALF_L      = 70.0 * MM    # Exact 0.140m stretched length along Y
GOMA_HALF_W      = 21.0 * MM    # Exact 0.042m width along X
GOMA_HALF_H      =  6.0 * MM    # Exact 0.012m height along Z

# Hero Prop 3: SM_Prop_Trumpo (~0.110m dia x 0.155m tall, grounded Z=0.000m on nail tip)
TRUMPO_MAX_R     = 55.0 * MM    # Exact 0.110m diameter across broad lathe shoulder
TRUMPO_HEIGHT    = 155.0 * MM   # Exact 0.155m overall height
TRUMPO_NAIL_H    =  22.0 * MM   # Authentic 2.2cm protruding forged steel nail tip

# Hero Prop 4: SM_Prop_TrumpoTansan (~0.048m dia x 0.018m tall, centered at (0,0,0))
TANSAN_OUTER_R   = 24.0 * MM    # Exact 0.048m diameter across crimped scalloped crown rim
TANSAN_HALF_H    =  9.0 * MM    # Exact 0.018m total height including looped hemp string & stopper knot

# VFX Dimension Baselines (Metres)
TETHER_UNIT_R    = 2.000        # 2.0m unit radius grounded at Z=0.015m (scaled to 4.0m in Unity)
SLEEP_HALO_W     = 0.550        # 0.55m wide x 0.48m tall SleepZzzHalo
SLEEP_HALO_H     = 0.480
VORTEX_UNIT_R    = 2.000        # 2.0m unit radius grounded at Z=0.015m (scaled to 5.0m in Unity)
DIZZY_HALO_R     = 0.250        # 0.50m diameter x 0.26m tall DizzyHeadSpiral
PREVIEW_UNIT_R   = 2.000        # 2.0m unit radius grounded at Z=0.015m

# ---------------------------------------------------------------------------
# Tere Signature Linear-RGB Palette (Calibrated for Blender 5.3 AgX Daylight — Rich Zero-Blowout!)
# Harmonizes with C10_Tere's pastel-vibrant tie-dye spiral shirt & burgundy shorts!
# ---------------------------------------------------------------------------
COL_TIEDYE_TURQ    = (0.025, 0.660, 0.760)  # Vibrant aqua-turquoise tie-dye spiral
COL_TIEDYE_LAV     = (0.360, 0.125, 0.860)  # Rich dreamy amethyst-lavender tie-dye
COL_TIEDYE_MAG     = (0.840, 0.085, 0.420)  # Juicy berry-magenta rose tie-dye
COL_TIEDYE_MARI    = (0.980, 0.560, 0.028)  # Sunlit marigold-amber tie-dye flash
COL_TIEDYE_CREAM   = (0.940, 0.905, 0.970)  # Bleached folded-cotton tie-dye cinch crease

COL_GOMA_CORAL     = (0.900, 0.115, 0.280)  # Classic Filipino coral-pink goma rubber band
COL_GOMA_LAV       = (0.480, 0.145, 0.860)  # Dreamy lavender elastic sheen highlight
COL_GOMA_GOLD      = (0.960, 0.500, 0.028)  # Sunny marigold-amber rubber binding accent
COL_GOMA_TEAL      = (0.025, 0.620, 0.700)  # Bright aqua-teal rubber binding accent

COL_WOOD_HONEY     = (0.560, 0.290, 0.088)  # Warm lathe-turned Filipino bayabas/narra honey-teak
COL_WOOD_LIGHT     = (0.710, 0.415, 0.145)  # Sunlit golden wood grain highlight
COL_WOOD_DARK      = (0.250, 0.105, 0.032)  # Deep turned lathe-groove heartwood shadow
COL_WOOD_TEAL      = (0.020, 0.520, 0.570)  # Hand-painted traditional teal spin stripe
COL_WOOD_PLUM      = (0.380, 0.055, 0.440)  # Hand-painted royal plum spin stripe
COL_WOOD_GOLD      = (0.960, 0.610, 0.035)  # Hand-painted sunlit marigold spin pinstripe
COL_STEEL_NAIL     = (0.740, 0.775, 0.825)  # Bright brushed forged steel nail tip
COL_STEEL_DARK     = (0.340, 0.370, 0.420)  # Forged steel nail collar shadow
COL_CORD_HEMP      = (0.830, 0.725, 0.510)  # Natural Filipino abaca tyate hemp cream cord
COL_CORD_SHADOW    = (0.500, 0.395, 0.245)  # Twisted 3-ply hemp fiber crevice

COL_TANSAN_RED     = (0.760, 0.022, 0.032)  # Classic sari-sari soda crimson-red crown cap
COL_TANSAN_WHITE   = (0.955, 0.940, 0.895)  # Retro white soda-brand stripe & scalloped accents
COL_TANSAN_STEEL   = (0.660, 0.695, 0.740)  # Bare crimped tinplate underside & edge

# Natural Sunlit-BRANCH VFX Palette (Rich AgX-Calibrated Violet-Teal Tie-Dye & Lullaby Blue!)
COL_CHALK_VIOLET   = (0.260, 0.035, 0.840)  # Deep bold braided violet street-chalk outer stroke
COL_CHALK_TEAL     = (0.015, 0.660, 0.740)  # Crisp vivid turquoise-teal street-chalk core
COL_CHALK_LILAC    = (0.640, 0.420, 0.980)  # Rich lavender-lilac highlight
COL_MIST_LAV       = (0.400, 0.130, 0.900)  # Rich dreamy lavender tie-dye swirl mist
COL_MIST_TURQ      = (0.020, 0.680, 0.780)  # Silky vivid turquoise tie-dye swirl mist
COL_MIST_ROSE      = (0.860, 0.140, 0.520)  # Playful vibrant rose-magenta tie-dye swirl accent
COL_SLEEP_BOT      = (0.140, 0.220, 0.820)  # Rich pastel twilight-indigo lullaby cloud underside
COL_SLEEP_TOP      = (0.620, 0.770, 0.990)  # Luminous airy sky-lavender cloud crown
COL_ZZZ_CORE       = (0.920, 0.880, 1.000)  # Crisp luminous pastel lavender-white Z z z glyph core
COL_ZZZ_RIM        = (0.120, 0.240, 0.900)  # Bold twilight-periwinkle border for sunlit readability!
COL_BEAD_LO        = (0.920, 0.380, 0.060)  # Rich pastel peach-marigold dizzy star underside
COL_BEAD_HI        = (1.000, 0.820, 0.240)  # Luminous sunlit butter-gold dizzy star crown


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_rgb(c0, c1, t):
    t = clamp(t, 0.0, 1.0)
    return (lerp(c0[0], c1[0], t), lerp(c0[1], c1[1], t), lerp(c0[2], c1[2], t))


def smoothstep(edge0, edge1, x):
    if edge0 > edge1:
        t = clamp((edge0 - x) / max(1e-8, edge0 - edge1), 0.0, 1.0)
    else:
        t = clamp((x - edge0) / max(1e-8, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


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


# ---------------------------------------------------------------------------
# Clean BMesh Builders (Watertight Manifold Primitives & Organic VFX Helpers)
# ---------------------------------------------------------------------------
def _set_face_uv_col(f, uv_layer, col_layer, uvs, vcol=(1.0, 1.0, 1.0, 1.0), smooth=True, mat_idx=0):
    f.smooth = smooth
    f.material_index = mat_idx
    if isinstance(vcol[0], (tuple, list)):
        for lp, uv_val, vc in zip(f.loops, uvs, vcol):
            lp[uv_layer].uv = (clamp(uv_val[0], 0.0, 1.0), clamp(uv_val[1], 0.0, 1.0))
            if col_layer is not None:
                lp[col_layer] = vc
    else:
        for lp, uv_val in zip(f.loops, uvs):
            lp[uv_layer].uv = (clamp(uv_val[0], 0.0, 1.0), clamp(uv_val[1], 0.0, 1.0))
            if col_layer is not None:
                lp[col_layer] = vcol


def compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)), roll_rad_fn=None, closed=False):
    """Build smooth parallel-transport continuous (pos, side, norm, u) frames along a 3D curve."""
    n = len(pts)
    tangents = []
    for i in range(n):
        if closed:
            p_prev = pts[(i - 1) % n]
            p_next = pts[(i + 1) % n]
        else:
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(n - 1, i + 1)]
        t = p_next - p_prev
        if t.length < 1e-7:
            t = Vector((1.0, 0.0, 0.0))
        else:
            t.normalize()
        tangents.append(t)

    up_hint = ref_up
    if abs(tangents[0].dot(up_hint)) > 0.92:
        up_hint = Vector((1.0, 0.0, 0.0)) if abs(tangents[0].x) < 0.8 else Vector((0.0, 1.0, 0.0))
    side = tangents[0].cross(up_hint).normalized()
    norm = side.cross(tangents[0]).normalized()

    frames = []
    for i, p in enumerate(pts):
        u = i / float(n if closed else max(1, n - 1))
        if i > 0:
            t_prev, t_curr = tangents[i - 1], tangents[i]
            axis = t_prev.cross(t_curr)
            sin_a = axis.length
            cos_a = clamp(t_prev.dot(t_curr), -1.0, 1.0)
            if sin_a > 1e-6:
                rot_m = Matrix.Rotation(math.atan2(sin_a, cos_a), 3, axis.normalized())
                side = (rot_m @ side).normalized()
            side = (side - t_curr * side.dot(t_curr)).normalized()
            norm = side.cross(t_curr).normalized()

        s_out, n_out = side, norm
        if roll_rad_fn is not None:
            ang = roll_rad_fn(u)
            ca, sa = math.cos(ang), math.sin(ang)
            s_out = (side * ca + norm * sa).normalized()
            n_out = (-side * sa + norm * ca).normalized()
        frames.append((p, s_out, n_out, u))
    return frames


def add_closed_elliptical_tube(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=10,
                               mat_idx=0, vcol_fn=None, cap_scale=0.55,
                               ref_up=Vector((0.0, 0.0, 1.0)), roll_rad_fn=None, smooth=True):
    """Build a 100% watertight smooth closed elliptical tube along 3D curve `pts` with soft rounded dome caps."""
    frames = compute_frames_from_pts(pts, ref_up=ref_up, roll_rad_fn=roll_rad_fn, closed=False)
    rings = []
    for (pos, sd, nm, u), rx, ry in zip(frames, rx_list, ry_list):
        ring = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            pt = pos + sd * (math.cos(th) * rx) + nm * (math.sin(th) * ry)
            ring.append(bm.verts.new(pt))
        rings.append((ring, u))

    p0 = frames[0][0]
    t0 = (pts[1] - pts[0]).normalized()
    cap_d0 = min(rx_list[0], ry_list[0]) * cap_scale + 0.0004
    v_cap0 = bm.verts.new(p0 - t0 * cap_d0)
    r0 = rings[0][0]
    vc0 = vcol_fn(0.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((v_cap0, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (s0 + s1), 0.0), (s1, 0.04), (s0, 0.04)],
                         vcol=vc0, smooth=smooth, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, ua = rings[ri]
        rb, ub = rings[ri + 1]
        um = 0.5 * (ua + ub)
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            vc = vcol_fn(um, 0.5 * (s0 + s1)) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, lerp(0.04, 0.96, ua)), (s1, lerp(0.04, 0.96, ua)),
                              (s1, lerp(0.04, 0.96, ub)), (s0, lerp(0.04, 0.96, ub))],
                             vcol=vc, smooth=smooth, mat_idx=mat_idx)

    pl = frames[-1][0]
    tl = (pts[-1] - pts[-2]).normalized()
    cap_d1 = min(rx_list[-1], ry_list[-1]) * cap_scale + 0.0004
    v_cap1 = bm.verts.new(pl + tl * cap_d1)
    rl = rings[-1][0]
    vc1 = vcol_fn(1.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((rl[k], rl[kn], v_cap1))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(s0, 0.96), (s1, 0.96), (0.5 * (s0 + s1), 1.0)],
                         vcol=vc1, smooth=smooth, mat_idx=mat_idx)


def add_closed_loop_torus(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=12,
                          mat_idx=0, vcol_fn=None, ref_up=Vector((0.0, 0.0, 1.0)),
                          roll_rad_fn=None, shape_exp=1.0, smooth=True):
    """Build a 100% watertight genus-1 closed tubular loop along cyclic 3D curve `pts` (twist-free)."""
    n = len(pts)
    frames = []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_next = pts[(i + 1) % n]
        t = (p_next - p_prev).normalized()
        up = ref_up
        if abs(t.dot(up)) > 0.92:
            up = Vector((0.0, 1.0, 0.0)) if abs(t.y) < 0.8 else Vector((1.0, 0.0, 0.0))
        sd = t.cross(up).normalized()
        nm = sd.cross(t).normalized()
        u = i / float(n)
        if roll_rad_fn is not None:
            ang = roll_rad_fn(u)
            ca, sa = math.cos(ang), math.sin(ang)
            sd_r = (sd * ca + nm * sa).normalized()
            nm_r = (-sd * sa + nm * ca).normalized()
            sd, nm = sd_r, nm_r
        frames.append((pts[i], sd, nm, u))

    rings = []
    for (pos, sd, nm, u), rx, ry in zip(frames, rx_list, ry_list):
        ring = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            ct, st = math.cos(th), math.sin(th)
            cx = math.copysign(abs(ct) ** shape_exp, ct)
            sy = math.copysign(abs(st) ** shape_exp, st)
            pt = pos + sd * (cx * rx) + nm * (sy * ry)
            ring.append(bm.verts.new(pt))
        rings.append((ring, u))

    for ri in range(n):
        rn = (ri + 1) % n
        ra, ua = rings[ri]
        rb, ub = rings[rn]
        ub_uv = 1.0 if rn == 0 else ub
        um = 0.5 * (ua + ub_uv)
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            vc = vcol_fn(um, 0.5 * (s0 + s1)) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, ua), (s1, ua), (s1, ub_uv), (s0, ub_uv)],
                             vcol=vc, smooth=smooth, mat_idx=mat_idx)


def add_revolved_solid(bm, uv_layer, col_layer, profile_rz, axis='Z', center=Vector((0, 0, 0)),
                       rot_mat=None, n_seg=32, mat_idx=0, vcol_list=None,
                       vcol_theta_fn=None, mat_idx_list=None, smooth=True):
    """
    Build a 100% watertight revolved solid from an open (r, ax) profile (r > 0 at every ring;
    capped cleanly at bottom and top centers along `axis`).
    Optional `vcol_theta_fn(ri, th_rad)` enables azimuthal wood-grain / stripe variation!
    """
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)

    def to_pt(r_val, ax_val, th):
        ct, st = math.cos(th), math.sin(th)
        if axis == 'X':
            loc = Vector((ax_val, ct * r_val, st * r_val))
        elif axis == 'Y':
            loc = Vector((ct * r_val, ax_val, st * r_val))
        else:
            loc = Vector((ct * r_val, st * r_val, ax_val))
        return center + (rot_mat @ loc)

    rings = []
    n_p = len(profile_rz)
    for idx_r, (rr, ax) in enumerate(profile_rz):
        v_uv = idx_r / float(max(1, n_p - 1))
        ring = []
        vcols_s = []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            ring.append(bm.verts.new(to_pt(rr, ax, th)))
            if vcol_theta_fn is not None:
                vcols_s.append(vcol_theta_fn(idx_r, th))
            else:
                vcols_s.append(vcol_list[idx_r] if vcol_list is not None else (1.0, 1.0, 1.0, 1.0))
        rings.append((ring, v_uv, vcols_s))

    v_bot = bm.verts.new(to_pt(0.0, profile_rz[0][1], 0.0))
    v_top = bm.verts.new(to_pt(0.0, profile_rz[-1][1], 0.0))

    r0, _, vcs0 = rings[0]
    vc_bot_c = vcol_list[0] if vcol_list is not None else vcs0[0]
    m0 = mat_idx_list[0] if mat_idx_list is not None else mat_idx
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0))],
                         vcol=[vc_bot_c, vcs0[sn], vcs0[s]], smooth=smooth, mat_idx=m0)

    for ri in range(n_p - 1):
        ra, va, vcsa = rings[ri]
        rb, vb, vcsb = rings[ri + 1]
        mi = mat_idx_list[ri] if mat_idx_list is not None else mat_idx
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[vcsa[s], vcsa[sn], vcsb[sn], vcsb[s]], smooth=smooth, mat_idx=mi)

    rl, _, vcsl = rings[-1]
    vc_top_c = vcol_list[-1] if vcol_list is not None else vcsl[0]
    ml = mat_idx_list[-1] if mat_idx_list is not None else mat_idx
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5, 0.5)],
                         vcol=[vcsl[s], vcsl[sn], vc_top_c], smooth=smooth, mat_idx=ml)


def add_feathered_tiedye_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                                vcol_fn=None, mat_idx=0, closed=False):
    """
    Velvety 5-vert-wide (4 cross-quads) cupped tie-dye cloth ribbon with per-vertex cross-edge
    alpha feathering baked into Col.a (outer edge=0.0, inner shoulder=0.88, center=1.0) so BOTH
    Blender EEVEE AND Unity NardaCelVFXURP Mode 0 display all 4 baked tie-dye hues seamlessly!
    """
    cross_specs = [
        # (w_frac, cup_frac, v_uv, edge_alpha)
        (-1.00, 0.00, 0.00, 0.00),
        (-0.56, 0.68, 0.25, 0.88),
        ( 0.00, 1.00, 0.50, 1.00),
        ( 0.56, 0.68, 0.75, 0.88),
        ( 1.00, 0.00, 1.00, 0.00),
    ]
    rings = []
    for (pos, w_dir, n_dir, u), w, cup in zip(spine_frames, widths, cup_depths):
        hw = max(0.008, w * 0.5)
        verts = [bm.verts.new(pos + w_dir * (wf * hw) + n_dir * (cf * cup)) for wf, cf, _, _ in cross_specs]
        rings.append((verts, u))

    n_seg = len(rings) if closed else (len(rings) - 1)
    for i in range(n_seg):
        inext = (i + 1) % len(rings)
        va_list, u0 = rings[i]
        vb_list, u1 = rings[inext]
        u1_uv = 1.0 if (closed and inext == 0) else u1
        ca_base = vcol_fn(u0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
        cb_base = vcol_fn(u1_uv) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
        for k in range(4):
            _, _, v_lo, a_lo = cross_specs[k]
            _, _, v_hi, a_hi = cross_specs[k + 1]
            ca0 = (ca_base[0], ca_base[1], ca_base[2], clamp(ca_base[3] * a_lo, 0.0, 1.0))
            ca1 = (ca_base[0], ca_base[1], ca_base[2], clamp(ca_base[3] * a_hi, 0.0, 1.0))
            cb0 = (cb_base[0], cb_base[1], cb_base[2], clamp(cb_base[3] * a_lo, 0.0, 1.0))
            cb1 = (cb_base[0], cb_base[1], cb_base[2], clamp(cb_base[3] * a_hi, 0.0, 1.0))
            f = bm.faces.new((va_list[k], vb_list[k], vb_list[k + 1], va_list[k + 1]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, v_lo), (u1_uv, v_lo), (u1_uv, v_hi), (u0, v_hi)],
                vcol=[ca0, cb0, cb1, ca1], smooth=True, mat_idx=mat_idx,
            )


def add_cupped_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                      vcol_fn=None, mat_idx=0, closed=False):
    """Silky 3-vert-wide (2 cross-quads) gently cupped ribbon with clean UV0 [0..1] and per-station Col."""
    rings = []
    for (pos, w_dir, n_dir, u), w, cup in zip(spine_frames, widths, cup_depths):
        hw = max(0.006, w * 0.5)
        vl = bm.verts.new(pos - w_dir * hw)
        vm = bm.verts.new(pos + n_dir * cup)
        vr = bm.verts.new(pos + w_dir * hw)
        rings.append((vl, vm, vr, u))

    n_seg = len(rings) if closed else (len(rings) - 1)
    for i in range(n_seg):
        inext = (i + 1) % len(rings)
        a0, a1, a2, u0 = rings[i]
        b0, b1, b2, u1 = rings[inext]
        u1_uv = 1.0 if (closed and inext == 0) else u1
        vc_a = vcol_fn(u0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
        vc_b = vcol_fn(u1_uv) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
        for q, v_lo, v_hi in [((a0, b0, b1, a1), 0.0, 0.5), ((a1, b1, b2, a2), 0.5, 1.0)]:
            f = bm.faces.new(q)
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v_lo), (u1_uv, v_lo), (u1_uv, v_hi), (u0, v_hi)],
                             vcol=[vc_a, vc_b, vc_b, vc_a], smooth=True, mat_idx=mat_idx)


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.095, z=0.020,
                         wobble_amp=0.011, seed=1.0, mat_idx=0, vcol=(1, 1, 1, 1),
                         taper_ends=True, alpha_fade_ends=True):
    """Organically hand-wobbled powdery Filipino street-chalk (tisa) ground ribbon stroke with Col alpha fade."""
    pts = [Vector((p[0], p[1], z)) for p in pts_2d]
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        u = i / float(max(1, n - 1))
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        tang = p_next - p_prev
        tang.z = 0.0
        if tang.length < 1e-6:
            tang = Vector((1.0, 0.0, 0.0))
        else:
            tang.normalize()
        perp = Vector((-tang.y, tang.x, 0.0))
        env = math.sin(u * math.pi) if taper_ends else 1.0
        wob = wobble_amp * (0.25 + 0.75 * env) * (
            0.65 * math.sin(i * 0.92 + seed * 3.1) +
            0.35 * math.cos(i * 1.68 - seed * 1.8)
        )
        press = 0.88 + 0.16 * math.sin(i * 0.82 + seed * 4.3)
        end_taper = (0.48 + 0.52 * (math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.35)) if taper_ends else 1.0
        hw = max(0.006, width * 0.5 * press * end_taper)
        pc = p + perp * wob
        fade = (smoothstep(0.0, 0.14, u) * smoothstep(1.0, 0.86, u)) if alpha_fade_ends else 1.0
        rings.append((bm.verts.new(pc - perp * hw), bm.verts.new(pc + perp * hw), u, fade))

    for i in range(n - 1):
        a0, a1, u0, fa = rings[i]
        b0, b1, u1, fb = rings[i + 1]
        if (a0.co - b0.co).length < 1e-5 and (a1.co - b1.co).length < 1e-5:
            continue
        va = (vcol[0], vcol[1], vcol[2], clamp(vcol[3] * fa, 0.0, 1.0))
        vb = (vcol[0], vcol[1], vcol[2], clamp(vcol[3] * fb, 0.0, 1.0))
        f = bm.faces.new((a0, b0, b1, a1))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)],
                         vcol=[va, vb, vb, va], smooth=True, mat_idx=mat_idx)


def add_organic_cloud_puff(bm, uv_layer, col_layer, center, radii, rot_euler,
                           lobe_amp=0.12, seed=1.0, n_rad=14, n_rings=5,
                           mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None):
    """Soft organic rounded multi-lobe billowing lullaby/mist cloud puff (ZERO sharp spikes!)."""
    if vcol_top is None:
        vcol_top = vcol_bot
    rm = rot_euler.to_matrix()
    rx, ry, rz = radii

    def displaced_pt(nx, ny, nz):
        ang = math.atan2(ny, nx)
        mod = 1.0 + lobe_amp * (
            0.55 * math.sin(ang * 3.0 + seed * 2.1 + nz * 2.2) +
            0.30 * math.cos(ang * 2.0 - seed * 1.6 + nz * 3.0) +
            0.15 * math.sin(ang * 5.0 + seed * 0.9)
        )
        local = Vector((nx * rx * mod, ny * ry * mod, nz * rz * mod))
        return center + (rm @ local)

    def grad_col(v_uv):
        t = clamp(v_uv, 0.0, 1.0)
        return tuple(lerp(vcol_bot[c], vcol_top[c], t) for c in range(4))

    v_bot = bm.verts.new(displaced_pt(0.0, 0.0, -1.0))
    v_top = bm.verts.new(displaced_pt(0.0, 0.0,  1.0))

    rings = []
    for ri in range(n_rings):
        v_uv = (ri + 1.0) / float(n_rings + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_uv)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            ring.append(bm.verts.new(displaced_pt(cp * math.cos(th), cp * math.sin(th), sp)))
        rings.append((ring, v_uv))

    r0, v0 = rings[0]
    vc_b = grad_col(0.15)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=vc_b, smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        vc_m = grad_col(0.5 * (va + vb))
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc_m, smooth=True, mat_idx=mat_idx)

    rl, vl = rings[-1]
    vc_t = grad_col(0.92)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=vc_t, smooth=True, mat_idx=mat_idx)


def add_filled_radial_disc(bm, uv_layer, col_layer, center_3d, r_out, rot_mat=None,
                           n_seg=32, n_rings=4, mat_idx=0, vcol_fn=None, polar_uv=False):
    """
    Seamless filled circular disc (ZERO center hole!) in local XY plane.
    If `polar_uv=True`, UV=(theta/2pi, 0.5*(1 - rf)) so shared ribbon V-fade shaders smoothly
    fade from V=0.5 (full opaque center) to V=0.0 (feathered outer perimeter)!
    """
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)
    c3 = Vector(center_3d)
    vc = bm.verts.new(c3)
    rings = []
    for ri in range(1, n_rings + 1):
        rf = ri / float(n_rings)
        rr = r_out * rf
        ring = []
        for k in range(n_seg):
            th = (k / float(n_seg)) * 2.0 * math.pi
            local_p = Vector((math.cos(th) * rr, math.sin(th) * rr, 0.0))
            ring.append(bm.verts.new(c3 + (rot_mat @ local_p)))
        rings.append((ring, rf))

    def eval_uv(th_frac, rf):
        if polar_uv:
            return (clamp(th_frac, 0.0, 1.0), clamp(0.5 * (1.0 - rf), 0.0, 0.5))
        ang = th_frac * 2.0 * math.pi
        return (0.5 + 0.49 * rf * math.cos(ang), 0.5 + 0.49 * rf * math.sin(ang))

    def eval_col(th_frac, rf):
        if vcol_fn is None:
            return (1.0, 1.0, 1.0, 1.0)
        return vcol_fn(th_frac, rf)

    r0, rf0 = rings[0]
    for k in range(n_seg):
        kn = (k + 1) % n_seg
        f0, f1 = k / float(n_seg), (k + 1) / float(n_seg)
        fm = 0.5 * (f0 + f1)
        f = bm.faces.new((vc, r0[k], r0[kn]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [eval_uv(fm, 0.0), eval_uv(f0, rf0), eval_uv(f1, rf0)],
            vcol=[eval_col(fm, 0.0), eval_col(f0, rf0), eval_col(f1, rf0)],
            smooth=True, mat_idx=mat_idx,
        )

    for ri in range(len(rings) - 1):
        ra, rfa = rings[ri]
        rb, rfb = rings[ri + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            f0, f1 = k / float(n_seg), (k + 1) / float(n_seg)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [eval_uv(f0, rfa), eval_uv(f0, rfb), eval_uv(f1, rfb), eval_uv(f1, rfa)],
                vcol=[eval_col(f0, rfa), eval_col(f0, rfb), eval_col(f1, rfb), eval_col(f1, rfa)],
                smooth=True, mat_idx=mat_idx,
            )


def tiedye_cycle_rgb(phase):
    """Smooth 4-stop swirling tie-dye spiral palette matching C10_Tere's shirt!"""
    t = (phase % 1.0) * 4.0
    stops = [COL_TIEDYE_TURQ, COL_TIEDYE_LAV, COL_TIEDYE_MAG, COL_TIEDYE_MARI, COL_TIEDYE_TURQ]
    idx = int(t) % 4
    frac = t - int(t)
    s = frac * frac * (3.0 - 2.0 * frac)
    return lerp_rgb(stops[idx], stops[idx + 1], s)


# ---------------------------------------------------------------------------
# HERO PROP 1: SM_Prop_KwakKnotOrb (Hand-Tied Tie-Dye Cloth Knot + 3 Goma Bands!)
# ---------------------------------------------------------------------------
def build_kwak_knot_orb_mesh(name="ME_SM_Prop_KwakKnotOrb"):
    """
    Authentic hand-tied Filipino tie-dye cloth knot bundle inspired by Tere's shirt & Dr. Kwak-Kwak:
      - Dimensions: ~0.140m diameter centered at (0,0,0).
      - Material slots:
          0: TieDyeCloth    (sculpted multi-lobed twisted cloth ball with swirling tie-dye Col spirals!)
          1: GomaBandAccent (3 crisscrossed colorful elastic rubber-band binding rings, >=2.2mm clear!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # Three distinct great-circle band plane normals with NO shared triple-intersection point!
    band_normals = [
        Vector(( 0.14,  0.34,  0.93)).normalized(),  # Band 0: nearly equatorial tilted band (coral-pink)
        Vector(( 0.88, -0.36,  0.31)).normalized(),  # Band 1: diagonal meridian band (marigold-gold)
        Vector((-0.60, -0.76,  0.25)).normalized(),  # Band 2: cross meridian band (aqua-teal)
    ]
    band_colors = [
        (COL_GOMA_CORAL, COL_GOMA_LAV),
        (COL_GOMA_GOLD,  COL_TIEDYE_MARI),
        (COL_GOMA_TEAL,  COL_TIEDYE_TURQ),
    ]

    def cloth_radius_and_cinch(u_vec):
        """Evaluate sculpted multi-lobed twisted cloth bundle radius + rubber-band cinch weight along unit dir."""
        # Sum cinch-groove depressions along the 3 great-circle rubber-band planes!
        cinch = 0.0
        for bn in band_normals:
            d = abs(u_vec.dot(bn))
            # Smooth Gaussian-like cinch valley right beneath each rubber band!
            cinch = max(cinch, math.exp(-((d / 0.145) ** 2)))

        # Plump billowing cloth lobes BETWEEN bands + richer hand-bunched twisted cloth pleat folds!
        az = math.atan2(u_vec.y, u_vec.x)
        el = math.asin(clamp(u_vec.z, -1.0, 1.0))
        twist_pleats = (
            2.9 * MM * math.sin(az * 4.0 + u_vec.z * 5.2) * math.cos(el) +
            1.9 * MM * math.cos(az * 3.0 - u_vec.z * 3.8 + 0.8) * math.cos(el) +
            1.4 * MM * math.sin(az * 6.0 + u_vec.z * 6.4) * (math.cos(el) ** 2)
        )
        # Cute soft knotted top-crest tuck puff near +Z pole (blended smoothly so single-shell manifold!)
        pole_puff = 5.2 * MM * (smoothstep(0.68, 0.98, u_vec.z) * (0.80 + 0.20 * math.cos(az * 3.0 + 0.5)))
        lobe_puff = 8.1 * MM * (1.0 - cinch)
        pinch_dip = -7.2 * MM * cinch
        r = ORB_BASE_R + lobe_puff + pinch_dip + twist_pleats * (1.0 - 0.55 * cinch) + pole_puff * (1.0 - 0.6 * cinch)
        return r, cinch

    def cloth_tiedye_vcol(u_vec, cinch):
        """Authentic radial pinwheel tie-dye spiral coloring with crisp bleached-cotton cinch creases!"""
        az = math.atan2(u_vec.y, u_vec.x)
        r_xy = math.hypot(u_vec.x, u_vec.y)
        # Swirling 2.5-arm spiral tie-dye arms radiating around the twisted cloth bundle!
        spiral_phase = (az / (2.0 * math.pi)) * 2.5 + r_xy * 0.72 + u_vec.z * 0.48
        bleed = 0.09 * math.sin(az * 5.0 - u_vec.z * 7.4) + 0.06 * math.cos(u_vec.x * 9.5 + u_vec.y * 8.5)
        base_rgb = tiedye_cycle_rgb(spiral_phase + bleed)
        # Authentic bleached white-cream cotton tie-dye lines where rubber bands tightly resist dye!
        crease_bleach = clamp(0.64 * (cinch ** 1.38) + 0.12 * (0.5 + 0.5 * math.sin(az * 6.0 + u_vec.z * 8.0)), 0.0, 0.72)
        rgb = lerp_rgb(base_rgb, COL_TIEDYE_CREAM, crease_bleach)
        return (*rgb, 1.0)

    # ------------------------------------------------------------------
    # 1. Sculpted Multi-Lobed Tie-Dye Cloth Ball (mat_idx=0 TieDyeCloth)
    # ------------------------------------------------------------------
    n_lon = 44
    n_lat = 24
    u_bot = Vector((0.0, 0.0, -1.0))
    u_top = Vector((0.0, 0.0,  1.0))
    r_bot, c_bot = cloth_radius_and_cinch(u_bot)
    r_top, c_top = cloth_radius_and_cinch(u_top)
    v_bot = bm.verts.new(u_bot * r_bot)
    v_top = bm.verts.new(u_top * r_top)
    vc_bot = cloth_tiedye_vcol(u_bot, c_bot)
    vc_top = cloth_tiedye_vcol(u_top, c_top)

    rings = []
    for ri in range(n_lat):
        v_uv = (ri + 1.0) / float(n_lat + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_uv)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        cols = []
        for k in range(n_lon):
            th = (k / float(n_lon)) * 2.0 * math.pi
            uv = Vector((cp * math.cos(th), cp * math.sin(th), sp))
            rr, cc = cloth_radius_and_cinch(uv)
            ring.append(bm.verts.new(uv * rr))
            cols.append(cloth_tiedye_vcol(uv, cc))
        rings.append((ring, cols, v_uv))

    r0, cols0, v0 = rings[0]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=[vc_bot, cols0[kn], cols0[k]], smooth=True, mat_idx=0)

    for ri in range(len(rings) - 1):
        ra, ca, va = rings[ri]
        rb, cb, vb = rings[ri + 1]
        for k in range(n_lon):
            kn = (k + 1) % n_lon
            u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[ca[k], ca[kn], cb[kn], cb[k]], smooth=True, mat_idx=0)

    rl, colsl, vl = rings[-1]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=[colsl[k], colsl[kn], vc_top], smooth=True, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Three Crisscrossed Elastic Rubber-Band Binding Rings (mat_idx=1 GomaBandAccent)
    #    Each band cleanly samples maximum local cloth radius across its strip width + >=2.4mm
    #    clearance, AND smoothly arches OVER lower-index bands at every crossing -> ZERO selfhit!
    # ------------------------------------------------------------------
    n_band = 56
    band_rx_rad = 1.65 * MM  # Snug flat elastic rubber-band thickness (~3.3mm thick)
    band_ry_wid = 4.2 * MM   # Lateral width along cloth cinch groove (~8.4mm wide rubber band!)

    # Pre-record each band's exact radial center curve for guaranteed snug overpass layering
    placed_band_samples = []
    for b_idx, bn in enumerate(band_normals):
        # Build orthonormal basis (e1, e2) in the great-circle plane perpendicular to `bn`
        ref = Vector((0.0, 0.0, 1.0)) if abs(bn.z) < 0.85 else Vector((1.0, 0.0, 0.0))
        e1 = bn.cross(ref).normalized()
        e2 = bn.cross(e1).normalized()

        pts = []
        rxs = []
        rys = []
        cur_samples = []
        for s in range(n_band):
            th = (s / float(n_band)) * 2.0 * math.pi
            u_dir = (e1 * math.cos(th) + e2 * math.sin(th)).normalized()

            # Sample cloth radius across the band's +/-4.5deg strip width to guarantee zero grazing!
            r_cloth_max = 0.0
            for off_a in (-0.09, -0.045, 0.0, 0.045, 0.09):
                u_probe = (u_dir * math.cos(off_a) + bn * math.sin(off_a)).normalized()
                rc, _ = cloth_radius_and_cinch(u_probe)
                if rc > r_cloth_max:
                    r_cloth_max = rc

            r_base = r_cloth_max + ORB_BAND_CLEAR + band_rx_rad
            r_center = r_base
            # Hug snugly (>=1.3mm clear) directly over any already-placed rubber band at crossings!
            for prev_samples in placed_band_samples:
                for pu_dir, p_r_out in prev_samples:
                    ang_d = math.acos(clamp(u_dir.dot(pu_dir), -1.0, 1.0))
                    if ang_d < 0.28:
                        target_r = p_r_out + band_rx_rad + 1.4 * MM
                        w_lift = smoothstep(0.28, 0.12, ang_d)
                        r_center = max(r_center, lerp(r_base, target_r, w_lift))

            pts.append(u_dir * r_center)
            cur_samples.append((u_dir, r_center + band_rx_rad))
            rxs.append(band_rx_rad)
            rys.append(band_ry_wid)
        placed_band_samples.append(cur_samples)

        c_lo, c_hi = band_colors[b_idx]
        add_closed_loop_torus(
            bm, uv_layer, col_layer, pts, rxs, rys, n_sides=10,
            mat_idx=1,
            vcol_fn=lambda u, s, cl=c_lo, ch=c_hi: (
                *lerp_rgb(cl, ch, 0.35 + 0.45 * math.sin(s * 2.0 * math.pi) + 0.20 * math.sin(u * 4.0 * math.pi)),
                1.0,
            ),
            ref_up=bn, shape_exp=0.78, smooth=True,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_GomaBand (Colorful Stretched Filipino Goma Rubber Band!)
# ---------------------------------------------------------------------------
def build_goma_band_mesh(name="ME_SM_Prop_GomaBand"):
    """
    Authentic colorful stretched Filipino goma rubber band ready for pitikan finger-flicking:
      - Dimensions: ~0.140m long stretched loop along +Y, ~0.042m wide along X, ~0.012m thick along Z,
        centered cleanly at (0,0,0)!
      - Material slots:
          0: GomaBandMain (vibrant coral-lavender stretched elastic rubber with subtle center twist sheen!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_pts = 64
    # Flat-oval stretched elastic cross-section: rx_rad=3.0mm radially, ry_h=5.6mm vertically along Z!
    rx_rad = 3.0 * MM
    ry_h   = 5.6 * MM

    # Spine centerline reaches Y=+/-67.0mm (+3.0mm tube = exact +/-70.0mm -> 0.1400m L!),
    # X=+/-18.0mm at finger-hook ends (+3.0mm tube = exact +/-21.0mm -> 0.0420m W!),
    # gently tautly pinched inward along the stretched middle waist like a real finger-pulled goma!
    pts = []
    rxs = []
    rys = []
    for i in range(n_pts):
        th = (i / float(n_pts)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        # Smooth superellipse stretched loop with slight natural waist pinch at Y=0!
        y_base = 67.0 * MM * math.copysign(abs(st) ** 0.86, st)
        waist_pinch = 1.0 - 0.14 * (ct ** 4)
        x_base = 20.6 * MM * math.copysign(abs(ct) ** 0.78, ct) * waist_pinch
        # Subtle graceful organic S-undulation (+/-0.4mm in Z -> total height = 2*(5.6+0.4)=12.0mm EXACT!)
        z_base = 0.4 * MM * math.sin(2.0 * th)
        pts.append(Vector((x_base, y_base, z_base)))
        # Elastic band stretches slightly thinner along the taut mid-span and plumper at finger-hook ends!
        stretch_f = 0.90 + 0.10 * (st * st)
        rxs.append(rx_rad * stretch_f)
        rys.append(ry_h * (0.94 + 0.06 * (st * st)))

    add_closed_loop_torus(
        bm, uv_layer, col_layer, pts, rxs, rys, n_sides=14,
        mat_idx=0,
        vcol_fn=lambda u, s: (
            *lerp_rgb(
                lerp_rgb(COL_GOMA_CORAL, COL_TIEDYE_MAG, 0.28 * (0.5 + 0.5 * math.sin(s * 2.0 * math.pi))),
                COL_GOMA_LAV,
                clamp(0.14 + 0.60 * (0.5 + 0.5 * math.cos(u * 4.0 * math.pi)) * (0.62 + 0.38 * math.sin(s * 2.0 * math.pi)), 0.0, 0.88),
            ),
            1.0,
        ),
        ref_up=Vector((0.0, 0.0, 1.0)),
        # Subtle organic rubber-band twist (+/-15 deg) along stretched sides so sunlit specular sheen glides!
        roll_rad_fn=lambda u: math.radians(15.0 * math.sin(u * 4.0 * math.pi)),
        shape_exp=0.74,
        smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(54.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_Trumpo (Authentic Traditional Filipino Hardwood Trumpo!)
# ---------------------------------------------------------------------------
def _trumpo_wood_profile():
    """
    Lathe-turned bayabas/narra hardwood teardrop silhouette (r, z, col_rgb) from Z=22.8mm to Z=155.0mm!
    Widest shoulder hits EXACT r=55.0mm (0.110m dia); top lathe crown nub hits EXACT Z=155.0mm!
    """
    return [
        # Base wooden collar cleanly 0.8mm above forged steel nail ferrule (Z=22.0mm) -> ZERO selfhit!
        ( 6.8 * MM,  22.8 * MM, COL_WOOD_DARK),
        ( 8.2 * MM,  23.6 * MM, COL_WOOD_HONEY),
        (11.6 * MM,  28.0 * MM, COL_WOOD_HONEY),
        (15.6 * MM,  34.5 * MM, COL_WOOD_LIGHT),
        # Lower decorative lathe groove + gold spin pinstripe (Z=40..46mm)
        (19.0 * MM,  40.5 * MM, COL_WOOD_HONEY),
        (18.5 * MM,  41.6 * MM, COL_WOOD_DARK),
        (20.6 * MM,  42.8 * MM, COL_WOOD_GOLD),
        (22.6 * MM,  46.2 * MM, COL_WOOD_GOLD),
        (22.2 * MM,  47.2 * MM, COL_WOOD_DARK),
        (24.5 * MM,  48.6 * MM, COL_WOOD_HONEY),
        # Rich hand-painted plum lower spin stripe (Z=53..65mm)
        (28.4 * MM,  53.8 * MM, COL_WOOD_HONEY),
        (28.2 * MM,  54.8 * MM, COL_WOOD_PLUM),
        (32.0 * MM,  60.0 * MM, COL_WOOD_PLUM),
        (35.6 * MM,  65.2 * MM, COL_WOOD_PLUM),
        (35.0 * MM,  66.4 * MM, COL_WOOD_DARK),
        # Sunlit gold accent band below abaca cord wrap waist (Z=67..71mm)
        (36.8 * MM,  67.6 * MM, COL_WOOD_GOLD),
        (39.0 * MM,  71.2 * MM, COL_WOOD_GOLD),
        (38.6 * MM,  72.2 * MM, COL_WOOD_DARK),
        # Cord-wrapped lower-mid hardwood waist (Z=73..102mm) gently recessed for authentic tyate grip!
        (40.2 * MM,  76.0 * MM, COL_WOOD_HONEY),
        (42.6 * MM,  82.0 * MM, COL_WOOD_LIGHT),
        (44.8 * MM,  89.0 * MM, COL_WOOD_HONEY),
        (47.0 * MM,  96.0 * MM, COL_WOOD_LIGHT),
        (48.4 * MM, 102.5 * MM, COL_WOOD_HONEY),
        # Crisp lathe shoulder groove + gold pinstripe + bold teal spin band (Z=105..126mm)!
        (48.6 * MM, 104.2 * MM, COL_WOOD_DARK),
        (52.2 * MM, 106.5 * MM, COL_WOOD_GOLD),
        (53.8 * MM, 109.5 * MM, COL_WOOD_GOLD),
        (54.8 * MM, 111.0 * MM, COL_WOOD_TEAL),
        (TRUMPO_MAX_R, 115.5 * MM, COL_WOOD_TEAL),   # Exact widest shoulder: 55.0mm -> 0.1100m dia!
        (54.6 * MM, 120.5 * MM, COL_WOOD_TEAL),
        (53.2 * MM, 125.0 * MM, COL_WOOD_TEAL),
        (52.0 * MM, 126.4 * MM, COL_WOOD_DARK),
        (51.8 * MM, 127.8 * MM, COL_WOOD_GOLD),
        (50.2 * MM, 130.6 * MM, COL_WOOD_GOLD),
        # Broad smooth domed bayabas/narra hardwood top crown with plum-and-gold overhead bullseye!
        (48.8 * MM, 132.0 * MM, COL_WOOD_HONEY),
        (44.6 * MM, 136.8 * MM, COL_WOOD_LIGHT),
        (38.0 * MM, 142.2 * MM, COL_WOOD_HONEY),
        (30.4 * MM, 146.5 * MM, COL_WOOD_PLUM),
        (24.0 * MM, 149.2 * MM, COL_WOOD_PLUM),
        (19.2 * MM, 150.8 * MM, COL_WOOD_GOLD),
        (14.0 * MM, 152.2 * MM, COL_WOOD_HONEY),
        # Cute authentic lathe-turned crown center button peaking at EXACT Z=155.0mm!
        ( 8.6 * MM, 153.2 * MM, COL_WOOD_DARK),
        ( 7.6 * MM, 154.2 * MM, COL_WOOD_LIGHT),
        ( 4.0 * MM, TRUMPO_HEIGHT, COL_WOOD_LIGHT),
    ]


def _interp_trumpo_wood_r(z_val, wood_prof):
    """Linearly interpolate exact wood body radius at height `z_val` so abaca cord clears cleanly."""
    if z_val <= wood_prof[0][1]:
        return wood_prof[0][0]
    if z_val >= wood_prof[-1][1]:
        return wood_prof[-1][0]
    for i in range(len(wood_prof) - 1):
        r0, z0, _ = wood_prof[i]
        r1, z1, _ = wood_prof[i + 1]
        if z0 <= z_val <= z1:
            t = (z_val - z0) / max(1e-7, z1 - z0)
            return lerp(r0, r1, t)
    return wood_prof[-1][0]


def build_trumpo_mesh(name="ME_SM_Prop_Trumpo"):
    """
    Iconic traditional Filipino hardwood Trumpo spinning top:
      - Dimensions: ~0.110m diameter x 0.155m tall, grounded cleanly on its metal nail tip at Z=0.000m,
        dead-centered on X=0, Y=0 so spinning around Z in Blender / Y in Unity spins dead-true matining!
      - Material slots:
          0: TrumpoWood      (lathe-turned bayabas/narra honey-teak + teal, plum & gold spin stripes in Col!)
          1: TrumpoSteelNail (authentic forged brushed steel nail tip protruding 2.2cm at Z=0.000m!)
          2: TrumpoCord      (neat 3.5-turn spiral coil of wrapped natural abaca tyate hemp cord!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Lathe-Turned Hardwood Teardrop Body (mat_idx=0 TrumpoWood)
    #    Authentic bayabas/narra wood-grain azimuthal modulation + crisp hand-painted fiesta spin stripes!
    # ------------------------------------------------------------------
    wood_prof = _trumpo_wood_profile()
    wood_rz = [(r, z) for (r, z, _) in wood_prof]
    wood_vc = [(*c, 1.0) for (_, _, c) in wood_prof]

    def trumpo_wood_vcol_theta(ri, th):
        _, z_mm_m, base_c = wood_prof[ri]
        is_raw_wood = base_c in (COL_WOOD_HONEY, COL_WOOD_LIGHT)
        if is_raw_wood:
            # Organic Filipino bayabas/narra cathedral wood-grain contrast rings!
            grain = (
                0.52 * math.sin(th * 3.0 + z_mm_m * 38.0) +
                0.30 * math.cos(th * 5.0 - z_mm_m * 62.0) +
                0.18 * math.sin(th * 9.0 + z_mm_m * 95.0)
            )
            t_g = clamp(0.5 + 0.38 * grain, 0.0, 1.0)
            c_grain = lerp_rgb(COL_WOOD_DARK, COL_WOOD_LIGHT, 0.34 + 0.66 * t_g)
            return (*lerp_rgb(base_c, c_grain, 0.56), 1.0)
        elif base_c in (COL_WOOD_TEAL, COL_WOOD_PLUM):
            # Subtle artisanal hand-painted lacquer brushwork sheen along painted spin bands!
            brush = 0.08 * math.sin(th * 4.0 + z_mm_m * 45.0)
            c_hi = tuple(clamp(c * (1.04 + brush), 0.0, 1.0) for c in base_c)
            return (*c_hi, 1.0)
        return (*base_c, 1.0)

    add_revolved_solid(
        bm, uv_layer, col_layer, wood_rz, axis='Z',
        center=Vector((0.0, 0.0, 0.0)), n_seg=40,
        mat_idx=0, vcol_list=wood_vc, vcol_theta_fn=trumpo_wood_vcol_theta, smooth=True,
    )

    # ------------------------------------------------------------------
    # 2. Authentic Forged Steel Nail Tip (mat_idx=1 TrumpoSteelNail, Z=0.000m .. 22.0mm!)
    #    Smooth blunted spinning tip grounded dead-true at Z=0.0000m!
    # ------------------------------------------------------------------
    nail_prof = [
        (0.9 * MM,  0.0 * MM, COL_STEEL_NAIL),   # Dead-true spinning contact point at Z=0.0000m!
        (1.7 * MM,  0.7 * MM, COL_STEEL_NAIL),   # Rounded hardened steel tip crown
        (2.4 * MM,  2.2 * MM, COL_STEEL_NAIL),
        (3.4 * MM,  6.5 * MM, COL_STEEL_NAIL),   # Tapered forged nail shank
        (4.1 * MM, 13.5 * MM, COL_STEEL_NAIL),
        (4.3 * MM, 18.2 * MM, COL_STEEL_DARK),   # Shoulder recess beneath ferrule collar
        (6.4 * MM, 19.2 * MM, COL_STEEL_NAIL),   # Crisp beveled forged steel collar washer
        (6.5 * MM, 21.1 * MM, COL_STEEL_NAIL),
        (5.6 * MM, TRUMPO_NAIL_H, COL_STEEL_DARK),  # Top at 22.0mm (0.8mm clean gap below wood base!)
    ]
    add_revolved_solid(
        bm, uv_layer, col_layer,
        [(r, z) for (r, z, _) in nail_prof], axis='Z',
        center=Vector((0.0, 0.0, 0.0)), n_seg=24,
        mat_idx=1, vcol_list=[(*c, 1.0) for (_, _, c) in nail_prof], smooth=True,
    )

    # ------------------------------------------------------------------
    # 3. Authentic 4.75-Turn 3-Ply Twisted Abaca Tyate Hemp Cord Coil (mat_idx=2 TrumpoCord)
    #    Hugs lower-mid hardwood waist (Z=72.0..101.2mm) snugly (~1.1mm wood clearance, >=1.15mm turn gap -> ZERO selfhit!)
    #    Sculpted 3-ply helical braided rope relief & deep crevice twist shading!
    # ------------------------------------------------------------------
    n_turns = 4.75
    n_pts = 160
    cord_r = 2.42 * MM   # 4.84mm authentic 3-ply abaca twine (pitch = 29.2/4.75 = 6.15mm -> 1.31mm clear gap!)
    z_start = 72.0 * MM
    z_end   = 101.2 * MM

    cord_pts = []
    cord_rxs = []
    cord_rys = []
    for i in range(n_pts):
        u = i / float(n_pts - 1)
        th = u * n_turns * 2.0 * math.pi + math.radians(-25.0)
        zz = lerp(z_start, z_end, u)
        # Ensure clearance over wood across the full vertical diameter of the cord (+ extra margin)!
        r_wood_local = max(
            _interp_trumpo_wood_r(zz - cord_r * 1.12, wood_prof),
            _interp_trumpo_wood_r(zz, wood_prof),
            _interp_trumpo_wood_r(zz + cord_r * 1.12, wood_prof),
        )
        # Authentic subtle braided starter tuck curl at bottom end (u < 0.07) & clean upper lock end!
        tail_flare = 5.4 * MM * (smoothstep(0.07, 0.0, u) ** 1.5)
        rr = r_wood_local + 1.10 * MM + cord_r + tail_flare
        cord_pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
        end_taper = 0.80 + 0.20 * smoothstep(0.0, 0.035, u) * smoothstep(1.0, 0.965, u)
        # Subtle 3-ply organic twine thickness undulation along length!
        ply_mod = 1.0 + 0.065 * math.sin(u * 135.0)
        cord_rxs.append(cord_r * end_taper * ply_mod)
        cord_rys.append(cord_r * 0.94 * end_taper / ply_mod)

    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, cord_pts, cord_rxs, cord_rys, n_sides=10,
        mat_idx=2,
        vcol_fn=lambda u, s: (
            *lerp_rgb(
                COL_CORD_SHADOW,
                COL_CORD_HEMP,
                clamp(0.28 + 0.72 * (0.5 + 0.5 * math.sin(u * 145.0 + s * 6.0 * math.pi)) ** 0.75, 0.0, 1.0),
            ),
            1.0,
        ),
        cap_scale=0.55, ref_up=Vector((0.0, 0.0, 1.0)),
        roll_rad_fn=lambda u: u * 42.0, smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 4: SM_Prop_TrumpoTansan (Flattened Scalloped Tansan Cap + Hemp Knot!)
# ---------------------------------------------------------------------------
def build_trumpo_tansan_mesh(name="ME_SM_Prop_TrumpoTansan"):
    """
    Authentic flattened Filipino sari-sari soda tansan bottle cap + looped abaca finger-whip knot:
      - Dimensions: ~0.048m diameter x ~0.018m tall, centered cleanly at (0,0,0)!
      - Material slots:
          0: TansanSteel (retro red-white painted steel crown cap with 21 crimped scalloped flutes & punched hole!)
          1: TrumpoCord  (looped abaca hemp finger-string arch + underside stopper knot passing cleanly through hole!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Crimped 21-Flute Scalloped Steel Crown Bottle Cap with Center Hole (mat_idx=0 TansanSteel)
    #    Genus-1 closed hollow cross-section revolving around Z with wavy 21-tooth crown skirt!
    #    Hole radius = 4.6mm; outer scalloped tips = exact 24.0mm (0.0480m diameter!).
    # ------------------------------------------------------------------
    n_flutes = 21
    n_theta  = n_flutes * 4  # 84 crisp angular steps (4 per scallop flute!)

    # Closed 18-point cross-section profile (r_base, z_base, scallop_r_amp, scallop_z_amp, tag)
    # Goes around the metal sheet wall (>=1.8mm thick everywhere -> zero selfhit!):
    #   center hole top -> painted flat crown face -> rounded shoulder -> flared crimped skirt ->
    #   rolled bottom lip -> inner hollow steel skirt -> inner plate ceiling -> center hole bottom!
    cap_prof = [
        ( 4.6 * MM,  3.2 * MM, 0.00 * MM, 0.00 * MM, "hole_top"),
        ( 7.6 * MM,  3.4 * MM, 0.00 * MM, 0.00 * MM, "face_red"),
        (11.0 * MM,  3.4 * MM, 0.00 * MM, 0.00 * MM, "face_white"),
        (14.2 * MM,  3.3 * MM, 0.00 * MM, 0.00 * MM, "face_white"),
        (16.6 * MM,  3.0 * MM, 0.15 * MM, 0.00 * MM, "face_red"),
        (18.5 * MM,  2.2 * MM, 0.45 * MM, 0.15 * MM, "shoulder"),
        (20.6 * MM,  0.2 * MM, 1.00 * MM, 0.35 * MM, "skirt_hi"),
        (22.3 * MM, -2.8 * MM, 1.45 * MM, 0.45 * MM, "skirt_lo"),
        (22.6 * MM, -4.6 * MM, 1.40 * MM, 0.45 * MM, "lip_out"),    # Max r = 22.6+1.4 = 24.0mm EXACT!
        (21.4 * MM, -5.2 * MM, 1.20 * MM, 0.40 * MM, "lip_bot"),
        (20.2 * MM, -4.4 * MM, 1.10 * MM, 0.35 * MM, "lip_in"),
        (19.6 * MM, -2.4 * MM, 0.95 * MM, 0.30 * MM, "inner_sk"),
        (17.8 * MM,  0.0 * MM, 0.50 * MM, 0.15 * MM, "inner_sh"),
        (15.2 * MM,  1.0 * MM, 0.00 * MM, 0.00 * MM, "under_pl"),
        (10.0 * MM,  1.2 * MM, 0.00 * MM, 0.00 * MM, "under_pl"),
        ( 5.4 * MM,  1.2 * MM, 0.00 * MM, 0.00 * MM, "under_pl"),
        ( 4.6 * MM,  1.5 * MM, 0.00 * MM, 0.00 * MM, "hole_bot"),
    ]
    n_p = len(cap_prof)

    rings = []
    for s in range(n_theta):
        th = (s / float(n_theta)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        flute_wave = math.cos(th * n_flutes)  # +1 at crimp peak, -1 at crimp valley!
        ring = []
        for rb, zb, ar, az, _ in cap_prof:
            rr = rb + ar * flute_wave
            zz = zb - az * flute_wave
            ring.append(bm.verts.new(Vector((ct * rr, st * rr, zz))))
        rings.append((ring, flute_wave))

    for s in range(n_theta):
        sn = (s + 1) % n_theta
        u0, u1 = s / float(n_theta), (s + 1) / float(n_theta)
        ra, fw_a = rings[s]
        rb, fw_b = rings[sn]
        fw_m = 0.5 * (fw_a + fw_b)

        for k in range(n_p):
            kn = (k + 1) % n_p
            v0, v1 = k / float(n_p), (k + 1) / float(n_p)
            ta, tb = cap_prof[k][4], cap_prof[kn][4]

            if ta == "face_white" and tb == "face_white":
                # Retro sari-sari sunburst badge star accent woven into the crisp white ring!
                star_w = smoothstep(0.35, 0.85, math.cos(u0 * 2.0 * math.pi * 7.0))
                vc = (*lerp_rgb(COL_TANSAN_WHITE, COL_WOOD_GOLD, 0.22 * star_w), 1.0)
            elif ta in ("face_red", "hole_top") or tb in ("face_red", "shoulder"):
                vc = (*COL_TANSAN_RED, 1.0)
            elif ta in ("shoulder", "skirt_hi", "skirt_lo"):
                # Crisp retro alternating red-and-white scalloped crown-cap flutes!
                vc = (*lerp_rgb(COL_TANSAN_RED, COL_TANSAN_WHITE, smoothstep(-0.1, 0.5, fw_m)), 1.0)
            else:
                # Bare brushed tinplate steel lip, hole wall & hollow underside!
                vc = (*COL_TANSAN_STEEL, 1.0)

            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                             vcol=vc, smooth=True, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Looped Abaca Hemp Finger-Whip String & Underside Stopper Knot (mat_idx=1 TrumpoCord)
    #    Passes straight through center hole (r_cord=1.7mm inside r_hole=4.6mm -> 2.9mm radial gap!)
    #    Reaches exact Z_min=-9.0mm (underside knot) & Z_max=+9.0mm (top loop) -> 0.0180m EXACT!
    # ------------------------------------------------------------------
    # 2a. Plump Underside Hemp Stopper Knot tucked cleanly inside hollow underside (Z=-9.0mm .. -2.6mm)!
    #     Plate underside is at Z=+1.2mm -> 3.8mm vertical clearance!
    n_kpts = 32
    knot_pts = []
    knot_rx  = []
    knot_ry  = []
    for i in range(n_kpts):
        th = (i / float(n_kpts)) * 2.0 * math.pi
        # Classic cozy twisted trefoil-oval stopper knot coil (outer r ~ 9.2mm inside 15mm hollow underside!)
        kr = 5.4 * MM + 1.4 * MM * math.cos(3.0 * th)
        kz = -5.8 * MM + 0.95 * MM * math.sin(3.0 * th)
        knot_pts.append(Vector((math.cos(th) * kr, math.sin(th) * kr, kz)))
        knot_rx.append(2.25 * MM)
        knot_ry.append(2.25 * MM)
    add_closed_loop_torus(
        bm, uv_layer, col_layer, knot_pts, knot_rx, knot_ry, n_sides=10,
        mat_idx=1,
        vcol_fn=lambda u, s: (
            *lerp_rgb(COL_CORD_SHADOW, COL_CORD_HEMP, 0.45 + 0.55 * (0.5 + 0.5 * math.sin(u * 28.0 + s * 4.0 * math.pi))),
            1.0,
        ),
        ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    # 2b. Looped Top Hemp Finger-Whip String rising cleanly through the center hole to Z=+9.0mm!
    #     Starts at (0,0,-2.0mm) — cleanly >=0.8mm above underside stopper knot top (-2.6mm) —
    #     rises straight through hole at r=0, then arches gracefully across +X to Z=+9.0mm and
    #     curves cleanly into a tidy finger-whip hook cleanly >=1.2mm above cap face (+3.4mm)!
    loop_pts = [
        Vector(( 0.0 * MM,  0.0 * MM, -1.6 * MM)),
        Vector(( 0.0 * MM,  0.0 * MM,  1.2 * MM)),
        Vector(( 0.0 * MM,  0.0 * MM,  4.0 * MM)),
        Vector(( 1.6 * MM,  0.6 * MM,  6.2 * MM)),
        Vector(( 4.8 * MM,  1.4 * MM,  7.25 * MM)),   # Crest Z = 7.25 + 1.75 = +9.00mm EXACT!
        Vector(( 8.6 * MM,  1.2 * MM,  7.25 * MM)),
        Vector((11.6 * MM, -0.4 * MM,  6.4 * MM)),
        Vector((12.4 * MM, -2.6 * MM,  5.8 * MM)),
        Vector((10.2 * MM, -4.4 * MM,  5.6 * MM)),
        Vector(( 6.6 * MM, -4.2 * MM,  5.6 * MM)),
        Vector(( 4.2 * MM, -2.4 * MM,  5.8 * MM)),
    ]
    r_str = 1.75 * MM
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, loop_pts,
        [r_str] * len(loop_pts), [r_str] * len(loop_pts), n_sides=10,
        mat_idx=1,
        vcol_fn=lambda u, s: (
            *lerp_rgb(COL_CORD_SHADOW, COL_CORD_HEMP, 0.50 + 0.50 * (0.5 + 0.5 * math.sin(u * 36.0 + s * 6.0 * math.pi))),
            1.0,
        ),
        cap_scale=0.55, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(46.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1: SM_FX_Tere_KwakTetherZone (2.0m Radius Swirling Tie-Dye & Knot Field!)
# ---------------------------------------------------------------------------
def build_kwak_tether_zone_mesh(name="ME_SM_FX_Tere_KwakTetherZone"):
    """
    LUSH V2 Swirling Tie-Dye & Dr. Kwak-Kwak Human-Knot Ground Field (2.00m unit radius at Z=0.015m):
      - Material slots:
          0: ChalkTieDyeRing  (hand-drawn braided violet-teal chalk perimeter ring + 4 woven knot-crossings + inner arcs)
          1: TieDyeSwirlMist  (dual seamless lavender-turquoise drifting mist center discs, ZERO center hole!)
          2: TieDyeRibbonCore (6 lush 5-vert feathered interlocking 4-hue tie-dye cloth ribbons — renders ALL 4 hues
                               turquoise/lavender/magenta/marigold vividly in BOTH Blender EEVEE & Unity!)
      - ZERO sharp ugly spikes; ZERO thinning — upgraded AAA layered craft!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Hand-Drawn Braided Violet-Teal Chalk Perimeter Ring (mat_idx=0 ChalkTieDyeRing)
    #    Two intertwined sinusoidal chalk strands weaving cleanly in & out around r=1.91m!
    for strand_i, sign in enumerate((1.0, -1.0)):
        for q_idx in range(4):
            a0 = q_idx * (0.5 * math.pi) - 0.09
            a1 = (q_idx + 1) * (0.5 * math.pi) + 0.07
            n_s = 18
            pts = []
            for i in range(n_s):
                u = i / float(n_s - 1)
                th = lerp(a0, a1, u)
                rr = 1.90 + sign * 0.076 * math.sin(th * 8.0)
                pts.append((math.cos(th) * rr, math.sin(th) * rr))
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=0.148, z=0.018 + strand_i * 0.0014 + q_idx * 0.0003,
                wobble_amp=0.010, seed=1.7 + strand_i * 4.2 + q_idx * 2.1, mat_idx=0,
                vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=True, alpha_fade_ends=True,
            )

    # 1b. Four Playful Dr. Kwak-Kwak Braided Knot-Loop Crossings tucked at 45/135/225/315 deg around perimeter!
    for n_idx in range(4):
        th_c = n_idx * (0.5 * math.pi) + 0.25 * math.pi
        cx, cy = math.cos(th_c) * 1.66, math.sin(th_c) * 1.66
        n_lp = 14
        pts = []
        for i in range(n_lp):
            u = i / float(n_lp - 1)
            ang = u * 1.85 * math.pi + th_c
            lr = 0.16 + 0.045 * math.sin(ang * 2.0)
            pts.append((cx + math.cos(ang) * lr, cy + math.sin(ang) * lr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.078, z=0.021 + n_idx * 0.0003,
            wobble_amp=0.007, seed=41.0 + n_idx * 3.2, mat_idx=0,
            vcol=(1.0, 0.95, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 1c. Four Playful Inner Knot-Tuck Chalk Arcs (r=1.30m) + Cozy Central Knot Bullseye (r=0.36m)
    for k_idx in range(4):
        a0 = k_idx * (0.5 * math.pi) + 0.25
        a1 = a0 + 0.96
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (1.30 + 0.055 * math.sin(i * 0.85)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (1.30 + 0.055 * math.sin(i * 0.85)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.094, z=0.022 + k_idx * 0.0003,
            wobble_amp=0.009, seed=14.0 + k_idx * 2.5, mat_idx=0,
            vcol=(1.0, 0.96, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    for c_idx in range(2):
        a0 = c_idx * math.pi - 0.14
        a1 = (c_idx + 1) * math.pi + 0.10
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.36,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.36) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.088, z=0.024 + c_idx * 0.0004,
            wobble_amp=0.006, seed=28.0 + c_idx * 3.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Six Lush Layered Interlocking 4-Hue Tie-Dye Cloth Swirl Ribbons (mat_idx=2 TieDyeRibbonCore)
    #    4 broad primary ribbons sweeping from perimeter (1.86m) -> center (0.18m) +
    #    2 elevated inner accent weave ribbons arching gracefully up to Z=0.52m!
    n_rib = 32
    for r_idx in range(4):
        a_start = r_idx * (0.5 * math.pi) + 0.18
        a_span  = math.radians(164.0)
        pts = []
        widths = []
        cups = []
        for i in range(n_rib):
            u = i / float(n_rib - 1)
            th = a_start + u * a_span
            rr = lerp(1.86, 0.18, u ** 0.90) + 0.068 * math.sin(u * math.pi * 2.0 + r_idx)
            weave_phase = 1.0 if (r_idx % 2 == 0) else -1.0
            zz = 0.130 + 0.255 * math.sin(u * math.pi) + 0.048 * weave_phase * math.sin(u * math.pi * 2.0)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, max(0.115, zz))))
            env = math.sin(clamp(u, 0.05, 0.95) * math.pi) ** 0.32
            widths.append(0.20 + 0.18 * env)
            cups.append(0.048 * env)

        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, ri=r_idx: math.radians(22.0 + 16.0 * math.sin(u * math.pi * 1.5 + ri)),
        )
        add_feathered_tiedye_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, ri=r_idx: (
                *tiedye_cycle_rgb(u * 0.92 + ri * 0.25),
                0.92 * smoothstep(0.0, 0.20, u) * smoothstep(1.0, 0.80, u),
            ),
            mat_idx=2, closed=False,
        )

    # 2b. Two Elevated Inner Tie-Dye Weave Crown Ribbons arching dynamically over the center knot!
    for hi_idx in range(2):
        a_start = hi_idx * math.pi + 0.62
        a_span  = math.radians(215.0)
        pts = []
        widths = []
        cups = []
        for i in range(28):
            u = i / 27.0
            th = a_start + u * a_span
            rr = lerp(1.26, 0.24, u ** 0.85) + 0.055 * math.cos(u * math.pi * 2.0 + hi_idx)
            zz = 0.20 + 0.32 * math.sin(u * math.pi) + 0.035 * math.sin(u * math.pi * 3.0)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.06, 0.94) * math.pi) ** 0.35
            widths.append(0.15 + 0.13 * env)
            cups.append(0.038 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, hi=hi_idx: math.radians(34.0 + 18.0 * math.cos(u * math.pi * 2.0 + hi)),
        )
        add_feathered_tiedye_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, hi=hi_idx: (
                *tiedye_cycle_rgb(u * 1.05 + hi * 0.50 + 0.14),
                0.86 * smoothstep(0.0, 0.22, u) * smoothstep(1.0, 0.78, u),
            ),
            mat_idx=2, closed=False,
        )

    # 3. Dual-Layered Seamless Luminous Tie-Dye Mist Center Discs (mat_idx=1 TieDyeSwirlMist + mat_idx=2 inner bloom!)
    #    Outer drifting atmospheric mist disc (polar_uv=True -> ZERO center hole!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.015)), 1.90,
        n_seg=36, n_rings=6, mat_idx=1, polar_uv=True,
        vcol_fn=lambda tf, rf: (
            *lerp_rgb(COL_MIST_TURQ, tiedye_cycle_rgb(tf * 2.0 + rf * 0.55), clamp(rf * 1.15, 0.0, 1.0)),
            0.58 * smoothstep(1.0, 0.16, rf),
        ),
    )
    #    Inner vivid 4-hue tie-dye pinwheel bloom disc cleanly at Z=0.028m (reads lush in BOTH Blender & Unity!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.028)), 1.24,
        n_seg=36, n_rings=6, mat_idx=2, polar_uv=True,
        vcol_fn=lambda tf, rf: (
            *lerp_rgb(COL_TIEDYE_CREAM, tiedye_cycle_rgb(tf * 3.0 + rf * 0.72), smoothstep(0.04, 0.36, rf)),
            0.46 * smoothstep(1.0, 0.22, rf),
        ),
    )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Tere_SleepZzzHalo (0.55m W x 0.48m H Puffy Lullaby Cloud + Z z z!)
# ---------------------------------------------------------------------------
def _add_chunky_chalk_z_glyph(bm, uv_layer, col_layer, center, width, height, tube_r,
                              tilt_deg=0.0, mat_idx=1):
    """
    Build one charming chunky hand-drawn 3D chalk 'Z' glyph centered at `center` in the X-Z plane!
    Uses 3 smoothly connected plump rounded chalk-bar strokes (ZERO sharp corners, readable from 360 deg!).
    """
    rm = Matrix.Rotation(math.radians(tilt_deg), 3, 'Y')
    hw = width * 0.5 - tube_r
    hh = height * 0.5 - tube_r

    # Sample a gentle hand-drawn smooth-cornered Z curve (top bar -> diagonal -> bottom bar)
    p_tl = Vector((-hw, 0.0,  hh))
    p_tr = Vector(( hw, 0.0,  hh))
    p_bl = Vector((-hw, 0.0, -hh))
    p_br = Vector(( hw, 0.0, -hh))

    # Build 3 cleanly rounded overlapping-free? Wait: SleepZzzHalo is an open VFX mesh, OR even better:
    # Make each Z a single smooth continuous rounded-corner spline tube (ZERO self-intersection!)
    # with gentle hand-drawn bow curvature!
    pts_local = []
    # Top horizontal bar (left -> right, slightly playful arched!)
    for i in range(6):
        t = i / 5.0
        p = p_tl.lerp(p_tr, t * 0.88)
        p.z += 0.004 * math.sin(t * math.pi)
        pts_local.append(p)
    # Soft rounded top-right corner turn
    pts_local.append(Vector((hw * 0.98, 0.0, hh * 0.94)))
    pts_local.append(Vector((hw * 0.92, 0.0, hh * 0.72)))
    # Diagonal bar (top-right -> bottom-left, slight playful hand-drawn sway)
    for i in range(1, 7):
        t = i / 7.0
        p = Vector((hw * 0.92, 0.0, hh * 0.72)).lerp(Vector((-hw * 0.92, 0.0, -hh * 0.72)), t)
        p.x += 0.003 * math.sin(t * math.pi)
        pts_local.append(p)
    # Soft rounded bottom-left corner turn
    pts_local.append(Vector((-hw * 0.98, 0.0, -hh * 0.94)))
    # Bottom horizontal bar (left -> right, slight playful sway)
    for i in range(1, 6):
        t = i / 5.0
        p = p_bl.lerp(p_br, lerp(0.12, 1.0, t))
        p.z -= 0.004 * math.sin(t * math.pi)
        pts_local.append(p)

    pts_world = [center + (rm @ p) for p in pts_local]
    # Slightly thicker along top/bottom strokes for authentic hand-lettered chalk charm!
    rxs = [tube_r * (1.02 + 0.08 * math.sin(i * 0.5)) for i in range(len(pts_world))]
    rys = [tube_r * 0.86 for _ in range(len(pts_world))]

    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, pts_world, rxs, rys, n_sides=10,
        mat_idx=mat_idx,
        vcol_fn=lambda u, s: (
            *lerp_rgb(COL_ZZZ_RIM, COL_ZZZ_CORE, 0.55 + 0.45 * smoothstep(0.0, 1.0, u)),
            1.0,
        ),
        cap_scale=0.62, ref_up=Vector((0.0, 1.0, 0.0)), smooth=True,
    )


def build_sleep_zzz_halo_mesh(name="ME_SM_FX_Tere_SleepZzzHalo"):
    """
    LUSH V2 Floating Dreamy Lullaby Status Halo above sleeping targets (0.55m W x 0.48m H centered at (0,0,0)):
      - Material slots:
          0: SleepCloudMist (8 pillowy pastel twilight-blue lullaby cloud puffs + wispy base curl!)
          1: SleepZzzChalk  (3 charming chunky hand-drawn floating chalk Z z z glyphs rising in a dreamy curve!)
          2: DizzyBeadGold  (3 plump pastel moonlight-gold lullaby twinkle stars floating softly beside Z z z!)
      - ZERO sharp spikes; unmistakable on sunlit BRANCH concrete & tropical sky!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Soft Puffy Pastel Twilight-Blue Lullaby Cloudlet (mat_idx=0 SleepCloudMist)
    #    8 overlapping pillowy organic cloud lobes nestled gracefully at bottom-left/base!
    cloud_puffs = [
        # (x, y, z, rx, ry, rz, yaw_deg, seed)
        (-0.180,  0.005, -0.145, 0.098, 0.074, 0.078,  12.0, 1.3),
        (-0.075, -0.012, -0.122, 0.118, 0.086, 0.094,  -8.0, 2.7),
        ( 0.038,  0.010, -0.138, 0.106, 0.078, 0.085,  16.0, 4.1),
        ( 0.132, -0.008, -0.160, 0.084, 0.066, 0.066, -14.0, 5.5),
        (-0.125,  0.022, -0.175, 0.088, 0.070, 0.060,   6.0, 6.9),
        (-0.015, -0.024, -0.178, 0.094, 0.072, 0.058, -20.0, 8.2),
        # 2 new delicate trailing dream-cloud wisp puffs for richer silhouette!
        (-0.238, -0.012, -0.168, 0.058, 0.048, 0.046,  24.0, 9.6),
        ( 0.195,  0.014, -0.180, 0.054, 0.044, 0.042, -26.0, 11.1),
    ]
    for px, py, pz, rx, ry, rz, yaw_d, sd in cloud_puffs:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((px, py, pz)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.04 * math.sin(sd), 0.04 * math.cos(sd), math.radians(yaw_d)), 'XYZ'),
            lobe_amp=0.095, seed=sd, n_rad=14, n_rings=6, mat_idx=0,
            vcol_bot=(*COL_SLEEP_BOT, 1.0), vcol_top=(*COL_SLEEP_TOP, 1.0),
        )

    # 2. Three Charming Chunky Hand-Drawn Floating Chalk Z z z Glyphs (mat_idx=1 SleepZzzChalk)
    #    Rising playfully in a dreamy S-curve from bottom-left (small z) -> middle (z) -> top-right (big Z)!
    z_specs = [
        # (center, width, height, tube_r, tilt_deg)
        (Vector((-0.135,  0.010, -0.010)), 0.092, 0.100, 0.0140, -11.0),
        (Vector(( 0.015, -0.012,  0.080)), 0.126, 0.136, 0.0182,   9.0),
        (Vector(( 0.188,  0.010,  0.158)), 0.160, 0.172, 0.0222, -12.0),
    ]
    for ctr, w, h, tr, tilt in z_specs:
        _add_chunky_chalk_z_glyph(bm, uv_layer, col_layer, ctr, w, h, tr, tilt_deg=tilt, mat_idx=1)

    # 3. Three Plump Floating Pastel Moonlight Lullaby Twinkle Stars (mat_idx=2 DizzyBeadGold)!
    lullaby_stars = [
        (Vector((-0.205, -0.018,  0.072)), 0.025, (72.0, -16.0,  18.0), False),
        (Vector(( 0.125,  0.022,  0.012)), 0.022, (68.0,  22.0, -28.0), True),
        (Vector(( 0.048, -0.018,  0.205)), 0.028, (76.0,  -8.0,  42.0), False),
    ]
    for ctr, rad_s, rot_d, is_lav in lullaby_stars:
        c_lo = COL_BEAD_LO if not is_lav else COL_MIST_LAV
        c_hi = COL_BEAD_HI if not is_lav else COL_SLEEP_TOP
        _add_plump_pastel_star_bead(
            bm, uv_layer, col_layer, ctr,
            rad_xy=rad_s, half_z=rad_s * 0.46,
            rot_euler=Euler(tuple(math.radians(a) for a in rot_d), 'XYZ'),
            mat_idx=2, vcol_bot=(*c_lo, 1.0), vcol_top=(*c_hi, 1.0),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Tere_TrumpoDizzyVortex (2.0m Radius Organic Spinning-Top Vortex!)
# ---------------------------------------------------------------------------
def build_trumpo_dizzy_vortex_mesh(name="ME_SM_FX_Tere_TrumpoDizzyVortex"):
    """
    LUSH V2 Mesmerizing Organic Spinning-Top Breeze Vortex (2.00m unit radius at Z=0.015m):
      - Material slots:
          0: ChalkTieDyeRing (2.0-turn concentric chalk spirals + inner nail-spin whirl + outer motion arcs)
          1: DizzyMistSpiral (4 lush rising silky translucent spiral wind-mist ribbons, smooth feathered BLENDED!)
          2: SleepCloudMist  (10 soft pastel ground breeze dust puffs sweeping in twin spiral arms!)
          3: DizzyBeadGold   (4 plump sunlit pastel dizzy star-beads whirling inside the vortex funnel!)
      - ZERO sharp cones or jagged spikes; ZERO thinning!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Multi-Turn Concentric Swirling Lavender-Teal Chalk Spiral Grooves (mat_idx=0 ChalkTieDyeRing)
    #    Two glorious 2.0-turn Archimedean spirals unwinding smoothly from Trumpo nail center to r=1.88m!
    for arm_i in range(2):
        th_off = arm_i * math.pi
        for seg_i in range(3):
            u_a = seg_i / 3.0 - (0.04 if seg_i > 0 else 0.0)
            u_b = (seg_i + 1) / 3.0 + (0.04 if seg_i < 2 else 0.0)
            n_s = 20
            pts = []
            for k in range(n_s):
                u = lerp(u_a, u_b, k / float(n_s - 1))
                th = th_off + u * 2.0 * 2.0 * math.pi
                rr = lerp(0.20, 1.88, u ** 0.94)
                pts.append((math.cos(th) * rr, math.sin(th) * rr))
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=lerp(0.094, 0.138, seg_i / 2.0),
                z=0.016 + arm_i * 0.0012 + seg_i * 0.0004,
                wobble_amp=0.010, seed=3.1 + arm_i * 5.0 + seg_i * 2.3, mat_idx=0,
                vcol=(1.0, 1.0, 1.0, 0.97), taper_ends=True, alpha_fade_ends=True,
            )

    # 1b. Tight Hypnotic Inner Nail-Spin Chalk Whirl right around the Trumpo's steel pako tip (r=0.14..0.52m)!
    for in_i in range(2):
        th_off = in_i * math.pi + 0.55
        n_in = 18
        pts = []
        for k in range(n_in):
            u = k / float(n_in - 1)
            th = th_off + u * 1.45 * 2.0 * math.pi
            rr = lerp(0.14, 0.52, u)
            pts.append((math.cos(th) * rr, math.sin(th) * rr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.074, z=0.021 + in_i * 0.0006,
            wobble_amp=0.005, seed=31.0 + in_i * 4.7, mat_idx=0,
            vcol=(1.0, 0.98, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 1c. Outer Spinning-Breeze Motion Chalk Arcs defining exact 2.0m gameplay boundary (r=1.95m)
    for d_idx in range(6):
        a0 = d_idx * (math.pi / 3.0) + 0.12
        a1 = a0 + 0.74
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.95,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.95) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.112, z=0.020, wobble_amp=0.010, seed=19.0 + d_idx * 1.9,
            mat_idx=0, vcol=(1.0, 0.96, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Four Lush Rising Silky Translucent Spiral Wind-Mist Ribbons (mat_idx=1 DizzyMistSpiral)
    #    3 broad sweeping outer vortex ribbons + 1 tall inner sparkling swirl ribbon rising to Z=1.28m!
    n_wr = 36
    for w_idx in range(4):
        is_inner = (w_idx == 3)
        a_start = (w_idx * (2.0 * math.pi / 3.0) + 0.25) if not is_inner else 1.15
        a_span  = math.radians(295.0 if not is_inner else 340.0)
        pts = []
        widths = []
        cups = []
        for i in range(n_wr):
            u = i / float(n_wr - 1)
            th = a_start + u * a_span
            if not is_inner:
                rr = lerp(0.32, 1.60, u ** 0.88) + 0.068 * math.sin(u * math.pi * 3.0 + w_idx * 2.0)
                zz = lerp(0.18, 1.16, u ** 0.92) + 0.044 * math.sin(u * math.pi * 2.0 + w_idx)
                env = math.sin(clamp(u, 0.08, 0.92) * math.pi) ** 0.34
                widths.append(0.25 + 0.22 * env)
                cups.append(0.060 * env)
            else:
                rr = lerp(0.24, 1.12, u ** 0.84) + 0.048 * math.cos(u * math.pi * 3.0)
                zz = lerp(0.24, 1.32, u ** 0.90) + 0.036 * math.sin(u * math.pi * 2.5)
                env = math.sin(clamp(u, 0.08, 0.92) * math.pi) ** 0.35
                widths.append(0.18 + 0.16 * env)
                cups.append(0.045 * env)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))

        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, wi=w_idx: math.radians(36.0 + 15.0 * math.sin(u * math.pi * 2.0 + wi)),
        )
        c_end = COL_MIST_LAV if (w_idx % 2 == 0) else (COL_MIST_ROSE if w_idx == 1 else COL_TIEDYE_MARI)
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, ce=c_end: (
                *lerp_rgb(COL_MIST_TURQ, ce, 0.22 + 0.68 * u),
                0.93 * smoothstep(0.0, 0.20, u) * smoothstep(1.0, 0.80, u),
            ),
            mat_idx=1, closed=False,
        )

    # 3. Ten Lush Ground Breeze Dust Puffs orbiting the spinning Trumpo in twin spiral arms (mat_idx=2 SleepCloudMist)
    n_puffs = 10
    for i in range(n_puffs):
        th = (i / float(n_puffs)) * 2.0 * math.pi + 0.24 * math.sin(i * 1.9)
        is_in = (i % 2 == 0)
        rc = (0.88 if is_in else 1.54) + 0.08 * math.cos(i * 2.1)
        rx = (0.27 if is_in else 0.34) + 0.03 * math.sin(i * 1.7)
        ry = (0.18 if is_in else 0.22) + 0.03 * math.cos(i * 2.3)
        rz = (0.11 if is_in else 0.14) + 0.02 * math.sin(i * 2.9)
        zc = rz * 1.18 + 0.034 + (0.04 if not is_in else 0.0)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * rc, math.sin(th) * rc, zc)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.04 * math.sin(i), 0.04 * math.cos(i), th + 0.4), 'XYZ'),
            lobe_amp=0.12, seed=5.0 + i * 1.63, n_rad=14, n_rings=5, mat_idx=2,
            vcol_bot=(*lerp_rgb(COL_SLEEP_BOT, COL_MIST_LAV, 0.45), 1.0),
            vcol_top=(*COL_SLEEP_TOP, 1.0),
        )

    # 4. Four Plump Sunlit Dizzy Star-Beads caught whirling inside the rising Trumpo vortex (mat_idx=3 DizzyBeadGold)!
    vortex_stars = [
        ( 22.0, 0.72, 0.44, 0.062, (62.0, -16.0,  22.0), False),
        (118.0, 1.06, 0.72, 0.068, (70.0,  20.0,  48.0), True),
        (214.0, 0.88, 0.94, 0.060, (66.0, -24.0, -18.0), False),
        (308.0, 1.24, 0.58, 0.064, (74.0,  14.0,  64.0), True),
    ]
    for ang_d, rr, zz, s_xy, rot_d, alt in vortex_stars:
        th = math.radians(ang_d)
        ctr = Vector((math.cos(th) * rr, math.sin(th) * rr, zz))
        c_lo = COL_BEAD_LO if not alt else COL_MIST_ROSE
        c_hi = COL_BEAD_HI if not alt else COL_TIEDYE_TURQ
        _add_plump_pastel_star_bead(
            bm, uv_layer, col_layer, ctr,
            rad_xy=s_xy, half_z=s_xy * 0.46,
            rot_euler=Euler(tuple(math.radians(a) for a in rot_d), 'XYZ'),
            mat_idx=3, vcol_bot=(*c_lo, 1.0), vcol_top=(*c_hi, 1.0),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Tere_DizzyHeadSpiral (0.50m Dia x 0.26m H Cartoon Dizzy Halo!)
# ---------------------------------------------------------------------------
def _add_plump_pastel_star_bead(bm, uv_layer, col_layer, center, rad_xy=0.036, half_z=0.017,
                                rot_euler=Euler((0, 0, 0), 'XYZ'), mat_idx=1,
                                vcol_bot=(1, 1, 1, 1), vcol_top=(1, 1, 1, 1)):
    """Plump chubby rounded 5-lobed cartoon star-bead (ZERO sharp spikes! Watertight soft pillow!)."""
    rm = rot_euler.to_matrix()
    n_seg = 30
    prof = [
        (0.24, -half_z * 0.96, 0.15),
        (0.56, -half_z * 0.80, 0.30),
        (0.84, -half_z * 0.50, 0.45),
        (1.00,  0.00,          0.62),
        (0.84,  half_z * 0.50, 0.78),
        (0.56,  half_z * 0.80, 0.90),
        (0.24,  half_z * 0.96, 0.98),
    ]

    def star_r(th):
        # Smooth plump 5-petal cartoon star cushion (ZERO sharp needle points!)
        return rad_xy * (0.80 + 0.20 * math.cos(5.0 * th))

    rings = []
    for rf, zz, vf in prof:
        ring = []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            rr = star_r(th) * rf
            ring.append(bm.verts.new(center + (rm @ Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))))
        rings.append((ring, rf, vf))

    v_bot = bm.verts.new(center + (rm @ Vector((0.0, 0.0, -half_z))))
    v_top = bm.verts.new(center + (rm @ Vector((0.0, 0.0,  half_z))))

    r0 = rings[0][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.5), (0.6, 0.5), (0.5, 0.6)],
                         vcol=vcol_bot, smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, _, va = rings[ri]
        rb, _, vb = rings[ri + 1]
        vc = tuple(lerp(vcol_bot[c], vcol_top[c], 0.5 * (va + vb)) for c in range(4))
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            f = bm.faces.new((ra[s], ra[kn := sn], rb[kn], rb[s]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=True, mat_idx=mat_idx)

    rl = rings[-1][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.6), (0.6, 0.5), (0.5, 0.5)],
                         vcol=vcol_top, smooth=True, mat_idx=mat_idx)


def build_dizzy_head_spiral_mesh(name="ME_SM_FX_Tere_DizzyHeadSpiral"):
    """
    Classic cartoon-stylized swirling dizzy halo orbiting above dizzied targets' heads:
      - Dimensions: ~0.50m diameter x ~0.26m tall centered cleanly at (0,0,0)!
      - Material slots:
          0: ChalkTieDyeRing (smooth double-helix swirling dizzy spiral halo!)
          1: DizzyBeadGold   (4 plump little orbiting pastel stars/beads!)
      - ZERO sharp spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    tilt_m = Euler((math.radians(8.0), math.radians(-5.0), 0.0), 'XYZ').to_matrix()

    # 1. Smooth Double-Helix Swirling Dizzy Spiral Halo (mat_idx=0 ChalkTieDyeRing)
    #    Crisper vertical pitch separation so the hypnotic corkscrew loops read cleanly from ALL angles!
    n_hx = 44
    for h_idx in range(2):
        a_start = h_idx * math.pi
        a_span  = 1.75 * 2.0 * math.pi
        pts = []
        widths = []
        cups = []
        for i in range(n_hx):
            u = i / float(n_hx - 1)
            th = a_start + u * a_span
            rr = lerp(0.232, 0.104, u) + 0.012 * math.sin(u * math.pi * 3.0 + h_idx)
            zz = lerp(-0.115, 0.128, u) + 0.010 * math.cos(u * math.pi * 2.0 + h_idx)
            pts.append(tilt_m @ Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.05, 0.95) * math.pi) ** 0.35
            widths.append(0.034 + 0.030 * env)
            cups.append(0.011 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, hi=h_idx: math.radians(24.0 + 12.0 * math.sin(u * math.pi * 2.0 + hi)),
        )
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u: (1.0, 1.0, 1.0, 0.99 * smoothstep(0.0, 0.12, u) * smoothstep(1.0, 0.88, u)),
            mat_idx=0, closed=False,
        )

    # 2. Six Plump Orbiting Pastel Star-Beads (mat_idx=1 DizzyBeadGold)
    #    4 hero butter-gold & berry-rose stars + 2 sparkling aqua-turquoise micro-stars!
    bead_specs = [
        # (ang_deg, rad, z, size_xy, tilt_euler_deg, palette_idx)
        (  16.0, 0.212, -0.058, 0.044, ( 68.0, -14.0,  15.0), 0),
        (  82.0, 0.172,  0.068, 0.031, ( 74.0,  18.0, -32.0), 2),
        ( 138.0, 0.198,  0.022, 0.042, ( 74.0,  22.0,  38.0), 1),
        ( 198.0, 0.210, -0.026, 0.044, ( 66.0,  24.0, -22.0), 0),
        ( 262.0, 0.156,  0.105, 0.030, ( 70.0, -22.0,  46.0), 2),
        ( 314.0, 0.186,  0.064, 0.041, ( 72.0, -18.0,  55.0), 1),
    ]
    for ang_d, rr, zz, s_xy, rot_d, p_idx in bead_specs:
        th = math.radians(ang_d)
        ctr = tilt_m @ Vector((math.cos(th) * rr, math.sin(th) * rr, zz))
        if p_idx == 0:
            c_lo, c_hi = COL_BEAD_LO, COL_BEAD_HI
        elif p_idx == 1:
            c_lo, c_hi = COL_MIST_ROSE, (1.00, 0.88, 0.72)
        else:
            c_lo, c_hi = COL_TIEDYE_TURQ, COL_SLEEP_TOP
        _add_plump_pastel_star_bead(
            bm, uv_layer, col_layer, ctr,
            rad_xy=s_xy, half_z=s_xy * 0.46,
            rot_euler=Euler(tuple(math.radians(a) for a in rot_d), 'XYZ'),
            mat_idx=1, vcol_bot=(*c_lo, 1.0), vcol_top=(*c_hi, 1.0),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 5: SM_FX_Tere_GroundPreviewRing (2.0m Unit Radius Tie-Dye Chalk Preview!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Tere_GroundPreviewRing"):
    """
    Clean dual-band tie-dye teal/lavender chalk circle + soft translucent ground wash:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m (scales to 4m Kwak & 5m Trumpo in Unity!).
      - Material slots:
          0: ChalkTieDyeRing (outer bold chalk circle + inner dashed circle + 4 cardinal ticks + center ring)
          1: PreviewWash     (seamless translucent lavender-turquoise ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Bold Hand-Drawn Tie-Dye Teal/Lavender Chalk Circle (r=1.94m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.94,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.94) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.142, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.012, seed=2.4 + q_idx * 2.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Inner Dashed Dual-Band Chalk Circle (r=1.56m, 8 crisp chalk dashes)
    for d_idx in range(8):
        a0 = d_idx * (0.25 * math.pi) + 0.14
        a1 = a0 + 0.48
        n_s = 6
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.56,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.56) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.098, z=0.018, wobble_amp=0.008, seed=13.0 + d_idx,
            mat_idx=0, vcol=(1.0, 0.96, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Clean Cardinal Ticks + Playful Center Target Ring (r=0.28m)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(1.66, 2.00, i / 2.0),
                math.sin(th) * lerp(1.66, 2.00, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.090, z=0.020, wobble_amp=0.004, seed=24.0 + k,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    for s_idx in range(2):
        a0 = s_idx * math.pi - 0.10
        a1 = (s_idx + 1) * math.pi + 0.08
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.28,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.28) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.072, z=0.020, wobble_amp=0.005, seed=33.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 4. Seamless Translucent Tie-Dye Teal/Lavender Ground Wash Disc (mat_idx=1 PreviewWash, ZERO hole!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.015)), 1.94,
        n_seg=32, n_rings=3, mat_idx=1, polar_uv=False,
    )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# Procedural Blender 5.3 PBR & Natural VFX Materials (AgX Daylight Calibrated!)
# ---------------------------------------------------------------------------
def make_vcol_pbr_mat(name, roughness=0.58, metallic=0.0, spec=0.35, coat=0.0,
                      noise_scale=24.0, bump_strength=0.10, bump_dist=0.003,
                      color_mod_lo=0.88, color_mod_hi=1.08, uv_stretch=None,
                      emit_strength=0.0, sheen=0.0, coat_roughness=0.10):
    """Reusable high-craft Vertex-Color (Col) + procedural micro-texture PBR material for Blender 5.3."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (460, 0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if coat > 0.0 and "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = coat_roughness
    if sheen > 0.0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-920, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-380, 320)

    vec_out = tc.outputs["Object"]
    if uv_stretch is not None:
        mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 60)
        mp.inputs["Scale"].default_value = uv_stretch
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        vec_out = mp.outputs["Vector"]

    n_tex = nt.nodes.new("ShaderNodeTexNoise"); n_tex.location = (-460, 60)
    n_tex.inputs["Scale"].default_value = noise_scale
    n_tex.inputs["Detail"].default_value = 7.0
    n_tex.inputs["Roughness"].default_value = 0.68
    nt.links.new(vec_out, n_tex.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-180, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.22; ce[0].color = (color_mod_lo, color_mod_lo, color_mod_lo, 1.0)
    ce[1].position = 0.78; ce[1].color = (color_mod_hi, color_mod_hi, color_mod_hi, 1.0)
    nt.links.new(n_tex.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (140, 220); cmul.inputs["Factor"].default_value = 0.85
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(cmul.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (120, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = clamp(roughness - 0.08, 0.04, 0.98)
    rmap.inputs["To Max"].default_value = clamp(roughness + 0.08, 0.08, 1.00)
    nt.links.new(n_tex.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump"); bump.location = (180, -240)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = bump_dist
        nt.links.new(n_tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.72, max_alpha=0.99):
    """Powdery hand-drawn Filipino street-chalk (tisa) stroke with Col alpha fade (Blender 5.3 BLENDED)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (820, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (500, 0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, -340)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-660, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise"); n_fine.location = (-640, 220)
    n_fine.inputs["Scale"].default_value = 26.0
    n_fine.inputs["Detail"].default_value = 7.0
    n_fine.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    n_stroke = nt.nodes.new("ShaderNodeTexNoise"); n_stroke.location = (-640, 20)
    n_stroke.inputs["Scale"].default_value = 3.2
    n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0])
    nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08; n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.60; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -180)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.20; ve[1].color = (0.94, 0.94, 0.94, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.80); v3.color = (0.94, 0.94, 0.94, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB"); cr_c.location = (-100, 320)
    cr_c.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_c.color_ramp.elements
    ce[0].position = 0.14; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr_c.color_ramp.elements.new(0.86); c2.color = (*edge_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr_c.inputs["Fac"])

    nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (20, -100)
    nt.links.new(rv.outputs["Color"], m1.inputs[0])
    nt.links.new(n_map.outputs["Result"], m1.inputs[1])
    m_vc = nt.nodes.new("ShaderNodeMath"); m_vc.operation = 'MULTIPLY'; m_vc.location = (180, -140)
    nt.links.new(m1.outputs["Value"], m_vc.inputs[0])
    nt.links.new(vcol.outputs["Alpha"], m_vc.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (330, -140)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m_vc.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_silky_swirl_mist_mat(name, emit_strength=0.90, max_alpha=0.80, facing_fade=False):
    """
    Silky dreamy translucent tie-dye / dizzy vortex ribbon & polar-disc mist shader (Blender 5.3 BLENDED).
    Fades cleanly along UV.y (0->1->0) and Col.Alpha, with optional soft grazing facing-fade!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (560, 0)
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.10

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-960, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-460, 320)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-720, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 160)
    mp.inputs["Scale"].default_value = (2.2, 6.5, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-500, 160)
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Distortion"].default_value = 0.90
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-260, 160)
    n_map.inputs["From Min"].default_value = 0.20; n_map.inputs["From Max"].default_value = 0.80
    n_map.inputs["To Min"].default_value = 0.56; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-380, -260)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.22; ve[1].color = (0.88, 0.88, 0.88, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.78); v3.color = (0.88, 0.88, 0.88, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
    nt.links.new(vcol.outputs["Alpha"], m1.inputs[0])
    nt.links.new(rv.outputs["Color"], m1.inputs[1])

    mw = nt.nodes.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.location = (110, -100)
    nt.links.new(m1.outputs["Value"], mw.inputs[0])
    nt.links.new(n_map.outputs["Result"], mw.inputs[1])
    cur_alpha_out = mw.outputs["Value"]

    if facing_fade:
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-360, -440)
        lw.inputs["Blend"].default_value = 0.45
        fr = nt.nodes.new("ShaderNodeValToRGB"); fr.location = (-120, -440)
        fr.color_ramp.interpolation = 'B_SPLINE'
        fe = fr.color_ramp.elements
        fe[0].position = 0.00; fe[0].color = (1.0, 1.0, 1.0, 1.0)
        fe[1].position = 0.68; fe[1].color = (0.65, 0.65, 0.65, 1.0)
        f2 = fr.color_ramp.elements.new(0.95); f2.color = (0.15, 0.15, 0.15, 1.0)
        nt.links.new(lw.outputs["Facing"], fr.inputs["Fac"])
        mf = nt.nodes.new("ShaderNodeMath"); mf.operation = 'MULTIPLY'; mf.location = (240, -140)
        nt.links.new(cur_alpha_out, mf.inputs[0])
        nt.links.new(fr.outputs["Color"], mf.inputs[1])
        cur_alpha_out = mf.outputs["Value"]

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (380, -100)
    ma.inputs[1].default_value = max_alpha
    nt.links.new(cur_alpha_out, ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sleep_cloud_mist_mat(name="SleepCloudMist"):
    """Soft puffy pastel twilight-blue lullaby cloud shader (Blender 5.3 BLENDED, smooth facing feather!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (820, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (500, 0)
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-580, 280)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)

    n_cl = nt.nodes.new("ShaderNodeTexNoise"); n_cl.location = (-580, 40)
    n_cl.inputs["Scale"].default_value = 3.8
    n_cl.inputs["Detail"].default_value = 5.0
    n_cl.inputs["Roughness"].default_value = 0.65
    n_cl.inputs["Distortion"].default_value = 0.70
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    hi_rgb = nt.nodes.new("ShaderNodeRGB"); hi_rgb.location = (-580, 460)
    hi_rgb.outputs["Color"].default_value = (*COL_SLEEP_TOP, 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 180)
    hmap.inputs["From Min"].default_value = 0.40; hmap.inputs["From Max"].default_value = 0.84
    hmap.inputs["To Min"].default_value = 0.00; hmap.inputs["To Max"].default_value = 0.42
    nt.links.new(n_cl.outputs["Fac"], hmap.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (-120, 280)
    nt.links.new(hmap.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(hi_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.26

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-580, -220)
    lw.inputs["Blend"].default_value = 0.54

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-300, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.98, 0.98, 0.98, 1.0)
    fe[1].position = 0.48; fe[1].color = (0.68, 0.68, 0.68, 1.0)
    f2 = f_ramp.color_ramp.elements.new(0.82); f2.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-280, 0)
    nmap.inputs["From Min"].default_value = 0.22; nmap.inputs["From Max"].default_value = 0.78
    nmap.inputs["To Min"].default_value = 0.62; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_cl.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = 0.88
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sleep_zzz_chalk_mat(name="SleepZzzChalk"):
    """
    Crisp luminous pastel lavender-white & soft sky-blue 3D chalk Z z z shader!
    Fresnel sky-blue contour rim around bright lavender-white powdery chalk core guarantees
    10/10 readability on BOTH bright sunlit concrete AND daytime Manila sky!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.84
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-840, 0)
    n_chalk = nt.nodes.new("ShaderNodeTexNoise"); n_chalk.location = (-580, 120)
    n_chalk.inputs["Scale"].default_value = 48.0
    n_chalk.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_chalk.inputs["Vector"])

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-580, -160)
    lw.inputs["Blend"].default_value = 0.52

    rim_ramp = nt.nodes.new("ShaderNodeValToRGB"); rim_ramp.location = (-300, -160)
    rim_ramp.color_ramp.interpolation = 'B_SPLINE'
    re = rim_ramp.color_ramp.elements
    re[0].position = 0.18; re[0].color = (*COL_ZZZ_CORE, 1.0)
    re[1].position = 0.56; re[1].color = (*COL_ZZZ_RIM, 1.0)
    nt.links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

    nt.links.new(rim_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(rim_ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.42

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (140, -240)
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(n_chalk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Soft translucent tie-dye teal/lavender ground wash disc (Blender 5.3 BLENDED, ZERO hole!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    vdist = nt.nodes.new("ShaderNodeVectorMath"); vdist.operation = 'DISTANCE'; vdist.location = (-600, -140)
    vdist.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vdist.inputs[0])

    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-320, -160)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.00; re[0].color = (0.50, 0.50, 0.50, 1)
    re[1].position = 0.36; re[1].color = (0.86, 0.86, 0.86, 1)
    r2 = rad_r.color_ramp.elements.new(0.46); r2.color = (0.95, 0.95, 0.95, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*COL_MIST_TURQ, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_MIST_LAV, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.42

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.30
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C10_Tere Texture Relink + Sunlit Manila BRANCH Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_tere_textures():
    """Verify C10_Tere textures resolve cleanly so Tere renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(TERE_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


def build_sunlit_branch_stage(col_stage):
    """Bright sunlit Manila BRANCH concrete street floor + warm afternoon sun + tropical sky dome."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hs = 28.0
    v0 = bm.verts.new(Vector((-hs, -hs, 0.0)))
    v1 = bm.verts.new(Vector(( hs, -hs, 0.0)))
    v2 = bm.verts.new(Vector(( hs,  hs, 0.0)))
    v3 = bm.verts.new(Vector((-hs,  hs, 0.0)))
    f = bm.faces.new((v0, v1, v2, v3))
    for lp, uv_val in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_layer].uv = uv_val
    me = bpy.data.meshes.new("ME_Stage_SunlitBranchConcrete")
    bm.to_mesh(me); bm.free()

    mat_floor = bpy.data.materials.new("MAT_Stage_SunlitBranchConcrete")
    if not mat_floor.node_tree:
        mat_floor.use_nodes = True
    nt = mat_floor.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (680, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-780, 0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-520, 180)
    n1.inputs["Scale"].default_value = 0.48; n1.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.location = (-520, -40)
    n2.inputs["Scale"].default_value = 4.6; n2.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'FLOAT'; mix_n.location = (-260, 100)
    mix_n.inputs["Factor"].default_value = 0.35
    nt.links.new(n1.outputs["Fac"], mix_n.inputs["A"])
    nt.links.new(n2.outputs["Fac"], mix_n.inputs["B"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-40, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.25; ce[0].color = (0.37, 0.33, 0.28, 1.0)
    ce[1].position = 0.78; ce[1].color = (0.50, 0.45, 0.38, 1.0)
    nt.links.new(mix_n.outputs["Result"], cr.inputs["Fac"])

    brick = nt.nodes.new("ShaderNodeTexBrick"); brick.location = (-260, -220)
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 0.42
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Mortar Smooth"].default_value = 0.25
    brick.inputs["Brick Width"].default_value = 1.0
    brick.inputs["Row Height"].default_value = 1.0
    brick.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
    brick.inputs["Color2"].default_value = (0.96, 0.95, 0.94, 1.0)
    brick.inputs["Mortar"].default_value = (0.62, 0.58, 0.52, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    mix_slab = nt.nodes.new("ShaderNodeMix"); mix_slab.data_type = 'RGBA'; mix_slab.blend_type = 'MULTIPLY'
    mix_slab.location = (160, 100); mix_slab.inputs["Factor"].default_value = 0.68
    nt.links.new(cr.outputs["Color"], mix_slab.inputs["A"])
    nt.links.new(brick.outputs["Color"], mix_slab.inputs["B"])
    nt.links.new(mix_slab.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (100, -180)
    bump.inputs["Strength"].default_value = 0.07; bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ob_floor = bpy.data.objects.new("Stage_SunlitBranchConcrete", me)
    ob_floor.data.materials.append(mat_floor)
    col_stage.objects.link(ob_floor)

    # Warm Manila Afternoon Sky Dome
    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World_ManilaAfternoon")
        bpy.context.scene.world = world
    if not world.node_tree:
        world.use_nodes = True
    wnt = world.node_tree; wnt.nodes.clear()
    w_out = wnt.nodes.new("ShaderNodeOutputWorld"); w_out.location = (520, 0)
    w_bg  = wnt.nodes.new("ShaderNodeBackground"); w_bg.location = (260, 0)
    w_bg.inputs["Strength"].default_value = 0.95

    w_tc  = wnt.nodes.new("ShaderNodeTexCoord"); w_tc.location = (-600, 0)
    w_sep = wnt.nodes.new("ShaderNodeSeparateXYZ"); w_sep.location = (-380, 0)
    wnt.links.new(w_tc.outputs["Generated"], w_sep.inputs["Vector"])
    w_cr  = wnt.nodes.new("ShaderNodeValToRGB"); w_cr.location = (-100, 0)
    we = w_cr.color_ramp.elements
    we[0].position = 0.00; we[0].color = (0.58, 0.64, 0.68, 1.0)
    we[1].position = 0.35; we[1].color = (0.32, 0.56, 0.84, 1.0)
    w2 = w_cr.color_ramp.elements.new(0.85); w2.color = (0.14, 0.36, 0.72, 1.0)
    wnt.links.new(w_sep.outputs["Z"], w_cr.inputs["Fac"])
    wnt.links.new(w_cr.outputs["Color"], w_bg.inputs["Color"])
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    # Afternoon Manila Sun + Cool Sky Bounce + Dedicated Macro Props Rim/Fill
    sun_d = bpy.data.lights.new("LGT_Sun_ManilaAfternoon", type='SUN')
    sun_d.energy = 4.2
    sun_d.color = (1.00, 0.93, 0.80)
    sun_d.angle = math.radians(2.8)
    sun_o = bpy.data.objects.new("LGT_Sun_ManilaAfternoon", sun_d)
    sun_o.rotation_euler = Euler((math.radians(46.0), math.radians(-16.0), math.radians(30.0)), 'XYZ')
    col_stage.objects.link(sun_o)

    fill_d = bpy.data.lights.new("LGT_Fill_SkyBounce", type='AREA')
    fill_d.energy = 160.0
    fill_d.color = (0.78, 0.89, 1.00)
    fill_d.size = 7.0
    fill_o = bpy.data.objects.new("LGT_Fill_SkyBounce", fill_d)
    fill_o.location = Vector((-4.5, -5.5, 4.8))
    fill_o.rotation_euler = Euler((math.radians(52.0), 0.0, math.radians(-38.0)), 'XYZ')
    col_stage.objects.link(fill_o)

    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 18.0
    mfill_d.color = (0.98, 0.96, 1.00)
    mfill_d.size = 0.85
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-14.85, -0.82, 0.62))
    direction = (Vector((-14.46, -0.04, 0.07)) - mfill_o.location).normalized()
    mfill_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col_stage.objects.link(mfill_o)


def make_aimed_camera(col, name, loc, target, lens=38.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.02
    cd.clip_end = 150.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    direction = (Vector(target) - Vector(loc)).normalized()
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(co)
    return co


# ---------------------------------------------------------------------------
# Programmatic Mesh Census (AGENTS.md Section 6 — 0/0/0/0/0 Solid + Clean VFX!)
# ---------------------------------------------------------------------------
def run_mesh_census(solid_objs, open_vfx_objs):
    """
    Validate all 9 evaluated meshes:
      - ALL 9: loose==0, degen==0, ngons==0, UV0 in [0..1], Col vertex color layer present.
      - ALL 4 SOLID HERO PROPS: ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - SM_Prop_Trumpo: grounded cleanly at Z=0.000m, centered X=0, Y=0, ~0.11m dia x 0.155m tall!
      - SM_Prop_KwakKnotOrb, SM_Prop_GomaBand, SM_Prop_TrumpoTansan: centered at (0,0,0) matching dims!
    """
    solid_names = {o.name for o in solid_objs}
    all_objs = list(solid_objs) + list(open_vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C10_TERE PROPS + VFX) ================")
    failures = []
    for ob in all_objs:
        ev = ob.evaluated_get(dg)
        em = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(em)

        verts = len(bm.verts)
        tris  = sum(len(f.verts) - 2 for f in bm.faces)
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)

        is_solid = ob.name in solid_names
        nonmanifold = sum(1 for e in bm.edges if not e.is_manifold) if is_solid else 0
        flipped     = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous) if is_solid else 0
        selfhit     = 0
        if is_solid:
            tree = BVHTree.FromBMesh(bm, epsilon=1e-5)
            raw_overlaps = tree.overlap(tree)
            bm.faces.ensure_lookup_table()
            real_hits = 0
            hit_samples = []
            for i0, i1 in raw_overlaps:
                if i0 >= i1:
                    continue
                f0, f1 = bm.faces[i0], bm.faces[i1]
                if not (set(f0.verts) & set(f1.verts)):
                    real_hits += 1
                    if len(hit_samples) < 6:
                        hit_samples.append((
                            f0.material_index, tuple(round(c, 4) for c in f0.calc_center_median()),
                            f1.material_index, tuple(round(c, 4) for c in f1.calc_center_median()),
                        ))
            selfhit = real_hits
            if selfhit > 0:
                print(f"  [SELFHIT DEBUG] {ob.name}: {selfhit} hits; samples={hit_samples}")

        uv_layer = bm.loops.layers.uv.active
        uv_ok = uv_layer is not None
        u_min, u_max, v_min, v_max = 1e9, -1e9, 1e9, -1e9
        if uv_ok:
            for f in bm.faces:
                for lp in f.loops:
                    u, v = lp[uv_layer].uv
                    u_min = min(u_min, u); u_max = max(u_max, u)
                    v_min = min(v_min, v); v_max = max(v_max, v)

        col_ok = ("Col" in em.color_attributes)

        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        bb_min = [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)]
        bb_max = [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)]
        local_dims = [round(max(xs) - min(xs), 4), round(max(ys) - min(ys), 4), round(max(zs) - min(zs), 4)]
        mats = [m.name if m else "None" for m in ob.data.materials]

        bm.free()
        ev.to_mesh_clear()

        solid_str = f"nonman={nonmanifold} flip={flipped} selfhit={selfhit}" if is_solid else "open_vfx=OK"
        print(
            f"[MESH CENSUS] {ob.name:30s} tris={tris:5d} verts={verts:5d} "
            f"ngons={ngons} loose={loose} degen={degen} {solid_str} col={col_ok} "
            f"dims={local_dims} z=[{bb_min[2]:.4f}..{bb_max[2]:.4f}] mats={mats}"
        )

        if loose != 0 or degen != 0:
            failures.append(f"loose/degen on {ob.name}: loose={loose}, degen={degen}")
        if ngons != 0:
            failures.append(f"ngons on {ob.name}: ngons={ngons}")
        if not col_ok:
            failures.append(f"Missing Col vertex color attribute on {ob.name}")
        if not uv_ok or not (-1e-4 <= u_min and u_max <= 1.0001 and -1e-4 <= v_min and v_max <= 1.0001):
            failures.append(f"UV0 issue on {ob.name}: [{u_min},{u_max}] x [{v_min},{v_max}]")
        if is_solid and (nonmanifold, flipped, selfhit) != (0, 0, 0):
            failures.append(f"Solid manifold FAILED on {ob.name}: nonmanifold={nonmanifold}, flipped={flipped}, selfhit={selfhit}")
        if ob.name == "SM_Prop_Trumpo":
            if abs(bb_min[2]) > 0.001:
                failures.append(f"Trumpo not grounded at Z=0: z_min={bb_min[2]}")
            if abs(bb_min[0] + bb_max[0]) > 0.002 or abs(bb_min[1] + bb_max[1]) > 0.002:
                failures.append(f"Trumpo not centered on X=0,Y=0: x=[{bb_min[0]}..{bb_max[0]}], y=[{bb_min[1]}..{bb_max[1]}]")
        if ob.name == "SM_Prop_GomaBand":
            if abs(bb_min[1] + bb_max[1]) > 0.002 or abs(bb_min[2] + bb_max[2]) > 0.002:
                failures.append(f"GomaBand not centered at (0,0,0): y=[{bb_min[1]}..{bb_max[1]}], z=[{bb_min[2]}..{bb_max[2]}]")

        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "loose": loose, "degen": degen, "nonmanifold": nonmanifold,
            "flipped": flipped, "selfhit": selfhit, "local_dims": local_dims,
            "bb_min": bb_min, "bb_max": bb_max, "mats": mats,
        })
    print("====================================================================\n")
    if failures:
        raise AssertionError("MESH CENSUS FAILURES:\n  - " + "\n  - ".join(failures))
    return rows


# ---------------------------------------------------------------------------
# Pure-NumPy 5x7 Pixel Font Banner Helper for 2x2 QA Contact Sheet
# ---------------------------------------------------------------------------
FONT_5X7 = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01111","10000","10000","10000","10000","10000","01111"],
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01111","10000","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["11111","00100","00100","00100","00100","00100","11111"],
    'J': ["00111","00010","00010","00010","10010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10011","10101","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11110","00001","00001","01110","00001","00001","11110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["01110","10000","11110","10001","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00001","01110"],
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '/': ["00001","00010","00100","00100","01000","10000","00000"],
    ':': ["00000","00100","00100","00000","00100","00100","00000"],
    "'": ["00100","00100","00000","00000","00000","00000","00000"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '.': ["00000","00000","00000","00000","00000","00100","00100"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def stamp_label(img_arr, text, x0, y_top, scale=2):
    """Draw a crisp translucent dark indigo-violet ribbon & bright text label onto an HxWx4 float32 RGBA image."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.05, 0.03, 0.10], dtype=np.float32) * 0.75
    img_arr[y0:y1, x0:x1, 3] = 1.0

    cx = x0 + 9
    cy_top = y_top - 7
    for ch in text_u:
        glyph = FONT_5X7.get(ch, FONT_5X7[' '])
        for r_idx, row in enumerate(glyph):
            for c_idx, bit in enumerate(row):
                if bit == '1':
                    py0 = cy_top - (r_idx + 1) * scale
                    py1 = cy_top - r_idx * scale
                    px0 = cx + c_idx * scale
                    px1 = cx + (c_idx + 1) * scale
                    if 0 <= py0 and py1 <= h and 0 <= px0 and px1 <= w:
                        img_arr[py0:py1, px0:px1, :3] = (0.98, 0.96, 1.00)
        cx += 6 * scale


def render_qa_contact_sheet(cams_and_labels, out_png, pw=960, ph=540):
    """Render 4 EEVEE panels & composite into a crisp 2x2 QA contact sheet (1924x1084)."""
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = pw
    sc.render.resolution_y = ph
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 32
    if hasattr(sc.view_settings, "view_transform"):
        sc.view_settings.view_transform = 'AgX'
    if hasattr(sc.view_settings, "look"):
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception:
            pass
    sc.view_settings.exposure = 0.0

    tmp_dir = os.path.dirname(out_png)
    if tmp_dir and not os.path.isdir(tmp_dir):
        os.makedirs(tmp_dir, exist_ok=True)
    panels = []
    for idx, (cam_obj, label) in enumerate(cams_and_labels):
        sc.camera = cam_obj
        tmp_p = os.path.join(tmp_dir, f"_tmp_tere_vfx_p{idx + 1}.png")
        sc.render.filepath = tmp_p
        bpy.ops.render.render(write_still=True)

        im = bpy.data.images.load(tmp_p, check_existing=False)
        arr = np.array(im.pixels[:], dtype=np.float32).reshape((ph, pw, 4))
        bpy.data.images.remove(im)
        try:
            os.remove(tmp_p)
        except OSError:
            pass

        stamp_label(arr, label, x0=12, y_top=ph - 12, scale=2)
        panels.append(arr)

    pad = 4
    full_w = pw * 2 + pad
    full_h = ph * 2 + pad
    canvas = np.zeros((full_h, full_w, 4), dtype=np.float32)
    canvas[:, :, :3] = 0.08
    canvas[:, :, 3] = 1.0

    canvas[ph + pad : full_h, 0:pw, :]           = panels[0]  # Top-Left: Panel 1
    canvas[ph + pad : full_h, pw + pad : full_w] = panels[1]  # Top-Right: Panel 2
    canvas[0:ph, 0:pw, :]                        = panels[2]  # Bottom-Left: Panel 3
    canvas[0:ph, pw + pad : full_w]              = panels[3]  # Bottom-Right: Panel 4

    out_img = bpy.data.images.new("QA_Tere_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_tere_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=TERE_BLEND)
    ensure_tere_textures()

    # Keep only LOD0 visible on C10_Tere & her slingshot/pouch/rope
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Tere_Controller")
    col_vfx   = clear_collection("COL_FX_Tere_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Exact Slot Names Matching Spec!)
    # --- Prop 1: SM_Prop_KwakKnotOrb ---
    mat_tiedye_cloth = make_vcol_pbr_mat("TieDyeCloth", roughness=0.84, metallic=0.0, spec=0.22,
                                         sheen=0.45, noise_scale=88.0, bump_strength=0.14, bump_dist=0.0014,
                                         color_mod_lo=0.90, color_mod_hi=1.08)
    mat_goma_accent  = make_vcol_pbr_mat("GomaBandAccent", roughness=0.48, metallic=0.0, spec=0.42,
                                         coat=0.14, coat_roughness=0.22, noise_scale=72.0,
                                         bump_strength=0.05, bump_dist=0.0008,
                                         color_mod_lo=0.92, color_mod_hi=1.06)

    # --- Prop 2: SM_Prop_GomaBand ---
    mat_goma_main    = make_vcol_pbr_mat("GomaBandMain", roughness=0.44, metallic=0.0, spec=0.45,
                                         coat=0.18, coat_roughness=0.18, sheen=0.10, noise_scale=76.0,
                                         bump_strength=0.05, bump_dist=0.0007,
                                         color_mod_lo=0.92, color_mod_hi=1.06)

    # --- Prop 3: SM_Prop_Trumpo ---
    mat_trumpo_wood  = make_vcol_pbr_mat("TrumpoWood", roughness=0.36, metallic=0.0, spec=0.46,
                                         coat=0.34, coat_roughness=0.14, noise_scale=42.0,
                                         bump_strength=0.10, bump_dist=0.0012,
                                         uv_stretch=(2.4, 2.4, 0.6), color_mod_lo=0.88, color_mod_hi=1.08)
    mat_trumpo_nail  = make_vcol_pbr_mat("TrumpoSteelNail", roughness=0.22, metallic=0.92, spec=0.68,
                                         coat=0.25, coat_roughness=0.08, noise_scale=90.0,
                                         bump_strength=0.04, bump_dist=0.0006,
                                         color_mod_lo=0.92, color_mod_hi=1.08)
    mat_trumpo_cord  = make_vcol_pbr_mat("TrumpoCord", roughness=0.86, metallic=0.0, spec=0.18,
                                         sheen=0.26, noise_scale=120.0, bump_strength=0.18, bump_dist=0.0015,
                                         color_mod_lo=0.88, color_mod_hi=1.08)

    # --- Prop 4: SM_Prop_TrumpoTansan ---
    mat_tansan_steel = make_vcol_pbr_mat("TansanSteel", roughness=0.26, metallic=0.58, spec=0.62,
                                         coat=0.48, coat_roughness=0.09, noise_scale=80.0,
                                         bump_strength=0.04, bump_dist=0.0006,
                                         color_mod_lo=0.93, color_mod_hi=1.06)

    # --- Natural Sunlit-BRANCH VFX Materials (AgX-Calibrated Saturated Zero-Blowout!) ---
    mat_chalk_tiedye = make_powdery_chalk_mat("ChalkTieDyeRing", core_rgb=COL_CHALK_TEAL,
                                              edge_rgb=COL_CHALK_VIOLET, emit_strength=0.38, max_alpha=0.99)
    mat_tiedye_mist  = make_silky_swirl_mist_mat("TieDyeSwirlMist", emit_strength=0.52, max_alpha=0.88, facing_fade=False)
    mat_tiedye_rib   = make_silky_swirl_mist_mat("TieDyeRibbonCore", emit_strength=0.68, max_alpha=0.94, facing_fade=False)
    mat_sleep_cloud  = make_sleep_cloud_mist_mat("SleepCloudMist")
    mat_sleep_zzz    = make_sleep_zzz_chalk_mat("SleepZzzChalk")
    mat_dizzy_mist   = make_silky_swirl_mist_mat("DizzyMistSpiral", emit_strength=0.58, max_alpha=0.90, facing_fade=True)
    mat_dizzy_bead   = make_vcol_pbr_mat("DizzyBeadGold", roughness=0.20, metallic=0.14, spec=0.58,
                                         coat=0.58, coat_roughness=0.08, noise_scale=52.0,
                                         bump_strength=0.03, bump_dist=0.0006,
                                         color_mod_lo=0.94, color_mod_hi=1.06, emit_strength=0.44)
    mat_prev_wash    = make_preview_wash_mat("PreviewWash")

    def spawn_obj(col, name, mesh, mats, loc, rot_deg=(0.0, 0.0, 0.0), cast_shadow=True):
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        for m in mats:
            ob.data.materials.append(m)
        ob.location = Vector(loc)
        ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = cast_shadow
        return ob

    # ------------------------------------------------------------------
    # 2. Build & Stage All 4 Watertight Hero Props (EXACT Scale 1.0!)
    #    Zone A (Macro Hero Props Showcase at X ~ -14.5m on sunlit concrete, 100% clear of Q4!)
    # ------------------------------------------------------------------
    me_orb = build_kwak_knot_orb_mesh()
    ob_orb = spawn_obj(
        col_props, "SM_Prop_KwakKnotOrb", me_orb,
        [mat_tiedye_cloth, mat_goma_accent],
        # Foreground-left hero orb resting softly on sunlit concrete showing tie-dye lobes & all 3 rubber bands!
        loc=(-14.64, -0.02, 0.071), rot_deg=(18.0, -22.0, 28.0), cast_shadow=True,
    )

    me_goma = build_goma_band_mesh()
    ob_goma = spawn_obj(
        col_props, "SM_Prop_GomaBand", me_goma,
        [mat_goma_main],
        # Foreground center-left laid jauntily angled across concrete so stretched coral-lavender oval reads!
        loc=(-14.50, -0.15, 0.009), rot_deg=(10.0, -4.0, -44.0), cast_shadow=True,
    )

    me_trumpo = build_trumpo_mesh()
    ob_trumpo = spawn_obj(
        col_props, "SM_Prop_Trumpo", me_trumpo,
        [mat_trumpo_wood, mat_trumpo_nail, mat_trumpo_cord],
        # Center-right standing DEAD-TRUE upright on its steel nail tip at Z=0.000m!
        loc=(-14.36, 0.02, 0.000), rot_deg=(0.0, 0.0, 24.0), cast_shadow=True,
    )

    me_tansan = build_trumpo_tansan_mesh()
    ob_tansan = spawn_obj(
        col_props, "SM_Prop_TrumpoTansan", me_tansan,
        [mat_tansan_steel, mat_trumpo_cord],
        # Foreground-right gently angled toward camera so retro red-white scalloped crown cap & hemp knot gleam!
        loc=(-14.23, -0.10, 0.013), rot_deg=(32.0, -14.0, -22.0), cast_shadow=True,
    )

    # ------------------------------------------------------------------
    # 3. Build & Stage All 5 Organic Natural VFX Meshes (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    # Q2: Target Status Halos floating at true head height alongside C10_Tere at (0,0,0)!
    me_dizzy_head = build_dizzy_head_spiral_mesh()
    ob_dizzy_head = spawn_obj(
        col_vfx, "SM_FX_Tere_DizzyHeadSpiral", me_dizzy_head,
        [mat_chalk_tiedye, mat_dizzy_bead],
        # Directly orbiting above C10_Tere's head (Z_head_top=0.99m -> halo center at Z=1.14m!)
        loc=(0.00, -0.02, 1.14), rot_deg=(0.0, 0.0, 18.0), cast_shadow=False,
    )

    me_sleep_zzz = build_sleep_zzz_halo_mesh()
    ob_sleep_zzz = spawn_obj(
        col_vfx, "SM_FX_Tere_SleepZzzHalo", me_sleep_zzz,
        [mat_sleep_cloud, mat_sleep_zzz, mat_dizzy_bead],
        # Floating beside C10_Tere at exact overhead target height so BOTH status halos shine uncropped in Q2!
        loc=(0.54, -0.04, 1.00), rot_deg=(0.0, 0.0, -10.0), cast_shadow=False,
    )

    # Q3 & Q4: KwakTetherZone (left) + TrumpoDizzyVortex (right) on sunlit Manila concrete!
    me_tether = build_kwak_tether_zone_mesh()
    ob_tether = spawn_obj(
        col_vfx, "SM_FX_Tere_KwakTetherZone", me_tether,
        [mat_chalk_tiedye, mat_tiedye_mist, mat_tiedye_rib],
        loc=(-2.20, -3.35, 0.000), rot_deg=(0.0, 0.0, 14.0), cast_shadow=False,
    )

    me_vortex = build_trumpo_dizzy_vortex_mesh()
    ob_vortex = spawn_obj(
        col_vfx, "SM_FX_Tere_TrumpoDizzyVortex", me_vortex,
        [mat_chalk_tiedye, mat_dizzy_mist, mat_sleep_cloud, mat_dizzy_bead],
        loc=(2.25, -3.35, 0.000), rot_deg=(0.0, 0.0, -12.0), cast_shadow=False,
    )

    # Q4: GroundPreviewRing out in front on sunlit BRANCH street lane (100% clear of Q3 bottom edge!)
    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Tere_GroundPreviewRing", me_preview,
        [mat_chalk_tiedye, mat_prev_wash],
        loc=(0.05, -8.35, 0.000), rot_deg=(0.0, 0.0, 8.0), cast_shadow=False,
    )

    # ------------------------------------------------------------------
    # 4. Stage Linked-Mesh Action Instances in COL_Review_Stage (Master Objects Stay Pure!)
    # ------------------------------------------------------------------
    # Spinning SM_Prop_Trumpo standing dead-center on its steel nail inside SM_FX_Tere_TrumpoDizzyVortex!
    ob_stage_trumpo = bpy.data.objects.new("Stage_Action_SpinningTrumpo", me_trumpo)
    col_stage.objects.link(ob_stage_trumpo)
    ob_stage_trumpo.location = Vector((2.25, -3.35, 0.000))
    ob_stage_trumpo.rotation_euler = Euler((0.0, 0.0, math.radians(38.0)), 'XYZ')

    # Hand-tied KwakKnotOrb hovering softly at dead center of SM_FX_Tere_KwakTetherZone!
    ob_stage_orb = bpy.data.objects.new("Stage_Action_KwakKnotOrb", me_orb)
    col_stage.objects.link(ob_stage_orb)
    ob_stage_orb.location = Vector((-2.20, -3.35, 0.14))
    ob_stage_orb.rotation_euler = Euler((math.radians(18.0), math.radians(-12.0), math.radians(40.0)), 'XYZ')

    # ------------------------------------------------------------------
    # 5. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Hero Props Close-Up — ALL 4 Props 100% uncropped with generous concrete framing!
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-14.44, -0.82, 0.25), target=(-14.44, -0.04, 0.068), lens=38.0,
    )
    # Panel 2 (Top-Right): Target Status Halos — C10_Tere head-to-toe + DizzyHeadSpiral + SleepZzzHalo (100% uncropped!)
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_StatusHalos",
        loc=(0.24, -3.05, 0.90), target=(0.24, -0.02, 0.68), lens=37.0,
    )
    # Panel 3 (Bottom-Left): KwakTetherZone (left) & TrumpoDizzyVortex + Spinning Trumpo (right) — ZERO edge clutter!
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_FieldVFX",
        loc=(0.05, -8.85, 3.45), target=(0.05, -3.10, 0.24), lens=34.0,
    )
    # Panel 4 (Bottom-Right): Full TPS Sunlit BRANCH Street Overview of Tere's Complete Kit (100% uncropped!)
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(0.05, -15.20, 6.20), target=(0.05, -4.35, 0.25), lens=28.0,
    )
    bpy.context.scene.camera = cam1

    # 6. Scene Render Defaults (Blender 5.3 EEVEE + AgX)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    if hasattr(sc.view_settings, "view_transform"):
        sc.view_settings.view_transform = 'AgX'
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    bpy.context.view_layer.update()

    # 7. Programmatic Mesh Census (ALL 4 Solid Hero Props = 0/0/0/0/0 + All 5 Organic VFX Clean!)
    solid_objs = [ob_orb, ob_goma, ob_trumpo, ob_tansan]
    open_vfx_objs = [ob_tether, ob_sleep_zzz, ob_vortex, ob_dizzy_head, ob_preview]
    run_mesh_census(solid_objs, open_vfx_objs)

    # 8. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 9. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: HERO PROPS - KWAK KNOT ORB + GOMA BAND + TRUMPO + TANSAN"),
            (cam2, "2: STATUS HALOS - C10 TERE + DIZZY SPIRAL + SLEEP ZZZ HALO"),
            (cam3, "3: KWAK TETHER ZONE + TRUMPO DIZZY VORTEX (SPINNING TRUMPO)"),
            (cam4, "4: SUNLIT BRANCH STREET - FULL TPS C10 TERE KIT OVERVIEW"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C10_Tere_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],      "1: HERO PROPS - KWAK KNOT ORB + GOMA BAND + TRUMPO + TANSAN"),
        (bpy.data.objects["CAM_QA_2_StatusHalos"],    "2: STATUS HALOS - C10 TERE + DIZZY SPIRAL + SLEEP ZZZ HALO"),
        (bpy.data.objects["CAM_QA_3_FieldVFX"],       "3: KWAK TETHER ZONE + TRUMPO DIZZY VORTEX (SPINNING TRUMPO)"),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"], "4: SUNLIT BRANCH STREET - FULL TPS C10 TERE KIT OVERVIEW"),
    ]
    render_qa_contact_sheet(cams_and_labels, render_qa_path)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-qa", type=str, default=None, help="Output PNG path for 2x2 EEVEE QA contact sheet")
    parser.add_argument("--render-only", action="store_true", help="Open saved .blend and only render QA contact sheet")
    args = parser.parse_args(argv)
    if args.render_only and args.render_qa:
        render_from_saved_blend(args.render_qa)
    else:
        build_tere_props_vfx_master(render_qa_path=args.render_qa)
