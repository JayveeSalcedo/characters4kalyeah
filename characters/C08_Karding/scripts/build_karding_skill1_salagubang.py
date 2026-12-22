"""
Build C08 Karding Skill 1 — Beetle Scout (Salagubang, Option A) Showcase & Game Clips
Output: /Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend

Pipeline:
1. Loads C08_Karding_Skill2_TaguTaguan.blend as base (keeps C08 Karding, C02 Jumong, sunlit street & lights;
   strips all Tagu-Taguan FX cleanly).
2. Appends SK_Prop_Salagubang (ARM_Salagubang), SM_Prop_KareteSpool, and FX_Salagubang_PollenOrb / SonarRings
   from SK_Prop_Salagubang.blend.
3. Builds a stylized Barangay Corner Wall (ENV_CornerWall_ScoutDemo) so the Salagubang genuinely flies
   AROUND a street corner on its live curved cream-to-gold tension sinulid string to scout & pollen-tag C02 Jumong!
4. Builds full Pollen Tag VFX (Pollen Orb projectile, golden trail puff motes, high-speed translucent wing-blur
   fans, impact splash puffs, 3x pulsing concentric sonar reveal rings, overhead tag marker, and animated
   per-frame curved sinulid tether mesh via shape keys / evaluated spline!).
5. Uses exact world-space analytic 2-bone IK + foot-lock for Karding (ZERO chicken-wings, ZERO floating feet,
   natural floral kumot cape physics, expressive head tracking) across 6 continuous showcase beats (F001-F300 @ 30fps)
   + standalone Unity-exportable actions for Karding, Salagubang, and Target Jumong!
6. Sets up 4 review cameras (CAM_Showcase_Hero, CAM_Beetle_POV, CAM_Karding_CasterPOV, CAM_Target_TaggedPOV)
   and renders 8 keyframe verification shots across all beats & POVs.
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector, Quaternion, Euler

MM = 0.001
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KARDING_DIR = os.path.dirname(SCRIPT_DIR)
BASE_BLEND = os.path.join(KARDING_DIR, "C08_Karding_Skill2_TaguTaguan.blend")
ASSET_BLEND = os.path.join(KARDING_DIR, "SK_Prop_Salagubang.blend")
OUT_BLEND = os.path.join(KARDING_DIR, "C08_Karding_Skill1_Salagubang.blend")
OUT_RENDER_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_salagubang_review"
REF_IMAGE = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/salagubang_concept_sheet_v2_1797095707720.jpg"

FPS = 30
FRAME_START = 1
FRAME_END = 300

# Scene Staging Coordinates (1 BU = 1 m; Karding faces -Y)
KARDING_POS = Vector((0.0, 0.0, 0.0))
JUMONG_POS = Vector((1.42, -3.55, 0.0))
# Stylized Barangay Corner Wall sitting directly between Karding and Jumong (corner edge at X=0.58, Y=-1.65)
CORNER_EDGE = Vector((0.58, -1.65, 0.88))


def ensure_collection(name, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    return col


def link_obj(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_smooth_mesh(mesh, angle_deg=60.0):
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    if hasattr(mesh, "set_sharp_from_angle"):
        mesh.set_sharp_from_angle(angle=math.radians(angle_deg))
    mesh.update()


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def lerp(a, b, t):
    return a + (b - a) * t


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (u ** 3) * p0 + 3 * (u ** 2) * t * p1 + 3 * u * (t ** 2) * p2 + (t ** 3) * p3


def clean_base_scene():
    """Open C08_Karding_Skill2_TaguTaguan.blend and remove Tagu-Taguan FX + old showcase camera actions."""
    bpy.ops.wm.open_mainfile(filepath=BASE_BLEND)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = 0.08

    # Remove all Tagu-Taguan VFX & old cameras/targets
    remove_prefixes = (
        "FX_Tagu_", "CAM_", "EMPTY_CamTarget_",
    )
    for obj in list(bpy.data.objects):
        if obj.name.startswith(remove_prefixes):
            bpy.data.objects.remove(obj, do_unlink=True)

    # Restore clean opaque Principled BSDF -> Material Output on Karding & prop materials (removes Tagu-Taguan ghost stealth nodes!)
    for mat in bpy.data.materials:
        if mat.animation_data:
            mat.animation_data_clear()
        if mat.node_tree:
            if mat.node_tree.animation_data:
                mat.node_tree.animation_data_clear()
            nt = mat.node_tree
            out_n = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
            bsdf_n = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if out_n and bsdf_n and any(k in mat.name for k in ("Karding", "AmmoPouch", "WaistRope", "Slingshot")):
                for l in list(out_n.inputs["Surface"].links):
                    nt.links.remove(l)
                nt.links.new(bsdf_n.outputs["BSDF"], out_n.inputs["Surface"])
                if "Alpha" in bsdf_n.inputs:
                    bsdf_n.inputs["Alpha"].default_value = 1.0
                if "Emission Strength" in bsdf_n.inputs:
                    bsdf_n.inputs["Emission Strength"].default_value = 0.0
                mat.surface_render_method = "DITHERED"

    # Hide Karding's slingshot meshes cleanly during Skill 1 so both hands are free for beetle + karete spool!
    for obj in bpy.data.objects:
        if obj.name in ("SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2"):
            obj.hide_viewport = True
            obj.hide_render = True
        if obj.name in ("C08_Karding_LOD1", "C08_Karding_LOD2", "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2", "SM_WaistRope_C08_Karding_LOD1", "SM_WaistRope_C08_Karding_LOD2"):
            obj.hide_viewport = True
            obj.hide_render = True
        if obj.name in ("C08_Karding_LOD0", "SM_Prop_AmmoPouch_LOD0", "SM_WaistRope_C08_Karding_LOD0"):
            obj.hide_viewport = False
            obj.hide_render = False
            if obj.animation_data:
                obj.animation_data_clear()

    # Clear stale actions on Karding & Jumong armatures
    for aname in ("C08_Karding_Armature", "C02_Jumong_Armature"):
        arm = bpy.data.objects.get(aname)
        if arm:
            if arm.animation_data:
                arm.animation_data_clear()
            arm.location = KARDING_POS.copy() if aname == "C08_Karding_Armature" else JUMONG_POS.copy()
            arm.rotation_euler = (0.0, 0.0, 0.0) if aname == "C08_Karding_Armature" else (0.0, 0.0, math.radians(-155.0))
            for pb in arm.pose.bones:
                pb.location = (0.0, 0.0, 0.0)
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
                pb.rotation_euler = (0.0, 0.0, 0.0)
                pb.scale = (1.0, 1.0, 1.0)


def append_salagubang_assets(col_beetle, col_fx):
    """Append ARM_Salagubang, SK_Prop_Salagubang, SM_Prop_KareteSpool (+ Thread), and Pollen VFX from SK_Prop_Salagubang.blend."""
    want_objs = [
        "ARM_Salagubang",
        "SK_Prop_Salagubang",
        "SM_Prop_KareteSpool",
        "SM_Prop_KareteSpool_Thread",
        "FX_Salagubang_PollenOrb",
        "FX_Salagubang_SonarRing_1",
        "FX_Salagubang_SonarRing_2",
    ]
    with bpy.data.libraries.load(ASSET_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in want_objs if n in data_from.objects]

    loaded = {}
    for obj in data_to.objects:
        if obj is None:
            continue
        target_col = col_fx if obj.name.startswith("FX_") else col_beetle
        link_obj(obj, target_col)
        loaded[obj.name] = obj

    # Ensure clean parenting & armature bindings after append
    arm_b = loaded["ARM_Salagubang"]
    mesh_b = loaded["SK_Prop_Salagubang"]
    mesh_b.parent = arm_b
    for m in mesh_b.modifiers:
        if m.type == "ARMATURE":
            m.object = arm_b
    loaded["SM_Prop_KareteSpool_Thread"].parent = loaded["SM_Prop_KareteSpool"]
    return loaded


def build_barangay_corner_wall(col_env):
    """
    Build a stylized sunlit Filipino Barangay Sari-Sari corner wall (cream concrete plaster +
    teal painted dado wainscoting + warm terracotta cap trim) at Y=-1.65 so Karding stands
    safely behind cover on X=0 while the Salagubang flies around the corner edge (X=0.58)
    to scout & pollen-tag C02 Jumong hiding behind it at (1.42, -3.55)!
    """
    def make_simple_mat(name, col_rgba, rough=0.72):
        m = bpy.data.materials.new(name)
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = col_rgba
        bsdf.inputs["Roughness"].default_value = rough
        return m

    m_plaster = make_simple_mat("MAT_ENV_BarangayPlaster", (0.86, 0.80, 0.68, 1.0), 0.82)
    m_teal = make_simple_mat("MAT_ENV_BarangayTealDado", (0.14, 0.44, 0.43, 1.0), 0.72)
    m_trim = make_simple_mat("MAT_ENV_BarangayTerracotta", (0.68, 0.30, 0.16, 1.0), 0.68)

    def add_box(name, center, dims, mat):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = v.co.x * dims[0] + center[0]
            v.co.y = v.co.y * dims[1] + center[1]
            v.co.z = v.co.z * dims[2] + center[2]
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.015, segments=2, affect="EDGES", profile=0.5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        set_smooth_mesh(me, 35.0)
        ob = bpy.data.objects.new(name, me)
        ob.data.materials.append(mat)
        link_obj(ob, col_env)
        return ob

    # Low waist-to-shoulder cover corner (1.38m tall so showcase camera reads BOTH Karding & Jumong cleanly!)
    # Wall runs X = -1.60 .. +0.52 at Y = -1.65, plus a short return flank running Y = -1.65 .. -2.55 at X = -1.50
    wall_main = add_box("ENV_CornerWall_Upper", (-0.54, -1.65, 0.96), (2.12, 0.24, 0.76), m_plaster)
    wall_dado = add_box("ENV_CornerWall_Dado", (-0.54, -1.65, 0.30), (2.14, 0.26, 0.60), m_teal)
    wall_cap = add_box("ENV_CornerWall_Cap", (-0.54, -1.65, 1.38), (2.18, 0.30, 0.08), m_trim)
    # Corner concrete pilaster post right at X = 0.50, Y = -1.65 (clean anchor where the string bends!)
    post = add_box("ENV_CornerWall_Post", (0.50, -1.65, 0.72), (0.28, 0.30, 1.44), m_plaster)
    post_cap = add_box("ENV_CornerWall_PostCap", (0.50, -1.65, 1.47), (0.34, 0.36, 0.07), m_trim)
    return [wall_main, wall_dado, wall_cap, post, post_cap]


def build_extra_vfx(col_fx, loaded):
    """
    Build all remaining Option A Skill 1 VFX:
    1. Twin translucent golden wing-blur buzz fans attached to ARM_Salagubang (`FX_Salagubang_WingBlur_L/R`)
    2. 6 soft puffy golden pollen trail & splash puffs (`FX_PollenPuff_1..6`)
    3. 3rd concentric sonar ring (`FX_Salagubang_SonarRing_3`) + glowing overhead Tag Marker diamond (`FX_Salagubang_TagBadge`)
    4. Live per-frame curved sinulid tether mesh (`FX_Salagubang_StringTether`) with dynamic cream->golden tension glow!
    """
    arm_b = loaded["ARM_Salagubang"]
    mat_pollen = bpy.data.materials["MAT_FX_Salagubang_PollenOrb"]
    mat_sonar = bpy.data.materials["MAT_FX_Salagubang_SonarRing"]

    # 1. Delicate golden wingtip speed-arc ribbons (replaces chunky wedge fan; keeps veined wings 100% crisp!)
    mat_blur = bpy.data.materials.new("MAT_FX_Salagubang_WingBlur")
    mat_blur.surface_render_method = "BLENDED"
    bsdf_b = next(n for n in mat_blur.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_b.inputs["Base Color"].default_value = (1.0, 0.78, 0.22, 1.0)
    bsdf_b.inputs["Emission Color"].default_value = (1.0, 0.80, 0.26, 1.0)
    bsdf_b.inputs["Emission Strength"].default_value = 1.6
    bsdf_b.inputs["Alpha"].default_value = 0.34
    bsdf_b.inputs["Roughness"].default_value = 0.20

    wing_blurs = []
    for side, sgn in (("L", 1.0), ("R", -1.0)):
        bm = bmesh.new()
        # Two super-sleek curved Pixar motion-line arcs right outside the wingtips!
        for r_arc, half_w in ((144.0 * MM, 2.2 * MM), (156.0 * MM, 1.5 * MM)):
            n_seg = 12
            prev_ring = None
            for i in range(n_seg + 1):
                t = i / n_seg
                a = math.radians(-28.0 + 56.0 * t)
                taper = math.sin(t * math.pi)
                x = sgn * (16.0 * MM + math.cos(a) * r_arc)
                y = 22.0 * MM + math.sin(t * math.pi) * 6.0 * MM
                z = 76.0 * MM + math.sin(a) * r_arc
                # Thin quad ribbon facing camera smoothly
                v0 = bm.verts.new(Vector((x, y - half_w * taper, z - half_w * taper)))
                v1 = bm.verts.new(Vector((x, y + half_w * taper, z + half_w * taper)))
                if prev_ring is not None:
                    bm.faces.new((prev_ring[0], prev_ring[1], v1, v0))
                prev_ring = (v0, v1)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(f"FX_Salagubang_WingBlur_{side}")
        bm.to_mesh(me)
        bm.free()
        set_smooth_mesh(me)
        wb = bpy.data.objects.new(f"FX_Salagubang_WingBlur_{side}", me)
        wb.data.materials.append(mat_blur)
        wb.visible_shadow = False
        wb.parent = arm_b
        wb.parent_type = "BONE"
        wb.parent_bone = "body"
        wb.matrix_parent_inverse = (arm_b.matrix_world @ Matrix.Translation(arm_b.data.bones["body"].tail_local)).inverted()
        link_obj(wb, col_fx)
        wing_blurs.append(wb)

    # 2. 6 soft puffy golden pollen trail & splash motes
    puffs = []
    for k in range(1, 7):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=(14.0 + (k % 3) * 4.0) * MM)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        me = bpy.data.meshes.new(f"FX_Salagubang_PollenPuff_{k}")
        bm.to_mesh(me)
        bm.free()
        set_smooth_mesh(me)
        po = bpy.data.objects.new(f"FX_Salagubang_PollenPuff_{k}", me)
        po.data.materials.append(mat_pollen)
        po.visible_shadow = False
        po.scale = (0.001, 0.001, 0.001)
        link_obj(po, col_fx)
        puffs.append(po)

    # 3. 3rd concentric sonar ring + floating Pixar golden Tag-Ping Diamond above tagged enemy!
    r3 = loaded["FX_Salagubang_SonarRing_2"].copy()
    r3.data = loaded["FX_Salagubang_SonarRing_2"].data.copy()
    r3.name = "FX_Salagubang_SonarRing_3"
    link_obj(r3, col_fx)
    sonar_rings = [loaded["FX_Salagubang_SonarRing_1"], loaded["FX_Salagubang_SonarRing_2"], r3]
    for sr in sonar_rings:
        sr.scale = (0.001, 0.001, 0.001)

    # Crisp playful 3D Pixar Golden Exclamation / Spotted Tag Badge (soft rounded capsule + dot inside halo!)
    mat_tag = bpy.data.materials.new("MAT_FX_Salagubang_TagBadge")
    bsdf_tag = next(n for n in mat_tag.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_tag.inputs["Base Color"].default_value = (1.0, 0.56, 0.02, 1.0)
    bsdf_tag.inputs["Emission Color"].default_value = (1.0, 0.65, 0.05, 1.0)
    bsdf_tag.inputs["Emission Strength"].default_value = 1.9
    bsdf_tag.inputs["Roughness"].default_value = 0.25

    bm_tag = bmesh.new()
    # Soft rounded "!" top tapered pill + bottom round dot + outer floating halo ring (instant Overwatch/Pixar tag read!)
    ret_bar = bmesh.ops.create_icosphere(bm_tag, subdivisions=2, radius=1.0)
    for v in ret_bar["verts"]:
        # Taper slightly wider at top, rounder at bottom
        taper = 1.0 + 0.28 * v.co.z
        v.co = Vector((v.co.x * 0.036 * taper, v.co.y * 0.026 * taper, v.co.z * 0.085 + 0.065))
    ret_dot = bmesh.ops.create_icosphere(bm_tag, subdivisions=2, radius=0.032)
    bmesh.ops.translate(bm_tag, verts=ret_dot["verts"], vec=Vector((0.0, 0.0, -0.062)))
    # Crisp glowing halo ring framing the "!"
    n_maj, n_min = 32, 8
    vgrid = []
    for i in range(n_maj):
        a = 2.0 * math.pi * i / n_maj
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(n_min):
            b = 2.0 * math.pi * j / n_min
            r = 0.165 + math.cos(b) * 0.012
            ring.append(bm_tag.verts.new(Vector((ca * r, math.sin(b) * 0.012, sa * r + 0.02))))
        vgrid.append(ring)
    for i in range(n_maj):
        inext = (i + 1) % n_maj
        for j in range(n_min):
            jnext = (j + 1) % n_min
            bm_tag.faces.new((vgrid[i][j], vgrid[inext][j], vgrid[inext][jnext], vgrid[i][jnext]))
    bmesh.ops.recalc_face_normals(bm_tag, faces=bm_tag.faces[:])
    me_tag = bpy.data.meshes.new("FX_Salagubang_TagBadge")
    bm_tag.to_mesh(me_tag)
    bm_tag.free()
    set_smooth_mesh(me_tag)
    tag_badge = bpy.data.objects.new("FX_Salagubang_TagBadge", me_tag)
    tag_badge.data.materials.append(mat_tag)
    tag_badge.visible_shadow = False
    tag_badge.scale = (0.001, 0.001, 0.001)
    link_obj(tag_badge, col_fx)

    # 4. Dynamic live sinulid string tether (Curve w/ bevel + live shader that warms gold on tension!)
    mat_tether = bpy.data.materials.new("MAT_FX_Salagubang_StringTether")
    nt = mat_tether.node_tree
    bsdf_t = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf_t.inputs["Base Color"].default_value = (0.94, 0.88, 0.74, 1.0)
    bsdf_t.inputs["Emission Color"].default_value = (1.0, 0.76, 0.22, 1.0)
    bsdf_t.inputs["Emission Strength"].default_value = 0.25
    bsdf_t.inputs["Roughness"].default_value = 0.65

    # Build a 24-segment quad tube mesh with Basis + per-frame shape keys (or spline mesh driven cleanly via shape keys)
    # Using a Curve object with 9 spline control points keyframed directly on spline.points[i].co works natively in Blender 5.3!
    curve_data = bpy.data.curves.new("FX_Salagubang_StringTether_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.resolution_u = 10
    curve_data.bevel_depth = 0.0032  # 3.2 mm hero-readable cream sinulid string in TPS & Beetle POV!
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True
    spline = curve_data.splines.new("POLY")
    n_ctrl = 13
    spline.points.add(n_ctrl - 1)
    for pt in spline.points:
        pt.co = (0.0, 0.0, 0.5, 1.0)
    tether_obj = bpy.data.objects.new("FX_Salagubang_StringTether", curve_data)
    tether_obj.data.materials.append(mat_tether)
    tether_obj.visible_shadow = False
    link_obj(tether_obj, col_fx)

    return {
        "wing_blurs": wing_blurs,
        "puffs": puffs,
        "sonar_rings": sonar_rings,
        "tag_badge": tag_badge,
        "tether": tether_obj,
        "tether_mat": mat_tether,
        "pollen_orb": loaded["FX_Salagubang_PollenOrb"],
    }


# ==============================================================================
# EXACT WORLD-SPACE ANALYTIC POSE & 2-BONE IK ENGINE FOR C08 KARDING & JUMONG
# ==============================================================================
class AnalyticRigPoser:
    """World-space pose helper + 2-bone IK solver ensuring ZERO twisted limbs or floating feet!"""

    def __init__(self, arm_obj):
        self.arm = arm_obj
        self.bones = arm_obj.data.bones
        self.pb = arm_obj.pose.bones

    def reset_pose(self):
        for p in self.pb:
            p.location = (0.0, 0.0, 0.0)
            p.rotation_quaternion = Quaternion((1, 0, 0, 0))
            p.rotation_euler = (0.0, 0.0, 0.0)
            p.scale = (1.0, 1.0, 1.0)

    def set_world_delta(self, bname, euler_deg):
        """Rotate pose bone by a world-space XYZ Euler delta around its own head pivot."""
        if bname not in self.pb:
            return
        pb = self.pb[bname]
        rot_w = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_matrix()
        bm = pb.bone.matrix_local.to_3x3()
        local_q = (bm.transposed() @ rot_w @ bm).to_quaternion()
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = local_q

    def set_pelvis_world_offset(self, world_delta):
        """Translate pelvis in armature-local space accurately."""
        pb = self.pb["pelvis"]
        bm = pb.bone.matrix_local.to_3x3()
        pb.location = bm.transposed() @ Vector(world_delta)

    def solve_two_bone_ik(self, upper_name, lower_name, target_arm_pos, pole_arm_pos):
        """
        Analytic 2-bone IK solver in ARMATURE space:
        Given exact current posed head of upper_name (evaluated via parent chain), computes exact
        quaternions for upper_name & lower_name so lower_name tail hits target_arm_pos cleanly
        with knee/elbow bending strictly toward pole_arm_pos!
        """
        bpy.context.view_layer.update()
        pb_u = self.pb[upper_name]
        pb_l = self.pb[lower_name]

        # Current world->armature transform of parent before solving
        # Reset upper & lower to identity first to measure exact rest-in-current-parent frame
        pb_u.rotation_mode = "QUATERNION"
        pb_l.rotation_mode = "QUATERNION"
        pb_u.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb_l.rotation_quaternion = Quaternion((1, 0, 0, 0))
        bpy.context.view_layer.update()

        A = pb_u.head.copy()
        L1 = pb_u.bone.length
        L2 = pb_l.bone.length
        T = Vector(target_arm_pos)
        P = Vector(pole_arm_pos)

        to_t = T - A
        dist = max(0.01, min(L1 + L2 - 0.002, to_t.length))
        dir_at = to_t.normalized()

        # Plane normal defined by (A -> T) and (A -> Pole)
        to_p = P - A
        bend_perp = to_p - dir_at * to_p.dot(dir_at)
        if bend_perp.length < 1e-5:
            bend_perp = Vector((0, -1, 0))
        bend_perp.normalize()

        # Law of cosines for exact knee/elbow joint position B
        cos_a = max(-1.0, min(1.0, (L1 * L1 + dist * dist - L2 * L2) / (2.0 * L1 * dist)))
        sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
        B = A + dir_at * (L1 * cos_a) + bend_perp * (L1 * sin_a)

        # Aim upper bone Y-axis along (B - A) with clean twist alignment toward bend plane!
        desired_u = (B - A).normalized()
        cur_u_mat = pb_u.matrix.to_3x3()
        cur_u_y = cur_u_mat.col[1].normalized()
        dq_u = cur_u_y.rotation_difference(desired_u)
        # Apply world/armature delta dq_u into pb_u's local bone space
        local_q_u = (cur_u_mat.transposed() @ dq_u.to_matrix() @ cur_u_mat).to_quaternion()
        pb_u.rotation_quaternion = local_q_u
        bpy.context.view_layer.update()

        # Now aim lower bone Y-axis along (T - B_actual)
        B_act = pb_l.head.copy()
        desired_l = (T - B_act).normalized()
        cur_l_mat = pb_l.matrix.to_3x3()
        cur_l_y = cur_l_mat.col[1].normalized()
        dq_l = cur_l_y.rotation_difference(desired_l)
        local_q_l = (cur_l_mat.transposed() @ dq_l.to_matrix() @ cur_l_mat).to_quaternion()
        pb_l.rotation_quaternion = local_q_l
        bpy.context.view_layer.update()

    def curl_fingers(self, side, curl_deg=48.0, thumb_deg=26.0):
        """Curl 5-finger hand cleanly around the wooden karete spool or into natural expressive hand."""
        for finger in ("index", "middle", "ring", "pinky"):
            for seg, mult in (("01", 0.75), ("02", 1.0), ("03", 0.7)):
                bn = f"{finger}_{seg}_{side}"
                if bn in self.pb:
                    pb = self.pb[bn]
                    pb.rotation_mode = "QUATERNION"
                    # Local Z or X flexes fingers inward cleanly on this rig; curl gently along local +Z/-Z
                    sgn = 1.0 if side == "l" else -1.0
                    pb.rotation_quaternion = Euler((math.radians(curl_deg * mult * 0.45), 0.0, math.radians(sgn * curl_deg * mult * 0.70)), "XYZ").to_quaternion()
        for seg, mult in (("01", 0.6), ("02", 0.9)):
            bn = f"thumb_{seg}_{side}"
            if bn in self.pb:
                pb = self.pb[bn]
                pb.rotation_mode = "QUATERNION"
                sgn = 1.0 if side == "l" else -1.0
                pb.rotation_quaternion = Euler((math.radians(thumb_deg * mult), 0.0, math.radians(-sgn * thumb_deg * mult * 0.5)), "XYZ").to_quaternion()

    def pose_cape(self, billow_deg=8.0, sway_deg=0.0, wave_phase=0.0):
        """Animate Karding's 21-bone floral kumot cape with playful cloth overlap & breeze flutter!"""
        chains = (
            ("cape_c", 0.0),
            ("cape_mid_l", 0.4),
            ("cape_mid_r", -0.4),
            ("cape_outer_l", 0.8),
            ("cape_outer_r", -0.8),
        )
        self.set_world_delta("cape_root", (billow_deg * 0.35, sway_deg * 0.25, 0.0))
        for prefix, phase_off in chains:
            for idx in range(1, 5):
                bn = f"{prefix}_0{idx}"
                if bn in self.pb:
                    w = math.sin(wave_phase - idx * 0.75 + phase_off) * (3.5 + idx * 1.6)
                    pitch = billow_deg * (0.28 + idx * 0.14) + w
                    roll = sway_deg * (0.25 + idx * 0.12) + math.cos(wave_phase - idx * 0.6) * 2.2
                    self.set_world_delta(bn, (pitch, roll, 0.0))

    def keyframe_all(self, frame):
        for p in self.pb:
            p.keyframe_insert("rotation_quaternion", frame=frame)
            if p.name in ("pelvis", "root"):
                p.keyframe_insert("location", frame=frame)


