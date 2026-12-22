"""
Build C08 Karding's Ultimate: Seeker's Count (Tagu-Taguan — Option A: Maliwanag ang Buwan, Self-Centered Base).
Blender 5.3 production showcase scene + standalone Unity-ready animation actions + 2-View-Layer Through-Wall Moonlight Reveal!

Outputs:
  - /Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Ult_SeekersCount.blend
  - 6 Multi-angle EEVEE + Compositor QA renders in scratch/karding_ult_qa/

Timeline (270 frames @ 30fps = 9.0 seconds):
  F001-F020 : Playful Taya stance drop onto glowing Chalk Moon-Base (enemies 100% hidden behind 2 solid barangay walls!)
  F021-F046 : Count "3..." — Both hands cover cardboard domino mask, eyes shut, chalk "3" pops in, DIY Parol Moon-Lantern rises!
  F047-F070 : Count "2..." — Playful kid-sway bounce, chalk arrow 3->2 + "2" pops in, overhead star garland unfurls!
  F071-F095 : Count "1..." + CHEEKY PEEK! — Right fingers crack open + eyeBlinkRight snaps OPEN to peek mischievously, knees coil!
  F096-F132 : "HULI KA!" BURST + PULSE 1! — Joyful superhero hop, arms fling wide, floral kumot cape billows, Parol Moon-Lantern
              blasts Silvery-Indigo Starlight Recon Dome #1 straight through BOTH walls -> BOTH Jumong & Kikay startle & blaze
              through the solid walls under Golden Moonlight Spotlight Shafts + Warm Amber Silhouettes + Domino-Mask Crests!
  F133-F180 : Active Seeker Stance + PULSE 2 (F146) — Karding points playfully ("Huli ka!"), Dome #2 sweeps & re-pulses reveal!
  F181-F234 : Final Chase-Ready Stance + PULSE 3 (F192) — Dome #3 sweeps final moonlight pulse, Moon-Lantern floats up & dissolves!
  F235-F270 : Smooth settle back to combat-ready idle for seamless showcase loop!

Blender 5.3 APIs used:
  - scene.render.engine = 'BLENDER_EEVEE'
  - scene.compositing_node_group + ng.interface.new_socket + NodeGroupOutput (no legacy scene.node_tree / CompositorNodeComposite)
  - CompositorNodeGlare Type='Fog Glow', Quality='Medium'
  - mesh.set_sharp_from_angle(angle=...)
  - mat.surface_render_method = 'BLENDED'
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion, Matrix

MM = 0.001
FPS = 30
FRAME_START = 1
FRAME_END = 270

BASE_SKILL1_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Skill1_Salagubang.blend"
PROPS_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/SM_Prop_BuwanLantern.blend"
KIKAY_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C07_Kikay/C07_Kikay.blend"
OUT_BLEND = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP/final characters/C08_Karding/C08_Karding_Ult_SeekersCount.blend"
OUT_QA_DIR = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/scratch/karding_ult_qa"


# ---------------------------------------------------------------------------
# Math & Rigging Helpers (Exact World-Space Twist-Free 2-Bone IK!)
# ---------------------------------------------------------------------------

def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def overshoot_pop(t):
    """Snappy Pixar squash-and-stretch elastic pop from 0 -> 1.24 -> 1.0 over t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    if t < 0.55:
        u = t / 0.55
        return smoothstep(u) * 1.24
    else:
        u = (t - 0.55) / 0.45
        return lerp(1.24, 1.0, smoothstep(u))


def set_bone_arm_basis(arm, bone_name, target_x, target_y, target_z):
    pb = arm.pose.bones[bone_name]
    pb.rotation_mode = "QUATERNION"
    M_target = Matrix((
        (target_x.x, target_y.x, target_z.x),
        (target_x.y, target_y.y, target_z.y),
        (target_x.z, target_y.z, target_z.z),
    ))
    pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()
    M_rest_posed = pb.matrix.to_3x3()
    pb.rotation_quaternion = (M_rest_posed.transposed() @ M_target).to_quaternion()


def solve_2bone_ik(arm, upper_name, lower_name, target_arm_pos, pole_arm_pos, lower_z_hint=None):
    """Exact analytic 2-bone IK solver in armature space with optional twist-free lower-limb roll hint."""
    pb_u = arm.pose.bones[upper_name]
    pb_l = arm.pose.bones[lower_name]
    pb_u.rotation_mode = "QUATERNION"
    pb_l.rotation_mode = "QUATERNION"
    pb_u.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    pb_l.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()

    A = pb_u.head.copy()
    L1 = pb_u.bone.length
    L2 = pb_l.bone.length
    T = Vector(target_arm_pos)
    P = Vector(pole_arm_pos)

    to_t = T - A
    dist = max(0.015, min(L1 + L2 - 0.002, to_t.length))
    dir_at = to_t.normalized()

    to_p = P - A
    bend_perp = to_p - dir_at * to_p.dot(dir_at)
    if bend_perp.length < 1e-5:
        bend_perp = Vector((0.0, -1.0, 0.0))
    bend_perp.normalize()

    cos_a = max(-1.0, min(1.0, (L1 * L1 + dist * dist - L2 * L2) / (2.0 * L1 * dist)))
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    B = A + dir_at * (L1 * cos_a) + bend_perp * (L1 * sin_a)

    # Aim upper bone Y along (B - A)
    desired_u = (B - A).normalized()
    cur_u_m = pb_u.matrix.to_3x3()
    dq_u = cur_u_m.col[1].normalized().rotation_difference(desired_u)
    pb_u.rotation_quaternion = (cur_u_m.transposed() @ dq_u.to_matrix() @ cur_u_m).to_quaternion()
    bpy.context.view_layer.update()

    B_act = pb_l.head.copy()
    y_l = (T - B_act).normalized()
    if lower_z_hint is not None:
        hint = Vector(lower_z_hint).normalized()
        z_l = hint - y_l * hint.dot(y_l)
        if z_l.length < 1e-4:
            z_l = Vector((0.0, 0.0, 1.0)) - y_l * y_l.z
        z_l.normalize()
        x_l = y_l.cross(z_l).normalized()
        z_l = x_l.cross(y_l).normalized()
        set_bone_arm_basis(arm, lower_name, x_l, y_l, z_l)
    else:
        cur_l_m = pb_l.matrix.to_3x3()
        dq_l = cur_l_m.col[1].normalized().rotation_difference(y_l)
        pb_l.rotation_quaternion = (cur_l_m.transposed() @ dq_l.to_matrix() @ cur_l_m).to_quaternion()
    bpy.context.view_layer.update()


def solve_arm_and_wrist(arm, side, wrist_pos, pole_pos, y_hand, palm_target_dir):
    """
    Twist-free arm IK + exact ergonomic hand orientation for either 'l' or 'r'!
    Remember verified C08_Karding hand axes:
      - hand_l: +Y = wrist->knuckles, -Z = PALM INWARD, +X = radial/thumb? Let's use exact rest-basis alignment!
        Wait: hand_l rest: X=(-0.31,-0.93,0.20), Y=(0.62,-0.36,-0.70), Z=(0.73,-0.09,0.68)
        In rest pose hand_l hangs down-left (+X, -Z), palm faces TORSO (-X) -> which is `-Z` of hand_l!
      - hand_r: X=(-0.10,-0.85,0.52), Y=(-0.62,-0.36,-0.70), Z=(0.78,-0.39,-0.49)
        In rest pose hand_r hangs down-right (-X, -Z), palm faces TORSO (+X) -> which is `+Z` of hand_r!
    """
    u_bn = f"upperarm_{side}"
    l_bn = f"lowerarm_{side}"
    h_bn = f"hand_{side}"

    y_h = Vector(y_hand).normalized()
    p_dir = Vector(palm_target_dir).normalized()
    # Map palm_target_dir onto hand's true palm normal (+Z for right hand, -Z for left hand)
    z_want = p_dir if side == "r" else -p_dir
    z_h = z_want - y_h * z_want.dot(y_h)
    if z_h.length < 1e-4:
        z_h = Vector((0.0, 1.0, 0.0)) - y_h * y_h.y
    z_h.normalize()
    x_h = y_h.cross(z_h).normalized()
    z_h = x_h.cross(y_h).normalized()

    # Compute twist-free lowerarm Z hint from rest-pose relative matrix between hand and lowerarm!
    M_rest_l = arm.data.bones[l_bn].matrix_local.to_3x3()
    M_rest_h = arm.data.bones[h_bn].matrix_local.to_3x3()
    R_h_to_l = M_rest_h.transposed() @ M_rest_l
    M_hand_t = Matrix((
        (x_h.x, y_h.x, z_h.x),
        (x_h.y, y_h.y, z_h.y),
        (x_h.z, y_h.z, z_h.z),
    ))
    z_hint_l = (M_hand_t @ R_h_to_l).col[2].normalized()

    solve_2bone_ik(arm, u_bn, l_bn, wrist_pos, pole_pos, lower_z_hint=z_hint_l)
    set_bone_arm_basis(arm, h_bn, x_h, y_h, z_h)
    bpy.context.view_layer.update()


def set_euler_q(arm, bn, deg, frame=None):
    pb = arm.pose.bones.get(bn)
    if not pb:
        return
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Euler(tuple(math.radians(a) for a in deg), "XYZ").to_quaternion()
    if frame is not None:
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def clear_all_pose_keys(arm, action_name):
    if arm.animation_data:
        arm.animation_data_clear()
    arm.animation_data_create()
    act = bpy.data.actions.new(action_name)
    arm.animation_data.action = act
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.location = (0.0, 0.0, 0.0)
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = (1.0, 1.0, 1.0)
    return act


# ---------------------------------------------------------------------------
# 1. Clean Stage Setup: Strip Skill 1 Props, Add Wall 2 & Append C07 Kikay!
# ---------------------------------------------------------------------------

