"""
C02_Jumong — Skill 2: Jump Rope Snare (Luksong Lubid)
Hero Prop Builder:
  - Hand-painted 1024px Filipino Abaca-Braid & Painted Wood Handle Texture Atlas
    (T_Prop_JumpRope_Albedo.png, Normal, Roughness)
  - SM_Prop_JumpRope_Handle_L / R (turned wooden street jump-rope handles, watertight manifold)
  - SM_Prop_JumpRope_Cord + ARM_Prop_JumpRope (14-bone flexible spline-chain rope rig, watertight manifold)
  - SM_FX_SnareStake_L / R (oversized ground-slammed jump-rope anchor posts for the deployed Spectral-Wall snare!)
Blender 5.3 Data API + bmesh + numpy + Mesh Census assertions.
"""
import math
import os
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MM = 0.001

HANDLE_LEN = 0.132        # Kid-sized turned wood handle length (m)
HANDLE_RAD_MID = 0.0135   # Comfortable palm grip radius
HANDLE_RAD_END = 0.0175   # Flared pommel / collar knob
ROPE_SEG_BONES = 14       # 14-bone articulated flexible rope chain
ROPE_LENGTH = 1.38        # Natural jump rope arc length for Jumong (0.99m tall)
ROPE_RADIUS = 0.0085      # Chunky stylized Pixar readability at game camera distance!

STAKE_HEIGHT = 0.76       # Deployed snare anchor handle height (reads cleanly across lane!)
STAKE_RAD_MID = 0.052

TEX_DIR = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C02_Jumong/Textures"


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


def verify_census(bm, label):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    flipped = sum(1 for e in bm.edges if e.is_manifold and not e.is_contiguous)
    loose = sum(1 for v in bm.verts if not v.link_faces)
    degenerate = sum(1 for f in bm.faces if f.calc_area() <= 1e-9)
    tree = BVHTree.FromBMesh(bm, epsilon=1e-6)
    selfhit = len(tree.overlap(tree))
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    print(f"[CENSUS {label}] tris={tris} nonmanifold={nonmanifold} flipped={flipped} loose={loose} degen={degenerate} selfhit={selfhit}")
    assert (nonmanifold, flipped, loose, degenerate, selfhit) == (0, 0, 0, 0, 0), \
        f"{label} census failed: {(nonmanifold, flipped, loose, degenerate, selfhit)}"


