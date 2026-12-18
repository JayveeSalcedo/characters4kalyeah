"""
C01_Narda — Skill 1 V3: Real-Scale Interactive Filipino PIKO (Hopscotch) Board & Taya Foul VFX!
Blender 5.3 EEVEE / AgX — 100% Authentic Filipino Street Chalk (Tisa) + Narda Jade-Cyan & Amber-Gold Identity!

Builds 4 modular, game-ready, zero-artifact VFX meshes & a live showcase review scene:
  1. FX_Piko_V3_FullChalkBoard : Real-scale ~1.88m x 4.56m authentic Filipino Piko court centered on Square 4 (0, 0):
       Square 1 -> Twin 2|3 -> Center X Anchor (4 at origin!) -> Twin 5|6 -> Square 7 -> Buwan/Langit Half-Moon Arch!
       Complete with organic hand-wobbled powdery tisa chalk strokes, subtle hand-drawn corner overshoots,
       hand-drawn chalk numerals 1-7 (with '4' neatly tucked in corner so the anchor X stays razor clear!),
       and a true double-curved crescent moon + 4-point diamond star inside Buwan/Langit!
  2. FX_Piko_V3_ActiveCellGlow : Luminous Amber-Gold & Warm-Cream chalk highlight frame + bold 'X' centered at (0, 0)
       around Square 4 (where Narda's pamato rests and where she blinks into!).
  3. FX_Piko_V3_BoardMistVeil  : Low feather-soft jade-teal swirling ground mist hugging beneath the 4.5m court.
  4. FX_Piko_V3_TayaFoulRing   : Vivid warm coral-marigold double-ring chalk "TAYA!" foul shock-ring + X + burst ticks
       popping under enemies who step on Narda's Piko lines!
"""

import math
import bpy
import bmesh
from mathutils import Vector, Euler

MM = 0.001

# Real-Scale Filipino Piko Board Constants (metres, Z-grounded, SQUARE 4 CENTERED EXACTLY AT LOCAL ORIGIN (0, 0)!)
CELL_W = 0.90     # Single square width (twin cells = 1.80m wide!)
CELL_L = 0.72     # Single square length (generous 1.00m Youngstar stride!)
STROKE_W = 0.068  # Bold hand-drawn street-chalk (tisa) stroke width for crisp TPS readability
BOARD_Z = 0.016   # Crisp ground clearance (zero z-fighting)

# Longitudinal Y bounds (facing -Y in Blender -> +Z in Unity), centered on Square 4 = [-0.36, +0.36]!
# Sq 1: [+1.08, +1.80] | Twin 2|3: [+0.36, +1.08] | Sq 4 (X anchor @ origin!): [-0.36, +0.36]
# Twin 5|6: [-1.08, -0.36] | Sq 7: [-1.80, -1.08] | Buwan semi-circle: center (0, -1.80), R = 0.88 (to -2.68)!
Y_S1_BACK =  1.80
Y_S1_MID  =  1.08
Y_T23_END =  0.36
Y_S4_END  = -0.36
Y_T56_END = -1.08
Y_S7_END  = -1.80
BUWAN_R   =  0.88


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


def overshoot_seg(p0, p1, ov=0.032):
    """Slightly overshoot straight chalk line ends by 2-3cm like authentic hand-drawn Filipino street tisa!"""
    v0 = Vector((p0[0], p0[1]))
    v1 = Vector((p1[0], p1[1]))
    d = v1 - v0
    if d.length < 1e-5:
        return [p0, p1]
    d.normalize()
    a = v0 - d * ov
    b = v1 + d * ov
    return [(a.x, a.y), (b.x, b.y)]