def setup_ult_stage():
    bpy.ops.wm.open_mainfile(filepath=BASE_SKILL1_BLEND)
    scene = bpy.context.scene

    # Remove old Skill 1 collections, props, thermal overlay, compositor, & extra view layers!
    remove_col_names = ("COL_Salagubang_Skill1", "COL_ThermalReveal")
    for cname in remove_col_names:
        c = bpy.data.collections.get(cname)
        if c:
            for obj in list(c.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.collections.remove(c)

    # Also clean any stray Salagubang/FX/Thermal/Camera objects
    for obj in list(bpy.data.objects):
        if any(k in obj.name for k in ("Salagubang", "KareteSpool", "ThermalOverlay", "FX_V2_", "CAM_")):
            bpy.data.objects.remove(obj, do_unlink=True)

    # Remove extra view layers so we build fresh clean ViewLayer + VL_MoonlightReveal
    for vl in list(scene.view_layers):
        if vl.name != "ViewLayer":
            scene.view_layers.remove(vl)
    bpy.context.window.view_layer = scene.view_layers["ViewLayer"]

    # Ensure ALL scene objects live inside dedicated child collections (NEVER loose in root scene.collection!)
    # so VL_MoonlightReveal can cleanly exclude environment/walls and render through-wall reveals 100% UNOBSTRUCTED!
    col_env = bpy.data.collections.get("COL_Environment")
    if not col_env:
        col_env = bpy.data.collections.new("COL_Environment")
        scene.collection.children.link(col_env)
    for ob in list(scene.collection.objects):
        scene.collection.objects.unlink(ob)
        if ob.name not in col_env.objects:
            col_env.objects.link(ob)

    # Ensure C08 Karding & BOTH hiding enemies are staged for a breathtaking Option-A 3/4 Pixar composition:
    # Karding stands in left-foreground facing front-right (-Y/+X), while Wall 1 (Jumong) & Wall 2 (Kikay)
    # angle across center-right and far-right so BOTH enemies are 100% occluded before F110 and blaze right through after!
    k_arm = bpy.data.objects["C08_Karding_Armature"]
    k_arm.location = (0.0, 0.0, 0.0)
    k_arm.rotation_mode = "XYZ"
    k_arm.rotation_euler = (0.0, 0.0, math.radians(-18.0))  # faces front-3/4 toward Hero camera!

    j_arm = bpy.data.objects["C02_Jumong_Armature"]
    j_arm.location = (1.82, 0.65, 0.0)
    j_arm.rotation_mode = "XYZ"
    j_arm.rotation_euler = (0.0, 0.0, math.radians(-15.0))  # crouched behind Wall 1 facing front-right!

    # Reposition & upgrade Barangay Wall 1 (Cream + Teal + Terracotta street wall hiding C02 Jumong!)
    for obj in list(bpy.data.objects):
        if "ENV_CornerWall" in obj.name or "ENV_UltWall" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)

    def make_barangay_wall(name_prefix, center, length, height, thickness, yaw_deg, add_pillar_end=1):
        """Create stylized pastel cream + tropical teal + terracotta-capped Philippine barangay wall!"""
        m_cream = bpy.data.materials.get("MAT_Env_WallCream") or bpy.data.materials.new("MAT_Env_WallCream")
        m_cream.use_nodes = True
        bsdf_c = m_cream.node_tree.nodes.get("Principled BSDF")
        if bsdf_c:
            bsdf_c.inputs["Base Color"].default_value = (0.86, 0.84, 0.78, 1.0)
            bsdf_c.inputs["Roughness"].default_value = 0.78

        m_teal = bpy.data.materials.get("MAT_Env_WallTeal") or bpy.data.materials.new("MAT_Env_WallTeal")
        m_teal.use_nodes = True
        bsdf_t = m_teal.node_tree.nodes.get("Principled BSDF")
        if bsdf_t:
            bsdf_t.inputs["Base Color"].default_value = (0.20, 0.62, 0.64, 1.0)
            bsdf_t.inputs["Roughness"].default_value = 0.72

        m_cap = bpy.data.materials.get("MAT_Env_WallCap") or bpy.data.materials.new("MAT_Env_WallCap")
        m_cap.use_nodes = True
        bsdf_cap = m_cap.node_tree.nodes.get("Principled BSDF")
        if bsdf_cap:
            bsdf_cap.inputs["Base Color"].default_value = (0.76, 0.44, 0.28, 1.0)
            bsdf_cap.inputs["Roughness"].default_value = 0.65

        parent_e = bpy.data.objects.new(f"{name_prefix}_Root", None)
        parent_e.location = center
        parent_e.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
        col_env.objects.link(parent_e)

        def add_beveled_box(bname, loc, dims, mat):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=dims, verts=bm.verts)
            bmesh.ops.bevel(bm, geom=bm.edges, offset=0.015, segments=2, affect="EDGES")
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(bname)
            bm.to_mesh(me)
            bm.free()
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(40.0))
            ob = bpy.data.objects.new(bname, me)
            ob.data.materials.append(mat)
            ob.parent = parent_e
            ob.location = loc
            col_env.objects.link(ob)
            return ob

        wainscot_h = height * 0.42
        upper_h = height - wainscot_h
        add_beveled_box(f"{name_prefix}_Teal", (0.0, 0.0, wainscot_h * 0.5), (length, thickness, wainscot_h), m_teal)
        add_beveled_box(f"{name_prefix}_Cream", (0.0, 0.0, wainscot_h + upper_h * 0.5), (length, thickness * 0.96, upper_h), m_cream)
        add_beveled_box(f"{name_prefix}_Cap", (0.0, 0.0, height + 0.045), (length + 0.06, thickness + 0.07, 0.09), m_cap)

        if add_pillar_end != 0:
            px = add_pillar_end * (length * 0.5 + 0.10)
            add_beveled_box(f"{name_prefix}_Pillar", (px, 0.0, (height + 0.06) * 0.5), (0.34, thickness + 0.08, height + 0.06), m_cream)
            add_beveled_box(f"{name_prefix}_PillarCap", (px, 0.0, height + 0.115), (0.42, thickness + 0.15, 0.10), m_cap)

        return parent_e

    # Wall 1: Iconic Option-A Barangay street wall running cleanly across center-right, 100% occluding C02 Jumong!
    # Camera sits in front-left (-Y), looking toward +Y/+X -> Wall 1 sits at Y=0.05 (IN FRONT of Jumong at Y=+0.65)!
    make_barangay_wall("ENV_UltWall_Right", (2.05, 0.05, 0.0), length=2.45, height=1.58, thickness=0.26, yaw_deg=-10.0, add_pillar_end=-1)
    # Wall 2: Second barangay courtyard wall angled behind-left/center, 100% occluding C07 Kikay!
    make_barangay_wall("ENV_UltWall_Back", (-0.85, 1.85, 0.0), length=2.15, height=1.55, thickness=0.26, yaw_deg=16.0, add_pillar_end=1)

    # Append C07 Kikay cleanly as our 2nd hidden enemy crouched behind Wall 2 (Y=+2.55 behind Wall 2 at Y=+1.85!)
    col_kikay = bpy.data.collections.new("COL_C07_Kikay")
    scene.collection.children.link(col_kikay)
    want_k = {"C07_Kikay_Armature", "C07_Kikay_LOD0", "SM_WaistRope_C07_Kikay_LOD0"}
    with bpy.data.libraries.load(KIKAY_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want_k]
    for ob in data_to.objects:
        if ob:
            col_kikay.objects.link(ob)

    kik_arm = bpy.data.objects["C07_Kikay_Armature"]
    kik_arm.location = (-0.85, 2.55, 0.0)
    kik_arm.rotation_mode = "XYZ"
    kik_arm.rotation_euler = (0.0, 0.0, math.radians(18.0))  # crouched behind Wall 2!

    # Append all 10 verified Hero Props from SM_Prop_BuwanLantern.blend into COL_Ult_SeekersCount!
    col_ult = bpy.data.collections.new("COL_Ult_SeekersCount")
    scene.collection.children.link(col_ult)
    with bpy.data.libraries.load(PROPS_BLEND, link=False) as (data_from, data_to):
        data_to.objects = list(data_from.objects)
    for ob in data_to.objects:
        if ob:
            col_ult.objects.link(ob)

    # Warm dusk-twilight Pixar barangay atmosphere (makes Honey-Gold Moon-Lantern & Silvery-Indigo Dome SING!)
    world = scene.world
    if world and world.use_nodes:
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.14, 0.17, 0.28, 1.0)  # golden-hour twilight lavender-blue sky!
            bg.inputs[1].default_value = 0.72

    # Tune scene lights for lush Pixar late-afternoon golden dusk lighting!
    for lo in list(bpy.data.objects):
        if lo.type == "LIGHT":
            bpy.data.objects.remove(lo, do_unlink=True)

    def add_scene_light(name, ltype, loc, rot_deg, energy, color, size=2.0, angle_deg=6.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.size = size
        elif ltype == "SUN":
            ld.angle = math.radians(angle_deg)
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        col_env.objects.link(ob)
        return ob

    # Warm golden dusk sun from front-left + soft twilight fill + cool sky rim so Karding's face & floral cape POP!
    add_scene_light("LGT_Ult_DuskSun", "SUN", (-3.0, -4.0, 5.5), (50, 8, -32), 2.8, (1.0, 0.88, 0.72), angle_deg=6.0)
    add_scene_light("LGT_Ult_TwilightFill", "AREA", (3.2, -3.5, 2.8), (62, 0, 38), 140.0, (0.72, 0.80, 1.0), size=4.0)
    add_scene_light("LGT_Ult_BackRim", "AREA", (-1.5, 4.5, 3.2), (62, 0, 195), 145.0, (0.82, 0.86, 1.0), size=4.5)

    # Warm local point light parented to Moon-Lantern (dynamically keyed in VFX!)
    ld_moon = bpy.data.lights.new("LGT_Ult_MoonLanternGlow", type="POINT")
    ld_moon.color = (1.0, 0.78, 0.34)
    ld_moon.energy = 0.0
    ld_moon.shadow_soft_size = 0.32
    l_moon = bpy.data.objects.new("LGT_Ult_MoonLanternGlow", ld_moon)
    col_ult.objects.link(l_moon)

    # Warm concrete street ground material check
    for ob in bpy.data.objects:
        if "Ground" in ob.name or "Floor" in ob.name:
            if ob.data and ob.data.materials:
                mat = ob.data.materials[0]
                if mat and mat.use_nodes:
                    bsdf = mat.node_tree.nodes.get("Principled BSDF")
                    if bsdf:
                        bsdf.inputs["Base Color"].default_value = (0.28, 0.30, 0.34, 1.0)
                        bsdf.inputs["Roughness"].default_value = 0.84

    return k_arm, j_arm, kik_arm, col_ult, l_moon


# ---------------------------------------------------------------------------
# 2. Animate C08 Karding: Full Pixar *Taya* Seeker Performance (F001-F270)!
# ---------------------------------------------------------------------------

def animate_karding_ult(k_arm):
    scene = bpy.context.scene
    act = clear_all_pose_keys(k_arm, "AN_C08_Karding_Ult_SeekersCount_Showcase")

    # Keyframe eyeBlinkLeft / eyeBlinkRight shape keys on C08_Karding_LOD0!
    k_mesh = bpy.data.objects["C08_Karding_LOD0"]
    sk_l = k_mesh.data.shape_keys.key_blocks.get("eyeBlinkLeft")
    sk_r = k_mesh.data.shape_keys.key_blocks.get("eyeBlinkRight")
    if k_mesh.data.shape_keys and k_mesh.data.shape_keys.animation_data:
        k_mesh.data.shape_keys.animation_data_clear()

    # Exact rest ankle & pelvis reference coordinates in armature space
    foot_l_rest = k_arm.data.bones["foot_l"].head_local.copy()   # ( 0.114, -0.068, 0.068)
    foot_r_rest = k_arm.data.bones["foot_r"].head_local.copy()   # (-0.114, -0.068, 0.068)
    pelvis_rest = k_arm.data.bones["pelvis"].head_local.copy()   # ( 0.000, -0.088, 0.430)

    # Rest-pose eye/mask centers in head-bone local coordinates!
    # Measured earlier: Face/Mask front = (0, -0.189, 0.813), head.head = (0, -0.088, 0.795)
    head_rest_m = k_arm.data.bones["head"].matrix_local.copy()
    head_rest_inv = head_rest_m.inverted()
    # Target palm center cleanly over left/right eyehole of Karding's cardboard domino mask (0.028m clearance -> zero clip!)
    mask_l_in_head = head_rest_inv @ Vector(( 0.044, -0.218, 0.818))
    mask_r_in_head = head_rest_inv @ Vector((-0.044, -0.218, 0.818))

    # Finger posing helper (verified C08_Karding signs: left = -X inward, right = +X inward!)
    def pose_fingers(side, style, peek_crack=0.0, f=1):
        sgn = -1.0 if side == "l" else 1.0
        if style == "cover_eyes":
            # Soft cupped palm covering eyes; when peek_crack > 0 on right hand, index & middle splay apart to PEEK!
            for fn, base_splay in (("index", 10.0), ("middle", -10.0), ("ring", -4.0), ("pinky", -8.0)):
                extra_z = 0.0
                extra_x = 0.0
                if side == "r" and peek_crack > 0.01:
                    if fn == "index":
                        extra_z = 16.0 * peek_crack
                        extra_x = -8.0 * peek_crack
                    elif fn == "middle":
                        extra_z = -16.0 * peek_crack
                        extra_x = -6.0 * peek_crack
                set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * (14.0 + extra_x), 0.0, sgn * extra_z), f)
                set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * (22.0 + extra_x * 0.5), 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 14.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 6.0, 0.0, sgn * 8.0), f)
            set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 8.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 5.0, 0.0, 0.0), f)
        elif style == "burst_open":
            # Joyful wide-open splayed superhero jazz-hands on "HULI KA!"
            for fn, sp in (("index", 14.0), ("middle", 4.0), ("ring", -6.0), ("pinky", -16.0)):
                set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * 2.0, 0.0, sp if side == "r" else -sp), f)
                set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * 4.0, 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 2.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_01_{side}", (sgn * -8.0, 0.0, sgn * -14.0), f)
            set_euler_q(k_arm, f"thumb_02_{side}", (0.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_03_{side}", (0.0, 0.0, 0.0), f)
        elif style == "point_forward":
            # Playful pointing finger ("Huli ka!") on right hand!
            set_euler_q(k_arm, f"index_01_{side}", (sgn * 4.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"index_02_{side}", (sgn * 5.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"index_03_{side}", (sgn * 3.0, 0.0, 0.0), f)
            for fn in ("middle", "ring", "pinky"):
                set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * 52.0, 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * 66.0, 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 40.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 14.0, 0.0, sgn * 8.0), f)
            set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 18.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 10.0, 0.0, 0.0), f)
        else:
            # Relaxed appealing natural Pixar curl
            for fn, c1, c2 in (("index", 14.0, 18.0), ("middle", 18.0, 22.0), ("ring", 22.0, 26.0), ("pinky", 26.0, 28.0)):
                set_euler_q(k_arm, f"{fn}_01_{side}", (sgn * c1, 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_02_{side}", (sgn * c2, 0.0, 0.0), f)
                set_euler_q(k_arm, f"{fn}_03_{side}", (sgn * 12.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_01_{side}", (sgn * 6.0, 0.0, sgn * 4.0), f)
            set_euler_q(k_arm, f"thumb_02_{side}", (sgn * 6.0, 0.0, 0.0), f)
            set_euler_q(k_arm, f"thumb_03_{side}", (sgn * 4.0, 0.0, 0.0), f)

    pb_pelvis = k_arm.pose.bones["pelvis"]

    # Animate every 2 frames (plus exact critical beat frames!) for fluid Pixar arcs!
    key_frames = sorted(set(list(range(1, FRAME_END + 1, 2)) + [
        1, 14, 20, 24, 34, 46, 48, 58, 70, 72, 78, 84, 92, 95, 96, 98, 100, 103, 106, 110, 114, 120, 128, 146, 170, 192, 235, 255, 270
    ]))

    for f in key_frames:
        t = (f - 1) / float(FPS)

        # --- A. PELVIS DROP / HOP / SWAY & TORSO CHOREOGRAPHY ---
        pelvis_dx = 0.0
        pelvis_dy = 0.0
        pelvis_dz = 0.0
        spine_pitch_fwd = 0.0  # positive = leaning forward (-Z in pelvis/spine local!)
        spine_sway_x = 0.0     # positive = tilt left (+X)
        spine_yaw = 0.0        # positive = turn left (+Y)
        head_pitch_fwd = 0.0
        head_yaw = 0.0
        head_tilt = 0.0
        blink_l = 0.0
        blink_r = 0.0
        peek_crack = 0.0
        cape_billow = 0.0
        foot_lift_l = 0.0
        foot_lift_r = 0.0

        if f <= 20:
            # Playful Taya stance drop onto Chalk Moon-Base!
            u = smoothstep((f - 1) / 19.0)
            pelvis_dz = lerp(0.0, -0.042, u)
            spine_pitch_fwd = lerp(4.0, 12.0, u)
            head_pitch_fwd = lerp(2.0, 8.0, u)
            cape_billow = 6.0 + 4.0 * math.sin(t * 3.5)

        elif f <= 95:
            # EYES-COVERED COUNTDOWN ("3..." F24, "2..." F48, "1..." F72 + CHEEKY PEEK F78-F95!)
            blink_l = 1.0
            blink_r = 1.0
            # Rhythmic bouncy kid count on 3, 2, 1!
            beat_bounce = 0.0
            for bf in (24, 48, 72):
                if bf - 2 <= f <= bf + 10:
                    bu = (f - (bf - 2)) / 12.0
                    beat_bounce += math.sin(bu * math.pi) * (-0.024)

            if f <= 46:
                # Count "3..." — tilt left playfully
                u = smoothstep((f - 20) / 12.0)
                pelvis_dz = -0.042 + beat_bounce
                pelvis_dx = 0.018 * u
                spine_pitch_fwd = 14.0
                spine_sway_x = 7.0 * u
                spine_yaw = 8.0 * u
                head_pitch_fwd = 10.0
                head_tilt = 8.0 * u
                cape_billow = 8.0 + 4.0 * math.sin(t * 4.5)
            elif f <= 70:
                # Count "2..." — sway playfully right!
                u = smoothstep((f - 46) / 12.0)
                pelvis_dz = -0.042 + beat_bounce
                pelvis_dx = lerp(0.018, -0.020, u)
                spine_pitch_fwd = 14.0
                spine_sway_x = lerp(7.0, -7.5, u)
                spine_yaw = lerp(8.0, -9.0, u)
                head_pitch_fwd = 10.0
                head_tilt = lerp(8.0, -8.5, u)
                cape_billow = 10.0 + 5.0 * math.sin(t * 5.0)
            else:
                # Count "1..." (F71-F95) -> COIL DOWN + CHEEKY ONE-EYED PEEK AT F78-F95!!
                u_c = smoothstep((f - 70) / 10.0)
                u_coil = smoothstep((f - 82) / 13.0)
                pelvis_dz = -0.042 + beat_bounce - 0.052 * u_coil  # deep anticipation crouch before "HULI KA!" leap!
                pelvis_dx = lerp(-0.020, 0.0, u_c)
                spine_pitch_fwd = lerp(14.0, 22.0, u_coil)
                spine_sway_x = lerp(-7.5, 4.0, u_c)
                spine_yaw = lerp(-9.0, 3.0, u_c)
                head_pitch_fwd = lerp(10.0, 4.0, u_c)
                head_tilt = lerp(-8.5, 6.0, u_c)
                # CHEEKY PEEK! Right eye snaps open & fingers crack apart at F78-F95!
                peek_crack = smoothstep((f - 76) / 6.0)
                blink_r = 1.0 - smoothstep((f - 78) / 4.0)
                cape_billow = lerp(12.0, 22.0, u_coil)

        elif f <= 122:
            # "HULI KA!" EXPLOSIVE SUPERHERO BURST (F96-F122)!
            # Crisp upward joyful hop (F96-F110) + springy landing cushion (F110-F122)!
            if f <= 110:
                u_hop = (f - 96) / 14.0
                arc = math.sin(u_hop * math.pi)
                pelvis_dz = lerp(-0.094, 0.0, smoothstep(u_hop * 1.4)) + arc * 0.095
                foot_lift_l = arc * 0.085
                foot_lift_r = arc * 0.095
                spine_pitch_fwd = lerp(22.0, -14.0, smoothstep(min(1.0, u_hop * 2.2)))  # proud chest arch!
                head_pitch_fwd = lerp(4.0, -10.0, smoothstep(min(1.0, u_hop * 2.0)))
                # MASSIVE dramatic superhero cape blast outward!
                cape_billow = lerp(22.0, 68.0, smoothstep(min(1.0, u_hop * 2.4)))
            else:
                u_land = (f - 110) / 12.0
                squish = math.sin(u_land * math.pi) * (-0.048)
                pelvis_dz = -0.028 + squish
                spine_pitch_fwd = lerp(-14.0, 8.0, smoothstep(u_land))
                head_pitch_fwd = lerp(-10.0, 2.0, smoothstep(u_land))
                cape_billow = lerp(68.0, 28.0, smoothstep(u_land))

        elif f <= 185:
            # ACTIVE SEEKER STANCE ("HULI KA!" playful pointing toward revealed wall!)
            u_p = smoothstep((f - 122) / 12.0)
            pelvis_dz = -0.032 + math.sin(t * 4.0) * 0.009
            pelvis_dy = -0.025 * u_p
            spine_pitch_fwd = lerp(8.0, 11.0, u_p) + math.sin(t * 4.0) * 1.5
            spine_yaw = lerp(0.0, 14.0, u_p)
            head_yaw = lerp(0.0, -10.0, u_p)
            head_pitch_fwd = 2.0
            cape_billow = lerp(28.0, 18.0, u_p) + math.sin(t * 5.2) * 6.0

        else:
            # AGILE COMBAT-READY IDLE & CLEAN LOOP SETTLE (F186-F270)
            u_r = smoothstep((f - 185) / 22.0)
            u_end = smoothstep((f - 246) / 24.0)
            pelvis_dz = lerp(-0.032, -0.014, u_end) + math.sin(t * 3.4) * 0.008
            pelvis_dy = lerp(-0.025, 0.0, u_r)
            spine_pitch_fwd = lerp(11.0, 5.0, u_end) + math.sin(t * 3.4) * 1.2
            spine_yaw = lerp(14.0, 0.0, u_r)
            head_yaw = lerp(-10.0, 0.0, u_r)
            head_pitch_fwd = 2.0
            cape_billow = lerp(18.0, 9.0, u_end) + math.sin(t * 4.2) * 4.5

        # Apply Pelvis translation (note: pelvis local Y = +Z world, local Z = -X world, local X = -Y world!)
        pb_pelvis.location = Vector((-pelvis_dy, pelvis_dz, -pelvis_dx))
        pb_pelvis.keyframe_insert("location", frame=f)

        # Distribute torso rotations cleanly across pelvis, spine_01..03, neck_01, head
        set_euler_q(k_arm, "pelvis",   (spine_sway_x * 0.25, spine_yaw * 0.35, -spine_pitch_fwd * 0.25), f)
        set_euler_q(k_arm, "spine_01", (spine_sway_x * 0.25, spine_yaw * 0.25, -spine_pitch_fwd * 0.25), f)
        set_euler_q(k_arm, "spine_02", (spine_sway_x * 0.25, spine_yaw * 0.20, -spine_pitch_fwd * 0.25), f)
        set_euler_q(k_arm, "spine_03", (spine_sway_x * 0.25, spine_yaw * 0.20, -spine_pitch_fwd * 0.25), f)
        set_euler_q(k_arm, "neck_01",  (head_tilt * 0.35, head_yaw * 0.40, -head_pitch_fwd * 0.35), f)
        set_euler_q(k_arm, "head",     (head_tilt * 0.65, head_yaw * 0.60, -head_pitch_fwd * 0.65), f)
        bpy.context.view_layer.update()

        # Eye blink shape keys
        if sk_l and sk_r:
            sk_l.value = blink_l
            sk_r.value = blink_r
            sk_l.keyframe_insert("value", frame=f)
            sk_r.keyframe_insert("value", frame=f)

        # --- B. GROUNDED 2-BONE LEG IK (Zero foot sliding, crisp superhero hop!) ---
        stance_w = 0.132 if f >= 98 else 0.118
        foot_l_tgt = Vector(( stance_w, foot_l_rest.y - 0.025, foot_l_rest.z + foot_lift_l))
        foot_r_tgt = Vector((-stance_w, foot_r_rest.y + 0.015, foot_r_rest.z + foot_lift_r))
        knee_l_pole = Vector(( 0.17, -0.45, 0.24 + foot_lift_l))
        knee_r_pole = Vector((-0.17, -0.45, 0.24 + foot_lift_r))

        solve_2bone_ik(k_arm, "thigh_l", "calf_l", foot_l_tgt, knee_l_pole)
        solve_2bone_ik(k_arm, "thigh_r", "calf_r", foot_r_tgt, knee_r_pole)
        # Keep feet level on ground (or slightly pointed during mid-air hop!)
        foot_pitch = -18.0 if foot_lift_l > 0.02 else 4.0
        set_euler_q(k_arm, "foot_l", (foot_pitch, 0.0, 0.0), f)
        set_euler_q(k_arm, "foot_r", (foot_pitch, 0.0, 0.0), f)
        for bn in ("thigh_l", "calf_l", "thigh_r", "calf_r"):
            k_arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

        # --- C. EXACT EYES-COVERED / PEEK / "HULI KA!" WIDE-ARMS / POINTING ARM IK! ---
        head_m = k_arm.pose.bones["head"].matrix.copy()
        eye_l_arm = head_m @ mask_l_in_head
        eye_r_arm = head_m @ mask_r_in_head

        # Base eyes-covered wrist targets: lifted cleanly (+3.8cm higher!) so PALMS & FINGERS snugly cover Karding's cardboard domino mask!
        # On cheeky peek (peek_crack -> 1.0), right hand slides down & slightly outboard so his bright open right eye peeks straight over/between fingers!
        w_cover_l = eye_l_arm + Vector(( 0.022, -0.016, -0.014))
        w_cover_r = eye_r_arm + Vector((-0.022 - 0.022 * peek_crack, -0.016 - 0.012 * peek_crack, -0.014 - 0.026 * peek_crack))
        # Idle relaxed wrist targets at Karding's sides
        w_idle_l = Vector(( 0.19, -0.15, 0.44 + pelvis_dz))
        w_idle_r = Vector((-0.19, -0.15, 0.44 + pelvis_dz))
        # Explosive "HULI KA!" diagonal superhero V-flare arms UP & OUT (joyful heroic silhouette, never stiff T-pose!)
        w_burst_l = Vector(( 0.30, -0.20, 0.86 + pelvis_dz))
        w_burst_r = Vector((-0.30, -0.22, 0.84 + pelvis_dz))
        # Playful Seeker pointing pose ("Huli ka!" — left hand at hip, right arm pointing right toward Wall 1!)
        w_point_l = Vector(( 0.18, -0.10, 0.46 + pelvis_dz))
        w_point_r = Vector(( 0.16, -0.26, 0.64 + pelvis_dz))

        elbow_l = Vector(( 0.28, -0.18, 0.50 + pelvis_dz))
        elbow_r = Vector((-0.28, -0.18, 0.50 + pelvis_dz))

        if f <= 24:
            u = smoothstep((f - 4) / 20.0)
            wl = w_idle_l.lerp(w_cover_l, u)
            wr = w_idle_r.lerp(w_cover_r, u)
            yl = Vector((0.0, -0.3, -1.0)).lerp(Vector((-0.20, 0.10, 0.97)), u)
            yr = Vector((0.0, -0.3, -1.0)).lerp(Vector(( 0.20, 0.10, 0.97)), u)
            pl = Vector((-1.0, 0.0, 0.0)).lerp(Vector((-0.25, 0.96, -0.10)), u)
            pr = Vector(( 1.0, 0.0, 0.0)).lerp(Vector(( 0.25, 0.96, -0.10)), u)
            f_style_l = "cover_eyes" if u > 0.4 else "idle"
            f_style_r = "cover_eyes" if u > 0.4 else "idle"
        elif f <= 95:
            wl = w_cover_l
            wr = w_cover_r
            yl = Vector((-0.20, 0.10, 0.97))
            yr = Vector(( 0.22 - 0.15 * peek_crack, 0.06, 0.96))
            pl = Vector((-0.22, 0.97, -0.08))
            pr = Vector(( 0.22, 0.97, -0.08))
            elbow_l = Vector(( 0.24, -0.26, 0.56 + pelvis_dz))
            elbow_r = Vector((-0.24, -0.26, 0.56 + pelvis_dz))
            f_style_l = "cover_eyes"
            f_style_r = "cover_eyes"
        elif f <= 122:
            # SNAP OPEN WIDE INTO DIAGONAL SUPERHERO V-BURST ON "HULI KA!" (F96-F103 snappy 7-frame pop!)
            u = smoothstep((f - 95) / 7.0)
            wl = w_cover_l.lerp(w_burst_l, u)
            wr = w_cover_r.lerp(w_burst_r, u)
            yl = Vector((-0.20, 0.10, 0.97)).lerp(Vector(( 0.68, -0.28, 0.68)), u)
            yr = Vector(( 0.10, 0.06, 0.96)).lerp(Vector((-0.68, -0.28, 0.68)), u)
            pl = Vector((-0.22, 0.97, -0.08)).lerp(Vector((0.0, -0.88, -0.46)), u)
            pr = Vector(( 0.22, 0.97, -0.08)).lerp(Vector((0.0, -0.88, -0.46)), u)
            elbow_l = Vector(( 0.28, -0.08, 0.62 + pelvis_dz))
            elbow_r = Vector((-0.28, -0.08, 0.62 + pelvis_dz))
            f_style_l = "burst_open"
            f_style_r = "burst_open"
        elif f <= 185:
            # Confident Seeker Pointing Pose ("Huli ka!" toward Wall 1!)
            u = smoothstep((f - 122) / 14.0)
            wl = w_burst_l.lerp(w_point_l, u)
            wr = w_burst_r.lerp(w_point_r + Vector((0.0, 0.0, math.sin(t * 5.0) * 0.012)), u)
            yl = Vector(( 0.88, -0.25, 0.40)).lerp(Vector((-0.55, -0.35, -0.75)), u)
            yr = Vector((-0.88, -0.25, 0.40)).lerp(Vector(( 0.26, -0.96, 0.08)), u)
            pl = Vector((0.0, -0.92, -0.38)).lerp(Vector((-0.90, 0.35, 0.0)), u)
            pr = Vector((0.0, -0.92, -0.38)).lerp(Vector(( 0.92, 0.28, -0.20)), u)
            elbow_l = Vector(( 0.28, 0.04, 0.52 + pelvis_dz))
            elbow_r = Vector((-0.24, -0.14, 0.52 + pelvis_dz))
            f_style_l = "idle"
            f_style_r = "point_forward" if u > 0.35 else "burst_open"
        else:
            # Smooth settle back to balanced combat-ready idle!
            u = smoothstep((f - 185) / 24.0)
            wl = w_point_l.lerp(w_idle_l, u)
            wr = w_point_r.lerp(w_idle_r, u)
            yl = Vector((-0.55, -0.35, -0.75)).lerp(Vector(( 0.15, -0.35, -0.92)), u)
            yr = Vector(( 0.26, -0.96,  0.08)).lerp(Vector((-0.15, -0.35, -0.92)), u)
            pl = Vector((-0.90, 0.35, 0.0)).lerp(Vector((-0.92, 0.25, 0.0)), u)
            pr = Vector(( 0.92, 0.28, -0.20)).lerp(Vector(( 0.92, 0.25, 0.0)), u)
            elbow_l = Vector(( 0.26, 0.02, 0.50 + pelvis_dz))
            elbow_r = Vector((-0.26, 0.02, 0.50 + pelvis_dz))
            f_style_l = "idle"
            f_style_r = "idle"

        solve_arm_and_wrist(k_arm, "l", wl, elbow_l, yl, pl)
        solve_arm_and_wrist(k_arm, "r", wr, elbow_r, yr, pr)
        for bn in ("upperarm_l", "lowerarm_l", "hand_l", "upperarm_r", "lowerarm_r", "hand_r"):
            k_arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

        pose_fingers("l", f_style_l, 0.0, f)
        pose_fingers("r", f_style_r, peek_crack, f)

        # --- D. EXPRESSIVE 20-BONE FLORAL KUMOT CAPE BILLOW! ---
        # Positive +X lifts/billows cape backward & upward behind Karding!
        set_euler_q(k_arm, "cape_root", (cape_billow * 0.25, 0.0, 0.0), f)
        for strand, phase, flare_z in (
            ("cape_c",       0.0,  0.0),
            ("cape_mid_l",   0.6,  0.22),
            ("cape_mid_r",   0.8, -0.22),
            ("cape_outer_l", 1.2,  0.42),
            ("cape_outer_r", 1.4, -0.42),
        ):
            for seg in range(1, 5):
                wave = math.sin(t * 7.5 - seg * 0.85 + phase) * (4.5 + cape_billow * 0.16)
                lift = (cape_billow * (0.32 if seg == 1 else 0.18)) + wave
                flare = flare_z * cape_billow * (0.28 if seg <= 2 else 0.12)
                set_euler_q(k_arm, f"{strand}_{seg:02d}", (lift, 0.0, flare), f)

        # Marble pouch gentle bounce!
        pouch_swing = math.sin(t * 7.0) * (4.0 + cape_billow * 0.18)
        set_euler_q(k_arm, "pouch_swing", (pouch_swing, 0.0, pouch_swing * 0.5), f)

    return act


# ---------------------------------------------------------------------------
# 3. Animate BOTH Hidden Enemies (C02 Jumong & C07 Kikay): Crouch -> Startle!
# ---------------------------------------------------------------------------

def animate_hidden_enemy(arm, action_name, hit_frame_1, hit_frame_2, hit_frame_3, look_sign=1.0):
    """
    Animate a crouched hiding kid behind cover who:
    - Hunkers down peeking cautiously around the wall before Pulse 1 (`F001..hit_frame_1-1`)
    - STARTLES & FLINCHES ("Huli!") when Pulse 1 hits (`hit_frame_1..hit_frame_1+22`)
    - Shuffles anxiously behind cover & flinches slightly on Pulse 2 & Pulse 3!
    """
    act = clear_all_pose_keys(arm, action_name)
    pb_pelvis = arm.pose.bones["pelvis"]
    foot_l_rest = arm.data.bones["foot_l"].head_local.copy()
    foot_r_rest = arm.data.bones["foot_r"].head_local.copy()

    frames = sorted(set(list(range(1, FRAME_END + 1, 3)) + [
        1, hit_frame_1 - 2, hit_frame_1, hit_frame_1 + 4, hit_frame_1 + 10, hit_frame_1 + 20,
        hit_frame_2, hit_frame_2 + 6, hit_frame_3, hit_frame_3 + 6, FRAME_END
    ]))

    for f in frames:
        t = (f - 1) / float(FPS)
        # Base tight hiding crouch (-14cm pelvis drop!)
        crouch_z = -0.135 + math.sin(t * 2.8) * 0.006
        lean_fwd = 26.0
        head_yaw = look_sign * (18.0 + math.sin(t * 1.9) * 10.0)
        startle = 0.0

        # Big startle jump when Pulse 1 reveals them right through the wall!
        if hit_frame_1 <= f <= hit_frame_1 + 26:
            u = (f - hit_frame_1) / 26.0
            startle = math.sin(min(1.0, u * 1.6) * math.pi)
            crouch_z += startle * 0.095  # jumps up startled!
            lean_fwd -= startle * 22.0
            head_yaw = look_sign * lerp(24.0, -18.0, smoothstep(u))
        elif hit_frame_2 <= f <= hit_frame_2 + 16:
            u = (f - hit_frame_2) / 16.0
            startle = math.sin(u * math.pi) * 0.55
            crouch_z += startle * 0.045
            lean_fwd -= startle * 10.0
        elif hit_frame_3 <= f <= hit_frame_3 + 16:
            u = (f - hit_frame_3) / 16.0
            startle = math.sin(u * math.pi) * 0.45
            crouch_z += startle * 0.040

        pb_pelvis.location = Vector((0.0, crouch_z, 0.0))
        pb_pelvis.keyframe_insert("location", frame=f)

        set_euler_q(arm, "pelvis",   (0.0, 0.0, -lean_fwd * 0.25), f)
        set_euler_q(arm, "spine_01", (0.0, 0.0, -lean_fwd * 0.30), f)
        set_euler_q(arm, "spine_02", (0.0, 0.0, -lean_fwd * 0.25), f)
        set_euler_q(arm, "spine_03", (0.0, 0.0, -lean_fwd * 0.20), f)
        set_euler_q(arm, "head",     (startle * 10.0 * look_sign, head_yaw, lean_fwd * 0.55), f)
        bpy.context.view_layer.update()

        # Grounded crouched legs!
        fl_t = Vector(( 0.13, foot_l_rest.y - 0.04, foot_l_rest.z))
        fr_t = Vector((-0.13, foot_r_rest.y + 0.04, foot_r_rest.z))
        solve_2bone_ik(arm, "thigh_l", "calf_l", fl_t, Vector(( 0.18, -0.45, 0.22)))
        solve_2bone_ik(arm, "thigh_r", "calf_r", fr_t, Vector((-0.18, -0.45, 0.22)))
        for bn in ("thigh_l", "calf_l", "thigh_r", "calf_r"):
            arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

        # Hands tucked defensively by chest when hiding -> throw UP startled when caught!
        wl = Vector(( 0.16 + startle * 0.14, -0.22 - startle * 0.06, 0.42 + crouch_z + startle * 0.24))
        wr = Vector((-0.16 - startle * 0.14, -0.22 - startle * 0.06, 0.42 + crouch_z + startle * 0.24))
        solve_2bone_ik(arm, "upperarm_l", "lowerarm_l", wl, Vector(( 0.28, -0.08, 0.36 + crouch_z)))
        solve_2bone_ik(arm, "upperarm_r", "lowerarm_r", wr, Vector((-0.28, -0.08, 0.36 + crouch_z)))
        for bn in ("upperarm_l", "lowerarm_l", "upperarm_r", "lowerarm_r"):
            arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)

    return act


# ---------------------------------------------------------------------------
# 4. Option A: *Maliwanag ang Buwan* 6-System VFX & 2-View-Layer Wall Reveal!
# ---------------------------------------------------------------------------

def make_fresnel_dome_mat(name, edge_rgb, core_rgb, edge_alpha=0.85, core_alpha=0.02, emit_str=2.4, fresnel_pow=3.4):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"  # Blender 5.3 alpha transparency!
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = emit_str

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.26
    pow_n = nt.nodes.new("ShaderNodeMath")
    pow_n.operation = "POWER"
    pow_n.inputs[1].default_value = fresnel_pow

    # Color mix (crystal-clear dusk tint -> bright silvery-lavender/periwinkle Option-A Fresnel rim!)
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[6].default_value = (*core_rgb, 1.0)
    mix_col.inputs[7].default_value = (*edge_rgb, 1.0)

    # Alpha mix multiplied by controllable Opacity value node!
    map_a = nt.nodes.new("ShaderNodeMapRange")
    map_a.inputs["To Min"].default_value = core_alpha
    map_a.inputs["To Max"].default_value = edge_alpha

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 1.0

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], pow_n.inputs[0])
    nt.links.new(pow_n.outputs["Value"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs[2], emit.inputs["Color"])

    nt.links.new(pow_n.outputs["Value"], map_a.inputs["Value"])
    nt.links.new(map_a.outputs["Result"], mul_a.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a.inputs[1])

    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_ground_wave_mat(name, inner_rgb, outer_rgb, emit_str=3.0):
    """Feathered soft annular wave ring painted onto the ground (zero harsh flat disks!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = emit_str

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    # Radial distance in Object space (disk radius = 1.0)
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"

    # Soft band ramp peaking cleanly at r = 0.86, feathering smoothly to 0 at r = 0.52 and r = 1.0!
    ramp_a = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_a.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.45
    cr.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    e_mid = cr.elements.new(0.84)
    e_mid.color = (1.0, 1.0, 1.0, 1.0)
    cr.elements[2].position = 1.0
    cr.elements[2].color = (0.0, 0.0, 0.0, 1.0)

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.55
    ramp_c.color_ramp.elements[0].color = (*inner_rgb, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.92
    ramp_c.color_ramp.elements[1].color = (*outer_rgb, 1.0)

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 1.0

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"

    nt.links.new(tc.outputs["Object"], vec_len.inputs[0])
    nt.links.new(vec_len.outputs["Value"], ramp_a.inputs["Fac"])
    nt.links.new(vec_len.outputs["Value"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], emit.inputs["Color"])
    nt.links.new(ramp_a.outputs["Color"], mul_a.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_moonlight_beam_mat(name):
    """
    Buttery soft Pixar Vertical Golden Moonlight Spotlight Shaft!
    Alpha = (1 - Facing)^2.2 (zero hard cone sides!) * smooth vertical fade-in/out * FX_Opacity!
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 0.62, 0.10, 1.0)  # warm sunset-honey moonlight shaft!
    emit.inputs["Strength"].default_value = 1.65

    # Soft center-bright radial edge fade via (1 - Facing)^2.2 -> bright vertical core, zero hard outer edges!
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv_f = nt.nodes.new("ShaderNodeMath")
    inv_f.operation = "SUBTRACT"
    inv_f.inputs[0].default_value = 1.0
    pow_e = nt.nodes.new("ShaderNodeMath")
    pow_e.operation = "POWER"
    pow_e.inputs[1].default_value = 2.0

    # Vertical Z fade (cone goes Z=0..3.0 -> bright near character, silky fade up into sky!)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp_z = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp_z.color_ramp
    cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.20, 0.20, 0.20, 1.0)
    e1 = cr.elements.new(0.18)
    e1.color = (0.52, 0.52, 0.52, 1.0)
    e2 = cr.elements.new(0.55)
    e2.color = (0.36, 0.36, 0.36, 1.0)
    cr.elements[3].position = 1.0
    cr.elements[3].color = (0.0, 0.0, 0.0, 1.0)

    map_z = nt.nodes.new("ShaderNodeMapRange")
    map_z.inputs["From Min"].default_value = 0.0
    map_z.inputs["From Max"].default_value = 3.0

    mul1 = nt.nodes.new("ShaderNodeMath")
    mul1.operation = "MULTIPLY"
    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0
    mul2 = nt.nodes.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], inv_f.inputs[1])
    nt.links.new(inv_f.outputs["Value"], pow_e.inputs[0])
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], map_z.inputs["Value"])
    nt.links.new(map_z.outputs["Result"], ramp_z.inputs["Fac"])
    nt.links.new(pow_e.outputs["Value"], mul1.inputs[0])
    nt.links.new(ramp_z.outputs["Color"], mul1.inputs[1])
    nt.links.new(mul1.outputs["Value"], mul2.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul2.inputs[1])
    nt.links.new(mul2.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_moonlight_silhouette_mat(name):
    """
    Option A Caught-Enemy Through-Wall Moonlight Silhouette!
    Crisp bright honey-gold Fresnel outline + warm translucent golden body glow (100% readable right through solid walls!).
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emit = nt.nodes.new("ShaderNodeEmission")

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    pow_r = nt.nodes.new("ShaderNodeMath")
    pow_r.operation = "POWER"
    pow_r.inputs[1].default_value = 1.6

    # Rich Sunset-Amber inner fill -> blazing Honey-Gold Fresnel outline (high contrast even over cream plaster walls!)
    mix_c = nt.nodes.new("ShaderNodeMix")
    mix_c.data_type = "RGBA"
    mix_c.inputs[6].default_value = (1.0, 0.28, 0.01, 1.0)   # rich warm sunset-amber inner body!
    mix_c.inputs[7].default_value = (1.0, 0.74, 0.08, 1.0)   # luminous honey-gold outline!

    # Alpha: 0.48 crisp translucent core -> 1.0 razor-clear outline!
    map_a = nt.nodes.new("ShaderNodeMapRange")
    map_a.inputs["To Min"].default_value = 0.48
    map_a.inputs["To Max"].default_value = 1.0

    val_op = nt.nodes.new("ShaderNodeValue")
    val_op.name = "FX_Opacity"
    val_op.outputs[0].default_value = 0.0

    val_str = nt.nodes.new("ShaderNodeValue")
    val_str.name = "FX_Strength"
    val_str.outputs[0].default_value = 2.4

    mul_a = nt.nodes.new("ShaderNodeMath")
    mul_a.operation = "MULTIPLY"

    nt.links.new(lw.outputs["Facing"], pow_r.inputs[0])
    nt.links.new(pow_r.outputs["Value"], mix_c.inputs["Factor"])
    nt.links.new(mix_c.outputs[2], emit.inputs["Color"])
    nt.links.new(val_str.outputs["Value"], emit.inputs["Strength"])

    nt.links.new(pow_r.outputs["Value"], map_a.inputs["Value"])
    nt.links.new(map_a.outputs["Result"], mul_a.inputs[0])
    nt.links.new(val_op.outputs["Value"], mul_a.inputs[1])
    nt.links.new(mul_a.outputs["Value"], mix_sh.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def create_hemisphere_dome_mesh(name, radius=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=radius)
    # Keep upper dome + slight skirt below Z=0 for seamless ground intersection
    del_verts = [v for v in bm.verts if v.co.z < -0.10]
    bmesh.ops.delete(bm, geom=del_verts, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def create_ground_disk_mesh(name, radius=1.0):
    bm = bmesh.new()
    # Concentric annular rings so shader object-space radial gradient is super smooth!
    segs = 48
    rings = []
    for r in (0.42, 0.72, 0.88, 1.0):
        ring = [bm.verts.new((math.cos(2.0 * math.pi * i / segs) * r * radius,
                              math.sin(2.0 * math.pi * i / segs) * r * radius, 0.0)) for i in range(segs)]
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def create_spotlight_cone_mesh(name, r_bot=0.62, r_top=0.28, height=3.0):
    bm = bmesh.new()
    segs = 36
    rings = []
    for k in range(7):
        t = k / 6.0
        r = lerp(r_bot, r_top, t)
        z = t * height
        ring = [bm.verts.new((math.cos(2.0 * math.pi * i / segs) * r,
                              math.sin(2.0 * math.pi * i / segs) * r, z)) for i in range(segs)]
        rings.append(ring)
    for k in range(len(rings) - 1):
        for i in range(segs):
            inext = (i + 1) % segs
            bm.faces.new((rings[k][i], rings[k][inext], rings[k + 1][inext], rings[k + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me


def build_ult_vfx_and_compositor(k_arm, j_arm, kik_arm, col_ult, l_moon):
    scene = bpy.context.scene

    # --- A. RIG & ANIMATE THE DIY PAROL MOON-LANTERN + GARLAND + DANGLING STARS! ---
    lantern = bpy.data.objects["SM_Prop_BuwanLantern"]
    garland = bpy.data.objects["SM_Prop_BuwanGarland"]
    drops = bpy.data.objects["SM_Prop_BuwanDropStars"]

    moon_root = bpy.data.objects.new("RIG_Ult_BuwanLantern_Root", None)
    moon_root.empty_display_type = "SPHERE"
    moon_root.empty_display_size = 0.15
    col_ult.objects.link(moon_root)

    for ob in (lantern, garland, drops, l_moon):
        ob.parent = moon_root
        ob.location = (0.0, 0.0, 0.0)
        ob.rotation_euler = (0.0, 0.0, 0.0)
        ob.scale = (1.0, 1.0, 1.0)
    l_moon.location = (0.0, -0.05, 0.0)

    # Animate Moon-Lantern rising above Karding during 3-2-1, pulsing brightly on Pulses 1/2/3, & dissolving cleanly!
    for f in range(1, FRAME_END + 1):
        t = (f - 1) / float(FPS)
        if f < 18 or f > 250:
            sc = 0.0001
            z_pos = 1.05
            l_energy = 0.0
        elif f <= 34:
            u = (f - 18) / 16.0
            sc = overshoot_pop(u) * 0.92
            z_pos = lerp(1.02, 1.48, smoothstep(u))
            l_energy = 35.0 * smoothstep(u)
        elif f <= 95:
            # Gently climbing higher & bobbing as 3 -> 2 -> 1 counts down, swelling at F86-F95 anticipation!
            u = (f - 34) / 61.0
            swell = 0.18 * smoothstep((f - 84) / 11.0)
            sc = 0.92 + 0.08 * smoothstep(u) + swell
            z_pos = lerp(1.48, 1.68, smoothstep(u)) + math.sin(t * 3.8) * 0.025
            l_energy = lerp(35.0, 65.0, smoothstep(u)) + swell * 180.0
        elif f <= 232:
            # Burst recoil + bright glow pulse on Wave 1 (F100), Wave 2 (F146), Wave 3 (F192)!
            pulse_boost = 0.0
            for pf in (100, 146, 192):
                if pf <= f <= pf + 14:
                    pu = (f - pf) / 14.0
                    pulse_boost += math.sin(pu * math.pi)
            sc = 1.02 + 0.24 * pulse_boost
            z_pos = 1.68 + math.sin(t * 3.2) * 0.035 + 0.08 * pulse_boost
            l_energy = 48.0 + 140.0 * pulse_boost
        else:
            # Graceful starlight ascent & dissolve (F233-F250)
            u = (f - 232) / 18.0
            sc = lerp(1.02, 0.0001, smoothstep(u))
            z_pos = lerp(1.68, 2.25, smoothstep(u))
            l_energy = lerp(48.0, 0.0, smoothstep(u))

        moon_root.location = (0.04, 0.02, z_pos)
        moon_root.rotation_euler = (0.0, math.radians(math.sin(t * 2.4) * 3.5), math.radians(-18.0 + math.sin(t * 1.4) * 6.0))
        moon_root.scale = (sc, sc, sc)
        moon_root.keyframe_insert("location", frame=f)
        moon_root.keyframe_insert("rotation_euler", frame=f)
        moon_root.keyframe_insert("scale", frame=f)

        # Dangling twin stars sway playfully with secondary follow-through!
        drops.rotation_euler = (math.radians(math.sin(t * 4.5) * 6.0), math.radians(math.cos(t * 3.6) * 8.0), 0.0)
        drops.keyframe_insert("rotation_euler", frame=f)

        l_moon.data.energy = l_energy
        l_moon.data.keyframe_insert("energy", frame=f)

    # --- B. ORBITING HAND-DRAWN CHALK "3 -> 2 -> 1" COUNTDOWN ARC AROUND KARDING'S HEAD! ---
    # Snug Option-A proportions (0.78x) bursting cleanly right on F97-F101 before Karding's arms fling wide!
    chalk_specs = [
        ("SM_Prop_ChalkNum_3",    Vector((-0.34, -0.14, 0.88)), 24, 96),
        ("SM_Prop_ChalkArrow_32", Vector((-0.19, -0.15, 1.04)), 42, 96),
        ("SM_Prop_ChalkNum_2",    Vector(( 0.00, -0.16, 1.12)), 48, 96),
        ("SM_Prop_ChalkArrow_21", Vector(( 0.19, -0.15, 1.04)), 66, 96),
        ("SM_Prop_ChalkNum_1",    Vector(( 0.34, -0.14, 0.88)), 72, 96),
    ]
    for cname, pos, f_in, f_burst in chalk_specs:
        ob = bpy.data.objects[cname]
        for f in range(1, FRAME_END + 1):
            t = (f - 1) / float(FPS)
            if f < f_in or f > f_burst + 6:
                sc = 0.0001
                dz = 0.0
            elif f <= f_in + 9:
                u = (f - f_in) / 9.0
                sc = overshoot_pop(u) * 0.82
                dz = lerp(-0.04, 0.0, smoothstep(u))
            elif f < f_burst:
                sc = 0.82 + math.sin(t * 5.0 + pos.x * 4.0) * 0.03
                dz = math.sin(t * 3.8 + pos.x * 3.0) * 0.015
            else:
                # Snappy starburst pop-out right on "HULI KA!" anticipation (F96-F101 -> cleared by F102!)
                u = (f - f_burst) / 6.0
                sc = lerp(1.12, 0.0001, smoothstep(u))
                dz = lerp(0.0, 0.16, smoothstep(u))
            ob.location = pos + Vector((0.0, 0.0, dz))
            ob.rotation_euler = (0.0, 0.0, math.radians(-18.0))
            ob.scale = (sc, sc, sc)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
            ob.keyframe_insert("scale", frame=f)

    # --- C. SEEKER'S BASE CHALK-MOON GROUND SEAL + CRYSTAL-CLEAR TWILIGHT COUNTDOWN BUBBLE! ---
    mat_base = make_ground_wave_mat("MAT_Ult_MoonBaseRing", (0.52, 0.60, 1.0), (1.0, 0.72, 0.14), emit_str=2.4)
    base_ring = bpy.data.objects.new("FX_Ult_MoonBaseRing", create_ground_disk_mesh("ME_Ult_MoonBaseRing", 1.0))
    base_ring.data.materials.append(mat_base)
    base_ring.location = (0.0, 0.0, 0.014)
    col_ult.objects.link(base_ring)
    val_base_op = mat_base.node_tree.nodes["FX_Opacity"].outputs[0]

    # Silvery-Indigo Twilight Counting Bubble (Option A): CRYSTAL-CLEAR center (`core_alpha=0.012`), luminous iridescent rim (`fresnel_pow=4.2`)!
    mat_count_dome = make_fresnel_dome_mat("MAT_Ult_CountTwilightBubble", (0.76, 0.82, 1.0), (0.34, 0.40, 0.88),
                                           edge_alpha=0.78, core_alpha=0.012, emit_str=2.3, fresnel_pow=4.2)
    count_dome = bpy.data.objects.new("FX_Ult_CountTwilightBubble", create_hemisphere_dome_mesh("ME_Ult_CountDome", 1.0))
    count_dome.data.materials.append(mat_count_dome)
    count_dome.location = (0.0, 0.0, 0.0)
    col_ult.objects.link(count_dome)
    val_cd_op = mat_count_dome.node_tree.nodes["FX_Opacity"].outputs[0]

    for f in range(1, FRAME_END + 1):
        t = (f - 1) / float(FPS)
        # Ground Base Seal
        if f < 10 or f > 248:
            b_sc, b_op = 0.0001, 0.0
        elif f <= 24:
            u = smoothstep((f - 10) / 14.0)
            b_sc, b_op = lerp(0.25, 0.92, u), u * 0.85
        elif f <= 96:
            # Gentle pulse on 3, 2, 1!
            pulse = 0.0
            for bf in (24, 48, 72):
                if bf <= f <= bf + 10:
                    pulse += math.sin(((f - bf) / 10.0) * math.pi) * 0.14
            b_sc, b_op = 0.92 + pulse, 0.82 + pulse * 0.8
        elif f <= 230:
            b_sc, b_op = 1.02 + math.sin(t * 3.0) * 0.03, 0.65
        else:
            u = smoothstep((f - 230) / 18.0)
            b_sc, b_op = lerp(1.02, 0.30, u), lerp(0.65, 0.0, u)

        base_ring.scale = (b_sc, b_sc, 1.0)
        base_ring.keyframe_insert("scale", frame=f)
        val_base_op.default_value = b_op
        val_base_op.keyframe_insert("default_value", frame=f)

        # Silvery-Indigo Counting Bubble cradling Karding cleanly on F20-F99 (seamlessly hands off at R=1.34m to Recon Dome #1!)
        if f < 18 or f > 100:
            cd_sc, cd_op = 0.0001, 0.0
        elif f <= 34:
            u = smoothstep((f - 18) / 16.0)
            cd_sc, cd_op = lerp(0.45, 1.24, u), u * 0.90
        elif f <= 95:
            cd_sc = 1.24 + 0.10 * smoothstep((f - 34) / 61.0) + math.sin(t * 4.5) * 0.02
            cd_op = 0.88
        else:
            u = smoothstep((f - 95) / 5.0)
            cd_sc = lerp(1.34, 1.48, u)
            cd_op = lerp(0.88, 0.0, u)

        count_dome.scale = (cd_sc, cd_sc, cd_sc * 1.18)
        count_dome.keyframe_insert("scale", frame=f)
        val_cd_op.default_value = cd_op
        val_cd_op.keyframe_insert("default_value", frame=f)

    # --- D. 3x SWEEPING *MALIWANAG ANG BUWAN* TWILIGHT STARLIGHT RECON DOMES + GROUND WAVES! ---
    pulse_starts = (100, 146, 192)
    dome_mesh = create_hemisphere_dome_mesh("ME_Ult_ReconDome", 1.0)
    gwave_mesh = create_ground_disk_mesh("ME_Ult_ReconGroundWave", 1.0)

    for idx, pf in enumerate(pulse_starts):
        mat_d = make_fresnel_dome_mat(f"MAT_Ult_ReconDome_{idx}", (0.86, 0.84, 1.0), (0.38, 0.44, 0.94),
                                      edge_alpha=0.88, core_alpha=0.015, emit_str=2.7, fresnel_pow=3.8)
        dome = bpy.data.objects.new(f"FX_Ult_ReconDome_{idx}", dome_mesh)
        dome.data.materials.append(mat_d)
        dome.location = (0.0, 0.0, 0.0)
        col_ult.objects.link(dome)
        v_dop = mat_d.node_tree.nodes["FX_Opacity"].outputs[0]

        mat_g = make_ground_wave_mat(f"MAT_Ult_ReconGround_{idx}", (0.58, 0.66, 1.0), (1.0, 0.80, 0.26), emit_str=3.4)
        gw = bpy.data.objects.new(f"FX_Ult_ReconGround_{idx}", gwave_mesh)
        gw.data.materials.append(mat_g)
        gw.location = (0.0, 0.0, 0.018 + idx * 0.002)
        col_ult.objects.link(gw)
        v_gop = mat_g.node_tree.nodes["FX_Opacity"].outputs[0]

        dur = 36
        for f in range(1, FRAME_END + 1):
            if pf <= f <= pf + dur:
                u = (f - pf) / float(dur)
                # Seamlessly launches from R=1.35m (clears Karding's head on F100-F103!) sweeping out to 6.8m across BOTH walls!
                r_now = lerp(1.35, 6.80, 1.0 - (1.0 - u) ** 2.0)
                fade = smoothstep(min(1.0, u / 0.10)) * (1.0 - smoothstep((u - 0.56) / 0.44))
                dome.scale = (r_now, r_now, r_now * 0.82)
                gw.scale = (r_now, r_now, 1.0)
                v_dop.default_value = fade * 0.92
                v_gop.default_value = fade * 0.95
            else:
                dome.scale = (0.0001, 0.0001, 0.0001)
                gw.scale = (0.0001, 0.0001, 0.0001)
                v_dop.default_value = 0.0
                v_gop.default_value = 0.0
            dome.keyframe_insert("scale", frame=f)
            gw.keyframe_insert("scale", frame=f)
            v_dop.keyframe_insert("default_value", frame=f)
            v_gop.keyframe_insert("default_value", frame=f)

    # --- E. 16 TWINKLING PIXAR 4-POINT STARLIGHT MOTES AROUND LANTERN & BUBBLE! ---
    star_src = bpy.data.objects["SM_Prop_SparkleStar4"]
    star_src.scale = (0.0001, 0.0001, 0.0001)
    for k in range(16):
        st = bpy.data.objects.new(f"FX_Ult_StarMote_{k:02d}", star_src.data)
        col_ult.objects.link(st)
        ang0 = (2.0 * math.pi * k) / 16.0
        rad0 = 0.58 + (k % 3) * 0.24
        z0 = 0.55 + (k % 5) * 0.28
        for f in range(1, FRAME_END + 1, 2):
            t = (f - 1) / float(FPS)
            if f < 22 or f > 246:
                sc = 0.0001
                pos = Vector((0, 0, 1.0))
            else:
                env = smoothstep((f - 22) / 12.0) * (1.0 - smoothstep((f - 228) / 18.0))
                burst_r = 0.55 * smoothstep((f - 98) / 14.0) if f >= 98 else 0.0
                ang = ang0 + t * (0.45 if k % 2 == 0 else -0.35)
                r = rad0 + burst_r + math.sin(t * 2.5 + k) * 0.08
                pos = Vector((math.cos(ang) * r, math.sin(ang) * r - 0.08, z0 + math.sin(t * 3.1 + k * 1.3) * 0.14))
                twinkle = 0.42 + 0.58 * (0.5 + 0.5 * math.sin(t * 8.5 + k * 2.1))
                sc = (0.45 + (k % 3) * 0.22) * twinkle * env
            st.location = pos
            st.rotation_euler = (0.0, 0.0, math.radians(-12.0))
            st.scale = (sc, sc, sc)
            st.keyframe_insert("location", frame=f)
            st.keyframe_insert("rotation_euler", frame=f)
            st.keyframe_insert("scale", frame=f)

    # --- F. TRUE 2-VIEW-LAYER SEE-THROUGH-WALL GOLDEN MOONLIGHT REVEAL (BOTH ENEMIES!) ---
    col_reveal = bpy.data.collections.new("COL_Ult_MoonlightReveal")
    scene.collection.children.link(col_reveal)

    mask_template = bpy.data.objects["SM_Prop_DominoMaskCrest"]
    mask_template.scale = (0.0001, 0.0001, 0.0001)
    # Deepen Domino Mask Crest to vibrant Sunset-Amber Gold so it pops crisply over cream plaster walls!
    m_crest_mat = bpy.data.materials.get("MAT_Ult_DominoMaskCrest")
    if m_crest_mat and m_crest_mat.use_nodes:
        bsdf_m = m_crest_mat.node_tree.nodes.get("Principled BSDF")
        if bsdf_m:
            bsdf_m.inputs["Base Color"].default_value = (1.0, 0.44, 0.02, 1.0)
            bsdf_m.inputs["Emission Color"].default_value = (1.0, 0.46, 0.02, 1.0)
            bsdf_m.inputs["Emission Strength"].default_value = 2.6

    enemy_specs = [
        ("Jumong", bpy.data.objects["C02_Jumong_LOD0"], j_arm,   110, 156, 202),
        ("Kikay",  bpy.data.objects["C07_Kikay_LOD0"],  kik_arm, 114, 160, 206),
    ]

    beam_mesh = create_spotlight_cone_mesh("ME_Ult_MoonSpotlight", r_bot=0.64, r_top=0.30, height=3.10)

    for idx, (ename, src_mesh, e_arm, h1, h2, h3) in enumerate(enemy_specs):
        # 1. Skinned Golden Moonlight Silhouette Copy (bound 1:1 to real enemy armature + 5.5mm smooth Displace!)
        mat_sil = make_moonlight_silhouette_mat(f"MAT_Ult_MoonSilhouette_{ename}")
        ov = src_mesh.copy()
        ov.data = src_mesh.data.copy()
        ov.name = f"FX_Ult_MoonReveal_{ename}"
        ov.data.materials.clear()
        ov.data.materials.append(mat_sil)
        ov.show_in_front = True  # Live Blender Viewport X-Ray right through solid walls!
        ov.visible_shadow = False
        ov.parent = e_arm
        ov.matrix_parent_inverse = src_mesh.matrix_parent_inverse.copy()
        ov.location = src_mesh.location.copy()
        ov.rotation_euler = src_mesh.rotation_euler.copy()
        ov.scale = src_mesh.scale.copy()
        for mod in ov.modifiers:
            if mod.type == "ARMATURE":
                mod.object = e_arm
        disp = ov.modifiers.new("MoonShell", "DISPLACE")
        disp.strength = 0.0055
        disp.mid_level = 0.0
        col_reveal.objects.link(ov)

        v_sil_op = mat_sil.node_tree.nodes["FX_Opacity"].outputs[0]
        v_sil_str = mat_sil.node_tree.nodes["FX_Strength"].outputs[0]

        # 2. Vertical Golden Moonlight Spotlight Shaft shining down straight over the caught enemy!
        mat_beam = make_moonlight_beam_mat(f"MAT_Ult_MoonBeam_{ename}")
        beam = bpy.data.objects.new(f"FX_Ult_MoonBeam_{ename}", beam_mesh)
        beam.data.materials.append(mat_beam)
        beam.location = (e_arm.location.x, e_arm.location.y, 0.0)
        beam.show_in_front = True
        beam.visible_shadow = False
        col_reveal.objects.link(beam)
        v_beam_op = mat_beam.node_tree.nodes["FX_Opacity"].outputs[0]

        # 3. Floating Golden Superhero Domino-Mask Reveal Crest hovering above caught enemy's head!
        crest = bpy.data.objects.new(f"FX_Ult_MaskCrest_{ename}", mask_template.data)
        crest.show_in_front = True
        crest.visible_shadow = False
        col_reveal.objects.link(crest)

        # 4. Soft feathered Golden Moonlight Ground Pool under caught enemy's feet (zero hard disk rim!)
        mat_pool = make_ground_wave_mat(f"MAT_Ult_MoonPool_{ename}", (1.0, 0.48, 0.04), (1.0, 0.72, 0.12), emit_str=2.1)
        cr_p = mat_pool.node_tree.nodes["Color Ramp"].color_ramp
        cr_p.elements[0].position = 0.0
        cr_p.elements[0].color = (0.65, 0.65, 0.65, 1.0)
        cr_p.elements[1].position = 0.52
        cr_p.elements[1].color = (0.35, 0.35, 0.35, 1.0)
        cr_p.elements[2].position = 1.0
        cr_p.elements[2].color = (0.0, 0.0, 0.0, 1.0)
        pool = bpy.data.objects.new(f"FX_Ult_MoonPool_{ename}", create_ground_disk_mesh(f"ME_Ult_Pool_{ename}", 0.56))
        pool.data.materials.append(mat_pool)
        pool.location = (e_arm.location.x, e_arm.location.y, 0.022)
        pool.show_in_front = True
        col_reveal.objects.link(pool)
        v_pool_op = mat_pool.node_tree.nodes["FX_Opacity"].outputs[0]

        # Animate crisp BEFORE (0.0 -> 100% hidden!) vs AFTER (blazing through solid walls across all 3 pulses!)
        for f in range(1, FRAME_END + 1):
            t = (f - 1) / float(FPS)
            if f < h1 or f > 246:
                op = 0.0
                str_mul = 0.0
                c_sc = 0.0001
                b_sc = 0.0001
            elif f <= 230:
                fade_in = smoothstep((f - h1) / 4.0)
                ping = 0.0
                for hf in (h1, h2, h3):
                    if hf <= f <= hf + 14:
                        ping += math.sin(((f - hf) / 14.0) * math.pi)
                op = fade_in * (0.90 + 0.10 * ping)
                str_mul = 2.2 + 1.3 * ping
                c_pop = overshoot_pop(min(1.0, (f - h1) / 8.0))
                c_sc = c_pop * (0.95 + 0.18 * ping)
                b_sc = fade_in * (1.0 + 0.10 * ping)
            else:
                u_out = smoothstep((f - 230) / 16.0)
                op = lerp(0.90, 0.0, u_out)
                str_mul = lerp(2.2, 0.0, u_out)
                c_sc = lerp(0.95, 0.0001, u_out)
                b_sc = lerp(1.0, 0.0001, u_out)

            v_sil_op.default_value = op
            v_sil_op.keyframe_insert("default_value", frame=f)
            v_sil_str.default_value = str_mul
            v_sil_str.keyframe_insert("default_value", frame=f)

            v_beam_op.default_value = op * 0.56
            v_beam_op.keyframe_insert("default_value", frame=f)
            beam.scale = (b_sc, b_sc, 1.0)
            beam.keyframe_insert("scale", frame=f)

            v_pool_op.default_value = op * 0.45
            v_pool_op.keyframe_insert("default_value", frame=f)

            # Hover Domino-Mask Crest cleanly above enemy's head, facing Hero/Tactical camera!
            crest.location = (e_arm.location.x, e_arm.location.y, 1.24 + math.sin(t * 4.5 + idx) * 0.045)
            crest.rotation_euler = (0.0, 0.0, math.radians(-16.0 if idx == 0 else 18.0))
            crest.scale = (c_sc, c_sc, c_sc)
            crest.keyframe_insert("location", frame=f)
            crest.keyframe_insert("rotation_euler", frame=f)
            crest.keyframe_insert("scale", frame=f)

    # --- G. BLENDER 5.3 2-VIEW-LAYER COMPOSITOR (True See-Through-Wall Moonlight Glow!) ---
    vl_main = scene.view_layers["ViewLayer"]
    vl_rev = scene.view_layers.new("VL_MoonlightReveal")

    # Main ViewLayer: everything EXCEPT COL_Ult_MoonlightReveal (so solid walls occlude real enemies before hit!)
    for lc in vl_main.layer_collection.children:
        if lc.collection == col_reveal:
            lc.exclude = True
        else:
            lc.exclude = False

    # Reveal ViewLayer: ONLY COL_Ult_MoonlightReveal (rendered transparent on top of solid walls!)
    for lc in vl_rev.layer_collection.children:
        lc.exclude = (lc.collection != col_reveal)

    scene.render.film_transparent = True
    vl_main.use_pass_environment = True

    # Build Blender 5.3 Compositor Node Group (NO legacy scene.node_tree or CompositorNodeComposite!)
    old_ng = bpy.data.node_groups.get("COMP_Ult_SeekersCount")
    if old_ng:
        bpy.data.node_groups.remove(old_ng)

    ng = bpy.data.node_groups.new("COMP_Ult_SeekersCount", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = ng
    scene.use_nodes = True

    rl_main = ng.nodes.new("CompositorNodeRLayers")
    rl_main.scene = scene
    rl_main.layer = vl_main.name
    rl_main.location = (-520, 180)

    rl_rev = ng.nodes.new("CompositorNodeRLayers")
    rl_rev.scene = scene
    rl_rev.layer = vl_rev.name
    rl_rev.location = (-520, -180)

    # Restore golden-dusk sky behind Main ViewLayer using Environment pass
    ao_sky = ng.nodes.new("CompositorNodeAlphaOver")
    ao_sky.location = (-220, 200)
    ao_sky.inputs["Factor"].default_value = 1.0
    env_sock = rl_main.outputs.get("Environment") or rl_main.outputs.get("Env")
    if env_sock:
        ng.links.new(env_sock, ao_sky.inputs["Background"])
    else:
        ao_sky.inputs["Background"].default_value = (0.14, 0.17, 0.28, 1.0)
    ng.links.new(rl_main.outputs["Image"], ao_sky.inputs["Foreground"])

    # Silky Pixar Fog Glow on main scene (Parol Moon-Lantern + Chalk 3-2-1 + Twilight Dome bloom!)
    glare_main = ng.nodes.new("CompositorNodeGlare")
    glare_main.location = (20, 200)
    glare_main.inputs["Type"].default_value = "Fog Glow"
    glare_main.inputs["Quality"].default_value = "Medium"
    glare_main.inputs["Threshold"].default_value = 1.15
    glare_main.inputs["Strength"].default_value = 0.42
    glare_main.inputs["Size"].default_value = 0.62
    ng.links.new(ao_sky.outputs["Image"], glare_main.inputs["Image"])

    # Warm Moonlight Glow on Through-Wall Reveal Layer (Silhouettes + Spotlight Shafts + Domino-Mask Crests!)
    glare_rev = ng.nodes.new("CompositorNodeGlare")
    glare_rev.location = (-160, -180)
    glare_rev.inputs["Type"].default_value = "Fog Glow"
    glare_rev.inputs["Quality"].default_value = "Medium"
    glare_rev.inputs["Threshold"].default_value = 0.45
    glare_rev.inputs["Strength"].default_value = 0.55
    glare_rev.inputs["Size"].default_value = 0.68
    ng.links.new(rl_rev.outputs["Image"], glare_rev.inputs["Image"])

    # Composite Glowing Moonlight Reveal cleanly OVER the solid barangay walls!
    ao_final = ng.nodes.new("CompositorNodeAlphaOver")
    ao_final.location = (280, 40)
    ao_final.inputs["Factor"].default_value = 0.92
    ng.links.new(glare_main.outputs["Image"], ao_final.inputs["Background"])
    ng.links.new(glare_rev.outputs["Image"], ao_final.inputs["Foreground"])

    out_node = ng.nodes.new("NodeGroupOutput")
    out_node.location = (520, 40)
    ng.links.new(ao_final.outputs["Image"], out_node.inputs[0])


# ---------------------------------------------------------------------------
# 5. Slice Standalone Unity-Ready Animation Actions & Setup 3 Showcase Cameras
# ---------------------------------------------------------------------------

def slice_unity_actions(k_arm, master_act):
    """Create clean standalone Unity-exportable actions from master showcase action (Blender 5.3 layered actions)."""
    def make_slice(name, f0, f1):
        old = bpy.data.actions.get(name)
        if old:
            bpy.data.actions.remove(old)
        act = master_act.copy()
        act.name = name
        act.use_fake_user = True
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        pts = [(kp.co.x - f0 + 1.0, kp.co.y) for kp in fc.keyframe_points if f0 <= kp.co.x <= f1]
                        fc.keyframe_points.clear()
                        for fx, fy in pts:
                            fc.keyframe_points.insert(fx, fy)
                        fc.update()
        return act

    make_slice("AN_C08_Karding_Ult_Equip",         1,  20)
    make_slice("AN_C08_Karding_Ult_CountAndBurst", 21, 132)
    make_slice("AN_C08_Karding_Ult_Recovery",      133, 165)


def setup_cameras(col_ult):
    def add_cam(name, loc, tgt, lens=42.0):
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.clip_start = 0.05
        cd.clip_end = 100.0
        cam = bpy.data.objects.new(name, cd)
        cam.location = Vector(loc)
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        col_ult.objects.link(cam)
        return cam

    # 1. Iconic Option-A Hero Establishing Shot (Front-3/4! Karding + Parol Lantern on Left, BOTH Walls & Twin Moonlight Reveals on Center/Right!)
    c_hero = add_cam("CAM_Ult_Hero", (-1.15, -3.55, 1.38), (0.72, 0.45, 0.86), lens=34.0)
    # 2. Tactical Through-Wall Camera (Clean front view of BOTH solid barangay walls — 100% occluded BEFORE F110 -> blazing golden AFTER F114!)
    c_wall = add_cam("CAM_Ult_ThroughWall", (-0.65, -2.75, 1.24), (0.65, 0.85, 0.82), lens=32.0)
    # 3. Expressive Portrait Close-up (Karding covering eyes + chalk 3-2-1 + glowing Parol Moon-Lantern overhead!)
    c_close = add_cam("CAM_Ult_CountCloseup", (-0.52, -2.25, 1.02), (0.02, -0.02, 1.04), lens=40.0)
    return c_hero, c_wall, c_close


# ---------------------------------------------------------------------------
# 6. Render 6 Multi-Angle Visual QA Shots & Save C08_Karding_Ult_SeekersCount.blend!
# ---------------------------------------------------------------------------

def render_qa_suite(c_hero, c_wall, c_close):
    os.makedirs(OUT_QA_DIR, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    shots = [
        ("u01_f052_count_closeup.png",  c_close, 52),   # Count "2..." — eyes covered, chalk 3->2, lantern overhead!
        ("u02_f086_cheeky_peek.png",    c_close, 86),   # Count "1..." — CHEEKY ONE-EYED FINGER PEEK + chalk 3->2->1!
        ("u03_f102_hulika_burst.png",   c_close, 102),  # "HULI KA!" — joyful hop, wide arms, billowing floral cape!
        ("u04_f090_wall_before.png",    c_wall,  90),   # BEFORE Wave 1 — BOTH hiding enemies 100% invisible behind solid walls!
        ("u05_f118_wall_after.png",     c_wall,  118),  # AFTER Wave 1 — BOTH enemies blazing golden through BOTH walls w/ Moonbeams & Masks!
        ("u06_f116_hero_wide.png",      c_hero,  116),  # Wide Pixar Hero — Karding + Parol Moon-Lantern + Starlight Dome + Twin Reveals!
    ]
    for fname, cam, frame in shots:
        scene.camera = cam
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        scene.render.filepath = os.path.join(OUT_QA_DIR, fname)
        bpy.ops.render.render(write_still=True)


def build_scene():
    k_arm, j_arm, kik_arm, col_ult, l_moon = setup_ult_stage()
    scene = bpy.context.scene
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END
    scene.render.fps = FPS

    master_act = animate_karding_ult(k_arm)
    animate_hidden_enemy(j_arm,   "AN_C02_Jumong_Ult_HiddenStartle", 110, 156, 202, look_sign=1.0)
    animate_hidden_enemy(kik_arm, "AN_C07_Kikay_Ult_HiddenStartle",  114, 160, 206, look_sign=-1.0)
    slice_unity_actions(k_arm, master_act)

    build_ult_vfx_and_compositor(k_arm, j_arm, kik_arm, col_ult, l_moon)
    c_hero, c_wall, c_close = setup_cameras(col_ult)

    render_qa_suite(c_hero, c_wall, c_close)

    # Set clean live viewport framing on CAM_Ult_Hero at F116 ("HULI KA!" Twilight Dome + Twin Wall Reveals!)
    scene.camera = c_hero
    scene.frame_set(116)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SEEKERS_COUNT_ULT_BUILT_AND_SAVED:", OUT_BLEND)


if __name__ == "__main__":
    build_scene()
