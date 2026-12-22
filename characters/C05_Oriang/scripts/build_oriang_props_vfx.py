"""
C05_Oriang (Defender — Jackstone, Kadang-Kadang, Langit-Lupa)
Authentic Filipino Props & Natural Yard-Game VFX Review Builder
Blender 5.3.0 EEVEE / AgX — Natural Playful Filipino Magic, ZERO Sharp Polygons, ZERO AI Slop!

Builds 3 Watertight Authentic Filipino Hero Props (nonmanifold=0, flipped=0, loose=0, degen=0,
selfhit=0, ngons=0, clean UV0 [0..1]) + 5 Organic Zero-Sharp-Polygon VFX Meshes (loose=0,
degen=0, ngons=0, clean UV0 [0..1]) staged alongside C05_Oriang on sunlit Escolta concrete:

Hero Props (Watertight Manifold):
  1. SM_Prop_JackStar     (600-1400 tris, ~8.5cm span, origin (0,0,0)):
     Classic Filipino 6-pronged jackstone star — 3 orthogonal smooth cylindrical rods crossing at
     a softly blended cast-metal rounded core, terminating in smooth plump rounded knobby bulb tips
     (ZERO sharp spikes!). Shimmering warm brass-gold sheen (MAT_Prop_JackStar).
  2. SM_Prop_JackBall     (320-640 tris, ~6.8cm dia, origin (0,0,0)):
     Playful smooth bouncy Filipino jackstone rubber ball with warm coral-magenta & sunlit-gold
     marbled swirl (MAT_Prop_JackBall).
  3. SM_Prop_KadangShell  (1200-2400 tris, ~13.5cm dia x 6.8cm dome + ~14cm rope, origin (0,0,0) at rim center):
     Authentic Filipino Kadang-Kadang sa Bao halved coconut shell stilt — thick (~6mm) organic curved
     hollow hemispherical shell with dark fibrous coconut outer husk (MAT_Prop_BaoOuter), warm creamy-tan
     smooth sanded inner wall & rim (MAT_Prop_BaoInner), pierced center apex hole + knotted collar +
     braided 3-ply abaca hemp toe-rope loop extending ~14cm cleanly upward (MAT_Prop_AbacaRope).

Natural Yard-Game VFX Meshes:
  1. FX_Oriang_JackstoneField     (900-1600 tris, r=2.0m base -> 4.0m in Unity):
     24 scattered 3D knobby jackstone stars resting naturally on 3 legs across a soft hand-sketched
     lavender-gold street-chalk yard circle + gentle low golden dust mist veil (vertex-colored Col
     stars in metallic gold, amethyst-violet, warm coral & silver — ZERO jagged shards!).
  2. FX_Oriang_KadangClopEcho     (480-850 tris, r=1.45m):
     Two playful ghostly coconut-shell footprint silhouettes side-by-side + 3 concentric expanding
     warm amber-ochre & cream acoustic footstep sound-ripple chalk rings + soft rising step-dust puffs.
  3. FX_Oriang_LangitCloudPillar  (850-1500 tris, r=1.35m, h=2.35m):
     Authentic Langit-Lupa (Heaven & Earth) visual — concentric warm terracotta-gold ground earth ring
     (Lupa) + sculpted puffy sunlit golden-lavender Heaven cloud cushion (Langit) hovering at Z=0.55m
     + 4 silky rising sunlit lavender-gold wind ribbons curling upward (ZERO hard sci-fi cylinders!).
  4. FX_Oriang_JackSlowRing       (320-600 tris, r=0.68m):
     Playful underfoot slow-debuff ring — hand-drawn amethyst-gold chalk scuff ring + 4 small tumbling
     knobby jackstone stars orbiting cleanly around a slowed enemy's ankles.
  5. FX_Oriang_GroundPreviewRing  (240-440 tris, r=1.0m):
     Clean hand-drawn lavender-gold yard-game chalk placement ring with playful 4-petal jackstone
     center mark (for Jackstone Scatter 4m preview & Kadang-Kadang 25m echo target).

Blender 5.3 APIs explicitly targeted:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mat.surface_render_method = 'BLENDED'
  - Data API (bpy.data + bmesh) & evaluated Mesh Census (obj.evaluated_get(dg).to_mesh() + BVHTree)

Usage:
  # 1. Build, Run Full Mesh Census & Save Review .blend (sandbox-safe):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \
      --python build_oriang_props_vfx.py
  # 2. Render 2x2 EEVEE QA Contact Sheet from saved .blend (Metal GPU):
  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python-exit-code 1 \
      --python build_oriang_props_vfx.py -- --render-only --render-qa /path/to/oriang_vfx_qa.png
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
ORIANG_DIR = os.path.join(BASE_DIR, "final characters", "C05_Oriang")
ORIANG_BLEND = os.path.join(ORIANG_DIR, "C05_Oriang.blend")
ORIANG_TEX_DIR = os.path.join(ORIANG_DIR, "Textures")
OUT_BLEND = os.path.join(ORIANG_DIR, "C05_Oriang_VFX_Review.blend")

# Hero Prop 1: SM_Prop_JackStar Dimensions (Metres, origin (0,0,0) center)
JACKSTAR_HALF_SPAN  = 42.5 * MM    # 85.0mm (~8.5cm) tip-to-tip stylized span
JACKSTAR_CORE_R     = 11.4 * MM    # softly blended cast-brass rounded core radius
JACKSTAR_PORT_D     = 10.4 * MM    # axial distance of arm fillet port
JACKSTAR_PORT_R     = 7.1 * MM     # smooth flared arm root fillet radius
JACKSTAR_WAIST_R    = 5.0 * MM     # sleek cylindrical rod waist radius
JACKSTAR_BULB_R     = 9.3 * MM     # plump rounded knobby bulb equator radius (~18.6mm dia)

# Hero Prop 2: SM_Prop_JackBall Dimensions (Metres, origin (0,0,0) center)
JACKBALL_RADIUS     = 34.0 * MM    # 68.0mm (~6.8cm) bouncy stylized rubber ball diameter

# Hero Prop 3: SM_Prop_KadangShell Dimensions (Metres, origin (0,0,0) at shell rim center!)
BAO_RADIUS_OUT      = 67.5 * MM    # 135.0mm (~13.5cm) halved coconut outer diameter
BAO_HEIGHT          = 68.0 * MM    # 68.0mm (~6.8cm) hemispherical dome height above rim Z=0
BAO_WALL_THICK      = 6.0 * MM     # 6.0mm authentic thick coconut shell wall
BAO_HOLE_RX         = 11.8 * MM    # pierced oval/circular apex rope hole X half-axis
BAO_HOLE_RY         = 7.4 * MM     # pierced apex rope hole Y half-axis
ABACA_ROPE_HEIGHT   = 140.0 * MM   # ~14.0cm toe-rope loop extending cleanly upward above dome crown
ABACA_ROPE_RADIUS   = 3.65 * MM    # ~7.3mm dia chunky 3-ply braided abaca hemp rope
ABACA_LEG_X         = 5.3 * MM     # X offset of left/right rope legs through apex hole (zero self-hit!)

# VFX Dimension Baselines (Metres)
JACKFIELD_RADIUS    = 2.00         # base 2.0m radius (scales to 4.0m radius in Unity!)
KADANG_ECHO_RADIUS  = 1.45         # Kadang-Kadang clop echo footprint & acoustic ripples
LANGIT_RADIUS       = 1.35         # Langit-Lupa earth ring radius
LANGIT_HEIGHT       = 2.35         # Langit-Lupa rising sunlit wind ribbons height
LANGIT_CLOUD_Z      = 0.55         # hovering Heaven cloud cushion height
JACKSLOW_RADIUS     = 0.68         # underfoot slow debuff chalk ring + orbiting jacks
PREVIEW_RADIUS      = 1.00         # yard-game chalk placement reticle

# Oriang Signature Linear-RGB Palette (calibrated for Blender 5.3 AgX on sunlit Escolta concrete!)
# Harmonizes with Oriang's amethyst-trimmed patadyong skirt & sunlit Filipino yard-game warmth!
COL_AMETHYST_DEEP   = (0.195, 0.028, 0.460)  # deep royal amethyst-violet (strong sunlit contrast!)
COL_AMETHYST_MID    = (0.420, 0.085, 0.720)  # vivid warm amethyst-orchid
COL_LAVENDER_SOFT   = (0.680, 0.340, 0.920)  # sunlit warm lavender-lilac
COL_LAVENDER_MIST   = (0.860, 0.660, 0.980)  # luminous heavenly lavender highlight

COL_GOLD_BRASS      = (0.860, 0.540, 0.115)  # shimmering warm Filipino brass-gold metal
COL_GOLD_AMBER      = (0.940, 0.420, 0.025)  # rich sunlit golden-amber
COL_GOLD_CREAM      = (1.000, 0.810, 0.340)  # sunlit golden-cream cloud & dust highlight
COL_CHALK_CREAM     = (0.985, 0.945, 0.830)  # crisp powdery Filipino street-chalk (tisa) cream

COL_BAO_DARK        = (0.036, 0.015, 0.006)  # rich deep roasted coconut-husk espresso brown
COL_BAO_FIBER       = (0.115, 0.052, 0.018)  # warm fibrous coconut husk mid-brown
COL_BAO_INNER       = (0.640, 0.465, 0.255)  # warm creamy-tan smooth sanded inner coconut wall/rim
COL_ABACA_LIGHT     = (0.660, 0.505, 0.265)  # sunlit natural braided abaca hemp fiber
COL_ABACA_GROOVE    = (0.240, 0.150, 0.062)  # crisp braided abaca twist crevice shadow

COL_LUPA_TERRA      = (0.560, 0.140, 0.032)  # rich earthy Filipino Lupa terracotta
COL_AMBER_OCHRE     = (0.780, 0.330, 0.045)  # warm sunlit amber-ochre acoustic ripple
COL_DUST_WARM       = (0.860, 0.680, 0.420)  # natural sunlit courtyard step-dust puff

COL_BALL_CORAL      = (0.760, 0.032, 0.115)  # authentic sari-sari cherry-red / coral jackstone rubber
COL_BALL_GOLD       = (0.995, 0.720, 0.140)  # crisp sunlit golden-cream marble swirl in jackball
COL_JACK_SILVER     = (0.800, 0.825, 0.875)  # classic gleaming Filipino electroplated silver jackstone
COL_JACK_PINK       = (0.860, 0.145, 0.380)  # classic sari-sari painted rose-pink metallic jackstone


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


def add_chalk_arc_stroke(bm, uv_layer, col_layer, pts_2d, width=0.078, z=0.016,
                         wobble_amp=0.011, seed=1.0, mat_idx=0, vcol=(1, 1, 1, 1),
                         taper_ends=True):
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
        press = 0.88 + 0.16 * math.sin(i * 0.82 + seed * 4.3)
        end_taper = (0.46 + 0.54 * (math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.35)) if taper_ends else 1.0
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


def add_organic_cloud_puff(bm, uv_layer, col_layer, center, radii, rot_euler,
                           lobe_amp=0.14, seed=1.0, n_rad=6, n_rings=2,
                           mat_idx=0, vcol_bot=(1, 1, 1, 1), vcol_top=None):
    """
    Soft organic rounded billowing cloud puff or step-dust pillow (ZERO sharp spikes!).
    Supports smooth bottom-to-top vertex-color gradient (e.g. lavender underside -> sunlit gold top!).
    n_rad=6, n_rings=2 -> 24 tris; n_rad=8, n_rings=3 -> 48 tris.
    """
    if vcol_top is None:
        vcol_top = vcol_bot
    rm = rot_euler.to_matrix()
    rx, ry, rz = radii

    def displaced_pt(nx, ny, nz):
        ang = math.atan2(ny, nx)
        mod = 1.0 + lobe_amp * (
            0.60 * math.sin(ang * 3.0 + seed * 2.1 + nz * 2.2) +
            0.40 * math.cos(ang * 2.0 - seed * 1.6 + nz * 3.0)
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


def add_mini_knobby_jackstar(bm, uv_layer, col_layer, center, half_span, rot_mat,
                             vcol=(1, 1, 1, 1), mat_idx=0, n_sides=3):
    """
    Smooth plump 6-pronged mini jackstone star for VFX scatter & ankle orbit!
    Built from 3 orthogonal hourglass knobby dumbbells (slim waist -> plump bulbous equator
    -> obtuse rounded dome cap; apex angle ~114 deg -> ZERO sharp spikes!).
      - n_sides=3: 3 rods x (6 quads + 6 cap tris) = 54 tris per star!
      - n_sides=4: 3 rods x (8 quads + 8 cap tris) = 72 tris per star!
    """
    axes = [
        (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))),
        (Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))),
        (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))),
    ]
    r_waist = 0.145 * half_span
    r_bulb  = 0.295 * half_span
    d_bulb  = 0.74 * half_span
    d_tip   = 0.98 * half_span  # obtuse ~112 deg smooth rounded bulb dome!

    for ax, u_dir, v_dir in axes:
        ax_w = rot_mat @ ax
        u_w  = rot_mat @ u_dir
        v_w  = rot_mat @ v_dir

        vt_neg = bm.verts.new(center - ax_w * d_tip)
        vt_pos = bm.verts.new(center + ax_w * d_tip)

        # 3 cross-section rings: (-bulb, 0 waist, +bulb)
        ring_specs = [(-d_bulb, r_bulb, 0.20), (0.0, r_waist, 0.50), (d_bulb, r_bulb, 0.80)]
        rings = []
        for dist, rad, v_uv in ring_specs:
            ring = []
            for k in range(n_sides):
                th = (k / float(n_sides)) * 2.0 * math.pi + 0.35
                pt = center + ax_w * dist + (u_w * math.cos(th) + v_w * math.sin(th)) * rad
                ring.append(bm.verts.new(pt))
            rings.append((ring, v_uv))

        # Subtle shaded core darkening so bulbs pop brightly in sunlight
        vc_core = (vcol[0] * 0.78, vcol[1] * 0.78, vcol[2] * 0.78, 1.0)
        vc_bulb = vcol

        # Negative obtuse rounded dome cap
        r0, v0 = rings[0]
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            f = bm.faces.new((vt_neg, r0[kn], r0[k]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5 * (s0 + s1), 0.0), (s1, v0), (s0, v0)],
                             vcol=vc_bulb, smooth=True, mat_idx=mat_idx)

        # Two flared waist-to-bulb quad bands
        for ri in range(2):
            ra, va = rings[ri]
            rb, vb = rings[ri + 1]
            for k in range(n_sides):
                kn = (k + 1) % n_sides
                s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
                f = bm.faces.new((ra[k], ra[kn], rb[kn], rb[k]))
                _set_face_uv_col(f, uv_layer, col_layer,
                                 [(s0, va), (s1, va), (s1, vb), (s0, vb)],
                                 vcol=vc_core, smooth=True, mat_idx=mat_idx)

        # Positive obtuse rounded dome cap
        rl, vl = rings[-1]
        for k in range(n_sides):
            kn = (k + 1) % n_sides
            s0, s1 = k / float(n_sides), (k + 1) / float(n_sides)
            f = bm.faces.new((rl[k], rl[kn], vt_pos))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, vl), (s1, vl), (0.5 * (s0 + s1), 1.0)],
                             vcol=vc_bulb, smooth=True, mat_idx=mat_idx)


def add_filled_radial_disc(bm, uv_layer, col_layer, center_xy, r_out, z=0.012,
                           n_seg=24, n_rings=2, mat_idx=0, vcol=(1, 1, 1, 1)):
    """Seamless filled ground mist disc (ZERO center donut hole!) with radial UV0 [0..1]."""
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

    # Inner cap tris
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

    # Outer concentric quad bands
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
# HERO PROP 1: SM_Prop_JackStar (Classic Filipino 6-Pronged Brass Jackstone)
# ---------------------------------------------------------------------------
def build_jackstar_mesh(name="ME_SM_Prop_JackStar"):
    """
    Authentic Filipino 6-pronged metal jackstone star (~8.5cm stylized span, origin (0,0,0)):
      - Single 100% watertight manifold shell (ZERO booleans, ZERO self-intersection!).
      - Built from a 4x4-subdivided smooth rounded cube-hub (72 quads) with 6 clean 8-vertex
        circular fillet ports along +/-X, +/-Y, +/-Z, each extruding smoothly into a sleek waisted
        cylindrical rod terminating in a plump rounded knobby bulb tip (ZERO sharp spikes!).
      - Exact evaluated polycount: 72*2 + 6*(8*8*2 + 8) = 960 tris (budget 600-1400 tris).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Build shared 4x4 cube-surface grid (integer coords in {-2, -1, 0, +1, +2})
    #    Skip the 6 face centers (where one |c|==2 and the other two == 0) because those are open arm ports!
    hub_verts = {}
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            for iz in range(-2, 3):
                m = max(abs(ix), abs(iy), abs(iz))
                if m != 2:
                    continue
                cnt2 = int(abs(ix) == 2) + int(abs(iy) == 2) + int(abs(iz) == 2)
                if cnt2 == 1 and (abs(ix) + abs(iy) + abs(iz) == 2):
                    # Face center (e.g. (2, 0, 0)) -> inside arm port, omit!
                    continue
                if cnt2 == 1:
                    # 8-vertex circular arm port ring on one of the 6 faces!
                    coords = [ix, iy, iz]
                    ax_idx = next(i for i in range(3) if abs(coords[i]) == 2)
                    ax_sgn = 1.0 if coords[ax_idx] > 0 else -1.0
                    other = [i for i in range(3) if i != ax_idx]
                    ang = math.atan2(float(coords[other[1]]), float(coords[other[0]]))
                    pos = [0.0, 0.0, 0.0]
                    pos[ax_idx]   = ax_sgn * JACKSTAR_PORT_D
                    pos[other[0]] = math.cos(ang) * JACKSTAR_PORT_R
                    pos[other[1]] = math.sin(ang) * JACKSTAR_PORT_R
                    hub_verts[(ix, iy, iz)] = bm.verts.new(Vector(pos))
                else:
                    # Smoothly rounded cast-brass saddle core corners & edges!
                    p_raw = Vector((ix * 0.5, iy * 0.5, iz * 0.5))
                    # Blend pure sphere + gentle cube cushion so saddle fillets look organically cast
                    p_sph = p_raw.normalized() * JACKSTAR_CORE_R
                    hub_verts[(ix, iy, iz)] = bm.verts.new(p_sph)

    # 2. Stitch the 12 outer border fillet quads on each of the 6 faces (72 quads total)
    #    Define each face by (axis_idx, sign, u_axis_idx, v_axis_idx) with right-handed outward normal!
    face_specs = [
        (0,  1, 1, 2),  # +X: u=+Y, v=+Z  (u x v = +X)
        (0, -1, 2, 1),  # -X: u=+Z, v=+Y  (u x v = -X)
        (1,  1, 2, 0),  # +Y: u=+Z, v=+X  (u x v = +Y)
        (1, -1, 0, 2),  # -Y: u=+X, v=+Z  (u x v = -Y)
        (2,  1, 0, 1),  # +Z: u=+X, v=+Y  (u x v = +Z)
        (2, -1, 1, 0),  # -Z: u=+Y, v=+X  (u x v = -Z)
    ]

    def grid_key(ax_i, ax_s, u_i, v_i, iu, iv):
        c = [0, 0, 0]
        c[ax_i] = ax_s * 2
        c[u_i]  = iu
        c[v_i]  = iv
        return (c[0], c[1], c[2])

    # Hub UVs cleanly occupy V in [0.02..0.24], arms occupy V in [0.28..0.98]
    for f_idx, (ax_i, ax_s, u_i, v_i) in enumerate(face_specs):
        u_tile0 = 0.02 + (f_idx / 6.0) * 0.96
        u_tile1 = 0.02 + ((f_idx + 1) / 6.0) * 0.96
        for iu in range(-2, 2):
            for iv in range(-2, 2):
                if iu in (-1, 0) and iv in (-1, 0):
                    continue  # skip open 2x2 arm port!
                v00 = hub_verts[grid_key(ax_i, ax_s, u_i, v_i, iu,     iv    )]
                v10 = hub_verts[grid_key(ax_i, ax_s, u_i, v_i, iu + 1, iv    )]
                v11 = hub_verts[grid_key(ax_i, ax_s, u_i, v_i, iu + 1, iv + 1)]
                v01 = hub_verts[grid_key(ax_i, ax_s, u_i, v_i, iu,     iv + 1)]
                tu0 = lerp(u_tile0, u_tile1, (iu + 2) / 4.0)
                tu1 = lerp(u_tile0, u_tile1, (iu + 3) / 4.0)
                tv0 = lerp(0.02, 0.24, (iv + 2) / 4.0)
                tv1 = lerp(0.02, 0.24, (iv + 3) / 4.0)
                f = bm.faces.new((v00, v10, v11, v01))
                # Subtle warm recessed crevice shading at the cast core crossing
                _set_face_uv_col(f, uv_layer, col_layer,
                                 [(tu0, tv0), (tu1, tv0), (tu1, tv1), (tu0, tv1)],
                                 vcol=(0.82, 0.78, 0.72, 1.0), smooth=True, mat_idx=0)

    # 3. Extrude each of the 6 smooth orthogonal cylindrical rods + plump rounded knobby bulb tips!
    #    8-vertex CCW port order in (iu, iv) plane matching outward normal (u x v = +axis):
    port_uv_loop = [
        ( 1,  0), ( 1,  1), ( 0,  1), (-1,  1),
        (-1,  0), (-1, -1), ( 0, -1), ( 1, -1),
    ]
    # Arm profile stations: (distance_from_origin, radius, v_uv, vcol_scale)
    arm_stations = [
        (13.6 * MM, 5.55 * MM, 0.34, 0.88),  # smooth cast fillet taper into rod
        (19.2 * MM, 5.05 * MM, 0.44, 0.94),  # sleek cylindrical rod waist
        (24.0 * MM, 5.35 * MM, 0.54, 0.96),  # pre-bulb neck swell
        (27.8 * MM, 7.95 * MM, 0.64, 0.98),  # plump bulb lower hemisphere
        (32.8 * MM, 9.35 * MM, 0.74, 1.00),  # plump knobby bulb equator (18.7mm dia!)
        (37.6 * MM, 8.15 * MM, 0.84, 1.00),  # smooth rounded bulb upper dome
        (40.9 * MM, 4.75 * MM, 0.92, 1.00),  # soft rounded bulb crown ring
        (42.1 * MM, 1.95 * MM, 0.96, 1.00),  # ultra-smooth rounded crown fillet
    ]

    for f_idx, (ax_i, ax_s, u_i, v_i) in enumerate(face_specs):
        ax_vec = Vector((0.0, 0.0, 0.0)); ax_vec[ax_i] = float(ax_s)
        u_vec  = Vector((0.0, 0.0, 0.0)); u_vec[u_i]   = 1.0
        v_vec  = Vector((0.0, 0.0, 0.0)); v_vec[v_i]   = 1.0

        u_tile0 = 0.02 + (f_idx / 6.0) * 0.96
        u_tile1 = 0.02 + ((f_idx + 1) / 6.0) * 0.96

        ring0 = [hub_verts[grid_key(ax_i, ax_s, u_i, v_i, iu, iv)] for (iu, iv) in port_uv_loop]
        arm_rings = [(ring0, 0.28, 0.84)]

        for dist, rad, v_uv, c_sc in arm_stations:
            ring = []
            for k, (iu, iv) in enumerate(port_uv_loop):
                ang = math.atan2(float(iv), float(iu))
                pt = ax_vec * dist + (u_vec * math.cos(ang) + v_vec * math.sin(ang)) * rad
                ring.append(bm.verts.new(pt))
            arm_rings.append((ring, v_uv, c_sc))

        # Stitch 8 quad bands along the rod & plump bulb
        for ri in range(len(arm_rings) - 1):
            ra, va, ca = arm_rings[ri]
            rb, vb, cb = arm_rings[ri + 1]
            cm = 0.5 * (ca + cb)
            vc = (cm, cm * 0.99, cm * 0.96, 1.0)
            for k in range(8):
                kn = (k + 1) % 8
                s0 = lerp(u_tile0, u_tile1, k / 8.0)
                s1 = lerp(u_tile0, u_tile1, (k + 1) / 8.0)
                f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
                _set_face_uv_col(f, uv_layer, col_layer,
                                 [(s0, va), (s0, vb), (s1, vb), (s1, va)],
                                 vcol=vc, smooth=True, mat_idx=0)

        # Smooth rounded bulb pole cap at exact +/- 42.5mm -> 85.0mm (8.5cm) total span!
        v_pole = bm.verts.new(ax_vec * JACKSTAR_HALF_SPAN)
        rl, vl, _ = arm_rings[-1]
        for k in range(8):
            kn = (k + 1) % 8
            s0 = lerp(u_tile0, u_tile1, k / 8.0)
            s1 = lerp(u_tile0, u_tile1, (k + 1) / 8.0)
            f = bm.faces.new((rl[k], v_pole, rl[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(s0, vl), (0.5 * (s0 + s1), 0.99), (s1, vl)],
                             vcol=(1.0, 1.0, 1.0, 1.0), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# HERO PROP 2: SM_Prop_JackBall (Bouncy Filipino Marbled Rubber Jackstone Ball)
# ---------------------------------------------------------------------------
def build_jackball_mesh(name="ME_SM_Prop_JackBall"):
    """
    Playful smooth bouncy Filipino jackstone rubber ball (~6.8cm diameter, origin (0,0,0)):
      - 24 x 12 watertight smooth UV sphere (528 tris, budget 320-640 tris).
      - Subtle authentic molded equatorial seam nuance + baked warm coral-magenta & sunlit-gold
        marbled swirl vertex colors (Col) matching procedural MAT_Prop_JackBall!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    n_lon = 24
    n_lat = 11  # 11 interior latitude rings -> 10 quad bands (480 tris) + 2 caps (48 tris) = 528 tris!
    R = JACKBALL_RADIUS

    def swirl_vcol(p_unit):
        # Authentic sari-sari cherry-red / coral marbled bouncy rubber ball with crisp sunlit cream-gold swirls!
        x, y, z = p_unit.x, p_unit.y, p_unit.z
        w = math.sin(5.8 * (x * 0.78 + y * 0.62) + 2.6 * math.sin(4.2 * z + 1.9 * x) + 1.5 * math.cos(3.8 * y - 2.4 * z))
        t = smoothstep(0.08, 0.72, w)
        deep = smoothstep(-0.88, -0.15, w)
        base_r = lerp(COL_BALL_CORAL[0] * 0.56, COL_BALL_CORAL[0], deep)
        base_g = lerp(COL_BALL_CORAL[1] * 0.45, COL_BALL_CORAL[1], deep)
        base_b = lerp(COL_BALL_CORAL[2] * 0.55, COL_BALL_CORAL[2], deep)
        return (
            lerp(base_r, COL_BALL_GOLD[0], t),
            lerp(base_g, COL_BALL_GOLD[1], t),
            lerp(base_b, COL_BALL_GOLD[2], t),
            1.0,
        )

    v_bot = bm.verts.new(Vector((0.0, 0.0, -R)))
    v_top = bm.verts.new(Vector((0.0, 0.0,  R)))

    rings = []
    for ri in range(n_lat):
        v_uv = (ri + 1.0) / float(n_lat + 1)
        phi = lerp(-0.5 * math.pi, 0.5 * math.pi, v_uv)
        cp, sp = math.cos(phi), math.sin(phi)
        # Ultra-delicate authentic molded rubber equator band (0.12mm micro-puff right at equator)
        r_loc = R + (0.12 * MM if abs(phi) < 0.05 else 0.0)
        ring = []
        for k in range(n_lon):
            th = (k / float(n_lon)) * 2.0 * math.pi
            p_u = Vector((cp * math.cos(th), cp * math.sin(th), sp))
            ring.append((bm.verts.new(p_u * r_loc), p_u))
        rings.append((ring, v_uv))

    # Bottom cap
    r0, v0 = rings[0]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        p_mid = (Vector((0, 0, -1)) + r0[k][1] + r0[kn][1]).normalized()
        f = bm.faces.new((v_bot, r0[kn][0], r0[k][0]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=swirl_vcol(p_mid), smooth=True, mat_idx=0)

    # Quad bands
    for ri in range(len(rings) - 1):
        ra, va = rings[ri]
        rb, vb = rings[ri + 1]
        for k in range(n_lon):
            kn = (k + 1) % n_lon
            u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
            p_mid = (ra[k][1] + ra[kn][1] + rb[kn][1] + rb[k][1]).normalized()
            f = bm.faces.new((ra[k][0], ra[kn][0], rb[kn][0], rb[k][0]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=swirl_vcol(p_mid), smooth=True, mat_idx=0)

    # Top cap
    rl, vl = rings[-1]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        p_mid = (Vector((0, 0, 1)) + rl[k][1] + rl[kn][1]).normalized()
        f = bm.faces.new((rl[k][0], rl[kn][0], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=swirl_vcol(p_mid), smooth=True, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# HERO PROP 3: SM_Prop_KadangShell (Authentic Filipino Kadang-Kadang sa Bao!)
# ---------------------------------------------------------------------------
def _bao_organic_xy(r_base, th, z_norm):
    """Authentic slightly irregular oval/3-lobed Filipino coconut shell shape."""
    # Real coconuts have a subtle triangular 3-ridge cross-section & gentle ovality
    lobe = 1.0 + (0.024 * math.cos(3.0 * th + 0.4) + 0.014 * math.sin(2.0 * th - 0.6)) * (1.0 - 0.65 * z_norm)
    rx = r_base * 1.018 * lobe
    ry = r_base * 0.978 * lobe
    return rx * math.cos(th), ry * math.sin(th)


def _eval_abaca_loop_point(s):
    """
    Smooth closed continuous 3D path (s in [0, 1)) for the braided abaca hemp toe-rope loop:
      - Passes cleanly through pierced apex hole (x = +/-4.8mm at z = 62..68mm -> >3mm leg separation,
        >2.0mm wall clearance from BAO_HOLE_RX=10.6mm, BAO_HOLE_RY=6.4mm!).
      - Forms a sturdy rounded stopper anchor loop tucked cleanly inside the hollow coconut underside
        (z = 41..51mm, >=8mm clear below inner coconut dome!).
      - Rises cleanly ~14.0cm above the 68mm coconut dome crown (top apex at Z = +208mm!) as a wide,
        inviting curved toe-rope loop (span ~76mm wide) with subtle natural organic hemp drape!
    """
    # Map s in [0, 1) around 24 smooth periodic control points via Catmull-Rom cubic interpolation!
    # Ordered: top-center -> down right arch -> right hole pass -> underside anchor -> left hole pass -> up left arch
    ctrl = [
        (  0.0 * MM,   0.0 * MM, 208.0 * MM),  # 0  top toe-loop arch crown (+140mm above 68mm dome!)
        ( 16.5 * MM,   1.8 * MM, 203.0 * MM),  # 1  right top shoulder
        ( 31.0 * MM,   2.8 * MM, 189.0 * MM),  # 2  right upper arch
        ( 38.5 * MM,   2.4 * MM, 166.0 * MM),  # 3  right widest loop belly
        ( 35.5 * MM,   1.4 * MM, 138.0 * MM),  # 4  right mid taper
        ( 24.0 * MM,   0.5 * MM, 112.0 * MM),  # 5  right lower taper
        ( 10.6 * MM,   0.0 * MM,  90.0 * MM),  # 6  right smooth approach to knot collar
        (  5.3 * MM,   0.0 * MM,  76.5 * MM),  # 7  right vertical pass inside knot collar (Z=72mm!)
        (  5.3 * MM,   0.0 * MM,  64.0 * MM),  # 8  right cleanly centered in pierced apex hole!
        (  8.6 * MM,   0.4 * MM,  52.0 * MM),  # 9  right emerging into hollow coconut underside
        ( 13.4 * MM,   0.8 * MM,  44.5 * MM),  # 10 right gentle wide underside anchor curve (R_curv > 10mm!)
        (  9.4 * MM,   0.8 * MM,  36.8 * MM),  # 11 right underside stopper base
        (  0.0 * MM,   0.0 * MM,  34.2 * MM),  # 12 center underside anchor stopper bottom
        ( -9.4 * MM,  -0.8 * MM,  36.8 * MM),  # 13 left underside stopper base
        (-13.4 * MM,  -0.8 * MM,  44.5 * MM),  # 14 left gentle wide underside anchor curve
        ( -8.6 * MM,  -0.4 * MM,  52.0 * MM),  # 15 left emerging into hollow coconut underside
        ( -5.3 * MM,   0.0 * MM,  64.0 * MM),  # 16 left cleanly centered in pierced apex hole!
        ( -5.3 * MM,   0.0 * MM,  76.5 * MM),  # 17 left vertical pass inside knot collar
        (-10.6 * MM,   0.0 * MM,  90.0 * MM),  # 18 left smooth approach to knot collar
        (-24.0 * MM,  -0.5 * MM, 112.0 * MM),  # 19 left lower taper
        (-35.5 * MM,  -1.4 * MM, 138.0 * MM),  # 20 left mid taper
        (-38.5 * MM,  -2.4 * MM, 166.0 * MM),  # 21 left widest loop belly
        (-31.0 * MM,  -2.8 * MM, 189.0 * MM),  # 22 left upper arch
        (-16.5 * MM,  -1.8 * MM, 203.0 * MM),  # 23 left top shoulder
    ]
    n = len(ctrl)
    f = (s % 1.0) * n
    i1 = int(math.floor(f)) % n
    t = f - math.floor(f)
    p0 = Vector(ctrl[(i1 - 1) % n])
    p1 = Vector(ctrl[i1])
    p2 = Vector(ctrl[(i1 + 1) % n])
    p3 = Vector(ctrl[(i1 + 2) % n])

    # Centripetal/Uniform Catmull-Rom spline (C1 continuous closed curve!)
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1) +
        (-p0 + p2) * t +
        (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 +
        (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def build_kadang_shell_mesh(name="ME_SM_Prop_KadangShell"):
    """
    Authentic Filipino Kadang-Kadang sa Bao halved coconut shell stilt:
      - Origin (0, 0, 0) cleanly at shell rim center (hollow opens -Z, dome rises to +68mm,
        abaca rope rises +140mm above dome to +208mm) so Oriang holds/claps two shells naturally!
      - Component 1 (mat_idx=0 MAT_Prop_BaoOuter & mat_idx=1 MAT_Prop_BaoInner):
        Single watertight genus-1 hemispherical coconut dome (~135mm dia x 68mm tall, ~6mm thick)
        with organic 3-lobed fibrous shell contour, softly sanded rim lip, smooth concave inner wall,
        and a true pierced center rope hole at the crown!
      - Component 2 (mat_idx=2 MAT_Prop_AbacaRope):
        Continuous closed watertight 3-ply braided abaca hemp toe-rope loop passing cleanly through
        the pierced apex hole (with underside anchor bend + 14cm upper toe loop) PLUS a non-intersecting
        braided lashing knot collar hugging right above the coconut crown!
      - Total evaluated polycount: ~2,064 tris (budget 1200-2400 tris), 100% watertight 0/0/0!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # --- Component 1: Thick Halved Coconut Shell Dome with True Pierced Apex Hole ---
    n_rad = 24
    R_out = BAO_RADIUS_OUT
    H_out = BAO_HEIGHT
    T     = BAO_WALL_THICK
    R_in  = R_out - T       # 61.5mm
    H_in  = H_out - T       # 62.0mm

    # Closed loop of 18 cross-section stations from pierced hole outer bevel -> outer dome ->
    # smoothly sanded rim -> inner concave wall -> pierced hole inner bevel!
    # Each station: (kind, param, mat_idx_next, v_uv, vcol_scale)
    #   kind == 'HOLE': (rx, ry, z)
    #   kind == 'OUT' : phi_deg in [0..90] on outer ellipsoid (R_out, H_out)
    #   kind == 'RIM' : (r_mid, z_off) rounded sanded rim lip
    #   kind == 'IN'  : phi_deg in [0..90] on inner ellipsoid (R_in, H_in)
    shell_stations = [
        # Outer drilled apex hole bevel (starts at mat_idx=0 outer husk)
        ('HOLE', (BAO_HOLE_RX,        BAO_HOLE_RY,        H_out - 0.5 * MM), 0, 0.04, 0.72),
        ('HOLE', (BAO_HOLE_RX + 2.4 * MM, BAO_HOLE_RY + 2.0 * MM, H_out - 0.4 * MM), 0, 0.08, 0.85),
        # Outer fibrous dark brown coconut dome (high to rim)
        ('OUT',  74.0, 0, 0.14, 0.94),
        ('OUT',  60.0, 0, 0.21, 0.98),
        ('OUT',  45.0, 0, 0.28, 1.00),
        ('OUT',  30.0, 0, 0.35, 0.98),
        ('OUT',  16.0, 0, 0.42, 0.95),
        ('OUT',   4.0, 0, 0.47, 0.92),  # outer wall near rim -> switches to sanded creamy rim!
        # Smoothly rounded hand-sanded coconut rim (mat_idx=1 MAT_Prop_BaoInner!)
        ('RIM',  (R_out - 0.7 * MM,  0.4 * MM), 1, 0.50, 0.96),
        ('RIM',  (R_out - 3.0 * MM, -0.6 * MM), 1, 0.53, 1.00),  # rounded rim bottom lip right at Z~0!
        ('RIM',  (R_in  + 0.7 * MM,  0.5 * MM), 1, 0.56, 0.96),
        # Smooth warm creamy-tan concave inner coconut wall (rim up to apex hole)
        ('IN',    6.0, 1, 0.61, 0.94),
        ('IN',   20.0, 1, 0.68, 0.92),
        ('IN',   36.0, 1, 0.75, 0.88),
        ('IN',   52.0, 1, 0.82, 0.84),
        ('IN',   68.0, 1, 0.89, 0.78),
        # Inner drilled apex hole wall & bevel closing cleanly back to station 0!
        ('HOLE', (BAO_HOLE_RX + 1.8 * MM, BAO_HOLE_RY + 1.5 * MM, H_in - 0.4 * MM), 1, 0.94, 0.72),
        ('HOLE', (BAO_HOLE_RX,            BAO_HOLE_RY,            H_in + 0.4 * MM), 1, 0.98, 0.68),
    ]

    shell_rings = []
    for kind, param, m_idx, v_uv, c_sc in shell_stations:
        ring = []
        ring_ao = []
        for k in range(n_rad):
            th = (k / float(n_rad)) * 2.0 * math.pi
            # Organic subtle hand-sawn rim wobble (~1.0mm smooth wave around base)
            rim_wob = (0.95 * MM) * (0.6 * math.sin(2.0 * th + 0.5) + 0.4 * math.cos(3.0 * th - 0.8))
            local_ao = c_sc
            if kind == 'HOLE':
                hx, hy, hz = param
                x = hx * math.cos(th)
                y = hy * math.sin(th)
                z = hz
            elif kind == 'OUT':
                phi = math.radians(param)
                cp, sp = math.cos(phi), math.sin(phi)
                # Authentic Filipino coconut shell (bao) detail:
                # 1. Three subtle longitudinal endocarp carpellary seam ridges (0, 120, 240 deg)
                seam_ridge = 0.018 * (math.cos(3.0 * th + 0.4) ** 2) * cp
                # 2. Coarse longitudinal coir husk fiber striation micro-undulation
                husk_fiber = 0.016 * math.sin(9.0 * th + phi * 2.5) * cp + 0.009 * math.cos(15.0 * th - phi * 4.0) * cp
                # 3. Two iconic unpierced dark coconut-eye pores ("mata ng niyog") flanking the crown (phi ~ 60..76 deg)!
                eye_dimple = 0.0
                for eye_th in (math.radians(125.0), math.radians(235.0)):
                    dth = math.atan2(math.sin(th - eye_th), math.cos(th - eye_th))
                    dphi = phi - math.radians(67.0)
                    ed2 = (dth / 0.34) ** 2 + (dphi / 0.20) ** 2
                    if ed2 < 1.0:
                        w_eye = (1.0 - ed2) ** 1.5
                        eye_dimple = max(eye_dimple, w_eye)
                husk_scale = 1.0 + seam_ridge + husk_fiber - 0.038 * eye_dimple
                x, y = _bao_organic_xy(R_out * cp * husk_scale, th, sp)
                z = H_out * sp * (1.0 - 0.022 * eye_dimple) + rim_wob * (1.0 - sp)
                # Bake coarse coconut fiber contrast + dark germination-eye AO into vertex color Col!
                fiber_val = 0.88 + 0.14 * math.sin(9.0 * th + phi * 2.5) - 0.38 * eye_dimple
                local_ao = clamp(c_sc * fiber_val, 0.38, 1.0)
            elif kind == 'RIM':
                rr, zz = param
                x, y = _bao_organic_xy(rr, th, 0.0)
                z = zz + rim_wob
            else:  # 'IN'
                phi = math.radians(param)
                cp, sp = math.cos(phi), math.sin(phi)
                x, y = _bao_organic_xy(R_in * cp, th, sp)
                z = H_in * sp + rim_wob * (1.0 - sp)
            ring.append(bm.verts.new(Vector((x, y, z))))
            ring_ao.append(local_ao)
        shell_rings.append((ring, m_idx, v_uv, ring_ao))

    n_st = len(shell_rings)
    for ri in range(n_st):
        rn = (ri + 1) % n_st
        ra, ma, va, ao_a = shell_rings[ri]
        rb, mb, vb, ao_b = shell_rings[rn]
        vb_use = 1.0 if rn == 0 else vb
        # Transition cleanly from outer brown husk (0) to sanded creamy-tan rim/interior (1)
        mat_i = ma
        for k in range(n_rad):
            kn = (k + 1) % n_rad
            u0, u1 = k / float(n_rad), (k + 1) / float(n_rad)
            cm = 0.25 * (ao_a[k] + ao_a[kn] + ao_b[k] + ao_b[kn])
            vc = (cm, cm * 0.96, cm * 0.91, 1.0) if mat_i == 0 else (cm, cm, cm, 1.0)
            f = bm.faces.new((ra[k], rb[k], rb[kn], ra[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u0, vb_use), (u1, vb_use), (u1, va)],
                             vcol=vc, smooth=True, mat_idx=mat_i)

    # --- Component 2: Continuous Closed Braided 3-Ply Abaca Hemp Toe-Rope Loop (mat_idx = 2) ---
    n_path = 54
    n_prof = 9  # 9 verts around cross-section captures authentic 3-ply twisted abaca braid ridges!
    path_pts = [_eval_abaca_loop_point(i / float(n_path)) for i in range(n_path)]

    # Build rotation-minimizing (parallel-transport) frames around closed periodic rope loop
    # so the rope has ZERO twist flip anywhere along the curve!
    tangents = []
    for i in range(n_path):
        p_prev = path_pts[(i - 1) % n_path]
        p_next = path_pts[(i + 1) % n_path]
        tangents.append((p_next - p_prev).normalized())

    # Initial frame at top crown (tangent along +X -> side along +Y, norm along +Z)
    f_side = Vector((0.0, 1.0, 0.0))
    f_side = (f_side - tangents[0] * f_side.dot(tangents[0])).normalized()
    f_norm = tangents[0].cross(f_side).normalized()
    rope_frames = [(path_pts[0], f_side, f_norm)]
    for i in range(1, n_path):
        t_prev = tangents[i - 1]
        t_curr = tangents[i]
        rot_axis = t_prev.cross(t_curr)
        sin_a = rot_axis.length
        cos_a = clamp(t_prev.dot(t_curr), -1.0, 1.0)
        if sin_a > 1e-6:
            rot_m = Matrix.Rotation(math.atan2(sin_a, cos_a), 3, rot_axis.normalized())
            f_side = (rot_m @ f_side).normalized()
        # Re-orthogonalize cleanly
        f_side = (f_side - t_curr * f_side.dot(t_curr)).normalized()
        f_norm = t_curr.cross(f_side).normalized()
        rope_frames.append((path_pts[i], f_side, f_norm))

    # Measure holonomy mismatch around closed loop and distribute smooth twist compensation!
    t_last = tangents[-1]
    t_first = tangents[0]
    rot_axis = t_last.cross(t_first)
    f_side_back = rope_frames[-1][1].copy()
    if rot_axis.length > 1e-6:
        ang_c = math.atan2(rot_axis.length, clamp(t_last.dot(t_first), -1.0, 1.0))
        f_side_back = (Matrix.Rotation(ang_c, 3, rot_axis.normalized()) @ f_side_back).normalized()
    holonomy = math.atan2(f_side_back.dot(rope_frames[0][2]), f_side_back.dot(rope_frames[0][1]))

    # 3-ply twisted abaca hemp ridges: integer number of full 120-deg strand cycles (30 cycles -> seamless!)
    n_braid_turns = 10.0  # 10 full 360-deg turns = 30 braided ridges around the entire ~46cm rope!
    rope_rings = []
    for i, (pos, sd, nm) in enumerate(rope_frames):
        s = i / float(n_path)
        comp = -holonomy * s
        cc, sc_h = math.cos(comp), math.sin(comp)
        sd_c = sd * cc + nm * sc_h
        nm_c = -sd * sc_h + nm * cc

        # Authentic chunky underside stopper knot bulge + crisp 3-ply twisted abaca hemp ridges!
        under_bulge = 1.0 + 0.10 * smoothstep(46.0 * MM, 35.0 * MM, pos.z)
        ring = []
        for k in range(n_prof):
            th = (k / float(n_prof)) * 2.0 * math.pi
            # Authentic 3-ply helical abaca rope twist profile!
            ply_phase = 3.0 * th + (2.0 * math.pi * n_braid_turns * s)
            ridge = 1.0 + 0.23 * math.cos(ply_phase)
            rr = ABACA_ROPE_RADIUS * under_bulge * ridge
            pt = pos + (sd_c * math.cos(th) + nm_c * math.sin(th)) * rr
            ring.append((bm.verts.new(pt), 0.5 + 0.5 * math.cos(ply_phase)))
        rope_rings.append((ring, s))

    for i in range(n_path):
        inext = (i + 1) % n_path
        ra, sa = rope_rings[i]
        rb, sb = rope_rings[inext]
        sb_use = 1.0 if inext == 0 else sb
        for k in range(n_prof):
            kn = (k + 1) % n_prof
            v0, v1 = k / float(n_prof), (k + 1) / float(n_prof)
            # Bake braided groove AO directly into vertex color Col so abaca strands read crisply!
            crest = 0.25 * (ra[k][1] + ra[kn][1] + rb[kn][1] + rb[k][1])
            vc = (
                lerp(COL_ABACA_GROOVE[0], COL_ABACA_LIGHT[0], crest),
                lerp(COL_ABACA_GROOVE[1], COL_ABACA_LIGHT[1], crest),
                lerp(COL_ABACA_GROOVE[2], COL_ABACA_LIGHT[2], crest),
                1.0,
            )
            f = bm.faces.new((ra[k][0], rb[k][0], rb[kn][0], ra[kn][0]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(sa, v0), (sb_use, v0), (sb_use, v1), (sa, v1)],
                             vcol=vc, smooth=True, mat_idx=2)

    # --- Component 3: Non-Intersecting Snug Braided Abaca Knot Collar Right Above Coconut Crown (mat_idx = 2) ---
    # Sits snugly at Z = +72.0mm (clear above dome at r=15.4mm where dome Z=66.2mm, AND clear of both rope legs!)
    n_col_u = 16
    n_col_v = 8
    col_rx = 15.4 * MM
    col_ry = 9.8 * MM
    col_z0 = 72.0 * MM
    col_tr = 3.25 * MM

    col_rings = []
    for i in range(n_col_u):
        a = (i / float(n_col_u)) * 2.0 * math.pi
        ca, sa = math.cos(a), math.sin(a)
        c_pt = Vector((col_rx * ca, col_ry * sa, col_z0))
        # Outward radial direction in XY plane perpendicular to ellipse tangent
        tang = Vector((-col_rx * sa, col_ry * ca, 0.0)).normalized()
        rad_out = Vector((tang.y, -tang.x, 0.0)).normalized()
        up_v = Vector((0.0, 0.0, 1.0))
        ring = []
        for j in range(n_col_v):
            b = (j / float(n_col_v)) * 2.0 * math.pi
            # Subtle helical lashing wrap groove
            ridge = 1.0 + 0.12 * math.cos(2.0 * b + 3.0 * a)
            rr = col_tr * ridge
            pt = c_pt + (rad_out * math.cos(b) + up_v * math.sin(b)) * rr
            ring.append((bm.verts.new(pt), 0.5 + 0.5 * math.cos(2.0 * b + 3.0 * a)))
        col_rings.append(ring)

    for i in range(n_col_u):
        inext = (i + 1) % n_col_u
        u0, u1 = i / float(n_col_u), (i + 1) / float(n_col_u)
        ra, rb = col_rings[i], col_rings[inext]
        for j in range(n_col_v):
            jn = (j + 1) % n_col_v
            v0, v1 = j / float(n_col_v), (j + 1) / float(n_col_v)
            crest = 0.25 * (ra[j][1] + ra[jn][1] + rb[jn][1] + rb[j][1])
            vc = (
                lerp(COL_ABACA_GROOVE[0], COL_ABACA_LIGHT[0], crest),
                lerp(COL_ABACA_GROOVE[1], COL_ABACA_LIGHT[1], crest),
                lerp(COL_ABACA_GROOVE[2], COL_ABACA_LIGHT[2], crest),
                1.0,
            )
            f = bm.faces.new((ra[j][0], rb[j][0], rb[jn][0], ra[jn][0]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
                             vcol=vc, smooth=True, mat_idx=2)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 1: FX_Oriang_JackstoneField (900-1600 tris, radius 2.0m -> scales to 4.0m!)
# ---------------------------------------------------------------------------
def build_jackstone_field_mesh(name="ME_FX_Oriang_JackstoneField"):
    """
    AAA Balanced-Clarity Filipino Jackstone Field (60%+ clean negative space in center concrete!):
      - mat_idx 0: 14 artfully clustered 4-sided knobby 3D jackstones (gleaming Filipino silver,
        brass gold, painted cherry-pink & Oriang amethyst) resting stably on 3 legs around the mid
        & outer field, leaving breathable negative space for enemy silhouettes & 8 live dynamic
        tumbling/bouncing SM_Prop_JackStar pieces spawned in Unity on impact!
      - mat_idx 1: Slim, crisp hand-sketched amethyst-violet outer street-chalk yard circle
      - mat_idx 2: Whisper-light perimeter golden dust mist veil (hollow center for clean reads!)
      - mat_idx 3: 4 delicate inner golden-cream chalk corner accents
      - Exact evaluated polycount: 14*72 (1008) + 88 + 32 + 72 = 1,200 tris (budget 900-1600 tris!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. 14 Artfully Scattered 3D Knobby Jackstone Stars (authentic Filipino silver/gold/pink/amethyst!)
    #    Natural tripod resting orientation: align (1,1,1)/sqrt(3) with +Z so 3 prongs rest stably on concrete!
    tripod_rot = (Euler((0.0, math.atan(1.0 / math.sqrt(2.0)), 0.0), 'XYZ').to_matrix() @
                  Euler((math.radians(45.0), 0.0, 0.0), 'XYZ').to_matrix())

    star_palette = [
        (*COL_JACK_SILVER,  1.0),  # classic Filipino electroplated chrome-silver star
        (*COL_GOLD_BRASS,   1.0),  # warm burnished Filipino brass-gold star
        (*COL_JACK_PINK,    1.0),  # classic sari-sari painted rose-pink metallic star
        (*COL_AMETHYST_MID, 1.0),  # Oriang royal amethyst-violet signature star
    ]
    # Biased toward mid-field & perimeter clusters (r = 0.68..1.80m) so center concrete stays 60%+ clear!
    golden_ang = 2.39996323
    for idx in range(14):
        frac = (idx + 0.45) / 14.0
        rad = 0.68 + 1.12 * math.sqrt(frac)
        ang = idx * golden_ang + 0.28 * math.sin(idx * 2.1)
        x = math.cos(ang) * rad + 0.05 * math.sin(idx * 3.1)
        y = math.sin(ang) * rad + 0.05 * math.cos(idx * 2.7)

        h_span = 0.096 + 0.020 * (0.5 + 0.5 * math.sin(idx * 2.3 + 0.7))
        z_rest = h_span * 0.62

        yaw = idx * 1.47 + 0.4
        wob_x = math.radians(6.5 * math.sin(idx * 2.9))
        wob_y = math.radians(6.5 * math.cos(idx * 2.1))
        rot_m = Euler((wob_x, wob_y, yaw), 'XYZ').to_matrix() @ tripod_rot

        vc = star_palette[idx % len(star_palette)]
        add_mini_knobby_jackstar(
            bm, uv_layer, col_layer,
            center=Vector((x, y, z_rest)), half_span=h_span, rot_mat=rot_m,
            vcol=vc, mat_idx=0, n_sides=4,
        )

    # 2. Slim, Crisp Hand-Sketched Amethyst Street-Chalk Yard Circle (r = 1.96m, breathable gaps!)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) + 0.05
        a1 = (q_idx + 1) * (0.5 * math.pi) - 0.07
        n_s = 12
        pts = []
        for i in range(n_s):
            t = i / float(n_s - 1)
            th = lerp(a0, a1, t)
            rr = 1.96 + 0.022 * math.sin(th * 3.0 + q_idx)
            pts.append((math.cos(th) * rr, math.sin(th) * rr))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.135, z=0.017 + q_idx * 0.0006,
            wobble_amp=0.014, seed=1.3 + q_idx * 2.1, mat_idx=1,
            vcol=(1.0, 1.0, 1.0, 1.0), taper_ends=True,
        )

    #    4 delicate sunlit-gold inner chalk corner accents (r = 1.54m -> keeps center 60%+ open concrete!)
    for d_idx in range(4):
        a0 = d_idx * (0.5 * math.pi) + 0.46
        a1 = a0 + 0.62
        n_s = 5
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.54,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.54) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.078, z=0.019,
            wobble_amp=0.009, seed=7.2 + d_idx * 1.7, mat_idx=3,
            vcol=(1.0, 0.96, 0.90, 1.0), taper_ends=True,
        )

    # 3. Whisper-Light Sunlit Perimeter Dust Mist Veil (hollow center via shader -> ZERO concrete mud!)
    add_filled_radial_disc(bm, uv_layer, col_layer, (0.0, 0.0), 1.98, z=0.012, n_seg=24, n_rings=2, mat_idx=2)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 2: FX_Oriang_KadangClopEcho (480-850 tris, radius 1.45m)
# ---------------------------------------------------------------------------
def build_kadang_clop_echo_mesh(name="ME_FX_Oriang_KadangClopEcho"):
    """
    AAA Clean Kadang-Kadang Coconut-Stilt Acoustic Footprint Echo ("TOK-TOK!"):
      - mat_idx 0: Two crisp flat ground coconut-rim footprint stamps + center abaca-hole imprint dots
        (ZERO raised static domes so Unity's 2 live animated rocking SM_Prop_KadangShell ghosts never
        overlap or double-up!).
      - mat_idx 1: Clean outer warm amber-ochre acoustic sound-ripple chalk ring (r=1.38m)
      - mat_idx 2: Crisp creamy-chalk inner rhythmic acoustic pulse ring (r=0.74m) + 4 echo brackets
      - mat_idx 3: 6 low-profile directional heel-kick sunlit courtyard dust puffs
      - Exact evaluated polycount: 84 + 72 + 88 + 288 = 532 tris (budget 480-850 tris!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Two Crisp Flat Ground Coconut-Rim Footprint Stamps (natural mid-stride stagger!)
    footprint_specs = [
        ((-0.24, -0.07), math.radians(10.0)),   # Left bao step stamp
        (( 0.24,  0.11), math.radians(-8.0)),   # Right bao step stamp
    ]
    for (fx, fy), f_yaw in footprint_specs:
        # 1a. Crisp coconut-rim footprint stamp ring on concrete (r=0.10..0.185m, 16 quads = 32 tris)
        n_fp = 16
        c_yaw, s_yaw = math.cos(f_yaw), math.sin(f_yaw)
        r_in_f, r_out_f = 0.098, 0.182
        v_in, v_out = [], []
        for k in range(n_fp):
            th = (k / float(n_fp)) * 2.0 * math.pi
            lx = math.cos(th) * 1.03
            ly = math.sin(th) * 0.96
            rx_w = lx * c_yaw - ly * s_yaw
            ry_w = lx * s_yaw + ly * c_yaw
            v_in.append(bm.verts.new(Vector((fx + rx_w * r_in_f,  fy + ry_w * r_in_f,  0.017))))
            v_out.append(bm.verts.new(Vector((fx + rx_w * r_out_f, fy + ry_w * r_out_f, 0.017))))
        for k in range(n_fp):
            kn = (k + 1) % n_fp
            u0, u1 = k / float(n_fp), (k + 1) / float(n_fp)
            f = bm.faces.new((v_in[k], v_out[k], v_out[kn], v_in[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, 0.14), (u0, 0.44), (u1, 0.44), (u1, 0.14)],
                             vcol=(1.0, 0.84, 0.56, 1.0), smooth=True, mat_idx=0)

        # 1b. Subtle center abaca-knot shadow imprint dot right on concrete (10 tris, Z=0.018m)
        n_dot = 10
        vc_d = bm.verts.new(Vector((fx, fy, 0.018)))
        rd = [bm.verts.new(Vector((fx + math.cos((k / float(n_dot)) * 2.0 * math.pi) * 0.042,
                                   fy + math.sin((k / float(n_dot)) * 2.0 * math.pi) * 0.042,
                                   0.018))) for k in range(n_dot)]
        for k in range(n_dot):
            kn = (k + 1) % n_dot
            u0, u1 = k / float(n_dot), (k + 1) / float(n_dot)
            f = bm.faces.new((vc_d, rd[k], rd[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5, 0.96), (u0, 0.88), (u1, 0.88)],
                             vcol=(1.0, 0.92, 0.72, 1.0), smooth=True, mat_idx=0)

    # 2. Clean 2-Ring Rhythmic Acoustic Sound-Ripple Chalk Arcs (high negative space -> ZERO bullseye noise!)
    ripple_configs = [
        # (radius, n_arcs, arc_span, segs_per_arc, width, z, mat_idx, phase, seed)
        (0.74, 3, 1.48, 9,  0.078, 0.016, 2, 0.25, 1.2),  # Inner creamy acoustic pulse ring
        (1.38, 4, 1.18, 10, 0.102, 0.018, 1, 0.18, 6.4),  # Outer warm amber-ochre sound-wave chalk ring
    ]
    for r_rip, n_arcs, span, n_s, w_r, z_r, m_i, phase, sd in ripple_configs:
        step = (2.0 * math.pi) / float(n_arcs)
        for a_idx in range(n_arcs):
            a0 = phase + a_idx * step
            a1 = a0 + span
            pts = []
            for i in range(n_s):
                t = i / float(n_s - 1)
                th = lerp(a0, a1, t)
                rr = r_rip + 0.016 * math.sin(th * 4.0 + sd)
                pts.append((math.cos(th) * rr, math.sin(th) * rr))
            add_chalk_arc_stroke(
                bm, uv_layer, col_layer, pts,
                width=w_r, z=z_r, wobble_amp=0.011, seed=sd + a_idx * 1.9,
                mat_idx=m_i, vcol=(1, 1, 1, 1), taper_ends=True,
            )

    # 4 Crisp Acoustic "TOK!" Sound-Bracket Echo Ticks between inner & outer rings (4 x 5 quads = 40 tris)
    for t_idx in range(4):
        th_c = math.radians(38.0 + t_idx * 90.0)
        pts = [(math.cos(th_c + lerp(-0.16, 0.16, i / 5.0)) * 1.06,
                math.sin(th_c + lerp(-0.16, 0.16, i / 5.0)) * 1.06) for i in range(6)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.062, z=0.020, wobble_amp=0.007, seed=11.0 + t_idx,
            mat_idx=2, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    # 3. 6 Sleek Low-Profile Heel-Kick Sunlit Courtyard Dust Wisps (tucked softly behind each bao heel!)
    dust_specs = [
        # (x, y, z, rx, ry, rz, yaw_deg, seed)
        (-0.44, -0.22, 0.08, 0.14, 0.11, 0.065,  22.0, 1.1),
        (-0.32, -0.32, 0.14, 0.12, 0.10, 0.070, -35.0, 2.3),
        (-0.46,  0.04, 0.11, 0.12, 0.10, 0.060,  80.0, 4.7),
        ( 0.44,  0.22, 0.08, 0.14, 0.11, 0.065, -18.0, 5.9),
        ( 0.32,  0.34, 0.14, 0.12, 0.10, 0.070,  64.0, 7.1),
        ( 0.46, -0.04, 0.11, 0.12, 0.10, 0.060, 112.0, 9.5),
    ]
    for x, y, z, rx, ry, rz, yaw_d, sd in dust_specs:
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((x, y, z)), radii=(rx, ry, rz),
            rot_euler=Euler((0.06, -0.06, math.radians(yaw_d)), 'XYZ'),
            lobe_amp=0.14, seed=sd, n_rad=8, n_rings=3, mat_idx=3,
            vcol_bot=(*COL_AMBER_OCHRE, 1.0),
            vcol_top=(*COL_CHALK_CREAM, 1.0),
        )

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 3: FX_Oriang_LangitCloudPillar (850-1500 tris, r=1.35m, h=2.35m)
# ---------------------------------------------------------------------------
def build_langit_cloud_pillar_mesh(name="ME_FX_Oriang_LangitCloudPillar"):
    """
    AAA Cohesive Filipino Langit-Lupa (Heaven & Earth) Revive Pillar:
      - mat_idx 0: Sleek single warm terracotta-gold ground earth anticipation ring (Lupa, r=1.32m)
        + 4 delicate cardinal sun-ray ticks (65%+ clean negative space!).
      - mat_idx 1: Unified sculpted stylized cumulus Heaven cloud cushion (Langit, hovering at Z=0.50m!)
        built as ONE continuous scalloped cumulus halo pillow + broad buoyant center bed + 3 wispy
        floating outer cloudlets — ZERO popcorn-sphere lumps or harsh polygon seams!
      - mat_idx 2: 1 silky rising sunlit lavender calligraphic breeze ribbon (Z=0.22m -> 2.35m)
      - mat_idx 3: 2 silky rising sunlit golden-cream calligraphic breeze ribbons (Z=0.26m -> 2.22m)
      - Exact evaluated polycount: 96 + 948 + 240 = 1,284 tris (budget 850-1500 tris!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Clean Warm Terracotta-Gold Ground Earth Anticipation Ring (LUPA — Z=0.016..0.019m, r=1.32m)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) + 0.06
        a1 = (q_idx + 1) * (0.5 * math.pi) - 0.06
        n_s = 10
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 1.32,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 1.32) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.118, z=0.016 + q_idx * 0.0005,
            wobble_amp=0.012, seed=2.2 + q_idx * 1.8, mat_idx=0,
            vcol=(1.0, 1.0, 1.0, 1.0), taper_ends=True,
        )

    #    4 delicate Filipino cardinal sun-earth compass ticks (4 x 3 quads = 24 tris -> zero clutter!)
    for d_idx in range(4):
        th = d_idx * (0.5 * math.pi) + 0.785
        pts = [(math.cos(th) * lerp(1.06, 1.24, i / 3.0),
                math.sin(th) * lerp(1.06, 1.24, i / 3.0)) for i in range(4)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.058, z=0.019, wobble_amp=0.004, seed=9.1 + d_idx,
            mat_idx=0, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    # 2. Unified Sculpted Stylized Cumulus Heaven Cloud Cushion (LANGIT — ZERO donut hole, ZERO detached ears!)
    #    Built as ONE continuous smooth sculpted cumulus pillow (n_lon=36 x n_lat=11 -> 792 tris!)
    #    with a softly flattened lavender-tinted cloud base, 6 organically scalloped perimeter billows,
    #    and lush continuously blended sunlit golden-cream cumulus mounds across the top!
    n_lon = 36
    n_lat = 11  # 11 interior latitude rings -> 10 quad bands (720 tris) + 2 caps (72 tris) = 792 tris!

    # 6 soft continuous cumulus dome bumps merged directly into the single surface (ZERO hard intersection seams!)
    cumulus_mounds = [
        # (cx, cy, radius, height)
        ( 0.00,  0.00, 0.56, 0.145),  # lush central buoyant sunlit cloud crown
        ( 0.50,  0.14, 0.44, 0.140),
        (-0.48,  0.22, 0.46, 0.135),
        ( 0.24, -0.48, 0.44, 0.128),
        (-0.26, -0.44, 0.45, 0.132),
        ( 0.02,  0.50, 0.42, 0.125),
    ]

    def eval_cumulus_pt(phi_norm, th):
        """
        Map (phi_norm in [-1..+1], th in [0..2pi]) onto a cohesive flat-bottomed stylized cumulus cloud cushion!
        phi_norm = -1: bottom center; 0: billowing outer cloud equator; +1: top center.
        """
        phi = phi_norm * (0.5 * math.pi)
        cp = math.cos(phi)
        sp = math.sin(phi)

        # Organic 6-lobe scalloped outer cloud silhouette (smoothly fades to 0 at poles!)
        scallop = 1.0 + (
            0.135 * math.sin(6.0 * th + 0.35)
            + 0.075 * math.cos(3.0 * th - 0.85)
            + 0.045 * math.sin(5.0 * th + 1.40)
        ) * (cp ** 0.75)

        r_horiz = 0.94 * cp * scallop
        x = math.cos(th) * r_horiz
        y = math.sin(th) * r_horiz

        if sp >= 0.0:
            # Upper sunlit billowing cumulus canopy: soft smooth dome + 6 merged Gaussian-like cumulus billows!
            z_base = 0.135 * (sp ** 0.72)
            mound_h = 0.0
            for mx, my, mr, mh in cumulus_mounds:
                d2 = ((x - mx) ** 2 + (y - my) ** 2) / (mr * mr)
                if d2 < 1.0:
                    w = (1.0 - d2)
                    mound_h = max(mound_h, mh * w * w)
            z = LANGIT_CLOUD_Z - 0.04 + z_base + mound_h * (0.35 + 0.65 * (sp ** 0.45))
        else:
            # Classic Ghibli/Pixar flat softly rounded cumulus shadow belly!
            z = LANGIT_CLOUD_Z - 0.04 + 0.105 * (sp * (0.72 + 0.28 * abs(sp)))

        top_t = clamp((z - (LANGIT_CLOUD_Z - 0.14)) / 0.36, 0.0, 1.0)
        return Vector((x, y, z)), top_t

    vcol_cloud_bot = (
        lerp(COL_AMETHYST_DEEP[0], COL_AMETHYST_MID[0], 0.70),
        lerp(COL_AMETHYST_DEEP[1], COL_AMETHYST_MID[1], 0.70),
        lerp(COL_AMETHYST_DEEP[2], COL_AMETHYST_MID[2], 0.70),
        1.0,
    )
    vcol_cloud_top = (
        lerp(COL_GOLD_CREAM[0], COL_CHALK_CREAM[0], 0.56),
        lerp(COL_GOLD_CREAM[1], COL_CHALK_CREAM[1], 0.56),
        lerp(COL_GOLD_CREAM[2], COL_CHALK_CREAM[2], 0.56),
        1.0,
    )

    p_bot, t_bot = eval_cumulus_pt(-1.0, 0.0)
    p_top, t_top = eval_cumulus_pt( 1.0, 0.0)
    v_bot = bm.verts.new(p_bot)
    v_top = bm.verts.new(p_top)

    lat_rings = []
    for ri in range(n_lat):
        v_uv = (ri + 1.0) / float(n_lat + 1)
        phi_n = lerp(-1.0, 1.0, v_uv)
        ring = []
        for k in range(n_lon):
            th = (k / float(n_lon)) * 2.0 * math.pi
            pt, tt = eval_cumulus_pt(phi_n, th)
            ring.append((bm.verts.new(pt), tt))
        lat_rings.append((ring, v_uv))

    # Bottom cap (outward normal pointing -Z)
    r0, v0 = lat_rings[0]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        tt = (t_bot + r0[k][1] + r0[kn][1]) / 3.0
        vc = tuple(lerp(vcol_cloud_bot[c], vcol_cloud_top[c], tt) for c in range(4))
        f = bm.faces.new((v_bot, r0[kn][0], r0[k][0]))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(0.5 * (u0 + u1), 0.0), (u1, v0), (u0, v0)],
                         vcol=vc, smooth=True, mat_idx=1)

    # Quad bands
    for ri in range(len(lat_rings) - 1):
        ra, va = lat_rings[ri]
        rb, vb = lat_rings[ri + 1]
        for k in range(n_lon):
            kn = (k + 1) % n_lon
            u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
            tt = 0.25 * (ra[k][1] + ra[kn][1] + rb[kn][1] + rb[k][1])
            vc = tuple(lerp(vcol_cloud_bot[c], vcol_cloud_top[c], tt) for c in range(4))
            f = bm.faces.new((ra[k][0], ra[kn][0], rb[kn][0], rb[k][0]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(u0, va), (u1, va), (u1, vb), (u0, vb)],
                             vcol=vc, smooth=True, mat_idx=1)

    # Top cap (outward normal pointing +Z)
    rl, vl = lat_rings[-1]
    for k in range(n_lon):
        kn = (k + 1) % n_lon
        u0, u1 = k / float(n_lon), (k + 1) / float(n_lon)
        tt = (t_top + rl[k][1] + rl[kn][1]) / 3.0
        vc = tuple(lerp(vcol_cloud_bot[c], vcol_cloud_top[c], tt) for c in range(4))
        f = bm.faces.new((rl[k][0], rl[kn][0], v_top))
        _set_face_uv_col(f, uv_layer, col_layer,
                         [(u0, vl), (u1, vl), (0.5 * (u0 + u1), 1.0)],
                         vcol=vc, smooth=True, mat_idx=1)

    #    2b. 3 Soft Nested Upper-Shoulder Cumulus Crest Puffs (deeply nestled into the silhouette -> 144 tris!)
    for i in range(3):
        th = (i / 3.0) * 2.0 * math.pi + 0.45
        r_c = 0.44 + 0.05 * math.sin(i * 2.3)
        z_c = LANGIT_CLOUD_Z + 0.14 + 0.025 * math.cos(i * 1.7)
        add_organic_cloud_puff(
            bm, uv_layer, col_layer,
            center=Vector((math.cos(th) * r_c, math.sin(th) * r_c, z_c)),
            radii=(0.32, 0.27, 0.145),
            rot_euler=Euler((0.05, -0.04, th + 0.4), 'XYZ'),
            lobe_amp=0.09, seed=17.0 + i * 3.1, n_rad=8, n_rings=3, mat_idx=1,
            vcol_bot=(*COL_LAVENDER_SOFT, 1.0),
            vcol_top=vcol_cloud_top,
        )

    # 3. 3 Graceful Calligraphic Rising Breeze Ribbons (2 golden-cream + 1 luminous lavender -> 65%+ open view!)
    #    3 ribbons x 20 segments x 4 tris = 240 tris! Total = 96 + 948 + 240 = 1,284 tris!
    n_rib_pts = 21
    ribbon_specs = [
        # (base_ang, is_gold, z_bot, z_top, turns, r_wide)
        (0.35,             True,  0.24, LANGIT_HEIGHT - 0.12, 0.88, 1.18),
        (0.35 + 2.094,     False, 0.20, LANGIT_HEIGHT,        0.96, 1.10),
        (0.35 + 4.188,     True,  0.28, LANGIT_HEIGHT - 0.24, 0.82, 1.22),
    ]
    for r_idx, (base_ang, is_gold, z_bot, z_top, turns, r_wide) in enumerate(ribbon_specs):
        m_i = 3 if is_gold else 2
        pts = []
        widths = []
        cups = []
        for i in range(n_rib_pts):
            u = i / float(n_rib_pts - 1)
            th = base_ang + u * turns * 2.0 * math.pi
            # Wide airy breeze sweep framing the ally cleanly WITHOUT caging their silhouette!
            r_curve = (
                r_wide * ((1.0 - u) ** 1.15)
                + 0.94 * (u ** 0.72) * (1.0 - 0.18 * u)
                + 0.07 * math.sin(u * math.pi * 2.0 + r_idx)
            )
            zz = lerp(z_bot, z_top, u ** 0.94) + 0.03 * math.sin(u * math.pi * 2.5)
            pts.append(Vector((math.cos(th) * r_curve, math.sin(th) * r_curve, zz)))
            # Sleek calligraphic taper (thinner & cleaner than V1!)
            env = math.sin(clamp(u, 0.02, 0.98) * math.pi) ** 0.62
            widths.append(0.038 + 0.132 * env)
            cups.append(0.022 * env)

        frames = compute_frames_from_pts(
            pts, ref_up=Vector((0.0, 0.0, 1.0)),
            roll_rad_fn=lambda u, ri=r_idx: math.radians(28.0 + 24.0 * math.sin(u * math.pi * 1.4 + ri)),
        )
        add_cupped_ribbon(bm, uv_layer, col_layer, frames, widths, cups, vcol=(1, 1, 1, 1), mat_idx=m_i)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 4: FX_Oriang_JackSlowRing (320-600 tris, radius 0.68m)
# ---------------------------------------------------------------------------
def build_jack_slow_ring_mesh(name="ME_FX_Oriang_JackSlowRing"):
    """
    Playful underfoot slow-debuff ring around a slowed enemy's ankles:
      - mat_idx 0: Hand-drawn amethyst-gold street-chalk scuff ring (r=0.68m)
      - mat_idx 1: Airy golden-lavender orbit motion trails behind each jackstone
      - mat_idx 2: 4 small tumbling knobby 6-pronged jackstone stars orbiting around ankles (Z=0.14..0.28m)!
      - Exact evaluated polycount: 136 + 48 + 4*72 (288) = 472 tris (budget 320-600 tris!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Hand-Drawn Amethyst-Gold Chalk Scuff Ring (r=0.66m, 2 overlapping sweeps = 36 quads = 72 tris)
    for s_idx in range(2):
        a0 = s_idx * math.pi - 0.14
        a1 = (s_idx + 1) * math.pi + 0.12
        n_s = 19
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * (0.655 + 0.015 * math.sin(i * 0.7 + s_idx)),
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * (0.655 + 0.015 * math.sin(i * 0.7 + s_idx)))
               for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.105, z=0.016 + s_idx * 0.0008,
            wobble_amp=0.010, seed=3.1 + s_idx * 2.5, mat_idx=0,
            vcol=(1, 1, 1, 1), taper_ends=True,
        )

    #    4 Playful Inner Chalk Scuff Strokes (r=0.46m, 4 x 8 = 32 quads = 64 tris)
    for k in range(4):
        a0 = k * (0.5 * math.pi) + 0.20
        a1 = a0 + 0.95
        n_s = 9
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.46,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.46) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.072, z=0.019, wobble_amp=0.008, seed=8.2 + k * 1.9,
            mat_idx=0, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    # 2. 4 Small Tumbling Knobby 6-Pronged Jackstone Stars Orbiting Cleanly Around Enemy Ankles!
    #    Uses symmetric 4-sided knobby rods (72 tris/star x 4 = 288 tris) + 4 graceful swirl tails (48 tris)!
    orbit_palette = [
        (*COL_JACK_SILVER,  1.0),
        (*COL_GOLD_BRASS,   1.0),
        (*COL_JACK_PINK,    1.0),
        (*COL_AMETHYST_MID, 1.0),
    ]
    for k in range(4):
        th_star = k * (0.5 * math.pi) + 0.35
        r_orb = 0.56 + 0.04 * (1 if k % 2 == 0 else -1)
        z_orb = 0.16 + 0.11 * (0.5 + 0.5 * math.sin(k * 1.7 + 0.4))
        cx = math.cos(th_star) * r_orb
        cy = math.sin(th_star) * r_orb

        rot_m = Euler((
            math.radians(32.0 + k * 41.0),
            math.radians(24.0 - k * 37.0),
            th_star + math.radians(18.0),
        ), 'XYZ').to_matrix()

        add_mini_knobby_jackstar(
            bm, uv_layer, col_layer,
            center=Vector((cx, cy, z_orb)), half_span=0.092, rot_mat=rot_m,
            vcol=orbit_palette[k], mat_idx=2, n_sides=4,
        )

        # Short silky curved ankle-orbit motion trail right behind each tumbling jackstone (3 segs x 4 tris = 12 tris)
        n_tr = 4
        t_pts = []
        t_w   = []
        t_cup = []
        for i in range(n_tr):
            u = i / float(n_tr - 1)
            th_t = th_star - lerp(0.68, 0.08, u)
            zz_t = z_orb - 0.04 * (1.0 - u)
            t_pts.append(Vector((math.cos(th_t) * r_orb, math.sin(th_t) * r_orb, zz_t)))
            t_w.append(lerp(0.032, 0.095, u))
            t_cup.append(0.016 * u)
        t_frames = compute_frames_from_pts(t_pts, ref_up=Vector((0, 0, 1)))
        add_cupped_ribbon(bm, uv_layer, col_layer, t_frames, t_w, t_cup, vcol=(1, 1, 1, 1), mat_idx=1)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# VFX 5: FX_Oriang_GroundPreviewRing (240-440 tris, radius 1.0m)
# ---------------------------------------------------------------------------
def build_ground_preview_ring_mesh(name="ME_FX_Oriang_GroundPreviewRing"):
    """
    Clean hand-drawn lavender-gold yard-game chalk placement reticle (radius 1.0m):
      - mat_idx 0: Outer hand-sketched lavender-gold street-chalk circle + 4 cardinal ticks + 4-petal jackstone mark
      - mat_idx 1: Inner creamy-gold yard-game dashed chalk ring + playful corner chalk dots
      - Used for Jackstone Scatter (4m preview) & Kadang-Kadang (25m echo target!).
      - Exact evaluated polycount: ~352 tris (budget 240-440 tris!).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    # 1. Outer Hand-Sketched Lavender-Gold Chalk Placement Ring (r=0.98m, 4 overlapping arcs x 13 = 52 quads = 104 tris)
    for q_idx in range(4):
        a0 = q_idx * (0.5 * math.pi) - 0.08
        a1 = (q_idx + 1) * (0.5 * math.pi) + 0.06
        n_s = 14
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.98,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.98) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.135, z=0.016 + q_idx * 0.0005,
            wobble_amp=0.011, seed=1.7 + q_idx * 2.2, mat_idx=0,
            vcol=(1, 1, 1, 1), taper_ends=True,
        )

    #    4 Playful Outer Cardinal Compass Chalk Ticks (4 x 2 = 8 quads = 16 tris)
    for k in range(4):
        th = k * (0.5 * math.pi)
        pts = [(math.cos(th) * lerp(0.84, 1.06, i / 2.0),
                math.sin(th) * lerp(0.84, 1.06, i / 2.0)) for i in range(3)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.088, z=0.019, wobble_amp=0.004, seed=6.1 + k,
            mat_idx=1, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    # 2. Inner Dashed Creamy-Gold Chalk Yard Ring (r=0.74m, 8 short arcs x 5 = 40 quads = 80 tris)
    for d_idx in range(8):
        a0 = d_idx * (0.25 * math.pi) + 0.14
        a1 = a0 + 0.48
        n_s = 6
        pts = [(math.cos(lerp(a0, a1, i / float(n_s - 1))) * 0.74,
                math.sin(lerp(a0, a1, i / float(n_s - 1))) * 0.74) for i in range(n_s)]
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts,
            width=0.090, z=0.018, wobble_amp=0.007, seed=12.4 + d_idx,
            mat_idx=1, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    # 3. Playful 4-Petal Jackstone Center Mark (ZERO sharp spikes — plump rounded chalk strokes & knobby dots!)
    #    3a. 4 Rounded-Bulb Jackstone Petals radiating along +X, +Y, -X, -Y (4 x 10 quads = 80 tris)
    for p_idx in range(4):
        th = p_idx * (0.5 * math.pi)
        ca, sa = math.cos(th), math.sin(th)
        px, py = -sa, ca
        # Closed teardrop-bulb petal drawn as a clean 2-side smooth ribbon loop around a soft rounded silhouette!
        n_pet = 11
        pts_p = []
        for i in range(n_pet):
            u = i / float(n_pet - 1)
            a_pet = lerp(-0.85 * math.pi, 0.85 * math.pi, u)
            # Bold readable rounded bulb petal: stem at x_loc=0.10, plump rounded tip at x_loc=0.42!
            x_loc = 0.26 + 0.16 * math.cos(a_pet)
            y_loc = 0.108 * math.sin(a_pet) * (0.65 + 0.35 * math.cos(a_pet * 0.5))
            pts_p.append((ca * x_loc + px * y_loc, sa * x_loc + py * y_loc))
        add_chalk_arc_stroke(
            bm, uv_layer, col_layer, pts_p,
            width=0.078, z=0.020, wobble_amp=0.004, seed=21.0 + p_idx * 1.9,
            mat_idx=0, vcol=(1, 1, 1, 1), taper_ends=True,
        )

    #    3b. 4 Playful Diagonal Chalk Jack-Knob Dots at 45/135/225/315 deg + 1 Center Dot (5 x 10 tris = 50 tris)
    dot_specs = [
        (0.0, 0.0, 0.095, 1),
        ( 0.24,  0.24, 0.068, 1),
        (-0.24,  0.24, 0.068, 1),
        (-0.24, -0.24, 0.068, 1),
        ( 0.24, -0.24, 0.068, 1),
    ]
    for dx, dy, dr, m_i in dot_specs:
        n_d = 10
        vc_dot = bm.verts.new(Vector((dx, dy, 0.021)))
        ring_d = [bm.verts.new(Vector((dx + math.cos((k / float(n_d)) * 2.0 * math.pi) * dr,
                                       dy + math.sin((k / float(n_d)) * 2.0 * math.pi) * dr,
                                       0.021))) for k in range(n_d)]
        for k in range(n_d):
            kn = (k + 1) % n_d
            a0 = (k / float(n_d)) * 2.0 * math.pi
            a1 = ((k + 1) / float(n_d)) * 2.0 * math.pi
            f = bm.faces.new((vc_dot, ring_d[k], ring_d[kn]))
            _set_face_uv_col(f, uv_layer, col_layer,
                             [(0.5, 0.5),
                              (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                              (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1))],
                             vcol=(1, 1, 1, 1), smooth=True, mat_idx=m_i)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# Procedural Blender 5.3 PBR & Natural VFX Materials (AgX Daylight Calibrated!)
# ---------------------------------------------------------------------------
def make_jackstar_mat(name="MAT_Prop_JackStar"):
    """Shimmering warm Filipino brass-gold cast metal with subtle micro-patina & polished bulb gleam."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Metallic"].default_value = 0.94
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.10

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-740, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-460, 320)

    n_metal = nt.nodes.new("ShaderNodeTexNoise"); n_metal.location = (-480, 40)
    n_metal.inputs["Scale"].default_value = 42.0
    n_metal.inputs["Detail"].default_value = 6.0
    n_metal.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_metal.inputs["Vector"])

    # Warm burnished brass-gold variation
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 140)
    ce = cr.color_ramp.elements
    ce[0].position = 0.22; ce[0].color = (0.680, 0.380, 0.068, 1.0)  # warm antique brass shade
    ce[1].position = 0.78; ce[1].color = (0.980, 0.680, 0.165, 1.0)  # bright sunlit polished brass-gold!
    nt.links.new(n_metal.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (120, 220); cmul.inputs["Factor"].default_value = 0.78
    nt.links.new(cr.outputs["Color"], cmul.inputs["A"])
    nt.links.new(vcol.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (100, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = 0.17; rmap.inputs["To Max"].default_value = 0.31
    nt.links.new(n_metal.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (180, -240)
    bump.inputs["Strength"].default_value = 0.04; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(n_metal.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_jackball_mat(name="MAT_Prop_JackBall"):
    """Playful bouncy Filipino jackstone rubber ball with warm coral-magenta & sunlit-gold marbled swirl."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.58
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.10

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)

    # Rich 3D marbled wave swirl in Object space (coral-magenta + amethyst-berry vein + sunlit gold!)
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.location = (-560, 200)
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'DIAGONAL'
    wave.wave_profile = 'SIN'
    wave.inputs["Scale"].default_value = 5.5
    wave.inputs["Distortion"].default_value = 7.2
    wave.inputs["Detail"].default_value = 3.5
    wave.inputs["Detail Scale"].default_value = 1.6
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 220)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.14; ce[0].color = (0.360, 0.012, 0.068, 1.0)  # deep sari-sari cherry-berry trough
    ce[1].position = 0.48; ce[1].color = (*COL_BALL_CORAL, 1.0)      # rich cherry-red/coral rubber body
    c2 = cr.color_ramp.elements.new(0.72); c2.color = (0.985, 0.540, 0.045, 1.0)  # crisp sunlit golden-amber marble band!
    c3 = cr.color_ramp.elements.new(0.90); c3.color = (1.000, 0.855, 0.420, 1.0)  # warm sunlit cream-gold rubber gleam
    nt.links.new(wave.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # Delicate matte-bouncy rubber micro-grain bump
    n_rub = nt.nodes.new("ShaderNodeTexNoise"); n_rub.location = (-440, -180)
    n_rub.inputs["Scale"].default_value = 110.0; n_rub.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n_rub.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (160, -180)
    bump.inputs["Strength"].default_value = 0.05; bump.inputs["Distance"].default_value = 0.0015
    nt.links.new(n_rub.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_bao_outer_mat(name="MAT_Prop_BaoOuter"):
    """Authentic fibrous dark brown outer coconut husk shell (Bao) with longitudinal grain & worn polish."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.34

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 340)

    # Stretched longitudinal fibrous coconut husk striations along dome meridian (V)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 120)
    mp.inputs["Scale"].default_value = (18.0, 3.2, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    n_fib = nt.nodes.new("ShaderNodeTexNoise"); n_fib.location = (-500, 120)
    n_fib.inputs["Scale"].default_value = 5.2
    n_fib.inputs["Detail"].default_value = 9.0
    n_fib.inputs["Roughness"].default_value = 0.72
    n_fib.inputs["Distortion"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], n_fib.inputs["Vector"])

    n_blotch = nt.nodes.new("ShaderNodeTexNoise"); n_blotch.location = (-500, -120)
    n_blotch.inputs["Scale"].default_value = 14.0
    n_blotch.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n_blotch.inputs["Vector"])

    mix_f = nt.nodes.new("ShaderNodeMix"); mix_f.data_type = 'FLOAT'; mix_f.location = (-260, 60)
    mix_f.inputs["Factor"].default_value = 0.32
    nt.links.new(n_fib.outputs["Fac"], mix_f.inputs["A"])
    nt.links.new(n_blotch.outputs["Fac"], mix_f.inputs["B"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-40, 160)
    ce = cr.color_ramp.elements
    ce[0].position = 0.24; ce[0].color = (*COL_BAO_DARK, 1.0)     # rich deep roasted espresso coconut shell
    ce[1].position = 0.66; ce[1].color = (*COL_BAO_FIBER, 1.0)    # warm dark chestnut fibrous husk
    c2 = cr.color_ramp.elements.new(0.90); c2.color = (0.240, 0.125, 0.048, 1.0)  # weathered fibrous husk highlight!
    nt.links.new(mix_f.outputs["Result"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (200, 220); cmul.inputs["Factor"].default_value = 0.65
    nt.links.new(cr.outputs["Color"], cmul.inputs["A"])
    nt.links.new(vcol.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMapRange"); rmap.location = (180, -40)
    rmap.inputs["From Min"].default_value = 0.20; rmap.inputs["From Max"].default_value = 0.80
    rmap.inputs["To Min"].default_value = 0.44; rmap.inputs["To Max"].default_value = 0.78
    nt.links.new(n_fib.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (200, -240)
    bump.inputs["Strength"].default_value = 0.48; bump.inputs["Distance"].default_value = 0.005
    nt.links.new(n_fib.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_bao_inner_mat(name="MAT_Prop_BaoInner"):
    """Warm creamy-tan smooth sanded coconut inner wall & rim edge."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (760, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (440, 0)
    bsdf.inputs["Roughness"].default_value = 0.56

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-740, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 300)

    n_in = nt.nodes.new("ShaderNodeTexNoise"); n_in.location = (-480, 80)
    n_in.inputs["Scale"].default_value = 26.0
    n_in.inputs["Detail"].default_value = 6.0
    n_in.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_in.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-180, 120)
    ce = cr.color_ramp.elements
    ce[0].position = 0.25; ce[0].color = (0.380, 0.235, 0.115, 1.0)
    ce[1].position = 0.75; ce[1].color = (*COL_BAO_INNER, 1.0)
    c2 = cr.color_ramp.elements.new(0.92); c2.color = (0.680, 0.510, 0.305, 1.0)  # warm creamy sanded edge!
    nt.links.new(n_in.outputs["Fac"], cr.inputs["Fac"])

    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (140, 180); cmul.inputs["Factor"].default_value = 0.72
    nt.links.new(cr.outputs["Color"], cmul.inputs["A"])
    nt.links.new(vcol.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (160, -180)
    bump.inputs["Strength"].default_value = 0.10; bump.inputs["Distance"].default_value = 0.002
    nt.links.new(n_in.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_abaca_rope_mat(name="MAT_Prop_AbacaRope"):
    """Natural twisted Filipino braided abaca hemp rope with crisp helical strand fiber texture."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (800, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (480, 0)
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16

    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-360, 320)

    # Diagonal fiber weave along rope UVs
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 100)
    mp.inputs["Scale"].default_value = (44.0, 9.0, 1.0)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(32.0))
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    n_hemp = nt.nodes.new("ShaderNodeTexNoise"); n_hemp.location = (-500, 100)
    n_hemp.inputs["Scale"].default_value = 3.8
    n_hemp.inputs["Detail"].default_value = 8.0
    n_hemp.inputs["Roughness"].default_value = 0.78
    nt.links.new(mp.outputs["Vector"], n_hemp.inputs["Vector"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-220, 140)
    ce = cr.color_ramp.elements
    ce[0].position = 0.20; ce[0].color = (0.76, 0.68, 0.56, 1.0)
    ce[1].position = 0.80; ce[1].color = (1.12, 1.05, 0.94, 1.0)
    nt.links.new(n_hemp.outputs["Fac"], cr.inputs["Fac"])

    # Combine fine hemp strand noise with baked braided-ridge vertex colors (Col)!
    cmul = nt.nodes.new("ShaderNodeMix"); cmul.data_type = 'RGBA'; cmul.blend_type = 'MULTIPLY'
    cmul.location = (160, 200); cmul.inputs["Factor"].default_value = 0.92
    nt.links.new(vcol.outputs["Color"], cmul.inputs["A"])
    nt.links.new(cr.outputs["Color"], cmul.inputs["B"])
    nt.links.new(cmul.outputs["Result"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (200, -180)
    bump.inputs["Strength"].default_value = 0.36; bump.inputs["Distance"].default_value = 0.0025
    nt.links.new(n_hemp.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_fx_vcol_jackstar_mat(name="MAT_FX_Oriang_JackStarVCol"):
    """Gleaming vertex-colored (Col) metallic/satin jackstones for JackstoneField & JackSlowRing."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (640, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (320, 0)
    bsdf.inputs["Metallic"].default_value = 0.68
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-120, 120)
    nt.links.new(vcol.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(vcol.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        # Subtle warm sunlit glint so scattered jacks sparkle clearly on bright concrete without looking neon!
        bsdf.inputs["Emission Strength"].default_value = 0.34
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_powdery_chalk_mat(name, core_rgb, edge_rgb, emit_strength=0.62, max_alpha=0.97):
    """Powdery hand-drawn Filipino street-chalk (tisa) ground stroke calibrated for bright Escolta concrete."""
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
    n_fine.inputs["Scale"].default_value = 28.0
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
    n_map.inputs["To Min"].default_value = 0.52; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -240)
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

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(rv.outputs["Color"], m1.inputs[0])
    nt.links.new(n_map.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_dust_mist_veil_mat(name="MAT_FX_Oriang_GoldenDustMist"):
    """Gentle low sunlit golden-lavender dust mist veil across the JackstoneField courtyard."""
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

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    vdist = nt.nodes.new("ShaderNodeVectorMath"); vdist.operation = 'DISTANCE'; vdist.location = (-640, -160)
    vdist.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vdist.inputs[0])

    rad_r = nt.nodes.new("ShaderNodeValToRGB"); rad_r.location = (-360, -180)
    rad_r.color_ramp.interpolation = 'B_SPLINE'
    re = rad_r.color_ramp.elements
    re[0].position = 0.00; re[0].color = (0.04, 0.04, 0.04, 1)  # 60%+ crystal-clear center concrete (Valorant negative-space rule!)
    re[1].position = 0.24; re[1].color = (0.18, 0.18, 0.18, 1)
    r2 = rad_r.color_ramp.elements.new(0.39); r2.color = (0.82, 0.82, 0.82, 1)  # soft perimeter dust halo hugging chalk ring
    r3 = rad_r.color_ramp.elements.new(0.49); r3.color = (0.00, 0.00, 0.00, 1)
    nt.links.new(vdist.outputs["Value"], rad_r.inputs["Fac"])

    n_m = nt.nodes.new("ShaderNodeTexNoise"); n_m.location = (-640, 140)
    n_m.inputs["Scale"].default_value = 4.2; n_m.inputs["Detail"].default_value = 5.0
    n_m.inputs["Distortion"].default_value = 1.1
    nt.links.new(tc.outputs["UV"], n_m.inputs["Vector"])

    mmap = nt.nodes.new("ShaderNodeMapRange"); mmap.location = (-360, 140)
    mmap.inputs["From Min"].default_value = 0.24; mmap.inputs["From Max"].default_value = 0.78
    mmap.inputs["To Min"].default_value = 0.38; mmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_m.outputs["Fac"], mmap.inputs["Value"])

    # Warm sunlit golden-amber center mist blending into subtle royal amethyst perimeter!
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-120, 260)
    cr.color_ramp.interpolation = 'B_SPLINE'
    ce = cr.color_ramp.elements
    ce[0].position = 0.08; ce[0].color = (*COL_GOLD_AMBER, 1.0)
    ce[1].position = 0.34; ce[1].color = (*COL_GOLD_CREAM, 1.0)
    c2 = cr.color_ramp.elements.new(0.46); c2.color = (*COL_AMETHYST_MID, 1.0)
    nt.links.new(vdist.outputs["Value"], cr.inputs["Fac"])

    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.26

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -80)
    nt.links.new(rad_r.outputs["Color"], m1.inputs[0])
    nt.links.new(mmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -80)
    m2.inputs[1].default_value = 0.19  # whisper-light sunlit dust halo — 60%+ crisp negative space!
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_ghost_bao_footprint_mat(name="MAT_FX_Oriang_GhostBaoPrint"):
    """Playful ghostly coconut-shell footprint silhouette (crisp warm coconut-amber rim, soft airy dome!)."""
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
    bsdf.inputs["Roughness"].default_value = 0.58

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-840, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-600, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # V in [0.12..0.45] is crisp roasted-coconut ground rim stamp; V in [0.48..0.98] is soft ghostly shell dome!
    cr_c = nt.nodes.new("ShaderNodeValToRGB"); cr_c.location = (-220, 260)
    cr_c.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_c.color_ramp.elements
    ce[0].position = 0.14; ce[0].color = (*COL_BAO_DARK, 1.0)     # rich dark coconut-shell rim impression
    ce[1].position = 0.42; ce[1].color = (*COL_LUPA_TERRA, 1.0)   # warm roasted amber-terracotta edge
    c2 = cr_c.color_ramp.elements.new(0.76); c2.color = (*COL_AMBER_OCHRE, 1.0)  # playful warm amber shell dome
    c3 = cr_c.color_ramp.elements.new(0.95); c3.color = (*COL_GOLD_CREAM, 1.0)   # luminous pierced center knot dot!
    nt.links.new(sep.outputs["Y"], cr_c.inputs["Fac"])

    nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr_c.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.38

    # Crisp footprint ring alpha (0.94) softening gracefully into airy ghostly dome (0.48..0.68)
    cr_a = nt.nodes.new("ShaderNodeValToRGB"); cr_a.location = (-220, -140)
    cr_a.color_ramp.interpolation = 'B_SPLINE'
    ae = cr_a.color_ramp.elements
    ae[0].position = 0.12; ae[0].color = (0.95, 0.95, 0.95, 1.0)
    ae[1].position = 0.44; ae[1].color = (0.90, 0.90, 0.90, 1.0)
    a2 = cr_a.color_ramp.elements.new(0.68); a2.color = (0.58, 0.58, 0.58, 1.0)
    a3 = cr_a.color_ramp.elements.new(0.96); a3.color = (0.82, 0.82, 0.82, 1.0)  # bright center rope-hole accent!
    nt.links.new(sep.outputs["Y"], cr_a.inputs["Fac"])
    nt.links.new(cr_a.outputs["Color"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_langit_sculpted_cloud_mat(name="MAT_FX_Oriang_LangitCloudCushion"):
    """
    Dreamy sculpted storybook sunlit golden-lavender Heaven cumulus cloud cushion (Langit)!
    Uses opaque depth-tested velvety subsurface shading (ZERO BLENDED triangle-sorting seams!)
    with smooth amethyst-lavender underside -> warm sunlit golden-cream top + backlit Fresnel glow!
    """
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (820, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (500, 0)
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.04
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.65
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.14
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.55
    if "Sheen Tint" in bsdf.inputs:
        bsdf.inputs["Sheen Tint"].default_value = (*COL_GOLD_CREAM, 1.0)

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-600, 260)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)

    # Soft wispy cumulus billow modulation in 3D Object space so overlapping puffs unify into ONE seamless cloud!
    n_cl = nt.nodes.new("ShaderNodeTexNoise"); n_cl.location = (-600, 20)
    n_cl.inputs["Scale"].default_value = 3.2
    n_cl.inputs["Detail"].default_value = 6.0
    n_cl.inputs["Roughness"].default_value = 0.62
    n_cl.inputs["Distortion"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    # World/Object vertical height gradient drives unified golden-hour top-lighting across ALL cloud billows!
    sep_o = nt.nodes.new("ShaderNodeSeparateXYZ"); sep_o.location = (-600, -200)
    nt.links.new(tc.outputs["Object"], sep_o.inputs["Vector"])
    z_map = nt.nodes.new("ShaderNodeMapRange"); z_map.location = (-380, -200)
    z_map.inputs["From Min"].default_value = 0.34; z_map.inputs["From Max"].default_value = 0.84
    z_map.inputs["To Min"].default_value = 0.00; z_map.inputs["To Max"].default_value = 1.00
    nt.links.new(sep_o.outputs["Z"], z_map.inputs["Value"])

    # Cloud color ramp: rich warm amethyst-lavender shadow belly -> soft lilac mid -> luminous sunlit golden-cream top!
    cr_sky = nt.nodes.new("ShaderNodeValToRGB"); cr_sky.location = (-140, 120)
    cr_sky.color_ramp.interpolation = 'B_SPLINE'
    ce = cr_sky.color_ramp.elements
    ce[0].position = 0.06; ce[0].color = (*COL_AMETHYST_MID, 1.0)
    ce[1].position = 0.45; ce[1].color = (*COL_LAVENDER_SOFT, 1.0)
    c2 = cr_sky.color_ramp.elements.new(0.76); c2.color = (*COL_GOLD_CREAM, 1.0)
    c3 = cr_sky.color_ramp.elements.new(0.96); c3.color = (1.000, 0.945, 0.780, 1.0)
    nt.links.new(z_map.outputs["Result"], cr_sky.inputs["Fac"])

    # Gentle Fresnel sunlit silver-gold cloud rim halo!
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-380, 340)
    lw.inputs["Blend"].default_value = 0.36
    rim_rgb = nt.nodes.new("ShaderNodeRGB"); rim_rgb.location = (-380, 480)
    rim_rgb.outputs["Color"].default_value = (*COL_GOLD_CREAM, 1.0)

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (180, 200)
    nt.links.new(lw.outputs["Facing"], cmix.inputs["Factor"])
    nt.links.new(cr_sky.outputs["Color"], cmix.inputs["A"])
    nt.links.new(rim_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.24  # gentle airy sunlit internal glow without clipping!

    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (220, -180)
    bump.inputs["Strength"].default_value = 0.14; bump.inputs["Distance"].default_value = 0.025
    nt.links.new(n_cl.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_velvety_cloud_mat(name, highlight_rgb, emit_strength=0.22, max_alpha=0.46, noise_scale=4.5):
    """
    Ultra-soft airy sunlit courtyard step-dust puff shader (Blender 5.3 BLENDED).
    Feathers aggressively to 0.0 at grazing edges so dust wisps read as soft atmospheric vapor,
    NEVER hard polygonal pillows!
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
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.02

    vcol = nt.nodes.new("ShaderNodeVertexColor"); vcol.layer_name = "Col"; vcol.location = (-560, 280)
    tc   = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-820, 0)
    n_cl = nt.nodes.new("ShaderNodeTexNoise"); n_cl.location = (-560, 40)
    n_cl.inputs["Scale"].default_value = noise_scale
    n_cl.inputs["Detail"].default_value = 5.0
    n_cl.inputs["Distortion"].default_value = 0.95
    nt.links.new(tc.outputs["Object"], n_cl.inputs["Vector"])

    hi_rgb = nt.nodes.new("ShaderNodeRGB"); hi_rgb.location = (-560, 440)
    hi_rgb.outputs["Color"].default_value = (*highlight_rgb, 1.0)

    hmap = nt.nodes.new("ShaderNodeMapRange"); hmap.location = (-360, 140)
    hmap.inputs["From Min"].default_value = 0.42; hmap.inputs["From Max"].default_value = 0.84
    hmap.inputs["To Min"].default_value = 0.00; hmap.inputs["To Max"].default_value = 0.48
    nt.links.new(n_cl.outputs["Fac"], hmap.inputs["Value"])

    cmix = nt.nodes.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.location = (-140, 280)
    nt.links.new(hmap.outputs["Result"], cmix.inputs["Factor"])
    nt.links.new(vcol.outputs["Color"], cmix.inputs["A"])
    nt.links.new(hi_rgb.outputs["Color"], cmix.inputs["B"])

    nt.links.new(cmix.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cmix.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (-560, -220)
    lw.inputs["Blend"].default_value = 0.62

    f_ramp = nt.nodes.new("ShaderNodeValToRGB"); f_ramp.location = (-280, -220)
    f_ramp.color_ramp.interpolation = 'B_SPLINE'
    fe = f_ramp.color_ramp.elements
    fe[0].position = 0.00; fe[0].color = (0.85, 0.85, 0.85, 1)
    fe[1].position = 0.42; fe[1].color = (0.45, 0.45, 0.45, 1)
    f2 = f_ramp.color_ramp.elements.new(0.76); f2.color = (0.00, 0.00, 0.00, 1)  # ZERO hard silhouette!
    nt.links.new(lw.outputs["Facing"], f_ramp.inputs["Fac"])

    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.location = (-260, 20)
    nmap.inputs["From Min"].default_value = 0.24; nmap.inputs["From Max"].default_value = 0.78
    nmap.inputs["To Min"].default_value = 0.45; nmap.inputs["To Max"].default_value = 1.00
    nt.links.new(n_cl.outputs["Fac"], nmap.inputs["Value"])

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(f_ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nmap.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (240, -100)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_flow_ribbon_mat(name, edge_rgb, core_rgb, emit_strength=0.62, max_alpha=0.88,
                         u_taper=True, streak_scale_x=2.2, streak_scale_y=7.5, rough=0.40):
    """Silky sunlit breeze wind ribbon with smooth B-spline feathering to 0.0 at all edges."""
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
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-940, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-700, -140)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-700, 180)
    mp.inputs["Scale"].default_value = (streak_scale_x, streak_scale_y, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 180)
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 4.5
    noise.inputs["Roughness"].default_value = 0.56
    noise.inputs["Distortion"].default_value = 0.80
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 180)
    n_map.inputs["From Min"].default_value = 0.24; n_map.inputs["From Max"].default_value = 0.78
    n_map.inputs["To Min"].default_value = 0.44; n_map.inputs["To Max"].default_value = 1.00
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
    ve[1].position = 0.26; ve[1].color = (0.86, 0.86, 0.86, 1)
    v2 = rv.color_ramp.elements.new(0.50); v2.color = (1.0, 1.0, 1.0, 1)
    v3 = rv.color_ramp.elements.new(0.74); v3.color = (0.86, 0.86, 0.86, 1)
    v4 = rv.color_ramp.elements.new(1.00); v4.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    if u_taper:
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


# ---------------------------------------------------------------------------
# Oriang Texture Relink + Sunlit Escolta Concrete Stage & Lighting
# ---------------------------------------------------------------------------
def ensure_oriang_textures():
    """Verify C05_Oriang textures resolve cleanly so Oriang renders crisp in EEVEE."""
    for img in bpy.data.images:
        if img.packed_file is None and img.filepath:
            abs_p = bpy.path.abspath(img.filepath)
            if not os.path.isfile(abs_p):
                cand = os.path.join(ORIANG_TEX_DIR, os.path.basename(abs_p))
                if os.path.isfile(cand):
                    img.filepath = cand
                    img.reload()


def build_sunlit_escolta_stage(col_stage):
    """
    Bright sunlit Escolta / Branch concrete floor + warm Manila afternoon sun + tropical sky dome.
    Honestly stress-tests daylight readability of Oriang's yard-game VFX!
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

    # Afternoon Manila Sun + Cool Sky Bounce Fill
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
      - SOLID HERO PROPS (SM_Prop_JackStar, SM_Prop_JackBall, SM_Prop_KadangShell):
        ALSO assert nonmanifold==0, flipped==0, selfhit==0!
    """
    budgets = {
        "SM_Prop_JackStar":            (600, 1400),
        "SM_Prop_JackBall":            (320,  640),
        "SM_Prop_KadangShell":         (1200, 2400),
        "FX_Oriang_JackstoneField":    (900, 1600),
        "FX_Oriang_KadangClopEcho":    (480,  850),
        "FX_Oriang_LangitCloudPillar": (850, 1500),
        "FX_Oriang_JackSlowRing":      (320,  600),
        "FX_Oriang_GroundPreviewRing": (240,  440),
    }
    solid_names = {o.name for o in prop_objs}
    all_objs = list(prop_objs) + list(vfx_objs)
    dg = bpy.context.evaluated_depsgraph_get()
    rows = []

    print("\n================ MESH CENSUS (C05_ORIANG PROPS + VFX) ================")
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
            f"[MESH CENSUS] {ob.name:28s} tris={tris:4d} ({lo_b:4d}-{hi_b:4d}) verts={verts:4d} "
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
    print("======================================================================\n")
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
        tmp_p = os.path.join(tmp_dir, f"_tmp_oriang_vfx_p{idx + 1}.png")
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

    out_img = bpy.data.images.new("QA_Oriang_VFX_Sheet", width=full_w, height=full_h, alpha=True)
    out_img.pixels.foreach_set(canvas.ravel())
    out_img.filepath_raw = out_png
    out_img.file_format = 'PNG'
    out_img.save()
    bpy.data.images.remove(out_img)
    print(f"[QA CONTACT SHEET SAVED] {out_png} ({full_w}x{full_h})")


# ---------------------------------------------------------------------------
# Main Builder
# ---------------------------------------------------------------------------
def build_oriang_props_vfx_review(render_qa_path=None):
    bpy.ops.wm.open_mainfile(filepath=ORIANG_BLEND)
    ensure_oriang_textures()

    # Keep only LOD0 visible on C05_Oriang & her hip props
    for o in bpy.data.objects:
        if any(tag in o.name for tag in ("_LOD1", "_LOD2")):
            o.hide_viewport = True
            o.hide_render = True

    col_props = clear_collection("COL_Props_Oriang_YardGames")
    col_vfx   = clear_collection("COL_FX_Oriang_VFX")
    col_stage = clear_collection("COL_Review_Stage")

    # 1. Build Master Materials (Authentic Filipino Yard-Game Amethyst/Gold/Coconut/Chalk Palette!)
    mat_jackstar   = make_jackstar_mat("MAT_Prop_JackStar")
    mat_jackball   = make_jackball_mat("MAT_Prop_JackBall")
    mat_bao_outer  = make_bao_outer_mat("MAT_Prop_BaoOuter")
    mat_bao_inner  = make_bao_inner_mat("MAT_Prop_BaoInner")
    mat_abaca_rope = make_abaca_rope_mat("MAT_Prop_AbacaRope")

    mat_fx_jacks = make_fx_vcol_jackstar_mat("MAT_FX_Oriang_JackStarVCol")
    mat_chalk_lav_gold = make_powdery_chalk_mat(
        "MAT_FX_Oriang_ChalkLavenderGold",
        core_rgb=COL_AMETHYST_MID, edge_rgb=COL_AMETHYST_DEEP,
        emit_strength=0.34, max_alpha=0.98,
    )
    mat_chalk_cream_lav = make_powdery_chalk_mat(
        "MAT_FX_Oriang_ChalkCreamLavender",
        core_rgb=COL_GOLD_CREAM, edge_rgb=COL_GOLD_AMBER,
        emit_strength=0.44, max_alpha=0.98,
    )
    mat_dust_mist = make_dust_mist_veil_mat("MAT_FX_Oriang_GoldenDustMist")

    mat_ghost_bao = make_ghost_bao_footprint_mat("MAT_FX_Oriang_GhostBaoPrint")
    mat_chalk_amber_ochre = make_powdery_chalk_mat(
        "MAT_FX_Oriang_ChalkAmberOchre",
        core_rgb=COL_GOLD_AMBER, edge_rgb=COL_LUPA_TERRA,
        emit_strength=0.42, max_alpha=0.98,
    )
    mat_chalk_cream_ochre = make_powdery_chalk_mat(
        "MAT_FX_Oriang_ChalkCreamOchre",
        core_rgb=COL_CHALK_CREAM, edge_rgb=COL_AMBER_OCHRE,
        emit_strength=0.46, max_alpha=0.97,
    )
    mat_step_dust = make_velvety_cloud_mat(
        "MAT_FX_Oriang_StepDustPuff",
        highlight_rgb=COL_CHALK_CREAM, emit_strength=0.22, max_alpha=0.48, noise_scale=4.8,
    )

    mat_chalk_lupa = make_powdery_chalk_mat(
        "MAT_FX_Oriang_ChalkLupaTerraGold",
        core_rgb=COL_GOLD_AMBER, edge_rgb=COL_LUPA_TERRA,
        emit_strength=0.42, max_alpha=0.98,
    )
    mat_langit_cloud = make_langit_sculpted_cloud_mat("MAT_FX_Oriang_LangitCloudCushion")
    mat_ribbon_lavender = make_flow_ribbon_mat(
        "MAT_FX_Oriang_LangitRibbonLavender",
        edge_rgb=COL_AMETHYST_DEEP, core_rgb=COL_LAVENDER_SOFT,
        emit_strength=0.38, max_alpha=0.92, u_taper=True, streak_scale_x=2.2, streak_scale_y=7.5, rough=0.38,
    )
    mat_ribbon_gold = make_flow_ribbon_mat(
        "MAT_FX_Oriang_LangitRibbonGold",
        edge_rgb=COL_AMBER_OCHRE, core_rgb=COL_GOLD_CREAM,
        emit_strength=0.42, max_alpha=0.92, u_taper=True, streak_scale_x=2.0, streak_scale_y=7.0, rough=0.36,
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

    # 2. Build & Stage All 3 Watertight Hero Props Right Beside C05_Oriang (True 1:1 Hand Scale!)
    # Oriang stands at (0,0,0) facing -Y, height = 0.987m, hand_r=(-0.252,-0.030,0.511), hand_l=(+0.252,-0.028,0.505)
    me_kadang = build_kadang_shell_mesh()
    ob_kadang = spawn_obj(
        col_props, "SM_Prop_KadangShell", me_kadang, [mat_bao_outer, mat_bao_inner, mat_abaca_rope],
        # Tilted -46 deg around X so Panel 1's hero 3/4 camera clearly sees BOTH the dark roasted fibrous
        # outer coconut husk + pierced knot collar + 14cm braided abaca hemp toe-rope loop AND a crisp
        # crescent view inside the thick 6mm warm creamy-tan sanded inner rim/wall & underside stopper!
        loc=(-0.37, -0.18, 0.45), rot_deg=(-46.0, 12.0, -24.0), cast_shadow=True,
    )

    me_jackstar = build_jackstar_mesh()
    ob_jackstar = spawn_obj(
        col_props, "SM_Prop_JackStar", me_jackstar, [mat_jackstar],
        # Cleanly clear of Oriang's left-hand slingshot, angled to showcase all 6 plump brass knobby bulbs!
        loc=(0.35, -0.20, 0.56), rot_deg=(28.0, 22.0, -20.0), cast_shadow=True,
    )

    me_jackball = build_jackball_mesh()
    ob_jackball = spawn_obj(
        col_props, "SM_Prop_JackBall", me_jackball, [mat_jackball],
        # Floating playfully below JackStar showing its vibrant coral-magenta & sunlit-gold marbled swirl!
        loc=(0.40, -0.16, 0.40), rot_deg=(16.0, -26.0, 40.0), cast_shadow=True,
    )

    # 3. Build & Stage All 5 Organic Natural Yard-Game VFX Meshes on Sunlit Escolta Concrete!
    # --- Zone B: Jackstone Field + JackSlowRing + GroundPreviewRing (Panel 2 — ZERO overlap!) ---
    me_field = build_jackstone_field_mesh()
    ob_field = spawn_obj(
        col_vfx, "FX_Oriang_JackstoneField", me_field,
        [mat_fx_jacks, mat_chalk_lav_gold, mat_dust_mist, mat_chalk_cream_lav],
        loc=(-3.25, -5.75, 0.00), rot_deg=(0.0, 0.0, 14.0), cast_shadow=False,
    )

    me_slow = build_jack_slow_ring_mesh()
    ob_slow = spawn_obj(
        col_vfx, "FX_Oriang_JackSlowRing", me_slow, [mat_chalk_lav_gold, mat_ribbon_gold, mat_fx_jacks],
        loc=(-0.75, -3.65, 0.00), rot_deg=(0.0, 0.0, -18.0), cast_shadow=False,
    )

    me_preview = build_ground_preview_ring_mesh()
    ob_preview = spawn_obj(
        col_vfx, "FX_Oriang_GroundPreviewRing", me_preview, [mat_chalk_lav_gold, mat_chalk_cream_lav],
        loc=(-2.70, -2.35, 0.00), rot_deg=(0.0, 0.0, 12.0), cast_shadow=False,
    )

    # --- Zone C: Kadang-Kadang Clop Echo + Langit-Lupa Cloud Pillar (Panel 3 — ZERO overlap!) ---
    me_echo = build_kadang_clop_echo_mesh()
    ob_echo = spawn_obj(
        col_vfx, "FX_Oriang_KadangClopEcho", me_echo,
        [mat_ghost_bao, mat_chalk_amber_ochre, mat_chalk_cream_ochre, mat_step_dust],
        loc=(1.50, -3.95, 0.00), rot_deg=(0.0, 0.0, -14.0), cast_shadow=False,
    )

    # Stage 2 preview animated ghostly coconut shells rocking heel-to-toe over FX_Oriang_KadangClopEcho
    # (linked in COL_Review_Stage so they show the exact live Unity walking-bao look in QA without bloating export!)
    ob_echo_bao_l = spawn_obj(
        col_stage, "Preview_KadangGhostShell_L", me_kadang, [mat_ghost_bao, mat_ghost_bao, mat_ghost_bao],
        loc=(1.50 - 0.23, -3.95 - 0.08, 0.025), rot_deg=(12.0, -3.0, -4.0), cast_shadow=False,
    )
    ob_echo_bao_l.scale = Vector((1.16, 1.16, 1.16))
    ob_echo_bao_r = spawn_obj(
        col_stage, "Preview_KadangGhostShell_R", me_kadang, [mat_ghost_bao, mat_ghost_bao, mat_ghost_bao],
        loc=(1.50 + 0.23, -3.95 + 0.10, 0.105), rot_deg=(-14.0, 3.0, -22.0), cast_shadow=False,
    )
    ob_echo_bao_r.scale = Vector((1.16, 1.16, 1.16))

    me_langit = build_langit_cloud_pillar_mesh()
    ob_langit = spawn_obj(
        col_vfx, "FX_Oriang_LangitCloudPillar", me_langit,
        [mat_chalk_lupa, mat_langit_cloud, mat_ribbon_lavender, mat_ribbon_gold],
        loc=(4.55, -5.05, 0.00), rot_deg=(0.0, 0.0, 20.0), cast_shadow=False,
    )

    prop_objs = [ob_jackstar, ob_jackball, ob_kadang]
    vfx_objs  = [ob_field, ob_echo, ob_langit, ob_slow, ob_preview]

    # 4. Build Sunlit Escolta Concrete Stage + 4 Dedicated QA Cameras (Zero Cropped Edges!)
    build_sunlit_escolta_stage(col_stage)

    # Panel 1: Hero 3/4 closeup of SM_Prop_KadangShell + SM_Prop_JackStar + SM_Prop_JackBall beside Oriang!
    # Clean full head-to-foot framing with generous headroom below banner and crisp prop showcase!
    cam1 = make_aimed_camera(
        col_stage, "CAM_QA_1_PropsScale",
        loc=(-0.05, -2.18, 0.88), target=(0.01, -0.08, 0.56), lens=36.0,
    )
    # Panel 2: FX_Oriang_JackstoneField + FX_Oriang_JackSlowRing + FX_Oriang_GroundPreviewRing!
    cam2 = make_aimed_camera(
        col_stage, "CAM_QA_2_JackstoneVFX",
        loc=(-1.20, -10.85, 4.35), target=(-2.55, -4.35, 0.14), lens=31.0,
    )
    # Panel 3: FX_Oriang_KadangClopEcho (left) + FX_Oriang_LangitCloudPillar (right)!
    cam3 = make_aimed_camera(
        col_stage, "CAM_QA_3_KadangLangitVFX",
        loc=(3.40, -10.35, 3.15), target=(3.05, -4.50, 0.84), lens=30.0,
    )
    # Panel 4: Behind-the-back TPS view behind Oriang framing ALL 5 VFX uncropped on sunlit concrete!
    cam4 = make_aimed_camera(
        col_stage, "CAM_QA_4_TPS_Daylight",
        loc=(0.20, 2.75, 1.72), target=(0.20, -4.55, 0.55), lens=21.0,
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

    # 6. Programmatic Mesh Census (Solid Manifold 0/0/0 + Open VFX!)
    run_mesh_census(prop_objs, vfx_objs)

    # 7. Save Review .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"[BLEND SAVED] {OUT_BLEND}")

    # 8. Optional 2x2 EEVEE QA Contact Sheet Render
    if render_qa_path:
        cams_and_labels = [
            (cam1, "1: HERO 3/4 - KADANG SHELL + JACKSTAR + JACKBALL + ORIANG"),
            (cam2, "2: JACKSTONE FIELD + JACK SLOW RING + GROUND PREVIEW"),
            (cam3, "3: KADANG CLOP ECHO + LANGIT-LUPA CLOUD PILLAR"),
            (cam4, "4: TPS BACK VIEW - SUNLIT CONCRETE READABILITY"),
        ]
        render_qa_contact_sheet(cams_and_labels, render_qa_path)


def render_from_saved_blend(render_qa_path):
    """Open already-built C05_Oriang_VFX_Review.blend and render the 2x2 EEVEE QA contact sheet."""
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    cams_and_labels = [
        (bpy.data.objects["CAM_QA_1_PropsScale"],    "1: HERO 3/4 - KADANG SHELL + JACKSTAR + JACKBALL + ORIANG"),
        (bpy.data.objects["CAM_QA_2_JackstoneVFX"],  "2: JACKSTONE FIELD + JACK SLOW RING + GROUND PREVIEW"),
        (bpy.data.objects["CAM_QA_3_KadangLangitVFX"],"3: KADANG CLOP ECHO + LANGIT-LUPA CLOUD PILLAR"),
        (bpy.data.objects["CAM_QA_4_TPS_Daylight"],  "4: TPS BACK VIEW - SUNLIT CONCRETE READABILITY"),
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
        build_oriang_props_vfx_review(render_qa_path=args.render_qa)
