"""
C06_Paeng (Defender — Gagamba / Tumbang Preso / Bahay-Bahayan)
Authentic Filipino Props & Natural Street-Game VFX Master Builder
Blender 5.3.0 EEVEE / AgX — Tactile Filipino Street Craft, ZERO Sharp Polygons, ZERO AI Slop!

Builds 4 Watertight Authentic Filipino Hero Props (nonmanifold=0, flipped=0, loose=0, degen=0,
selfhit=0, ngons=0, clean UV0 [0..1]) + 4 Organic Zero-Sharp-Polygon Natural VFX Meshes (loose=0,
degen=0, ngons=0, clean UV0 [0..1]) staged alongside C06_Paeng on sunlit Escolta/BRANCH concrete:

Hero Props (Watertight Manifold — 0/0/0/0/0 Mesh Census!):
  1. SM_Prop_GagambaMatchbox (~0.130m L x 0.088m W x 0.150m H, origin bottom-center Z=0.000m):
     Authentic Philippine posporo matchbox — beveled red-gold-cream outer sleeve (MatchboxCover),
     partially slid inner cream cardboard drawer (MatchboxTray) with a sculpted dark green tropical
     leaf pad inside (LeafPad), angled coconut palm midrib tingting stick (TingtingStick), and an
     unmistakable stylized Filipino fighting orb-weaver spider (Neoscona punctigera gagamba):
     plump mottled russet-brown & amber-cream abdomen + cephalothorax + glossy bead eyes (GagambaBody)
     and 8 curved tapering segmented arachnid legs (GagambaLegs) gripping off the stick.
  2. SM_Prop_Tsinelas (~0.240m L x 0.105m W x 0.048m H, origin at center (0,0,0) for clean throwing spin):
     Iconic Filipino Spartan/Rambo rubber flip-flop slipper — anatomically contoured foot silhouette,
     upward toe rocker, crisp white foam top deck (TsinelasTop), deep cobalt-blue ribbed grip sole
     (TsinelasSole), and continuous watertight Y-shaped royal-blue rubber strap with raised center
     crest (TsinelasStrap) seated cleanly inside recessed strap sockets.
  3. SM_Prop_LataCan (~0.095m dia x 0.118m H, origin base-center Z=0.000m):
     Classic Filipino evaporated milk tin can (lata) for Tumbang Preso — rolled brushed silver top
     and bottom chimes + stamped concentric lid rings (LataSteel), humorous concave side dent from
     previous slipper hits, and vintage red-cream-gold wrapped paper label band (LataLabel).
  4. SM_Prop_BahayCardboardWall (EXACT 6.000m X [-3..+3] x ~0.420m Y [-0.21..+0.21] x 3.000m Z [0..3],
     origin bottom-center (0,0,0), 3,000-7,500 tris):
     Joyful Filipino kids' Bahay-Bahayan corrugated cardboard street-fort barricade — 3 sturdy taped
     appliance-box wall panels separated by crisp 4mm seams, central gabled roof crest reaching 3.000m,
     recessed capiz cutout windows & arched playhouse doorway backed with dark cardboard (CardboardDark),
     propped-open angled corrugated shutters, thick diagonal pale cream masking tape strips (MaskingTape),
     and cheerful kid-drawn crayon bahay kubo planks, sun, gumamela flowers & capiz grids
     (CrayonRed, CrayonYellow, CrayonBlue) visible on both sides.

Organic Sunlit-BRANCH Natural VFX Meshes (ZERO sharp spikes/shards!):
  5. SM_FX_Paeng_GagambaWebWatch (2.0m unit radius grounded at Z=0.015m -> 6.0m in Unity):
     Delicate organic gossamer spider-silk radial strands & 4 catenary-sagging concentric silk loops
     (SilkThread), glowing amber dewdrop beads at web nodes (AmberDew), and subtle soft chalk boundary
     ring (ChalkAmberRing) with smooth vertex-color alpha fade (Col).
  6. SM_FX_Paeng_TumbangBurst (2.0m unit radius grounded at Z=0.0m -> 3.0m in Unity):
     Explosive organic Tumbang Preso impact burst — billowing street-dust cloud torus of 14 overlapping
     smooth multi-lobe cloudlets (DustCloud), crisp hand-drawn orange-ochre chalk impact ring
     (ChalkOrangeRing), and 2 smooth curved kinetic air-gust ribbons sweeping outward (KineticAirSweep).
  7. SM_FX_Paeng_CardboardDustRise (6.0m wide along X x 0.65m tall grounded at Z=0.0m):
     Line of 16 soft organic billowing street-dust puffs (DustCloud) & powdery chalk-line scuffs
     (ChalkCreamLine) flanking the 6.0m cardboard barricade footprint.
  8. SM_FX_Paeng_GroundPreviewRing (2.0m unit radius grounded at Z=0.015m):
     Clean dual-band hand-drawn amber chalk circle (ChalkAmberRing) + seamless translucent sunlit
     ground wash disc (PreviewWash) for live placement previews.

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - mesh.set_sharp_from_angle(angle)
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Master .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_paeng_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend (Metal GPU):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \\
      --python build_paeng_props_vfx.py -- --render-only --render-qa /path/to/paeng_vfx_qa.png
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
PAENG_DIR = os.path.join(BASE_DIR, "final characters", "C06_Paeng")
PAENG_BLEND = os.path.join(PAENG_DIR, "C06_Paeng.blend")
PAENG_TEX_DIR = os.path.join(PAENG_DIR, "Textures")
OUT_BLEND = os.path.join(PAENG_DIR, "C06_Paeng_Props_VFX_Master.blend")

# Hero Prop 1: Articulated Gagamba Matchbox Kit (Metres, origin bottom-center Z=0.000m)
MB_SLEEVE_X0 = -56.0 * MM
MB_SLEEVE_X1 =  22.0 * MM   # 78.0mm long posporo sleeve
MB_SLEEVE_HY =  41.5 * MM   # 83.0mm wide sleeve
MB_SLEEVE_H  =  32.0 * MM   # 32.0mm tall sleeve
MB_SLEEVE_WT =   2.2 * MM   # 2.2mm sturdy cardboard sleeve thickness
MB_TRAY_X0   = -22.0 * MM
MB_TRAY_X1   =  68.0 * MM   # 90.0mm inner tray slid +46mm open -> slides along X in Unity!
MB_TRAY_HY   =  37.7 * MM   # 1.6mm air clearance from sleeve inner wall (39.3mm)
MB_TRAY_Z0   =   3.8 * MM   # 1.6mm air clearance above sleeve inner floor (2.2mm)
MB_TRAY_Z1   =  28.2 * MM   # 1.6mm air clearance below sleeve inner roof (29.8mm)
MB_TRAY_WT   =   2.2 * MM
TINGTING_LEN = 136.0 * MM   # Coconut midrib stick length along local +Z
TINGTING_BASE = (36.0 * MM, -3.0 * MM, 19.0 * MM)  # Stick base pivot inside open tray (clear above leaf!)
TINGTING_TILT_DEG = (3.5, 13.0, 0.0)               # Natural outward-upward lean from open posporo drawer!
SPIDER_STICK_Z = 94.0 * MM                         # Rest perch height along stick local +Z (scuttles 34..122mm!)
SPIDER_BELLY_OFFSET_Y = -11.6 * MM                 # Dorsal-outward clearance along stick -Y (>=2.2mm clear of stick!)
SPIDER_SHOULDER_Z = 7.4 * MM                       # Front-leg (Pairs I & II) articulation joint along spider +Z!

# Hero Prop 2: SM_Prop_Tsinelas Dimensions (Metres, origin at center (0,0,0))
TSIN_LEN     = 240.0 * MM   # 0.240m length along Y [-0.120, +0.120]
TSIN_WID     = 105.0 * MM   # 0.105m width along X [-0.0525, +0.0525]
TSIN_HGT     =  48.0 * MM   # 0.048m total height along Z [-0.024, +0.024]
TSIN_SOLE_Z0 = -24.0 * MM
TSIN_SOLE_T  =   9.2 * MM   # Cobalt-blue bottom rubber sole thickness
TSIN_TOP_T   =   6.8 * MM   # Crisp white foam top deck thickness (total footbed = 16.0mm)

# Hero Prop 3: SM_Prop_LataCan Dimensions (Metres, origin base-center Z=0.000m)
LATA_RAD     =  47.5 * MM   # 95.0mm (0.095m) outer rolled rim diameter
LATA_HGT     = 118.0 * MM   # 118.0mm (0.118m) tall

# Hero Prop 4: SM_Prop_BahayCardboardWall EXACT Dimensions (Metres, origin bottom-center (0,0,0))
WALL_HALF_W  = 3.000        # EXACT 6.000m wide along X [-3.000, +3.000]
WALL_HGT     = 3.000        # EXACT 3.000m tall along Z [0.000, +3.000]
WALL_HALF_T  = 0.210        # ~0.420m thick along Y [-0.210, +0.210]
WALL_CORE_HY = 0.142        # Main corrugated appliance-box panel half-thickness
WALL_SEAM    = 0.004        # Clean 4mm separation between the 3 panels (ZERO self-hits!)

# VFX Dimension Baselines (Metres)
VFX_UNIT_R   = 2.000        # 2.0m unit radius for WebWatch (6m in Unity), TumbangBurst (3m), PreviewRing
DUST_RISE_W  = 6.000        # 6.0m wide along X matching SM_Prop_BahayCardboardWall
DUST_RISE_H  = 0.650        # 0.65m tall billowing dust puffs

# Paeng Signature Linear-RGB Palette (calibrated for Blender 5.3 AgX on sunlit Manila concrete!)
COL_POSPORO_RED    = (0.640, 0.036, 0.028)  # Authentic Filipino posporo crimson-red cover
COL_POSPORO_GOLD   = (0.940, 0.560, 0.035)  # Warm golden-yellow matchbox accent & border
COL_POSPORO_CREAM  = (0.930, 0.855, 0.680)  # Vintage warm off-white posporo label paper
COL_STRIKER_RUST   = (0.190, 0.045, 0.022)  # Dark chestnut-red phosphorus striker strip
COL_TRAY_CREAM     = (0.815, 0.725, 0.545)  # Natural uncoated inner cardboard matchbox tray
COL_LEAF_DARK      = (0.045, 0.185, 0.035)  # Lush dark green gumamela/santol leaf pad
COL_LEAF_VEIN      = (0.140, 0.340, 0.065)  # Fresh midrib leaf vein highlight
COL_TINGTING_STRAW = (0.760, 0.545, 0.165)  # Sun-dried warm golden-straw coconut midrib

COL_GAGAMBA_RUSSET = (0.310, 0.110, 0.028)  # Neoscona punctigera warm russet-chestnut abdomen
COL_GAGAMBA_DARK   = (0.075, 0.030, 0.012)  # Rich chocolate-brown spider folium & leg bands
COL_GAGAMBA_AMBER  = (0.860, 0.520, 0.125)  # Pale amber-cream dorsal leaf-chevron markings
COL_GAGAMBA_EYE    = (0.012, 0.010, 0.014)  # Glossy obsidian bead eyes

COL_TSIN_WHITE     = (0.945, 0.945, 0.925)  # Crisp Spartan/Rambo white rubber foam top deck
COL_TSIN_COBALT    = (0.022, 0.115, 0.485)  # Iconic deep cobalt-blue rubber sole
COL_TSIN_ROYAL     = (0.035, 0.190, 0.720)  # Vibrant royal-blue arched Y-strap

COL_LATA_TIN       = (0.760, 0.780, 0.810)  # Brushed silver tinplate steel
COL_LATA_RED       = (0.680, 0.032, 0.026)  # Vintage evaporated milk label crimson
COL_LATA_CREAM     = (0.945, 0.885, 0.720)  # Warm vintage milk-can cream center band
COL_LATA_GOLD      = (0.910, 0.580, 0.055)  # Golden pinstripe accent on vintage milk label

COL_KRAFT_LIGHT    = (0.640, 0.435, 0.220)  # Warm sunlit corrugated shipping-box tan kraft cardboard
COL_KRAFT_DARK     = (0.440, 0.275, 0.128)  # Creased kraft shadow & corrugation flute shade
COL_CARDBOARD_DEEP = (0.055, 0.032, 0.016)  # Dark shadow-box recessed interior backing
COL_MASKING_TAPE   = (0.940, 0.885, 0.715)  # Pale cream textured masking tape strips
COL_CRAYON_RED     = (0.810, 0.058, 0.048)  # Kid-drawn waxy crimson gumamela crayon
COL_CRAYON_YELLOW  = (0.990, 0.700, 0.028)  # Kid-drawn waxy sunlit-yellow sun crayon
COL_CRAYON_BLUE    = (0.045, 0.245, 0.810)  # Kid-drawn waxy cobalt-blue capiz/plank crayon

COL_SILK_IVORY     = (0.990, 0.925, 0.660)  # Delicate warm ivory-gold spider silk
COL_AMBER_DEW      = (1.000, 0.540, 0.025)  # Glistening golden-amber dewdrop bead
COL_CHALK_AMBER    = (0.920, 0.440, 0.020)  # Rich sunlit amber-gold street chalk (tisa)
COL_CHALK_ORANGE   = (0.920, 0.225, 0.018)  # Vibrant orange-ochre Tumbang Preso impact chalk
COL_CHALK_CREAM    = (0.985, 0.945, 0.830)  # Crisp powdery white-cream Manila street chalk
COL_DUST_TERRA     = (0.660, 0.360, 0.165)  # Warm sunlit Manila terracotta street-dust underside
COL_DUST_CREAM     = (0.975, 0.900, 0.750)  # Luminous sunlit cream street-dust crown
COL_AIR_GOLD       = (0.990, 0.680, 0.180)  # Smooth sunlit amber-cream kinetic gust sweep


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


def compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)), roll_rad_fn=None):
    """Build smooth parallel-transport continuous (pos, side, norm, u) frames along a 3D curve."""
    n = len(pts)
    tangents = []
    for i in range(n):
        p_prev = pts[max(0, i - 1)]
        p_next = pts[min(n - 1, i + 1)]
        t = p_next - p_prev
        if t.length < 1e-7:
            t = Vector((0.0, 0.0, 1.0))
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
        u = i / float(max(1, n - 1))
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


def add_closed_tube(bm, uv_layer, col_layer, pts, radii, n_sides=8,
                    mat_idx=0, vcol_fn=None, cap_scale=0.65, ref_up=Vector((0.0, 0.0, 1.0))):
    """
    Build a 100% watertight smooth closed tube along 3D curve `pts` with per-station `radii`
    and softly rounded dome caps at both ends (ZERO sharp cones, ZERO self-intersections!).
    """
    frames = compute_frames_from_pts(pts, ref_up=ref_up)
    rings = []
    for idx, ((pos, sd, nm, u), rad) in enumerate(zip(frames, radii)):
        ring = []
        for k in range(n_sides):
            th = (k / float(n_sides)) * 2.0 * math.pi
            pt = pos + (sd * math.cos(th) + nm * math.sin(th)) * rad
            ring.append(bm.verts.new(pt))
        rings.append((ring, u, pos, sd, nm, rad))

    # Start dome cap
    p0, sd0, nm0, _ = frames[0]
    t0 = (pts[1] - pts[0]).normalized()
    v_cap0 = bm.verts.new(p0 - t0 * (radii[0] * cap_scale))
    r0, u0 = rings[0][0], rings[0][1]
    vc0 = vcol_fn(0.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((v_cap0, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (s0 + s1), 0.0), (s1, 0.04), (s0, 0.04)],
                         vcol=vc0, smooth=True, mat_idx=mat_idx)

    # Side quad bands
    for ri in range(len(rings) - 1):
        ra, ua = rings[ri][0], rings[ri][1]
        rb, ub = rings[ri + 1][0], rings[ri + 1][1]
        um = 0.5 * (ua + ub)
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            vc = vcol_fn(um, 0.5 * (s0 + s1)) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, lerp(0.04, 0.96, ua)), (s1, lerp(0.04, 0.96, ua)),
                              (s1, lerp(0.04, 0.96, ub)), (s0, lerp(0.04, 0.96, ub))],
                             vcol=vc, smooth=True, mat_idx=mat_idx)

    # End dome cap
    pl, sdl, nml, _ = frames[-1]
    tl = (pts[-1] - pts[-2]).normalized()
    v_cap1 = bm.verts.new(pl + tl * (radii[-1] * cap_scale))
    rl = rings[-1][0]
    vc1 = vcol_fn(1.0, 0.0) if vcol_fn else (1.0, 1.0, 1.0, 1.0)
    for k in range(n_sides):
        kn = (k + 1) % n_sides
        s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
        f = bm.faces.new((rl[k], rl[kn], v_cap1))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(s0, 0.96), (s1, 0.96), (0.5 * (s0 + s1), 1.0)],
                         vcol=vc1, smooth=True, mat_idx=mat_idx)


def add_beveled_box(bm, uv_layer, col_layer, center, half_extents, rot_mat=None,
                    bevel=0.002, mat_idx=0, vcol=(1.0, 1.0, 1.0, 1.0), smooth=False, simple=False):
    """
    Build a 100% watertight crisp beveled box (24 tris when simple/small bevel, 80 tris full chamfer;
    ZERO degenerate faces, ZERO self-intersections!).
    """
    hx, hy, hz = half_extents
    b = min(bevel, hx * 0.38, hy * 0.38, hz * 0.38)
    if rot_mat is None:
        rot_mat = Matrix.Identity(3)

    def ring_pts(rx, ry, z):
        cx = max(1e-5, rx - b)
        cy = max(1e-5, ry - b)
        return [
            Vector(( cx, -ry, z)),
            Vector(( rx, -cy, z)),
            Vector(( rx,  cy, z)),
            Vector(( cx,  ry, z)),
            Vector((-cx,  ry, z)),
            Vector((-rx,  cy, z)),
            Vector((-rx, -cy, z)),
            Vector((-cx, -ry, z)),
        ]

    if simple or b <= 0.0025:
        ix, iy = max(1e-5, hx - b), max(1e-5, hy - b)
        iz = max(1e-5, hz - b)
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

        # Bottom cap
        r0 = rings[0][0]
        f_bot = bm.faces.new((r0[0], r0[3], r0[2], r0[1]))
        _set_face_uv_col(f_bot, uv_layer, col_layer, [(0.1, 0.1), (0.1, 0.9), (0.9, 0.9), (0.9, 0.1)],
                         vcol=vcol, smooth=smooth, mat_idx=mat_idx)
        # Side bands
        for ri in range(3):
            ra, va = rings[ri]
            rb, vb = rings[ri + 1]
            for k in range(4):
                kn = (k + 1) % 4
                u0, u1 = k / 4.0, (k + 1) / 4.0
                f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
                _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                                 vcol=vcol, smooth=smooth, mat_idx=mat_idx)
        # Top cap
        rl = rings[-1][0]
        f_top = bm.faces.new((rl[0], rl[1], rl[2], rl[3]))
        _set_face_uv_col(f_top, uv_layer, col_layer, [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)],
                         vcol=vcol, smooth=smooth, mat_idx=mat_idx)
        return

    # Full 8-sided chamfered solid box (zero n-gons: top/bottom caps triangulated cleanly around center vert!)
    ix, iy = max(1e-5, hx - b), max(1e-5, hy - b)
    iz = max(1e-5, hz - b)
    z_layers = [
        (-hz, ix, iy, 0.05),
        (-iz, hx, hy, 0.25),
        ( iz, hx, hy, 0.75),
        ( hz, ix, iy, 0.95),
    ]
    rings = []
    for zz, rx, ry, v_uv in z_layers:
        pts_loc = ring_pts(rx, ry, zz)
        rings.append(([bm.verts.new(center + (rot_mat @ p)) for p in pts_loc], v_uv))

    v_bot = bm.verts.new(center + (rot_mat @ Vector((0.0, 0.0, -hz))))
    v_top = bm.verts.new(center + (rot_mat @ Vector((0.0, 0.0,  hz))))
    r0 = rings[0][0]
    for k in range(8):
        kn = (k + 1) % 8
        u0, u1 = k / 8.0, (k + 1) / 8.0
        f = bm.faces.new((v_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.5), (u1, 0.05), (u0, 0.05)],
                         vcol=vcol, smooth=smooth, mat_idx=mat_idx)

    for ri in range(3):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        for k in range(8):
            kn = (k + 1) % 8
            u0, u1 = k / 8.0, (k + 1) / 8.0
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vcol, smooth=smooth, mat_idx=mat_idx)

    rl = rings[-1][0]
    for k in range(8):
        kn = (k + 1) % 8
        u0, u1 = k / 8.0, (k + 1) / 8.0
        f = bm.faces.new((rl[k], rl[kn], v_top))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.95), (u1, 0.95), (0.5, 0.5)],
                         vcol=vcol, smooth=smooth, mat_idx=mat_idx)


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


def add_cupped_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                      vcol=(1.0, 1.0, 1.0, 1.0), mat_idx=0):
    """Silky 3-vert-wide (2 cross-quads) gently cupped 3D air-gust ribbon with clean UV0 [0..1]."""
    rings = []
    for (pos, w_dir, n_dir, u), w, cup in zip(spine_frames, widths, cup_depths):
        hw = max(0.006, w * 0.5)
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


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.085, z=0.015,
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
                           lobe_amp=0.14, seed=1.0, n_rad=10, n_rings=4,
                           mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None):
    """Soft organic rounded multi-lobe billowing dust cloudlet (ZERO sharp spikes!)."""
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


def add_filled_radial_disc(bm, uv_layer, col_layer, center_xy, r_out, z=0.012,
                           n_seg=32, n_rings=3, mat_idx=0, vcol=(1, 1, 1, 1)):
    """Seamless filled ground wash disc (ZERO center donut hole!) with radial UV0 [0..1]."""
    cx, cy = center_xy
    vc = bm.verts.new(Vector((cx, cy, z)))
    rings = []
    for ri in range(1, n_rings + 1):
        rf = ri / float(n_rings)
        rr = r_out * rf
        ring = []
        for k in range(n_seg):
            th = (k / float(n_seg)) * 2.0 * math.pi
            ring.append(bm.verts.new(Vector((cx + math.cos(th) * rr, cy + math.sin(th) * rr, z))))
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
# HERO PROP 1: SM_Prop_GagambaMatchbox (Posporo + Leaf + Tingting + Gagamba!)
# ---------------------------------------------------------------------------
def _rounded_rect_yz(hy, z0, z1, r_corner):
    """Return 20 CCW (y, z) points around a softly rounded rectangle with subdivided top/bottom edges."""
    zc = 0.5 * (z0 + z1)
    hz = 0.5 * (z1 - z0)
    r = min(r_corner, hy * 0.35, hz * 0.35)
    iy, iz = hy - r, hz - r
    pts = []
    # Top edge: right-to-left (3 inner subdivisions so posporo top label border is crisp!)
    pts.append(( iy, zc + hz))
    pts.append(( 0.55 * iy, zc + hz))
    pts.append(( 0.0,       zc + hz))
    pts.append((-0.55 * iy, zc + hz))
    pts.append((-iy, zc + hz))
    # Top-left corner
    for a in (120.0, 150.0):
        ar = math.radians(a)
        pts.append((-iy + r * math.cos(ar), zc + iz + r * math.sin(ar)))
    # Left (-Y) side wall (striker band!)
    pts.append((-hy, zc + iz))
    pts.append((-hy, zc + 0.36 * iz))
    pts.append((-hy, zc - 0.36 * iz))
    pts.append((-hy, zc - iz))
    # Bottom-left corner
    for a in (210.0, 240.0):
        ar = math.radians(a)
        pts.append((-iy + r * math.cos(ar), zc - iz + r * math.sin(ar)))
    # Bottom edge
    pts.append((-iy, zc - hz))
    pts.append(( 0.0, zc - hz))
    pts.append(( iy, zc - hz))
    # Bottom-right corner
    for a in (300.0, 330.0):
        ar = math.radians(a)
        pts.append(( iy + r * math.cos(ar), zc - iz + r * math.sin(ar)))
    # Right (+Y) side wall (striker band!)
    pts.append(( hy, zc - iz))
    pts.append(( hy, zc - 0.36 * iz))
    pts.append(( hy, zc + 0.36 * iz))
    pts.append(( hy, zc + iz))
    # Top-right corner
    for a in (30.0, 60.0):
        ar = math.radians(a)
        pts.append(( iy + r * math.cos(ar), zc + iz + r * math.sin(ar)))
    return pts


def _posporo_cover_vcol(x, y, z, is_inner):
    """Authentic Philippine posporo matchbox cover graphics via rich Col vertex colors."""
    if is_inner:
        return (*lerp_rgb(COL_TRAY_CREAM, COL_KRAFT_DARK, 0.35), 1.0)
    # Normalize along sleeve length u_x in [0..1]
    ux = clamp((x - MB_SLEEVE_X0) / (MB_SLEEVE_X1 - MB_SLEEVE_X0), 0.0, 1.0)
    # Narrow sides (±Y) carry classic reddish-brown phosphorus striker strip!
    if abs(y) >= MB_SLEEVE_HY - 1.5 * MM:
        zc = 0.5 * MB_SLEEVE_H
        if abs(z - zc) < 7.8 * MM and 0.06 < ux < 0.94:
            return (*COL_STRIKER_RUST, 1.0)
        return (*COL_POSPORO_CREAM, 1.0)
    # Top & Bottom main label faces: iconic crimson-red border + golden inner stripe + warm cream medallion!
    ay = abs(y) / MB_SLEEVE_HY
    if ux < 0.12 or ux > 0.88 or ay > 0.78:
        return (*COL_POSPORO_RED, 1.0)
    if ux < 0.21 or ux > 0.79 or ay > 0.58:
        return (*COL_POSPORO_GOLD, 1.0)
    # Center emblem crest: golden-red Filipino posporo center star stripe on warm vintage cream!
    if abs(ux - 0.50) < 0.10 and ay < 0.28:
        return (*COL_POSPORO_RED, 1.0)
    return (*COL_POSPORO_CREAM, 1.0)


def build_gagamba_sleeve_mesh(name="ME_SM_Prop_GagambaMatchbox"):
    """
    Authentic Philippine posporo matchbox outer sleeve (grounded bottom-center Z=0.000m):
      - Material slots: 0: MatchboxCover
      - 100% watertight manifold genus-1 sleeve (0/0/0/0/0 Mesh Census!).
      - Paired with SM_Prop_GagambaDrawer, SM_Prop_GagambaStick, SM_Prop_GagambaSpider,
        and SM_Prop_GagambaFrontLegs for live articulated Filipino Sabong ng Gagamba animation!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    prof_out = _rounded_rect_yz(MB_SLEEVE_HY, 0.0, MB_SLEEVE_H, 2.2 * MM)
    prof_in  = _rounded_rect_yz(MB_SLEEVE_HY - MB_SLEEVE_WT, MB_SLEEVE_WT, MB_SLEEVE_H - MB_SLEEVE_WT, 1.2 * MM)
    n_p = len(prof_out)
    assert len(prof_in) == n_p

    x0, x1 = MB_SLEEVE_X0, MB_SLEEVE_X1
    outer_xs = [lerp(x0 + 0.8 * MM, x1 - 0.8 * MM, i / 8.0) for i in range(9)]
    sleeve_stations = []
    sleeve_stations.append((x0, prof_out, False, 0.02))
    for idx_x, xx in enumerate(outer_xs):
        sleeve_stations.append((xx, prof_out, False, lerp(0.05, 0.55, idx_x / 8.0)))
    sleeve_stations.append((x1, prof_out, False, 0.58))
    prof_mid = [(0.5 * (po[0] + pi[0]), 0.5 * (po[1] + pi[1])) for po, pi in zip(prof_out, prof_in)]
    sleeve_stations.append((x1 + 0.4 * MM, prof_mid, False, 0.61))
    sleeve_stations.append((x1, prof_in, True, 0.64))
    sleeve_stations.append((0.5 * (x0 + x1), prof_in, True, 0.80))
    sleeve_stations.append((x0, prof_in, True, 0.94))
    sleeve_stations.append((x0 - 0.4 * MM, prof_mid, False, 0.98))

    s_rings = []
    for xx, prof, is_in, v_uv in sleeve_stations:
        ring = [bm.verts.new(Vector((xx, py, pz))) for (py, pz) in prof]
        s_rings.append((ring, xx, prof, is_in, v_uv))

    n_st = len(s_rings)
    for ri in range(n_st):
        rn = (ri + 1) % n_st
        ra, xa, pa, ina, va = s_rings[ri]
        rb, xb, pb, inb, vb = s_rings[rn]
        vb_use = 1.0 if rn == 0 else vb
        xm = 0.5 * (xa + xb)
        is_in_f = ina and inb
        for k in range(n_p):
            kn = (k + 1) % n_p
            u0, u1 = k / float(n_p), (k + 1) / float(n_p)
            ym = 0.25 * (pa[k][0] + pa[kn][0] + pb[kn][0] + pb[k][0])
            zm = 0.25 * (pa[k][1] + pa[kn][1] + pb[kn][1] + pb[k][1])
            vc = _posporo_cover_vcol(xm, ym, zm, is_in_f)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb_use), (u0, vb_use)],
                             vcol=vc, smooth=False, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


