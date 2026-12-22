"""
C03_Inggo (Striker — Saranggola) — Natural Wind & Paper VFX + Prop Audit Review Builder
Blender 5.3.0 EEVEE / AgX — 100% Natural Atmospheric Filipino Saranggola Identity!
ZERO sharp polygon spikes, ZERO hard sci-fi cones, ZERO washed-out slop.

Builds 7 clean, organic, game-ready VFX meshes + audits & stages SM_Prop_Kite, SM_Prop_KiteReel,
and SM_Prop_PaperPlane alongside C03_Inggo on a bright sunlit Manila concrete floor:
  1. FX_Inggo_RecoilGustRing       (~464 tris, radius ~1.15m) : Billowing double-layered semicircular gust cushion
  2. FX_Inggo_WindSlipstreamRibbon (~336 tris, length ~2.20m) : Smooth cupped flowing S-curve breeze slipstream
  3. FX_Inggo_PaperScrapsCluster   (~368 tris)                : 12 curled papel de hapon scraps + folded confetti + leaves
  4. FX_Inggo_ThermalUpdraftSwirl  (~784 tris, r~1.45m h~2.8m): Open multi-strand rising vortex + feathered ground mist
  5. FX_Inggo_GroundPreviewRing    (~320 tris, radius ~0.85m) : Hand-drawn breezy double-arc chalk/wind ground reticle
  6. FX_Inggo_TargetMarkHalo       (~408 tris, radius ~0.62m) : Rotating sky-gold breeze ring + 3 folded-paper tags
  7. FX_Inggo_KiteBuntotTail       (~316 tris, length ~1.65m) : Traditional Saranggola buntot with 6 papel de hapon bows

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh())

Usage:
  # Build & Mesh Census (sandbox-safe):
  Blender --background --factory-startup --python-exit-code 1 --python build_inggo_vfx.py
  # Build + Render 2x2 EEVEE QA Contact Sheet (Metal GPU):
  Blender --background --factory-startup --python-exit-code 1 --python build_inggo_vfx.py -- --render-qa /path/to/inggo_vfx_qa.png
"""

import os
import sys
import math
import random
import argparse
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Euler, Matrix

# ---------------------------------------------------------------------------
# Named Module Constants (1 Blender Unit = 1 Metre)
# ---------------------------------------------------------------------------
MM = 0.001

BASE_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
INGGO_DIR = os.path.join(BASE_DIR, "final characters", "C03_Inggo")
INGGO_BLEND = os.path.join(INGGO_DIR, "C03_Inggo.blend")
INGGO_TEX_DIR = os.path.join(INGGO_DIR, "Textures")
OUT_BLEND = os.path.join(INGGO_DIR, "C03_Inggo_VFX_Review.blend")

PROP_SPECS = {
    "SM_Prop_Kite": {
        "fbx": os.path.join(BASE_DIR, "stylized_kite", "export", "SM_Prop_Kite.fbx"),
        "tex_dir": os.path.join(BASE_DIR, "stylized_kite", "textures"),
        "bc": "T_Kite_BC.png",
        "n": "T_Kite_N.png",
        "r": "T_Kite_R.png",
        "ao": "T_Kite_AO.png",
        "m": None,
    },
    "SM_Prop_KiteReel": {
        "fbx": os.path.join(BASE_DIR, "stylized_kite_reel", "export", "SM_Prop_KiteReel.fbx"),
        "blend": os.path.join(BASE_DIR, "stylized_kite_reel", "stylized_kite_reel.blend"),
        "tex_dir": os.path.join(BASE_DIR, "stylized_kite_reel", "textures"),
        "bc": "T_KiteReel_BC.png",
        "n": "T_KiteReel_N.png",
        "r": "T_KiteReel_R.png",
        "ao": "T_KiteReel_AO.png",
        "m": "T_KiteReel_M.png",
    },
    "SM_Prop_PaperPlane": {
        "fbx": os.path.join(BASE_DIR, "stylized_paper_plane", "export", "SM_Prop_PaperPlane.fbx"),
        "tex_dir": os.path.join(BASE_DIR, "stylized_paper_plane", "textures"),
        "bc": "T_PaperPlane_BC.png",
        "n": "T_PaperPlane_N.png",
        "r": "T_PaperPlane_R.png",
        "ao": "T_PaperPlane_AO.png",
        "m": None,
    },
}

# VFX Dimension Baselines (Metres)
RECOIL_GUST_RADIUS = 1.15
SLIPSTREAM_LENGTH = 2.20
THERMAL_RADIUS = 1.45
THERMAL_HEIGHT = 2.80
PREVIEW_RING_RADIUS = 0.85
TARGET_HALO_RADIUS = 0.62
BUNTOT_TAIL_LENGTH = 1.65

# Authentic Filipino Saranggola Linear-RGB Palette (calibrated for AgX under bright Manila afternoon sun!)
COL_SKY_DEEP      = (0.012, 0.220, 0.780)   # rich saturated Manila afternoon sky cerulean
COL_SKY_AIRY      = (0.180, 0.700, 0.990)   # sunlit sky-cyan breeze core (vivid under AgX!)
COL_SUN_GOLD      = (0.940, 0.440, 0.018)   # warm rich Filipino sun-gold
COL_SUN_CREAM     = (1.000, 0.820, 0.300)   # sunlit afternoon cream-gold
COL_PAPER_CREAM   = (0.950, 0.870, 0.680)   # warm Manila pad/notebook paper
COL_PAPER_GOLD    = (0.980, 0.580, 0.035)   # papel de hapon marigold-gold
COL_PAPER_SKY     = (0.030, 0.380, 0.880)   # papel de hapon sky-blue
COL_PAPER_CORAL   = (0.880, 0.110, 0.075)   # papel de hapon coral-red
COL_PAPER_GREEN   = (0.075, 0.480, 0.120)   # papel de hapon tropical green
COL_PAPER_UBE     = (0.300, 0.100, 0.620)   # papel de hapon ube-lavender
COL_PAPER_ORANGE  = (0.940, 0.240, 0.035)   # papel de hapon warm orange
COL_LEAF_FRESH    = (0.110, 0.440, 0.095)   # sunlit Manila mango/narra leaf


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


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


