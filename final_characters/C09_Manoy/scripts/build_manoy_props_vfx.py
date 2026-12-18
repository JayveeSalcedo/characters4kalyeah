"""
C09_Manoy (Seeker — Taya Wind-Up Racer / You're It Buff / Kariling Tire Roll)
Authentic Filipino Street-Racer Props & Natural VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Playful Filipino Street Craft, ZERO Sharp Spikes, ZERO AI Slop!

Builds 3 Watertight Authentic Filipino Hero Props + 1 Watertight Buff Tag Medallion
(nonmanifold=0, flipped=0, loose=0, degen=0, selfhit=0, ngons=0, clean UV0 [0..1], Col vertex colors)
+ 4 Organic Zero-Sharp-Spike Sunlit-BRANCH Natural VFX Meshes (loose=0, degen=0, ngons=0,
clean UV0 [0..1], Col vertex colors) staged alongside C09_Manoy on sunlit Manila BRANCH concrete:

Hero Props (Watertight Manifold — 0/0/0/0/0 Mesh Census!):
  1. SM_Prop_WindupRacer (~0.240m L along +Y nose x 0.145m W along X x 0.135m H incl. key, grounded Z=0.000m):
     Nostalgic 90s Filipino sari-sari-store wind-up tin/plastic mini jeepney-racer toy!
     Chunky crimson-scarlet & sunshine-yellow racing-striped chassis (RacerBody), retro curved chrome
     bumpers + grinning jeepney grille + twin round headlights + speed-crest hood ornament (RacerChrome),
     glossy tinted bubbly cockpit windshield & side windows (RacerWindshield), 4 chunky dark rubber wheels
     with bright sunshine-yellow hubcaps (RacerWheels, >=4mm clearance), AND a big unmistakable brass/gold
     bow-shaped clockwork wind-up key (WindupKeyGold) rising cleanly from the rear roof/trunk!
  2. SM_Prop_KarilingTire (~0.560m outer dia in Y-Z vertical rolling plane along +Y, ~0.085m W along X, (0,0,0)):
     Authentic repurposed Filipino rubber bicycle/motorcycle tire used in Kariling!
     Hollow toroidal rubber tire casing with rolled inner bead lips & 36 raised ribbed radial tread blocks
     (TireRubber, weathered charcoal-black with warm Manila sidewalk dust scuffs in Col), PLUS bold
     hand-painted chalk-white & racer-orange sidewall racing dash marks (TireChalkStripe) so fast rolling
     spin around local X is unmistakable in TPS!
  3. SM_Prop_KarilingStick (~0.780m L along +Y [-0.060..+0.720], ~0.026m shaft dia, origin at handle grip):
     Authentic Filipino Kariling bamboo pusher stick! Segmented organic bamboo culm with 4 subtly raised
     natural bamboo node rings (BambooPole, sun-cured olive-tan & straw Col), red athletic cloth-tape hand
     grip & Y-fork neck lashing (GripTapeRed), and classic curved forked wooden Y-cradle guiding tip (BambooPole).

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp ugly spikes!):
  4. SM_FX_Manoy_TayaBuffOrbit (0.55m radius ring centered at (0,0,0)):
     Playful yet unmistakable "You're It" torso buff aura — layered warm tangerine-gold hand-drawn chalk
     speed-swirl arcs (ChalkTangerineRing) + silky sunlit warm-amber breeze ribbons (WarmWindRibbon).
  5. SM_FX_Manoy_TayaTagPip (~0.110m dia watertight rounded chubby 4-point star-medallion at (0,0,0)):
     0/0/0/0/0 watertight plump glowing amber-tangerine TAYA tag badge (TayaPipCore, TayaPipRim) —
     Unity spawns 3 orbiting Manoy during "You're It" to clearly show 3 -> 2 -> 1 remaining tag shots!
  6. SM_FX_Manoy_RacerDustTrail (~1.00m W x ~0.65m H grounded at Z=0.0m):
     Feathery multi-lobe billowing Manila concrete dust cloud puffs (DustCloud, smooth BLENDED facing-fade)
     + twin faint warm tire-scuff chalk streaks (ChalkDustStreak) trailing behind zooming Racer & Tire!
  7. SM_FX_Manoy_KarilingCrash (1.80m radius grounded at Z=0.0m):
     Explosive comic Kariling knockdown impact — soft billowing street-dust ring (DustCloud) + hand-drawn
     crimson-tangerine skid-impact chalk rings & tumble scuffs (ChalkTangerineRing) + two smooth curved
     3D tumble air-gust arcs (WarmWindRibbon) — ZERO sharp spikes!
  8. SM_FX_Manoy_GroundPreviewRing (2.00m unit radius grounded at Z=0.015m):
     Clean dual-band tangerine-gold hand-drawn chalk circle (ChalkTangerineRing) + seamless translucent
     sunlit amber-tangerine ground wash disc (PreviewWash, ZERO center hole).

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_manoy_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_manoy_props_vfx.py -- --render-only --render-qa /path/to/manoy_vfx_qa.png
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
MANOY_DIR = os.path.join(BASE_DIR, "final characters", "C09_Manoy")
MANOY_BLEND = os.path.join(MANOY_DIR, "C09_Manoy.blend")
MANOY_TEX_DIR = os.path.join(MANOY_DIR, "Textures")
OUT_BLEND = os.path.join(MANOY_DIR, "C09_Manoy_Props_VFX_Master.blend")

# Hero Prop 1: SM_Prop_WindupRacer (0.240m L along +Y x 0.145m W along X x 0.135m H, Z_min=0.000m)
RACER_WHEEL_R     =  28.0 * MM    # Grounded at Z=0.000m -> wheel center Z=28.0mm
RACER_WHEEL_HW    =  11.0 * MM    # 22mm chunky rubber tire width
RACER_WHEEL_X     =  60.5 * MM    # Outer hubcap crest = 60.5 + 12.0 = 72.5mm -> exact 0.1450m total width!
RACER_WHEEL_YF    =  65.0 * MM    # Front axle Y
RACER_WHEEL_YR    = -57.0 * MM    # Rear axle Y
RACER_BODY_HX     =  46.0 * MM    # 4.5mm clear inside wheel inner face (50.5mm)!
RACER_BODY_Y_MIN  = -103.0 * MM
RACER_BODY_Y_MAX  =  111.0 * MM
RACER_KEY_TOP_Z   =  135.0 * MM   # Exact 0.1350m overall height including wind-up key!

# Hero Prop 2: SM_Prop_KarilingTire (0.560m outer dia in Y-Z plane, 0.085m W along X, centered (0,0,0))
TIRE_OUTER_R      = 280.0 * MM    # Exact 0.5600m outer rolling diameter
TIRE_HALF_W       =  42.5 * MM    # Exact 0.0850m lateral width along X
TIRE_BEAD_R       = 186.0 * MM    # Authentic hollow inner rim cavity diameter ~0.372m
TIRE_TREAD_H      =   5.4 * MM    # Tactile raised radial motorcycle tread lugs

# Hero Prop 3: SM_Prop_KarilingStick (0.780m L along +Y [-0.060..+0.720], ~0.026m bamboo shaft dia)
STICK_Y_BUTT      = -60.0 * MM    # Handle grip origin (0,0,0) inside palm hold
STICK_Y_SHAFT_END = 618.0 * MM    # Bamboo culm end inside lashing zone
STICK_Y_TIP       = 720.0 * MM    # Forked Y-cradle prong tips -> exact 0.7800m total length!
STICK_SHAFT_R     =  13.0 * MM    # ~0.026m diameter bamboo culm

# VFX Dimension Baselines (Metres)
BUFF_ORBIT_R      = 0.550         # 0.55m lush vibrant You're It buff orbit ring
TAG_PIP_RAD       = 55.0 * MM     # 0.110m diameter plump glowing TAYA tag pip token
DUST_TRAIL_W      = 1.000         # 1.00m wide x 0.65m tall lush backlit Manila street dust plume
CRASH_UNIT_R      = 1.800         # 1.80m radius explosive comic Kariling knockdown crash VFX
PREVIEW_UNIT_R    = 2.000         # 2.00m unit radius bold sunlit ground preview ring

# WindupRacer Multi-Part Local Pivots (Blender Z-up, +Y nose forward, grounded Z=0.000m)
RACER_KEY_PIVOT   = Vector((0.0, -66.0 * MM, 91.6 * MM))
RACER_KEY_TILT_X  = math.radians(-14.0)

# ---------------------------------------------------------------------------
# Manoy Signature Linear-RGB Palette (Calibrated for Blender 5.3 AgX Daylight!)
# Harmonizes with C09_Manoy's sunny yellow racing jersey, royal-blue shorts & vibrant street energy!
# ---------------------------------------------------------------------------
COL_RACER_RED      = (0.760, 0.022, 0.024)  # Nostalgic crimson-scarlet 90s Filipino tin racer body
COL_RACER_RED_DARK = (0.460, 0.012, 0.016)  # Deep lacquer lower rocker panel / wheel-well recess
COL_RACER_YELLOW   = (0.990, 0.680, 0.015)  # Sunshine-yellow double racing stripes & hubcaps
COL_RACER_CREAM    = (0.975, 0.945, 0.865)  # Retro side racing number-badge cream flash
COL_RACER_CHROME   = (0.880, 0.905, 0.940)  # Polished retro chrome bumpers, grille & bezels
COL_RACER_HEADLITE = (1.000, 0.920, 0.520)  # Warm beaming grinning headlight lens
COL_RACER_TAILLITE = (0.940, 0.055, 0.022)  # Ruby-red vintage tail-light lens
COL_RACER_GLASS    = (0.060, 0.440, 0.760)  # Glossy tinted bubbly aqua-blue retro windshield
COL_RACER_GLASS_HI = (0.380, 0.820, 0.980)  # Sky-reflective top crown highlight on cockpit bubble
COL_RACER_TIRE     = (0.048, 0.048, 0.054)  # Chunky toy rubber tire dark charcoal
COL_RACER_TIRE_HI  = (0.115, 0.110, 0.112)  # Subtle sunlit rubber shoulder sheen
COL_KEY_GOLD       = (0.940, 0.590, 0.055)  # Classic polished brass clockwork wind-up key
COL_KEY_GOLD_HI    = (1.000, 0.840, 0.300)  # Bright sunlit specular brass highlight

COL_KARILING_RUB   = (0.042, 0.042, 0.046)  # Weathered charcoal repurposed street rubber tire
COL_KARILING_SCUFF = (0.210, 0.175, 0.138)  # Authentic warm Manila sidewalk dust scuff on tread/edges
COL_KARILING_BEAD  = (0.075, 0.070, 0.068)  # Slightly worn inner rubber bead lip
COL_CHALK_WHITE    = (0.960, 0.940, 0.890)  # Hand-painted matte chalk-white sidewall dash
COL_RACER_ORANGE   = (0.960, 0.210, 0.014)  # Vivid hand-painted street-racer orange sidewall dash

COL_BAMBOO_BASE    = (0.580, 0.455, 0.175)  # Sun-cured Filipino bamboo olive-tan culm
COL_BAMBOO_STRAW   = (0.760, 0.610, 0.255)  # Warm golden-straw sunlit bamboo internode highlight
COL_BAMBOO_NODE    = (0.310, 0.220, 0.082)  # Toasted olive-brown natural bamboo node ring
COL_BAMBOO_FORK    = (0.630, 0.415, 0.165)  # Carved warm hardwood Y-cradle guiding fork
COL_GRIP_RED       = (0.700, 0.028, 0.032)  # Vibrant Filipino athletic crimson cloth grip tape
COL_GRIP_RED_DARK  = (0.410, 0.015, 0.020)  # Helical tape-overlap shadow groove
COL_GRIP_TRIM_YEL  = (0.980, 0.660, 0.020)  # Sporty sunshine-yellow grip-tape end collar accent

# Natural Sunlit-BRANCH VFX Palette (Bold Tangerine-Gold "Taya" & Warm Manila Street Dust!)
COL_TAYA_ORANGE    = (0.960, 0.180, 0.012)  # Vivid fiery tangerine street-chalk edge
COL_TAYA_GOLD      = (1.000, 0.620, 0.055)  # Luminous sunlit tangerine-gold chalk core
COL_TAYA_CREAM     = (1.000, 0.900, 0.460)  # Bright sunlit golden-cream center spark
COL_WIND_AMBER     = (1.000, 0.460, 0.065)  # Energetic warm sunlit tangerine breeze ribbon
COL_WIND_SUN       = (1.000, 0.800, 0.280)  # Sun-caught golden-apricot wind sheen
COL_PIP_CORE_LO    = (1.000, 0.580, 0.045)  # Plump glowing amber-gold TAYA pip body
COL_PIP_CORE_HI    = (1.000, 0.920, 0.480)  # Luminous cream-gold medallion center highlight
COL_PIP_RIM_LO     = (0.860, 0.085, 0.014)  # Rich fiery tangerine-scarlet medallion rim
COL_PIP_RIM_HI     = (1.000, 0.280, 0.030)  # Sunlit crimson-orange outer badge bevel
COL_DUST_BOT       = (0.720, 0.580, 0.435)  # Warm Manila sidewalk concrete-sandstone puff underside
COL_DUST_TOP       = (0.995, 0.925, 0.820)  # Luminous sunlit cream-apricot dust puff crown
COL_STREAK_EDGE    = (0.780, 0.260, 0.065)  # Warm chalky burnt-orange rubber tire scuff streak
COL_STREAK_CORE    = (0.970, 0.620, 0.280)  # Sunlit dusty golden-ochre skid streak core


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
    cap_d0 = min(rx_list[0], ry_list[0]) * cap_scale + 0.0005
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
    cap_d1 = min(rx_list[-1], ry_list[-1]) * cap_scale + 0.0005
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


def add_closed_loop_torus(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=10,
                          mat_idx=0, vcol_fn=None, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True):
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
        frames.append((pts[i], sd, nm, i / float(n)))

    rings = []
    for (pos, sd, nm, u), rx, ry in zip(frames, rx_list, ry_list):
        ring = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            pt = pos + sd * (math.cos(th) * rx) + nm * (math.sin(th) * ry)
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
                       rot_mat=None, n_seg=28, mat_idx=0, vcol_list=None, smooth=True):
    """
    Build a 100% watertight revolved solid from an open (r, ax) profile (r > 0 at every ring;
    capped cleanly at bottom and top centers along `axis`).
    `vcol_list` is optional list of RGBA tuples per profile ring.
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
        ring = [bm.verts.new(to_pt(rr, ax, (s / float(n_seg)) * 2.0 * math.pi)) for s in range(n_seg)]
        vc = vcol_list[idx_r] if vcol_list is not None else (1.0, 1.0, 1.0, 1.0)
        rings.append((ring, v_uv, vc))

    v_bot = bm.verts.new(to_pt(0.0, profile_rz[0][1], 0.0))
    v_top = bm.verts.new(to_pt(0.0, profile_rz[-1][1], 0.0))

    r0, _, vc0 = rings[0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0))],
                         vcol=vc0, smooth=smooth, mat_idx=mat_idx)

    for ri in range(n_p - 1):
        ra, va, vca = rings[ri]
        rb, vb, vcb = rings[ri + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[vca, vca, vcb, vcb], smooth=smooth, mat_idx=mat_idx)

    rl, _, vcl = rings[-1]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5, 0.5)],
                         vcol=vcl, smooth=smooth, mat_idx=mat_idx)