def build_gagamba_drawer_mesh(name="ME_SM_Prop_GagambaDrawer"):
    """
    Sliding inner posporo cardboard tray + sculpted dark green gumamela leaf pad:
      - Origin at matchbox base (0,0,0) in open rest pose; slides cleanly along X!
      - Material slots: 0: MatchboxTray, 1: LeafPad
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    def rect_xy(xa, xb, hy, r_c):
        cx = 0.5 * (xa + xb)
        hx = 0.5 * (xb - xa)
        r = min(r_c, hx * 0.3, hy * 0.3)
        ix, iy = hx - r, hy - r
        pts = []
        corners = [
            ( cx + ix, -iy, -90.0,   0.0),
            ( cx + ix,  iy,   0.0,  90.0),
            ( cx - ix,  iy,  90.0, 180.0),
            ( cx - ix, -iy, 180.0, 270.0),
        ]
        for ccx, ccy, a0, a1 in corners:
            for j in range(3):
                ar = math.radians(lerp(a0, a1, j / 2.0))
                pts.append((ccx + r * math.cos(ar), ccy + r * math.sin(ar)))
        return pts

    tx0, tx1 = MB_TRAY_X0, MB_TRAY_X1
    thy = MB_TRAY_HY
    tz0, tz1 = MB_TRAY_Z0, MB_TRAY_Z1
    tw = MB_TRAY_WT

    tray_prof_out = rect_xy(tx0, tx1, thy, 1.4 * MM)
    tray_prof_lip = rect_xy(tx0 + 0.5 * tw, tx1 - 0.5 * tw, thy - 0.5 * tw, 1.0 * MM)
    tray_prof_in  = rect_xy(tx0 + tw, tx1 - tw, thy - tw, 0.8 * MM)
    n_tp = len(tray_prof_out)

    tray_layers = [
        (tz0,                 rect_xy(tx0 + 1.2 * MM, tx1 - 1.2 * MM, thy - 1.2 * MM, 1.0 * MM), 0.08, 0.82),
        (tz0 + 1.0 * MM,      tray_prof_out, 0.16, 0.92),
        (tz1 - 1.0 * MM,      tray_prof_out, 0.44, 0.98),
        (tz1,                 tray_prof_lip, 0.52, 1.00),
        (tz1 - 1.0 * MM,      tray_prof_in,  0.60, 0.90),
        (tz0 + tw + 1.0 * MM, tray_prof_in,  0.84, 0.78),
        (tz0 + tw,            rect_xy(tx0 + tw + 1.2 * MM, tx1 - tw - 1.2 * MM, thy - tw - 1.2 * MM, 0.6 * MM), 0.92, 0.72),
    ]
    t_rings = []
    for zz, prof, v_uv, shade in tray_layers:
        ring = [bm.verts.new(Vector((px, py, zz))) for (px, py) in prof]
        t_rings.append((ring, v_uv, shade))

    tcx = 0.5 * (tx0 + tx1)
    v_tbot = bm.verts.new(Vector((tcx, 0.0, tz0)))
    v_tin  = bm.verts.new(Vector((tcx, 0.0, tz0 + tw)))

    r0, v0, s0_sh = t_rings[0]
    vc_tb = (COL_TRAY_CREAM[0] * s0_sh, COL_TRAY_CREAM[1] * s0_sh, COL_TRAY_CREAM[2] * s0_sh, 1.0)
    for k in range(n_tp):
        kn = (k + 1) % n_tp
        u0, u1 = k / float(n_tp), (k + 1) / float(n_tp)
        f = bm.faces.new((v_tbot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.02), (u1, v0), (u0, v0)],
                         vcol=vc_tb, smooth=False, mat_idx=0)

    for ri in range(len(t_rings) - 1):
        ra, va, sa = t_rings[ri]
        rb, vb, sb = t_rings[ri + 1]
        sm = 0.5 * (sa + sb)
        vc = (COL_TRAY_CREAM[0] * sm, COL_TRAY_CREAM[1] * sm, COL_TRAY_CREAM[2] * sm, 1.0)
        for k in range(n_tp):
            kn = (k + 1) % n_tp
            u0, u1 = k / float(n_tp), (k + 1) / float(n_tp)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=False, mat_idx=0)

    rl, vl, sl_sh = t_rings[-1]
    vc_ti = (COL_TRAY_CREAM[0] * sl_sh, COL_TRAY_CREAM[1] * sl_sh, COL_TRAY_CREAM[2] * sl_sh, 1.0)
    for k in range(n_tp):
        kn = (k + 1) % n_tp
        u0, u1 = k / float(n_tp), (k + 1) / float(n_tp)
        f = bm.faces.new((rl[k], rl[kn], v_tin))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, vl), (u1, vl), (0.5, 0.98)],
                         vcol=vc_ti, smooth=False, mat_idx=0)

    # Sculpted Dark Green Leaf Pad Inside Exposed Open Tray (mat_idx=1 LeafPad)
    leaf_cx, leaf_cy, leaf_z0 = 42.8 * MM, 1.5 * MM, 9.6 * MM
    n_la = 16
    leaf_rings_top = []
    leaf_rings_bot = []

    def leaf_xy(r_f, th):
        c, s = math.cos(th), math.sin(th)
        w_mod = 1.0 + 0.16 * c - 0.10 * math.cos(2.0 * th)
        lx = 18.2 * MM * r_f * c * w_mod
        ly = 27.0 * MM * r_f * s * (0.94 - 0.18 * c)
        ca, sa = math.cos(math.radians(16.0)), math.sin(math.radians(16.0))
        wx = leaf_cx + lx * ca - ly * sa
        wy = leaf_cy + lx * sa + ly * ca
        cup_z = 3.8 * MM * (r_f ** 1.5) * (0.45 + 0.55 * (s * s))
        return wx, wy, cup_z

    v_ltop_c = bm.verts.new(Vector((leaf_cx, leaf_cy, leaf_z0 + 1.8 * MM)))
    v_lbot_c = bm.verts.new(Vector((leaf_cx, leaf_cy, leaf_z0)))
    for rf in (0.55, 0.96):
        rt, rb = [], []
        for k in range(n_la):
            th = (k / float(n_la)) * 2.0 * math.pi
            wx, wy, cz = leaf_xy(rf, th)
            thick = 1.7 * MM if rf < 0.8 else 1.2 * MM
            rt.append(bm.verts.new(Vector((wx, wy, leaf_z0 + cz + thick))))
            rb.append(bm.verts.new(Vector((wx, wy, leaf_z0 + cz))))
        leaf_rings_top.append((rt, rf))
        leaf_rings_bot.append((rb, rf))

    leaf_rim = []
    for k in range(n_la):
        th = (k / float(n_la)) * 2.0 * math.pi
        wx, wy, cz = leaf_xy(1.0, th)
        leaf_rim.append(bm.verts.new(Vector((wx, wy, leaf_z0 + cz + 0.6 * MM))))

    vc_midrib = (*COL_LEAF_VEIN, 1.0)
    vc_blade  = (*COL_LEAF_DARK, 1.0)
    rt0, rt1 = leaf_rings_top[0][0], leaf_rings_top[1][0]
    rb0, rb1 = leaf_rings_bot[0][0], leaf_rings_bot[1][0]
    for k in range(n_la):
        kn = (k + 1) % n_la
        a0, a1 = (k / float(n_la)) * 2.0 * math.pi, ((k + 1) / float(n_la)) * 2.0 * math.pi
        f = bm.faces.new((v_ltop_c, rt0[k], rt0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5, 0.5), (0.5 + 0.26 * math.cos(a0), 0.5 + 0.26 * math.sin(a0)),
                          (0.5 + 0.26 * math.cos(a1), 0.5 + 0.26 * math.sin(a1))],
                         vcol=[vc_midrib, vc_blade, vc_blade], smooth=True, mat_idx=1)
        f = bm.faces.new((rt0[k], rt1[k], rt1[kn], rt0[kn]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 + 0.26 * math.cos(a0), 0.5 + 0.26 * math.sin(a0)),
                          (0.5 + 0.46 * math.cos(a0), 0.5 + 0.46 * math.sin(a0)),
                          (0.5 + 0.46 * math.cos(a1), 0.5 + 0.46 * math.sin(a1)),
                          (0.5 + 0.26 * math.cos(a1), 0.5 + 0.26 * math.sin(a1))],
                         vcol=vc_blade, smooth=True, mat_idx=1)
        f = bm.faces.new((rt1[k], leaf_rim[k], leaf_rim[kn], rt1[kn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.1, 0.9), (0.1, 0.95), (0.9, 0.95), (0.9, 0.9)],
                         vcol=vc_blade, smooth=True, mat_idx=1)
        f = bm.faces.new((leaf_rim[k], rb1[k], rb1[kn], leaf_rim[kn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.1, 0.95), (0.1, 0.9), (0.9, 0.9), (0.9, 0.95)],
                         vcol=vc_blade, smooth=True, mat_idx=1)
        f = bm.faces.new((rb1[k], rb0[k], rb0[kn], rb1[kn]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.2, 0.2), (0.4, 0.2), (0.4, 0.4), (0.2, 0.4)],
                         vcol=vc_blade, smooth=True, mat_idx=1)
        f = bm.faces.new((v_lbot_c, rb0[kn], rb0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5, 0.5), (0.4, 0.4), (0.2, 0.4)],
                         vcol=vc_blade, smooth=True, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(48.0))
    return me


def build_gagamba_stick_mesh(name="ME_SM_Prop_GagambaStick"):
    """
    Authentic coconut-palm midrib tingting stick built cleanly along local +Z (0..136mm):
      - Pivot at exact base seat (0,0,0) so Unity can flex/tap it naturally while the spider
        scuttles along its local +Z (+Y in Unity!) axis without ever drifting off the stick!
      - Material slots: 0: TingtingStick
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_stick = 14
    stick_pts = []
    stick_rads = []
    for i in range(n_stick):
        u = i / float(n_stick - 1)
        # Subtle organic palm-midrib bow (<=1.8mm so spider tracks cleanly along axis!)
        sx = 1.6 * MM * math.sin(u * math.pi)
        sy = -0.9 * MM * math.sin(u * math.pi)
        sz = lerp(0.0, TINGTING_LEN, u)
        stick_pts.append(Vector((sx, sy, sz)))
        stick_rads.append(lerp(2.55 * MM, 1.30 * MM, u ** 0.82))

    def tingting_vcol(u, s):
        t = 0.20 + 0.80 * u
        base = lerp_rgb((0.440, 0.295, 0.085), COL_TINGTING_STRAW, t)
        stripe = 0.92 + 0.08 * math.sin(s * math.pi * 6.0 + u * 4.0)
        return (base[0] * stripe, base[1] * stripe, base[2] * stripe, 1.0)

    add_closed_tube(bm, uv_layer, col_layer, stick_pts, stick_rads,
                    n_sides=10, mat_idx=0, vcol_fn=tingting_vcol, cap_scale=0.80,
                    ref_up=Vector((1.0, 0.0, 0.0)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


def _gagamba_leg_vcol(u, s):
    """Authentic banded dark-chocolate & warm amber Neoscona punctigera arachnid leg rings!"""
    band = 0.5 + 0.5 * math.sin(u * math.pi * 6.0)
    c = lerp_rgb(COL_GAGAMBA_DARK, COL_GAGAMBA_AMBER, 0.22 + 0.56 * smoothstep(0.32, 0.78, band))
    return (*c, 1.0)


def _add_spider_leg_pairs(bm, uv_layer, col_layer, leg_defs, origin_shift=Vector((0, 0, 0)), mat_idx=0):
    """
    Helper building symmetrical pairs of smooth Catmull-Rom segmented arachnid legs in canonical
    spider-local space:
      +Z = forward/up the tingting stick
      -Y = dorsal back facing outward away from the stick
      +X = spider left, -X = spider right
    """
    def loc_pt(u_fwd, s_lat, d_up):
        # d_up is dorsal-outward (-Y in Blender local space)
        return Vector((s_lat, -d_up, u_fwd)) - origin_shift

    for sgn in (-1.0, 1.0):
        for p_idx, ctrl in enumerate(leg_defs):
            raw_pts = []
            for ci, c in enumerate(ctrl):
                asym_u = ((0.8 if (sgn > 0 and p_idx % 2 == 0) else -0.4) * MM) if ci >= 2 else 0.0
                raw_pts.append(loc_pt(c[0] * MM + asym_u, sgn * c[1] * MM, c[2] * MM))
            raw_r = [c[3] * MM for c in ctrl]
            smooth_pts = []
            smooth_r   = []
            n_sub = 11
            m = len(raw_pts) - 1
            for j in range(n_sub):
                t_g = (j / float(n_sub - 1)) * m
                i1 = min(m - 1, int(math.floor(t_g)))
                lt = t_g - i1
                p0 = raw_pts[max(0, i1 - 1)]
                p1 = raw_pts[i1]
                p2 = raw_pts[min(m, i1 + 1)]
                p3 = raw_pts[min(m, i1 + 2)]
                lt2, lt3 = lt * lt, lt * lt * lt
                pt = 0.5 * (
                    (2.0 * p1) + (-p0 + p2) * lt +
                    (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * lt2 +
                    (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * lt3
                )
                rr = lerp(raw_r[i1], raw_r[min(m, i1 + 1)], lt)
                u_norm = j / float(n_sub - 1)
                joint_bump = 1.0 + 0.14 * (math.sin(u_norm * math.pi * 4.0) ** 2) * (1.0 - 0.5 * u_norm)
                smooth_pts.append(pt)
                smooth_r.append(rr * joint_bump)

            add_closed_tube(bm, uv_layer, col_layer, smooth_pts, smooth_r,
                            n_sides=6, mat_idx=mat_idx, vcol_fn=_gagamba_leg_vcol,
                            cap_scale=0.85, ref_up=Vector((0.0, -1.0, 0.0)))


def build_gagamba_spider_mesh(name="ME_SM_Prop_GagambaSpider"):
    """
    Articulated Filipino fighting orb-weaver spider (Neoscona punctigera gagamba):
      - Canonical spider-local space:
          Origin (0,0,0) = belly/pedicel grip pivot
          +Z = forward/up the tingting stick (cephalothorax & glossy bead eyes at +Z)
          -Y = dorsal back facing outward away from stick (+Y = ventral belly toward stick)
      - Contains sculpted russet/amber folium abdomen + cephalothorax + 4 glossy bead eyes +
        chelicerae fangs (GagambaBody) AND gripping rear/mid legs Pair III & IV (GagambaLegs).
      - Pair I & II fighting/threat legs live in SM_Prop_GagambaFrontLegs pivoted at (0, 0, +7.4mm)
        so Unity independently rears & flutters them in authentic Sabong ng Gagamba threat posture!
      - Material slots: 0: GagambaBody, 1: GagambaLegs
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    def spider_pt(u_fwd, s_lat, d_up):
        return Vector((s_lat, -d_up, u_fwd))

    torso_stations = [
        (-13.8 * MM,  3.4 * MM,   3.0 * MM,  2.6 * MM,  0.4 * MM,  'ABD'),
        (-11.8 * MM,  6.8 * MM,   5.9 * MM,  5.0 * MM,  0.7 * MM,  'ABD'),
        ( -8.8 * MM,  9.8 * MM,   8.3 * MM,  6.6 * MM,  1.0 * MM,  'ABD'),
        ( -5.2 * MM, 10.8 * MM,   8.9 * MM,  7.1 * MM,  1.0 * MM,  'ABD'),  # plump derby Neoscona shoulders!
        ( -1.8 * MM,  9.4 * MM,   7.6 * MM,  6.2 * MM,  0.6 * MM,  'ABD'),
        (  0.9 * MM,  5.4 * MM,   4.4 * MM,  3.8 * MM,  0.2 * MM,  'ABD'),
        (  2.5 * MM,  2.4 * MM,   2.2 * MM,  2.0 * MM,  0.0 * MM,  'PED'),
        (  4.2 * MM,  5.0 * MM,   4.1 * MM,  3.6 * MM, -0.3 * MM,  'CEPH'),
        (  6.9 * MM,  6.5 * MM,   5.2 * MM,  4.5 * MM, -0.4 * MM,  'CEPH'),
        (  9.6 * MM,  6.0 * MM,   4.7 * MM,  4.2 * MM, -0.5 * MM,  'CEPH'),
        ( 11.7 * MM,  4.4 * MM,   3.4 * MM,  3.1 * MM, -0.6 * MM,  'CEPH'),
        ( 12.8 * MM,  2.2 * MM,   1.9 * MM,  1.8 * MM, -0.6 * MM,  'BROW'),
    ]
    n_tcirc = 16
    torso_rings = []
    for st_i, (uf, rx, rzu, rzd, dsh, tag) in enumerate(torso_stations):
        v_uv = (st_i + 1.0) / float(len(torso_stations) + 1)
        ring = []
        for k in range(n_tcirc):
            th = (k / float(n_tcirc)) * 2.0 * math.pi
            cs, sn = math.cos(th), math.sin(th)
            lat = cs * rx
            up = sn * (rzu if sn >= 0.0 else rzd) + dsh
            if tag == 'ABD' and sn > 0.0:
                up += 0.60 * MM * (sn ** 2) * math.cos(2.0 * th)
            uf_loc = (uf - 0.65 * MM) if (tag == 'BROW' and sn > 0.15 and abs(cs) > 0.35) else uf
            ring.append((bm.verts.new(spider_pt(uf_loc, lat, up)), uf, th, tag))
        torso_rings.append((ring, v_uv))

    v_rear = bm.verts.new(spider_pt(-14.8 * MM, 0.0, 0.2 * MM))
    v_brow = bm.verts.new(spider_pt( 13.3 * MM, 0.0, -0.6 * MM))

    def gagamba_body_vcol(uf, th, tag):
        sn = math.sin(th)
        cs = math.cos(th)
        if tag in ('CEPH', 'BROW'):
            c = lerp_rgb(COL_GAGAMBA_DARK, COL_GAGAMBA_RUSSET, 0.45 + 0.45 * clamp(sn, 0.0, 1.0))
            return (*c, 1.0)
        if tag == 'PED':
            return (*COL_GAGAMBA_DARK, 1.0)
        if sn > 0.20:
            u_norm = clamp((uf + 13.5 * MM) / (15.0 * MM), 0.0, 1.0)
            chev = math.sin(u_norm * math.pi * 4.5) * (1.0 - abs(cs) * 1.40)
            if abs(cs) < 0.30 and chev > -0.18:
                return (*COL_GAGAMBA_AMBER, 1.0)
            if 0.32 < abs(cs) < 0.64:
                return (*COL_GAGAMBA_DARK, 1.0)
            return (*COL_GAGAMBA_RUSSET, 1.0)
        return (*lerp_rgb(COL_GAGAMBA_DARK, COL_GAGAMBA_RUSSET, 0.35), 1.0)

    r0, v0 = torso_rings[0]
    for k in range(n_tcirc):
        kn = (k + 1) % n_tcirc
        u0, u1 = k / float(n_tcirc), (k + 1) / float(n_tcirc)
        f = bm.faces.new((v_rear, r0[kn][0], r0[k][0]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=(*COL_GAGAMBA_RUSSET, 1.0), smooth=True, mat_idx=0)

    for ri in range(len(torso_rings) - 1):
        ra, va = torso_rings[ri]
        rb, vb = torso_rings[ri + 1]
        for k in range(n_tcirc):
            kn = (k + 1) % n_tcirc
            u0, u1 = k / float(n_tcirc), (k + 1) / float(n_tcirc)
            uf_m = 0.5 * (ra[k][1] + rb[k][1])
            th_m = 0.5 * (ra[k][2] + ra[kn][2])
            if abs(ra[k][2] - ra[kn][2]) > math.pi:
                th_m = 0.0
            vc = gagamba_body_vcol(uf_m, th_m, ra[k][3])
            f = bm.faces.new((ra[k][0], ra[kn][0], rb[kn][0], rb[k][0]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=True, mat_idx=0)

    rl, vl = torso_rings[-1]
    for k in range(n_tcirc):
        kn = (k + 1) % n_tcirc
        u0, u1 = k / float(n_tcirc), (k + 1) / float(n_tcirc)
        f = bm.faces.new((rl[k][0], rl[kn][0], v_brow))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=(*COL_GAGAMBA_DARK, 1.0), smooth=True, mat_idx=0)

    # 4 Glossy Obsidian Bead Eyes + 2 Bold Pedipalp Boxing Gloves on front brow (all >=0.9mm clear!)
    for sgn in (-1.0, 1.0):
        add_uv_sphere(bm, uv_layer, col_layer, spider_pt(13.8 * MM, sgn * 2.3 * MM, 1.55 * MM),
                      (1.50 * MM, 1.50 * MM, 1.50 * MM), n_lon=10, n_lat=5, mat_idx=0,
                      vcol_bot=(*COL_GAGAMBA_EYE, 1.0), vcol_top=(0.08, 0.07, 0.10, 1.0))
        add_uv_sphere(bm, uv_layer, col_layer, spider_pt(12.2 * MM, sgn * 4.8 * MM, 2.05 * MM),
                      (0.88 * MM, 0.88 * MM, 0.88 * MM), n_lon=8, n_lat=4, mat_idx=0,
                      vcol_bot=(*COL_GAGAMBA_EYE, 1.0), vcol_top=(0.08, 0.07, 0.10, 1.0))
        # Cute dark amber pedipalps poised cleanly proud below front brow!
        add_uv_sphere(bm, uv_layer, col_layer, spider_pt(15.6 * MM, sgn * 2.1 * MM, -2.9 * MM),
                      (1.10 * MM, 1.15 * MM, 1.40 * MM), n_lon=8, n_lat=4, mat_idx=0,
                      vcol_bot=(*COL_GAGAMBA_DARK, 1.0), vcol_top=(*COL_GAGAMBA_AMBER, 1.0))

    # Rear & Mid Anchoring Legs (Pair III & Pair IV) hugging the tingting stick!
    rear_leg_defs = [
        # Pair III (Compact agile lateral grip legs anchoring onto the stick!)
        [
            ( 5.0,  8.0, -0.4, 0.92),
            ( 3.6, 15.8,  4.6, 0.98),
            ( 1.6, 20.6,  2.8, 0.88),
            ( 0.2, 18.2, -4.4, 0.72),
            (-0.8, 11.6, -9.4, 0.54),
            (-1.2,  5.4, -11.4, 0.40),
        ],
        # Pair IV (Sweeping rear balance legs anchored along lower stick!)
        [
            ( 1.8,  6.8, -1.8, 0.94),
            (-3.4, 14.8,  3.4, 1.02),
            (-10.4, 21.0, 4.0, 0.94),
            (-17.4, 18.8, -2.4, 0.76),
            (-23.2, 11.6, -8.4, 0.58),
            (-26.4,  5.4, -11.2, 0.42),
        ],
    ]
    _add_spider_leg_pairs(bm, uv_layer, col_layer, rear_leg_defs, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


def build_gagamba_front_legs_mesh(name="ME_SM_Prop_GagambaFrontLegs"):
    """
    Articulated Pair I & Pair II Fighting/Threat Legs for Neoscona punctigera gagamba!
      - Pivot at exact cephalothorax shoulder joint (0, 0, 0) (mounts at local Z = +7.4mm on spider!).
      - Sculpted in poised Filipino Sabong ng Gagamba semi-reared threat posture (front pair raised
        off the tingting ready to spar & sense movement!), so rotating around local X in Unity
        makes the spider rear up and flutter its front fighting legs aggressively on watch & alert!
      - Material slots: 0: GagambaLegs
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # Coordinates in spider space, shifted cleanly by SPIDER_SHOULDER_Z so pivot is (0,0,0)!
    front_leg_defs = [
        # Pair I (Longest iconic fighting/sensory legs raised forward-upward in threat stance!)
        [
            (11.4,  6.8,  1.6, 0.96),
            (17.6, 14.6,  8.8, 1.06),
            (24.6, 19.8, 15.2, 0.98),  # Proud reared fighting knee!
            (31.2, 16.4, 16.4, 0.80),  # Raised forward-poised tibia!
            (36.2, 10.6, 13.4, 0.60),  # Curved threat sweep!
            (38.8,  6.2,  8.2, 0.44),  # Rounded sensory claw tip poised off the stick!
        ],
        # Pair II (Wide spreading guard legs bracing outward & ready to rear!)
        [
            ( 8.2,  8.2,  2.4, 0.94),
            (12.2, 17.8,  8.2, 1.02),
            (15.6, 25.0,  9.2, 0.94),
            (16.8, 24.4,  2.4, 0.76),
            (16.4, 17.8, -4.4, 0.56),
            (15.6,  9.8, -8.8, 0.42),
        ],
    ]
    _add_spider_leg_pairs(bm, uv_layer, col_layer, front_leg_defs,
                          origin_shift=Vector((0.0, 0.0, SPIDER_SHOULDER_Z)), mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_Tsinelas (Iconic Filipino Spartan / Rambo Flip-Flop!)
# ---------------------------------------------------------------------------
def _tsinelas_contour_pt(th):
    """
    Anatomical left-foot Filipino Spartan/Rambo slipper outline in XY:
      - Y in [-0.120, +0.120] (0.240m long, +Y = toe, -Y = heel)
      - X in [-0.0525, +0.0525] (0.105m wide, -X = medial/big-toe side, +X = lateral side)
    """
    cs, sn = math.cos(th), math.sin(th)
    r_oval = 1.0 / ((abs(cs) ** 2.35 + abs(sn) ** 2.35) ** (1.0 / 2.35))
    ux = cs * r_oval
    uy = sn * r_oval

    # Calibrated exact ~0.105m max width across ball of foot, anatomical medial arch waist, tapered heel!
    half_w = 0.0450 + 0.0085 * math.exp(-((uy - 0.36) / 0.44) ** 2) - 0.0105 * smoothstep(-0.15, -0.95, uy)
    if ux < 0.0:
        arch_cut = 0.0085 * math.exp(-((uy + 0.16) / 0.34) ** 2)
        x = ux * (half_w - arch_cut)
    else:
        lat_swell = 0.0032 * math.exp(-((uy - 0.20) / 0.50) ** 2)
        x = ux * (half_w + lat_swell)

    y = uy * 0.1185
    if uy > 0.30:
        toe_factor = smoothstep(0.30, 0.95, uy)
        y += toe_factor * (-0.0068 * ux + 0.0022 * (1.0 - abs(ux)))
    return x, y


def _tsinelas_rocker_z(y):
    """Authentic sculpted upward toe rocker (+7.8mm lift across front toe box!)."""
    t_toe = smoothstep(0.032, 0.120, y)
    t_heel = smoothstep(-0.075, -0.120, y)
    return (7.8 * MM) * (t_toe ** 1.65) + (1.4 * MM) * (t_heel ** 2.0)


def _tsinelas_socket_dimple(x, y):
    """Generous smooth recessed saucer dimple into white top deck at the 3 Y-strap socket locations."""
    sockets = [
        (-11.0 * MM,  67.0 * MM, 14.0 * MM, 5.6 * MM),  # Front toe-post socket
        (-33.5 * MM, -16.0 * MM, 14.5 * MM, 5.2 * MM),  # Medial arch socket
        ( 38.0 * MM, -23.0 * MM, 14.5 * MM, 5.2 * MM),  # Lateral arch socket
    ]
    d_max = 0.0
    for sx, sy, rad, depth in sockets:
        dist = math.hypot(x - sx, y - sy)
        if dist < rad:
            w = smoothstep(rad, 0.0, dist)
            d_max = max(d_max, depth * (w ** 1.25))
    return d_max


def build_tsinelas_mesh(name="ME_SM_Prop_Tsinelas"):
    """
    Iconic Filipino Spartan / Rambo rubber flip-flop slipper:
      - Dimensions: ~0.240m L x ~0.105m W x ~0.048m H, origin centered at (0,0,0) for spinning throw!
      - Material slots:
          0: TsinelasTop   (crisp white foam top deck)
          1: TsinelasSole  (deep cobalt-blue ribbed grip sole)
          2: TsinelasStrap (thick arched royal-blue Y-strap with raised center crest)
      - 100% watertight manifold, 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Dual-Layer Anatomically Contoured Footbed (TsinelasSole + TsinelasTop)
    #    Built as ONE watertight manifold shell from bottom pole -> concentric sole rings ->
    #    dual-layer beveled sidewall -> concentric top rings (with 3 strap socket recesses!) -> top pole!
    # ------------------------------------------------------------------
    n_ang = 36
    base_outline = [_tsinelas_contour_pt((k / float(n_ang)) * 2.0 * math.pi) for k in range(n_ang)]
    z0_base = TSIN_SOLE_Z0
    z_split = z0_base + TSIN_SOLE_T                 # -14.8mm: crisp cobalt-blue / white seam!
    z_top   = z0_base + TSIN_SOLE_T + TSIN_TOP_T    #  -8.0mm: crisp white foam top deck!

    # Helper to evaluate (x, y, z) on bottom tread (with subtle horizontal grip ribs!)
    def bot_pt(scale_r, k, z_off=0.0):
        ox, oy = base_outline[k]
        x, y = ox * scale_r, oy * scale_r
        # Authentic Spartan rubber ribbed grip waves along sole length!
        rib = (0.75 * MM) * math.sin(y * 195.0) * smoothstep(0.98, 0.80, scale_r)
        z = z0_base + _tsinelas_rocker_z(y) + z_off + rib
        return Vector((x, y, z))

    def top_pt(scale_r, k, z_off=0.0):
        ox, oy = base_outline[k]
        x, y = ox * scale_r, oy * scale_r
        # Slight anatomical heel cup & gentle arch comfort contour + recessed strap socket dimples!
        dimple = _tsinelas_socket_dimple(x, y)
        z = z_top + _tsinelas_rocker_z(y) + z_off - dimple
        return Vector((x, y, z))

    # Build ordered radial/vertical closed profile rings from bottom center out, up wall, back to top center
    # Each entry: (ring_verts, mat_idx_to_next, v_uv, vcol_shade, is_top)
    fb_rings = []
    # Bottom ribbed cobalt sole rings (r = 0.22, 0.46, 0.70, 0.88, 0.96)
    for rf, z_o, v_uv, sh in [
        (0.22, 0.0,      0.06, 0.88),
        (0.46, 0.0,      0.12, 0.90),
        (0.70, 0.0,      0.18, 0.92),
        (0.88, 0.2 * MM, 0.24, 0.95),
        (0.96, 1.3 * MM, 0.30, 0.98),  # bottom grip bevel chamfer!
    ]:
        fb_rings.append(([bm.verts.new(bot_pt(rf, k, z_o)) for k in range(n_ang)], 1, v_uv, sh))

    # Cobalt-blue lower sidewall -> seam groove -> crisp white upper sidewall
    wall_specs = [
        (1.000, z0_base + 2.8 * MM,  1, 0.36, 1.00),  # lower cobalt sole wall
        (1.000, z_split - 0.6 * MM,  1, 0.44, 0.96),  # upper cobalt sole wall
        (0.992, z_split,             0, 0.48, 0.88),  # crisp dual-layer glue seam micro-tuck -> switches to white!
        (1.000, z_split + 0.8 * MM,  0, 0.52, 0.96),  # lower white foam deck wall
        (1.000, z_top   - 1.8 * MM,  0, 0.60, 1.00),  # upper white foam deck wall
    ]
    for sc, zz, m_i, v_uv, sh in wall_specs:
        ring = []
        for k in range(n_ang):
            ox, oy = base_outline[k]
            x, y = ox * sc, oy * sc
            ring.append(bm.verts.new(Vector((x, y, zz + _tsinelas_rocker_z(y)))))
        fb_rings.append((ring, m_i, v_uv, sh))

    # Top white foam deck rings (densely sampled across socket zone so dimples carve cleanly!)
    for rf, z_o, v_uv, sh in [
        (0.96, -0.4 * MM, 0.65, 0.98),
        (0.88,  0.0,      0.70, 1.00),
        (0.78,  0.0,      0.75, 1.00),
        (0.66,  0.0,      0.80, 0.99),
        (0.52,  0.0,      0.85, 0.98),
        (0.36,  0.0,      0.90, 0.98),
        (0.20,  0.0,      0.94, 0.97),
    ]:
        fb_rings.append(([bm.verts.new(top_pt(rf, k, z_o)) for k in range(n_ang)], 0, v_uv, sh))

    v_fb_bot = bm.verts.new(Vector((0.0, 0.0, z0_base)))
    v_fb_top = bm.verts.new(Vector((0.0, 0.0, z_top - _tsinelas_socket_dimple(0.0, 0.0))))

    # Bottom center cap (TsinelasSole, mat_idx=1)
    r0 = fb_rings[0][0]
    for k in range(n_ang):
        kn = (k + 1) % n_ang
        u0, u1 = k / float(n_ang), (k + 1) / float(n_ang)
        f = bm.faces.new((v_fb_bot, r0[kn], r0[k]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5 * (u0 + u1), 0.0), (u1, 0.06), (u0, 0.06)],
                         vcol=(*COL_TSIN_COBALT, 1.0), smooth=True, mat_idx=1)

    # All sole/sidewall/top-deck quad bands
    for ri in range(len(fb_rings) - 1):
        ra, ma, va, sha = fb_rings[ri]
        rb, mb, vb, shb = fb_rings[ri + 1]
        sm = 0.5 * (sha + shb)
        base_c = COL_TSIN_WHITE if ma == 0 else COL_TSIN_COBALT
        for k in range(n_ang):
            kn = (k + 1) % n_ang
            u0, u1 = k / float(n_ang), (k + 1) / float(n_ang)
            # Subtle cobalt heel badge / diamond tread accent on white top deck heel!
            fc_y = 0.25 * (ra[k].co.y + ra[kn].co.y + rb[kn].co.y + rb[k].co.y)
            fc_x = 0.25 * (ra[k].co.x + ra[kn].co.x + rb[kn].co.x + rb[k].co.x)
            col_use = base_c
            if ma == 0 and ri >= 10 and -0.095 < fc_y < -0.048 and abs(fc_x) < 0.024:
                # Classic Filipino slipper printed cobalt heel brand stamp!
                col_use = lerp_rgb(COL_TSIN_WHITE, COL_TSIN_ROYAL, 0.65)
            # Darken inside the 3 recessed strap sockets for authentic socket AO!
            if ma == 0 and ri >= 10 and _tsinelas_socket_dimple(fc_x, fc_y) > 1.2 * MM:
                col_use = lerp_rgb(col_use, COL_TSIN_COBALT, 0.45)
            vc = (col_use[0] * sm, col_use[1] * sm, col_use[2] * sm, 1.0)
            f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=True, mat_idx=ma)

    # Top center cap (TsinelasTop, mat_idx=0)
    rl = fb_rings[-1][0]
    for k in range(n_ang):
        kn = (k + 1) % n_ang
        u0, u1 = k / float(n_ang), (k + 1) / float(n_ang)
        f = bm.faces.new((rl[k], rl[kn], v_fb_top))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.92), (u1, 0.92), (0.5 * (u0 + u1), 1.0)],
                         vcol=(*COL_TSIN_WHITE, 1.0), smooth=True, mat_idx=0)

    # ------------------------------------------------------------------
    # 2. Continuous Watertight Y-Shaped Royal-Blue Rubber Strap (mat_idx=2 TsinelasStrap)
    #    Single unified 3-port manifold Y-hub + 3 extruded arched arms with raised center crest!
    #    Smooth uninterrupted arch from sockets over high instep crest (ZERO V-dip, ZERO twist!)
    # ------------------------------------------------------------------
    hub_c = Vector((-9.5 * MM, 48.0 * MM, 19.6 * MM))
    hub_h_top = 4.2 * MM   # smooth sculpted Spartan central crest peak (reaches Z ~ +24.8mm!)
    hub_h_bot = 2.8 * MM

    arm_dirs_xy = [
        Vector((-0.05,  0.998, 0.0)).normalized(),   # Arm 0: front toe-post
        Vector((-0.58, -0.815, 0.0)).normalized(),   # Arm 1: medial arch wing
        Vector(( 0.64, -0.768, 0.0)).normalized(),   # Arm 2: lateral outer wing
    ]
    arm_port_dists = [8.6 * MM, 11.2 * MM, 11.2 * MM]
    arm_half_w     = [5.0 * MM,  6.5 * MM,  6.5 * MM]
    arm_thick_up   = [3.2 * MM, 3.5 * MM, 3.5 * MM]
    arm_thick_dn   = [2.5 * MM, 2.5 * MM, 2.5 * MM]

    # Build 6-vertex port rings around the Y-hub for each of the 3 arms:
    # Port k vertices ordered CCW looking from OUTSIDE arm k back toward hub:
    #   [L_bot, Mid_bot, R_bot, R_top, Crest_top, L_top]
    # Wait: let's define exact consistent saddle corners between arm k and arm (k+1)%3!
    # For each arm k, local left = (+Z x dir_k), local right = (dir_k x +Z)
    v_hub_top_c = bm.verts.new(hub_c + Vector((0.0, 0.0, hub_h_top + 1.2 * MM)))
    v_hub_bot_c = bm.verts.new(hub_c + Vector((0.0, 0.0, -hub_h_bot)))

    port_rings = []
    for k in range(3):
        d = arm_dirs_xy[k]
        l_vec = Vector((-d.y, d.x, 0.0))   # left looking along d
        r_vec = -l_vec                      # right looking along d
        pc = hub_c + d * arm_port_dists[k]
        hw = arm_half_w[k]
        tu = arm_thick_up[k]
        td = arm_thick_dn[k]
        # 6 vertices around arm k cross-section (CCW when viewing along +d):
        # 0: L_top, 1: Crest_top, 2: R_top, 3: R_bot, 4: Mid_bot, 5: L_bot
        v_lt = bm.verts.new(pc + l_vec * hw + Vector((0.0, 0.0, tu * 0.45)))
        v_ct = bm.verts.new(pc + Vector((0.0, 0.0, tu * 1.28)))  # raised Spartan center crest!
        v_rt = bm.verts.new(pc + r_vec * hw + Vector((0.0, 0.0, tu * 0.45)))
        v_rb = bm.verts.new(pc + r_vec * (hw * 0.90) + Vector((0.0, 0.0, -td * 0.72)))
        v_mb = bm.verts.new(pc + Vector((0.0, 0.0, -td)))
        v_lb = bm.verts.new(pc + l_vec * (hw * 0.90) + Vector((0.0, 0.0, -td * 0.72)))
        port_rings.append([v_lt, v_ct, v_rt, v_rb, v_mb, v_lb])

    vc_strap_crest = (*lerp_rgb(COL_TSIN_ROYAL, (0.35, 0.58, 0.98), 0.25), 1.0)
    vc_strap_body  = (*COL_TSIN_ROYAL, 1.0)
    vc_strap_under = (*COL_TSIN_COBALT, 1.0)

    # Stitch Y-hub top cap, bottom cap, and 3 concave saddle notches between arms (100% manifold!)
    # Arm k (CCW order: 0 -> 1 -> 2): Arm k's Left side faces Arm (k+1)%3's Right side!
    for k in range(3):
        kn = (k + 1) % 3
        pk  = port_rings[k]
        pkn = port_rings[kn]
        # Saddle corner quad connecting pk[L_top, L_bot] to pkn[R_top, R_bot]
        # Check outward normal: moving CCW around hub from arm k's Left to arm kn's Right!
        f_sad = bm.faces.new((pk[0], pk[5], pkn[3], pkn[2]))
        _set_face_uv_col(f_sad, uv_layer, col_layer, [(0.4, 0.4), (0.4, 0.6), (0.6, 0.6), (0.6, 0.4)],
                         vcol=vc_strap_body, smooth=True, mat_idx=2)
        # Top cap: 2 quads per sector around v_hub_top_c -> 100% quads!
        # Wait: connect (v_hub_top_c, pk[1], pk[0], pkn[2])? Better: 3 clean tris per arm + 3 saddle tris!
        f_t1 = bm.faces.new((v_hub_top_c, pk[2], pk[1]))
        f_t2 = bm.faces.new((v_hub_top_c, pk[1], pk[0]))
        f_t3 = bm.faces.new((v_hub_top_c, pk[0], pkn[2]))
        for ft in (f_t1, f_t2, f_t3):
            _set_face_uv_col(ft, uv_layer, col_layer, [(0.5, 0.5), (0.45, 0.55), (0.55, 0.55)],
                             vcol=vc_strap_crest, smooth=True, mat_idx=2)
        # Bottom cap: mirror orientation (normal pointing -Z)
        f_b1 = bm.faces.new((v_hub_bot_c, pk[4], pk[3]))
        f_b2 = bm.faces.new((v_hub_bot_c, pk[5], pk[4]))
        f_b3 = bm.faces.new((v_hub_bot_c, pkn[3], pk[5]))
        for fb in (f_b1, f_b2, f_b3):
            _set_face_uv_col(fb, uv_layer, col_layer, [(0.5, 0.5), (0.45, 0.55), (0.55, 0.55)],
                             vcol=vc_strap_under, smooth=True, mat_idx=2)

    # Extrude each of the 3 strap arms from its 6-vert hub port cleanly down into its recessed socket!
    # Check socket floor Z for exact clearance (>=1.2mm clear above socket floor & top deck!):
    #   Socket 0 (-10.5mm, +67.0mm): z_top=-8.0 + rocker(67mm)=+1.5 - dimple=4.4 -> floor Z = -10.9mm -> end at Z = -9.4mm!
    #   Socket 1 (-33.5mm, -16.0mm): z_top=-8.0 + rocker=0.0       - dimple=4.4 -> floor Z = -12.4mm -> end at Z = -10.8mm!
    #   Socket 2 (+37.5mm, -23.0mm): z_top=-8.0 + rocker=0.0       - dimple=4.4 -> floor Z = -12.4mm -> end at Z = -10.8mm!
    arm_paths = [
        # Arm 0: Front toe-post curving smoothly forward & down into recessed front socket!
        [
            (Vector((-10.4 * MM,  61.5 * MM, 16.0 * MM)), 4.4 * MM, 3.0 * MM, 2.4 * MM),
            (Vector((-11.0 * MM,  66.2 * MM,  8.5 * MM)), 3.6 * MM, 2.9 * MM, 2.7 * MM),
            (Vector((-11.0 * MM,  67.0 * MM,  1.0 * MM)), 3.2 * MM, 2.7 * MM, 2.7 * MM),
            (Vector((-11.0 * MM,  67.0 * MM, -5.8 * MM)), 2.8 * MM, 2.4 * MM, 2.4 * MM),
        ],
        # Arm 1: Medial arch wing flowing smoothly off hub_c without any V-dip into medial socket!
        [
            (Vector((-19.5 * MM,  35.5 * MM, 20.6 * MM)), 7.0 * MM, 3.5 * MM, 2.5 * MM),
            (Vector((-26.8 * MM,  23.5 * MM, 19.6 * MM)), 7.2 * MM, 3.4 * MM, 2.4 * MM),
            (Vector((-31.8 * MM,  10.5 * MM, 15.8 * MM)), 6.9 * MM, 3.3 * MM, 2.3 * MM),
            (Vector((-34.0 * MM,  -1.5 * MM,  9.2 * MM)), 5.9 * MM, 2.9 * MM, 2.2 * MM),
            (Vector((-34.0 * MM, -11.5 * MM,  1.2 * MM)), 4.6 * MM, 2.5 * MM, 2.1 * MM),
            (Vector((-33.5 * MM, -16.0 * MM, -7.8 * MM)), 3.5 * MM, 2.2 * MM, 2.0 * MM),
        ],
        # Arm 2: Lateral outer wing flowing smoothly off hub_c without any V-dip into lateral socket!
        [
            (Vector((  4.2 * MM,  36.0 * MM, 20.4 * MM)), 7.0 * MM, 3.5 * MM, 2.5 * MM),
            (Vector(( 16.2 * MM,  23.0 * MM, 19.2 * MM)), 7.2 * MM, 3.4 * MM, 2.4 * MM),
            (Vector(( 27.2 * MM,   9.0 * MM, 15.2 * MM)), 6.9 * MM, 3.3 * MM, 2.3 * MM),
            (Vector(( 34.4 * MM,  -4.5 * MM,  8.6 * MM)), 5.9 * MM, 2.9 * MM, 2.2 * MM),
            (Vector(( 37.5 * MM, -16.5 * MM,  0.8 * MM)), 4.6 * MM, 2.5 * MM, 2.1 * MM),
            (Vector(( 38.0 * MM, -23.0 * MM, -7.8 * MM)), 3.5 * MM, 2.2 * MM, 2.0 * MM),
        ],
    ]

    for k in range(3):
        p_start = hub_c + arm_dirs_xy[k] * arm_port_dists[k]
        station_pts = [p_start] + [st[0] for st in arm_paths[k]]
        d0 = arm_dirs_xy[k]
        l0 = Vector((-d0.y, d0.x, 0.0))

        tangents = []
        n_sp = len(station_pts)
        for i in range(n_sp):
            if i == 0:
                t = (station_pts[1] - station_pts[0]).normalized()
            elif i == n_sp - 1:
                t = (station_pts[-1] - station_pts[-2]).normalized()
            else:
                t = (station_pts[i + 1] - station_pts[i - 1]).normalized()
            tangents.append(t)

        # Twist-free up-stabilized frames: keep strap broad face cleanly upright over foot instep!
        cur_l = (l0 - tangents[0] * l0.dot(tangents[0])).normalized()
        cur_u = tangents[0].cross(cur_l).normalized()
        if cur_u.z < 0.0:
            cur_u = -cur_u
            cur_l = cur_u.cross(tangents[0]).normalized()

        arm_rings = [port_rings[k]]
        for i in range(1, n_sp):
            t_prev, t_curr = tangents[i - 1], tangents[i]
            axis = t_prev.cross(t_curr)
            sin_a = axis.length
            cos_a = clamp(t_prev.dot(t_curr), -1.0, 1.0)
            if sin_a > 1e-6:
                rot_m = Matrix.Rotation(math.atan2(sin_a, cos_a), 3, axis.normalized())
                cur_l = (rot_m @ cur_l).normalized()
            cur_l = (cur_l - t_curr * cur_l.dot(t_curr)).normalized()
            cur_u = t_curr.cross(cur_l).normalized()
            # Ensure cur_l never flips across the port_rings[k] initial left vector!
            if i == 1 and cur_l.dot(l0) < 0.0:
                cur_l = -cur_l
                cur_u = t_curr.cross(cur_l).normalized()
            pos, hw, tu, td = arm_paths[k][i - 1]
            r_vec = -cur_l
            crest_mult = 1.24 if k != 0 else 1.06
            ring = [
                bm.verts.new(pos + cur_l * hw + cur_u * (tu * 0.45)),
                bm.verts.new(pos + cur_u * (tu * crest_mult)),
                bm.verts.new(pos + r_vec * hw + cur_u * (tu * 0.45)),
                bm.verts.new(pos + r_vec * (hw * 0.90) - cur_u * (td * 0.72)),
                bm.verts.new(pos - cur_u * td),
                bm.verts.new(pos + cur_l * (hw * 0.90) - cur_u * (td * 0.72)),
            ]
            arm_rings.append(ring)

        # Stitch quad bands along arm k (verify outward orientation!)
        for ri in range(len(arm_rings) - 1):
            ra = arm_rings[ri]
            rb = arm_rings[ri + 1]
            va = ri / float(len(arm_rings))
            vb = (ri + 1) / float(len(arm_rings))
            for j in range(6):
                jn = (j + 1) % 6
                u0_uv, u1_uv = j / 6.0, (j + 1) / 6.0
                vc = vc_strap_crest if j in (0, 1) else (vc_strap_under if j in (3, 4) else vc_strap_body)
                f = bm.faces.new((ra[j], rb[j], rb[jn], ra[jn]))
                _set_face_uv_col(f, uv_layer, col_layer, [(u0_uv, va), (u0_uv, vb), (u1_uv, vb), (u1_uv, va)],
                                 vcol=vc, smooth=True, mat_idx=2)

        # Closed rounded end cap cleanly inside recessed socket (1.1mm clear above socket floor!)
        end_p = station_pts[-1] + tangents[-1] * (1.2 * MM)
        v_end = bm.verts.new(end_p)
        rl_a = arm_rings[-1]
        for j in range(6):
            jn = (j + 1) % 6
            f = bm.faces.new((rl_a[j], v_end, rl_a[jn]))
            _set_face_uv_col(f, uv_layer, col_layer, [(j / 6.0, 0.95), (0.5, 1.0), ((j + 1) / 6.0, 0.95)],
                             vcol=vc_strap_under, smooth=True, mat_idx=2)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(52.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_LataCan (Classic Filipino Evaporated Milk Tin Can!)
# ---------------------------------------------------------------------------
def build_lata_can_mesh(name="ME_SM_Prop_LataCan"):
    """
    Classic Filipino evaporated milk tin can (lata) for Tumbang Preso:
      - Dimensions: 0.095m dia x 0.118m tall, origin base-center Z=0.000m.
      - Material slots:
          0: LataSteel (brushed silver tinplate chimes, stamped concentric lid rings, rims)
          1: LataLabel (vintage crimson-red, warm cream & golden pinstripe wrapped label band)
      - Organic humorous concave side dent from slipper hits!
      - 100% watertight manifold, 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_rad = 36
    R = LATA_RAD        # 47.5mm outer rolled chime radius
    H = LATA_HGT        # 118.0mm tall

    # Revolved profile stations: (radius, z, mat_idx_next, v_uv, is_dentable)
    stations = [
        # Recessed stamped tin bottom (mat_idx=0 LataSteel)
        (14.0 * MM,   3.4 * MM, 0, 0.03, False),
        (28.0 * MM,   3.0 * MM, 0, 0.06, False),  # stamped expansion ring groove
        (34.0 * MM,   3.6 * MM, 0, 0.08, False),
        (42.2 * MM,   3.2 * MM, 0, 0.10, False),
        (43.8 * MM,   0.9 * MM, 0, 0.12, False),  # inner chime skirt
        (45.5 * MM,   0.0 * MM, 0, 0.14, False),  # flat grounded bottom chime rim Z=0.000m!
        (47.3 * MM,   0.8 * MM, 0, 0.16, False),
        (47.5 * MM,   2.8 * MM, 0, 0.18, False),  # outer rolled bottom chime bead (95.0mm dia!)
        (46.0 * MM,   5.0 * MM, 0, 0.20, False),  # lower chime neck
        (46.0 * MM,  10.8 * MM, 1, 0.23, False),  # exposed lower tin band -> transitions to wrapped label!
        # Vintage wrapped paper label band (mat_idx=1 LataLabel, 11 smooth vertical rings for crisp dent + stripes!)
        (46.5 * MM,  11.8 * MM, 1, 0.26, False),
        (46.5 * MM,  21.0 * MM, 1, 0.32, True),
        (46.5 * MM,  31.5 * MM, 1, 0.38, True),   # bottom crimson -> gold pinstripe
        (46.5 * MM,  37.0 * MM, 1, 0.42, True),   # gold pinstripe -> cream center band
        (46.5 * MM,  49.0 * MM, 1, 0.48, True),
        (46.5 * MM,  61.0 * MM, 1, 0.54, True),   # mid label (dent center zone!)
        (46.5 * MM,  73.0 * MM, 1, 0.60, True),
        (46.5 * MM,  83.0 * MM, 1, 0.65, True),   # cream center -> gold pinstripe
        (46.5 * MM,  88.5 * MM, 1, 0.69, True),   # gold pinstripe -> upper crimson band
        (46.5 * MM,  98.0 * MM, 1, 0.74, True),
        (46.5 * MM, 106.2 * MM, 0, 0.78, False),  # top paper edge -> transitions back to tin!
        # Upper exposed tin & rolled top chime + stamped concentric lid (mat_idx=0 LataSteel)
        (46.0 * MM, 107.2 * MM, 0, 0.80, False),
        (46.0 * MM, 113.0 * MM, 0, 0.82, False),
        (47.5 * MM, 115.2 * MM, 0, 0.84, False),  # outer rolled top chime bead (95.0mm dia!)
        (47.3 * MM, 117.2 * MM, 0, 0.86, False),
        (45.5 * MM, 118.0 * MM, 0, 0.88, False),  # exact top rim Z=118.0mm!
        (43.8 * MM, 117.1 * MM, 0, 0.90, False),
        (42.2 * MM, 114.2 * MM, 0, 0.92, False),  # recessed top lid rim
        (34.5 * MM, 114.8 * MM, 0, 0.94, False),  # outer stamped lid expansion rib!
        (29.5 * MM, 113.9 * MM, 0, 0.95, False),
        (21.0 * MM, 114.6 * MM, 0, 0.97, False),  # inner stamped lid expansion rib!
        (13.5 * MM, 114.1 * MM, 0, 0.98, False),
    ]

    # Humorous organic concave side dent from a flying tsinelas hit (catches grazing sunlit shadow!)
    dent_th = math.radians(-42.0)   # faces front-right 3/4 cleanly catching Manila sun!
    dent_z  = 64.0 * MM
    dent_depth = 12.4 * MM

    rings = []
    for rad, zz, m_i, v_uv, dentable in stations:
        ring = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            r_eff = rad
            z_eff = zz
            dent_amt = 0.0
            if dentable:
                # Shortest angular distance
                dth = math.atan2(math.sin(th - dent_th), math.cos(th - dent_th))
                dz = (zz - dent_z)
                # Diagonal oval slipper-edge crease with crisp buckled tin rim lip!
                u_d = (dth * 0.85 + (dz / (46.5 * MM)) * 0.30) / 0.44
                v_d = (-dth * 0.25 + (dz / (46.5 * MM)) * 0.95) / 0.54
                d2 = u_d * u_d + v_d * v_d
                z_fade = smoothstep(14.0 * MM, 28.0 * MM, zz) * smoothstep(104.0 * MM, 90.0 * MM, zz)
                push = math.exp(-d2 * 1.55) - 0.19 * math.exp(-((math.sqrt(d2) - 1.22) ** 2) * 4.2)
                dent_amt = dent_depth * push * z_fade
                r_eff = rad - dent_amt
            ring.append((bm.verts.new(Vector((r_eff * math.cos(th), r_eff * math.sin(th), z_eff))), th, dent_amt))
        rings.append((ring, m_i, v_uv, zz))

    v_cbot = bm.verts.new(Vector((0.0, 0.0, 3.4 * MM)))
    v_ctop = bm.verts.new(Vector((0.0, 0.0, 114.2 * MM)))

    # Bottom center pole cap
    r0 = rings[0][0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((v_cbot, r0[kn][0], r0[k][0]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.5 * (u0 + u1), 0.0), (u1, 0.03), (u0, 0.03)],
                         vcol=(*COL_LATA_TIN, 1.0), smooth=True, mat_idx=0)

    # All revolved quad bands
    for ri in range(len(rings) - 1):
        ra, ma, va, za = rings[ri]
        rb, mb, vb, zb = rings[ri + 1]
        zm = 0.5 * (za + zb)
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            th_m = 0.5 * (ra[k][1] + ra[kn][1])
            dm = 0.25 * (ra[k][2] + ra[kn][2] + rb[kn][2] + rb[k][2])
            if ma == 0:
                # Subtle tin sheen shade in recessed lid & chime grooves
                sh = 0.86 if (zm < 4.0 * MM or zm > 113.5 * MM) else 1.0
                vc = (COL_LATA_TIN[0] * sh, COL_LATA_TIN[1] * sh, COL_LATA_TIN[2] * sh, 1.0)
            else:
                # Vintage Filipino evaporated milk label bands!
                if zm < 31.8 * MM or zm > 88.2 * MM:
                    c_lbl = COL_LATA_RED
                elif zm < 37.2 * MM or zm > 82.8 * MM:
                    c_lbl = COL_LATA_GOLD
                else:
                    # Warm vintage cream center with classic smooth circular front sun-medallion emblem!
                    d_front = math.atan2(math.sin(th_m + math.radians(90.0)), math.cos(th_m + math.radians(90.0)))
                    r_badge = math.hypot(d_front / 0.34, (zm - 60.0 * MM) / (15.5 * MM))
                    if r_badge < 0.62:
                        c_lbl = COL_LATA_RED
                    elif r_badge < 1.00:
                        c_lbl = COL_LATA_GOLD
                    else:
                        c_lbl = COL_LATA_CREAM
                # Subtle scuff darkening inside the slipper dent!
                scuff = clamp(1.0 - (dm / dent_depth) * 0.24, 0.72, 1.0)
                vc = (c_lbl[0] * scuff, c_lbl[1] * scuff, c_lbl[2] * scuff, 1.0)

            f = bm.faces.new((ra[k][0], ra[kn][0], rb[kn][0], rb[k][0]))
            _set_face_uv_col(f, uv_layer, col_layer, [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=True, mat_idx=ma)

    # Top center pole cap
    rl = rings[-1][0]
    for k in range(n_rad):
        kn = (k + 1) % n_rad
        u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
        f = bm.faces.new((rl[k][0], rl[kn][0], v_ctop))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.98), (u1, 0.98), (0.5 * (u0 + u1), 1.0)],
                         vcol=(*COL_LATA_TIN, 1.0), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(42.0))
    return me


# ---------------------------------------------------------------------------
# HERO PROP 4: SM_Prop_BahayCardboardWall (EXACT 6.0m x ~0.42m x 3.0m!)
# ---------------------------------------------------------------------------
def _wall_top_z(panel_id, x):
    """Top roof/eave Z height of each of the 3 corrugated cardboard appliance-box panels."""
    if panel_id == 0:  # Left panel: X in [-3.000, -1.004]
        t = clamp((x - (-3.000)) / 1.996, 0.0, 1.0)
        return lerp(2.26, 2.39, t)
    elif panel_id == 1:  # Center panel: X in [-0.996, +0.996], pitched gable peak at X=0!
        return lerp(2.880, 2.39, clamp(abs(x) / 0.996, 0.0, 1.0))
    else:  # Right panel: X in [+1.004, +3.000]
        t = clamp((x - 1.004) / 1.996, 0.0, 1.0)
        return lerp(2.39, 2.28, t)


def _wall_cardboard_crease(x, z):
    """Subtle organic corrugated cardboard pillowing (<= 4.5mm), zero along edges/seams."""
    return (0.0042 * math.sin(x * 3.1 + 0.4) * math.sin(z * 2.4 + 0.2))


def _add_recessed_cardboard_panel(bm, uv_layer, col_layer, panel_id, x_min, x_max,
                                  open_rect=None, arched_top=False):
    """
    Build one watertight corrugated appliance-box wall panel (CardboardKraft mat_idx=0)
    with crisp recessed window/doorway backing (CardboardDark mat_idx=1) on BOTH -Y and +Y faces!
      - open_rect = (ox0, ox1, oz0, oz1) for window or arched doorway recess.
      - Uses clean grid topology: 100% manifold quads, ZERO booleans, ZERO self-intersections!
    """
    hy = WALL_CORE_HY      # 0.142m half-thickness
    recess_y = 0.068       # recessed CardboardDark pane sits cleanly at Y = +/- 0.068m (74mm deep!)

    # Build clean grid coordinates along X and Z aligned exactly to any cutout boundary!
    if open_rect is not None:
        ox0, ox1, oz0, oz1 = open_rect
        xs = [x_min, lerp(x_min, ox0, 0.5), ox0, lerp(ox0, ox1, 0.25), lerp(ox0, ox1, 0.50),
              lerp(ox0, ox1, 0.75), ox1, lerp(ox1, x_max, 0.5), x_max]
        # Vertical fractional stations: keep exact oz0 & oz1 lines cleanly embedded
        # For arched doorway on center panel, add arch shoulder & crown stations!
        if arched_top:
            z_marks = [0.0, oz0, 0.52, 0.96, 1.38, 1.62, oz1, 2.15, 1.0]  # last 1.0 means top_z(x)
        else:
            z_marks = [0.0, 0.36, 0.76, oz0, lerp(oz0, oz1, 0.34), lerp(oz0, oz1, 0.67), oz1, 2.12, 1.0]
    else:
        xs = [lerp(x_min, x_max, i / 6.0) for i in range(7)]
        z_marks = [0.0, 0.5, 1.0, 1.5, 2.0, 1.0]

    nx = len(xs)
    nz = len(z_marks)

    def eval_z(xi, zi):
        zm = z_marks[zi]
        zt = _wall_top_z(panel_id, xs[xi])
        if zi == nz - 1:
            return zt
        return min(zm, zt - 0.06)

    def is_cell_recessed(ix, iz):
        if open_rect is None:
            return False
        ox0, ox1, oz0, oz1 = open_rect
        cx = 0.5 * (xs[ix] + xs[ix + 1])
        cz = 0.5 * (eval_z(ix, iz) + eval_z(ix, iz + 1))
        if not (ox0 < cx < ox1 and oz0 < cz < oz1):
            return False
        if arched_top and cz > 1.38:
            # Smooth playhouse arch crown: trim upper-left & upper-right corner cells into an arch!
            half_w = 0.5 * (ox1 - ox0)
            dx = abs(cx - 0.5 * (ox0 + ox1)) / max(1e-5, half_w)
            dz = (cz - 1.38) / max(1e-5, oz1 - 1.38)
            return (dx * dx + dz * dz) <= 1.08
        return True

    def kraft_vcol(x, z, edge_dark=1.0):
        # Authentic corrugated kraft cardboard variation: subtle vertical flute bands + worn bottom dirt!
        flute = 0.94 + 0.06 * math.sin(x * 48.0 + z * 1.5)
        wear_bot = lerp(0.76, 1.00, smoothstep(0.0, 0.34, z))
        c = lerp_rgb(COL_KRAFT_DARK, COL_KRAFT_LIGHT, 0.45 + 0.45 * math.sin(x * 2.2 + z * 1.7) * 0.5 + 0.25)
        s = flute * wear_bot * edge_dark
        return (clamp(c[0] * s), clamp(c[1] * s), clamp(c[2] * s), 1.0)

    # Create front (-Y) and back (+Y) outer vertex grids!
    grid_f = [[None] * nz for _ in range(nx)]
    grid_b = [[None] * nz for _ in range(nx)]
    for ix in range(nx):
        x = xs[ix]
        for iz in range(nz):
            z = eval_z(ix, iz)
            # Keep perimeter edges completely crisp (zero crease on boundary so seams stay 4mm exact!)
            is_bdr = (ix == 0 or ix == nx - 1 or iz == 0 or iz == nz - 1)
            cr = 0.0 if is_bdr else _wall_cardboard_crease(x, z)
            # Subtle corrugated top notch rhythm along the cut top flap edge
            z_use = z
            if iz == nz - 1 and 0 < ix < nx - 1 and panel_id != 1:
                z_use += 0.010 * math.sin(ix * 2.1 + panel_id * 1.3)
            grid_f[ix][iz] = bm.verts.new(Vector((x, -(hy + cr), z_use)))
            grid_b[ix][iz] = bm.verts.new(Vector((x,  (hy + cr), z_use)))

    # For recessed cells on front (-Y) and back (+Y), build clean inset reveal boxes!
    # Map each recessed vertex (ix, iz) -> inset vertex so adjacent recessed cells share inner pane cleanly!
    for side_sgn, grid_s in [(-1.0, grid_f), (1.0, grid_b)]:
        # Find which cells are recessed
        rec_cells = [[is_cell_recessed(ix, iz) for iz in range(nz - 1)] for ix in range(nx - 1)]

        # Create inner recessed vertex grid ONLY for vertices belonging to recessed cells
        in_verts = {}
        for ix in range(nx - 1):
            for iz in range(nz - 1):
                if not rec_cells[ix][iz]:
                    continue
                for dx in (0, 1):
                    for dz in (0, 1):
                        key = (ix + dx, iz + dz)
                        if key not in in_verts:
                            ov = grid_s[key[0]][key[1]].co
                            in_verts[key] = bm.verts.new(Vector((ov.x, side_sgn * recess_y, ov.z)))

        # Emit faces for every cell
        for ix in range(nx - 1):
            u0, u1 = ix / float(nx - 1), (ix + 1) / float(nx - 1)
            for iz in range(nz - 1):
                v0, v1 = iz / float(nz - 1), (iz + 1) / float(nz - 1)
                if not rec_cells[ix][iz]:
                    v00 = grid_s[ix][iz]
                    v10 = grid_s[ix + 1][iz]
                    v11 = grid_s[ix + 1][iz + 1]
                    v01 = grid_s[ix][iz + 1]
                    q = (v00, v10, v11, v01) if side_sgn < 0 else (v00, v01, v11, v10)
                    cx = 0.5 * (xs[ix] + xs[ix + 1])
                    cz = 0.5 * (v00.co.z + v01.co.z)
                    f = bm.faces.new(q)
                    _set_face_uv_col(f, uv_layer, col_layer, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                                     vcol=kraft_vcol(cx, cz), smooth=False, mat_idx=0)
                else:
                    # Inner recessed dark backing face (CardboardDark mat_idx=1)
                    i00 = in_verts[(ix, iz)]
                    i10 = in_verts[(ix + 1, iz)]
                    i11 = in_verts[(ix + 1, iz + 1)]
                    i01 = in_verts[(ix, iz + 1)]
                    q = (i00, i10, i11, i01) if side_sgn < 0 else (i00, i01, i11, i10)
                    f = bm.faces.new(q)
                    _set_face_uv_col(f, uv_layer, col_layer, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                                     vcol=(*COL_CARDBOARD_DEEP, 1.0), smooth=False, mat_idx=1)

                    # Emit reveal side walls wherever a neighbor cell is NOT recessed!
                    # Edges of cell (ix, iz) in front (-Y) CCW order:
                    # bottom: (ix,iz)->(ix+1,iz), right: (ix+1,iz)->(ix+1,iz+1),
                    # top: (ix+1,iz+1)->(ix,iz+1), left: (ix,iz+1)->(ix,iz)
                    neighbors = [
                        (ix, iz - 1, (ix, iz),     (ix + 1, iz)),
                        (ix + 1, iz, (ix + 1, iz), (ix + 1, iz + 1)),
                        (ix, iz + 1, (ix + 1, iz + 1), (ix, iz + 1)),
                        (ix - 1, iz, (ix, iz + 1), (ix, iz)),
                    ]
                    for nix, niz, k_a, k_b in neighbors:
                        nb_rec = (0 <= nix < nx - 1 and 0 <= niz < nz - 1 and rec_cells[nix][niz])
                        if not nb_rec:
                            oa, ob = grid_s[k_a[0]][k_a[1]], grid_s[k_b[0]][k_b[1]]
                            ia, ib = in_verts[k_a], in_verts[k_b]
                            qr = (oa, ob, ib, ia) if side_sgn < 0 else (oa, ia, ib, ob)
                            fr = bm.faces.new(qr)
                            _set_face_uv_col(fr, uv_layer, col_layer,
                                             [(0.1, 0.1), (0.9, 0.1), (0.9, 0.9), (0.1, 0.9)],
                                             vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, mat_idx=0)

    # Close all 4 perimeter edges of the cardboard panel box (Left, Right, Bottom, Top)!
    # Left edge (ix=0)
    for iz in range(nz - 1):
        v0, v1 = iz / float(nz - 1), (iz + 1) / float(nz - 1)
        f = bm.faces.new((grid_b[0][iz], grid_f[0][iz], grid_f[0][iz + 1], grid_b[0][iz + 1]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1)],
                         vcol=kraft_vcol(x_min, grid_f[0][iz].co.z, 0.85), smooth=False, mat_idx=0)
    # Right edge (ix=nx-1)
    for iz in range(nz - 1):
        v0, v1 = iz / float(nz - 1), (iz + 1) / float(nz - 1)
        f = bm.faces.new((grid_f[nx - 1][iz], grid_b[nx - 1][iz], grid_b[nx - 1][iz + 1], grid_f[nx - 1][iz + 1]))
        _set_face_uv_col(f, uv_layer, col_layer, [(0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1)],
                         vcol=kraft_vcol(x_max, grid_f[nx - 1][iz].co.z, 0.85), smooth=False, mat_idx=0)
    # Bottom edge (iz=0, Z=0.000m!)
    for ix in range(nx - 1):
        u0, u1 = ix / float(nx - 1), (ix + 1) / float(nx - 1)
        f = bm.faces.new((grid_b[ix][0], grid_b[ix + 1][0], grid_f[ix + 1][0], grid_f[ix][0]))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)],
                         vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, mat_idx=0)
    # Top edge (iz=nz-1)
    for ix in range(nx - 1):
        u0, u1 = ix / float(nx - 1), (ix + 1) / float(nx - 1)
        f = bm.faces.new((grid_f[ix][nz - 1], grid_f[ix + 1][nz - 1], grid_b[ix + 1][nz - 1], grid_b[ix][nz - 1]))
        _set_face_uv_col(f, uv_layer, col_layer, [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)],
                         vcol=kraft_vcol(0.5 * (xs[ix] + xs[ix + 1]), 2.4, 0.82), smooth=False, mat_idx=0)