def generate_jumprope_textures():
    """
    1024x1024 Atlas:
      Left half  (u in [0.00, 0.50]): Woven golden Filipino Abaca / Manila hemp braid + sky-cyan & crimson fiesta tracers!
      Right half (u in [0.50, 1.00]): Varnished Narra hardwood turned handle + painted sky-cyan/crimson bands + brass ferrule!
    """
    os.makedirs(TEX_DIR, exist_ok=True)
    S = 1024
    u = np.linspace(0.0, 1.0, S, endpoint=False)[None, :]
    v = np.linspace(0.0, 1.0, S, endpoint=False)[:, None]

    # --- LEFT HALF: BRAIDED ABACA ROPE ---
    ur = u * 2.0  # [0..1] across left half
    # 3-strand diagonal rope twist along V
    twist = (ur * 3.0 + v * 26.0) * 2.0 * np.pi
    strand_h = 0.5 + 0.5 * np.sin(twist)
    fiber_fine = 0.5 + 0.5 * np.sin((ur * 28.0 - v * 90.0) * 2.0 * np.pi)
    braid_h = strand_h * 0.75 + fiber_fine * 0.25

    # Warm golden abaca hemp base
    rr = 0.80 + (braid_h - 0.5) * 0.18
    rg = 0.65 + (braid_h - 0.5) * 0.15
    rb = 0.40 + (braid_h - 0.5) * 0.10

    # Barber-pole fiesta tracer strands (1 sky-cyan strand, 1 crimson accent thread!)
    phase = (ur * 3.0 + v * 26.0) % 3.0
    cyan_m = np.clip(1.0 - np.abs(phase - 0.55) * 5.2, 0.0, 1.0) * 0.90
    crim_m = np.clip(1.0 - np.abs(phase - 1.65) * 6.5, 0.0, 1.0) * 0.85
    rr = rr * (1.0 - cyan_m) + 0.16 * cyan_m
    rg = rg * (1.0 - cyan_m) + 0.78 * cyan_m
    rb = rb * (1.0 - cyan_m) + 0.92 * cyan_m
    rr = rr * (1.0 - crim_m) + 0.84 * crim_m
    rg = rg * (1.0 - crim_m) + 0.20 * crim_m
    rb = rb * (1.0 - crim_m) + 0.16 * crim_m

    # --- RIGHT HALF: TURNED WOOD HANDLE + PAINTED FIESTA STRIPES + BRASS COLLAR ---
    uh = (u - 0.5) * 2.0
    grain = 0.5 + 0.5 * np.sin(uh * 34.0 * 2.0 * np.pi + 2.2 * np.sin(v * 10.0 * np.pi))
    ring_var = 0.04 * np.sin(v * 24.0 * np.pi)
    hr = np.clip(0.56 + (grain - 0.5) * 0.12 + ring_var, 0.0, 1.0)
    hg = np.clip(0.32 + (grain - 0.5) * 0.08 + ring_var * 0.6, 0.0, 1.0)
    hb = np.clip(0.18 + (grain - 0.5) * 0.05, 0.0, 1.0)
    h_height = grain * 0.30

    def paint_handle_band(v0, v1, col, rough_target=None):
        nonlocal hr, hg, hb
        m = np.clip((v - v0) * 280.0, 0.0, 1.0) * np.clip((v1 - v) * 280.0, 0.0, 1.0) * 0.94
        hr = hr * (1.0 - m) + col[0] * m
        hg = hg * (1.0 - m) + col[1] * m
        hb = hb * (1.0 - m) + col[2] * m
        return m

    # Painted grip bands: Fiesta Crimson bottom pommel + Sky-Cyan center grip + warm cream trim!
    m_crim1 = paint_handle_band(0.05, 0.19, (0.82, 0.18, 0.15))
    m_cream = paint_handle_band(0.20, 0.24, (0.96, 0.91, 0.78))
    m_cyan1 = paint_handle_band(0.42, 0.62, (0.14, 0.74, 0.88))
    m_crim2 = paint_handle_band(0.64, 0.72, (0.82, 0.18, 0.15))
    # Turned grip groove shadow rings
    groove_h = np.exp(-((v - 0.36) / 0.012) ** 2) + np.exp(-((v - 0.52) / 0.012) ** 2) + np.exp(-((v - 0.68) / 0.012) ** 2)
    hr *= (1.0 - 0.22 * groove_h)
    hg *= (1.0 - 0.22 * groove_h)
    hb *= (1.0 - 0.22 * groove_h)
    h_height -= groove_h * 0.55

    # Brass metal ferrule collar near rope-exit tip (v = 0.80..0.92)!
    m_brass = paint_handle_band(0.80, 0.93, (0.88, 0.70, 0.28))

    # Combine Left (Rope) & Right (Handle) cleanly into 1024x1024 Atlas!
    is_handle = (u >= 0.5)
    alb_r = np.where(is_handle, hr, rr)
    alb_g = np.where(is_handle, hg, rg)
    alb_b = np.where(is_handle, hb, rb)
    height = np.where(is_handle, h_height, braid_h)

    rough_rope = np.clip(0.86 - (braid_h - 0.5) * 0.10, 0.72, 0.94)
    rough_handle = np.clip(0.44 - m_brass * 0.22 + (grain - 0.5) * 0.08, 0.18, 0.65)
    rough = np.where(is_handle, rough_handle, rough_rope)

    # Save Albedo (sRGB)
    alb_path = os.path.join(TEX_DIR, "T_Prop_JumpRope_Albedo.png")
    img_alb = bpy.data.images.get("T_Prop_JumpRope_Albedo.png")
    if img_alb:
        bpy.data.images.remove(img_alb)
    img_alb = bpy.data.images.new("T_Prop_JumpRope_Albedo.png", width=S, height=S, alpha=False)
    rgba = np.ones((S, S, 4), dtype=np.float32)
    rgba[:, :, 0] = np.clip(alb_r, 0.0, 1.0)
    rgba[:, :, 1] = np.clip(alb_g, 0.0, 1.0)
    rgba[:, :, 2] = np.clip(alb_b, 0.0, 1.0)
    img_alb.pixels.foreach_set(rgba.ravel())
    img_alb.filepath_raw = alb_path
    img_alb.file_format = 'PNG'
    img_alb.save()
    img_alb.reload()

    # Save Normal (Non-Color)
    dh_du = np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)
    dh_dv = np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)
    nx = -dh_du * 2.8
    ny = -dh_dv * 2.8
    nz = np.ones_like(nx)
    nl = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    nx /= nl; ny /= nl; nz /= nl

    nrm_path = os.path.join(TEX_DIR, "T_Prop_JumpRope_Normal.png")
    img_nrm = bpy.data.images.get("T_Prop_JumpRope_Normal.png")
    if img_nrm:
        bpy.data.images.remove(img_nrm)
    img_nrm = bpy.data.images.new("T_Prop_JumpRope_Normal.png", width=S, height=S, alpha=False, is_data=True)
    nrgba = np.ones((S, S, 4), dtype=np.float32)
    nrgba[:, :, 0] = np.clip(nx * 0.5 + 0.5, 0.0, 1.0)
    nrgba[:, :, 1] = np.clip(ny * 0.5 + 0.5, 0.0, 1.0)
    nrgba[:, :, 2] = np.clip(nz * 0.5 + 0.5, 0.0, 1.0)
    img_nrm.pixels.foreach_set(nrgba.ravel())
    img_nrm.filepath_raw = nrm_path
    img_nrm.file_format = 'PNG'
    img_nrm.save()
    img_nrm.reload()
    img_nrm.colorspace_settings.name = 'Non-Color'

    # Save Roughness (Non-Color)
    rgh_path = os.path.join(TEX_DIR, "T_Prop_JumpRope_Roughness.png")
    img_rgh = bpy.data.images.get("T_Prop_JumpRope_Roughness.png")
    if img_rgh:
        bpy.data.images.remove(img_rgh)
    img_rgh = bpy.data.images.new("T_Prop_JumpRope_Roughness.png", width=S, height=S, alpha=False, is_data=True)
    rrgba = np.ones((S, S, 4), dtype=np.float32)
    rrgba[:, :, 0] = rough
    rrgba[:, :, 1] = rough
    rrgba[:, :, 2] = rough
    img_rgh.pixels.foreach_set(rrgba.ravel())
    img_rgh.filepath_raw = rgh_path
    img_rgh.file_format = 'PNG'
    img_rgh.save()
    img_rgh.reload()
    img_rgh.colorspace_settings.name = 'Non-Color'

    return img_alb, img_nrm, img_rgh