def add_chalk_polyline(bm, uv_layer, pts_2d, width=STROKE_W, z=BOARD_Z, wobble_amp=0.011, seed=1.0, closed=False):
    """Add an organically hand-wobbled powdery tisa street-chalk stroke ribbon with clean U/V [0..1] across width!"""
    pts = [Vector((p[0], p[1], z)) for p in pts_2d]
    if closed and len(pts) >= 3:
        pts.append(pts[0].copy())

    dense = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        seg_len = (b - a).length
        sub = max(2, int(round(seg_len / 0.10)))
        for k in range(sub):
            t = k / float(sub)
            dense.append(a.lerp(b, t))
    dense.append(pts[-1])

    n = len(dense)
    wobbled = []
    for i, p in enumerate(dense):
        u = i / float(max(1, n - 1))
        prev_p = dense[max(0, i - 1)]
        next_p = dense[min(n - 1, i + 1)]
        tang = next_p - prev_p
        tang.z = 0.0
        if tang.length < 1e-6:
            tang = Vector((1.0, 0.0, 0.0))
        else:
            tang.normalize()
        perp = Vector((-tang.y, tang.x, 0.0))
        env = math.sin(u * math.pi) if not closed else 1.0
        wob = wobble_amp * env * (
            0.65 * math.sin(i * 0.92 + seed * 3.7) +
            0.35 * math.cos(i * 1.65 - seed * 2.1)
        )
        wobbled.append((p + perp * wob, perp, u))

    rings = []
    for i, (p, perp, u) in enumerate(wobbled):
        press = 0.88 + 0.18 * math.sin(i * 0.78 + seed * 5.3)
        end_taper = 1.0
        if not closed:
            if i == 0 or i == n - 1:
                end_taper = 0.56
            elif i == 1 or i == n - 2:
                end_taper = 0.85
        hw = width * 0.5 * press * end_taper
        v0 = bm.verts.new(p - perp * hw)
        v1 = bm.verts.new(p + perp * hw)
        rings.append((v0, v1, u))

    for i in range(n - 1):
        a0, a1, u0 = rings[i]
        b0, b1, u1 = rings[i + 1]
        if (a0.co - b0.co).length < 1e-5 and (a1.co - b1.co).length < 1e-5:
            continue
        f = bm.faces.new((a0, b0, b1, a1))
        f.smooth = True
        f.loops[0][uv_layer].uv = (u0, 0.0)
        f.loops[1][uv_layer].uv = (u1, 0.0)
        f.loops[2][uv_layer].uv = (u1, 1.0)
        f.loops[3][uv_layer].uv = (u0, 1.0)


def add_chalk_digit(bm, uv_layer, digit, cx, cy, scale=0.24, width=0.046, z=BOARD_Z + 0.002):
    """Playful hand-drawn chalk numeral strokes oriented cleanly so Narda reads 1->7 looking downrange (-Y)!"""
    glyphs = {
        "1": [[(0.0, -0.45), (0.0, 0.45)], [(-0.18, 0.25), (0.0, 0.45)], [(-0.22, -0.45), (0.22, -0.45)]],
        "2": [[(-0.26, 0.24), (-0.12, 0.44), (0.14, 0.44), (0.26, 0.24), (0.18, 0.02), (-0.26, -0.44), (0.28, -0.44)]],
        "3": [[(-0.24, 0.34), (0.0, 0.45), (0.24, 0.30), (0.18, 0.06), (-0.06, 0.02), (0.22, -0.08), (0.26, -0.32), (0.0, -0.45), (-0.26, -0.34)]],
        "4": [[(0.16, -0.45), (0.16, 0.45), (-0.28, -0.06), (0.30, -0.06)]],
        "5": [[(0.24, 0.44), (-0.22, 0.44), (-0.24, 0.06), (0.08, 0.10), (0.26, -0.08), (0.22, -0.34), (0.0, -0.45), (-0.26, -0.34)]],
        "6": [[(0.20, 0.36), (-0.04, 0.45), (-0.24, 0.20), (-0.24, -0.24), (0.0, -0.45), (0.24, -0.26), (0.20, 0.02), (-0.04, 0.08), (-0.24, -0.06)]],
        "7": [[(-0.26, 0.44), (0.26, 0.44), (-0.12, -0.45)]],
    }
    strokes = glyphs.get(str(digit), [])
    for s_i, st in enumerate(strokes):
        # Facing -Y: player's RIGHT is -X, player's FORWARD (top of digit) is -Y!
        pts_w = [(cx - gx * scale, cy - gy * scale) for (gx, gy) in st]
        add_chalk_polyline(bm, uv_layer, pts_w, width=width, z=z, wobble_amp=0.004, seed=ord(str(digit)[0]) + s_i * 3.1)