def build_bahay_cardboard_wall_mesh(name="ME_SM_Prop_BahayCardboardWall"):
    """
    Joyful Filipino kids' Bahay-Bahayan corrugated cardboard street-fort barricade:
      - EXACT dimensions: 6.000m wide X [-3.000..+3.000] x ~0.420m thick Y [-0.210..+0.210]
        x 3.000m tall Z [0.000..+3.000], origin bottom-center (0, 0, 0).
      - Material slots:
          0: CardboardKraft  1: CardboardDark  2: MaskingTape
          3: CrayonRed       4: CrayonYellow   5: CrayonBlue
      - Target tris: 3,000-7,500 tris, 100% watertight 0/0/0/0/0 Mesh Census!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # ------------------------------------------------------------------
    # 1. Three Sturdy Corrugated Appliance-Box Wall Panels (4mm seams!)
    # ------------------------------------------------------------------
    # Left panel: X in [-3.000, -1.004], framed capiz cutout window at X in [-2.42, -1.58], Z in [1.14, 1.90]
    _add_recessed_cardboard_panel(bm, uv_layer, col_layer, 0, -3.000, -1.004,
                                  open_rect=(-2.42, -1.58, 1.14, 1.90), arched_top=False)
    # Center panel: X in [-0.996, +0.996], gabled peak + recessed arched playhouse doorway!
    _add_recessed_cardboard_panel(bm, uv_layer, col_layer, 1, -0.996,  0.996,
                                  open_rect=(-0.48,  0.48, 0.08, 1.78), arched_top=True)
    # Right panel: X in [+1.004, +3.000], framed capiz cutout window at X in [+1.58, +2.42], Z in [1.14, 1.90]
    _add_recessed_cardboard_panel(bm, uv_layer, col_layer, 2,  1.004,  3.000,
                                  open_rect=( 1.58,  2.42, 1.14, 1.90), arched_top=False)

    # ------------------------------------------------------------------
    # 2. Pitched Gabled Corrugated Cardboard Roof Eaves Cap (EXACT peak Z = 3.000m!)
    #    Two overhanging corrugated cardboard roof flaps sitting cleanly clear above center gable!
    # ------------------------------------------------------------------
    # Center panel gable rises from Z=2.39 at X=±0.996 to Z=2.880 at X=0 (slope angle = atan(0.490/0.996)=26.19 deg!)
    slope_ang = math.atan2(0.490, 0.996)
    eave_len = 1.22   # extends from ridge out to X=±1.11 for joyful overhanging playhouse roof eaves!
    eave_thick = 0.036
    eave_hy = 0.198
    for sgn in (-1.0, 1.0):
        rot_eave = Matrix.Rotation(sgn * slope_ang, 3, 'Y')
        along_slope = Vector((sgn * math.cos(slope_ang), 0.0, -math.sin(slope_ang)))
        up_slope    = Vector((sgn * math.sin(slope_ang), 0.0,  math.cos(slope_ang)))
        # Inner top corner at X=±0.014, Z=2.930 -> top ridge hits ~2.962m, >=14mm clear below ridge tape cap!
        c_eave = Vector((sgn * 0.016, 0.0, 2.930)) + along_slope * (eave_len * 0.5) + up_slope * (eave_thick * 0.5)
        add_beveled_box(bm, uv_layer, col_layer, c_eave,
                        (eave_len * 0.5, eave_hy, eave_thick * 0.5),
                        rot_mat=rot_eave, bevel=0.005, mat_idx=0,
                        vcol=(*COL_KRAFT_LIGHT, 1.0), smooth=False, simple=True)

    # Folded masking-tape ridge crown cap spanning across exact gable peak (reaches EXACT Z = 3.000m!)
    add_beveled_box(bm, uv_layer, col_layer, Vector((0.0, 0.0, 2.989)),
                    (0.088, 0.204, 0.011), bevel=0.004, mat_idx=2,
                    vcol=(*COL_MASKING_TAPE, 1.0), smooth=False, simple=True)

    # Corrugated folded top flap lip strips on Left & Right outer panels (cleanly clear of eaves!)
    for pid, x0, x1 in [(0, -2.96, -1.20), (2, 1.20, 2.96)]:
        xc = 0.5 * (x0 + x1)
        za = _wall_top_z(pid, x0)
        zb = _wall_top_z(pid, x1)
        tilt = math.atan2(zb - za, x1 - x0)
        rot_f = Matrix.Rotation(-tilt, 3, 'Y')
        add_beveled_box(bm, uv_layer, col_layer, Vector((xc, 0.0, 0.5 * (za + zb) + 0.026)),
                        (0.5 * (x1 - x0), 0.154, 0.014), rot_mat=rot_f, bevel=0.004,
                        mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, simple=True)

    # Folded cardboard base stabilizer cuffs along lower outer edges (cleanly clear of doorway jambs & seam tapes!)
    for side_sgn in (-1.0, 1.0):
        for bx0, bx1 in [(-2.96, -1.28), (-0.96, -0.58), (0.58, 0.96), (1.28, 2.96)]:
            bcx = 0.5 * (bx0 + bx1)
            bhx = 0.5 * (bx1 - bx0)
            add_beveled_box(bm, uv_layer, col_layer,
                            Vector((bcx, side_sgn * (WALL_CORE_HY + 0.022), 0.052)),
                            (bhx, 0.011, 0.052), bevel=0.003, mat_idx=0,
                            vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, simple=True)

    # ------------------------------------------------------------------
    # 3. Propped-Open Angled Corrugated Window Shutters + Capiz Crayon Grids!
    #    Shutters swing cleanly outward to Y = +/- 0.210m (EXACT 0.420m wall thickness!)
    # ------------------------------------------------------------------
    for side_sgn in (-1.0, 1.0):
        for win_cx in (-2.00, 2.00):
            # 3a. Recessed Capiz-Style Crayon Window Grid inside dark cutout pane (Y = +/- 0.068m)
            #     Split horizontal bars around vertical bars so ZERO bar-vs-bar intersections!
            gy = side_sgn * 0.082
            # Center blue vertical muntin
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, gy, 1.52)),
                            (0.016, 0.005, 0.35), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
            # Left & right horizontal blue muntin halves (clear of center vertical bar by 8mm!)
            for s_lr in (-1.0, 1.0):
                add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx + s_lr * 0.206, gy, 1.52)),
                                (0.180, 0.005, 0.016), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
            # Secondary capiz grid bars (CrayonYellow mat_idx=4, stepped cleanly in Y by 12mm -> ZERO self-hit!)
            gy2 = side_sgn * 0.095
            for dz_bar in (-0.175, 0.175):
                add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, gy2, 1.52 + dz_bar)),
                                (0.37, 0.0045, 0.011), bevel=0.002, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)
            gy3 = side_sgn * 0.108
            for dx_bar in (-0.195, 0.195):
                add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx + dx_bar, gy3, 1.52)),
                                (0.011, 0.0045, 0.34), bevel=0.002, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)

            # 3b. Twin Propped-Open Angled Corrugated Shutters flanking left & right of cutout!
            shut_h = 0.74
            shut_t = 0.018
            sh_w = 0.255
            sh_ang = math.radians(9.5)
            for s_lr in (-1.0, 1.0):
                hx_hinge = win_cx + s_lr * 0.435
                hy_hinge = side_sgn * 0.159
                dir_x = s_lr * math.cos(sh_ang)
                dir_y = side_sgn * math.sin(sh_ang)
                c_sh = Vector((hx_hinge + dir_x * (sh_w * 0.5),
                               hy_hinge + dir_y * (sh_w * 0.5),
                               1.52))
                rot_z = math.atan2(dir_y, dir_x)
                rot_sh = Matrix.Rotation(rot_z, 3, 'Z')
                add_beveled_box(bm, uv_layer, col_layer, c_sh,
                                (sh_w * 0.5, shut_t * 0.5, shut_h * 0.5),
                                rot_mat=rot_sh, bevel=0.003, mat_idx=0,
                                vcol=(*COL_KRAFT_LIGHT, 1.0), smooth=False, simple=True)

                # Masking-tape shutter hinge patch cleanly proud at |Y| = 0.186m (>=7mm clear of angled shutter!)
                for z_t in (1.28, 1.76):
                    add_beveled_box(bm, uv_layer, col_layer,
                                    Vector((hx_hinge, side_sgn * 0.186, z_t)),
                                    (0.052, 0.0028, 0.022),
                                    rot_mat=Matrix.Rotation(side_sgn * s_lr * math.radians(5.0), 3, 'Z'),
                                    bevel=0.001, mat_idx=2, vcol=(*COL_MASKING_TAPE, 1.0), simple=True)

            # 3c. Cute Pitched Corrugated Cardboard Window Rain-Brow Hood (Bahay Kubo awning!)
            brow_rot = Matrix.Rotation(side_sgn * math.radians(22.0), 3, 'X')
            add_beveled_box(bm, uv_layer, col_layer,
                            Vector((win_cx, side_sgn * 0.182, 1.985)),
                            (0.46, 0.028, 0.010), rot_mat=brow_rot, bevel=0.003,
                            mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)

    # ------------------------------------------------------------------
    # 4. Arched Doorway Trim Frame & Cute Doorknob on Center Panel (Front & Back!)
    # ------------------------------------------------------------------
    for side_sgn in (-1.0, 1.0):
        dy = side_sgn * (WALL_CORE_HY + 0.014)
        # Left & right vertical cardboard doorway jamb strips (Z in [0.08, 1.36], clear of base cuffs & arch!)
        for s_lr in (-1.0, 1.0):
            add_beveled_box(bm, uv_layer, col_layer, Vector((s_lr * 0.515, dy, 0.72)),
                            (0.030, 0.006, 0.635), bevel=0.002, mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)
        # Curved arch header made of 5 clean faceted cardboard arch blocks (zero overlap!)
        for a_i in range(5):
            a_mid = math.radians(lerp(20.0, 160.0, a_i / 4.0))
            ax = 0.505 * math.cos(a_mid)
            az = 1.38 + 0.43 * math.sin(a_mid)
            rot_a = Matrix.Rotation(-a_mid + math.pi * 0.5, 3, 'Y')
            add_beveled_box(bm, uv_layer, col_layer, Vector((ax, dy, az)),
                            (0.105, 0.006, 0.028), rot_mat=rot_a, bevel=0.002,
                            mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)
        # Recessed doorway wooden plank accent lines inside the dark doorway pane (Y = side_sgn * 0.080)
        for z_pl in (0.34, 0.68, 1.02, 1.34):
            add_beveled_box(bm, uv_layer, col_layer, Vector((0.0, side_sgn * 0.080, z_pl)),
                            (0.41, 0.0045, 0.014), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
        # Cute round cardboard playhouse doorknob (CrayonYellow mat_idx=4, clear of doorway planks!)
        add_uv_sphere(bm, uv_layer, col_layer, Vector((0.34, side_sgn * 0.102, 0.86)),
                      (0.042, 0.016, 0.042), n_lon=8, n_lat=3, mat_idx=4,
                      vcol_bot=(*COL_CRAYON_YELLOW, 1.0), vcol_top=(1.0, 0.86, 0.25, 1.0))

    # ------------------------------------------------------------------
    # 5. Thick Diagonal Pale Cream Masking Tape Strips (mat_idx=2 MaskingTape)
    #    Patching vertical seams, gable corners, and outer cardboard box edges!
    # ------------------------------------------------------------------
    tape_specs = [
        # (x, z, half_len, half_wid, tilt_deg, layer_off)
        (-1.00, 0.42, 0.22, 0.042,  22.0, 0),
        (-1.00, 0.96, 0.23, 0.044, -18.0, 1),
        (-1.00, 1.56, 0.22, 0.042,  16.0, 0),
        (-1.00, 2.12, 0.24, 0.044, -24.0, 1),
        ( 1.00, 0.46, 0.22, 0.042, -22.0, 0),
        ( 1.00, 1.04, 0.23, 0.044,  20.0, 1),
        ( 1.00, 1.60, 0.22, 0.042, -15.0, 0),
        ( 1.00, 2.14, 0.24, 0.044,  24.0, 1),
        (-2.74, 2.08, 0.19, 0.038, -30.0, 0),
        ( 2.74, 2.10, 0.19, 0.038,  30.0, 0),
        (-2.76, 0.34, 0.17, 0.036,  28.0, 0),
        ( 2.76, 0.36, 0.17, 0.036, -26.0, 0),
    ]
    for side_sgn in (-1.0, 1.0):
        for tx, tz, hl, hw, tilt_d, layer_i in tape_specs:
            ty = side_sgn * (WALL_CORE_HY + 0.013 + layer_i * 0.009)
            rot_t = Matrix.Rotation(math.radians(tilt_d), 3, 'Y')
            add_beveled_box(bm, uv_layer, col_layer, Vector((tx, ty, tz)),
                            (hl, 0.0028, hw), rot_mat=rot_t, bevel=0.001,
                            mat_idx=2, vcol=(*COL_MASKING_TAPE, 1.0), simple=True)

    # ------------------------------------------------------------------
    # 6. Cheerful Kid-Drawn Crayon Relief Art (CrayonRed=3, CrayonYellow=4, CrayonBlue=5)
    #    Plank lines, smiling Philippine sun, and blooming gumamela flowers (ZERO overlaps!)
    # ------------------------------------------------------------------
    def add_crayon_sun(cx, cz, side_sgn, r_core=0.135):
        cy = side_sgn * (WALL_CORE_HY + 0.012)
        add_uv_sphere(bm, uv_layer, col_layer, Vector((cx, cy, cz)),
                      (r_core, 0.0055, r_core), n_lon=10, n_lat=3, mat_idx=4,
                      vcol_bot=(*COL_CRAYON_YELLOW, 1.0), vcol_top=(1.0, 0.84, 0.18, 1.0))
        for k in range(8):
            ang = (k / 8.0) * 2.0 * math.pi + 0.15
            rc = r_core + 0.088
            rx = cx + math.cos(ang) * rc
            rz = cz + math.sin(ang) * rc
            rot_r = Matrix.Rotation(-ang, 3, 'Y')
            add_beveled_box(bm, uv_layer, col_layer, Vector((rx, cy, rz)),
                            (0.056, 0.0038, 0.016), rot_mat=rot_r, bevel=0.0018,
                            mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)

    def add_crayon_gumamela(cx, cz, side_sgn, scale=1.0):
        """Joyful kid-drawn 5-petal red hibiscus (gumamela) flower with yellow center!"""
        cy = side_sgn * (WALL_CORE_HY + 0.012)
        # Yellow stamen center cleanly proud in Y (+8mm clear of petals!)
        add_uv_sphere(bm, uv_layer, col_layer, Vector((cx, cy + side_sgn * 0.009, cz)),
                      (0.040 * scale, 0.004, 0.040 * scale), n_lon=6, n_lat=2, mat_idx=4,
                      vcol_bot=(*COL_CRAYON_YELLOW, 1.0))
        # 5 plump rounded red petals spaced cleanly around center (r=0.105 > 2*0.052*sin(36°)=0.061 -> ZERO petal overlap!)
        for k in range(5):
            ang = (k / 5.0) * 2.0 * math.pi + 0.30
            pr = 0.105 * scale
            px = cx + math.cos(ang) * pr
            pz = cz + math.sin(ang) * pr
            rot_p = Matrix.Rotation(-ang, 3, 'Y')
            add_uv_sphere(bm, uv_layer, col_layer, Vector((px, cy, pz)),
                          (0.052 * scale, 0.004, 0.036 * scale), rot_mat=rot_p,
                          n_lon=6, n_lat=2, mat_idx=3, vcol_bot=(*COL_CRAYON_RED, 1.0))

    for side_sgn in (-1.0, 1.0):
        cy_art = side_sgn * (WALL_CORE_HY + 0.011)
        # Center gable: Smiling Philippine Sun right below peak + twin Gumamela flowers!
        add_crayon_sun(0.0, 2.36, side_sgn, r_core=0.132)
        add_crayon_gumamela(-0.56, 2.05, side_sgn, scale=0.88)
        add_crayon_gumamela( 0.56, 2.05, side_sgn, scale=0.88)

        # Left & Right panels: cheerful Bahay Kubo horizontal plank lines (Z=0.28, 0.50) below blooming flowers (Z=0.86)!
        for px_c in (-2.00, 2.00):
            for z_pl, hlen in [(0.28, 0.54), (0.50, 0.56)]:
                add_beveled_box(bm, uv_layer, col_layer, Vector((px_c, cy_art, z_pl)),
                                (hlen, 0.0035, 0.017), bevel=0.0015, mat_idx=5,
                                vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
            # Accent diagonal Bahay Kubo bamboo-weave yellow crayon ticks strictly between Z=0.28 & Z=0.50!
            for dx_t in (-0.34, 0.0, 0.34):
                add_beveled_box(bm, uv_layer, col_layer, Vector((px_c + dx_t, cy_art, 0.39)),
                                (0.055, 0.0035, 0.013),
                                rot_mat=Matrix.Rotation(math.radians(24.0 * (1 if dx_t >= 0 else -1)), 3, 'Y'),
                                bevel=0.0015, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)

        # Big joyful Gumamela flowers centered cleanly at Z=0.84 (Z in [0.68..1.00], well clear of planks & window!)
        add_crayon_gumamela(-2.00, 0.84, side_sgn, scale=1.08)
        add_crayon_gumamela( 2.00, 0.84, side_sgn, scale=1.08)
        # Upper crayon bunting / trim stripes along left & right top wall margin (Z=2.14, cleanly clear of corner tape!)
        for bx in (-2.22, -1.78, 1.78, 2.22):
            add_beveled_box(bm, uv_layer, col_layer, Vector((bx, cy_art, 2.14)),
                            (0.15, 0.0035, 0.017),
                            rot_mat=Matrix.Rotation(math.radians(7.0 if bx < 0 else -7.0), 3, 'Y'),
                            bevel=0.0015, mat_idx=3, vcol=(*COL_CRAYON_RED, 1.0), simple=True)

    # Remove any unlinked interior grid verts left inside recessed window/doorway openings -> loose == 0!
    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(46.0))
    return me


# ---------------------------------------------------------------------------
# MODULAR HINGED BAHAY-BAHAYAN FORT KIT (Unfolding Wings + Fluttering Shutters!)
# Exact 6.000m x 0.420m x 3.000m when assembled in Unity; every module 0/0/0/0/0!
# ---------------------------------------------------------------------------
def _add_crayon_sun_mod(bm, uv_layer, col_layer, cx, cz, side_sgn, r_core=0.135):
    cy = side_sgn * (WALL_CORE_HY + 0.012)
    add_uv_sphere(bm, uv_layer, col_layer, Vector((cx, cy, cz)),
                  (r_core, 0.0055, r_core), n_lon=10, n_lat=3, mat_idx=4,
                  vcol_bot=(*COL_CRAYON_YELLOW, 1.0), vcol_top=(1.0, 0.84, 0.18, 1.0))
    for k in range(8):
        ang = (k / 8.0) * 2.0 * math.pi + 0.15
        rc = r_core + 0.088
        rx = cx + math.cos(ang) * rc
        rz = cz + math.sin(ang) * rc
        rot_r = Matrix.Rotation(-ang, 3, 'Y')
        add_beveled_box(bm, uv_layer, col_layer, Vector((rx, cy, rz)),
                        (0.056, 0.0038, 0.016), rot_mat=rot_r, bevel=0.0018,
                        mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)


def _add_crayon_gumamela_mod(bm, uv_layer, col_layer, cx, cz, side_sgn, scale=1.0):
    cy = side_sgn * (WALL_CORE_HY + 0.012)
    add_uv_sphere(bm, uv_layer, col_layer, Vector((cx, cy + side_sgn * 0.009, cz)),
                  (0.040 * scale, 0.004, 0.040 * scale), n_lon=6, n_lat=2, mat_idx=4,
                  vcol_bot=(*COL_CRAYON_YELLOW, 1.0))
    for k in range(5):
        ang = (k / 5.0) * 2.0 * math.pi + 0.30
        pr = 0.105 * scale
        px = cx + math.cos(ang) * pr
        pz = cz + math.sin(ang) * pr
        rot_p = Matrix.Rotation(-ang, 3, 'Y')
        add_uv_sphere(bm, uv_layer, col_layer, Vector((px, cy, pz)),
                      (0.052 * scale, 0.004, 0.036 * scale), rot_mat=rot_p,
                      n_lon=6, n_lat=2, mat_idx=3, vcol_bot=(*COL_CRAYON_RED, 1.0))


def build_bahay_center_mesh(name="ME_SM_Prop_BahayCenter"):
    """
    Center gabled cardboard fort panel (X in [-0.996..+0.996], Z in [0..3.000m], pivot (0,0,0)):
      - Pitched corrugated roof eaves + masking-tape ridge crown (Z=3.000m!)
      - Recessed arched playhouse doorway + jambs + crayon planks + doorknob
      - Smiling crayon sun + twin gumamela flowers + inner hinge-margin tape strips
      - Material slots: 0:CardboardKraft 1:CardboardDark 2:MaskingTape 3:CrayonRed 4:CrayonYellow 5:CrayonBlue
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    _add_recessed_cardboard_panel(bm, uv_layer, col_layer, 1, -0.996, 0.996,
                                  open_rect=(-0.48, 0.48, 0.08, 1.78), arched_top=True)

    slope_ang = math.atan2(0.490, 0.996)
    eave_len = 1.12
    eave_thick = 0.036
    eave_hy = 0.198
    for sgn in (-1.0, 1.0):
        rot_eave = Matrix.Rotation(sgn * slope_ang, 3, 'Y')
        along_slope = Vector((sgn * math.cos(slope_ang), 0.0, -math.sin(slope_ang)))
        up_slope    = Vector((sgn * math.sin(slope_ang), 0.0,  math.cos(slope_ang)))
        c_eave = Vector((sgn * 0.016, 0.0, 2.930)) + along_slope * (eave_len * 0.5) + up_slope * (eave_thick * 0.5)
        add_beveled_box(bm, uv_layer, col_layer, c_eave,
                        (eave_len * 0.5, eave_hy, eave_thick * 0.5),
                        rot_mat=rot_eave, bevel=0.005, mat_idx=0,
                        vcol=(*COL_KRAFT_LIGHT, 1.0), smooth=False, simple=True)

    add_beveled_box(bm, uv_layer, col_layer, Vector((0.0, 0.0, 2.989)),
                    (0.088, 0.204, 0.011), bevel=0.004, mat_idx=2,
                    vcol=(*COL_MASKING_TAPE, 1.0), smooth=False, simple=True)

    for side_sgn in (-1.0, 1.0):
        for bx0, bx1 in [(-0.96, -0.58), (0.58, 0.96)]:
            add_beveled_box(bm, uv_layer, col_layer,
                            Vector((0.5 * (bx0 + bx1), side_sgn * (WALL_CORE_HY + 0.022), 0.052)),
                            (0.5 * (bx1 - bx0), 0.011, 0.052), bevel=0.003, mat_idx=0,
                            vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, simple=True)

        dy = side_sgn * (WALL_CORE_HY + 0.014)
        for s_lr in (-1.0, 1.0):
            add_beveled_box(bm, uv_layer, col_layer, Vector((s_lr * 0.515, dy, 0.72)),
                            (0.030, 0.006, 0.635), bevel=0.002, mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)
        for a_i in range(5):
            a_mid = math.radians(lerp(20.0, 160.0, a_i / 4.0))
            ax = 0.505 * math.cos(a_mid)
            az = 1.38 + 0.43 * math.sin(a_mid)
            rot_a = Matrix.Rotation(-a_mid + math.pi * 0.5, 3, 'Y')
            add_beveled_box(bm, uv_layer, col_layer, Vector((ax, dy, az)),
                            (0.105, 0.006, 0.028), rot_mat=rot_a, bevel=0.002,
                            mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)
        for z_pl in (0.34, 0.68, 1.02, 1.34):
            add_beveled_box(bm, uv_layer, col_layer, Vector((0.0, side_sgn * 0.080, z_pl)),
                            (0.41, 0.0045, 0.014), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
        add_uv_sphere(bm, uv_layer, col_layer, Vector((0.34, side_sgn * 0.102, 0.86)),
                      (0.042, 0.016, 0.042), n_lon=8, n_lat=3, mat_idx=4,
                      vcol_bot=(*COL_CRAYON_YELLOW, 1.0), vcol_top=(1.0, 0.86, 0.25, 1.0))

        # Hinge-edge masking tape strips neatly seated within center panel margin |X| <= 0.985!
        for tx, tz, tilt_d, layer_i in [
            (-0.84, 0.44,  18.0, 0), (-0.84, 1.00, -16.0, 1), (-0.84, 1.58,  15.0, 0), (-0.84, 2.12, -20.0, 1),
            ( 0.84, 0.48, -18.0, 0), ( 0.84, 1.06,  16.0, 1), ( 0.84, 1.62, -15.0, 0), ( 0.84, 2.14,  20.0, 1),
        ]:
            ty = side_sgn * (WALL_CORE_HY + 0.013 + layer_i * 0.008)
            add_beveled_box(bm, uv_layer, col_layer, Vector((tx, ty, tz)),
                            (0.135, 0.0028, 0.040), rot_mat=Matrix.Rotation(math.radians(tilt_d), 3, 'Y'),
                            bevel=0.001, mat_idx=2, vcol=(*COL_MASKING_TAPE, 1.0), simple=True)

        _add_crayon_sun_mod(bm, uv_layer, col_layer, 0.0, 2.36, side_sgn, r_core=0.132)
        _add_crayon_gumamela_mod(bm, uv_layer, col_layer, -0.56, 2.05, side_sgn, scale=0.84)
        _add_crayon_gumamela_mod(bm, uv_layer, col_layer,  0.56, 2.05, side_sgn, scale=0.84)

    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(46.0))
    return me