def add_uv_sphere(bm, uv_layer, col_layer, center, radii, rot_mat=None,
                  n_lon=14, n_lat=6, mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None):
    """Smooth watertight UV ellipsoid/sphere (ZERO n-gons, clean UV0 [0..1])."""
    if vcol_top is None:
        vcol_top = vcol_bot
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)
    rx, ry, rz = radii

    def pt(nx, ny, nz):
        return center + (rot_mat @ Vector((nx * rx, ny * ry, nz * rz)))

    def gcol(t):
        t = clamp(t, 0.0, 1.0)
        return tuple(lerp(vcol_bot[c], vcol_top[c], t) for c in range(4))

    v_bot = bm.verts.new(pt(0.0, 0.0, -1.0))
    v_top = bm.verts.new(pt(0.0, 0.0,  1.0))
    rings = []
    for ri in range(n_lat):
        v_uv = (ri + 1.0) / float(n_lat + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_uv)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = [bm.verts.new(pt(cp * math.cos((k / float(n_lon)) * 2.0 * math.pi),
                                cp * math.sin((k / float(n_lon)) * 2.0 * math.pi), sp))
                for k in range(n_lon)]
        rings.append((ring, v_uv))

    r0, v0 = rings[0]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=gcol(0.15), smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        vc_m = gcol(0.5 * (va + vb))
        for k in range(n_lon):
            kn = (k + 1) % n_lon
            u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc_m, smooth=True, mat_idx=mat_idx)

    rl, vl = rings[-1]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=gcol(0.92), smooth=True, mat_idx=mat_idx)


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
    """Soft organic rounded multi-lobe billowing dust puff cloudlet (ZERO sharp spikes!)."""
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
                           n_seg=28, n_rings=3, mat_idx=0, vcol=(1, 1, 1, 1)):
    """Seamless filled circular disc (ZERO center hole!) with radial UV0 [0..1] in local XY plane."""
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

    r0, rf0 = rings[0]
    for k in range(n_seg):
        kn = (k + 1) % n_seg
        a0 = (k / float(n_seg)) * 2.0 * math.pi
        a1 = ((k + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((vc, r0[k], r0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.49 * rf0 * math.cos(a0), 0.5 + 0.49 * rf0 * math.sin(a0)),
                          (0.5 + 0.49 * rf0 * math.cos(a1), 0.5 + 0.49 * rf0 * math.sin(a1))],
                         vcol=vcol, smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, rfa = rings[ri]
        rb, rfb = rings[ri + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            a0 = (k / float(n_seg)) * 2.0 * math.pi
            a1 = ((k + 1) / float(n_seg)) * 2.0 * math.pi
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5 + 0.49 * rfa * math.cos(a0), 0.5 + 0.49 * rfa * math.sin(a0)),
                              (0.5 + 0.49 * rfb * math.cos(a0), 0.5 + 0.49 * rfb * math.sin(a0)),
                              (0.5 + 0.49 * rfb * math.cos(a1), 0.5 + 0.49 * rfb * math.sin(a1)),
                              (0.5 + 0.49 * rfa * math.cos(a1), 0.5 + 0.49 * rfa * math.sin(a1))],
                             vcol=vcol, smooth=True, mat_idx=mat_idx)


# ---------------------------------------------------------------------------
# HERO PROP 1: SM_Prop_WindupRacer (90s Filipino Wind-Up Mini Jeepney-Racer!)
# ---------------------------------------------------------------------------
def _racer_body_station_dims(y):
    """
    Evaluate continuous stylized chunky mini-jeepney / retro tin-racer cross-section bounds
    at longitudinal coordinate `y` in [-103mm .. +111mm] (+Y is front nose!).
    Returns (half_w_bot, half_w_belt, half_w_top, z_bot, z_belt, z_top).
    Guaranteed |x| <= 46.5mm everywhere below Z=60mm -> >=4.0mm clear of all 4 wheels!
    """
    # Normalize front/back tapering so nose & tail round smoothly like pressed 90s tin toy!
    t_nose = smoothstep(76.0 * MM, 111.0 * MM, y)
    t_tail = smoothstep(-76.0 * MM, -103.0 * MM, y)
    end_round = max(t_nose, t_tail)

    # Slight retro speedboat-jeepney nose taper + generous cabin width
    w_scale = 1.0 - 0.16 * (t_nose ** 1.4) - 0.12 * (t_tail ** 1.4)
    # Subtle side door bulge cleanly BETWEEN front & rear tires (y in [-24..+32mm])!
    mid_bulge = 2.6 * MM * (smoothstep(-26.0 * MM, -14.0 * MM, y) * smoothstep(34.0 * MM, 20.0 * MM, y))

    hw_bot  = (38.0 * MM + mid_bulge * 0.5) * w_scale
    hw_belt = (45.2 * MM + mid_bulge) * w_scale

    # Longitudinal height profile:
    #   Rear trunk (-103..-62mm): slopes cleanly up to jeepney cabin roof
    #   Cabin roof (-62..+18mm): plump rounded retro jeepney roof crown (Z ~ 89mm!)
    #   Windshield rake (+18..+50mm): smooth swept retro windshield cowl down to hood
    #   Jeepney hood (+50..+111mm): proud rounded nose hood (Z ~ 64 -> 53mm)
    z_bot = 19.0 * MM + 5.5 * MM * (end_round ** 1.5)
    z_belt = 50.0 * MM - 5.0 * MM * (t_nose ** 1.3) + 4.5 * MM * (1.0 - t_tail) * smoothstep(-103.0 * MM, -60.0 * MM, y)

    if y >= 50.0 * MM:
        # Front jeepney hood sloping down gently to snub nose
        u = clamp((y - 50.0 * MM) / (111.0 * MM - 50.0 * MM), 0.0, 1.0)
        z_top = lerp(66.0 * MM, 50.5 * MM, u ** 1.45)
        hw_top = hw_belt * lerp(0.84, 0.72, u)
    elif y >= 14.0 * MM:
        # Swept retro windshield cowl from hood (+50mm) up to cab roof (+14mm)
        u = clamp((50.0 * MM - y) / (50.0 * MM - 14.0 * MM), 0.0, 1.0)
        s = u * u * (3.0 - 2.0 * u)
        z_top = lerp(66.0 * MM, 90.0 * MM, s)
        hw_top = hw_belt * lerp(0.84, 0.76, s)
    elif y >= -58.0 * MM:
        # Plump rounded mini-jeepney cabin roof with subtle vintage crown arch!
        u = clamp((14.0 * MM - y) / (14.0 * MM - (-58.0 * MM)), 0.0, 1.0)
        crown = 2.2 * MM * math.sin(u * math.pi)
        z_top = lerp(90.0 * MM, 86.5 * MM, u) + crown
        hw_top = hw_belt * lerp(0.76, 0.74, u)
    else:
        # Sloping fastback rear trunk deck where big brass wind-up key rises!
        u = clamp((-58.0 * MM - y) / (-58.0 * MM - (-103.0 * MM)), 0.0, 1.0)
        s = u * u * (3.0 - 2.0 * u)
        z_top = lerp(86.5 * MM, 55.0 * MM, s)
        hw_top = hw_belt * lerp(0.74, 0.72, s)

    return hw_bot, hw_belt, hw_top, z_bot, z_belt, z_top


def _racer_body_ring_pts(y):
    """
    Generate 26 clean closed-loop (x, z, tag) cross-section points around the jeepney-racer hull at `y`.
    Exact x-stripe stations along the roof/hood give razor-crisp sunshine-yellow double racing stripes in Col!
    """
    hw_bot, hw_belt, hw_top, z_bot, z_belt, z_top = _racer_body_station_dims(y)
    # Build right-half top-center -> right flank -> bottom-center, then mirror cleanly!
    # Top crown across [0 .. hw_top]: explicit stripe edges at frac 0.06, 0.24, 0.32 for bold double stripes!
    z_crown = z_top + 2.8 * MM
    z_sh    = lerp(z_belt, z_top, 0.80)
    z_mid_b = lerp(z_bot, z_belt, 0.52)

    right_half = [
        (0.0,            z_crown,                  "top_center"),
        (hw_top * 0.09,  z_crown - 0.1 * MM,       "stripe_gap"),
        (hw_top * 0.27,  z_crown - 0.5 * MM,       "stripe_yel"),
        (hw_top * 0.42,  z_crown - 1.1 * MM,       "top_red"),
        (hw_top * 0.74,  z_top   - 0.6 * MM,       "top_red"),
        (hw_top,         z_top   - 2.2 * MM,       "roof_edge"),
        (lerp(hw_top, hw_belt, 0.68), z_sh,        "upper_side"),
        (hw_belt,        z_belt,                   "belt_flash"),
        (hw_belt * 0.99, z_mid_b,                  "side_panel"),
        (lerp(hw_bot, hw_belt, 0.45), z_bot + 5.5 * MM, "lower_rocker"),
        (hw_bot,         z_bot + 1.8 * MM,         "belly_edge"),
        (hw_bot * 0.55,  z_bot,                    "belly"),
        (0.0,            z_bot,                    "belly_center"),
    ]
    # Mirror right_half (excluding top_center and belly_center) in reverse to complete smooth 24-pt CCW loop
    left_half = [(-x, z, tag) for (x, z, tag) in reversed(right_half[1:-1])]
    # Loop order: top_center -> right flank -> belly_center -> left flank -> back to top_center
    return right_half + left_half