def add_buwan_crescent_and_stars(bm, uv_layer, z=BOARD_Z + 0.002):
    """Draw a true double-curved chalk crescent moon + 4-pointed diamond star + tiny sparkle in Buwan/Langit!"""
    # Centered inside Buwan semi-circle (y = Y_S7_END .. Y_S7_END - BUWAN_R)
    # Looking downrange (-Y), player's LEFT is +X, player's RIGHT is -X
    mcx, mcy = 0.20, Y_S7_END - 0.42
    r_out = 0.22
    # Outer arc of crescent moon: from bottom-right horn (-50 deg) around left (+125 deg) to top-right horn (+215 deg)
    # Wait: let's build a classic charming crescent opening toward the star (-X, player's right)!
    # Outer arc sweeps from angle -55° (in local +X left / -Y up) through +180° (+X side? Wait: angle 0 = +X, 90 = +Y, 180 = -X, 270 = -Y)
    # Let's define crescent in player-readable 2D coords (px = right, py = up) and map via (mcx - px, mcy - py)!
    def to_w(px, py):
        return (mcx - px, mcy - py)

    # Outer moon back curve: from top tip (px=+0.08, py=+0.20) around left (px=-0.20, py=0) to bottom tip (px=+0.10, py=-0.19)
    outer_pts = []
    for i in range(15):
        t = i / 14.0
        ang = math.radians(64.0 + t * 230.0)  # 64 -> 294 deg (sweeps around left side!)
        outer_pts.append(to_w(math.cos(ang) * r_out, math.sin(ang) * r_out))
    add_chalk_polyline(bm, uv_layer, outer_pts, width=0.044, z=z, wobble_amp=0.003, seed=61.0)

    # Inner crescent curve connecting the SAME two sharp tips!
    p_top = (math.cos(math.radians(64.0)) * r_out, math.sin(math.radians(64.0)) * r_out)
    p_bot = (math.cos(math.radians(294.0)) * r_out, math.sin(math.radians(294.0)) * r_out)
    inner_pts = []
    for i in range(13):
        t = i / 12.0
        # Quadratic Bezier curving softly inward to the left so it forms a classic plump crescent moon!
        ctrl = (-0.09, 0.01)
        bx = (1 - t) ** 2 * p_top[0] + 2 * (1 - t) * t * ctrl[0] + t ** 2 * p_bot[0]
        by = (1 - t) ** 2 * p_top[1] + 2 * (1 - t) * t * ctrl[1] + t ** 2 * p_bot[1]
        inner_pts.append(to_w(bx, by))
    add_chalk_polyline(bm, uv_layer, inner_pts, width=0.036, z=z, wobble_amp=0.003, seed=63.0)

    # Playful 4-point concave diamond star to the right of the crescent moon (px > 0 -> world -X!)
    scx, scy = -0.22, Y_S7_END - 0.44
    def s_w(px, py):
        return (scx - px, scy - py)

    R_s = 0.18
    r_in = 0.052
    star_pts = [
        s_w(0.0, R_s),
        s_w(r_in, r_in),
        s_w(R_s, 0.0),
        s_w(r_in, -r_in),
        s_w(0.0, -R_s),
        s_w(-r_in, -r_in),
        s_w(-R_s, 0.0),
        s_w(-r_in, r_in),
    ]
    add_chalk_polyline(bm, uv_layer, star_pts, width=0.034, z=z, wobble_amp=0.002, seed=67.0, closed=True)

    # Tiny secondary twinkle star above & between moon and star!
    tcx, tcy = -0.02, Y_S7_END - 0.24
    add_chalk_polyline(bm, uv_layer, [(tcx - 0.075, tcy), (tcx + 0.075, tcy)], width=0.028, z=z, wobble_amp=0.002, seed=71.0)
    add_chalk_polyline(bm, uv_layer, [(tcx, tcy - 0.075), (tcx, tcy + 0.075)], width=0.028, z=z, wobble_amp=0.002, seed=73.0)