def srgb_to_linear_rgb(rgb):
    out = []
    for c in rgb:
        if c <= 0.04045:
            out.append(c / 12.92)
        else:
            out.append(((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


# ---------------------------------------------------------------------------
# Organic Smooth BMesh Helpers (ZERO sharp spikes, ZERO degenerate faces!)
# ---------------------------------------------------------------------------
def add_cupped_ribbon(bm, uv_layer, col_layer, spine_frames, widths, cup_depths,
                      vcol=(1.0, 1.0, 1.0, 1.0), mat_idx=0):
    """
    Build a silky 3-vertex-wide (2 cross-quads) gently cupped 3D wind ribbon along spine_frames.
    spine_frames: list of (pos: Vector, width_dir: Vector, normal_dir: Vector, u: float)
    widths: half-width or full-width list (full width in metres, always >= 0.014m to avoid degenerate tips!)
    cup_depths: center parabolic billow along normal_dir
    Clean UV0: U in [0..1] along length, V in {0.0, 0.5, 1.0} across width.
    """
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
            f.smooth = True
            f.material_index = mat_idx
            uvs = [(u0, v_lo), (u1, v_lo), (u1, v_hi), (u0, v_hi)]
            for lp, uv_val in zip(f.loops, uvs):
                lp[uv_layer].uv = uv_val
                if col_layer is not None:
                    lp[col_layer] = vcol


def add_flat_ribbon(bm, uv_layer, col_layer, spine_frames, widths,
                    vcol=(1.0, 1.0, 1.0, 1.0), mat_idx=0):
    """Build a clean single-quad-wide flowing ribbon along spine_frames with UV0 [0..1]."""
    rings = []
    for (pos, w_dir, _n_dir, u), w in zip(spine_frames, widths):
        hw = max(0.007, w * 0.5)
        vl = bm.verts.new(pos - w_dir * hw)
        vr = bm.verts.new(pos + w_dir * hw)
        rings.append((vl, vr, u))

    for i in range(len(rings) - 1):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.material_index = mat_idx
        uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
        for lp, uv_val in zip(f.loops, uvs):
            lp[uv_layer].uv = uv_val
            if col_layer is not None:
                lp[col_layer] = vcol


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
    """Authentic organically hand-wobbled powdery street-chalk ribbon stroke (Narda Piko V3 standard!)."""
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
        end_taper = 0.46 + 0.54 * (math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.35)
        hw = max(0.008, width * 0.5 * press * end_taper)
        pc = p + perp * wob
        rings.append((bm.verts.new(pc - perp * hw), bm.verts.new(pc + perp * hw), u))

    for i in range(n - 1):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        if (a0.co - b0.co).length < 1e-5 and (a1.co - b1.co).length < 1e-5:
            continue
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.material_index = mat_idx
        uvs = [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)]
        for lp, uv_val in zip(f.loops, uvs):
            lp[uv_layer].uv = uv_val
            if col_layer is not None:
                lp[col_layer] = vcol


# ---------------------------------------------------------------------------
# 1. FX_Inggo_RecoilGustRing (AAA De-Noised Crosshair-Clear Gust Crescent, 0 selfhit)
# ---------------------------------------------------------------------------
def build_recoil_gust_ring_mesh(name="ME_FX_Inggo_RecoilGustRing"):
    """
    Valorant/Deadlock-grade de-noised aerodynamic wind-gust crescent (65%+ clean negative space):
      - 1 crisp primary sky-cerulean pressure crescent (never clouds crosshair center!)
      - 1 slender sunlit cream-gold inner whip-arc offset cleanly in radius & Z
      - 2 nimble outward-curling wingtip air-eddy wisps rolling away from sightline
    Local origin (0, 0, 0) dead-center; faces -Y (forward push). ZERO self-intersections.
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    def build_arc_ribbon(segs, rad, ang_start_deg, ang_end_deg, z_base, z_wave,
                         max_w, cup, tilt_deg, mat_idx, vcol, curl_ends=0.0):
        frames = []
        widths = []
        cups = []
        for i in range(segs + 1):
            u = i / float(segs)
            deg = lerp(ang_start_deg, ang_end_deg, u)
            th = math.radians(deg)
            end_pull = curl_ends * (max(0.0, 1.0 - math.sin(u * math.pi) * 2.2) ** 1.6)
            r_cur = rad * (1.0 + 0.03 * math.sin(u * math.pi * 3.0)) - end_pull
            x = math.sin(th) * r_cur
            y = -math.cos(th) * r_cur * 0.84
            z = z_base + z_wave * math.sin(u * math.pi)
            pos = Vector((x, y, z))

            d_th = math.radians(ang_end_deg - ang_start_deg)
            tang = Vector((math.cos(th) * r_cur * d_th, math.sin(th) * r_cur * 0.84 * d_th, 0.0)).normalized()
            radial_out = Vector((math.sin(th), -math.cos(th), 0.0)).normalized()
            up_v = Vector((0.0, 0.0, 1.0))

            t_rad = math.radians(tilt_deg)
            w_dir = (up_v * math.cos(t_rad) + radial_out * math.sin(t_rad)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(radial_out) < 0.0:
                n_dir = -n_dir

            w_env = (math.sin(clamp(u, 0.03, 0.97) * math.pi)) ** 0.72
            w = max(0.020, max_w * w_env)
            c = cup * (math.sin(u * math.pi) ** 0.78)

            frames.append((pos, w_dir, n_dir, u))
            widths.append(w)
            cups.append(c)

        add_cupped_ribbon(bm, uv_layer, col_layer, frames, widths, cups, vcol=vcol, mat_idx=mat_idx)

    # Layer 1: Primary sculpted sky-cerulean aerodynamic gust crescent (clean bold silhouette!)
    build_arc_ribbon(
        segs=24, rad=1.14, ang_start_deg=-106.0, ang_end_deg=106.0,
        z_base=0.05, z_wave=0.08, max_w=0.25, cup=0.095, tilt_deg=24.0,
        mat_idx=0, vcol=(1, 1, 1, 1), curl_ends=0.11,
    )
    # Layer 2: Slender sunlit cream-gold inner speed-whip arc (cleanly separated radially & vertically)
    build_arc_ribbon(
        segs=20, rad=0.82, ang_start_deg=-94.0, ang_end_deg=94.0,
        z_base=-0.12, z_wave=-0.04, max_w=0.135, cup=0.055, tilt_deg=14.0,
        mat_idx=1, vcol=(1, 1, 1, 1), curl_ends=0.06,
    )
    # Layer 3: Two nimble trailing wingtip eddy curls sweeping outward AWAY from center crosshair!
    for side in (-1.0, 1.0):
        eddy_pts = []
        eddy_w = []
        eddy_c = []
        segs = 14
        for i in range(segs + 1):
            u = i / float(segs)
            ang = math.radians(side * lerp(108.0, 158.0, u))
            curl_r = lerp(1.22, 0.86, u ** 1.15) + 0.09 * math.sin(u * math.pi)
            x = math.sin(ang) * curl_r + side * 0.14 * math.sin(u * math.pi)
            y = -math.cos(ang) * curl_r * 0.86 + 0.24 * (u ** 1.25)
            z = lerp(0.14, 0.34, u) + 0.05 * math.sin(u * math.pi)
            eddy_pts.append(Vector((x, y, z)))
            eddy_w.append(max(0.018, 0.125 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.75)))
            eddy_c.append(0.032 * math.sin(u * math.pi))
        frames = compute_frames_from_pts(eddy_pts, ref_up=Vector((0, 0, 1)),
                                         roll_rad_fn=lambda u, s=side: s * (0.35 + 0.55 * u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, eddy_w, eddy_c, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 2. FX_Inggo_WindSlipstreamRibbon (Sleek Paper-Dart Slipstream, 0 selfhit)
# ---------------------------------------------------------------------------
def build_wind_slipstream_ribbon_mesh(name="ME_FX_Inggo_WindSlipstreamRibbon"):
    """
    Sleek aerodynamic paper-dart breeze slipstream tapering razor-cleanly at both ends (length 2.10m).
    Restrained Valorant-grade width (~0.18m primary + 0.09m gold core + wide-orbiting vortex filament)
    so 5 diving Ult planes carve fast readable sky lines with ZERO screen clutter & ZERO self-hits!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    half_l = 1.05  # 2.10m total streamlined wake

    # Strand 1: Primary sleek Manila sky-cyan dart slipstream (cleanly above Z=+0.035m)
    segs1 = 28
    pts1, w1, c1 = [], [], []
    for i in range(segs1 + 1):
        u = i / float(segs1)
        y = lerp(-half_l, half_l, u)
        x = 0.072 * math.sin(u * math.pi * 1.8) * (math.sin(u * math.pi) ** 0.45)
        z = 0.048 + 0.032 * math.sin(u * math.pi * 2.2 + 0.3) * (math.sin(u * math.pi) ** 0.50)
        pts1.append(Vector((x, y, z)))
        w1.append(max(0.016, 0.185 * (math.sin(clamp(u, 0.025, 0.975) * math.pi) ** 0.74)))
        c1.append(0.028 * math.sin(u * math.pi))
    frames1 = compute_frames_from_pts(pts1, ref_up=Vector((0, 0, 1)),
                                      roll_rad_fn=lambda u: 0.18 * math.sin(u * math.pi * 1.8))
    add_cupped_ribbon(bm, uv_layer, col_layer, frames1, w1, c1, mat_idx=0)

    # Strand 2: Slender sunlit cream-gold speed-core streak (offset cleanly below at Z=-0.055m -> 0 selfhit!)
    segs2 = 24
    pts2, w2, c2 = [], [], []
    for i in range(segs2 + 1):
        u = i / float(segs2)
        y = lerp(-half_l * 0.94, half_l * 0.94, u)
        x = 0.058 * math.sin(u * math.pi * 1.8 + 0.25) * (math.sin(u * math.pi) ** 0.45)
        z = -0.058 + 0.022 * math.cos(u * math.pi * 2.0) * math.sin(u * math.pi)
        pts2.append(Vector((x, y, z)))
        w2.append(max(0.014, 0.095 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.78)))
        c2.append(0.016 * math.sin(u * math.pi))
    frames2 = compute_frames_from_pts(pts2, ref_up=Vector((0, 0, 1)),
                                      roll_rad_fn=lambda u: math.radians(24.0) + 0.15 * math.cos(u * math.pi * 2.0))
    add_cupped_ribbon(bm, uv_layer, col_layer, frames2, w2, c2, mat_idx=1)

    # Strand 3: Nimble outer wingtip vortex filament orbiting cleanly outside (r=0.175m -> 0 selfhit!)
    segs3 = 22
    pts3, w3 = [], []
    for i in range(segs3 + 1):
        u = i / float(segs3)
        y = lerp(-half_l * 0.86, half_l * 0.86, u)
        orbit_r = 0.155 + 0.045 * math.sin(u * math.pi)
        ang = u * math.pi * 2.6 + 0.8
        x = 0.065 * math.sin(u * math.pi * 1.8) + math.cos(ang) * orbit_r
        z = math.sin(ang) * orbit_r
        pts3.append(Vector((x, y, z)))
        w3.append(max(0.012, 0.058 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.78)))
    frames3 = compute_frames_from_pts(pts3, ref_up=Vector((0, 0, 1)),
                                      roll_rad_fn=lambda u: u * 1.6)
    add_flat_ribbon(bm, uv_layer, col_layer, frames3, w3, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 3. FX_Inggo_PaperScrapsCluster (~368 tris)
# ---------------------------------------------------------------------------
def _add_curled_papel_scrap(bm, uv_layer, col_layer, center, rot_euler, w, l,
                            curl_amp, twist_amp, vcol, mat_idx=0):
    """
    Delicately curled papel de hapon tissue scrap built as a smooth 3x3 bowed quad grid
    with softly tucked rounded corners (ZERO sharp jagged spikes!).
    """
    rm = rot_euler.to_matrix()
    grid = []
    nu, nv = 3, 3
    for iu in range(nu + 1):
        row = []
        u = iu / float(nu)
        su = (u - 0.5) * 2.0  # -1..1
        for iv in range(nv + 1):
            v = iv / float(nv)
            sv = (v - 0.5) * 2.0  # -1..1
            # Soft rounded corner tuck-in so tissue scraps never look like harsh sharp boxes!
            corner_fac = 1.0 - 0.22 * (su * su) * (sv * sv)
            lx = su * (w * 0.5) * corner_fac
            ly = sv * (l * 0.5) * corner_fac
            # Organic flutter curl + gentle saddle twist
            lz = curl_amp * (su * su * 0.65 + 0.35 * math.sin(sv * math.pi * 0.7)) + twist_amp * su * sv
            p = center + (rm @ Vector((lx, ly, lz)))
            row.append((bm.verts.new(p), u, v))
        grid.append(row)

    for iu in range(nu):
        for iv in range(nv):
            v00, u00, w00 = grid[iu][iv]
            v10, u10, w10 = grid[iu + 1][iv]
            v11, u11, w11 = grid[iu + 1][iv + 1]
            v01, u01, w01 = grid[iu][iv + 1]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            f.material_index = mat_idx
            for lp, (uv_u, uv_v) in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                lp[uv_layer].uv = (uv_u, uv_v)
                # Subtle painterly curl shading (brighter sunlit edge, richer deeper curled center!)
                su = (uv_u - 0.5) * 2.0
                sv = (uv_v - 0.5) * 2.0
                shade = 0.84 + 0.24 * clamp(su * su * 0.65 + sv * sv * 0.35, 0.0, 1.0)
                lp[col_layer] = (
                    clamp(vcol[0] * shade, 0.0, 1.0),
                    clamp(vcol[1] * shade, 0.0, 1.0),
                    clamp(vcol[2] * shade, 0.0, 1.0),
                    vcol[3],
                )


def _add_folded_confetti_bit(bm, uv_layer, col_layer, center, rot_euler, size, vcol, mat_idx=0):
    """Tiny gently V-folded notebook confetti square with soft rounded corners (2x2 quads = 8 tris)."""
    rm = rot_euler.to_matrix()
    grid = []
    for iu in range(3):
        row = []
        u = iu / 2.0
        su = (u - 0.5) * 2.0
        for iv in range(3):
            v = iv / 2.0
            sv = (v - 0.5) * 2.0
            cf = 1.0 - 0.20 * (su * su) * (sv * sv)
            lx = su * size * 0.5 * cf
            ly = sv * size * 0.46 * cf
            # Playful crisp-yet-soft V-fold crease along center!
            lz = abs(su) * size * 0.22 + 0.008 * math.sin(sv * math.pi)
            row.append((bm.verts.new(center + (rm @ Vector((lx, ly, lz)))), u, v))
        grid.append(row)
    for iu in range(2):
        for iv in range(2):
            v00, u00, w00 = grid[iu][iv]
            v10, u10, w10 = grid[iu + 1][iv]
            v11, u11, w11 = grid[iu + 1][iv + 1]
            v01, u01, w01 = grid[iu][iv + 1]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            f.material_index = mat_idx
            for lp, uv_val in zip(f.loops, [(u00, w00), (u10, w10), (u11, w11), (u01, w01)]):
                lp[uv_layer].uv = uv_val
                lp[col_layer] = vcol


def _add_soft_tropical_leaf(bm, uv_layer, col_layer, center, rot_euler, length, width, vcol, mat_idx=0):
    """Rounded cupped Manila mango/narra breeze leaf (soft tips, ZERO sharp spikes! 12 tris)."""
    rm = rot_euler.to_matrix()
    segs = 4
    rings = []
    for i in range(segs + 1):
        u = i / float(segs)
        ly = (u - 0.5) * length
        # Smooth oval contour keeping tiny soft rounded tip width (>= 0.008m) so it's 100% quads!
        hw = max(0.006, width * 0.5 * (0.14 + 0.86 * (math.sin(u * math.pi) ** 0.72)))
        arch = 0.022 * math.sin(u * math.pi)
        cup = 0.014 * math.sin(u * math.pi)
        vl = bm.verts.new(center + rm @ Vector((-hw, ly, arch + cup)))
        vm = bm.verts.new(center + rm @ Vector(( 0.0, ly, arch)))
        vr = bm.verts.new(center + rm @ Vector(( hw, ly, arch + cup)))
        rings.append((vl, vm, vr, u))
    for i in range(segs):
        a0, a1, a2, u0 = rings[i]
        b0, b1, b2, u1 = rings[i + 1]
        for q, v0, v1 in [((a0, b0, b1, a1), 0.0, 0.5), ((a1, b1, b2, a2), 0.5, 1.0)]:
            f = bm.faces.new(q)
            f.smooth = True
            f.material_index = mat_idx
            for lp, uv_val in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer].uv = uv_val
                lp[col_layer] = vcol