def build_bahay_wing_mesh(side='L', name=None):
    """
    Hinged unfolding Left or Right cardboard wing panel pivoted cleanly at its fold hinge (0,0,0):
      - side='L': panel spans local X in [-2.000, -0.004] (mounts at world X = -1.000m!)
      - side='R': panel spans local X in [+0.004, +2.000] (mounts at world X = +1.000m!)
      - Built WITHOUT shutters so Unity mounts live fluttering SM_Prop_BahayShutter on all 4 hinges!
      - Material slots: 0:CardboardKraft 1:CardboardDark 2:MaskingTape 3:CrayonRed 4:CrayonYellow 5:CrayonBlue
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    is_l = (side == 'L')
    if name is None:
        name = "ME_SM_Prop_BahayWingL" if is_l else "ME_SM_Prop_BahayWingR"
    pid = 0 if is_l else 2
    x_min, x_max = (-3.000, -1.004) if is_l else (1.004, 3.000)
    win_cx = -2.00 if is_l else 2.00
    hinge_x = -1.000 if is_l else 1.000

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    _add_recessed_cardboard_panel(bm, uv_layer, col_layer, pid, x_min, x_max,
                                  open_rect=(win_cx - 0.42, win_cx + 0.42, 1.14, 1.90), arched_top=False)

    # Top folded cardboard flap lip
    fx0, fx1 = (-2.96, -1.16) if is_l else (1.16, 2.96)
    za, zb = _wall_top_z(pid, fx0), _wall_top_z(pid, fx1)
    tilt = math.atan2(zb - za, fx1 - fx0)
    add_beveled_box(bm, uv_layer, col_layer, Vector((0.5 * (fx0 + fx1), 0.0, 0.5 * (za + zb) + 0.026)),
                    (0.5 * (fx1 - fx0), 0.154, 0.014), rot_mat=Matrix.Rotation(-tilt, 3, 'Y'),
                    bevel=0.004, mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, simple=True)

    for side_sgn in (-1.0, 1.0):
        # Base stabilizer cuff
        bx0, bx1 = (-2.96, -1.18) if is_l else (1.18, 2.96)
        add_beveled_box(bm, uv_layer, col_layer,
                        Vector((0.5 * (bx0 + bx1), side_sgn * (WALL_CORE_HY + 0.022), 0.052)),
                        (0.5 * (bx1 - bx0), 0.011, 0.052), bevel=0.003, mat_idx=0,
                        vcol=(*COL_KRAFT_DARK, 1.0), smooth=False, simple=True)

        # Recessed capiz window crayon grid + rain-brow hood
        gy = side_sgn * 0.082
        add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, gy, 1.52)),
                        (0.016, 0.005, 0.35), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
        for s_lr in (-1.0, 1.0):
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx + s_lr * 0.206, gy, 1.52)),
                            (0.180, 0.005, 0.016), bevel=0.002, mat_idx=5, vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
        for dz_bar in (-0.175, 0.175):
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, side_sgn * 0.095, 1.52 + dz_bar)),
                            (0.37, 0.0045, 0.011), bevel=0.002, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)
        for dx_bar in (-0.195, 0.195):
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx + dx_bar, side_sgn * 0.108, 1.52)),
                            (0.011, 0.0045, 0.34), bevel=0.002, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)
        add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, side_sgn * 0.182, 1.985)),
                        (0.46, 0.028, 0.010), rot_mat=Matrix.Rotation(side_sgn * math.radians(22.0), 3, 'X'),
                        bevel=0.003, mat_idx=0, vcol=(*COL_KRAFT_DARK, 1.0), simple=True)

        # Corner & hinge-side masking tape patches cleanly inside panel X range!
        t_outer_x = -2.74 if is_l else 2.74
        t_inner_x = -1.16 if is_l else 1.16
        t_sgn = -1.0 if is_l else 1.0
        for tx, tz, hl, hw, tilt_d, layer_i in [
            (t_outer_x, 2.08, 0.19, 0.038,  30.0 * t_sgn, 0),
            (t_outer_x, 0.34, 0.17, 0.036, -28.0 * t_sgn, 0),
            (t_inner_x, 0.44, 0.13, 0.040, -18.0 * t_sgn, 0),
            (t_inner_x, 1.58, 0.13, 0.040,  16.0 * t_sgn, 0),
        ]:
            ty = side_sgn * (WALL_CORE_HY + 0.013 + layer_i * 0.008)
            add_beveled_box(bm, uv_layer, col_layer, Vector((tx, ty, tz)),
                            (hl, 0.0028, hw), rot_mat=Matrix.Rotation(math.radians(tilt_d), 3, 'Y'),
                            bevel=0.001, mat_idx=2, vcol=(*COL_MASKING_TAPE, 1.0), simple=True)

        # Kid-drawn Bahay Kubo planks + bamboo ticks + big Gumamela flower + bunting
        cy_art = side_sgn * (WALL_CORE_HY + 0.011)
        for z_pl, hlen in [(0.28, 0.54), (0.50, 0.56)]:
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx, cy_art, z_pl)),
                            (hlen, 0.0035, 0.017), bevel=0.0015, mat_idx=5,
                            vcol=(*COL_CRAYON_BLUE, 1.0), simple=True)
        for dx_t in (-0.34, 0.0, 0.34):
            add_beveled_box(bm, uv_layer, col_layer, Vector((win_cx + dx_t, cy_art, 0.39)),
                            (0.055, 0.0035, 0.013),
                            rot_mat=Matrix.Rotation(math.radians(24.0 * (1 if dx_t >= 0 else -1)), 3, 'Y'),
                            bevel=0.0015, mat_idx=4, vcol=(*COL_CRAYON_YELLOW, 1.0), simple=True)
        _add_crayon_gumamela_mod(bm, uv_layer, col_layer, win_cx, 0.84, side_sgn, scale=1.08)
        for dx_b in (-0.22, 0.22):
            bx = win_cx + dx_b
            add_beveled_box(bm, uv_layer, col_layer, Vector((bx, cy_art, 2.14)),
                            (0.15, 0.0035, 0.017),
                            rot_mat=Matrix.Rotation(math.radians(7.0 if bx < 0 else -7.0), 3, 'Y'),
                            bevel=0.0015, mat_idx=3, vcol=(*COL_CRAYON_RED, 1.0), simple=True)

    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)
    # Shift cleanly so fold-hinge seam lies EXACTLY on local X = 0.000m!
    bmesh.ops.translate(bm, vec=Vector((-hinge_x, 0.0, 0.0)), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(46.0))
    return me


def build_bahay_shutter_mesh(name="ME_SM_Prop_BahayShutter"):
    """
    Single hinged corrugated cardboard window shutter + masking-tape hinge strips:
      - Origin (0, 0, 0) at exact vertical hinge edge!
      - Extends along local +X [0.004..0.259m], centered in Y [-0.009..+0.009m] & Z [-0.370..+0.370m].
      - Material slots: 0: CardboardKraft, 1: MaskingTape
      - 100% watertight manifold (0/0/0/0/0 Mesh Census!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    sh_w, sh_t, sh_h = 0.255, 0.018, 0.740
    add_beveled_box(bm, uv_layer, col_layer,
                    Vector((0.004 + sh_w * 0.5, 0.0, 0.0)),
                    (sh_w * 0.5, sh_t * 0.5, sh_h * 0.5),
                    bevel=0.003, mat_idx=0, vcol=(*COL_KRAFT_LIGHT, 1.0), smooth=False, simple=True)

    # Twin masking-tape hinge strips cleanly proud on BOTH front & back of the shutter hinge edge!
    for y_sgn in (-1.0, 1.0):
        for z_off in (-0.24, 0.24):
            add_beveled_box(bm, uv_layer, col_layer,
                            Vector((0.044, y_sgn * (sh_t * 0.5 + 0.0055), z_off)),
                            (0.036, 0.0024, 0.022),
                            bevel=0.001, mat_idx=1, vcol=(*COL_MASKING_TAPE, 1.0), smooth=False, simple=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(46.0))
    return me


# ---------------------------------------------------------------------------
# VFX 1: SM_FX_Paeng_GagambaWebWatch (2.0m radius, Z=0.015m -> 6.0m in Unity!)
# LUSH AAA V2 UPGRADE: 12 radial spokes, 4 catenary loops, 32 glowing dew beads!
# ---------------------------------------------------------------------------
def build_gagamba_web_watch_mesh(name="ME_SM_FX_Paeng_GagambaWebWatch"):
    """
    Lush, vibrant organic gossamer orb-weaver spider-silk radar web grounded at Z=0.015m:
      - Material slots:
          0: SilkThread     (12 vaulted golden-ivory radial spokes + 4 lush catenary silk loops!)
          1: AmberDew       (32 glistening sunlit golden-amber dewdrop beads catching Manila sun!)
          2: ChalkAmberRing (bold hand-drawn amber tisa boundary ring + subtle inner accent strokes!)
      - Rich, unmistakable TPS readability with silky soft feathered edges and zero harsh spikes!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_rad = 12
    spoke_angles = [
        (k / float(n_rad)) * 2.0 * math.pi + 0.055 * math.sin(k * 2.3 + 0.7)
        for k in range(n_rad)
    ]

    def web_z(r):
        # Graceful vaulted orb-web tension dome rising softly toward center matchbox perch
        return 0.018 + 0.044 * ((1.0 - clamp(r / 1.96, 0.0, 1.0)) ** 1.45)

    # 1. 12 Lush Radial Gossamer Silk Strands (mat_idx=0 SilkThread)
    for k, th in enumerate(spoke_angles):
        n_s = 10
        r_end = 1.92 + 0.035 * math.sin(k * 1.9)
        pts, widths, cups = [], [], []
        for i in range(n_s):
            u = i / float(n_s - 1)
            rr = lerp(0.11, r_end, u)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, web_z(rr))))
            widths.append(lerp(0.038, 0.025, u))
            cups.append(0.006)
        frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, widths, cups,
                          vcol=(*COL_SILK_IVORY, 0.95), mat_idx=0)

    # 2. 4 Full Catenary-Curved Concentric Orb-Weaver Silk Web Loops (mat_idx=0 SilkThread)
    loop_radii = [0.46, 0.92, 1.38, 1.82]
    for l_idx, r_loop in enumerate(loop_radii):
        for k in range(n_rad):
            th0 = spoke_angles[k]
            th1 = spoke_angles[(k + 1) % n_rad]
            if th1 < th0:
                th1 += 2.0 * math.pi
            n_c = 6
            pts, widths, cups = [], [], []
            for i in range(n_c):
                u = i / float(n_c - 1)
                th = lerp(th0, th1, u)
                sag = 1.0 - (0.098 + 0.018 * l_idx * 0.25) * math.sin(u * math.pi)
                rr = r_loop * sag
                pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, web_z(rr) + 0.004)))
                widths.append(0.030 + 0.006 * (1.0 - abs(2.0 * u - 1.0)))
                cups.append(0.005)
            frames = compute_frames_from_pts(pts, ref_up=Vector((0.0, 0.0, 1.0)))
            add_cupped_ribbon(bm, uv_layer, col_layer, frames, widths, cups,
                              vcol=(*COL_SILK_IVORY, 0.92), mat_idx=0)

    # 3. 32 Radiant Sunlit Amber Dewdrop Beads at Web Nodes (mat_idx=1 AmberDew — rich sunlit sparkles!)
    add_uv_sphere(bm, uv_layer, col_layer, Vector((0.0, 0.0, web_z(0.0) + 0.024)),
                  (0.068, 0.068, 0.050), n_lon=8, n_lat=3, mat_idx=1,
                  vcol_bot=(*COL_AMBER_DEW, 1.0), vcol_top=(1.0, 0.96, 0.78, 1.0))
    dew_count = 0
    for l_idx, r_loop in enumerate(loop_radii):
        for k, th in enumerate(spoke_angles):
            if (k + l_idx) % 2 == 0 or (l_idx == 3 and k % 3 == 0):
                if dew_count >= 31:
                    continue
                rad_b = 0.038 + 0.013 * (0.5 + 0.5 * math.sin(k * 2.1 + l_idx))
                px = math.cos(th) * r_loop
                py = math.sin(th) * r_loop
                pz = web_z(r_loop) + rad_b * 0.65
                add_uv_sphere(bm, uv_layer, col_layer, Vector((px, py, pz)),
                              (rad_b, rad_b, rad_b * 0.84), n_lon=6, n_lat=2, mat_idx=1,
                              vcol_bot=(*COL_AMBER_DEW, 1.0), vcol_top=(1.0, 0.97, 0.78, 1.0))
                dew_count += 1

    # 4. Bold Hand-Drawn Amber Chalk Perimeter Ring at r=1.95m (mat_idx=2 ChalkAmberRing)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.10
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.08
        n_s = 14
        pts = []
        for i in range(n_s):
            th = lerp(a0, a1, i / float(n_s - 1))
            rr = 1.95 + 0.020 * math.sin(th * 3.0 + q_idx)
            pts.append((math.cos(th) * rr, math.sin(th) * rr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.122, z=0.015 + q_idx * 0.0005,
            wobble_amp=0.014, seed=1.4 + q_idx * 2.1, mat_idx=2,
            vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: SM_FX_Paeng_TumbangBurst (2.0m radius, Z=0.0m -> 3.0m in Unity!)
# LUSH AAA V2 UPGRADE: 16 layered billowing sunlit dust clouds + 3 kinetic sweeps!
# ---------------------------------------------------------------------------
def build_tumbang_burst_mesh(name="ME_SM_FX_Paeng_TumbangBurst"):
    """
    Rich, punchy, silky stylized Tumbang Preso impact burst:
      - Material slots:
          0: DustCloud       (16 rich two-tier overlapping smooth multi-lobe Manila dust billows!)
          1: ChalkOrangeRing (bold hand-drawn orange-ochre blast ring + iconic preso can circle + 6 skid dashes!)
          2: KineticAirSweep (3 sweeping curved kinetic air-gust ribbons — ZERO sharp shards!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Lush Two-Tier Billowing Street-Dust Cloud Torus: 12 Primary + 4 Rising Accent Crown Billows (mat_idx=0)
    n_puffs = 12
    for i in range(n_puffs):
        th = (i / float(n_puffs)) * 2.0 * math.pi + 0.10 * math.sin(i * 2.7)
        is_hi = (i % 2 == 0)
        r_c = (1.14 if is_hi else 1.36) + 0.09 * math.sin(i * 1.9)
        rx = (0.56 if is_hi else 0.48) + 0.06 * math.cos(i * 2.3)
        ry = (0.50 if is_hi else 0.44) + 0.05 * math.sin(i * 1.7)
        rz = (0.35 if is_hi else 0.27) + 0.05 * math.cos(i * 2.9)
        z_c = rz * 0.96 + (0.09 if is_hi else 0.02)
        vcol_b = (*lerp_rgb(COL_DUST_TERRA, COL_CHALK_ORANGE, 0.20), 1.0)
        vcol_t = (*COL_DUST_CREAM, 1.0)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * r_c, math.sin(th) * r_c, z_c)),
            radii=(rx, ry, rz),
            rot_euler=Euler((0.06 * math.sin(i), 0.06 * math.cos(i), th), 'XYZ'),
            lobe_amp=0.11, seed=2.2 + i * 1.43, n_rad=14, n_rings=5, mat_idx=0,
            vcol_bot=vcol_b, vcol_top=vcol_t,
        )

    # 4 Secondary Upper Sunlit Crown Billows for layered AAA stylized volume!
    for j in range(4):
        th = j * (0.5 * math.pi) + 0.42
        r_c = 1.04 + 0.08 * math.sin(j * 2.1)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * r_c, math.sin(th) * r_c, 0.48 + 0.05 * math.cos(j * 1.7))),
            radii=(0.36, 0.32, 0.24),
            rot_euler=Euler((0.08 * math.cos(j), 0.06 * math.sin(j), th + 0.3), 'XYZ'),
            lobe_amp=0.12, seed=20.0 + j * 2.9, n_rad=12, n_rings=4, mat_idx=0,
            vcol_bot=(*lerp_rgb(COL_DUST_TERRA, COL_DUST_CREAM, 0.38), 1.0),
            vcol_top=(1.0, 0.96, 0.84, 1.0),
        )

    # 2. Bold Hand-Drawn Orange-Ochre Chalk Impact Ring + Iconic Can Circle (mat_idx=1 ChalkOrangeRing)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.09
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.07
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (1.92 + 0.025 * math.sin(i * 0.9 + q_idx)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (1.92 + 0.025 * math.sin(i * 0.9 + q_idx)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.158, z=0.015 + q_idx * 0.0005,
            wobble_amp=0.016, seed=3.1 + q_idx * 1.9, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 1.0), taper_ends=True, alpha_fade_ends=True,
        )

    # Classic Tumbang Preso center tin-can chalk circle (r=0.55m, 2 overlapping arcs!)
    for s_idx in range(2):
        a0 = s_idx * math.pi - 0.12
        a1 = (s_idx + 1) * math.pi + 0.10
        n_s = 12
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.55,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.55) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.108, z=0.018 + s_idx * 0.0005,
            wobble_amp=0.010, seed=9.4 + s_idx * 2.5, mat_idx=1,
            vcol=(1.0, 0.95, 0.86, 1.0), taper_ends=True, alpha_fade_ends=True,
        )

    # 6 Energetic Outward Kinetic Chalk Scuff Dashes!
    for d_idx in range(6):
        th = (d_idx / 6.0) * 2.0 * math.pi + 0.25
        pts = [(math.cos(th) * lerp(0.68, 1.06, i / 3.0),
                math.sin(th) * lerp(0.68, 1.06, i / 3.0)) for i in range(4)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.070, z=0.019, wobble_amp=0.006, seed=14.0 + d_idx,
            mat_idx=1, vcol=(1.0, 0.95, 0.85, 1.0), taper_ends=True, alpha_fade_ends=True,
        )

    # 3. Three Dynamic Smooth Curved Kinetic Air-Gust Ribbons Sweeping Outward (mat_idx=2 KineticAirSweep)
    n_rib = 18
    for r_idx in range(3):
        a_start = r_idx * (2.0 * math.pi / 3.0) + 0.22
        a_span  = math.radians(148.0 if r_idx < 2 else 125.0)
        z_peak  = 0.76 if r_idx == 0 else (0.58 if r_idx == 1 else 0.42)
        pts, widths, cups = [], [], []
        for i in range(n_rib):
            u = i / float(n_rib - 1)
            th = a_start + u * a_span
            rr = lerp(0.56, 1.92, u ** 0.84) + 0.07 * math.sin(u * math.pi * 2.0)
            zz = lerp(0.16, z_peak, math.sin(u * math.pi * 0.84)) + 0.04 * math.sin(u * math.pi * 2.0 + r_idx)
            pts.append(Vector((math.cos(th) * rr, math.sin(th) * rr, zz)))
            env = math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.55
            widths.append(0.055 + (0.24 if r_idx < 2 else 0.16) * env)
            cups.append(0.040 * env)
        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, ri=r_idx: math.radians(24.0 + 20.0 * math.sin(u * math.pi + ri)),
        )
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, widths, cups,
                          vcol=(1.0, 1.0, 1.0, 1.0), mat_idx=2)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: SM_FX_Paeng_CardboardDustRise (6.0m wide along X x 0.68m tall, Z=0.0m!)
