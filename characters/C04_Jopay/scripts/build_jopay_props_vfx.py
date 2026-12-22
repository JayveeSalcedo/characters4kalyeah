"""
C04_Jopay (Defender — Sili-Tubig) — Authentic Filipino Props & Natural Water/Sili VFX Review Builder
Blender 5.3.0 EEVEE / AgX — Natural Atmospheric Magic, ZERO Sharp Polygons, ZERO AI Slop!

Builds 2 Hero Authentic Filipino Props (solid watertight manifold meshes with clean grip origins)
+ 6 Organic, Game-Ready Natural Water & Sili VFX Meshes (clean UV0 [0..1], zero n-gons/spikes)
staged alongside C04_Jopay on bright sunlit Escolta concrete:

Hero Props (Watertight Manifold, nonmanifold=0, flipped=0, selfhit=0, ngons=0):
  1. SM_Prop_Tabo               (~1,800 tris, origin at handle grip center, cup forward -Y):
     Traditional Filipino bright aqua-turquoise (#14C4BE) plastic water dipper (~13cm dia, ~11cm tall)
     with smooth flared rolled lip, curved ergonomic 12cm handle, 5 molded underside grip ribs,
     true pierced hanging eyelet hole, and translucent shimmering cool water inside!
  2. SM_Prop_SiliLabuyo         (~1,350 tris, origin at calyx/stem grip, fiery red tip forward -Y):
     Authentic Filipino Bird's-Eye Chili Pepper (~14cm stylized length, ~3.6cm base dia) with glossy
     tapered slightly curved crimson-scarlet pod, gentle organic lengthwise lobes, bright leafy-green
     5-petal calyx cap wrapping the base, and curved woody-green stem!

Natural Water & Sili VFX Meshes (UV0 [0..1], loose=0, degen=0, ngons=0):
  1. FX_Jopay_WaterSplashWave   (480-900 tris, r~2.4m) : 360-deg curling aqua-turquoise wave crest + feathered seafoam rim
  2. FX_Jopay_WaterDropletArc   (420-800 tris, r~2.0m) : 20 smooth plump teardrop water beads & soft mist bubbles arching 3D
  3. FX_Jopay_RescueRipplePool  (300-600 tris, r~1.35m): Concentric soft powdery aqua water-ripple rings + rising vapor curl veil
  4. FX_Jopay_CleanseAuraRing   (280-520 tris, r~0.72m, h~1.10m): Swirling aqua-mint water-ribbon & droplet halo ("COOL TUBIG!")
  5. FX_Jopay_SiliTagBurst      (320-620 tris, r~0.95m): Organic billowing fiery-coral & marigold chili-steam clouds + curling wisps
  6. FX_Jopay_FreezeLockRing    (280-520 tris, r~0.72m, h~0.85m): Warm chili-red & cream chalk ground ring + 2 helical steam-lock bands

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Review .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \
      --python build_jopay_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend (Metal GPU):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \
      --python build_jopay_props_vfx.py -- --render-only --render-qa /path/to/jopay_vfx_qa.png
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

BASE_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
JOPAY_DIR = os.path.join(BASE_DIR, "final characters", "C04_Jopay")
JOPAY_BLEND = os.path.join(JOPAY_DIR, "C04_Jopay.blend")
JOPAY_TEX_DIR = os.path.join(JOPAY_DIR, "Textures")
OUT_BLEND = os.path.join(JOPAY_DIR, "C04_Jopay_VFX_Review.blend")

# SM_Prop_Tabo Dimensions (Metres, origin = handle grip center, cup extends forward -Y)
TABO_CUP_CENTER_Y   = -123.0 * MM   # cup center ahead of handle grip center
TABO_RIM_RADIUS     = 65.0 * MM     # ~130mm cup outer diameter near top
TABO_LIP_RADIUS     = 69.5 * MM     # ~139mm smooth flared rolled lip OD
TABO_SPOUT_FLARE    = 17.5 * MM     # molded Filipino V/U pouring spout projection on -Y front rim!
TABO_SPOUT_TIP_Y    = TABO_CUP_CENTER_Y - TABO_LIP_RADIUS - TABO_SPOUT_FLARE  # -210.0mm exact spout mouth!
TABO_BASE_RADIUS    = 49.0 * MM     # ~98mm tapered rounded base OD
TABO_Z_TOP          = 15.0 * MM     # rolled lip crest
TABO_Z_BOT          = -95.0 * MM    # flat recessed base -> total height 110mm (~11cm)
TABO_WALL_THICK     = 3.2 * MM      # molded polypropylene wall thickness
TABO_HANDLE_TIP_Y   = 61.5 * MM     # handle spans ~-58.5mm .. +61.5mm = 120mm (~12cm)
TABO_EYELET_Y       = 46.0 * MM     # hanging eyelet center near handle tip
TABO_EYELET_R_OUT   = 15.5 * MM     # rounded paddle tip outer radius
TABO_EYELET_R_IN    = 5.6 * MM      # smooth hanging eyelet hole radius (~11.2mm dia)
TABO_WATER_Z        = -19.0 * MM    # shimmering cool water surface (~68% full, slosh clearance!)
TABO_WATER_CLEAR    = 3.3 * MM      # generous radial clearance for +/-16 deg live slosh tilt in Unity!

# SM_Prop_SiliLabuyo Dimensions (Metres, origin = calyx/stem grip, fiery red tip forward -Y)
SILI_POD_LEN        = 122.0 * MM    # glossy curved crimson chili pod forward along -Y (punchy TPS read!)
SILI_STEM_LEN       = 30.0 * MM     # curved upright woody-green pedicel backward along +Y -> ~15.2cm total
SILI_BASE_RADIUS    = 19.5 * MM     # ~39mm plump glossy chili shoulder diameter
SILI_CALYX_CLEAR    = 1.2 * MM      # snug non-intersecting botanical clearance over chili shoulder

# VFX Dimension Baselines (Metres)
WAVE_RADIUS         = 2.40
DROPLET_ARC_RADIUS  = 2.00
RESCUE_POOL_RADIUS  = 1.35
CLEANSE_AURA_RADIUS = 0.72
CLEANSE_AURA_HEIGHT = 1.02
SILI_BURST_RADIUS   = 0.94
FREEZE_RING_RADIUS  = 0.72
FREEZE_RING_HEIGHT  = 0.68

# Authentic Filipino Sili-Tubig Linear-RGB Palette (calibrated for Blender 5.3 AgX on sunlit concrete!)
# #14C4BE sRGB -> linear ~(0.007, 0.552, 0.515)
COL_TABO_AQUA       = (0.007, 0.552, 0.515)  # iconic playful Filipino aqua-turquoise plastic (#14C4BE)
COL_WATER_DEEP      = (0.002, 0.175, 0.345)  # rich deep tropical tubig teal (strong sunlit concrete contrast!)
COL_WATER_MID       = (0.005, 0.440, 0.545)  # vivid translucent aqua-turquoise splash body
COL_WATER_MINT      = (0.075, 0.830, 0.790)  # refreshing sunlit aqua-mint highlight
COL_SEAFOAM_PEARL   = (0.780, 0.980, 0.970)  # natural aerated bubbly seafoam crest

COL_SILI_DEEP       = (0.640, 0.012, 0.010)  # deep glossy ruby-crimson chili shoulder
COL_SILI_SCARLET    = (0.860, 0.024, 0.014)  # fiery bird's-eye chili crimson-scarlet
COL_SILI_TIP        = (0.980, 0.075, 0.016)  # bright sunlit scarlet-vermilion tip
COL_SILI_CALYX      = (0.055, 0.340, 0.032)  # fresh bright leafy-green 5-petal calyx cap
COL_SILI_STEM       = (0.125, 0.255, 0.038)  # natural curved woody-green stem
COL_SILI_SNIP       = (0.280, 0.240, 0.095)  # natural snipped woody stem end

COL_SPICE_CRIMSON   = (0.720, 0.010, 0.006)  # deep unmistakable fiery chili-red rim (stays crimson under AgX!)
COL_SPICE_CORAL     = (0.920, 0.078, 0.010)  # vivid fiery chili-coral body (zero washed-out peach!)
COL_SPICE_MARIGOLD  = (1.000, 0.440, 0.018)  # rich warm marigold spice glow highlight
COL_CHALK_CREAM     = (0.985, 0.920, 0.760)  # crisp powdery Filipino street-chalk (tisa) cream


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def smoothstep(edge0, edge1, x):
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
# Smooth Organic BMesh Helpers (ZERO Sharp Spikes, ZERO Degenerate Faces!)
# ---------------------------------------------------------------------------
def _set_face_uv_col(f, uv_layer, col_layer, uvs, vcol=(1.0, 1.0, 1.0, 1.0), smooth=True, mat_idx=0):
    f.smooth = smooth
    f.material_index = mat_idx
    for lp, uv_val in zip(f.loops, uvs):
        lp[uv_layer].uv = (clamp(uv_val[0], 0.0, 1.0), clamp(uv_val[1], 0.0, 1.0))
        if col_layer is not None:
            lp[col_layer] = vcol


def add_cupped_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                      vcol=(1.0, 1.0, 1.0, 1.0), mat_idx=0):
    """Silky 3-vert-wide (2 cross-quads) gently cupped 3D ribbon with clean UV0 [0..1]."""
    rings = []
    for (pos, w_dir, n_dir, u), w, cup in zip(spine_frames, widths, cup_depths):
        hw = max(0.008, w * 0.5)
        vl = bm.verts.new(pos - w_dir * hw)
        vm = bm.verts.new(pos + n_dir * cup)
        vr = bm.verts.new(pos + w_dir * hw)
        rings.append((vl, vm, vr, u))

    for i in range(len(rings) - 1):
        a0, a1, a2, u0 = rings[i]
        b0, b1, b2, u1 = rings[i + 1]
        for q, v_lo, v_hi in [((a0, b0, b1, a1), 0.0, 0.5), ((a1, b1, b2, a2), 0.5, 1.0)]:
            f = bm.faces.new(q)
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v_lo), (u1, v_lo), (u1, v_hi), (u0, v_hi)],
                             vcol=vcol, smooth=True, mat_idx=mat_idx)


def compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)), roll_rad_fn=None):
    """Build smooth continuous (pos, side_dir, normal_dir, u) frames along a 3D curve."""
    n = len(pts)
    frames = []
    prev_side = None
    for i, p in enumerate(pts):
        u = i / float(max(1, n - 1))
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        tang = p_next - p_prev
        if tang.length < 1e-6:
            tang = Vector((0.0, 1.0, 0.0))
        else:
            tang.normalize()

        up_hint = ref_up
        if abs(tang.dot(up_hint)) > 0.92:
            up_hint = Vector((1.0, 0.0, 0.0))

        side = tang.cross(up_hint)
        if side.length < 1e-6:
            side = Vector((1.0, 0.0, 0.0))
        else:
            side.normalize()

        if prev_side is not None and side.dot(prev_side) < 0.0:
            side = -side
        prev_side = side.copy()

        norm = side.cross(tang).normalized()
        if roll_rad_fn is not None:
            ang = roll_rad_fn(u)
            ca, sa = math.cos(ang), math.sin(ang)
            s_rot = side * ca + norm * sa
            n_rot = -side * sa + norm * ca
            side, norm = s_rot.normalized(), n_rot.normalized()

        frames.append((p, side, norm, u))
    return frames


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.072, z=0.018,
                         wobble_amp=0.010, seed=1.0, mat_idx=0, vcol=(1, 1, 1, 1)):
    """Organically hand-wobbled powdery street-chalk / water-ripple ground ribbon stroke."""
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
        env = math.sin(u * math.pi)
        wob = wobble_amp * env * (
            0.65 * math.sin(i * 0.95 + seed * 3.3) +
            0.35 * math.cos(i * 1.72 - seed * 1.9)
        )
        press = 0.88 + 0.16 * math.sin(i * 0.85 + seed * 4.7)
        end_taper = 0.44 + 0.56 * (math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.35)
        hw = max(0.008, width * 0.5 * press * end_taper)
        pc = p + perp * wob
        rings.append((bm.verts.new(pc - perp * hw), bm.verts.new(pc + perp * hw), u))

    for i in range(n - 1):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        if (a0.co - b0.co).length < 1e-5 and (a1.co - b1.co).length < 1e-5:
            continue
        f = bm.faces.new((a0, b0, b1, a1))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)


def add_plump_teardrop(bm, uv_layer, col_layer, center, fwd_dir, length, max_radius,
                       n_rad=6, n_rings=3, mat_idx=0, vcol=(1, 1, 1, 1)):
    """
    Smooth plump organic water teardrop oriented along fwd_dir (rounded plump leading drop head,
    gracefully tapered soft rounded tail — ZERO razor spikes!).
    With n_rad=6, n_rings=3 -> 2 quad bands (24 tris) + 2 polar caps (12 tris) = 36 tris!
    """
    fwd = fwd_dir.normalized()
    up_ref = Vector((0.0, 0.0, 1.0)) if abs(fwd.z) < 0.92 else Vector((1.0, 0.0, 0.0))
    right = fwd.cross(up_ref).normalized()
    up = right.cross(fwd).normalized()

    # Longitudinal stations: (s along fwd in [-0.55..+0.45], radius_factor, v_uv)
    # Plump bulbous rounded nose at +s, graceful softly rounded tail at -s
    if n_rings == 3:
        stations = [
            (-0.36, 0.42, 0.22),
            (-0.02, 0.88, 0.54),
            ( 0.28, 0.96, 0.80),
        ]
    else:
        stations = [
            (-0.24, 0.68, 0.30),
            ( 0.20, 0.96, 0.74),
        ]

    v_tail = bm.verts.new(center + fwd * (-0.56 * length))
    v_nose = bm.verts.new(center + fwd * ( 0.44 * length))

    rings = []
    for s_f, r_f, v_uv in stations:
        r = max_radius * r_f
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            p = center + fwd * (s_f * length) + right * (math.cos(th) * r) + up * (math.sin(th) * r)
            ring.append(bm.verts.new(p))
        rings.append((ring, v_uv))

    # Tail cap tris
    r0, v0 = rings[0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0 = k / float(n_rad)
        u1 = (k + 1) / float(n_rad)
        f = bm.faces.new((v_tail, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)

    # Middle quad bands
    for ri in range(len(rings) - 1):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0 = k / float(n_rad)
            u1 = (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vcol, smooth=True, mat_idx=mat_idx)

    # Nose cap tris
    rl, vl = rings[-1]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0 = k / float(n_rad)
        u1 = (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_nose))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)


def add_organic_cloud_puff(bm, uv_layer, col_layer, center, radii, rot_euler,
                           lobe_amp=0.14, seed=1.0, n_rad=6, n_rings=3,
                           mat_idx=0, vcol=(1, 1, 1, 1)):
    """
    Soft organic rounded billowing cloud puff or mist bubble (ZERO spikes!).
    With n_rad=6, n_rings=3 -> 36 tris; with n_rad=6, n_rings=2 -> 24 tris.
    """
    rm = rot_euler.to_matrix()
    rx, ry, rz = radii

    def displaced_pt(nx, ny, nz):
        # Gentle low-frequency pillow billow modulation
        ang = math.atan2(ny, nx)
        mod = 1.0 + lobe_amp * (
            0.60 * math.sin(ang * 3.0 + seed * 2.1 + nz * 2.4) +
            0.40 * math.cos(ang * 2.0 - seed * 1.7 + nz * 3.1)
        )
        local = Vector((nx * rx * mod, ny * ry * mod, nz * rz * mod))
        return center + (rm @ local)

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

    # Bottom cap
    r0, v0 = rings[0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)

    # Quad bands
    for ri in range(len(rings) - 1):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vcol, smooth=True, mat_idx=mat_idx)

    # Top cap
    rl, vl = rings[-1]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)


# ---------------------------------------------------------------------------
# HERO PROP 1: SM_Prop_Tabo (Traditional Filipino Plastic Water Dipper Shell)
# + SM_Prop_TaboWater (Independent Live-Slosh Water Meniscus)
# + FX_Jopay_TaboPourArc (Live Pouring Water-Sheet Ribbon from Spout Lip)
# ---------------------------------------------------------------------------
def _tabo_spout_weight(th):
    """Smooth V/U pouring-spout envelope centered at front rim (-Y, th = 1.5*pi), strictly 0 on handle side!"""
    diff = (th - 1.5 * math.pi + math.pi) % (2.0 * math.pi) - math.pi
    half_span = 0.56  # ~32 deg half-angle (~64 deg smooth ergonomic Filipino pouring lip!)
    if abs(diff) >= half_span:
        return 0.0
    w = 0.5 + 0.5 * math.cos((diff / half_span) * math.pi)
    return w ** 1.45


def build_tabo_mesh(name="ME_SM_Prop_Tabo"):
    """
    Authentic Filipino plastic water dipper (Tabo) — Pure Watertight Manifold Plastic Shell:
      - Origin (0, 0, 0) cleanly at handle grip center; cup extends forward along -Y!
      - Rounded tapered cylindrical scoop (~13cm dia, ~11cm tall) with smooth flared rolled lip,
        CRISP MOLDED V/U POURING SPOUT LIP on the front (-Y) rim, subtle embossed decorative
        reinforcement band around the upper cup, recessed molded base, ergonomic 12cm handle with
        raised thumb-rest saddle + 5 smooth molded underside grip ribs, and true pierced hanging eyelet!
      - Water meniscus is built separately in build_tabo_water_mesh() so Unity can slosh it dynamically!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    cy = TABO_CUP_CENTER_Y
    n_rad = 36  # crisp 10-deg radial cadence for ultra-smooth pouring spout curve!
    dth = (2.0 * math.pi) / float(n_rad)

    # Cup cross-section profile (r, z, v_uv, spout_r_add, spout_z_add)
    # Indices 12, 13, 14 are the upper +Y outer wall where the 2x2 quad handle collar joins seamlessly!
    # Notice: spout_r_add moves inner & outer walls in tandem preserving exact 3.2mm molded wall thickness!
    cup_profile = [
        (22.0 * MM, -91.6 * MM, 0.04,  0.0 * MM,  0.0 * MM),  # 0  inner bottom ring
        (40.5 * MM, -91.2 * MM, 0.08,  0.0 * MM,  0.0 * MM),  # 1  inner bottom corner start
        (45.2 * MM, -87.4 * MM, 0.12,  0.0 * MM,  0.0 * MM),  # 2  inner bottom corner fillet
        (47.4 * MM, -78.0 * MM, 0.16,  0.0 * MM,  0.0 * MM),  # 3  inner wall low
        (52.4 * MM, -52.0 * MM, 0.24,  1.2 * MM,  0.0 * MM),  # 4  inner wall mid-low
        (57.8 * MM, -24.0 * MM, 0.32,  4.2 * MM,  0.0 * MM),  # 5  inner wall mid-high
        (61.4 * MM,  -3.0 * MM, 0.38,  9.2 * MM,  0.8 * MM),  # 6  inner wall upper
        (63.6 * MM,  10.5 * MM, 0.44, 14.2 * MM,  2.2 * MM),  # 7  inner lip roll
        (66.5 * MM,  15.0 * MM, 0.48, 16.8 * MM,  2.8 * MM),  # 8  rolled lip crest (Z_TOP = +15mm, spout +17.8mm!)
        (69.5 * MM,  13.8 * MM, 0.51, 17.5 * MM,  1.8 * MM),  # 9  flared rolled lip outer edge (OD = 139mm!)
        (69.8 * MM,  10.0 * MM, 0.54, 16.0 * MM,  0.5 * MM),  # 10 flared lip outer turn
        (66.8 * MM,   7.2 * MM, 0.57, 12.6 * MM,  0.2 * MM),  # 11 rolled lip underside tuck
        (65.4 * MM,   4.8 * MM, 0.60,  9.4 * MM,  0.0 * MM),  # 12 outer wall handle collar TOP + embossed mold rib
        (64.4 * MM,  -5.5 * MM, 0.64,  6.2 * MM,  0.0 * MM),  # 13 outer wall handle collar MID + embossed mold band
        (62.2 * MM, -15.8 * MM, 0.68,  3.2 * MM,  0.0 * MM),  # 14 outer wall handle collar BOT
        (57.8 * MM, -42.0 * MM, 0.76,  1.2 * MM,  0.0 * MM),  # 15 outer wall mid-high
        (53.4 * MM, -70.0 * MM, 0.84,  0.0 * MM,  0.0 * MM),  # 16 outer wall mid-low
        (49.6 * MM, -88.4 * MM, 0.89,  0.0 * MM,  0.0 * MM),  # 17 outer bottom corner fillet
        (47.2 * MM, -94.0 * MM, 0.92,  0.0 * MM,  0.0 * MM),  # 18 outer bottom foot outer bevel
        (43.5 * MM, -95.0 * MM, 0.94,  0.0 * MM,  0.0 * MM),  # 19 outer bottom foot flat (Z_BOT = -95mm -> H=110mm!)
        (40.2 * MM, -93.2 * MM, 0.96,  0.0 * MM,  0.0 * MM),  # 20 recessed base inner step
        (22.0 * MM, -93.0 * MM, 0.98,  0.0 * MM,  0.0 * MM),  # 21 outer bottom inner ring
    ]

    v_in_ctr = bm.verts.new(Vector((0.0, cy, -91.6 * MM)))
    v_out_ctr = bm.verts.new(Vector((0.0, cy, -93.0 * MM)))

    cup_rings = []
    for ri, (r, z, v_uv, sp_r, sp_z) in enumerate(cup_profile):
        ring = []
        for k in range(n_rad):
            if ri == 13 and k == 0:
                ring.append(None)
                continue
            th = math.pi * 0.5 + k * dth
            sw = _tabo_spout_weight(th)
            rr = r + sp_r * sw
            zz = z + sp_z * sw
            x = math.cos(th) * rr
            y = cy + math.sin(th) * rr
            ring.append(bm.verts.new(Vector((x, y, zz))))
        cup_rings.append((ring, v_uv))

    # Inner bottom cap tris (facing +Z upward inside cup)
    r_in0, v_in0 = cup_rings[0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_in_ctr, r_in0[k], r_in0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u0, v_in0), (u1, v_in0)],
                         vcol=(0.80, 0.85, 0.88, 1.0), smooth=True, mat_idx=0)

    # Outer bottom cap tris (facing -Z downward outside cup)
    r_out0, v_out0 = cup_rings[-1]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_out_ctr, r_out0[kn], r_out0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 1.0), (u1, v_out0), (u0, v_out0)],
                         vcol=(0.78, 0.83, 0.86, 1.0), smooth=True, mat_idx=0)

    # Cup quad walls (skipping the 4 faces at ri in (12, 13) and k in (n_rad-1, 0) where handle joins!)
    for ri in range(len(cup_rings) - 1):
        ra, va = cup_rings[ri]
        rb, vb = cup_rings[ri + 1]
        if ri <= 3:
            vcol = (0.85, 0.90, 0.92, 1.0)
        elif 7 <= ri <= 10:
            vcol = (1.00, 1.00, 1.00, 1.0)  # bright sunlit rolled lip & spout crest
        elif ri == 11:
            vcol = (0.84, 0.90, 0.92, 1.0)  # crisp lip underside shadow tuck
        elif ri == 12:
            vcol = (0.99, 1.00, 1.00, 1.0)  # embossed upper decorative mold ring highlight
        elif ri == 14:
            vcol = (0.90, 0.94, 0.96, 1.0)  # subtle shadow below embossed band
        else:
            vcol = (0.96, 0.98, 0.99, 1.0)

        for k in range(n_rad):
            if ri in (12, 13) and k in (n_rad - 1, 0):
                continue
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u0, vb), (u1, vb), (u1, va)],
                             vcol=vcol, smooth=True, mat_idx=0)

    port_cup = [
        cup_rings[12][0][1],          # 0: tL (-X, top)
        cup_rings[12][0][0],          # 1: tM ( 0, top)
        cup_rings[12][0][n_rad - 1],  # 2: tR (+X, top)
        cup_rings[13][0][n_rad - 1],  # 3: mR (+X, mid)
        cup_rings[14][0][n_rad - 1],  # 4: bR (+X, bot)
        cup_rings[14][0][0],          # 5: bM ( 0, bot)
        cup_rings[14][0][1],          # 6: bL (-X, bot)
        cup_rings[13][0][1],          # 7: mL (-X, mid)
    ]

    # Ergonomic curved handle stations with raised thumb-rest saddle near cup + 5 smooth underside grip ribs!
    handle_stations = [
        (-53.5 * MM, -4.4 * MM, 13.6 * MM, 9.6 * MM, 10.8 * MM, 1.6 * MM, 1.6 * MM),  # reinforced gusset fillet
        (-46.5 * MM, -1.8 * MM, 13.2 * MM, 8.4 * MM,  8.5 * MM, 2.5 * MM, 1.5 * MM),  # molded thumb-rest ridge peak!
        (-38.0 * MM, -0.3 * MM, 12.6 * MM, 6.9 * MM,  7.1 * MM, 1.6 * MM, 1.3 * MM),  # thumb saddle valley
        (-30.0 * MM,  0.9 * MM, 12.8 * MM, 6.6 * MM,  8.8 * MM, 1.7 * MM, 2.1 * MM),  # Rib 1 crest
        (-24.5 * MM,  1.5 * MM, 12.9 * MM, 6.6 * MM,  6.3 * MM, 1.7 * MM, 1.0 * MM),  # Valley 1
        (-19.0 * MM,  2.0 * MM, 13.1 * MM, 6.6 * MM,  8.9 * MM, 1.7 * MM, 2.1 * MM),  # Rib 2 crest
        (-13.5 * MM,  2.3 * MM, 13.3 * MM, 6.6 * MM,  6.3 * MM, 1.7 * MM, 1.0 * MM),  # Valley 2
        ( -8.0 * MM,  2.4 * MM, 13.5 * MM, 6.6 * MM,  8.9 * MM, 1.7 * MM, 2.1 * MM),  # Rib 3 crest (near grip ctr)
        ( -2.5 * MM,  2.4 * MM, 13.6 * MM, 6.6 * MM,  6.3 * MM, 1.7 * MM, 1.0 * MM),  # Valley 3 (right at grip ctr!)
        (  3.0 * MM,  2.2 * MM, 13.7 * MM, 6.5 * MM,  8.8 * MM, 1.7 * MM, 2.0 * MM),  # Rib 4 crest
        (  8.5 * MM,  1.9 * MM, 13.8 * MM, 6.4 * MM,  6.2 * MM, 1.6 * MM, 1.0 * MM),  # Valley 4
        ( 14.0 * MM,  1.4 * MM, 13.9 * MM, 6.3 * MM,  8.5 * MM, 1.6 * MM, 1.9 * MM),  # Rib 5 crest
        ( 20.0 * MM,  0.7 * MM, 14.2 * MM, 6.0 * MM,  6.2 * MM, 1.4 * MM, 1.1 * MM),  # post-rib smooth palm taper
        ( 26.5 * MM, -0.1 * MM, 14.7 * MM, 5.6 * MM,  5.8 * MM, 1.1 * MM, 0.9 * MM),  # flare into eyelet paddle
    ]

    def make_handle_ring(y, zc, hw, ht, hb, ct, cb):
        w_corn = hw * 0.72
        return [
            bm.verts.new(Vector((-w_corn, y, zc + ht))),
            bm.verts.new(Vector((   0.0,  y, zc + ht + ct))),
            bm.verts.new(Vector(( w_corn, y, zc + ht))),
            bm.verts.new(Vector(( hw,     y, zc))),
            bm.verts.new(Vector(( w_corn, y, zc - hb))),
            bm.verts.new(Vector((   0.0,  y, zc - hb - cb))),
            bm.verts.new(Vector((-w_corn, y, zc - hb))),
            bm.verts.new(Vector((-hw,     y, zc))),
        ]

    handle_rings = [port_cup] + [make_handle_ring(*st) for st in handle_stations]

    # True pierced hanging eyelet paddle at y = TABO_EYELET_Y (+46mm)
    n_eye = 12
    eye_y0 = TABO_EYELET_Y
    eye_z0 = -0.8 * MM
    r_out = TABO_EYELET_R_OUT
    r_in  = TABO_EYELET_R_IN
    eh_t  = 5.2 * MM
    eh_b  = 5.4 * MM
    eye_prof = [
        (r_out * 0.88,  eh_t),
        (r_out,         0.0),
        (r_out * 0.88, -eh_b),
        (r_in  * 1.18, -eh_b * 0.86),
        (r_in,          0.0),
        (r_in  * 1.18,  eh_t * 0.86),
    ]
    dth_e = (2.0 * math.pi) / float(n_eye)
    eye_verts = []
    for k in range(n_eye):
        th = -math.pi * 0.5 - k * dth_e
        cx, cy_dir = math.cos(th), math.sin(th)
        y_elong = 1.05 if cy_dir > 0 else 0.96
        col_v = []
        for pi, (rr, zz) in enumerate(eye_prof):
            if k == 0 and pi == 1:
                col_v.append(None)
                continue
            col_v.append(bm.verts.new(Vector((cx * rr, eye_y0 + cy_dir * rr * y_elong, eye_z0 + zz))))
        eye_verts.append(col_v)

    for k in range(n_eye):
        kn = (k + 1) % n_eye
        u0, u1 = k / float(n_eye), (k + 1) / float(n_eye)
        for pi in range(6):
            pn = (pi + 1) % 6
            if k in (n_eye - 1, 0) and pi in (0, 1):
                continue
            v0, v1 = pi / 6.0, (pi + 1) / 6.0
            f = bm.faces.new((eye_verts[k][pi], eye_verts[kn][pi], eye_verts[kn][pn], eye_verts[k][pn]))
            vcol = (0.85, 0.90, 0.92, 1.0) if pi in (3, 4) else (0.98, 1.00, 1.00, 1.0)
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                             vcol=vcol, smooth=True, mat_idx=0)

    port_eye = [
        eye_verts[1][0],
        eye_verts[0][0],
        eye_verts[n_eye - 1][0],
        eye_verts[n_eye - 1][1],
        eye_verts[n_eye - 1][2],
        eye_verts[0][2],
        eye_verts[1][2],
        eye_verts[1][1],
    ]
    handle_rings.append(port_eye)

    n_h = len(handle_rings) - 1
    for i in range(n_h):
        ra = handle_rings[i]
        rb = handle_rings[i + 1]
        u0, u1 = i / float(n_h), (i + 1) / float(n_h)
        for j in range(8):
            jn = (j + 1) % 8
            v0, v1 = j / 8.0, (j + 1) / 8.0
            f = bm.faces.new((ra[j], ra[jn], rb[jn], rb[j]))
            vcol = (0.86, 0.92, 0.94, 1.0) if j in (4, 5) else (0.98, 1.00, 1.00, 1.0)
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                             vcol=vcol, smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_tabo_water_mesh(name="ME_SM_Prop_TaboWater"):
    """
    Independent Watertight Manifold Shimmering Water Meniscus for SM_Prop_Tabo!
    Local origin (0, 0, 0) = center of the water surface inside the tabo cup
    (parented/offset to (0, TABO_CUP_CENTER_Y, TABO_WATER_Z) in Blender & Unity!) so Unity
    can tilt and slosh the liquid surface smoothly with spring-pendulum physics without wall clipping!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # Inner cup radius at z = -19mm is ~58.5mm; r_wat = 54.4mm gives >4mm safe tilt clearance all around!
    r_wat = 54.4 * MM
    r_wat_bot = 51.5 * MM
    z_bot = -10.5 * MM
    n_w_rad = 24

    v_wt_ctr = bm.verts.new(Vector((0.0, 0.0, 1.6 * MM)))
    v_wb_ctr = bm.verts.new(Vector((0.0, 0.0, z_bot)))

    w_top_specs = [
        (r_wat * 0.34, -0.9 * MM),
        (r_wat * 0.68,  1.2 * MM),
        (r_wat * 1.00,  2.4 * MM),  # capillary meniscus curve up near cup wall!
    ]
    wt_rings = []
    for ri, (rr, zz) in enumerate(w_top_specs):
        ring = []
        for k in range(n_w_rad):
            th = (k / float(n_w_rad)) * 2.0 * math.pi
            slosh = (0.9 * MM) * math.sin(th * 2.0 + ri * 1.3) * (0.4 + 0.6 * (ri / 2.0))
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz + slosh))))
        wt_rings.append((ring, rr / r_wat))

    wb_ring = []
    for k in range(n_w_rad):
        th = (k / float(n_w_rad)) * 2.0 * math.pi
        wb_ring.append(bm.verts.new(Vector((math.cos(th) * r_wat_bot, math.sin(th) * r_wat_bot, z_bot))))

    r0, rf0 = wt_rings[0]
    for k in range(n_w_rad):
        kn = (k + 1) % n_w_rad
        a0 = (k / float(n_w_rad)) * 2.0 * math.pi
        a1 = ((k + 1) / float(n_w_rad)) * 2.0 * math.pi
        f = bm.faces.new((v_wt_ctr, r0[k], r0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5), (0.5 + 0.48 * rf0 * math.cos(a0), 0.5 + 0.48 * rf0 * math.sin(a0)),
                          (0.5 + 0.48 * rf0 * math.cos(a1), 0.5 + 0.48 * rf0 * math.sin(a1))],
                         vcol=(1, 1, 1, 1), smooth=True, mat_idx=0)

    for ri in range(len(wt_rings) - 1):
        ra, rfa = wt_rings[ri]
        rb, rfb = wt_rings[ri + 1]
        for k in range(n_w_rad):
            kn = (k + 1) % n_w_rad
            a0 = (k / float(n_w_rad)) * 2.0 * math.pi
            a1 = ((k + 1) / float(n_w_rad)) * 2.0 * math.pi
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5 + 0.48 * rfa * math.cos(a0), 0.5 + 0.48 * rfa * math.sin(a0)),
                              (0.5 + 0.48 * rfb * math.cos(a0), 0.5 + 0.48 * rfb * math.sin(a0)),
                              (0.5 + 0.48 * rfb * math.cos(a1), 0.5 + 0.48 * rfb * math.sin(a1)),
                              (0.5 + 0.48 * rfa * math.cos(a1), 0.5 + 0.48 * rfa * math.sin(a1))],
                             vcol=(1, 1, 1, 1), smooth=True, mat_idx=0)

    rt_out = wt_rings[-1][0]
    for k in range(n_w_rad):
        kn = (k + 1) % n_w_rad
        u0, u1 = k / float(n_w_rad), (k + 1) / float(n_w_rad)
        f_s = bm.faces.new((rt_out[k], wb_ring[k], wb_ring[kn], rt_out[kn]))
        _set_face_uv_col(f_s, uv_layer, col_layer,
                         [(u0, 0.9), (u0, 0.1), (u1, 0.1), (u1, 0.9)],
                         vcol=(0.8, 0.95, 1.0, 1.0), smooth=True, mat_idx=0)
        f_b = bm.faces.new((v_wb_ctr, wb_ring[kn], wb_ring[k]))
        _set_face_uv_col(f_b, uv_layer, col_layer,
                         [(0.5, 0.5), (u1, 0.0), (u0, 0.0)],
                         vcol=(0.8, 0.95, 1.0, 1.0), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_tabo_pour_arc_mesh(name="ME_FX_Jopay_TaboPourArc"):
    """
    Crisp Arched Pouring Water-Sheet Ribbon spilling directly out of SM_Prop_Tabo's front V-spout!
      - Local origin (0, 0, 0) sits right inside the tabo's front pouring lip mouth!
      - Arcs forward along -Y (0..0.52m) and drops gracefully along -Z (0..-0.34m) with natural gravity parabola!
      - Slot 0 (MAT_FX_Jopay_WaterWave): Silky translucent aqua-turquoise water pour sheet.
      - Slot 1 (MAT_FX_Jopay_Seafoam): Delicate frothy seafoam crest & leading splash droplets!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Primary Arched Pouring Water Sheet (14 segs x 2 cross-quads = 56 tris)
    segs = 14
    pts, ws, cs = [], [], []
    for i in range(segs + 1):
        u = i / float(segs)
        y = -0.52 * (u ** 0.90)
        z = 0.022 * math.sin(u * math.pi * 0.72) - 0.36 * (u ** 1.85)
        x = 0.012 * math.sin(u * math.pi * 1.4)
        pts.append(Vector((x, y, z)))
        # Narrow cohesive stream at spout mouth -> fans into refreshing ribbon sheet -> graceful taper
        w = lerp(0.036, 0.142, math.sin(clamp(u * 0.88 + 0.08, 0.0, 1.0) * math.pi) ** 0.72)
        if u > 0.82:
            w *= lerp(1.0, 0.38, (u - 0.82) / 0.18)
        ws.append(max(0.020, w))
        cs.append(0.018 * math.sin(u * math.pi))

    frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)))
    # Keep normal pointing outward/upward (+Z) so cupped sheet catches sunlight beautifully!
    fixed_frames = []
    for p, side, norm, u in frames:
        if side.x < 0.0:
            side = -side
        if norm.z < 0.0:
            norm = -norm
        fixed_frames.append((p, side, norm, u))
    add_cupped_ribbon(bm, uv_layer, col_layer, fixed_frames, ws, cs, mat_idx=0)

    # 2. Delicate Seafoam Crest Veil skimming slightly above the arched pour lip (12 segs = 48 tris)
    f_pts, f_ws, f_cs = [], [], []
    segs_f = 12
    for i in range(segs_f + 1):
        u = i / float(segs_f)
        y = -0.48 * (u ** 0.92) - 0.012
        z = 0.030 * math.sin(u * math.pi * 0.75) - 0.31 * (u ** 1.82) + 0.010
        x = -0.008 * math.sin(u * math.pi * 1.6)
        f_pts.append(Vector((x, y, z)))
        w = lerp(0.026, 0.098, math.sin(clamp(u, 0.04, 0.96) * math.pi) ** 0.75)
        f_ws.append(max(0.016, w))
        f_cs.append(0.014 * math.sin(u * math.pi))
    f_frames = []
    for p, side, norm, u in compute_frames_from_pts(f_pts, ref_up=Vector((0.0, 0.0, 1.0))):
        if side.x < 0.0:
            side = -side
        if norm.z < 0.0:
            norm = -norm
        f_frames.append((p, side, norm, u))
    add_cupped_ribbon(bm, uv_layer, col_layer, f_frames, f_ws, f_cs, mat_idx=1)

    # 3. 4 Crisp Plump Splash Droplets leaping playfully off the pour stream tip (4 x 24 = 96 tris -> Total ~200 tris!)
    drop_specs = [
        (Vector(( 0.055, -0.34, -0.14)), Vector(( 0.22, -0.78, -0.58)), 0.046, 0.016),
        (Vector((-0.062, -0.41, -0.20)), Vector((-0.24, -0.72, -0.65)), 0.044, 0.015),
        (Vector(( 0.028, -0.52, -0.31)), Vector(( 0.12, -0.64, -0.76)), 0.052, 0.017),
        (Vector((-0.026, -0.57, -0.37)), Vector((-0.10, -0.58, -0.81)), 0.042, 0.014),
    ]
    for pos, fwd, dlen, drad in drop_specs:
        add_plump_teardrop(
            bm, uv_layer, col_layer, pos, fwd, dlen, drad,
            n_rad=6, n_rings=2, mat_idx=1, vcol=(1, 1, 1, 1),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_SiliLabuyo (Glossy Fiery Pod) + SM_Prop_SiliCalyxStem
# (Independent Wiggling 5-Petal Cupped Calyx & Perky Upright Pedicel Stem!)
# ---------------------------------------------------------------------------
def _sili_pod_spine(u):
    """Authentic Philippine Siling Labuyo centerline: plump shoulder tapering into a proudly upturned fiery tip!"""
    y = lerp(2.0 * MM, -SILI_POD_LEN, u)
    # Proud upward bird's-eye chili arch (+22mm rise toward tip) + subtle natural organic side curl
    z = 22.0 * MM * (u ** 1.78) - 2.4 * MM * math.sin(u * math.pi)
    x = 6.2 * MM * (u ** 1.50) * math.sin(u * math.pi * 0.85)
    return Vector((x, y, z))


def _sili_pod_radius(u, th):
    """Plump rounded glossy shoulder (3.9cm dia = 19.5mm radius) tapering sleekly with 3 organic chili lobes."""
    if u < 0.16:
        base_r = SILI_BASE_RADIUS * (0.30 + 0.70 * math.sin((u / 0.16) * math.pi * 0.5) ** 0.70)
    else:
        t = (u - 0.16) / 0.84
        base_r = SILI_BASE_RADIUS * ((1.0 - t) ** 0.82) * (1.0 - 0.10 * t)
        if t > 0.91:
            tt = (t - 0.91) / 0.09
            base_r *= math.sqrt(max(0.08, 1.0 - 0.76 * tt * tt))
    lobe_env = math.sin(clamp(u, 0.0, 1.0) * math.pi) ** 0.72
    lobe = 1.0 + 0.068 * lobe_env * math.cos(3.0 * th + 0.50 * u) + 0.025 * lobe_env * math.sin(2.0 * th - 0.35 * u)
    return max(1.6 * MM, base_r * lobe)


def build_sili_labuyo_mesh(name="ME_SM_Prop_SiliLabuyo"):
    """
    Authentic Filipino Bird's-Eye Chili Pepper Pod (Sili Labuyo) — Pure Watertight Manifold Pod:
      - Origin (0, 0, 0) cleanly at calyx/stem grip; fiery glossy crimson-scarlet tip arches forward -Y & up +Z!
      - Green 5-petal calyx & curved pedicel stem are built separately in build_sili_calyx_stem_mesh()
        at the exact same (0,0,0) pivot so Unity can wiggle the stem independently with spring physics!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_rad = 24
    u_vals = [0.02, 0.05, 0.10, 0.16, 0.23, 0.31, 0.40, 0.49, 0.58, 0.67,
              0.75, 0.82, 0.88, 0.93, 0.965, 0.988]

    spine_pts = [_sili_pod_spine(u) for u in u_vals]
    raw_frames = compute_frames_from_pts(spine_pts, ref_up=Vector((0.0, 0.0, 1.0)))
    frames = []
    for p, side, norm, uf in raw_frames:
        if side.x < 0.0:
            side = -side
        if norm.z < 0.0:
            norm = -norm
        frames.append((p, side, norm, uf))

    v_base_pole = bm.verts.new(_sili_pod_spine(0.0) + Vector((0.0, 0.3 * MM, 0.0)))
    v_tip_pole  = bm.verts.new(_sili_pod_spine(1.0) + Vector((0.0, -0.9 * MM, 0.3 * MM)))

    pod_rings = []
    for (p, side, norm, _), u in zip(frames, u_vals):
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            rr = _sili_pod_radius(u, th)
            pt = p + side * (math.cos(th) * rr) + norm * (math.sin(th) * rr)
            ring.append(bm.verts.new(pt))
        pod_rings.append((ring, u))

    def pod_vcol(u):
        if u < 0.35:
            t = u / 0.35
            return (lerp(COL_SILI_DEEP[0], COL_SILI_SCARLET[0], t),
                    lerp(COL_SILI_DEEP[1], COL_SILI_SCARLET[1], t),
                    lerp(COL_SILI_DEEP[2], COL_SILI_SCARLET[2], t), 1.0)
        t = (u - 0.35) / 0.65
        return (lerp(COL_SILI_SCARLET[0], COL_SILI_TIP[0], t),
                lerp(COL_SILI_SCARLET[1], COL_SILI_TIP[1], t),
                lerp(COL_SILI_SCARLET[2], COL_SILI_TIP[2], t), 1.0)

    r0, u0 = pod_rings[0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        s0, s1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_base_pole, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (s0 + s1), 0.0), (s1, u0), (s0, u0)],
                         vcol=pod_vcol(0.0), smooth=True, mat_idx=0)

    for ri in range(len(pod_rings) - 1):
        ra, ua = pod_rings[ri]
        rb, ub = pod_rings[ri + 1]
        vc = pod_vcol(0.5 * (ua + ub))
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            s0, s1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, ua), (s1, ua), (s1, ub), (s0, ub)],
                             vcol=vc, smooth=True, mat_idx=0)

    rl, ul = pod_rings[-1]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        s0, s1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_tip_pole))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(s0, ul), (s1, ul), (0.5 * (s0 + s1), 1.0)],
                         vcol=pod_vcol(1.0), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_sili_calyx_stem_mesh(name="ME_SM_Prop_SiliCalyxStem"):
    """
    Independent Watertight Manifold 5-Petal Leafy-Green Cupped Calyx & Perky Curved Pedicel Stem!
      - Local origin (0, 0, 0) matches SM_Prop_SiliLabuyo exactly (snug 1.6mm non-intersecting botanical clearance!)
      - Enables springy live chili-stem wiggle in Unity without stretching the glossy red pod!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_cal = 30

    def petal_wave(th):
        w = 0.5 + 0.5 * math.cos(5.0 * th)
        return w ** 1.35

    def stem_spine(t):
        y = lerp(4.6 * MM, SILI_STEM_LEN, t)
        z = 15.0 * MM * (t ** 1.60)
        x = -5.8 * MM * (t ** 1.45)
        return Vector((x, y, z))

    cal_rings = []
    stem_t_specs = [
        (1.00, 3.6 * MM, 0.04, (*COL_SILI_SNIP, 1.0)),
        (0.94, 4.6 * MM, 0.08, (*COL_SILI_STEM, 1.0)),
        (0.76, 3.4 * MM, 0.16, (*COL_SILI_STEM, 1.0)),
        (0.52, 3.3 * MM, 0.26, (*COL_SILI_STEM, 1.0)),
        (0.28, 3.9 * MM, 0.36, (*COL_SILI_STEM, 1.0)),
        (0.06, 6.2 * MM, 0.46, (*COL_SILI_CALYX, 1.0)),
    ]
    v_stem_tip_pole = bm.verts.new(stem_spine(1.0) + Vector((-0.2 * MM, 1.0 * MM, 0.6 * MM)))

    st_ts = [s[0] for s in stem_t_specs]
    st_pts = [stem_spine(t) for t in st_ts]
    for idx, (t, rad, v_uv, vc) in enumerate(stem_t_specs):
        p = st_pts[idx]
        p_prev = stem_spine(min(1.0, t + 0.05))
        p_next = stem_spine(max(0.0, t - 0.05))
        tang = (p_next - p_prev).normalized()
        right = tang.cross(Vector((0.0, 0.0, 1.0))).normalized()
        if right.x < 0:
            right = -right
        up = right.cross(tang).normalized()
        if up.z < 0:
            up = -up
        ring = []
        for k in range(n_cal):
            th = (k / float(n_cal)) * 2.0 * math.pi
            rib = 1.0 + (0.09 * (1.0 - t)) * math.cos(5.0 * th)
            pt = p + right * (math.cos(th) * rad * rib) + up * (math.sin(th) * rad * rib)
            ring.append(bm.verts.new(pt))
        cal_rings.append((ring, v_uv, vc))

    sepal_stations = [
        (0.002, 0.008, 4.6 * MM, 0.0 * MM, 3.6 * MM, 0.52, 0.96),
        (0.028, 0.055, 4.0 * MM, 0.4 * MM, 1.2 * MM, 0.58, 1.00),
        (0.062, 0.135, 3.6 * MM, 1.2 * MM, 0.0 * MM, 0.65, 1.06),
        (0.095, 0.245, 3.2 * MM, 3.4 * MM, 0.0 * MM, 0.73, 1.15),  # crisp flared 5-tooth leafy calyx!
        (0.098, 0.250, 2.3 * MM, 2.8 * MM, 0.0 * MM, 0.77, 0.96),
        (0.088, 0.232, 1.7 * MM, 1.9 * MM, 0.0 * MM, 0.82, 0.78),
        (0.056, 0.125, 1.9 * MM, 0.4 * MM, 0.0 * MM, 0.87, 0.74),
        (0.020, 0.042, 2.2 * MM, 0.0 * MM, 1.0 * MM, 0.92, 0.70),
        (0.002, 0.005, 1.4 * MM, 0.0 * MM, 2.3 * MM, 0.96, 0.66),
    ]
    for st_idx, (u_lo, u_hi, r_off, lift, y_push, v_uv, c_sc) in enumerate(sepal_stations):
        ring = []
        for k in range(n_cal):
            th = (k / float(n_cal)) * 2.0 * math.pi
            pw = petal_wave(th)
            u_loc = lerp(u_lo, u_hi, pw)
            p_sp = _sili_pod_spine(u_loc)
            p0 = _sili_pod_spine(max(0.0, u_loc - 0.01))
            p1 = _sili_pod_spine(min(1.0, u_loc + 0.01))
            tang = (p1 - p0).normalized()
            right = tang.cross(Vector((0.0, 0.0, 1.0))).normalized()
            if right.x < 0.0:
                right = -right
            up = right.cross(tang).normalized()
            if up.z < 0.0:
                up = -up
            r_pod = _sili_pod_radius(u_loc, th)
            rr = (5.8 * MM) if st_idx == 8 else (r_pod + r_off + lift * (pw ** 1.2))
            pt = p_sp + Vector((0.0, y_push, 0.0)) + right * (math.cos(th) * rr) + up * (math.sin(th) * rr)
            ring.append(bm.verts.new(pt))
        vc = (
            clamp(COL_SILI_CALYX[0] * c_sc, 0.0, 1.0),
            clamp(COL_SILI_CALYX[1] * c_sc, 0.0, 1.0),
            clamp(COL_SILI_CALYX[2] * c_sc, 0.0, 1.0),
            1.0,
        )
        cal_rings.append((ring, v_uv, vc))

    v_cal_inner_pole = bm.verts.new(Vector((0.0, 4.6 * MM, 0.0)))

    r_st0, v_st0, vc_st0 = cal_rings[0]
    for k in range(n_cal):
        kn = (k + 1) % n_cal
        s0, s1 = k / float(n_cal), (k + 1) / float(n_cal)
        f = bm.faces.new((v_stem_tip_pole, r_st0[k], r_st0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (s0 + s1), 0.0), (s0, v_st0), (s1, v_st0)],
                         vcol=(*COL_SILI_SNIP, 1.0), smooth=True, mat_idx=0)

    for ri in range(len(cal_rings) - 1):
        ra, va, vca = cal_rings[ri]
        rb, vb, vcb = cal_rings[ri + 1]
        vc = tuple(0.5 * (vca[c] + vcb[c]) for c in range(4))
        for k in range(n_cal):
            kn = (k + 1) % n_cal
            s0, s1 = k / float(n_cal), (k + 1) / float(n_cal)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, va), (s0, vb), (s1, vb), (s1, va)],
                             vcol=vc, smooth=True, mat_idx=0)

    r_cl, v_cl, vc_cl = cal_rings[-1]
    for k in range(n_cal):
        kn = (k + 1) % n_cal
        s0, s1 = k / float(n_cal), (k + 1) / float(n_cal)
        f = bm.faces.new((r_cl[k], v_cal_inner_pole, r_cl[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(s0, v_cl), (0.5 * (s0 + s1), 1.0), (s1, v_cl)],
                         vcol=vc_cl, smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 1: FX_Jopay_WaterSplashWave (AAA Valorant-Clarity Breaking Wave Crest!)
# ---------------------------------------------------------------------------
def build_water_splash_wave_mesh(name="ME_FX_Jopay_WaterSplashWave"):
    """
    AAA De-Noised 360-deg Breaking Aqua-Turquoise Water Wave Crest (r ~2.40m, scales to 5.0m!):
      - Streamlined athletic breaking curl with 4 rhythmic organic swells (ZERO milky floatie donut!).
      - Lacy frothy seafoam crest lip perched strictly on the upper breaking curl.
      - Thin airy inner ripple ring at r ~1.72..1.90m leaving >65% clean open floor negative space
        so enemy & ally silhouettes remain 100% readable through the splash!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Sleek Athletic 360-deg Breaking Wave Wall (42 rad x 4 bands = 336 tris)
    n_rad = 42
    wave_prof = [
        (1.88, 0.015, 0.00),  # crisp grounded outer surge entry (wide open clean center!)
        (2.12, 0.165, 0.26),  # streamlined concave wave trough
        (2.34, 0.485, 0.58),  # athletic rising translucent wave wall
        (2.44, 0.625, 0.82),  # sharp curling outward breaking crest (r ~2.44m)
        (2.38, 0.445, 1.00),  # tapered forward curl lip
    ]

    def wave_swell(th):
        # Expressive 4-peak breaking splash swells (reads like lively splashed water, not a rigid ring!)
        r_sw = 1.0 + 0.042 * math.sin(th * 4.0 + 0.35) + 0.022 * math.cos(th * 2.0 - 0.8)
        z_sw = 1.0 + 0.24 * math.sin(th * 4.0 + 0.45) + 0.11 * math.cos(th * 3.0 - 0.5)
        return r_sw, z_sw

    w_rings = []
    for pi, (rb, zb, v_uv) in enumerate(wave_prof):
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            r_sw, z_sw = wave_swell(th)
            rr = rb * r_sw
            zz = zb * (1.0 if pi == 0 else z_sw)
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz))))
        w_rings.append((ring, v_uv))

    for pi in range(len(w_rings) - 1):
        ra, va = w_rings[pi]
        rb, vb = w_rings[pi + 1]
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=(1, 1, 1, 1), smooth=True, mat_idx=0)

    # 2. Razor-Crisp Lacy Seafoam Crest Ribbon perched tightly on the breaking curl (42 x 2 = 168 tris)
    foam_prof = [
        (2.28, 0.440, 0.00),
        (2.43, 0.655, 0.50),
        (2.48, 0.510, 1.00),
    ]
    f_rings = []
    for pi, (rb, zb, v_uv) in enumerate(foam_prof):
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            r_sw, z_sw = wave_swell(th)
            froth = 0.020 * math.sin(th * 7.0 + pi * 0.8)
            rr = rb * r_sw + froth * 0.55
            zz = zb * z_sw + froth
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz))))
        f_rings.append((ring, v_uv))

    for pi in range(len(f_rings) - 1):
        ra, va = f_rings[pi]
        rb, vb = f_rings[pi + 1]
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=(1, 1, 1, 1), smooth=True, mat_idx=1)

    # 3. Single Airy Ground-Skimming Inner Splash Ripple (r=1.62..1.84m, 32x1 = 64 tris -> 568 tris total!)
    # Leaves >65% of central footprint crystal-clear negative space!
    n_in = 32
    in_prof = [
        (1.62, 0.020, 0.00),
        (1.84, 0.048, 1.00),
    ]
    in_rings = []
    for pi, (rb, zb, v_uv) in enumerate(in_prof):
        ring = []
        for k in range(n_in):
            th = (k / float(n_in)) * 2.0 * math.pi
            rr = rb * (1.0 + 0.03 * math.sin(th * 4.0 + 0.4))
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zb))))
        in_rings.append((ring, v_uv))

    ra, va = in_rings[0]
    rb, vb = in_rings[1]
    for k in range(n_in):
        kn = (k + 1) % n_in
        u0, u1 = k / float(n_in), (k + 1) / float(n_in)
        f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                         vcol=(1, 1, 1, 1), smooth=True, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: FX_Jopay_WaterDropletArc (4 Dynamic Directional Splash Clusters!)
# ---------------------------------------------------------------------------
def build_water_droplet_arc_mesh(name="ME_FX_Jopay_WaterDropletArc"):
    """
    18 varied-scale plump teardrop water beads (12) & airy mist bubbles (6) grouped into
    4 lively directional splash plumes (aligned with the 4 wave swell crests!) instead of
    uniform polka-dots — crisp rhythm, clear negative space between clusters!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 4 directional splash plumes (each: 1 hero leading teardrop + 2 varied trailing droplets = 12 beads!)
    teardrop_specs = [
        # Plume 1 (~20 deg)
        (  18.0, 2.04, 0.96, -16.0, 0.30, 0.092),
        (  32.0, 1.72, 1.24,   6.0, 0.22, 0.068),
        (   6.0, 1.88, 0.72, -26.0, 0.19, 0.058),
        # Plume 2 (~112 deg)
        ( 110.0, 2.00, 0.92, -18.0, 0.29, 0.088),
        ( 124.0, 1.66, 1.28,  10.0, 0.21, 0.064),
        (  96.0, 1.82, 0.78, -24.0, 0.18, 0.056),
        # Plume 3 (~202 deg)
        ( 200.0, 2.02, 0.94, -15.0, 0.30, 0.090),
        ( 215.0, 1.68, 1.22,   8.0, 0.22, 0.066),
        ( 186.0, 1.86, 0.74, -25.0, 0.19, 0.058),
        # Plume 4 (~292 deg)
        ( 290.0, 1.98, 0.90, -18.0, 0.28, 0.086),
        ( 305.0, 1.64, 1.26,  12.0, 0.21, 0.065),
        ( 276.0, 1.84, 0.76, -24.0, 0.18, 0.056),
    ]
    for ang_d, rad, z, pitch_d, dlen, drad in teardrop_specs:
        th = math.radians(ang_d)
        pos = Vector((math.cos(th) * rad, math.sin(th) * rad, z))
        cp = math.cos(math.radians(pitch_d))
        sp = math.sin(math.radians(pitch_d))
        fwd = Vector((math.cos(th) * cp, math.sin(th) * cp, sp)).normalized()
        add_plump_teardrop(
            bm, uv_layer, col_layer, pos, fwd, dlen, drad,
            n_rad=7, n_rings=3, mat_idx=0, vcol=(1, 1, 1, 1),
        )

    # 6 Airy Mist Bubbles rising cleanly behind the plume crests
    bubble_specs = [
        (  26.0, 1.44, 1.12, 0.068),
        ( 116.0, 1.38, 1.18, 0.064),
        ( 158.0, 1.54, 1.02, 0.054),
        ( 208.0, 1.42, 1.14, 0.066),
        ( 298.0, 1.36, 1.20, 0.062),
        ( 342.0, 1.52, 1.04, 0.052),
    ]
    for idx, (ang_d, rad, z, br) in enumerate(bubble_specs):
        th = math.radians(ang_d)
        pos = Vector((math.cos(th) * rad, math.sin(th) * rad, z))
        add_organic_cloud_puff(
            bm, uv_layer, col_layer, pos,
            radii=(br, br * 1.04, br * 0.96),
            rot_euler=Euler((0.2 * idx, 0.3 * idx, th), 'XYZ'),
            lobe_amp=0.04, seed=2.0 + idx * 1.3, n_rad=7, n_rings=2,
            mat_idx=1, vcol=(1, 1, 1, 1),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: FX_Jopay_RescueRipplePool (Crisp 2-Ring Pool + 2 Sleek Vapor Wisps!)
# ---------------------------------------------------------------------------
def build_rescue_ripple_pool_mesh(name="ME_FX_Jopay_RescueRipplePool"):
    """
    De-noised concentric aqua-chalk water-ripple rings + sheer wet pool sheen +
    2 sleek delicate rising cooling-vapor curls (65% clean concrete negative space
    so kneeling Jopay and downed buddy read with zero clutter!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Crisp Aqua Water-Ripple Ring (r = 1.34m, 2 hand-drawn overlapping arcs)
    for q in range(2):
        base_deg = q * 180.0 + 12.0
        segs = 18
        pts = []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(base_deg + u * 158.0)
            r = RESCUE_POOL_RADIUS * (0.97 + 0.025 * math.sin(u * math.pi * 3.0 + q))
            pts.append((math.cos(th) * r, math.sin(th) * r))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.115, z=0.020, wobble_amp=0.010, seed=14.0 + q * 6.3, mat_idx=0,
        )

    # 2. Inner Refined Aqua-Mint Water-Ripple Ring (r = 0.88m, rotated 90 deg)
    for q in range(2):
        base_deg = q * 180.0 + 96.0
        segs = 14
        pts = []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(base_deg + u * 144.0)
            r = 0.88 * (1.0 + 0.020 * math.cos(u * math.pi * 2.0))
            pts.append((math.cos(th) * r, math.sin(th) * r))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.076, z=0.023, wobble_amp=0.008, seed=32.0 + q * 5.1, mat_idx=0,
        )

    # 3. Sheer Translucent Wet Pool Sheen Ring (r = 0.42m -> 1.28m, hollow center! = 96 tris)
    n_p = 24
    p_rads = [0.42, 0.86, 1.28]
    p_rings = []
    for ri, rr in enumerate(p_rads):
        ring = []
        for k in range(n_p):
            th = (k / float(n_p)) * 2.0 * math.pi
            zz = 0.014 + (0.008 if ri == 1 else 0.0)
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz))))
        p_rings.append((ring, rr / 1.28))

    for ri in range(len(p_rings) - 1):
        ra, rfa = p_rings[ri]
        rb, rfb = p_rings[ri + 1]
        for k in range(n_p):
            kn = (k + 1) % n_p
            a0 = (k / float(n_p)) * 2.0 * math.pi
            a1 = ((k + 1) / float(n_p)) * 2.0 * math.pi
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(0.5 + 0.49 * rfa * math.cos(a0), 0.5 + 0.49 * rfa * math.sin(a0)),
                 (0.5 + 0.49 * rfb * math.cos(a0), 0.5 + 0.49 * rfb * math.sin(a0)),
                 (0.5 + 0.49 * rfb * math.cos(a1), 0.5 + 0.49 * rfb * math.sin(a1)),
                 (0.5 + 0.49 * rfa * math.cos(a1), 0.5 + 0.49 * rfa * math.sin(a1))],
                vcol=(1, 1, 1, 1), smooth=True, mat_idx=1,
            )

    # 4. 2 Sleek Delicate Rising Water-Vapor Curl Wisps (2 x 12 segs x 2 = 96 tris -> ~320 tris total!)
    for k in range(2):
        ang0 = k * math.pi + 0.45
        segs = 12
        pts, ws, cs = [], [], []
        for i in range(segs + 1):
            u = i / float(segs)
            th = ang0 + u * math.radians(118.0)
            r = lerp(1.12, 0.80, u ** 0.85) + 0.05 * math.sin(u * math.pi * 2.0)
            z = 0.04 + 0.72 * (u ** 0.92)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.020, 0.19 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.65)))
            cs.append(0.045 * math.sin(u * math.pi))
        frames = []
        for i, p in enumerate(pts):
            u = i / float(segs)
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(segs, i + 1)]
            tang = (p_next - p_prev).normalized()
            rad_out = Vector((p.x, p.y, 0.0)).normalized()
            w_dir = (Vector((0.0, 0.0, 1.0)) * 0.84 + rad_out * 0.54)
            w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(rad_out) < 0.0:
                n_dir = -n_dir
            frames.append((p, w_dir, n_dir, u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=2)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: FX_Jopay_CleanseAuraRing (Sleek Crosshair-Safe "COOL TUBIG!" Halo!)
# ---------------------------------------------------------------------------
def build_cleanse_aura_ring_mesh(name="ME_FX_Jopay_CleanseAuraRing"):
    """
    Sleek refreshing swirling aqua-mint water-ribbon & droplet halo orbiting cleansed allies/Jopay
    during her 'COOL TUBIG!' buff — slim athletic ribbons keep TPS crosshair & sightlines 100% clear!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    for k, (ang0_deg, sweep_deg, z0, z1, r_base, max_w, mat_i) in enumerate([
        (  0.0, 300.0, 0.12, 0.88, 0.71, 0.185, 0),
        (180.0, 285.0, 0.18, 0.94, 0.65, 0.145, 1),
    ]):
        segs = 22 if k == 0 else 20
        pts, ws, cs = [], [], []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(ang0_deg + u * sweep_deg)
            r = r_base * (0.93 + 0.08 * math.sin(u * math.pi)) + 0.025 * math.sin(u * math.pi * 3.0)
            z = lerp(z0, z1, u) + 0.03 * math.sin(u * math.pi * 2.0)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.018, max_w * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.65)))
            cs.append(0.038 * math.sin(u * math.pi))

        frames = []
        for i, p in enumerate(pts):
            u = i / float(segs)
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(segs, i + 1)]
            tang = (p_next - p_prev).normalized()
            rad_out = Vector((p.x, p.y, 0.0)).normalized()
            w_dir = (Vector((0.0, 0.0, 1.0)) * 0.76 + rad_out * 0.65)
            w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(rad_out) < 0.0:
                n_dir = -n_dir
            frames.append((p, w_dir, n_dir, u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=mat_i)

    # Slim Refreshing Mint Halo Accent (16 segs = 64 tris)
    segs_h = 16
    h_pts, h_ws, h_cs = [], [], []
    for i in range(segs_h + 1):
        u = i / float(segs_h)
        th = math.radians(35.0 + u * 295.0)
        r = 0.56 + 0.04 * math.sin(u * math.pi * 2.0)
        z = 0.94 + 0.06 * math.sin(th + 0.5)
        h_pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
        h_ws.append(max(0.018, 0.125 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.60)))
        h_cs.append(0.028 * math.sin(u * math.pi))
    h_frames = []
    for i, p in enumerate(h_pts):
        u = i / float(segs_h)
        p_prev = h_pts[max(0, i - 1)]
        p_next = h_pts[min(segs_h, i + 1)]
        tang = (p_next - p_prev).normalized()
        rad_out = Vector((p.x, p.y, 0.0)).normalized()
        w_dir = (Vector((0.0, 0.0, 1.0)) * 0.55 + rad_out * 0.84)
        w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
        n_dir = w_dir.cross(tang).normalized()
        if n_dir.dot(rad_out) < 0.0:
            n_dir = -n_dir
        h_frames.append((p, w_dir, n_dir, u))
    add_cupped_ribbon(bm, uv_layer, col_layer, h_frames, h_ws, h_cs, mat_idx=1)

    # 5 Crisp Orbiting Water Droplets (5 x 24 = 120 tris -> ~352 tris total!)
    bead_specs = [
        (  30.0, 0.72, 0.30, 0.115, 0.040),
        ( 104.0, 0.68, 0.56, 0.108, 0.038),
        ( 176.0, 0.70, 0.76, 0.112, 0.039),
        ( 252.0, 0.66, 0.42, 0.110, 0.038),
        ( 324.0, 0.62, 0.92, 0.105, 0.036),
    ]
    for ang_d, rad, z, dlen, drad in bead_specs:
        th = math.radians(ang_d)
        pos = Vector((math.cos(th) * rad, math.sin(th) * rad, z))
        fwd = Vector((-math.sin(th) * 0.92, math.cos(th) * 0.92, 0.39)).normalized()
        add_plump_teardrop(
            bm, uv_layer, col_layer, pos, fwd, dlen, drad,
            n_rad=6, n_rings=2, mat_idx=2, vcol=(1, 1, 1, 1),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 5: FX_Jopay_SiliTagBurst (De-Noised Hollow-Center Fiery Spice Ring!)
# ---------------------------------------------------------------------------
def build_sili_tag_burst_mesh(name="ME_FX_Jopay_SiliTagBurst"):
    """
    AAA De-Noised Valorant-Style 'SILI!' Impact Burst (r ~0.94m, >60% open negative space!):
      - HOLLOW CENTER so the tagged enemy's head & mouth-fanning silhouette are NEVER buried in muddy orange smoke!
      - 3 airy staggered fiery-coral & marigold chili-steam ring puffs positioned cleanly at r ~0.46m (120 deg apart).
      - 3 razor-clean sweeping fiery crimson-to-marigold spice-wisp crescents flaring briskly outward to r ~0.94m.
      - 5 crisp glowing marigold-coral chili-oil spice sparks bursting cleanly off the outer arc!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. 3 Airy Staggered Open-Ring Chili-Steam Puffs (3 x 42 tris = 126 tris — ZERO heavy center mud blob!)
    puff_specs = [
        ( 0.44, -0.18,  0.14, 0.24, 0.21, 0.22, (-18,  26,  30), (*COL_SPICE_CORAL,    1.0), 1.4),
        (-0.38, -0.26,  0.22, 0.23, 0.20, 0.21, ( 22, -20, 145), (*COL_SPICE_CRIMSON,  1.0), 3.1),
        (-0.04,  0.46,  0.28, 0.22, 0.21, 0.20, (-14,  34, 260), (*COL_SPICE_MARIGOLD, 1.0), 5.6),
    ]
    for x, y, z, rx, ry, rz, rdeg, vc, sd in puff_specs:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer, Vector((x, y, z)),
            radii=(rx, ry, rz),
            rot_euler=Euler(tuple(math.radians(a) for a in rdeg), 'XYZ'),
            lobe_amp=0.14, seed=sd, n_rad=7, n_rings=3,
            mat_idx=0, vcol=vc,
        )

    # 2. 3 Crisp Sweeping Fiery Spice-Wisp Crescents arcing cleanly outward to r ~0.94m (3 x 48 = 144 tris)
    wisp_configs = [
        (  15.0,  0.08,  1.0),
        ( 135.0, -0.06, -1.0),
        ( 255.0,  0.10,  1.0),
    ]
    for ang0_d, z_bias, curl_sgn in wisp_configs:
        segs = 12
        pts, ws, cs = [], [], []
        ang0 = math.radians(ang0_d)
        for i in range(segs + 1):
            u = i / float(segs)
            th = ang0 + curl_sgn * (1.25 * u + 0.36 * math.sin(u * math.pi))
            r = lerp(0.32, SILI_BURST_RADIUS, u ** 0.78)
            z = z_bias * (1.0 - u) + 0.44 * (u ** 1.15) + 0.10 * math.sin(u * math.pi * 1.6)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.022, 0.21 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.62)))
            cs.append(0.048 * math.sin(u * math.pi))
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, s=curl_sgn: s * (0.35 + 0.78 * u),
        )
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=1)

    # 3. 5 Crisp Glowing Marigold-Scarlet Chili-Oil Sparks bursting off outer arc (5 x 28 = 140 tris -> 410 tris total!)
    bead_pts = [
        ( 0.78, -0.34,  0.42, 0.056),
        (-0.74,  0.28,  0.48, 0.052),
        ( 0.16,  0.76,  0.38, 0.054),
        (-0.34, -0.68,  0.34, 0.046),
        ( 0.48,  0.54,  0.54, 0.044),
    ]
    for idx, (x, y, z, br) in enumerate(bead_pts):
        add_organic_cloud_puff(
            bm, uv_layer, col_layer, Vector((x, y, z)),
            radii=(br, br * 1.06, br * 0.94),
            rot_euler=Euler((0.4 * idx, 0.6 * idx, 0.8 * idx), 'XYZ'),
            lobe_amp=0.05, seed=9.0 + idx, n_rad=7, n_rings=2,
            mat_idx=2, vcol=(*COL_SPICE_MARIGOLD, 1.0),
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 6: FX_Jopay_FreezeLockRing (Ankle-to-Knee Lock Protecting Headshot Silhouette!)
# ---------------------------------------------------------------------------
def build_freeze_lock_ring_mesh(name="ME_FX_Jopay_FreezeLockRing"):
    """
    Unmistakable AAA 'SILI!' Freeze-Root Ring (r = 0.72m, sleek ankle-to-knee h = 0.68m!):
      - Bold warm chili-red & cream street-chalk (tisa) ground lock circle (r = 0.72m & 0.50m)
      - 4 crisp cardinal lock ticks pointing inward ("FEET GLUED TO GROUND!")
      - 2 SLEEK low-profile helical chili-steam lock bands coiling strictly around ankles/knees (0.06..0.68m),
        leaving the frozen enemy's upper torso, mouth-fanning hands, and head 100% CLEAN & UNOBSTRUCTED!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Chili-Red Hand-Drawn Street-Chalk Ring (r = 0.72m)
    for q in range(2):
        base_deg = q * 180.0 + 10.0
        segs = 18
        pts = []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(base_deg + u * 160.0)
            r = FREEZE_RING_RADIUS * (0.98 + 0.022 * math.sin(u * math.pi * 2.0 + q))
            pts.append((math.cos(th) * r, math.sin(th) * r))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.128, z=0.018, wobble_amp=0.008, seed=21.0 + q * 7.1, mat_idx=0,
        )

    # 2. Inner Cream Street-Chalk Ring (r = 0.50m)
    for q in range(2):
        base_deg = q * 180.0 + 98.0
        segs = 14
        pts = []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(base_deg + u * 148.0)
            pts.append((math.cos(th) * 0.50, math.sin(th) * 0.50))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.082, z=0.022, wobble_amp=0.006, seed=43.0 + q * 5.7, mat_idx=1,
        )

    # 3. 4 Crisp Cardinal Chili-Chalk Inward Lock Ticks
    for k in range(4):
        ang = math.radians(k * 90.0 + 45.0)
        pts = []
        for i in range(5):
            u = i / 4.0
            r = lerp(0.71, 0.44, u)
            pts.append((math.cos(ang) * r, math.sin(ang) * r))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.064, z=0.025, wobble_amp=0.004, seed=67.0 + k * 3.9, mat_idx=0 if k % 2 == 0 else 1,
        )

    # 4. 2 Sleek Ankle-to-Knee Helical Chili-Steam Lock Bands (h = 0.06 -> 0.68m, slim 0.155/0.130m!)
    for k, (ang0_deg, z0, z1, r0, r1, max_w, mat_i) in enumerate([
        (  0.0, 0.06, FREEZE_RING_HEIGHT,        0.62, 0.48, 0.155, 2),
        (180.0, 0.11, FREEZE_RING_HEIGHT - 0.05, 0.57, 0.45, 0.130, 3),
    ]):
        segs = 24
        pts, ws, cs = [], [], []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(ang0_deg + u * 310.0)
            r = lerp(r0, r1, u) + 0.024 * math.sin(u * math.pi * 2.0)
            z = lerp(z0, z1, u) + 0.020 * math.sin(u * math.pi * 3.0)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.018, max_w * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.58)))
            cs.append(0.034 * math.sin(u * math.pi))

        frames = []
        for i, p in enumerate(pts):
            u = i / float(segs)
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(segs, i + 1)]
            tang = (p_next - p_prev).normalized()
            rad_out = Vector((p.x, p.y, 0.0)).normalized()
            w_dir = (Vector((0.0, 0.0, 1.0)) * 0.78 + rad_out * 0.62)
            w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(rad_out) < 0.0:
                n_dir = -n_dir
            frames.append((p, w_dir, n_dir, u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=mat_i)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# Blender 5.3 Materials — Authentic Filipino Props + Natural Water/Sili VFX
# ---------------------------------------------------------------------------
def make_tabo_plastic_mat(name="MAT_Prop_TaboPlastic"):
    """Bright playful Filipino aqua-turquoise (#14C4BE) molded polypropylene dipper plastic."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-460, 180)
    base = nt.nodes.new("ShaderNodeRGB"); base.location = (-460, 360)
    base.outputs["Color"].default_value = (*COL_TABO_AQUA, 1.0)

    mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
    mix_ao.location = (-80, 240); mix_ao.inputs["Factor"].default_value = 0.85
    nt.links.new(base.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(vcol.outputs["Color"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Subtle authentic polypropylene micro-texture & glossy playful sheen
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-720, -140)
    n_micro = nt.nodes.new("ShaderNodeTexNoise"); n_micro.location = (-460, -140)
    n_micro.inputs["Scale"].default_value = 42.0
    n_micro.inputs["Detail"].default_value = 4.0
    n_micro.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], n_micro.inputs["Vector"])

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (-180, -80)
    rmap.inputs["From Min"].default_value = 0.25; rmap.inputs["From Max"].default_value = 0.78
    rmap.inputs["To Min"].default_value = 0.20; rmap.inputs["To Max"].default_value = 0.30
    nt.links.new(n_micro.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (40, -240)
    bump.inputs["Strength"].default_value = 0.025; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(n_micro.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.14
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.008

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_tabo_water_mat(name="MAT_Prop_TaboWater"):
    """Translucent shimmering cool aqua water sitting inside SM_Prop_Tabo."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (700, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.05
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.90
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.95
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.03

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-780, 0)
    n_rip = nt.nodes.new("ShaderNodeTexNoise"); n_rip.location = (-500, 120)
    n_rip.inputs["Scale"].default_value = 18.0
    n_rip.inputs["Detail"].default_value = 4.0
    n_rip.inputs["Distortion"].default_value = 0.85
    nt.links.new(tc.outputs["UV"], n_rip.inputs["Vector"])

    # Cool sparkling aqua-mint caustic shimmer (rich pool-teal depth so it gleams crisply inside the tabo!)
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-200, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.22; ce[0].color = (*COL_WATER_DEEP, 1.0)
    ce[1].position = 0.62; ce[1].color = (*COL_WATER_MID, 1.0)
    c2 = cr.color_ramp.elements.new(0.84); c2.color = (*COL_SEAFOAM_PEARL, 1.0)
    nt.links.new(n_rip.outputs["Fac"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.24

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (80, -180)
    bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.004
    nt.links.new(n_rip.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Gentle Fresnel rim clarity -> slightly more opaque gleaming edges!
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-200, -40)
    lw.inputs["Blend"].default_value = 0.35
    amap = nt.nodes.new("ShaderNodeMapRange"); amap.location = (80, -40)
    amap.inputs["From Min"].default_value = 0.0; amap.inputs["From Max"].default_value = 1.0
    amap.inputs["To Min"].default_value = 0.62; amap.inputs["To Max"].default_value = 0.90
    nt.links.new(lw.outputs["Facing"], amap.inputs["Value"])
    nt.links.new(amap.outputs["Result"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sili_pod_mat(name="MAT_Prop_SiliPod"):
    """Glossy waxy fiery crimson-scarlet Sili Labuyo pod skin."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 220)
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-680, -140)
    n_wax = nt.nodes.new("ShaderNodeTexNoise"); n_wax.location = (-440, -140)
    n_wax.inputs["Scale"].default_value = 18.0
    n_wax.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_wax.inputs["Vector"])

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (-160, -60)
    rmap.inputs["From Min"].default_value = 0.25; rmap.inputs["From Max"].default_value = 0.78
    rmap.inputs["To Min"].default_value = 0.13; rmap.inputs["To Max"].default_value = 0.22
    nt.links.new(n_wax.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (60, -220)
    bump.inputs["Strength"].default_value = 0.04; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(n_wax.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.72
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.07
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.22
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.006
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.08

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sili_calyx_stem_mat(name="MAT_Prop_SiliCalyxStem"):
    """Fresh bright leafy-green 5-petal calyx cap & curved woody-green stem shader."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (300, 0)
    bsdf.inputs["Roughness"].default_value = 0.44
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.14
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.12

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 200)
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-740, -140)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-540, -140)
    mp.inputs["Scale"].default_value = (14.0, 3.0, 14.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    nf = nt.nodes.new("ShaderNodeTexNoise"); nf.location = (-320, -140)
    nf.inputs["Scale"].default_value = 16.0; nf.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], nf.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (40, -180)
    bump.inputs["Strength"].default_value = 0.09; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(nf.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_water_wave_mat(name="MAT_FX_Jopay_WaterWave"):
    """
    Natural curling aqua-turquoise water wave sheet shader (Blender 5.3 EEVEE BLENDED).
    - Deep cool tropical teal trough -> bright aqua-turquoise splash body -> frothy seafoam crest lip!
    - Flowing water-sheet noise streaks + glossy sunlit water specular + soft feathered V edges!
    """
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
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Flowing radial surge streaks along U/V so the wave reads as lively moving water, not a uniform wall!
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 180)
    mp.inputs["Scale"].default_value = (14.0, 2.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 180)
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Distortion"].default_value = 1.35
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    # Color ramp along V + subtle splash-streak modulation (rich deep tropical teal -> vivid turquoise -> mint crest!)
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 360)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.04; ce[0].color = (*COL_WATER_DEEP, 1.0)
    ce[1].position = 0.52; ce[1].color = (*COL_WATER_MID, 1.0)
    c2 = cr.color_ramp.elements.new(0.84); c2.color = (*COL_WATER_MINT, 1.0)
    c3 = cr.color_ramp.elements.new(0.96); c3.color = (*COL_SEAFOAM_PEARL, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])

    # Mix richer deep-teal splash streak troughs into the wave body for crystalline aquatic depth!
    deep_rgb = nt.nodes.new("ShaderNodeRGB"); deep_rgb.location = (-220, 540)
    deep_rgb.outputs["Color"].default_value = (*COL_WATER_DEEP, 1.0)
    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (80, 340)
    nt.links.new(noise.outputs["Fac"], cmix.inputs["Factor"])
    nt.links.new(deep_rgb.outputs["Color"], cmix.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.28

    # Smooth feathered V alpha (soft ground entry & soft curled lip, ZERO hard polygon seams!)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-340, -240)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0.0, 0.0, 0.0, 1)
    ve[1].position = 0.16; ve[1].color = (0.90, 0.90, 0.90, 1)
    v2 = rv.color_ramp.elements.new(0.72); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.90); v3.color = (0.85, 0.85, 0.85, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-220, 120)
    nmap.inputs["From Min"].default_value = 0.20; nmap.inputs["From Max"].default_value = 0.82
    nmap.inputs["To Min"].default_value = 0.64; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(rv.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = 0.84
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (220, -280)
    bump.inputs["Strength"].default_value = 0.16; bump.inputs["Distance"].default_value = 0.015
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_seafoam_mat(name="MAT_FX_Jopay_Seafoam"):
    """Aerated frothy pearl-aqua seafoam rim & ground surge wake (Blender 5.3 BLENDED)."""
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
    bsdf.inputs["Roughness"].default_value = 0.42

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -180)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Bubbly lacy seafoam pattern
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 160)
    mp.inputs["Scale"].default_value = (14.0, 2.8, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    n_foam = nt.nodes.new("ShaderNodeTexNoise"); n_foam.location = (-480, 160)
    n_foam.inputs["Scale"].default_value = 3.6
    n_foam.inputs["Detail"].default_value = 6.0
    n_foam.inputs["Distortion"].default_value = 0.90
    nt.links.new(mp.outputs["Vector"], n_foam.inputs["Vector"])

    fmap = nt.nodes.new("ShaderNodeMapRange"); fmap.location = (-240, 160)
    fmap.inputs["From Min"].default_value = 0.30; fmap.inputs["From Max"].default_value = 0.72
    fmap.inputs["To Min"].default_value = 0.22; fmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_foam.outputs["Fac"], fmap.inputs["Value"])

    # Aqua-mint edge -> crisp sunlit pearl seafoam crest
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-200, 360)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.12; ce[0].color = (*COL_WATER_MINT, 1.0)
    ce[1].position = 0.50; ce[1].color = (*COL_SEAFOAM_PEARL, 1.0)
    c2 = cr.color_ramp.elements.new(0.88); c2.color = (*COL_WATER_MINT, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.42

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -240)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.34; ve[1].color = (0.90, 0.90, 0.90, 1)
    v2 = rv.color_ramp.elements.new(0.55); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(1.00); v3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -80)
    nt.links.new(rv.outputs["Color"], m1.inputs[0])
    nt.links.new(fmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -80)
    m2.inputs[1].default_value = 0.78
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_water_droplet_mat(name="MAT_FX_Jopay_WaterDroplet", is_bubble=False):
    """Glossy sunlit sparkling aqua teardrop bead or airy pearlescent mist bubble."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (680, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.04 if not is_bubble else 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.02

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-360, 120)
    lw.inputs["Blend"].default_value = 0.42 if not is_bubble else 0.38

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-80, 220)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    if not is_bubble:
        # Deep jewel-like aqua center -> bright mint-pearl glossy Fresnel rim!
        ce[0].position = 0.10; ce[0].color = (*COL_WATER_DEEP, 1.0)
        ce[1].position = 0.52; ce[1].color = (*COL_WATER_MID, 1.0)
        c2 = cr.color_ramp.elements.new(0.86); c2.color = (*COL_SEAFOAM_PEARL, 1.0)
    else:
        ce[0].position = 0.15; ce[0].color = (*COL_WATER_MINT, 1.0)
        ce[1].position = 0.78; ce[1].color = (*COL_SEAFOAM_PEARL, 1.0)
    nt.links.new(lw.outputs["Facing"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.44 if not is_bubble else 0.56

    amap = nt.nodes.new("ShaderNodeMapRange"); amap.location = (40, -80)
    amap.inputs["From Min"].default_value = 0.0; amap.inputs["From Max"].default_value = 1.0
    if not is_bubble:
        amap.inputs["To Min"].default_value = 0.86; amap.inputs["To Max"].default_value = 0.98
    else:
        # Classic airy bubble: sheer aqua center, gleaming pearl rim!
        amap.inputs["To Min"].default_value = 0.34; amap.inputs["To Max"].default_value = 0.90
    nt.links.new(lw.outputs["Facing"], amap.inputs["Value"])
    nt.links.new(amap.outputs["Result"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_flow_ribbon_mat(name, edge_rgb, core_rgb, emit_strength=0.82, max_alpha=0.84,
                         u_taper=True, streak_scale_x=2.2, streak_scale_y=8.5, rough=0.36):
    """
    Silky organic flowing water-stream / cooling-vapor / chili-steam ribbon shader (Blender 5.3 BLENDED).
    - Stretched natural fluid/vapor filaments along U.
    - B-spline soft feathering to 0.0 at all edges (ZERO sharp polygon boundaries!).
    """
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
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 180)
    mp.inputs["Scale"].default_value = (streak_scale_x, streak_scale_y, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 180)
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 180)
    n_map.inputs["From Min"].default_value = 0.24; n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.42; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 380)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr.color_ramp.elements.new(0.90); c2.color = (*edge_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.28; ve[1].color = (0.86, 0.86, 0.86, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.72); v3.color = (0.86, 0.86, 0.86, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    if u_taper:
        ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-360, -60)
        ru.color_ramp.interpolation = 'B_SPLINE'
        ue = ru.color_ramp.elements
        ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
        ue[1].position = 0.14; ue[1].color = (1, 1, 1, 1)
        u2 = ru.color_ramp.elements.new(0.86); u2.color = (1, 1, 1, 1)
        u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
        nt.links.new(sep.outputs["X"], ru.inputs["Fac"])
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
        nt.links.new(ru.outputs["Color"], m1.inputs[0])
        nt.links.new(rv.outputs["Color"], m1.inputs[1])
        base_a = m1.outputs["Value"]
    else:
        base_a = rv.outputs["Color"]

    mw = nt.nodes.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.location = (100, -100)
    nt.links.new(base_a, mw.inputs[0])
    nt.links.new(n_map.outputs["Result"], mw.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (260, -100)
    ma.inputs[1].default_value = max_alpha
    nt.links.new(mw.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_pool_sheen_mat(name="MAT_FX_Jopay_WaterPoolSheen"):
    """Translucent cool aqua wet-sheen puddle disc beneath RescueRipplePool."""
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
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    vdist = nt.nodes.new("ShaderNodeVectorMath"); vdist.operation = 'DISTANCE'; vdist.location = (-640, -160)
    vdist.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vdist.inputs[0])

    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-360, -180)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.08; re[0].color = (0.0, 0.0, 0.0, 1)
    re[1].position = 0.24; re[1].color = (0.90, 0.90, 0.90, 1)
    r2 = rad_r.color_ramp.elements.new(0.40); r2.color = (0.70, 0.70, 0.70, 1)
    r3 = rad_r.color_ramp.elements.new(0.49); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    n_w = nt.nodes.new("ShaderNodeTexNoise"); n_w.location = (-640, 140)
    n_w.inputs["Scale"].default_value = 5.5; n_w.inputs["Detail"].default_value = 4.0
    n_w.inputs["Distortion"].default_value = 1.2
    nt.links.new(tc.outputs["UV"], n_w.inputs["Vector"])

    wmap = nt.nodes.new("ShaderNodeMapRange"); wmap.location = (-360, 140)
    wmap.inputs["From Min"].default_value = 0.25; wmap.inputs["From Max"].default_value = 0.80
    wmap.inputs["To Min"].default_value = 0.45; wmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_w.outputs["Fac"], wmap.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-120, 260)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.14; ce[0].color = (*COL_WATER_MINT, 1.0)
    ce[1].position = 0.44; ce[1].color = (*COL_WATER_DEEP, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.45

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -80)
    nt.links.new(rad_r.outputs["Color"], m1.inputs[0])
    nt.links.new(wmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -80)
    m2.inputs[1].default_value = 0.48
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.95, max_alpha=0.96):
    """Powdery Filipino street-chalk (tisa) / aqua-ripple ground stroke tuned for bright Escolta concrete."""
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
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-880, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-660, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise"); n_fine.location = (-640, 220)
    n_fine.inputs["Scale"].default_value = 30.0
    n_fine.inputs["Detail"].default_value = 7.0
    n_fine.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    n_stroke = nt.nodes.new("ShaderNodeTexNoise"); n_stroke.location = (-640, 20)
    n_stroke.inputs["Scale"].default_value = 3.4
    n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0])
    nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08; n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.50; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -240)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.24; ve[1].color = (0.94, 0.94, 0.94, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.76); v3.color = (0.94, 0.94, 0.94, 1)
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

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(rv.outputs["Color"], m1.inputs[0])
    nt.links.new(n_map.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sili_steam_cloud_mat(name="MAT_FX_Jopay_SiliSteamCloud"):
    """
    Velvety billowing fiery-coral & marigold chili-steam cloud puff shader (Blender 5.3 BLENDED).
    - Reads per-puff vertex color ('Col') blended with warm marigold sunlit highlights.
    - Soft Fresnel edge transparency (Facing -> soft feather to 0 at grazing silhouette!) so cloud puffs
      look genuinely billowy & gaseous, NEVER hard plastic spheres!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = True

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-560, 280)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-820, 0)
    n_cl = nt.nodes.new("ShaderNodeTexNoise"); n_cl.location = (-560, 40)
    n_cl.inputs["Scale"].default_value = 4.2
    n_cl.inputs["Detail"].default_value = 5.0
    n_cl.inputs["Distortion"].default_value = 0.90
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    # Warm glowing marigold highlight ONLY on upper billow crests so puffs stay fiery crimson-coral under AgX!
    marigold = nt.nodes.new("ShaderNodeRGB"); marigold.location = (-560, 440)
    marigold.outputs["Color"].default_value = (*COL_SPICE_MARIGOLD, 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 120)
    hmap.inputs["From Min"].default_value = 0.42; hmap.inputs["From Max"].default_value = 0.84
    hmap.inputs["To Min"].default_value = 0.00; hmap.inputs["To Max"].default_value = 0.52
    nt.links.new(n_cl.outputs["Fac"], hmap.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (-160, 280)
    nt.links.new(hmap.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(marigold.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.36

    # Soft cloud-puff Fresnel fade: dense rich billowing interior -> soft velvety feathered edge!
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-560, -220)
    lw.inputs["Blend"].default_value = 0.52

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-280, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.95, 0.95, 0.95, 1)  # facing camera = plump cloud body
    fe[1].position = 0.58; fe[1].color = (0.68, 0.68, 0.68, 1)
    f2 = f_ramp.color_ramp.elements.new(0.92); f2.color = (0.04, 0.04, 0.04, 1)  # soft velvety silhouette!
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-260, 20)
    nmap.inputs["From Min"].default_value = 0.22; nmap.inputs["From Max"].default_value = 0.78
    nmap.inputs["To Min"].default_value = 0.62; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_cl.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = 0.90
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_spice_bead_mat(name="MAT_FX_Jopay_SpiceBead"):
    """Warm glossy glowing marigold-coral chili-oil spice droplet."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (560, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (240, 0)
    bsdf.inputs["Base Color"].default_value = (*COL_SPICE_CORAL, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*COL_SPICE_MARIGOLD, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Jopay Texture Relink + Sunlit Escolta Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_jopay_textures():
    """Verify C04_Jopay textures resolve cleanly so Jopay renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(JOPAY_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


def build_sunlit_escolta_stage(col_stage):
    """
    Bright sunlit Escolta / Branch concrete floor + warm Manila afternoon sun + tropical sky dome.
    Designed to honestly stress-test daylight readability of water & sili VFX!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hs = 16.0
    v0 = bm.verts.new(Vector((-hs, -hs, 0.0)))
    v1 = bm.verts.new(Vector(( hs, -hs, 0.0)))
    v2 = bm.verts.new(Vector(( hs,  hs, 0.0)))
    v3 = bm.verts.new(Vector((-hs,  hs, 0.0)))
    f = bm.faces.new((v0, v1, v2, v3))
    for lp, uv_val in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_layer].uv = uv_val
    me = bpy.data.meshes.new("ME_Stage_SunlitEscoltaConcrete")
    bm.to_mesh(me); bm.free()

    mat_floor = bpy.data.materials.new("MAT_Stage_SunlitEscoltaConcrete")
    if not mat_floor.node_tree:
        mat_floor.use_nodes = True
    nt = mat_floor.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (680, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (360, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-780, 0)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.location = (-520, 160)
    n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 8.0; n1.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])

    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.location = (-520, -100)
    n2.inputs["Scale"].default_value = 18.0; n2.inputs["Detail"].default_value = 6.0; n2.inputs["Roughness"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])

    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'FLOAT'; mix_n.location = (-260, 100)
    mix_n.inputs["Factor"].default_value = 0.35
    nt.links.new(n1.outputs["Fac"], mix_n.inputs["A"])
    nt.links.new(n2.outputs["Fac"], mix_n.inputs["B"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-40, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.25; ce[0].color = (0.40, 0.35, 0.28, 1.0)
    ce[1].position = 0.78; ce[1].color = (0.54, 0.48, 0.39, 1.0)
    nt.links.new(mix_n.outputs["Result"], cr.inputs["Fac"])

    # Subtle authentic Escolta sunlit concrete sidewalk slab expansion joints (2.4m x 2.4m tiles!)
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
    mix_slab.location = (160, 100); mix_slab.inputs["Factor"].default_value = 0.72
    nt.links.new(cr.outputs["Color"], mix_slab.inputs["A"])
    nt.links.new(brick.outputs["Color"], mix_slab.inputs["B"])
    nt.links.new(mix_slab.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (100, -180)
    bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ob_floor = bpy.data.objects.new("Stage_SunlitEscoltaConcrete", me)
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

    # Afternoon Manila Sun + Cool Sky Bounce + Gentle Rim
    sun_d = bpy.data.lights.new("LGT_Sun_ManilaAfternoon", type='SUN')
    sun_d.energy = 4.2
    sun_d.color = (1.00, 0.93, 0.80)
    sun_d.angle = math.radians(2.8)
    sun_o = bpy.data.objects.new("LGT_Sun_ManilaAfternoon", sun_d)
    sun_o.rotation_euler = Euler((math.radians(48.0), math.radians(-18.0), math.radians(32.0)), 'XYZ')
    col_stage.objects.link(sun_o)

    fill_d = bpy.data.lights.new("LGT_Fill_SkyBounce", type='AREA')
    fill_d.energy = 140.0
    fill_d.color = (0.76, 0.88, 1.00)
    fill_d.size = 6.5
    fill_o = bpy.data.objects.new("LGT_Fill_SkyBounce", fill_d)
    fill_o.location = Vector((-4.5, -5.5, 4.8))
    fill_o.rotation_euler = Euler((math.radians(52.0), 0.0, math.radians(-38.0)), 'XYZ')
    col_stage.objects.link(fill_o)


def make_aimed_camera(col, name, loc, target, lens=38.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.03
    cd.clip_end = 120.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    direction = (Vector(target) - Vector(loc)).normalized()
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(co)
    return co


# ---------------------------------------------------------------------------
# Programmatic Mesh Census (AGENTS.md Section 6 — Solid Manifold + VFX!)
# ---------------------------------------------------------------------------
def run_mesh_census(prop_objs, vfx_objs):
    """
    Validate all 8 evaluated meshes:
      - ALL 8: loose==0, degen==0, ngons==0, UV0 in [0..1], evaluated tri budget & local dimensions.
      - SOLID HERO PROPS (SM_Prop_Tabo, SM_Prop_SiliLabuyo): ALSO assert nonmanifold==0, flipped==0, selfhit==0!
    """
    budgets = {
        "SM_Prop_Tabo":             (1100, 3400),
        "SM_Prop_TaboWater":        (120,  480),
        "SM_Prop_SiliLabuyo":       (450,  1400),
        "SM_Prop_SiliCalyxStem":    (550,  1600),
        "FX_Jopay_TaboPourArc":     (120,  360),
        "FX_Jopay_WaterSplashWave": (480,  900),
        "FX_Jopay_WaterDropletArc": (420,  800),
        "FX_Jopay_RescueRipplePool":(240,  580),
        "FX_Jopay_CleanseAuraRing": (240,  520),
        "FX_Jopay_SiliTagBurst":    (280,  580),
        "FX_Jopay_FreezeLockRing":  (280,  520),
    }
    solid_names = {o.name for o in prop_objs}
    all_objs = list(prop_objs) + list(vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C04_JOPAY PROPS + VFX) ================")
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
        nonmanifold = sum(1 for e in bm.edges if not e.is_manifold) if is_solid else -1
        flipped     = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous) if is_solid else -1
        selfhit     = -1
        if is_solid:
            tree = BVHTree.FromBMesh(bm, epsilon=1e-5)
            # Exclude adjacent-face pairs that share a vertex/edge (BVHTree.overlap includes touching faces on same mesh)
            raw_overlaps = tree.overlap(tree)
            bm.faces.ensure_lookup_table()
            real_hits = 0
            for i0, i1 in raw_overlaps:
                if i0 >= i1:
                    continue
                f0, f1 = bm.faces[i0], bm.faces[i1]
                if not (set(f0.verts) & set(f1.verts)):
                    real_hits += 1
            selfhit = real_hits

        uv_layer = bm.loops.layers.uv.active
        uv_ok = uv_layer is not None
        u_min, u_max, v_min, v_max = 1e9, -1e9, 1e9, -1e9
        if uv_ok:
            for f in bm.faces:
                for lp in f.loops:
                    u, v = lp[uv_layer].uv
                    u_min = min(u_min, u); u_max = max(u_max, u)
                    v_min = min(v_min, v); v_max = max(v_max, v)

        xs = [v.co.x for v in bm.verts]
        ys = [v.co.y for v in bm.verts]
        zs = [v.co.z for v in bm.verts]
        local_dims = [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3), round(max(zs) - min(zs), 3)]

        bm.free()
        ev.to_mesh_clear()

        lo_b, hi_b = budgets[ob.name]
        in_budget = (lo_b <= tris <= hi_b)
        solid_str = f"nonman={nonmanifold} flip={flipped} selfhit={selfhit}" if is_solid else "open_vfx=OK"
        print(
            f"[MESH CENSUS] {ob.name:26s} tris={tris:4d} ({lo_b}-{hi_b}) verts={verts:4d} "
            f"ngons={ngons} loose={loose} degen={degen} {solid_str} "
            f"uv0=[{u_min:.2f}..{u_max:.2f},{v_min:.2f}..{v_max:.2f}] dims={local_dims}"
        )

        assert loose == 0 and degen == 0, f"FAILED loose/degen on {ob.name}: loose={loose}, degen={degen}"
        assert ngons == 0, f"FAILED ngons on {ob.name}: ngons={ngons}"
        assert uv_ok, f"Missing UV0 on {ob.name}"
        assert -1e-4 <= u_min and u_max <= 1.0001 and -1e-4 <= v_min and v_max <= 1.0001, (
            f"UV0 OOB on {ob.name}: [{u_min},{u_max}] x [{v_min},{v_max}]"
        )
        assert in_budget, f"Poly budget FAILED on {ob.name}: tris={tris} not in [{lo_b}, {hi_b}]"
        if is_solid:
            assert (nonmanifold, flipped, selfhit) == (0, 0, 0), (
                f"Solid manifold FAILED on {ob.name}: nonmanifold={nonmanifold}, flipped={flipped}, selfhit={selfhit}"
            )
        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "loose": loose, "degen": degen, "nonmanifold": nonmanifold,
            "flipped": flipped, "selfhit": selfhit, "local_dims": local_dims,
        })
    print("=====================================================================\n")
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
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def stamp_label(img_arr, text, x0, y_top, scale=2):
    """Draw a crisp translucent dark ribbon & bright text label onto an HxWx4 float32 RGBA image."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.04, 0.06, 0.09], dtype=np.float32) * 0.75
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
                        img_arr[py0:py1, px0:px1, :3] = (0.98, 0.96, 0.88)
        cx += 6 * scale


def render_qa_contact_sheet(cams_and_labels, out_png, pw=960, ph=540):
    """Render 4 EEVEE panels & composite into a crisp 2x2 QA contact sheet (1920x1080)."""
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
    os.makedirs(tmp_dir, exist_ok=True)
    panels = []
    for idx, (cam_obj, label) in enumerate(cams_and_labels):
        sc.camera = cam_obj
        tmp_p = os.path.join(tmp_dir, f"_tmp_jopay_vfx_p{idx + 1}.png")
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

    out_img = bpy.data.images.new("QA_Jopay_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_jopay_props_vfx_review(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=JOPAY_BLEND)
    ensure_jopay_textures()

    # Keep only LOD0 visible on C04_Jopay & her hip props
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Jopay_SiliTubig")
    col_vfx   = clear_collection("COL_FX_Jopay_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Authentic Filipino Sili-Tubig Palette!)
    mat_tabo_plastic = make_tabo_plastic_mat("MAT_Prop_TaboPlastic")
    mat_tabo_water   = make_tabo_water_mat("MAT_Prop_TaboWater")
    mat_sili_pod     = make_sili_pod_mat("MAT_Prop_SiliPod")
    mat_sili_calyx   = make_sili_calyx_stem_mat("MAT_Prop_SiliCalyxStem")

    mat_water_wave   = make_water_wave_mat("MAT_FX_Jopay_WaterWave")
    mat_seafoam      = make_seafoam_mat("MAT_FX_Jopay_Seafoam")
    mat_water_drop   = make_water_droplet_mat("MAT_FX_Jopay_WaterDroplet", is_bubble=False)
    mat_mist_bubble  = make_water_droplet_mat("MAT_FX_Jopay_MistBubble",   is_bubble=True)

    mat_water_ribbon = make_flow_ribbon_mat(
        "MAT_FX_Jopay_WaterRibbon",
        edge_rgb=COL_WATER_DEEP, core_rgb=COL_WATER_MINT,
        emit_strength=0.48, max_alpha=0.92, u_taper=True, streak_scale_x=2.2, streak_scale_y=8.5, rough=0.18,
    )
    mat_mint_ribbon  = make_flow_ribbon_mat(
        "MAT_FX_Jopay_MintRibbon",
        edge_rgb=COL_WATER_MID, core_rgb=COL_WATER_MINT,
        emit_strength=0.54, max_alpha=0.90, u_taper=True, streak_scale_x=2.0, streak_scale_y=7.5, rough=0.22,
    )
    mat_vapor_veil   = make_flow_ribbon_mat(
        "MAT_FX_Jopay_VaporVeil",
        edge_rgb=COL_WATER_DEEP, core_rgb=COL_WATER_MINT,
        emit_strength=0.46, max_alpha=0.78, u_taper=True, streak_scale_x=1.8, streak_scale_y=5.5, rough=0.58,
    )
    mat_ripple_aqua  = make_powdery_chalk_mat(
        "MAT_FX_Jopay_RippleChalkAqua",
        core_rgb=COL_WATER_MINT, edge_rgb=COL_WATER_DEEP,
        emit_strength=0.56, max_alpha=0.97,
    )
    mat_pool_sheen   = make_pool_sheen_mat("MAT_FX_Jopay_WaterPoolSheen")

    mat_sili_cloud   = make_sili_steam_cloud_mat("MAT_FX_Jopay_SiliSteamCloud")
    mat_spice_wisp   = make_flow_ribbon_mat(
        "MAT_FX_Jopay_SpiceWispRibbon",
        edge_rgb=COL_SPICE_CRIMSON, core_rgb=COL_SPICE_MARIGOLD,
        emit_strength=0.56, max_alpha=0.92, u_taper=True, streak_scale_x=2.2, streak_scale_y=7.0, rough=0.52,
    )
    mat_sili_lock    = make_flow_ribbon_mat(
        "MAT_FX_Jopay_SiliLockBand",
        edge_rgb=COL_SPICE_CRIMSON, core_rgb=COL_SPICE_CORAL,
        emit_strength=0.54, max_alpha=0.94, u_taper=True, streak_scale_x=2.4, streak_scale_y=8.0, rough=0.48,
    )
    mat_spice_bead   = make_spice_bead_mat("MAT_FX_Jopay_SpiceBead")
    mat_chalk_sili   = make_powdery_chalk_mat(
        "MAT_FX_Jopay_ChalkSiliRed",
        core_rgb=COL_SPICE_CORAL, edge_rgb=COL_SPICE_CRIMSON,
        emit_strength=0.58, max_alpha=0.98,
    )
    mat_chalk_cream  = make_powdery_chalk_mat(
        "MAT_FX_Jopay_ChalkCreamGold",
        core_rgb=COL_CHALK_CREAM, edge_rgb=COL_SPICE_CRIMSON,
        emit_strength=0.66, max_alpha=0.97,
    )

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

    # 2. Build & Stage Hero Props right next to C04_Jopay (True 1:1 Hand Scale + Live Sub-Props!)
    # Jopay stands at (0,0,0) facing -Y, height = 0.997m
    me_tabo = build_tabo_mesh()
    ob_tabo = spawn_obj(
        col_props, "SM_Prop_Tabo", me_tabo, [mat_tabo_plastic],
        # Tilted forward-left so Panel 1 clearly shows the molded V-spout, embossed band, ribbed handle & sloshing water!
        loc=(-0.34, -0.14, 0.54), rot_deg=(24.0, 14.0, -54.0), cast_shadow=True,
    )

    me_tabo_water = build_tabo_water_mesh()
    ob_tabo_water = spawn_obj(
        col_props, "SM_Prop_TaboWater", me_tabo_water, [mat_tabo_water],
        loc=(0.0, TABO_CUP_CENTER_Y, TABO_WATER_Z), rot_deg=(-10.0, -4.0, 0.0), cast_shadow=False,
    )
    ob_tabo_water.parent = ob_tabo

    me_pour_arc = build_tabo_pour_arc_mesh()
    ob_pour_arc = spawn_obj(
        col_vfx, "FX_Jopay_TaboPourArc", me_pour_arc, [mat_water_wave, mat_seafoam],
        loc=(0.0, TABO_SPOUT_TIP_Y + 6.0 * MM, TABO_Z_TOP - 1.5 * MM), rot_deg=(0.0, 0.0, 0.0), cast_shadow=False,
    )
    ob_pour_arc.parent = ob_tabo

    me_sili = build_sili_labuyo_mesh()
    ob_sili = spawn_obj(
        col_props, "SM_Prop_SiliLabuyo", me_sili, [mat_sili_pod],
        loc=(0.40, -0.15, 0.55), rot_deg=(12.0, -18.0, 56.0), cast_shadow=True,
    )

    me_sili_calyx = build_sili_calyx_stem_mesh()
    ob_sili_calyx = spawn_obj(
        col_props, "SM_Prop_SiliCalyxStem", me_sili_calyx, [mat_sili_calyx],
        loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_sili_calyx.parent = ob_sili

    # 3. Build & Stage All 6 Organic Natural Water & Sili VFX Meshes on Sunlit Escolta Concrete!
    # --- Zone B: Natural Water Splash & Cleanse VFX (Panel 2) ---
    me_wave = build_water_splash_wave_mesh()
    ob_wave = spawn_obj(
        col_vfx, "FX_Jopay_WaterSplashWave", me_wave, [mat_water_wave, mat_seafoam],
        loc=(-3.45, -5.65, 0.00), rot_deg=(0.0, 0.0, 18.0), cast_shadow=False,
    )

    me_drops = build_water_droplet_arc_mesh()
    ob_drops = spawn_obj(
        col_vfx, "FX_Jopay_WaterDropletArc", me_drops, [mat_water_drop, mat_mist_bubble],
        loc=(-3.45, -5.65, 0.14), rot_deg=(0.0, 0.0, 18.0), cast_shadow=False,
    )

    me_cleanse = build_cleanse_aura_ring_mesh()
    ob_cleanse = spawn_obj(
        col_vfx, "FX_Jopay_CleanseAuraRing", me_cleanse, [mat_water_ribbon, mat_mint_ribbon, mat_water_drop],
        loc=(-1.25, -3.15, 0.00), rot_deg=(0.0, 0.0, -16.0), cast_shadow=False,
    )

    # --- Zone C: Water Rescue Pool + Fiery Sili Tag & Freeze Lock VFX (Panel 3 — 100% zero overlap!) ---
    me_rescue = build_rescue_ripple_pool_mesh()
    ob_rescue = spawn_obj(
        col_vfx, "FX_Jopay_RescueRipplePool", me_rescue, [mat_ripple_aqua, mat_pool_sheen, mat_vapor_veil],
        loc=(1.35, -4.45, 0.00), rot_deg=(0.0, 0.0, 12.0), cast_shadow=False,
    )

    me_burst = build_sili_tag_burst_mesh()
    ob_burst = spawn_obj(
        col_vfx, "FX_Jopay_SiliTagBurst", me_burst, [mat_sili_cloud, mat_spice_wisp, mat_spice_bead],
        loc=(4.70, -4.65, 0.94), rot_deg=(0.0, 0.0, -24.0), cast_shadow=False,
    )

    me_freeze = build_freeze_lock_ring_mesh()
    ob_freeze = spawn_obj(
        col_vfx, "FX_Jopay_FreezeLockRing", me_freeze, [mat_chalk_sili, mat_chalk_cream, mat_sili_lock, mat_spice_wisp],
        loc=(3.05, -2.35, 0.00), rot_deg=(0.0, 0.0, 22.0), cast_shadow=False,
    )

    prop_objs = [ob_tabo, ob_tabo_water, ob_sili, ob_sili_calyx]
    vfx_objs  = [ob_pour_arc, ob_wave, ob_drops, ob_cleanse, ob_rescue, ob_burst, ob_freeze]

    # 4. Build Sunlit Escolta Concrete Stage + 4 Dedicated QA Cameras (Zero Cropped Edges!)
    build_sunlit_escolta_stage(col_stage)

    # Panel 1: Hero 3/4 closeup of SM_Prop_Tabo + SM_Prop_SiliLabuyo right next to C04_Jopay (clean headroom!)
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_PropsScale",
        loc=(-0.10, -1.80, 0.94), target=(0.02, -0.06, 0.60), lens=42.0,
    )
    # Panel 2: Water Splash Wave + Water Droplet Arc + Cleanse Aura Ring!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_WaterVFX",
        loc=(-0.45, -11.00, 3.65), target=(-2.75, -4.85, 0.65), lens=30.0,
    )
    # Panel 3: Rescue Ripple Pool (left) + Freeze Lock Ring (upper-center) + Sili Tag Burst (right) — ZERO overlap!
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_RescueSiliVFX",
        loc=(3.10, -9.60, 3.30), target=(3.05, -3.90, 0.56), lens=30.0,
    )
    # Panel 4: Behind-the-back TPS view behind Jopay framing ALL 6 VFX uncropped across sunlit Escolta concrete!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_Daylight",
        loc=(0.20, 2.75, 1.68), target=(-0.10, -4.60, 0.52), lens=21.5,
    )
    bpy.context.scene.camera = cam1

    # 5. Scene Render Defaults (Blender 5.3 EEVEE + AgX)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    if hasattr(sc.view_settings, "view_transform"):
        sc.view_settings.view_transform = 'AgX'
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    bpy.context.view_layer.update()

    # 6. Programmatic Mesh Census (Solid Manifold + Open VFX!)
    run_mesh_census(prop_objs, vfx_objs)

    # 7. Save Review .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 8. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: HERO 3/4 - TABO + SILI LABUYO + JOPAY SCALE"),
            (cam2, "2: WATER SPLASH WAVE + DROPLET ARC + CLEANSE AURA"),
            (cam3, "3: RESCUE RIPPLE POOL + SILI BURST + FREEZE LOCK"),
            (cam4, "4: TPS BACK VIEW - SUNLIT CONCRETE READABILITY"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C04_Jopay_VFX_Review.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_PropsScale"],   "1: HERO 3/4 - TABO + SILI LABUYO + JOPAY SCALE"),
        (bpy.data.objects["CAM_QA_2_WaterVFX"],     "2: WATER SPLASH WAVE + DROPLET ARC + CLEANSE AURA"),
        (bpy.data.objects["CAM_QA_3_RescueSiliVFX"],"3: RESCUE RIPPLE POOL + SILI BURST + FREEZE LOCK"),
        (bpy.data.objects["CAM_QA_4_TPS_Daylight"], "4: TPS BACK VIEW - SUNLIT CONCRETE READABILITY"),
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
        build_jopay_props_vfx_review(render_qa_path=args.render_qa)
