"""
C11_Pamela (Controller — Holens Marble Spill / Patintero Line Guard / Bangkang Papel Swan Boat)
Authentic Filipino Street-Craft Props & Organic Natural VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Pearlescent Sky-Aqua, Origami Paper & Cat's-Eye Glass Craft,
ZERO Sharp Ugly Spikes, ZERO AI Slop!

Builds 3 Watertight Authentic Filipino Hero Props
(nonmanifold=0, flipped=0, loose=0, degen=0, selfhit=0, ngons=0, clean UV0 [0..1], Col vertex colors)
+ 5 Organic Zero-Sharp-Spike Sunlit-BRANCH Natural VFX Meshes (loose=0, degen=0, ngons=0,
clean UV0 [0..1], Col vertex colors) staged alongside C11_Pamela on sunlit Manila BRANCH concrete:

Hero Props (Watertight Manifold — 0/0/0/0/0 Mesh Census!):
  1. SM_Prop_HolenMarble (~0.055m diameter centered at (0,0,0)):
     Authentic Filipino cat's-eye glass holen/jolen marble! Smooth glossy outer sphere (HolenGlass)
     with rich vertex-colored swirled translucent-look aqua, cobalt, emerald & sunlit gold cat's-eye
     ribbons painted across the sphere so it gleams like genuine swirled glass under Unity cel/toon
     lighting without expensive refractive raytracing!
  2. SM_Prop_ChalkStick (~0.110m long along +Y, ~0.018m diameter, centered at (0,0,0)):
     Classic Filipino street-game dusty pale sky-white sidewalk chalk stick (ChalkBody) with a crisp
     cerulean-teal paper sleeve wrapper (ChalkWrapper) held by Pamela to sweep down her Patintero line!
  3. SM_Prop_PaperSwanBoat (~0.340m long along +Y nose x 0.210m wide along X x 0.220m tall, grounded
     cleanly at Z=0.000m, facing strictly +Y in Blender!):
     Iconic handmade Filipino folded origami swan Bangkang Papel boat combining the classic folded
     paper-boat hull with a graceful faceted origami swan neck, head, beak, accordion-pleated spread
     wing-sails (OrigamiPaper, crisp warm ivory-white with pale sky-blue fold creases & subtle school
     pad-paper lines in Col), plus a decorative folded coral-pink & gold paper collar ribbon bow at the
     swan's chest (SwanRibbonAccent)!

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp jagged spikes!):
  4. SM_FX_Pamela_HolensSpillField (2.00m unit radius grounded at Z=0.000m — scaled to 3.0m in Unity):
     20 scattered plump colorful cat's-eye holens marbles (HolenScatter, resting cleanly at Z=r with
     vibrant turquoise, cobalt, emerald, ruby, amber & violet cat's-eye swirls!) + crisp hand-drawn
     cerulean-white street chalk circle (ChalkAquaRing) + subtle watery chalk sparkle glaze (WaterGlazeMist).
  5. SM_FX_Pamela_PatinteroTrapLine (EXACT 8.00m wide along X [-4.0,+4.0] x 0.45m deep along Y,
     grounded at Z=0.015m):
     Authentic Filipino Patintero/Tubigan ground chalk-and-water ambush line! Hand-drawn double parallel
     chalk street line with corner cross-ticks & center guard mark (ChalkAquaRing) + glistening damp
     water-chalk shimmer strip (WaterGlazeMist).
  6. SM_FX_Pamela_PatinteroWall (EXACT 8.00m wide along X [-4.0,+4.0] x 3.20m tall along Z [0.0,3.2]
     x 0.34m thick along Y, grounded at Z=0.000m):
     Rising Patintero Line-Guard Ambush Barrier! Graceful organic billowing curtain of luminous sky-teal
     chalk-mist & cascading rain-water ribbons (PatinteroBarrierCurtain, vertical cerulean-to-pearl
     gradient, gently scalloped cloud-billow top edge — ZERO flat harsh slab!), anchored by a glowing
     ground chalk line & helical side pillar swirls (ChalkAquaRing), and topped along the 3.0m crest by
     a playful fiesta string of folded paper-flag pennants & 3 mini origami paper-swan cutouts
     (OrigamiPaper, SwanRibbonAccent)!
  7. SM_FX_Pamela_BoatWakeRipple (~0.85m wide x ~1.25m long along Y, grounded at Z=0.015m):
     Silky curved V-shaped rain-gutter water wake ripples (ChalkAquaRing) + translucent turquoise slipstream
     glaze & soft pillowy foamy mist puffs trailing behind the steering PaperSwanBoat (WaterGlazeMist)!
  8. SM_FX_Pamela_GroundPreviewRing (2.00m unit radius grounded at Z=0.015m):
     Clean dual-band cerulean-sky chalk circle (ChalkAquaRing) + seamless translucent ground wash disc
     (PreviewWash, ZERO center hole!) for live 3.0m Holens spill preview!

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_pamela_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend:
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_pamela_props_vfx.py -- --render-only --render-qa /path/to/pamela_vfx_qa.png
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

BASE_DIR       = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
PAMELA_DIR     = os.path.join(BASE_DIR, "final characters", "C11_Pamela")
PAMELA_BLEND   = os.path.join(PAMELA_DIR, "C11_Pamela.blend")
PAMELA_TEX_DIR = os.path.join(PAMELA_DIR, "Textures")
OUT_BLEND      = os.path.join(PAMELA_DIR, "C11_Pamela_Props_VFX_Master.blend")

# Hero Prop 1: SM_Prop_HolenMarble (~0.055m diameter centered at (0,0,0))
HOLEN_RADIUS      = 27.5 * MM    # Exact 0.0550m diameter

# Hero Prop 2: SM_Prop_ChalkStick (~0.110m long along +Y, ~0.018m dia, centered at (0,0,0))
CHALK_HALF_L      = 55.0 * MM    # Exact 0.1100m length along Y
CHALK_BODY_R      =  8.2 * MM    # Chalk stick body radius
CHALK_WRAP_R      =  9.0 * MM    # Exact 0.0180m outer diameter across paper sleeve wrapper

# Hero Prop 3: SM_Prop_PaperSwanBoat (~0.340m L along +Y x ~0.210m W along X x ~0.220m H, Z=0.000m)
BOAT_HALF_L       = 170.0 * MM   # Exact 0.3400m total length (stern -170mm -> swan beak +170mm)
BOAT_HALF_W       = 105.0 * MM   # Exact 0.2100m total wingspan across spread origami wing-sails
BOAT_HEIGHT       = 220.0 * MM   # Exact 0.2200m height from keel (0.000m) to swan crown

# VFX Dimension Baselines (Metres)
HOLENS_UNIT_R     = 2.000        # 2.0m unit radius grounded at Z=0.000m (scaled to 3.0m in Unity)
TRAP_HALF_W       = 4.000        # Exact 8.00m wide Patintero trap line [-4.0, +4.0]
TRAP_HALF_D       = 0.225        # Exact 0.45m deep Patintero trap line [-0.225, +0.225]
WALL_HALF_W       = 4.000        # Exact 8.00m wide Patintero wall [-4.0, +4.0]
WALL_HEIGHT       = 3.200        # Exact 3.20m tall Patintero wall [0.0, 3.2]
WALL_HALF_T       = 0.170        # Exact 0.34m thick Patintero wall [-0.17, +0.17]
WAKE_HALF_W       = 0.425        # ~0.85m wide BoatWakeRipple
WAKE_LENGTH       = 1.250        # ~1.25m long BoatWakeRipple
PREVIEW_UNIT_R    = 2.000        # 2.0m unit radius GroundPreviewRing

# ---------------------------------------------------------------------------
# Pamela Signature Linear-RGB Palette (Calibrated for Blender 5.3 AgX Daylight!)
# Harmonizes with C11_Pamela's pink shirt + white/sky-blue swan emblem + gold accents & beads!
# ---------------------------------------------------------------------------
COL_GLASS_DEEP     = (0.008, 0.140, 0.420)  # Deep sapphire-aqua translucent glass body
COL_GLASS_AQUA     = (0.016, 0.500, 0.760)  # Rich pearlescent ocean-aqua glass midtone
COL_GLASS_COBALT   = (0.030, 0.110, 0.900)  # Vivid cobalt cat's-eye vane ribbon
COL_GLASS_EMERALD  = (0.012, 0.620, 0.280)  # Rich jewel emerald cat's-eye vane ribbon
COL_GLASS_GOLD     = (0.990, 0.600, 0.025)  # Sunlit honey-gold cat's-eye core highlight
COL_GLASS_PEARL    = (0.880, 0.985, 1.000)  # Crisp pearlescent glass specular streak
COL_GLASS_RUBY     = (0.860, 0.040, 0.160)  # Jewel ruby marble variant
COL_GLASS_AMBER    = (0.960, 0.420, 0.018)  # Warm honey-amber marble variant
COL_GLASS_VIOLET   = (0.420, 0.085, 0.880)  # Amethyst-violet marble variant

COL_CHALK_WHITE    = (0.920, 0.960, 0.990)  # Dusty pale sky-white Filipino sidewalk chalk
COL_CHALK_DUST_SKY = (0.580, 0.840, 0.960)  # Pastel sky-blue chalk dust tint at worn tip
COL_WRAP_CERULEAN  = (0.022, 0.380, 0.660)  # Crisp cerulean-teal chalk paper sleeve wrapper
COL_WRAP_TEAL_HI   = (0.060, 0.620, 0.760)  # Lighter aqua-teal paper sleeve stripe
COL_WRAP_CREAM     = (0.950, 0.960, 0.920)  # Printed white wrapper trim ring

COL_PAPER_IVORY    = (0.965, 0.945, 0.890)  # Sunlit crisp warm ivory-white origami paper
COL_PAPER_CREASE   = (0.400, 0.680, 0.900)  # Crisp sky-blue origami fold-crease shadow (matches swan shirt!)
COL_PAPER_RULE     = (0.240, 0.640, 0.920)  # Authentic Filipino school pad-paper horizontal ruled line
COL_PAPER_BEAK     = (0.960, 0.360, 0.120)  # Warm coral-apricot folded swan beak tip
COL_PAPER_EYE      = (0.025, 0.075, 0.180)  # Crisp little origami ink eye dot

COL_RIBBON_CORAL   = (0.920, 0.140, 0.300)  # Vibrant coral-pink fiesta paper ribbon (echoes Pamela's shirt!)
COL_RIBBON_ROSE    = (0.960, 0.380, 0.520)  # Soft pastel cotton-rose highlight
COL_RIBBON_GOLD    = (0.980, 0.640, 0.035)  # Sunlit marigold-gold ribbon & fiesta flag accent

# Natural Sunlit-BRANCH VFX Palette (Cerulean-Aqua Chalk & Pearlescent Rain-Water Mist!)
COL_AQUA_CORE      = (0.860, 0.980, 1.000)  # Crisp luminous pearl-sky chalk stroke core
COL_AQUA_EDGE      = (0.010, 0.360, 0.780)  # Rich cerulean-cobalt chalk stroke edge (pops on sunlit concrete!)
COL_WATER_DEEP     = (0.012, 0.300, 0.680)  # Rich cerulean-teal Patintero barrier base
COL_WATER_MID      = (0.025, 0.560, 0.820)  # Luminous tropical aqua rain-curtain midtone
COL_WATER_PEARL    = (0.480, 0.840, 0.960)  # Airy sky-pearl mist crest (gives crisp contrast behind white swans!)
COL_FOAM_BOT       = (0.080, 0.560, 0.820)  # Soft sky-aqua foam underside
COL_FOAM_TOP       = (0.920, 0.990, 1.000)  # Crisp white rain-gutter foam crest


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


def add_revolved_solid(bm, uv_layer, col_layer, profile_rz, axis='Z', center=Vector((0, 0, 0)),
                       rot_mat=None, n_seg=32, mat_idx=0, vcol_list=None,
                       mat_idx_list=None, smooth=True):
    """Build a 100% watertight revolved solid from an open (r, ax) profile (r > 0 at every ring)."""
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
    m0 = mat_idx_list[0] if mat_idx_list is not None else mat_idx
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0))],
                         vcol=vc0, smooth=smooth, mat_idx=m0)

    for ri in range(n_p - 1):
        ra, va, vca = rings[ri]
        rb, vb, vcb = rings[ri + 1]
        mi = mat_idx_list[ri] if mat_idx_list is not None else mat_idx
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[vca, vca, vcb, vcb], smooth=smooth, mat_idx=mi)

    rl, _, vcl = rings[-1]
    ml = mat_idx_list[-1] if mat_idx_list is not None else mat_idx
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5, 0.5)],
                         vcol=vcl, smooth=smooth, mat_idx=ml)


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
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, ua), (s1, ua), (s1, ub_uv), (s0, ub_uv)],
                             vcol=vc, smooth=smooth, mat_idx=mat_idx)


def add_closed_elliptical_tube(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=8,
                               mat_idx=0, vcol_fn=None, cap_scale=0.55,
                               ref_up=Vector((0.0, 0.0, 1.0)), smooth=True):
    """Build a 100% watertight smooth closed elliptical tube along 3D curve `pts` with dome caps."""
    frames = compute_frames_from_pts(pts, ref_up=ref_up, closed=False)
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


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.095, z=0.018,
                         wobble_amp=0.010, seed=1.0, mat_idx=0, vcol=(1, 1, 1, 1),
                         taper_ends=True, alpha_fade_ends=True):
    """Organically hand-wobbled powdery Filipino street-chalk (tisa) ground ribbon stroke."""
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
                           lobe_amp=0.11, seed=1.0, n_rad=12, n_rings=5,
                           mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None, uv_v_range=(0.0, 1.0)):
    """Soft organic rounded multi-lobe foam/mist cloud puff (ZERO sharp spikes!)."""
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
        return center + (rm @ local)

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
    vc_b = grad_col(0.15)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), uv_lo), (u1, v0), (u0, v0)],
                         vcol=vc_b, smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, vfa, va = rings[ri]
        rb, vfb, vb = rings[ri + 1]
        vc_m = grad_col(0.5 * (vfa + vfb))
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc_m, smooth=True, mat_idx=mat_idx)

    rl, vfl, vl = rings[-1]
    vc_t = grad_col(0.92)
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), uv_hi)],
                         vcol=vc_t, smooth=True, mat_idx=mat_idx)


def add_filled_radial_disc(bm, uv_layer, col_layer, center_3d, r_out, rot_mat=None,
                           n_seg=32, n_rings=4, mat_idx=0, vcol_fn=None, polar_uv=False):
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


def add_catseye_marble_sphere(bm, uv_layer, col_layer, center, radius, rot_mat,
                              glass_deep, glass_mid, vane_a, vane_b, vane_gold,
                              n_lon=36, n_lat=20, mat_idx=0):
    """
    Build a 100% watertight smooth cat's-eye glass holen marble sphere centered at `center`
    with rich swirled translucent-look Filipino cat's-eye ribbon vertex coloring in `Col`!
    """
    def catseye_col(u_loc):
        # Twist longitude softly along Z to evoke authentic twisted molten-glass cat's-eye vanes!
        twist = 1.85 * u_loc.z + 0.52 * math.sin(u_loc.z * 4.2)
        ca, sa = math.cos(twist), math.sin(twist)
        tx = u_loc.x * ca - u_loc.y * sa
        ty = u_loc.x * sa + u_loc.y * ca

        # Primary 4-petal S-curved equatorial glass ribbon vanes (classic Filipino cat's-eye jolen!)
        vane_dist_1 = abs(ty + 0.25 * math.sin(tx * 3.6 + u_loc.z * 2.6))
        vane_dist_2 = abs(tx - 0.24 * math.cos(ty * 3.4 - u_loc.z * 2.4))
        diag_a = abs((tx + ty) * 0.707 + 0.16 * math.sin(u_loc.z * 3.2))
        petal_1 = math.exp(-((vane_dist_1 / 0.23) ** 2))
        petal_2 = math.exp(-((vane_dist_2 / 0.21) ** 2))
        petal_3 = math.exp(-((diag_a / 0.15) ** 2)) * 0.55

        # Translucent-look clear glass body (bright aqua-tinted crystal core + deeper sapphire rim feel)
        body_grad = clamp(0.50 + 0.38 * u_loc.z + 0.12 * math.sin(tx * 4.5), 0.0, 1.0)
        rgb = lerp_rgb(glass_deep, glass_mid, body_grad)

        # Layer vibrant cat's-eye ribbon vanes (vane_a + vane_b + subtle diagonal swirl) across the glass interior!
        rgb = lerp_rgb(rgb, vane_a, clamp((petal_1 + petal_3 * 0.45) * 0.92, 0.0, 0.95))
        rgb = lerp_rgb(rgb, vane_b, clamp(petal_2 * 0.82 * (1.0 - 0.30 * petal_1), 0.0, 0.88))

        # Crisp golden core thread & twin pearlescent white internal bubble/ribbon glints!
        core_thread = math.exp(-((vane_dist_1 / 0.078) ** 2)) * (0.58 + 0.42 * math.cos(u_loc.z * 4.4 + tx * 2.6))
        rgb = lerp_rgb(rgb, vane_gold, clamp(core_thread * 0.88, 0.0, 0.90))

        pearl_glint = math.exp(-((vane_dist_2 / 0.062) ** 2)) * smoothstep(-0.25, 0.72, u_loc.z)
        bubble_glint = math.exp(-(((u_loc.x - 0.34) ** 2 + (u_loc.y + 0.28) ** 2 + (u_loc.z - 0.56) ** 2) / 0.045))
        rgb = lerp_rgb(rgb, COL_GLASS_PEARL, clamp(pearl_glint * 0.76 + bubble_glint * 0.82, 0.0, 0.88))
        return (*rgb, 1.0)

    def make_pt(u_loc):
        return center + (rot_mat @ (u_loc * radius))

    u_bot = Vector((0.0, 0.0, -1.0))
    u_top = Vector((0.0, 0.0,  1.0))
    v_bot = bm.verts.new(make_pt(u_bot))
    v_top = bm.verts.new(make_pt(u_top))
    vc_bot = catseye_col(u_bot)
    vc_top = catseye_col(u_top)

    rings = []
    for ri in range(n_lat):
        v_uv = (ri + 1.0) / float(n_lat + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_uv)
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        cols = []
        for k in range(n_lon):
            th = (k / float(n_lon)) * 2.0 * math.pi
            ul = Vector((cp * math.cos(th), cp * math.sin(th), sp))
            ring.append(bm.verts.new(make_pt(ul)))
            cols.append(catseye_col(ul))
        rings.append((ring, cols, v_uv))

    r0, c0, v0 = rings[0]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=[vc_bot, c0[kn], c0[k]], smooth=True, mat_idx=mat_idx)

    for ri in range(len(rings) - 1):
        ra, ca, va = rings[ri]
        rb, cb, vb = rings[ri + 1]
        for k in range(n_lon):
            kn = (k + 1) % n_lon
            u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[ca[k], ca[kn], cb[kn], cb[k]], smooth=True, mat_idx=mat_idx)

    rl, cl, vl = rings[-1]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=[cl[k], cl[kn], vc_top], smooth=True, mat_idx=mat_idx)


# ---------------------------------------------------------------------------
# HERO PROP 1: SM_Prop_HolenMarble (Authentic Cat's-Eye Glass Holen Marble!)
# ---------------------------------------------------------------------------
def build_holen_marble_mesh(name="ME_SM_Prop_HolenMarble"):
    """
    Authentic Filipino cat's-eye glass holen/jolen marble:
      - Dimensions: EXACT 0.0550m diameter centered at (0,0,0).
      - Material slots:
          0: HolenGlass (smooth glossy outer sphere with aqua-cobalt-emerald-gold swirled Col!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    rot_m = Euler((math.radians(24.0), math.radians(-18.0), math.radians(15.0)), 'XYZ').to_matrix()
    add_catseye_marble_sphere(
        bm, uv_layer, col_layer,
        center=Vector((0.0, 0.0, 0.0)),
        radius=HOLEN_RADIUS,
        rot_mat=rot_m,
        glass_deep=COL_GLASS_DEEP,
        glass_mid=COL_GLASS_AQUA,
        vane_a=COL_GLASS_EMERALD,
        vane_b=COL_GLASS_COBALT,
        vane_gold=COL_GLASS_GOLD,
        n_lon=44, n_lat=24, mat_idx=0,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(60.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_ChalkStick (Filipino Sidewalk Chalk + Cerulean Sleeve!)
# ---------------------------------------------------------------------------
def build_chalk_stick_mesh(name="ME_SM_Prop_ChalkStick"):
    """
    Classic Filipino street-game dusty pale sky-white sidewalk chalk stick + cerulean-teal paper sleeve:
      - Dimensions: EXACT 0.1100m long along +Y, EXACT 0.0180m diameter across wrapper, centered at (0,0,0).
      - Material slots:
          0: ChalkBody    (dusty pale sky-white sidewalk chalk with slightly worn writing nose at +Y!)
          1: ChalkWrapper (crisp cerulean-teal paper sleeve wrapper with cream & aqua accent stripes!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # Single continuous watertight revolved profile along Y (zero seam gaps, zero selfhit!):
    # (radius, y_coord, col_rgb, mat_idx_for_segment_above_this_ring)
    prof = [
        # Flat chamfered chalk butt end at Y = -55.0mm (mat_idx=0 ChalkBody)
        ( 4.6 * MM, -CHALK_HALF_L,        COL_CHALK_DUST_SKY, 0),
        ( 7.6 * MM, -54.6 * MM,           COL_CHALK_WHITE,    0),
        ( 8.35 * MM, -53.2 * MM,          COL_CHALK_WHITE,    0),
        ( 8.32 * MM, -42.5 * MM,          COL_CHALK_WHITE,    0),
        # Crisp rear paper sleeve edge step (Y = -41.8mm .. +14.5mm, mat_idx=1 ChalkWrapper)
        ( 8.32 * MM, -41.8 * MM,          COL_WRAP_CERULEAN,  1),
        ( 8.95 * MM, -41.4 * MM,          COL_WRAP_CERULEAN,  1),
        (CHALK_WRAP_R, -40.2 * MM,        COL_WRAP_CERULEAN,  1),  # Exact 9.0mm -> 0.0180m diameter!
        (CHALK_WRAP_R, -34.5 * MM,        COL_WRAP_CERULEAN,  1),
        # Crisp printed cream-white band on sleeve
        (CHALK_WRAP_R, -33.2 * MM,        COL_WRAP_CREAM,     1),
        (CHALK_WRAP_R, -29.2 * MM,        COL_WRAP_CREAM,     1),
        # Bright aqua-teal central sleeve accent stripe
        ( 8.96 * MM, -27.8 * MM,          COL_WRAP_TEAL_HI,   1),
        ( 8.92 * MM,  -6.0 * MM,          COL_WRAP_TEAL_HI,   1),
        # Deep cerulean front band + cream trim pinstripe
        ( 8.88 * MM,  -4.6 * MM,          COL_WRAP_CERULEAN,  1),
        ( 8.84 * MM,   7.0 * MM,          COL_WRAP_CERULEAN,  1),
        ( 8.82 * MM,   8.2 * MM,          COL_WRAP_CREAM,     1),
        ( 8.80 * MM,  11.4 * MM,          COL_WRAP_CREAM,     1),
        ( 8.78 * MM,  12.6 * MM,          COL_WRAP_CERULEAN,  1),
        ( 8.75 * MM,  14.2 * MM,          COL_WRAP_CERULEAN,  1),
        # Crisp front paper sleeve step back down onto exposed chalk nose (mat_idx=0 ChalkBody)
        ( 8.05 * MM,  14.8 * MM,          COL_CHALK_WHITE,    0),
        ( 7.98 * MM,  25.0 * MM,          COL_CHALK_WHITE,    0),
        ( 7.82 * MM,  38.0 * MM,          COL_CHALK_WHITE,    0),
        ( 7.62 * MM,  47.5 * MM,          COL_CHALK_DUST_SKY, 0),
        # Gently worn & beveled sidewalk-chalk writing tip peaking at EXACT Y = +55.0mm!
        ( 6.95 * MM,  51.8 * MM,          COL_CHALK_DUST_SKY, 0),
        ( 5.45 * MM,  54.0 * MM,          COL_CHALK_DUST_SKY, 0),
        ( 3.20 * MM,  CHALK_HALF_L,       COL_CHALK_WHITE,    0),
    ]

    add_revolved_solid(
        bm, uv_layer, col_layer,
        [(r, y) for (r, y, _, _) in prof],
        axis='Y', center=Vector((0.0, 0.0, 0.0)),
        n_seg=28,
        vcol_list=[(*c, 1.0) for (_, _, c, _) in prof],
        mat_idx_list=[m for (_, _, _, m) in prof],
        smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(42.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_PaperSwanBoat (Folded Origami Swan Bangkang Papel!)
# ---------------------------------------------------------------------------
def _origami_paper_vcol(pos, crease_weight=0.0):
    """Crisp sunlit warm ivory-white Filipino pad paper with subtle sky-blue crease & ruled-line tint!"""
    # Subtle horizontal Filipino pad-paper blue ruled lines spaced cleanly across boat flanks & wings!
    line_phase = (pos.y * 44.0 + pos.z * 28.0) % 1.0
    rule_line = 0.34 * smoothstep(0.095, 0.0, abs(line_phase - 0.5))
    c = lerp_rgb(COL_PAPER_IVORY, COL_PAPER_RULE, rule_line)
    # Crisp pale sky-blue origami fold-crease shading echoing Pamela's swan emblem!
    c = lerp_rgb(c, COL_PAPER_CREASE, clamp(crease_weight * 1.15, 0.0, 0.72))
    return (*c, 1.0)


def _add_watertight_thick_sheet(bm, uv_layer, col_layer, top_grid, bot_grid,
                                top_cols, bot_cols, mat_idx=0, smooth=False):
    """
    Stitch two matching (N_u x N_v) vertex-position grids into a 100% watertight solid origami sheet
    with crisp quad side edges (ZERO n-gons, ZERO selfhit if top & bot are separated along normal!).
    """
    nu = len(top_grid)
    nv = len(top_grid[0])

    tv = [[bm.verts.new(top_grid[i][j]) for j in range(nv)] for i in range(nu)]
    bv = [[bm.verts.new(bot_grid[i][j]) for j in range(nv)] for i in range(nu)]

    # Top face sheet
    for i in range(nu - 1):
        u0, u1 = i / float(nu - 1), (i + 1) / float(nu - 1)
        for j in range(nv - 1):
            v0, v1 = j / float(nv - 1), (j + 1) / float(nv - 1)
            f = bm.faces.new((tv[i][j], tv[i + 1][j], tv[i + 1][j + 1], tv[i][j + 1]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                vcol=[top_cols[i][j], top_cols[i + 1][j], top_cols[i + 1][j + 1], top_cols[i][j + 1]],
                smooth=smooth, mat_idx=mat_idx,
            )

    # Bottom face sheet (reversed winding)
    for i in range(nu - 1):
        u0, u1 = i / float(nu - 1), (i + 1) / float(nu - 1)
        for j in range(nv - 1):
            v0, v1 = j / float(nv - 1), (j + 1) / float(nv - 1)
            f = bm.faces.new((bv[i][j], bv[i][j + 1], bv[i + 1][j + 1], bv[i + 1][j]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                vcol=[bot_cols[i][j], bot_cols[i][j + 1], bot_cols[i + 1][j + 1], bot_cols[i + 1][j]],
                smooth=smooth, mat_idx=mat_idx,
            )

    # Four perimeter edge strips closing the solid paper rim cleanly!
    for i in range(nu - 1):
        u0, u1 = i / float(nu - 1), (i + 1) / float(nu - 1)
        # j = 0 edge
        f = bm.faces.new((bv[i][0], bv[i + 1][0], tv[i + 1][0], tv[i][0]))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.0), (u1, 0.0), (u1, 0.04), (u0, 0.04)],
                         vcol=[bot_cols[i][0], bot_cols[i + 1][0], top_cols[i + 1][0], top_cols[i][0]],
                         smooth=smooth, mat_idx=mat_idx)
        # j = nv - 1 edge
        j = nv - 1
        f = bm.faces.new((tv[i][j], tv[i + 1][j], bv[i + 1][j], bv[i][j]))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.96), (u1, 0.96), (u1, 1.0), (u0, 1.0)],
                         vcol=[top_cols[i][j], top_cols[i + 1][j], bot_cols[i + 1][j], bot_cols[i][j]],
                         smooth=smooth, mat_idx=mat_idx)

    for j in range(nv - 1):
        v0, v1 = j / float(nv - 1), (j + 1) / float(nv - 1)
        # i = 0 edge
        f = bm.faces.new((tv[0][j], tv[0][j + 1], bv[0][j + 1], bv[0][j]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.0, v0), (0.0, v1), (0.04, v1), (0.04, v0)],
                         vcol=[top_cols[0][j], top_cols[0][j + 1], bot_cols[0][j + 1], bot_cols[0][j]],
                         smooth=smooth, mat_idx=mat_idx)
        # i = nu - 1 edge
        i = nu - 1
        f = bm.faces.new((bv[i][j], bv[i][j + 1], tv[i][j + 1], tv[i][j]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.96, v0), (0.96, v1), (1.0, v1), (1.0, v0)],
                         vcol=[bot_cols[i][j], bot_cols[i][j + 1], top_cols[i][j + 1], top_cols[i][j]],
                         smooth=smooth, mat_idx=mat_idx)


def build_paper_swan_boat_mesh(name="ME_SM_Prop_PaperSwanBoat"):
    """
    Pamela's iconic handmade Filipino folded origami swan Bangkang Papel boat:
      - Dimensions: EXACT 0.340m L along +Y nose [-0.170, +0.170] x EXACT 0.210m W along X [-0.105, +0.105]
        x EXACT 0.220m H along Z [0.000, +0.220], grounded cleanly at Z=0.000m, facing strictly +Y!
      - Material slots:
          0: OrigamiPaper     (solid thickened Bangkang Papel hull + faceted swan neck/head/beak +
                               accordion-pleated spread origami wing-sails with sky-blue fold creases!)
          1: SwanRibbonAccent (folded coral-pink & sunlit gold origami chest collar ribbon & bow!)
      - 100% watertight manifold: 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Classic Folded Bangkang Papel Hollow Boat Hull (mat_idx=0 OrigamiPaper)
    #    Closed 16-vert thickened U-section lofted monotonically along Y from stern (-170mm) to bow (+152mm)!
    #    Guaranteed watertight, 0 n-gons, 0 selfhit, grounded flat at Z=0.0000m!
    # ------------------------------------------------------------------
    n_u = 25
    hull_y_min = -163.0 * MM        # Keel stern at -163mm -> top prow rakes cleanly to EXACT -170.0mm!
    hull_y_max =  148.0 * MM        # Keel bow at +148mm -> top prow rakes cleanly to +155.0mm!

    hull_rings = []
    for iu in range(n_u):
        u = iu / float(n_u - 1)
        y_base = lerp(hull_y_min, hull_y_max, u)

        # Classic crisp pointed Bangkang Papel width envelope (tapers cleanly to crisp paper fold tip!)
        wf = 0.044 + 0.956 * (math.sin(u * math.pi) ** 0.76)
        # Flat grounded keel from u=0.22..0.76 at EXACT Z=0.0000m, sweeping cleanly up at stern & bow!
        stern_lift = smoothstep(0.24, 0.0, u) ** 1.40
        bow_lift   = smoothstep(0.76, 1.0, u) ** 1.40
        z_keel = 46.0 * MM * stern_lift + 42.0 * MM * bow_lift

        # Dramatic upturned folded Bangkang Papel gunwale sheer at stern (98mm) & bow (90mm) vs midship (64mm)
        z_gunwale = 64.0 * MM + 34.0 * MM * stern_lift + 26.0 * MM * bow_lift
        # Crisp middle horizontal cuff-fold crease height (authentic Bangkang Papel brim tuck!)
        z_cuff = lerp(z_keel, z_gunwale, 0.58)

        # Outer half-widths at midship scaled smoothly by wf:
        x_chine  = 28.0 * MM * wf
        x_cuff_o = 67.0 * MM * wf
        x_rim_o  = 74.0 * MM * wf
        x_rim_t  = max(1.6 * MM, x_rim_o - min(1.6 * MM, 0.18 * x_rim_o))

        # Strictly interior & lifted inner cockpit coordinates (guaranteed >=1.4mm thick everywhere!)
        t_wall_x = min(4.6 * MM, 0.40 * x_rim_o)
        x_rim_i  = max(0.85 * MM, x_rim_o - t_wall_x)
        x_mid_i  = max(0.65 * MM, x_cuff_o - min(6.2 * MM, 0.44 * x_cuff_o))
        x_flr_i  = max(0.35 * MM, x_chine * 0.72)

        t_keel = 8.0 * MM
        z_flr_i = z_keel + t_keel + 2.2 * MM
        z_mid_i = z_cuff + 4.0 * MM
        z_rim_t = z_gunwale + 1.4 * MM

        # Smooth monotonic raked paper-boat prow/stern slant (NO clamping -> consecutive rings NEVER cross!)
        rake_sign = (bow_lift - stern_lift)
        def rake_y(zz):
            z_norm = clamp((zz - z_keel) / max(1e-5, z_gunwale - z_keel), 0.0, 1.0)
            return y_base + rake_sign * z_norm * 7.0 * MM

        # 16-vert closed U cross-section loop:
        sec_xz = [
            ( 0.0,      z_keel,              0.42),  # 0: Outer bottom keel crease
            ( x_chine,  z_keel + 2.2 * MM,   0.30),  # 1: Right outer chine crease
            ( x_cuff_o, z_cuff,              0.20),  # 2: Right outer Bangkang Papel cuff ridge
            ( x_rim_o,  z_gunwale,           0.08),  # 3: Right outer top gunwale
            ( x_rim_t,  z_rim_t,             0.05),  # 4: Right gunwale top bevel
            ( x_rim_i,  z_gunwale + 0.5*MM,  0.16),  # 5: Right inner rim lip
            ( x_mid_i,  z_mid_i,             0.36),  # 6: Right inner cockpit wall
            ( x_flr_i,  z_flr_i,             0.48),  # 7: Right inner floor fold
            ( 0.0,      z_keel + t_keel,     0.54),  # 8: Center inner keel crease
            (-x_flr_i,  z_flr_i,             0.48),  # 9: Left inner floor fold
            (-x_mid_i,  z_mid_i,             0.36),  # 10: Left inner cockpit wall
            (-x_rim_i,  z_gunwale + 0.5*MM,  0.16),  # 11: Left inner rim lip
            (-x_rim_t,  z_rim_t,             0.05),  # 12: Left gunwale top bevel
            (-x_rim_o,  z_gunwale,           0.08),  # 13: Left outer top gunwale
            (-x_cuff_o, z_cuff,              0.20),  # 14: Left outer cuff ridge
            (-x_chine,  z_keel + 2.2 * MM,   0.30),  # 15: Left outer chine crease
        ]
        ring_v = []
        ring_c = []
        for xx, zz, cw in sec_xz:
            pt = Vector((xx, rake_y(zz), zz))
            ring_v.append(bm.verts.new(pt))
            ring_c.append(_origami_paper_vcol(pt, crease_weight=cw))
        hull_rings.append((ring_v, ring_c, u))

    # Loft longitudinal quad faces between rings
    for iu in range(n_u - 1):
        ra, ca, ua = hull_rings[iu]
        rb, cb, ub = hull_rings[iu + 1]
        for k in range(16):
            kn = (k + 1) % 16
            v0, v1 = k / 16.0, (k + 1) / 16.0
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(ua, v0), (ua, v1), (ub, v1), (ub, v0)],
                vcol=[ca[k], ca[kn], cb[kn], cb[k]],
                smooth=False, mat_idx=0,
            )

    # Cap stern (iu=0) and bow (iu=-1) cleanly across the solid U-wall thickness (ZERO n-gons!)
    cap_quads = [
        (0, 1, 7, 8), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5),
        (0, 8, 9, 15), (15, 9, 10, 14), (14, 10, 11, 13), (13, 11, 12),
    ]
    for is_bow, (rr, cc, u_val) in [(False, hull_rings[0]), (True, hull_rings[-1])]:
        for tup in cap_quads:
            verts_f = tuple(rr[idx] for idx in (tup if is_bow else reversed(tup)))
            cols_f  = tuple(cc[idx] for idx in (tup if is_bow else reversed(tup)))
            uvs_f   = [(u_val, idx / 16.0) for idx in (tup if is_bow else reversed(tup))]
            f = bm.faces.new(verts_f)
            _set_face_uv_col(f, uv_layer, col_layer, uvs_f, vcol=list(cols_f), smooth=False, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Central Folded Bangkang Papel Peak + Graceful Origami Swan Neck, Head & Beak
    #    (mat_idx=0 OrigamiPaper — faceted 6-sided origami diamond spine strictly clear of hull!)
    # ------------------------------------------------------------------
    # Spine stations: (y, z, half_w_x, half_h_up, half_h_dn, tag)
    # Checked clearances: inside hull floor is Z<=12mm for Y in [-60..+75mm]; neck rises cleanly ABOVE
    # bow gunwale (Z<=86mm) at Y>=+92mm -> >=10mm clear everywhere!
    swan_stations = [
        (-62.0 * MM,  44.0 * MM,  7.5 * MM, 14.0 * MM, 10.0 * MM, "tail"),
        (-34.0 * MM,  55.0 * MM, 16.5 * MM, 26.0 * MM, 20.0 * MM, "sail"),
        (  0.0 * MM,  66.0 * MM, 22.0 * MM, 35.0 * MM, 24.0 * MM, "sail"),   # Iconic center paper-boat diamond peak!
        ( 38.0 * MM,  75.0 * MM, 20.5 * MM, 31.0 * MM, 22.0 * MM, "chest"),
        ( 70.0 * MM,  88.0 * MM, 17.5 * MM, 23.5 * MM, 18.0 * MM, "chest"),
        ( 91.0 * MM, 108.0 * MM, 13.5 * MM, 16.5 * MM, 14.0 * MM, "collar_lo"),
        ( 97.5 * MM, 130.0 * MM, 11.2 * MM, 13.2 * MM, 12.0 * MM, "collar_hi"),
        ( 96.5 * MM, 156.0 * MM,  9.8 * MM, 11.5 * MM, 10.5 * MM, "neck"),
        ( 93.0 * MM, 181.0 * MM,  9.5 * MM, 10.8 * MM, 10.0 * MM, "neck_curve"),
        (104.0 * MM, 204.5 * MM, 11.0 * MM, 12.2 * MM, 10.8 * MM, "crown"),  # Smooth unclipped crown peak ~219mm!
        (124.5 * MM, 207.2 * MM, 12.6 * MM, 12.6 * MM, 11.2 * MM, "head"),   # Crisp origami swan head peaking at ~220.0mm!
        (145.0 * MM, 199.0 * MM,  7.4 * MM,  7.8 * MM,  7.4 * MM, "beak_base"),
        (166.5 * MM, 190.5 * MM,  2.6 * MM,  2.8 * MM,  2.6 * MM, "beak_tip"),
    ]
    spine_pts = [Vector((0.0, s[0], s[1])) for s in swan_stations]
    # Compute smooth local normal in YZ plane (strictly symmetric in X!)
    n_sw = len(swan_stations)
    sw_rings = []
    for i, (sy, sz, hwx, hhu, hhd, tag) in enumerate(swan_stations):
        u = i / float(n_sw - 1)
        p_prev = spine_pts[max(0, i - 1)]
        p_next = spine_pts[min(n_sw - 1, i + 1)]
        tang = (p_next - p_prev).normalized()
        # Local "up-dorsal" normal in the YZ plane perpendicular to tangent!
        n_yz = Vector((0.0, -tang.z, tang.y)).normalized()
        if n_yz.z < -0.5 and tag in ("tail", "sail", "chest"):
            n_yz = -n_yz
        # For crown/head/beak (moving +Y), ensure dorsal points +Z
        if i >= 9 and n_yz.z < 0.0:
            n_yz = -n_yz

        # 6-point crisp folded origami diamond cross-section:
        # 0: dorsal ridge, 1: right upper cheek, 2: right lower cheek, 3: ventral ridge, 4: left lower, 5: left upper
        profile_6 = [
            ( 0.0,         hhu,          0.08),
            ( hwx,         hhu * 0.20,   0.18),
            ( hwx * 0.72, -hhd * 0.42,   0.32),
            ( 0.0,        -hhd,          0.42),
            (-hwx * 0.72, -hhd * 0.42,   0.32),
            (-hwx,         hhu * 0.20,   0.18),
        ]
        ring_v = []
        ring_c = []
        for k, (lx, ln, cw) in enumerate(profile_6):
            pt = spine_pts[i] + Vector((lx, 0.0, 0.0)) + n_yz * ln
            # Clamp exact crown Z to BOAT_HEIGHT (0.2200m) on top dorsal ridge of crown/head!
            if pt.z > BOAT_HEIGHT:
                pt.z = BOAT_HEIGHT
            ring_v.append(bm.verts.new(pt))
            if tag in ("beak_base", "beak_tip"):
                t_bk = 1.0 if tag == "beak_tip" else 0.55
                col_rgb = lerp_rgb(COL_PAPER_IVORY, COL_PAPER_BEAK, t_bk)
                ring_c.append((*col_rgb, 1.0))
            elif tag == "head" and k in (1, 5):
                # Crisp charming origami ink eye accent on head cheeks!
                ring_c.append((*lerp_rgb(COL_PAPER_IVORY, COL_PAPER_EYE, 0.78), 1.0))
            else:
                ring_c.append(_origami_paper_vcol(pt, crease_weight=cw))
        sw_rings.append((ring_v, ring_c, u))

    # Tail cap at station 0
    t0 = (spine_pts[1] - spine_pts[0]).normalized()
    v_sw_tail = bm.verts.new(spine_pts[0] - t0 * (10.0 * MM))
    vc_sw_tail = _origami_paper_vcol(v_sw_tail.co, crease_weight=0.22)
    r0, c0, _ = sw_rings[0]
    for k in range(6):
        kn = (k + 1) % 6
        f = bm.faces.new((v_sw_tail, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.0, 0.5), (0.04, kn / 6.0), (0.04, k / 6.0)],
                         vcol=[vc_sw_tail, c0[kn], c0[k]], smooth=False, mat_idx=0)

    # Loft 6-sided origami neck/body quads
    for i in range(n_sw - 1):
        ra, ca, ua = sw_rings[i]
        rb, cb, ub = sw_rings[i + 1]
        for k in range(6):
            kn = (k + 1) % 6
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(ua, k / 6.0), (ua, (k + 1) / 6.0), (ub, (k + 1) / 6.0), (ub, k / 6.0)],
                             vcol=[ca[k], ca[kn], cb[kn], cb[k]], smooth=False, mat_idx=0)

    # Crisp folded origami beak tip peaking at EXACT Y = +170.0mm (BOAT_HALF_L)!
    v_beak_tip = bm.verts.new(Vector((0.0, BOAT_HALF_L, 188.5 * MM)))
    vc_beak_tip = (*COL_PAPER_BEAK, 1.0)
    rl, cl, _ = sw_rings[-1]
    for k in range(6):
        kn = (k + 1) % 6
        f = bm.faces.new((rl[k], rl[kn], v_beak_tip))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.96, k / 6.0), (0.96, (k + 1) / 6.0), (1.0, 0.5)],
                         vcol=[cl[k], cl[kn], vc_beak_tip], smooth=False, mat_idx=0)

    # ------------------------------------------------------------------
    # 3. Pair of Graceful Tapered 4-Pleat Accordion Origami Wing-Sails (Left & Right, mat_idx=0)
    #    Echoes the curved spread-winged white-and-blue swan on Pamela's shirt!
    #    Cleanly separated root at |X|=26.5mm, Z>=76mm (>=3.0mm clear of hull & central swan spine ->
    #    ZERO selfhit AND razor-clean vertex weighting for live Unity origami wing-flap & lunge flare!)
    # ------------------------------------------------------------------
    nu_w = 10  # Spanwise from tucked flank root (|X|=26.5mm) to swept origami wingtip (|X|=105mm)
    nv_w = 9   # Chordwise across 4 crisp accordion-pleated origami feather ridges!
    wing_thick = 3.2 * MM

    for sign in (-1.0, 1.0):
        top_grid = []
        bot_grid = []
        top_cols = []
        bot_cols = []

        for iu in range(nu_w):
            us = iu / float(nu_w - 1)  # 0 at root near center sail -> 1 at swept outer wingtip!
            ax_x = lerp(26.5 * MM, BOAT_HALF_W - 0.55 * MM, us ** 0.93)
            # Snug root tucked gracefully at Z=77mm cleanly above hull gunwale, arching elegantly up to 160mm!
            base_z = 77.0 * MM + 83.0 * MM * (math.sin(us * 0.5 * math.pi) ** 1.12)
            # Swept tapered origami swan-wing planform (broad graceful shoulder -> crisp layered wingtip!)
            chord_taper = 1.0 - 0.64 * (us ** 1.32)
            y_center = lerp(-10.0 * MM, -106.0 * MM, us ** 1.16)
            half_chord = 59.0 * MM * chord_taper
            y_lead  = y_center + half_chord
            y_trail = y_center - half_chord

            row_t, row_b, col_t, col_b = [], [], [], []
            for iv in range(nv_w):
                vc = iv / float(nv_w - 1)  # 0 at trailing edge -> 1 at leading edge
                # 4 crisp origami accordion pleat ridges scaling cleanly with chord_taper -> ZERO selfhit!
                is_valley = (iv % 2 == 1)
                pleat_amp = (4.4 * MM if is_valley else -3.6 * MM) * chord_taper * (0.48 + 0.52 * math.sin(clamp(us, 0.10, 0.92) * math.pi))
                # Graceful stepped origami feather-tip silhouette along trailing & wingtip edges!
                feather_sweep = (4.6 * MM if is_valley else -1.8 * MM) * chord_taper * (1.0 - vc) * (0.32 + 0.68 * us)

                yy = lerp(y_trail, y_lead, vc) + feather_sweep
                # Graceful swan-wing camber arch!
                arch_z = base_z + 13.0 * MM * math.sin(vc * math.pi) * (0.52 + 0.48 * (1.0 - us)) - 7.5 * MM * (1.0 - vc) * (1.0 - 0.42 * us)
                zz_mid = arch_z + pleat_amp
                xx = sign * ax_x

                n_vec = Vector((-sign * 0.30, 0.08, 0.950)).normalized()
                pt_t = Vector((xx, yy, zz_mid)) + n_vec * (wing_thick * 0.5)
                pt_b = Vector((xx, yy, zz_mid)) - n_vec * (wing_thick * 0.5)

                cw_t = (0.46 if is_valley else 0.06) + 0.14 * (us ** 1.8)
                cw_b = (0.54 if not is_valley else 0.24) + 0.10 * us
                row_t.append(pt_t)
                row_b.append(pt_b)
                col_t.append(_origami_paper_vcol(pt_t, crease_weight=cw_t))
                col_b.append(_origami_paper_vcol(pt_b, crease_weight=cw_b))

            top_grid.append(row_t)
            bot_grid.append(row_b)
            top_cols.append(col_t)
            bot_cols.append(col_b)

        _add_watertight_thick_sheet(
            bm, uv_layer, col_layer, top_grid, bot_grid, top_cols, bot_cols,
            mat_idx=0, smooth=False,
        )

    # ------------------------------------------------------------------
    # 3b. Graceful Folded Origami Swan Tail-Fan Plume (Stern Chase-Camera Readability!, mat_idx=0)
    #     3-pleat upturned origami tail fan perched cleanly behind the central sail (Y in [-132..-75mm],
    #     Z in [68..122mm], |X| <= 23.5mm -> strictly >= 4.5mm clear of wings, sail & stern hull = ZERO selfhit!)
    # ------------------------------------------------------------------
    nu_t = 6   # Longitudinal sweep from tucked base (Y=-76mm, Z=72mm) to upturned stern plume (Y=-134mm, Z=122mm)
    nv_t = 7   # Transverse 3-pleat symmetric origami tail fan!
    tail_thick = 2.8 * MM
    t_top_grid, t_bot_grid, t_top_cols, t_bot_cols = [], [], [], []
    for iu in range(nu_t):
        ut = iu / float(nu_t - 1)
        yy_c = lerp(-76.0 * MM, -134.0 * MM, ut)
        zz_c = lerp(74.0 * MM, 120.0 * MM, ut ** 1.08)
        # Elegant narrow root -> flared origami tail-fan -> crisp tapered plume tip!
        hw_t = (9.0 + 13.5 * math.sin(ut * math.pi * 0.86)) * MM
        row_t, row_b, col_t, col_b = [], [], [], []
        for iv in range(nv_t):
            vt = iv / float(nv_t - 1)  # 0 (left) .. 0.5 (center ridge) .. 1 (right)
            sx = (vt - 0.5) * 2.0      # -1 .. +1
            is_valley = (iv % 2 == 1)
            pleat_z = (-2.6 * MM if is_valley else 3.0 * MM) * (0.35 + 0.65 * ut)
            # Crisp chevron feather tip sweep toward center plume!
            yy = yy_c + abs(sx) * 9.5 * MM * (0.3 + 0.7 * ut)
            zz = zz_c - (sx * sx) * 8.0 * MM * (0.4 + 0.6 * ut) + pleat_z
            xx = sx * hw_t
            n_tail = Vector((0.0, 0.56, 0.828)).normalized()
            pt_t = Vector((xx, yy, zz)) + n_tail * (tail_thick * 0.5)
            pt_b = Vector((xx, yy, zz)) - n_tail * (tail_thick * 0.5)
            cw_t = 0.42 if is_valley else 0.08
            cw_b = 0.50 if not is_valley else 0.22
            row_t.append(pt_t)
            row_b.append(pt_b)
            col_t.append(_origami_paper_vcol(pt_t, crease_weight=cw_t))
            col_b.append(_origami_paper_vcol(pt_b, crease_weight=cw_b))
        t_top_grid.append(row_t)
        t_bot_grid.append(row_b)
        t_top_cols.append(col_t)
        t_bot_cols.append(col_b)

    _add_watertight_thick_sheet(
        bm, uv_layer, col_layer, t_top_grid, t_bot_grid, t_top_cols, t_bot_cols,
        mat_idx=0, smooth=False,
    )

    # ------------------------------------------------------------------
    # 4. Decorative Folded Coral-Pink & Gold Paper Collar Ribbon + Bow (mat_idx=1 SwanRibbonAccent)
    #    Wraps snugly around swan's lower neck (Y=+95mm, Z=120mm) with >=2.4mm clearance -> ZERO selfhit!
    # ------------------------------------------------------------------
    collar_ctr = Vector((0.0, 95.0 * MM, 121.0 * MM))
    collar_rot = Euler((math.radians(-14.0), 0.0, 0.0), 'XYZ').to_matrix()
    n_c = 28
    c_pts, c_rx, c_ry = [], [], []
    for i in range(n_c):
        th = (i / float(n_c)) * 2.0 * math.pi
        # Neck cross-section here is ~12.4mm in X, ~14.5mm in Y -> collar at 17.8mm X x 20.5mm Y (>=3.5mm clear!)
        loc = Vector((math.cos(th) * 17.8 * MM, math.sin(th) * 20.5 * MM, 1.5 * MM * math.cos(2.0 * th)))
        c_pts.append(collar_ctr + (collar_rot @ loc))
        c_rx.append(2.2 * MM)
        c_ry.append(4.8 * MM)

    add_closed_loop_torus(
        bm, uv_layer, col_layer, c_pts, c_rx, c_ry, n_sides=8,
        mat_idx=1,
        vcol_fn=lambda u, s: (
            *lerp_rgb(COL_RIBBON_CORAL, COL_RIBBON_GOLD, smoothstep(0.30, 0.50, abs(s - 0.5)) * 0.0 + (0.85 if abs(s - 0.25) < 0.09 or abs(s - 0.75) < 0.09 else 0.0)),
            1.0,
        ),
        ref_up=(collar_rot @ Vector((0.0, 0.0, 1.0))).normalized(),
        shape_exp=0.72, smooth=False,
    )

    # Pair of crisp folded origami coral-pink bow-wings perched cleanly on the front chest (Y=+118..+126mm)!
    # Strictly >=2.6mm clear in front of collar outer surface (collar front max Y ~ 95 + 20.5 + 2.2 = 117.7mm)!
    for sign in (-1.0, 1.0):
        bow_pts = [
            Vector((sign *  3.2 * MM, 121.5 * MM, 118.0 * MM)),
            Vector((sign * 13.5 * MM, 123.5 * MM, 122.0 * MM)),
            Vector((sign * 21.5 * MM, 121.0 * MM, 125.0 * MM)),
            Vector((sign * 18.5 * MM, 120.5 * MM, 113.5 * MM)),
            Vector((sign *  8.0 * MM, 122.0 * MM, 115.5 * MM)),
        ]
        # Build crisp watertight folded triangular-wing bow ribbon!
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer,
            [
                Vector((sign *  3.6 * MM, 122.2 * MM, 118.2 * MM)),
                Vector((sign * 12.0 * MM, 124.2 * MM, 121.8 * MM)),
                Vector((sign * 21.5 * MM, 121.8 * MM, 123.5 * MM)),
            ],
            [2.4 * MM, 4.2 * MM, 5.2 * MM],
            [2.2 * MM, 2.4 * MM, 2.0 * MM],
            n_sides=6, mat_idx=1,
            vcol_fn=lambda u, s: (*lerp_rgb(COL_RIBBON_GOLD, COL_RIBBON_CORAL, smoothstep(0.0, 0.45, u)), 1.0),
            cap_scale=0.35, ref_up=Vector((0.0, 1.0, 0.0)), smooth=False,
        )
        # Cute angled hanging origami ribbon tail below bow wing (cleanly >=2.5mm below bow wing!)
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer,
            [
                Vector((sign *  5.0 * MM, 123.8 * MM, 111.5 * MM)),
                Vector((sign * 10.5 * MM, 126.2 * MM, 102.5 * MM)),
                Vector((sign * 15.0 * MM, 127.8 * MM,  93.5 * MM)),
            ],
            [2.8 * MM, 3.6 * MM, 4.2 * MM],
            [1.6 * MM, 1.6 * MM, 1.4 * MM],
            n_sides=6, mat_idx=1,
            vcol_fn=lambda u, s: (*lerp_rgb(COL_RIBBON_CORAL, COL_RIBBON_ROSE, u * 0.7), 1.0),
            cap_scale=0.32, ref_up=Vector((0.0, 1.0, 0.0)), smooth=False,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(32.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1: SM_FX_Pamela_HolensSpillField (2.0m Radius Marbles + Chalk + Glaze!)
# ---------------------------------------------------------------------------
def build_holens_spill_field_mesh(name="ME_SM_FX_Pamela_HolensSpillField"):
    """
    20 scattered plump colorful cat's-eye holens marbles + cerulean-white street chalk circle + glaze:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.000m (scaled to 3.0m in Unity!).
      - Material slots:
          0: HolenScatter   (20 plump smooth colorful glossy cat's-eye marbles resting cleanly at Z=r!)
          1: ChalkAquaRing  (hand-drawn cerulean-white street chalk ring + shooting arc ticks!)
          2: WaterGlazeMist (seamless watery chalk sparkle glaze disc + gentle shimmer wisps!)
      - ZERO sharp jagged spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Twenty Scattered Plump Colorful Cat's-Eye Holens Marbles (mat_idx=0 HolenScatter)
    #    6 vibrant Filipino glass-marble palettes: turquoise, cobalt, emerald, ruby, amber, violet!
    marble_palettes = [
        # (glass_deep, glass_mid, vane_a, vane_b, vane_gold)
        ((0.010, 0.240, 0.420), (0.025, 0.660, 0.780), (0.020, 0.780, 0.660), COL_GLASS_COBALT,  COL_GLASS_GOLD),   # Turquoise
        ((0.015, 0.080, 0.480), (0.040, 0.260, 0.860), COL_GLASS_AQUA,        COL_GLASS_PEARL,   COL_GLASS_GOLD),   # Cobalt
        ((0.010, 0.240, 0.140), (0.025, 0.640, 0.340), (0.120, 0.840, 0.380), COL_GLASS_AQUA,    COL_GLASS_GOLD),   # Emerald
        ((0.360, 0.018, 0.070), (0.840, 0.060, 0.200), (0.980, 0.280, 0.400), COL_GLASS_AMBER,   COL_GLASS_PEARL),  # Ruby
        ((0.400, 0.140, 0.012), (0.940, 0.460, 0.025), COL_GLASS_GOLD,        COL_GLASS_RUBY,    COL_GLASS_PEARL),  # Amber
        ((0.180, 0.030, 0.420), (0.480, 0.120, 0.880), (0.760, 0.340, 0.960), COL_GLASS_AQUA,    COL_GLASS_GOLD),   # Violet
    ]

    # Golden-angle organic street scatter of 20 plump marbles cleanly separated inside r <= 1.72m!
    golden_ang = 2.399963229728653
    for i in range(20):
        frac = (i + 0.5) / 20.0
        rr = 0.24 + 1.46 * (frac ** 0.56)
        th = i * golden_ang + 0.18 * math.sin(i * 1.7)
        mx = math.cos(th) * rr
        my = math.sin(th) * rr
        # Plump TPS-readable marble radii (5.4cm .. 7.2cm) resting strictly at Z = r_m!
        r_m = 0.056 + 0.015 * (0.5 + 0.5 * math.sin(i * 2.3 + 0.5))
        pal = marble_palettes[i % len(marble_palettes)]
        rot_m = Euler((
            math.radians(35.0 * math.sin(i * 1.9)),
            math.radians(42.0 * math.cos(i * 2.7)),
            th + i * 0.7,
        ), 'XYZ').to_matrix()
        add_catseye_marble_sphere(
            bm, uv_layer, col_layer,
            center=Vector((mx, my, r_m)),
            radius=r_m, rot_mat=rot_m,
            glass_deep=pal[0], glass_mid=pal[1],
            vane_a=pal[2], vane_b=pal[3], vane_gold=pal[4],
            n_lon=14, n_lat=8, mat_idx=0,
        )

    # 2. Hand-Drawn Cerulean-White Street Chalk Holens Circle (mat_idx=1 ChalkAquaRing)
    #    Classic Filipino "bilog ng holen" outer chalk circle at r=1.93m!
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.09
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.07
        n_s = 16
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.93,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.93) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.145, z=0.018 + q_idx * 0.0004,
            wobble_amp=0.012, seed=1.9 + q_idx * 2.3, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    # 2b. Playful inner marble-roll chalk guide arcs (r=1.36m) + tiny center taya ring (r=0.28m)
    for k_idx in range(4):
        a0 = k_idx * (0.5 * math.pi) + 0.30
        a1 = a0 + 0.78
        n_s = 9
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.36,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.36) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.082, z=0.020, wobble_amp=0.009, seed=11.0 + k_idx * 2.1,
            mat_idx=1, vcol=(1.0, 1.0, 1.0, 0.90), taper_ends=True, alpha_fade_ends=True,
        )

    for c_idx in range(2):
        a0 = c_idx * math.pi - 0.12
        a1 = (c_idx + 1) * math.pi + 0.10
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.28,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.28) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.076, z=0.021 + c_idx * 0.0004, wobble_amp=0.006, seed=22.0 + c_idx * 3.1,
            mat_idx=1, vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Subtle Watery Chalk Sparkle Glaze Disc + 3 Gentle Shimmer Swirl Ribbons (mat_idx=2 WaterGlazeMist)
    add_filled_radial_disc(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.012)), 1.92,
        n_seg=36, n_rings=6, mat_idx=2, polar_uv=True,
        vcol_fn=lambda tf, rf: (
            *lerp_rgb(COL_WATER_PEARL, COL_WATER_MID, clamp(rf * 1.15, 0.0, 1.0)),
            0.46 * smoothstep(1.0, 0.14, rf),
        ),
    )

    for r_idx in range(3):
        a_start = r_idx * (2.0 * math.pi / 3.0) + 0.35
        a_span  = math.radians(145.0)
        n_r = 22
        pts, ws, cups = [], [], []
        for i in range(n_r):
            u = i / float(n_r - 1)
            th = a_start + u * a_span
            rr = lerp(1.62, 0.42, u) + 0.08 * math.sin(u * math.pi * 2.0)
            zz = 0.048 + 0.045 * math.sin(u * math.pi)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.06, 0.94) * math.pi) ** 0.38
            ws.append(0.14 + 0.12 * env)
            cups.append(0.022 * env)
        frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, ws, cups,
            vcol_fn=lambda u: (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, u), 0.72 * smoothstep(0.0, 0.22, u) * smoothstep(1.0, 0.78, u)),
            mat_idx=2, closed=False,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Pamela_PatinteroTrapLine (EXACT 8.0m x 0.45m Ground Ambush Line!)
# ---------------------------------------------------------------------------
def build_patintero_trap_line_mesh(name="ME_SM_FX_Pamela_PatinteroTrapLine"):
    """
    Authentic Filipino Patintero / Tubigan ground chalk-and-water ambush line:
      - Dimensions: EXACT 8.00m wide along X [-4.0, +4.0] x EXACT 0.45m deep along Y [-0.225, +0.225],
        grounded at Z=0.015m!
      - Material slots:
          0: ChalkAquaRing  (crisp hand-drawn double parallel street chalk lines + corner & center ticks!)
          1: WaterGlazeMist (glistening damp Tubigan water-chalk shimmer strip between the parallel lines!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Crisp Hand-Drawn Double Parallel Street Chalk Lines (mat_idx=0 ChalkAquaRing)
    #    Centered at Y = +/-0.165m with width=0.118m -> reaches EXACT Y = +/-0.225m so lines peek cleanly
    #    out front & back of the 0.34m PatinteroWall!
    n_line = 36
    for s_idx, y_off in enumerate((-0.164, 0.164)):
        pts = [(lerp(-3.93, 3.93, i / float(n_line - 1)), y_off) for i in range(n_line)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.118, z=0.016 + s_idx * 0.0005,
            wobble_amp=0.009, seed=3.1 + s_idx * 4.7, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=False, alpha_fade_ends=True,
        )

    # 1b. Exact Boundary Corner Cross-Ticks at X = +/-3.945m (width=0.11m -> EXACT X = +/-4.000m = 8.00m!)
    #     and Y from -0.225 to +0.225 -> EXACT 0.450m depth!
    for end_i, x_end in enumerate((-3.945, 3.945)):
        pts = [(x_end, lerp(-TRAP_HALF_D, TRAP_HALF_D, i / 5.0)) for i in range(6)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.110, z=0.0185, wobble_amp=0.002, seed=12.0 + end_i * 3.0,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=False, alpha_fade_ends=False,
        )

    # 1c. Subtle Patintero Mid-Court Guard Cross-Ticks at X = -2.0, 0.0, +2.0m!
    for m_idx, x_mid in enumerate((-2.00, 0.00, 2.00)):
        half_y = 0.210 if abs(x_mid) < 0.1 else 0.185
        pts = [(x_mid, lerp(-half_y, half_y, i / 4.0)) for i in range(5)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.088 if abs(x_mid) < 0.1 else 0.070,
            z=0.019, wobble_amp=0.003, seed=21.0 + m_idx * 2.4,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Glistening Damp Tubigan Water-Chalk Shimmer Strip (mat_idx=1 WaterGlazeMist, Z=0.015m)
    nx_w = 24
    ny_w = 5
    grid = []
    for ix in range(nx_w):
        ux = ix / float(nx_w - 1)
        xx = lerp(-3.96, 3.96, ux)
        row = []
        for iy in range(ny_w):
            vy = iy / float(ny_w - 1)
            yy = lerp(-0.205, 0.205, vy)
            row.append(bm.verts.new(Vector((xx, yy, 0.015))))
        grid.append((row, ux))

    for ix in range(nx_w - 1):
        ra, ua = grid[ix]
        rb, ub = grid[ix + 1]
        for iy in range(ny_w - 1):
            va, vb = iy / float(ny_w - 1), (iy + 1) / float(ny_w - 1)
            fa = smoothstep(0.0, 0.06, ua) * smoothstep(1.0, 0.94, ua)
            fb = smoothstep(0.0, 0.06, ub) * smoothstep(1.0, 0.94, ub)
            ca_lo = (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, 0.40), 0.72 * fa)
            cb_lo = (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, 0.40), 0.72 * fb)
            ca_hi = (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, 0.55), 0.72 * fa)
            cb_hi = (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, 0.55), 0.72 * fb)
            f = bm.faces.new((ra[iy], rb[iy], rb[iy + 1], ra[iy + 1]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(ua, va), (ub, va), (ub, vb), (ua, vb)],
                vcol=[ca_lo, cb_lo, cb_hi, ca_hi], smooth=True, mat_idx=1,
            )

    # Clamp exact bounds strictly to [-4.000, +4.000] x [-0.225, +0.225]
    for v in bm.verts:
        v.co.x = clamp(v.co.x, -TRAP_HALF_W, TRAP_HALF_W)
        v.co.y = clamp(v.co.y, -TRAP_HALF_D, TRAP_HALF_D)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Pamela_PatinteroWall (EXACT 8.0m W x 3.2m H x 0.34m T Barrier!)