# LUSH AAA V2 UPGRADE: 18 layered billowing puffs + wing-unfold chalk sweeps!
# ---------------------------------------------------------------------------
def build_cardboard_dust_rise_mesh(name="ME_SM_FX_Paeng_CardboardDustRise"):
    """
    Lush organic billowing Manila street-dust puffs & chalk-line scuffs along the 6.0m cardboard fort base:
      - Dimensions: 6.00m wide along X [-3.0..+3.0] x ~0.68m tall grounded cleanly at Z=0.000m.
      - Material slots:
          0: DustCloud      (18 layered warm sunlit dust puffs — full base billow + unfolding wing corner curls!)
          1: ChalkCreamLine (hand-drawn powdery chalk-line footprint scuffs + curved wing-unfold sweeps!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. 16 Full Overlapping Billowing Street-Dust Puffs Flanking Front (-Y) & Back (+Y) of 6.0m Wall (mat_idx=0)
    for side_idx, side_sgn in enumerate((-1.0, 1.0)):
        n_side = 8
        for i in range(n_side):
            frac = i / float(n_side - 1)
            px = lerp(-2.60, 2.60, frac) + (0.08 if side_idx == 1 else -0.05) * math.sin(i * 1.9)
            px = clamp(px, -2.60, 2.60)
            rx = 0.44 + 0.08 * math.sin(i * 2.1 + side_idx)
            ry = 0.34 + 0.06 * math.cos(i * 1.7 - side_idx)
            rz = 0.24 + 0.06 * (0.5 + 0.5 * math.sin(i * 2.5 + side_idx * 1.4))
            z_lift = 0.055 * math.sin(frac * math.pi)
            py = side_sgn * (0.38 + 0.08 * math.sin(i * 2.3 + side_idx))
            pz = rz * 1.12 + z_lift
            add_organic_cloud_puff(
                bm, uv_layer, col_layer,
                center=Vector((px, py, pz)),
                radii=(rx, ry, rz),
                rot_euler=Euler((0.05 * side_sgn, 0.05 * math.cos(i), 0.25 * math.sin(i * 1.8)), 'XYZ'),
                lobe_amp=0.10, seed=4.5 + i * 1.6 + side_idx * 10.0, n_rad=14, n_rings=5, mat_idx=0,
                vcol_bot=(*COL_DUST_TERRA, 1.0),
                vcol_top=(*COL_DUST_CREAM, 1.0),
            )

    # 2 Extra Dramatic Corner Curl Billows where the Left & Right Unfolding Cardboard Wings Slam Out!
    for w_sgn in (-1.0, 1.0):
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((w_sgn * 2.86, 0.0, 0.34)),
            radii=(0.34, 0.38, 0.24),
            rot_euler=Euler((0.04, 0.08 * w_sgn, 0.35 * w_sgn), 'XYZ'),
            lobe_amp=0.11, seed=33.0 + w_sgn * 4.2, n_rad=12, n_rings=4, mat_idx=0,
            vcol_bot=(*COL_DUST_TERRA, 1.0),
            vcol_top=(1.0, 0.95, 0.82, 1.0),
        )

    # 2. Powdery Chalk-Line Footprint Scuffs + Curved Wing-Unfold Sweeps (mat_idx=1 ChalkCreamLine)
    for side_idx, side_sgn in enumerate((-1.0, 1.0)):
        for seg_i, (xa, xb) in enumerate([(-2.98, 0.10), (-0.10, 2.98)]):
            n_s = 12
            pts = [(lerp(xa, xb, j / float(n_s - 1)),
                    side_sgn * (0.28 + 0.025 * math.sin(j * 0.9 + seg_i + side_idx)))
                   for j in range(n_s)]
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=0.125, z=0.015 + seg_i * 0.0005,
                wobble_amp=0.016, seed=2.0 + side_idx * 5.0 + seg_i * 2.3,
                mat_idx=1, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
            )

        for k in range(5):
            sx = lerp(-2.35, 2.35, k / 4.0)
            pts = [(sx + 0.04 * math.sin(j + k),
                    side_sgn * lerp(0.32, 0.74, j / 3.0)) for j in range(4)]
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=0.074, z=0.017, wobble_amp=0.008, seed=15.0 + k + side_idx * 7.0,
                mat_idx=1, vcol=(1.0, 0.98, 0.92, 0.88), taper_ends=True, alpha_fade_ends=True,
            )

        # Curved outer wing-sweep chalk arcs celebrating the hinged cardboard wings snapping open!
        for w_sgn in (-1.0, 1.0):
            pts = []
            for j in range(6):
                u = j / 5.0
                ang = lerp(math.radians(34.0), math.radians(4.0), u)
                wx = w_sgn * (1.00 + 1.90 * math.cos(ang))
                wy = side_sgn * (0.30 + 0.66 * math.sin(ang))
                pts.append((wx, wy))
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=0.064, z=0.018, wobble_amp=0.007, seed=18.0 + w_sgn * 3.0 + side_idx,
                mat_idx=1, vcol=(1.0, 0.98, 0.90, 0.88), taper_ends=True, alpha_fade_ends=True,
            )

    for s_end in (-1.0, 1.0):
        pts = [(s_end * 2.95, lerp(-0.34, 0.34, j / 4.0)) for j in range(5)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.095, z=0.018, wobble_amp=0.008, seed=28.0 + s_end,
            mat_idx=1, vcol=(1.0, 1.0, 1.0, 0.96), taper_ends=True, alpha_fade_ends=True,
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: SM_FX_Paeng_GroundPreviewRing (2.0m unit radius, Z=0.015m!)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_SM_FX_Paeng_GroundPreviewRing"):
    """
    Vibrant dual-band amber street-chalk reticle + lush sunlit golden-amber ground wash:
      - Dimensions: 2.00m unit radius grounded cleanly at Z=0.015m (scales to 6m Spider Watch & 3m Can Blast!).
      - Material slots:
          0: ChalkAmberRing (bold outer chalk circle + inner dashed chalk ring + 4 cardinal ticks + preso mark!)
          1: PreviewWash    (lush translucent warm sunlit amber-cream ground wash disc, ZERO center hole!)
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.94,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.94) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.135, z=0.016 + q_idx * 0.0004,
            wobble_amp=0.012, seed=1.9 + q_idx * 2.1, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 0.98), taper_ends=True, alpha_fade_ends=True,
        )

    for d_idx in range(8):
        a0 = d_idx * (0.25 * math.pi) + 0.14
        a1 = a0 + 0.48
        n_s = 6
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.58,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.58) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.095, z=0.018, wobble_amp=0.008, seed=11.0 + d_idx,
            mat_idx=0, vcol=(1.0, 0.96, 0.88, 0.94), taper_ends=True, alpha_fade_ends=True,
        )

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

    add_filled_radial_disc(bm, uv_layer, col_layer, (0.0, 0.0), 1.94, z=0.015,
                           n_seg=32, n_rings=3, mat_idx=1, vcol=(1.0, 1.0, 1.0, 1.0))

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
                      emit_strength=0.0):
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
    cmul.location = (140, 220); cmul.inputs["Factor"].default_value = 0.90
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(cmul.outputs["Result"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Subtle roughness breakup
    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (120, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = clamp(roughness - 0.10, 0.06, 0.98)
    rmap.inputs["To Max"].default_value = clamp(roughness + 0.10, 0.08, 1.00)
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


def make_cardboard_kraft_mat(name="CardboardKraft"):
    """Warm corrugated kraft cardboard with authentic vertical flute lines & organic fiber grain."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (860, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (520, 0)
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-980, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 340)

    # Vertical corrugated flute waves along X!
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.location = (-680, 140)
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.wave_profile = 'SIN'
    wave.inputs["Scale"].default_value = 18.0
    wave.inputs["Distortion"].default_value = 0.8
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    # Warm fibrous kraft paper pulp grain
    n_pulp = nt.nodes.new("ShaderNodeTexNoise"); n_pulp.location = (-680, -120)
    n_pulp.inputs["Scale"].default_value = 16.0
    n_pulp.inputs["Detail"].default_value = 9.0
    n_pulp.inputs["Roughness"].default_value = 0.78
    nt.links.new(tc.outputs["Object"], n_pulp.inputs["Vector"])

    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = 'FLOAT'; mix_h.location = (-400, 20)
    mix_h.inputs["Factor"].default_value = 0.58
    nt.links.new(wave.outputs["Fac"], mix_h.inputs["A"])
    nt.links.new(n_pulp.outputs["Fac"], mix_h.inputs["B"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-160, 140)
    ce = cr.color_ramp.elements
    ce[0].position = 0.20; ce[0].color = (0.78, 0.74, 0.68, 1.0)
    ce[1].position = 0.82; ce[1].color = (1.14, 1.10, 1.04, 1.0)
    nt.links.new(mix_h.outputs["Result"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (180, 220); cmul.inputs["Factor"].default_value = 0.92
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (200, -180)
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(mix_h.outputs["Result"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_silk_thread_mat(name="SilkThread"):
    """Delicate sunlit ivory-gold gossamer spider-silk strand shader (Blender 5.3 BLENDED)."""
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
    bsdf.inputs["Roughness"].default_value = 0.28
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-620, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Soft gossamer cross-profile (bright silky ivory center thread fading gently at V edges)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-320, -180)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0.0, 0.0, 0.0, 1.0)
    ve[1].position = 0.34; ve[1].color = (0.86, 0.86, 0.86, 1.0)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1.0)
    v3 = rv.color_ramp.elements.new(0.66); v3.color = (0.86, 0.86, 0.86, 1.0)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    rgb = nt.nodes.new("ShaderNodeRGB"); rgb.location = (-120, 240)
    rgb.outputs["Color"].default_value = (*COL_SILK_IVORY, 1.0)
    nt.links.new(rgb.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(rgb.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        # Radiant sunlit silk glint so every gossamer thread gleams warmly on bright Manila concrete!
        bsdf.inputs["Emission Strength"].default_value = 0.88

    m_a = nt.nodes.new("ShaderNodeMath"); m_a.operation = 'MULTIPLY'; m_a.location = (160, -140)
    m_a.inputs[1].default_value = 0.92
    nt.links.new(rv.outputs["Color"], m_a.inputs[0])
    nt.links.new(m_a.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_amber_dew_mat(name="AmberDew"):
    """Glowing sunlit golden-amber dewdrop bead perched on spider-silk nodes."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    bsdf.inputs["Roughness"].default_value = 0.12
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.90
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.06

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-120, 120)
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 1.15
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.42, max_alpha=0.95):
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
    n_map.inputs["To Min"].default_value = 0.54; n_map.inputs["To Max"].default_value = 1.00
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


def make_dust_cloud_mat(name="DustCloud"):
    """
    Soft silky billowing sunlit Manila street-dust cloud shader (Blender 5.3 BLENDED).
    Feathers smoothly to 0.0 at grazing edges via LayerWeight + wispy cloud noise so overlapping
    dust billows read as airy sunlit atmospheric dust — ZERO hard polygonal edges or rocks!
    """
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
    n_cl.inputs["Scale"].default_value = 2.8
    n_cl.inputs["Detail"].default_value = 5.5
    n_cl.inputs["Roughness"].default_value = 0.65
    n_cl.inputs["Distortion"].default_value = 0.85
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    hi_rgb = nt.nodes.new("ShaderNodeRGB"); hi_rgb.location = (-580, 460)
    hi_rgb.outputs["Color"].default_value = (*COL_DUST_CREAM, 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 180)
    hmap.inputs["From Min"].default_value = 0.42; hmap.inputs["From Max"].default_value = 0.85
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
        bsdf.inputs["Emission Strength"].default_value = 0.30

    # Aggressive grazing-edge facing feather -> 0.0 at silhouette so ZERO polygonal contour ever shows!
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-580, -220)
    lw.inputs["Blend"].default_value = 0.56

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-300, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.94, 0.94, 0.94, 1.0)
    fe[1].position = 0.44; fe[1].color = (0.58, 0.58, 0.58, 1.0)
    f2 = f_ramp.color_ramp.elements.new(0.78); f2.color = (0.00, 0.00, 0.00, 1.0)
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-280, 0)
    nmap.inputs["From Min"].default_value = 0.22; nmap.inputs["From Max"].default_value = 0.76
    nmap.inputs["To Min"].default_value = 0.52; nmap.inputs["To Max"].default_value = 1.00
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