def build_karding_pose_at_frame(poser, f):
    """
    Compute Karding's exact expressive Pixar x Overwatch pose at showcase frame f (1..300):
    - F001-F036: Relaxed hero stance behind corner, glancing lovingly at Salagubang perched on left shoulder.
    - F037-F088: Equip! Left hand brings out wooden karete spool, right hand lifts palm-up so beetle hops down & buzzes!
    - F089-F112: Anticipation crouch dip -> energetic superhero palm toss-up launch + joyful cape flutter!
    - F113-F248: Grounded crouched kite-reeler piloting stance! Both hands working spool, torso & head leaning right as
                 he steers beetle around the corner, quick excited flinch-cheer on Pollen Dart Tag at F198!
    - F249-F300: Cheerful reel-in yank -> rising back up as Salagubang zips home onto left shoulder!
    """
    poser.reset_pose()
    t_sec = (f - 1) / FPS
    breathe = math.sin(t_sec * 2.4)

    # Default grounded foot anchors (armature local coords, feet flat at Z=0.055 ankle height!)
    ankle_l = Vector((0.088, -0.075, 0.052))
    ankle_r = Vector((-0.095, -0.105, 0.052))
    knee_pole_l = Vector((0.14, -0.58, 0.24))
    knee_pole_r = Vector((-0.14, -0.60, 0.24))

    pelvis_off = Vector((0.0, 0.0, 0.004 * breathe))
    spine_pitch = 4.0 + 1.2 * breathe
    spine_yaw = 0.0
    spine_roll = 0.0
    head_pitch = -2.0
    head_yaw = 0.0
    head_roll = 0.0

    # Arm targets (in Karding's armature space; Karding faces -Y, +X is Left, -X is Right!)
    hand_l_tgt = Vector((0.18, -0.14, 0.45))   # Left hand holds wooden karete spool
    hand_r_tgt = Vector((-0.19, -0.15, 0.46))  # Right hand offers palm / feeds string
    elbow_pole_l = Vector((0.46, 0.12, 0.48))
    elbow_pole_r = Vector((-0.46, 0.12, 0.48))
    curl_l, curl_r = 32.0, 26.0
    cape_billow = 6.0 + 2.5 * breathe
    cape_sway = 0.0
    spool_visible = False

    if f <= 36:
        # BEAT 1: Shoulder Perch Idle — glancing warmly toward Left Shoulder (+X) where Salagubang sits!
        k = smoothstep((f - 6) / 18.0)
        head_yaw = lerp(4.0, 26.0, k)
        head_pitch = lerp(-2.0, 4.0, k)
        head_roll = lerp(0.0, -8.0, k)
        spine_yaw = lerp(0.0, 8.0, k)
        hand_l_tgt = Vector((0.18, -0.13, 0.44 + 0.005 * breathe))
        hand_r_tgt = Vector((-0.18, -0.14, 0.45 + 0.005 * breathe))

    elif f <= 88:
        # BEAT 2: Playful Equip — Left hand draws karete spool to chest-left, Right hand lifts open palm!
        eq = smoothstep((f - 36) / 16.0)
        spool_visible = f >= 42
        pelvis_off = Vector((0.0, -0.015 * eq, -0.018 * eq + 0.006 * math.sin(t_sec * 4.5)))
        spine_pitch = lerp(4.0, 9.0, eq)
        spine_yaw = lerp(8.0, -4.0, eq)
        # Head follows beetle hopping from left shoulder (+X) down onto right palm (-X, center-front)!
        if f < 56:
            hop = smoothstep((f - 38) / 18.0)
            head_yaw = lerp(26.0, -6.0, hop)
            head_pitch = lerp(4.0, 12.0, hop)
        else:
            # Playfully watching beetle hover-buzz in figure-8 above right palm!
            buzz = math.sin((f - 56) * 0.24)
            head_yaw = -6.0 + buzz * 12.0
            head_pitch = 6.0 + math.cos((f - 56) * 0.24) * 5.0
            head_roll = buzz * 6.0

        # Left hand holds karete spool snugly at mid-chest left
        hand_l_tgt = Vector((lerp(0.18, 0.11, eq), lerp(-0.13, -0.26, eq), lerp(0.44, 0.56, eq)))
        # Right hand lifts palm forward & slightly up as a launch pad!
        bob_r = math.sin((f - 52) * 0.24) * 0.018 if f >= 52 else 0.0
        hand_r_tgt = Vector((lerp(-0.18, -0.08, eq), lerp(-0.14, -0.34, eq), lerp(0.45, 0.59 + bob_r, eq)))
        curl_l = lerp(32.0, 62.0, eq)   # snug grip on wooden spool
        curl_r = lerp(26.0, 10.0, eq)   # open palm pad for beetle!
        cape_billow = 10.0 + 4.0 * eq

    elif f <= 112:
        # BEAT 3: Superhero Toss-Launch! Anticipation dip (89-96) -> energetic upward palm flick (97-112)!
        spool_visible = True
        if f <= 96:
            ant = smoothstep((f - 88) / 8.0)
            pelvis_off = Vector((0.0, -0.015, lerp(-0.018, -0.075, ant)))
            spine_pitch = lerp(9.0, 20.0, ant)
            spine_yaw = lerp(-4.0, -16.0, ant)
            head_pitch = lerp(6.0, 14.0, ant)
            hand_l_tgt = Vector((0.12, -0.25, lerp(0.56, 0.49, ant)))
            hand_r_tgt = Vector((lerp(-0.08, -0.15, ant), lerp(-0.34, -0.25, ant), lerp(0.59, 0.46, ant)))
            cape_billow = lerp(14.0, 24.0, ant)
        else:
            toss = ease_out_cubic((f - 96) / 14.0)
            pelvis_off = Vector((0.0, lerp(-0.015, -0.045, toss), lerp(-0.075, 0.012, toss)))
            spine_pitch = lerp(20.0, -8.0, toss)
            spine_yaw = lerp(-16.0, 10.0, toss)
            head_pitch = lerp(14.0, -18.0, toss)
            head_yaw = lerp(-6.0, -10.0, toss)
            hand_l_tgt = Vector((0.11, -0.27, lerp(0.49, 0.58, toss)))
            # Energetic forward-up superhero launch sweep!
            hand_r_tgt = Vector((lerp(-0.15, -0.09, toss), lerp(-0.25, -0.44, toss), lerp(0.46, 0.80, toss)))
            cape_billow = lerp(24.0, 34.0, math.sin(toss * math.pi))
        curl_l, curl_r = 65.0, 8.0

    elif f <= 248:
        # BEAT 4 & 5: Grounded Crouched Kite-Reeler Piloting Stance (steering Salagubang around corner!)
        spool_visible = True
        settle = smoothstep((f - 112) / 14.0)
        # Subtle steering lean as beetle banks right (-X is right? Wait: Jumong is at +X=+1.42! So steering toward +X = Left!)
        steer_wave = smoothstep((f - 130) / 36.0) * (1.0 - 0.25 * smoothstep((f - 210) / 28.0))
        # Tiny excited tug-cheer bump right when Pollen Dart tags Jumong at F198!
        tag_pop = math.sin(min(1.0, max(0.0, (f - 196) / 12.0)) * math.pi)
        reel_jiggle = math.sin((f - 112) * 0.35) * 0.014

        pelvis_off = Vector((0.03 * steer_wave, -0.04 * settle, lerp(0.012, -0.115, settle) + 0.018 * tag_pop))
        spine_pitch = lerp(-8.0, 24.0, settle) - 7.0 * tag_pop
        spine_yaw = lerp(10.0, 18.0 * steer_wave, settle)
        spine_roll = -8.0 * steer_wave
        head_pitch = lerp(-18.0, -10.0, settle) - 6.0 * tag_pop
        head_yaw = 18.0 * steer_wave + math.sin(t_sec * 3.0) * 4.0
        head_roll = -7.0 * steer_wave

        # Both hands working the karete spool & feeding/guiding the taut sinulid string in front of chest!
        hand_l_tgt = Vector((0.08 + 0.02 * steer_wave, -0.31, lerp(0.58, 0.47, settle) + 0.015 * tag_pop))
        hand_r_tgt = Vector((lerp(-0.09, -0.03 + 0.03 * steer_wave, settle), lerp(-0.44, -0.36, settle), lerp(0.80, 0.51 + reel_jiggle + 0.025 * tag_pop, settle)))
        elbow_pole_l = Vector((0.40, 0.05, 0.42))
        elbow_pole_r = Vector((-0.38, 0.05, 0.44))
        curl_l, curl_r = 68.0, 52.0
        cape_billow = 14.0 + 6.0 * tag_pop + 3.0 * math.sin(t_sec * 3.8)
        cape_sway = 10.0 * steer_wave

    else:
        # BEAT 6: Cheerful Reel-In Recall & Shoulder Catch!
        spool_visible = f <= 286
        rec = smoothstep((f - 248) / 26.0)
        yank = math.sin(min(1.0, (f - 248) / 14.0) * math.pi)
        pelvis_off = Vector((lerp(0.02, 0.0, rec), lerp(-0.04, 0.0, rec), lerp(-0.115, 0.0, rec) + 0.015 * yank))
        spine_pitch = lerp(24.0, 4.0, rec) - 6.0 * yank
        spine_yaw = lerp(14.0, 12.0, rec)
        head_pitch = lerp(-10.0, 2.0, rec)
        head_yaw = lerp(18.0, 24.0, rec)  # smiling warmly toward left shoulder as beetle lands!
        head_roll = lerp(-6.0, -7.0, rec)

        # Left hand reels spool back & tucks away; Right hand guides beetle playfully back to shoulder!
        hand_l_tgt = Vector((lerp(0.09, 0.18, rec), lerp(-0.31, -0.14, rec), lerp(0.47, 0.46, rec)))
        hand_r_tgt = Vector((lerp(-0.02, -0.17, rec), lerp(-0.36, -0.16, rec), lerp(0.51, 0.48, rec) + 0.14 * yank))
        curl_l = lerp(65.0, 30.0, rec)
        curl_r = lerp(50.0, 22.0, rec)
        cape_billow = 10.0 + 12.0 * yank

    # Apply spine, head & pelvis
    poser.set_pelvis_world_offset(pelvis_off)
    poser.set_world_delta("pelvis", (spine_pitch * 0.25, spine_roll * 0.3, spine_yaw * 0.3))
    poser.set_world_delta("spine_01", (spine_pitch * 0.25, spine_roll * 0.25, spine_yaw * 0.25))
    poser.set_world_delta("spine_02", (spine_pitch * 0.25, spine_roll * 0.25, spine_yaw * 0.25))
    poser.set_world_delta("spine_03", (spine_pitch * 0.25, spine_roll * 0.20, spine_yaw * 0.20))
    poser.set_world_delta("neck_01", (head_pitch * 0.35, head_roll * 0.35, head_yaw * 0.35))
    poser.set_world_delta("head", (head_pitch * 0.65, head_roll * 0.65, head_yaw * 0.65))

    # Clavicle lift support so arms reach cleanly forward without clipping shoulders
    poser.set_world_delta("clavicle_l", (0.0, 4.0, -6.0))
    poser.set_world_delta("clavicle_r", (0.0, -4.0, 6.0))

    # Exact 2-bone analytic IK for both legs (feet stay LOCKED on Z=0.000m ground!) & both arms!
    poser.solve_two_bone_ik("thigh_l", "calf_l", ankle_l, knee_pole_l)
    poser.solve_two_bone_ik("thigh_r", "calf_r", ankle_r, knee_pole_r)
    poser.solve_two_bone_ik("upperarm_l", "lowerarm_l", hand_l_tgt, elbow_pole_l)
    poser.solve_two_bone_ik("upperarm_r", "lowerarm_r", hand_r_tgt, elbow_pole_r)

    # Keep feet flat on ground regardless of knee flexion!
    poser.set_world_delta("foot_l", (-spine_pitch * 0.25, 0.0, 0.0))
    poser.set_world_delta("foot_r", (-spine_pitch * 0.25, 0.0, 0.0))

    poser.curl_fingers("l", curl_l)
    poser.curl_fingers("r", curl_r)
    poser.pose_cape(billow_deg=cape_billow, sway_deg=cape_sway, wave_phase=t_sec * 4.5)
    bpy.context.view_layer.update()

    # Return live world socket positions of Left Shoulder Perch, Right Palm, and Left Hand Spool!
    arm_mw = poser.arm.matrix_world
    shoulder_world = arm_mw @ poser.pb["clavicle_l"].tail + Vector((0.005, 0.002, 0.044))
    palm_r_world = arm_mw @ poser.pb["hand_r"].tail + Vector((0.0, -0.025, 0.022))
    spool_l_world = arm_mw @ poser.pb["hand_l"].tail + Vector((-0.015, -0.022, 0.005))
    return shoulder_world, palm_r_world, spool_l_world, spool_visible