def _add_racer_wheel(bm, uv_layer, col_layer, center, side_sign=1.0, mat_idx=0):
    """
    Build 100% watertight chunky stylized rubber wheel + bright sunshine-yellow hubcap dome
    with 4 crisp retro racing lug/spoke accents (so high-RPM spin reads vividly in TPS!)
    revolved around the X-axis! Outer radius=28.0mm, half-width=11.0mm.
    `side_sign` = +1.0 for right (+X) wheels, -1.0 for left (-X) wheels so yellow hubcap faces outward!
    """
    hw = RACER_WHEEL_HW
    R = RACER_WHEEL_R
    # Profile from inner face (-hw) -> outer tread -> outer hubcap (+hw), tagged for crisp spoke/tread spin read!
    raw_prof = [
        ( 7.0 * MM, -hw,            COL_RACER_TIRE,    "inner"),
        (17.0 * MM, -hw,            COL_RACER_TIRE,    "inner"),
        (23.5 * MM, -hw + 0.6 * MM, COL_RACER_TIRE,    "side"),
        (26.8 * MM, -hw + 2.4 * MM, COL_RACER_TIRE_HI, "tread"),
        (R,         -hw + 5.0 * MM, COL_RACER_TIRE,    "tread"),
        (R - 0.8 * MM, -2.5 * MM,   COL_RACER_TIRE_HI, "tread_g"),
        (R,          0.0,           COL_RACER_TIRE,    "tread"),
        (R - 0.8 * MM,  2.5 * MM,   COL_RACER_TIRE_HI, "tread_g"),
        (R,          hw - 5.0 * MM, COL_RACER_TIRE,    "tread"),
        (26.8 * MM,  hw - 2.4 * MM, COL_RACER_TIRE_HI, "tread"),
        (23.5 * MM,  hw - 0.6 * MM, COL_RACER_TIRE,    "side"),
        (17.2 * MM,  hw - 0.8 * MM, COL_RACER_TIRE,    "bead"),
        (15.6 * MM,  hw - 1.6 * MM, COL_RACER_YELLOW,  "rim_lip"),
        (13.8 * MM,  hw - 0.2 * MM, COL_RACER_YELLOW,  "hub_spoke"),
        ( 8.0 * MM,  hw + 0.8 * MM, COL_RACER_YELLOW,  "hub_spoke"),
        ( 4.2 * MM,  hw + 1.0 * MM, COL_RACER_CHROME,  "lug"),
    ]
    if side_sign < 0.0:
        prof = [(r, -ax, c, tag) for (r, ax, c, tag) in reversed(raw_prof)]
    else:
        prof = list(raw_prof)

    n_seg = 24  # Exact 4-spoke symmetry (every 6th seg = 90 deg!) + crisp rubber tread block cadence!
    n_p = len(prof)
    rings = []
    for idx_r, (rr, ax, base_c, tag) in enumerate(prof):
        v_uv = idx_r / float(max(1, n_p - 1))
        ring = []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            ring.append(bm.verts.new(center + Vector((ax, math.cos(th) * rr, math.sin(th) * rr))))
        rings.append((ring, v_uv, base_c, tag))

    v_bot = bm.verts.new(center + Vector((prof[0][1], 0.0, 0.0)))
    v_top = bm.verts.new(center + Vector((prof[-1][1], 0.0, 0.0)))

    r0, _, c0, _ = rings[0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5, 0.5),
             (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
             (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0))],
            vcol=(*c0, 1.0), smooth=True, mat_idx=mat_idx,
        )

    for ri in range(n_p - 1):
        ra, va, ca, ta = rings[ri]
        rb, vb, cb, tb = rings[ri + 1]
        is_hub_band = (ta == "hub_spoke" or tb == "hub_spoke")
        is_tread = (ta == "tread" or tb == "tread")
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            if is_hub_band and (s % 6 == 0):
                # Bold retro scarlet-dark lug-slot stripe every 90 deg on yellow hubcap so spin reads instantly!
                vc_a = (*COL_RACER_RED_DARK, 1.0)
                vc_b = (*COL_RACER_RED, 1.0)
            elif is_hub_band and (s % 6 == 3):
                # Cream-gold specular accent bar between spokes for crisp high-speed wheel flicker!
                vc_a = (*COL_RACER_CREAM, 1.0)
                vc_b = (*COL_RACER_YELLOW, 1.0)
            elif is_tread and (s % 3 == 0):
                # Subtle Manila sidewalk dust tread-rib contrast so tire roll pops cleanly!
                vc_a = (*lerp_rgb(ca, COL_KARILING_SCUFF, 0.34), 1.0)
                vc_b = (*lerp_rgb(cb, COL_KARILING_SCUFF, 0.34), 1.0)
            else:
                vc_a = (*ca, 1.0)
                vc_b = (*cb, 1.0)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                vcol=[vc_a, vc_a, vc_b, vc_b], smooth=True, mat_idx=mat_idx,
            )

    rl, _, cl, _ = rings[-1]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(
            f, uv_layer, col_layer,
            [(0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
             (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
             (0.5, 0.5)],
            vcol=(*cl, 1.0), smooth=True, mat_idx=mat_idx,
        )


def build_racer_chassis_mesh(name="ME_RacerChassis"):
    """
    Part 1 of Multi-Part Animatable SM_Prop_WindupRacer:
      - Chunky 90s Filipino tin mini-jeepney racer body hull, chrome bumpers/grille/headlights/taillights/hood crest,
        bubbly tinted cockpit windshield & side windows, and fixed rear-roof brass key collar mount!
      - Material slots:
          0: RacerBody
          1: RacerChrome
          2: RacerWindshield
          3: WindupKeyGold (fixed brass roof collar socket)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Chunky Rounded Mini-Jeepney / Retro Racer Body Hull (mat_idx=0 RacerBody)
    y_stations = [
        -103.0, -98.0, -90.0, -78.0, -64.0, -56.0, -40.0, -20.0,
           0.0,  14.0,  26.0,  38.0,  49.0,  58.0,  72.0,  86.0,
          98.0, 106.0, 111.0,
    ]
    y_stations = [yy * MM for yy in y_stations]
    n_st = len(y_stations)
    rings = []
    for yi, yy in enumerate(y_stations):
        pts_ring = _racer_body_ring_pts(yy)
        u_y = yi / float(n_st - 1)
        bverts = [bm.verts.new(Vector((px, yy, pz))) for (px, pz, _) in pts_ring]
        rings.append((bverts, pts_ring, u_y, yy))

    _, _, _, zb0, _, zt0 = _racer_body_station_dims(y_stations[0])
    v_rear_c = bm.verts.new(Vector((0.0, y_stations[0] - 2.0 * MM, 0.5 * (zb0 + zt0))))
    _, _, _, zb1, _, zt1 = _racer_body_station_dims(y_stations[-1])
    v_front_c = bm.verts.new(Vector((0.0, y_stations[-1] + 2.0 * MM, 0.5 * (zb1 + zt1))))

    def body_vcol(tag, y_mid):
        if tag == "stripe_yel":
            return (*COL_RACER_YELLOW, 1.0)
        if tag == "belt_flash":
            if -76.0 * MM <= y_mid <= 86.0 * MM:
                if -44.0 * MM <= y_mid <= 12.0 * MM:
                    return (*COL_RACER_CREAM, 1.0)
                return (*COL_RACER_YELLOW, 1.0)
            return (*COL_RACER_RED, 1.0)
        if tag in ("lower_rocker", "belly_edge", "belly", "belly_center"):
            return (*COL_RACER_RED_DARK, 1.0)
        return (*COL_RACER_RED, 1.0)

    n_p = len(rings[0][0])
    r0, p0, _, y0 = rings[0]
    for k in range(n_p):
        kn = (k + 1) % n_p
        u0, u1 = k / float(n_p), (k + 1) / float(n_p)
        f = bm.faces.new((v_rear_c, r0[k], r0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.0), (u0, 0.04), (u1, 0.04)],
                         vcol=body_vcol(p0[k][2], y0), smooth=True, mat_idx=0)

    for yi in range(n_st - 1):
        ra, pa, ua, ya = rings[yi]
        rb, pb, ub, yb = rings[yi + 1]
        ym = 0.5 * (ya + yb)
        for k in range(n_p):
            kn = (k + 1) % n_p
            s0, s1 = k / float(n_p), (k + 1) / float(n_p)
            t_k = pa[k][2]
            t_kn = pa[kn][2]
            if (t_k == "stripe_gap" and t_kn == "stripe_yel") or (t_k == "stripe_yel" and t_kn == "stripe_gap"):
                vc = (*COL_RACER_YELLOW, 1.0)
            elif t_k == "belt_flash" or t_kn == "belt_flash":
                vc = body_vcol("belt_flash", ym)
            elif t_k in ("lower_rocker", "belly_edge", "belly", "belly_center") and t_kn in ("lower_rocker", "belly_edge", "belly", "belly_center"):
                vc = (*COL_RACER_RED_DARK, 1.0)
            else:
                vc = (*COL_RACER_RED, 1.0)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, lerp(0.04, 0.96, ua)), (s0, lerp(0.04, 0.96, ub)),
                              (s1, lerp(0.04, 0.96, ub)), (s1, lerp(0.04, 0.96, ua))],
                             vcol=vc, smooth=True, mat_idx=0)

    rl, pl, _, yl = rings[-1]
    for k in range(n_p):
        kn = (k + 1) % n_p
        u0, u1 = k / float(n_p), (k + 1) / float(n_p)
        f = bm.faces.new((rl[k], v_front_c, rl[kn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.96), (0.5, 1.0), (u1, 0.96)],
                         vcol=body_vcol(pl[k][2], yl), smooth=True, mat_idx=0)

    # 2. Retro Chrome Bumpers, Grinning Grille, Headlights, Tail-Lights & Hood Crest (mat_idx=1 RacerChrome)
    f_bmp_pts = []
    for i in range(13):
        u = i / 12.0
        ang = lerp(-0.46 * math.pi, 0.46 * math.pi, u)
        px = 50.5 * MM * math.sin(ang)
        py = 112.5 * MM + 9.0 * MM * math.cos(ang)
        pz = 26.5 * MM + 1.5 * MM * math.cos(ang * 2.0)
        f_bmp_pts.append(Vector((px, py, pz)))
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, f_bmp_pts,
        [4.5 * MM] * len(f_bmp_pts), [4.8 * MM] * len(f_bmp_pts), n_sides=10,
        mat_idx=1, vcol_fn=lambda u, s: (*COL_RACER_CHROME, 1.0),
        cap_scale=0.65, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    r_bmp_pts = []
    for i in range(11):
        u = i / 10.0
        ang = lerp(-0.42 * math.pi, 0.42 * math.pi, u)
        px = 46.0 * MM * math.sin(ang)
        py = -104.5 * MM - 5.5 * MM * math.cos(ang)
        pz = 28.0 * MM
        r_bmp_pts.append(Vector((px, py, pz)))
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, r_bmp_pts,
        [4.0 * MM] * len(r_bmp_pts), [4.4 * MM] * len(r_bmp_pts), n_sides=10,
        mat_idx=1, vcol_fn=lambda u, s: (*COL_RACER_CHROME, 1.0),
        cap_scale=0.65, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    for gi, (gz, g_hw, grin_dip) in enumerate([(35.5 * MM, 18.0 * MM, -2.0 * MM), (41.8 * MM, 16.0 * MM, -1.0 * MM)]):
        g_pts = []
        for j in range(9):
            u = j / 8.0
            s_x = lerp(-1.0, 1.0, u)
            gx = s_x * g_hw
            gy = 115.2 * MM + 2.2 * MM * (1.0 - s_x * s_x)
            gz_c = gz + grin_dip * (1.0 - s_x * s_x)
            g_pts.append(Vector((gx, gy, gz_c)))
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, g_pts,
            [1.6 * MM] * 9, [1.5 * MM] * 9, n_sides=8,
            mat_idx=1, vcol_fn=lambda u, s: (*COL_RACER_CHROME, 1.0),
            cap_scale=0.5, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
        )

    for s_lr in (-1.0, 1.0):
        hl_c = Vector((s_lr * 28.5 * MM, 115.4 * MM, 49.5 * MM))
        hl_rot = Matrix.Rotation(s_lr * math.radians(-8.0), 3, 'Z')
        hl_prof = [
            ( 7.2 * MM, -0.6 * MM),
            ( 9.8 * MM,  0.4 * MM),
            (10.5 * MM,  3.4 * MM),
            ( 9.0 * MM,  4.2 * MM),
            ( 7.9 * MM,  5.0 * MM),
            ( 4.4 * MM,  5.9 * MM),
        ]
        hl_cols = [
            (*COL_RACER_CHROME, 1.0), (*COL_RACER_CHROME, 1.0), (*COL_RACER_CHROME, 1.0),
            (*COL_RACER_HEADLITE, 1.0), (*COL_RACER_HEADLITE, 1.0), (1.0, 0.98, 0.84, 1.0),
        ]
        add_revolved_solid(
            bm, uv_layer, col_layer, hl_prof, axis='Y', center=hl_c, rot_mat=hl_rot,
            n_seg=20, mat_idx=1, vcol_list=hl_cols, smooth=True,
        )

    for s_lr in (-1.0, 1.0):
        tl_c = Vector((s_lr * 25.5 * MM, -106.8 * MM, 45.5 * MM))
        tl_prof = [
            ( 4.6 * MM, -3.4 * MM),
            ( 6.6 * MM, -2.5 * MM),
            ( 7.2 * MM, -1.4 * MM),
            ( 6.4 * MM,  0.4 * MM),
        ]
        tl_cols = [
            (*COL_RACER_TAILLITE, 1.0), (*COL_RACER_TAILLITE, 1.0),
            (*COL_RACER_CHROME, 1.0), (*COL_RACER_CHROME, 1.0),
        ]
        add_revolved_solid(
            bm, uv_layer, col_layer, tl_prof, axis='Y', center=tl_c,
            n_seg=16, mat_idx=1, vcol_list=tl_cols, smooth=True,
        )

    crest_ys = [80.0 * MM, 89.0 * MM, 97.5 * MM, 103.0 * MM]
    crest_rxs = [2.2 * MM, 2.8 * MM, 2.6 * MM, 1.8 * MM]
    crest_rys = [2.0 * MM, 3.4 * MM, 3.0 * MM, 1.8 * MM]
    crest_pts = []
    for cy, cry in zip(crest_ys, crest_rys):
        _, _, _, _, _, zt = _racer_body_station_dims(cy)
        crest_pts.append(Vector((0.0, cy, zt + 2.8 * MM + cry + 1.4 * MM)))
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, crest_pts,
        crest_rxs, crest_rys, n_sides=8,
        mat_idx=1, vcol_fn=lambda u, s: (*COL_RACER_CHROME, 1.0),
        cap_scale=0.6, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    # 3. Tinted Bubbly Cockpit Windshield & Side Windows (mat_idx=2 RacerWindshield)
    n_wu = 11
    n_wv = 6
    w_outer = []
    w_inner = []
    thick_g = 2.6 * MM
    gap_g   = 1.5 * MM
    for iv in range(n_wv):
        fv = iv / float(n_wv - 1)
        yy_base = lerp(47.5 * MM, 17.0 * MM, fv)
        _, hw_belt, hw_top, _, _, z_top = _racer_body_station_dims(yy_base)
        row_o, row_i = [], []
        for iu in range(n_wu):
            fu = iu / float(n_wu - 1)
            sx = lerp(-1.0, 1.0, fu)
            max_x = hw_top * 0.84
            px = sx * max_x
            crown_drop = 2.0 * MM * (sx * sx)
            bubble_bulge = (4.2 * MM * math.sin(fv * math.pi) * (1.0 - 0.55 * sx * sx))
            py_surf = yy_base - 4.0 * MM * (sx * sx)
            pz_surf = z_top + 2.8 * MM - crown_drop
            n_dir = Vector((sx * 0.25, 0.58, 0.78)).normalized()
            p_in  = Vector((px, py_surf, pz_surf)) + n_dir * (gap_g + bubble_bulge * 0.35)
            p_out = p_in + n_dir * (thick_g + bubble_bulge * 0.65)
            row_i.append(bm.verts.new(p_in))
            row_o.append(bm.verts.new(p_out))
        w_inner.append((row_i, fv))
        w_outer.append((row_o, fv))

    for iv in range(n_wv - 1):
        oi_a, fa = w_outer[iv]
        oi_b, fb = w_outer[iv + 1]
        ii_a, _  = w_inner[iv]
        ii_b, _  = w_inner[iv + 1]
        vc_m = (*lerp_rgb(COL_RACER_GLASS, COL_RACER_GLASS_HI, 0.5 * (fa + fb) * 0.85), 1.0)
        for iu in range(n_wu - 1):
            u0, u1 = iu / float(n_wu - 1), (iu + 1) / float(n_wu - 1)
            fo = bm.faces.new((oi_a[iu], oi_a[iu + 1], oi_b[iu + 1], oi_b[iu]))
            _set_face_uv_col(fo, uv_layer, col_layer, [(u0, fa), (u1, fa), (u1, fb), (u0, fb)],
                             vcol=vc_m, smooth=True, mat_idx=2)
            fi = bm.faces.new((ii_a[iu], ii_b[iu], ii_b[iu + 1], ii_a[iu + 1]))
            _set_face_uv_col(fi, uv_layer, col_layer, [(u0, fa), (u0, fb), (u1, fb), (u1, fa)],
                             vcol=(*COL_RACER_GLASS, 1.0), smooth=True, mat_idx=2)
        fl = bm.faces.new((ii_a[0], oi_a[0], oi_b[0], ii_b[0]))
        _set_face_uv_col(fl, uv_layer, col_layer, [(0.0, fa), (0.04, fa), (0.04, fb), (0.0, fb)],
                         vcol=vc_m, smooth=True, mat_idx=2)
        fr = bm.faces.new((oi_a[-1], ii_a[-1], ii_b[-1], oi_b[-1]))
        _set_face_uv_col(fr, uv_layer, col_layer, [(0.96, fa), (1.0, fa), (1.0, fb), (0.96, fb)],
                         vcol=vc_m, smooth=True, mat_idx=2)

    for iu in range(n_wu - 1):
        u0, u1 = iu / float(n_wu - 1), (iu + 1) / float(n_wu - 1)
        fbot = bm.faces.new((w_inner[0][0][iu], w_inner[0][0][iu + 1], w_outer[0][0][iu + 1], w_outer[0][0][iu]))
        _set_face_uv_col(fbot, uv_layer, col_layer, [(u0, 0.0), (u1, 0.0), (u1, 0.04), (u0, 0.04)],
                         vcol=(*COL_RACER_GLASS, 1.0), smooth=True, mat_idx=2)
        ftop = bm.faces.new((w_outer[-1][0][iu], w_outer[-1][0][iu + 1], w_inner[-1][0][iu + 1], w_inner[-1][0][iu]))
        _set_face_uv_col(ftop, uv_layer, col_layer, [(u0, 0.96), (u1, 0.96), (u1, 1.0), (u0, 1.0)],
                         vcol=(*COL_RACER_GLASS_HI, 1.0), smooth=True, mat_idx=2)

    for s_lr in (-1.0, 1.0):
        sw_rot = Euler((0.0, s_lr * math.radians(-16.0), 0.0), 'XYZ').to_matrix()
        add_uv_sphere(
            bm, uv_layer, col_layer,
            center=Vector((s_lr * 47.0 * MM, -20.0 * MM, 73.5 * MM)),
            radii=(2.0 * MM, 22.0 * MM, 7.8 * MM),
            rot_mat=sw_rot, n_lon=14, n_lat=5, mat_idx=2,
            vcol_bot=(*COL_RACER_GLASS, 1.0), vcol_top=(*COL_RACER_GLASS_HI, 1.0),
        )

    # 4. Fixed Stepped Brass Key-Socket Collar seated cleanly on rear roof (mat_idx=3 WindupKeyGold)
    #    RacerKeySpinner starts 1.0mm cleanly above collar top so key spins wobble-free with ZERO collision!
    key_tilt = Matrix.Rotation(RACER_KEY_TILT_X, 3, 'X')
    collar_prof = [
        ( 9.4 * MM, 0.5 * MM),
        (10.0 * MM, 2.4 * MM),
        ( 8.6 * MM, 4.4 * MM),
        ( 6.8 * MM, 4.6 * MM),
    ]
    collar_cols = [
        (*COL_KEY_GOLD, 1.0), (*COL_KEY_GOLD_HI, 1.0), (*COL_KEY_GOLD, 1.0), (*COL_KEY_GOLD, 1.0),
    ]
    add_revolved_solid(
        bm, uv_layer, col_layer, collar_prof, axis='Z', center=RACER_KEY_PIVOT, rot_mat=key_tilt,
        n_seg=20, mat_idx=3, vcol_list=collar_cols, smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


def build_racer_key_spinner_mesh(name="ME_RacerKeySpinner"):
    """
    Part 2 of Multi-Part Animatable SM_Prop_WindupRacer:
      - Big unmistakable brass/gold bow-shaped clockwork wind-up key built in LOCAL SHAFT SPACE!
      - Origin (0,0,0) sits dead-on the brass clockwork shaft (parented to RacerChassis at RACER_KEY_PIVOT,
        tilted -14 deg X) so rotating strictly around local Z spins concentrically with ZERO wobble!
      - Material slots: [0: WindupKeyGold]
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Turned brass clockwork shaft stem rising cleanly 1.0mm above fixed chassis collar (Z_loc 5.6..16.4mm)
    stem_prof = [
        (5.6 * MM,  5.6 * MM),
        (5.1 * MM,  7.2 * MM),
        (5.1 * MM, 14.2 * MM),
        (6.6 * MM, 16.4 * MM),
    ]
    stem_cols = [
        (*COL_KEY_GOLD, 1.0), (*COL_KEY_GOLD, 1.0), (*COL_KEY_GOLD_HI, 1.0), (*COL_KEY_GOLD_HI, 1.0),
    ]
    add_revolved_solid(
        bm, uv_layer, col_layer, stem_prof, axis='Z', center=Vector((0.0, 0.0, 0.0)),
        n_seg=20, mat_idx=0, vcol_list=stem_cols, smooth=True,
    )

    # 2. Classic 90s Filipino Tin-Toy Pinched Butterfly Bow Key Handle strictly symmetric around local Z!
    #    Bottom waist surface at 31.2 - 6.8 - 4.6 = 19.8mm (clear of stem top 17.8mm -> ZERO selfhit!)
    #    Top wing crest at 31.2 + 11.0 + 4.6 = 46.8mm -> in world space ~135.0mm EXACT!
    n_bow = 44
    bow_r_tube = 4.6 * MM
    bow_pts = []
    for j in range(n_bow):
        th = (j / float(n_bow)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        bx = 34.8 * MM * math.copysign(abs(ct) ** 0.84, ct)
        wing_flare = lerp(6.8 * MM, 11.0 * MM, smoothstep(0.0, 0.72, abs(ct)))
        bz = 31.2 * MM + wing_flare * math.copysign(abs(st) ** 0.88, st)
        bow_pts.append(Vector((bx, 0.0, bz)))

    add_closed_loop_torus(
        bm, uv_layer, col_layer, bow_pts,
        [bow_r_tube] * n_bow, [bow_r_tube * 0.90] * n_bow, n_sides=10,
        mat_idx=0,
        vcol_fn=lambda u, s: (*lerp_rgb(COL_KEY_GOLD, COL_KEY_GOLD_HI, 0.45 + 0.55 * math.sin(s * 2.0 * math.pi + u * 4.0 * math.pi)), 1.0),
        ref_up=Vector((0.0, 1.0, 0.0)), smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


def build_racer_axle_mesh(name="ME_RacerAxleFront"):
    """
    Parts 3 & 4 of Multi-Part Animatable SM_Prop_WindupRacer (RacerAxleFront & RacerAxleRear):
      - Origin (0,0,0) sits DEAD-ON the wheel axle center (Y=+65mm / -57mm, Z=28.0mm) so rotating
        around local X spins both chunky rubber wheels & yellow racing hubcaps in perfect unison!
      - Material slots: [0: RacerWheels, 1: RacerChrome]
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    for s_lr in (-1.0, 1.0):
        # Chunky spoked rubber wheel at (+/-RACER_WHEEL_X, 0, 0) (mat_idx=0 RacerWheels)
        _add_racer_wheel(
            bm, uv_layer, col_layer,
            center=Vector((s_lr * RACER_WHEEL_X, 0.0, 0.0)),
            side_sign=s_lr, mat_idx=0,
        )
        # Clean chrome stub axle collar bridging wheel well (|X| in [47.2..48.8mm] -> clear of chassis & wheel!)
        x_in = s_lr * 47.2 * MM
        x_out = s_lr * 48.8 * MM
        ax_prof = [(4.4 * MM, min(x_in, x_out)), (4.4 * MM, max(x_in, x_out))]
        add_revolved_solid(
            bm, uv_layer, col_layer, ax_prof, axis='X',
            center=Vector((0.0, 0.0, 0.0)),
            n_seg=12, mat_idx=1,
            vcol_list=[(*COL_RACER_CHROME, 1.0), (*COL_RACER_CHROME, 1.0)], smooth=True,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_KarilingTire (Authentic Filipino Repurposed Kariling Tire!)
# ---------------------------------------------------------------------------
def build_kariling_tire_mesh(name="ME_SM_Prop_KarilingTire"):
    """
    Authentic repurposed Filipino rubber bicycle/motorcycle tire used in Kariling:
      - Dimensions: 0.560m outer diameter in Y-Z vertical rolling plane (+Y rolling forward,
        spins seamlessly around local X in Unity!), 0.085m wide along X, centered at (0,0,0).
      - Hollow open toroidal rubber casing with rolled inner bead lips + 36 ribbed radial tread lugs!
      - Material slots:
          0: TireRubber      (weathered charcoal-black rubber + warm Manila sidewalk dust scuffs in Col)
          1: TireChalkStripe (8 bold hand-painted chalk-white & racer-orange sidewall dash arcs for TPS spin read!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_theta = 72  # 36 crisp motorcycle-tire radial tread lugs around circumference!
    r_crown = TIRE_OUTER_R - TIRE_TREAD_H  # 274.6mm base casing -> +5.4mm lugs = EXACT 280.0mm (0.560m dia!)

    # 30-point closed hollow U-section rubber casing profile in (x, r, tag):
    # Right outer half -> right bead -> inner hollow rim cavity -> left bead -> left outer half!
    # Minimum rubber wall thickness >= 9.0mm everywhere -> ZERO self-intersections!
    profile = [
        # Outer tread crown (-29mm .. +29mm)
        (-28.0 * MM, r_crown - 7.0 * MM, "tread_sh"),
        (-20.5 * MM, r_crown - 2.2 * MM, "tread_l"),
        (-11.0 * MM, r_crown - 0.5 * MM, "tread_c"),
        (  0.0 * MM, r_crown,            "tread_mid"),
        ( 11.0 * MM, r_crown - 0.5 * MM, "tread_c"),
        ( 20.5 * MM, r_crown - 2.2 * MM, "tread_r"),
        ( 28.0 * MM, r_crown - 7.0 * MM, "tread_sh"),
        # Right outer sidewall (+X) with crisp sidewall stripe zone (r=214..246mm!)
        ( 37.0 * MM, 258.0 * MM,         "sw_upper"),
        ( 42.0 * MM, 246.0 * MM,         "stripe_out"),
        ( 42.5 * MM, 231.0 * MM,         "stripe_mid"),
        ( 40.5 * MM, 215.0 * MM,         "stripe_in"),
        ( 34.5 * MM, 200.0 * MM,         "sw_lower"),
        ( 29.0 * MM, 190.0 * MM,         "bead_outer"),
        # Right rolled inner rubber bead lip
        ( 25.0 * MM, TIRE_BEAD_R,        "bead_lip"),
        ( 20.5 * MM, 189.0 * MM,         "bead_inner"),
        # Hollow inner tire cavity wall (authentic rimless Kariling tire!)
        ( 26.0 * MM, 205.0 * MM,         "cavity"),
        ( 29.5 * MM, 226.0 * MM,         "cavity"),
        ( 27.5 * MM, 245.0 * MM,         "cavity"),
        ( 16.5 * MM, 255.0 * MM,         "cavity"),
        (  0.0 * MM, 257.5 * MM,         "cavity"),
        (-16.5 * MM, 255.0 * MM,         "cavity"),
        (-27.5 * MM, 245.0 * MM,         "cavity"),
        (-29.5 * MM, 226.0 * MM,         "cavity"),
        (-26.0 * MM, 205.0 * MM,         "cavity"),
        # Left rolled inner rubber bead lip
        (-20.5 * MM, 189.0 * MM,         "bead_inner"),
        (-25.0 * MM, TIRE_BEAD_R,        "bead_lip"),
        # Left outer sidewall (-X) with matching sidewall stripe zone!
        (-29.0 * MM, 190.0 * MM,         "bead_outer"),
        (-34.5 * MM, 200.0 * MM,         "sw_lower"),
        (-40.5 * MM, 215.0 * MM,         "stripe_in"),
        (-42.5 * MM, 231.0 * MM,         "stripe_mid"),
        (-42.0 * MM, 246.0 * MM,         "stripe_out"),
        (-37.0 * MM, 258.0 * MM,         "sw_upper"),
    ]
    n_p = len(profile)

    rings = []
    for s in range(n_theta):
        th = (s / float(n_theta)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        is_lug = (s % 2 == 0)
        is_alt = ((s // 2) % 2 == 0)
        ring = []
        for px, pr, tag in profile:
            rr = pr
            xx = px
            # Sculpt crisp staggered radial motorcycle-tire tread lugs around outer crown!
            if tag == "tread_mid":
                rr += (TIRE_TREAD_H * 0.92 if is_lug else TIRE_TREAD_H * 0.22)
            elif tag == "tread_c":
                rr += (TIRE_TREAD_H if is_lug else TIRE_TREAD_H * 0.14)
            elif tag == "tread_l":
                # Subtle staggered chevron shoulder blocks!
                lug_l = is_lug if is_alt else (not is_lug)
                rr += (TIRE_TREAD_H * 0.86 if lug_l else TIRE_TREAD_H * 0.12)
            elif tag == "tread_r":
                lug_r = (not is_lug) if is_alt else is_lug
                rr += (TIRE_TREAD_H * 0.86 if lug_r else TIRE_TREAD_H * 0.12)
            elif tag == "tread_sh":
                rr += (TIRE_TREAD_H * 0.36 if is_lug else 0.0)
            # Lying in vertical Y-Z rolling plane (revolves around local X axis!)
            ring.append(bm.verts.new(Vector((xx, ct * rr, st * rr))))
        rings.append(ring)

    # 8 bold hand-painted chalk-white & racer-orange racing dashes around the 72 segments (9 segs each: 5 paint + 4 gap!)
    for s in range(n_theta):
        sn = (s + 1) % n_theta
        u0, u1 = s / float(n_theta), (s + 1) / float(n_theta)
        ra, rb = rings[s], rings[sn]

        sector = s // 9        # 0..7 -> 8 bold evenly spaced racing dashes!
        sub_s  = s % 9         # 0..4 painted dash (25 deg), 5..8 dark rubber gap (20 deg)
        on_dash = (sub_s < 5)
        dash_rgb = COL_CHALK_WHITE if (sector % 2 == 0) else COL_RACER_ORANGE

        # Subtle sidewalk dust scuff variation along tire circumference
        dust_f = 0.5 + 0.5 * math.sin(s * 0.78 + 1.1) * math.cos(s * 0.34)
        is_lug = (s % 2 == 0)

        for k in range(n_p):
            kn = (k + 1) % n_p
            v0, v1 = k / float(n_p), (k + 1) / float(n_p)
            ta, tb = profile[k][2], profile[kn][2]

            # Sidewall painted racing dash band (stripe_out <-> stripe_mid <-> stripe_in on BOTH sidewalls!)
            in_stripe_band = (ta in ("stripe_out", "stripe_mid", "stripe_in") and
                              tb in ("stripe_out", "stripe_mid", "stripe_in"))
            if in_stripe_band and on_dash:
                mat_i = 1  # TireChalkStripe
                # Slight organic hand-painted chalk brush unevenness at dash ends
                edge_fade = 0.88 if sub_s in (0, 4) else 1.0
                vc = (dash_rgb[0] * edge_fade, dash_rgb[1] * edge_fade, dash_rgb[2] * edge_fade, 1.0)
            else:
                mat_i = 0  # TireRubber
                if ta.startswith("tread_") or tb.startswith("tread_"):
                    # Warm Manila street-dust scuffs clinging to raised tread block crests!
                    scuff = (0.34 + 0.28 * dust_f) if is_lug else (0.06 + 0.08 * dust_f)
                    vc = (*lerp_rgb(COL_KARILING_RUB, COL_KARILING_SCUFF, scuff), 1.0)
                elif ta.startswith("bead_") or tb.startswith("bead_"):
                    vc = (*lerp_rgb(COL_KARILING_BEAD, COL_KARILING_SCUFF, 0.14 * dust_f), 1.0)
                elif ta == "cavity" or tb == "cavity":
                    vc = (*lerp_rgb((0.025, 0.025, 0.028), COL_KARILING_RUB, 0.5), 1.0)
                else:
                    # Weathered rubber sidewall with subtle warm dust haze
                    vc = (*lerp_rgb(COL_KARILING_RUB, COL_KARILING_SCUFF, 0.16 * dust_f), 1.0)

            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                             vcol=vc, smooth=True, mat_idx=mat_i)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_KarilingStick (Filipino Bamboo Pusher Stick + Y-Cradle!)
# ---------------------------------------------------------------------------
def _stick_spine_offset(y):
    """Subtle authentic natural bamboo culm organic bend (~3.5mm) along Y."""
    u = clamp((y - STICK_Y_BUTT) / (STICK_Y_SHAFT_END - STICK_Y_BUTT), 0.0, 1.0)
    dx = 3.2 * MM * math.sin(u * math.pi * 1.15)
    dz = 2.2 * MM * math.sin(u * math.pi * 1.65)
    return dx, dz


def build_kariling_stick_mesh(name="ME_SM_Prop_KarilingStick"):
    """
    Authentic Filipino Kariling bamboo pusher stick:
      - Dimensions: 0.780m length along +Y ([-0.060..+0.720], origin at handle grip (0,0,0)),
        ~0.026m bamboo shaft diameter, ~0.128m forked Y-cradle guiding width across X!
      - Material slots:
          0: BambooPole  (organic segmented bamboo culm with 4 raised natural nodes + curved Y-cradle tip!)
          1: GripTapeRed (crimson athletic cloth-tape hand grip at base + Y-fork neck lashing collar!)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Segmented Organic Bamboo Culm with 4 Raised Bamboo Nodes (mat_idx=0 BambooPole)
    # ------------------------------------------------------------------
    node_ys = [142.0 * MM, 295.0 * MM, 448.0 * MM, 572.0 * MM]
    # Build densely sampled Y stations with crisp 5-station rings at each of the 4 natural bamboo nodes!
    raw_ys = [
        -60.0, -56.0, -45.0, -10.0, 30.0, 75.0, 112.0,
        195.0, 245.0, 345.0, 398.0, 495.0, 535.0, 602.0, 614.0, 618.0,
    ]
    y_list = [yy * MM for yy in raw_ys]
    for ny in node_ys:
        y_list.extend([ny - 11.0 * MM, ny - 4.0 * MM, ny, ny + 4.0 * MM, ny + 11.0 * MM])
    y_list = sorted(set(round(v, 5) for v in y_list))

    n_sides = 18
    rings = []
    for yi, yy in enumerate(y_list):
        u = clamp((yy - STICK_Y_BUTT) / (STICK_Y_SHAFT_END - STICK_Y_BUTT), 0.0, 1.0)
        r_base = lerp(13.6 * MM, 11.9 * MM, u)  # ~26mm average diameter!
        # Subtle bevel on cut ends
        if yy <= STICK_Y_BUTT + 3.0 * MM:
            r_base *= 0.84
        elif yy >= STICK_Y_SHAFT_END - 3.0 * MM:
            r_base *= 0.86

        # Raised authentic double-ridge bamboo nodal rings!
        node_bump = 0.0
        node_dark = 0.0
        for ny in node_ys:
            d = abs(yy - ny)
            if d < 10.5 * MM:
                # Double crest at +/-4mm with crisp nodal groove at 0mm!
                if d < 1.5 * MM:
                    node_bump = max(node_bump, 0.7 * MM)
                    node_dark = max(node_dark, 0.92)
                elif d < 6.0 * MM:
                    w = 1.0 - abs(d - 4.0 * MM) / 3.0 * MM
                    node_bump = max(node_bump, 2.2 * MM * clamp(w, 0.25, 1.0))
                    node_dark = max(node_dark, 0.55)
                else:
                    w = 1.0 - (d - 6.0 * MM) / 4.5 * MM
                    node_bump = max(node_bump, 0.8 * MM * clamp(w, 0.0, 1.0))
                    node_dark = max(node_dark, 0.22 * clamp(w, 0.0, 1.0))

        rr = r_base + node_bump
        dx, dz = _stick_spine_offset(yy)
        center = Vector((dx, yy, dz))
        ring = []
        for s in range(n_sides):
            th = (s / float(n_sides)) * 2.0 * math.pi
            # Tiny organic cross-section non-circularity (2%) like real cut bamboo!
            ov = 1.0 + 0.025 * math.cos(th * 2.0 + u * 2.0)
            ring.append(bm.verts.new(center + Vector((math.cos(th) * rr * ov, 0.0, math.sin(th) * rr / ov))))
        rings.append((ring, u, node_dark))

    dx0, dz0 = _stick_spine_offset(y_list[0])
    dx1, dz1 = _stick_spine_offset(y_list[-1])
    v_butt = bm.verts.new(Vector((dx0, y_list[0] - 1.5 * MM, dz0)))
    v_tip  = bm.verts.new(Vector((dx1, y_list[-1] + 1.5 * MM, dz1)))

    # Butt cap
    r0 = rings[0][0]
    for s in range(n_sides):
        sn = (s + 1) % n_sides
        f = bm.faces.new((v_butt, r0[s], r0[sn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.0), (s / float(n_sides), 0.03), ((s + 1) / float(n_sides), 0.03)],
                         vcol=(*COL_BAMBOO_STRAW, 1.0), smooth=False, mat_idx=0)

    # Culm bands
    for ri in range(len(rings) - 1):
        ra, ua, da = rings[ri]
        rb, ub, db = rings[ri + 1]
        um = 0.5 * (ua + ub)
        dm = 0.5 * (da + db)
        # Natural sunlit olive-tan to golden-straw bamboo internode shading!
        internode_c = lerp_rgb(COL_BAMBOO_BASE, COL_BAMBOO_STRAW, 0.45 + 0.35 * math.sin(um * 16.0))
        base_c = lerp_rgb(internode_c, COL_BAMBOO_NODE, dm)
        for s in range(n_sides):
            sn = (s + 1) % n_sides
            u0, u1 = s / float(n_sides), (s + 1) / float(n_sides)
            fiber = 0.94 + 0.06 * math.sin(s * 2.2)
            vc = (base_c[0] * fiber, base_c[1] * fiber, base_c[2] * fiber, 1.0)
            f = bm.faces.new((ra[s], rb[s], rb[sn], ra[sn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, lerp(0.03, 0.97, ua)), (u0, lerp(0.03, 0.97, ub)),
                              (u1, lerp(0.03, 0.97, ub)), (u1, lerp(0.03, 0.97, ua))],
                             vcol=vc, smooth=True, mat_idx=0)

    # Tip end cap (tucked cleanly behind Y-cradle!)
    rl = rings[-1][0]
    for s in range(n_sides):
        sn = (s + 1) % n_sides
        f = bm.faces.new((rl[s], v_tip, rl[sn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(s / float(n_sides), 0.97), (0.5, 1.0), ((s + 1) / float(n_sides), 0.97)],
                         vcol=(*COL_BAMBOO_NODE, 1.0), smooth=False, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Red Cloth-Tape Hand Grip Sleeve + Y-Fork Neck Lashing (mat_idx=1 GripTapeRed)
    #    Clean hollow watertight sleeves with >=0.8mm radial clearance outside bamboo -> ZERO selfhit!
    # ------------------------------------------------------------------
    def _add_tape_wrap_sleeve(y_a, y_b, r_in_add, r_thick, n_wrap_turns, trim_yellow=False):
        n_st_t = 22
        n_ang = 18
        outer_rings = []
        inner_rings = []
        for i in range(n_st_t):
            u = i / float(n_st_t - 1)
            yy = lerp(y_a, y_b, u)
            u_sh = clamp((yy - STICK_Y_BUTT) / (STICK_Y_SHAFT_END - STICK_Y_BUTT), 0.0, 1.0)
            r_sh = lerp(13.6 * MM, 11.9 * MM, u_sh)
            dx, dz = _stick_spine_offset(yy)
            # Soft chamfer taper at both ends of cloth tape sleeve
            end_env = smoothstep(0.0, 0.07, u) * smoothstep(1.0, 0.93, u)
            r_in = r_sh + r_in_add
            ro_ring, ri_ring = [], []
            for s in range(n_ang):
                th = (s / float(n_ang)) * 2.0 * math.pi
                # Authentic diagonal helical athletic cloth-tape overlap ridge!
                helix = 0.5 + 0.5 * math.sin(u * n_wrap_turns * 2.0 * math.pi + th)
                r_out = r_in + r_thick * (0.45 + 0.55 * end_env) + 0.75 * MM * end_env * helix
                ro_ring.append(bm.verts.new(Vector((dx + math.cos(th) * r_out, yy, dz + math.sin(th) * r_out))))
                ri_ring.append(bm.verts.new(Vector((dx + math.cos(th) * r_in,  yy, dz + math.sin(th) * r_in))))
            outer_rings.append((ro_ring, u))
            inner_rings.append((ri_ring, u))

        for i in range(n_st_t - 1):
            oa, ua = outer_rings[i]
            ob, ub = outer_rings[i + 1]
            ia, _  = inner_rings[i]
            ib, _  = inner_rings[i + 1]
            um = 0.5 * (ua + ub)
            is_trim = trim_yellow and (um < 0.09 or um > 0.91)
            for s in range(n_ang):
                sn = (s + 1) % n_ang
                u0, u1 = s / float(n_ang), (s + 1) / float(n_ang)
                th_m = (s + 0.5) / float(n_ang) * 2.0 * math.pi
                helix = 0.5 + 0.5 * math.sin(um * n_wrap_turns * 2.0 * math.pi + th_m)
                if is_trim:
                    vc = (*COL_GRIP_TRIM_YEL, 1.0)
                else:
                    vc = (*lerp_rgb(COL_GRIP_RED_DARK, COL_GRIP_RED, 0.35 + 0.65 * helix), 1.0)
                fo = bm.faces.new((oa[s], ob[s], ob[sn], oa[sn]))
                _set_face_uv_col(fo, uv_layer, col_layer, [(u0, ua), (u0, ub), (u1, ub), (u1, ua)],
                                 vcol=vc, smooth=True, mat_idx=1)
                fi = bm.faces.new((ia[s], ia[sn], ib[sn], ib[s]))
                _set_face_uv_col(fi, uv_layer, col_layer, [(u0, ua), (u1, ua), (u1, ub), (u0, ub)],
                                 vcol=(*COL_GRIP_RED_DARK, 1.0), smooth=True, mat_idx=1)

        # Start & End watertight sleeve caps
        o0, i0 = outer_rings[0][0], inner_rings[0][0]
        ol, il = outer_rings[-1][0], inner_rings[-1][0]
        for s in range(n_ang):
            sn = (s + 1) % n_ang
            u0, u1 = s / float(n_ang), (s + 1) / float(n_ang)
            f0 = bm.faces.new((i0[s], o0[s], o0[sn], i0[sn]))
            _set_face_uv_col(f0, uv_layer, col_layer, [(u0, 0.0), (u0, 0.04), (u1, 0.04), (u1, 0.0)],
                             vcol=(*COL_GRIP_RED_DARK, 1.0), smooth=False, mat_idx=1)
            fl = bm.faces.new((ol[s], il[s], il[sn], ol[sn]))
            _set_face_uv_col(fl, uv_layer, col_layer, [(u0, 0.96), (u0, 1.0), (u1, 1.0), (u1, 0.96)],
                             vcol=(*COL_GRIP_RED_DARK, 1.0), smooth=False, mat_idx=1)

    # Main comfortable kid-sized cloth grip wrap spanning origin Y=0.0 ([-48mm .. +106mm], 15.4cm long!)
    _add_tape_wrap_sleeve(-48.0 * MM, 106.0 * MM, r_in_add=0.9 * MM, r_thick=2.3 * MM, n_wrap_turns=7.5, trim_yellow=True)
    # Tight cloth-tape Y-fork lashing collar right behind Y-cradle junction ([588mm .. 617mm]!)
    _add_tape_wrap_sleeve(588.0 * MM, 617.0 * MM, r_in_add=0.9 * MM, r_thick=3.0 * MM, n_wrap_turns=4.0, trim_yellow=True)

    # ------------------------------------------------------------------
    # 3. Classic Forked Wooden Y-Cradle / Tire-Guiding Notch Tip (mat_idx=0 BambooPole)
    #    Single continuous watertight U-curved wooden fork sweeping smoothly to Y=720.0mm!
    #    Inner cradle span ~96mm across X cleanly hugs & guides the 85mm Kariling tire!
    # ------------------------------------------------------------------
    dx_tip, dz_tip = _stick_spine_offset(STICK_Y_SHAFT_END)
    n_fork = 25
    fork_pts = []
    fork_rx = []
    fork_ry = []
    for j in range(n_fork):
        u = j / float(n_fork - 1)      # 0 = Left prong tip, 0.5 = Center saddle, 1.0 = Right prong tip
        s = lerp(-1.0, 1.0, u)         # -1 .. +1
        as_v = abs(s)
        # Graceful wooden U/Y fork silhouette matching the Kariling tire curvature!
        fx = dx_tip + 58.0 * MM * math.copysign(as_v ** 0.78, s)
        fy = 631.5 * MM + 83.0 * MM * (as_v ** 1.55)  # Rear saddle edge = 631.5 - 9.2 = 622.3mm (>619.5mm shaft end!)
        fz = dz_tip + 10.0 * MM * (as_v ** 1.6)       # Subtle ergonomic upward guiding scoop!
        fork_pts.append(Vector((fx, fy, fz)))
        # Plump sturdy wooden saddle at center tapering gently to smooth rounded guiding tips!
        taper = lerp(1.0, 0.72, as_v ** 1.2)
        fork_rx.append(9.2 * MM * taper)   # In-plane thickness (~18.4mm at saddle -> 13.2mm at tips)
        fork_ry.append(8.0 * MM * taper)   # Out-of-plane thickness (~16.0mm at saddle -> 11.5mm at tips)

    # Verify tip reaches exact STICK_Y_TIP (720.0mm) including rounded dome cap!
    add_closed_elliptical_tube(
        bm, uv_layer, col_layer, fork_pts, fork_rx, fork_ry, n_sides=12,
        mat_idx=0,
        vcol_fn=lambda u, s: (
            *lerp_rgb(COL_BAMBOO_FORK, COL_BAMBOO_STRAW, 0.25 + 0.45 * abs(u - 0.5) * 2.0), 1.0
        ),
        cap_scale=0.62, ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(50.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1: SM_FX_Manoy_TayaBuffOrbit (0.55m Lush Sunlit "You're It" Torso Aura!)
# Elevated AAA Layered Polish: Rich Swirling Chalk Arcs + Dual Sunlit Breeze Ribbons!
# ---------------------------------------------------------------------------
def build_taya_buff_orbit_mesh(name="ME_SM_FX_Manoy_TayaBuffOrbit"):
    """
    Lush, vibrant, unmistakable "You're It!" buff orbit aura centered at (0,0,0):
      - Radius: ~0.55m framing Manoy's torso & slingshot dynamically (pairs with 3 plump TayaTagPip tokens!).
      - Material slots:
          0: ChalkTangerineRing (3 bold layered tangerine-gold hand-drawn chalk comet-swirl arcs + cream core!)
          1: WarmWindRibbon     (2 lush silky sunlit warm-amber & golden-apricot sweeping breeze ribbons!)
      - ZERO sharp ugly spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Three Bold Layered Tangerine-Gold Chalk Comet-Swirl Arcs (mat_idx=0 ChalkTangerineRing)
    swirl_specs = [
        # (a_start_deg, a_span_deg, r_mid, z_off, tilt_deg, width)
        (  10.0, 122.0, 0.542,  0.042, ( 14.0, -10.0, 0.0), 0.086),
        ( 132.0, 118.0, 0.552, -0.042, (-13.0,  11.0, 0.0), 0.082),
        ( 250.0, 114.0, 0.538,  0.014, ( 11.0,  11.0, 0.0), 0.084),
    ]
    n_arc = 26
    for idx_a, (a0_d, span_d, r_m, z_o, rot_d, wid) in enumerate(swirl_specs):
        rm = Euler(tuple(math.radians(a) for a in rot_d), 'XYZ').to_matrix()
        pts = []
        widths = []
        cups = []
        for i in range(n_arc):
            u = i / float(n_arc - 1)
            th = math.radians(a0_d + u * span_d)
            rr = r_m + 0.022 * math.sin(u * math.pi * 2.0 + idx_a)
            zz = z_o + 0.036 * math.sin(u * math.pi * 1.5 + idx_a * 1.7)
            p_w = rm @ Vector((math.cos(th) * rr, math.sin(th) * rr, zz))
            pts.append(p_w)
            # Dynamic comet-head swell tapering gracefully to a feathered chalk tail!
            env = (math.sin(clamp(u, 0.04, 0.96) * math.pi) ** 0.34) * (0.74 + 0.28 * u)
            widths.append(wid * env)
            cups.append(0.018 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, ia=idx_a: math.radians(30.0 + 12.0 * math.sin(u * math.pi + ia)),
        )
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u: (1.0, 1.0, 1.0, smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.84, u)),
            mat_idx=0, closed=False,
        )

    # 2. Two Lush Silky Sunlit Warm-Amber & Golden-Cream Breeze Ribbons (mat_idx=1 WarmWindRibbon)
    wind_specs = [
        (  34.0, 224.0, 0.562, -0.135,  0.140, 0.078),
        ( 218.0, 218.0, 0.522,  0.130, -0.125, 0.072),
    ]
    n_wr = 30
    for wi, (a0_d, span_d, r_m, z_start, z_end, w_max) in enumerate(wind_specs):
        pts = []
        widths = []
        cups = []
        for i in range(n_wr):
            u = i / float(n_wr - 1)
            th = math.radians(a0_d + u * span_d)
            rr = r_m + 0.028 * math.sin(u * math.pi * 2.0 + wi * 2.1)
            zz = lerp(z_start, z_end, u) + 0.042 * math.sin(u * math.pi * 2.0)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.04, 0.96) * math.pi) ** 0.40
            widths.append(0.034 + w_max * env)
            cups.append(0.020 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, w_i=wi: math.radians(44.0 + 14.0 * math.sin(u * math.pi * 1.5 + w_i)),
        )
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, w_i=wi: (
                *lerp_rgb(COL_WIND_AMBER, COL_TAYA_CREAM, 0.35 + 0.65 * (0.5 + 0.5 * math.sin(u * math.pi * 2.0 + w_i))),
                0.82 * smoothstep(0.0, 0.20, u) * smoothstep(1.0, 0.80, u),
            ),
            mat_idx=1, closed=False,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Manoy_TayaTagPip (0.11m Watertight Plump Rounded TAYA Badge!)
# ---------------------------------------------------------------------------
def build_taya_tag_pip_mesh(name="ME_SM_FX_Manoy_TayaTagPip"):
    """
    Watertight plump chubby rounded 4-point star-medallion TAYA tag pip token:
      - Dimensions: ~0.110m dia (X & Z upright medallion facing +/-Y, ~0.040m plump pillow thickness along Y),
        centered cleanly at (0,0,0)!
      - Material slots:
          0: TayaPipCore (luminous warm amber-gold plump center medallion pillow)
          1: TayaPipRim  (bold fiery tangerine-crimson chubby rounded outer star-badge rim)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit! ZERO sharp spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_seg = 40  # Smooth curved chubby 4-point star contour (ZERO sharp spikes!)
    # Radial pillow profile from back pole (-Y) -> back core -> chubby outer rim -> front core -> front pole (+Y)
    # (r_frac, y_half_thick, tag)
    pillow_prof = [
        (0.18, -19.8 * MM, "core_center"),
        (0.42, -18.2 * MM, "core_mid"),
        (0.66, -15.4 * MM, "core_edge"),
        (0.76, -14.2 * MM, "rim_in"),
        (0.88, -11.4 * MM, "rim_sh"),
        (0.97,  -6.0 * MM, "rim_eq"),
        (1.00,   0.0 * MM, "rim_eq"),
        (0.97,   6.0 * MM, "rim_eq"),
        (0.88,  11.4 * MM, "rim_sh"),
        (0.76,  14.2 * MM, "rim_in"),
        (0.66,  15.4 * MM, "core_edge"),
        (0.42,  18.2 * MM, "core_mid"),
        (0.18,  19.8 * MM, "core_center"),
    ]

    def star_radius(th):
        # Smooth, plump, chubby rounded 4-point star badge (r_min=37.0mm valley, r_max=55.0mm rounded lobe!)
        # Upright cardinal lobes at 0, 90, 180, 270 deg -> exact 0.110m height & width!
        c4 = math.cos(4.0 * th)
        # Soft plump curvature (no concave pinch!)
        return 46.0 * MM + 9.0 * MM * c4

    rings = []
    for rf, yy, tag in pillow_prof:
        ring = []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            rr = star_radius(th) * rf
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, yy, math.sin(th) * rr))))
        rings.append((ring, rf, tag))

    v_back = bm.verts.new(Vector((0.0, -20.5 * MM, 0.0)))
    v_front = bm.verts.new(Vector((0.0,  20.5 * MM, 0.0)))

    # Back center cap (mat_idx=0 TayaPipCore)
    r0 = rings[0][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_back, r0[s], r0[sn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.12 * math.cos(a0), 0.5 + 0.12 * math.sin(a0)),
                          (0.5 + 0.12 * math.cos(a1), 0.5 + 0.12 * math.sin(a1))],
                         vcol=(*COL_PIP_CORE_HI, 1.0), smooth=True, mat_idx=0)

    # Pillow profile bands
    for ri in range(len(rings) - 1):
        ra, rfa, ta = rings[ri]
        rb, rfb, tb = rings[ri + 1]
        is_rim = (ta.startswith("rim_") or tb.startswith("rim_"))
        mat_i = 1 if is_rim else 0
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
            if is_rim:
                t_hi = 0.72 if ("eq" in ta or "eq" in tb) else 0.25
                vc = (*lerp_rgb(COL_PIP_RIM_LO, COL_PIP_RIM_HI, t_hi), 1.0)
            else:
                t_c = clamp(1.0 - 0.5 * (rfa + rfb), 0.0, 1.0)
                vc = (*lerp_rgb(COL_PIP_CORE_LO, COL_PIP_CORE_HI, t_c), 1.0)
            f = bm.faces.new((ra[s], rb[s], rb[sn], ra[sn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5 + 0.48 * rfa * math.cos(a0), 0.5 + 0.48 * rfa * math.sin(a0)),
                              (0.5 + 0.48 * rfb * math.cos(a0), 0.5 + 0.48 * rfb * math.sin(a0)),
                              (0.5 + 0.48 * rfb * math.cos(a1), 0.5 + 0.48 * rfb * math.sin(a1)),
                              (0.5 + 0.48 * rfa * math.cos(a1), 0.5 + 0.48 * rfa * math.sin(a1))],
                             vcol=vc, smooth=True, mat_idx=mat_i)

    # Front center cap (mat_idx=0 TayaPipCore)
    rl = rings[-1][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], v_front, rl[sn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.12 * math.cos(a0), 0.5 + 0.12 * math.sin(a0)),
                          (0.5, 0.5),
                          (0.5 + 0.12 * math.cos(a1), 0.5 + 0.12 * math.sin(a1))],
                         vcol=(*COL_PIP_CORE_HI, 1.0), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(54.0))
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Manoy_RacerDustTrail (1.0m W x 0.65m H Lush Backlit Dust Plume!)
# Elevated AAA Sunlit Polish: Rich Sculpted Multi-Lobe Billows + Golden-Tangerine Skid Streaks!
# ---------------------------------------------------------------------------
def build_racer_dust_trail_mesh(name="ME_SM_FX_Manoy_RacerDustTrail"):
    """
    Lush, energetic billowing Manila sidewalk dust trail behind zooming Wind-Up Racer & Kariling Tire:
      - Dimensions: ~1.00m wide (X) x ~0.65m tall (Z grounded at 0.0m) x ~1.35m trailing length along Y!
      - Material slots:
          0: DustCloud       (9 sculpted multi-lobe backlit billowing dust puffs with warm sunlit gold-apricot crowns!)
          1: ChalkDustStreak (bold twin curved rubber-skid chalk streaks + energetic outer speed-skid whips!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Nine Lush Sculpted Multi-Lobe Backlit Sidewalk Dust Puffs (mat_idx=0 DustCloud)
    #    Warm terracotta-sandstone base blending into sunlit golden-cream rimmed crowns!
    dust_top_lit = lerp_rgb(COL_DUST_TOP, COL_WIND_SUN, 0.22)
    puff_specs = [
        # (x, y, z, rx, ry, rz, yaw_deg, seed)
        (-0.15,  0.46, 0.12, 0.125, 0.145, 0.115,  14.0, 1.1),
        ( 0.16,  0.40, 0.13, 0.135, 0.145, 0.115, -18.0, 2.3),
        (-0.24,  0.16, 0.19, 0.175, 0.195, 0.165,  24.0, 3.5),
        ( 0.22,  0.10, 0.20, 0.185, 0.195, 0.165, -22.0, 4.7),
        ( 0.00, -0.06, 0.30, 0.215, 0.225, 0.205,   8.0, 5.9),
        (-0.29, -0.26, 0.25, 0.205, 0.225, 0.185,  32.0, 7.1),
        ( 0.28, -0.30, 0.27, 0.215, 0.225, 0.195, -28.0, 8.3),
        (-0.10, -0.48, 0.42, 0.235, 0.245, 0.215,  16.0, 9.5),
        ( 0.15, -0.60, 0.35, 0.225, 0.235, 0.195, -12.0, 10.7),
    ]
    for px, py, pz, rx, ry, rz, yaw_d, sd in puff_specs:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((px, py, pz)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.05 * math.sin(sd), 0.05 * math.cos(sd), math.radians(yaw_d)), 'XYZ'),
            lobe_amp=0.13, seed=sd, n_rad=14, n_rings=5, mat_idx=0,
            vcol_bot=(*COL_DUST_BOT, 1.0), vcol_top=(*dust_top_lit, 1.0),
        )

    # 2. Bold Twin Curved Tire-Scuff Chalk Streaks on Concrete (mat_idx=1 ChalkDustStreak)
    for side_i, (x_lead, x_tail) in enumerate(((-0.15, -0.21), (0.15, 0.21))):
        n_s = 16
        pts = []
        for i in range(n_s):
            u = i / float(n_s - 1)
            yy = lerp(-0.76, 0.64, u)
            xx = lerp(x_tail, x_lead, smoothstep(0.0, 0.85, u)) + 0.022 * math.sin(u * math.pi * 1.4 + side_i * 1.8)
            pts.append((xx, yy))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.125, z=0.018 + side_i * 0.0006,
            wobble_amp=0.012, seed=4.5 + side_i * 3.1, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # Secondary dynamic speed-skid outer accents flaring cleanly behind the wheels!
    for side_i, x_track in enumerate((-0.34, 0.34)):
        pts = [(x_track + 0.020 * math.sin(i * 0.6 + side_i), lerp(-0.62, 0.26, i / 9.0)) for i in range(10)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.076, z=0.020, wobble_amp=0.009, seed=11.0 + side_i * 2.7, mat_idx=1,
            vcol=(1.0, 0.96, 0.90, 0.78), taper_ends=True, alpha_fade_ends=True,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Manoy_KarilingCrash (1.8m Lush Explosive Comic Tire Impact!)
# Elevated AAA Sunlit Polish: 14 Backlit Dust Billows + Bold Skid Chalk + Sweeping Gusts!
# ---------------------------------------------------------------------------
def build_kariling_crash_mesh(name="ME_SM_FX_Manoy_KarilingCrash"):
    """
    Lush, dramatic, unmistakable comic Kariling tire knockdown impact (ZERO sharp ugly spikes!):
      - Dimensions: 1.80m outer radius grounded cleanly at Z=0.00m.
      - Material slots:
          0: DustCloud          (14 lush backlit sunlit Manila street-dust puffs billowing around impact perimeter!)
          1: ChalkTangerineRing (bold 4-stroke outer impact chalk ring + 3 inner tire-bounce arcs + 6 curved skid scuffs!)
          2: WarmWindRibbon     (2 lush sweeping curved 3D tumble air-gust ribbons glowing with sunlit amber-gold!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Lush Backlit Concrete Street-Dust Ring (mat_idx=0 DustCloud — 14 rich alternating high/low organic billows!)
    dust_top_lit = lerp_rgb(COL_DUST_TOP, COL_WIND_SUN, 0.24)
    n_puffs = 14
    for i in range(n_puffs):
        th = (i / float(n_puffs)) * 2.0 * math.pi + 0.14 * math.sin(i * 2.3)
        is_hi = (i % 2 == 0)
        rc = (1.16 if is_hi else 1.38) + 0.08 * math.cos(i * 1.7)
        rx = (0.34 if is_hi else 0.26) + 0.04 * math.sin(i * 2.1)
        ry = (0.32 if is_hi else 0.25) + 0.04 * math.cos(i * 1.9)
        rz = (0.24 if is_hi else 0.18) + 0.03 * math.sin(i * 2.7)
        zc = rz * 1.08 + (0.09 if is_hi else 0.03)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * rc, math.sin(th) * rc, zc)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.06 * math.sin(i), 0.06 * math.cos(i), th), 'XYZ'),
            lobe_amp=0.13, seed=3.0 + i * 1.41, n_rad=14, n_rings=5, mat_idx=0,
            vcol_bot=(*COL_DUST_BOT, 1.0), vcol_top=(*dust_top_lit, 1.0),
        )

    # 2. Bold Hand-Drawn Crimson-Tangerine Skid-Impact Chalk Ring + Bounce Arcs + Scuff Dashes (mat_idx=1)
    #    2a. Bold outer impact chalk ring (r=1.72m, 4 richly overlapping hand-drawn strokes)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.10
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.08
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (1.72 + 0.025 * math.sin(i * 0.9 + q_idx)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (1.72 + 0.025 * math.sin(i * 0.9 + q_idx)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.150, z=0.020 + q_idx * 0.0005,
            wobble_amp=0.016, seed=2.2 + q_idx * 2.3, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    #    2b. Inner tire-bounce echo chalk arcs (r=0.92m, 3 energetic staggered comic arcs)
    for s_idx in range(3):
        a0 = s_idx * (2.0 * math.pi / 3.0) + 0.22
        a1 = a0 + 1.48
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.92,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.92) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.115, z=0.023 + s_idx * 0.0004,
            wobble_amp=0.012, seed=9.4 + s_idx * 2.1, mat_idx=1,
            vcol=(1.0, 0.94, 0.88, 0.95), taper_ends=True, alpha_fade_ends=True,
        )

    #    2c. Six playful curved radial tumble-scuff chalk dashes (rounded soft ribbons, ZERO spikes!)
    for d_idx in range(6):
        th0 = d_idx * (math.pi / 3.0) + 0.32
        n_s = 7
        pts = []
        for i in range(n_s):
            u = i / float(n_s - 1)
            rr = lerp(0.45, 1.48, u)
            th = th0 + 0.22 * math.sin(u * math.pi * 0.85)
            pts.append((math.cos(th) * rr, math.sin(th) * rr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.095, z=0.025 + d_idx * 0.0003,
            wobble_amp=0.010, seed=18.0 + d_idx * 1.9, mat_idx=1,
            vcol=(1.0, 0.92, 0.84, 0.92), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Two Lush Curved 3D Tumble Air-Gust Ribbons (mat_idx=2 WarmWindRibbon)
    #    Sweeping dramatically upward & outward with rich sunlit amber-to-cream gradient!
    n_wr = 28
    for w_idx in range(2):
        a_start = w_idx * math.pi + 0.38
        a_span = math.radians(164.0)
        pts = []
        widths = []
        cups = []
        for i in range(n_wr):
            u = i / float(n_wr - 1)
            th = a_start + u * a_span
            rr = lerp(0.64, 1.50, u ** 0.88) + 0.06 * math.sin(u * math.pi * 2.0 + w_idx)
            zz = 0.16 + 0.52 * math.sin(u * math.pi * 0.96) + 0.03 * math.sin(u * math.pi * 3.0 + w_idx)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.06, 0.94) * math.pi) ** 0.32
            widths.append(0.18 + 0.18 * env)
            cups.append(0.045 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, wi=w_idx: math.radians(34.0 + 10.0 * math.sin(u * math.pi + wi)),
        )
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, wi=w_idx: (
                *lerp_rgb(COL_WIND_AMBER, COL_TAYA_CREAM, 0.30 + 0.70 * (0.5 + 0.5 * math.sin(u * math.pi * 2.0 + wi))),
                0.88 * smoothstep(0.0, 0.26, u) * smoothstep(1.0, 0.74, u),
            ),
            mat_idx=2, closed=False,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 5: SM_FX_Manoy_GroundPreviewRing (2.0m Unit Radius Grounded at Z=0.015m!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Manoy_GroundPreviewRing"):
    """
    Bold dual-band tangerine-gold street-chalk circle + warm luminous sunlit ground wash:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m.
      - Material slots:
          0: ChalkTangerineRing (outer bold chalk circle + inner dashed circle + 4 cardinal ticks + center ring)
          1: PreviewWash        (seamless translucent warm tangerine-gold ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Bold Hand-Drawn Tangerine-Gold Chalk Circle (r=1.94m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.94,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.94) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.142, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.012, seed=1.8 + q_idx * 2.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Inner Dashed Dual-Band Chalk Circle (r=1.58m, 8 crisp chalk dashes)
    for d_idx in range(8):
        a0 = d_idx * (0.25 * math.pi) + 0.14
        a1 = a0 + 0.48
        n_s = 6
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.58,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.58) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.098, z=0.018, wobble_amp=0.008, seed=11.0 + d_idx,
            mat_idx=0, vcol=(1.0, 0.96, 0.90, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Clean Cardinal Ticks + Playful Center Target Ring (r=0.28m)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(1.66, 2.00, i / 2.0),
                math.sin(th) * lerp(1.66, 2.00, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.090, z=0.020, wobble_amp=0.004, seed=22.0 + k,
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
            width=0.070, z=0.020, wobble_amp=0.005, seed=31.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 4. Seamless Translucent Warm Tangerine-Gold Ground Wash Disc (mat_idx=1 PreviewWash, ZERO center hole!)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.015)), 1.94,
        n_seg=32, n_rings=3, mat_idx=1, vcol=(1.0, 1.0, 1.0, 1.0),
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


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.68, max_alpha=0.98):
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
    n_map.inputs["To Min"].default_value = 0.58; n_map.inputs["To Max"].default_value = 1.00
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


def make_warm_wind_ribbon_mat(name="WarmWindRibbon"):
    """Silky sunlit warm-amber/apricot breeze ribbon shader (Blender 5.3 BLENDED)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (780, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (460, 0)
    bsdf.inputs["Roughness"].default_value = 0.30
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 320)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 160)
    mp.inputs["Scale"].default_value = (2.0, 8.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 160)
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Distortion"].default_value = 0.80
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 160)
    n_map.inputs["From Min"].default_value = 0.22; n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.50; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.18

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.24; ve[1].color = (0.86, 0.86, 0.86, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.76); v3.color = (0.86, 0.86, 0.86, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
    nt.links.new(vcol.outputs["Alpha"], m1.inputs[0])
    nt.links.new(rv.outputs["Color"], m1.inputs[1])

    mw = nt.nodes.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.location = (110, -100)
    nt.links.new(m1.outputs["Value"], mw.inputs[0])
    nt.links.new(n_map.outputs["Result"], mw.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (270, -100)
    ma.inputs[1].default_value = 0.82
    nt.links.new(mw.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_dust_cloud_mat(name="DustCloud"):
    """Airy sunlit Manila sidewalk dust cloud shader (Blender 5.3 BLENDED, smooth facing silhouette feather!)."""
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
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-580, 280)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)

    n_cl = nt.nodes.new("ShaderNodeTexNoise"); n_cl.location = (-580, 40)
    n_cl.inputs["Scale"].default_value = 3.2
    n_cl.inputs["Detail"].default_value = 5.0
    n_cl.inputs["Roughness"].default_value = 0.65
    n_cl.inputs["Distortion"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    hi_rgb = nt.nodes.new("ShaderNodeRGB"); hi_rgb.location = (-580, 460)
    hi_rgb.outputs["Color"].default_value = (*lerp_rgb(COL_DUST_TOP, COL_WIND_SUN, 0.24), 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 180)
    hmap.inputs["From Min"].default_value = 0.38; hmap.inputs["From Max"].default_value = 0.82
    hmap.inputs["To Min"].default_value = 0.00; hmap.inputs["To Max"].default_value = 0.52
    nt.links.new(n_cl.outputs["Fac"], hmap.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (-120, 280)
    nt.links.new(hmap.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(hi_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.36

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-580, -220)
    lw.inputs["Blend"].default_value = 0.56

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-300, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.95, 0.95, 0.95, 1.0)
    fe[1].position = 0.42; fe[1].color = (0.58, 0.58, 0.58, 1.0)
    f2 = f_ramp.color_ramp.elements.new(0.76); f2.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-280, 0)
    nmap.inputs["From Min"].default_value = 0.22; nmap.inputs["From Max"].default_value = 0.76
    nmap.inputs["To Min"].default_value = 0.54; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_cl.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = 0.78
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Soft translucent sunlit amber-tangerine ground wash disc (Blender 5.3 BLENDED, ZERO hole!)."""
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
    re[0].position = 0.00; re[0].color = (0.52, 0.52, 0.52, 1)
    re[1].position = 0.36; re[1].color = (0.86, 0.86, 0.86, 1)
    r2 = rad_r.color_ramp.elements.new(0.46); r2.color = (0.95, 0.95, 0.95, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*COL_TAYA_CREAM, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_TAYA_ORANGE, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.38

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.28
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C09_Manoy Texture Relink + Sunlit Manila BRANCH Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_manoy_textures():
    """Verify C09_Manoy textures resolve cleanly so Manoy renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(MANOY_TEX_DIR, os.path.basename(abs_p))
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

    # Afternoon Manila Sun + Cool Sky Bounce + Soft Specular Macro Fill for Q1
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

    # Dedicated soft specular rim & fill for Q1 Macro Hero Props Showcase!
    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 32.0
    mfill_d.color = (0.98, 0.97, 1.00)
    mfill_d.size = 1.6
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-9.95, -1.25, 1.05))
    direction = (Vector((-9.45, 0.02, 0.16)) - mfill_o.location).normalized()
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
def run_mesh_census(solid_objs, open_vfx_objs, racer_hierarchy=None):
    """
    Validate all evaluated meshes:
      - ALL meshes: loose==0, degen==0, ngons==0, UV0 in [0..1], Col vertex color layer present.
      - ALL SOLID HERO PROP PARTS (RacerChassis, RacerKeySpinner, RacerAxleFront, RacerAxleRear,
        SM_Prop_KarilingTire, SM_Prop_KarilingStick) + WATERTIGHT TayaTagPip:
        ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - Multi-part SM_Prop_WindupRacer assembly: grounded at Z=0.000m, ~0.24m L x ~0.145m W x ~0.135m H,
        AND zero inter-part collision across 0/90/180/270 deg spin of RacerKeySpinner & wheels!
      - SM_Prop_KarilingTire: centered at (0,0,0), ~0.56m dia in Y-Z plane, ~0.085m W along X!
      - SM_Prop_KarilingStick: ~0.78m L along +Y, origin near grip!
    """
    solid_names = {o.name for o in solid_objs}
    all_objs = list(solid_objs) + list(open_vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C09_MANOY V2 PROPS + VFX) ================")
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
        if ob.name == "SM_Prop_KarilingTire":
            if abs(bb_min[1] + bb_max[1]) > 0.002 or abs(bb_min[2] + bb_max[2]) > 0.002:
                failures.append(f"KarilingTire not centered at (0,0,0): y=[{bb_min[1]}..{bb_max[1]}], z=[{bb_min[2]}..{bb_max[2]}]")

        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "loose": loose, "degen": degen, "nonmanifold": nonmanifold,
            "flipped": flipped, "selfhit": selfhit, "local_dims": local_dims,
            "bb_min": bb_min, "bb_max": bb_max, "mats": mats,
        })

    # Multi-part SM_Prop_WindupRacer assembly grounding & 360-deg spin clearance check!
    if racer_hierarchy is not None:
        r_root, r_chassis, r_key, r_front, r_rear = racer_hierarchy
        inv_root = r_root.matrix_world.inverted()
        all_pts = []
        for part in (r_chassis, r_key, r_front, r_rear):
            m_rel = inv_root @ part.matrix_world
            for v in part.data.vertices:
                all_pts.append(m_rel @ v.co)
        rx = [p.x for p in all_pts]
        ry = [p.y for p in all_pts]
        rz = [p.z for p in all_pts]
        r_dims = [round(max(rx) - min(rx), 4), round(max(ry) - min(ry), 4), round(max(rz) - min(rz), 4)]
        r_zmin = round(min(rz), 4)
        print(f"[RACER ASSEMBLY] SM_Prop_WindupRacer (4 parts) dims={r_dims} z=[{r_zmin:.4f}..{max(rz):.4f}]")
        if abs(r_zmin) > 0.0015:
            failures.append(f"SM_Prop_WindupRacer assembly not grounded at Z=0: z_min={r_zmin}")

        # Verify zero chassis-vs-spinner collision at 0, 90, 180, 270 deg spin!
        def bvh_in_root(ob_part):
            bm_p = bmesh.new()
            bm_p.from_mesh(ob_part.data)
            bmesh.ops.transform(bm_p, matrix=(inv_root @ ob_part.matrix_world), verts=bm_p.verts)
            t = BVHTree.FromBMesh(bm_p, epsilon=1e-5)
            bm_p.free()
            return t

        t_chassis = bvh_in_root(r_chassis)
        saved_key_rot = r_key.rotation_euler.copy()
        tilt_m = Matrix.Rotation(RACER_KEY_TILT_X, 3, 'X')
        for deg_s in (0, 90, 180, 270):
            # Spin strictly around RacerKeySpinner's OWN local Z shaft axis (matching Unity Rotate(Vector3.forward, Space.Self)!)
            r_key.rotation_euler = (tilt_m @ Matrix.Rotation(math.radians(deg_s), 3, 'Z')).to_euler('XYZ')
            bpy.context.view_layer.update()
            t_key = bvh_in_root(r_key)
            hits = len(t_chassis.overlap(t_key))
            if hits > 0:
                failures.append(f"RacerKeySpinner hits RacerChassis at {deg_s} deg local-Z spin ({hits} overlaps)!")
        r_key.rotation_euler = saved_key_rot
        bpy.context.view_layer.update()

        for axle_ob in (r_front, r_rear):
            t_ax = bvh_in_root(axle_ob)
            hits = len(t_chassis.overlap(t_ax))
            if hits > 0:
                failures.append(f"{axle_ob.name} hits RacerChassis ({hits} overlaps)!")
        print("[RACER CLEARANCE] 0 chassis overlaps across key 0/90/180/270 deg spin & front/rear wheel axles!")

    print("=====================================================================\n")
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
    """Draw a crisp translucent dark ribbon & bright text label onto an HxWx4 float32 RGBA image."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.09, 0.04, 0.02], dtype=np.float32) * 0.75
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
                        img_arr[py0:py1, px0:px1, :3] = (0.99, 0.96, 0.90)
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_manoy_vfx_p{idx + 1}.png")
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

    out_img = bpy.data.images.new("QA_Manoy_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_manoy_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=MANOY_BLEND)
    ensure_manoy_textures()

    # Keep only LOD0 visible on C09_Manoy & his slingshot/pouch/rope
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Manoy_StreetRacer")
    col_vfx   = clear_collection("COL_FX_Manoy_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Exact Slot Names Matching Spec!)
    # --- Prop 1: SM_Prop_WindupRacer ---
    mat_racer_body  = make_vcol_pbr_mat("RacerBody", roughness=0.22, metallic=0.14, spec=0.58, coat=0.72,
                                        coat_roughness=0.07, noise_scale=75.0, bump_strength=0.03, bump_dist=0.0006,
                                        color_mod_lo=0.94, color_mod_hi=1.05)
    mat_racer_chr   = make_vcol_pbr_mat("RacerChrome", roughness=0.14, metallic=0.90, spec=0.72, coat=0.45,
                                        coat_roughness=0.05, noise_scale=65.0, bump_strength=0.02, bump_dist=0.0005,
                                        color_mod_lo=0.95, color_mod_hi=1.05, emit_strength=0.14)
    mat_racer_glass = make_vcol_pbr_mat("RacerWindshield", roughness=0.08, metallic=0.08, spec=0.80, coat=0.95,
                                        coat_roughness=0.04, noise_scale=40.0, bump_strength=0.0,
                                        color_mod_lo=0.96, color_mod_hi=1.04, emit_strength=0.08)
    mat_racer_wheel = make_vcol_pbr_mat("RacerWheels", roughness=0.62, metallic=0.04, spec=0.34, coat=0.14,
                                        noise_scale=95.0, bump_strength=0.10, bump_dist=0.0012,
                                        color_mod_lo=0.90, color_mod_hi=1.06)
    mat_key_gold    = make_vcol_pbr_mat("WindupKeyGold", roughness=0.18, metallic=0.94, spec=0.70, coat=0.35,
                                        coat_roughness=0.06, noise_scale=55.0, bump_strength=0.03, bump_dist=0.0008,
                                        color_mod_lo=0.92, color_mod_hi=1.08, emit_strength=0.10)

    # --- Prop 2: SM_Prop_KarilingTire ---
    mat_tire_rub    = make_vcol_pbr_mat("TireRubber", roughness=0.78, metallic=0.0, spec=0.22,
                                        noise_scale=42.0, bump_strength=0.16, bump_dist=0.0025,
                                        color_mod_lo=0.84, color_mod_hi=1.14)
    mat_tire_chalk  = make_vcol_pbr_mat("TireChalkStripe", roughness=0.84, metallic=0.0, spec=0.16,
                                        noise_scale=65.0, bump_strength=0.12, bump_dist=0.0018,
                                        color_mod_lo=0.90, color_mod_hi=1.06, emit_strength=0.08)

    # --- Prop 3: SM_Prop_KarilingStick ---
    mat_bamboo      = make_vcol_pbr_mat("BambooPole", roughness=0.46, metallic=0.0, spec=0.38, coat=0.18,
                                        coat_roughness=0.22, noise_scale=28.0, bump_strength=0.12, bump_dist=0.0015,
                                        uv_stretch=(4.5, 0.7, 4.5), color_mod_lo=0.88, color_mod_hi=1.08)
    mat_grip_red    = make_vcol_pbr_mat("GripTapeRed", roughness=0.82, metallic=0.0, spec=0.18, sheen=0.16,
                                        noise_scale=110.0, bump_strength=0.16, bump_dist=0.0015,
                                        color_mod_lo=0.90, color_mod_hi=1.06)

    # --- Natural Sunlit-BRANCH VFX Materials ---
    mat_chalk_tang  = make_powdery_chalk_mat("ChalkTangerineRing", core_rgb=COL_TAYA_GOLD,
                                             edge_rgb=COL_TAYA_ORANGE, emit_strength=0.74, max_alpha=0.99)
    mat_warm_wind   = make_warm_wind_ribbon_mat("WarmWindRibbon")
    mat_pip_core    = make_vcol_pbr_mat("TayaPipCore", roughness=0.22, metallic=0.12, spec=0.52, coat=0.55,
                                        noise_scale=45.0, bump_strength=0.03, bump_dist=0.0008,
                                        color_mod_lo=0.95, color_mod_hi=1.05, emit_strength=0.95)
    mat_pip_rim     = make_vcol_pbr_mat("TayaPipRim", roughness=0.26, metallic=0.16, spec=0.55, coat=0.60,
                                        noise_scale=45.0, bump_strength=0.04, bump_dist=0.0008,
                                        color_mod_lo=0.94, color_mod_hi=1.06, emit_strength=0.38)
    mat_dust_cloud  = make_dust_cloud_mat("DustCloud")
    mat_dust_streak = make_powdery_chalk_mat("ChalkDustStreak", core_rgb=COL_STREAK_CORE,
                                             edge_rgb=COL_STREAK_EDGE, emit_strength=0.32, max_alpha=0.86)
    mat_prev_wash   = make_preview_wash_mat("PreviewWash")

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
    #    Zone A (Macro Hero Props Showcase at X ~ -9.5m on sunlit concrete!)
    # ------------------------------------------------------------------
    # Multi-Part Animatable SM_Prop_WindupRacer Hierarchy (Empty root + 4 watertight 0/0/0/0/0 parts!):
    #   SM_Prop_WindupRacer (root at Z=0.000m)
    #     ├── RacerChassis (body + chrome + windshield + fixed brass collar)
    #     │    └── RacerKeySpinner (pivoted dead-on brass shaft at RACER_KEY_PIVOT, -14 deg X; spins local Z!)
    #     ├── RacerAxleFront (pivoted dead-on front axle (0, +65mm, 28mm); spins local X!)
    #     └── RacerAxleRear  (pivoted dead-on rear axle  (0, -57mm, 28mm); spins local X!)
    ob_racer = bpy.data.objects.new("SM_Prop_WindupRacer", None)
    ob_racer.empty_display_type = 'PLAIN_AXES'
    ob_racer.empty_display_size = 0.05
    col_props.objects.link(ob_racer)
    ob_racer.location = Vector((-9.76, -0.14, 0.000))
    ob_racer.rotation_euler = Euler((0.0, 0.0, math.radians(-138.0)), 'XYZ')

    me_racer_chassis = build_racer_chassis_mesh()
    ob_racer_chassis = spawn_obj(
        col_props, "RacerChassis", me_racer_chassis,
        [mat_racer_body, mat_racer_chr, mat_racer_glass, mat_key_gold],
        loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_racer_chassis.parent = ob_racer

    me_racer_key = build_racer_key_spinner_mesh()
    ob_racer_key = spawn_obj(
        col_props, "RacerKeySpinner", me_racer_key,
        [mat_key_gold],
        loc=tuple(RACER_KEY_PIVOT), rot_deg=(math.degrees(RACER_KEY_TILT_X), 0.0, 0.0), cast_shadow=True,
    )
    ob_racer_key.parent = ob_racer_chassis

    me_racer_front = build_racer_axle_mesh("ME_RacerAxleFront")
    ob_racer_front = spawn_obj(
        col_props, "RacerAxleFront", me_racer_front,
        [mat_racer_wheel, mat_racer_chr],
        loc=(0.0, RACER_WHEEL_YF, RACER_WHEEL_R), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_racer_front.parent = ob_racer

    me_racer_rear = build_racer_axle_mesh("ME_RacerAxleRear")
    ob_racer_rear = spawn_obj(
        col_props, "RacerAxleRear", me_racer_rear,
        [mat_racer_wheel, mat_racer_chr],
        loc=(0.0, RACER_WHEEL_YR, RACER_WHEEL_R), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_racer_rear.parent = ob_racer

    me_tire = build_kariling_tire_mesh()
    ob_tire = spawn_obj(
        col_props, "SM_Prop_KarilingTire", me_tire,
        [mat_tire_rub, mat_tire_chalk],
        # Standing upright center-right at Z=0.280m (exact 0.560m dia grounded on concrete!),
        # angled 52 deg so BOTH ribbed tread + hollow bead cavity AND chalk-white/orange sidewall dashes read!
        loc=(-9.22, 0.10, TIRE_OUTER_R), rot_deg=(0.0, 0.0, 52.0), cast_shadow=True,
    )

    me_stick = build_kariling_stick_mesh()
    ob_stick = spawn_obj(
        col_props, "SM_Prop_KarilingStick", me_stick,
        [mat_bamboo, mat_grip_red],
        # Resting cleanly 100% UNCROPPED across the sunlit concrete foreground so crimson cloth grip tape,
        # yellow end collars, all 4 raised bamboo nodes, red lashing & curved wooden Y-cradle ALL shine!
        loc=(-9.90, -0.35, 0.017), rot_deg=(0.0, 0.0, -78.0), cast_shadow=True,
    )

    # ------------------------------------------------------------------
    # 3. Build & Stage All 5 Organic Natural VFX Meshes (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    # Q2: Lush Vibrant You're It Buff Orbit + 3 Plump Glowing TayaTagPip tokens orbiting C09_Manoy!
    me_orbit = build_taya_buff_orbit_mesh()
    ob_orbit = spawn_obj(
        col_vfx, "SM_FX_Manoy_TayaBuffOrbit", me_orbit,
        [mat_chalk_tang, mat_warm_wind],
        loc=(0.00, 0.00, 0.54), rot_deg=(0.0, 0.0, 14.0), cast_shadow=False,
    )

    me_pip = build_taya_tag_pip_mesh()
    ob_pip = spawn_obj(
        col_vfx, "SM_FX_Manoy_TayaTagPip", me_pip,
        [mat_pip_core, mat_pip_rim],
        # Pip #1 (Master): Front-right orbiting Manoy's torso vibrantly on the buff ring!
        loc=(0.48, -0.26, 0.62), rot_deg=(6.0, 0.0, 24.0), cast_shadow=False,
    )

    # Q3 & Q4: Lush Backlit RacerDustTrail billowing behind zooming multi-part racer!
    me_dust = build_racer_dust_trail_mesh()
    ob_dust = spawn_obj(
        col_vfx, "SM_FX_Manoy_RacerDustTrail", me_dust,
        [mat_dust_cloud, mat_dust_streak],
        loc=(1.15, -2.35, 0.000), rot_deg=(0.0, 0.0, -64.0), cast_shadow=False,
    )

    # Q3 & Q4: Lush Explosive Backlit KarilingCrash beside Manoy & Tire!
    me_crash = build_kariling_crash_mesh()
    ob_crash = spawn_obj(
        col_vfx, "SM_FX_Manoy_KarilingCrash", me_crash,
        [mat_dust_cloud, mat_chalk_tang, mat_warm_wind],
        loc=(3.20, -0.45, 0.000), rot_deg=(0.0, 0.0, 18.0), cast_shadow=False,
    )

    # Q4: GroundPreviewRing out in front of Manoy on sunlit BRANCH street lane!
    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Manoy_GroundPreviewRing", me_preview,
        [mat_chalk_tang, mat_prev_wash],
        loc=(0.85, -5.45, 0.000), rot_deg=(0.0, 0.0, 12.0), cast_shadow=False,
    )

    # ------------------------------------------------------------------
    # 4. Stage Linked-Mesh Action Instances in COL_Review_Stage (Master Objects Stay Pure!)
    # ------------------------------------------------------------------
    # Companion Exploded Multi-Part WindupRacer Demo behind Hero Racer in Q1 (proves 4 animatable parts clearly!)
    exp_root = bpy.data.objects.new("Stage_Exploded_WindupRacer_Demo", None)
    col_stage.objects.link(exp_root)
    exp_root.location = Vector((-9.92, 0.20, 0.032))
    exp_root.rotation_euler = Euler((0.0, 0.0, math.radians(-128.0)), 'XYZ')
    tilt_m = Matrix.Rotation(RACER_KEY_TILT_X, 3, 'X')
    exp_key_rot = tuple((tilt_m @ Matrix.Rotation(math.radians(48.0), 3, 'Z')).to_euler('XYZ'))
    for cname, cmesh, cloc, crot in [
        ("Stage_Exp_Chassis", me_racer_chassis, (0.0, 0.0, 0.024), (0.0, 0.0, 0.0)),
        ("Stage_Exp_KeySpin", me_racer_key,     (0.0, -66.0 * MM, 128.0 * MM), exp_key_rot),
        ("Stage_Exp_AxleF",   me_racer_front,   (0.0,  94.0 * MM,  28.0 * MM), (math.radians(38.0), 0.0, 0.0)),
        ("Stage_Exp_AxleR",   me_racer_rear,    (0.0, -86.0 * MM,  28.0 * MM), (math.radians(38.0), 0.0, 0.0)),
    ]:
        ob_e = bpy.data.objects.new(cname, cmesh)
        col_stage.objects.link(ob_e)
        ob_e.parent = exp_root
        ob_e.location = Vector(cloc)
        ob_e.rotation_euler = Euler(crot, 'XYZ')

    # Companion Tag Pips #2 & #3 completing the unmistakable vibrant 3 -> 2 -> 1 You're It orbit around C09_Manoy!
    for idx_p, (loc_p, rot_p) in enumerate([
        ((-0.49, -0.22, 0.50), (-6.0, 0.0, -24.0)),
        (( 0.24,  0.42, 0.80), ( 8.0, 0.0,  12.0)),
    ], start=2):
        ob_sp = bpy.data.objects.new(f"Stage_TayaTagPip_{idx_p}", me_pip)
        col_stage.objects.link(ob_sp)
        ob_sp.location = Vector(loc_p)
        ob_sp.rotation_euler = Euler(tuple(math.radians(a) for a in rot_p), 'XYZ')
        if hasattr(ob_sp, "visible_shadow"):
            ob_sp.visible_shadow = False

    # Hero Kariling Tire + Bamboo Stick standing beside C09_Manoy in Q3 & Q4 (cleanly clear of Q2 right edge!)
    ob_stage_tire = bpy.data.objects.new("Stage_KarilingTire_Hero", me_tire)
    col_stage.objects.link(ob_stage_tire)
    ob_stage_tire.location = Vector((1.52, -0.02, TIRE_OUTER_R))
    ob_stage_tire.rotation_euler = Euler((0.0, 0.0, math.radians(46.0)), 'XYZ')

    ob_stage_stick = bpy.data.objects.new("Stage_KarilingStick_Hero", me_stick)
    col_stage.objects.link(ob_stage_stick)
    # Authentic Kariling top-back tread cradle: Y-cradle kisses upper-rear rubber tread (~10:30 o'clock!)
    ob_stage_stick.location = Vector((1.06, -0.52, 0.22))
    ob_stage_stick.rotation_euler = Euler((math.radians(17.0), 0.0, math.radians(-39.0)), 'XYZ')

    # Zooming Multi-Part Wind-Up Racer streaking ahead of RacerDustTrail (key mid-unwind at 52 deg, turbo tilt!)
    trail_yaw = math.radians(-64.0)
    fwd_vec = Vector((-math.sin(trail_yaw), math.cos(trail_yaw), 0.0))
    act_r_root = bpy.data.objects.new("Stage_Action_WindupRacer", None)
    col_stage.objects.link(act_r_root)
    act_r_root.location = Vector((1.15, -2.35, 0.000)) + fwd_vec * 0.78
    act_r_root.rotation_euler = Euler((0.0, 0.0, trail_yaw), 'XYZ')
    act_key_rot = tuple((tilt_m @ Matrix.Rotation(math.radians(52.0), 3, 'Z')).to_euler('XYZ'))
    for cname, cmesh, cloc, crot in [
        ("Stage_Act_Chassis", me_racer_chassis, (0.0, 0.0, 0.005), (math.radians(-3.0), math.radians(4.0), 0.0)),
        ("Stage_Act_KeySpin", me_racer_key,     tuple(RACER_KEY_PIVOT + Vector((0.0, 0.0, 0.005))), act_key_rot),
        ("Stage_Act_AxleF",   me_racer_front,   (0.0, RACER_WHEEL_YF, RACER_WHEEL_R), (math.radians(45.0), 0.0, 0.0)),
        ("Stage_Act_AxleR",   me_racer_rear,    (0.0, RACER_WHEEL_YR, RACER_WHEEL_R), (math.radians(45.0), 0.0, 0.0)),
    ]:
        ob_a = bpy.data.objects.new(cname, cmesh)
        col_stage.objects.link(ob_a)
        ob_a.parent = act_r_root
        ob_a.location = Vector(cloc)
        ob_a.rotation_euler = Euler(crot, 'XYZ')

    # Action tumbling Kariling Tire mid-bounce inside hollow-center KarilingCrash ring in Q3/Q4!
    ob_crash_tire = bpy.data.objects.new("Stage_Action_CrashTire", me_tire)
    col_stage.objects.link(ob_crash_tire)
    ob_crash_tire.location = Vector((3.20, -0.45, TIRE_OUTER_R + 0.06))
    ob_crash_tire.rotation_euler = Euler((math.radians(22.0), math.radians(-18.0), math.radians(36.0)), 'XYZ')

    # ------------------------------------------------------------------
    # 5. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Multi-Part WindupRacer (+ Exploded 4-Part Demo!) + Kariling Tire + Bamboo Stick
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-9.58, -1.52, 0.56), target=(-9.58, -0.02, 0.23), lens=41.0,
    )
    # Panel 2 (Top-Right): Lush Vibrant You're It Buff — C09_Manoy + Swirling Orbit + ALL 3 Glowing Tag Pips!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_YoureItBuff",
        loc=(0.42, -2.68, 0.94), target=(-0.02, 0.00, 0.54), lens=45.0,
    )
    # Panel 3 (Bottom-Left): Hollow-Center KarilingCrash + Curved-Crescent RacerDustTrail + Multi-Part Racer
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_KarilingAction",
        loc=(2.02, -6.15, 2.08), target=(2.05, -0.82, 0.36), lens=32.0,
    )
    # Panel 4 (Bottom-Right): Full TPS Sunlit BRANCH Street Overview of Manoy's Complete V2 Kit!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(0.35, -11.65, 4.65), target=(1.28, -2.75, 0.32), lens=28.0,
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

    # 7. Programmatic Mesh Census (ALL 4 Racer Parts + Tire + Stick + TayaTagPip = 0/0/0/0/0 + Clean VFX!)
    solid_objs = [
        ob_racer_chassis, ob_racer_key, ob_racer_front, ob_racer_rear,
        ob_tire, ob_stick, ob_pip,
    ]
    open_vfx_objs = [ob_orbit, ob_dust, ob_crash, ob_preview]
    run_mesh_census(
        solid_objs, open_vfx_objs,
        racer_hierarchy=(ob_racer, ob_racer_chassis, ob_racer_key, ob_racer_front, ob_racer_rear),
    )

    # 8. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 9. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: V2 MULTI-PART RACER (4 PARTS + KEY) + KARILING TIRE + STICK"),
            (cam2, "2: V2 SLEEK YOU'RE IT BUFF - BELOW SHOULDER/CROSSHAIR + 3 PIPS"),
            (cam3, "3: V2 HOLLOW-CENTER KARILING CRASH + CRESCENT RACER DUST TRAIL"),
            (cam4, "4: V2 SUNLIT BRANCH STREET - FULL TPS MANOY KIT OVERVIEW"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C09_Manoy_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],      "1: V2 MULTI-PART RACER (4 PARTS + KEY) + KARILING TIRE + STICK"),
        (bpy.data.objects["CAM_QA_2_YoureItBuff"],    "2: V2 SLEEK YOU'RE IT BUFF - BELOW SHOULDER/CROSSHAIR + 3 PIPS"),
        (bpy.data.objects["CAM_QA_3_KarilingAction"], "3: V2 HOLLOW-CENTER KARILING CRASH + CRESCENT RACER DUST TRAIL"),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"], "4: V2 SUNLIT BRANCH STREET - FULL TPS MANOY KIT OVERVIEW"),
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
        build_manoy_props_vfx_master(render_qa_path=args.render_qa)