def make_kinetic_air_sweep_mat(name="KineticAirSweep"):
    """Smooth curved sunlit air-gust slipstream ribbon (Blender 5.3 BLENDED, soft feathered edges)."""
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
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 180)
    mp.inputs["Scale"].default_value = (2.0, 8.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 180)
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Distortion"].default_value = 0.75
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 180)
    n_map.inputs["From Min"].default_value = 0.24; n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.46; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 380)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.12; ce[0].color = (*COL_CHALK_ORANGE, 1.0)
    ce[1].position = 0.50; ce[1].color = (*COL_CHALK_CREAM, 1.0)
    c2 = cr.color_ramp.elements.new(0.88); c2.color = (*COL_AIR_GOLD, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.68

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.26; ve[1].color = (0.88, 0.88, 0.88, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.74); v3.color = (0.88, 0.88, 0.88, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    ru = nt.nodes.new("ShaderNodeValToRGB"); ru.location = (-360, -60)
    ru.color_ramp.interpolation = 'B_SPLINE'
    ue = ru.color_ramp.elements
    ue[0].position = 0.00; ue[0].color = (0, 0, 0, 1)
    ue[1].position = 0.14; ue[1].color = (1, 1, 1, 1)
    u2 = ru.color_ramp.elements.new(0.84); u2.color = (1, 1, 1, 1)
    u3 = ru.color_ramp.elements.new(1.00); u3.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["X"], ru.inputs["Fac"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (-60, -140)
    nt.links.new(ru.outputs["Color"], m1.inputs[0])
    nt.links.new(rv.outputs["Color"], m1.inputs[1])

    mw = nt.nodes.new("ShaderNodeMath"); mw.operation = 'MULTIPLY'; mw.location = (100, -100)
    nt.links.new(m1.outputs["Value"], mw.inputs[0])
    nt.links.new(n_map.outputs["Result"], mw.inputs[1])

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (260, -100)
    ma.inputs[1].default_value = 0.86
    nt.links.new(mw.outputs["Value"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_preview_wash_mat(name="PreviewWash"):
    """Subtle translucent sunlit amber-cream placement wash disc (Blender 5.3 BLENDED, ZERO donut hole!)."""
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
    re[0].position = 0.00; re[0].color = (0.55, 0.55, 0.55, 1)
    re[1].position = 0.36; re[1].color = (0.85, 0.85, 0.85, 1)
    r2 = rad_r.color_ramp.elements.new(0.46); r2.color = (0.95, 0.95, 0.95, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-100, 240)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.10; ce[0].color = (*COL_DUST_CREAM, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_CHALK_AMBER, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.30

    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = 'MULTIPLY'; ma.location = (200, -120)
    ma.inputs[1].default_value = 0.25
    nt.links.new(rad_r.outputs["Color"], ma.inputs[0])
    nt.links.new(ma.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# C06_Paeng Texture Relink + Sunlit Manila BRANCH Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_paeng_textures():
    """Verify C06_Paeng textures resolve cleanly so Paeng renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(PAENG_TEX_DIR, os.path.basename(abs_p))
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

    # Afternoon Manila Sun (shining cleanly onto front -Y faces of wall, props & Paeng!) + Cool Sky Fill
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

    # Gentle dedicated macro fill right over Zone A (the 3 small hero props at X=-9.5) so shadows stay soft!
    mfill_d = bpy.data.lights.new("LGT_Fill_PropsMacro", type='AREA')
    mfill_d.energy = 18.0
    mfill_d.color = (0.94, 0.96, 1.00)
    mfill_d.size = 1.4
    mfill_o = bpy.data.objects.new("LGT_Fill_PropsMacro", mfill_d)
    mfill_o.location = Vector((-9.9, -0.95, 0.85))
    direction = (Vector((-9.5, 0.0, 0.07)) - mfill_o.location).normalized()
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
      - ALL 8: loose==0, degen==0, ngons==0, UV0 in [0..1], evaluated tri counts & local bounds.
      - ALL 4 SOLID HERO PROPS: ALSO assert nonmanifold==0, flipped==0, selfhit==0!
      - SM_Prop_BahayCardboardWall: ALSO assert exact 6.000m x ~0.420m x 3.000m bounds & 3,000-7,500 tris!
    """
    solid_names = {o.name for o in prop_objs}
    all_objs = list(prop_objs) + list(vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C06_PAENG PROPS + VFX) ================")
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
            f"ngons={ngons} loose={loose} degen={degen} {solid_str} "
            f"dims={local_dims} z=[{bb_min[2]:.4f}..{bb_max[2]:.4f}] mats={mats}"
        )

        if loose != 0 or degen != 0:
            failures.append(f"loose/degen on {ob.name}: loose={loose}, degen={degen}")
        if ngons != 0:
            failures.append(f"ngons on {ob.name}: ngons={ngons}")
        if not uv_ok or not (-1e-4 <= u_min and u_max <= 1.0001 and -1e-4 <= v_min and v_max <= 1.0001):
            failures.append(f"UV0 issue on {ob.name}: [{u_min},{u_max}] x [{v_min},{v_max}]")
        if is_solid and (nonmanifold, flipped, selfhit) != (0, 0, 0):
            failures.append(f"Solid manifold FAILED on {ob.name}: nonmanifold={nonmanifold}, flipped={flipped}, selfhit={selfhit}")
        if ob.name == "SM_Prop_BahayCardboardWall":
            if not (3000 <= tris <= 7500):
                failures.append(f"Wall tris {tris} out of [3000..7500]")
            if abs(local_dims[0] - 6.000) > 0.005:
                failures.append(f"Wall width {local_dims[0]} != 6.000m")
            if abs(local_dims[2] - 3.000) > 0.005:
                failures.append(f"Wall height {local_dims[2]} != 3.000m")
            if not (0.39 <= local_dims[1] <= 0.45):
                failures.append(f"Wall thickness {local_dims[1]} not ~0.42m")
            if abs(bb_min[2]) > 0.002:
                failures.append(f"Wall not grounded at Z=0: z_min={bb_min[2]}")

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
    '%': ["11001","11010","00100","01000","10011","00011","00000"],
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
    img_arr[y0:y1, x0:x1, :3] = img_arr[y0:y1, x0:x1, :3] * 0.25 + np.array([0.05, 0.04, 0.08], dtype=np.float32) * 0.75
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_paeng_vfx_p{idx + 1}.png")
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

    out_img = bpy.data.images.new("QA_Paeng_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_paeng_props_vfx_master(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=PAENG_BLEND)
    ensure_paeng_textures()

    # Keep only LOD0 visible on C06_Paeng & his hip props
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Paeng_StreetGames")
    col_vfx   = clear_collection("COL_FX_Paeng_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Exact Slot Names Matching Prompt Spec!)
    # --- Prop 1: Gagamba Matchbox ---
    mat_mb_cover  = make_vcol_pbr_mat("MatchboxCover", roughness=0.66, spec=0.28, noise_scale=85.0,
                                      bump_strength=0.08, bump_dist=0.0015, color_mod_lo=0.90, color_mod_hi=1.06)
    mat_mb_tray   = make_vcol_pbr_mat("MatchboxTray", roughness=0.84, spec=0.18, noise_scale=64.0,
                                      bump_strength=0.14, bump_dist=0.002, color_mod_lo=0.88, color_mod_hi=1.08)
    mat_tingting  = make_vcol_pbr_mat("TingtingStick", roughness=0.58, spec=0.34, noise_scale=28.0,
                                      bump_strength=0.14, bump_dist=0.0015, uv_stretch=(1.0, 1.0, 6.0))
    mat_gag_body  = make_vcol_pbr_mat("GagambaBody", roughness=0.30, spec=0.52, coat=0.45, noise_scale=110.0,
                                      bump_strength=0.06, bump_dist=0.001, color_mod_lo=0.88, color_mod_hi=1.10)
    mat_gag_legs  = make_vcol_pbr_mat("GagambaLegs", roughness=0.36, spec=0.48, coat=0.30, noise_scale=90.0,
                                      bump_strength=0.05, bump_dist=0.001, color_mod_lo=0.86, color_mod_hi=1.08)
    mat_leaf_pad  = make_vcol_pbr_mat("LeafPad", roughness=0.44, spec=0.42, coat=0.22, noise_scale=52.0,
                                      bump_strength=0.12, bump_dist=0.0015)

    # --- Prop 2: Tsinelas ---
    mat_tsin_top   = make_vcol_pbr_mat("TsinelasTop", roughness=0.72, spec=0.22, noise_scale=160.0,
                                       bump_strength=0.12, bump_dist=0.0015, color_mod_lo=0.94, color_mod_hi=1.03)
    mat_tsin_sole  = make_vcol_pbr_mat("TsinelasSole", roughness=0.68, spec=0.26, noise_scale=120.0,
                                       bump_strength=0.14, bump_dist=0.002, color_mod_lo=0.90, color_mod_hi=1.06)
    mat_tsin_strap = make_vcol_pbr_mat("TsinelasStrap", roughness=0.42, spec=0.44, coat=0.28, noise_scale=85.0,
                                       bump_strength=0.05, bump_dist=0.001, color_mod_lo=0.92, color_mod_hi=1.06)

    # --- Prop 3: Lata Can ---
    mat_lata_steel = make_vcol_pbr_mat("LataSteel", roughness=0.24, metallic=0.92, spec=0.60, coat=0.18,
                                       noise_scale=36.0, bump_strength=0.04, bump_dist=0.001,
                                       uv_stretch=(2.0, 2.0, 14.0), color_mod_lo=0.88, color_mod_hi=1.08)
    mat_lata_label = make_vcol_pbr_mat("LataLabel", roughness=0.52, spec=0.35, coat=0.14, noise_scale=72.0,
                                       bump_strength=0.06, bump_dist=0.0015, color_mod_lo=0.90, color_mod_hi=1.06)

    # --- Prop 4: Bahay Cardboard Wall ---
    mat_cb_kraft   = make_cardboard_kraft_mat("CardboardKraft")
    mat_cb_dark    = make_vcol_pbr_mat("CardboardDark", roughness=0.92, spec=0.08, noise_scale=14.0,
                                       bump_strength=0.16, bump_dist=0.006, color_mod_lo=0.78, color_mod_hi=1.10)
    mat_tape       = make_vcol_pbr_mat("MaskingTape", roughness=0.78, spec=0.20, noise_scale=28.0,
                                       bump_strength=0.16, bump_dist=0.003, color_mod_lo=0.90, color_mod_hi=1.06)
    mat_cray_red   = make_vcol_pbr_mat("CrayonRed", roughness=0.64, spec=0.32, coat=0.18, noise_scale=32.0,
                                       bump_strength=0.18, bump_dist=0.003, color_mod_lo=0.88, color_mod_hi=1.08)
    mat_cray_yel   = make_vcol_pbr_mat("CrayonYellow", roughness=0.62, spec=0.32, coat=0.18, noise_scale=32.0,
                                       bump_strength=0.18, bump_dist=0.003, color_mod_lo=0.90, color_mod_hi=1.06)
    mat_cray_blue  = make_vcol_pbr_mat("CrayonBlue", roughness=0.64, spec=0.32, coat=0.18, noise_scale=32.0,
                                       bump_strength=0.18, bump_dist=0.003, color_mod_lo=0.88, color_mod_hi=1.08)

    # --- Natural VFX Materials ---
    mat_silk       = make_silk_thread_mat("SilkThread")
    mat_dew        = make_amber_dew_mat("AmberDew")
    mat_chalk_amb  = make_powdery_chalk_mat("ChalkAmberRing", core_rgb=COL_CHALK_AMBER, edge_rgb=(0.54, 0.19, 0.015),
                                            emit_strength=0.40, max_alpha=0.98)
    mat_dust       = make_dust_cloud_mat("DustCloud")
    mat_chalk_org  = make_powdery_chalk_mat("ChalkOrangeRing", core_rgb=COL_CHALK_ORANGE, edge_rgb=(0.48, 0.10, 0.012),
                                            emit_strength=0.46, max_alpha=0.98)
    mat_air_sweep  = make_kinetic_air_sweep_mat("KineticAirSweep")
    mat_chalk_crm  = make_powdery_chalk_mat("ChalkCreamLine", core_rgb=COL_CHALK_CREAM, edge_rgb=COL_DUST_CREAM,
                                            emit_strength=0.38, max_alpha=0.96)
    mat_prev_wash  = make_preview_wash_mat("PreviewWash")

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
    # 2. Build & Stage Articulated Watertight Hero Props (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    col_mod = clear_collection("COL_Props_Paeng_Modular")

    # Zone A (Macro Showcase at X ~ -9.5m on sunlit concrete, completely clear of Wall & VFX!)
    # 2a. Articulated Gagamba Matchbox Kit (5 watertight modules assembled in threat stance!)
    me_sleeve = build_gagamba_sleeve_mesh()
    ob_matchbox = spawn_obj(
        col_props, "SM_Prop_GagambaMatchbox", me_sleeve,
        [mat_mb_cover],
        loc=(-9.72, 0.02, 0.000), rot_deg=(0.0, 0.0, -18.0), cast_shadow=True,
    )

    me_drawer = build_gagamba_drawer_mesh()
    ob_drawer = spawn_obj(
        col_props, "SM_Prop_GagambaDrawer", me_drawer,
        [mat_mb_tray, mat_leaf_pad],
        loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_drawer.parent = ob_matchbox

    me_stick = build_gagamba_stick_mesh()
    ob_stick = spawn_obj(
        col_props, "SM_Prop_GagambaStick", me_stick,
        [mat_tingting],
        loc=TINGTING_BASE, rot_deg=TINGTING_TILT_DEG, cast_shadow=True,
    )
    ob_stick.parent = ob_matchbox

    me_spider = build_gagamba_spider_mesh()
    ob_spider = spawn_obj(
        col_props, "SM_Prop_GagambaSpider", me_spider,
        [mat_gag_body, mat_gag_legs],
        # Perched high on upper tingting with slight proud threat pitch!
        loc=(0.0, SPIDER_BELLY_OFFSET_Y, SPIDER_STICK_Z), rot_deg=(-14.0, 0.0, -16.0), cast_shadow=True,
    )
    ob_spider.parent = ob_stick

    me_front_legs = build_gagamba_front_legs_mesh()
    ob_front_legs = spawn_obj(
        col_props, "SM_Prop_GagambaFrontLegs", me_front_legs,
        [mat_gag_legs],
        # Mounted at exact cephalothorax shoulder joint, reared slightly upward in Sabong threat stance!
        loc=(0.0, 0.0, SPIDER_SHOULDER_Z), rot_deg=(-12.0, 0.0, 0.0), cast_shadow=True,
    )
    ob_front_legs.parent = ob_spider

    me_tsinelas = build_tsinelas_mesh()
    ob_tsinelas = spawn_obj(
        col_props, "SM_Prop_Tsinelas", me_tsinelas,
        [mat_tsin_top, mat_tsin_sole, mat_tsin_strap],
        loc=(-9.48, -0.01, 0.025), rot_deg=(0.0, 0.0, 142.0), cast_shadow=True,
    )

    me_lata = build_lata_can_mesh()
    ob_lata = spawn_obj(
        col_props, "SM_Prop_LataCan", me_lata,
        [mat_lata_steel, mat_lata_label],
        loc=(-9.24, 0.03, 0.000), rot_deg=(0.0, 0.0, -14.0), cast_shadow=True,
    )

    # Zone C (Quadrant 3 — Hero 6.0m x 3.0m Bahay Cardboard Wall right behind/beside C06_Paeng at (0,0,0)!)
    bahay_mats = [mat_cb_kraft, mat_cb_dark, mat_tape, mat_cray_red, mat_cray_yel, mat_cray_blue]
    me_wall = build_bahay_cardboard_wall_mesh()
    ob_wall = spawn_obj(
        col_props, "SM_Prop_BahayCardboardWall", me_wall,
        bahay_mats,
        loc=(1.60, 1.15, 0.000), rot_deg=(0.0, 0.0, 0.0), cast_shadow=True,
    )

    # Hinged Modular Bahay Unfolding Fort Kit (stored neatly in COL_Props_Paeng_Modular, hidden from stage render!)
    ob_bahay_center = spawn_obj(col_mod, "SM_Prop_BahayCenter", build_bahay_center_mesh(), bahay_mats, loc=(0.0, 12.0, 0.0))
    ob_bahay_wing_l = spawn_obj(col_mod, "SM_Prop_BahayWingL",  build_bahay_wing_mesh('L'), bahay_mats, loc=(-1.0, 12.0, 0.0))
    ob_bahay_wing_r = spawn_obj(col_mod, "SM_Prop_BahayWingR",  build_bahay_wing_mesh('R'), bahay_mats, loc=( 1.0, 12.0, 0.0))
    ob_bahay_shut   = spawn_obj(col_mod, "SM_Prop_BahayShutter", build_bahay_shutter_mesh(), [mat_cb_kraft, mat_tape], loc=(3.8, 12.0, 1.5))
    for mo in (ob_bahay_center, ob_bahay_wing_l, ob_bahay_wing_r, ob_bahay_shut):
        mo.hide_viewport = True
        mo.hide_render = True

    # ------------------------------------------------------------------
    # 3. Build & Stage All 4 De-noised Natural VFX Meshes (EXACT Scale 1.0!)
    # ------------------------------------------------------------------
    me_web = build_gagamba_web_watch_mesh()
    ob_web = spawn_obj(
        col_vfx, "SM_FX_Paeng_GagambaWebWatch", me_web,
        [mat_silk, mat_dew, mat_chalk_amb],
        loc=(-2.35, -8.80, 0.000), rot_deg=(0.0, 0.0, 15.0), cast_shadow=False,
    )

    me_tumbang = build_tumbang_burst_mesh()
    ob_tumbang = spawn_obj(
        col_vfx, "SM_FX_Paeng_TumbangBurst", me_tumbang,
        [mat_dust, mat_chalk_org, mat_air_sweep],
        loc=(2.35, -8.80, 0.000), rot_deg=(0.0, 0.0, -28.0), cast_shadow=False,
    )

    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "SM_FX_Paeng_GroundPreviewRing", me_preview,
        [mat_chalk_amb, mat_prev_wash],
        loc=(0.00, -12.60, 0.000), rot_deg=(0.0, 0.0, 10.0), cast_shadow=False,
    )

    me_dust_rise = build_cardboard_dust_rise_mesh()
    ob_dust_rise = spawn_obj(
        col_vfx, "SM_FX_Paeng_CardboardDustRise", me_dust_rise,
        [mat_dust, mat_chalk_crm],
        loc=(1.60, 1.15, 0.000), rot_deg=(0.0, 0.0, 0.0), cast_shadow=False,
    )

    prop_objs = [
        ob_matchbox, ob_drawer, ob_stick, ob_spider, ob_front_legs,
        ob_tsinelas, ob_lata, ob_wall,
        ob_bahay_center, ob_bahay_wing_l, ob_bahay_wing_r, ob_bahay_shut,
    ]
    vfx_objs = [ob_web, ob_tumbang, ob_dust_rise, ob_preview]

    # ------------------------------------------------------------------
    # 4. Build Sunlit Manila BRANCH Concrete Stage + 4 Dedicated QA Cameras
    # ------------------------------------------------------------------
    build_sunlit_branch_stage(col_stage)

    # Panel 1 (Top-Left): Macro Hero 3/4 Closeup of Matchbox+Gagamba, Tsinelas, and LataCan!
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_HeroProps",
        loc=(-9.48, -0.74, 0.30), target=(-9.48, 0.01, 0.068), lens=46.0,
    )
    # Panel 2 (Top-Right): GagambaWebWatch + TumbangBurst + GroundPreviewRing uncropped on sunlit concrete!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_NaturalVFX",
        loc=(0.00, -20.60, 7.80), target=(0.00, -10.55, 0.14), lens=32.5,
    )
    # Panel 3 (Bottom-Left): Slight 3/4 hero view of BahayCardboardWall (6m x 3m) + CardboardDustRise + C06_Paeng!
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_WallAndPaeng",
        loc=(0.25, -5.85, 1.72), target=(1.48, 1.00, 1.46), lens=28.5,
    )
    # Panel 4 (Bottom-Right): Tight heroic TPS Daylight Overview framing ALL VFX + Cardboard Wall + Paeng uncropped!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_StreetView",
        loc=(-5.10, -18.20, 5.45), target=(0.35, -6.10, 0.72), lens=24.5,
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

    # 6. Programmatic Mesh Census (ALL 4 Solid Props 0/0/0/0/0 + Clean Organic VFX!)
    run_mesh_census(prop_objs, vfx_objs)

    # 7. Save Master .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 8. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: V2 ARTICULATED GAGAMBA THREAT + TSINELAS + DENTED LATA"),
            (cam2, "2: V2 LUSH SUNLIT VFX - WEB WATCH + TUMBANG BURST + PREVIEW"),
            (cam3, "3: V2 HINGED BAHAY FORT + LUSH DUST RISE + PAENG"),
            (cam4, "4: V2 SUNLIT BRANCH STREET - TPS FULL KIT OVERVIEW"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C06_Paeng_Props_VFX_Master.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_HeroProps"],      "1: V2 ARTICULATED GAGAMBA THREAT + TSINELAS + DENTED LATA"),
        (bpy.data.objects["CAM_QA_2_NaturalVFX"],     "2: V2 LUSH SUNLIT VFX - WEB WATCH + TUMBANG BURST + PREVIEW"),
        (bpy.data.objects["CAM_QA_3_WallAndPaeng"],   "3: V2 HINGED BAHAY FORT + LUSH DUST RISE + PAENG"),
        (bpy.data.objects["CAM_QA_4_TPS_StreetView"], "4: V2 SUNLIT BRANCH STREET - TPS FULL KIT OVERVIEW"),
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
        build_paeng_props_vfx_master(render_qa_path=args.render_qa)