def build_jumong_target_pose(j_poser, f):
    """C02 Jumong hiding around corner -> startled hit reaction & comic swat-off when Pollen Dart tags him at F198!"""
    j_poser.reset_pose()
    t_sec = (f - 1) / FPS
    breathe = math.sin(t_sec * 2.6)
    ankle_l = Vector((0.085, -0.06, 0.052))
    ankle_r = Vector((-0.085, -0.08, 0.052))
    pole_l = Vector((0.14, -0.55, 0.24))
    pole_r = Vector((-0.14, -0.55, 0.24))

    pelvis_z = -0.03 + 0.005 * breathe
    spine_p = 10.0
    spine_y = 0.0
    head_y = -12.0 + math.sin(t_sec * 1.8) * 10.0
    head_p = 2.0
    hand_l = Vector((0.18, -0.18, 0.45))
    hand_r = Vector((-0.18, -0.20, 0.46))

    if 197 <= f <= 265:
        # Startled flinch on golden pollen impact (F198-F212), then cheeky chest/face swat-off (F213-F255)!
        if f <= 212:
            hit = math.sin(min(1.0, (f - 197) / 14.0) * math.pi)
            pelvis_z = -0.03 - 0.042 * hit
            spine_p = 10.0 - 18.0 * hit
            head_p = -18.0 * hit
            head_y = -14.0 * hit
            # Natural startled protective recoil hands bent cleanly in front of chest (no T-pose!)
            hand_l = Vector((0.16, -0.26, 0.56 + 0.05 * hit))
            hand_r = Vector((-0.15, -0.27, 0.58 + 0.05 * hit))
        else:
            fade = 1.0 - smoothstep((f - 248) / 17.0)
            wave = math.sin((f - 212) * 0.55) * fade
            pelvis_z = -0.03 - 0.02 * fade
            spine_p = 12.0 + 4.0 * wave
            spine_y = 10.0 * wave
            head_y = -14.0 * wave
            head_p = 8.0 * fade
            # Brushing golden glowing pollen off his chest & waving at the buzzing beetle!
            hand_l = Vector((0.11 + 0.07 * wave, -0.32, 0.57 + 0.05 * abs(wave)))
            hand_r = Vector((-0.07 + 0.12 * wave, -0.34, 0.60 - 0.05 * wave))

    j_poser.set_pelvis_world_offset((0.0, 0.0, pelvis_z))
    j_poser.set_world_delta("spine_01", (spine_p * 0.4, 0.0, spine_y * 0.4))
    j_poser.set_world_delta("spine_03", (spine_p * 0.6, 0.0, spine_y * 0.6))
    j_poser.set_world_delta("head", (head_p, 0.0, head_y))
    j_poser.solve_two_bone_ik("thigh_l", "calf_l", ankle_l, pole_l)
    j_poser.solve_two_bone_ik("thigh_r", "calf_r", ankle_r, pole_r)
    j_poser.solve_two_bone_ik("upperarm_l", "lowerarm_l", hand_l, Vector((0.44, 0.10, 0.48)))
    j_poser.solve_two_bone_ik("upperarm_r", "lowerarm_r", hand_r, Vector((-0.44, 0.10, 0.48)))
    bpy.context.view_layer.update()