def build_paper_scraps_cluster_mesh(name="ME_FX_Inggo_PaperScrapsCluster"):
    """
    AAA De-Noised Hollow-Center Papel de Hapon Burst (9 curled tissue scraps + 3 rounded Manila leaves):
    Spaced cleanly in an open radial ring (r = 0.26..0.52m) so enemy heads & crosshairs stay 100% clear!
    Colors: warm Manila cream, Filipino sun-gold, sky-blue, coral-red + fresh mango-leaf green.
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    palette_4 = [
        (*COL_PAPER_CREAM, 1.0),
        (*COL_PAPER_GOLD,  1.0),
        (*COL_PAPER_SKY,   1.0),
        (*COL_PAPER_CORAL, 1.0),
    ]

    # 9 crisp well-spaced curled papel de hapon scraps around a hollow center (ZERO visual clutter!)
    scrap_specs = [
        # (x, y, z, rx_deg, ry_deg, rz_deg, w, l, curl, twist, color_idx)
        (-0.30, -0.22,  0.22, -32,  38,  48, 0.092, 0.116, 0.020, -0.012, 1),
        ( 0.34, -0.20,  0.18,  40,  22, -36, 0.088, 0.112, 0.019,  0.013, 2),
        ( 0.40,  0.18, -0.04, -24, -44,  82, 0.095, 0.110, 0.018, -0.011, 3),
        (-0.38,  0.20, -0.06,  48, -18, 124, 0.092, 0.118, 0.020,  0.012, 0),
        ( 0.12,  0.36,  0.20, -40,  30, -72, 0.086, 0.108, 0.018, -0.010, 0),
        (-0.18,  0.38, -0.15,  28,  48, 158, 0.094, 0.112, 0.019,  0.011, 3),
        ( 0.22, -0.38, -0.12,  36, -40, -108, 0.090, 0.108, 0.018,  0.012, 1),
        (-0.22, -0.34, -0.18, -22,  32,  92, 0.088, 0.104, 0.017, -0.011, 2),
        ( 0.02, -0.04,  0.36,  44, -26,  18, 0.084, 0.106, 0.018,  0.010, 1),
    ]
    for x, y, z, rx, ry, rz, w, l, ca, ta, ci in scrap_specs:
        _add_curled_papel_scrap(
            bm, uv_layer, col_layer,
            Vector((x, y, z)),
            Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ'),
            w, l, ca, ta, palette_4[ci], mat_idx=0,
        )

    # 3 crisp rounded Manila tropical breeze leaves spaced cleanly at outer perimeter (120 deg apart!)
    leaf_specs = [
        (-0.48,  0.08,  0.24,  24, -36,  48, 0.132, 0.058),
        ( 0.46, -0.14, -0.16, -30,  40, -124, 0.128, 0.055),
        (-0.04,  0.26, -0.30,  42,  16,  92, 0.124, 0.054),
    ]
    for x, y, z, rx, ry, rz, ll, lw in leaf_specs:
        _add_soft_tropical_leaf(
            bm, uv_layer, col_layer,
            Vector((x, y, z)),
            Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ'),
            ll, lw, (*COL_LEAF_FRESH, 1.0), mat_idx=0,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 4. FX_Inggo_ThermalUpdraftSwirl (AAA 65%+ Negative Space Breeze Vortex, 0 selfhit)
# ---------------------------------------------------------------------------
def build_thermal_updraft_swirl_mesh(name="ME_FX_Inggo_ThermalUpdraftSwirl"):
    """
    Valorant/Deadlock-grade airy OPEN multi-strand rising Manila updraft (65%+ clean negative space!):
      - 3 sculpted outer sky-cerulean rising ribbons (120 deg apart, slim 0.21m max width -> ZERO milky curtain!)
      - 1 slender sunlit cream-gold inner spiral whip cleanly separated inside (r = 0.62..0.82m)
      - Wide hollow-center feathered ground breeze ring (r = 0.52..1.45m, cleanly below ribbon starts)
    Local origin (0, 0, 0) at ground footprint center, rising cleanly to Z = 2.80m. ZERO self-hits!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 3 Primary outer sky-cerulean rising helical breeze ribbons (spaced cleanly every 120 deg!)
    for k in range(3):
        ang0 = k * (2.0 * math.pi / 3.0)
        segs = 26
        pts, ws, cs = [], [], []
        for i in range(segs + 1):
            u = i / float(segs)
            th = ang0 + u * (0.94 * 2.0 * math.pi)
            r = 0.96 + 0.46 * (math.sin(u * math.pi) ** 0.78) + 0.04 * math.sin(u * math.pi * 2.0 + k)
            z = 0.16 + (THERMAL_HEIGHT - 0.16) * (u ** 0.92) + 0.05 * math.sin(u * math.pi * 2.0 + k)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.022, 0.215 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.70)))
            cs.append(0.050 * math.sin(u * math.pi))

        frames = []
        for i, p in enumerate(pts):
            u = i / float(segs)
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(segs, i + 1)]
            tang = (p_next - p_prev).normalized()
            rad_out = Vector((p.x, p.y, 0.0)).normalized()
            w_dir = (Vector((0.0, 0.0, 1.0)) * 0.86 + rad_out * 0.51)
            w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(rad_out) < 0.0:
                n_dir = -n_dir
            frames.append((p, w_dir, n_dir, u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=0)

    # 1 Slender warm sunlit cream-gold inner spiral whip (clean radial gap from outer coils -> 0 selfhit!)
    segs_in = 24
    pts_in, ws_in, cs_in = [], [], []
    for i in range(segs_in + 1):
        u = i / float(segs_in)
        th = math.radians(60.0) + u * (1.22 * 2.0 * math.pi)
        r = 0.60 + 0.22 * (math.sin(u * math.pi) ** 0.85)
        z = 0.26 + 2.30 * (u ** 0.94)
        pts_in.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
        ws_in.append(max(0.018, 0.130 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.72)))
        cs_in.append(0.032 * math.sin(u * math.pi))

    frames_in = []
    for i, p in enumerate(pts_in):
        u = i / float(segs_in)
        p_prev = pts_in[max(0, i - 1)]
        p_next = pts_in[min(segs_in, i + 1)]
        tang = (p_next - p_prev).normalized()
        rad_out = Vector((p.x, p.y, 0.0)).normalized()
        w_dir = (Vector((0.0, 0.0, 1.0)) * 0.80 - rad_out * 0.60)
        w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
        n_dir = w_dir.cross(tang).normalized()
        if n_dir.dot(rad_out) < 0.0:
            n_dir = -n_dir
        frames_in.append((p, w_dir, n_dir, u))
    add_cupped_ribbon(bm, uv_layer, col_layer, frames_in, ws_in, cs_in, mat_idx=1)

    # Wide hollow-center feathered ground-mist swirl ring (r = 0.52m -> 1.45m, z <= 0.095m -> 0 selfhit!)
    r_inner = 0.52
    r_outer = THERMAL_RADIUS
    r_rings = 3
    u_segs = 32
    ring_verts = []
    for ri in range(r_rings + 1):
        rf = ri / float(r_rings)
        rad = lerp(r_inner, r_outer, rf)
        rv = []
        for si in range(u_segs):
            th = (si / float(u_segs)) * 2.0 * math.pi
            z = 0.020 + 0.072 * math.sin(rf * math.pi) * (0.70 + 0.30 * math.sin(th * 3.0 + rf * 2.0))
            rv.append(bm.verts.new(Vector((math.cos(th) * rad, math.sin(th) * rad, z))))
        ring_verts.append((rv, rf))

    for ri in range(r_rings):
        ra, rfa = ring_verts[ri]
        rb, rfb = ring_verts[ri + 1]
        for si in range(u_segs):
            sn = (si + 1) % u_segs
            f = bm.faces.new((ra[si], rb[si], rb[sn], ra[sn]))
            f.smooth = True
            f.material_index = 2
            a0 = (si / float(u_segs)) * 2.0 * math.pi
            a1 = ((si + 1) / float(u_segs)) * 2.0 * math.pi
            rad_uv_a = 0.5 * lerp(r_inner / r_outer, 1.0, rfa)
            rad_uv_b = 0.5 * lerp(r_inner / r_outer, 1.0, rfb)
            uvs = [
                (0.5 + rad_uv_a * math.cos(a0), 0.5 + rad_uv_a * math.sin(a0)),
                (0.5 + rad_uv_b * math.cos(a0), 0.5 + rad_uv_b * math.sin(a0)),
                (0.5 + rad_uv_b * math.cos(a1), 0.5 + rad_uv_b * math.sin(a1)),
                (0.5 + rad_uv_a * math.cos(a1), 0.5 + rad_uv_a * math.sin(a1)),
            ]
            for lp, uv_val in zip(f.loops, uvs):
                lp[uv_layer].uv = uv_val
                lp[col_layer] = (1.0, 1.0, 1.0, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 5. FX_Inggo_GroundPreviewRing (~320 tris, radius ~0.85m)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_FX_Inggo_GroundPreviewRing"):
    """
    Clean breezy double-arc hand-drawn wind/chalk ground reticle (r = 0.85m, grounded at z = 0.018m).
    For 4m recoil landing marker, 8m kite glide landing marker, and Ult paper-plane dive target!
    High daylight contrast: rich Manila sky-cerulean outer breezy arcs + sunlit gold inner arcs & kite diamond!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer breezy double-arc chalk circle (r = 0.85m) with graceful curving wind-flick tails!
    for q in range(2):
        base_deg = q * 180.0 + 18.0
        pts = []
        segs = 24
        for i in range(segs + 1):
            u = i / float(segs)
            deg = base_deg + u * 144.0
            rad = PREVIEW_RING_RADIUS
            # Playful breezy curl-out flick on the trailing 18% of each arc!
            if u > 0.82:
                tf = (u - 0.82) / 0.18
                rad += 0.065 * (tf ** 1.4)
            th = math.radians(deg)
            pts.append((math.cos(th) * rad, math.sin(th) * rad))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.106, z=0.018, wobble_amp=0.011, seed=11.0 + q * 7.3, mat_idx=0,
        )

    # 2. Inner complementary double-arc warm Filipino sun-gold chalk ring (r = 0.61m, rotated 90 deg!)
    for q in range(2):
        base_deg = q * 180.0 + 108.0
        pts = []
        segs = 18
        for i in range(segs + 1):
            u = i / float(segs)
            deg = base_deg + u * 136.0
            th = math.radians(deg)
            pts.append((math.cos(th) * 0.61, math.sin(th) * 0.61))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.082, z=0.020, wobble_amp=0.009, seed=31.0 + q * 5.9, mat_idx=1,
        )

    # 3. 4 playful breezy cardinal wind-swirl accent ticks nestled between outer & inner arcs
    for k in range(4):
        ang = math.radians(k * 90.0 + 90.0)
        pts = []
        for i in range(6):
            u = i / 5.0
            a = ang + math.radians(lerp(-14.0, 14.0, u))
            r = lerp(0.70, 0.78, u)
            pts.append((math.cos(a) * r, math.sin(a) * r))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.060, z=0.021, wobble_amp=0.005, seed=53.0 + k * 4.1, mat_idx=0 if k % 2 == 0 else 1,
        )

    # 4. Crisp hand-drawn miniature Saranggola kite-diamond & cross bullseye at dead center (0, 0)!
    kd = 0.22
    corners = [(0.0, -kd * 1.15), (kd * 0.85, 0.0), (0.0, kd * 1.15), (-kd * 0.85, 0.0)]
    for si in range(4):
        p0 = corners[si]
        p1 = corners[(si + 1) % 4]
        seg_pts = [(lerp(p0[0], p1[0], j / 4.0), lerp(p0[1], p1[1], j / 4.0)) for j in range(5)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, seg_pts,
            width=0.056, z=0.023, wobble_amp=0.004, seed=81.0 + si * 3.7, mat_idx=1,
        )
    # Center kite bamboo cross
    for si, (p0, p1) in enumerate([((0.0, -kd * 0.95), (0.0, kd * 0.95)), ((-kd * 0.72, 0.0), (kd * 0.72, 0.0))]):
        seg_pts = [(lerp(p0[0], p1[0], j / 4.0), lerp(p0[1], p1[1], j / 4.0)) for j in range(5)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, seg_pts,
            width=0.044, z=0.024, wobble_amp=0.003, seed=97.0 + si * 5.1, mat_idx=0,
        )

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 6. FX_Inggo_TargetMarkHalo (~408 tris, radius ~0.62m)
# ---------------------------------------------------------------------------
def _add_folded_paper_chevron_tag(bm, uv_layer, col_layer, center, dir_inward, up_dir, mat_idx=2):
    """
    Chunky, readable, gently creased miniature 3D folded-paper pointer dart/chevron tag!
    Soft chamfered nose & rounded wingtips (ZERO sharp needle spikes!).
    Points cleanly inward along dir_inward toward the marked enemy.
    44 tris (22 quads) per tag.
    """
    fwd = dir_inward.normalized()
    right = fwd.cross(up_dir).normalized()
    up = right.cross(fwd).normalized()

    # Softly chamfered folded origami dart-chevron profile (nose at +0.095, notched chevron tail at -0.085)
    # Built as 2 symmetric folded wings meeting at a raised soft central paper spine + slight lower keel fold!
    # Stations along spine u = 0 (tail notch) -> 1 (soft rounded nose tip)
    # 5 longitudinal stations x 2 wings (2 cross bands per wing) + central spine thickness fold
    # Longitudinal stations: (y_fwd, half_span, z_spine, z_mid, z_tip, u)
    stations = [
        (-0.086, 0.104,  0.005, 0.019, 0.031, 0.00),  # rear wingtip trailing edge
        (-0.042, 0.110,  0.012, 0.026, 0.036, 0.25),  # widest swept chevron wing shoulder
        ( 0.018, 0.082,  0.017, 0.026, 0.029, 0.55),  # mid dart body
        ( 0.074, 0.044,  0.017, 0.022, 0.022, 0.82),  # tapered forebody
        ( 0.110, 0.017,  0.012, 0.014, 0.014, 1.00),  # soft chamfered nose (never a needle spike!)
    ]

    # Left & Right folded wings (each 4x2 = 8 quads = 16 tris -> both wings = 32 tris)
    for side in (-1.0, 1.0):
        wing_rows = []
        for yf, hs, zs, zm, zt, u in stations:
            # Slight rear chevron sweep on outer wingtip for unmistakable pointer arrow silhouette!
            y_mid = yf - 0.014 * (1.0 - u)
            y_tip = yf - 0.034 * (1.0 - u)
            p0 = center + fwd * yf    + right * (side * 0.005)      + up * zs
            p1 = center + fwd * y_mid + right * (side * hs * 0.52)  + up * zm
            p2 = center + fwd * y_tip + right * (side * hs)         + up * zt
            wing_rows.append((bm.verts.new(p0), bm.verts.new(p1), bm.verts.new(p2), u))

        for i in range(len(wing_rows) - 1):
            a0, a1, a2, u0 = wing_rows[i]
            b0, b1, b2, u1 = wing_rows[i + 1]
            # Keep consistent outward normals on both left & right wings
            if side > 0:
                q_in  = (a0, a1, b1, b0)
                q_out = (a1, a2, b2, b1)
            else:
                q_in  = (a0, b0, b1, a1)
                q_out = (a1, b1, b2, a2)

            for q, v0, v1, vc in [
                (q_in,  0.0, 0.5, (*COL_PAPER_CREAM, 1.0)),
                (q_out, 0.5, 1.0, (*COL_PAPER_CORAL, 1.0) if i == 1 else (*COL_PAPER_GOLD, 1.0)),
            ]:
                f = bm.faces.new(q)
                f.smooth = True
                f.material_index = mat_idx
                uvs = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)] if side > 0 else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                for lp, uv_val in zip(f.loops, uvs):
                    lp[uv_layer].uv = uv_val
                    lp[col_layer] = vc

    # Central paper-plane keel fold underneath (clean 3mm gap below wing crease so 0 selfhit!)
    keel_top = []
    keel_bot = []
    for yf, _hs, zs, _zm, _zt, u in stations:
        keel_top.append((bm.verts.new(center + fwd * yf + up * (zs - 0.003)), u))
        kd = 0.025 * (1.0 - 0.55 * u)
        keel_bot.append((bm.verts.new(center + fwd * yf + up * (zs - 0.003 - kd)), u))
    for i in range(len(stations) - 1):
        a0, u0 = keel_top[i]
        a1, _  = keel_bot[i]
        b0, u1 = keel_top[i + 1]
        b1, _  = keel_bot[i + 1]
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.material_index = mat_idx
        for lp, uv_val in zip(f.loops, [(u0, 0.2), (u1, 0.2), (u1, 0.8), (u0, 0.8)]):
            lp[uv_layer].uv = uv_val
            lp[col_layer] = (*COL_PAPER_CORAL, 1.0)


def build_target_mark_halo_mesh(name="ME_FX_Inggo_TargetMarkHalo"):
    """
    De-noised Valorant-readable rotating sky-gold breeze-ring (3 crisp 86-deg arcs with generous gaps!)
    + 3 miniature folded-paper pointer chevron tags orbiting cleanly above marked targets (0 selfhit!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 3 crisp sky-gold breeze-ring arcs orbiting around r = 0.56..0.61m (clean 34-deg breathing gaps!)
    for k in range(3):
        ang_start = k * 120.0 + 18.0
        ang_end = ang_start + 86.0
        segs = 16
        pts, ws, cs = [], [], []
        for i in range(segs + 1):
            u = i / float(segs)
            th = math.radians(lerp(ang_start, ang_end, u))
            r = TARGET_HALO_RADIUS * (0.93 + 0.07 * math.sin(u * math.pi))
            z = -0.025 + 0.024 * math.sin(u * math.pi * 2.0 + k * 2.1)
            pts.append(Vector((math.cos(th) * r, math.sin(th) * r, z)))
            ws.append(max(0.016, 0.112 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.65)))
            cs.append(0.024 * math.sin(u * math.pi))

        frames = []
        for i, p in enumerate(pts):
            u = i / float(segs)
            p_prev = pts[max(0, i - 1)]
            p_next = pts[min(segs, i + 1)]
            tang = (p_next - p_prev).normalized()
            rad_out = Vector((p.x, p.y, 0.0)).normalized()
            w_dir = (Vector((0.0, 0.0, 1.0)) * 0.58 + rad_out * 0.81)
            w_dir = (w_dir - tang * w_dir.dot(tang)).normalized()
            n_dir = w_dir.cross(tang).normalized()
            if n_dir.dot(rad_out) < 0.0:
                n_dir = -n_dir
            frames.append((p, w_dir, n_dir, u))
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, ws, cs, mat_idx=0 if k % 2 == 0 else 1)

    # 3 floating folded-paper pointer chevron tags orbiting at 120 deg intervals (elevated cleanly -> 0 selfhit!)
    for k in range(3):
        th = math.radians(k * 120.0 + 62.0)
        tag_r = TARGET_HALO_RADIUS * 1.02
        pos = Vector((math.cos(th) * tag_r, math.sin(th) * tag_r, 0.115 + 0.018 * math.sin(k * 2.0)))
        dir_in = Vector((-math.cos(th), -math.sin(th), -0.18)).normalized()
        _add_folded_paper_chevron_tag(bm, uv_layer, col_layer, pos, dir_in, Vector((0, 0, 1)), mat_idx=2)

        # Delicate trailing sky-cyan breeze wisp starting cleanly behind the chevron tail (offset 12 deg -> 0 selfhit!)
        t_pts, t_ws = [], []
        t_segs = 8
        for i in range(t_segs + 1):
            u = i / float(t_segs)
            a_t = th - math.radians(14.0 + u * 36.0)
            r_t = tag_r * (1.06 + 0.04 * math.sin(u * math.pi))
            z_t = pos.z - 0.015 * u + 0.016 * math.sin(u * math.pi)
            t_pts.append(Vector((math.cos(a_t) * r_t, math.sin(a_t) * r_t, z_t)))
            t_ws.append(max(0.010, 0.052 * (math.sin(clamp(u, 0.03, 0.97) * math.pi) ** 0.75)))
        t_frames = compute_frames_from_pts(t_pts, ref_up=Vector((0, 0, 1)), roll_rad_fn=lambda u: 0.45)
        add_flat_ribbon(bm, uv_layer, col_layer, t_frames, t_ws, mat_idx=1)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# 7. FX_Inggo_KiteBuntotTail (Live-Wave-Ready 6-Bow Papel de Hapon Tail, 0 selfhit!)
