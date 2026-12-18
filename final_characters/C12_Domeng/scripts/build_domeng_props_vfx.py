"""
C12_Domeng (Controller — Hilahang Lubid Tug Hook / Kabayo-Kabayuhan Hobby Horse Charge / Baby Powder Ult)
Authentic Filipino Street-Craft Props & Organic Natural VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Warm Abaca Hemp, Crimson Tug-of-War Cloth, Retro Baby-Powder Plastic &
Plush 3-Tone Cel-Shaded Billowing Talcum Clouds, ZERO Sharp Ugly Spikes, ZERO AI Slop!

Builds 3 Watertight Authentic Filipino Hero Props + 1 Watertight Sculpted Pulbos Cloud Lobe
(nonmanifold=0, flipped=0, loose=0, degen=0, selfhit=0, ngons=0, clean UV0 [0..1], Col vertex colors)
+ 4 Organic Zero-Sharp-Spike Sunlit-BRANCH Natural VFX Meshes (loose=0, degen=0, ngons=0,
clean UV0 [0..1], Col vertex colors) + appends existing SK_Prop_InflatableHorse_LOD0 (2K PBR)
staged alongside C12_Domeng on sunlit Manila BRANCH concrete:

Watertight Manifold Meshes (0/0/0/0/0 Mesh Census!):
  1. SM_Prop_LubidRopeCoil (~0.240m diameter x ~0.088m tall, centered at (0,0,0)):
     Authentic thick 3-strand braided Filipino abaca / Manila hemp Hilahang Lubid rope coiled
     neatly in 3 sturdy overlapping helical loops (AbacaRope, rich warm golden-hemp & fibrous
     twine Col shading) cinched cleanly by the iconic bright red Filipino tug-of-war center
     cloth tie & knotted ribbon tails (LubidRedCloth)!
  2. SM_Prop_LubidHookEnd (~0.160m long along +Y x ~0.130m wide x ~0.075m tall, centered at (0,0,0),
     facing strictly +Y!):
     Flying lasso-knot grab head of Domeng's 15m tug-of-war hook! Chunky 3-strand knotted hemp
     grab loop + sculpted monkey-fist stopper knot + whipped rope tail (AbacaRope) tied with a
     cinched band and two fluttering crimson-red Hilahang Lubid cloth ribbon tails (LubidRedCloth)!
  3. SM_Prop_DomengPulbosBottle (~0.125m wide along X x ~0.078m thick along Y x ~0.265m tall along Z,
     grounded cleanly at Z=0.000m):
     Iconic giant Filipino childhood baby-powder (pulbos) bottle inspired by classic Johnson's /
     Tender Care oval plastic shaker bottles! Smooth ergonomic oval squeeze-bottle body with
     gentle sky-blue talcum dusting near shoulders (PulbosBottleWhite), classic scalloped pastel
     sky-blue twist-sifter cap with recessed shaker-hole dimples on top (PulbosCapBlue), and a
     cheerful retro pastel sky-blue & soft cream wrap-around cloud-and-ribbon label band (PulbosLabel)!
  4. SM_FX_Domeng_PulbosCloudLobe (~2.00m diameter watertight 0/0/0/0/0 sculpted 5-lobe cloud puff
     centered at (0,0,0)):
     Soft, plush, smoothly displaced 5-lobe cloud puff built on a pole-free subdivided cube-sphere
     with smooth outward normals for Unity's reused KALYEAH/PulboToonSmokeURP cel-cloud shader
     (PulbosCloudMat — ZERO faceted low-poly corners, ZERO sharp spikes)!

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp jagged spikes!):
  5. SM_FX_Domeng_PulbosPerimeter (2.00m unit radius grounded at Z=0.015m — scaled to 8.0m in Unity):
     Wide powdery white-and-sky-blue talcum dust spill ring + scattered powder pats on concrete
     (ChalkTalcumRing) + soft ground-hugging powder drift mist & swirl ribbons (TalcumMistVeil)!
  6. SM_FX_Domeng_LubidYankBurst (1.50m radius grounded at Z=0.015m):
     Hearty tug-of-war hook catch & yank burst! Warm golden-hemp & crimson chalk catch ring
     (ChalkCrimsonRing) + two smooth sweeping pull-breeze ribbons (KineticBreezeArc) + soft
     concrete skid dust puffs (DustCloud)!
  7. SM_FX_Domeng_KabayoSlamBurst (2.00m radius grounded at Z=0.000m):
     Joyful bouncy Kabayo-Kabayuhan impact slam! Plush billowing concrete dust cloudlets (DustCloud)
     + double bouncy cherry-red & sunlit-gold shock rings (ChalkCrimsonRing) + smooth curved
     bounce-wave shock arcs (KineticBreezeArc) — ZERO sharp spikes!
  8. SM_FX_Domeng_GroundPreviewRing (2.00m unit radius grounded at Z=0.015m):
     Clean dual-band sky-blue/white chalk circle (ChalkTalcumRing) + seamless translucent ground
     wash disc (PreviewWash, ZERO center hole!) for live 8.0m Powder Puff Ult preview!

Reused Asset Appended into QA Stage:
  - SK_Prop_InflatableHorse_LOD0 + MAT_Prop_InflatableHorse_Master + 2K PBR textures from
    inflatable_playhorse/inflatable_playhorse.blend staged right beside C12_Domeng!

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_domeng_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_domeng_props_vfx.py -- --render-only --render-qa /path/to/domeng_vfx_qa.png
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

BASE_DIR         = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
DOMENG_DIR       = os.path.join(BASE_DIR, "final characters", "C12_Domeng")
DOMENG_BLEND     = os.path.join(DOMENG_DIR, "C12_Domeng.blend")
DOMENG_TEX_DIR   = os.path.join(DOMENG_DIR, "Textures")
PLAYHORSE_DIR    = os.path.join(BASE_DIR, "inflatable_playhorse")
PLAYHORSE_BLEND  = os.path.join(PLAYHORSE_DIR, "inflatable_playhorse.blend")
PLAYHORSE_TEXDIR = os.path.join(PLAYHORSE_DIR, "textures")
OUT_BLEND        = os.path.join(DOMENG_DIR, "C12_Domeng_Props_VFX_Master.blend")

# Hero Prop 1: SM_Prop_LubidRopeCoil (~0.240m dia x ~0.088m tall, centered at (0,0,0))
COIL_OUTER_R     = 120.0 * MM   # Exact 0.240m diameter
COIL_HALF_H      =  44.0 * MM   # Exact 0.088m height
COIL_ROPE_R      =   9.4 * MM   # Chunky 3-strand braided Manila hemp radius (~21.5mm peak dia)

# Hero Prop 2: SM_Prop_LubidHookEnd (~0.160m L along +Y x ~0.130m W x ~0.075m H, centered at (0,0,0))
HOOK_HALF_L      =  80.0 * MM   # Exact 0.160m length along Y (facing +Y!)
HOOK_HALF_W      =  65.0 * MM   # Exact 0.130m width along X
HOOK_HALF_H      =  37.5 * MM   # Exact 0.075m height along Z

# Hero Prop 3: SM_Prop_DomengPulbosBottle (~0.125m W x ~0.078m T x ~0.265m H, grounded Z=0.000m)
BOTTLE_HALF_W    =  62.5 * MM   # Exact 0.125m width along X
BOTTLE_HALF_T    =  39.0 * MM   # Exact 0.078m thickness along Y
BOTTLE_HEIGHT    = 265.0 * MM   # Exact 0.265m height along Z

# VFX 1 (Watertight): SM_FX_Domeng_PulbosCloudLobe (~2.00m diameter centered at (0,0,0))
CLOUD_DIAMETER   = 2.000

# Open Organic VFX Baselines (Metres)
PULBOS_PERIM_R   = 2.000        # 2.0m unit radius grounded at Z=0.015m (scaled to 8.0m in Unity)
YANK_BURST_R     = 1.500        # 1.5m radius grounded at Z=0.015m
SLAM_BURST_R     = 2.000        # 2.0m radius grounded at Z=0.000m
PREVIEW_UNIT_R   = 2.000        # 2.0m unit radius grounded at Z=0.015m

# ---------------------------------------------------------------------------
# Domeng Signature Linear-RGB Palette (Calibrated for Blender 5.3 AgX Daylight!)
# Harmonizes with C12_Domeng's white sando + neck pulbos + blue shorts + tan tsinelas
# AND the glossy Kelly-green / cherry-red / cream-gold Inflatable Playhorse!
# ---------------------------------------------------------------------------
# Natural Filipino Abaca / Manila Hemp Rope
COL_ABACA_GROOVE = (0.210, 0.125, 0.052)  # Deep shaded valley between twisted hemp strands
COL_ABACA_MID    = (0.560, 0.380, 0.165)  # Warm golden-tan Manila hemp body
COL_ABACA_GOLD   = (0.790, 0.590, 0.280)  # Sunlit fibrous abaca strand ridge highlight
COL_ABACA_WHIP   = (0.320, 0.195, 0.088)  # Darker waxed twine whipping cord at rope ends

# Iconic Filipino Hilahang Lubid Center Cloth Tie (Vibrant Fiesta Crimson!)
COL_LUBID_RED_DK = (0.460, 0.022, 0.036)  # Deep crimson cloth fold shadow
COL_LUBID_RED    = (0.860, 0.055, 0.075)  # Vibrant tug-of-war crimson cloth
COL_LUBID_RED_HI = (0.980, 0.195, 0.170)  # Sunlit scarlet woven cotton edge highlight

# Iconic Filipino Childhood Baby Powder (Pulbos) Bottle
COL_BOTTLE_WHITE = (0.955, 0.962, 0.968)  # Crisp milk-white molded HDPE plastic
COL_BOTTLE_DUST  = (0.760, 0.895, 0.975)  # Gentle pastel sky-blue talcum dusting near shoulders
COL_CAP_SKY      = (0.240, 0.620, 0.940)  # Classic pastel baby-powder sky-blue cap
COL_CAP_SKY_HI   = (0.560, 0.820, 0.990)  # Highlighted scalloped flute ridge on cap
COL_CAP_DIMPLE   = (0.085, 0.300, 0.560)  # Deep shaded sifter hole dimple inside cap top
COL_LABEL_SKY    = (0.280, 0.660, 0.955)  # Retro pastel baby-blue label field
COL_LABEL_DEEP   = (0.095, 0.390, 0.760)  # Classic retro banner stripe accent
COL_LABEL_CREAM  = (0.985, 0.970, 0.915)  # Soft warm cream cloud & border trim
COL_LABEL_GOLD   = (0.970, 0.720, 0.140)  # Cheerful nostalgic gold pinstripe & ribbon dot

# Billowing 3-Tone Pulbo Talcum Cloud Palette (Directly matches KALYEAH/PulboToonSmokeURP.shader!)
COL_PULBO_LIT    = (1.000, 0.985, 0.935)  # _LitColor: sunlit warm cream-white powder
COL_PULBO_MID    = (0.875, 0.935, 0.995)  # _MidColor: crisp pastel talcum midtone
COL_PULBO_SHADOW = (0.435, 0.635, 0.885)  # _ShadowColor: richer soft baby-blue periwinkle underside (AgX calibrated!)
COL_PULBO_RIM    = (1.000, 0.975, 0.875)  # _RimGlowColor: airy sunlit mist halo

# Natural Sunlit-BRANCH Street VFX Accents
COL_TALCUM_CORE  = (0.985, 0.995, 1.000)  # Pure powdery talcum white chalk core
COL_TALCUM_SKY   = (0.120, 0.540, 0.940)  # Crisp baby-blue perimeter edge (pops on concrete!)
COL_MIST_VEIL    = (0.680, 0.865, 0.985)  # Ground-hugging talcum drift mist

COL_CRIMSON_CORE = (1.000, 0.720, 0.140)  # Sunlit golden-hemp & warm marigold shock core
COL_CRIMSON_EDGE = (0.860, 0.045, 0.075)  # Bold cherry/crimson street-chalk outer ring!
COL_BREEZE_GOLD  = (0.990, 0.780, 0.280)  # Warm golden-cream kinetic tug/bounce breeze
COL_BREEZE_CORAL = (0.940, 0.190, 0.160)  # Lively cherry-coral bounce-wave accent
COL_DUST_BOT     = (0.580, 0.435, 0.280)  # Warm sunlit Manila concrete dust shadow base
COL_DUST_TOP     = (0.980, 0.915, 0.790)  # Plush warm sunlit street-dust billow crest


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


def _abaca_strand_vcol(phase_rad, u_frac, is_whipped=False):
    """Rich fibrous 3-strand Filipino Manila hemp shading: deep strand grooves + warm sunlit ridges!"""
    if is_whipped:
        tw = 0.5 + 0.5 * math.sin(u_frac * 240.0)
        return (*lerp_rgb(COL_ABACA_GROOVE, COL_ABACA_WHIP, 0.45 + 0.55 * tw), 1.0)
    # 3-strand groove vs ridge modulation: cos(3*phase) in [-1..+1]
    ridge = 0.5 + 0.5 * math.cos(3.0 * phase_rad)
    # Fine helical twine micro-fiber striation running obliquely across each strand!
    fiber = 0.5 + 0.5 * math.sin(phase_rad * 15.0 + u_frac * 95.0)
    if ridge < 0.36:
        rgb = lerp_rgb(COL_ABACA_GROOVE, COL_ABACA_MID, ridge / 0.36)
    else:
        rgb = lerp_rgb(COL_ABACA_MID, COL_ABACA_GOLD, (ridge - 0.36) / 0.64)
    rgb = lerp_rgb(rgb, COL_ABACA_GOLD, 0.16 * fiber * ridge)
    return (*rgb, 1.0)


def add_twisted_abaca_tube(bm, uv_layer, col_layer, pts, base_r_fn, n_sides=18,
                           n_twists=22.0, twist_amp=0.145, mat_idx=0, closed=False,
                           ref_up=Vector((0.0, 0.0, 1.0)), whip_ends=True):
    """
    Build a 100% watertight sculpted 3-strand braided abaca / Manila hemp rope tube (open with dome
    whipped ends OR closed cyclic loop). Uses smooth 3-lobe helical modulation so the braided hemp
    silhouette reads unmistakably with ZERO inter-strand self-intersections!
    """
    frames = compute_frames_from_pts(pts, ref_up=ref_up, closed=closed)
    n = len(frames)

    # For closed loops, remove parallel-transport holonomy twist mismatch smoothly so u=1 meets u=0 cleanly!
    holonomy = 0.0
    if closed and n >= 3:
        t0 = (pts[1] - pts[-1]).normalized()
        s0, n0 = frames[0][1], frames[0][2]
        sl, nl = frames[-1][1], frames[-1][2]
        sl_proj = (sl - t0 * sl.dot(t0))
        if sl_proj.length > 1e-6:
            sl_proj.normalize()
            holonomy = math.atan2(sl_proj.dot(n0), sl_proj.dot(s0))

    rings = []
    for idx, (pos, sd, nm, u) in enumerate(frames):
        if closed and abs(holonomy) > 1e-6:
            corr = -holonomy * u
            cc, ss = math.cos(corr), math.sin(corr)
            sd_use = (sd * cc + nm * ss).normalized()
            nm_use = (-sd * ss + nm * cc).normalized()
        else:
            sd_use, nm_use = sd, nm

        r_base = base_r_fn(u)
        # Integer twist count for closed loops guarantees exact seamless 3-strand join at u=0 / u=1!
        twist_turns = round(n_twists) if closed else n_twists
        twist_angle = twist_turns * 2.0 * math.pi * u
        is_whip = (not closed) and whip_ends and (u < 0.028 or u > 0.972)
        amp_loc = (twist_amp * 0.25) if is_whip else twist_amp

        ring_v = []
        ring_c = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            phase = th - twist_angle
            r_mod = r_base * (1.0 + amp_loc * math.cos(3.0 * phase))
            pt = pos + sd_use * (math.cos(th) * r_mod) + nm_use * (math.sin(th) * r_mod)
            ring_v.append(bm.verts.new(pt))
            ring_c.append(_abaca_strand_vcol(phase, u, is_whipped=is_whip))
        rings.append((ring_v, ring_c, u))

    n_seg = n if closed else (n - 1)
    for ri in range(n_seg):
        rn = (ri + 1) % n
        ra, ca, ua = rings[ri]
        rb, cb, ub = rings[rn]
        ub_uv = 1.0 if (closed and rn == 0) else ub
        va_uv = lerp(0.03, 0.97, ua) if not closed else ua
        vb_uv = lerp(0.03, 0.97, ub_uv) if not closed else ub_uv
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(s0, va_uv), (s1, va_uv), (s1, vb_uv), (s0, vb_uv)],
                vcol=[ca[k], ca[kn], cb[kn], cb[k]],
                smooth=True, mat_idx=mat_idx,
            )

    if not closed:
        # Smooth whipped hemp dome caps at both open rope ends
        p0 = frames[0][0]
        t0 = (pts[1] - pts[0]).normalized()
        v_cap0 = bm.verts.new(p0 - t0 * (base_r_fn(0.0) * 0.45))
        vc0 = (*COL_ABACA_WHIP, 1.0)
        r0, c0, _ = rings[0]
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            f = bm.faces.new((v_cap0, r0[kn], r0[k]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(0.5 * (s0 + s1), 0.0), (s1, 0.03), (s0, 0.03)],
                vcol=[vc0, c0[kn], c0[k]], smooth=True, mat_idx=mat_idx,
            )

        pl = frames[-1][0]
        tl = (pts[-1] - pts[-2]).normalized()
        v_cap1 = bm.verts.new(pl + tl * (base_r_fn(1.0) * 0.45))
        vc1 = (*COL_ABACA_WHIP, 1.0)
        rl, cl, _ = rings[-1]
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            f = bm.faces.new((rl[k], rl[kn], v_cap1))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(s0, 0.97), (s1, 0.97), (0.5 * (s0 + s1), 1.0)],
                vcol=[cl[k], cl[kn], vc1], smooth=True, mat_idx=mat_idx,
            )


def add_closed_loop_torus(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=10,
                          mat_idx=0, vcol_fn=None, ref_up=Vector((0.0, 0.0, 1.0)),
                          shape_exp=1.0, smooth=True):
    """Build a 100% watertight genus-1 closed tubular loop along cyclic 3D curve `pts`."""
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
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(s0, ua), (s1, ua), (s1, ub_uv), (s0, ub_uv)],
                vcol=vc, smooth=smooth, mat_idx=mat_idx,
            )


def add_closed_elliptical_tube(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=10,
                               mat_idx=0, vcol_fn=None, cap_scale=0.55,
                               ref_up=Vector((0.0, 0.0, 1.0)), shape_exp=1.0, smooth=True):
    """Build a 100% watertight smooth closed elliptical/ribbon tube along 3D curve `pts` with dome caps."""
    frames = compute_frames_from_pts(pts, ref_up=ref_up, closed=False)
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

    p0 = frames[0][0]
    t0 = (pts[1] - pts[0]).normalized()
    cap_d0 = min(rx_list[0], ry_list[0]) * cap_scale + 0.0005
    v_cap0 = bm.verts.new(p0 - t0 * cap_d0)
    r0 = rings[0][0]
    vc0 = vcol_fn(0.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((v_cap0, r0[kn], r0[k]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5 * (s0 + s1), 0.0), (s1, 0.04), (s0, 0.04)],
            vcol=vc0, smooth=smooth, mat_idx=mat_idx,
        )

    for ri in range(len(rings) - 1):
        ra, ua = rings[ri]
        rb, ub = rings[ri + 1]
        um = 0.5 * (ua + ub)
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            vc = vcol_fn(um, 0.5 * (s0 + s1)) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(s0, lerp(0.04, 0.96, ua)), (s1, lerp(0.04, 0.96, ua)),
                 (s1, lerp(0.04, 0.96, ub)), (s0, lerp(0.04, 0.96, ub))],
                vcol=vc, smooth=smooth, mat_idx=mat_idx,
            )

    pl = frames[-1][0]
    tl = (pts[-1] - pts[-2]).normalized()
    cap_d1 = min(rx_list[-1], ry_list[-1]) * cap_scale + 0.0005
    v_cap1 = bm.verts.new(pl + tl * cap_d1)
    rl = rings[-1][0]
    vc1 = vcol_fn(1.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((rl[k], rl[kn], v_cap1))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(s0, 0.96), (s1, 0.96), (0.5 * (s0 + s1), 1.0)],
            vcol=vc1, smooth=smooth, mat_idx=mat_idx,
        )


def add_cupped_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                      vcol_fn=None, mat_idx=0, closed=False):
    """Silky 3-vert-wide (2 cross-quads) gently cupped ribbon with clean UV0 [0..1] and per-station Col."""
    rings = []
    for (pos, w_dir, n_dir, u), w, cup in zip(spine_frames, widths, cup_depths):
        hw = max(0.008, w * 0.5)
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
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, v_lo), (u1_uv, v_lo), (u1_uv, v_hi), (u0, v_hi)],
                vcol=[vc_a, vc_b, vc_b, vc_a], smooth=True, mat_idx=mat_idx,
            )


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.11, z=0.018,
                         wobble_amp=0.011, seed=1.0, mat_idx=0, vcol=(1, 1, 1, 1),
                         taper_ends=True, alpha_fade_ends=True):
    """Organically hand-wobbled powdery Filipino street-chalk (tisa / pulbos) ground ribbon stroke."""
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
        press = 0.90 + 0.14 * math.sin(i * 0.82 + seed * 4.3)
        end_taper = (0.50 + 0.50 * (math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.35)) if taper_ends else 1.0
        hw = max(0.008, width * 0.5 * press * end_taper)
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
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)],
            vcol=[va, vb, vb, va], smooth=True, mat_idx=mat_idx,
        )


def add_organic_cloud_puff(bm, uv_layer, col_layer, center, radii, rot_euler,
                           lobe_amp=0.12, seed=1.0, n_rad=14, n_rings=6,
                           mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None,
                           uv_v_range=(0.0, 1.0), flatten_bottom_z=None):
    """Soft organic rounded multi-lobe dust/powder cloud puff (ZERO sharp spikes!)."""
    if vcol_top is None:
        vcol_top = vcol_bot
    rm = rot_euler.to_matrix()
    rx, ry, rz = radii
    uv_lo, uv_hi = uv_v_range

    def displaced_pt(nx, ny, nz):
        ang = math.atan2(ny, nx)
        mod = 1.0 + lobe_amp * (
            0.55 * math.sin(ang * 3.0 + seed * 2.1 + nz * 2.2) +
            0.30 * math.cos(ang * 2.0 - seed * 1.6 + nz * 3.0) +
            0.15 * math.sin(ang * 5.0 + seed * 0.9)
        )
        local = Vector((nx * rx * mod, ny * ry * mod, nz * rz * mod))
        pt = center + (rm @ local)
        if flatten_bottom_z is not None and pt.z < flatten_bottom_z:
            pt.z = flatten_bottom_z
        return pt

    def grad_col(v_uv):
        t = clamp(v_uv, 0.0, 1.0)
        return tuple(lerp(vcol_bot[c], vcol_top[c], t) for c in range(4))

    v_bot = bm.verts.new(displaced_pt(0.0, 0.0, -1.0))
    v_top = bm.verts.new(displaced_pt(0.0, 0.0,  1.0))

    rings = []
    for ri in range(n_rings):
        v_frac = (ri + 1.0) / float(n_rings + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_frac)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            ring.append(bm.verts.new(displaced_pt(cp * math.cos(th), cp * math.sin(th), sp)))
        rings.append((ring, v_frac, lerp(uv_lo, uv_hi, v_frac)))

    r0, vf0, v0 = rings[0]
    vc_bot = grad_col(0.0)
    vc_r0  = grad_col(vf0)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5 * (u0 + u1), uv_lo), (u1, v0), (u0, v0)],
            vcol=[vc_bot, vc_r0, vc_r0], smooth=True, mat_idx=mat_idx,
        )

    for ri in range(len(rings) - 1):
        ra, vfa, va = rings[ri]
        rb, vfb, vb = rings[ri + 1]
        vc_a = grad_col(vfa)
        vc_b = grad_col(vfb)
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                vcol=[vc_a, vc_a, vc_b, vc_b], smooth=True, mat_idx=mat_idx,
            )

    rl, vfl, vl = rings[-1]
    vc_rl  = grad_col(vfl)
    vc_top = grad_col(1.0)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(u0, vl), (u1, vl), (0.5 * (u0 + u1), uv_hi)],
            vcol=[vc_rl, vc_rl, vc_top], smooth=True, mat_idx=mat_idx,
        )


def add_filled_radial_disc(bm, uv_layer, col_layer, center_3d, r_out, rot_mat=None,
                           n_seg=36, n_rings=5, mat_idx=0, vcol_fn=None, polar_uv=False):
    """Seamless filled circular disc (ZERO center hole!) in local XY plane."""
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


def _add_cubesphere_mesh(bm, uv_layer, col_layer, n_div, pos_fn, vcol_fn, mat_idx=0):
    """
    Build a 100% watertight, 100%-quad, ZERO-pole-pinch subdivided cube-sphere mapped through
    `pos_fn(unit_dir)` and `vcol_fn(unit_dir, world_pos)` with a clean 3x2 UV0 atlas in [0..1].
    """
    # Cube face definitions: (normal_axis, u_axis, v_axis, atlas_col, atlas_row)
    face_specs = [
        (Vector(( 1, 0, 0)), Vector((0,  1, 0)), Vector((0, 0,  1)), 0, 0),  # +X
        (Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0,  1)), 1, 0),  # -X
        (Vector(( 0, 1, 0)), Vector((-1, 0, 0)), Vector((0, 0,  1)), 2, 0),  # +Y
        (Vector(( 0,-1, 0)), Vector(( 1, 0, 0)), Vector((0, 0,  1)), 0, 1),  # -Y
        (Vector(( 0, 0, 1)), Vector(( 1, 0, 0)), Vector((0, 1,  0)), 1, 1),  # +Z
        (Vector(( 0, 0,-1)), Vector(( 1, 0, 0)), Vector((0,-1,  0)), 2, 1),  # -Z
    ]

    # Cache shared vertices across cube edges using exact quantized integer cube coordinates!
    vert_cache = {}
    col_cache = {}

    def get_vert_and_col(ix, iy, iz):
        key = (ix, iy, iz)
        if key not in vert_cache:
            # Spherified cube projection (more uniform quad areas than raw normalize!)
            fx = ix / float(n_div)
            fy = iy / float(n_div)
            fz = iz / float(n_div)
            fx2, fy2, fz2 = fx * fx, fy * fy, fz * fz
            sx = fx * math.sqrt(max(0.0, 1.0 - fy2 * 0.5 - fz2 * 0.5 + (fy2 * fz2) / 3.0))
            sy = fy * math.sqrt(max(0.0, 1.0 - fz2 * 0.5 - fx2 * 0.5 + (fz2 * fx2) / 3.0))
            sz = fz * math.sqrt(max(0.0, 1.0 - fx2 * 0.5 - fy2 * 0.5 + (fx2 * fy2) / 3.0))
            u_dir = Vector((sx, sy, sz)).normalized()
            pos = pos_fn(u_dir)
            vert_cache[key] = bm.verts.new(pos)
            col_cache[key] = vcol_fn(u_dir, pos)
        return vert_cache[key], col_cache[key]

    u_cell = 1.0 / 3.0
    v_cell = 1.0 / 2.0
    pad_uv = 0.008

    for n_ax, u_ax, v_ax, acol, arow in face_specs:
        grid_v = []
        grid_c = []
        for iu in range(n_div + 1):
            su = -n_div + 2 * iu
            row_v, row_c = [], []
            for iv in range(n_div + 1):
                sv = -n_div + 2 * iv
                p_int = n_ax * n_div + u_ax * su + v_ax * sv
                v_bm, vc = get_vert_and_col(int(round(p_int.x)), int(round(p_int.y)), int(round(p_int.z)))
                row_v.append(v_bm)
                row_c.append(vc)
            grid_v.append(row_v)
            grid_c.append(row_c)

        for iu in range(n_div):
            fu0 = acol * u_cell + lerp(pad_uv, u_cell - pad_uv, iu / float(n_div))
            fu1 = acol * u_cell + lerp(pad_uv, u_cell - pad_uv, (iu + 1) / float(n_div))
            for iv in range(n_div):
                fv0 = arow * v_cell + lerp(pad_uv, v_cell - pad_uv, iv / float(n_div))
                fv1 = arow * v_cell + lerp(pad_uv, v_cell - pad_uv, (iv + 1) / float(n_div))
                f = bm.faces.new((
                    grid_v[iu][iv],
                    grid_v[iu + 1][iv],
                    grid_v[iu + 1][iv + 1],
                    grid_v[iu][iv + 1],
                ))
                _set_face_uv_col(
                    f, uv_layer, col_layer,
                    [(fu0, fv0), (fu1, fv0), (fu1, fv1), (fu0, fv1)],
                    vcol=[grid_c[iu][iv], grid_c[iu + 1][iv], grid_c[iu + 1][iv + 1], grid_c[iu][iv + 1]],
                    smooth=True, mat_idx=mat_idx,
                )


# ---------------------------------------------------------------------------
# HERO PROP 1: SM_Prop_LubidRopeCoil (3-Strand Braided Abaca Rope + Red Tie!)
# ---------------------------------------------------------------------------
def build_lubid_rope_coil_mesh(name="ME_SM_Prop_LubidRopeCoil"):
    """
    Authentic thick 3-strand braided Filipino abaca / Manila hemp Hilahang Lubid rope coil:
      - Dimensions: ~0.240m diameter x ~0.088m tall, centered cleanly at (0,0,0).
      - Material slots:
          0: AbacaRope     (3 sturdy overlapping terraced helical loops of sculpted 3-strand hemp!)
          1: LubidRedCloth (iconic bright red Filipino tug-of-war center cloth cinch band + knot + tails!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Three Sturdy Overlapping Helical Loops of Sculpted 3-Strand Abaca Rope (mat_idx=0 AbacaRope)
    #    Terraced conical-helical coil: R sweeps 109.0mm (bottom) -> 60.0mm (top) over 2.92 turns,
    #    Z rises -28.0mm -> +28.0mm! Center-to-center spacing per turn = sqrt(16.8^2 + 19.2^2) = 25.5mm
    #    vs max rope diameter 21.5mm -> >=4.0mm guaranteed clearance everywhere (ZERO selfhit!)
    n_pts = 210
    n_turns = 2.92
    pts_rope = []
    for i in range(n_pts):
        u = i / float(n_pts - 1)
        th = -0.35 + u * n_turns * 2.0 * math.pi
        rr = lerp(109.0 * MM, 60.0 * MM, u)
        zz = lerp(-28.0 * MM, 28.0 * MM, u)
        pts_rope.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))

    add_twisted_abaca_tube(
        bm, uv_layer, col_layer, pts_rope,
        base_r_fn=lambda u: COIL_ROPE_R * (0.94 + 0.06 * math.sin(u * math.pi)),
        n_sides=16, n_twists=28.0, twist_amp=0.145,
        mat_idx=0, closed=False, ref_up=Vector((0.0, 0.0, 1.0)), whip_ends=True,
    )

    # 2. Iconic Bright Red Filipino Tug-of-War Center Cloth Tie Band + Knot + Tails (mat_idx=1 LubidRedCloth)
    #    Cinched cleanly around the 3-loop bundle at angle = 0 (+X side, Y = 0)!
    #    At angle=0, the 3 rope passes sit cleanly along the diagonal from (108.0, -26.8) to (61.2, +26.8).
    #    Midpoint: (X=84.6mm, Z=0.0mm), tilted along diagonal (-46.8, +53.6) -> half-span = 35.5mm!
    bundle_ctr = Vector((84.6 * MM, 0.0, 0.0))
    e_along = Vector((-46.8, 0.0, 53.6)).normalized()
    e_perp  = Vector(( 53.6, 0.0, 46.8)).normalized()

    # Stadium/oval closed cloth wrap around all 3 rope turns with snug >=1.8mm clearance!
    # NOTE on add_closed_loop_torus frame with ref_up=(0,1,0):
    #   sd = t x (0,1,0) lies radially IN the XZ plane -> rx = cloth radial thickness (2.0mm)!
    #   nm = sd x t lies along Y -> ry = cloth ribbon half-width along Y (15.0mm)!
    n_wrap = 36
    w_pts, w_rx, w_ry = [], [], []
    for i in range(n_wrap):
        ph = (i / float(n_wrap)) * 2.0 * math.pi
        ca, sa = math.cos(ph), math.sin(ph)
        sx = math.copysign(abs(ca) ** 0.80, ca) * (15.6 * MM)
        sz = math.copysign(abs(sa) ** 0.82, sa) * (49.2 * MM)
        p_w = bundle_ctr + e_perp * sx + e_along * sz
        w_pts.append(p_w)
        w_rx.append(2.0 * MM)    # Crisp cloth radial thickness in XZ plane (snug around rope!)
        w_ry.append(15.0 * MM)   # Bold 30mm wide red cloth cinch band along Y!

    def red_cloth_vcol(u, s):
        fold = 0.5 + 0.5 * math.sin(u * 2.0 * math.pi * 4.0 + s * 6.0)
        edge = smoothstep(0.15, 0.5, abs(s - 0.5))
        rgb = lerp_rgb(COL_LUBID_RED_DK, COL_LUBID_RED, 0.35 + 0.65 * fold)
        rgb = lerp_rgb(rgb, COL_LUBID_RED_HI, 0.25 * edge)
        return (*rgb, 1.0)

    add_closed_loop_torus(
        bm, uv_layer, col_layer, w_pts, w_rx, w_ry, n_sides=10,
        mat_idx=1, vcol_fn=red_cloth_vcol,
        ref_up=Vector((0.0, 1.0, 0.0)), shape_exp=0.72, smooth=True,
    )

    # 2b. Plump Tied Red Cloth Knot seated SNUGLY onto the outer cloth band (only 1.2mm shadow tuck!)
    #     Outer band surface at ph=0 is bundle_ctr + e_perp * (15.6 + 2.0) = 17.6mm.
    #     Knot center at 23.0mm with r_perp=4.2mm -> inner face at 18.8mm (1.2mm tight tuck -> ZERO visible gap!)
    knot_ctr = bundle_ctr + e_perp * (23.0 * MM)
    knot_pts = [
        knot_ctr + Vector((0.0, -6.5 * MM, -2.5 * MM)),
        knot_ctr + Vector((1.0 * MM,  0.0,  0.0)),
        knot_ctr + Vector((0.0,  6.5 * MM,  2.5 * MM)),
    ]
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, knot_pts,
        [6.4 * MM, 8.2 * MM, 6.4 * MM],
        [3.8 * MM, 4.2 * MM, 3.8 * MM],
        n_sides=10, mat_idx=1, vcol_fn=red_cloth_vcol,
        cap_scale=0.45, ref_up=e_perp, shape_exp=0.80, smooth=True,
    )

    # 2c. Two Graceful Flowing Red Cloth Tie Tails emerging snugly right out of the knot!
    for sign_y in (-1.0, 1.0):
        t_base = knot_ctr + e_perp * (4.6 * MM) + Vector((0.8 * MM, sign_y * 10.6 * MM, sign_y * 1.4 * MM))
        t_pts = [
            t_base,
            t_base + Vector(( 1.5 * MM, sign_y * 14.5 * MM, -6.2 * MM + sign_y * 2.5 * MM)),
            t_base + Vector((-4.2 * MM, sign_y * 27.5 * MM, -13.5 * MM + sign_y * 1.5 * MM)),
            t_base + Vector((-10.5 * MM, sign_y * 39.0 * MM, -18.5 * MM)),
        ]
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, t_pts,
            [6.2 * MM, 9.2 * MM, 11.4 * MM, 7.6 * MM],
            [1.6 * MM, 1.5 * MM,  1.4 * MM, 1.1 * MM],
            n_sides=8, mat_idx=1, vcol_fn=red_cloth_vcol,
            cap_scale=0.40, ref_up=Vector((1.0, 0.0, 0.0)), shape_exp=0.62, smooth=True,
        )

    # Keep exact coil diameter ~0.240m & height ~0.088m centered around (0,0,0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_LubidHookEnd (Flying Lasso Grab Loop + Knot + Ribbons!)