def set_beetle_bone_world(arm_b, bname, euler_deg):
    pb = arm_b.pose.bones[bname]
    rot_w = Euler(tuple(math.radians(a) for a in euler_deg), "XYZ").to_matrix()
    bm = pb.bone.matrix_local.to_3x3()
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (bm.transposed() @ rot_w @ bm).to_euler("XYZ")


def animate_beetle_wings_and_body(arm_b, f, flying_factor, bank_deg=0.0, recoil=0.0):
    """Pose Salagubang's elytra, high-speed flapping translucent amber hindwings, fan antennae & dangling legs."""
    for p in arm_b.pose.bones:
        p.rotation_mode = "XYZ"
        p.rotation_euler = (0.0, 0.0, 0.0)
        p.location = (0.0, 0.0, 0.0)
        p.scale = (1.0, 1.0, 1.0)

    ff = max(0.0, min(1.0, flying_factor))
    # Smoothly open glossy obsidian gull-wing elytra as ff goes 0 -> 1
    ely_pitch = lerp(0.0, 48.0, ff) + math.sin(f * 1.4) * 2.5 * ff
    ely_roll = lerp(0.0, 24.0, ff)
    ely_yaw = lerp(0.0, 40.0, ff)
    set_beetle_bone_world(arm_b, "elytron_l", (ely_pitch, -ely_roll, -ely_yaw))
    set_beetle_bone_world(arm_b, "elytron_r", (ely_pitch,  ely_roll,  ely_yaw))

    # Rapid buzzing hindwing flap while flying; cleanly tucked inside shell when perched (ff < 0.05)!
    if ff < 0.08:
        set_beetle_bone_world(arm_b, "wing_l", (-10.0, 0.0, 82.0))
        set_beetle_bone_world(arm_b, "wing_r", (-10.0, 0.0, -82.0))
        arm_b.pose.bones["wing_l"].scale = (0.32, 0.32, 0.32)
        arm_b.pose.bones["wing_r"].scale = (0.32, 0.32, 0.32)
    else:
        flap = math.sin(f * 2.65) * 34.0 * ff
        set_beetle_bone_world(arm_b, "wing_l", (10.0 + flap * 0.25, -10.0 + flap, 14.0))
        set_beetle_bone_world(arm_b, "wing_r", (10.0 + flap * 0.25,  10.0 - flap, -14.0))

    # Cute curious head look + fan antenna wiggle + Pollen Dart puff recoil!
    ant_wig = math.sin(f * 0.45) * 10.0
    set_beetle_bone_world(arm_b, "body", (10.0 * ff - 16.0 * recoil, bank_deg * 0.35, 0.0))
    set_beetle_bone_world(arm_b, "head", (-8.0 * ff + 14.0 * recoil, math.sin(f * 0.22) * 7.0 * (1.0 - ff), math.sin(f * 0.16) * 14.0 * (1.0 - ff)))
    set_beetle_bone_world(arm_b, "antenna_l", (-10.0 * ff + ant_wig * 0.6, 0.0, 12.0 + ant_wig))
    set_beetle_bone_world(arm_b, "antenna_r", (-10.0 * ff - ant_wig * 0.6, 0.0, -12.0 - ant_wig))

    # Playful dangling flight legs
    leg_kick = math.sin(f * 0.65) * 10.0 * ff
    set_beetle_bone_world(arm_b, "leg_f_l", (14.0 * ff + leg_kick, 0.0, -8.0 * ff))
    set_beetle_bone_world(arm_b, "leg_f_r", (14.0 * ff - leg_kick, 0.0,  8.0 * ff))
    set_beetle_bone_world(arm_b, "leg_b_l", (-12.0 * ff - leg_kick, 0.0, 10.0 * ff))
    set_beetle_bone_world(arm_b, "leg_b_r", (-12.0 * ff + leg_kick, 0.0, -10.0 * ff))

    for p in arm_b.pose.bones:
        p.keyframe_insert("rotation_euler", frame=f)
        if p.name in ("wing_l", "wing_r"):
            p.keyframe_insert("scale", frame=f)