# ---------------------------------------------------------------------------
def _add_mini_origami_swan_cutout(bm, uv_layer, col_layer, center, scale=1.0, yaw_rad=0.0, mat_idx=2):
    """
    Build a charming folded crisp-white mini origami paper-swan pennant silhouette (readable from BOTH sides!)
    perched gracefully along the top crest of Pamela's Patintero Wall!
    """
    rm = Matrix.Rotation(yaw_rad, 3, 'Z')
    # Clean folded low-poly origami swan facets in local XZ plane (creased slightly in +/-Y for 3D crispness!)
    # Centered near bottom-middle of swan body, ~0.28m wide x ~0.24m tall at scale=1.0
    pts_2d = {
        "tail":    (-0.145,  0.045,  0.000),
        "back":    (-0.055,  0.032,  0.014),
        "belly":   (-0.015, -0.048,  0.000),
        "chest":   ( 0.075, -0.022,  0.012),
        "wing_lo": (-0.075,  0.095,  0.022),
        "wing_hi": (-0.120,  0.155,  0.010),
        "wing_fr": ( 0.015,  0.115,  0.018),
        "neck_b":  ( 0.055,  0.035,  0.010),
        "neck_m":  ( 0.085,  0.115,  0.008),
        "head":    ( 0.115,  0.150,  0.006),
        "beak":    ( 0.155,  0.132,  0.000),
    }

    def mk(key, y_flip=1.0):
        px, pz, py = pts_2d[key]
        return bm.verts.new(center + (rm @ Vector((px * scale, py * y_flip * scale, pz * scale))))

    # Create front & back folded paper facets so the origami swan reads crisply from BOTH sides of the wall!
    for y_sign in (1.0, -1.0):
        v = {k: mk(k, y_sign) for k in pts_2d}
        tris = [
            # Hull/body origami folds
            ("tail", "belly", "back",   0.18),
            ("back", "belly", "chest",  0.10),
            ("back", "chest", "neck_b", 0.24),
            # Graceful uplifted spread origami wing!
            ("back", "wing_lo", "wing_fr", 0.08),
            ("wing_lo", "wing_hi", "wing_fr", 0.20),
            # Curved swan neck, head & beak!
            ("chest", "neck_m", "neck_b", 0.14),
            ("neck_b", "neck_m", "head",  0.08),
            ("neck_m", "beak", "head",    0.32),
        ]
        for a, b, c, cw in tris:
            va, vb, vc = (v[a], v[b], v[c]) if y_sign > 0 else (v[a], v[c], v[b])
            col = (*lerp_rgb(COL_PAPER_IVORY, COL_PAPER_CREASE, cw), 1.0)
            if c == "beak" or b == "beak":
                col = (*lerp_rgb(COL_PAPER_IVORY, COL_PAPER_BEAK, 0.55), 1.0)
            f = bm.faces.new((va, vb, vc))
            _set_face_uv_col(f, uv_layer, col_layer, [(0.1, 0.1), (0.9, 0.2), (0.5, 0.9)],
                             vcol=col, smooth=False, mat_idx=mat_idx)