# ---------------------------------------------------------------------------
def _buntot_spine_pos(u):
    """Smooth live-wave-ready Saranggola twine path from mount root (0,0,0) to y = +1.65m."""
    y = u * BUNTOT_TAIL_LENGTH
    # Subtle natural rest wave so Unity's live progressive traveling sine wave flows without double-kinks!
    x = 0.055 * math.sin(u * math.pi * 1.85) * (0.20 + 0.80 * u)
    z = 0.032 * math.sin(u * math.pi * 1.65 + 0.2) - 0.055 * (u ** 1.30)
    return Vector((x, y, z))


def _add_bowtie_knot(bm, uv_layer, col_layer, center, tang, side, up, scale, vcol, mat_idx=0):
    """
    Soft bowed papel de hapon bow-tie knot matching SM_Prop_Kite's authentic Filipino tissue bows!
    Wings start cleanly outside the wrapped knot cuff (so >= 0.023*scale > r_knot) -> ZERO self-intersections!
    """
    r_knot = 0.017 * scale
    hl_knot = 0.014 * scale

    for lr in (-1.0, 1.0):
        st = [
            (0.023 * scale, 0.013 * scale,  0.002 * scale, 0.00),
            (0.052 * scale, 0.033 * scale,  0.012 * scale, 0.35),
            (0.088 * scale, 0.047 * scale,  0.015 * scale, 0.72),
            (0.118 * scale, 0.040 * scale,  0.006 * scale, 1.00),
        ]
        rows = []
        for so, hw, zc, u in st:
            back = 0.018 * scale * (u ** 1.3)
            p_l = center + side * (lr * so) + tang * (back - hw) + up * (zc * 0.45)
            p_m = center + side * (lr * so) + tang * (back)      + up * (zc * 1.25)
            p_r = center + side * (lr * so) + tang * (back + hw) + up * (zc * 0.45)
            rows.append((bm.verts.new(p_l), bm.verts.new(p_m), bm.verts.new(p_r), u))

        for i in range(len(rows) - 1):
            a0, a1, a2, u0 = rows[i]
            b0, b1, b2, u1 = rows[i + 1]
            if lr > 0:
                q1, q2 = (a0, b0, b1, a1), (a1, b1, b2, a2)
            else:
                q1, q2 = (a0, a1, b1, b0), (a1, a2, b2, b1)
            for q, v0, v1 in [(q1, 0.0, 0.5), (q2, 0.5, 1.0)]:
                f = bm.faces.new(q)
                f.smooth = True
                f.material_index = mat_idx
                uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)] if lr > 0 else [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
                for lp, uv_val in zip(f.loops, uvs):
                    lp[uv_layer].uv = uv_val
                    sh = 0.74 + 0.34 * uv_val[0]
                    lp[col_layer] = (
                        clamp(vcol[0] * sh, 0.0, 1.0),
                        clamp(vcol[1] * sh, 0.0, 1.0),
                        clamp(vcol[2] * sh, 0.0, 1.0),
                        vcol[3],
                    )

    # Plump central wrapped knot cuff cleanly enveloping the slim twine ribbon (ZERO piercing!)
    c_ring_a, c_ring_b = [], []
    for k in range(4):
        ang = k * (math.pi * 0.5) + math.pi * 0.25
        off = side * (math.cos(ang) * r_knot) + up * (math.sin(ang) * r_knot)
        c_ring_a.append(bm.verts.new(center - tang * hl_knot + off))
        c_ring_b.append(bm.verts.new(center + tang * hl_knot + off))
    knot_col = (vcol[0] * 0.82, vcol[1] * 0.82, vcol[2] * 0.82, 1.0)
    for k in range(4):
        kn = (k + 1) % 4
        f = bm.faces.new((c_ring_a[k], c_ring_b[k], c_ring_b[kn], c_ring_a[kn]))
        f.smooth = True
        f.material_index = mat_idx
        for lp, uv_val in zip(f.loops, [(0.2, 0.2), (0.8, 0.2), (0.8, 0.8), (0.2, 0.8)]):
            lp[uv_layer].uv = uv_val
            lp[col_layer] = knot_col


def build_kite_buntot_tail_mesh(name="ME_FX_Inggo_KiteBuntotTail"):
    """
    Traditional Filipino Saranggola fluttering ribbon tail (buntot), length = 1.65m,
    with 6 vibrant bowed papel de hapon bow-tie knots + twin fluttering end-streamers!
    Built with cleanly separated ribbon/knot/streamer clearances -> ZERO self-intersections!
    Local origin (0, 0, 0) at tie-on mount knot; extends along +Y for Unity live vertex wave!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Flowing slim paper-twine streamer spine (width <= 0.018m so it fits cleanly INSIDE every knot cuff!)
    segs_sp = 28
    sp_pts, sp_ws, sp_cs = [], [], []
    for i in range(segs_sp + 1):
        u = (i / float(segs_sp)) * 0.86
        sp_pts.append(_buntot_spine_pos(u))
        sp_ws.append(lerp(0.017, 0.013, u))
        sp_cs.append(0.002)
    sp_frames = compute_frames_from_pts(
        sp_pts, ref_up=Vector((0, 0, 1)),
        roll_rad_fn=lambda u: 0.24 * math.sin(u * math.pi * 2.0),
    )
    add_cupped_ribbon(bm, uv_layer, col_layer, sp_frames, sp_ws, sp_cs,
                      vcol=(*COL_PAPER_SKY, 1.0), mat_idx=0)

    # 2. Twin joyful fluttering end-streamer ribbons branching cleanly from u = 0.87 -> 1.00 (0 selfhit!)
    streamer_configs = [
        ( 1.0, (*COL_PAPER_CORAL, 1.0),  0.022,  0.095,  0.032),
        (-1.0, (*COL_PAPER_GOLD,  1.0), -0.022, -0.095, -0.028),
    ]
    for sgn, scol, x_start, x_flare, z_flare in streamer_configs:
        f_pts, f_ws = [], []
        f_segs = 8
        for i in range(f_segs + 1):
            t = i / float(f_segs)
            u = lerp(0.87, 1.00, t)
            base = _buntot_spine_pos(u)
            base.x += x_start + x_flare * (t ** 1.15) + sgn * 0.016 * math.sin(t * math.pi * 2.0)
            base.z += sgn * 0.008 + z_flare * (t ** 1.1) + 0.012 * math.sin(t * math.pi)
            f_pts.append(base)
            f_ws.append(lerp(0.026, 0.016, t))
        f_frames = compute_frames_from_pts(f_pts, ref_up=Vector((0, 0, 1)),
                                           roll_rad_fn=lambda t, s=sgn: s * 0.45 * t)
        add_flat_ribbon(bm, uv_layer, col_layer, f_frames, f_ws, vcol=scol, mat_idx=0)

    # 3. 6 plump papel de hapon bow-tie knots spaced cleanly along the spine!
    bow_us = [0.12, 0.26, 0.40, 0.54, 0.68, 0.82]
    bow_colors = [
        (*COL_PAPER_CORAL,  1.0),
        (*COL_PAPER_GOLD,   1.0),
        (*COL_PAPER_SKY,    1.0),
        (*COL_PAPER_GREEN,  1.0),
        (*COL_PAPER_UBE,    1.0),
        (*COL_PAPER_ORANGE, 1.0),
    ]
    for idx, (bu, bcol) in enumerate(zip(bow_us, bow_colors)):
        p = _buntot_spine_pos(bu)
        p0 = _buntot_spine_pos(max(0.0, bu - 0.02))
        p1 = _buntot_spine_pos(min(1.0, bu + 0.02))
        tang = (p1 - p0).normalized()
        side = tang.cross(Vector((0.0, 0.0, 1.0))).normalized()
        up = side.cross(tang).normalized()
        tilt = math.radians(15.0 * (1.0 if idx % 2 == 0 else -1.0))
        ca, sa = math.cos(tilt), math.sin(tilt)
        s_rot = side * ca + up * sa
        u_rot = -side * sa + up * ca
        sc = lerp(1.12, 0.84, idx / 5.0)
        _add_bowtie_knot(bm, uv_layer, col_layer, p, tang, s_rot, u_rot, sc, bcol, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# Blender 5.3 Natural Atmospheric Wind, Chalk & Papel de Hapon Materials
# ---------------------------------------------------------------------------
def make_wind_ribbon_mat(name, edge_rgb, core_rgb, emit_strength=1.15, max_alpha=0.78,
                         u_taper=True, streak_scale_x=2.2, streak_scale_y=9.0):
    """
    Silky multi-filament Manila afternoon breeze shader (Blender 5.3 EEVEE BLENDED).
    - Rich saturated sky-cerulean or sunlit sun-gold outer edges -> luminous sunlit cream/sky spine!
    - Stretched streaky airflow filaments along U so it feels like real moving air currents, NOT flat tape!
    - Smooth B-spline feathering to 0.0 at V=0, V=1, U=0, U=1 (ZERO hard polygon edges!).
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.55
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Anisotropic stretched wind-stream noise along U!
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 180)
    mp.inputs["Scale"].default_value = (streak_scale_x, streak_scale_y, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 180)
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 0.75
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 180)
    n_map.inputs["From Min"].default_value = 0.24
    n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.36
    n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(noise.outputs["Fac"], n_map.inputs["Value"])

    # Two-tone natural sky/gold color ramp across ribbon width V
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-240, 380)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.08; ce[0].color = (*edge_rgb, 1.0)
    ce[1].position = 0.50; ce[1].color = (*core_rgb, 1.0)
    c2 = cr.color_ramp.elements.new(0.92); c2.color = (*edge_rgb, 1.0)
    nt.links.new(sep.outputs["Y"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    # Cross-width B-spline soft feathering (V = 0 -> 1 -> 0)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -280)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.28; ve[1].color = (0.82, 0.82, 0.82, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.72); v3.color = (0.82, 0.82, 0.82, 1)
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


def make_thermal_mist_mat(name):
    """Feathered swirling Manila sky-cyan & sunlit cream ground-mist ring beneath Thermal Updraft!"""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    vsub = nt.nodes.new("ShaderNodeVectorMath"); vsub.operation = 'DISTANCE'; vsub.location = (-640, -180)
    vsub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vsub.inputs[0])

    # Hollow center & feathered outer rim (r_uv in [0.14 .. 0.49])
    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-360, -200)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.14; re[0].color = (0.0, 0.0, 0.0, 1)
    re[1].position = 0.28; re[1].color = (0.95, 0.95, 0.95, 1)
    r2 = rad_r.color_ramp.elements.new(0.40); r2.color = (0.72, 0.72, 0.72, 1)
    r3 = rad_r.color_ramp.elements.new(0.495); r3.color = (0.0, 0.0, 0.0, 1)
    nt.links.new(vsub.outputs["Value"], rad_r.inputs["Fac"])

    n_wisp = nt.nodes.new("ShaderNodeTexNoise"); n_wisp.location = (-640, 140)
    n_wisp.inputs["Scale"].default_value = 4.2
    n_wisp.inputs["Detail"].default_value = 5.0
    n_wisp.inputs["Distortion"].default_value = 1.85
    nt.links.new(tc.outputs["UV"], n_wisp.inputs["Vector"])

    w_map = nt.nodes.new("ShaderNodeMapRange"); w_map.location = (-360, 140)
    w_map.inputs["From Min"].default_value = 0.34
    w_map.inputs["From Max"].default_value = 0.78
    w_map.inputs["To Min"].default_value = 0.05
    w_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_wisp.outputs["Fac"], w_map.inputs["Value"])

    # Warm cream-gold inner breeze -> sky-cyan outer thermal edge
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-120, 260)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.16; ce[0].color = (*COL_SUN_CREAM, 1.0)
    ce[1].position = 0.44; ce[1].color = (*COL_SKY_DEEP, 1.0)
    nt.links.new(vsub.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.85

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -80)
    nt.links.new(rad_r.outputs["Color"], m1.inputs[0])
    nt.links.new(w_map.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -80)
    m2.inputs[1].default_value = 0.64
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_breezy_chalk_mat(name, core_rgb, edge_rgb, emit_strength=1.15, max_alpha=0.95):
    """
    Authentic powdery hand-drawn Filipino street-chalk (tisa) + wind-dust shader
    tuned for razor-sharp readability on bright sunlit Escolta concrete!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-880, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-660, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise"); n_fine.location = (-640, 220)
    n_fine.inputs["Scale"].default_value = 32.0
    n_fine.inputs["Detail"].default_value = 7.0
    n_fine.inputs["Roughness"].default_value = 0.80
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    n_stroke = nt.nodes.new("ShaderNodeTexNoise"); n_stroke.location = (-640, 20)
    n_stroke.inputs["Scale"].default_value = 3.2
    n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0])
    nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08
    n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.48
    n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    # Soft powdery cross-width feather (V = 0 -> 1 -> 0)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -240)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.25; ve[1].color = (0.92, 0.92, 0.92, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.75); v3.color = (0.92, 0.92, 0.92, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    # Color contrast: rich saturated sky/gold chalk rim + bright sunlit powdery cream core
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


def make_papel_de_hapon_mat(name, emit_strength=0.32, rough=0.72):
    """
    Vibrant authentic Filipino papel de hapon (translucent tissue paper) + notebook paper shader!
    Reads per-scrap / per-bow vertex color ('Col') with fine paper-fiber grain and warm sunlit glow
    so all colorful tissue scraps & buntot bows stay single-draw-call and unmistakably crisp!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False

    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (660, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (340, 0)
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.location = (-520, 140)
    vcol.layer_name = "Col"

    # Subtle fibrous Japanese tissue paper texture
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-740, -140)
    nf = nt.nodes.new("ShaderNodeTexNoise"); nf.location = (-520, -140)
    nf.inputs["Scale"].default_value = 24.0
    nf.inputs["Detail"].default_value = 6.0
    nf.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["UV"], nf.inputs["Vector"])

    # Gentle paper crinkle brightness modulation (0.86 .. 1.08)
    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-300, -140)
    nmap.inputs["From Min"].default_value = 0.25
    nmap.inputs["From Max"].default_value = 0.78
    nmap.inputs["To Min"].default_value = 0.86
    nmap.inputs["To Max"].default_value = 1.08
    nt.links.new(nf.outputs["Fac"], nmap.inputs["Value"])

    # Multiply vertex color by subtle tissue grain
    mix_f = nt.nodes.new("ShaderNodeMix"); mix_f.data_type = 'RGBA'; mix_f.blend_type = 'MULTIPLY'
    mix_f.location = (40, 120)
    mix_f.inputs["Factor"].default_value = 1.0
    nt.links.new(vcol.outputs["Color"], mix_f.inputs["A"])
    nt.links.new(nmap.outputs["Result"], mix_f.inputs["B"])

    nt.links.new(mix_f.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(mix_f.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------------------
# Existing Prop Import, Texture Re-Linking & Unity Audit
# ---------------------------------------------------------------------------
def wire_prop_pbr_material(mat, spec):
    """Ensure imported FBX prop material uses all high-res PBR PNGs cleanly in Blender 5.3 EEVEE."""
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (560, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (220, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_dir = spec["tex_dir"]

    def load_img(fname, colorspace='sRGB'):
        if not fname:
            return None
        fp = os.path.join(tex_dir, fname)
        if not os.path.isfile(fp):
            return None
        img = bpy.data.images.load(fp, check_existing=True)
        img.colorspace_settings.name = colorspace
        return img

    bc_img = load_img(spec["bc"], 'sRGB')
    ao_img = load_img(spec["ao"], 'Non-Color')
    r_img  = load_img(spec["r"],  'Non-Color')
    n_img  = load_img(spec["n"],  'Non-Color')
    m_img  = load_img(spec["m"],  'Non-Color')

    if bc_img:
        t_bc = nt.nodes.new("ShaderNodeTexImage"); t_bc.image = bc_img; t_bc.location = (-460, 260)
        if ao_img:
            t_ao = nt.nodes.new("ShaderNodeTexImage"); t_ao.image = ao_img; t_ao.location = (-460, 40)
            mix_ao = nt.nodes.new("ShaderNodeMix"); mix_ao.data_type = 'RGBA'; mix_ao.blend_type = 'MULTIPLY'
            mix_ao.location = (-120, 200); mix_ao.inputs["Factor"].default_value = 0.45
            nt.links.new(t_bc.outputs["Color"], mix_ao.inputs["A"])
            nt.links.new(t_ao.outputs["Color"], mix_ao.inputs["B"])
            nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(t_bc.outputs["Color"], bsdf.inputs["Base Color"])

    if r_img:
        t_r = nt.nodes.new("ShaderNodeTexImage"); t_r.image = r_img; t_r.location = (-460, -180)
        nt.links.new(t_r.outputs["Color"], bsdf.inputs["Roughness"])

    if m_img:
        t_m = nt.nodes.new("ShaderNodeTexImage"); t_m.image = m_img; t_m.location = (-460, -380)
        nt.links.new(t_m.outputs["Color"], bsdf.inputs["Metallic"])

    if n_img:
        t_n = nt.nodes.new("ShaderNodeTexImage"); t_n.image = n_img; t_n.location = (-460, -600)
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.location = (-120, -560)
        nt.links.new(t_n.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])


def import_and_audit_prop(prop_name, spec, target_col):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=spec["fbx"])
    added = [o for o in bpy.data.objects if o not in before]
    mesh_objs = [o for o in added if o.type == 'MESH']
    assert mesh_objs, f"No mesh found in {spec['fbx']}"
    obj = mesh_objs[0]
    obj.name = prop_name

    # Move strictly into target_col
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    target_col.objects.link(obj)

    # Wire full PBR textures cleanly
    if obj.data.materials:
        wire_prop_pbr_material(obj.data.materials[0], spec)

    # Audit evaluated mesh
    dg = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(dg)
    em = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(em)
    tris  = sum(len(f.verts) - 2 for f in bm.faces)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
    uv_ok = bool(bm.loops.layers.uv)
    bm.free()
    ev.to_mesh_clear()
    dims = [round(x, 3) for x in obj.dimensions]
    print(f"[PROP AUDIT]  {prop_name:22s} tris={tris:5d} dims={dims} loose={loose} degen={degen} uv={uv_ok}")
    return obj


def build_spinning_kite_reel_prop(spec, target_col):
    """
    Build a 2-part spinning-ready SM_Prop_KiteReel directly from the modular 2K-PBR parts in
    stylized_kite_reel.blend (preserving 100% of UVs and 2K PBR textures!):
      - Parent `SM_Prop_KiteReel_Static`: Wrist strap + Turquoise frame + vertical eyelet string,
        centered cleanly at wrist-cuff center (0, 0, 0) so forearm runs along local X.
      - Child  `SM_Prop_KiteReel_Spinner`: Wooden spool + wound coiled string + side crank,
        pivoted dead-on the exact metal axle offset so rotating around local X spins seamlessly!
    """
    blend_p = spec["blend"]
    want = [
        "SM_Prop_KiteReel_Strap",
        "SM_Prop_KiteReel_Frame",
        "SM_Prop_KiteReel_Spool",
        "SM_Prop_KiteReel_String",
        "SM_Prop_KiteReel_Crank",
    ]
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(blend_p, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    loaded = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in before and o.type == 'MESH'}
    assert len(loaded) == 5, f"Expected 5 modular KiteReel parts in {blend_p}, got {list(loaded.keys())}"

    # Exact wrist-strap center & wooden spool axle measured from modular geometry
    wrist_ctr = Vector((0.0, 0.01305, 0.05766))
    spool_axle = Vector((0.0, -0.02750, 0.05816))
    axle_rel = spool_axle - wrist_ctr  # (0.0, -0.04055, +0.00050)

    def append_mesh_into_bm(dst_bm, dst_uv, src_obj, origin_shift, face_filter=None):
        src_bm = bmesh.new()
        src_bm.from_mesh(src_obj.data)
        src_uv = src_bm.loops.layers.uv.active
        mw = src_obj.matrix_world
        vmap = {}
        for f in src_bm.faces:
            if face_filter is not None and not face_filter(f):
                continue
            new_vs = []
            for v in f.verts:
                nv = vmap.get(v.index)
                if nv is None:
                    nv = dst_bm.verts.new((mw @ v.co) - origin_shift)
                    vmap[v.index] = nv
                new_vs.append(nv)
            nf = dst_bm.faces.new(new_vs)
            nf.smooth = f.smooth
            nf.material_index = 0
            if src_uv is not None and dst_uv is not None:
                for dlp, slp in zip(nf.loops, f.loops):
                    dlp[dst_uv].uv = slp[src_uv].uv
        src_bm.free()

    # Split SM_Prop_KiteReel_String into its 2 connected islands:
    #   larger island (290 verts) = coiled twine wrapped around spool -> Spinner
    #   smaller island (44 verts) = vertical feeding twine through eyelet -> Static
    o_str = loaded["SM_Prop_KiteReel_String"]
    str_bm = bmesh.new()
    str_bm.from_mesh(o_str.data)
    visited = set()
    islands = []
    for v in str_bm.verts:
        if v in visited:
            continue
        stack = [v]
        comp = set()
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            comp.add(cur.index)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov not in visited:
                    stack.append(ov)
        islands.append(comp)
    str_bm.free()
    islands.sort(key=len, reverse=True)
    wound_vert_ids = islands[0] if islands else set()

    # 1. Static wrist-strap + turquoise frame + eyelet feed string
    bm_st = bmesh.new()
    uv_st = bm_st.loops.layers.uv.new("UVMap")
    append_mesh_into_bm(bm_st, uv_st, loaded["SM_Prop_KiteReel_Strap"], wrist_ctr)
    append_mesh_into_bm(bm_st, uv_st, loaded["SM_Prop_KiteReel_Frame"], wrist_ctr)
    append_mesh_into_bm(
        bm_st, uv_st, o_str, wrist_ctr,
        face_filter=lambda f: not any(v.index in wound_vert_ids for v in f.verts),
    )
    me_st = bpy.data.meshes.new("ME_Prop_KiteReel_Static")
    bm_st.to_mesh(me_st)
    bm_st.free()

    # 2. Spinning wooden spool + wound twine coil + side crank (centered at exact spool axle!)
    bm_sp = bmesh.new()
    uv_sp = bm_sp.loops.layers.uv.new("UVMap")
    append_mesh_into_bm(bm_sp, uv_sp, loaded["SM_Prop_KiteReel_Spool"], spool_axle)
    append_mesh_into_bm(bm_sp, uv_sp, loaded["SM_Prop_KiteReel_Crank"], spool_axle)
    append_mesh_into_bm(
        bm_sp, uv_sp, o_str, spool_axle,
        face_filter=lambda f: all(v.index in wound_vert_ids for v in f.verts),
    )
    me_sp = bpy.data.meshes.new("ME_Prop_KiteReel_Spinner")
    bm_sp.to_mesh(me_sp)
    bm_sp.free()

    # Clean up temporary imported source objects
    for tmp_o in loaded.values():
        bpy.data.objects.remove(tmp_o, do_unlink=True)

    # Shared 2K PBR Material
    mat_reel = bpy.data.materials.get("MAT_Prop_KiteReel_2K") or bpy.data.materials.new("MAT_Prop_KiteReel_2K")
    wire_prop_pbr_material(mat_reel, spec)

    ob_st = bpy.data.objects.new("SM_Prop_KiteReel_Static", me_st)
    ob_st.data.materials.append(mat_reel)
    target_col.objects.link(ob_st)

    ob_sp = bpy.data.objects.new("SM_Prop_KiteReel_Spinner", me_sp)
    ob_sp.data.materials.append(mat_reel)
    ob_sp.parent = ob_st
    ob_sp.location = axle_rel
    target_col.objects.link(ob_sp)

    # Mesh Census verify (0 nonmanifold, 0 flipped, 0 loose, 0 degen, 0 ngons!)
    dg = bpy.context.evaluated_depsgraph_get()
    for part in (ob_st, ob_sp):
        ev = part.evaluated_get(dg)
        em = ev.to_mesh()
        bm = bmesh.new(); bm.from_mesh(em)
        tris  = sum(len(f.verts) - 2 for f in bm.faces)
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        nm    = sum(1 for e in bm.edges if not e.is_manifold)
        fl    = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
        lo    = sum(1 for v in bm.verts if not v.link_faces)
        degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        bm.free(); ev.to_mesh_clear()
        print(f"[REEL PART]   {part.name:26s} tris={tris:4d} ngons={ngons} nm={nm} fl={fl} lo={lo} degen={degen}")
        assert (ngons, nm, fl, lo, degen) == (0, 0, 0, 0, 0), f"KiteReel part census failed on {part.name}!"

    return ob_st, ob_sp


def ensure_inggo_textures():
    """Verify C03_Inggo images resolve cleanly so Inggo renders with crisp albedo/normal in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(INGGO_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


# ---------------------------------------------------------------------------
# Bright Sunlit Manila Concrete Stage, Lighting & 4 QA Cameras
# ---------------------------------------------------------------------------
def build_sunlit_manila_stage(col_stage):
    """
    Bright sunlit Escolta/Avenida concrete floor + warm Manila afternoon sun + airy sky dome.
    Designed specifically to stress-test daylight readability of wind, chalk & paper VFX!
    """
    # 1. Sunlit Manila Concrete Plaza Ground (24m x 24m, Z = 0.000m)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hs = 14.0
    v0 = bm.verts.new(Vector((-hs, -hs, 0.0)))
    v1 = bm.verts.new(Vector(( hs, -hs, 0.0)))
    v2 = bm.verts.new(Vector(( hs,  hs, 0.0)))
    v3 = bm.verts.new(Vector((-hs,  hs, 0.0)))
    f = bm.faces.new((v0, v1, v2, v3))
    for lp, uv_val in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        lp[uv_layer].uv = uv_val
    me = bpy.data.meshes.new("ME_Stage_SunlitConcrete")
    bm.to_mesh(me); bm.free()

    mat_floor = bpy.data.materials.new("MAT_Stage_SunlitConcrete")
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

    # Warm sunlit Escolta sidewalk / concrete slab grid subtlety
    mix_n = nt.nodes.new("ShaderNodeMix"); mix_n.data_type = 'FLOAT'; mix_n.location = (-260, 100)
    mix_n.inputs["Factor"].default_value = 0.35
    nt.links.new(n1.outputs["Fac"], mix_n.inputs["A"])
    nt.links.new(n2.outputs["Fac"], mix_n.inputs["B"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-40, 120)
    ce = cr.color_ramp.elements
    # Warm sunlit Manila Escolta afternoon concrete (honest bright daylight benchmark with warm-vs-cool contrast!)
    ce[0].position = 0.25; ce[0].color = (0.38, 0.33, 0.26, 1.0)
    ce[1].position = 0.78; ce[1].color = (0.52, 0.46, 0.37, 1.0)
    nt.links.new(mix_n.outputs["Result"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (100, -180)
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.008
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    ob_floor = bpy.data.objects.new("Stage_SunlitManilaConcrete", me)
    ob_floor.data.materials.append(mat_floor)
    col_stage.objects.link(ob_floor)

    # 2. Warm Manila Afternoon Sky World (Crisp Daylight Sky Dome!)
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
    we[0].position = 0.00; we[0].color = (0.58, 0.64, 0.68, 1.0)   # warm Manila afternoon haze horizon
    we[1].position = 0.35; we[1].color = (0.32, 0.56, 0.84, 1.0)   # tropical afternoon sky
    w2 = w_cr.color_ramp.elements.new(0.85); w2.color = (0.14, 0.36, 0.72, 1.0)
    wnt.links.new(w_sep.outputs["Z"], w_cr.inputs["Fac"])
    wnt.links.new(w_cr.outputs["Color"], w_bg.inputs["Color"])
    wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

    # 3. Afternoon Manila Sun + Cool Sky Fill + Gentle Rim Light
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
    cd.clip_start = 0.05
    cd.clip_end = 100.0
    co = bpy.data.objects.new(name, cd)
    co.location = Vector(loc)
    direction = (Vector(target) - Vector(loc)).normalized()
    co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(co)
    return co


# ---------------------------------------------------------------------------
# Mesh Census Validation (AGENTS.md Section 6)
# ---------------------------------------------------------------------------
def run_mesh_census(vfx_objs):
    """Run programmatic Mesh Census on evaluated meshes (flipped==0, loose==0, degen==0, selfhit==0, UV0, budgets)."""
    from mathutils.bvhtree import BVHTree

    budgets = {
        "FX_Inggo_RecoilGustRing":       (220, 480),
        "FX_Inggo_WindSlipstreamRibbon": (200, 420),
        "FX_Inggo_PaperScrapsCluster":   (180, 360),
        "FX_Inggo_ThermalUpdraftSwirl":  (420, 720),
        "FX_Inggo_GroundPreviewRing":    (200, 420),
        "FX_Inggo_TargetMarkHalo":       (240, 480),
        "FX_Inggo_KiteBuntotTail":       (240, 440),
    }
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []
    print("\n================ MESH CENSUS (C03_INGGO VFX V2) ================")
    for ob in vfx_objs:
        ev = ob.evaluated_get(dg)
        em = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(em)

        verts = len(bm.verts)
        tris  = sum(len(f.verts) - 2 for f in bm.faces)
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        fl    = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        tree  = BVHTree.FromBMesh(bm, epsilon=1e-5)
        sh    = len(tree.overlap(tree))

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
        print(
            f"[MESH CENSUS] {ob.name:30s} tris={tris:4d} (target {lo_b}-{hi_b}) "
            f"ngons={ngons} fl={fl} loose={loose} degen={degen} selfhit={sh} "
            f"uv0=[{u_min:.2f}..{u_max:.2f}, {v_min:.2f}..{v_max:.2f}] local_dims={local_dims}"
        )
        assert (ngons, fl, loose, degen, sh) == (0, 0, 0, 0, 0), (
            f"Mesh Census FAILED on {ob.name}: ngons={ngons}, fl={fl}, loose={loose}, degen={degen}, selfhit={sh}"
        )
        assert uv_ok, f"Missing UV0 on {ob.name}"
        assert -1e-4 <= u_min and u_max <= 1.0001 and -1e-4 <= v_min and v_max <= 1.0001, (
            f"UV0 OOB on {ob.name}: [{u_min},{u_max}] x [{v_min},{v_max}]"
        )
        assert in_budget, f"Poly budget FAILED on {ob.name}: tris={tris} not in [{lo_b}, {hi_b}]"
        rows.append({
            "name": ob.name, "tris": tris, "verts": verts, "ngons": ngons,
            "flipped": fl, "loose": loose, "degen": degen, "selfhit": sh, "local_dims": local_dims,
        })
    print("================================================================\n")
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
    """Draw a crisp translucent dark ribbon & bright text label onto an HxWx4 float32 RGBA image (row 0 = bottom)."""
    h, w, _ = img_arr.shape
    text_u = text.upper()
    bw = len(text_u) * 6 * scale + 18
    bh = 7 * scale + 14
    y1 = min(h, y_top)
    y0 = max(0, y_top - bh)
    x1 = min(w, x0 + bw)
    # Dark slate banner strip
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_inggo_vfx_p{idx + 1}.png")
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

    # Compose 2x2 grid (Blender image row 0 is BOTTOM, so Top row = panels[0], panels[1]; Bottom = panels[2], panels[3])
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

    out_img = bpy.data.images.new("QA_Inggo_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_inggo_vfx_review(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=INGGO_BLEND)
    ensure_inggo_textures()

    # Keep only LOD0 visible on Inggo and his hip props
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_vfx   = clear_collection("COL_FX_Inggo_VFX")
    col_props = clear_collection("COL_Props_Inggo_Audit")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Shared Master VFX Materials (Balanced Valorant/Deadlock Daylight Readability!)
    mat_wind_sky = make_wind_ribbon_mat(
        "MAT_FX_Inggo_WindSkyRibbon",
        edge_rgb=COL_SKY_DEEP, core_rgb=COL_SKY_AIRY,
        emit_strength=0.78, max_alpha=0.70, u_taper=True, streak_scale_x=2.2, streak_scale_y=9.0,
    )
    mat_wind_gold = make_wind_ribbon_mat(
        "MAT_FX_Inggo_WindGoldRibbon",
        edge_rgb=COL_SUN_GOLD, core_rgb=COL_SUN_CREAM,
        emit_strength=0.84, max_alpha=0.68, u_taper=True, streak_scale_x=2.4, streak_scale_y=8.0,
    )
    mat_thermal_mist = make_thermal_mist_mat("MAT_FX_Inggo_ThermalMist")
    mat_chalk_sky = make_breezy_chalk_mat(
        "MAT_FX_Inggo_ChalkSky",
        core_rgb=(0.68, 0.92, 1.00), edge_rgb=COL_SKY_DEEP,
        emit_strength=0.82, max_alpha=0.95,
    )
    mat_chalk_gold = make_breezy_chalk_mat(
        "MAT_FX_Inggo_ChalkGold",
        core_rgb=(1.00, 0.90, 0.45), edge_rgb=COL_SUN_GOLD,
        emit_strength=0.92, max_alpha=0.95,
    )
    mat_papel_scraps = make_papel_de_hapon_mat("MAT_FX_Inggo_PapelDeHapon", emit_strength=0.26, rough=0.72)
    mat_mark_tag     = make_papel_de_hapon_mat("MAT_FX_Inggo_MarkPaperTag", emit_strength=0.52, rough=0.62)
    mat_buntot       = make_papel_de_hapon_mat("MAT_FX_Inggo_KiteBuntot",   emit_strength=0.24, rough=0.68)

    # 2. Import & Audit Existing Props + Build 2-Part Spinning Karete Reel
    ob_kite  = import_and_audit_prop("SM_Prop_Kite",       PROP_SPECS["SM_Prop_Kite"],       col_props)
    ob_reel, ob_reel_spin = build_spinning_kite_reel_prop(PROP_SPECS["SM_Prop_KiteReel"],    col_props)
    ob_plane = import_and_audit_prop("SM_Prop_PaperPlane", PROP_SPECS["SM_Prop_PaperPlane"], col_props)

    # 3. Build All 7 Clean, Organic, Game-Ready VFX Meshes
    def spawn_fx(name, mesh, mats, loc, rot_deg=(0.0, 0.0, 0.0), cast_shadow=False):
        ob = bpy.data.objects.new(name, mesh)
        col_vfx.objects.link(ob)
        for m in mats:
            ob.data.materials.append(m)
        ob.location = Vector(loc)
        ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), 'XYZ')
        if hasattr(ob, "visible_shadow"):
            ob.visible_shadow = cast_shadow
        return ob

    # --- Zone A: Center Hero Stage (Inggo + Overhead Saranggola Kite + Mounted Buntot Tail + Wrist Reel) ---
    # Exact orthonormal flight basis computed from SM_Prop_Kite's 4 true diamond corners (nose, tail_base, wing_top, wing_bot):
    # Maps kite's spine -> +Y (nose forward -Y, tail trailing +Y), wings -> +X (level!), sail top -> +Z (bridle facing DOWN -Z)!
    bpy.context.view_layer.update()
    raw_kite_mw = ob_kite.matrix_world.copy()
    vw_raw = [raw_kite_mw @ v.co for v in ob_kite.data.vertices]
    body_raw = [v for v in vw_raw if v.x < 0.04]
    nose_raw = min(body_raw, key=lambda v: v.x - v.z)
    tail_raw = max(body_raw, key=lambda v: v.x - v.z)
    wing_top = max(body_raw, key=lambda v: v.x + v.z)
    wing_bot = min([v for v in body_raw if v.z > 0.14], key=lambda v: v.x + v.z)
    body_ctr_raw = (nose_raw + tail_raw) * 0.5
    knot_vs_raw = [v for v in vw_raw if 0.42 <= v.x <= 0.47 and abs(v.y) < 0.04]
    knot_raw = sum(knot_vs_raw, Vector((0, 0, 0))) / max(1, len(knot_vs_raw))

    s_y = (tail_raw - nose_raw).normalized()
    s_x = (wing_top - wing_bot)
    s_x = (s_x - s_y * s_x.dot(s_y)).normalized()
    s_z = s_x.cross(s_y).normalized()  # points +Y (sail skyward top!), so bridle (-Y) faces -Z toward Inggo!
    r_level = Matrix((s_x, s_y, s_z)).to_4x4()  # maps s_x->+X, s_y->+Y, s_z->+Z!

    # Pitch nose (-Y) gracefully UP +30 deg into the Manila breeze (reads boldly in BOTH front 3/4 & TPS back view!)
    kite_scale = 1.15
    m_pitch = Matrix.Rotation(math.radians(-30.0), 4, 'X')
    m_scale = Matrix.Diagonal((kite_scale, kite_scale, kite_scale, 1.0))
    kite_target_ctr = Vector((0.0, -0.20, 1.70))
    m_kite_final = Matrix.Translation(kite_target_ctr) @ m_pitch @ m_scale @ r_level @ Matrix.Translation(-body_ctr_raw)
    ob_kite.matrix_world = m_kite_final @ raw_kite_mw
    bpy.context.view_layer.update()

    # Exact world position of SM_Prop_Kite's tail-tip bow knot (ZERO gap, 100% flush attachment!)
    tail_mount_pt = m_kite_final @ knot_raw

    # Seat 2-part spinning SM_Prop_KiteReel dead-on Inggo's actual left wrist bone (lowerarm_twist_02_l -> hand_l)!
    inggo_arm = bpy.data.objects.get("C03_Inggo_Armature")
    if inggo_arm and "lowerarm_twist_02_l" in inggo_arm.pose.bones and "hand_l" in inggo_arm.pose.bones:
        p_tw = inggo_arm.matrix_world @ inggo_arm.pose.bones["lowerarm_twist_02_l"].head
        p_hl = inggo_arm.matrix_world @ inggo_arm.pose.bones["hand_l"].head
        wrist_pt = p_hl.lerp(p_tw, 0.28)
        b_mat = (inggo_arm.matrix_world @ inggo_arm.pose.bones["lowerarm_twist_02_l"].matrix).to_3x3().normalized()
        # Map reel local +X (wrist sleeve axis) along forearm +Y (b_mat.col[1])!
        m_rot = b_mat @ Matrix.Rotation(math.radians(-90.0), 3, 'Z')
        ob_reel.matrix_world = Matrix.Translation(wrist_pt) @ m_rot.to_4x4() @ Matrix.Diagonal((0.76, 0.76, 0.76, 1.0))
    else:
        ob_reel.location = Vector((0.235, -0.020, 0.502))
        ob_reel.rotation_euler = Euler((math.radians(48.0), math.radians(-38.0), math.radians(-26.0)), 'XYZ')
        ob_reel.scale = Vector((0.76, 0.76, 0.76))
    ob_reel_spin.rotation_euler = Euler((math.radians(35.0), 0.0, 0.0), 'XYZ')

    # Build & Mount 7. FX_Inggo_KiteBuntotTail seamlessly right on SM_Prop_Kite's tail-tip knot,
    # streaming buoyantly in the afternoon breeze well ABOVE Inggo's head for 100% clean TPS readability!
    me_buntot = build_kite_buntot_tail_mesh()
    ob_buntot = spawn_fx(
        "FX_Inggo_KiteBuntotTail", me_buntot, [mat_buntot],
        loc=tail_mount_pt, rot_deg=(7.0, 0.0, 8.0), cast_shadow=False,
    )

    # --- Zone B (Left Showcase — Featured in Panel 2): Thermal Updraft + Recoil Gust + Ground Preview Ring ---
    me_thermal = build_thermal_updraft_swirl_mesh()
    ob_thermal = spawn_fx(
        "FX_Inggo_ThermalUpdraftSwirl", me_thermal,
        [mat_wind_sky, mat_wind_gold, mat_thermal_mist],
        loc=(-3.20, -0.35, 0.00), rot_deg=(0.0, 0.0, 12.0),
    )

    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_fx(
        "FX_Inggo_GroundPreviewRing", me_preview,
        [mat_chalk_sky, mat_chalk_gold],
        loc=(-3.40, -2.75, 0.00), rot_deg=(0.0, 0.0, 0.0),
    )

    me_recoil = build_recoil_gust_ring_mesh()
    ob_recoil = spawn_fx(
        "FX_Inggo_RecoilGustRing", me_recoil,
        [mat_wind_sky, mat_wind_gold],
        loc=(-1.35, -2.40, 0.68), rot_deg=(-6.0, 0.0, 16.0),
    )

    # --- Zone C (Right Showcase — Featured in Panel 3): Paper Plane + Slipstream + Paper Scraps + Target Mark Halo ---
    # Fly PaperPlane + 2.20m WindSlipstreamRibbon diagonally (+54 deg yaw, nose pitched UP +12 deg)
    # so the full 2.20m sweeping slipstream trails directly behind the paper plane with ZERO foreshortening!
    flight_yaw = math.radians(54.0)
    flight_pitch = math.radians(-12.0)  # lifts -Y nose UP!
    m_flight = Matrix.Rotation(flight_yaw, 4, 'Z') @ Matrix.Rotation(flight_pitch, 4, 'X')
    slip_center = Vector((2.50, -1.75, 0.84))
    me_slip = build_wind_slipstream_ribbon_mesh()
    ob_slip = spawn_fx(
        "FX_Inggo_WindSlipstreamRibbon", me_slip,
        [mat_wind_sky, mat_wind_gold],
        loc=slip_center, rot_deg=(0.0, 0.0, 0.0),
    )
    ob_slip.matrix_world = Matrix.Translation(slip_center) @ m_flight

    # Mount SM_Prop_PaperPlane right at the leading front nose-tip (local y = -1.16m) of the slipstream!
    plane_pos = ob_slip.matrix_world @ Vector((0.0, -1.16, 0.02))
    ob_plane.matrix_world = (
        Matrix.Translation(plane_pos)
        @ m_flight
        @ Matrix.Rotation(math.radians(-14.0), 4, 'Y')
        @ Matrix.Diagonal((1.35, 1.35, 1.35, 1.0))
        @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    )

    me_scraps = build_paper_scraps_cluster_mesh()
    ob_scraps = spawn_fx(
        "FX_Inggo_PaperScrapsCluster", me_scraps,
        [mat_papel_scraps],
        loc=(3.48, -2.60, 0.78), rot_deg=(0.0, 0.0, -12.0), cast_shadow=False,
    )

    me_halo = build_target_mark_halo_mesh()
    ob_halo = spawn_fx(
        "FX_Inggo_TargetMarkHalo", me_halo,
        [mat_wind_gold, mat_wind_sky, mat_mark_tag],
        loc=(3.75, -0.75, 0.92), rot_deg=(4.0, 0.0, 20.0),
    )

    vfx_objs = [ob_recoil, ob_slip, ob_scraps, ob_thermal, ob_preview, ob_halo, ob_buntot]

    # 4. Build Sunlit Manila Daylight Stage + 4 QA Cameras (Zero Cropped Edges!)
    build_sunlit_manila_stage(col_stage)

    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_Overview",
        loc=(-0.15, -10.10, 5.85), target=(-0.05, -1.25, 0.95), lens=32.0,
    )
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_UpdraftGustRing",
        loc=(-1.95, -8.55, 3.85), target=(-2.55, -1.55, 1.24), lens=31.0,
    )
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_MarkScrapsSlip",
        loc=(3.15, -5.60, 2.50), target=(3.08, -1.72, 0.85), lens=37.0,
    )
    # Behind-the-back TPS camera framing C03_Inggo + SM_Prop_KiteReel + SM_Prop_Kite + FULL 1.65m FX_Inggo_KiteBuntotTail!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_KiteTail",
        loc=(1.65, 4.10, 1.75), target=(0.12, 0.40, 1.24), lens=28.0,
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

    # 6. Programmatic Mesh Census (ASSERT loose==0, degen==0, budgets & UV0!)
    run_mesh_census(vfx_objs)

    # 7. Save Review .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 8. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: 3/4 OVERVIEW - ALL 7 VFX + PROPS + INGGO"),
            (cam2, "2: UPDRAFT SWIRL + RECOIL GUST + GROUND RING"),
            (cam3, "3: TARGET MARK HALO + PAPER SCRAPS + SLIPSTREAM"),
            (cam4, "4: TPS BACK VIEW - KITE + BUNTOT TAIL SCALE"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C03_Inggo_VFX_Review.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_Overview"],       "1: 3/4 OVERVIEW - ALL 7 VFX + PROPS + INGGO"),
        (bpy.data.objects["CAM_QA_2_UpdraftGustRing"], "2: UPDRAFT SWIRL + RECOIL GUST + GROUND RING"),
        (bpy.data.objects["CAM_QA_3_MarkScrapsSlip"], "3: TARGET MARK HALO + PAPER SCRAPS + SLIPSTREAM"),
        (bpy.data.objects["CAM_QA_4_TPS_KiteTail"],   "4: TPS BACK VIEW - KITE + BUNTOT TAIL SCALE"),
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
        build_inggo_vfx_review(render_qa_path=args.render_qa)