def compute_beetle_world_transform(f, shoulder_w, palm_w):
    """
    Compute Salagubang world (location, euler, scale, flying_factor, bank_deg, recoil, tension_01) at frame f:
    - F001-F038: Perched snugly on Karding's left shoulder / cape collar (0.62x perch size, closed wings)
    - F039-F055: Playful hop arc off shoulder onto Karding's right palm
    - F056-F096: Figure-8 playful hover-buzz above right palm during Equip Hold!
    - F097-F182: Superhero launch & banked scouting flight AROUND the Barangay Corner Wall (X=0.58, Y=-1.65)
                 into clear sightline of hiding C02 Jumong at (1.42, -3.55)!
    - F183-F248: Hovering lock-on at scouting vantage (1.18, -2.25, 1.05), firing Pollen Dart at F185 w/ cute recoil!
    - F249-F282: Cheerful reeled-in zoom back around corner straight onto Karding's left shoulder!
    - F283-F300: Settled happily back on left shoulder with closed obsidian wings!
    """
    scout_vantage = Vector((1.16, -2.22, 1.04))
    jumong_chest = JUMONG_POS + Vector((0.0, 0.0, 0.56))

    if f <= 38:
        loc = shoulder_w.copy()
        rot = Euler((0.0, 0.0, math.radians(-18.0)), "XYZ")
        sc = 0.62
        ff, bank, rec, tens = 0.0, 0.0, 0.0, 0.0

    elif f <= 56:
        t = ease_in_out_cubic((f - 38) / 18.0)
        arc = math.sin(t * math.pi) * 0.14
        loc = shoulder_w.lerp(palm_w + Vector((0.0, 0.0, 0.06)), t) + Vector((0.0, 0.0, arc))
        rot = Euler((0.0, 0.0, math.radians(lerp(-18.0, 12.0, t))), "XYZ")
        sc = lerp(0.62, 0.72, t)
        ff = smoothstep((f - 38) / 8.0)
        bank = math.sin(t * math.pi) * 22.0
        rec, tens = 0.0, 0.05

    elif f <= 96:
        # Playful figure-8 equip hover above right palm!
        t_h = (f - 56) / 40.0
        fig_x = math.sin(t_h * math.pi * 2.0) * 0.085
        fig_y = math.sin(t_h * math.pi * 4.0) * 0.045
        fig_z = 0.11 + math.cos(t_h * math.pi * 2.0) * 0.032
        loc = palm_w + Vector((fig_x, fig_y - 0.03, fig_z))
        yaw = -fig_x * 220.0
        rot = Euler((0.0, math.radians(fig_x * 160.0), math.radians(yaw)), "XYZ")
        sc = 0.74
        ff, bank, rec, tens = 1.0, fig_x * 180.0, 0.0, 0.12

    elif f <= 182:
        # Superhero toss launch -> wide clean banked curve AROUND corner post (X>=0.95 clearance!) -> scout_vantage!
        t = ease_in_out_cubic((f - 96) / 86.0)
        p0 = palm_w + Vector((0.0, -0.04, 0.12))
        p1 = Vector((0.68, -0.78, 1.24))       # sweeps cleanly out to +X clearing corner post by >30cm!
        p2 = Vector((1.35, -1.52, 1.16))       # wide clean air clearance outside pillar edge (X=0.64)!
        p3 = scout_vantage
        loc = cubic_bezier(p0, p1, p2, p3, t)
        # Forward tangent for natural facing & aerodynamic bank!
        loc_next = cubic_bezier(p0, p1, p2, p3, min(1.0, t + 0.02))
        fwd = (loc_next - loc)
        if fwd.length < 1e-4:
            fwd = (jumong_chest - loc)
        fwd_xy = Vector((fwd.x, fwd.y, 0.0)).normalized()
        # Beetle forward is -Y -> yaw = atan2(fwd.x, -fwd.y)
        yaw = math.atan2(fwd_xy.x, -fwd_xy.y)
        # Smooth turn toward Jumong at end of flight
        to_j = (jumong_chest - loc).normalized()
        yaw_j = math.atan2(to_j.x, -to_j.y)
        blend_j = smoothstep((t - 0.72) / 0.28)
        yaw = lerp(yaw, yaw_j, blend_j)
        bank = math.sin(t * math.pi) * 28.0 * (1.0 - blend_j)
        pitch = math.radians(-10.0 * math.sin(t * math.pi))
        rot = Euler((pitch, math.radians(bank), yaw), "XYZ")
        sc = lerp(0.74, 0.96, smoothstep(t * 2.5))
        ff = 1.0
        rec = 0.0
        tens = smoothstep((t - 0.55) / 0.45)  # string pulls taut golden near corner scout reach!

    elif f <= 248:
        # Hovering lock-on at scouting vantage facing Jumong; fires Pollen Dart at F185 w/ cute recoil!
        bob_z = math.sin((f - 182) * 0.22) * 0.032
        bob_x = math.cos((f - 182) * 0.16) * 0.024
        rec = math.sin(min(1.0, max(0.0, (f - 184) / 10.0)) * math.pi) if 184 <= f <= 194 else 0.0
        to_j = (jumong_chest - scout_vantage).normalized()
        loc = scout_vantage + Vector((bob_x, 0.0, bob_z)) - to_j * (0.095 * rec)
        yaw_j = math.atan2(to_j.x, -to_j.y)
        pitch_j = math.asin(max(-0.5, min(0.5, to_j.z)))
        rot = Euler((pitch_j + math.radians(16.0 * rec), math.radians(bob_x * 160.0), yaw_j), "XYZ")
        sc = 0.96
        ff = 1.0
        bank = bob_x * 140.0
        tens = 0.92 + 0.08 * math.sin(f * 0.4)  # taut golden-amber max-leash warning shimmer!

    elif f <= 282:
        # Cheerful reel-in zoom cleanly AROUND the corner pillar (wide X>=1.0 clearance!) straight to Karding's left shoulder!
        t = ease_in_out_cubic((f - 248) / 34.0)
        p0 = scout_vantage
        p1 = Vector((1.28, -1.52, 1.15))
        p2 = Vector((0.76, -0.82, 1.04))
        p3 = shoulder_w
        loc = cubic_bezier(p0, p1, p2, p3, t)
        loc_next = cubic_bezier(p0, p1, p2, p3, min(1.0, t + 0.03))
        fwd = (loc_next - loc)
        yaw_f = math.atan2(fwd.x, -fwd.y) if fwd.length > 1e-4 else 0.0
        blend_land = smoothstep((t - 0.75) / 0.25)
        yaw = lerp(yaw_f, math.radians(-18.0), blend_land)
        rot = Euler((0.0, math.radians(-24.0 * math.sin(t * math.pi)), yaw), "XYZ")
        sc = lerp(0.96, 0.62, smoothstep((t - 0.4) / 0.6))
        ff = 1.0 - smoothstep((f - 274) / 8.0)
        bank = -22.0 * math.sin(t * math.pi)
        rec = 0.0
        tens = (1.0 - t) * 0.7

    else:
        # Settled happily back on left shoulder with closed obsidian wings!
        loc = shoulder_w.copy()
        rot = Euler((0.0, 0.0, math.radians(-18.0)), "XYZ")
        sc = 0.62
        ff, bank, rec, tens = 0.0, 0.0, 0.0, 0.0

    return loc, rot, sc, ff, bank, rec, tens