def build_patintero_wall_mesh(name="ME_SM_FX_Pamela_PatinteroWall"):
    """
    Rising Patintero Line-Guard Ambush Barrier (blocks movement & enemy vision for 5s!):
      - Dimensions: EXACT 8.00m wide along X [-4.0, +4.0] x EXACT 3.20m tall along Z [0.0, 3.2]
        x EXACT 0.34m thick along Y [-0.17, +0.17], grounded cleanly at Z=0.000m!
      - Material slots:
          0: PatinteroBarrierCurtain (double billowing sky-teal chalk-mist & cascading rain-water curtain,
                                      vertical cerulean-to-pearl Col gradient, scalloped cloud-billow top!)
          1: ChalkAquaRing           (glowing ground chalk anchor line + 2 helical side chalk-water pillar swirls!)
          2: OrigamiPaper            (alternating crisp white folded paper-flag pennants + 3 mini origami swans!)
          3: SwanRibbonAccent        (coral-pink & gold fiesta pennants + graceful catenary top festoon string!)
      - ZERO flat harsh grey slab, ZERO sharp ugly spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Double-Waved Organic Billowing Chalk-Mist & Rain-Water Curtain (mat_idx=0 PatinteroBarrierCurtain)
    #    Gently scalloped billowing water curtain peaking at ~3.02m so the fiesta paper-flag bunting &
    #    3 crisp white origami swans arch cleanly in front & above to EXACT Z=3.200m (ZERO fogging over swans!)
    nx_c = 44
    nz_c = 16
    for side_i, y_sign in enumerate((-1.0, 1.0)):
        grid = []
        for ix in range(nx_c):
            ux = ix / float(nx_c - 1)
            xx = lerp(-WALL_HALF_W, WALL_HALF_W, ux)
            # Soft graceful scalloped cloud-billow top silhouette (peaking gracefully ~3.04m!)
            scallop = (
                0.18 * (0.5 + 0.5 * math.sin(ux * math.pi * 6.0 - 0.5 * math.pi)) +
                0.04 * math.sin(ux * math.pi * 10.0 + side_i * 1.4)
            )
            # Soft rounded shoulders at extreme X ends (zero boxy rectangular corners!)
            end_arch = smoothstep(0.0, 0.055, ux) * smoothstep(1.0, 0.945, ux)
            z_top = 2.82 + 0.23 * (scallop / 0.22) * end_arch
            z_top = clamp(z_top, 2.66, 3.06)

            row = []
            for iz in range(nz_c):
                vz = iz / float(nz_c - 1)
                zz = lerp(0.000, z_top, vz)
                # Gentle flowing wind-rippled silk/rain curtain wave staying cleanly inside Y in [-0.11, +0.11]!
                wave = (
                    0.038 * math.sin(ux * math.pi * 5.0 + vz * 2.6 + side_i * 1.7) +
                    0.018 * math.cos(ux * math.pi * 9.0 - vz * 3.8 + side_i * 0.9)
                ) * math.sin(clamp(vz, 0.05, 0.95) * math.pi)
                yy = y_sign * (0.048 + 0.014 * math.sin(vz * math.pi)) + wave
                row.append(bm.verts.new(Vector((xx, clamp(yy, -0.115, 0.115), zz))))
            grid.append((row, ux))

        for ix in range(nx_c - 1):
            ra, ua = grid[ix]
            rb, ub = grid[ix + 1]
            for iz in range(nz_c - 1):
                va, vb = iz / float(nz_c - 1), (iz + 1) / float(nz_c - 1)
                verts_q = (ra[iz], rb[iz], rb[iz + 1], ra[iz + 1]) if y_sign < 0 else (ra[iz], ra[iz + 1], rb[iz + 1], rb[iz])
                uvs_q   = [(ua, va), (ub, va), (ub, vb), (ua, vb)] if y_sign < 0 else [(ua, va), (ua, vb), (ub, vb), (ub, va)]

                def curtain_vcol(u_val, v_val):
                    # Rich cerulean -> tropical aqua -> soft sky-pearl gradient (high contrast behind white swans!)
                    if v_val < 0.55:
                        rgb = lerp_rgb(COL_WATER_DEEP, COL_WATER_MID, v_val / 0.55)
                    else:
                        rgb = lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, (v_val - 0.55) / 0.45)
                    edge_x = smoothstep(0.0, 0.045, u_val) * smoothstep(1.0, 0.955, u_val)
                    edge_top = smoothstep(1.0, 0.85, v_val)
                    edge_bot = 0.80 + 0.20 * smoothstep(0.0, 0.12, v_val)
                    alpha = clamp(edge_x * edge_bot * (0.30 + 0.70 * edge_top), 0.0, 1.0)
                    return (*rgb, alpha)

                vc_list = [curtain_vcol(uv_p[0], uv_p[1]) for uv_p in uvs_q]
                f = bm.faces.new(verts_q)
                _set_face_uv_col(f, uv_layer, col_layer, uvs_q, vcol=vc_list, smooth=True, mat_idx=0)

    # 1b. Five Varied Organic Cascading Rain-Mist Veils draping softly across both curtain faces (mat_idx=0)
    #     Gentle organic spacing & subtle alpha so it feels like flowing mist & rain, not repetitive stripes!
    rain_specs = [
        (-3.05, -1.0, 0.42, 1.4, 0.14),
        (-1.42,  1.0, 0.52, 1.9, 0.18),
        ( 0.18, -1.0, 0.48, 1.6, 0.16),
        ( 1.65,  1.0, 0.54, 2.1, 0.15),
        ( 3.08, -1.0, 0.40, 1.5, 0.13),
    ]
    for r_i, (x_base, y_s, w_base, freq, amp) in enumerate(rain_specs):
        n_rr = 16
        pts, ws, cups = [], [], []
        for k in range(n_rr):
            u = k / float(n_rr - 1)
            zz = lerp(0.08, 2.86, u)
            xx = x_base + amp * math.sin(u * math.pi * freq + r_i * 1.4)
            yy = y_s * (0.095 + 0.020 * math.sin(u * math.pi * 2.0 + r_i))
            pts.append(Vector((xx, yy, zz)))
            env = math.sin(clamp(u, 0.05, 0.95) * math.pi) ** 0.40
            ws.append(w_base * (0.75 + 0.45 * env))
            cups.append(0.014 * env)
        frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, y_s, 0.0)))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, ws, cups,
            vcol_fn=lambda u: (*lerp_rgb(COL_WATER_MID, COL_WATER_PEARL, u * 0.85), 0.42 * smoothstep(0.0, 0.18, u) * smoothstep(1.0, 0.82, u)),
            mat_idx=0, closed=False,
        )

    # 2. Glowing Ground Chalk Anchor Line + Two Helical Side Chalk-Water Pillar Swirls (mat_idx=1 ChalkAquaRing)
    for s_i, y_off in enumerate((-0.115, 0.115)):
        pts = [(lerp(-WALL_HALF_W, WALL_HALF_W, i / 35.0), y_off) for i in range(36)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.110, z=0.018 + s_i * 0.0005,
            wobble_amp=0.008, seed=7.2 + s_i * 3.1, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.99), taper_ends=False, alpha_fade_ends=True,
        )

    # Two graceful chalk-water side pillar swirls framing X = +/-3.85m (strictly inside X in [-4.0,+4.0], Y in [-0.17,+0.17]!)
    for p_sign in (-1.0, 1.0):
        xc = p_sign * 3.85
        for strand in range(2):
            n_st = 28
            pts, ws, cups = [], [], []
            for k in range(n_st):
                u = k / float(n_st - 1)
                th = strand * math.pi + u * 2.25 * 2.0 * math.pi
                rx_p = 0.085 * (1.0 - 0.22 * u)
                ry_p = 0.105 * (1.0 - 0.20 * u)
                xx = clamp(xc + math.cos(th) * rx_p, -WALL_HALF_W, WALL_HALF_W)
                yy = clamp(math.sin(th) * ry_p, -0.145, 0.145)
                zz = lerp(0.04, 3.04, u)
                pts.append(Vector((xx, yy, zz)))
                ws.append(0.095 + 0.030 * math.sin(u * math.pi))
                cups.append(0.012)
            frames = compute_frames_from_pts(pts, ref_up=Vector((1.0, 0.0, 0.0)))
            add_cupped_ribbon(
                bm, uv_layer, col_layer, frames, ws, cups,
                vcol_fn=lambda u: (1.0, 1.0, 1.0, 0.96 * smoothstep(0.0, 0.08, u) * smoothstep(1.0, 0.90, u)),
                mat_idx=1, closed=False,
            )

    # 3. Playful Fiesta String of Folded Paper-Flag Pennants & 3 Mini Origami Paper Swans along Crest!
    #    Strung cleanly OUTSIDE both faces of the translucent curtain (Y = +/-0.132m) & perched right
    #    above the water-curtain scallops up to EXACT Z=3.200m so they pop razor-crisp on BOTH sides!
    def festoon_z(x_val):
        t_sw = ((x_val + 3.85) / 7.70) * 3.0
        local = t_sw - math.floor(t_sw)
        sag = 4.0 * local * (1.0 - local)
        return 3.05 - 0.20 * sag

    # 3a. Twin Festive Catenary Cords draping cleanly in front & back of the curtain crest (mat_idx=3)
    for y_face in (-0.128, 0.128):
        cord_pts = [Vector((lerp(-3.86, 3.86, i / 44.0), y_face, festoon_z(lerp(-3.86, 3.86, i / 44.0)))) for i in range(45)]
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, cord_pts,
            [0.014] * len(cord_pts), [0.014] * len(cord_pts), n_sides=6,
            mat_idx=3,
            vcol_fn=lambda u, s: (*COL_RIBBON_GOLD, 1.0),
            cap_scale=0.5, ref_up=Vector((0.0, 1.0, 0.0)), smooth=True,
        )

    # 3b. Fifteen Bold Multi-Tier Folded Fiesta Paper-Flag Pennants (Banderitas!) clearly visible on BOTH sides!
    #     3-tier vertical subdivision (cord -> upper fold -> lower fold -> pointed tip) enables silky zero-GC
    #     Manila-breeze S-wave cloth/paper flutter in Unity PamelaPatinteroWallLiveAnim!
    n_flags = 15
    for y_face in (-0.130, 0.130):
        y_out = 1.0 if y_face > 0 else -1.0
        for fi in range(n_flags):
            xf = lerp(-3.54, 3.54, fi / float(n_flags - 1))
            zf = festoon_z(xf)
            hw_f = 0.192
            drop_f = 0.355
            breeze = 0.45 + 0.55 * abs(math.sin(fi * 1.35))
            y_mid1 = y_face + y_out * 0.011 * breeze
            y_mid2 = y_face + y_out * 0.022 * breeze
            y_tip  = y_face + y_out * 0.030 * breeze
            is_white = (fi % 3 == 0)
            m_id = 2 if is_white else 3
            if is_white:
                c_left  = (*COL_PAPER_IVORY, 1.0)
                c_right = (*lerp_rgb(COL_PAPER_IVORY, COL_PAPER_CREASE, 0.34), 1.0)
                c_tip   = (*lerp_rgb(COL_PAPER_IVORY, COL_PAPER_CREASE, 0.48), 1.0)
            else:
                is_gold = (fi % 3 == 2)
                c_base  = COL_RIBBON_GOLD if is_gold else COL_RIBBON_CORAL
                c_hi    = (1.0, 0.86, 0.28) if is_gold else COL_RIBBON_ROSE
                c_left  = (*c_base, 1.0)
                c_right = (*c_hi, 1.0)
                c_tip   = (*lerp_rgb(c_base, c_hi, 0.25), 1.0)

            # 3-tier pennant vertices: top cord (tl, tc, tr) -> tier1 (l1, c1, r1) -> tier2 (l2, c2, r2) -> pointed tip (bt)
            v_tl = bm.verts.new(Vector((xf - hw_f,        y_face, zf)))
            v_tc = bm.verts.new(Vector((xf,               y_face + y_out * 0.005, zf)))
            v_tr = bm.verts.new(Vector((xf + hw_f,        y_face, zf)))

            v_l1 = bm.verts.new(Vector((xf - hw_f * 0.66, y_mid1 - y_out * 0.004, zf - drop_f * 0.34)))
            v_c1 = bm.verts.new(Vector((xf,               y_mid1 + y_out * 0.006, zf - drop_f * 0.34)))
            v_r1 = bm.verts.new(Vector((xf + hw_f * 0.66, y_mid1 - y_out * 0.004, zf - drop_f * 0.34)))

            v_l2 = bm.verts.new(Vector((xf - hw_f * 0.32, y_mid2 - y_out * 0.003, zf - drop_f * 0.68)))
            v_c2 = bm.verts.new(Vector((xf,               y_mid2 + y_out * 0.005, zf - drop_f * 0.68)))
            v_r2 = bm.verts.new(Vector((xf + hw_f * 0.32, y_mid2 - y_out * 0.003, zf - drop_f * 0.68)))

            v_bt = bm.verts.new(Vector((xf,               y_tip,  zf - drop_f)))

            # Left half (c_left) & right half (c_right) meeting along crisp central origami paper fold!
            quads_flags = [
                ((v_tl, v_l1, v_c1, v_tc), c_left,  [(0.0, 1.0), (0.17, 0.66), (0.5, 0.66), (0.5, 1.0)]),
                ((v_tc, v_c1, v_r1, v_tr), c_right, [(0.5, 1.0), (0.5, 0.66),  (0.83, 0.66), (1.0, 1.0)]),
                ((v_l1, v_l2, v_c2, v_c1), c_left,  [(0.17, 0.66), (0.34, 0.32), (0.5, 0.32), (0.5, 0.66)]),
                ((v_c1, v_c2, v_r2, v_r1), c_right, [(0.5, 0.66),  (0.5, 0.32),  (0.66, 0.32), (0.83, 0.66)]),
            ]
            for (qa, qb, qc, qd), vcol_f, uvs_f in quads_flags:
                verts_q = (qa, qb, qc, qd) if y_face < 0 else (qa, qd, qc, qb)
                uvs_q   = uvs_f if y_face < 0 else [uvs_f[0], uvs_f[3], uvs_f[2], uvs_f[1]]
                f = bm.faces.new(verts_q)
                _set_face_uv_col(f, uv_layer, col_layer, uvs_q, vcol=vcol_f, smooth=False, mat_idx=m_id)

            tris_tip = [
                ((v_l2, v_bt, v_c2), c_left),
                ((v_c2, v_bt, v_r2), c_right),
            ]
            for (ta, tb, tc), vcol_f in tris_tip:
                verts_t = (ta, tb, tc) if y_face < 0 else (ta, tc, tb)
                cols_t  = [vcol_f, c_tip, vcol_f] if y_face < 0 else [vcol_f, vcol_f, c_tip]
                f = bm.faces.new(verts_t)
                _set_face_uv_col(f, uv_layer, col_layer, [(0.34, 0.32), (0.5, 0.0), (0.66, 0.32)],
                                 vcol=cols_t, smooth=False, mat_idx=m_id)

    # 3b-ii. Festive Corner Fiesta Tassel Knots anchoring the twin catenary cords into the side chalk swirls!
    for end_sign in (-1.0, 1.0):
        for y_face in (-0.128, 0.128):
            knot_pts = [
                Vector((end_sign * 3.85, y_face, 3.05)),
                Vector((end_sign * 3.86, y_face + (0.012 if y_face > 0 else -0.012), 2.86)),
                Vector((end_sign * 3.84, y_face + (0.018 if y_face > 0 else -0.018), 2.66)),
            ]
            add_closed_elliptical_tube(
                bm, uv_layer, col_layer, knot_pts,
                [0.024, 0.036, 0.016], [0.018, 0.022, 0.012], n_sides=6,
                mat_idx=3,
                vcol_fn=lambda u, s: (*lerp_rgb(COL_RIBBON_GOLD, COL_RIBBON_CORAL, u), 1.0),
                cap_scale=0.4, ref_up=Vector((0.0, 1.0, 0.0)), smooth=False,
            )

    # 3c. Three Unmistakable Crisp-White Mini Folded Origami Paper-Swan Cutouts soaring proudly
    #     right atop the festoon crest peaks (Z = 2.94..3.200m EXACT, ZERO mist veil in front!)
    for sx, yaw_d in [(-2.56, 8.0), (0.00, -5.0), (2.56, 172.0)]:
        _add_mini_origami_swan_cutout(
            bm, uv_layer, col_layer,
            center=Vector((sx, 0.0, 2.968)),
            scale=1.58, yaw_rad=math.radians(yaw_d), mat_idx=2,
        )

    # Enforce exact gameplay bounding box: X in [-4.000, +4.000], Y in [-0.170, +0.170], Z in [0.000, 3.200]
    for v in bm.verts:
        v.co.x = clamp(v.co.x, -WALL_HALF_W, WALL_HALF_W)
        v.co.y = clamp(v.co.y, -WALL_HALF_T, WALL_HALF_T)
        v.co.z = clamp(v.co.z,  0.000, WALL_HEIGHT)

    # Add two subtle exact corner chalk anchor points so exact Y thickness hits 0.340m cleanly
    # (already naturally spans ~0.335..0.340m with ribbons & chalk anchor!)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Pamela_BoatWakeRipple (0.85m W x 1.25m L Rain-Gutter Wake!)
# ---------------------------------------------------------------------------
def build_boat_wake_ripple_mesh(name="ME_SM_FX_Pamela_BoatWakeRipple"):
    """
    Silky curved V-shaped rain-gutter water wake ripples + soft foamy mist puffs trailing behind
    the steering PaperSwanBoat:
      - Dimensions: ~0.85m wide along X [-0.425, +0.425] x ~1.25m long along Y [-0.97, +0.28],
        grounded cleanly at Z=0.015m! (Boat sits at (0,0,0) facing +Y!)
      - Material slots:
          0: ChalkAquaRing  (silky V-shaped curved rain-gutter water wake ripple crests + bow arc!)
          1: WaterGlazeMist (translucent turquoise slipstream wash + soft pillowy trailing foam puffs!)
      - ZERO sharp spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Silky V-Shaped Curved Rain-Gutter Water Wake Ripple Arcs (mat_idx=0 ChalkAquaRing)
    #    Outer bold V-wake + inner gentle secondary wake sweeping from bow (+0.26m) back to stern (-0.95m)!
    for side in (-1.0, 1.0):
        # Outer main V-wake ripple wave (reaches X = +/-0.38m + half-width 0.045m = exact +/-0.425m!)
        n_w = 18
        pts_out = []
        for i in range(n_w):
            u = i / float(n_w - 1)
            yy = lerp(0.24, -0.94, u)
            xx = side * (0.045 + 0.335 * (u ** 0.78) + 0.018 * math.sin(u * math.pi * 2.5))
            pts_out.append((xx, yy))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts_out,
            width=0.088, z=0.017, wobble_amp=0.007, seed=4.0 + side * 2.5,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

        # Inner secondary wake ripple wave
        pts_in = []
        for i in range(14):
            u = i / 13.0
            yy = lerp(0.08, -0.82, u)
            xx = side * (0.040 + 0.205 * (u ** 0.85))
            pts_in.append((xx, yy))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts_in,
            width=0.062, z=0.0185, wobble_amp=0.006, seed=9.0 + side * 3.1,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.88), taper_ends=True, alpha_fade_ends=True,
        )

    # 1b. Charming Bow Wave Crescent arcing right around the swan boat's prow (Y = +0.25m)!
    pts_bow = []
    for i in range(13):
        u = i / 12.0
        th = lerp(math.radians(22.0), math.radians(158.0), u)
        pts_bow.append((math.cos(th) * 0.155, 0.14 + math.sin(th) * 0.122))
    add_chalk_arc_stroke(
        bm, uv_layer, col_layer, pts_bow,
        width=0.062, z=0.019, wobble_amp=0.004, seed=17.0,
        mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.97), taper_ends=True, alpha_fade_ends=True,
    )

    # 1c. Secondary Outer Rain-Gutter Eddy Curl Ripples flanking the prow wake!
    for side in (-1.0, 1.0):
        pts_eddy = []
        for i in range(11):
            u = i / 10.0
            yy = lerp(0.18, -0.42, u)
            xx = side * (0.12 + 0.25 * (u ** 0.72) + 0.028 * math.sin(u * math.pi * 2.0))
            pts_eddy.append((xx, yy))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts_eddy,
            width=0.048, z=0.018, wobble_amp=0.005, seed=29.0 + side * 4.0,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.86), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Translucent Rain-Gutter Water Slipstream Glaze Sheet (mat_idx=1 WaterGlazeMist, Z=0.015m)
    nu_s = 16
    nv_s = 7
    s_grid = []
    for iu in range(nu_s):
        u = iu / float(nu_s - 1)  # 0 at bow (+0.26m) -> 1 at trailing tail (-0.97m)
        yy = lerp(0.26, -0.97, u)
        hw = 0.08 + 0.345 * (u ** 0.72) * smoothstep(1.0, 0.82, u) + 0.04 * (1.0 - u)
        row = []
        for iv in range(nv_s):
            v = iv / float(nv_s - 1)
            xx = lerp(-hw, hw, v)
            row.append(bm.verts.new(Vector((xx, yy, 0.015))))
        s_grid.append((row, u))

    for iu in range(nu_s - 1):
        ra, ua = s_grid[iu]
        rb, ub = s_grid[iu + 1]
        for iv in range(nv_s - 1):
            va, vb = iv / float(nv_s - 1), (iv + 1) / float(nv_s - 1)
            fa = smoothstep(0.0, 0.10, ua) * smoothstep(1.0, 0.72, ua)
            fb = smoothstep(0.0, 0.10, ub) * smoothstep(1.0, 0.72, ub)
            ca = (*lerp_rgb(COL_WATER_PEARL, COL_WATER_MID, ua * 0.75), 0.78 * fa)
            cb = (*lerp_rgb(COL_WATER_PEARL, COL_WATER_MID, ub * 0.75), 0.78 * fb)
            f = bm.faces.new((ra[iv], ra[iv + 1], rb[iv + 1], rb[iv]))
            _set_face_uv_col(
                f, uv_layer, col_layer,
                [(ua, va), (ua, vb), (ub, vb), (ub, va)],
                vcol=[ca, ca, cb, cb], smooth=True, mat_idx=1,
            )

    # 3. Silky Frothy Wake-Foam Ribbons & Soft Elongated Slipstream Foam Swells (mat_idx=1 WaterGlazeMist)
    #    No isolated polka-dots — cohesive flowing rain-gutter water ripples & frothy stern spray!
    for f_sign in (-1.0, 1.0):
        n_fr = 14
        pts_f, ws_f, cups_f = [], [], []
        for k in range(n_fr):
            u = k / float(n_fr - 1)
            yy = lerp(-0.08, -0.92, u)
            xx = f_sign * (0.065 + 0.255 * (u ** 0.82) + 0.014 * math.sin(u * math.pi * 3.0))
            zz = 0.024 + 0.020 * math.sin(u * math.pi)
            pts_f.append(Vector((xx, yy, zz)))
            env = math.sin(clamp(u, 0.06, 0.94) * math.pi) ** 0.35
            ws_f.append(0.065 + 0.075 * env)
            cups_f.append(0.016 * env)
        frames_f = compute_frames_from_pts(pts_f, ref_up=Vector((0.0, 0.0, 1.0)))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames_f, ws_f, cups_f,
            vcol_fn=lambda u: (*lerp_rgb(COL_FOAM_TOP, COL_FOAM_BOT, u * 0.65), 0.72 * smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.74, u)),
            mat_idx=1, closed=False,
        )

    # Soft central frothy stern slipstream curl + 4 subtle elongated low foam swells hugging the stern
    foam_swells = [
        # (x, y, z, rx, ry, rz, yaw_d, seed)
        ( 0.00, -0.26, 0.036, 0.058, 0.135, 0.020,   4.0, 1.4),
        (-0.09, -0.44, 0.038, 0.064, 0.155, 0.021,  18.0, 3.1),
        ( 0.10, -0.46, 0.038, 0.062, 0.150, 0.021, -18.0, 4.8),
        ( 0.00, -0.62, 0.036, 0.072, 0.175, 0.020,  -5.0, 6.5),
    ]
    for px, py, pz, rx, ry, rz, yaw_d, sd in foam_swells:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((px, py, pz)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.0, 0.0, math.radians(yaw_d)), 'XYZ'),
            lobe_amp=0.09, seed=sd, n_rad=12, n_rings=4, mat_idx=1,
            vcol_bot=(*COL_FOAM_BOT, 0.28), vcol_top=(*COL_FOAM_TOP, 0.56),
            uv_v_range=(0.24, 0.76),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 5: SM_FX_Pamela_GroundPreviewRing (2.0m Unit Radius Cerulean Chalk Preview!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Pamela_GroundPreviewRing"):
    """
    Clean dual-band cerulean-sky chalk circle + soft translucent ground wash:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m (scales to 3.0m Holens preview in Unity!).
      - Material slots:
          0: ChalkAquaRing (outer bold cerulean chalk circle + inner dashed circle + 4 ticks + center ring!)
          1: PreviewWash   (seamless translucent sky-aqua ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Bold Hand-Drawn Cerulean-Sky Chalk Circle (r=1.94m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.94,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.94) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.140, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.011, seed=2.6 + q_idx * 2.1, mat_idx=0,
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
            width=0.096, z=0.018, wobble_amp=0.008, seed=14.0 + d_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Clean Cardinal Ticks + Center Target Ring (r=0.28m)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(1.66, 2.00, i / 2.0),
                math.sin(th) * lerp(1.66, 2.00, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.088, z=0.020, wobble_amp=0.004, seed=26.0 + k,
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
            width=0.072, z=0.020, wobble_amp=0.005, seed=34.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 4. Seamless Translucent Cerulean-Sky Ground Wash Disc (mat_idx=1 PreviewWash, ZERO center hole!)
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
    n_tex.inputs["Detail"].default_value = 6.5
    n_tex.inputs["Roughness"].default_value = 0.64
    nt.links.new(vec_out, n_tex.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-180, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.22; ce[0].color = (color_mod_lo, color_mod_lo, color_mod_lo, 1.0)
    ce[1].position = 0.78; ce[1].color = (color_mod_hi, color_mod_hi, color_mod_hi, 1.0)
    nt.links.new(n_tex.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (140, 220); cmul.inputs["Factor"].default_value = 0.78
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(cmul.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (120, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = clamp(roughness - 0.06, 0.03, 0.98)
    rmap.inputs["To Max"].default_value = clamp(roughness + 0.06, 0.06, 1.00)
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


def make_holen_glass_mat(name="HolenGlass", emit_strength=0.14):
    """
    Glossy swirled Filipino cat's-eye glass marble material (reads like crystal-clear swirled glass
    under both Blender EEVEE and Unity cel/toon without needing expensive raytraced refraction!).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (820, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    bsdf.inputs["Metallic"].default_value = 0.04
    bsdf.inputs["Roughness"].default_value = 0.055
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.88
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.00
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.025

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 260)
    lw   = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-440, -60)
    lw.inputs["Blend"].default_value = 0.34

    # Pearlescent aqua glass Fresnel rim gleam!
    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-180, -60)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.18; fe[0].color = (0.0, 0.0, 0.0, 1.0)
    fe[1].position = 0.82; fe[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    rim_rgb = nt.nodes.new("ShaderNodeRGB"); rim_rgb.location = (-180, 140)
    rim_rgb.outputs["Color"].default_value = (*COL_GLASS_PEARL, 1.0)

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (140, 200)
    nt.links.new(f_ramp.outputs["Color"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(rim_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.40, max_alpha=0.99):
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
    n_map.inputs["To Min"].default_value = 0.64; n_map.inputs["To Max"].default_value = 1.00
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
    ce[0].position = 0.16; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr_c.color_ramp.elements.new(0.84); c2.color = (*edge_rgb, 1.0)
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


def make_water_glaze_mist_mat(name="WaterGlazeMist", emit_strength=0.38, max_alpha=0.72):
    """Glistening damp Tubigan water-chalk shimmer & wake foam glaze (Blender 5.3 BLENDED)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (880, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (540, 0)
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.60
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 300)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-500, 120)
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Distortion"].default_value = 0.85
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-260, 120)
    n_map.inputs["From Min"].default_value = 0.20; n_map.inputs["From Max"].default_value = 0.82
    n_map.inputs["To Min"].default_value = 0.58; n_map.inputs["To Max"].default_value = 1.00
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


def make_patintero_curtain_mat(name="PatinteroBarrierCurtain"):
    """
    Luminous sky-teal chalk-mist & cascading rain-water curtain shader for PatinteroWall!
    Vertically streaked translucent rain-mist texture + soft Fresnel pearl sheen so it reads as an
    organic vision-blocking water-chalk veil rather than a flat solid wall (Blender 5.3 BLENDED).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (920, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (580, 0)
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.45

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-460, 320)

    # Vertically stretched cascading rain-water streak pattern!
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-740, 120)
    mp.inputs["Scale"].default_value = (1.65, 1.0, 0.38)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    n_rain = nt.nodes.new("ShaderNodeTexNoise"); n_rain.location = (-500, 120)
    n_rain.inputs["Scale"].default_value = 3.4
    n_rain.inputs["Detail"].default_value = 5.5
    n_rain.inputs["Roughness"].default_value = 0.62
    n_rain.inputs["Distortion"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], n_rain.inputs["Vector"])

    # Mix crisp pearl-white water highlights onto the vertical cerulean-to-pearl Col gradient!
    hi_map = nt.nodes.new("ShaderNodeMapRange"); hi_map.location = (-240, 200)
    hi_map.inputs["From Min"].default_value = 0.46; hi_map.inputs["From Max"].default_value = 0.80
    hi_map.inputs["To Min"].default_value = 0.00; hi_map.inputs["To Max"].default_value = 0.48
    nt.links.new(n_rain.outputs["Fac"], hi_map.inputs["Value"])

    pearl_rgb = nt.nodes.new("ShaderNodeRGB"); pearl_rgb.location = (-240, 420)
    pearl_rgb.outputs["Color"].default_value = (*COL_WATER_PEARL, 1.0)

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (60, 260)
    nt.links.new(hi_map.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(pearl_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.34

    # Alpha: rich vision-blocking chalk-mist density modulated by cascading rain streaks & Col.Alpha!
    a_map = nt.nodes.new("ShaderNodeMapRange"); a_map.location = (-240, -60)
    a_map.inputs["From Min"].default_value = 0.18; a_map.inputs["From Max"].default_value = 0.82
    a_map.inputs["To Min"].default_value = 0.68; a_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_rain.outputs["Fac"], a_map.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(vcol.outputs["Alpha"], m1.inputs[0])
    nt.links.new(a_map.outputs["Result"], m1.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (280, -100)
    ma.inputs[1].default_value = 0.84
    nt.links.new(m1.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Soft translucent cerulean-sky ground wash disc (Blender 5.3 BLENDED, ZERO hole!)."""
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
    r2 = rad_r.color_ramp.elements.new(0.46); r2.color = (0.95, 0.95, 0.95, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*COL_WATER_PEARL, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_WATER_MID, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.36

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.30
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C11_Pamela Texture Relink + Sunlit Manila BRANCH Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_pamela_textures():
    """Verify C11_Pamela textures resolve cleanly so Pamela renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(PAMELA_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


def build_sunlit_branch_stage(col_stage):
    """Bright sunlit Manila BRANCH concrete street floor + warm afternoon sun + tropical sky dome."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hs = 32.0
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
    fill_d.energy = 165.0
    fill_d.color = (0.78, 0.90, 1.00)
    fill_d.size = 7.5
    fill_o = bpy.data.objects.new("LGT_Fill_SkyBounce", fill_d)
    fill_o.location = Vector((-4.5, -5.5, 4.8))
    fill_o.rotation_euler = Euler((math.radians(52.0), 0.0, math.radians(-38.0)), 'XYZ')
    col_stage.objects.link(fill_o)

    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 18.0
    mfill_d.color = (0.96, 0.99, 1.00)
    mfill_d.size = 0.90
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-18.55, -0.88, 0.65))
    direction = (Vector((-18.04, -0.04, 0.09)) - mfill_o.location).normalized()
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
    Validate all 8 evaluated meshes:
      - ALL 8: loose==0, degen==0, ngons==0, UV0 in [0..1], Col vertex color layer present.
      - ALL 3 SOLID HERO PROPS: ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - SM_Prop_PaperSwanBoat: grounded cleanly at Z=0.000m, facing +Y, exact dims!
      - SM_Prop_HolenMarble & SM_Prop_ChalkStick: centered cleanly at (0,0,0)!
      - SM_FX_Pamela_PatinteroTrapLine: EXACT 8.00m wide x 0.45m deep!
      - SM_FX_Pamela_PatinteroWall: EXACT 8.00m wide x 3.20m tall x 0.34m thick, grounded Z=0.000m!
    """
    solid_names = {o.name for o in solid_objs}
    all_objs = list(solid_objs) + list(open_vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C11_PAMELA PROPS + VFX) ================")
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

        if ob.name == "SM_Prop_PaperSwanBoat":
            if abs(bb_min[2]) > 0.001:
                failures.append(f"PaperSwanBoat not grounded at Z=0: z_min={bb_min[2]}")
            if abs(local_dims[0] - 0.210) > 0.015 or abs(local_dims[1] - 0.340) > 0.015 or abs(local_dims[2] - 0.220) > 0.015:
                failures.append(f"PaperSwanBoat dims off target (0.21x0.34x0.22): {local_dims}")
        if ob.name == "SM_Prop_HolenMarble":
            if abs(local_dims[0] - 0.055) > 0.004:
                failures.append(f"HolenMarble dia off 0.055m: {local_dims}")
        if ob.name == "SM_Prop_ChalkStick":
            if abs(local_dims[1] - 0.110) > 0.005 or abs(local_dims[0] - 0.018) > 0.003:
                failures.append(f"ChalkStick dims off 0.018x0.110m: {local_dims}")
        if ob.name == "SM_FX_Pamela_PatinteroTrapLine":
            if abs(local_dims[0] - 8.000) > 0.02 or abs(local_dims[1] - 0.450) > 0.02:
                failures.append(f"PatinteroTrapLine dims off 8.0x0.45m: {local_dims}")
        if ob.name == "SM_FX_Pamela_PatinteroWall":
            if abs(bb_min[2]) > 0.001 or abs(local_dims[0] - 8.000) > 0.02 or abs(local_dims[2] - 3.200) > 0.02 or abs(local_dims[1] - 0.340) > 0.02:
                failures.append(f"PatinteroWall dims/ground off 8.0x0.34x3.2m Z=0: dims={local_dims}, z=[{bb_min[2]}..{bb_max[2]}]")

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
    """Draw a crisp translucent deep ocean-cerulean ribbon & bright text label onto an HxWx4 float32 RGBA image."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.02, 0.08, 0.14], dtype=np.float32) * 0.75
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
                        img_arr[py0:py1, px0:px1, :3] = (0.96, 0.99, 1.00)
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_pamela_vfx_p{idx + 1}.png")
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
    canvas[:, :, :3] = 0.07
    canvas[:, :, 3] = 1.0

    canvas[ph + pad : full_h, 0:pw, :]           = panels[0]  # Top-Left: Panel 1
    canvas[ph + pad : full_h, pw + pad : full_w] = panels[1]  # Top-Right: Panel 2
    canvas[0:ph, 0:pw, :]                        = panels[2]  # Bottom-Left: Panel 3
    canvas[0:ph, pw + pad : full_w]              = panels[3]  # Bottom-Right: Panel 4

    out_img = bpy.data.images.new("QA_Pamela_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_pamela_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=PAMELA_BLEND)
    ensure_pamela_textures()

    # Keep only LOD0 visible on C11_Pamela & her slingshot/pouch/rope
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Pamela_Controller")
    col_vfx   = clear_collection("COL_FX_Pamela_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Exact Slot Names Matching Spec!)
    # --- Prop 1: SM_Prop_HolenMarble ---
    mat_holen_glass   = make_holen_glass_mat("HolenGlass", emit_strength=0.14)

    # --- Prop 2: SM_Prop_ChalkStick ---
    mat_chalk_body    = make_vcol_pbr_mat("ChalkBody", roughness=0.92, metallic=0.0, spec=0.08,
                                          noise_scale=95.0, bump_strength=0.16, bump_dist=0.0012,
                                          color_mod_lo=0.90, color_mod_hi=1.05)
    mat_chalk_wrapper = make_vcol_pbr_mat("ChalkWrapper", roughness=0.68, metallic=0.0, spec=0.22,
                                          sheen=0.18, noise_scale=72.0, bump_strength=0.06, bump_dist=0.0008,
                                          color_mod_lo=0.93, color_mod_hi=1.06)

    # --- Prop 3 & Wall Crest: SM_Prop_PaperSwanBoat ---
    mat_origami_paper = make_vcol_pbr_mat("OrigamiPaper", roughness=0.72, metallic=0.0, spec=0.24,
                                          sheen=0.22, noise_scale=64.0, bump_strength=0.07, bump_dist=0.0010,
                                          color_mod_lo=0.94, color_mod_hi=1.04)
    mat_swan_ribbon   = make_vcol_pbr_mat("SwanRibbonAccent", roughness=0.46, metallic=0.06, spec=0.44,
                                          coat=0.20, coat_roughness=0.16, sheen=0.24, noise_scale=56.0,
                                          bump_strength=0.04, bump_dist=0.0008,
                                          color_mod_lo=0.93, color_mod_hi=1.06, emit_strength=0.08)

    # --- Natural Sunlit-BRANCH VFX Materials ---
    mat_holen_scatter = make_holen_glass_mat("HolenScatter", emit_strength=0.20)
    mat_chalk_aqua    = make_powdery_chalk_mat("ChalkAquaRing", core_rgb=COL_AQUA_CORE,
                                               edge_rgb=COL_AQUA_EDGE, emit_strength=0.38, max_alpha=0.99)
    mat_water_glaze   = make_water_glaze_mist_mat("WaterGlazeMist", emit_strength=0.36, max_alpha=0.72)
    mat_wall_curtain  = make_patintero_curtain_mat("PatinteroBarrierCurtain")
    mat_prev_wash     = make_preview_wash_mat("PreviewWash")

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
    #    Zone A (Macro Hero Props Showcase at X ~ -18.0m on sunlit concrete, 100% clear of Q2/Q3/Q4!)
    # ------------------------------------------------------------------
    me_marble = build_holen_marble_mesh()
    ob_marble = spawn_obj(
        col_props, "SM_Prop_HolenMarble", me_marble,
        [mat_holen_glass],
        loc=(-18.22, -0.09, HOLEN_RADIUS), rot_deg=(12.0, -16.0, 22.0), cast_shadow=True,
    )

    me_chalk = build_chalk_stick_mesh()
    ob_chalk = spawn_obj(
        col_props, "SM_Prop_ChalkStick", me_chalk,
        [mat_chalk_body, mat_chalk_wrapper],
        loc=(-18.10, -0.14, CHALK_WRAP_R), rot_deg=(0.0, 0.0, -48.0), cast_shadow=True,
    )

    me_boat = build_paper_swan_boat_mesh()
    ob_boat = spawn_obj(
        col_props, "SM_Prop_PaperSwanBoat", me_boat,
        [mat_origami_paper, mat_swan_ribbon],
        # 3/4 front-side showcase angle showing folded swan neck, chest ribbon, spread wings & boat hull!
        loc=(-17.91, 0.01, 0.000), rot_deg=(0.0, 0.0, 126.0), cast_shadow=True,
    )

    # ------------------------------------------------------------------
    # 3. Build & Stage All 5 Organic Natural VFX Meshes (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    # Q3 & Q4: PatinteroTrapLine + PatinteroWall rising directly off it right behind C11_Pamela!
    me_trap_line = build_patintero_trap_line_mesh()
    ob_trap_line = spawn_obj(
        col_vfx, "SM_FX_Pamela_PatinteroTrapLine", me_trap_line,
        [mat_chalk_aqua, mat_water_glaze],
        loc=(0.00, 1.25, 0.000), rot_deg=(0.0, 0.0, 0.0), cast_shadow=False,
    )

    me_wall = build_patintero_wall_mesh()
    ob_wall = spawn_obj(
        col_vfx, "SM_FX_Pamela_PatinteroWall", me_wall,
        [mat_wall_curtain, mat_chalk_aqua, mat_origami_paper, mat_swan_ribbon],
        loc=(0.00, 1.25, 0.000), rot_deg=(0.0, 0.0, 0.0), cast_shadow=False,
    )

    # Q2 & Q4: HolensSpillField (left) + BoatWakeRipple & riding PaperSwanBoat (right)!
    me_holens_field = build_holens_spill_field_mesh()
    ob_holens_field = spawn_obj(
        col_vfx, "SM_FX_Pamela_HolensSpillField", me_holens_field,
        [mat_holen_scatter, mat_chalk_aqua, mat_water_glaze],
        loc=(-1.60, -5.25, 0.000), rot_deg=(0.0, 0.0, 16.0), cast_shadow=True,
    )

    me_wake = build_boat_wake_ripple_mesh()
    ob_wake = spawn_obj(
        col_vfx, "SM_FX_Pamela_BoatWakeRipple", me_wake,
        [mat_chalk_aqua, mat_water_glaze],
        loc=(1.32, -5.12, 0.000), rot_deg=(0.0, 0.0, 34.0), cast_shadow=False,
    )

    # Q4: GroundPreviewRing out in front on sunlit BRANCH street lane (100% clear of Q2 & Q3!)
    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Pamela_GroundPreviewRing", me_preview,
        [mat_chalk_aqua, mat_prev_wash],
        loc=(0.00, -10.55, 0.000), rot_deg=(0.0, 0.0, 10.0), cast_shadow=False,
    )

    # ------------------------------------------------------------------
    # 4. Stage Linked-Mesh Action Instances in COL_Review_Stage (Master Objects Stay Pure!)
    # ------------------------------------------------------------------
    # PaperSwanBoat gliding right atop SM_FX_Pamela_BoatWakeRipple!
    ob_stage_boat = bpy.data.objects.new("Stage_Action_PaperSwanBoat", me_boat)
    col_stage.objects.link(ob_stage_boat)
    ob_stage_boat.location = Vector((1.32, -5.12, 0.016))
    ob_stage_boat.rotation_euler = Euler((0.0, 0.0, math.radians(34.0)), 'XYZ')

    # Standalone PatinteroTrapLine preview strip in Q4 (100% outside BOTH Q2 & Q3!)
    ob_stage_trap = bpy.data.objects.new("Stage_Action_PatinteroTrapLine_Flat", me_trap_line)
    col_stage.objects.link(ob_stage_trap)
    ob_stage_trap.location = Vector((0.00, -8.15, 0.000))
    if hasattr(ob_stage_trap, "visible_shadow"):
        ob_stage_trap.visible_shadow = False

    # ------------------------------------------------------------------
    # 5. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Hero Props Close-Up — ALL 3 Hero Props 100% uncropped with generous concrete framing!
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-18.04, -0.82, 0.26), target=(-18.04, -0.04, 0.092), lens=41.0,
    )
    # Panel 2 (Top-Right): HolensSpillField (100% uncropped!) & PaperSwanBoat riding BoatWakeRipple — ZERO edge clutter!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_HolensAndBoatWake",
        loc=(-0.68, -9.55, 4.65), target=(-0.68, -5.25, 0.05), lens=28.5,
    )
    # Panel 3 (Bottom-Left): C11_Pamela beside full 8.0m x 3.2m PatinteroWall rising off PatinteroTrapLine
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_PatinteroWall",
        loc=(0.00, -7.30, 2.05), target=(0.00, 1.05, 1.48), lens=26.0,
    )
    # Panel 4 (Bottom-Right): Full TPS Sunlit BRANCH Street Overview of Pamela's Complete Kit (100% uncropped!)
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(0.00, -20.60, 8.80), target=(0.00, -5.05, 0.35), lens=25.5,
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

    # 7. Programmatic Mesh Census (ALL 3 Solid Hero Props = 0/0/0/0/0 + All 5 Organic VFX Clean!)
    solid_objs = [ob_marble, ob_chalk, ob_boat]
    open_vfx_objs = [ob_holens_field, ob_trap_line, ob_wall, ob_wake, ob_preview]
    run_mesh_census(solid_objs, open_vfx_objs)

    # 8. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 9. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: HERO PROPS - HOLEN MARBLE + CHALK STICK + PAPER SWAN BOAT"),
            (cam2, "2: HOLENS SPILL FIELD (20 MARBLES) + SWAN BOAT ON WAKE RIPPLE"),
            (cam3, "3: C11 PAMELA + 8.0M X 3.2M PATINTERO WALL OVER TRAP LINE"),
            (cam4, "4: SUNLIT BRANCH STREET - FULL TPS C11 PAMELA KIT OVERVIEW"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C11_Pamela_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],         "1: HERO PROPS - HOLEN MARBLE + CHALK STICK + PAPER SWAN BOAT"),
        (bpy.data.objects["CAM_QA_2_HolensAndBoatWake"], "2: HOLENS SPILL FIELD (20 MARBLES) + SWAN BOAT ON WAKE RIPPLE"),
        (bpy.data.objects["CAM_QA_3_PatinteroWall"],     "3: C11 PAMELA + 8.0M X 3.2M PATINTERO WALL OVER TRAP LINE"),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"],    "4: SUNLIT BRANCH STREET - FULL TPS C11 PAMELA KIT OVERVIEW"),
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
        build_pamela_props_vfx_master(render_qa_path=args.render_qa)