def create_jumprope_material(img_alb, img_nrm, img_rgh):
    mat = bpy.data.materials.get("MAT_Prop_JumpRope")
    if mat is None:
        mat = bpy.data.materials.new("MAT_Prop_JumpRope")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (480, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)

    tex_alb = nt.nodes.new("ShaderNodeTexImage")
    tex_alb.image = img_alb
    tex_alb.location = (-260, 220)

    tex_rgh = nt.nodes.new("ShaderNodeTexImage")
    tex_rgh.image = img_rgh
    tex_rgh.location = (-260, -40)

    tex_nrm = nt.nodes.new("ShaderNodeTexImage")
    tex_nrm.image = img_nrm
    tex_nrm.location = (-260, -300)

    nrm_map = nt.nodes.new("ShaderNodeNormalMap")
    nrm_map.location = (0, -280)
    nrm_map.inputs["Strength"].default_value = 0.72

    nt.links.new(tex_alb.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex_rgh.outputs["Color"], bsdf.inputs["Roughness"])
    nt.links.new(tex_nrm.outputs["Color"], nrm_map.inputs["Color"])
    nt.links.new(nrm_map.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_turned_handle_mesh(name, length=HANDLE_LEN, rad_mid=HANDLE_RAD_MID, rad_end=HANDLE_RAD_END, pivot_center=True):
    """
    Build a contoured turned-wood Filipino street jump-rope handle along +Z (origin at grip center or base).
    UVs map cleanly to the right half of the JumpRope texture atlas (u in [0.52..0.98], v in [0.02..0.98]).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_u = 20

    # Profile: (z_norm [0..1], radius_mult) — classic turned wood pommel, grip waist, guard bead, brass ferrule, eyelet tip!
    profile = [
        (0.00, 0.35),
        (0.03, 0.82),
        (0.08, 1.18),   # rounded pommel knob
        (0.15, 1.12),
        (0.22, 0.88),   # lower neck taper
        (0.34, 0.94),
        (0.46, 1.00),   # ergonomic palm swell
        (0.58, 0.98),
        (0.70, 0.86),   # upper finger notch
        (0.77, 1.16),   # turned guard bead
        (0.81, 0.92),   # brass ferrule collar start
        (0.91, 0.82),   # brass ferrule taper
        (0.94, 0.56),   # rope grommet eyelet
        (1.00, 0.32),
    ]
    z_off = -length * 0.48 if pivot_center else 0.0
    rings = []
    for zn, rm in profile:
        z = z_off + zn * length
        r = rad_mid * rm
        ring = []
        for i in range(seg_u):
            th = (i / seg_u) * 2.0 * math.pi
            ring.append(bm.verts.new(Vector((math.cos(th) * r, math.sin(th) * r, z))))
        rings.append((ring, zn))

    for j in range(len(rings) - 1):
        r0, v0 = rings[j]
        r1, v1 = rings[j + 1]
        for i in range(seg_u):
            inext = (i + 1) % seg_u
            u0 = 0.52 + (i / seg_u) * 0.46
            u1 = 0.52 + ((i + 1) / seg_u) * 0.46
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    # Watertight polar end caps
    v_bot = bm.verts.new(Vector((0.0, 0.0, z_off - 0.003 * (length / HANDLE_LEN))))
    for i in range(seg_u):
        inext = (i + 1) % seg_u
        f = bm.faces.new((v_bot, rings[0][0][inext], rings[0][0][i]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.75, 0.02)

    v_top = bm.verts.new(Vector((0.0, 0.0, z_off + length + 0.003 * (length / HANDLE_LEN))))
    last = rings[-1][0]
    for i in range(seg_u):
        inext = (i + 1) % seg_u
        f = bm.faces.new((v_top, last[i], last[inext]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.75, 0.98)

    verify_census(bm, name)
    me = bpy.data.meshes.new(f"ME_{name}")
    bm.to_mesh(me)
    bm.free()
    return me


def build_rigged_jumprope_cord(col, mat):
    """
    Build a watertight braided jump-rope cord + 14-bone flexible spline armature (ARM_Prop_JumpRope).
    Rest pose lies cleanly along X from -ROPE_LENGTH/2 to +ROPE_LENGTH/2 at Z=0 so every bone has clean rest axes!
    UVs map to left half of JumpRope texture atlas (u in [0.02..0.48], v in [0.0..1.0]).
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    seg_u = 14
    seg_v = ROPE_SEG_BONES * 4  # 56 smooth lengthwise rings!

    rings = []
    for j in range(seg_v + 1):
        s = j / seg_v
        x = (s - 0.5) * ROPE_LENGTH
        # Slight knotted bulge near both handle attachment ends + gentle stylized chunkiness in center
        knot = 1.0 + 0.24 * math.exp(-((s - 0.03) / 0.025) ** 2) + 0.24 * math.exp(-((s - 0.97) / 0.025) ** 2)
        r = ROPE_RADIUS * knot * (0.92 + 0.14 * math.sin(s * math.pi))
        ring = []
        for i in range(seg_u):
            th = (i / seg_u) * 2.0 * math.pi
            # Subtle 3-strand geometric braid twist ripple
            braid = 1.0 + 0.07 * math.sin(th * 3.0 + s * 42.0)
            ring.append(bm.verts.new(Vector((x, math.cos(th) * r * braid, math.sin(th) * r * braid))))
        rings.append((ring, s))

    for j in range(seg_v):
        r0, s0 = rings[j]
        r1, s1 = rings[j + 1]
        for i in range(seg_u):
            inext = (i + 1) % seg_u
            u0 = 0.02 + (i / seg_u) * 0.46
            u1 = 0.02 + ((i + 1) / seg_u) * 0.46
            f = bm.faces.new((r0[i], r0[inext], r1[inext], r1[i]))
            f.smooth = True
            f.loops[0][uv_layer].uv = (u0, s0)
            f.loops[1][uv_layer].uv = (u1, s0)
            f.loops[2][uv_layer].uv = (u1, s1)
            f.loops[3][uv_layer].uv = (u0, s1)

    # Cap both rope ends cleanly
    v_l = bm.verts.new(Vector((-ROPE_LENGTH * 0.5 - 0.004, 0.0, 0.0)))
    for i in range(seg_u):
        inext = (i + 1) % seg_u
        f = bm.faces.new((v_l, rings[0][0][inext], rings[0][0][i]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.25, 0.0)

    v_r = bm.verts.new(Vector((ROPE_LENGTH * 0.5 + 0.004, 0.0, 0.0)))
    last = rings[-1][0]
    for i in range(seg_u):
        inext = (i + 1) % seg_u
        f = bm.faces.new((v_r, last[i], last[inext]))
        f.smooth = True
        for lp in f.loops:
            lp[uv_layer].uv = (0.25, 1.0)

    verify_census(bm, "SM_Prop_JumpRope_Cord")
    me = bpy.data.meshes.new("ME_Prop_JumpRope_Cord")
    bm.to_mesh(me)
    bm.free()

    cord_obj = bpy.data.objects.new("SM_Prop_JumpRope_Cord", me)
    col.objects.link(cord_obj)
    cord_obj.data.materials.append(mat)

    # Build 14-bone independent spline-chain armature (each bone controls its local knot cleanly via world position!)
    arm_data = bpy.data.armatures.new("ARM_Prop_JumpRope")
    arm_obj = bpy.data.objects.new("ARM_Prop_JumpRope", arm_data)
    col.objects.link(arm_obj)

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones

    root_b = eb.new("rope_root")
    root_b.head = Vector((0.0, 0.0, 0.0))
    root_b.tail = Vector((0.0, 0.0, 0.08))

    seg_len = ROPE_LENGTH / ROPE_SEG_BONES
    for k in range(ROPE_SEG_BONES + 1):
        xk = -ROPE_LENGTH * 0.5 + k * seg_len
        b = eb.new(f"rope_{k:02d}")
        b.head = Vector((xk, 0.0, 0.0))
        b.tail = Vector((xk + seg_len * 0.65, 0.0, 0.0))
        b.parent = root_b
        b.use_connect = False

    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'QUATERNION'

    cord_obj.parent = arm_obj
    mod = cord_obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_obj

    # Smooth normalized linear-blend skinning across consecutive rope nodes (zero kinks!)
    vgroups = {f"rope_{k:02d}": cord_obj.vertex_groups.new(name=f"rope_{k:02d}") for k in range(ROPE_SEG_BONES + 1)}
    for v in cord_obj.data.vertices:
        s_val = (v.co.x + ROPE_LENGTH * 0.5) / ROPE_LENGTH
        s_val = max(0.0, min(1.0, s_val)) * ROPE_SEG_BONES
        k0 = int(math.floor(s_val))
        k1 = min(ROPE_SEG_BONES, k0 + 1)
        frac = s_val - k0
        if k0 == k1:
            vgroups[f"rope_{k0:02d}"].add([v.index], 1.0, 'REPLACE')
        else:
            # Smoothstep blend across neighbors
            w1 = frac * frac * (3.0 - 2.0 * frac)
            w0 = 1.0 - w1
            vgroups[f"rope_{k0:02d}"].add([v.index], w0, 'REPLACE')
            vgroups[f"rope_{k1:02d}"].add([v.index], w1, 'REPLACE')

    return arm_obj, cord_obj


def run():
    col = clear_collection("COL_Prop_LuksongLubid")

    img_alb, img_nrm, img_rgh = generate_jumprope_textures()
    mat = create_jumprope_material(img_alb, img_nrm, img_rgh)

    # 1. Left & Right Handheld Wooden Jump-Rope Handles
    me_h = build_turned_handle_mesh("Prop_JumpRope_Handle", length=HANDLE_LEN, rad_mid=HANDLE_RAD_MID, rad_end=HANDLE_RAD_END, pivot_center=True)
    hl = bpy.data.objects.new("SM_Prop_JumpRope_Handle_L", me_h)
    hr = bpy.data.objects.new("SM_Prop_JumpRope_Handle_R", me_h)
    hl.data.materials.append(mat)
    col.objects.link(hl)
    col.objects.link(hr)
    hl.location = Vector(( 0.22, -0.14, 0.52))
    hr.location = Vector((-0.22, -0.14, 0.52))

    # 2. Rigged 14-Bone Braided Jump-Rope Cord
    rope_arm, rope_cord = build_rigged_jumprope_cord(col, mat)

    # 3. Hero Ground-Slammed Fiesta Jump-Rope Stakes for the Deployed Snare Wall!
    me_stake = build_turned_handle_mesh("FX_SnareStake", length=STAKE_HEIGHT, rad_mid=STAKE_RAD_MID, rad_end=STAKE_RAD_MID * 1.25, pivot_center=False)
    st_l = bpy.data.objects.new("SM_FX_SnareStake_L", me_stake)
    st_r = bpy.data.objects.new("SM_FX_SnareStake_R", me_stake)
    st_l.data.materials.append(mat)
    col.objects.link(st_l)
    col.objects.link(st_r)
    st_l.location = Vector(( 2.90, -5.80, 0.0))
    st_r.location = Vector((-2.90, -5.80, 0.0))

    bpy.ops.wm.save_mainfile()
    print("[LUKSONG LUBID PROPS] Built Wooden Handles L/R + 14-bone Braided Cord + Snare Stakes L/R (100% Manifold Census Pass!)")
    return {"handles": 2, "rope_bones": ROPE_SEG_BONES + 2, "stakes": 2}


if __name__ == "__main__":
    run()