# ---------------------------------------------------------------------------
def build_lubid_hook_end_mesh(name="ME_SM_Prop_LubidHookEnd"):
    """
    Flying lasso-knot grab head of Domeng's 15m Hilahang Lubid tug-of-war hook:
      - Dimensions: ~0.160m long along +Y x ~0.130m wide along X x ~0.075m tall along Z,
        centered cleanly at (0,0,0), facing strictly +Y!
      - Material slots:
          0: AbacaRope     (chunky 3-strand braided teardrop lasso grab loop + woven monkey-fist
                            stopper knot + rear whipped rope tail stub!)
          1: LubidRedCloth (cinched crimson collar band + 2 fluttering Hilahang Lubid cloth ribbons!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Chunky 3-Strand Braided Teardrop Lasso Grab Loop pointing strictly along +Y (mat_idx=0)
    #    Rear arc edge sits at Y = -3.0mm (outer edge Y = -13.6mm); front nose reaches EXACT Y = +80.0mm!
    #    Loop spans X in [-52mm, +52mm], Z slightly cupped organically!
    n_lp = 64
    loop_pts = []
    for i in range(n_lp):
        th = (i / float(n_lp)) * 2.0 * math.pi  # th=0 -> front nose (+Y), th=pi -> rear throat (-Y)
        # Teardrop oval: wider & rounder forward, pinched cleanly toward rear knot throat!
        fwd = 0.5 + 0.5 * math.cos(th)          # 1 at nose, 0 at throat
        x_w = (26.0 + 17.5 * (fwd ** 0.65)) * MM
        xx = math.sin(th) * x_w
        yy = lerp(-3.0 * MM, 69.2 * MM, fwd)
        zz = 4.2 * MM * math.sin(2.0 * th)
        loop_pts.append(Vector((xx, yy, zz)))

    add_twisted_abaca_tube(
        bm, uv_layer, col_layer, loop_pts,
        base_r_fn=lambda u: 9.4 * MM,
        n_sides=16, n_twists=12.0, twist_amp=0.145,
        mat_idx=0, closed=True, ref_up=Vector((0.0, 0.0, 1.0)), whip_ends=False,
    )

    # 2. Chunky Sculpted Woven Monkey-Fist Stopper Knot behind Lasso Loop (mat_idx=0 AbacaRope)
    #    Centered at (0, -40.5mm, 0), radii rx=26.5mm, ry=23.5mm, rz=35.5mm!
    #    Check clearance to lasso loop rear surface (Y_min ~ -3.0 - 10.8 = -13.8mm):
    #    Monkey-fist front Y_max = -40.5 + 23.5 * 1.05 = -15.8mm -> >=2.0mm clean non-intersecting tuck!
    #    Peaks cleanly at Z = +/-37.2mm (total height ~0.075m!)
    mf_ctr = Vector((0.0, -40.5 * MM, 0.0))

    def monkey_fist_pos(u_dir):
        # Authentic 3-axis woven monkey-fist cord ridges (3 parallel turns per axis!)
        rx, ry, rz = 26.2 * MM, 22.8 * MM, 34.8 * MM
        # Smooth cube-dominant tri-axial cord pattern (looks genuinely braided like a maritime monkey-fist!)
        ax = abs(u_dir.x); ay = abs(u_dir.y); az = abs(u_dir.z)
        if ax >= ay and ax >= az:
            cord_wave = math.cos(u_dir.y * 12.5) * 0.55 + math.cos(u_dir.z * 11.0) * 0.45
        elif ay >= ax and ay >= az:
            cord_wave = math.cos(u_dir.x * 12.5) * 0.55 + math.cos(u_dir.z * 11.0) * 0.45
        else:
            cord_wave = math.cos(u_dir.x * 12.5) * 0.55 + math.cos(u_dir.y * 12.5) * 0.45
        # Smooth cross-axis blend so transitions stay silky with zero creases
        blend_wave = (
            math.cos(u_dir.x * 13.0) * (1.0 - ax * 0.65) +
            math.cos(u_dir.y * 13.0) * (1.0 - ay * 0.65) +
            math.cos(u_dir.z * 12.0) * (1.0 - az * 0.65)
        ) / 2.2
        mod = 1.0 + 0.068 * (0.55 * blend_wave + 0.45 * cord_wave)
        return mf_ctr + Vector((u_dir.x * rx * mod, u_dir.y * ry * mod, u_dir.z * rz * mod))

    def monkey_fist_vcol(u_dir, pos):
        w = 0.5 + 0.5 * (
            math.cos(u_dir.x * 13.0) * (1.0 - abs(u_dir.x) * 0.65) +
            math.cos(u_dir.y * 13.0) * (1.0 - abs(u_dir.y) * 0.65) +
            math.cos(u_dir.z * 12.0) * (1.0 - abs(u_dir.z) * 0.65)
        ) / 2.2
        fib = 0.5 + 0.5 * math.sin((u_dir.x + u_dir.y + u_dir.z) * 34.0)
        if w < 0.40:
            rgb = lerp_rgb(COL_ABACA_GROOVE, COL_ABACA_MID, w / 0.40)
        else:
            rgb = lerp_rgb(COL_ABACA_MID, COL_ABACA_GOLD, (w - 0.40) / 0.60)
        rgb = lerp_rgb(rgb, COL_ABACA_GOLD, 0.14 * fib * w)
        return (*rgb, 1.0)

    _add_cubesphere_mesh(
        bm, uv_layer, col_layer, n_div=10,
        pos_fn=monkey_fist_pos, vcol_fn=monkey_fist_vcol, mat_idx=0,
    )

    # 3. Rear Whipped Hemp Rope Tail Stub extending back to EXACT Y = -80.0mm (mat_idx=0)
    #    Front cap sticks forward +4.1mm -> start at Y = -69.8mm (cap at -65.7mm >= 1.3mm behind monkey-fist!)
    tail_pts = [Vector((0.0, lerp(-69.8 * MM, -76.2 * MM, i / 7.0), 0.0)) for i in range(8)]
    add_twisted_abaca_tube(
        bm, uv_layer, col_layer, tail_pts,
        base_r_fn=lambda u: lerp(9.0 * MM, 8.4 * MM, u),
        n_sides=14, n_twists=1.2, twist_amp=0.09,
        mat_idx=0, closed=False, ref_up=Vector((0.0, 0.0, 1.0)), whip_ends=True,
    )

    # 4. Iconic Crimson-Red Hilahang Lubid Cloth Band + 2 Lush Fluttering Ribbon Tails (mat_idx=1)
    #    4a. Snug crimson collar band hugging the monkey-fist front waist at Y = -22.2mm!
    #        Monkey-fist XZ cross-section at Y=-22.2mm is rx<=17.8mm, rz<=23.5mm -> band center at
    #        rx=20.6mm, rz=26.2mm with radial thickness 1.8mm (inner 18.8 x 24.4 -> ultra-snug 1.0mm tuck!)
    def red_ribbon_vcol(u, s):
        shimmer = 0.5 + 0.5 * math.sin(u * 14.0 + s * 5.0)
        rgb = lerp_rgb(COL_LUBID_RED_DK, COL_LUBID_RED, 0.35 + 0.65 * shimmer)
        rgb = lerp_rgb(rgb, COL_LUBID_RED_HI, 0.30 * u)
        return (*rgb, 1.0)

    n_cb = 32
    cb_pts, cb_rx, cb_ry = [], [], []
    for i in range(n_cb):
        th = (i / float(n_cb)) * 2.0 * math.pi
        # Sits snugly in throat valley Y=-18.8mm (span -15.6..-22.0mm): clears loop (-13.8mm) & knot!
        cb_pts.append(Vector((math.cos(th) * 20.6 * MM, -18.8 * MM, math.sin(th) * 26.8 * MM)))
        cb_rx.append(1.8 * MM)   # Radial cloth thickness in XZ (snug around throat!)
        cb_ry.append(3.2 * MM)   # Crisp 6.4mm wide cinched cloth band along Y!
    add_closed_loop_torus(
        bm, uv_layer, col_layer, cb_pts, cb_rx, cb_ry, n_sides=10,
        mat_idx=1, vcol_fn=red_ribbon_vcol,
        ref_up=Vector((0.0, 1.0, 0.0)), shape_exp=0.72, smooth=True,
    )

    #    4b. Two Lush Dynamic Fluttering Crimson-Red Hilahang Lubid Cloth Ribbon Tails sweeping
    #        gracefully outward to X = +/-63mm (~0.128m total width!) and fluttering back!
    #        NOTE: with ref_up=(0,0,1), sd lies sideways in XY -> rx=1.7mm (thin cloth thickness!),
    #        and nm lies along Z -> ry=11..14mm (WIDE lush vertical cloth banner ribbon!)
    for sign_x in (-1.0, 1.0):
        rib_pts = [
            Vector((sign_x * 24.8 * MM, -20.5 * MM,  2.5 * MM * sign_x + 2.0 * MM)),
            Vector((sign_x * 38.0 * MM, -37.5 * MM,  8.0 * MM * sign_x + 4.5 * MM)),
            Vector((sign_x * 49.0 * MM, -53.0 * MM,  1.0 * MM * sign_x + 6.0 * MM)),
            Vector((sign_x * 57.5 * MM, -67.5 * MM, -4.5 * MM * sign_x + 3.0 * MM)),
            Vector((sign_x * 61.5 * MM, -77.5 * MM, -2.0 * MM * sign_x + 1.5 * MM)),
        ]
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, rib_pts,
            [1.7 * MM,  1.6 * MM,  1.5 * MM,  1.4 * MM, 1.2 * MM],  # Crisp fabric thickness (ZERO knot clip!)
            [6.8 * MM, 11.0 * MM, 13.5 * MM, 12.2 * MM, 7.6 * MM],  # Wide lush fluttering banner ribbon!
            n_sides=8, mat_idx=1, vcol_fn=red_ribbon_vcol,
            cap_scale=0.40, ref_up=Vector((0.0, 0.0, 1.0)), shape_exp=0.60, smooth=True,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_DomengPulbosBottle (Iconic Retro Baby-Powder Bottle!)
# ---------------------------------------------------------------------------
def _pulbos_label_vcol(th, z_m):
    """
    Cheerful retro Filipino childhood baby-powder wrap-around label art in Col vertex colors!
    Pastel sky-blue background + soft cream cloud emblem on front (-Y) & back (+Y) +
    crisp white & sunlit-gold top/bottom nostalgic ribbon trim bands!
    """
    v_lbl = clamp((z_m - 44.0 * MM) / (116.0 * MM), 0.0, 1.0)  # 0 at bottom of label -> 1 at top

    # Base pastel baby-powder sky-blue label field with soft vertical sheen
    rgb = lerp_rgb(COL_LABEL_SKY, (0.44, 0.77, 0.99), 0.38 * math.sin(v_lbl * math.pi))

    # Crisp retro cream-white, sunlit-gold & royal baby-blue border ribbon bands at top & bottom!
    if v_lbl < 0.075 or v_lbl > 0.925:
        rgb = COL_LABEL_CREAM
    elif (0.075 <= v_lbl < 0.125) or (0.875 < v_lbl <= 0.925):
        rgb = COL_LABEL_GOLD
    elif (0.125 <= v_lbl < 0.165) or (0.835 < v_lbl <= 0.875):
        rgb = COL_LABEL_DEEP

    # Silky retro oval cloud medallion + puffy 5-puff cream cloud emblem on BOTH front (-Y) & back (+Y)!
    sin_t = math.sin(th)
    cos_t = math.cos(th)
    if abs(sin_t) > 0.38:
        ex = cos_t / 0.82
        ez = (v_lbl - 0.54) / 0.25
        # Soft retro pastel baby-blue outer oval badge halo
        d_oval = math.hypot(ex * 0.92, (v_lbl - 0.50) / 0.30)
        oval_rim = smoothstep(1.02, 0.88, d_oval) * smoothstep(0.76, 0.88, d_oval)
        rgb = lerp_rgb(rgb, COL_LABEL_CREAM, oval_rim * 0.55)

        # 5-circle silky fluffy cloud silhouette (anti-aliased smoothly across 28 high-res label rings!)
        d_cloud = min(
            math.hypot(ex,        ez - 0.16) / 0.44,
            math.hypot(ex - 0.33, ez + 0.04) / 0.34,
            math.hypot(ex + 0.33, ez + 0.04) / 0.34,
            math.hypot(ex - 0.18, ez + 0.14) / 0.32,
            math.hypot(ex + 0.18, ez + 0.14) / 0.32,
        )
        if ez < -0.26:
            d_cloud = max(d_cloud, 1.0 + (-0.26 - ez) * 3.5)
        # Subtle deep sky-blue shadow outline hugging the cloud bottom edge!
        cloud_out = smoothstep(1.16, 0.94, d_cloud)
        rgb = lerp_rgb(rgb, COL_LABEL_DEEP, cloud_out * 0.55)
        cloud_mask = smoothstep(1.00, 0.80, d_cloud)
        rgb = lerp_rgb(rgb, COL_LABEL_CREAM, cloud_mask)

        # Cheerful gently curved sunlit-gold ribbon smile bar right beneath the cloud!
        rib_y = 0.285 + 0.025 * (ex * ex)
        if abs(ex) < 0.48:
            rib_t = smoothstep(0.042, 0.014, abs(v_lbl - rib_y)) * smoothstep(0.48, 0.38, abs(ex))
            rgb = lerp_rgb(rgb, COL_LABEL_GOLD, rib_t * 0.96)

        # Cute playful talcum powder sparkle dots flanking the cloud!
        for sx, sz in [(-0.62, 0.72), (0.62, 0.72), (-0.68, 0.48), (0.68, 0.48)]:
            ds = math.hypot((ex - sx) * 0.85, (v_lbl - sz) / 0.13)
            rgb = lerp_rgb(rgb, COL_LABEL_CREAM, smoothstep(0.24, 0.08, ds) * 0.92)

    return (*rgb, 1.0)


def build_domeng_pulbos_bottle_mesh(name="ME_SM_Prop_DomengPulbosBottle"):
    """
    Iconic giant Filipino childhood baby-powder (pulbos) bottle (Johnson's / Tender Care inspired!):
      - Dimensions: EXACT 0.125m wide (X) x EXACT 0.078m thick (Y) x EXACT 0.265m tall (Z),
        grounded cleanly at Z = 0.000m!
      - Material slots:
          0: PulbosBottleWhite (smooth ergonomic oval milk-white squeeze body + pastel sky-blue shoulder dust!)
          1: PulbosCapBlue     (classic scalloped pastel sky-blue twist-sifter cap + 7 shaker-hole dimples!)
          2: PulbosLabel       (retro pastel sky-blue & soft cream wrap-around cloud-and-ribbon label band!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # Component 1: Smooth Ergonomic Oval Squeeze-Bottle Body + Integrated Wrap-Around Label
    #              Continuous watertight oval loft Z = 0.000m .. 0.213m (mat 0 & mat 2)!
    # ------------------------------------------------------------------
    # Profile rows: (rx_mm, ry_mm, z_mm, mat_idx_above, tag)
    # High-res 28-ring label section so the retro pastel cloud-and-ribbon label art renders silky-crisp!
    body_prof = [
        (46.0, 27.5,   0.0, 0, "base"),
        (53.5, 32.5,   1.8, 0, "base"),
        (56.5, 34.8,   6.0, 0, "lower"),
        (58.5, 36.2,  16.0, 0, "lower"),
        (60.2, 37.4,  30.0, 0, "lower"),
        (61.2, 38.0,  42.5, 0, "lower"),
    ]
    n_lbl_rings = 28
    for li in range(n_lbl_rings):
        t_l = li / float(n_lbl_rings - 1)
        z_l = lerp(44.0, 160.0, t_l)
        # Gentle ergonomic squeeze-bottle belly peaking at EXACT 62.5mm x 39.0mm!
        belly = math.sin(clamp(t_l * 1.06, 0.0, 1.0) * math.pi)
        rx_l = 60.6 + 1.4 * (1.0 - t_l) + 1.2 * belly
        ry_l = 37.5 + 1.1 * (1.0 - t_l) + 0.95 * belly
        rx_l = min(62.5, rx_l)
        ry_l = min(39.0, ry_l)
        body_prof.append((rx_l, ry_l, z_l, 2, "label"))
    # Force exact peak 62.5mm x 39.0mm at midsection ring!
    body_prof[6 + 10] = (62.5, 39.0, body_prof[6 + 10][2], 2, "label")
    body_prof.extend([
        # Upper bottle curved Johnson's/Tender-Care shoulders (mat_idx=0 PulbosBottleWhite!)
        (59.6, 36.8, 161.5, 0, "shoulder_lo"),
        (56.8, 34.8, 172.0, 0, "shoulder_mid"),
        (51.5, 31.6, 183.0, 0, "shoulder_mid"),
        (44.2, 27.5, 193.5, 0, "shoulder_hi"),
        (36.8, 23.6, 202.5, 0, "shoulder_hi"),
        (31.8, 20.8, 208.5, 0, "neck"),
        (31.2, 20.4, 213.0, 0, "neck_top"),
    ])

    n_seg = 72
    n_bp = len(body_prof)
    b_rings = []
    for ri, (rx_mm, ry_mm, z_mm, m_idx, tag) in enumerate(body_prof):
        rx = rx_mm * MM
        ry = ry_mm * MM
        zz = z_mm * MM
        v_uv = ri / float(n_bp - 1)
        ring_v, ring_c = [], []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            # Smooth super-elliptical ergonomic oval (p=0.93 gives soft tactile rounded-oval flanks!)
            ct, st = math.cos(th), math.sin(th)
            cx = math.copysign(abs(ct) ** 0.93, ct)
            sy = math.copysign(abs(st) ** 0.93, st)
            pt = Vector((cx * rx, sy * ry, zz))
            ring_v.append(bm.verts.new(pt))
            if tag == "label":
                ring_c.append(_pulbos_label_vcol(th, zz))
            elif tag in ("shoulder_mid", "shoulder_hi", "neck", "neck_top"):
                # Gentle pastel sky-blue & powdery talcum dusting around upper shoulder!
                dust_t = smoothstep(168.0 * MM, 208.0 * MM, zz) * (0.55 + 0.45 * math.sin(th * 3.0 + 0.7))
                rgb = lerp_rgb(COL_BOTTLE_WHITE, COL_BOTTLE_DUST, clamp(dust_t * 0.65, 0.0, 0.70))
                ring_c.append((*rgb, 1.0))
            else:
                # Subtle warm soft occlusion tint right at base rim
                base_t = smoothstep(12.0 * MM, 0.0, zz) * 0.12
                rgb = lerp_rgb(COL_BOTTLE_WHITE, COL_BOTTLE_DUST, base_t)
                ring_c.append((*rgb, 1.0))
        b_rings.append((ring_v, ring_c, v_uv, m_idx))

    # Grounded flat bottom cap at Z = 0.000m
    v_bot = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    vc_bot = (*COL_BOTTLE_WHITE, 1.0)
    r0, c0, _, _ = b_rings[0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5, 0.5), (0.5 + 0.42 * math.cos(a1), 0.5 + 0.42 * math.sin(a1)),
             (0.5 + 0.42 * math.cos(a0), 0.5 + 0.42 * math.sin(a0))],
            vcol=[vc_bot, c0[sn], c0[s]], smooth=True, mat_idx=0,
        )

    # Loft bottle walls & label quads
    for ri in range(n_bp - 1):
        ra, ca, va, mi = b_rings[ri]
        rb, cb, vb, mj = b_rings[ri + 1]
        # Only assign label material (2) when BOTH rings are in the label band!
        face_m = 2 if (mi == 2 and mj == 2) else 0
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                vcol=[ca[s], ca[sn], cb[sn], cb[s]], smooth=True, mat_idx=face_m,
            )

    # Top bottle neck cap at Z = 213.0mm
    v_ntop = bm.verts.new(Vector((0.0, 0.0, 213.0 * MM)))
    vc_ntop = (*COL_BOTTLE_DUST, 1.0)
    rl, cl, _, _ = b_rings[-1]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_ntop))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5 + 0.42 * math.cos(a0), 0.5 + 0.42 * math.sin(a0)),
             (0.5 + 0.42 * math.cos(a1), 0.5 + 0.42 * math.sin(a1)), (0.5, 0.5)],
            vcol=[cl[s], cl[sn], vc_ntop], smooth=True, mat_idx=0,
        )

    # ------------------------------------------------------------------
    # Component 2: Classic Scalloped Pastel Sky-Blue Twist-Sifter Cap (mat_idx=1 PulbosCapBlue!)
    #              Starts cleanly at Z = 214.2mm (1.2mm crisp shadow seam above bottle neck at 213.0mm -> ZERO selfhit!)
    #              Peaks at EXACT Z = 265.0mm with 16 scalloped finger-grip flutes + 7 shaker-hole dimples!
    # ------------------------------------------------------------------
    # Cap wall rings + top concentric sifter-deck rings (so we sculpt 7 authentic shaker-hole dimples!)
    cap_wall_prof = [
        # (rx_mm, ry_mm, z_mm, flute_amp, top_ring_tag)
        (32.0, 21.2, 214.2, 0.000, "skirt_bot"),
        (35.0, 23.6, 215.5, 0.020, "skirt"),
        (35.6, 24.0, 222.0, 0.044, "flute"),   # 16 crisp scalloped finger-grip flutes!
        (35.4, 23.8, 234.0, 0.046, "flute"),
        (34.6, 23.2, 246.0, 0.042, "flute"),
        (33.4, 22.2, 255.5, 0.024, "rim_hi"),
        (31.2, 20.6, 261.2, 0.008, "bevel"),
        (28.0, 18.4, 264.2, 0.000, "crown"),
        (23.5, 15.2, 265.0, 0.000, "deck_outer"),  # Exact Z = 0.2650m!
        (16.8, 10.8, 264.9, 0.000, "deck_holes"),  # Ring of 6 shaker-hole dimples!
        (10.2,  6.6, 264.9, 0.000, "deck_mid"),
        ( 4.6,  3.2, 264.8, 0.000, "deck_inner"),  # Edge of central shaker-hole dimple!
    ]

    # 6 outer sifter-hole dimple centers along the oval deck (in angles) + 1 center dimple!
    n_cseg = 48  # Multiple of 16 (3 verts per scalloped flute!) AND multiple of 6 (for 6 sifter holes!)
    c_rings = []
    n_cp = len(cap_wall_prof)
    for ri, (rx_mm, ry_mm, z_mm, f_amp, tag) in enumerate(cap_wall_prof):
        rx = rx_mm * MM
        ry = ry_mm * MM
        zz = z_mm * MM
        v_uv = ri / float(n_cp - 1)
        ring_v, ring_c = [], []
        for s in range(n_cseg):
            th = (s / float(n_cseg)) * 2.0 * math.pi
            flute = math.cos(16.0 * th)
            r_sc = 1.0 + f_amp * flute
            ct, st = math.cos(th), math.sin(th)
            cx = math.copysign(abs(ct) ** 0.94, ct)
            sy = math.copysign(abs(st) ** 0.94, st)
            z_here = zz
            dimple_t = 0.0
            if tag == "deck_holes":
                # 6 crisp sifter-hole dimples evenly spaced at s = 0, 8, 16, 24, 32, 40!
                hole_wave = 0.5 + 0.5 * math.cos(6.0 * th)
                dimple_t = smoothstep(0.76, 0.99, hole_wave)
                z_here -= 2.1 * MM * dimple_t
            pt = Vector((cx * rx * r_sc, sy * ry * r_sc, z_here))
            ring_v.append(bm.verts.new(pt))
            if dimple_t > 0.05:
                rgb = lerp_rgb(COL_CAP_SKY, COL_CAP_DIMPLE, dimple_t * 0.88)
            else:
                ridge_t = 0.5 + 0.5 * flute if f_amp > 0.005 else (0.65 if tag.startswith("deck") else 0.40)
                rgb = lerp_rgb(COL_CAP_SKY, COL_CAP_SKY_HI, ridge_t * 0.58)
            ring_c.append((*rgb, 1.0))
        c_rings.append((ring_v, ring_c, v_uv))

    # Flat cap bottom at Z = 214.2mm
    v_cbot = bm.verts.new(Vector((0.0, 0.0, 214.2 * MM)))
    vc_cbot = (*COL_CAP_SKY, 1.0)
    cr0, cc0, _ = c_rings[0]
    for s in range(n_cseg):
        sn = (s + 1) % n_cseg
        a0, a1 = (s / float(n_cseg)) * 2.0 * math.pi, ((s + 1) / float(n_cseg)) * 2.0 * math.pi
        f = bm.faces.new((v_cbot, cr0[sn], cr0[s]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5, 0.5), (0.5 + 0.42 * math.cos(a1), 0.5 + 0.42 * math.sin(a1)),
             (0.5 + 0.42 * math.cos(a0), 0.5 + 0.42 * math.sin(a0))],
            vcol=[vc_cbot, cc0[sn], cc0[s]], smooth=True, mat_idx=1,
        )

    # Loft scalloped cap wall & top sifter deck
    for ri in range(n_cp - 1):
        ra, ca, va = c_rings[ri]
        rb, cb, vb = c_rings[ri + 1]
        for s in range(n_cseg):
            sn = (s + 1) % n_cseg
            u0, u1 = s / float(n_cseg), (s + 1) / float(n_cseg)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                vcol=[ca[s], ca[sn], cb[sn], cb[s]], smooth=True, mat_idx=1,
            )

    # Center recessed shaker-hole dimple at top center (Z = 262.7mm)
    v_ctop = bm.verts.new(Vector((0.0, 0.0, 262.7 * MM)))
    vc_ctop = (*COL_CAP_DIMPLE, 1.0)
    crl, ccl, _ = c_rings[-1]
    for s in range(n_cseg):
        sn = (s + 1) % n_cseg
        a0, a1 = (s / float(n_cseg)) * 2.0 * math.pi, ((s + 1) / float(n_cseg)) * 2.0 * math.pi
        f = bm.faces.new((crl[s], crl[sn], v_ctop))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5 + 0.42 * math.cos(a0), 0.5 + 0.42 * math.sin(a0)),
             (0.5 + 0.42 * math.cos(a1), 0.5 + 0.42 * math.sin(a1)), (0.5, 0.5)],
            vcol=[ccl[s], ccl[sn], vc_ctop], smooth=True, mat_idx=1,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1 (WATERTIGHT 0/0/0/0/0): SM_FX_Domeng_PulbosCloudLobe (~2.0m Puff!)