def keyframe_tether_curve(tether_obj, tether_mat, f, p_start, p_end, tension, visible):
    """
    Animate the 13-point live curved sinulid tether connecting Karding's karete spool to the Salagubang!
    - Smoothly wraps around the corner edge (X=0.66, Y=-1.52) whenever the beetle flies past the wall!
    - Drops in a natural cream catenary sag when slack -> pulls dead taut & shimmers warm gold at max range!
    """
    pts = tether_obj.data.splines[0].points
    n = len(pts)
    if not visible:
        tether_obj.scale = (0.0001, 0.0001, 0.0001)
        tether_obj.keyframe_insert("scale", frame=f)
        return

    tether_obj.scale = (1.0, 1.0, 1.0)
    tether_obj.keyframe_insert("scale", frame=f)

    # Corner guide point cleanly outside corner pillar edge (pillar X max = 0.64, Y = -1.50 -> clear at X=0.76, Y=-1.46!)
    needs_bend = p_end.y < -1.40
    corner_pt = Vector((0.78, -1.46, lerp(p_start.z, p_end.z, 0.50) + 0.05))

    for i in range(n):
        u = i / (n - 1)
        if needs_bend:
            # Smooth 2-stage bezier curve gliding naturally past the corner pillar!
            c1 = p_start.lerp(corner_pt, 0.65)
            c2 = corner_pt.lerp(p_end, 0.45)
            p = cubic_bezier(p_start, c1, c2, p_end, u)
        else:
            p = p_start.lerp(p_end, u)

        # Realistic slack catenary sag when close -> taut vibrating golden tension at max leash!
        sag = (1.0 - tension) * 0.12 * math.sin(u * math.pi)
        vibe = tension * 0.005 * math.sin(u * math.pi * 3.0 + f * 1.3) * math.sin(u * math.pi)
        p.z -= sag
        p.x += vibe
        pts[i].co = (p.x, p.y, p.z, 1.0)
        pts[i].keyframe_insert("co", frame=f)

    # Animate shader warm-gold tension shimmer near max leash!
    bsdf = next(n for n in tether_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Emission Strength"].default_value = lerp(0.18, 2.2, tension ** 1.6)
    bsdf.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def keyframe_pollen_tag_vfx(vfx, f, arm_b, jumong_pos):
    """
    Animate Option A Pollen/Sparkle Tag Dart & 3x Pulsing Sonar Reveal Rings:
    - F185-F198: Glowing golden Pollen Orb rockets from Salagubang's snout to Jumong's chest w/ 6 trailing sparkle puffs!
    - F198-F258: Sticks & bursts on Jumong's chest, emitting 3 pulsing warm-gold concentric Sonar Reveal Rings
                 + rotating golden Tag-Ping Diamond above Jumong's head (through-wall reveal read)!
    """
    orb = vfx["pollen_orb"]
    puffs = vfx["puffs"]
    rings = vfx["sonar_rings"]
    badge = vfx["tag_badge"]
    jumong_chest = jumong_pos + Vector((0.0, 0.08, 0.56))
    jumong_overhead = jumong_pos + Vector((0.0, 0.0, 1.24))

    # Muzzle world position at F185 (approximate stable launch origin from scout vantage)
    launch_origin = Vector((1.18, -2.32, 1.00))

    if f < 185 or f > 258:
        orb.scale = (0.0001, 0.0001, 0.0001)
        orb.keyframe_insert("scale", frame=f)
        for po in puffs:
            po.scale = (0.0001, 0.0001, 0.0001)
            po.keyframe_insert("scale", frame=f)
        for sr in rings:
            sr.scale = (0.0001, 0.0001, 0.0001)
            sr.keyframe_insert("scale", frame=f)
        badge.scale = (0.0001, 0.0001, 0.0001)
        badge.keyframe_insert("scale", frame=f)
        return

    if f <= 198:
        # Flight of Pollen Dart projectile!
        t = (f - 185) / 13.0
        arc = math.sin(t * math.pi) * 0.14
        pos = launch_origin.lerp(jumong_chest, t) + Vector((0.0, 0.0, arc))
        orb.location = pos
        orb.rotation_euler = (f * 0.25, f * 0.32, 0.0)
        sc = lerp(0.55, 1.45, smoothstep(t * 2.0))
        orb.scale = (sc, sc, sc)
        orb.keyframe_insert("location", frame=f)
        orb.keyframe_insert("rotation_euler", frame=f)
        orb.keyframe_insert("scale", frame=f)

        # Trailing soft golden pollen motes behind the flying orb!
        for idx, po in enumerate(puffs):
            lag = max(0.0, t - (idx + 1) * 0.09)
            p_pos = launch_origin.lerp(jumong_chest, lag) + Vector((math.sin(idx * 2.1 + f * 0.4) * 0.04, 0.0, math.sin(lag * math.pi) * 0.14 + math.cos(idx * 1.7) * 0.035))
            po.location = p_pos
            ps = max(0.0001, (1.0 - idx * 0.13) * 1.1 * (1.0 if lag > 0.01 else 0.0001))
            po.scale = (ps, ps, ps)
            po.keyframe_insert("location", frame=f)
            po.keyframe_insert("scale", frame=f)

        for sr in rings:
            sr.scale = (0.0001, 0.0001, 0.0001)
            sr.keyframe_insert("scale", frame=f)
        badge.scale = (0.0001, 0.0001, 0.0001)
        badge.keyframe_insert("scale", frame=f)

    else:
        # IMPACT SPLASH + 3× PULSING GOLDEN SONAR REVEAL RINGS ON C02 JUMONG (F199-F258)!
        dt = f - 198
        # Pollen orb squashes/pops into glowing sticking pollen cloud on Jumong's chest, then fades cleanly
        pop = 1.0 - smoothstep((dt - 4) / 26.0)
        orb.location = jumong_chest
        sc_o = max(0.0001, (1.85 + 0.65 * math.sin(min(1.0, dt / 6.0) * math.pi)) * pop)
        orb.scale = (sc_o, sc_o, sc_o)
        orb.keyframe_insert("location", frame=f)
        orb.keyframe_insert("scale", frame=f)

        # 6 playful expanding golden pollen splash puffs bursting outward around Jumong's torso!
        for idx, po in enumerate(puffs):
            ang = idx * (math.pi / 3.0) + 0.3
            rad = 0.10 + ease_out_cubic(min(1.0, dt / 18.0)) * 0.34
            po.location = jumong_chest + Vector((math.cos(ang) * rad, math.sin(ang) * 0.18, math.sin(ang) * rad * 0.8 + dt * 0.006))
            ps = max(0.0001, 1.35 * (1.0 - smoothstep((dt - 6) / 22.0)))
            po.scale = (ps, ps, ps)
            po.keyframe_insert("location", frame=f)
            po.keyframe_insert("scale", frame=f)

        # 3 crisp Sova-style concentric Sonar Reveal Pings pulsing at F199, F217, F235!
        ping_starts = (199, 217, 235)
        for idx, (sr, p_start) in enumerate(zip(rings, ping_starts)):
            sr.location = jumong_chest + Vector((0.0, 0.0, 0.05))
            # Tilt slightly toward camera & expand radially!
            sr.rotation_euler = (math.radians(8.0), 0.0, math.radians(-18.0))
            if p_start <= f <= p_start + 20:
                pt = (f - p_start) / 20.0
                r_sc = lerp(1.5, 9.2, ease_out_cubic(pt))
                # Brief fade-out shrink at very tail
                if pt > 0.82:
                    r_sc *= max(0.001, 1.0 - (pt - 0.82) / 0.18)
                sr.scale = (r_sc, r_sc, r_sc)
            else:
                sr.scale = (0.0001, 0.0001, 0.0001)
            sr.keyframe_insert("location", frame=f)
            sr.keyframe_insert("rotation_euler", frame=f)
            sr.keyframe_insert("scale", frame=f)

        # Overhead floating golden Tag-Ping Diamond (pulsing on each of the 3 sonar beats!)
        fade_b = 1.0 - smoothstep((f - 246) / 12.0)
        pulse_b = 1.0 + 0.28 * abs(math.sin((f - 199) * (math.pi / 18.0)))
        badge.location = jumong_overhead + Vector((0.0, 0.0, math.sin(f * 0.25) * 0.045))
        badge.rotation_euler = (0.0, 0.0, f * 0.14)
        bs = max(0.0001, pulse_b * fade_b)
        badge.scale = (bs, bs, bs)
        badge.keyframe_insert("location", frame=f)
        badge.keyframe_insert("rotation_euler", frame=f)
        badge.keyframe_insert("scale", frame=f)


def build_cameras(col_cam, arm_b):
    """
    Create 4 director cameras:
    1. CAM_Showcase_Hero (active default): Clean wide sunlit 3/4 view reading Karding, Corner Wall, Salagubang & Jumong!
    2. CAM_Beetle_POV: True Sova-Drone full Beetle POV riding directly behind the buzzing masked Salagubang!
    3. CAM_Karding_CasterPOV: Over-the-shoulder TPS framing showing Karding's left-shoulder perch & playful palm equip!
    4. CAM_Target_TaggedPOV: Close framing on C02 Jumong getting hit by the golden Pollen Orb & 3× Sonar Rings!
    """
    def make_cam(name, lens, loc, target):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.02
        co = bpy.data.objects.new(name, cd)
        co.location = Vector(loc)
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        link_obj(co, col_cam)
        return co

    cam_hero = make_cam("CAM_Showcase_Hero", 36.0, (2.68, 1.55, 1.82), (0.48, -1.48, 0.58))
    cam_caster = make_cam("CAM_Karding_CasterPOV", 46.0, (-0.75, 1.18, 0.96), (0.04, -0.35, 0.60))
    cam_target = make_cam("CAM_Target_TaggedPOV", 45.0, (0.05, -2.05, 1.05), (1.35, -3.50, 0.68))

    # True Sova-Drone Beetle POV camera riding ~0.42m behind & slightly above the masked Salagubang!
    cd_b = bpy.data.cameras.new("CAM_Beetle_POV")
    cd_b.lens = 28.0
    cd_b.clip_start = 0.02
    cam_beetle = bpy.data.objects.new("CAM_Beetle_POV", cd_b)
    link_obj(cam_beetle, col_cam)
    return {"hero": cam_hero, "caster": cam_caster, "target": cam_target, "beetle": cam_beetle}


def bake_standalone_game_actions(k_arm, b_arm, j_arm):
    """
    Save clean standalone game-ready Unity animation clips alongside the master showcase actions:
    - AN_C08_Karding_Skill1_Equip / EquipHoldLoop / Launch / PilotLoop / Recall
    - AN_Salagubang_ShoulderPerch / FlyHoverLoop / PollenFire / StringSnapEscape
    """
    def slice_action(src_act, new_name, f_start, f_end):
        dst = src_act.copy()
        dst.name = new_name
        # Blender 5.x slotted action fcurves live inside layers -> strips -> channelbags!
        for layer in dst.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        # Keep only keyframes in [f_start, f_end] shifted to start at frame 1
                        kept = [(kp.co.x - f_start + 1.0, kp.co.y) for kp in fc.keyframe_points if f_start <= kp.co.x <= f_end]
                        fc.keyframe_points.clear()
                        for fx, fy in kept:
                            fc.keyframe_points.insert(fx, fy)
                        fc.update()
        dst.use_fake_user = True
        return dst

    k_src = k_arm.animation_data.action
    k_src.name = "AN_C08_Karding_Skill1_Showcase"
    k_src.use_fake_user = True
    slice_action(k_src, "AN_C08_Karding_Skill1_Equip", 37, 60)
    slice_action(k_src, "AN_C08_Karding_Skill1_EquipHoldLoop", 56, 88)
    slice_action(k_src, "AN_C08_Karding_Skill1_Launch", 89, 112)
    slice_action(k_src, "AN_C08_Karding_Skill1_PilotLoop", 130, 190)
    slice_action(k_src, "AN_C08_Karding_Skill1_Recall", 249, 276)

    b_src = b_arm.animation_data.action
    b_src.name = "AN_Salagubang_Showcase"
    b_src.use_fake_user = True
    slice_action(b_src, "AN_Salagubang_ShoulderPerch", 1, 36)
    slice_action(b_src, "AN_Salagubang_FlyHoverLoop", 150, 174)
    slice_action(b_src, "AN_Salagubang_PollenFire", 183, 200)

    j_src = j_arm.animation_data.action
    j_src.name = "AN_C02_Jumong_Target_SalagubangTagged"
    j_src.use_fake_user = True


def render_review_shots(cams):
    os.makedirs(OUT_RENDER_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"

    shots = [
        ("01_f018_shoulder_perch.png",      18,  cams["caster"]),
        ("02_f068_playful_equip_buzz.png",  68,  cams["caster"]),
        ("03_f104_launch_toss.png",        104,  cams["caster"]),
        ("04_f152_corner_flight_hero.png", 152,  cams["hero"]),
        ("05_f186_beetle_pov_scout.png",   186,  cams["beetle"]),
        ("06_f202_pollen_tag_hit.png",     202,  cams["target"]),
        ("07_f222_sonar_ping_hero.png",    222,  cams["hero"]),
        ("08_f264_reelin_recall.png",      264,  cams["hero"]),
    ]
    for fname, frame, cam in shots:
        scene.frame_set(frame)
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT_RENDER_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # Set clean Hero camera & start on F152 (dynamic corner flight!) or F001 for instant play!
    scene.camera = cams["hero"]
    scene.frame_set(1)


def main():
    clean_base_scene()
    col_beetle = ensure_collection("COL_Salagubang_Skill1")
    col_fx = ensure_collection("COL_FX_Salagubang")
    col_env = ensure_collection("COL_ENV_CornerShowcase")
    col_cam = ensure_collection("COL_CAM_Skill1")

    loaded = append_salagubang_assets(col_beetle, col_fx)
    build_barangay_corner_wall(col_env)
    vfx = build_extra_vfx(col_fx, loaded)

    k_arm = bpy.data.objects["C08_Karding_Armature"]
    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    b_arm = loaded["ARM_Salagubang"]
    spool = loaded["SM_Prop_KareteSpool"]

    k_poser = AnalyticRigPoser(k_arm)
    j_poser = AnalyticRigPoser(j_arm)
    cams = build_cameras(col_cam, b_arm)

    # Animate every 2 frames smoothly for fast clean spline evaluation (and exact every frame around impacts F182..F210!)
    key_frames = sorted(set(list(range(1, 301, 2)) + list(range(182, 212)) + [1, 36, 37, 38, 56, 88, 96, 112, 182, 185, 198, 248, 282, 300]))

    for f in key_frames:
        bpy.context.scene.frame_set(f)
        shoulder_w, palm_w, spool_w, spool_vis = build_karding_pose_at_frame(k_poser, f)
        k_poser.keyframe_all(f)

        build_jumong_target_pose(j_poser, f)
        j_poser.keyframe_all(f)

        # Place wooden karete spool snugly inside Karding's Left Hand!
        spool.location = spool_w
        spool.rotation_euler = (math.radians(78.0), math.radians(15.0), math.radians(24.0 + f * (2.8 if 112 <= f <= 270 else 0.0)))
        sp_sc = 1.15 if spool_vis else 0.0001
        spool.scale = (sp_sc, sp_sc, sp_sc)
        spool.keyframe_insert("location", frame=f)
        spool.keyframe_insert("rotation_euler", frame=f)
        spool.keyframe_insert("scale", frame=f)

        # Position & pose Salagubang
        b_loc, b_rot, b_sc, ff, bank, rec, tens = compute_beetle_world_transform(f, shoulder_w, palm_w)
        b_arm.location = b_loc
        b_arm.rotation_euler = b_rot
        b_arm.scale = (b_sc, b_sc, b_sc)
        b_arm.keyframe_insert("location", frame=f)
        b_arm.keyframe_insert("rotation_euler", frame=f)
        b_arm.keyframe_insert("scale", frame=f)
        animate_beetle_wings_and_body(b_arm, f, ff, bank, rec)

        # Show high-speed translucent golden wing blur fans only while hovering/flying!
        for wb in vfx["wing_blurs"]:
            wbs = 1.0 if ff > 0.55 else 0.0001
            wb.scale = (wbs, wbs, wbs)
            wb.keyframe_insert("scale", frame=f)

        # Live curved cream->gold sinulid tether from wooden spool to Salagubang waist knot!
        knot_w = b_loc + Vector((0.0, 0.0, 0.015 * b_sc))
        keyframe_tether_curve(vfx["tether"], vfx["tether_mat"], f, spool_w, knot_w, tens, visible=(f >= 44 and f <= 284))

        # Pollen Dart & 3× Concentric Sonar Reveal Rings!
        keyframe_pollen_tag_vfx(vfx, f, b_arm, JUMONG_POS)

        # Full Sova-Drone Beetle POV camera riding cleanly above & behind the buzzing masked Salagubang
        # so the player sees BOTH the glossy black gull-wing beetle AND clear target sightline to Jumong!
        b_fwd = b_rot.to_matrix() @ Vector((0.0, -1.0, 0.0))
        cam_b_loc = b_loc - b_fwd * 0.56 + Vector((0.0, 0.0, 0.25))
        cam_b_tgt = b_loc + b_fwd * 1.40 + Vector((0.0, 0.0, -0.18))
        cams["beetle"].location = cam_b_loc
        cams["beetle"].rotation_euler = (cam_b_tgt - cam_b_loc).to_track_quat("-Z", "Y").to_euler()
        cams["beetle"].keyframe_insert("location", frame=f)
        cams["beetle"].keyframe_insert("rotation_euler", frame=f)

    # Bake standalone clean Unity-exportable game actions!
    bake_standalone_game_actions(k_arm, b_arm, j_arm)

    # Render all 8 verification shots across every beat & POV!
    render_review_shots(cams)

    # Save final live Blender review scene!
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED_SKILL1_SCENE:", OUT_BLEND)
    print("ACTIONS_SAVED:", [a.name for a in bpy.data.actions if "Salagubang" in a.name or "Skill1" in a.name])


if __name__ == "__main__":
    main()