def build_full_piko_board_mesh(name="ME_FX_Piko_V3_FullChalkBoard"):
    """
    Build the authentic ~1.88m x 4.56m Filipino Piko (Hopscotch) street-chalk board centered on Square 4 (0, 0):
      Sq 1 -> Twin 2|3 -> Sq 4 (Origin X Anchor) -> Twin 5|6 -> Sq 7 -> Buwan/Langit Half-Moon + Crescent & Stars!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    hw1 = CELL_W * 0.5   # 0.45m
    hw2 = CELL_W         # 0.90m (twin total width = 1.80m!)

    lines = [
        # Square 1 (single center)
        [(-hw1, Y_S1_BACK), ( hw1, Y_S1_BACK)],
        [(-hw1, Y_S1_BACK), (-hw1, Y_S1_MID)],
        [( hw1, Y_S1_BACK), ( hw1, Y_S1_MID)],
        # Twin 2|3 top/bottom + outer walls + center divider
        [(-hw2, Y_S1_MID),  ( hw2, Y_S1_MID)],
        [(-hw2, Y_T23_END), ( hw2, Y_T23_END)],
        [(-hw2, Y_S1_MID),  (-hw2, Y_T23_END)],
        [( hw2, Y_S1_MID),  ( hw2, Y_T23_END)],
        [( 0.0, Y_S1_MID),  ( 0.0, Y_T23_END)],
        # Square 4 (CENTER ORIGIN Bahay square!)
        [(-hw1, Y_T23_END), (-hw1, Y_S4_END)],
        [( hw1, Y_T23_END), ( hw1, Y_S4_END)],
        # Twin 5|6 top/bottom + outer walls + center divider
        [(-hw2, Y_S4_END),  ( hw2, Y_S4_END)],
        [(-hw2, Y_T56_END), ( hw2, Y_T56_END)],
        [(-hw2, Y_S4_END),  (-hw2, Y_T56_END)],
        [( hw2, Y_S4_END),  ( hw2, Y_T56_END)],
        [( 0.0, Y_S4_END),  ( 0.0, Y_T56_END)],
        # Square 7 (single center leading into Buwan!)
        [(-hw1, Y_T56_END), (-hw1, Y_S7_END)],
        [( hw1, Y_T56_END), ( hw1, Y_S7_END)],
        [(-BUWAN_R, Y_S7_END), (BUWAN_R, Y_S7_END)],
    ]
    for idx, seg in enumerate(lines):
        ov = 0.026 + 0.010 * math.sin(idx * 2.3)
        add_chalk_polyline(bm, uv_layer, overshoot_seg(seg[0], seg[1], ov), width=STROKE_W, z=BOARD_Z, wobble_amp=0.011, seed=1.0 + idx * 1.7)

    # Buwan / Langit Semi-Circle Arch
    buwan_pts = [(math.cos(i / 28.0 * math.pi) * BUWAN_R, Y_S7_END - math.sin(i / 28.0 * math.pi) * BUWAN_R) for i in range(29)]
    add_chalk_polyline(bm, uv_layer, buwan_pts, width=STROKE_W * 1.10, z=BOARD_Z, wobble_amp=0.012, seed=42.0)

    # Inner double-chalk trim inside Buwan/Langit
    buwan_in = [(math.cos(i / 20.0 * math.pi) * (BUWAN_R - 0.13), Y_S7_END - math.sin(i / 20.0 * math.pi) * (BUWAN_R - 0.13)) for i in range(21)]
    add_chalk_polyline(bm, uv_layer, buwan_in, width=STROKE_W * 0.54, z=BOARD_Z + 0.001, wobble_amp=0.007, seed=49.0)

    # Authentic Crescent Moon + 4-Point Diamond Star + Twinkle inside Buwan!
    add_buwan_crescent_and_stars(bm, uv_layer, z=BOARD_Z + 0.002)

    # Hand-drawn Filipino street-chalk numerals 1..7 inside every cell!
    # Put '4' neatly in the upper-left corner of Square 4 so it never tangles with the glowing center 'X'!
    add_chalk_digit(bm, uv_layer, "1",  0.00, (Y_S1_BACK + Y_S1_MID) * 0.5)
    add_chalk_digit(bm, uv_layer, "2",  hw1,  (Y_S1_MID  + Y_T23_END) * 0.5)
    add_chalk_digit(bm, uv_layer, "3", -hw1,  (Y_S1_MID  + Y_T23_END) * 0.5)
    add_chalk_digit(bm, uv_layer, "4",  0.29, -0.22, scale=0.145, width=0.034)
    add_chalk_digit(bm, uv_layer, "5",  hw1,  (Y_S4_END  + Y_T56_END) * 0.5)
    add_chalk_digit(bm, uv_layer, "6", -hw1,  (Y_S4_END  + Y_T56_END) * 0.5)
    add_chalk_digit(bm, uv_layer, "7",  0.00, (Y_T56_END + Y_S7_END) * 0.5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_active_cell_glow_mesh(name="ME_FX_Piko_V3_ActiveCellGlow"):
    """
    Luminous Amber-Gold Active Anchor Frame + Bold Hand-Drawn Chalk 'X' centered EXACTLY at local (0, 0) (Square 4)!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw = CELL_W * 0.44   # 0.396m
    hl = CELL_L * 0.43   # 0.310m
    z  = BOARD_Z + 0.006

    # Glowing hand-drawn accent frame around active Square 4 (with charming corner overshoots!)
    sides = [
        ((-hw,  hl), ( hw,  hl)),
        (( hw,  hl), ( hw, -hl)),
        (( hw, -hl), (-hw, -hl)),
        ((-hw, -hl), (-hw,  hl)),
    ]
    for si, (a, b) in enumerate(sides):
        add_chalk_polyline(bm, uv_layer, overshoot_seg(a, b, 0.028), width=0.074, z=z, wobble_amp=0.009, seed=101.0 + si * 5)

    # Big energetic hand-sketched chalk 'X' dead-center at (0, 0) marking Narda's claimed Bahay square!
    add_chalk_polyline(bm, uv_layer, [(-hw * 0.66, -hl * 0.66), (hw * 0.66, hl * 0.66)], width=0.064, z=z + 0.002, wobble_amp=0.008, seed=107.0)
    add_chalk_polyline(bm, uv_layer, [(-hw * 0.66,  hl * 0.66), (hw * 0.66, -hl * 0.66)], width=0.064, z=z + 0.002, wobble_amp=0.008, seed=113.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_board_mist_veil_mesh(name="ME_FX_Piko_V3_BoardMistVeil"):
    """Low feather-soft undulating oval ground-mist blanket hugging cleanly beneath the 4.5m Piko court!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rx, ry = 1.48, 2.75
    cy = -0.44  # Centered longitudinally across [-2.68, +1.80]!
    rings = 8
    segs = 36
    vc = bm.verts.new(Vector((0.0, cy, 0.011)))
    ring_verts = []
    for r_i in range(1, rings + 1):
        rf = r_i / float(rings)
        rv = []
        for s_i in range(segs):
            th = (s_i / float(segs)) * 2.0 * math.pi
            x = math.cos(th) * rx * rf
            y = cy + math.sin(th) * ry * rf
            z = 0.011 + 0.016 * math.sin(rf * math.pi) * (0.6 + 0.4 * math.sin(th * 3.0))
            rv.append(bm.verts.new(Vector((x, y, z))))
        ring_verts.append((rv, rf))

    r0, rf0 = ring_verts[0]
    for s_i in range(segs):
        sn = (s_i + 1) % segs
        f = bm.faces.new((vc, r0[s_i], r0[sn])); f.smooth = True
        a0, a1 = (s_i / segs) * 2 * math.pi, (sn / segs) * 2 * math.pi
        f.loops[0][uv_layer].uv = (0.5, 0.5)
        f.loops[1][uv_layer].uv = (0.5 + 0.5 * rf0 * math.cos(a0), 0.5 + 0.5 * rf0 * math.sin(a0))
        f.loops[2][uv_layer].uv = (0.5 + 0.5 * rf0 * math.cos(a1), 0.5 + 0.5 * rf0 * math.sin(a1))

    for ri in range(len(ring_verts) - 1):
        ra, rfa = ring_verts[ri]
        rb, rfb = ring_verts[ri + 1]
        for s_i in range(segs):
            sn = (s_i + 1) % segs
            f = bm.faces.new((ra[s_i], rb[s_i], rb[sn], ra[sn])); f.smooth = True
            a0, a1 = (s_i / segs) * 2 * math.pi, (sn / segs) * 2 * math.pi
            f.loops[0][uv_layer].uv = (0.5 + 0.5 * rfa * math.cos(a0), 0.5 + 0.5 * rfa * math.sin(a0))
            f.loops[1][uv_layer].uv = (0.5 + 0.5 * rfb * math.cos(a0), 0.5 + 0.5 * rfb * math.sin(a0))
            f.loops[2][uv_layer].uv = (0.5 + 0.5 * rfb * math.cos(a1), 0.5 + 0.5 * rfb * math.sin(a1))
            f.loops[3][uv_layer].uv = (0.5 + 0.5 * rfa * math.cos(a1), 0.5 + 0.5 * rfa * math.sin(a1))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def build_taya_foul_ring_mesh(name="ME_FX_Piko_V3_TayaFoulRing"):
    """Vivid hand-sketched double-ring chalk 'TAYA!' Enemy Line-Step Foul Burst Ring + Bold X + Playful Burst Ticks!"""
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    z = 0.026

    # Bold inner hand-sketched chalk warning circle (r = 0.52m)
    ring_pts = [(math.cos(i / 28.0 * 2 * math.pi) * 0.52, math.sin(i / 28.0 * 2 * math.pi) * 0.52) for i in range(28)]
    add_chalk_polyline(bm, uv_layer, ring_pts, width=0.078, z=z, wobble_amp=0.015, seed=201.0, closed=True)

    # Dynamic 4-arc broken outer chalk shockwave ring (r = 0.72m) for unmistakable kinetic pop!
    for q in range(4):
        a_start = math.radians(q * 90.0 + 14.0)
        a_end   = math.radians(q * 90.0 + 76.0)
        arc = []
        for s in range(9):
            a = a_start + (s / 8.0) * (a_end - a_start)
            arc.append((math.cos(a) * 0.72, math.sin(a) * 0.72))
        add_chalk_polyline(bm, uv_layer, arc, width=0.054, z=z + 0.001, wobble_amp=0.011, seed=205.0 + q * 9)

    # Bold playful diagonal foul 'X' inside the ring
    add_chalk_polyline(bm, uv_layer, [(-0.33, -0.33), (0.33, 0.33)], width=0.068, z=z + 0.002, wobble_amp=0.008, seed=211.0)
    add_chalk_polyline(bm, uv_layer, [(-0.33,  0.33), (0.33, -0.33)], width=0.068, z=z + 0.002, wobble_amp=0.008, seed=217.0)

    # 4 playful chevron burst ticks radiating between the outer arcs!
    for k in range(4):
        ang = math.radians(k * 90.0)
        p0 = (math.cos(ang) * 0.64, math.sin(ang) * 0.64)
        p1 = (math.cos(ang) * 0.88, math.sin(ang) * 0.88)
        add_chalk_polyline(bm, uv_layer, [p0, p1], width=0.052, z=z + 0.001, wobble_amp=0.004, seed=225.0 + k * 7)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------------------
# Blender 5.3 EEVEE Materials (Powdery Street-Chalk + Ethereal Jade Mist!)
# ---------------------------------------------------------------------------
def make_piko_chalk_mat(name, base_rgb=(0.99, 0.97, 0.90), accent_rgb=(0.30, 0.94, 0.86), emit_strength=1.35, max_alpha=0.94):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = 'BLENDED'
    if hasattr(mat, "use_backface_culling"):
        mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()
    out  = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (740, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (420, 0)
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0

    tc  = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); sep.location = (-640, -160)
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    n_fine = nt.nodes.new("ShaderNodeTexNoise"); n_fine.location = (-620, 220)
    n_fine.inputs["Scale"].default_value = 26.0; n_fine.inputs["Detail"].default_value = 7.0; n_fine.inputs["Roughness"].default_value = 0.82
    nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])

    n_stroke = nt.nodes.new("ShaderNodeTexNoise"); n_stroke.location = (-620, 20)
    n_stroke.inputs["Scale"].default_value = 2.8; n_stroke.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], n_stroke.inputs["Vector"])

    n_mul = nt.nodes.new("ShaderNodeMath"); n_mul.operation = 'MULTIPLY'; n_mul.location = (-420, 140)
    nt.links.new(n_fine.outputs["Fac"], n_mul.inputs[0]); nt.links.new(n_stroke.outputs["Fac"], n_mul.inputs[1])

    n_map = nt.nodes.new("ShaderNodeMapRange"); n_map.location = (-240, 140)
    n_map.inputs["From Min"].default_value = 0.08; n_map.inputs["From Max"].default_value = 0.42
    n_map.inputs["To Min"].default_value = 0.42; n_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_mul.outputs["Value"], n_map.inputs["Value"])

    # Soft chalk-stroke cross-width feather (V: 0 -> 1 -> 0)
    rv = nt.nodes.new("ShaderNodeValToRGB"); rv.location = (-360, -220)
    rv.color_ramp.interpolation = 'B_SPLINE'
    ve = rv.color_ramp.elements
    ve[0].position = 0.00; ve[0].color = (0, 0, 0, 1)
    ve[1].position = 0.50; ve[1].color = (1, 1, 1, 1)
    v2 = rv.color_ramp.elements.new(1.00); v2.color = (0, 0, 0, 1)
    nt.links.new(sep.outputs["Y"], rv.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix"); mix_col.data_type = 'RGBA'; mix_col.location = (80, 160)
    mix_col.inputs["A"].default_value = (*accent_rgb, 1.0)
    mix_col.inputs["B"].default_value = (*base_rgb, 1.0)
    nt.links.new(n_map.outputs["Result"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (60, -100)
    nt.links.new(rv.outputs["Color"], m1.inputs[0]); nt.links.new(n_map.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (220, -100)
    m2.inputs[1].default_value = max_alpha
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_piko_mist_mat(name):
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
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (380, 0)
    bsdf.inputs["Roughness"].default_value = 0.85

    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-860, 0)
    vsub = nt.nodes.new("ShaderNodeVectorMath"); vsub.operation = 'DISTANCE'; vsub.location = (-600, -180)
    vsub.inputs[1].default_value = (0.5, 0.5, 0.0)
    nt.links.new(tc.outputs["UV"], vsub.inputs[0])

    r_fall = nt.nodes.new("ShaderNodeMapRange"); r_fall.location = (-360, -180)
    r_fall.inputs["From Min"].default_value = 0.12; r_fall.inputs["From Max"].default_value = 0.49
    r_fall.inputs["To Min"].default_value = 1.00; r_fall.inputs["To Max"].default_value = 0.00
    nt.links.new(vsub.outputs["Value"], r_fall.inputs["Value"])

    n_wisp = nt.nodes.new("ShaderNodeTexNoise"); n_wisp.location = (-600, 140)
    n_wisp.inputs["Scale"].default_value = 2.6; n_wisp.inputs["Detail"].default_value = 5.0; n_wisp.inputs["Distortion"].default_value = 1.1
    nt.links.new(tc.outputs["Object"], n_wisp.inputs["Vector"])

    w_map = nt.nodes.new("ShaderNodeMapRange"); w_map.location = (-360, 140)
    w_map.inputs["From Min"].default_value = 0.34; w_map.inputs["From Max"].default_value = 0.78
    w_map.inputs["To Min"].default_value = 0.00; w_map.inputs["To Max"].default_value = 1.00
    nt.links.new(n_wisp.outputs["Fac"], w_map.inputs["Value"])

    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (-120, 180)
    ce = cr.color_ramp.elements
    ce[0].position = 0.00; ce[0].color = (0.14, 0.64, 0.68, 1.0)
    ce[1].position = 0.75; ce[1].color = (0.34, 0.94, 0.86, 1.0)
    nt.links.new(r_fall.outputs["Result"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Emission Color"])
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.90

    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m1.location = (40, -100)
    nt.links.new(r_fall.outputs["Result"], m1.inputs[0]); nt.links.new(w_map.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; m2.location = (200, -100)
    m2.inputs[1].default_value = 0.34
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_piko_v3_review_scene():
    """Build C01_Narda_Skill1_Piko_BoardV3_Review.blend featuring Narda + real-scale 4.5m Piko Board + Enemy Taya Demo!"""
    base_blend = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C01_Narda/C01_Narda_Skill1_Piko.blend"
    out_blend  = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C01_Narda/C01_Narda_Skill1_Piko_BoardV3_Review.blend"

    bpy.ops.wm.open_mainfile(filepath=base_blend)

    # Hide old tiny V2 court + hard-edge V1/V2 rings & sharp polygon shards so V3 powdery chalk board reads cleanly!
    old_col = bpy.data.collections.get("COL_FX_Narda_Piko")
    if old_col:
        for o in list(old_col.objects):
            if any(k in o.name for k in [
                "HardLightGrid", "AnchorReticle", "AnchorPrismBeacon",
                "ArriveShockRing", "PrismShard", "KineticStreak"
            ]):
                o.hide_viewport = True
                o.hide_render = True

    col = clear_collection("COL_FX_Narda_PikoV3_Board")

    mat_board = make_piko_chalk_mat("MAT_FX_PikoV3_ChalkBoard", (0.99, 0.97, 0.90), (0.34, 0.94, 0.86), emit_strength=1.35, max_alpha=0.94)
    mat_cell  = make_piko_chalk_mat("MAT_FX_PikoV3_ActiveCell", (1.00, 0.78, 0.16), (1.00, 0.94, 0.62), emit_strength=2.25, max_alpha=0.97)
    mat_mist  = make_piko_mist_mat("MAT_FX_PikoV3_BoardMist")
    mat_taya  = make_piko_chalk_mat("MAT_FX_PikoV3_TayaFoul",   (1.00, 0.24, 0.06), (1.00, 0.70, 0.14), emit_strength=2.70, max_alpha=0.98)

    me_board = build_full_piko_board_mesh()
    me_cell  = build_active_cell_glow_mesh()
    me_mist  = build_board_mist_veil_mesh()
    me_taya  = build_taya_foul_ring_mesh()

    # Anchor board centered at Narda's landing zone (0, -3.80, 0.0) -> Square 4 (X) is dead-center under Narda!
    BOARD_ORIGIN = Vector((0.0, -3.80, 0.0))

    def link_obj(name, mesh, mat, loc):
        o = bpy.data.objects.new(name, mesh)
        col.objects.link(o)
        o.location = Vector(loc)
        o.data.materials.append(mat)
        if hasattr(o, "visible_shadow"):
            o.visible_shadow = False
        return o

    o_board = link_obj("FX_Piko_V3_FullChalkBoard", me_board, mat_board, BOARD_ORIGIN)
    o_cell  = link_obj("FX_Piko_V3_ActiveCellGlow", me_cell,  mat_cell,  BOARD_ORIGIN)
    o_mist  = link_obj("FX_Piko_V3_BoardMistVeil",  me_mist,  mat_mist,  BOARD_ORIGIN)

    # Place the playful "TAYA!" line-step foul ring cleanly on Twin Square 6 (clear of Narda's skirt!)
    taya_pos = BOARD_ORIGIN + Vector((-0.56, -0.78, 0.0))
    o_taya  = link_obj("FX_Piko_V3_TayaFoulRing",   me_taya,  mat_taya,  taya_pos)

    # Place Narda's pamato stone visibly resting on her claimed Square 4 Bahay!
    pamato = bpy.data.objects.get("SM_Prop_PikoStone_World")
    if pamato:
        if pamato.animation_data:
            pamato.animation_data.action = None
        pamato.hide_viewport = False
        pamato.hide_render = False
        pamato.location = BOARD_ORIGIN + Vector((0.20, 0.16, 0.024))
        pamato.scale = (1.35, 1.35, 1.35)

    # Position witness Jumong cleanly on Twin Square 6 and hide his orphaned floating slingshot!
    w_col = bpy.data.collections.get("COL_Target_Witness")
    if w_col:
        for wo in w_col.objects:
            if "Slingshot" in wo.name:
                wo.hide_viewport = True
                wo.hide_render = True
            elif wo.type == 'ARMATURE':
                if wo.animation_data:
                    wo.animation_data.action = None
                wo.location = taya_pos
                wo.rotation_euler = Euler((0.0, 0.0, math.radians(-148.0)), 'XYZ')

    # Local warm-jade Bahay glow over Square 4 + vivid coral-gold Taya flash under witness!
    for lname, lloc, lcol, lener in [
        ("LGT_PikoV3_BoardGlow", BOARD_ORIGIN + Vector((0.0, 0.0, 1.30)), (0.34, 0.96, 0.88), 95.0),
        ("LGT_PikoV3_TayaFlash", taya_pos + Vector((0.0, 0.0, 0.82)),     (1.00, 0.42, 0.12), 90.0),
    ]:
        ld = bpy.data.lights.new(lname, type='POINT')
        ld.color = lcol; ld.energy = lener; ld.shadow_soft_size = 0.55
        lo = bpy.data.objects.new(lname, ld)
        lo.location = lloc
        col.objects.link(lo)

    bpy.context.scene.frame_set(115)
    bpy.context.scene.render.engine = 'BLENDER_EEVEE'
    if hasattr(bpy.context.scene.view_settings, "view_transform"):
        bpy.context.scene.view_settings.view_transform = 'AgX'

    # Mesh Census across all 4 new V3 Piko Board assets!
    for ob in (o_board, o_cell, o_mist, o_taya):
        bm = bmesh.new(); bm.from_mesh(ob.data)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        degen = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        tris  = sum(len(f.verts) - 2 for f in bm.faces)
        bm.free()
        dims = [round(x, 3) for x in ob.dimensions]
        print(f"[MESH CENSUS] {ob.name:28s} tris={tris:4d} dims={dims} loose={loose} degen={degen}")
        assert (loose, degen) == (0, 0), f"Census failed on {ob.name}: loose={loose}, degen={degen}"

    bpy.ops.wm.save_as_mainfile(filepath=out_blend)
    print(f"[PIKO V3 BOARD SAVED] {out_blend}")
    return {"blend": out_blend}


if __name__ == "__main__":
    build_piko_v3_review_scene()