# ---------------------------------------------------------------------------
def build_pulbos_cloud_lobe_mesh(name="ME_SM_FX_Domeng_PulbosCloudLobe"):
    """
    Soft, plush, smoothly sculpted 5-lobe organic talcum powder cloud puff for Unity's
    reused KALYEAH/PulboToonSmokeURP 3-tone cel-cloud shader:
      - Dimensions: ~2.00m diameter (X ~2.00m, Y ~1.96m, Z ~1.68m), centered cleanly at (0,0,0).
      - Built on a pole-free subdivided cube-sphere (100% quads, ZERO pole pinching, ZERO facets!)
        deformed by a C-infinity smooth-max 5-lobe cloud envelope -> strictly star-shaped ->
        100% watertight 0/0/0/0/0 Mesh Census!
      - Material slots:
          0: PulbosCloudMat (3-tone cream -> talcum white -> soft periwinkle shadow + airy mist halo!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 5 plush billowing cloud lobe spheres (balanced X & Y spread -> ~2.00m x 1.98m x 1.72m!)
    lobes = [
        # (center_vec, radius)
        (Vector(( 0.02,  0.03,  0.35)), 0.72),  # Tall fluffy crown puff
        (Vector((-0.37, -0.34, -0.02)), 0.67),  # Front-left billow lobe
        (Vector(( 0.39, -0.30,  0.05)), 0.66),  # Front-right billow lobe
        (Vector((-0.31,  0.40,  0.04)), 0.66),  # Back-left billow lobe
        (Vector(( 0.33,  0.38, -0.08)), 0.65),  # Back-right low billow lobe
    ]
    beta = 9.0  # Smooth-max sharpness: distinct plush pillowy lobes with silky dimpled valleys!

    def raw_cloud_pos(u_dir):
        ts = []
        for lc, lr in lobes:
            b = u_dir.dot(lc)
            disc = max(1e-6, b * b - lc.length_squared + lr * lr)
            ts.append(b + math.sqrt(disc))
        t_max = max(ts)
        # Numerically stable log-sum-exp smooth maximum across all 5 plush cloud lobes!
        s_exp = sum(math.exp(beta * (t - t_max)) for t in ts)
        r_smooth = t_max + math.log(s_exp) / beta - math.log(len(lobes)) / (beta * 1.65)
        # Tiny gentle secondary billow swell (silky, ZERO spikes!)
        wisp = 0.022 * (
            math.sin(u_dir.x * 3.8 + u_dir.z * 2.4) * math.cos(u_dir.y * 3.5) +
            0.5 * math.cos(u_dir.y * 4.2 - u_dir.z * 3.1)
        )
        return u_dir * (r_smooth + wisp)

    # First pass: measure raw extent so we normalize cleanly to EXACT ~2.00m X/Y diameter & centered at (0,0,0)!
    samples = []
    for ix in range(-4, 5):
        for iy in range(-4, 5):
            for iz in range(-4, 5):
                if ix == 0 and iy == 0 and iz == 0:
                    continue
                samples.append(raw_cloud_pos(Vector((ix, iy, iz)).normalized()))
    cx = 0.5 * (min(p.x for p in samples) + max(p.x for p in samples))
    cy = 0.5 * (min(p.y for p in samples) + max(p.y for p in samples))
    cz = 0.5 * (min(p.z for p in samples) + max(p.z for p in samples))
    center_off = Vector((cx, cy, cz))
    raw_span_x = max(p.x for p in samples) - min(p.x for p in samples)
    scale_f = CLOUD_DIAMETER / max(1e-5, raw_span_x)

    def cloud_pos(u_dir):
        return (raw_cloud_pos(u_dir) - center_off) * scale_f

    def cloud_vcol(u_dir, pos):
        # 3-tone PulboToonSmokeURP inspired soft talcum shading baked gently into Col:
        # creamy sunlit top -> clean talcum mid -> soft sky-periwinkle underside & lobe crevices!
        up_t = clamp((pos.z + 0.85) / 1.70, 0.0, 1.0)
        # Detect gentle dimpled crevices between lobes (shorter radius -> soft periwinkle AO!)
        crev = smoothstep(0.84, 1.05, pos.length)
        key = clamp(up_t * 0.70 + crev * 0.30, 0.0, 1.0)
        if key < 0.45:
            rgb = lerp_rgb(COL_PULBO_SHADOW, COL_PULBO_MID, key / 0.45)
        else:
            rgb = lerp_rgb(COL_PULBO_MID, COL_PULBO_LIT, (key - 0.45) / 0.55)
        # Subtle warm afternoon sunlight rim kiss on upper puff crowns
        crown_warm = smoothstep(0.66, 0.98, up_t) * crev * 0.28
        rgb = lerp_rgb(rgb, COL_PULBO_RIM, crown_warm)
        return (*rgb, 1.0)

    _add_cubesphere_mesh(
        bm, uv_layer, col_layer, n_div=12,
        pos_fn=cloud_pos, vcol_fn=cloud_vcol, mat_idx=0,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(85.0))
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Domeng_PulbosPerimeter (2.0m Radius Talcum Spill Ring + Mist!)
# ---------------------------------------------------------------------------
def build_pulbos_perimeter_mesh(name="ME_SM_FX_Domeng_PulbosPerimeter"):
    """
    Wide powdery white-and-sky-blue talcum dust spill ring + soft ground-hugging powder drift mist:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m (scaled x4 to 8.0m in Unity!).
      - Material slots:
          0: ChalkTalcumRing (wide powdery white/sky-blue talcum perimeter ring + inner spill arcs!)
          1: TalcumMistVeil  (seamless ground-hugging powder haze disc + 6 swirling powder drift ribbons!)
      - ZERO sharp jagged spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Wide Powdery White-and-Sky-Blue Talcum Dust Spill Ring (mat_idx=0 ChalkTalcumRing)
    #    4 organically overlapping wide chalk-powder strokes at r=1.89m (width=0.21m -> reaches r=2.00m!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.12
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.10
        n_s = 18
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.89,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.89) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.205, z=0.018 + q_idx * 0.0005,
            wobble_amp=0.018, seed=1.4 + q_idx * 2.7, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=True, alpha_fade_ends=True,
        )

    # 1b. Playful Inner Talcum Dust Spill Arcs (r=1.44m) + soft powdery puff-marks along edge
    for k_idx in range(6):
        a0 = k_idx * (math.pi / 3.0) + 0.14
        a1 = a0 + 0.66
        n_s = 9
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.44,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.44) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.115, z=0.020, wobble_amp=0.014, seed=11.0 + k_idx * 1.9,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.86), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Soft Ground-Hugging Talcum Powder Haze Disc (mat_idx=1 TalcumMistVeil, Z=0.015m, ZERO center hole!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.015)), 1.94,
        n_seg=40, n_rings=6, mat_idx=1, polar_uv=True,
        vcol_fn=lambda tf, rf: (
            *lerp_rgb(COL_PULBO_LIT, COL_MIST_VEIL, clamp(rf * 1.05, 0.0, 1.0)),
            clamp(0.46 + 0.28 * smoothstep(0.45, 0.90, rf), 0.0, 0.74) * smoothstep(1.0, 0.86, rf),
        ),
    )

    # 2b. Six Gentle Ground-Hugging Powder Drift Ribbons curling softly around the talcum floor
    for r_idx in range(6):
        a_start = r_idx * (math.pi / 3.0) + 0.20
        a_span  = math.radians(105.0)
        n_r = 18
        pts, ws, cups = [], [], []
        for i in range(n_r):
            u = i / float(n_r - 1)
            th = a_start + u * a_span
            rr = lerp(1.76, 0.88, u) + 0.10 * math.sin(u * math.pi * 2.0 + r_idx)
            zz = 0.045 + 0.115 * math.sin(u * math.pi)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.05, 0.95) * math.pi) ** 0.42
            ws.append(0.22 + 0.18 * env)
            cups.append(0.036 * env)
        frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, ws, cups,
            vcol_fn=lambda u: (
                *lerp_rgb(COL_MIST_VEIL, COL_PULBO_LIT, 0.45 + 0.55 * math.sin(u * math.pi)),
                0.76 * smoothstep(0.0, 0.22, u) * smoothstep(1.0, 0.76, u),
            ),
            mat_idx=1, closed=False,
        )

    # Clamp radial footprint strictly within 2.00m unit radius & Z >= 0.015m
    for v in bm.verts:
        r2 = math.hypot(v.co.x, v.co.y)
        if r2 > PULBOS_PERIM_R:
            sc = PULBOS_PERIM_R / r2
            v.co.x *= sc
            v.co.y *= sc
        if v.co.z < 0.015:
            v.co.z = 0.015

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Domeng_LubidYankBurst (1.5m Radius Tug-Hook Catch & Yank!)
# ---------------------------------------------------------------------------
def build_lubid_yank_burst_mesh(name="ME_SM_FX_Domeng_LubidYankBurst"):
    """
    Hearty tug-of-war hook catch & yank burst:
      - Dimensions: 1.50m radius grounded cleanly at Z=0.015m!
      - Material slots:
          0: ChalkCrimsonRing (warm golden-hemp & crimson chalk catch ring + tug arcs!)
          1: KineticBreezeArc (two smooth sweeping pull-breeze ribbons!)
          2: DustCloud        (8 soft concrete heel-skid dust puffs — ZERO sharp spikes!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Warm Golden-Hemp & Crimson Chalk Catch Ring (mat_idx=0 ChalkCrimsonRing, r=1.41m -> 1.50m outer!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.10
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.08
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.41,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.41) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.165, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.012, seed=2.2 + q_idx * 2.5, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    # 1b. Inner Tug-Catch Tension Crescent Arcs (r=0.86m) + 2 Heel-Skid Chalk Drag Streaks along Y
    for s_idx in range(3):
        a0 = s_idx * (2.0 * math.pi / 3.0) + 0.25
        a1 = a0 + 1.15
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.86,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.86) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.098, z=0.019, wobble_amp=0.009, seed=14.0 + s_idx * 2.1,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.92), taper_ends=True, alpha_fade_ends=True,
        )

    for skid_x in (-0.32, 0.32):
        pts_sk = [(skid_x + 0.04 * math.sin(i * 0.7), lerp(-0.85, 0.92, i / 9.0)) for i in range(10)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts_sk,
            width=0.084, z=0.020, wobble_amp=0.007, seed=22.0 + skid_x * 5.0,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.88), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Two Smooth Sweeping Pull-Breeze Ribbons (mat_idx=1 KineticBreezeArc)
    #    Silky golden-cream & cherry-coral curling yank ribbons sweeping cleanly above the ring!
    for side in (-1.0, 1.0):
        n_b = 24
        pts_b, ws_b, cups_b = [], [], []
        for i in range(n_b):
            u = i / float(n_b - 1)
            th = (0.15 if side > 0 else math.pi + 0.15) + u * math.radians(215.0) * side
            rr = lerp(1.26, 0.42, u) + 0.08 * math.sin(u * math.pi * 2.0)
            zz = 0.16 + 0.52 * (math.sin(u * math.pi) ** 0.78) + 0.08 * u
            pts_b.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.04, 0.96) * math.pi) ** 0.36
            ws_b.append(0.14 + 0.20 * env)
            cups_b.append(0.038 * env)
        frames_b = compute_frames_from_pts(pts_b, ref_up=Vector((0.0, 0.0, 1.0)))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames_b, ws_b, cups_b,
            vcol_fn=lambda u, s=side: (
                *lerp_rgb(COL_BREEZE_CORAL if s < 0 else COL_BREEZE_GOLD, COL_PULBO_LIT, 0.45 * math.sin(u * math.pi)),
                0.88 * smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.80, u),
            ),
            mat_idx=1, closed=False,
        )

    # 3. Eight Soft Concrete Skid Dust Puffs (mat_idx=2 DustCloud — plush rounded cloudlets, ZERO spikes!)
    skid_puffs = [
        # (x, y, z, rx, ry, rz, yaw_d, seed)
        (-0.88,  0.42, 0.17, 0.26, 0.22, 0.155,  22.0, 1.2),
        (-0.56, -0.78, 0.16, 0.24, 0.28, 0.145, -18.0, 2.5),
        ( 0.86,  0.48, 0.18, 0.27, 0.23, 0.165, -26.0, 3.8),
        ( 0.62, -0.74, 0.17, 0.25, 0.26, 0.155,  32.0, 5.1),
        (-0.18,  0.96, 0.15, 0.22, 0.20, 0.135,  10.0, 6.4),
        ( 0.22, -0.96, 0.16, 0.24, 0.21, 0.145, -12.0, 7.7),
        (-1.05, -0.18, 0.15, 0.23, 0.21, 0.135,  40.0, 8.9),
        ( 1.02, -0.14, 0.15, 0.22, 0.20, 0.135, -38.0, 10.2),
    ]
    for px, py, pz, rx, ry, rz, yaw_d, sd in skid_puffs:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((px, py, pz)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.0, 0.0, math.radians(yaw_d)), 'XYZ'),
            lobe_amp=0.13, seed=sd, n_rad=26, n_rings=12, mat_idx=2,
            vcol_bot=(*COL_DUST_BOT, 0.94), vcol_top=(*COL_DUST_TOP, 0.98),
            flatten_bottom_z=0.015,
        )

    for v in bm.verts:
        r2 = math.hypot(v.co.x, v.co.y)
        if r2 > YANK_BURST_R:
            sc = YANK_BURST_R / r2
            v.co.x *= sc
            v.co.y *= sc
        if v.co.z < 0.015:
            v.co.z = 0.015

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(88.0))
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Domeng_KabayoSlamBurst (2.0m Radius Playhorse Impact Slam!)
# ---------------------------------------------------------------------------
def build_kabayo_slam_burst_mesh(name="ME_SM_FX_Domeng_KabayoSlamBurst"):
    """
    Joyful bouncy Kabayo-Kabayuhan impact slam:
      - Dimensions: 2.00m radius grounded cleanly at Z=0.000m!
      - Material slots:
          0: DustCloud        (12 plush billowing concrete dust cloudlets grounded at Z=0.000m!)
          1: ChalkCrimsonRing (double bouncy cherry-red & sunlit-gold shock rings!)
          2: KineticBreezeArc (4 smooth curved joyful bounce-wave arcs — ZERO sharp spikes!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Twelve Plush Billowing Concrete Dust Cloudlets (mat_idx=0 DustCloud, grounded cleanly at Z=0.000m!)
    #    Arranged in a lively ring r ~ 1.15..1.66m kicking outward from the bouncy rubber playhorse slam!
    n_dust = 12
    for i in range(n_dust):
        th = (i / float(n_dust)) * 2.0 * math.pi + 0.14 * math.sin(i * 2.1)
        rr = 1.38 + 0.18 * math.sin(i * 1.9 + 0.6)
        px = math.cos(th) * rr
        py = math.sin(th) * rr
        size_m = 0.90 + 0.28 * (0.5 + 0.5 * math.cos(i * 2.3))
        rx = 0.30 * size_m
        ry = 0.26 * size_m
        rz = 0.21 * size_m
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((px, py, rz * 0.72)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.0, 0.0, th + 0.4), 'XYZ'),
            lobe_amp=0.14, seed=2.0 + i * 1.7, n_rad=26, n_rings=12, mat_idx=0,
            vcol_bot=(*COL_DUST_BOT, 0.95), vcol_top=(*COL_DUST_TOP, 0.99),
            flatten_bottom_z=0.000,
        )

    # 2. Double Bouncy Cherry-Red & Sunlit-Gold Shock Rings (mat_idx=1 ChalkCrimsonRing)
    #    2a. Outer bold cherry-red/gold chalk impact ring (r=1.90m, width=0.19m -> reaches 2.00m radius!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.10
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.08
        n_s = 16
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.90,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.90) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.188, z=0.017 + q_idx * 0.0004,
            wobble_amp=0.014, seed=3.5 + q_idx * 2.4, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=True, alpha_fade_ends=True,
        )

    #    2b. Inner energetic bounce shock ring (r=1.18m, width=0.135m!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) + 0.18
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.30
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.18,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.18) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.132, z=0.020 + q_idx * 0.0004,
            wobble_amp=0.011, seed=15.0 + q_idx * 2.9, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Smooth Curved Joyful Bounce-Wave Arcs (mat_idx=2 KineticBreezeArc, ZERO sharp spikes!)
    for a_idx in range(4):
        a_base = a_idx * (0.5 * math.pi) + 0.36
        a_span = math.radians(82.0)
        n_a = 20
        pts_a, ws_a, cups_a = [], [], []
        for i in range(n_a):
            u = i / float(n_a - 1)
            th = a_base + u * a_span
            rr = lerp(1.12, 1.84, math.sin(u * 0.5 * math.pi))
            zz = 0.14 + 0.58 * (math.sin(u * math.pi) ** 0.85)
            pts_a.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.05, 0.95) * math.pi) ** 0.36
            ws_a.append(0.14 + 0.22 * env)
            cups_a.append(0.042 * env)
        frames_a = compute_frames_from_pts(pts_a, ref_up=Vector((0.0, 0.0, 1.0)))
        is_gold = (a_idx % 2 == 0)
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames_a, ws_a, cups_a,
            vcol_fn=lambda u, g=is_gold: (
                *lerp_rgb(COL_BREEZE_GOLD if g else COL_BREEZE_CORAL, COL_PULBO_LIT, 0.40 * math.sin(u * math.pi)),
                0.86 * smoothstep(0.0, 0.18, u) * smoothstep(1.0, 0.80, u),
            ),
            mat_idx=2, closed=False,
        )

    for v in bm.verts:
        r2 = math.hypot(v.co.x, v.co.y)
        if r2 > SLAM_BURST_R:
            sc = SLAM_BURST_R / r2
            v.co.x *= sc
            v.co.y *= sc
        if v.co.z < 0.0:
            v.co.z = 0.0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(88.0))
    return me


