"""
C07_Kikay (Seeker — Pogs / Eroplanong Papel / Chinese Garter)
Authentic Filipino Props & Natural Street-Game VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Playful Filipino Street Craft, ZERO Sharp Spikes, ZERO AI Slop!

Builds 4 Watertight Authentic Filipino Hero Props (nonmanifold=0, flipped=0, loose=0, degen=0,
selfhit=0, ngons=0, clean UV0 [0..1], Col vertex colors) + 4 Organic Zero-Sharp-Spike Natural VFX
Meshes (loose=0, degen=0, ngons=0, clean UV0 [0..1], Col vertex colors) staged alongside C07_Kikay
on sunlit Manila BRANCH concrete:

Hero Props (Watertight Manifold — 0/0/0/0/0 Mesh Census!):
  1. SM_Prop_HoloPog (~0.075m dia x ~0.008m thick, centered at (0,0,0)):
     Authentic 90s Filipino rare holographic pog disc — crisp beveled laminated cardboard coin rim
     (PogCardboardEdge), iridescent rainbow-foil metallic top & bottom faces (PogHoloFoil) with
     prismatic pastel-cyan/magenta/gold radial vertex-color sheen (Col), and raised relief cute
     5-point star + concentric ring bezels + sparkle dots embossed onto both faces (PogEmblemGold).
  2. SM_Prop_KikayPaperPlane (~0.28m L along +Y x ~0.21m wingspan along X x ~0.068m H, centered (0,0,0)):
     Crafty Filipino school-pad Eroplanong Papel customized by Kikay — watertight thickened folded
     paper dart (PaperPadSheet) with crisp light-blue ruled notebook lines & rose-pink margin encoded
     in Col vertex colors, realistic V-grip center keel & upturned wingtips, PLUS a cute sculpted
     craft ribbon bow (RibbonMagenta, RibbonGold) perched near the tail spine AND two flowing S-curved
     curling ribbon streamers (RibbonMagenta, RibbonGold) with >=2mm clearance (zero self-hits!).
  3. SM_Prop_ChineseGarterLink (EXACT 1.000m unit length along X [-0.5, +0.5], ~0.036m thick, (0,0,0)):
     Authentic Filipino homemade knotted rainbow rubber-band chain — rhythmic sequence of 12
     alternating interlocking pinched figure-8 rubber-band loops & snug waist pinch-knots (zero
     self-intersections!) vertex-colored (Col) in joyful Filipino rubber-band colors (strawberry pink,
     sunshine yellow, coral red, mint green, sky cyan, lavender) on GarterRubberChain.
  4. SM_Prop_GarterPeg (~0.095m dia x ~0.110m H, grounded cleanly at Z=0.000m):
     Cute street-craft anchor peg holding each end of Kikay's Chinese Garter — brightly painted
     flared wooden clothespin/chalk-peg base & twin jaws (PegWood) wrapped in pastel-pink craft
     masking tape (PegTapePink) with a decorative satin ribbon bow (RibbonMagenta) and chunky brass
     hook eyelet ring (PegRingGold) clamped cleanly at the crest.

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp spikes/jagged triangles!):
  5. SM_FX_Kikay_PogFlashBurst (1.5m unit radius centered at (0,0,0)):
     Sun-caught holographic lens-glint flash — smooth soft-feathered luminous pearl-white/gold core
     mist sphere (FlashCoreMist), two tilted intersecting translucent rainbow-prism refraction rings
     (PrismHaloRing) with soft pastel cyan-magenta-gold Col vertex colors, and 12 soft rounded
     hovering bokeh-sparkle discs (SoftSparkleDiscs) — ZERO sharp spikes!
  6. SM_FX_Kikay_PlaneScoutWave (2.0m unit radius grounded at Z=0.02m -> 8.0m pulse in Unity):
     Graceful "gossip-wave" scan shimmer — concentric soft hand-drawn rose-gold/magenta chalk
     sound-ripple arcs (ChalkRoseRing) + soft translucent breezy ribbon-trail mist (GossipMistBand)
     reading vividly against sunlit BRANCH concrete.
  7. SM_FX_Kikay_GarterSnapRing (1.2m radius grounded at Z=0.02m — wraps tripped target's ankles):
     Coiled colorful elastic rubber-band tangle loops (GarterRubberChain, rainbow Col) + soft pastel
     chalk tangle-swirl ring (ChalkRoseRing) + 10 tiny floating street-dust puff clouds (SoftDustPuff).
  8. SM_FX_Kikay_GroundPreviewRing (2.0m unit radius grounded at Z=0.015m):
     Clean dual-band rose-gold/magenta hand-drawn chalk circle (ChalkRoseRing) + seamless translucent
     sunlit rose-champagne ground wash disc (PreviewWash, zero center hole) for live Pog Flash &
     Paper Plane scan previews.

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_kikay_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend (Metal GPU):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_kikay_props_vfx.py -- --render-only --render-qa /path/to/kikay_vfx_qa.png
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
KIKAY_DIR = os.path.join(BASE_DIR, "final characters", "C07_Kikay")
KIKAY_BLEND = os.path.join(KIKAY_DIR, "C07_Kikay.blend")
KIKAY_TEX_DIR = os.path.join(KIKAY_DIR, "Textures")
OUT_BLEND = os.path.join(KIKAY_DIR, "C07_Kikay_Props_VFX_Master.blend")

# Hero Prop 1: SM_Prop_HoloPog (~0.075m dia x ~0.008m thick, centered at (0,0,0))
POG_RADIUS       = 37.5 * MM    # 0.075m diameter
POG_HALF_H_CORE  =  3.3 * MM    # 6.6mm beveled cardboard disc core
POG_EMBLEM_GAP   =  0.14 * MM   # 0.14mm clean clearance (>14x BVH eps) -> zero selfhit, visually flush
POG_EMBLEM_TOP   =  4.10 * MM   # Total thickness = 8.2mm (~0.008m)

# Hero Prop 2: SM_Prop_KikayPaperPlane (~0.28m L x ~0.21m W x ~0.068m H, centered near (0,0,0))
PLANE_Y_NOSE     =  140.0 * MM
PLANE_Y_TAIL     =  -98.0 * MM  # Paper dart body 238mm + curling ribbon streamers to -142mm -> 282mm total!
PLANE_HALF_SPAN  =  105.0 * MM  # 0.210m wingspan along X [-0.105, +0.105]
PLANE_KEEL_Z     =  -32.5 * MM  # Bottom grip keel
PLANE_SHEET_HT   =    1.05 * MM # 2.1mm readable stylized folded paper thickness

# Hero Prop 3: SM_Prop_ChineseGarterLink (EXACT 1.000m X [-0.5, +0.5], ~0.036m thick, (0,0,0))
GARTER_LEN       = 1.0000       # Exact 1.0000m unit segment
GARTER_N_LINKS   = 12           # 12 rhythmic alternating looped rubber-band knots
GARTER_PITCH     = 0.08060      # 11 * 0.08060 = 0.88660m
GARTER_R_TUBE    = 4.6 * MM     # 9.2mm plump rubber strand diameter
GARTER_L_CENTER  = 52.10 * MM   # L_c + r_tube = 56.70mm -> 0.88660 + 2*0.05670 = 1.00000m EXACT!
GARTER_R_WIDE    = 13.4 * MM    # R_w + r_tube = 18.0mm -> 0.0360m exact outer thickness!
GARTER_R_WAIST   =  6.4 * MM    # Pinched figure-8 rubber-band waist (3.6mm gap between inner rails!)

# Hero Prop 4: SM_Prop_GarterPeg (~0.095m dia x ~0.110m H, grounded at Z=0.000m)
PEG_BASE_RAD     = 45.5 * MM    # ~0.091m wooden base + ribbon bow ~0.095m total diameter
PEG_HEIGHT       = 110.0 * MM   # Exact 0.110m total height including brass eyelet ring
PEG_EYELET_Z     = 98.7 * MM    # Eyelet ring center Z (R_maj=8.5mm + r_min=2.8mm -> Z_top=110.0mm!)

# VFX Dimension Baselines (Metres)
FLASH_UNIT_R     = 1.500        # 1.5m unit radius for PogFlashBurst
SCOUT_UNIT_R     = 2.000        # 2.0m unit radius for PlaneScoutWave (8.0m in Unity)
SNAP_UNIT_R      = 1.200        # 1.2m radius for GarterSnapRing
PREVIEW_UNIT_R   = 2.000        # 2.0m unit radius for GroundPreviewRing

# Kikay Signature Linear-RGB Palette (calibrated for Blender 5.3 AgX on sunlit Manila concrete!)
# Harmonized with C07_Kikay's bubblegum-pink sweater, crimson-magenta bows & warm playful personality
COL_POG_CARDBOARD  = (0.640, 0.450, 0.255)  # Warm 90s tan laminated cardboard pog edge
COL_POG_CB_DARK    = (0.470, 0.315, 0.165)  # Pressed cardboard ply lamination dark line
COL_POG_GOLD       = (0.985, 0.720, 0.145)  # Gleaming embossed holographic pog gold emblem
COL_POG_GOLD_HI    = (1.000, 0.890, 0.460)  # Bright specular crest gold highlight

COL_HOLO_CYAN      = (0.200, 0.890, 0.960)  # Prismatic pastel aqua-cyan foil
COL_HOLO_MAGENTA   = (0.960, 0.220, 0.660)  # Prismatic pastel rose-magenta foil
COL_HOLO_GOLD      = (0.995, 0.780, 0.180)  # Prismatic warm champagne-gold foil
COL_HOLO_LILAC     = (0.620, 0.340, 0.980)  # Prismatic pastel lavender foil
COL_HOLO_MINT      = (0.280, 0.940, 0.640)  # Prismatic pastel seafoam-mint foil

COL_PAPER_WHITE    = (0.965, 0.958, 0.938)  # Crisp Filipino grade-school pad paper
COL_PAPER_CREASE   = (0.875, 0.862, 0.835)  # Subtle folded inner valley crease shade
COL_PAPER_BLUE     = (0.320, 0.600, 0.920)  # Authentic light-blue ruled notebook lines
COL_PAPER_MARGIN   = (0.920, 0.280, 0.460)  # Iconic pink/rose notebook margin line

COL_RIBBON_MAGENTA = (0.720, 0.022, 0.210)  # Kikay's rich berry-crimson satin ribbon (matches her sweater bows!)
COL_RIBBON_PINK_HI = (0.940, 0.145, 0.420)  # Lush satin berry-rose sheen highlight on ribbon folds
COL_RIBBON_GOLD    = (0.940, 0.560, 0.045)  # Warm golden-champagne satin streamer ribbon
COL_RIBBON_GOLD_HI = (1.000, 0.800, 0.240)  # Satin gold crest sheen

# Joyful 6-color alternating Filipino Chinese Garter rubber-band palette (AgX-calibrated rich saturation!)
GARTER_RAINBOW = [
    (0.880, 0.060, 0.340),  # Strawberry Pink
    (0.985, 0.620, 0.015),  # Sunshine Yellow
    (0.860, 0.045, 0.040),  # Coral Red
    (0.035, 0.640, 0.260),  # Mint Green
    (0.025, 0.440, 0.920),  # Sky Cyan
    (0.460, 0.105, 0.880),  # Playful Lavender
]

COL_PEG_WOOD_LIGHT = (0.760, 0.490, 0.250)  # Warm sunlit honey-birch craft wood (strong contrast vs pink tape!)
COL_PEG_WOOD_PAINT = (0.975, 0.740, 0.700)  # Soft pastel peach-cream painted wood foot
COL_PEG_WOOD_TRIM  = (0.820, 0.110, 0.340)  # Painted berry-rose accent rim on wooden peg base
COL_TAPE_PINK      = (0.960, 0.420, 0.640)  # Cute pastel bubblegum-pink masking tape
COL_TAPE_STRIPE    = (0.995, 0.840, 0.900)  # Soft cream-blush craft masking tape stripe
COL_BRASS_GOLD     = (0.920, 0.600, 0.085)  # Warm polished brass eyelet ring

# Natural Sunlit-BRANCH VFX Palette (vivid rose-gold / magenta / pastel prism readable in midday sun!)
COL_FLASH_PEARL    = (1.000, 0.975, 0.930)  # Luminous sunlit pearl-white core mist
COL_FLASH_GOLD     = (1.000, 0.760, 0.240)  # Warm champagne-gold flare outer halo
COL_CHALK_MAGENTA  = (0.780, 0.035, 0.320)  # Rich vivid rose-magenta Manila street chalk (tisa)
COL_CHALK_ROSEGOLD = (0.980, 0.260, 0.460)  # Luminous rose-gold chalk core highlight
COL_CHALK_BLUSH    = (0.995, 0.620, 0.720)  # Soft sunlit pink-cream chalk dust edge
COL_GOSSIP_PEACH   = (0.960, 0.340, 0.540)  # Breezy sunlit rose-peach gossip mist
COL_GOSSIP_GOLD    = (1.000, 0.740, 0.280)  # Sunlit champagne-gold breeze highlight
COL_PUFF_ROSE      = (0.920, 0.620, 0.660)  # Warm pastel rose-tan street dust underside
COL_PUFF_CREAM     = (0.995, 0.910, 0.860)  # Luminous sunlit blush-cream puff crown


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


def sample_rainbow_prism(t):
    """Smooth cyclic pastel-prism rainbow color for holographic foil & refraction rings."""
    stops = [COL_HOLO_CYAN, COL_HOLO_MAGENTA, COL_HOLO_GOLD, COL_HOLO_MINT, COL_HOLO_LILAC]
    u = (t % 1.0) * len(stops)
    i0 = int(math.floor(u)) % len(stops)
    i1 = (i0 + 1) % len(stops)
    frac = u - math.floor(u)
    return lerp_rgb(stops[i0], stops[i1], frac)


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
        up_hint = Vector((1.0, 0.0, 0.0))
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


def add_closed_elliptical_tube(bm, uv_layer, col_layer, pts, rx_list, ry_list, n_sides=8,
                               mat_idx=0, vcol_fn=None, cap_scale=0.55,
                               ref_up=Vector((0.0, 0.0, 1.0)), roll_rad_fn=None, smooth=True):
    """
    Build a 100% watertight smooth closed elliptical tube (or thickened craft ribbon!) along 3D curve `pts`
    with per-station (rx, ry) cross-section radii and softly rounded dome caps (ZERO sharp cones!).
    """
    frames = compute_frames_from_pts(pts, ref_up=ref_up, roll_rad_fn=roll_rad_fn, closed=False)
    rings = []
    for (pos, sd, nm, u), rx, ry in zip(frames, rx_list, ry_list):
        ring = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            pt = pos + sd * (math.cos(th) * rx) + nm * (math.sin(th) * ry)
            ring.append(bm.verts.new(pt))
        rings.append((ring, u))

    # Start dome cap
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

    # Side quad bands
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

    # End dome cap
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
    """
    Build a 100% watertight genus-1 closed tubular loop along cyclic 3D curve `pts`
    with twist-free planar or parallel-transport cross-section frames (ZERO n-gons, ZERO seams!).
    """
    n = len(pts)
    # Use consistent ref_up projection so closed planar loops have ZERO closure twist!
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


def add_uv_sphere(bm, uv_layer, col_layer, center, radii, rot_mat=None,
                  n_lon=12, n_lat=6, mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None):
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


def add_beveled_box(bm, uv_layer, col_layer, center, half_extents, rot_mat=None,
                    bevel=0.002, mat_idx=0, vcol=(1.0, 1.0, 1.0, 1.0), smooth=False):
    """Crisp 100% watertight beveled rectangular prism (ZERO n-gons, ZERO self-intersections!)."""
    hx, hy, hz = half_extents
    b = min(bevel, hx * 0.36, hy * 0.36, hz * 0.36)
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)

    ix, iy, iz = max(1e-5, hx - b), max(1e-5, hy - b), max(1e-5, hz - b)
    z_layers = [
        (-hz, ix, iy, 0.05),
        (-iz, hx, hy, 0.25),
        ( iz, hx, hy, 0.75),
        ( hz, ix, iy, 0.95),
    ]
    rings = []
    for zz, rx, ry, v_uv in z_layers:
        pts_loc = [
            Vector((-rx, -ry, zz)),
            Vector(( rx, -ry, zz)),
            Vector(( rx,  ry, zz)),
            Vector((-rx,  ry, zz)),
        ]
        rings.append(([bm.verts.new(center + (rot_mat @ p)) for p in pts_loc], v_uv))

    r0 = rings[0][0]
    f_bot = bm.faces.new((r0[0], r0[3], r0[2], r0[1]))
    _set_face_uv_col(f_bot, uv_layer, col_layer, [(0.1, 0.1), (0.1, 0.9), (0.9, 0.9), (0.9, 0.1)],
                     vcol=vcol, smooth=smooth, mat_idx=mat_idx)
    for ri in range(3):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        for k in range(4):
            kn = (k + 1) % 4
            u0, u1 = k / 4.0, (k + 1) / 4.0
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vcol, smooth=smooth, mat_idx=mat_idx)
    rl = rings[-1][0]
    f_top = bm.faces.new((rl[0], rl[1], rl[2], rl[3]))
    _set_face_uv_col(f_top, uv_layer, col_layer, [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)],
                     vcol=vcol, smooth=smooth, mat_idx=mat_idx)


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
# HERO PROP 1: SM_Prop_HoloPog (90s Filipino Rare Holographic Pog!)
# ---------------------------------------------------------------------------
def _add_embossed_5pt_star(bm, uv_layer, col_layer, z_base, z_shoulder, z_peak,
                           r_out, r_in, face_sign=1.0, mat_idx=2):
    """
    Watertight raised beveled 5-point relief star embossed cleanly on top (+1) or bottom (-1) pog face.
    Uses 10 alternating tip/valley points with slight soft tip width so ZERO degenerate triangles!
    """
    # 10 alternating vertices around perimeter
    n_p = 10
    base_ring = []
    sh_ring = []
    for k in range(n_p):
        ang = (k / float(n_p)) * 2.0 * math.pi + math.pi * 0.5
        rr = r_out if (k % 2 == 0) else r_in
        r_sh = rr * 0.86
        base_ring.append(bm.verts.new(Vector((math.cos(ang) * rr, math.sin(ang) * rr, face_sign * z_base))))
        sh_ring.append(bm.verts.new(Vector((math.cos(ang) * r_sh, math.sin(ang) * r_sh, face_sign * z_shoulder))))

    v_cb = bm.verts.new(Vector((0.0, 0.0, face_sign * z_base)))
    v_ct = bm.verts.new(Vector((0.0, 0.0, face_sign * z_peak)))

    vc_base = (*COL_POG_GOLD, 1.0)
    vc_peak = (*COL_POG_GOLD_HI, 1.0)

    for k in range(n_p):
        kn = (k + 1) % n_p
        u0, u1 = k / float(n_p), (k + 1) / float(n_p)
        # Base flat cap facing inward toward pog disc
        if face_sign > 0:
            f_b = bm.faces.new((v_cb, base_ring[kn], base_ring[k]))
            f_s = bm.faces.new((base_ring[k], base_ring[kn], sh_ring[kn], sh_ring[k]))
            f_t = bm.faces.new((sh_ring[k], sh_ring[kn], v_ct))
        else:
            f_b = bm.faces.new((v_cb, base_ring[k], base_ring[kn]))
            f_s = bm.faces.new((base_ring[kn], base_ring[k], sh_ring[k], sh_ring[kn]))
            f_t = bm.faces.new((sh_ring[kn], sh_ring[k], v_ct))

        _set_face_uv_col(f_b, uv_layer, col_layer, [(0.5, 0.5), (u1, 0.1), (u0, 0.1)],
                         vcol=vc_base, smooth=False, mat_idx=mat_idx)
        _set_face_uv_col(f_s, uv_layer, col_layer, [(u0, 0.2), (u1, 0.2), (u1, 0.65), (u0, 0.65)],
                         vcol=[vc_base, vc_base, vc_peak, vc_peak], smooth=False, mat_idx=mat_idx)
        _set_face_uv_col(f_t, uv_layer, col_layer, [(u0, 0.7), (u1, 0.7), (0.5, 0.95)],
                         vcol=[vc_peak, vc_peak, vc_peak], smooth=True, mat_idx=mat_idx)


def _add_embossed_bezel_ring(bm, uv_layer, col_layer, r_in, r_out, z_base, z_top,
                             face_sign=1.0, n_seg=40, mat_idx=2):
    """Watertight chamfered circular embossed relief ring on top or bottom pog face."""
    r_mid_in  = lerp(r_in, r_out, 0.18)
    r_mid_out = lerp(r_in, r_out, 0.82)
    z_mid     = lerp(z_base, z_top, 0.65)
    # 6-point closed cross-section in (r, z)
    prof = [
        (r_in,      z_base),
        (r_out,     z_base),
        (r_out,     z_mid),
        (r_mid_out, z_top),
        (r_mid_in,  z_top),
        (r_in,      z_mid),
    ]
    n_p = len(prof)
    rings = []
    for s in range(n_seg):
        th = (s / float(n_seg)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        ring = [bm.verts.new(Vector((ct * pr, st * pr, face_sign * pz))) for (pr, pz) in prof]
        rings.append(ring)

    for s in range(n_seg):
        sn = (s + 1) % n_seg
        u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
        ra, rb = rings[s], rings[sn]
        for k in range(n_p):
            kn = (k + 1) % n_p
            v0, v1 = k / float(n_p), (k + 1) / float(n_p)
            is_crown = (k in (2, 3, 4))
            vc = (*COL_POG_GOLD_HI, 1.0) if is_crown else (*COL_POG_GOLD, 1.0)
            if face_sign > 0:
                f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            else:
                f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                             vcol=vc, smooth=True, mat_idx=mat_idx)


def build_holo_pog_mesh(name="ME_SM_Prop_HoloPog"):
    """
    90s Filipino rare holographic pog disc:
      - Dimensions: 0.075m dia x ~0.0082m thick, centered at (0,0,0).
      - Material slots:
          0: PogCardboardEdge  (warm beveled laminated paperboard rim)
          1: PogHoloFoil       (prismatic cyan-magenta-gold-mint radial holographic foil faces)
          2: PogEmblemGold     (embossed 5-point star + concentric bezel rings + sparkle dots on both faces)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_seg = 40
    r_out = POG_RADIUS
    r_bev = POG_RADIUS - 1.4 * MM
    hz = POG_HALF_H_CORE

    # ------------------------------------------------------------------
    # 1. Main Revolved Beveled Pog Disc (Cardboard rim + Holo Foil faces)
    # ------------------------------------------------------------------
    # Concentric radial profile from bottom center -> bottom foil -> cardboard bevel rim -> top foil -> top center
    r_foil_steps = [6.0 * MM, 13.0 * MM, 20.5 * MM, 28.0 * MM, 33.8 * MM, r_bev]
    profile = []
    # Bottom foil rings (going outward)
    for idx_r, rr in enumerate(r_foil_steps):
        profile.append((rr, -hz, "foil_bot", idx_r / float(len(r_foil_steps))))
    # Cardboard beveled outer rim (5 ply stations for subtle paperboard edge layering!)
    profile.append((r_out, -hz + 0.9 * MM, "cb_edge", 0.08))
    profile.append((r_out, -hz * 0.34,     "cb_ply",  0.34))
    profile.append((r_out,  0.0,           "cb_edge", 0.50))
    profile.append((r_out,  hz * 0.34,     "cb_ply",  0.66))
    profile.append((r_out,  hz - 0.9 * MM, "cb_edge", 0.92))
    # Top foil rings (going inward)
    for idx_r, rr in enumerate(reversed(r_foil_steps)):
        profile.append((rr, hz, "foil_top", 1.0 - idx_r / float(len(r_foil_steps))))

    rings = []
    for rr, zz, tag, frac in profile:
        ring = []
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz))))
        rings.append((ring, rr, zz, tag, frac))

    v_bot_c = bm.verts.new(Vector((0.0, 0.0, -hz)))
    v_top_c = bm.verts.new(Vector((0.0, 0.0,  hz)))

    def holo_vcol(th, r_frac, face_shift=0.0):
        # Diagonal + pinwheel rainbow holographic sheen across pastel cyan/magenta/gold/mint/lilac!
        spin = (th / (2.0 * math.pi)) * 2.0 + r_frac * 0.85 + face_shift
        base_c = sample_rainbow_prism(spin)
        # Subtle pearlescent radial shimmer highlight
        shimmer = 0.16 * (0.5 + 0.5 * math.cos(th * 5.0 - r_frac * 4.0))
        return (*lerp_rgb(base_c, (1.0, 0.98, 0.96), shimmer), 1.0)

    # Bottom center fan (mat_idx=1 PogHoloFoil)
    r0 = rings[0][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0 = (s / float(n_seg)) * 2.0 * math.pi
        a1 = ((s + 1) / float(n_seg)) * 2.0 * math.pi
        am = 0.5 * (a0 + a1)
        f = bm.faces.new((v_bot_c, r0[sn], r0[s]))
        vc = holo_vcol(am, 0.08, face_shift=0.35)
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5),
                          (0.5 + 0.08 * math.cos(a1), 0.5 + 0.08 * math.sin(a1)),
                          (0.5 + 0.08 * math.cos(a0), 0.5 + 0.08 * math.sin(a0))],
                         vcol=vc, smooth=True, mat_idx=1)

    # Profile quad bands
    for ri in range(len(rings) - 1):
        ra, rra, za, taga, fa = rings[ri]
        rb, rrb, zb, tagb, fb = rings[ri + 1]
        is_rim = (taga.startswith("cb_") or tagb.startswith("cb_"))
        mat_i = 0 if is_rim else 1
        face_shift = 0.35 if (za < 0 and zb < 0) else 0.0
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            a0 = (s / float(n_seg)) * 2.0 * math.pi
            a1 = ((s + 1) / float(n_seg)) * 2.0 * math.pi
            am = 0.5 * (a0 + a1)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            if is_rim:
                # Laminated pressed cardboard rim color bands
                if taga == "cb_ply" or tagb == "cb_ply":
                    vc = (*COL_POG_CB_DARK, 1.0)
                else:
                    vc = (*COL_POG_CARDBOARD, 1.0)
                u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
                _set_face_uv_col(f, uv_layer, col_layer,
                                 [(u0, fa), (u1, fa), (u1, fb), (u0, fb)],
                                 vcol=vc, smooth=False, mat_idx=mat_i)
            else:
                vca = holo_vcol(a0, rra / r_bev, face_shift)
                vcb = holo_vcol(a1, rra / r_bev, face_shift)
                vcc = holo_vcol(a1, rrb / r_bev, face_shift)
                vcd = holo_vcol(a0, rrb / r_bev, face_shift)
                ra_uv = 0.48 * (rra / r_bev)
                rb_uv = 0.48 * (rrb / r_bev)
                _set_face_uv_col(f, uv_layer, col_layer,
                                 [(0.5 + ra_uv * math.cos(a0), 0.5 + ra_uv * math.sin(a0)),
                                  (0.5 + ra_uv * math.cos(a1), 0.5 + ra_uv * math.sin(a1)),
                                  (0.5 + rb_uv * math.cos(a1), 0.5 + rb_uv * math.sin(a1)),
                                  (0.5 + rb_uv * math.cos(a0), 0.5 + rb_uv * math.sin(a0))],
                                 vcol=[vca, vcb, vcc, vcd], smooth=True, mat_idx=mat_i)

    # Top center fan (mat_idx=1 PogHoloFoil)
    rl = rings[-1][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0 = (s / float(n_seg)) * 2.0 * math.pi
        a1 = ((s + 1) / float(n_seg)) * 2.0 * math.pi
        am = 0.5 * (a0 + a1)
        f = bm.faces.new((rl[s], rl[sn], v_top_c))
        vc = holo_vcol(am, 0.08, face_shift=0.0)
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.08 * math.cos(a0), 0.5 + 0.08 * math.sin(a0)),
                          (0.5 + 0.08 * math.cos(a1), 0.5 + 0.08 * math.sin(a1)),
                          (0.5, 0.5)],
                         vcol=vc, smooth=True, mat_idx=1)

    # ------------------------------------------------------------------
    # 2. Raised Relief Cute 5-Point Star + Concentric Bezels + Sparkle Dots
    #    Embossed cleanly on BOTH +Z and -Z faces (mat_idx=2 PogEmblemGold)
    # ------------------------------------------------------------------
    z_eb = hz + POG_EMBLEM_GAP
    z_es = hz + 0.56 * MM
    z_ep = POG_EMBLEM_TOP
    for f_sgn in (1.0, -1.0):
        # Central cute 5-point relief star (r_out=17.8mm, r_in=8.2mm)
        _add_embossed_5pt_star(
            bm, uv_layer, col_layer,
            z_base=z_eb, z_shoulder=z_es, z_peak=z_ep,
            r_out=17.8 * MM, r_in=8.2 * MM, face_sign=f_sgn, mat_idx=2,
        )
        # Main inner embossed concentric ring (r=24.8..27.8mm)
        _add_embossed_bezel_ring(
            bm, uv_layer, col_layer,
            r_in=24.8 * MM, r_out=27.8 * MM,
            z_base=z_eb, z_top=hz + 0.72 * MM,
            face_sign=f_sgn, n_seg=40, mat_idx=2,
        )
        # Fine outer embossed concentric hairline ring (r=30.4..32.0mm)
        _add_embossed_bezel_ring(
            bm, uv_layer, col_layer,
            r_in=30.4 * MM, r_out=32.0 * MM,
            z_base=z_eb, z_top=hz + 0.62 * MM,
            face_sign=f_sgn, n_seg=40, mat_idx=2,
        )
        # 5 cute embossed circular sparkle dots tucked neatly in star valleys (r=19.6mm)
        for k in range(5):
            ang = ((2 * k + 1) / 10.0) * 2.0 * math.pi + math.pi * 0.5
            px = math.cos(ang) * 19.6 * MM
            py = math.sin(ang) * 19.6 * MM
            pz = f_sgn * (z_eb + 0.34 * MM)
            add_uv_sphere(
                bm, uv_layer, col_layer,
                center=Vector((px, py, pz)),
                radii=(1.85 * MM, 1.85 * MM, 0.30 * MM),
                n_lon=10, n_lat=3, mat_idx=2,
                vcol_bot=(*COL_POG_GOLD, 1.0), vcol_top=(*COL_POG_GOLD_HI, 1.0),
            )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(44.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_KikayPaperPlane (Eroplanong Papel + Ribbon Bow & Streamers!)
# ---------------------------------------------------------------------------
def _paper_dart_half_profile(u):
    """
    Return 13 strictly X-monotonic (x, z) points for the RIGHT half of Kikay's folded Eroplanong Papel
    at longitudinal fraction u in [0=tail .. 1=nose], with cushioned fold creases for clean thickening.
    """
    # Sweep taper from tail (u=0) to crisp slightly-blunted folded paper nose (u=1)
    s = 1.0 - 0.945 * (u ** 1.05)
    z_keel = lerp(PLANE_KEEL_Z, -2.5 * MM, u ** 0.94)

    # Center grip keel -> V-trough fuselage side wall -> wing root shoulder
    x_k1   = 2.8 * MM * (0.38 + 0.62 * s)
    z_k1   = z_keel + 2.0 * MM * (0.45 + 0.55 * s)
    x_wall = lerp(6.8 * MM, 1.8 * MM, u)
    z_wall = lerp(-10.5 * MM, 0.2 * MM, u)
    x_in   = lerp(10.6 * MM, 2.4 * MM, u)
    z_in   = lerp(10.2 * MM, 2.2 * MM, u)
    x_root = lerp(15.2 * MM, 3.2 * MM, u)
    z_root = lerp(12.8 * MM, 2.8 * MM, u)

    # Swept delta wing with crisp playful upward dihedral (+5 deg) and subtle camber
    x_elbow = lerp(91.5 * MM, 5.8 * MM, u ** 1.04)
    z_elbow = lerp(19.0 * MM, 3.6 * MM, u)

    pts = [
        (0.0,    z_keel),
        (x_k1,   z_k1),
        (x_wall, z_wall),
        (x_in,   z_in),
        (x_root, z_root),
    ]
    # 6 evenly subdivided wing stations across [x_root .. x_elbow] for razor-sharp ruled lines & margin!
    for j in range(1, 7):
        f = j / 6.0
        wx = lerp(x_root, x_elbow, f)
        camber = 1.4 * MM * math.sin(f * math.pi) * (1.0 - 0.75 * u)
        wz = lerp(z_root, z_elbow, f) + camber
        pts.append((wx, wz))

    # Upturned stabilizing wingtip (winglet!) folded crisply upward by ~38 deg!
    x_bend = x_elbow + 3.4 * MM * (0.28 + 0.72 * s)
    z_bend = z_elbow + 2.4 * MM * (0.28 + 0.72 * s)
    x_tip  = lerp(PLANE_HALF_SPAN, 7.6 * MM, u ** 1.05)
    z_tip  = z_elbow + lerp(15.0 * MM, 1.4 * MM, u ** 1.25)
    pts.append((x_bend, z_bend))
    pts.append((x_tip,  z_tip))
    return pts


def _paper_dart_full_profile(u):
    """Symmetric 25-point full cross-section from Left Wingtip (-X) -> Keel (0) -> Right Wingtip (+X)."""
    rh = _paper_dart_half_profile(u)
    lh = [(-x, z) for (x, z) in reversed(rh[1:])]
    return lh + rh


def build_kikay_paper_plane_mesh(name="ME_SM_Prop_KikayPaperPlane"):
    """
    Crafty Filipino school-pad Eroplanong Papel customized by Kikay:
      - Dimensions: ~0.282m L along +Y x ~0.210m wingspan along X x ~0.067m H, centered near (0,0,0).
      - Material slots:
          0: PaperPadSheet  (white notebook pad paper with blue ruled lines & pink margin in Col!)
          1: RibbonMagenta  (sculpted satin craft ribbon bow + primary flowing S-curved streamer)
          2: RibbonGold     (satin gold bow center knot + secondary flowing S-curved streamer)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Thickened Watertight Folded Paper Dart Shell (mat_idx=0 PaperPadSheet)
    #    Choose longitudinal Y stations with narrow ruled-line strips so blue lines stay razor crisp in Col!
    # ------------------------------------------------------------------
    # 9 ruled light-blue horizontal notebook lines along the dart paper length!
    u_stops = [0.00]
    line_centers = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]
    line_hw = 0.012
    for lc in line_centers:
        u_stops.extend([lc - line_hw, lc + line_hw])
    u_stops.append(1.00)
    # Also ensure mid-bands have clean regular pacing (total 20 stations -> super crisp quad strips!)
    y_stations = [lerp(PLANE_Y_TAIL, PLANE_Y_NOSE, u) for u in u_stops]

    top_rings = []
    bot_rings = []
    n_p = len(_paper_dart_full_profile(0.0))  # 25 points

    for u, yy in zip(u_stops, y_stations):
        prof = _paper_dart_full_profile(u)
        ht = lerp(PLANE_SHEET_HT, 0.65 * MM, u ** 1.3)
        # Compute smooth 2D outward normal (pointing +Z on wings) in XZ plane
        ring_t = []
        ring_b = []
        for k in range(n_p):
            p_prev = prof[max(0, k - 1)]
            p_next = prof[min(n_p - 1, k + 1)]
            dx = p_next[0] - p_prev[0]
            dz = p_next[1] - p_prev[1]
            # Tangent goes left->right (+X), so upward normal is (-dz, +dx)
            nx, nz = -dz, dx
            ln = math.hypot(nx, nz)
            if ln < 1e-7:
                nx, nz = 0.0, 1.0
            else:
                nx /= ln
                nz /= ln
            px, pz = prof[k]
            ring_t.append(bm.verts.new(Vector((px + nx * ht, yy, pz + nz * ht))))
            ring_b.append(bm.verts.new(Vector((px - nx * ht, yy, pz - nz * ht))))
        top_rings.append((ring_t, u))
        bot_rings.append((ring_b, u))

    def paper_vcol(u_mid, k_mid, is_top=True):
        # Check if this quad strip falls on a horizontal light-blue notebook ruled line!
        on_blue_line = any(abs(u_mid - lc) <= line_hw * 1.02 for lc in line_centers)
        # Left wing vertical pink margin stripe (index k=5 on left wing -> x ~ -45..-58mm!)
        on_pink_margin = (k_mid == 5) and (u_mid < 0.86)
        # Center folded V-valley subtle crease shadow (indices 10..13 around center keel index 12)
        in_keel_fold = (10 <= k_mid <= 13)
        if on_pink_margin:
            return (*COL_PAPER_MARGIN, 1.0)
        if on_blue_line and not in_keel_fold:
            return (*COL_PAPER_BLUE, 1.0)
        if in_keel_fold:
            return (*COL_PAPER_CREASE, 1.0)
        base = COL_PAPER_WHITE if is_top else lerp_rgb(COL_PAPER_WHITE, COL_PAPER_CREASE, 0.25)
        return (*base, 1.0)

    n_st = len(u_stops)
    # 1a. Top & Bottom surface sheets
    for i in range(n_st - 1):
        ta, ua = top_rings[i]
        tb, ub = top_rings[i + 1]
        ba, _  = bot_rings[i]
        bb, _  = bot_rings[i + 1]
        um = 0.5 * (ua + ub)
        for k in range(n_p - 1):
            v0, v1 = k / float(n_p - 1), (k + 1) / float(n_p - 1)
            vc_top = paper_vcol(um, k, is_top=True)
            vc_bot = paper_vcol(um, k, is_top=False)
            # Top face (+Z normal)
            ft = bm.faces.new((ta[k], ta[k + 1], tb[k + 1], tb[k]))
            _set_face_uv_col(ft, uv_layer, col_layer,
                             [(ua, v0), (ua, v1), (ub, v1), (ub, v0)],
                             vcol=vc_top, smooth=False, mat_idx=0)
            # Bottom face (-Z normal)
            fb = bm.faces.new((ba[k], bb[k], bb[k + 1], ba[k + 1]))
            _set_face_uv_col(fb, uv_layer, col_layer,
                             [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
                             vcol=vc_bot, smooth=False, mat_idx=0)

        # Left & Right wingtip thickness edge strips
        fl = bm.faces.new((ba[0], ta[0], tb[0], bb[0]))
        _set_face_uv_col(fl, uv_layer, col_layer, [(ua, 0.0), (ua, 0.02), (ub, 0.02), (ub, 0.0)],
                         vcol=(*COL_PAPER_WHITE, 1.0), smooth=False, mat_idx=0)
        fr = bm.faces.new((ta[-1], ba[-1], bb[-1], tb[-1]))
        _set_face_uv_col(fr, uv_layer, col_layer, [(ua, 0.98), (ua, 1.0), (ub, 1.0), (ub, 0.98)],
                         vcol=(*COL_PAPER_WHITE, 1.0), smooth=False, mat_idx=0)

    # 1b. Tail trailing edge cap (i=0) & Nose front edge cap (i=n_st-1)
    t0, b0 = top_rings[0][0], bot_rings[0][0]
    tl, bl = top_rings[-1][0], bot_rings[-1][0]
    for k in range(n_p - 1):
        v0, v1 = k / float(n_p - 1), (k + 1) / float(n_p - 1)
        f_tail = bm.faces.new((b0[k], b0[k + 1], t0[k + 1], t0[k]))
        _set_face_uv_col(f_tail, uv_layer, col_layer, [(0.0, v0), (0.0, v1), (0.03, v1), (0.03, v0)],
                         vcol=(*COL_PAPER_CREASE, 1.0), smooth=False, mat_idx=0)
        f_nose = bm.faces.new((tl[k], tl[k + 1], bl[k + 1], bl[k]))
        _set_face_uv_col(f_nose, uv_layer, col_layer, [(0.97, v0), (0.97, v1), (1.0, v1), (1.0, v0)],
                         vcol=(*COL_PAPER_WHITE, 1.0), smooth=False, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Cute Sculpted Craft Ribbon Bow perched neatly near tail spine
    #    Center satin knot (mat_idx=2 RibbonGold) + twin snug puffy loops (mat_idx=1 RibbonMagenta)
    #    Seated cleanly >= 1.1mm clear of knot & >= 3.2mm above paper wing root -> ZERO self-hits!
    # ------------------------------------------------------------------
    bow_y = -68.0 * MM
    bow_z =  22.0 * MM
    # Center knot pillow (RibbonGold, x in [-7.2, +7.2]mm, z in [16.2, 27.8]mm — sits cleanly over V-trough!)
    add_uv_sphere(
        bm, uv_layer, col_layer,
        center=Vector((0.0, bow_y, bow_z)),
        radii=(7.2 * MM, 6.2 * MM, 5.8 * MM),
        n_lon=14, n_lat=6, mat_idx=2,
        vcol_bot=(*COL_RIBBON_GOLD, 1.0), vcol_top=(*COL_RIBBON_GOLD_HI, 1.0),
    )

    # Left & Right Sculpted Puffy Satin Bow Ears tucked snugly beside knot (cohesive tied-bow silhouette!)
    for s_lr in (-1.0, 1.0):
        ear_rot = Euler((math.radians(-8.0), math.radians(-s_lr * 10.0), math.radians(-s_lr * 12.0)), 'XYZ').to_matrix()
        add_uv_sphere(
            bm, uv_layer, col_layer,
            center=Vector((s_lr * 20.0 * MM, bow_y - 1.8 * MM, bow_z + 1.8 * MM)),
            radii=(11.6 * MM, 8.8 * MM, 4.6 * MM),
            rot_mat=ear_rot, n_lon=14, n_lat=6, mat_idx=1,
            vcol_bot=(*COL_RIBBON_MAGENTA, 1.0), vcol_top=(*COL_RIBBON_PINK_HI, 1.0),
        )

    # ------------------------------------------------------------------
    # 3. Two Longer Graceful Trailing S-Curved Satin Craft Ribbon Streamers!
    #    Streamer 1 (RibbonMagenta, mat_idx=1, x < -8mm, y=-85..-218mm)
    #    Streamer 2 (RibbonGold,    mat_idx=2, x > +8mm, y=-85..-204mm)
    #    28 evenly spaced lengthwise stations (clean UV.y in [0..1]) so Unity's KikayPlaneRibbonWave
    #    drives silky progressive flutter waves in flight with ZERO selfhit!
    # ------------------------------------------------------------------
    streamer_specs = [
        # (mat_idx, x_sign, z_start, z_end, z_wave_amp, c0, c1, y_end, phase_off)
        (1, -1.0, 24.0 * MM, 18.0 * MM, 4.8 * MM, COL_RIBBON_MAGENTA, COL_RIBBON_PINK_HI, -218.0 * MM, 0.00),
        (2,  1.0, 23.5 * MM, 21.5 * MM, 4.2 * MM, COL_RIBBON_GOLD,    COL_RIBBON_GOLD_HI, -204.0 * MM, 0.72),
    ]
    for mat_i, s_lr, z_s, z_e, z_amp, c0, c1, y_end, ph_off in streamer_specs:
        n_st_r = 28
        s_pts = []
        rx_s = []
        ry_s = []
        for j in range(n_st_r):
            u = j / float(n_st_r - 1)
            yy = lerp(-85.0 * MM, y_end, u)
            # Long silky aerodynamic trailing S-curve strictly on its own side (|x| >= 9.5mm -> >= 4mm pair gap!)
            xx = s_lr * (9.8 * MM + 18.0 * MM * (u ** 0.75) + 9.2 * MM * math.sin(u * math.pi * 2.15 + ph_off))
            clear_lift = 3.2 * MM * (1.0 - smoothstep(0.08, 0.40, u))
            zz = lerp(z_s, z_e, u) + clear_lift + z_amp * math.sin(u * math.pi * 2.25 + ph_off) * (0.35 + 0.65 * u)
            s_pts.append(Vector((xx, yy, zz)))
            # Crisp tapered satin craft ribbon (~11.6mm wide x 2.0mm thick), gently tapering to playful tail tip!
            w_env = (0.76 + 0.24 * math.sin(clamp(u, 0.04, 0.96) * math.pi)) * (1.0 - 0.18 * (u ** 2.0))
            rx_s.append(5.8 * MM * w_env)
            ry_s.append(1.00 * MM)
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, s_pts, rx_s, ry_s, n_sides=8,
            mat_idx=mat_i,
            vcol_fn=lambda u, s, ca=c0, cb=c1: (*lerp_rgb(ca, cb, 0.30 + 0.50 * math.sin(u * math.pi * 2.5)), 1.0),
            cap_scale=0.55,
            ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, sl=s_lr, ph=ph_off: sl * math.radians(22.0 * math.sin(u * math.pi * 2.1 + ph)),
            smooth=True,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_ChineseGarterLink (EXACT 1.000m Knotted Rainbow Rubber-Band Chain!)
# ---------------------------------------------------------------------------
def build_chinese_garter_link_mesh(name="ME_SM_Prop_ChineseGarterLink"):
    """
    Authentic Filipino homemade knotted rainbow rubber-band chain:
      - Dimensions: EXACT 1.0000m length along X [-0.5000, +0.5000] x 0.0360m thick, centered (0,0,0).
      - Built as 12 alternating interlocking pinched figure-8 rubber-band loops + snug central
        rubber pinch-knots (ZERO self-intersections, 0/0/0/0/0 Mesh Census!).
      - Material slot:
          0: GarterRubberChain (joyful alternating 6-color rainbow rubber bands in Col!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_links = GARTER_N_LINKS
    pitch = GARTER_PITCH
    r_t = GARTER_R_TUBE
    L_c = GARTER_L_CENTER
    R_w = GARTER_R_WIDE
    R_waist = GARTER_R_WAIST

    # Verify exact 1.0000m unit length math
    x_first = -0.5 * (n_links - 1) * pitch
    assert abs((x_first - (L_c + r_t)) - (-0.5000)) < 1e-5, "Left bound != -0.5m"
    assert abs((-x_first + (L_c + r_t)) - (+0.5000)) < 1e-5, "Right bound != +0.5m"

    n_loop_pts = 24
    for idx in range(n_links):
        xc = x_first + idx * pitch
        base_rgb = GARTER_RAINBOW[idx % len(GARTER_RAINBOW)]
        hi_rgb = lerp_rgb(base_rgb, (1.0, 0.98, 0.96), 0.28)
        sh_rgb = lerp_rgb(base_rgb, (0.12, 0.06, 0.14), 0.22)
        is_horiz = (idx % 2 == 0)

        # 1. Pinched Figure-8 Interlocking Rubber-Band Loop!
        #    Wide rounded oval ears at ends (|dx| ~ L_c) so orthogonal neighbor interlocks cleanly
        #    with 4.2mm vertical & 14.4mm horizontal clearance; pinched waist at dx = 0!
        loop_pts = []
        rx_l = []
        ry_l = []
        for j in range(n_loop_pts):
            th = (j / float(n_loop_pts)) * 2.0 * math.pi
            ct, st = math.cos(th), math.sin(th)
            # Rounded stadium-like X progression so ends reach EXACT +/- L_c cleanly
            dx = L_c * (math.copysign(abs(ct) ** 0.86, ct))
            # Waist pinch right at middle (ct ~ 0 -> R_waist; |ct| ~ 0.55..0.85 -> R_w!)
            pinch = smoothstep(0.0, 0.58, abs(ct))
            lat_rad = lerp(R_waist, R_w, pinch)
            # Smooth nose curve closure near |ct| -> 1
            dy = lat_rad * math.copysign(abs(st) ** 0.92, st)
            if is_horiz:
                loop_pts.append(Vector((xc + dx, dy, 0.0)))
            else:
                loop_pts.append(Vector((xc + dx, 0.0, dy)))
            # Subtle plump elastic stretch variation along loop
            rad_mod = r_t * (0.94 + 0.06 * abs(ct))
            rx_l.append(rad_mod)
            ry_l.append(rad_mod)

        ref_up = Vector((0.0, 0.0, 1.0)) if is_horiz else Vector((0.0, 1.0, 0.0))
        add_closed_loop_torus(
            bm, uv_layer, col_layer, loop_pts, rx_l, ry_l, n_sides=8,
            mat_idx=0,
            vcol_fn=lambda u, s, c0=sh_rgb, c1=base_rgb, c2=hi_rgb: (
                *lerp_rgb(c0, c2, 0.5 + 0.5 * math.sin(s * 2.0 * math.pi)), 1.0
            ),
            ref_up=ref_up, smooth=True,
        )

        # 2. Snug Handmade Rubber Pinch-Knot Band wrapping cleanly around each link's pinched waist!
        #    Wait: at dx = 0, the two pinched rails occupy:
        #      horiz link: y in [-(R_waist+r_t), +(R_waist+r_t)] = +/-11.0mm, z in +/-4.6mm
        #    So an elliptical knot collar in the YZ plane at x = xc with semi-axes (15.4mm, 9.4mm)
        #    and minor tube radius 2.6mm sits 1.8mm CLEAR outside the rails everywhere -> ZERO selfhit!
        knot_pts = []
        k_rx = []
        k_ry = []
        n_k = 14
        a_major = R_waist + r_t + 4.4 * MM   # 15.4mm -> outer 18.0mm == exact 0.036m!
        a_minor = r_t + 4.6 * MM             #  9.2mm -> inner 6.6mm vs rail 4.6mm -> 2.0mm clearance!
        r_k_tube = 2.6 * MM
        # Slightly alternating bright companion tint on the knot wrap for extra craft pop!
        knot_rgb = lerp_rgb(base_rgb, GARTER_RAINBOW[(idx + 1) % len(GARTER_RAINBOW)], 0.18)
        knot_hi  = lerp_rgb(knot_rgb, (1.0, 0.98, 0.96), 0.30)
        for j in range(n_k):
            th = (j / float(n_k)) * 2.0 * math.pi
            u_m = a_major * math.cos(th)
            v_m = a_minor * math.sin(th)
            # Subtle organic hand-tied slant (+-1.2mm along X)
            x_wob = 1.1 * MM * math.sin(th * 2.0)
            if is_horiz:
                knot_pts.append(Vector((xc + x_wob, u_m, v_m)))
            else:
                knot_pts.append(Vector((xc + x_wob, v_m, u_m)))
            k_rx.append(r_k_tube)
            k_ry.append(r_k_tube * 1.15)

        add_closed_loop_torus(
            bm, uv_layer, col_layer, knot_pts, k_rx, k_ry, n_sides=6,
            mat_idx=0,
            vcol_fn=lambda u, s, ca=knot_rgb, cb=knot_hi: (*lerp_rgb(ca, cb, 0.5 + 0.5 * math.cos(s * 2.0 * math.pi)), 1.0),
            ref_up=Vector((1.0, 0.0, 0.0)), smooth=True,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(60.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 4: SM_Prop_GarterPeg (Painted Wooden Clothespin Anchor Peg + Pink Tape + Bow + Brass Eyelet!)
# ---------------------------------------------------------------------------
def build_garter_peg_mesh(name="ME_SM_Prop_GarterPeg"):
    """
    Cute street-craft anchor peg holding each end of Kikay's Chinese Garter:
      - Dimensions: ~0.095m dia x 0.110m H, grounded cleanly at Z=0.000m.
      - Material slots:
          0: PegWood        (brightly painted flared wooden anchor base + twin clothespin jaws)
          1: PegTapePink    (pastel-pink striped craft masking tape wrapped around waist + fold tab)
          2: RibbonMagenta  (decorative satin ribbon bow + fluttering tails on front)
          3: PegRingGold    (chunky brass hook eyelet ring clamped cleanly between clothespin jaws)
      - 100% watertight manifold: 0 non-manifold, 0 flipped, 0 loose, 0 degen, 0 selfhit!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Flared Painted Wooden Anchor Base + Turned Peg Column (mat_idx=0 PegWood)
    #    Single continuous watertight revolved solid grounded at EXACT Z=0.000m up to Z=68.0mm!
    # ------------------------------------------------------------------
    n_seg = 28
    # (radius, z, vcol_rgb)
    wood_profile = [
        (43.2 * MM,  0.0 * MM, COL_PEG_WOOD_PAINT),
        (PEG_BASE_RAD, 2.8 * MM, COL_PEG_WOOD_TRIM),   # Rosy painted foot edge accent!
        (PEG_BASE_RAD, 10.5 * MM, COL_PEG_WOOD_TRIM),
        (43.0 * MM, 14.2 * MM, COL_PEG_WOOD_PAINT),    # Soft chamfered pastel foot deck
        (33.5 * MM, 19.5 * MM, COL_PEG_WOOD_PAINT),
        (25.0 * MM, 24.5 * MM, COL_PEG_WOOD_LIGHT),    # Lower waist transition
        (23.5 * MM, 32.0 * MM, COL_PEG_WOOD_LIGHT),    # Tape-wrapped waist column
        (23.5 * MM, 48.0 * MM, COL_PEG_WOOD_LIGHT),
        (24.2 * MM, 58.0 * MM, COL_PEG_WOOD_LIGHT),    # Upper neck
        (26.8 * MM, 64.5 * MM, COL_PEG_WOOD_PAINT),    # Painted clothespin shoulder lip
        (24.0 * MM, 68.0 * MM, COL_PEG_WOOD_LIGHT),    # Flat top shoulder deck
    ]
    w_rings = []
    for idx_r, (rr, zz, col_rgb) in enumerate(wood_profile):
        ring = []
        v_uv = idx_r / float(len(wood_profile) - 1)
        for s in range(n_seg):
            th = (s / float(n_seg)) * 2.0 * math.pi
            ring.append(bm.verts.new(Vector((math.cos(th) * rr, math.sin(th) * rr, zz))))
        w_rings.append((ring, col_rgb, v_uv))

    v_bot = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    v_top = bm.verts.new(Vector((0.0, 0.0, 68.0 * MM)))

    # Bottom grounded cap
    r0 = w_rings[0][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((v_bot, r0[sn], r0[s]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5), (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                          (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0))],
                         vcol=(*COL_PEG_WOOD_LIGHT, 1.0), smooth=False, mat_idx=0)

    # Lathe bands
    for ri in range(len(w_rings) - 1):
        ra, ca, va = w_rings[ri]
        rb, cb, vb = w_rings[ri + 1]
        for s in range(n_seg):
            sn = (s + 1) % n_seg
            u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
            # Subtle wood grain shade variation around circumference
            g_mod = 0.94 + 0.06 * math.sin(s * 1.4)
            vca = (ca[0] * g_mod, ca[1] * g_mod, ca[2] * g_mod, 1.0)
            vcb = (cb[0] * g_mod, cb[1] * g_mod, cb[2] * g_mod, 1.0)
            f = bm.faces.new((ra[s], ra[sn], rb[sn], rb[s]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=[vca, vca, vcb, vcb], smooth=True, mat_idx=0)

    # Top shoulder cap
    rl = w_rings[-1][0]
    for s in range(n_seg):
        sn = (s + 1) % n_seg
        a0, a1 = (s / float(n_seg)) * 2.0 * math.pi, ((s + 1) / float(n_seg)) * 2.0 * math.pi
        f = bm.faces.new((rl[s], rl[sn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                          (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)), (0.5, 0.5)],
                         vcol=(*COL_PEG_WOOD_LIGHT, 1.0), smooth=False, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Twin Sculpted Wooden Clothespin Pinch Jaws (mat_idx=0 PegWood)
    #    Perched cleanly at Z in [69.9..89.1]mm (1.9mm groove above shoulder!) flanking X in +/- [5.4..21.8]mm
    #    so the brass eyelet ring clamps right between them with >=2.5mm clearance on EVERY side!
    # ------------------------------------------------------------------
    for s_lr in (-1.0, 1.0):
        # Tapered rounded wooden clothespin jaw prong
        jaw_center = Vector((s_lr * 13.8 * MM, 0.0, 79.5 * MM))
        rot_jaw = Matrix.Rotation(s_lr * math.radians(-5.0), 3, 'Y')
        add_beveled_box(
            bm, uv_layer, col_layer,
            center=jaw_center,
            half_extents=(7.5 * MM, 13.5 * MM, 9.0 * MM),
            rot_mat=rot_jaw, bevel=2.6 * MM, mat_idx=0,
            vcol=(*COL_PEG_WOOD_LIGHT, 1.0), smooth=True,
        )
        # Cute painted pastel-peach top finial bead on each clothespin ear (Z in [91.5..96.9]mm, 2.4mm clear!)
        add_uv_sphere(
            bm, uv_layer, col_layer,
            center=Vector((s_lr * 15.0 * MM, 0.0, 94.2 * MM)),
            radii=(5.4 * MM, 7.6 * MM, 2.7 * MM),
            n_lon=12, n_lat=4, mat_idx=0,
            vcol_bot=(*COL_PEG_WOOD_PAINT, 1.0), vcol_top=(*COL_PEG_WOOD_TRIM, 1.0),
        )

    # ------------------------------------------------------------------
    # 3. Pastel Pink Craft Masking Tape Wrap Collar (mat_idx=1 PegTapePink)
    #    Hollow watertight chamfered sleeve wrapped around waist (r_in=25.8mm vs wood 23.8mm -> 2.0mm clear!)
    # ------------------------------------------------------------------
    tape_tilt = Matrix.Rotation(math.radians(3.2), 3, 'Y')
    tape_c = Vector((0.0, 0.0, 41.5 * MM))
    r_ti, r_to = 25.8 * MM, 28.6 * MM
    h_t = 14.2 * MM
    # Closed 8-point rectangular chamfered wall profile in (r, z_local)
    t_prof = [
        (r_ti, -h_t),
        (r_to, -h_t),
        (r_to, -h_t * 0.40),
        (r_to,  0.0),
        (r_to,  h_t * 0.40),
        (r_to,  h_t),
        (r_ti,  h_t),
        (r_ti,  0.0),
    ]
    n_tp = len(t_prof)
    t_rings = []
    for s in range(n_seg):
        th = (s / float(n_seg)) * 2.0 * math.pi
        ct, st = math.cos(th), math.sin(th)
        ring = [bm.verts.new(tape_c + (tape_tilt @ Vector((ct * pr, st * pr, pz)))) for (pr, pz) in t_prof]
        t_rings.append(ring)

    for s in range(n_seg):
        sn = (s + 1) % n_seg
        u0, u1 = s / float(n_seg), (s + 1) / float(n_seg)
        ra, rb = t_rings[s], t_rings[sn]
        for k in range(n_tp):
            kn = (k + 1) % n_tp
            v0, v1 = k / float(n_tp), (k + 1) / float(n_tp)
            # Playful pastel pink & cream diagonal craft tape striping in Col!
            stripe = ((s + k) % 4 == 0)
            vc = (*COL_TAPE_STRIPE, 1.0) if stripe else (*COL_TAPE_PINK, 1.0)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                             vcol=vc, smooth=True, mat_idx=1)

    # Cute peeled/overlapping masking-tape seam end tab on +X side (>=2.8mm clear outside tilted tape sleeve!)
    add_beveled_box(
        bm, uv_layer, col_layer,
        center=Vector((33.2 * MM, 4.5 * MM, 42.5 * MM)),
        half_extents=(1.2 * MM, 6.0 * MM, 11.4 * MM),
        rot_mat=Matrix.Rotation(math.radians(-10.0), 3, 'Z'),
        bevel=0.45 * MM, mat_idx=1, vcol=(*COL_TAPE_STRIPE, 1.0), smooth=False,
    )

    # ------------------------------------------------------------------
    # 4. Decorative Satin Ribbon Bow on Front (-Y) Face (mat_idx=2 RibbonMagenta)
    #    Plump sculptural satin bow ears (NOT thin wire rings!) seated >=2.9mm proud of masking tape!
    # ------------------------------------------------------------------
    by = -36.5 * MM
    bz =  47.5 * MM
    # Center knot pillow
    add_uv_sphere(
        bm, uv_layer, col_layer,
        center=Vector((0.0, by, bz)),
        radii=(6.6 * MM, 5.4 * MM, 6.2 * MM),
        n_lon=12, n_lat=5, mat_idx=2,
        vcol_bot=(*COL_RIBBON_MAGENTA, 1.0), vcol_top=(*COL_RIBBON_PINK_HI, 1.0),
    )
    # Twin plump puffy sculpted bow-ear pillows tucked snugly beside center knot (cohesive tied-bow silhouette!)
    for s_lr in (-1.0, 1.0):
        ear_rot = Euler((math.radians(6.0), math.radians(-s_lr * 12.0), math.radians(s_lr * 14.0)), 'XYZ').to_matrix()
        add_uv_sphere(
            bm, uv_layer, col_layer,
            center=Vector((s_lr * 20.4 * MM, by - 1.8 * MM, bz + 1.2 * MM)),
            radii=(12.2 * MM, 5.0 * MM, 9.0 * MM),
            rot_mat=ear_rot, n_lon=14, n_lat=6, mat_idx=2,
            vcol_bot=(*COL_RIBBON_MAGENTA, 1.0), vcol_top=(*COL_RIBBON_PINK_HI, 1.0),
        )

        # Two cute short fluttering bow tails hanging cleanly down in front of the tape wrap!
        t_pts = []
        t_rx, t_ry = [], []
        for j in range(8):
            u = j / 7.0
            tx = s_lr * lerp(5.4 * MM, 16.5 * MM, u) + s_lr * 2.2 * MM * math.sin(u * math.pi)
            ty = lerp(by - 2.8 * MM, -45.5 * MM, u) - 2.0 * MM * math.sin(u * math.pi)
            tz = lerp(bz - 9.4 * MM, 20.5 * MM, u)
            t_pts.append(Vector((tx, ty, tz)))
            t_rx.append(4.8 * MM * (0.76 + 0.24 * u))
            t_ry.append(1.4 * MM)
        add_closed_elliptical_tube(
            bm, uv_layer, col_layer, t_pts, t_rx, t_ry, n_sides=6,
            mat_idx=2,
            vcol_fn=lambda u, s: (*lerp_rgb(COL_RIBBON_MAGENTA, COL_RIBBON_PINK_HI, 0.35 * u), 1.0),
            cap_scale=0.5, ref_up=Vector((0.0, -1.0, 0.0)), smooth=True,
        )

    # ------------------------------------------------------------------
    # 5. Chunky Brass Hook Eyelet Ring clamped cleanly between Clothespin Jaws (mat_idx=3 PegRingGold)
    #    Oriented in YZ plane (X in +/-2.8mm vs jaws at |X|>=5.6mm -> 2.8mm clearance on BOTH sides!)
    #    Top reaches EXACT Z = 110.0mm (0.110m)!
    # ------------------------------------------------------------------
    n_eye = 28
    R_eye = 8.5 * MM
    r_eye = 2.8 * MM
    eye_pts = []
    for j in range(n_eye):
        th = (j / float(n_eye)) * 2.0 * math.pi
        eye_pts.append(Vector((0.0, math.cos(th) * R_eye, PEG_EYELET_Z + math.sin(th) * R_eye)))
    add_closed_loop_torus(
        bm, uv_layer, col_layer, eye_pts,
        [r_eye] * n_eye, [r_eye] * n_eye, n_sides=10,
        mat_idx=3,
        vcol_fn=lambda u, s: (*lerp_rgb(COL_BRASS_GOLD, COL_POG_GOLD_HI, 0.5 + 0.5 * math.sin(u * 2.0 * math.pi)), 1.0),
        ref_up=Vector((1.0, 0.0, 0.0)), smooth=True,
    )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1: SM_FX_Kikay_PogFlashBurst (1.5m unit radius centered at (0,0,0)!)
# ---------------------------------------------------------------------------
def build_pog_flash_burst_mesh(name="ME_SM_FX_Kikay_PogFlashBurst"):
    """
    Lush AAA sun-caught holographic prism lens-glint spectacle (ZERO sharp spikes, rich sunlit impact!):
      - Dimensions: 1.50m unit radius centered at (0,0,0).
      - Material slots:
          0: FlashCoreMist    (lush feathered pearl-gold core + warm champagne-magenta prismatic corona)
          1: PrismHaloRing    (3 lush tilted rainbow-prism refraction rings + smooth crossed anamorphic optical glint!)
          2: SoftSparkleDiscs (14 radiant pastel-prism hovering optical bokeh-sparkle discs)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Lush Soft-Feathered Luminous Pearl-White / Champagne-Gold Core + Warm Magenta Corona (mat_idx=0 FlashCoreMist)
    add_uv_sphere(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.0)),
        (0.44, 0.44, 0.42), n_lon=22, n_lat=10, mat_idx=0,
        vcol_bot=(*COL_FLASH_GOLD, 0.96), vcol_top=(*COL_FLASH_PEARL, 1.00),
    )
    add_uv_sphere(
        bm, uv_layer, col_layer, Vector((0.0, 0.0, 0.0)),
        (0.76, 0.76, 0.72), n_lon=22, n_lat=10, mat_idx=0,
        vcol_bot=(*COL_HOLO_MAGENTA, 0.56), vcol_top=(*COL_FLASH_GOLD, 0.64),
    )

    # 2. Three Lush Tilted Rainbow-Prism Refraction Rings + Crossed Anamorphic Glint (mat_idx=1 PrismHaloRing)
    ring_specs = [
        # (radius, width, cup, euler_deg, color_shift)
        (1.20, 0.32, 0.052, ( 38.0, -24.0,  12.0), 0.00),
        (1.35, 0.27, 0.044, (-42.0,  32.0,  72.0), 0.38),
        (1.46, 0.14, 0.022, ( 14.0,  18.0, 132.0), 0.70),
    ]
    n_seg = 48
    for r_mid, wid, cup, rot_d, c_shift in ring_specs:
        rm = Euler(tuple(math.radians(a) for a in rot_d), 'XYZ').to_matrix()
        frames = []
        for s in range(n_seg):
            u = s / float(n_seg)
            th = u * 2.0 * math.pi
            rr = r_mid + 0.028 * math.sin(th * 3.0 + c_shift * 6.0)
            p_loc = Vector((math.cos(th) * rr, math.sin(th) * rr, 0.0))
            rad_dir = Vector((math.cos(th), math.sin(th), 0.0))
            n_dir = Vector((0.0, 0.0, 1.0))
            frames.append((rm @ p_loc, (rm @ rad_dir).normalized(), (rm @ n_dir).normalized(), u))
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames,
            widths=[wid] * n_seg, cup_depths=[cup] * n_seg,
            vcol_fn=lambda u, cs=c_shift: (*sample_rainbow_prism(u * 2.0 + cs), 0.98),
            mat_idx=1, closed=True,
        )

    # Smooth crossed AAA optical anamorphic lens-glint streaks (feathered silky ends, ZERO sharp spikes!)
    glint_specs = [
        # (axis_vec, width_dir, norm_dir, half_len, peak_w, col_shift)
        (Vector((1.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((0.0, 1.0, 0.0)), 1.40, 0.21, 0.08),
        (Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((1.0, 0.0, 0.0)), 1.40, 0.21, 0.56),
        (Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)), 1.32, 0.17, 0.24),
    ]
    n_gl = 20
    for ax_v, w_v, n_v, hlen, pw, c_sh in glint_specs:
        g_frames = []
        g_widths = []
        g_cups   = []
        for j in range(n_gl):
            u = j / float(n_gl - 1)
            s = lerp(-hlen, hlen, u)
            env = math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 1.30
            g_frames.append((ax_v * s, w_v, n_v, u))
            g_widths.append(0.026 + pw * env)
            g_cups.append(0.015 * env)
        add_cupped_ribbon(
            bm, uv_layer, col_layer, g_frames, g_widths, g_cups,
            vcol_fn=lambda u, cs=c_sh: (
                *lerp_rgb(sample_rainbow_prism(u + cs), COL_FLASH_PEARL, math.sin(u * math.pi) ** 1.4),
                smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.84, u) * 0.95,
            ),
            mat_idx=1, closed=False,
        )

    # 3. 14 Radiant Pastel-Prism Optical Bokeh-Sparkle Discs (mat_idx=2 SoftSparkleDiscs — lush festive sparkle!)
    bokeh_palette = [
        COL_FLASH_PEARL, COL_FLASH_GOLD, COL_HOLO_CYAN,
        COL_HOLO_MAGENTA, COL_HOLO_MINT, COL_HOLO_LILAC,
    ]
    n_bokeh = 14
    for i in range(n_bokeh):
        phi = (i / float(n_bokeh)) * 2.0 * math.pi * 1.618034 + 0.35
        elev = lerp(-0.52, 0.62, ((i * 5) % n_bokeh) / float(n_bokeh - 1))
        rr = lerp(0.84, 1.36, (i % 4) / 3.0)
        cx = math.cos(phi) * math.cos(elev) * rr
        cy = math.sin(phi) * math.cos(elev) * rr
        cz = math.sin(elev) * rr * 0.88
        disc_r = lerp(0.11, 0.21, ((i * 3) % 5) / 4.0)
        b_col = (*bokeh_palette[i % len(bokeh_palette)], 0.95)

        rot1 = Euler((math.radians(68.0 + 18.0 * math.sin(i * 1.7)),
                      math.radians(15.0 * math.cos(i * 2.1)),
                      phi + math.radians(22.0)), 'XYZ').to_matrix()
        add_filled_radial_disc(
            bm, uv_layer, col_layer, Vector((cx, cy, cz)), disc_r,
            rot_mat=rot1, n_seg=18, n_rings=2, mat_idx=2, vcol=b_col,
        )
        rot2 = Euler((math.radians(28.0 * math.cos(i * 1.3)),
                      math.radians(25.0 * math.sin(i * 2.3)),
                      phi + math.radians(78.0)), 'XYZ').to_matrix()
        add_filled_radial_disc(
            bm, uv_layer, col_layer, Vector((cx, cy, cz)), disc_r * 0.88,
            rot_mat=rot2, n_seg=18, n_rings=2, mat_idx=2, vcol=b_col,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Kikay_PlaneScoutWave (2.0m unit radius grounded at Z=0.02m -> 8.0m in Unity!)
# ---------------------------------------------------------------------------
def build_plane_scout_wave_mesh(name="ME_SM_FX_Kikay_PlaneScoutWave"):
    """
    Lush AAA "gossip-wave" rose-gold scan shimmer for Kikay's Eroplanong Papel:
      - Dimensions: 2.00m unit radius grounded at Z=0.020m (scales to 8.0m pulse in Unity).
      - Material slots:
          0: ChalkRoseRing   (4 vibrant concentric hand-drawn rose-gold/magenta chalk sound-ripple rings!)
          1: GossipMistBand  (3 lush swirling rose-peach/champagne breeze sweeps + inner pearl-gold wind wisp!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Vibrant Concentric Hand-Drawn Rose-Gold/Magenta Chalk Sound-Ripple Arcs (mat_idx=0 ChalkRoseRing)
    #    1a. Outer bold gossip-scan boundary ring (r=1.94m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.10
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.08
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (1.94 + 0.022 * math.sin(i * 0.8 + q_idx)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (1.94 + 0.022 * math.sin(i * 0.8 + q_idx)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.145, z=0.020 + q_idx * 0.0005,
            wobble_amp=0.015, seed=2.4 + q_idx * 2.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    #    1b. Mid sound-ripple echo chalk arcs (r=1.38m, 4 graceful acoustic-wave arcs!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) + 0.18
        a1 = a0 + 1.18
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.38,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.38) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.115, z=0.022 + q_idx * 0.0004,
            wobble_amp=0.012, seed=7.1 + q_idx * 1.9, mat_idx=0,
            vcol=(1.0, 0.94, 0.96, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    #    1c. Inner whisper-echo chalk arcs (r=0.82m, 3 staggered acoustic arcs!)
    for s_idx in range(3):
        a0 = s_idx * (2.0 * math.pi / 3.0) + 0.25
        a1 = a0 + 1.55
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.82,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.82) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.095, z=0.024 + s_idx * 0.0004,
            wobble_amp=0.009, seed=13.0 + s_idx * 2.3, mat_idx=0,
            vcol=(1.0, 0.90, 0.92, 0.90), taper_ends=True, alpha_fade_ends=True,
        )

    #    1d. Cute center origin chime ring (r=0.30m)
    for s_idx in range(2):
        a0 = s_idx * math.pi - 0.10
        a1 = (s_idx + 1) * math.pi + 0.08
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.30,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.30) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.074, z=0.025, wobble_amp=0.006, seed=21.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 2. Lush Translucent Breezy Ribbon-Trail Mist Sweeps (mat_idx=1 GossipMistBand)
    #    3 vibrant swirling sunlit rose-gold breeze bands + 1 elevated inner champagne-gold spiral accent!
    n_rib = 24
    for r_idx in range(3):
        a_start = r_idx * (2.0 * math.pi / 3.0) + 0.15
        a_span = math.radians(180.0)
        pts = []
        widths = []
        cups = []
        for i in range(n_rib):
            u = i / float(n_rib - 1)
            th = a_start + u * a_span
            rr = lerp(0.50, 1.90, u ** 0.88) + 0.09 * math.sin(u * math.pi * 2.0 + r_idx)
            zz = 0.068 + 0.25 * math.sin(u * math.pi * 0.92) + 0.042 * math.sin(u * math.pi * 3.0 + r_idx)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.55
            widths.append(0.085 + 0.305 * env)
            cups.append(0.048 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, ri=r_idx: math.radians(24.0 + 18.0 * math.sin(u * math.pi * 1.5 + ri)),
        )
        add_cupped_ribbon(
            bm, uv_layer, col_layer, frames, widths, cups,
            vcol_fn=lambda u, ri=r_idx: (
                *lerp_rgb(COL_GOSSIP_PEACH, COL_GOSSIP_GOLD, 0.5 + 0.5 * math.sin(u * math.pi * 2.0 + ri)),
                smoothstep(0.0, 0.14, u) * smoothstep(1.0, 0.86, u),
            ),
            mat_idx=1, closed=False,
        )

    #    Inner golden-blush aerodynamic wake spiral giving rich 3D depth to the sonar wave!
    pts_in, w_in, c_in = [], [], []
    for i in range(20):
        u = i / 19.0
        th = 0.55 + u * math.radians(235.0)
        rr = lerp(0.32, 1.15, u ** 0.9)
        zz = 0.12 + 0.20 * math.sin(u * math.pi)
        pts_in.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
        env = math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.65
        w_in.append(0.055 + 0.18 * env)
        c_in.append(0.030 * env)
    frames_in = compute_frames_from_pts(pts_in, ref_up=Vector((0.0, 0.0, 1.0)))
    add_cupped_ribbon(
        bm, uv_layer, col_layer, frames_in, w_in, c_in,
        vcol_fn=lambda u: (
            *lerp_rgb(COL_GOSSIP_GOLD, COL_FLASH_PEARL, 0.45 + 0.35 * math.sin(u * math.pi)),
            smoothstep(0.0, 0.16, u) * smoothstep(1.0, 0.84, u) * 0.92,
        ),
        mat_idx=1, closed=False,
    )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Kikay_GarterSnapRing (1.2m radius grounded at Z=0.02m — lush ankle-trip tangle!)
# ---------------------------------------------------------------------------
def build_garter_snap_ring_mesh(name="ME_SM_FX_Kikay_GarterSnapRing"):
    """
    Lush playful AAA Chinese Garter tripwire snap & ankle-tangle VFX:
      - Dimensions: 1.20m radius grounded cleanly at Z=0.020m (wraps tripped target's ankles vibrantly!).
      - Material slots:
          0: GarterRubberChain  (3 plump springy coiled rainbow rubber-band loops + sculpted pinch-knot beads!)
          1: ChalkRoseRing      (bold pastel chalk tangle-swirl ring + twin playful inner slip-scuff spirals!)
          2: SoftDustPuff       (10 soft billowing sunlit pastel blush-cream street-dust puff clouds!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Three Plump Springy Rainbow Elastic Rubber-Band Coils + Sculpted Knot Beads (mat_idx=0)
    coil_specs = [
        # (r_base, z_base, z_wave, tilt_deg, tube_r, color_offset)
        (0.45, 0.14, 0.050, ( 12.0,  -9.0,  15.0), 0.021, 0),
        (0.62, 0.25, 0.060, (-14.0,  13.0,  72.0), 0.019, 2),
        (0.76, 0.11, 0.044, (  8.0,  10.0, 145.0), 0.018, 4),
    ]
    n_c = 48
    for r_b, z_b, z_w, rot_d, r_tb, c_off in coil_specs:
        rm = Euler(tuple(math.radians(a) for a in rot_d), 'XYZ').to_matrix()
        pts = []
        rx_l, ry_l = [], []
        for j in range(n_c):
            u = j / float(n_c)
            th = u * 2.0 * math.pi
            rr = r_b + 0.068 * math.sin(th * 3.0 + c_off) + 0.030 * math.cos(th * 5.0)
            zz = z_w * math.sin(th * 2.0 + c_off * 1.1)
            p_w = rm @ Vector((math.cos(th) * rr, math.sin(th) * rr, zz))
            p_w.z = max(0.054, p_w.z + z_b)
            pts.append(p_w)
            knot_pulse = 0.80 + 0.54 * (0.5 + 0.5 * math.sin(th * 12.0)) ** 1.6
            rx_l.append(r_tb * knot_pulse)
            ry_l.append(r_tb * knot_pulse)
        add_closed_loop_torus(
            bm, uv_layer, col_layer, pts, rx_l, ry_l, n_sides=8,
            mat_idx=0,
            vcol_fn=lambda u, s, co=c_off: (
                *GARTER_RAINBOW[(int(math.floor(u * 12.0)) + co) % len(GARTER_RAINBOW)], 1.0
            ),
            ref_up=Vector((0.0, 0.0, 1.0)), smooth=True,
        )
        for k_b in range(6):
            idx_p = (k_b * (n_c // 6) + 1) % n_c
            kc = GARTER_RAINBOW[(k_b * 2 + c_off) % len(GARTER_RAINBOW)]
            add_uv_sphere(
                bm, uv_layer, col_layer, pts[idx_p],
                (r_tb * 1.68, r_tb * 1.68, r_tb * 1.48),
                n_lon=8, n_lat=3, mat_idx=0, vcol_bot=(*kc, 1.0),
                vcol_top=(*lerp_rgb(kc, (1.0, 0.96, 0.94), 0.28), 1.0),
            )

    # 2. Bold Pastel Chalk Tangle-Swirl Ring & Twin Playful Slip-Scuff Spirals (mat_idx=1 ChalkRoseRing)
    for q_idx in range(3):
        a0 = q_idx * (2.0 * math.pi / 3.0) - 0.14
        a1 = (q_idx + 1) * (2.0 * math.pi / 3.0) + 0.12
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (1.13 + 0.03 * math.sin(i * 1.1 + q_idx)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (1.13 + 0.03 * math.sin(i * 1.1 + q_idx)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.115, z=0.020 + q_idx * 0.0005,
            wobble_amp=0.014, seed=4.2 + q_idx * 2.3, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    for sp_idx in range(2):
        n_s = 16
        a_off = sp_idx * math.pi + 0.25
        pts = []
        for i in range(n_s):
            u = i / float(n_s - 1)
            th = a_off + u * 1.35 * math.pi
            rr = lerp(0.36, 0.88, u)
            pts.append((math.cos(th) * rr, math.sin(th) * rr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.082, z=0.023 + sp_idx * 0.0005,
            wobble_amp=0.010, seed=10.5 + sp_idx * 3.1, mat_idx=1,
            vcol=(1.0, 0.92, 0.95, 0.92), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. 10 Lush Soft Billowing Sunlit Blush-Cream Street-Dust Puff Clouds (mat_idx=2 SoftDustPuff)
    n_puffs = 10
    for i in range(n_puffs):
        th = (i / float(n_puffs)) * 2.0 * math.pi + 0.16 * math.sin(i * 2.4)
        is_hi = (i % 2 == 0)
        rc = (0.86 if is_hi else 1.00) + 0.05 * math.cos(i * 1.9)
        rx = (0.22 if is_hi else 0.18) + 0.025 * math.sin(i * 2.1)
        ry = (0.20 if is_hi else 0.16) + 0.025 * math.cos(i * 1.7)
        rz = (0.15 if is_hi else 0.12) + 0.018 * math.sin(i * 2.9)
        zc = rz * 0.96 + (0.065 if is_hi else 0.02)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * rc, math.sin(th) * rc, zc)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.06 * math.sin(i), 0.06 * math.cos(i), th), 'XYZ'),
            lobe_amp=0.12, seed=5.0 + i * 1.37, n_rad=14, n_rings=5, mat_idx=2,
            vcol_bot=(*COL_PUFF_ROSE, 1.0), vcol_top=(*COL_PUFF_CREAM, 1.0),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Kikay_GroundPreviewRing (2.0m unit radius grounded at Z=0.015m!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Kikay_GroundPreviewRing"):
    """
    Vibrant dual-band rose-gold/magenta street-chalk circle + sunlit rose-champagne ground wash:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m.
      - Material slots:
          0: ChalkRoseRing (outer bold chalk circle + inner dashed circle + 4 cardinal ticks + center ring)
          1: PreviewWash   (seamless translucent rose-champagne sunlit ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Bold Hand-Drawn Rose-Gold/Magenta Chalk Circle (r=1.94m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.94,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.94) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.138, z=0.016 + q_idx * 0.0004,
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
            width=0.096, z=0.018, wobble_amp=0.008, seed=11.0 + d_idx,
            mat_idx=0, vcol=(1.0, 0.94, 0.96, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Four Clean Cardinal Ticks + Playful Center Target Ring (r=0.28m)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(1.66, 2.00, i / 2.0),
                math.sin(th) * lerp(1.66, 2.00, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.088, z=0.020, wobble_amp=0.004, seed=22.0 + k,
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
            width=0.068, z=0.020, wobble_amp=0.005, seed=31.0 + s_idx,
            mat_idx=0, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    # 4. Seamless Translucent Rose-Gold Sunlit Ground Wash Disc (mat_idx=1 PreviewWash, ZERO center hole!)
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
                      emit_strength=0.0, sheen=0.0):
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
        bsdf.inputs["Coat Roughness"].default_value = 0.12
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
    rmap.inputs["To Min"].default_value = clamp(roughness - 0.08, 0.06, 0.98)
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


def make_holo_foil_mat(name="PogHoloFoil"):
    """Iridescent 90s rainbow-foil metallic pog shader blending prismatic Col + view-angle prism sheen!"""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (860, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (520, 0)
    bsdf.inputs["Metallic"].default_value = 0.82
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.72
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.06

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 320)
    lw   = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-720, -140)
    lw.inputs["Blend"].default_value = 0.42

    # Fine radial foil holo-diffraction wave
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.location = (-700, 120)
    wave.wave_type = 'RINGS'
    wave.rings_direction = 'Z'
    wave.inputs["Scale"].default_value = 26.0
    wave.inputs["Distortion"].default_value = 2.2
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    # Combine view facing + diffraction wave for subtle rainbow grazing iridescent shift
    m_ir = nt.nodes.new("ShaderNodeMath"); m_ir.operation = 'ADD'; m_ir.location = (-460, -40)
    nt.links.new(lw.outputs["Facing"], m_ir.inputs[0])
    m_w = nt.nodes.new("ShaderNodeMath"); m_w.operation = 'MULTIPLY'; m_w.location = (-520, 100)
    m_w.inputs[1].default_value = 0.30
    nt.links.new(wave.outputs["Fac"], m_w.inputs[0])
    nt.links.new(m_w.outputs["Value"], m_ir.inputs[1])

    cr_ir = nt.nodes.new("ShaderNodeValToRGB"); cr_ir.location = (-220, -40)
    cr_ir.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_ir.color_ramp.elements
    ce[0].position = 0.05; ce[0].color = (*COL_HOLO_CYAN, 1.0)
    ce[1].position = 0.42; ce[1].color = (*COL_HOLO_MAGENTA, 1.0)
    c2 = cr_ir.color_ramp.elements.new(0.72); c2.color = (*COL_HOLO_GOLD, 1.0)
    c3 = cr_ir.color_ramp.elements.new(0.95); c3.color = (*COL_HOLO_MINT, 1.0)
    nt.links.new(m_ir.outputs["Value"], cr_ir.inputs["Fac"])

    # Blend Col vertex colors (72%) with live view-angle rainbow prism iridescence (28%)
    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (160, 200)
    cmix.inputs["Factor"].default_value = 0.30
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(cr_ir.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        # Subtle sunlit holographic foil glint
        bsdf.inputs["Emission Strength"].default_value = 0.22

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (220, -200)
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_flash_core_mist_mat(name="FlashCoreMist"):
    """Smooth soft-feathered luminous pearl-white/gold core mist sphere (Blender 5.3 BLENDED, ZERO hard orb edge!)."""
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
    bsdf.inputs["Roughness"].default_value = 0.50
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-560, 260)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    lw   = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-600, -180)
    lw.inputs["Blend"].default_value = 0.62

    n_mist = nt.nodes.new("ShaderNodeTexNoise"); n_mist.location = (-580, 30)
    n_mist.inputs["Scale"].default_value = 2.4
    n_mist.inputs["Detail"].default_value = 4.0
    n_mist.inputs["Distortion"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], n_mist.inputs["Vector"])

    # Aggressive silky radial falloff -> 0.0 well before silhouette edge!
    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-300, -180)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (1.00, 1.00, 1.00, 1.0)
    fe[1].position = 0.34; fe[1].color = (0.58, 0.58, 0.58, 1.0)
    f2 = f_ramp.color_ramp.elements.new(0.68); f2.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-280, 20)
    nmap.inputs["From Min"].default_value = 0.25; nmap.inputs["From Max"].default_value = 0.78
    nmap.inputs["To Min"].default_value = 0.72; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mist.outputs["Fac"], nmap.inputs["Value"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 2.60

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (40, -120)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (200, -120)
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(vcol.outputs["Alpha"], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = 'MULTIPLY'; m3.location = (340, -120)
    m3.inputs[1].default_value = 0.82
    nt.links.new(m2.outputs["Value"], m3.inputs[0])
    nt.links.new(m3.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_prism_halo_ring_mat(name="PrismHaloRing"):
    """Translucent pastel rainbow-prism lens refraction ring (Blender 5.3 BLENDED, soft V-feathered bands)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-520, 280)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-660, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Soft feathered ribbon cross-profile (bright luminous inner band fading gently to 0 at V=0 & V=1)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -180)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0.00, 0.00, 0.00, 1.0)
    ve[1].position = 0.24; ve[1].color = (0.78, 0.78, 0.78, 1.0)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.00, 1.00, 1.00, 1.0)
    v3 = rv.color_ramp.elements.new(0.76); v3.color = (0.78, 0.78, 0.78, 1.0)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    # Subtle chromatic rainbow shimmer band across ribbon width!
    cr_band = nt.nodes.new("ShaderNodeValToRGB"); cr_band.location = (-320, 100)
    cr_band.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_band.color_ramp.elements
    ce[0].position = 0.12; ce[0].color = (*COL_HOLO_CYAN, 1.0)
    ce[1].position = 0.50; ce[1].color = (*COL_FLASH_PEARL, 1.0)
    c2 = cr_band.color_ramp.elements.new(0.88); c2.color = (*COL_HOLO_MAGENTA, 1.0)
    nt.links.new(sep.outputs["Y"], cr_band.inputs["Fac"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (80, 220)
    cmix.inputs["Factor"].default_value = 0.34
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(cr_band.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.65

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (180, -140)
    ma.inputs[1].default_value = 0.78
    nt.links.new(rv.outputs["Color"], ma.inputs[0])
    m_vc = nt.nodes.new("ShaderNodeMath"); m_vc.operation = 'MULTIPLY'; m_vc.location = (320, -140)
    nt.links.new(ma.outputs["Value"], m_vc.inputs[0])
    nt.links.new(vcol.outputs["Alpha"], m_vc.inputs[1])
    nt.links.new(m_vc.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_soft_sparkle_discs_mat(name="SoftSparkleDiscs"):
    """Soft rounded circular lens-bokeh sparkle discs (Blender 5.3 BLENDED, radial bokeh ring falloff!)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    vcol  = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-500, 260)
    tc    = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    vdist = nt.nodes.new("ShaderNodeVectorMath"); vdist.operation = 'DISTANCE'; vdist.location = (-600, -140)
    vdist.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vdist.inputs[0])

    # Authentic cinematic optical bokeh disc profile (soft bright core + subtle bokeh rim -> smooth 0 edge!)
    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-320, -160)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.00; re[0].color = (1.00, 1.00, 1.00, 1.0)
    re[1].position = 0.26; re[1].color = (0.86, 0.86, 0.86, 1.0)
    r2 = rad_r.color_ramp.elements.new(0.39); r2.color = (0.68, 0.68, 0.68, 1.0)
    r3 = rad_r.color_ramp.elements.new(0.49); r3.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 2.15

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (180, -120)
    ma.inputs[1].default_value = 0.85
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.45, max_alpha=0.96):
    """Powdery hand-drawn Filipino street-chalk (tisa) ground stroke with Col alpha fade (Blender 5.3 BLENDED)."""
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
    bsdf.inputs["Roughness"].default_value = 0.92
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
    n_stroke.inputs["Scale"].default_value = 3.0
    n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0])
    nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08; n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.56; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -180)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.22; ve[1].color = (0.94, 0.94, 0.94, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.78); v3.color = (0.94, 0.94, 0.94, 1)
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


def make_gossip_mist_band_mat(name="GossipMistBand"):
    """Soft translucent breezy pastel rose-gold ribbon-trail mist (Blender 5.3 BLENDED)."""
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
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-440, 320)
    sep  = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 160)
    mp.inputs["Scale"].default_value = (1.8, 7.5, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 160)
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Distortion"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 160)
    n_map.inputs["From Min"].default_value = 0.24; n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.45; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.96

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.26; ve[1].color = (0.86, 0.86, 0.86, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.74); v3.color = (0.86, 0.86, 0.86, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
    nt.links.new(vcol.outputs["Alpha"], m1.inputs[0])
    nt.links.new(rv.outputs["Color"], m1.inputs[1])

    mw = nt.nodes.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.location = (110, -100)
    nt.links.new(m1.outputs["Value"], mw.inputs[0])
    nt.links.new(n_map.outputs["Result"], mw.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (270, -100)
    ma.inputs[1].default_value = 0.86
    nt.links.new(mw.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_soft_dust_puff_mat(name="SoftDustPuff"):
    """Airy sunlit pastel blush-cream street-dust puff shader (Blender 5.3 BLENDED, soft silhouette feather!)."""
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
    hi_rgb.outputs["Color"].default_value = (*COL_PUFF_CREAM, 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 180)
    hmap.inputs["From Min"].default_value = 0.42; hmap.inputs["From Max"].default_value = 0.85
    hmap.inputs["To Min"].default_value = 0.00; hmap.inputs["To Max"].default_value = 0.45
    nt.links.new(n_cl.outputs["Fac"], hmap.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (-120, 280)
    nt.links.new(hmap.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(hi_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.30

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-580, -220)
    lw.inputs["Blend"].default_value = 0.56

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-300, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.94, 0.94, 0.94, 1.0)
    fe[1].position = 0.42; fe[1].color = (0.55, 0.55, 0.55, 1.0)
    f2 = f_ramp.color_ramp.elements.new(0.76); f2.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-280, 0)
    nmap.inputs["From Min"].default_value = 0.22; nmap.inputs["From Max"].default_value = 0.76
    nmap.inputs["To Min"].default_value = 0.52; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_cl.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = 0.72
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Subtle translucent rose-gold/champagne sunlit ground wash disc (Blender 5.3 BLENDED, ZERO hole!)."""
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
    ce[0].position = 0.10; ce[0].color = (*COL_CHALK_BLUSH, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_CHALK_MAGENTA, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.34

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.27
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C07_Kikay Texture Relink + Sunlit Manila BRANCH Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_kikay_textures():
    """Verify C07_Kikay textures resolve cleanly so Kikay renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(KIKAY_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


def build_stage_anchor_post_mesh(name="ME_Stage_SidewalkPost", height=0.3513):
    """Manila street weathered timber & painted yellow curb bollard anchor post for Q3 tripwire at Z=0.450m."""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")
    # Lower painted curb-concrete base block
    add_beveled_box(
        bm, uv_layer, col_layer,
        center=Vector((0.0, 0.0, 0.055)),
        half_extents=(0.068, 0.068, 0.055),
        bevel=0.009, mat_idx=0, vcol=(0.44, 0.40, 0.36, 1.0), smooth=False,
    )
    # Upper warm weathered Manila street timber post reaching exact post_h
    post_mid_h = height - 0.112
    add_beveled_box(
        bm, uv_layer, col_layer,
        center=Vector((0.0, 0.0, 0.112 + post_mid_h * 0.5)),
        half_extents=(0.052, 0.052, post_mid_h * 0.5),
        bevel=0.008, mat_idx=0, vcol=(0.48, 0.34, 0.21, 1.0), smooth=False,
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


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

    # Afternoon Manila Sun + Cool Sky Fill + Soft Macro Fill for Q1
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

    # Dedicated soft specular rim & fill for Q1 Macro Props Showcase (makes HoloPog foil & paper gleam!)
    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 22.0
    mfill_d.color = (0.96, 0.97, 1.00)
    mfill_d.size = 1.4
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-9.85, -0.95, 0.88))
    direction = (Vector((-9.50, 0.02, 0.05)) - mfill_o.location).normalized()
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
def run_mesh_census(prop_objs, vfx_objs):
    """
    Validate all 8 evaluated meshes:
      - ALL 8: loose==0, degen==0, ngons==0, UV0 in [0..1], Col vertex color layer present.
      - ALL 4 SOLID HERO PROPS: ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - SM_Prop_ChineseGarterLink: ALSO assert exact 1.000m length along X [-0.500, +0.500]!
      - SM_Prop_GarterPeg: ALSO assert grounded at Z=0.000m!
    """
    solid_names = {o.name for o in prop_objs}
    all_objs = list(prop_objs) + list(vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C07_KIKAY PROPS + VFX) ================")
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
                    if len(hit_samples) < 5:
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
        if ob.name == "SM_Prop_ChineseGarterLink":
            if abs(local_dims[0] - 1.000) > 0.002 or abs(bb_min[0] + 0.500) > 0.002 or abs(bb_max[0] - 0.500) > 0.002:
                failures.append(f"ChineseGarterLink X bounds != [-0.5, +0.5]: x=[{bb_min[0]}..{bb_max[0]}], len={local_dims[0]}")
        if ob.name == "SM_Prop_GarterPeg":
            if abs(bb_min[2]) > 0.001:
                failures.append(f"GarterPeg not grounded at Z=0: z_min={bb_min[2]}")

        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "loose": loose, "degen": degen, "nonmanifold": nonmanifold,
            "flipped": flipped, "selfhit": selfhit, "local_dims": local_dims,
            "bb_min": bb_min, "bb_max": bb_max, "mats": mats,
        })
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
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.07, 0.03, 0.08], dtype=np.float32) * 0.75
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
                        img_arr[py0:py1, px0:px1, :3] = (0.99, 0.95, 0.96)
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_kikay_vfx_p{idx + 1}.png")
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

    out_img = bpy.data.images.new("QA_Kikay_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_kikay_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=KIKAY_BLEND)
    ensure_kikay_textures()

    # Keep only LOD0 visible on C07_Kikay & her waist/hip props
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Kikay_StreetGames")
    col_vfx   = clear_collection("COL_FX_Kikay_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Exact Slot Names Matching Prompt Spec!)
    # --- Prop 1: Holo Pog ---
    mat_pog_edge   = make_vcol_pbr_mat("PogCardboardEdge", roughness=0.80, spec=0.20, noise_scale=95.0,
                                       bump_strength=0.14, bump_dist=0.0015, color_mod_lo=0.88, color_mod_hi=1.08)
    mat_pog_foil   = make_holo_foil_mat("PogHoloFoil")
    mat_pog_gold   = make_vcol_pbr_mat("PogEmblemGold", roughness=0.20, metallic=0.92, spec=0.65, coat=0.35,
                                       noise_scale=65.0, bump_strength=0.04, bump_dist=0.0008,
                                       color_mod_lo=0.92, color_mod_hi=1.06, emit_strength=0.10)

    # --- Prop 2: Kikay Paper Plane ---
    mat_paper      = make_vcol_pbr_mat("PaperPadSheet", roughness=0.82, spec=0.18, noise_scale=110.0,
                                       bump_strength=0.07, bump_dist=0.0012, color_mod_lo=0.95, color_mod_hi=1.03)
    mat_rib_mag    = make_vcol_pbr_mat("RibbonMagenta", roughness=0.34, spec=0.42, coat=0.22, sheen=0.12,
                                       noise_scale=85.0, bump_strength=0.05, bump_dist=0.001,
                                       color_mod_lo=0.92, color_mod_hi=1.06)
    mat_rib_gold   = make_vcol_pbr_mat("RibbonGold", roughness=0.28, metallic=0.28, spec=0.52, coat=0.30, sheen=0.14,
                                       noise_scale=85.0, bump_strength=0.05, bump_dist=0.001,
                                       color_mod_lo=0.92, color_mod_hi=1.06)

    # --- Prop 3 & VFX 3 Shared: Chinese Garter Rubber Chain ---
    mat_garter     = make_vcol_pbr_mat("GarterRubberChain", roughness=0.54, spec=0.36, coat=0.14,
                                       noise_scale=75.0, bump_strength=0.08, bump_dist=0.0015,
                                       color_mod_lo=0.92, color_mod_hi=1.06)

    # --- Prop 4: Garter Peg ---
    mat_peg_wood   = make_vcol_pbr_mat("PegWood", roughness=0.56, spec=0.32, coat=0.12, noise_scale=36.0,
                                       bump_strength=0.12, bump_dist=0.0015, uv_stretch=(1.0, 1.0, 5.0),
                                       color_mod_lo=0.90, color_mod_hi=1.06)
    mat_peg_tape   = make_vcol_pbr_mat("PegTapePink", roughness=0.76, spec=0.22, noise_scale=72.0,
                                       bump_strength=0.14, bump_dist=0.0015, color_mod_lo=0.94, color_mod_hi=1.04)
    mat_peg_ring   = make_vcol_pbr_mat("PegRingGold", roughness=0.22, metallic=0.92, spec=0.62, coat=0.28,
                                       noise_scale=55.0, bump_strength=0.04, bump_dist=0.001,
                                       color_mod_lo=0.90, color_mod_hi=1.08)

    # --- Natural Sunlit-BRANCH VFX Materials ---
    mat_flash_core = make_flash_core_mist_mat("FlashCoreMist")
    mat_prism_halo = make_prism_halo_ring_mat("PrismHaloRing")
    mat_bokeh      = make_soft_sparkle_discs_mat("SoftSparkleDiscs")
    mat_chalk_rose = make_powdery_chalk_mat("ChalkRoseRing", core_rgb=COL_CHALK_ROSEGOLD,
                                            edge_rgb=COL_CHALK_MAGENTA, emit_strength=0.64, max_alpha=0.99)
    mat_gossip     = make_gossip_mist_band_mat("GossipMistBand")
    mat_dust_puff  = make_soft_dust_puff_mat("SoftDustPuff")
    mat_prev_wash  = make_preview_wash_mat("PreviewWash")

    # Stage helper material for Q3 sidewalk anchor bollards
    mat_stage_post = make_vcol_pbr_mat("MAT_Stage_AnchorPost", roughness=0.86, spec=0.14, noise_scale=16.0,
                                       bump_strength=0.16, bump_dist=0.004)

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
    #    Zone A (Macro Hero Props Showcase at X ~ -9.5m on sunlit concrete!)
    # ------------------------------------------------------------------
    me_pog = build_holo_pog_mesh()
    ob_pog = spawn_obj(
        col_props, "SM_Prop_HoloPog", me_pog,
        [mat_pog_edge, mat_pog_foil, mat_pog_gold],
        # Tilted cleanly resting on edge at 60 deg so BOTH rainbow foil + gold star AND cardboard rim gleam!
        loc=(-9.80, -0.07, 0.036), rot_deg=(62.0, 0.0, -22.0), cast_shadow=True,
    )

    me_plane = build_kikay_paper_plane_mesh()
    ob_plane = spawn_obj(
        col_props, "SM_Prop_KikayPaperPlane", me_plane,
        [mat_paper, mat_rib_mag, mat_rib_gold],
        # Angled 3/4 nose-front-right with clean concrete breathing room clear of the garter chain behind it!
        loc=(-9.48, -0.072, 0.048), rot_deg=(-8.0, 12.0, -46.0), cast_shadow=True,
    )

    me_peg = build_garter_peg_mesh()
    ob_peg = spawn_obj(
        col_props, "SM_Prop_GarterPeg", me_peg,
        [mat_peg_wood, mat_peg_tape, mat_rib_mag, mat_peg_ring],
        # Grounded cleanly at Z=0.000m angled slightly so plush magenta bow, pink tape, wood jaws & brass eyelet gleam!
        loc=(-9.20, -0.05, 0.000), rot_deg=(0.0, 0.0, -22.0), cast_shadow=True,
    )

    me_garter = build_chinese_garter_link_mesh()
    ob_garter = spawn_obj(
        col_props, "SM_Prop_ChineseGarterLink", me_garter,
        [mat_garter],
        # Exact 1.000m rainbow knotted chain resting cleanly behind the 3 hero props with generous concrete breathing room!
        loc=(-9.50, 0.240, 0.018), rot_deg=(0.0, 0.0, -2.0), cast_shadow=True,
    )

    # ------------------------------------------------------------------
    # 3. Build & Stage All 4 Organic Natural VFX Meshes (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    # Zone B (Quadrant 2 — Sunlit foreground courtyard, tightly staged for both Q2 & Q4 TPS overview!)
    me_flash = build_pog_flash_burst_mesh()
    ob_flash = spawn_obj(
        col_vfx, "SM_FX_Kikay_PogFlashBurst", me_flash,
        [mat_flash_core, mat_prism_halo, mat_bokeh],
        loc=(-2.05, -5.20, 1.50), rot_deg=(0.0, 0.0, 16.0), cast_shadow=False,
    )

    me_scout = build_plane_scout_wave_mesh()
    ob_scout = spawn_obj(
        col_vfx, "SM_FX_Kikay_PlaneScoutWave", me_scout,
        [mat_chalk_rose, mat_gossip],
        loc=(2.10, -5.20, 0.000), rot_deg=(0.0, 0.0, -18.0), cast_shadow=False,
    )

    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Kikay_GroundPreviewRing", me_preview,
        [mat_chalk_rose, mat_prev_wash],
        loc=(0.00, -8.85, 0.000), rot_deg=(0.0, 0.0, 8.0), cast_shadow=False,
    )

    # Zone C (Quadrant 3 — GarterSnapRing right in front of 3m stretched Chinese Garter beside C07_Kikay!)
    me_snap = build_garter_snap_ring_mesh()
    ob_snap = spawn_obj(
        col_vfx, "SM_FX_Kikay_GarterSnapRing", me_snap,
        [mat_garter, mat_chalk_rose, mat_dust_puff],
        loc=(2.15, -0.42, 0.000), rot_deg=(0.0, 0.0, 12.0), cast_shadow=False,
    )

    prop_objs = [ob_pog, ob_plane, ob_garter, ob_peg]
    vfx_objs  = [ob_flash, ob_scout, ob_snap, ob_preview]

    # ------------------------------------------------------------------
    # 4. Stage Q3 3.0m Stretched Chinese Garter Tripwire (2 Pegs + 3 Tiled Links at Z=0.45m!)
    #    Uses linked-mesh stage instances in COL_Review_Stage so master props stay clean in COL_Props!
    # ------------------------------------------------------------------
    post_h = 0.4500 - PEG_EYELET_Z  # 0.3513m so peg brass eyelet ring centers at EXACT Z=0.4500m!
    me_post = build_stage_anchor_post_mesh(height=post_h)

    for tag, px, rz in [("L", 0.65, 0.0), ("R", 3.65, 0.0)]:
        spawn_obj(col_stage, f"Stage_AnchorPost_{tag}", me_post, [mat_stage_post],
                  loc=(px, 0.35, 0.000), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True)
        ob_sp = bpy.data.objects.new(f"Stage_Tripwire_Peg_{tag}", me_peg)
        col_stage.objects.link(ob_sp)
        ob_sp.location = Vector((px, 0.35, post_h))
        ob_sp.rotation_euler = Euler((0.0, 0.0, math.radians(rz)), 'XYZ')

    # 3 Tiled 1.000m Chinese Garter segments spanning X=[0.65..3.65] at EXACT Z=0.450m!
    for seg_i, sx in enumerate((1.15, 2.15, 3.15)):
        ob_sl = bpy.data.objects.new(f"Stage_Tripwire_Link_{seg_i + 1}", me_garter)
        col_stage.objects.link(ob_sl)
        ob_sl.location = Vector((sx, 0.35, 0.450))

    # Action showcase paper plane gliding gracefully over PlaneScoutWave in Q2 & Q4!
    ob_act_plane = bpy.data.objects.new("Stage_Action_PaperPlane", me_plane)
    col_stage.objects.link(ob_act_plane)
    ob_act_plane.location = Vector((2.10, -5.20, 0.90))
    ob_act_plane.rotation_euler = Euler((math.radians(-10.0), math.radians(14.0), math.radians(-125.0)), 'XYZ')
    ob_act_plane.scale = Vector((1.8, 1.8, 1.8))

    # ------------------------------------------------------------------
    # 5. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Close-Up Hero Props (HoloPog, PaperPlane with bow & flowing streamers, GarterPeg + ChineseGarterLink!)
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-9.50, -0.88, 0.48), target=(-9.50, 0.015, 0.046), lens=40.0,
    )
    # Panel 2 (Top-Right): Clean uncropped framing of PogFlashBurst + PlaneScoutWave + GroundPreviewRing!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_NaturalVFX",
        loc=(0.00, -16.40, 6.75), target=(0.05, -6.95, 0.34), lens=32.5,
    )
    # Panel 3 (Bottom-Left): Balanced hero view of C07_Kikay beside 3m stretched Chinese Garter tripwire + GarterSnapRing!
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_KikayAndTripwire",
        loc=(1.05, -3.98, 1.26), target=(1.58, -0.05, 0.42), lens=31.0,
    )
    # Panel 4 (Bottom-Right): Unobstructed TPS Daylight Overview framing Kikay, Tripwire & ALL 4 VFX 100% uncropped!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(-0.95, -15.80, 5.75), target=(0.55, -5.05, 0.42), lens=26.5,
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

    # 7. Programmatic Mesh Census (ALL 4 Solid Props 0/0/0/0/0 + Clean Organic VFX!)
    run_mesh_census(prop_objs, vfx_objs)

    # 8. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 9. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: HERO PROPS - HOLO POG + PAPER PLANE + PEG + GARTER CHAIN"),
            (cam2, "2: POG FLASH BURST + PLANE SCOUT WAVE + GROUND PREVIEW"),
            (cam3, "3: C07 KIKAY + 3M CHINESE GARTER TRIPWIRE + SNAP RING"),
            (cam4, "4: SUNLIT BRANCH STREET - TPS FULL KIKAY KIT OVERVIEW"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C07_Kikay_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],        "1: HERO PROPS - HOLO POG + PAPER PLANE + PEG + GARTER CHAIN"),
        (bpy.data.objects["CAM_QA_2_NaturalVFX"],       "2: POG FLASH BURST + PLANE SCOUT WAVE + GROUND PREVIEW"),
        (bpy.data.objects["CAM_QA_3_KikayAndTripwire"], "3: C07 KIKAY + 3M CHINESE GARTER TRIPWIRE + SNAP RING"),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"],   "4: SUNLIT BRANCH STREET - TPS FULL KIKAY KIT OVERVIEW"),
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
        build_kikay_props_vfx_master(render_qa_path=args.render_qa)
