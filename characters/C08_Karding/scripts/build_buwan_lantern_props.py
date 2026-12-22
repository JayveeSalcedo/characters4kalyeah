"""
Build Hero Props for C08 Karding's Ultimate: Seeker's Count (Tagu-Taguan — Option A: Maliwanag ang Buwan).
Blender 5.3 Data API + bmesh (100% manifold, quad-dominant, zero n-gons, strict Mesh Census verified).

Outputs:
  - /Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/SM_Prop_BuwanLantern.blend
  - Lookdev QA renders in scratch/karding_ult_props_qa/

Props created in COL_Ult_BuwanProps:
  1. SM_Prop_BuwanLantern      — Handcrafted Filipino Parol-inspired Full Moon Lantern (0.42m dia):
                                 translucent glowing papel-de-hapon moon orb + 5-point bamboo star cage +
                                 equatorial tie ring + top suspension loop.
  2. SM_Prop_BuwanGarland      — Overhead arched twine string with 5 plump beveled golden paper stars.
  3. SM_Prop_BuwanDropStars    — Twin hanging twine cords with 2 plump golden paper stars below the moon.
  4. SM_Prop_ChalkNum_3 / 2 / 1 — Hand-drawn glowing plump 3D chalk numerals (matching Option A arc).
  5. SM_Prop_ChalkArrow_32 / 21 — Hand-drawn curved chalk countdown arrows (3 -> 2 -> 1).
  6. SM_Prop_DominoMaskCrest   — Beveled superhero domino-mask silhouette with eyeholes, twine ties & star.
  7. SM_Prop_SparkleStar4      — Crisp watertight concave 4-point Pixar sparkle star.

Blender 5.3 APIs used:
  - scene.render.engine = 'BLENDER_EEVEE'
  - mesh.set_sharp_from_angle(angle=...)
  - bpy.data + bmesh (zero UI-polling mesh ops)
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

MM = 0.001
OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/SM_Prop_BuwanLantern.blend"
OUT_QA_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_ult_props_qa"

# Named dimensional constants (metres)
MOON_RADIUS = 0.205
BAMBOO_RIB_RADIUS = 0.0085
TWINE_RADIUS = 0.0032
STAR_GARLAND_RADIUS = 0.044
STAR_DROP_RADIUS = 0.036
CHALK_STROKE_RADIUS = 0.0145
MASK_WIDTH = 0.36
MASK_HEIGHT = 0.14


# ---------------------------------------------------------------------------
# Clean Closed Manifold bmesh Primitives (Zero N-gons, Zero Non-Manifold!)
# ---------------------------------------------------------------------------

def add_tube_polyline(bm, pts, radius, segs=10, closed_loop=False, cap_ends=True, taper_tips=0.0):
    """
    Sweep a clean closed circular quad-tube along a 3D polyline using parallel-transport frames.
    When closed_loop=False and cap_ends=True, adds smooth quad/tri hemispherical dome caps (zero n-gons!).
    """
    n = len(pts)
    if n < 2:
        return
    vecs = [Vector(p) for p in pts]

    # Compute tangents
    tangs = []
    for i in range(n):
        if closed_loop:
            t = vecs[(i + 1) % n] - vecs[(i - 1) % n]
        elif i == 0:
            t = vecs[1] - vecs[0]
        elif i == n - 1:
            t = vecs[-1] - vecs[-2]
        else:
            t = vecs[i + 1] - vecs[i - 1]
        tangs.append(t.normalized() if t.length > 1e-7 else Vector((0, 0, 1)))

    # Initial frame
    t0 = tangs[0]
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.92 else Vector((1, 0, 0))
    nrm = (ref - t0 * ref.dot(t0)).normalized()
    binrm = t0.cross(nrm).normalized()

    frames = [(nrm.copy(), binrm.copy())]
    for i in range(1, n):
        q = tangs[i - 1].rotation_difference(tangs[i])
        nrm = (q @ nrm).normalized()
        # Re-orthogonalize
        nrm = (nrm - tangs[i] * nrm.dot(tangs[i])).normalized()
        binrm = tangs[i].cross(nrm).normalized()
        frames.append((nrm.copy(), binrm.copy()))

    rings = []
    for i, p in enumerate(vecs):
        u = i / max(1, n - 1)
        if isinstance(radius, (list, tuple)):
            r = radius[i]
        else:
            tip_mul = 1.0
            if taper_tips > 0.0 and not closed_loop:
                edge_d = min(u, 1.0 - u)
                if edge_d < taper_tips:
                    tip_mul = 0.55 + 0.45 * (edge_d / taper_tips)
            r = radius * tip_mul
        nn, bb = frames[i]
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            co = p + (nn * math.cos(a) + bb * math.sin(a)) * r
            ring.append(bm.verts.new(co))
        rings.append(ring)

    # Connect rings with clean quads
    loop_count = n if closed_loop else n - 1
    for i in range(loop_count):
        r0 = rings[i]
        r1 = rings[(i + 1) % n]
        for s in range(segs):
            s_next = (s + 1) % segs
            bm.faces.new((r0[s], r0[s_next], r1[s_next], r1[s]))

    # Smooth dome end-caps (quads + final tri fan to pole -> 100% manifold, zero n-gons!)
    if not closed_loop and cap_ends:
        for end_idx, sign in ((0, -1.0), (n - 1, 1.0)):
            r_end = radius[end_idx] if isinstance(radius, (list, tuple)) else radius * (0.55 if taper_tips > 0.0 else 1.0)
            p_end = vecs[end_idx]
            t_end = tangs[end_idx] * sign
            nn, bb = frames[end_idx]
            # Mid dome ring
            mid_ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                co = p_end + t_end * (r_end * 0.58) + (nn * math.cos(a) + bb * math.sin(a)) * (r_end * 0.65)
                mid_ring.append(bm.verts.new(co))
            pole = bm.verts.new(p_end + t_end * (r_end * 0.92))
            base_ring = rings[end_idx]
            for s in range(segs):
                sn = (s + 1) % segs
                if sign > 0:
                    bm.faces.new((base_ring[s], base_ring[sn], mid_ring[sn], mid_ring[s]))
                    bm.faces.new((mid_ring[s], mid_ring[sn], pole))
                else:
                    bm.faces.new((base_ring[sn], base_ring[s], mid_ring[s], mid_ring[sn]))
                    bm.faces.new((mid_ring[sn], mid_ring[s], pole))


def add_plump_star(bm, center, outer_r, inner_r, thickness, points=5, rot_euler=(0.0, 0.0, 0.0)):
    """
    Create a plump, rounded, watertight 3D stylized star (front/back pillowed poles + beveled rim,
    100% quads/tris, zero n-gons!). Star lies in XZ plane facing -Y (front) by default.
    """
    rot_m = Euler(rot_euler, "XYZ").to_matrix()
    c = Vector(center)
    n_ring = points * 2
    half_t = thickness * 0.5

    # Build 3 rings (front bevel, mid outer rim, back bevel) + front/back pillowed center hubs
    ring_f = []
    ring_m = []
    ring_b = []
    for i in range(n_ring):
        # Start with point straight UP (+Z)
        a = math.pi * 0.5 + 2.0 * math.pi * i / n_ring
        r = outer_r if i % 2 == 0 else inner_r
        px = math.cos(a) * r
        pz = math.sin(a) * r
        # Pillowed bevel profile
        v_f = c + rot_m @ Vector((px * 0.86, -half_t * 0.85, pz * 0.86))
        v_m = c + rot_m @ Vector((px, 0.0, pz))
        v_b = c + rot_m @ Vector((px * 0.86, half_t * 0.85, pz * 0.86))
        ring_f.append(bm.verts.new(v_f))
        ring_m.append(bm.verts.new(v_m))
        ring_b.append(bm.verts.new(v_b))

    pole_f = bm.verts.new(c + rot_m @ Vector((0.0, -half_t * 1.35, 0.0)))
    pole_b = bm.verts.new(c + rot_m @ Vector((0.0, half_t * 1.35, 0.0)))

    for i in range(n_ring):
        inext = (i + 1) % n_ring
        # Front face fan
        bm.faces.new((pole_f, ring_f[inext], ring_f[i]))
        # Front bevel quad
        bm.faces.new((ring_f[i], ring_f[inext], ring_m[inext], ring_m[i]))
        # Back bevel quad
        bm.faces.new((ring_m[i], ring_m[inext], ring_b[inext], ring_b[i]))
        # Back face fan
        bm.faces.new((pole_b, ring_b[i], ring_b[inext]))


def add_small_sphere(bm, center, radius, segs=10, rings=6):
    mat = Matrix.Translation(Vector(center))
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius, matrix=mat)


def finalize_mesh(name, bm, col, mat_or_mats=None, smooth_angle_deg=55.0):
    """Recalculate outward normals, assign materials, create object cleanly."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    # Smooth shading + Blender 5.3 sharp angle helper
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.set_sharp_from_angle(angle=math.radians(smooth_angle_deg))

    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    if mat_or_mats:
        if isinstance(mat_or_mats, (list, tuple)):
            for m in mat_or_mats:
                obj.data.materials.append(m)
        else:
            obj.data.materials.append(mat_or_mats)
    return obj