# ---------------------------------------------------------------------------
# VFX 5: SM_FX_Domeng_GroundPreviewRing (2.0m Radius Pulbos Ult Preview!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Domeng_GroundPreviewRing"):
    """
    Clean dual-band sky-blue/white chalk circle + soft translucent ground wash for live 8.0m
    Powder Puff Ult preview:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m!
      - Material slots:
          0: ChalkTalcumRing (outer bold sky-blue/white chalk ring + inner dashed ring + 4 ticks + center ring!)
          1: PreviewWash     (seamless translucent pastel sky-blue/talcum ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Bold Hand-Drawn Sky-Blue/White Chalk Circle (r=1.93m -> 2.00m outer!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.93,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.93) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.142, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.011, seed=2.4 + q_idx * 2.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Inner Dashed Dual-Band Chalk Circle (r=1.55m, 8 crisp chalk dashes)
    for d_idx in range(8):
        a0 = d_idx * (0.25 * math.pi) + 0.14
        a1 = a0 + 0.48
        n_s = 6
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.55,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.55) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.098, z=0.018, wobble_amp=0.008, seed=14.0 + d_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Clean Cardinal Ticks + Center Target Ring (r=0.30m)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(1.66, 1.99, i / 2.0),
                math.sin(th) * lerp(1.66, 1.99, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.090, z=0.020, wobble_amp=0.004, seed=26.0 + k,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    for s_idx in range(2):
        a0 = s_idx * math.pi - 0.10
        a1 = (s_idx + 1) * math.pi + 0.08
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.30,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.30) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.076, z=0.020, wobble_amp=0.005, seed=34.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 4. Seamless Translucent Sky-Blue/White Ground Wash Disc (mat_idx=1 PreviewWash, ZERO center hole!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.015)), 1.94,
        n_seg=36, n_rings=3, mat_idx=1, polar_uv=False,
    )

    for v in bm.verts:
        r2 = math.hypot(v.co.x, v.co.y)
        if r2 > PREVIEW_UNIT_R:
            sc = PREVIEW_UNIT_R / r2
            v.co.x *= sc
            v.co.y *= sc
        if v.co.z < 0.015:
            v.co.z = 0.015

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
    n_tex.inputs["Detail"].default_value = 6.5
    n_tex.inputs["Roughness"].default_value = 0.64
    nt.links.new(vec_out, n_tex.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-180, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.22; ce[0].color = (color_mod_lo, color_mod_lo, color_mod_lo, 1.0)
    ce[1].position = 0.78; ce[1].color = (color_mod_hi, color_mod_hi, color_mod_hi, 1.0)
    nt.links.new(n_tex.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (140, 220); cmul.inputs["Factor"].default_value = 0.72
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(cmul.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (120, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = clamp(roughness - 0.06, 0.04, 0.98)
    rmap.inputs["To Max"].default_value = clamp(roughness + 0.06, 0.08, 1.00)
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


def make_pulbos_cloud_mat(name="PulbosCloudMat"):
    """
    Soft 3-tone cel-shaded billowing talcum powder cloud material mirroring Unity's
    KALYEAH/PulboToonSmokeURP.shader (Cream-Lit -> Talcum-Mid -> Soft Periwinkle Shadow +
    Warm Sunlit Mist Halo + Airy Fresnel Feathered Silhouette, Blender 5.3 BLENDED!).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (960, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (620, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.45

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-960, 0)
    geom = nt.nodes.new("ShaderNodeNewGeometry"); geom.location = (-960, 260)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-560, 380)
    lw   = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-700, -240)
    lw.inputs["Blend"].default_value = 0.42

    # Soft organic billowing powder wisp noise
    n_wisp = nt.nodes.new("ShaderNodeTexNoise"); n_wisp.location = (-680, 40)
    n_wisp.inputs["Scale"].default_value = 2.8
    n_wisp.inputs["Detail"].default_value = 5.0
    n_wisp.inputs["Roughness"].default_value = 0.58
    nt.links.new(tc.outputs["Object"], n_wisp.inputs["Vector"])

    # Combine Normal.Z + wispy noise for silky 3-tone Pulbo cel-cloud shading!
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ"); sep_n.location = (-700, 220)
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])

    nz_map = nt.nodes.new("ShaderNodeMapRange"); nz_map.location = (-480, 220)
    nz_map.inputs["From Min"].default_value = -0.85; nz_map.inputs["From Max"].default_value = 0.85
    nz_map.inputs["To Min"].default_value = 0.0; nz_map.inputs["To Max"].default_value = 1.0
    nt.links.new(sep_n.outputs["Z"], nz_map.inputs["Value"])

    # Mix normal height with subtle wispy powder modulation
    band_mix = nt.nodes.new("ShaderNodeMix"); band_mix.data_type = 'FLOAT'; band_mix.location = (-260, 180)
    band_mix.inputs["Factor"].default_value = 0.24
    nt.links.new(nz_map.outputs["Result"], band_mix.inputs["A"])
    nt.links.new(n_wisp.outputs["Fac"], band_mix.inputs["B"])

    # 3-Tone Talcum Cloud Color Ramp (Soft Periwinkle Shadow -> Talcum Mid -> Warm Sunlit Cream!)
    cr_tone = nt.nodes.new("ShaderNodeValToRGB"); cr_tone.location = (-40, 220)
    cr_tone.color_ramp.interpolation = 'B_SPLINE'
    te = cr_tone.color_ramp.elements
    te[0].position = 0.24; te[0].color = (*COL_PULBO_SHADOW, 1.0)
    te[1].position = 0.54; te[1].color = (*COL_PULBO_MID, 1.0)
    t2 = cr_tone.color_ramp.elements.new(0.78); t2.color = (*COL_PULBO_LIT, 1.0)
    nt.links.new(band_mix.outputs["Result"], cr_tone.inputs["Fac"])

    # Blend gently with baked lobe-crevice Col for extra plush volumetric depth!
    c_blend = nt.nodes.new("ShaderNodeMix"); c_blend.data_type = 'RGBA'; c_blend.location = (220, 280)
    c_blend.inputs["Factor"].default_value = 0.48
    nt.links.new(cr_tone.outputs["Color"], c_blend.inputs["A"])
    nt.links.new(vcol.outputs["Color"], c_blend.inputs["B"])

    # Warm sunlit scattering rim halo along grazing edges!
    rim_rgb = nt.nodes.new("ShaderNodeRGB"); rim_rgb.location = (220, 460)
    rim_rgb.outputs["Color"].default_value = (*COL_PULBO_RIM, 1.0)

    rim_fac = nt.nodes.new("ShaderNodeMapRange"); rim_fac.location = (-220, -140)
    rim_fac.inputs["From Min"].default_value = 0.35; rim_fac.inputs["From Max"].default_value = 0.92
    rim_fac.inputs["To Min"].default_value = 0.0; rim_fac.inputs["To Max"].default_value = 0.34
    nt.links.new(lw.outputs["Facing"], rim_fac.inputs["Value"])

    c_final = nt.nodes.new("ShaderNodeMix"); c_final.data_type = 'RGBA'; c_final.location = (420, 260)
    nt.links.new(rim_fac.outputs["Result"], c_final.inputs["Factor"])
    nt.links.new(c_blend.outputs["Result"], c_final.inputs["A"])
    nt.links.new(rim_rgb.outputs["Color"], c_final.inputs["B"])

    nt.links.new(c_final.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(c_final.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.28

    # Airy Fresnel-feathered edge alpha (plush dense core, gently misty outer edge — ZERO harsh solid plastic!)
    inv_f = nt.nodes.new("ShaderNodeMath"); inv_f.operation = 'SUBTRACT'; inv_f.location = (-440, -280)
    inv_f.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])

    a_ramp = nt.nodes.new("ShaderNodeValToRGB"); a_ramp.location = (-200, -320)
    a_ramp.color_ramp.interpolation = 'B_SPLINE'
    ae = a_ramp.color_ramp.elements
    ae[0].position = 0.02; ae[0].color = (0.18, 0.18, 0.18, 1.0)
    ae[1].position = 0.34; ae[1].color = (0.86, 0.86, 0.86, 1.0)
    a2 = a_ramp.color_ramp.elements.new(0.75); a2.color = (0.94, 0.94, 0.94, 1.0)
    nt.links.new(inv_f.outputs["Value"], a_ramp.inputs["Fac"])

    w_mod = nt.nodes.new("ShaderNodeMapRange"); w_mod.location = (60, -180)
    w_mod.inputs["From Min"].default_value = 0.15; w_mod.inputs["From Max"].default_value = 0.85
    w_mod.inputs["To Min"].default_value = 0.82; w_mod.inputs["To Max"].default_value = 1.00
    nt.links.new(n_wisp.outputs["Fac"], w_mod.inputs["Value"])

    a_mul = nt.nodes.new("ShaderNodeMath"); a_mul.operation = 'MULTIPLY'; a_mul.location = (320, -240)
    nt.links.new(a_ramp.outputs["Color"], a_mul.inputs[0])
    nt.links.new(w_mod.outputs["Result"], a_mul.inputs[1])
    nt.links.new(a_mul.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.42, max_alpha=0.99):
    """Powdery hand-drawn Filipino street-chalk / talcum ring stroke with Col alpha fade (Blender 5.3 BLENDED)."""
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
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, -340)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-660, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise"); n_fine.location = (-640, 220)
    n_fine.inputs["Scale"].default_value = 24.0
    n_fine.inputs["Detail"].default_value = 7.0
    n_fine.inputs["Roughness"].default_value = 0.76
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    n_stroke = nt.nodes.new("ShaderNodeTexNoise"); n_stroke.location = (-640, 20)
    n_stroke.inputs["Scale"].default_value = 3.0
    n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0])
    nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08; n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.66; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -180)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.18; ve[1].color = (0.94, 0.94, 0.94, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.82); v3.color = (0.94, 0.94, 0.94, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    cr_c = nt.nodes.new("ShaderNodeValToRGB"); cr_c.location = (-100, 320)
    cr_c.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_c.color_ramp.elements
    ce[0].position = 0.18; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr_c.color_ramp.elements.new(0.82); c2.color = (*edge_rgb, 1.0)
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


def make_soft_ribbon_mist_mat(name, roughness=0.45, emit_strength=0.40, max_alpha=0.78, noise_scale=4.5):
    """Silky feathered kinetic breeze ribbon / ground talcum drift mist (Blender 5.3 BLENDED)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (860, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (540, 0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-920, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 280)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-680, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 80)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Distortion"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 80)
    n_map.inputs["From Min"].default_value = 0.18; n_map.inputs["From Max"].default_value = 0.82
    n_map.inputs["To Min"].default_value = 0.64; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-380, -240)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.18; ve[1].color = (0.90, 0.90, 0.90, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.82); v3.color = (0.90, 0.90, 0.90, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -120)
    nt.links.new(vcol.outputs["Alpha"], m1.inputs[0])
    nt.links.new(rv.outputs["Color"], m1.inputs[1])

    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (120, -100)
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(n_map.outputs["Result"], m2.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (320, -100)
    ma.inputs[1].default_value = max_alpha
    nt.links.new(m2.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_dust_cloud_mat(name="DustCloud"):
    """Plush sunlit Manila concrete dust cloudlet shader with soft Fresnel rim (Blender 5.3 BLENDED)."""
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

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 260)
    lw   = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-600, -220)
    lw.inputs["Blend"].default_value = 0.36

    n_dust = nt.nodes.new("ShaderNodeTexNoise"); n_dust.location = (-600, 40)
    n_dust.inputs["Scale"].default_value = 4.2
    n_dust.inputs["Detail"].default_value = 5.5
    nt.links.new(tc.outputs["Object"], n_dust.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-320, 80)
    ce = cr.color_ramp.elements
    ce[0].position = 0.20; ce[0].color = (0.86, 0.86, 0.86, 1.0)
    ce[1].position = 0.80; ce[1].color = (1.06, 1.06, 1.06, 1.0)
    nt.links.new(n_dust.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (80, 200); cmul.inputs["Factor"].default_value = 0.65
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])

    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmul.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.24

    inv_f = nt.nodes.new("ShaderNodeMath"); inv_f.operation = 'SUBTRACT'; inv_f.location = (-340, -220)
    inv_f.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])

    a_ramp = nt.nodes.new("ShaderNodeValToRGB"); a_ramp.location = (-80, -240)
    a_ramp.color_ramp.interpolation = 'B_SPLINE'
    ae = a_ramp.color_ramp.elements
    ae[0].position = 0.04; ae[0].color = (0.28, 0.28, 0.28, 1.0)
    ae[1].position = 0.42; ae[1].color = (0.86, 0.86, 0.86, 1.0)
    nt.links.new(inv_f.outputs["Value"], a_ramp.inputs["Fac"])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (220, -200)
    nt.links.new(a_ramp.outputs["Color"], ma.inputs[0])
    nt.links.new(vcol.outputs["Alpha"], ma.inputs[1])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Soft translucent pastel sky-blue & talcum-white ground wash disc (Blender 5.3 BLENDED, ZERO hole!)."""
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
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    vdist = nt.nodes.new("ShaderNodeVectorMath"); vdist.operation = 'DISTANCE'; vdist.location = (-600, -140)
    vdist.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vdist.inputs[0])

    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-320, -160)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.00; re[0].color = (0.48, 0.48, 0.48, 1)
    re[1].position = 0.36; re[1].color = (0.85, 0.85, 0.85, 1)
    r2 = rad_r.color_ramp.elements.new(0.46); r2.color = (0.96, 0.96, 0.96, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*COL_PULBO_LIT, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_TALCUM_SKY, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.36

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.32
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C12_Domeng + Playhorse Reuse & Texture Relink + Sunlit BRANCH Stage
# ---------------------------------------------------------------------------
def ensure_all_textures():
    """Verify C12_Domeng & Inflatable Playhorse 2K PBR textures resolve cleanly in EEVEE."""
    search_dirs = [DOMENG_TEX_DIR, PLAYHORSE_TEXDIR]
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                bname = os.path.basename(abs_p)
                for d in search_dirs:
                    cand = os.path.join(d, bname)
                    if os.path.isfile(cand):
                        img.filepath = cand
                        img.reload()
                        break


def append_existing_playhorse(col_stage, loc=(0.76, -0.10, 0.000), yaw_deg=-26.0):
    """
    REUSE EXISTING PLAYHORSE directly from inflatable_playhorse/inflatable_playhorse.blend:
    appends SK_Prop_InflatableHorse_LOD0 + MAT_Prop_InflatableHorse_Master + 2K PBR textures!
    """
    with bpy.data.libraries.load(PLAYHORSE_BLEND, link=False) as (data_from, data_to):
        assert "SK_Prop_InflatableHorse_LOD0" in data_from.objects, "SK_Prop_InflatableHorse_LOD0 missing!"
        data_to.objects = ["SK_Prop_InflatableHorse_LOD0"]

    ph = data_to.objects[0]
    col_stage.objects.link(ph)
    # Clear dangling armature parent/modifier on the static QA stage copy while preserving exact mesh & 2K PBR mat!
    ph.parent = None
    for mod in list(ph.modifiers):
        if mod.type == 'ARMATURE':
            ph.modifiers.remove(mod)
    ph.location = Vector(loc)
    ph.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), 'XYZ')
    ph.scale = Vector((1.0, 1.0, 1.0))
    if hasattr(ph, "visible_shadow"):
        ph.visible_shadow = True
    ensure_all_textures()
    print(f"[REUSED PLAYHORSE APPENDED] {ph.name} mats={[m.name for m in ph.data.materials]} loc={loc}")
    return ph