# ---------------------------------------------------------------------------
# Materials (Pixar x Overwatch Warm Handcrafted AgX Shaders)
# ---------------------------------------------------------------------------

def create_ult_materials():
    mats = {}

    # 1. Warm Papel-de-Hapon Glowing Moon Paper (AgX-calibrated rich Honey-Gold glow!)
    m_paper = bpy.data.materials.new("MAT_Ult_BuwanPaper")
    m_paper.use_nodes = True
    nt = m_paper.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Emission Strength"].default_value = 2.6

    # Soft paper fiber + warm moon crater variation
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 4.0
    noise.inputs["Roughness"].default_value = 0.58

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.22
    ramp.color_ramp.elements[0].color = (1.0, 0.48, 0.04, 1.0)   # rich warm lantern amber
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (1.0, 0.80, 0.24, 1.0)   # warm honey moonlight center

    # Fresnel edge warming (amber edge -> golden core!)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    mix_rim = nt.nodes.new("ShaderNodeMix")
    mix_rim.data_type = "RGBA"
    mix_rim.inputs[7].default_value = (1.0, 0.42, 0.02, 1.0)

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(lw.outputs["Facing"], mix_rim.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix_rim.inputs[6])
    nt.links.new(mix_rim.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(mix_rim.outputs[2], bsdf.inputs["Emission Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["paper"] = m_paper

    # 2. Handcrafted Toasted Bamboo / Kraft Cardboard Parol Frame
    m_bamboo = bpy.data.materials.new("MAT_Ult_BuwanBamboo")
    m_bamboo.use_nodes = True
    nt = m_bamboo.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.46, 0.22, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.52
    bsdf.inputs["Emission Color"].default_value = (0.72, 0.34, 0.07, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["bamboo"] = m_bamboo

    # 3. Cream Twine Cord
    m_twine = bpy.data.materials.new("MAT_Ult_BuwanTwine")
    m_twine.use_nodes = True
    nt = m_twine.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.78, 0.42, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.72
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.76, 0.28, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.65
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["twine"] = m_twine

    # 4. Glowing Golden Paper Cutout Stars (Rich Honey-Gold under AgX!)
    m_star = bpy.data.materials.new("MAT_Ult_GoldPaperStar")
    m_star.use_nodes = True
    nt = m_star.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.64, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.38
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.62, 0.06, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.4
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["gold_star"] = m_star

    # 5. Glowing Street Chalk (Warm Golden-Cream Chalk Glow under AgX!)
    m_chalk = bpy.data.materials.new("MAT_Ult_ChalkGlow")
    m_chalk.use_nodes = True
    nt = m_chalk.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.80, 0.28, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.74, 0.16, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.8
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["chalk"] = m_chalk

    # 6. Floating Superhero Domino Mask Crest (Glowing Warm Amber-Gold Emblem!)
    m_mask = bpy.data.materials.new("MAT_Ult_DominoMaskCrest")
    m_mask.use_nodes = True
    nt = m_mask.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.70, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.35
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.66, 0.08, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 3.2
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["mask_crest"] = m_mask

    # 7. Crisp Sparkle Star Mote
    m_sparkle = bpy.data.materials.new("MAT_Ult_StarSparkle")
    m_sparkle.use_nodes = True
    nt = m_sparkle.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.88, 0.42, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.82, 0.24, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 4.2
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mats["sparkle"] = m_sparkle

    return mats


# ---------------------------------------------------------------------------
# Prop 1: SM_Prop_BuwanLantern (Filipino Parol-Inspired Full Moon Lantern)
# ---------------------------------------------------------------------------

def build_buwan_lantern(col, mats):
    bm = bmesh.new()

    # Material slot 0 = glowing paper orb, slot 1 = toasted bamboo parol frame, slot 2 = twine ties
    # A. Glowing Papel-de-Hapon Moon Orb (32x20 clean quad-dominant sphere w/ gentle handcrafted lantern scalloping)
    ret = bmesh.ops.create_uvsphere(bm, u_segments=30, v_segments=18, radius=MOON_RADIUS)
    for v in ret["verts"]:
        # Gentle 5-lobe parol paper tension ripple so it feels stretched over bamboo ribs!
        ang = math.atan2(v.co.z, v.co.x)
        r_xz = math.hypot(v.co.x, v.co.z)
        lobe = 1.0 + 0.022 * math.cos(5.0 * ang) * (r_xz / MOON_RADIUS)
        v.co.x *= lobe
        v.co.z *= lobe
        # Slightly pillowed disk-lantern depth (88% depth on Y so it reads richly in 3D from every angle!)
        v.co.y *= 0.88
    for f in bm.faces:
        f.material_index = 0

    def tag_new_faces(prev_count, mat_idx):
        bm.faces.ensure_lookup_table()
        for f in list(bm.faces)[prev_count:]:
            f.material_index = mat_idx

    # B. Outer Bamboo Parol Star-Cage (front & back 5-pointed star outlines + 5 spokes + outer hoop!)
    R_cage = MOON_RADIUS * 1.035
    outer_pts_2d = []
    inner_pts_2d = []
    for k in range(5):
        a_out = math.pi * 0.5 + 2.0 * math.pi * k / 5.0
        a_in = a_out + math.pi / 5.0
        outer_pts_2d.append((math.cos(a_out) * R_cage, math.sin(a_out) * R_cage))
        inner_pts_2d.append((math.cos(a_in) * (R_cage * 0.52), math.sin(a_in) * (R_cage * 0.52)))

    # 1. Outer circular bamboo rim hugging XZ circumference
    prev_f = len(bm.faces)
    hoop_pts = []
    n_hoop = 30
    for i in range(n_hoop):
        a = 2.0 * math.pi * i / n_hoop
        hoop_pts.append(Vector((math.cos(a) * R_cage, 0.0, math.sin(a) * R_cage)))
    add_tube_polyline(bm, hoop_pts, BAMBOO_RIB_RADIUS * 1.05, segs=8, closed_loop=True)

    # 2. Front & Back 5-Pointed Filipino Parol Star Ribs curving snugly over the pillowed moon paper!
    for y_sign in (-1.0, 1.0):
        # 5 radial bamboo ribs from center apex out to the 5 star tips on the hoop!
        apex = Vector((0.0, y_sign * MOON_RADIUS * 0.90, 0.0))
        for k in range(5):
            ox, oz = outer_pts_2d[k]
            tip = Vector((ox, 0.0, oz))
            rib_pts = []
            for s in range(7):
                t = s / 6.0
                # Follow spherical surface arc cleanly outside the paper orb
                p = apex.lerp(tip, t)
                # Push slightly outward onto ellipsoid surface
                nx = p.x / R_cage
                ny = p.y / (R_cage * 0.90)
                nz = p.z / R_cage
                mag = math.sqrt(nx * nx + ny * ny + nz * nz)
                if mag > 1e-5:
                    p = Vector((nx / mag * R_cage, ny / mag * R_cage * 0.90, nz / mag * R_cage))
                rib_pts.append(p)
            add_tube_polyline(bm, rib_pts, BAMBOO_RIB_RADIUS * 0.85, segs=8, closed_loop=False, cap_ends=True)

        # Classic inner pentagram / 5-point Parol star ribs projected smoothly ONTO the outer ellipsoid shell!
        def project_shell(pt_3d, y_sgn):
            # Project onto pillowed outer bamboo shell (R_cage * 1.015) so every bamboo segment hugs cleanly outside paper!
            Rx = R_cage * 1.015
            Ry = R_cage * 0.915
            Rz = R_cage * 1.015
            r2 = (pt_3d.x / Rx) ** 2 + (pt_3d.z / Rz) ** 2
            y_surf = y_sgn * Ry * math.sqrt(max(0.015, 1.0 - min(0.985, r2)))
            return Vector((pt_3d.x, y_surf, pt_3d.z))

        star_verts_2d = []
        for k in range(5):
            star_verts_2d.append(outer_pts_2d[k])
            star_verts_2d.append(inner_pts_2d[k])

        # Sweep each of the 10 star edges with 6 curved surface-hugging samples (100% visible proud bamboo Parol star!)
        for idx in range(10):
            x0, z0 = star_verts_2d[idx]
            x1, z1 = star_verts_2d[(idx + 1) % 10]
            seg_pts = []
            for s in range(7):
                t = s / 6.0
                px = x0 + (x1 - x0) * t
                pz = z0 + (z1 - z0) * t
                seg_pts.append(project_shell(Vector((px, 0.0, pz)), y_sign))
            add_tube_polyline(bm, seg_pts, BAMBOO_RIB_RADIUS * 0.80, segs=8, closed_loop=False, cap_ends=True)

    # 3. Top suspension eyelet loop (to hang from the starlight twine!)
    loop_pts = []
    for i in range(14):
        a = 2.0 * math.pi * i / 14.0
        loop_pts.append(Vector((math.cos(a) * 0.024, 0.0, R_cage + 0.022 + math.sin(a) * 0.024)))
    add_tube_polyline(bm, loop_pts, BAMBOO_RIB_RADIUS * 0.65, segs=8, closed_loop=True)
    tag_new_faces(prev_f, 1)

    # 4. Cute cream twine wrap knots at top, bottom & center hubs!
    prev_f = len(bm.faces)
    add_small_sphere(bm, (0.0, 0.0, R_cage + 0.002), 0.014, segs=10, rings=6)
    add_small_sphere(bm, (0.0, -MOON_RADIUS * 0.90, 0.0), 0.015, segs=10, rings=6)
    add_small_sphere(bm, (0.0,  MOON_RADIUS * 0.90, 0.0), 0.015, segs=10, rings=6)
    tag_new_faces(prev_f, 2)

    obj = finalize_mesh("SM_Prop_BuwanLantern", bm, col, [mats["paper"], mats["bamboo"], mats["twine"]], smooth_angle_deg=55.0)
    return obj


# ---------------------------------------------------------------------------
# Prop 2 & 3: Overhead Star Garland & Twin Dangling Stars (Option A Signature!)
# ---------------------------------------------------------------------------

def build_buwan_garland_and_drops(col, mats):
    # A. Overhead Curved Twine Garland + 5 Plump Golden 5-Point Paper Stars
    bm = bmesh.new()

    # Main graceful draped twine cord arching across X = [-0.52 .. +0.52], Z dipping gracefully near lantern top!
    cord_pts = []
    for i in range(21):
        u = -1.0 + 2.0 * i / 20.0
        x = u * 0.54
        z = 0.25 + 0.095 * (u * u)  # warm swooping festoon arch!
        y = 0.04 * (u * u)
        cord_pts.append(Vector((x, y, z)))
    add_tube_polyline(bm, cord_pts, TWINE_RADIUS, segs=8, closed_loop=False, cap_ends=True)

    # 5 short vertical hanger strings (left far, left near, right near, right far — framing the Moon Lantern!)
    star_specs = [
        (-0.44, 0.025, 0.20, 0.042, 12.0),
        (-0.26, 0.010, 0.16, 0.048, -8.0),
        ( 0.26, 0.010, 0.16, 0.048,  8.0),
        ( 0.44, 0.025, 0.20, 0.042, -12.0),
    ]
    for sx, sy, sz, sr, tilt_deg in star_specs:
        u = sx / 0.54
        top_z = 0.25 + 0.095 * (u * u)
        top_y = 0.04 * (u * u)
        add_tube_polyline(bm, [Vector((sx, top_y, top_z)), Vector((sx, sy, sz + sr * 0.72))], TWINE_RADIUS * 0.85, segs=6, cap_ends=True)

    # Center hanger down to Moon Lantern top loop
    add_tube_polyline(bm, [Vector((0.0, 0.0, 0.34)), Vector((0.0, 0.0, MOON_RADIUS * 1.035 + 0.042))], TWINE_RADIUS * 1.1, segs=8, cap_ends=True)

    for f in bm.faces:
        f.material_index = 0

    prev_f = len(bm.faces)
    for sx, sy, sz, sr, tilt_deg in star_specs:
        add_plump_star(bm, (sx, sy, sz), outer_r=sr, inner_r=sr * 0.45, thickness=sr * 0.32, points=5,
                       rot_euler=(0.0, math.radians(tilt_deg), 0.0))
    bm.faces.ensure_lookup_table()
    for f in list(bm.faces)[prev_f:]:
        f.material_index = 1

    garland = finalize_mesh("SM_Prop_BuwanGarland", bm, col, [mats["twine"], mats["gold_star"]], smooth_angle_deg=48.0)

    # B. Twin Dangling Paper Stars hanging right below the Moon Lantern (matching Option A!)
    bm_d = bmesh.new()
    drop_specs = [
        (-0.115, -0.01, -0.32, 0.042, -10.0),
        ( 0.115, -0.01, -0.34, 0.042,  10.0),
    ]
    for sx, sy, sz, sr, tilt_deg in drop_specs:
        attach_z = -math.sqrt(max(0.01, (MOON_RADIUS * 1.02) ** 2 - sx * sx))
        add_tube_polyline(bm_d, [Vector((sx, 0.0, attach_z)), Vector((sx, sy, sz + sr * 0.75))], TWINE_RADIUS * 0.85, segs=6, cap_ends=True)
    for f in bm_d.faces:
        f.material_index = 0

    prev_f = len(bm_d.faces)
    for sx, sy, sz, sr, tilt_deg in drop_specs:
        add_plump_star(bm_d, (sx, sy, sz), outer_r=sr, inner_r=sr * 0.45, thickness=sr * 0.34, points=5,
                       rot_euler=(0.0, math.radians(tilt_deg), 0.0))
    bm_d.faces.ensure_lookup_table()
    for f in list(bm_d.faces)[prev_f:]:
        f.material_index = 1

    drops = finalize_mesh("SM_Prop_BuwanDropStars", bm_d, col, [mats["twine"], mats["gold_star"]], smooth_angle_deg=48.0)
    return garland, drops


# ---------------------------------------------------------------------------
# Prop 4 & 5: Hand-Drawn Glowing 3D Chalk Numerals ("3", "2", "1") & Arrows
# ---------------------------------------------------------------------------

def sample_cubic_bezier(p0, p1, p2, p3, steps=14):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        p = (Vector(p0) * (mt ** 3)
             + Vector(p1) * (3.0 * mt * mt * t)
             + Vector(p2) * (3.0 * mt * t * t)
             + Vector(p3) * (t ** 3))
        pts.append(p)
    return pts


def build_chalk_numerals_and_arrows(col, mats):
    objs = {}
    R = CHALK_STROKE_RADIUS

    # Numerals live in XZ plane facing -Y (centered around local origin, height ~0.17m!)
    # "3" — bubbly hand-drawn chalk double curve
    bm3 = bmesh.new()
    top3 = sample_cubic_bezier((-0.045, 0, 0.055), (0.015, 0, 0.095), (0.068, 0, 0.068), (0.048, 0, 0.022), 10)
    mid3 = sample_cubic_bezier((0.048, 0, 0.022), (0.036, 0, 0.004), (0.012, 0, 0.002), (-0.012, 0, 0.004), 6)
    bot3 = sample_cubic_bezier((-0.012, 0, 0.004), (0.060, 0, 0.002), (0.072, 0, -0.055), (0.028, 0, -0.078), 10)
    tail3 = sample_cubic_bezier((0.028, 0, -0.078), (-0.008, 0, -0.092), (-0.042, 0, -0.080), (-0.052, 0, -0.056), 6)
    pts3 = top3 + mid3[1:] + bot3[1:] + tail3[1:]
    add_tube_polyline(bm3, pts3, R, segs=10, cap_ends=True, taper_tips=0.06)
    objs["3"] = finalize_mesh("SM_Prop_ChalkNum_3", bm3, col, mats["chalk"])

    # "2" — playful arched chalk "2"
    bm2 = bmesh.new()
    arch2 = sample_cubic_bezier((-0.048, 0, 0.044), (-0.034, 0, 0.096), (0.054, 0, 0.096), (0.050, 0, 0.034), 12)
    diag2 = sample_cubic_bezier((0.050, 0, 0.034), (0.044, 0, -0.008), (-0.012, 0, -0.044), (-0.054, 0, -0.078), 10)
    base2 = sample_cubic_bezier((-0.054, 0, -0.078), (-0.014, 0, -0.082), (0.026, 0, -0.076), (0.058, 0, -0.078), 8)
    pts2 = arch2 + diag2[1:] + base2[1:]
    add_tube_polyline(bm2, pts2, R, segs=10, cap_ends=True, taper_tips=0.06)
    objs["2"] = finalize_mesh("SM_Prop_ChalkNum_2", bm2, col, mats["chalk"])

    # "1" — cute chalk "1" with top flag serif & slightly tilted base foot
    bm1 = bmesh.new()
    flag1 = [Vector((-0.036, 0, 0.048)), Vector((-0.012, 0, 0.068)), Vector((0.008, 0, 0.082))]
    stem1 = [Vector((0.008, 0, 0.082)), Vector((0.006, 0, 0.025)), Vector((0.004, 0, -0.028)), Vector((0.004, 0, -0.078))]
    add_tube_polyline(bm1, flag1 + stem1[1:], R * 1.05, segs=10, cap_ends=True, taper_tips=0.05)
    # Separate tiny bottom chalk serif (cleanly offset slightly or overlapping smoothly as separate closed tube)
    foot1 = [Vector((-0.036, 0, -0.078)), Vector((0.004, 0, -0.078)), Vector((0.044, 0, -0.078))]
    add_tube_polyline(bm1, foot1, R * 0.90, segs=10, cap_ends=True, taper_tips=0.08)
    objs["1"] = finalize_mesh("SM_Prop_ChalkNum_1", bm1, col, mats["chalk"])

    # Curved Chalk Countdown Arrows (arcing cleanly from 3 -> 2 and 2 -> 1!)
    def make_arrow(name, arc_pts, head_dir):
        bm_a = bmesh.new()
        add_tube_polyline(bm_a, arc_pts, R * 0.56, segs=8, cap_ends=True, taper_tips=0.10)
        tip = Vector(arc_pts[-1])
        hd = Vector(head_dir).normalized()
        perp = Vector((-hd.z, 0.0, hd.x)).normalized()
        wing_len = 0.038
        p_w1 = tip - hd * wing_len + perp * (wing_len * 0.62)
        p_w2 = tip - hd * wing_len - perp * (wing_len * 0.62)
        add_tube_polyline(bm_a, [p_w1, tip, p_w2], R * 0.52, segs=8, cap_ends=True, taper_tips=0.12)
        return finalize_mesh(name, bm_a, col, mats["chalk"])

    # Arrow 3 -> 2 (curving up-right in XZ plane)
    a32 = sample_cubic_bezier((-0.085, 0, -0.045), (-0.065, 0, 0.020), (-0.010, 0, 0.058), (0.068, 0, 0.062), 10)
    objs["arrow_32"] = make_arrow("SM_Prop_ChalkArrow_32", a32, a32[-1] - a32[-2])

    # Arrow 2 -> 1 (curving down-right in XZ plane)
    a21 = sample_cubic_bezier((-0.068, 0, 0.062), (0.010, 0, 0.058), (0.065, 0, 0.020), (0.085, 0, -0.045), 10)
    objs["arrow_21"] = make_arrow("SM_Prop_ChalkArrow_21", a21, a21[-1] - a21[-2])

    return objs


# ---------------------------------------------------------------------------
# Prop 6: SM_Prop_DominoMaskCrest (Glowing Superhero Mask Emblem + Star!)
# ---------------------------------------------------------------------------

def build_domino_mask_crest(col, mats):
    """
    Build a crisp, expressive, 100% manifold superhero domino-mask silhouette matching Option A:
    constructed as a thick rounded glowing frame tracing the outer swooping domino mask contour +
    two clean arched eye-rings + center nose bridge + playful twin twine-tie ribbons + twinkling 4-point star!
    """
    bm = bmesh.new()
    R_rim = 0.0135

    # 1. Outer classic superhero domino-mask loop (smooth Catmull-Rom upsampled for buttery Pixar curves!)
    right_half = [
        (0.000,  0.032),
        (0.048,  0.052),
        (0.115,  0.066),
        (0.174,  0.072),
        (0.184,  0.036),
        (0.160, -0.014),
        (0.118, -0.048),
        (0.062, -0.050),
        (0.024, -0.026),
        (0.000, -0.014),
    ]
    ctrl_pts = [Vector((x, 0.0, z)) for x, z in right_half]
    for x, z in reversed(right_half[1:-1]):
        ctrl_pts.append(Vector((-x, 0.0, z)))
    # Smooth closed Catmull-Rom spline (3x subdivision -> 54 velvety smooth curve points!)
    outer_pts = []
    nc = len(ctrl_pts)
    for i in range(nc):
        p0 = ctrl_pts[(i - 1) % nc]
        p1 = ctrl_pts[i]
        p2 = ctrl_pts[(i + 1) % nc]
        p3 = ctrl_pts[(i + 2) % nc]
        for s in range(3):
            t = s / 3.0
            t2 = t * t
            t3 = t2 * t
            pt = 0.5 * ((2.0 * p1)
                        + (-p0 + p2) * t
                        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3)
            outer_pts.append(pt)
    add_tube_polyline(bm, outer_pts, R_rim * 1.12, segs=10, closed_loop=True)

    # 2. Inner playful tilted almond eye-rings (left & right!) for unmistakable "MASK" readability through walls!
    for sx in (-1.0, 1.0):
        eye_pts = []
        n_e = 18
        for i in range(n_e):
            a = 2.0 * math.pi * i / n_e
            # Tilted cheeky superhero almond eye opening
            ex = math.cos(a) * 0.044
            ez = math.sin(a) * 0.022
            # Tilt outer corner upward by 14 deg
            ang_t = math.radians(14.0 * sx)
            rx = ex * math.cos(ang_t) - ez * math.sin(ang_t)
            rz = ex * math.sin(ang_t) + ez * math.cos(ang_t)
            eye_pts.append(Vector((sx * 0.082 + rx, 0.0, 0.008 + rz)))
        add_tube_polyline(bm, eye_pts, R_rim * 0.78, segs=8, closed_loop=True)

    # 3. Playful fluttering twine-tie ribbons on the right wing (matching Option A!)
    tie1 = sample_cubic_bezier((0.172, 0.0, 0.056), (0.205, 0.0, 0.074), (0.228, 0.0, 0.098), (0.246, 0.0, 0.118), 8)
    tie2 = sample_cubic_bezier((0.172, 0.0, 0.050), (0.212, 0.0, 0.046), (0.238, 0.0, 0.056), (0.258, 0.0, 0.070), 8)
    add_tube_polyline(bm, tie1, R_rim * 0.50, segs=8, cap_ends=True, taper_tips=0.15)
    add_tube_polyline(bm, tie2, R_rim * 0.48, segs=8, cap_ends=True, taper_tips=0.15)

    # 4. Twinkling 4-point Pixar star sparkle perched at top-right corner!
    add_plump_star(bm, (0.205, 0.0, 0.105), outer_r=0.036, inner_r=0.011, thickness=0.014, points=4)

    obj = finalize_mesh("SM_Prop_DominoMaskCrest", bm, col, mats["mask_crest"])
    return obj


# ---------------------------------------------------------------------------
# Prop 7: SM_Prop_SparkleStar4 (Concave 4-Point Pixar Star Mote)
# ---------------------------------------------------------------------------

def build_sparkle_star4(col, mats):
    bm = bmesh.new()
    add_plump_star(bm, (0.0, 0.0, 0.0), outer_r=0.055, inner_r=0.015, thickness=0.018, points=4)
    return finalize_mesh("SM_Prop_SparkleStar4", bm, col, mats["sparkle"])


# ---------------------------------------------------------------------------
# Mandatory Mesh Census Verification (AGENTS.md §6)
# ---------------------------------------------------------------------------

def run_mesh_census(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    total_tris = 0
    print("\n=== MESH CENSUS (SM_Prop_BuwanLantern.blend) ===")
    for obj in objs:
        eval_obj = obj.evaluated_get(dg)
        eval_mesh = eval_obj.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(eval_mesh)

        nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
        flipped = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        degenerate = sum(1 for f in bm.faces if f.calc_area() <= 1e-8)
        ngons = sum(1 for f in bm.faces if len(f.verts) > 4)
        tris = sum(max(1, len(f.verts) - 2) for f in bm.faces)
        total_tris += tris
        dims = tuple(round(d, 3) for d in obj.dimensions)

        print(f"  {obj.name:24s} | tris={tris:5d} | dims={dims} | nm={nonmanifold} flip={flipped} loose={loose} degen={degenerate} ngons={ngons}")
        bm.free()
        eval_obj.to_mesh_clear()

        assert (nonmanifold, flipped, loose, degenerate, ngons) == (0, 0, 0, 0, 0), (
            f"Mesh Census FAILED on {obj.name}: nm={nonmanifold}, flip={flipped}, loose={loose}, degen={degenerate}, ngons={ngons}"
        )
    print(f"ALL {len(objs)} PROPS PASSED MESH CENSUS! Total tris = {total_tris}\n")


def render_lookdev_qa(objs):
    """Arrange props cleanly on a dusk studio stage, render Front & 3/4 EEVEE lookdev, then restore origins before saving."""
    os.makedirs(OUT_QA_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    # Rich dusk blue-indigo studio backdrop so glowing honey-gold Moon-Lantern & Chalk pop crisply!
    world = bpy.data.worlds.new("W_PropQA")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.045, 0.055, 0.11, 1.0)
        bg.inputs[1].default_value = 0.8

    # Soft studio key + fill lights
    def add_light(name, ltype, loc, rot_deg, energy, color, size=1.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        scene.collection.objects.link(lo)
        return lo

    lights = [
        add_light("_QA_Key", "AREA", (-1.5, -2.0, 1.8), (58, 0, -36), 90.0, (1.0, 0.94, 0.85), 1.4),
        add_light("_QA_Rim", "AREA", (1.6, 1.4, 1.2), (65, 0, 140), 75.0, (0.65, 0.78, 1.0), 1.4),
    ]

    # Temporarily stage props in a clean showcase layout
    saved_locs = {o.name: o.location.copy() for o in objs}
    layout = {
        "SM_Prop_BuwanLantern":    (0.0, 0.0, 0.55),
        "SM_Prop_BuwanGarland":    (0.0, 0.0, 0.55),
        "SM_Prop_BuwanDropStars":  (0.0, 0.0, 0.55),
        "SM_Prop_ChalkNum_3":      (-0.66, 0.0, 0.15),
        "SM_Prop_ChalkArrow_32":   (-0.52, 0.0, 0.25),
        "SM_Prop_ChalkNum_2":      (-0.38, 0.0, 0.30),
        "SM_Prop_ChalkArrow_21":   (-0.24, 0.0, 0.25),
        "SM_Prop_ChalkNum_1":      (-0.10, 0.0, 0.15),
        "SM_Prop_DominoMaskCrest": (0.56, 0.0, 0.25),
        "SM_Prop_SparkleStar4":    (0.45, 0.0, 0.52),
    }
    for o in objs:
        if o.name in layout:
            o.location = layout[o.name]

    cd = bpy.data.cameras.new("_QA_Cam")
    cd.lens = 50.0
    cam = bpy.data.objects.new("_QA_Cam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    for fname, loc, tgt in (
        ("p01_props_front.png", (0.0, -2.15, 0.42), (0.0, 0.0, 0.42)),
        ("p02_props_3q.png",    (1.10, -1.75, 0.78), (0.0, 0.0, 0.44)),
    ):
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT_QA_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Restore clean origin positions & remove temp QA rig before saving production library!
    for o in objs:
        o.location = saved_locs[o.name]
    for lo in lights:
        ld = lo.data
        bpy.data.objects.remove(lo, do_unlink=True)
        bpy.data.lights.remove(ld, do_unlink=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)


def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    col = bpy.data.collections.new("COL_Ult_BuwanProps")
    scene.collection.children.link(col)

    mats = create_ult_materials()
    lantern = build_buwan_lantern(col, mats)
    garland, drops = build_buwan_garland_and_drops(col, mats)
    chalk_objs = build_chalk_numerals_and_arrows(col, mats)
    mask_crest = build_domino_mask_crest(col, mats)
    sparkle4 = build_sparkle_star4(col, mats)

    all_objs = [
        lantern, garland, drops,
        chalk_objs["3"], chalk_objs["2"], chalk_objs["1"],
        chalk_objs["arrow_32"], chalk_objs["arrow_21"],
        mask_crest, sparkle4,
    ]
    bpy.context.view_layer.update()
    run_mesh_census(all_objs)
    render_lookdev_qa(all_objs)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED_BUWAN_PROPS:", OUT_BLEND)


if __name__ == "__main__":
    build_all()