def create_domeng_q3_stage_standin(col_stage, loc, yaw_deg=12.0):
    """
    Create a clean baked rest-pose stand-in of C12_Domeng_LOD0 (+ waist rope) in COL_Review_Stage
    ONLY for Panel 3 (Powder Puff Ult preview). Hidden in Q4 so only ONE Domeng appears on the street!
    """
    dg = bpy.context.evaluated_depsgraph_get()
    standins = []
    for src_name in ("C12_Domeng_LOD0", "SM_WaistRope_C12_Domeng_LOD0"):
        src = bpy.data.objects.get(src_name)
        if src is None:
            continue
        ev = src.evaluated_get(dg)
        me_copy = bpy.data.meshes.new_from_object(ev)
        me_copy.name = f"ME_Stage_Q3_{src_name}"
        ob_copy = bpy.data.objects.new(f"Stage_Q3_{src_name}", me_copy)
        col_stage.objects.link(ob_copy)
        ob_copy.location = Vector(loc)
        ob_copy.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), 'XYZ')
        ob_copy.hide_viewport = True
        ob_copy.hide_render = True
        standins.append(ob_copy)
    return standins


def build_sunlit_branch_stage(col_stage):
    """Bright sunlit Manila BRANCH concrete street floor + warm afternoon sun + tropical sky dome."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hs = 34.0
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

    # Afternoon Manila Sun + Cool Sky Bounce + Dedicated Macro Props Fill
    sun_d = bpy.data.lights.new("LGT_Sun_ManilaAfternoon", type='SUN')
    sun_d.energy = 4.2
    sun_d.color = (1.00, 0.93, 0.80)
    sun_d.angle = math.radians(2.8)
    sun_o = bpy.data.objects.new("LGT_Sun_ManilaAfternoon", sun_d)
    sun_o.rotation_euler = Euler((math.radians(46.0), math.radians(-16.0), math.radians(30.0)), 'XYZ')
    col_stage.objects.link(sun_o)

    fill_d = bpy.data.lights.new("LGT_Fill_SkyBounce", type='AREA')
    fill_d.energy = 175.0
    fill_d.color = (0.78, 0.90, 1.00)
    fill_d.size = 7.5
    fill_o = bpy.data.objects.new("LGT_Fill_SkyBounce", fill_d)
    fill_o.location = Vector((-4.5, -5.8, 4.8))
    fill_o.rotation_euler = Euler((math.radians(52.0), 0.0, math.radians(-38.0)), 'XYZ')
    col_stage.objects.link(fill_o)

    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 24.0
    mfill_d.color = (0.97, 0.99, 1.00)
    mfill_d.size = 1.05
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-20.48, -1.05, 0.78))
    direction = (Vector((-20.00, -0.02, 0.11)) - mfill_o.location).normalized()
    mfill_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col_stage.objects.link(mfill_o)


def make_aimed_camera(col, name, loc, target, lens=38.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.02
    cd.clip_end = 180.0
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
    Validate all 8 evaluated new meshes:
      - ALL 8: loose==0, degen==0, ngons==0, UV0 in [0..1], Col vertex color layer present.
      - ALL 4 WATERTIGHT MESHES (3 Hero Props + SM_FX_Domeng_PulbosCloudLobe):
        ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - Check exact target dimensions & grounding on every prop & VFX!
    """
    solid_names = {o.name for o in solid_objs}
    all_objs = list(solid_objs) + list(open_vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C12_DOMENG PROPS + VFX) ================")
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
                    if len(hit_samples) < 8:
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
            f"[MESH CENSUS] {ob.name:32s} tris={tris:5d} verts={verts:5d} "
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

        # Target bounds checks
        if ob.name == "SM_Prop_LubidRopeCoil":
            if abs(local_dims[0] - 0.240) > 0.025 or abs(local_dims[1] - 0.240) > 0.025 or abs(local_dims[2] - 0.088) > 0.014:
                failures.append(f"LubidRopeCoil dims off ~0.24x0.24x0.088m: {local_dims}")
        if ob.name == "SM_Prop_LubidHookEnd":
            if abs(local_dims[0] - 0.130) > 0.015 or abs(local_dims[1] - 0.160) > 0.015 or abs(local_dims[2] - 0.075) > 0.012:
                failures.append(f"LubidHookEnd dims off ~0.13x0.16x0.075m: {local_dims}")
        if ob.name == "SM_Prop_DomengPulbosBottle":
            if abs(bb_min[2]) > 0.001:
                failures.append(f"DomengPulbosBottle not grounded at Z=0: z_min={bb_min[2]}")
            if abs(local_dims[0] - 0.125) > 0.008 or abs(local_dims[1] - 0.078) > 0.008 or abs(local_dims[2] - 0.265) > 0.008:
                failures.append(f"DomengPulbosBottle dims off 0.125x0.078x0.265m: {local_dims}")
        if ob.name == "SM_FX_Domeng_PulbosCloudLobe":
            if abs(local_dims[0] - 2.000) > 0.12 or abs(local_dims[1] - 2.000) > 0.18:
                failures.append(f"PulbosCloudLobe diameter off ~2.0m: {local_dims}")
        if ob.name == "SM_FX_Domeng_KabayoSlamBurst":
            if abs(bb_min[2]) > 0.002:
                failures.append(f"KabayoSlamBurst not grounded at Z=0: z_min={bb_min[2]}")

        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "loose": loose, "degen": degen, "nonmanifold": nonmanifold,
            "flipped": flipped, "selfhit": selfhit, "local_dims": local_dims,
            "bb_min": bb_min, "bb_max": bb_max, "mats": mats,
        })
    print("======================================================================\n")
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
    'F': ["11111","10000","10000","11110","10000","10000","00000"],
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
    """Draw a crisp translucent warm-slate ribbon & bright text label onto an HxWx4 float32 RGBA image."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.05, 0.09, 0.16], dtype=np.float32) * 0.75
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
                        img_arr[py0:py1, px0:px1, :3] = (0.98, 0.99, 1.00)
        cx += 6 * scale


def render_qa_contact_sheet(cams_and_specs, out_png, pw=960, ph=540):
    """Render 4 EEVEE panels (with optional per-panel Q3 stand-in toggles) & composite 2x2 sheet."""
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

    q3_only_objs = [o for o in bpy.data.objects if o.name.startswith("Stage_Q3_")]

    panels = []
    for idx, (cam_obj, label, show_q3_standin) in enumerate(cams_and_specs):
        for o in q3_only_objs:
            o.hide_render = not show_q3_standin
            o.hide_viewport = not show_q3_standin
        bpy.context.view_layer.update()

        sc.camera = cam_obj
        tmp_p = os.path.join(tmp_dir, f"_tmp_domeng_vfx_p{idx + 1}.png")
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

    # Restore Q3 stand-ins to hidden so saved scene shows one clean Domeng
    for o in q3_only_objs:
        o.hide_render = True
        o.hide_viewport = True

    pad = 4
    full_w = pw * 2 + pad
    full_h = ph * 2 + pad
    canvas = np.zeros((full_h, full_w, 4), dtype=np.float32)
    canvas[:, :, :3] = 0.07
    canvas[:, :, 3] = 1.0

    canvas[ph + pad : full_h, 0:pw, :]           = panels[0]  # Top-Left: Panel 1
    canvas[ph + pad : full_h, pw + pad : full_w] = panels[1]  # Top-Right: Panel 2
    canvas[0:ph, 0:pw, :]                        = panels[2]  # Bottom-Left: Panel 3
    canvas[0:ph, pw + pad : full_w]              = panels[3]  # Bottom-Right: Panel 4

    out_img = bpy.data.images.new("QA_Domeng_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_domeng_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=DOMENG_BLEND)
    ensure_all_textures()

    # Keep only LOD0 visible on C12_Domeng & his slingshot/pouch/waist rope
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Domeng_Controller")
    col_vfx   = clear_collection("COL_FX_Domeng_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (EXACT Slot Names Matching Spec!)
    # --- Props 1 & 2: Hilahang Lubid Rope & Crimson Center Cloth Tie ---
    mat_abaca_rope   = make_vcol_pbr_mat(
        "AbacaRope", roughness=0.86, metallic=0.0, spec=0.14, sheen=0.28,
        noise_scale=68.0, bump_strength=0.22, bump_dist=0.0022,
        color_mod_lo=0.86, color_mod_hi=1.10, uv_stretch=(1.6, 1.6, 3.2),
    )
    mat_lubid_cloth  = make_vcol_pbr_mat(
        "LubidRedCloth", roughness=0.74, metallic=0.0, spec=0.18, sheen=0.42,
        noise_scale=88.0, bump_strength=0.09, bump_dist=0.0012,
        color_mod_lo=0.90, color_mod_hi=1.08, emit_strength=0.04,
    )

    # --- Prop 3: Iconic Giant Baby-Powder (Pulbos) Bottle ---
    mat_bottle_white = make_vcol_pbr_mat(
        "PulbosBottleWhite", roughness=0.34, metallic=0.0, spec=0.52,
        coat=0.35, coat_roughness=0.14, noise_scale=52.0, bump_strength=0.025, bump_dist=0.0006,
        color_mod_lo=0.96, color_mod_hi=1.03,
    )
    mat_cap_blue     = make_vcol_pbr_mat(
        "PulbosCapBlue", roughness=0.28, metallic=0.0, spec=0.58,
        coat=0.45, coat_roughness=0.10, noise_scale=60.0, bump_strength=0.02, bump_dist=0.0005,
        color_mod_lo=0.95, color_mod_hi=1.05,
    )
    mat_pulbos_label = make_vcol_pbr_mat(
        "PulbosLabel", roughness=0.42, metallic=0.0, spec=0.42,
        coat=0.25, coat_roughness=0.16, noise_scale=72.0, bump_strength=0.015, bump_dist=0.0004,
        color_mod_lo=0.97, color_mod_hi=1.03, emit_strength=0.05,
    )

    # --- Natural Sunlit-BRANCH VFX Materials ---
    mat_pulbos_cloud = make_pulbos_cloud_mat("PulbosCloudMat")
    mat_chalk_talcum = make_powdery_chalk_mat(
        "ChalkTalcumRing", core_rgb=COL_TALCUM_CORE, edge_rgb=COL_TALCUM_SKY,
        emit_strength=0.44, max_alpha=0.99,
    )
    mat_talcum_veil  = make_soft_ribbon_mist_mat(
        "TalcumMistVeil", roughness=0.72, emit_strength=0.42, max_alpha=0.74, noise_scale=4.0,
    )
    mat_chalk_crim   = make_powdery_chalk_mat(
        "ChalkCrimsonRing", core_rgb=COL_CRIMSON_CORE, edge_rgb=COL_CRIMSON_EDGE,
        emit_strength=0.44, max_alpha=0.99,
    )
    mat_breeze_arc   = make_soft_ribbon_mist_mat(
        "KineticBreezeArc", roughness=0.38, emit_strength=0.48, max_alpha=0.84, noise_scale=5.2,
    )
    mat_dust_cloud   = make_dust_cloud_mat("DustCloud")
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
    # 2. Build & Stage All 3 Watertight Hero Props (EXACT Scale 1.0!)
    #    Zone A (Macro Hero Props Showcase at X ~ -20.0m, 100% isolated from Q2/Q3/Q4!)
    # ------------------------------------------------------------------
    me_coil = build_lubid_rope_coil_mesh()
    ob_coil = spawn_obj(
        col_props, "SM_Prop_LubidRopeCoil", me_coil,
        [mat_abaca_rope, mat_lubid_cloth],
        # Tilted gently toward macro cam so 3 stacked braided loops + crimson center cloth tie shine!
        loc=(-20.22, -0.02, 0.068), rot_deg=(24.0, 0.0, -34.0), cast_shadow=True,
    )

    me_hook = build_lubid_hook_end_mesh()
    ob_hook = spawn_obj(
        col_props, "SM_Prop_LubidHookEnd", me_hook,
        [mat_abaca_rope, mat_lubid_cloth],
        # Dramatic 3/4 showcase angle displaying braided loop, monkey-fist, snug collar & BOTH fluttering red ribbons!
        loc=(-19.99, -0.09, 0.044), rot_deg=(18.0, -8.0, -110.0), cast_shadow=True,
    )

    me_bottle = build_domeng_pulbos_bottle_mesh()
    ob_bottle = spawn_obj(
        col_props, "SM_Prop_DomengPulbosBottle", me_bottle,
        [mat_bottle_white, mat_cap_blue, mat_pulbos_label],
        # Grounded cleanly at Z=0.000m, turned toward camera so silky cloud label & scalloped cap shine!
        loc=(-19.79, 0.02, 0.000), rot_deg=(0.0, 0.0, -16.0), cast_shadow=True,
    )

    # ------------------------------------------------------------------
    # 3. Build & Stage Watertight PulbosCloudLobe + 4 Organic Natural VFX Meshes (Scale 1.0!)
    # ------------------------------------------------------------------
    # Zone C (Q3 & Q4): Upgraded Powder Puff Ult Cloud Dome cleanly clear of Q2 (-5.75, 2.35)!
    pulbos_ctr = Vector((-5.75, 2.35, 0.000))

    me_cloud_lobe = build_pulbos_cloud_lobe_mesh()
    ob_cloud_lobe = spawn_obj(
        col_vfx, "SM_FX_Domeng_PulbosCloudLobe", me_cloud_lobe,
        [mat_pulbos_cloud],
        # Master lobe placed proudly as the central-back billowing crown puff of the Powder Puff dome!
        loc=(pulbos_ctr.x + 0.05, pulbos_ctr.y + 1.05, 1.32), rot_deg=(4.0, -5.0, 18.0), cast_shadow=False,
    )

    me_pulbos_perim = build_pulbos_perimeter_mesh()
    ob_pulbos_perim = spawn_obj(
        col_vfx, "SM_FX_Domeng_PulbosPerimeter", me_pulbos_perim,
        [mat_chalk_talcum, mat_talcum_veil],
        loc=(pulbos_ctr.x, pulbos_ctr.y, 0.000), rot_deg=(0.0, 0.0, 12.0), cast_shadow=False,
    )

    # Zone B (Q2 & Q4): KabayoSlamBurst right around C12_Domeng (0,0,0) + Reused Playhorse!
    me_kabayo_slam = build_kabayo_slam_burst_mesh()
    ob_kabayo_slam = spawn_obj(
        col_vfx, "SM_FX_Domeng_KabayoSlamBurst", me_kabayo_slam,
        [mat_dust_cloud, mat_chalk_crim, mat_breeze_arc],
        loc=(0.36, -0.05, 0.000), rot_deg=(0.0, 0.0, 14.0), cast_shadow=False,
    )

    # Zone D (Q4): LubidYankBurst cleanly to the right of KabayoSlamBurst (+4.55, -1.05)!
    me_lubid_yank = build_lubid_yank_burst_mesh()
    ob_lubid_yank = spawn_obj(
        col_vfx, "SM_FX_Domeng_LubidYankBurst", me_lubid_yank,
        [mat_chalk_crim, mat_breeze_arc, mat_dust_cloud],
        loc=(4.55, -1.05, 0.000), rot_deg=(0.0, 0.0, -24.0), cast_shadow=False,
    )

    # Zone E (Q4): GroundPreviewRing cleanly out in front on sunlit BRANCH street lane (-0.25, -5.55)!
    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Domeng_GroundPreviewRing", me_preview,
        [mat_chalk_talcum, mat_prev_wash],
        loc=(-0.25, -5.55, 0.000), rot_deg=(0.0, 0.0, 8.0), cast_shadow=False,
    )

    # ------------------------------------------------------------------
    # 4. REUSE EXISTING PLAYHORSE + Stage Linked-Mesh Action Instances in COL_Review_Stage
    # ------------------------------------------------------------------
    # 4a. Append existing SK_Prop_InflatableHorse_LOD0 (2K PBR!) right beside C12_Domeng!
    append_existing_playhorse(col_stage, loc=(0.76, -0.10, 0.000), yaw_deg=-28.0)

    # 4b. Lush Billowing Cluster of 8 Linked SM_FX_Domeng_PulbosCloudLobe puffs forming a joyful
    #     horseshoe talcum dome around Domeng in Zone C (leaving front opening clear for Q3 camera!)
    dome_lobe_specs = [
        # (dx, dy, z, scale_xyz, rot_deg)
        (-1.25,  0.65, 0.88, (0.96, 0.94, 0.90), (  6.0,  10.0,  42.0)),
        ( 1.28,  0.62, 0.92, (0.98, 0.92, 0.94), ( -8.0,  -6.0, 128.0)),
        (-1.55, -0.45, 0.62, (0.76, 0.78, 0.72), ( 12.0,  -4.0,  86.0)),
        ( 1.56, -0.42, 0.64, (0.78, 0.74, 0.74), ( -5.0,  14.0, 210.0)),
        (-0.82,  1.28, 1.58, (0.86, 0.84, 0.82), ( 10.0,   8.0, 162.0)),
        ( 0.88,  1.22, 1.62, (0.88, 0.86, 0.84), (-12.0,  -8.0, 295.0)),
        (-0.98, -1.18, 0.34, (0.50, 0.52, 0.42), (  4.0,   6.0,  55.0)),
        ( 1.05, -1.12, 0.36, (0.52, 0.48, 0.44), ( -6.0,  -8.0, 320.0)),
    ]
    for idx_l, (dx, dy, zz, sc_v, r_deg) in enumerate(dome_lobe_specs):
        lo = bpy.data.objects.new(f"Stage_PulbosDome_Lobe_{idx_l + 1:02d}", me_cloud_lobe)
        col_stage.objects.link(lo)
        lo.location = Vector((pulbos_ctr.x + dx, pulbos_ctr.y + dy, zz))
        lo.scale = Vector(sc_v)
        lo.rotation_euler = Euler(tuple(math.radians(a) for a in r_deg), 'XYZ')
        if hasattr(lo, "visible_shadow"):
            lo.visible_shadow = False

    # 4c. Q3-Only Stand-In of C12_Domeng holding his giant SM_Prop_DomengPulbosBottle right inside
    #     the Powder Puff cloud dome (visible ONLY in Q3; hidden in Q4 so only ONE Domeng stands in street!)
    domeng_q3_loc = Vector((pulbos_ctr.x + 0.02, pulbos_ctr.y - 0.38, 0.000))
    create_domeng_q3_stage_standin(col_stage, loc=domeng_q3_loc, yaw_deg=10.0)

    ob_q3_bottle = bpy.data.objects.new("Stage_Q3_Held_PulbosBottle", me_bottle)
    col_stage.objects.link(ob_q3_bottle)
    # Held playfully at right-hand height tilted slightly forward as if puffing talcum powder!
    ob_q3_bottle.location = Vector((domeng_q3_loc.x - 0.25, domeng_q3_loc.y - 0.14, 0.44))
    ob_q3_bottle.rotation_euler = Euler((math.radians(32.0), math.radians(-18.0), math.radians(-22.0)), 'XYZ')
    ob_q3_bottle.hide_viewport = True
    ob_q3_bottle.hide_render = True

    # 4d. Linked-Mesh Flying LubidHookEnd + Coil preview perched in LubidYankBurst for Q4 action!
    ob_stage_hook = bpy.data.objects.new("Stage_Action_LubidHookEnd", me_hook)
    col_stage.objects.link(ob_stage_hook)
    ob_stage_hook.location = Vector((4.55, -1.05, 0.56))
    ob_stage_hook.rotation_euler = Euler((math.radians(8.0), math.radians(14.0), math.radians(-150.0)), 'XYZ')
    ob_stage_hook.scale = Vector((1.65, 1.65, 1.65))  # Slight hero read boost at TPS street overview!

    # ------------------------------------------------------------------
    # 5. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Hero Props Close-Up — ALL 3 Hero Props uncropped + cap shaker dimples visible!
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-20.00, -0.82, 0.39), target=(-20.00, -0.02, 0.115), lens=42.5,
    )
    # Panel 2 (Top-Right): Existing SK_Prop_InflatableHorse_LOD0 (2K PBR) + C12_Domeng + KabayoSlamBurst (ZERO clutter!)
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_PlayhorseAndSlam",
        loc=(0.40, -4.55, 1.82), target=(0.38, -0.05, 0.36), lens=36.8,
    )
    # Panel 3 (Bottom-Left): Upgraded Powder Puff Ult Cloud Preview (100% uncropped perimeter + billowing dome!)
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_PulbosUlt",
        loc=(pulbos_ctr.x, pulbos_ctr.y - 6.05, 2.22), target=(pulbos_ctr.x, pulbos_ctr.y + 0.12, 0.78), lens=31.0,
    )
    # Panel 4 (Bottom-Right): Full TPS Sunlit BRANCH Street Overview (richly framed, 100% uncropped!)
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(-0.45, -14.20, 7.10), target=(-0.45, -1.25, 0.35), lens=28.5,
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

    # 7. Programmatic Mesh Census (ALL 4 Watertight Meshes = 0/0/0/0/0 + All 4 Open Organic VFX Clean!)
    solid_objs = [ob_coil, ob_hook, ob_bottle, ob_cloud_lobe]
    open_vfx_objs = [ob_pulbos_perim, ob_lubid_yank, ob_kabayo_slam, ob_preview]
    run_mesh_census(solid_objs, open_vfx_objs)

    # 8. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 9. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_specs = [
            (cam1, "1: HERO PROPS - LUBID ROPE COIL + HOOK END + PULBOS BOTTLE", False),
            (cam2, "2: REUSED PLAYHORSE (2K PBR) + C12 DOMENG + KABAYO SLAM BURST", False),
            (cam3, "3: POWDER PUFF ULT - DOMENG + PULBOS CLOUDS + PERIMETER", True),
            (cam4, "4: SUNLIT BRANCH STREET - FULL TPS C12 DOMENG KIT OVERVIEW", False),
        ]
        render_qa_contact_sheet(cams_and_specs, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C12_Domeng_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    ensure_all_textures()
    cams_and_specs = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],       "1: HERO PROPS - LUBID ROPE COIL + HOOK END + PULBOS BOTTLE", False),
        (bpy.data.objects["CAM_QA_2_PlayhorseAndSlam"],"2: REUSED PLAYHORSE (2K PBR) + C12 DOMENG + KABAYO SLAM BURST", False),
        (bpy.data.objects["CAM_QA_3_PulbosUlt"],       "3: POWDER PUFF ULT - DOMENG + PULBOS CLOUDS + PERIMETER", True),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"],  "4: SUNLIT BRANCH STREET - FULL TPS C12 DOMENG KIT OVERVIEW", False),
    ]
    render_qa_contact_sheet(cams_and_specs, render_qa_path)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--render-qa", type=str, default=None, help="Output PNG path for 2x2 EEVEE QA contact sheet")
    parser.add_argument("--render-only", action="store_true", help="Open saved .blend and only render QA contact sheet")
    args = parser.parse_args(argv)
    if args.render_only and args.render_qa:
        render_from_saved_blend(args.render_qa)
    else:
        build_domeng_props_vfx_master(render_qa_path=args.render_qa)
