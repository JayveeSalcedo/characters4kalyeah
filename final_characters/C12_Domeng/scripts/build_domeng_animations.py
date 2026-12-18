"""
Hero #9 (Grand Finale): C12_Domeng (Controller — Hilahang Lubid Tug Hook / Kabayo-Kabayuhan Hobby Horse Charge / Baby Powder Ult)
Complete 12-Clip Game-Ready Animation Suite
Blender 5.3.0 | 30 fps | Canonical 81-Bone + 12-Kid Skirt/Hair/Pigtail/Pouch-Safe Auto-IK Engine | ZERO .scale fcurves

Clips baked onto C12_Domeng_Armature (81 canonical bones including pouch_swing, 0.984 m tall,
saved in C12_Domeng_AllSkills_Animations.blend):

  Skill 1 — Hilahang Lubid (Abaca Tug-of-War Hook):
    1. AN_C12_Domeng_Lubid_Equip             (1..22) : Slings thick coiled abaca rope forward into left hand (f1..f12), confident knotted-hook twirl in right hand (f13..f22)
    2. AN_C12_Domeng_Lubid_HoldLoop          (1..48) : SEAMLESS LOOP — Sturdy wide tug-of-war stance leaning slightly back, left bracing coil low at hip, right swinging heavy braided hook loop
    3. AN_C12_Domeng_Lubid_ThrowPull         (1..36) : Big hearty forward lasso-hook throw (f1..f11), wide heel-planted TWO-HANDED HILAHANG LUBID TUG-OF-WAR HEAVE hand-over-hand (f12..f26), proud grin recovery (f27..f36)

  Skill 2 — Kabayo-Kabayuhan (Real Inflatable Playhorse Mount & Bouncy Charge!):
    Mounted onto actual SK_Prop_InflatableHorse_LOD0 at HORSE_MOUNT_OFFSET = (0.000, -0.075, 0.000) m in Blender (-Y forward):
    4. AN_C12_Domeng_Kabayo_Equip            (1..22) : Cheerful athletic hop swinging right leg cleanly high over saddle (f1..f14), grabbing both bouncy rubber horse ears tightly (f15..f22)
    5. AN_C12_Domeng_Kabayo_HoldLoop         (1..48) : SEAMLESS LOOP — Mounted cleanly astride real inflatable playhorse, legs straddling wide outside 0.31 m belly (ZERO poke-through!), hands gripping both ears, joyful bouncy anticipation bob
    6. AN_C12_Domeng_Kabayo_ChargeLoop       (1..24) : SEAMLESS LOOP — High-energy bouncing Kabayo-Kabayuhan charge gallop (+0.12 m rhythmic hop-gallop arc synced with playhorse!), leaning eagerly forward gripping both ears, calves tucked outside flanks
    7. AN_C12_Domeng_Kabayo_SlamImpact       (1..26) : Boisterous forward chest/horse slam recoil (f1..f10), brisk dismount hop off playhorse onto both grounded flat feet (f11..f26)

  Skill 3 — Pulbos (Giant Filipino Baby-Powder Ultimate!):
    8. AN_C12_Domeng_Pulbos_Equip            (1..22) : Pulls out giant Filipino baby-powder bottle w/ both chunky hands (f1..f14), twisting sifter cap open eagerly (f15..f22)
    9. AN_C12_Domeng_Pulbos_UltShakeCast     (1..42) : Raises giant baby-powder bottle high overhead w/ both hands (f1..f10), shakes furiously up-down & left-right w/ joyful hip bounce showering 8.0 m talcum cloud (f11..f29), proud hearty chuckle landing (f30..f42)

  3 Shared Target Clips (proportion-adaptive across ALL 12 canonical Youngstars, skirt/cape/hair/pigtail/pouch safe!):
   10. AN_C12_Domeng_Target_Lubid_HookedPull     (1..24) : SEAMLESS LOOP — Hooked & yanked rapidly across street; heels digging in skidding forward, torso leaning dramatically backward, both hands tugging frantically at waist-cinched rope
   11. AN_C12_Domeng_Target_Kabayo_SlamKnockback (1..30) : Comedic chest-pop airborne bounce recoil (+0.16 m hop, f1..f10) -> wide-legged braking skid recovery to flat grounded soles (f11..f30)
   12. AN_C12_Domeng_Target_Pulbos_Cough         (1..32) : SEAMLESS LOOP — Caught inside thick 8.0 m baby-powder cloud; hunched forward w/ playful rhythmic cough bob, left hand covering mouth/nose, right hand frantically fanning white talcum powder away

Exporter & Reusable Engine API:
  Exposes `get_domeng_action_evaluators()`, `get_shared_target_evaluators()`,
  `eval_target_lubid_hooked_pull`, `eval_target_kabayo_slam_knockback`, `eval_target_pulbos_cough`,
  `bake_canonical_action`, `solve_limb_ik` (`solve_2bone_ik_auto`), `aim_bone_world` (`aim_bone_world_y`),
  `ground_feet_flat`, `zero_scale_fcurves` (`strip_scale_fcurves`), `apply_kid_pose`,
  `DOMENG_CLIPS`, `TARGET_CLIPS`, `HORSE_MOUNT_OFFSET`, `HORSE_SADDLE_LOCAL`,
  `HORSE_EAR_L_LOCAL`, `HORSE_EAR_R_LOCAL`, `get_kabayo_charge_horse_z`.

Blender 5.3 APIs used:
  - action.layers / strip.channelbags (slotted actions in Blender 5.x)
  - scene.render.engine = 'BLENDER_EEVEE'
  - bpy.data.meshes / bmesh / mathutils.bvhtree.BVHTree / bpy.data.images (numpy pixel compositing)
"""

import math
import os
import shutil
import tempfile
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Euler, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

MM = 0.001
FPS = 30

WORKSPACE_ROOT = "/Users/virgiliosalcedo/Desktop/KALYEAH-PREP"
CHARS_ROOT     = os.path.join(WORKSPACE_ROOT, "final characters")
DOMENG_BLEND   = os.path.join(CHARS_ROOT, "C12_Domeng", "C12_Domeng.blend")
HORSE_BLEND    = os.path.join(WORKSPACE_ROOT, "inflatable_playhorse", "inflatable_playhorse.blend")

# Multi-rig portability & QA witness paths
JOPAY_BLEND  = os.path.join(CHARS_ROOT, "C04_Jopay",  "C04_Jopay.blend")
ORIANG_BLEND = os.path.join(CHARS_ROOT, "C05_Oriang", "C05_Oriang.blend")
PAENG_BLEND  = os.path.join(CHARS_ROOT, "C06_Paeng",  "C06_Paeng.blend")
KIKAY_BLEND  = os.path.join(CHARS_ROOT, "C07_Kikay",  "C07_Kikay.blend")
MANOY_BLEND  = os.path.join(CHARS_ROOT, "C09_Manoy",  "C09_Manoy.blend")
TERE_BLEND   = os.path.join(CHARS_ROOT, "C10_Tere",   "C10_Tere.blend")
PAMELA_BLEND = os.path.join(CHARS_ROOT, "C11_Pamela", "C11_Pamela.blend")

OUT_BLEND    = os.path.join(CHARS_ROOT, "C12_Domeng", "C12_Domeng_AllSkills_Animations.blend")
QA_LOCAL_PNG = os.path.join(CHARS_ROOT, "C12_Domeng", "domeng_animations_qa.png")
QA_BRAIN_PNG = "/Users/virgiliosalcedo/.gemini/antigravity/brain/1c81d245-8a3b-4b48-b73e-57ee6e51b159/domeng_animations_qa.png"

WITNESS_LUBID_X  = 2.60   # Witness stage X for Panel 5 (C09_Manoy — Target Lubid HookedPull)
WITNESS_PULBOS_X = 5.20   # Witness stage X for Panel 6 (C05_Oriang — Target Pulbos Cough)

# Reference rig proportions (C03_Inggo) for proportion-adaptive shared target clips across all 12 kids
REF_PEL_Z     = 0.4666
REF_SH_Z      = 0.6735
REF_FT_Z      = 0.0566
REF_USABLE_LG = REF_PEL_Z - REF_FT_Z   # 0.4100 m
REF_ARM_LEN   = 0.2463

# ---------------------------------------------------------------------------
# EXACT MEASURED REAL PLAYHORSE MOUNTING CONSTANTS (SK_Prop_InflatableHorse_LOD0)
#   Dimensions: W=0.3091 m (X=[-0.1545,+0.1545]), L=0.6091 m (Y=[-0.3027,+0.3064]), H=0.5585 m (Z=[0.0000,0.5585])
#   Faces -Y (same forward axis as all KALYEAH Youngstars!).
#   In Unity (+Z forward, +Y up, -X right): localPosition = (0.000, 0.000, +0.056) m relative to C12_Domeng root!
# ---------------------------------------------------------------------------
HORSE_MOUNT_OFFSET = Vector((0.000, -0.056, 0.000))   # Blender (-Y forward, +Z up) local offset from Domeng root
HORSE_SADDLE_LOCAL = Vector((0.000,  0.033, 0.268))   # Lowest saddle centerline dip on SK_Prop_InflatableHorse_LOD0
HORSE_BELLY_HALF_W = 0.133                            # Saddle-zone belly half-width (Y in [-0.04,+0.10]); max hoof half-W = 0.1545
HORSE_EAR_L_LOCAL  = Vector(( 0.058, -0.144, 0.507))  # 55% grip center along ARM_InflatableHorse ear.L
HORSE_EAR_R_LOCAL  = Vector((-0.058, -0.144, 0.507))  # 55% grip center along ARM_InflatableHorse ear.R
HORSE_EAR_L_WORLD  = HORSE_MOUNT_OFFSET + HORSE_EAR_L_LOCAL   # (+0.058, -0.200, 0.507) m grounded
HORSE_EAR_R_WORLD  = HORSE_MOUNT_OFFSET + HORSE_EAR_R_LOCAL   # (-0.058, -0.200, 0.507) m grounded
DOMENG_BASE_Y      = 0.0260                           # C12_Domeng pelvis.head_local.y

# Calibrated Domeng prop dimensions (1 Blender unit = 1 metre)
LUBID_ROPE_RAD     = 11.5 * MM   # Thick braided Filipino abaca tug-of-war rope
PULBOS_BOTTLE_H    = 235.0 * MM  # Giant chunky Filipino talcum baby-powder shaker bottle
PULBOS_BOTTLE_RX   = 56.0 * MM   # Oval bottle half-width
PULBOS_BOTTLE_RY   = 38.0 * MM   # Oval bottle half-depth

# Skirt chains (for skirted target rigs: C01_Narda, C05_Oriang, C07_Kikay)
SKIRT_CHAINS = [
    ("f",  Vector(( 0.000, -1.000, 0.0))),
    ("fl", Vector(( 0.707, -0.707, 0.0))),
    ("l",  Vector(( 1.000,  0.000, 0.0))),
    ("bl", Vector(( 0.707,  0.707, 0.0))),
    ("b",  Vector(( 0.000,  1.000, 0.0))),
    ("br", Vector((-0.707,  0.707, 0.0))),
    ("r",  Vector((-1.000,  0.000, 0.0))),
    ("fr", Vector((-0.707, -0.707, 0.0))),
]

# C10_Tere's 5 long-hair chains (kept so shared target clips run 100% hair-safe on C10_Tere!)
TERE_HAIR_CHAINS = [
    ("hair_r",  -1.00, 0.20),
    ("hair_cr", -0.48, 0.12),
    ("hair_c",   0.00, 0.08),
    ("hair_cl",  0.48, 0.12),
    ("hair_l",   1.00, 0.20),
]


# ---------------------------------------------------------------------------
# Scalar & Vector Math Helpers
# ---------------------------------------------------------------------------
def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_vec(a, b, t):
    return Vector((lerp(a.x, b.x, t), lerp(a.y, b.y, t), lerp(a.z, b.z, t)))


def smoothstep(t):
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t):
    t = clamp(t)
    return t * t * t


def ease_in_out_cubic(t):
    t = clamp(t)
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_back(t, s=1.35):
    t = clamp(t) - 1.0
    return 1.0 + t * t * ((s + 1.0) * t + s)


def deg(d):
    return math.radians(d)


# ---------------------------------------------------------------------------
# Battle-Tested Rest-Roll-Agnostic Canonical 81-Bone Auto-IK Engine
# Reused directly from build_pamela_animations.py (12-Kid Skirt/Hair/Pigtail/Pouch Safe!)
# ---------------------------------------------------------------------------
def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = Vector((1.0, 1.0, 1.0))


def detect_best_local_axis(bone, want_world_dir):
    m = bone.matrix_local.to_3x3().normalized()
    w = want_world_dir.normalized()
    candidates = [('X', m.col[0]), ('-X', -m.col[0]), ('Z', m.col[2]), ('-Z', -m.col[2])]
    return max(candidates, key=lambda kv: kv[1].dot(w))[0]


def set_bone_world_offset(arm, bname, world_delta):
    pb = arm.pose.bones[bname]
    rest_w = (arm.matrix_world @ pb.bone.matrix_local).to_3x3().normalized()
    pb.location = rest_w.inverted() @ world_delta


def set_bone_rot_local(pb, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0):
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Euler((deg(rx_deg), deg(ry_deg), deg(rz_deg)), 'XYZ').to_quaternion()


def apply_bone_world_delta_rot(arm, pb, q_world_delta):
    """Apply a world-space incremental quaternion rotation cleanly independent of bone rest roll."""
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()
    cur_w = (parent_w @ rest_local).normalized()
    want_w = q_world_delta.to_matrix() @ cur_w
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (cur_w.inverted() @ want_w).to_quaternion().normalized()


def set_clavicle_world_rot(arm, side, lift_deg=0.0, protract_deg=0.0):
    """Rest-roll-agnostic clavicle lift & forward protraction (handles flipped clavicle_r cleanly!)."""
    pb = arm.pose.bones[f"clavicle_{side}"]
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        parent_rest = (arm.matrix_world @ pb.parent.bone.matrix_local).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        parent_rest = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()

    cur_w = parent_w @ rest_local
    torso_delta = parent_w @ parent_rest.inverted()
    fwd_ax = (torso_delta @ Vector((0.0, -1.0, 0.0))).normalized()
    up_ax  = (torso_delta @ Vector((0.0,  0.0, 1.0))).normalized()

    sign = 1.0 if side == 'l' else -1.0
    q_lift = Quaternion(fwd_ax, deg(sign * lift_deg))
    q_fwd  = Quaternion(up_ax,  deg(-sign * protract_deg))
    want_w = (q_fwd @ q_lift).to_matrix() @ cur_w

    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = (cur_w.inverted() @ want_w).to_quaternion().normalized()


def aim_bone_world_y(arm, pb, dir_w, pole_w, pole_axis='Z'):
    y_w = dir_w.normalized()
    p = pole_w - y_w * pole_w.dot(y_w)
    if p.length < 1e-6:
        p = Vector((0.0, -1.0, 0.0)) - y_w * y_w.dot(Vector((0.0, -1.0, 0.0)))
    if p.length < 1e-6:
        p = Vector((1.0, 0.0, 0.0))
    p.normalize()

    if pole_axis == 'Z':
        z_w = p; x_w = y_w.cross(z_w).normalized(); z_w = x_w.cross(y_w).normalized()
    elif pole_axis == '-Z':
        z_w = -p; x_w = y_w.cross(z_w).normalized(); z_w = x_w.cross(y_w).normalized()
    elif pole_axis == 'X':
        x_w = p; z_w = x_w.cross(y_w).normalized(); x_w = y_w.cross(z_w).normalized()
    else:
        x_w = -p; z_w = x_w.cross(y_w).normalized(); x_w = y_w.cross(z_w).normalized()

    want_w = Matrix((x_w, y_w, z_w)).transposed()
    if pb.parent is not None:
        parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
        rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    else:
        parent_w = arm.matrix_world.to_3x3().normalized()
        rest_local = pb.bone.matrix_local.to_3x3()
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = ((parent_w @ rest_local).inverted() @ want_w).to_quaternion().normalized()


aim_bone_world = aim_bone_world_y


def orient_hand_zero_twist(arm, pb_forearm, pb_hand, aim_w, palm_dir_w=None, side='l', max_twist_deg=56.0):
    """Zero-twist anatomical hand orientation with forearm twist sharing (strictly <= 56 deg wrist twist)."""
    parent_w = (arm.matrix_world @ pb_hand.parent.matrix).to_3x3().normalized()
    rest_local = pb_hand.parent.bone.matrix_local.to_3x3().inverted() @ pb_hand.bone.matrix_local.to_3x3()
    natural_w = (parent_w @ rest_local).normalized()

    nat_y = natural_w.col[1].normalized()
    tgt_y = aim_w.normalized()
    q_swing = nat_y.rotation_difference(tgt_y)
    swung_w = q_swing.to_matrix() @ natural_w

    twist_rad = 0.0
    if palm_dir_w is not None and palm_dir_w.length > 1e-5:
        rest_hand_w = pb_hand.bone.matrix_local.to_3x3().normalized()
        rest_palm_world = Vector((-1.0, 0.0, 0.0)) if side == 'l' else Vector((1.0, 0.0, 0.0))
        palm_local = (rest_hand_w.inverted() @ rest_palm_world)
        palm_local.y = 0.0
        if palm_local.length > 1e-5:
            palm_local.normalize()
            cur_palm_w = (swung_w @ palm_local)
            cur_palm_w = (cur_palm_w - tgt_y * cur_palm_w.dot(tgt_y))
            want_palm_w = (palm_dir_w.normalized() - tgt_y * palm_dir_w.normalized().dot(tgt_y))
            if cur_palm_w.length > 1e-5 and want_palm_w.length > 1e-5:
                cur_palm_w.normalize()
                want_palm_w.normalize()
                cos_t = clamp(cur_palm_w.dot(want_palm_w), -1.0, 1.0)
                sin_t = tgt_y.dot(cur_palm_w.cross(want_palm_w))
                twist_rad = math.atan2(sin_t, cos_t)
                lim = deg(max_twist_deg)
                twist_rad = max(-lim, min(lim, twist_rad))

    q_twist = Quaternion(tgt_y, twist_rad)
    want_w = q_twist.to_matrix() @ swung_w

    pb_hand.rotation_mode = 'QUATERNION'
    pb_hand.rotation_quaternion = (natural_w.inverted() @ want_w).to_quaternion().normalized()

    for tname, frac in [(f"lowerarm_twist_01_{side}", 0.22), (f"lowerarm_twist_02_{side}", 0.44)]:
        pb_tw = arm.pose.bones.get(tname)
        if pb_tw:
            pb_tw.rotation_mode = 'QUATERNION'
            pb_tw.rotation_quaternion = Quaternion(Vector((0.0, 1.0, 0.0)), twist_rad * frac)


def solve_2bone_ik_auto(
    arm, upper_name, lower_name, end_name, target_w, pole_w, rest_pole_dir_w,
    end_aim_w=None, palm_dir_w=None, side=None
):
    pb_u = arm.pose.bones[upper_name]
    pb_l = arm.pose.bones[lower_name]
    pb_e = arm.pose.bones[end_name]
    pole_u = detect_best_local_axis(pb_u.bone, rest_pole_dir_w)
    pole_l = detect_best_local_axis(pb_l.bone, rest_pole_dir_w)

    p0 = arm.matrix_world @ pb_u.head
    l1 = (pb_l.bone.head_local - pb_u.bone.head_local).length
    l2 = (pb_e.bone.head_local - pb_l.bone.head_local).length

    to_t = target_w - p0
    d = max(abs(l1 - l2) + 0.008, min(l1 + l2 - 0.007, to_t.length))
    fwd = to_t.normalized() if to_t.length > 1e-6 else Vector((0.0, 0.0, -1.0))

    pole_vec = pole_w - p0
    bend = pole_vec - fwd * pole_vec.dot(fwd)
    if bend.length < 1e-5:
        bend = rest_pole_dir_w - fwd * rest_pole_dir_w.dot(fwd)
    if bend.length < 1e-5:
        bend = Vector((1.0, 0.0, 0.0))
    bend.normalize()

    cos_a = clamp((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a * cos_a))
    joint = p0 + fwd * (l1 * cos_a) + bend * (l1 * sin_a)
    end_pos = p0 + fwd * d

    aim_bone_world_y(arm, pb_u, joint - p0, bend, pole_axis=pole_u)
    bpy.context.view_layer.update()
    aim_bone_world_y(arm, pb_l, end_pos - joint, bend, pole_axis=pole_l)
    bpy.context.view_layer.update()

    if end_aim_w is not None and side is not None:
        orient_hand_zero_twist(arm, pb_l, pb_e, end_aim_w, palm_dir_w=palm_dir_w, side=side)
    elif end_aim_w is not None:
        hand_pole_ax = detect_best_local_axis(pb_e.bone, Vector((0.0, -1.0, 0.0)))
        aim_bone_world_y(arm, pb_e, end_aim_w, Vector((0.0, -1.0, 0.25)), pole_axis=hand_pole_ax)


solve_limb_ik = solve_2bone_ik_auto


def ground_feet_flat(
    arm, pelvis_yaw=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
):
    """Orient foot_l/foot_r and optional ball_l/ball_r cleanly flat on the street independent of shin angle."""
    bpy.context.view_layer.update()
    for f_name, b_name, fp, fy, b_flat in (
        ("foot_l", "ball_l", foot_l_pitch, foot_l_yaw, ball_l_flat),
        ("foot_r", "ball_r", foot_r_pitch, foot_r_yaw, ball_r_flat),
    ):
        pb_f = arm.pose.bones[f_name]
        rest_w_3 = (arm.matrix_world @ pb_f.bone.matrix_local).to_3x3().normalized()
        q_w = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.25 + fy)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(-fp))
        want_w_3 = q_w.to_matrix() @ rest_w_3
        parent_w_3 = (arm.matrix_world @ pb_f.parent.matrix).to_3x3().normalized()
        rest_local_3 = pb_f.parent.bone.matrix_local.to_3x3().inverted() @ pb_f.bone.matrix_local.to_3x3()
        pb_f.rotation_quaternion = ((parent_w_3 @ rest_local_3).inverted() @ want_w_3).to_quaternion().normalized()

        if b_flat and b_name in arm.pose.bones:
            bpy.context.view_layer.update()
            pb_b = arm.pose.bones[b_name]
            b_rest_w = (arm.matrix_world @ pb_b.bone.matrix_local).to_3x3().normalized()
            q_flat = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw * 0.25 + fy))
            b_want_w = q_flat.to_matrix() @ b_rest_w
            bp_w = (arm.matrix_world @ pb_b.parent.matrix).to_3x3().normalized()
            b_rest_loc = pb_b.parent.bone.matrix_local.to_3x3().inverted() @ pb_b.bone.matrix_local.to_3x3()
            pb_b.rotation_quaternion = ((bp_w @ b_rest_loc).inverted() @ b_want_w).to_quaternion().normalized()


# ---------------------------------------------------------------------------
# Expressive Domeng & Target Finger Posing
# ---------------------------------------------------------------------------
def pose_fingers(arm, side, curl=0.35, spread=0.30, grip_style='default'):
    sign = -1.0 if side == 'l' else 1.0
    if grip_style == 'rope_grip':
        # Tight sturdy tug-of-war fist gripping thick braided abaca rope!
        per_finger = [0.88, 0.92, 0.94, 0.90]
        splay_mult = 0.06
    elif grip_style == 'ear_grip':
        # Chunky playful grip hugging a 50 mm bouncy rubber horse ear cleanly without clipping core!
        per_finger = [0.54, 0.58, 0.62, 0.58]
        splay_mult = 0.14
    elif grip_style == 'bottle_grip':
        # Broad sturdy grip wrapping around giant chunky Filipino baby-powder shaker bottle!
        per_finger = [0.46, 0.50, 0.54, 0.50]
        splay_mult = 0.22
    elif grip_style == 'cap_twist':
        # Nimble thumb-and-index twist unscrewing the baby-powder sifter cap!
        per_finger = [0.62, 0.66, 0.72, 0.68]
        splay_mult = 0.18
    elif grip_style == 'mouth_cover':
        # Cupped hand covering mouth & nose during playful baby-powder cough!
        per_finger = [0.22, 0.24, 0.26, 0.24]
        splay_mult = 0.08
    elif grip_style == 'powder_fan':
        # Wide open briskly fanning fingers waving away thick white talcum powder!
        per_finger = [0.02, 0.04, 0.05, 0.04]
        splay_mult = 0.78
    elif grip_style == 'panic_splay':
        # Wide startled open fingers during knockback bounce recoil!
        per_finger = [-0.04, 0.00, 0.04, 0.02]
        splay_mult = 1.00
    elif grip_style == 'jolly_relaxed':
        # Broad warm gentle-giant relaxed fingers
        per_finger = [0.22, 0.26, 0.30, 0.28]
        splay_mult = 0.34
    elif grip_style == 'open':
        per_finger = [0.04, 0.06, 0.08, 0.10]
        splay_mult = 0.90
    else:
        per_finger = [curl, curl * 1.04, curl * 1.08, curl * 1.02]
        splay_mult = spread

    for fidx, fname in enumerate(["index", "middle", "ring", "pinky"]):
        c = per_finger[fidx]
        base = 5.0 + c * 68.0
        splay = (fidx - 1.5) * 7.0 * splay_mult * (-sign)
        for seg, mult in [("01", 0.90), ("02", 1.10), ("03", 0.84)]:
            pb = arm.pose.bones.get(f"{fname}_{seg}_{side}")
            if pb:
                set_bone_rot_local(pb, rx_deg=sign * base * mult, ry_deg=0.0, rz_deg=splay if seg == "01" else 0.0)

    if grip_style == 'rope_grip':
        thumb_spec = [("01", sign * 42.0, -sign * 22.0), ("02", sign * 46.0, 0.0), ("03", sign * 36.0, 0.0)]
    elif grip_style in ('ear_grip', 'bottle_grip'):
        thumb_spec = [("01", sign * 28.0, -sign * 20.0), ("02", sign * 28.0, 0.0), ("03", sign * 20.0, 0.0)]
    elif grip_style == 'cap_twist':
        thumb_spec = [("01", sign * 34.0, -sign * 16.0), ("02", sign * 34.0, 0.0), ("03", sign * 22.0, 0.0)]
    elif grip_style == 'mouth_cover':
        thumb_spec = [("01", sign * 14.0, -sign * 10.0), ("02", sign * 12.0, 0.0), ("03", sign * 8.0, 0.0)]
    elif grip_style in ('powder_fan', 'panic_splay', 'open'):
        thumb_spec = [("01", sign * 4.0, -sign * 22.0), ("02", sign * 2.0, 0.0), ("03", 0.0, 0.0)]
    else:
        c = curl
        thumb_spec = [
            ("01", sign * (10.0 + 26.0 * c), -sign * 10.0),
            ("02", sign * (8.0 + 36.0 * c), 0.0),
            ("03", sign * (6.0 + 30.0 * c), 0.0),
        ]
    for seg, rx, rz in thumb_spec:
        pb = arm.pose.bones.get(f"thumb_{seg}_{side}")
        if pb:
            set_bone_rot_local(pb, rx_deg=rx, ry_deg=0.0, rz_deg=rz)


# ---------------------------------------------------------------------------
# 12-Kid Secondary Motion Safety (Pamela Pigtails + Tere Long Hair + Skirts/Pouch/Bag)
# Guarantees ALL 3 Domeng shared target clips run 100% clip-free on ALL 12 Youngstars!
# ---------------------------------------------------------------------------
def pose_pamela_pigtails(
    arm,
    head_pitch=0.0, head_yaw=0.0,
    sway_x=0.0, bounce=0.0,
    head_roll=0.0, spine_pitch=0.0, pelvis_pitch=0.0,
    sway_y=0.0, wave_phase=0.0, wave_amp=0.0,
):
    if "pigtail_l_root" not in arm.pose.bones or "pigtail_r_root" not in arm.pose.bones:
        return

    bpy.context.view_layer.update()
    pb_sp5 = arm.pose.bones.get("spine_05")
    if pb_sp5 is not None:
        sp5_w = (arm.matrix_world @ pb_sp5.matrix).to_3x3().normalized()
        sp5_rest = (arm.matrix_world @ pb_sp5.bone.matrix_local).to_3x3().normalized()
        torso_delta = sp5_w @ sp5_rest.inverted()
    else:
        torso_delta = arm.matrix_world.to_3x3().normalized()

    torso_back = (torso_delta @ Vector((0.0, 1.0, 0.0))).normalized()
    torso_left = (torso_delta @ Vector((1.0, 0.0, 0.0))).normalized()
    torso_up   = (torso_delta @ Vector((0.0, 0.0, 1.0))).normalized()
    world_down = Vector((0.0, 0.0, -1.0))

    pb_head = arm.pose.bones.get("head")
    if pb_head is not None:
        hd_w = (arm.matrix_world @ pb_head.matrix).to_3x3().normalized()
        hd_rest = (arm.matrix_world @ pb_head.bone.matrix_local).to_3x3().normalized()
        head_delta = hd_w @ hd_rest.inverted()
    else:
        head_delta = torso_delta
    head_back = (head_delta @ Vector((0.0, 1.0, 0.0))).normalized()
    head_left = (head_delta @ Vector((1.0, 0.0, 0.0))).normalized()

    colliders = []
    if pb_head is not None:
        p_hd = arm.matrix_world @ pb_head.head
        colliders.append((p_hd + head_delta @ Vector((0.0, -0.004, 0.082)), 0.090, 0.0))
    for bname, rad, back_off in (
        ("neck_02",  0.056, 0.004), ("neck_01",  0.064, 0.008),
        ("spine_05", 0.090, 0.012), ("spine_04", 0.092, 0.010),
        ("spine_03", 0.086, 0.008), ("spine_02", 0.080, 0.006),
    ):
        pb_c = arm.pose.bones.get(bname)
        if pb_c is not None:
            p_mid = lerp_vec(arm.matrix_world @ pb_c.head, arm.matrix_world @ pb_c.tail, 0.5)
            colliders.append((p_mid + torso_back * back_off, rad, 0.0))

    for side, s_sign in (('l', 1.0), ('r', -1.0)):
        pb_cl = arm.pose.bones.get(f"clavicle_{side}")
        pb_ua = arm.pose.bones.get(f"upperarm_{side}")
        pb_la = arm.pose.bones.get(f"lowerarm_{side}")
        pb_hd = arm.pose.bones.get(f"hand_{side}")
        if pb_cl is not None:
            p_cl = lerp_vec(arm.matrix_world @ pb_cl.head, arm.matrix_world @ pb_cl.tail, 0.65)
            colliders.append((p_cl + torso_back * 0.010, 0.066, s_sign))
        if pb_ua is not None and pb_la is not None:
            p_u0 = arm.matrix_world @ pb_ua.head
            p_u1 = arm.matrix_world @ pb_la.head
            for frac, rad in ((0.08, 0.068), (0.40, 0.058), (0.76, 0.050)):
                colliders.append((lerp_vec(p_u0, p_u1, frac), rad, s_sign))
        if pb_la is not None and pb_hd is not None:
            p_l0 = arm.matrix_world @ pb_la.head
            p_l1 = arm.matrix_world @ pb_hd.head
            for frac, rad in ((0.35, 0.046), (0.75, 0.042)):
                colliders.append((lerp_vec(p_l0, p_l1, frac), rad, s_sign))

    sp5_pos = arm.matrix_world @ arm.pose.bones["spine_05"].head
    sp2_pos = arm.matrix_world @ arm.pose.bones["spine_02"].head
    fwd_bow = max(0.0, -(pelvis_pitch + spine_pitch))
    look_up = max(0.0, head_pitch)
    look_dn = max(0.0, -head_pitch)
    b_clamped = clamp(bounce, -0.8, 1.2)

    seg_specs = (
        ("01", 0.54, 0.44, 0.64, 0.24, 0.24, 0.22, 34.0),
        ("02", 0.16, 0.26, 0.80, 0.54, 0.20, 0.16, 34.0),
        ("03", 0.04, 0.16, 0.90, 0.86, 0.18, 0.10, 36.0),
        ("04", 0.00, 0.14, 0.95, 1.16, 0.16, 0.08, 38.0),
    )

    for side, s_sign, phase_off in (('l', 1.0, 0.0), ('r', -1.0, 0.65)):
        pb_root = arm.pose.bones[f"pigtail_{side}_root"]
        root_lift_deg = clamp(b_clamped * 7.5 + fwd_bow * 0.10 + look_dn * 0.10, -7.0, 12.0)
        root_back_deg = clamp(3.0 + look_up * 0.16 + sway_y * 6.0, -5.0, 11.0)
        q_rt = Quaternion(head_back, deg(-s_sign * root_lift_deg)) @ Quaternion(torso_left, deg(root_back_deg))
        apply_bone_world_delta_rot(arm, pb_root, q_rt)
        bpy.context.view_layer.update()

        yaw_fwd_side = max(0.0, -s_sign * head_yaw) / 45.0
        for seg_idx, (seg, out_base, back_base, grav_w, sw_w, b_out, b_up, max_seg_deg) in enumerate(seg_specs):
            pb = arm.pose.bones.get(f"pigtail_{side}_{seg}")
            if pb is None:
                continue
            parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
            rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
            cur_w = (parent_w @ rest_local).normalized()
            nat_dir = cur_w.col[1].normalized()

            p_head = arm.matrix_world @ pb.head
            seg_len = max(0.035, (pb.bone.tail_local - pb.bone.head_local).length)
            ripple = wave_amp * math.sin(wave_phase - seg_idx * 0.78 + phase_off)
            grav_dir = (world_down * grav_w + (-torso_up) * (1.0 - grav_w)).normalized()
            out_dir = (torso_left * 0.65 + head_left * 0.35).normalized()

            back_boost = back_base + 0.005 * fwd_bow + 0.004 * look_up + 0.004 * look_dn + 0.28 * yaw_fwd_side + sway_y * sw_w * 0.42 + ripple * 0.10
            out_boost = s_sign * (out_base + b_clamped * b_out + 0.14 * yaw_fwd_side + 0.0022 * fwd_bow) + sway_x * sw_w * 0.44 + ripple * 0.12
            up_boost = b_clamped * b_up + max(0.0, sway_y) * sw_w * 0.14
            want_dir = (grav_dir + torso_back * back_boost + out_dir * out_boost + torso_up * up_boost).normalized()

            for _ in range(4):
                p_mid  = p_head + want_dir * (seg_len * 0.55)
                p_tail = p_head + want_dir * seg_len
                push = Vector((0.0, 0.0, 0.0))
                if seg_idx >= 1:
                    t_sp = clamp((sp5_pos.z + 0.08 - p_tail.z) / 0.24, 0.0, 1.0)
                    sp_ref = lerp_vec(sp5_pos, sp2_pos, t_sp)
                    rel_sp = p_tail - sp_ref
                    back_depth = rel_sp.dot(torso_back)
                    lat_dist = abs(rel_sp.dot(torso_left))
                    min_back = 0.072 if lat_dist > 0.135 else 0.106
                    if back_depth < min_back:
                        deficit = min_back - back_depth
                        push += (torso_back * 0.85 + torso_left * (s_sign * 0.35)).normalized() * (deficit * 14.0)
                for sp_c, sp_r, sp_side in colliders:
                    for pt in (p_mid, p_tail):
                        diff = pt - sp_c
                        dist = diff.length
                        if dist < sp_r and dist > 1e-5:
                            pen = (sp_r - dist) / sp_r
                            esc = (diff.normalized() * 0.45 + torso_back * 0.65 + torso_left * (s_sign * 0.42)).normalized()
                            push += esc * (pen * 1.95)
                if push.length > 1e-4:
                    want_dir = (want_dir + push).normalized()
                else:
                    break

            q_delta = nat_dir.rotation_difference(want_dir)
            ang = q_delta.angle
            max_rad = deg(max_seg_deg)
            if ang > max_rad and ang > 1e-5:
                q_delta = Quaternion(q_delta.axis, max_rad)
            apply_bone_world_delta_rot(arm, pb, q_delta)
            bpy.context.view_layer.update()


def pose_tere_hair(
    arm,
    head_pitch=0.0, head_yaw=0.0,
    sway_x=0.0, sway_y=0.0,
    head_roll=0.0, spine_pitch=0.0, pelvis_pitch=0.0,
    wave_phase=0.0, wave_amp=0.0,
):
    pb_root = arm.pose.bones.get("hair_root")
    if pb_root is None:
        return

    bpy.context.view_layer.update()
    pb_sp5 = arm.pose.bones.get("spine_05")
    if pb_sp5 is not None:
        sp5_w = (arm.matrix_world @ pb_sp5.matrix).to_3x3().normalized()
        sp5_rest = (arm.matrix_world @ pb_sp5.bone.matrix_local).to_3x3().normalized()
        torso_delta = sp5_w @ sp5_rest.inverted()
    else:
        torso_delta = arm.matrix_world.to_3x3().normalized()

    torso_back = (torso_delta @ Vector((0.0, 1.0, 0.0))).normalized()
    torso_left = (torso_delta @ Vector((1.0, 0.0, 0.0))).normalized()
    torso_up   = (torso_delta @ Vector((0.0, 0.0, 1.0))).normalized()
    world_down = Vector((0.0, 0.0, -1.0))

    root_yaw_c  = clamp(-head_yaw * 0.74, -32.0, 32.0)
    root_roll_c = clamp(-head_roll * 0.48, -14.0, 14.0)
    fwd_bow = max(0.0, -(pelvis_pitch + spine_pitch))
    look_up = max(0.0, head_pitch)
    look_dn = max(0.0, -head_pitch)
    root_back_deg = clamp(
        8.5 + look_up * 0.52 + fwd_bow * 0.28 - look_dn * 0.14 + abs(head_yaw) * 0.18 + sway_y * 9.0,
        5.5, 30.0
    )
    q_root = (
        Quaternion(torso_up, deg(root_yaw_c))
        @ Quaternion(torso_back, deg(root_roll_c))
        @ Quaternion(torso_left, deg(root_back_deg))
    )
    apply_bone_world_delta_rot(arm, pb_root, q_root)
    bpy.context.view_layer.update()

    colliders = []
    for bname, rad, back_off in (
        ("neck_01",  0.070, 0.008), ("spine_05", 0.090, 0.012),
        ("spine_04", 0.092, 0.012), ("spine_03", 0.088, 0.008),
        ("spine_02", 0.082, 0.006), ("spine_01", 0.078, 0.004),
    ):
        pb_c = arm.pose.bones.get(bname)
        if pb_c is not None:
            p_mid = lerp_vec(arm.matrix_world @ pb_c.head, arm.matrix_world @ pb_c.tail, 0.5)
            colliders.append((p_mid + torso_back * back_off, rad, 0.0))

    for side, s_sign in (('l', 1.0), ('r', -1.0)):
        pb_ua = arm.pose.bones.get(f"upperarm_{side}")
        pb_la = arm.pose.bones.get(f"lowerarm_{side}")
        pb_cl = arm.pose.bones.get(f"clavicle_{side}")
        if pb_cl is not None:
            p_cl = lerp_vec(arm.matrix_world @ pb_cl.head, arm.matrix_world @ pb_cl.tail, 0.65)
            colliders.append((p_cl + torso_back * 0.010, 0.068, s_sign))
        if pb_ua is not None and pb_la is not None:
            p_u0 = arm.matrix_world @ pb_ua.head
            p_u1 = arm.matrix_world @ pb_la.head
            for frac, rad in ((0.05, 0.070), (0.35, 0.062), (0.70, 0.052)):
                colliders.append((lerp_vec(p_u0, p_u1, frac), rad, s_sign))

    sp5_pos = arm.matrix_world @ arm.pose.bones["spine_05"].head
    sp2_pos = arm.matrix_world @ arm.pose.bones["spine_02"].head

    seg_specs = (
        ("01", 0.28, 1.00, 0.70, 1.00, 34.0),
        ("02", 0.54, 0.64, 0.80, 0.90, 34.0),
        ("03", 0.82, 0.30, 0.90, 0.72, 34.0),
        ("04", 1.08, 0.12, 0.96, 0.58, 36.0),
    )

    for c_idx, (cname, side_bias, outer_back_pad) in enumerate(TERE_HAIR_CHAINS):
        phase_off = c_idx * 0.55
        yaw_fwd_side = max(0.0, -side_bias * head_yaw) / 45.0
        base_back = 0.22 + outer_back_pad * 0.85 + 0.003 * fwd_bow + 0.002 * look_up + 0.32 * yaw_fwd_side
        outer_fan = side_bias * (0.05 + 0.0012 * max(0.0, abs(head_yaw)))

        for seg_idx, (seg, sw_w, back_decay, grav_w, mb_scale, max_seg_deg) in enumerate(seg_specs):
            pb = arm.pose.bones.get(f"{cname}_{seg}")
            if pb is None:
                continue
            parent_w = (arm.matrix_world @ pb.parent.matrix).to_3x3().normalized()
            rest_local = pb.parent.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
            cur_w = (parent_w @ rest_local).normalized()
            nat_dir = cur_w.col[1].normalized()

            p_head = arm.matrix_world @ pb.head
            seg_len = max(0.04, (pb.bone.tail_local - pb.bone.head_local).length)
            ripple = wave_amp * math.sin(wave_phase - seg_idx * 0.72 + phase_off)
            grav_dir = (world_down * grav_w + (-torso_up) * (1.0 - grav_w)).normalized()
            want_dir = (
                grav_dir
                + torso_back * (base_back * back_decay + sway_y * sw_w * 0.44 + ripple * 0.11)
                + torso_left * (sway_x * sw_w * 0.38 + outer_fan * (0.60 - 0.14 * seg_idx) + ripple * 0.09)
            ).normalized()

            for _ in range(4):
                p_mid  = p_head + want_dir * (seg_len * 0.55)
                p_tail = p_head + want_dir * seg_len
                push = Vector((0.0, 0.0, 0.0))

                spine_ref = lerp_vec(sp5_pos, sp2_pos, clamp((0.76 - p_tail.z) / 0.24, 0.0, 1.0))
                back_depth = (p_tail - spine_ref).dot(torso_back)
                min_back = (lerp(0.118, 0.110, abs(side_bias)) + 0.022 * yaw_fwd_side) * mb_scale
                if back_depth < min_back:
                    deficit = min_back - back_depth
                    push += torso_back * (deficit * 16.0)

                for sp_c, sp_r, sp_side in colliders:
                    for pt in (p_mid, p_tail):
                        diff = pt - sp_c
                        dist = diff.length
                        if dist < sp_r and dist > 1e-5:
                            pen = (sp_r - dist) / sp_r
                            esc = (diff.normalized() * 0.35 + torso_back * 0.90).normalized()
                            push += esc * (pen * 1.80)

                if push.length > 1e-4:
                    want_dir = (want_dir + push).normalized()
                else:
                    break

            q_delta = nat_dir.rotation_difference(want_dir)
            ang = q_delta.angle
            max_rad = deg(max_seg_deg)
            if ang > max_rad and ang > 1e-5:
                q_delta = Quaternion(q_delta.axis, max_rad)
            apply_bone_world_delta_rot(arm, pb, q_delta)
            bpy.context.view_layer.update()


def pose_pouch_and_skirt(
    arm,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    pouch_out_deg=4.0, pouch_back_deg=0.0,
    skirt_billow=6.5, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
):
    pb_root = arm.pose.bones.get("skirt_root")
    fr_flare_deg = 0.0
    if pb_root is not None:
        has_03 = arm.pose.bones.get("skirt_f_03") is not None
        has_04 = arm.pose.bones.get("skirt_f_04") is not None
        yaw_q = Quaternion(Vector((0.0, 0.0, 1.0)), deg(pelvis_yaw))
        fwd_w = (yaw_q @ Vector((0.0, -1.0, 0.0))).normalized()
        up_z = Vector((0.0, 0.0, 1.0))

        thigh_fwd_ang = {'l': 0.0, 'r': 0.0}
        thigh_back_ang = {'l': 0.0, 'r': 0.0}
        for side in ('l', 'r'):
            pb_th = arm.pose.bones.get(f"thigh_{side}")
            pb_cf = arm.pose.bones.get(f"calf_{side}")
            if pb_th and pb_cf:
                tv = (arm.matrix_world @ pb_cf.head) - (arm.matrix_world @ pb_th.head)
                fwd_proj = tv.dot(fwd_w)
                down_proj = max(0.025, -tv.z)
                ang = math.degrees(math.atan2(fwd_proj, down_proj))
                thigh_fwd_ang[side] = max(0.0, ang)
                thigh_back_ang[side] = max(0.0, -ang)

        max_fwd_thigh = max(thigh_fwd_ang['l'], thigh_fwd_ang['r'])
        pel_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
        pel_rest_z = arm.data.bones["pelvis"].head_local.z
        crouch_drop = max(0.0, pel_rest_z - pel_w.z)
        seat_start_z = 0.42 if has_04 else 0.30
        seated_w = clamp((seat_start_z - pel_w.z) / 0.14, 0.0, 1.0)

        root_lift_deg = clamp((max_fwd_thigh - 10.0) * (0.52 if not has_03 else 0.48) * (1.0 - seated_w), 0.0, 24.0)
        asym_fwd = thigh_fwd_ang['l'] - thigh_fwd_ang['r']
        root_roll_help = clamp(asym_fwd * (0.14 if not has_03 else 0.12), -6.5, 6.5)

        if pelvis_pitch > 0.0 and seated_w > 0.05:
            root_pitch_x = clamp(pelvis_pitch * lerp(0.85, 1.05, seated_w) - root_lift_deg, -34.0, 32.0)
        else:
            grav_follow = 0.85 if max_fwd_thigh < 18.0 else lerp(0.85, 0.25, clamp((max_fwd_thigh - 18.0) / 28.0, 0.0, 1.0))
            root_pitch_x = clamp(pelvis_pitch * grav_follow - root_lift_deg, -34.0, 16.0)
        root_roll_y = clamp(-pelvis_roll * (0.45 if has_03 else 0.68) + root_roll_help, -13.0, 13.0)
        q_grav = Quaternion(Vector((1.0, 0.0, 0.0)), deg(root_pitch_x)) @ Quaternion(Vector((0.0, 1.0, 0.0)), deg(root_roll_y))
        apply_bone_world_delta_rot(arm, pb_root, q_grav)
        bpy.context.view_layer.update()

        crouch_front_extra = clamp(crouch_drop * (115.0 if has_03 else 132.0), 0.0, 22.0)
        r_pad = 0.010 if has_03 else 0.016
        thigh_spheres = []
        for side in ('l', 'r'):
            pb_th = arm.pose.bones.get(f"thigh_{side}")
            pb_cf = arm.pose.bones.get(f"calf_{side}")
            if pb_th and pb_cf:
                p_th = arm.matrix_world @ pb_th.head
                p_cf = arm.matrix_world @ pb_cf.head
                for frac, rad_p in (
                    (0.16, 0.068 + r_pad), (0.32, 0.075 + r_pad),
                    (0.52, 0.080 + r_pad), (0.75, 0.080 + r_pad),
                    (0.96, 0.074 + r_pad * 0.7),
                ):
                    thigh_spheres.append((lerp_vec(p_th, p_cf, frac), rad_p))

        wind_v = Vector((skirt_wind_xy[0], skirt_wind_xy[1], 0.0))
        wind_mag = wind_v.length
        wind_ax = wind_v.cross(up_z).normalized() if wind_mag > 1e-4 else Vector((1.0, 0.0, 0.0))

        chain_flares = []
        chain_push_dirs = []
        for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
            rad_w = (yaw_q @ rad_rest).normalized()
            theta = idx * (2.0 * math.pi / 8.0)
            ripple = skirt_wave_amp * math.sin(skirt_wave_phase + theta)

            pb1 = arm.pose.bones.get(f"skirt_{cname}_01")
            pb_end = (arm.pose.bones.get(f"skirt_{cname}_04") or arm.pose.bones.get(f"skirt_{cname}_03")
                      or arm.pose.bones.get(f"skirt_{cname}_02") or pb1)
            if pb1 is None or pb_end is None:
                chain_flares.append(clamp(skirt_billow + ripple, 2.0, 56.0))
                chain_push_dirs.append(rad_w.copy())
                continue
            p1_head = arm.matrix_world @ pb1.head
            p_check_pts = [arm.matrix_world @ pb_end.tail]
            if not has_03:
                p_check_pts.append(arm.matrix_world @ pb1.tail)

            push_dir = rad_w.copy()
            if cname == "fl":
                fwd_bias_dir = (yaw_q @ Vector((0.36, -0.933, 0.0))).normalized()
            elif cname == "fr":
                fwd_bias_dir = (yaw_q @ Vector((-0.36, -0.933, 0.0))).normalized()
            elif not has_03 and cname == "l" and thigh_fwd_ang['l'] > 12.0:
                fwd_bias_dir = (yaw_q @ Vector((0.86, -0.51, 0.0))).normalized()
            elif not has_03 and cname == "r" and thigh_fwd_ang['r'] > 12.0:
                fwd_bias_dir = (yaw_q @ Vector((-0.86, -0.51, 0.0))).normalized()
            else:
                fwd_bias_dir = rad_w

            nat_ang = 90.0
            for p_chk in p_check_pts:
                nv = p_chk - p1_head
                nr = max(0.0, nv.x * fwd_bias_dir.x + nv.y * fwd_bias_dir.y)
                ndz = max(0.035, -nv.z)
                nat_ang = min(nat_ang, math.degrees(math.atan2(nr, ndz)))

            leg_extra = 0.0
            for sp_c, sp_r in thigh_spheres:
                rel = sp_c - p1_head
                dz = -rel.z
                if dz < 0.004 or dz > 0.30:
                    continue
                dz_eff = max(0.038, dz)
                along = rel.x * fwd_bias_dir.x + rel.y * fwd_bias_dir.y
                perp_v = Vector((rel.x - along * fwd_bias_dir.x, rel.y - along * fwd_bias_dir.y, 0.0))
                perp_d = perp_v.length
                if perp_d < sp_r + 0.105:
                    sector_w = clamp(1.0 - max(0.0, perp_d - sp_r * 0.58) / 0.120, 0.0, 1.0)
                    req_rad = along + sp_r * (1.12 + 0.12 * sector_w)
                    if req_rad > 0.0:
                        req_ang = math.degrees(math.atan2(req_rad, dz_eff))
                        need = max(0.0, (req_ang - nat_ang) * sector_w)
                        leg_extra = max(leg_extra, need)

            if leg_extra > 1.0 and (cname in ("fl", "fr") or (not has_03 and cname in ("l", "r"))):
                blend_w = clamp(leg_extra / 14.0, 0.0, 0.88)
                push_dir = lerp_vec(rad_w, fwd_bias_dir, blend_w).normalized()

            direct_front_clear = 0.0
            if not has_03:
                if cname in ("f", "fl"):
                    direct_front_clear = max(0.0, thigh_fwd_ang['l'] * 0.88 - root_lift_deg * 0.78)
                if cname in ("f", "fr"):
                    direct_front_clear = max(direct_front_clear, max(0.0, thigh_fwd_ang['r'] * 0.88 - root_lift_deg * 0.78))
                if cname == "l":
                    direct_front_clear = max(0.0, thigh_fwd_ang['l'] * 0.70 - root_lift_deg * 0.50)
                if cname == "r":
                    direct_front_clear = max(0.0, thigh_fwd_ang['r'] * 0.70 - root_lift_deg * 0.50)
                if cname in ("b", "br"):
                    direct_front_clear = max(0.0, thigh_back_ang['r'] * 0.84)
                if cname in ("b", "bl"):
                    direct_front_clear = max(direct_front_clear, max(0.0, thigh_back_ang['l'] * 0.84))
            else:
                if cname in ("f", "fr"):
                    direct_front_clear = max(0.0, thigh_fwd_ang['r'] * 0.92 - root_lift_deg * 0.55)
                elif cname == "fl":
                    direct_front_clear = max(0.0, thigh_fwd_ang['l'] * 0.92 - root_lift_deg * 0.55)
                elif cname == "r":
                    direct_front_clear = max(0.0, thigh_fwd_ang['r'] * 0.68 - root_lift_deg * 0.35)
                elif cname == "l":
                    direct_front_clear = max(0.0, thigh_fwd_ang['l'] * 0.68 - root_lift_deg * 0.35)
                if seated_w > 0.05:
                    if cname in ("f", "fl", "fr"):
                        direct_front_clear = max(direct_front_clear, seated_w * (96.0 if has_04 else 82.0))
                    elif cname in ("l", "r"):
                        direct_front_clear = max(direct_front_clear, seated_w * (96.0 if has_04 else 72.0))
                    else:
                        direct_front_clear = max(direct_front_clear, seated_w * (102.0 if has_04 else 72.0))

            front_bias = crouch_front_extra if cname in ("f", "fl", "fr") else (crouch_front_extra * 0.42)
            if has_04:
                max_tot = 128.0 if seated_w > 0.15 else 82.0
            elif has_03:
                max_tot = 102.0 if seated_w > 0.15 else 78.0
            else:
                max_tot = 66.0 if seated_w > 0.25 else 62.0
            total_flare = clamp(skirt_billow + ripple + max(leg_extra, front_bias, direct_front_clear), 4.0, max_tot)
            chain_flares.append(total_flare)
            chain_push_dirs.append(push_dir)

        smooth_flares = []
        for i in range(8):
            f_prev = chain_flares[(i - 1) % 8]
            f_curr = chain_flares[i]
            f_next = chain_flares[(i + 1) % 8]
            blended = 0.24 * f_prev + 0.52 * f_curr + 0.24 * f_next
            smooth_flares.append(max(blended, f_curr * 0.97))

        fr_flare_deg = max(smooth_flares[7], smooth_flares[6] * 0.75) + root_lift_deg * 0.55

        for idx, (cname, rad_rest) in enumerate(SKIRT_CHAINS):
            flare_dir = chain_push_dirs[idx]
            flare_ax = flare_dir.cross(up_z).normalized()
            flare_tot = smooth_flares[idx]
            theta = idx * (2.0 * math.pi / 8.0)
            hem_ripple = skirt_wave_amp * 0.65 * math.sin(skirt_wave_phase + theta - 0.9)

            if has_04:
                seg_specs = [
                    ("01", flare_tot * 0.58, skirt_swish_yaw * 0.20, wind_mag * 0.25),
                    ("02", flare_tot * 0.20 + hem_ripple * 0.30, skirt_swish_yaw * 0.30, wind_mag * 0.30),
                    ("03", flare_tot * 0.12 + hem_ripple * 0.40, skirt_swish_yaw * 0.25, wind_mag * 0.25),
                    ("04", flare_tot * 0.10 + hem_ripple * 0.50, skirt_swish_yaw * 0.25, wind_mag * 0.20),
                ]
            elif has_03:
                seg_specs = [
                    ("01", flare_tot * 0.68, skirt_swish_yaw * 0.25, wind_mag * 0.30),
                    ("02", flare_tot * 0.20 + hem_ripple * 0.40, skirt_swish_yaw * 0.40, wind_mag * 0.40),
                    ("03", flare_tot * 0.12 + hem_ripple * 0.60, skirt_swish_yaw * 0.35, wind_mag * 0.30),
                ]
            else:
                seg_specs = [
                    ("01", flare_tot * 0.80, skirt_swish_yaw * 0.35, wind_mag * 0.40),
                    ("02", flare_tot * 0.20 + hem_ripple * 0.55, skirt_swish_yaw * 0.65, wind_mag * 0.60),
                ]

            for seg, f_deg, sw_deg, w_deg in seg_specs:
                pb = arm.pose.bones.get(f"skirt_{cname}_{seg}")
                if pb is None:
                    continue
                use_f = clamp(f_deg, -4.0, 39.0)
                q_fl = Quaternion(flare_ax, deg(use_f))
                q_sw = Quaternion(up_z,     deg(clamp(sw_deg, -14.0, 14.0)))
                q_wd = Quaternion(wind_ax,  deg(clamp(w_deg, -10.0, 10.0))) if wind_mag > 1e-4 else Quaternion((1, 0, 0, 0))
                apply_bone_world_delta_rot(arm, pb, q_sw @ q_wd @ q_fl)
                bpy.context.view_layer.update()

    # Canonical waist ammo pouch (`pouch_swing`)
    pb_pouch = arm.pose.bones.get("pouch_swing")
    if pb_pouch is not None:
        skirt_pouch_clear = max(0.0, (fr_flare_deg - 10.0) * 0.55)
        grav_x = clamp(pelvis_pitch * 0.55 + pouch_back_deg - skirt_pouch_clear * 0.35, -55.0, 22.0)
        out_y  = clamp(-pelvis_roll * 0.40 + pouch_out_deg + skirt_pouch_clear * 0.65, -10.0, 38.0)
        q_pouch = Quaternion(Vector((0.0, 1.0, 0.0)), deg(out_y)) @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(grav_x))
        apply_bone_world_delta_rot(arm, pb_pouch, q_pouch)

    # Optional hip bag (C05_Oriang portability)
    pb_b1 = arm.pose.bones.get("bag_01")
    pb_b2 = arm.pose.bones.get("bag_02")
    if pb_b1 is not None:
        q_b1 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(pouch_out_deg, -14.0, 30.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pouch_back_deg, -20.0, 14.0)))
        apply_bone_world_delta_rot(arm, pb_b1, q_b1)
    if pb_b2 is not None:
        bpy.context.view_layer.update()
        q_b2 = Quaternion(Vector((0.0, 1.0, 0.0)), deg(clamp(pouch_out_deg * 0.45, -8.0, 18.0))) @ \
               Quaternion(Vector((1.0, 0.0, 0.0)), deg(clamp(pouch_back_deg * 0.45, -8.0, 8.0)))
        apply_bone_world_delta_rot(arm, pb_b2, q_b2)


def set_bezier_handles(action):
    if action is None:
        return
    fcurves = []
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for bag in strip.channelbags:
                        fcurves.extend(bag.fcurves)
    elif hasattr(action, "fcurves"):
        fcurves = list(action.fcurves)
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'
            kp.handle_left_type = 'AUTO_CLAMPED'
            kp.handle_right_type = 'AUTO_CLAMPED'


def strip_scale_fcurves(action):
    if action is None:
        return 0
    removed = 0
    if hasattr(action, "layers"):
        for layer in action.layers:
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    for fc in list(bag.fcurves):
                        if fc.data_path.endswith(".scale"):
                            bag.fcurves.remove(fc)
                            removed += 1
    elif hasattr(action, "fcurves"):
        for fc in list(action.fcurves):
            if fc.data_path.endswith(".scale"):
                action.fcurves.remove(fc)
                removed += 1
    return removed


zero_scale_fcurves = strip_scale_fcurves


def apply_kid_pose(
    arm, mesh,
    pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=0.0,
    air_lift_z=0.0,
    pelvis_pitch=0.0, pelvis_roll=0.0, pelvis_yaw=0.0,
    spine_pitch=0.0, spine_roll=0.0, spine_yaw=0.0,
    head_pitch=0.0, head_roll=0.0, head_yaw=0.0,
    clav_lift_l=0.0, clav_lift_r=0.0,
    clav_fwd_l=0.0, clav_fwd_r=0.0,
    foot_l_xy=( 0.145, -0.062), foot_r_xy=(-0.145,  0.056),
    foot_l_z=0.0, foot_r_z=0.0,
    foot_l_pitch=0.0, foot_r_pitch=0.0,
    foot_l_yaw=0.0, foot_r_yaw=0.0,
    ball_l_flat=False, ball_r_flat=False,
    knee_l_bias=Vector(( 0.20, -0.38, -0.06)),
    knee_r_bias=Vector((-0.20, -0.38, -0.06)),
    hand_l_tgt=Vector(( 0.22, -0.11, 0.54)),
    hand_r_tgt=Vector((-0.22, -0.11, 0.54)),
    hand_l_head_off=None,
    hand_r_head_off=None,
    elbow_l_off=Vector(( 0.26,  0.18, -0.12)),
    elbow_r_off=Vector((-0.26,  0.18, -0.12)),
    hand_aim_l=Vector(( 0.14, -0.70, -0.68)),
    hand_aim_r=Vector((-0.14, -0.70, -0.68)),
    palm_l=None, palm_r=None,
    hand_curl_l=0.35, hand_curl_r=0.35,
    hand_spread_l=0.30, hand_spread_r=0.30,
    grip_l='default', grip_r='default',
    blink_l=0.0, blink_r=0.0,
    pouch_out_deg=5.0, pouch_back_deg=0.0,
    skirt_billow=7.0, skirt_swish_yaw=0.0,
    skirt_wave_phase=0.0, skirt_wave_amp=0.0,
    skirt_wind_xy=(0.0, 0.0),
    pigtail_sway_x=0.0, pigtail_bounce=0.0, pigtail_sway_y=0.0,
    pigtail_wave_phase=0.0, pigtail_wave_amp=0.0,
    hair_sway_x=0.0, hair_sway_y=0.0,
    hair_wave_phase=0.0, hair_wave_amp=0.0,
    proportional=False,
):
    """Rest-origin-normalized, rest-roll-agnostic pose applier for ALL 12 KALYEAH Youngstars!"""
    clear_pose(arm)
    bones = arm.data.bones
    base_y = bones["pelvis"].head_local.y
    pel_rest_z = bones["pelvis"].head_local.z
    sh_rest_z  = bones["upperarm_l"].head_local.z
    foot_rest_z = bones["foot_l"].head_local.z

    eff_pelvis_dy = pelvis_dy
    eff_pelvis_dz = pelvis_dz
    eff_foot_l_z = foot_l_z
    eff_foot_r_z = foot_r_z
    eff_fl_xy = foot_l_xy
    eff_fr_xy = foot_r_xy
    hand_z_shift = 0.0
    hand_xy_scale = 1.0

    if proportional:
        usable_lg = max(0.25, pel_rest_z - foot_rest_z)
        leg_ratio = usable_lg / REF_USABLE_LG
        eff_pelvis_dz = pelvis_dz * leg_ratio
        eff_foot_l_z = foot_l_z * leg_ratio
        eff_foot_r_z = foot_r_z * leg_ratio
        stride_scale = lerp(1.0, leg_ratio, 0.78)
        eff_pelvis_dy = pelvis_dy * stride_scale
        eff_fl_xy = (foot_l_xy[0], foot_l_xy[1] * stride_scale)
        eff_fr_xy = (foot_r_xy[0], foot_r_xy[1] * stride_scale)
        hand_z_shift = (sh_rest_z - REF_SH_Z) + (eff_pelvis_dz - pelvis_dz)
        actual_arm = (bones["lowerarm_l"].head_local - bones["upperarm_l"].head_local).length + \
                     (bones["hand_l"].head_local - bones["lowerarm_l"].head_local).length
        hand_xy_scale = clamp(actual_arm / REF_ARM_LEN, 0.88, 1.12)

    tot_pelvis_dz = eff_pelvis_dz + air_lift_z
    tot_foot_l_z  = eff_foot_l_z  + air_lift_z
    tot_foot_r_z  = eff_foot_r_z  + air_lift_z
    tot_hand_z_sh = hand_z_shift  + air_lift_z

    set_bone_world_offset(arm, "pelvis", Vector((pelvis_dx, eff_pelvis_dy, tot_pelvis_dz)))
    set_bone_rot_local(arm.pose.bones["pelvis"], rx_deg=pelvis_roll, ry_deg=pelvis_yaw, rz_deg=pelvis_pitch)
    for sname, w in [("spine_01", 0.16), ("spine_02", 0.18), ("spine_03", 0.22), ("spine_04", 0.22), ("spine_05", 0.22)]:
        set_bone_rot_local(arm.pose.bones[sname], rx_deg=spine_roll * w, ry_deg=spine_yaw * w, rz_deg=spine_pitch * w)
    set_bone_rot_local(arm.pose.bones["neck_01"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.40)
    set_bone_rot_local(arm.pose.bones["neck_02"], rx_deg=head_roll * 0.30, ry_deg=head_yaw * 0.30, rz_deg=head_pitch * 0.30)
    set_bone_rot_local(arm.pose.bones["head"],    rx_deg=head_roll * 0.40, ry_deg=head_yaw * 0.40, rz_deg=head_pitch * 0.30)

    bpy.context.view_layer.update()
    set_clavicle_world_rot(arm, 'l', lift_deg=clav_lift_l, protract_deg=clav_fwd_l)
    set_clavicle_world_rot(arm, 'r', lift_deg=clav_lift_r, protract_deg=clav_fwd_r)
    bpy.context.view_layer.update()

    # Legs + grounded flat soles
    pelvis_w = arm.matrix_world @ arm.pose.bones["pelvis"].head
    fl_tgt = Vector((eff_fl_xy[0], eff_fl_xy[1] + base_y, foot_rest_z + tot_foot_l_z))
    fr_tgt = Vector((eff_fr_xy[0], eff_fr_xy[1] + base_y, foot_rest_z + tot_foot_r_z))
    solve_2bone_ik_auto(arm, "thigh_l", "calf_l", "foot_l", fl_tgt, pelvis_w + knee_l_bias, Vector((0.0, -1.0, 0.0)))
    solve_2bone_ik_auto(arm, "thigh_r", "calf_r", "foot_r", fr_tgt, pelvis_w + knee_r_bias, Vector((0.0, -1.0, 0.0)))

    ground_feet_flat(
        arm, pelvis_yaw=pelvis_yaw,
        foot_l_pitch=foot_l_pitch, foot_r_pitch=foot_r_pitch,
        foot_l_yaw=foot_l_yaw, foot_r_yaw=foot_r_yaw,
        ball_l_flat=ball_l_flat, ball_r_flat=ball_r_flat,
    )

    # Arms & Hands
    bpy.context.view_layer.update()
    sh_l = arm.matrix_world @ arm.pose.bones["upperarm_l"].head
    sh_r = arm.matrix_world @ arm.pose.bones["upperarm_r"].head
    head_pb = arm.pose.bones["head"]
    head_pos_w = arm.matrix_world @ head_pb.head
    head_rot_delta = (arm.matrix_world @ head_pb.matrix).to_3x3().normalized() @ \
                     (arm.matrix_world @ head_pb.bone.matrix_local).to_3x3().normalized().inverted()

    if hand_l_head_off is not None:
        hl = head_pos_w + (head_rot_delta @ hand_l_head_off)
    else:
        hl = Vector((hand_l_tgt.x * hand_xy_scale, hand_l_tgt.y * hand_xy_scale + base_y, hand_l_tgt.z + tot_hand_z_sh))

    if hand_r_head_off is not None:
        hr = head_pos_w + (head_rot_delta @ hand_r_head_off)
    else:
        hr = Vector((hand_r_tgt.x * hand_xy_scale, hand_r_tgt.y * hand_xy_scale + base_y, hand_r_tgt.z + tot_hand_z_sh))

    solve_2bone_ik_auto(
        arm, "upperarm_l", "lowerarm_l", "hand_l", hl, sh_l + elbow_l_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=hand_aim_l.normalized(), palm_dir_w=palm_l, side='l'
    )
    solve_2bone_ik_auto(
        arm, "upperarm_r", "lowerarm_r", "hand_r", hr, sh_r + elbow_r_off, Vector((0.0, 1.0, 0.0)),
        end_aim_w=hand_aim_r.normalized(), palm_dir_w=palm_r, side='r'
    )
    pose_fingers(arm, 'l', curl=hand_curl_l, spread=hand_spread_l, grip_style=grip_l)
    pose_fingers(arm, 'r', curl=hand_curl_r, spread=hand_spread_r, grip_style=grip_r)

    # Secondary waist pouch + skirt drape + Pamela twin pigtails + Tere long hair (active where bones exist!)
    bpy.context.view_layer.update()
    pose_pouch_and_skirt(
        arm,
        pelvis_pitch=pelvis_pitch, pelvis_roll=pelvis_roll, pelvis_yaw=pelvis_yaw,
        pouch_out_deg=pouch_out_deg, pouch_back_deg=pouch_back_deg,
        skirt_billow=skirt_billow, skirt_swish_yaw=skirt_swish_yaw,
        skirt_wave_phase=skirt_wave_phase, skirt_wave_amp=skirt_wave_amp,
        skirt_wind_xy=skirt_wind_xy,
    )
    pose_pamela_pigtails(
        arm,
        head_pitch=head_pitch, head_yaw=head_yaw,
        sway_x=pigtail_sway_x if (pigtail_sway_x != 0.0 or hair_sway_x == 0.0) else hair_sway_x,
        bounce=pigtail_bounce,
        head_roll=head_roll, spine_pitch=spine_pitch, pelvis_pitch=pelvis_pitch,
        sway_y=pigtail_sway_y if (pigtail_sway_y != 0.0 or hair_sway_y == 0.0) else hair_sway_y,
        wave_phase=pigtail_wave_phase if pigtail_wave_phase != 0.0 else hair_wave_phase,
        wave_amp=pigtail_wave_amp if pigtail_wave_amp != 0.0 else hair_wave_amp,
    )
    pose_tere_hair(
        arm,
        head_pitch=head_pitch, head_yaw=head_yaw,
        sway_x=hair_sway_x if hair_sway_x != 0.0 else pigtail_sway_x,
        sway_y=hair_sway_y if hair_sway_y != 0.0 else pigtail_sway_y,
        head_roll=head_roll, spine_pitch=spine_pitch, pelvis_pitch=pelvis_pitch,
        wave_phase=hair_wave_phase if hair_wave_phase != 0.0 else pigtail_wave_phase,
        wave_amp=hair_wave_amp if hair_wave_amp != 0.0 else pigtail_wave_amp,
    )

    if mesh and mesh.data.shape_keys:
        if "eyeBlinkLeft" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkLeft"].value = clamp(blink_l)
        if "eyeBlinkRight" in mesh.data.shape_keys.key_blocks:
            mesh.data.shape_keys.key_blocks["eyeBlinkRight"].value = clamp(blink_r)


def blend_pose_dicts(a, b, t):
    out = {}
    keys = set(a.keys()) | set(b.keys())
    for k in keys:
        va = a.get(k)
        vb = b.get(k)
        if va is None:
            out[k] = vb
        elif vb is None:
            out[k] = va
        elif isinstance(va, bool) or isinstance(vb, bool):
            out[k] = vb if t >= 0.5 else va
        elif isinstance(va, Vector) and isinstance(vb, Vector):
            out[k] = lerp_vec(va, vb, t)
        elif isinstance(va, tuple) and isinstance(vb, tuple):
            out[k] = tuple(lerp(x, y, t) for x, y in zip(va, vb))
        elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            out[k] = lerp(va, vb, t)
        else:
            out[k] = vb if t >= 0.5 else va
    return out


# ---------------------------------------------------------------------------
# BASE READY STANCE
# C12_Domeng measured proportions:
#   height=0.984 m, pelZ=0.4350, footZ=0.0680, shZ=0.6740, shX=±0.122, armL=0.2557, legL=0.3491, baseY=+0.0260
# ---------------------------------------------------------------------------
def eval_domeng_ready(u=0.0):
    """Sturdy, wide-shouldered, jolly gentle-giant ready stance."""
    w = u * 2.0 * math.pi
    b = math.sin(w)
    return dict(
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.032 + 0.006 * b,
        pelvis_pitch=-2.0, pelvis_roll=1.5, pelvis_yaw=-6.0,
        spine_pitch=-2.0, spine_roll=-1.5, spine_yaw=6.0,
        head_pitch=4.0, head_roll=-3.0, head_yaw=2.0,
        clav_lift_l=4.0, clav_lift_r=4.0,
        clav_fwd_l=4.0, clav_fwd_r=4.0,
        foot_l_xy=( 0.145, -0.058), foot_r_xy=(-0.145,  0.054),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.36, -0.06)),
        knee_r_bias=Vector((-0.22, -0.36, -0.06)),
        hand_l_tgt=Vector(( 0.245, -0.105, 0.505 + 0.006 * b)),
        hand_r_tgt=Vector((-0.245, -0.105, 0.505 + 0.006 * b)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.12)),
        elbow_r_off=Vector((-0.28,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.66, -0.74)),
        hand_aim_r=Vector((-0.14, -0.66, -0.74)),
        palm_l=Vector((-0.88, -0.22, -0.24)),
        palm_r=Vector(( 0.88, -0.22, -0.24)),
        hand_curl_l=0.28, hand_curl_r=0.28,
        hand_spread_l=0.34, hand_spread_r=0.34,
        grip_l='jolly_relaxed', grip_r='jolly_relaxed',
        pouch_out_deg=6.0, pouch_back_deg=1.0,
    )


# ===========================================================================
# SKILL 1 — HILAHANG LUBID (Abaca Tug-of-War Hook: Equip 22f, HoldLoop 48f, ThrowPull 36f)
# ===========================================================================
def eval_lubid_hold_loop(u):
    """
    2. AN_C12_Domeng_Lubid_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Sturdy wide tug-of-war stance leaning slightly back:
      - Left hand bracing thick coiled abaca rope low at his left hip
      - Right hand cocked back swinging the heavy braided hook loop eagerly in a continuous rhythmic swing!
      - Grounded wide flat soles & hearty breathing bounce!
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    swirl = 0.5 - 0.5 * c2

    return dict(
        pelvis_dx=-0.010 + 0.014 * s1,
        pelvis_dy=0.014 + 0.006 * c1,
        pelvis_dz=-0.056 + 0.012 * c2,
        pelvis_pitch=6.0 + 2.0 * swirl,           # sturdy anchored lean slightly back!
        pelvis_roll=3.0 * s1,
        pelvis_yaw=-20.0 + 6.0 * s1,
        spine_pitch=4.5 + 1.5 * swirl,
        spine_roll=-3.5 * s1,
        spine_yaw=10.0 - 4.0 * s1,
        head_pitch=-6.0 - 2.0 * swirl,            # confident eager gaze downrange!
        head_roll=-5.0 - 2.5 * s1,
        head_yaw=12.0 - 2.0 * s1,
        clav_lift_l=5.0 + 2.0 * swirl,
        clav_lift_r=14.0 + 4.5 * s2,
        clav_fwd_l=14.0,
        clav_fwd_r=-12.0 + 6.0 * c2,
        foot_l_xy=( 0.160, -0.095),
        foot_r_xy=(-0.162,  0.090),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.24, -0.38, -0.05)),
        knee_r_bias=Vector((-0.24, -0.35, -0.06)),
        # Left hand bracing coiled abaca rope low at left hip!
        hand_l_tgt=Vector(( 0.195 + 0.010 * s1, -0.175 - 0.008 * c1, 0.495 + 0.010 * c2)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.12)),
        hand_aim_l=Vector((-0.18, -0.84, -0.50)),
        palm_l=Vector((-0.82, -0.26,  0.50)),
        hand_curl_l=0.86, hand_spread_l=0.08, grip_l='rope_grip',
        # Right hand cocked back swinging the heavy braided hook loop eagerly!
        hand_r_tgt=Vector((-0.258 + 0.024 * s2,  0.018 - 0.036 * c2, 0.625 + 0.032 * s2)),
        elbow_r_off=Vector((-0.28,  0.22, -0.10)),
        hand_aim_r=Vector((-0.46, -0.78,  0.42 + 0.14 * s2)),
        palm_r=Vector(( 0.78, -0.46,  0.40)),
        hand_curl_r=0.90, hand_spread_r=0.06, grip_r='rope_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=8.0 + 2.0 * swirl, pouch_back_deg=2.0,
    )


def eval_lubid_equip(u):
    """
    1. AN_C12_Domeng_Lubid_Equip (1..22, non-loop):
      f1..f12  : Slings his thick coiled abaca rope forward into his sturdy left hand!
      f13..f22 : Gives the knotted hook end a confident circular twirl in his right hand into HoldLoop(0.0)!
    """
    ready = eval_domeng_ready(0.0)
    hold0 = eval_lubid_hold_loop(0.0)

    # f9..f12: Catching & bracing thick coiled abaca rope cleanly in left hand!
    sling_catch = dict(
        pelvis_dx=0.012, pelvis_dy=-0.008, pelvis_dz=-0.064,
        pelvis_pitch=-4.0, pelvis_roll=-4.0, pelvis_yaw=10.0,
        spine_pitch=-4.0, spine_roll=4.0, spine_yaw=8.0,
        head_pitch=-8.0, head_roll=5.0, head_yaw=-10.0,
        clav_lift_l=10.0, clav_lift_r=12.0, clav_fwd_l=20.0, clav_fwd_r=10.0,
        foot_l_xy=( 0.155, -0.080), foot_r_xy=(-0.155,  0.075),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=15.0, foot_r_yaw=-20.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.24, -0.37, -0.05)),
        knee_r_bias=Vector((-0.24, -0.36, -0.05)),
        hand_l_tgt=Vector(( 0.165, -0.220, 0.545)),
        elbow_l_off=Vector(( 0.28,  0.12, -0.14)),
        hand_aim_l=Vector((-0.22, -0.92,  0.32)),
        palm_l=Vector((-0.78, -0.18,  0.60)),
        hand_curl_l=0.86, hand_spread_l=0.08, grip_l='rope_grip',
        hand_r_tgt=Vector((-0.235, -0.145, 0.590)),
        elbow_r_off=Vector((-0.28,  0.16, -0.12)),
        hand_aim_r=Vector((-0.34, -0.86,  0.38)),
        palm_r=Vector(( 0.84, -0.34,  0.42)),
        hand_curl_r=0.90, hand_spread_r=0.06, grip_r='rope_grip',
        pouch_out_deg=8.0, pouch_back_deg=0.0,
    )

    if u < 0.52:
        # f1..f12: Slings heavy rope coil forward into left hand!
        s = smoothstep(u / 0.52)
        res = blend_pose_dicts(ready, sling_catch, s)
        # Broad circular sling arc on left hand!
        arc = math.sin(s * math.pi)
        res["hand_l_tgt"] = res["hand_l_tgt"] + Vector((0.055 * arc, 0.040 * arc, 0.075 * arc))
        res["grip_l"] = 'rope_grip' if s > 0.40 else 'jolly_relaxed'
        res["grip_r"] = 'rope_grip' if s > 0.35 else 'jolly_relaxed'
        return res
    else:
        # f13..f22: Confident knotted-hook overhead/side twirl in right hand settling into HoldLoop!
        s = (u - 0.52) / 0.48
        res = blend_pose_dicts(sling_catch, hold0, smoothstep(s))
        tw = s * 2.0 * math.pi
        amp = math.sin(s * math.pi)
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((
            -0.055 * amp * math.sin(tw),
            -0.070 * amp * math.cos(tw),
             0.115 * amp * (0.5 - 0.5 * math.cos(tw)) + 0.055 * amp,
        ))
        res["clav_lift_r"] = res["clav_lift_r"] + 14.0 * amp
        res["head_roll"] = lerp(5.0, -5.0, smoothstep(s)) - 5.0 * amp
        return res


def eval_lubid_throw_pull(u):
    """
    3. AN_C12_Domeng_Lubid_ThrowPull (1..36, non-loop):
      f1..f11  : Big hearty forward lasso-hook throw!
      f12..f26 : Plants BOTH heels wide & drops hips low into unmistakable TWO-HANDED HILAHANG LUBID
                 TUG-OF-WAR HEAVE (leaning dramatically backward yanking hand-over-hand pulling opponent straight in!)
                 (QA PANEL 1 at f18 -> u = 17/35 = 0.4857 -> MAXIMUM tug-of-war heave silhouette!)
      f27..f36 : Proud grin & hearty grounded recovery!
    """
    hold0 = eval_lubid_hold_loop(0.0)
    ready = eval_domeng_ready(0.0)

    # f5..f6 (u~0.14): Big hearty wind-up coiling right shoulder far back!
    wind_up = dict(hold0)
    wind_up["pelvis_dx"] = -0.025
    wind_up["pelvis_dy"] = 0.026
    wind_up["pelvis_dz"] = -0.082
    wind_up["pelvis_pitch"] = 10.0
    wind_up["pelvis_yaw"] = -34.0
    wind_up["spine_yaw"] = -18.0
    wind_up["head_yaw"] = 44.0
    wind_up["clav_lift_r"] = 22.0
    wind_up["clav_fwd_r"] = -20.0
    wind_up["hand_r_tgt"] = Vector((-0.268,  0.088, 0.725))
    wind_up["hand_aim_r"] = Vector((-0.55,  0.22,  0.80))

    # f10..f11 (u~0.29): Big hearty forward lasso-hook throw!
    lasso_throw = dict(
        pelvis_dx=0.022, pelvis_dy=-0.056, pelvis_dz=-0.072,
        pelvis_pitch=-16.0, pelvis_roll=-6.0, pelvis_yaw=28.0,
        spine_pitch=-14.0, spine_roll=6.0, spine_yaw=24.0,
        head_pitch=20.0, head_roll=-8.0, head_yaw=-42.0,
        clav_lift_l=10.0, clav_lift_r=22.0, clav_fwd_l=-8.0, clav_fwd_r=30.0,
        foot_l_xy=( 0.168, -0.145), foot_r_xy=(-0.168,  0.105),
        foot_l_z=0.0, foot_r_z=0.018,
        foot_l_pitch=0.0, foot_r_pitch=-12.0,
        foot_l_yaw=14.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=True,
        knee_l_bias=Vector(( 0.24, -0.40, -0.04)),
        knee_r_bias=Vector((-0.24, -0.35, -0.06)),
        hand_l_tgt=Vector(( 0.228, -0.120, 0.510)),
        elbow_l_off=Vector(( 0.28,  0.18, -0.10)),
        hand_aim_l=Vector(( 0.24, -0.84, -0.48)),
        palm_l=Vector((-0.82, -0.26,  0.50)),
        hand_curl_l=0.86, hand_spread_l=0.08, grip_l='rope_grip',
        # Right hand whipping far forward-out launching braided hook!
        hand_r_tgt=Vector((-0.028, -0.328, 0.675)),
        elbow_r_off=Vector((-0.26, -0.02, -0.12)),
        hand_aim_r=Vector(( 0.22, -0.94,  0.26)),
        palm_r=Vector(( 0.84, -0.22, -0.48)),
        hand_curl_r=0.14, hand_spread_r=0.72, grip_r='open',
        pouch_out_deg=11.0, pouch_back_deg=-5.0,
    )

    # f16..f20 (QA PANEL 1 at f18 -> u = 17/35 = 0.4857!):
    # UNMISTAKABLE AUTHENTIC FILIPINO HILAHANG LUBID TUG-OF-WAR HEAVE (35+ deg backward diagonal lean!)
    # Front heel planted hard ahead, hips dropped low, dramatic backward body-weight lean,
    # both chunky fists collinearly anchored near lower ribs/waist pulling the taut abaca rope!
    heave_a = dict(
        pelvis_dx=-0.016, pelvis_dy=0.072, pelvis_dz=-0.134,
        pelvis_pitch=28.0, pelvis_roll=5.0, pelvis_yaw=-30.0,    # AUTHENTIC 35+ DEG BACKWARD TUG-OF-WAR LEAN!
        spine_pitch=25.0, spine_roll=-4.5, spine_yaw=-16.0,
        head_pitch=-36.0, head_roll=9.0, head_yaw=38.0,          # determined grinning gaze locked down the taut rope!
        clav_lift_l=13.0, clav_lift_r=11.0, clav_fwd_l=20.0, clav_fwd_r=10.0,
        # Front left foot planted hard ahead of his leaning hips; right foot braced wide behind!
        foot_l_xy=( 0.180, -0.174), foot_r_xy=(-0.176, -0.018),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-24.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.26, -0.42, -0.04)),
        knee_r_bias=Vector((-0.26, -0.38, -0.04)),
        # BOTH HANDS COLLINEAR ALONG THE HORIZONTAL -Y TUG LINE anchored low near ribs/waist!
        hand_l_tgt=Vector(( 0.044, -0.278, 0.468)),
        elbow_l_off=Vector(( 0.32,  0.08, -0.14)),
        hand_aim_l=Vector((-0.22, -0.96,  0.14)),
        palm_l=Vector((-0.90,  0.22,  0.36)),
        hand_curl_l=0.92, hand_spread_l=0.06, grip_l='rope_grip',
        hand_r_tgt=Vector((-0.024, -0.128, 0.442)),
        elbow_r_off=Vector((-0.32,  0.22, -0.10)),
        hand_aim_r=Vector(( 0.24, -0.96,  0.12)),
        palm_r=Vector(( 0.90,  0.22, -0.36)),
        hand_curl_r=0.94, hand_spread_r=0.06, grip_r='rope_grip',
        pouch_out_deg=15.0, pouch_back_deg=-7.0,
    )

    # f23..f26: Second big hand-over-hand yank pulling opponent the final step straight in!
    heave_b = dict(heave_a)
    heave_b["pelvis_dx"] = 0.016
    heave_b["pelvis_dy"] = 0.080
    heave_b["pelvis_dz"] = -0.118
    heave_b["pelvis_pitch"] = 25.0
    heave_b["spine_pitch"] = 22.0
    heave_b["pelvis_yaw"] = 22.0
    heave_b["spine_yaw"] = 16.0
    heave_b["head_yaw"] = -28.0
    heave_b["hand_l_tgt"] = Vector(( 0.040, -0.114, 0.444))     # left hand pulls back hard to left hip/ribs!
    heave_b["hand_r_tgt"] = Vector((-0.016, -0.284, 0.468))     # right hand reaches hand-over-hand forward along taut rope!

    # f30: Proud hearty grin & chest puff!
    proud_grin = dict(ready)
    proud_grin["pelvis_dz"] = -0.018
    proud_grin["pelvis_pitch"] = 4.0
    proud_grin["spine_pitch"] = 6.0
    proud_grin["head_pitch"] = 8.0
    proud_grin["head_roll"] = -8.0
    proud_grin["clav_lift_l"] = 10.0
    proud_grin["clav_lift_r"] = 10.0
    proud_grin["hand_l_tgt"] = Vector(( 0.235, -0.125, 0.545))
    proud_grin["hand_r_tgt"] = Vector((-0.235, -0.125, 0.545))
    proud_grin["grip_l"] = 'rope_grip'
    proud_grin["grip_r"] = 'rope_grip'

    if u < 0.16:
        return blend_pose_dicts(hold0, wind_up, smoothstep(u / 0.16))
    elif u < 0.31:
        # f6..f11: Hearty forward lasso-hook throw!
        s = ease_out_cubic((u - 0.16) / 0.15)
        res = blend_pose_dicts(wind_up, lasso_throw, s)
        res["hand_r_tgt"].z += 0.075 * math.sin(s * math.pi)
        res["foot_r_z"] = max(res["foot_r_z"], 0.088 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.45:
        # f12..f16: Snaps both chunky hands onto taut rope & plants heels into deep tug-of-war heave!
        s = ease_in_out_cubic((u - 0.31) / 0.14)
        res = blend_pose_dicts(lasso_throw, heave_a, s)
        res["grip_r"] = 'rope_grip' if s > 0.35 else 'open'
        res["foot_r_pitch"] = lerp(-12.0, 0.0, smoothstep(min(1.0, s * 2.0)))
        res["foot_r_z"] = max(0.0, 0.088 * math.sin(deg(max(0.0, -res["foot_r_pitch"]))))
        res["ball_r_flat"] = res["foot_r_pitch"] < -2.0
        return res
    elif u < 0.56:
        # f17..f20 (QA Panel 1 at f18 -> u=0.4857!): Deep powerful strain pull!
        s = (u - 0.45) / 0.11
        res = dict(heave_a)
        pulse = math.sin(s * math.pi)
        res["pelvis_dy"] = heave_a["pelvis_dy"] + 0.012 * pulse
        res["pelvis_pitch"] = heave_a["pelvis_pitch"] + 3.0 * pulse
        res["spine_pitch"] = heave_a["spine_pitch"] + 2.5 * pulse
        res["hand_l_tgt"] = heave_a["hand_l_tgt"] + Vector((0.0, 0.018 * pulse, -0.008 * pulse))
        res["hand_r_tgt"] = heave_a["hand_r_tgt"] + Vector((0.0, 0.022 * pulse, -0.008 * pulse))
        return res
    elif u < 0.74:
        # f21..f26: Second hand-over-hand yank pulling caught opponent straight in!
        s = smoothstep((u - 0.56) / 0.18)
        res = blend_pose_dicts(heave_a, heave_b, s)
        # Clean arc as right hand leaps forward hand-over-hand over left hand!
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.035 * math.sin(s * math.pi), 0.0, 0.055 * math.sin(s * math.pi)))
        return res
    elif u < 0.87:
        # f27..f31: Proud hearty chuckle recovery!
        return blend_pose_dicts(heave_b, proud_grin, smoothstep((u - 0.74) / 0.13))
    else:
        return blend_pose_dicts(proud_grin, ready, smoothstep((u - 0.87) / 0.13))


# ===========================================================================
# SKILL 2 — KABAYO-KABAYUHAN (Real Inflatable Playhorse Mount & Bouncy Charge!)
#   4. AN_C12_Domeng_Kabayo_Equip      (1..22)
#   5. AN_C12_Domeng_Kabayo_HoldLoop   (1..48, SEAMLESS LOOP)
#   6. AN_C12_Domeng_Kabayo_ChargeLoop (1..24, SEAMLESS LOOP, +0.12 m bounce arc!)
#   7. AN_C12_Domeng_Kabayo_SlamImpact (1..26)
# ===========================================================================
def _ear_wrist_targets(ear_lift_z=0.0, wiggle_x=0.0, wiggle_y=0.0):
    """
    Compute exact Domeng wrist targets clamping VISIBLY AROUND the REAL inflatable playhorse ears
    (HORSE_EAR_L/R_WORLD = (±0.058, -0.200, 0.507) m at grounded horse offset (0.0, -0.056, 0.0)!).
    Places wrists tightly beside the mid-shaft of each 54 mm green rubber ear so Domeng's chunky palms
    and curled fingers wrap visibly around the outer & front surface of BOTH ears!
    """
    hl = Vector((
        HORSE_EAR_L_WORLD.x + 0.042 + wiggle_x,
        HORSE_EAR_L_WORLD.y + 0.014 + wiggle_y - DOMENG_BASE_Y,
        HORSE_EAR_L_WORLD.z - 0.012 + ear_lift_z,
    ))
    hr = Vector((
        HORSE_EAR_R_WORLD.x - 0.042 + wiggle_x,
        HORSE_EAR_R_WORLD.y + 0.014 - wiggle_y - DOMENG_BASE_Y,
        HORSE_EAR_R_WORLD.z - 0.012 + ear_lift_z,
    ))
    return hl, hr


def get_kabayo_charge_horse_z(u):
    """
    Exact periodic bounce arc (0.000 m -> +0.120 m -> 0.000 m, u=0 == u=1!) for Kabayo_ChargeLoop.
    Use this exact curve in Unity (or parent SK_Prop_InflatableHorse at local offset) so horse & rider
    surge up-and-down together in exuberant Kabayo-Kabayuhan rhythm!
      - u in [0.00, 0.14]: rubber compression squash on concrete (Z = 0.000 m)
      - u in [0.14, 0.78]: parabolic exuberant hop-gallop arc peaking at +0.120 m at u=0.46 (f10..f11!)
      - u in [0.78, 1.00]: cushioned bouncy landing absorbing rebound (Z = 0.000 m)
    """
    if u <= 0.14 or u >= 0.78:
        return 0.0
    t = (u - 0.14) / (0.78 - 0.14)
    return 0.120 * (math.sin(t * math.pi) ** 1.15)


def eval_kabayo_hold_loop(u):
    """
    5. AN_C12_Domeng_Kabayo_HoldLoop (1..48, SEAMLESS LOOP f1 == f48!):
    Mounted cleanly astride the REAL SK_Prop_InflatableHorse_LOD0 at (0.0, -0.048, 0.0):
      - Pelvis seated squarely OVER the red painted floral saddle (ZERO thigh/calf/belly poke-through!)
      - Wide-set straddling thighs & calves hugging outside the 0.31 m inflatable belly w/ toes near concrete
      - Both chunky hands gripping the TWO real inflatable green ears tightly in front
      - Joyful double-time rhythmic bouncy anticipation bob!
    (QA PANEL 2 at f12 -> u = 11/47 = 0.2340!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    c2 = math.cos(2.0 * w)
    bob = 0.5 - 0.5 * c2            # 0 -> 1 -> 0 -> 1 -> 0 joyful bouncy anticipation!

    hl, hr = _ear_wrist_targets(ear_lift_z=0.005 * bob, wiggle_x=0.003 * s1, wiggle_y=0.003 * c1)

    return dict(
        pelvis_dx=0.003 * s1,
        pelvis_dy=0.006 + 0.003 * c2,             # seated squarely ON the painted red floral saddle w/ 0.0 mm neck clip!
        pelvis_dz=0.025 + 0.014 * bob,            # 0.0 mm thigh/belly/torso poke-through!
        air_lift_z=0.0,
        pelvis_pitch=-5.0 - 2.0 * bob,
        pelvis_roll=2.0 * s1,
        pelvis_yaw=3.5 * s1,
        spine_pitch=-6.5 - 2.5 * bob,
        spine_roll=-2.5 * s1,
        spine_yaw=-3.5 * s1,
        head_pitch=13.0 + 3.5 * bob,              # big cheerful eager look ahead!
        head_roll=-5.0 - 4.0 * s1,
        head_yaw=3.5 * s1,
        clav_lift_l=8.0 + 3.0 * bob,
        clav_lift_r=8.0 + 3.0 * bob,
        clav_fwd_l=20.0,
        clav_fwd_r=20.0,
        # Feet straddling WIDE & cleanly in the waist channel between front & rear hooves (natural bent knees, toes near concrete!)
        foot_l_xy=( 0.252, -0.028 + 0.006 * bob),
        foot_r_xy=(-0.252, -0.028 + 0.006 * bob),
        foot_l_z=0.056 + 0.014 * bob,             # soles hovering cleanly near concrete, ZERO hoof/belly clip!
        foot_r_z=0.056 + 0.014 * bob,
        foot_l_pitch=-14.0 - 4.0 * bob,           # playful toes angled downward near asphalt!
        foot_r_pitch=-14.0 - 4.0 * bob,
        foot_l_yaw=28.0, foot_r_yaw=-28.0,
        ball_l_flat=False, ball_r_flat=False,
        # Knees flared cleanly WIDE outside the 0.31 m inflatable belly -> ZERO poke-through!
        knee_l_bias=Vector(( 0.65, -0.18,  0.16)),
        knee_r_bias=Vector((-0.65, -0.18,  0.16)),
        # Both chunky hands clamped snugly AROUND the two real inflatable green ears!
        hand_l_tgt=hl,
        hand_r_tgt=hr,
        elbow_l_off=Vector(( 0.30,  0.14, -0.14)),
        elbow_r_off=Vector((-0.30,  0.14, -0.14)),
        hand_aim_l=Vector((-0.62, -0.76,  0.16)),
        hand_aim_r=Vector(( 0.62, -0.76,  0.16)),
        palm_l=Vector((-0.90, -0.35, -0.20)),
        palm_r=Vector(( 0.90, -0.35, -0.20)),
        hand_curl_l=0.52, hand_curl_r=0.52,
        hand_spread_l=0.14, hand_spread_r=0.14,
        grip_l='ear_grip', grip_r='ear_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=18.0 + 3.0 * bob, pouch_back_deg=-6.0,
    )


def eval_kabayo_equip(u):
    """
    4. AN_C12_Domeng_Kabayo_Equip (1..22, non-loop):
      f1..f14  : Cheerful athletic hop swinging right leg cleanly high over the saddle to mount the playhorse!
      f15..f22 : Settles onto saddle grabbing both bouncy rubber horse ears tightly -> Kabayo_HoldLoop(0.0)!
    """
    hold0 = eval_kabayo_hold_loop(0.0)
    hl_hold, hr_hold = _ear_wrist_targets()

    # f1: Standing cheerfully right beside the LEFT flank of the playhorse ready to hop astride!
    stand_beside = dict(
        pelvis_dx=0.195, pelvis_dy=0.015, pelvis_dz=-0.045,
        air_lift_z=0.0,
        pelvis_pitch=-6.0, pelvis_roll=4.0, pelvis_yaw=-18.0,
        spine_pitch=-8.0, spine_roll=-4.0, spine_yaw=10.0,
        head_pitch=10.0, head_roll=-5.0, head_yaw=12.0,
        clav_lift_l=8.0, clav_lift_r=10.0, clav_fwd_l=14.0, clav_fwd_r=22.0,
        foot_l_xy=( 0.300, -0.055), foot_r_xy=( 0.095,  0.045),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=16.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.24, -0.36, -0.05)),
        knee_r_bias=Vector((-0.18, -0.38, -0.05)),
        hand_l_tgt=Vector(( 0.220, -0.175, 0.525)),
        hand_r_tgt=Vector((-0.020, -0.185, 0.545)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.12)),
        elbow_r_off=Vector((-0.26,  0.14, -0.12)),
        hand_aim_l=Vector((-0.28, -0.86,  0.42)),
        hand_aim_r=Vector(( 0.28, -0.86,  0.42)),
        palm_l=Vector((-0.86, -0.32, -0.38)),
        palm_r=Vector(( 0.86, -0.32, -0.38)),
        hand_curl_l=0.44, hand_curl_r=0.44,
        hand_spread_l=0.22, hand_spread_r=0.22,
        grip_l='ear_grip', grip_r='ear_grip',
        pouch_out_deg=12.0, pouch_back_deg=-2.0,
    )

    # f9..f11 (u~0.44): Athletic joyful hop swinging RIGHT LEG CLEANLY HIGH OVER THE SADDLE!
    hop_over = dict(hold0)
    hop_over["pelvis_dx"] = 0.045
    hop_over["pelvis_dy"] = 0.025
    hop_over["pelvis_dz"] = 0.048
    hop_over["air_lift_z"] = 0.062
    hop_over["pelvis_pitch"] = -10.0
    hop_over["pelvis_roll"] = 12.0
    hop_over["pelvis_yaw"] = -8.0
    hop_over["spine_pitch"] = -12.0
    hop_over["spine_roll"] = -10.0
    hop_over["head_pitch"] = 18.0
    hop_over["foot_l_xy"] = ( 0.255, -0.040)
    hop_over["foot_l_z"]  = 0.032
    # Right leg swings WIDE & HIGH over the rear saddle (Z = 0.068 + 0.225 + 0.062 = 0.355 m!)
    hop_over["foot_r_xy"] = (-0.195,  0.125)
    hop_over["foot_r_z"]  = 0.225
    hop_over["foot_r_pitch"] = -18.0
    hop_over["knee_r_bias"] = Vector((-0.52, -0.05,  0.34))
    hop_over["hand_l_tgt"] = hl_hold + Vector((0.025, 0.020, 0.015))
    hop_over["hand_r_tgt"] = hr_hold + Vector((0.015, 0.030, 0.045))

    # f16: Cushioned bouncy touchdown onto saddle grabbing both ears tightly!
    settle_bounce = dict(hold0)
    settle_bounce["pelvis_dz"] = 0.020
    settle_bounce["pelvis_pitch"] = -11.0
    settle_bounce["spine_pitch"] = -12.0
    settle_bounce["head_pitch"] = 22.0
    settle_bounce["foot_l_z"] = 0.034
    settle_bounce["foot_r_z"] = 0.034

    if u < 0.22:
        # f1..f5: Dip knees preparing to hop astride!
        s = smoothstep(u / 0.22)
        res = dict(stand_beside)
        res["pelvis_dz"] = lerp(-0.045, -0.095, s)
        res["pelvis_pitch"] = lerp(-6.0, -14.0, s)
        res["hand_l_tgt"] = lerp_vec(stand_beside["hand_l_tgt"], hl_hold, s * 0.65)
        res["hand_r_tgt"] = lerp_vec(stand_beside["hand_r_tgt"], hr_hold, s * 0.45)
        return res
    elif u < 0.48:
        # f6..f11: Athletic hop swinging right leg cleanly over the saddle!
        s = ease_out_cubic((u - 0.22) / 0.26)
        res = blend_pose_dicts(stand_beside, hop_over, s)
        res["air_lift_z"] = 0.072 * math.sin(s * math.pi * 0.72)
        return res
    elif u < 0.74:
        # f12..f16: Lands cleanly astride saddle & clamps both hands onto ears!
        s = ease_in_out_cubic((u - 0.48) / 0.26)
        res = blend_pose_dicts(hop_over, settle_bounce, s)
        # Keep right foot swinging cleanly OUTSIDE right flank as it descends!
        res["foot_r_xy"] = (lerp(-0.195, -0.268, math.sin(s * math.pi * 0.65)), lerp(0.125, -0.048, s))
        return res
    else:
        # f17..f22: Rebounds happily into Kabayo_HoldLoop(0.0)!
        return blend_pose_dicts(settle_bounce, hold0, smoothstep((u - 0.74) / 0.26))


def eval_kabayo_charge_loop(u):
    """
    6. AN_C12_Domeng_Kabayo_ChargeLoop (1..24, SEAMLESS LOOP f1 == f24!):
    High-energy BOUNCING KABAYO-KABAYUHAN CHARGE GALLOP!
      - Exuberant rhythmic hop-gallop (+0.120 m vertical bounce arc synced to the millimeter with playhorse!)
      - Domeng leans eagerly forward gripping both inflatable horse ears tightly
      - Calves tucked joyfully back & cleanly OUTSIDE the horse's flanks (ZERO flank poke-through!)
    (QA PANEL 3 at f10 -> u = 9/23 = 0.3913 -> PEAK AIRBORNE GALLOP SURGE!)
    """
    w = u * 2.0 * math.pi
    hop_z = get_kabayo_charge_horse_z(u)
    air_w = clamp(hop_z / 0.120, 0.0, 1.0)                 # 0 on ground squash -> 1 at peak gallop surge!
    squash_w = clamp(1.0 - air_w * 2.2, 0.0, 1.0) * (0.5 + 0.5 * math.cos(w))

    # NOTE: apply_kid_pose adds `air_lift_z` automatically to pelvis, feet, AND hands!
    # So hands stay LOCKED visibly around the playhorse's surging ears (which also rise by `hop_z`) throughout the leap!
    hl, hr = _ear_wrist_targets(
        ear_lift_z=-0.002 * air_w - 0.004 * squash_w,
        wiggle_x=0.003 * math.sin(w),
        wiggle_y=-0.008 * air_w,
    )

    return dict(
        pelvis_dx=0.003 * math.sin(w),
        pelvis_dy=0.010 - 0.004 * air_w + 0.003 * squash_w,   # seated squarely ON the painted red floral saddle!
        pelvis_dz=0.028 + 0.012 * air_w - 0.002 * squash_w,   # 0.0 mm leg & torso penetration!
        air_lift_z=hop_z,                                     # +0.120 m exuberant gallop bounce arc!
        pelvis_pitch=-8.0 - 7.0 * air_w + 2.0 * squash_w,     # leaning eagerly forward into the charge!
        pelvis_roll=2.0 * math.sin(w),
        pelvis_yaw=3.0 * math.sin(w),
        spine_pitch=-10.0 - 9.0 * air_w + 2.5 * squash_w,
        spine_roll=-2.5 * math.sin(w),
        spine_yaw=-3.0 * math.sin(w),
        head_pitch=20.0 + 12.0 * air_w - 3.0 * squash_w,      # chin up beaming joyfully ahead during leap!
        head_roll=-5.0 * math.sin(w),
        head_yaw=0.0,
        clav_lift_l=10.0 + 8.0 * air_w,
        clav_lift_r=10.0 + 8.0 * air_w,
        clav_fwd_l=22.0 + 4.0 * air_w,
        clav_fwd_r=22.0 + 4.0 * air_w,
        # Calves tucked cleanly back & UP with natural bent knees outside the playhorse's flanks during the surge!
        foot_l_xy=( 0.250 + 0.008 * air_w, -0.026 + 0.074 * air_w),
        foot_r_xy=(-0.250 - 0.008 * air_w, -0.026 + 0.074 * air_w),
        foot_l_z=0.062 + 0.072 * air_w,                       # playful bent-knee tucked heels in mid-air gallop!
        foot_r_z=0.062 + 0.072 * air_w,
        foot_l_pitch=-16.0 - 22.0 * air_w,                    # toes pointed eagerly back during hop!
        foot_r_pitch=-16.0 - 22.0 * air_w,
        foot_l_yaw=28.0 + 4.0 * air_w, foot_r_yaw=-28.0 - 4.0 * air_w,
        ball_l_flat=False, ball_r_flat=False,
        # Knees hugging cleanly WIDE outside the 0.31 m inflatable belly -> ZERO poke-through!
        knee_l_bias=Vector(( 0.65, -0.18 - 0.04 * air_w,  0.16 + 0.06 * air_w)),
        knee_r_bias=Vector((-0.65, -0.18 - 0.04 * air_w,  0.16 + 0.06 * air_w)),
        # Both chunky hands locked tightly AROUND the surging green inflatable ears!
        hand_l_tgt=hl,
        hand_r_tgt=hr,
        elbow_l_off=Vector(( 0.32,  0.14, -0.12 + 0.04 * air_w)),
        elbow_r_off=Vector((-0.32,  0.14, -0.12 + 0.04 * air_w)),
        hand_aim_l=Vector((-0.62, -0.76,  0.16)),
        hand_aim_r=Vector(( 0.62, -0.76,  0.16)),
        palm_l=Vector((-0.90, -0.35, -0.20)),
        palm_r=Vector(( 0.90, -0.35, -0.20)),
        hand_curl_l=0.54, hand_curl_r=0.54,
        hand_spread_l=0.14, hand_spread_r=0.14,
        grip_l='ear_grip', grip_r='ear_grip',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=20.0 + 8.0 * air_w, pouch_back_deg=-8.0 - 6.0 * air_w,
    )


def eval_kabayo_slam_impact(u):
    """
    7. AN_C12_Domeng_Kabayo_SlamImpact (1..26, non-loop):
      f1..f10  : Big boisterous forward chest/horse slam recoil leaning into juicy bounce-impact!
      f11..f26 : Hops briskly off the playhorse (swinging right leg cleanly over!) onto both grounded flat feet!
    """
    charge0 = eval_kabayo_charge_loop(0.0)
    ready = eval_domeng_ready(0.0)
    hl, hr = _ear_wrist_targets()

    # f4..f5 (u~0.16): Big boisterous FORWARD chest/horse slam crunch!
    slam_crunch = dict(charge0)
    slam_crunch["air_lift_z"] = 0.0
    slam_crunch["pelvis_dy"] = 0.002
    slam_crunch["pelvis_dz"] = 0.022
    slam_crunch["pelvis_pitch"] = -24.0
    slam_crunch["spine_pitch"] = -26.0
    slam_crunch["head_pitch"] = 36.0
    slam_crunch["clav_lift_l"] = 18.0
    slam_crunch["clav_lift_r"] = 18.0
    slam_crunch["foot_l_xy"] = ( 0.258,  0.030)
    slam_crunch["foot_r_xy"] = (-0.258,  0.030)
    slam_crunch["foot_l_z"] = 0.085
    slam_crunch["foot_r_z"] = 0.085
    slam_crunch["foot_l_pitch"] = -28.0
    slam_crunch["foot_r_pitch"] = -28.0
    slam_crunch["hand_l_tgt"] = hl + Vector((0.0, -0.015, -0.010))
    slam_crunch["hand_r_tgt"] = hr + Vector((0.0, -0.015, -0.010))

    # f9..f10 (u~0.36): Juicy rubber bounce-recoil leaning happily back in the saddle!
    slam_recoil = dict(charge0)
    slam_recoil["air_lift_z"] = 0.018
    slam_recoil["pelvis_dy"] = 0.034
    slam_recoil["pelvis_dz"] = 0.038
    slam_recoil["pelvis_pitch"] = 14.0
    slam_recoil["spine_pitch"] = 16.0
    slam_recoil["head_pitch"] = -14.0
    slam_recoil["foot_l_xy"] = ( 0.254, -0.075)
    slam_recoil["foot_r_xy"] = (-0.254, -0.075)
    slam_recoil["foot_l_z"] = 0.055
    slam_recoil["foot_r_z"] = 0.055
    slam_recoil["foot_l_pitch"] = 12.0
    slam_recoil["foot_r_pitch"] = 12.0
    slam_recoil["hand_l_tgt"] = hl + Vector((0.0, 0.012, 0.018))
    slam_recoil["hand_r_tgt"] = hr + Vector((0.0, 0.012, 0.018))

    # f16..f17 (u~0.62): Brisk dismount hop swinging right leg cleanly UP & OVER the saddle!
    dismount_hop = dict(ready)
    dismount_hop["pelvis_dx"] = 0.055
    dismount_hop["pelvis_dy"] = 0.015
    dismount_hop["pelvis_dz"] = 0.025
    dismount_hop["air_lift_z"] = 0.075
    dismount_hop["pelvis_pitch"] = -8.0
    dismount_hop["pelvis_roll"] = 12.0
    dismount_hop["spine_roll"] = -10.0
    dismount_hop["head_pitch"] = 10.0
    dismount_hop["foot_l_xy"] = ( 0.235, -0.055)
    dismount_hop["foot_l_z"] = 0.038
    dismount_hop["foot_r_xy"] = (-0.205,  0.115)
    dismount_hop["foot_r_z"] = 0.205
    dismount_hop["knee_l_bias"] = Vector(( 0.42, -0.26,  0.02))
    dismount_hop["knee_r_bias"] = Vector((-0.48, -0.08,  0.30))
    dismount_hop["hand_l_tgt"] = Vector(( 0.285, -0.110, 0.620))
    dismount_hop["hand_r_tgt"] = Vector((-0.285, -0.110, 0.620))
    dismount_hop["grip_l"] = 'open'
    dismount_hop["grip_r"] = 'open'

    # f21: Sturdy grounded landing absorbing dismount bounce!
    land_absorb = dict(ready)
    land_absorb["pelvis_dz"] = -0.088
    land_absorb["pelvis_pitch"] = -10.0
    land_absorb["spine_pitch"] = -8.0
    land_absorb["head_pitch"] = 14.0
    land_absorb["foot_l_xy"] = ( 0.165, -0.068)
    land_absorb["foot_r_xy"] = (-0.165,  0.064)

    if u < 0.18:
        return blend_pose_dicts(charge0, slam_crunch, ease_out_cubic(u / 0.18))
    elif u < 0.38:
        return blend_pose_dicts(slam_crunch, slam_recoil, ease_out_cubic((u - 0.18) / 0.20))
    elif u < 0.62:
        return blend_pose_dicts(slam_recoil, dismount_hop, smoothstep((u - 0.38) / 0.24))
    elif u < 0.80:
        s = ease_in_out_cubic((u - 0.62) / 0.18)
        res = blend_pose_dicts(dismount_hop, land_absorb, s)
        res["air_lift_z"] = lerp(0.075, 0.0, min(1.0, s * 1.25))
        return res
    else:
        return blend_pose_dicts(land_absorb, ready, smoothstep((u - 0.80) / 0.20))


# ===========================================================================
# SKILL 3 — PULBOS (Giant Filipino Baby-Powder Ultimate: Equip 22f, UltShakeCast 42f)
# ===========================================================================
def eval_pulbos_equip(u):
    """
    8. AN_C12_Domeng_Pulbos_Equip (1..22, non-loop):
      f1..f14  : Pulls out his giant Filipino baby-powder bottle w/ both chunky hands!
      f15..f22 : Twists the sifter cap open eagerly w/ a playful wrist snap & excited head tilt!
    """
    ready = eval_domeng_ready(0.0)

    # f8..f10: Pulling giant chunky baby-powder bottle cleanly up from his hip/side!
    pull_up = dict(
        pelvis_dx=-0.012, pelvis_dy=-0.006, pelvis_dz=-0.062,
        pelvis_pitch=-6.0, pelvis_roll=4.0, pelvis_yaw=-10.0,
        spine_pitch=-7.0, spine_roll=-4.0, spine_yaw=4.0,
        head_pitch=-10.0, head_roll=-6.0, head_yaw=-6.0,
        clav_lift_l=8.0, clav_lift_r=8.0, clav_fwd_l=18.0, clav_fwd_r=18.0,
        foot_l_xy=( 0.150, -0.068), foot_r_xy=(-0.150,  0.064),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.23, -0.37, -0.05)),
        knee_r_bias=Vector((-0.23, -0.37, -0.05)),
        hand_l_tgt=Vector(( 0.105, -0.220, 0.515)),
        elbow_l_off=Vector(( 0.28,  0.12, -0.14)),
        hand_aim_l=Vector((-0.55, -0.78,  0.28)),
        palm_l=Vector((-0.90,  0.34,  0.26)),
        hand_curl_l=0.50, hand_spread_l=0.22, grip_l='bottle_grip',
        hand_r_tgt=Vector((-0.110, -0.220, 0.530)),
        elbow_r_off=Vector((-0.28,  0.12, -0.14)),
        hand_aim_r=Vector(( 0.55, -0.78,  0.28)),
        palm_r=Vector(( 0.90,  0.34,  0.26)),
        hand_curl_r=0.50, hand_spread_r=0.22, grip_r='bottle_grip',
        pouch_out_deg=8.0, pouch_back_deg=-2.0,
    )

    # f14..f16: Holds giant bottle proudly at chest w/ left hand, right hand reaches up to cap!
    hold_chest = dict(pull_up)
    hold_chest["pelvis_dx"] = 0.006
    hold_chest["pelvis_dz"] = -0.036
    hold_chest["pelvis_pitch"] = -3.0
    hold_chest["spine_pitch"] = -4.0
    hold_chest["head_pitch"] = -6.0
    hold_chest["head_roll"] = -10.0
    hold_chest["head_yaw"] = 4.0
    hold_chest["clav_lift_r"] = 14.0
    hold_chest["hand_l_tgt"] = Vector(( 0.088, -0.235, 0.575))
    hold_chest["hand_r_tgt"] = Vector((-0.072, -0.238, 0.705))
    hold_chest["hand_aim_r"] = Vector(( 0.64, -0.68, -0.36))
    hold_chest["palm_r"]     = Vector(( 0.45,  0.26, -0.85))
    hold_chest["grip_r"]     = 'cap_twist'

    # f22: Cap twisted open eagerly with a cheerful pop!
    cap_open = dict(hold_chest)
    cap_open["pelvis_dz"] = -0.024
    cap_open["head_pitch"] = 6.0
    cap_open["head_roll"] = -12.0
    cap_open["hand_r_tgt"] = Vector((-0.095, -0.228, 0.715))
    cap_open["hand_aim_r"] = Vector(( 0.78, -0.56, -0.26))
    cap_open["palm_r"]     = Vector(( 0.58, -0.30, -0.75))

    if u < 0.36:
        s = smoothstep(u / 0.36)
        res = blend_pose_dicts(ready, pull_up, s)
        res["grip_l"] = 'bottle_grip' if s > 0.35 else 'jolly_relaxed'
        res["grip_r"] = 'bottle_grip' if s > 0.35 else 'jolly_relaxed'
        return res
    elif u < 0.64:
        return blend_pose_dicts(pull_up, hold_chest, ease_in_out_cubic((u - 0.36) / 0.28))
    else:
        # Eager double-snap wrist twist unscrewing the talcum sifter cap!
        s = (u - 0.64) / 0.36
        res = blend_pose_dicts(hold_chest, cap_open, smoothstep(s))
        tw = math.sin(s * 2.0 * math.pi)
        res["hand_r_tgt"] = res["hand_r_tgt"] + Vector((-0.018 * tw, -0.012 * abs(tw), 0.008 * abs(tw)))
        res["pelvis_dz"] += 0.008 * math.sin(s * math.pi)
        return res


def eval_pulbos_ult_shake_cast(u):
    """
    9. AN_C12_Domeng_Pulbos_UltShakeCast (1..42, non-loop):
      f1..f10  : Raises his giant Filipino baby-powder bottle HIGH OVERHEAD w/ both chunky hands!
      f11..f29 : SHAKES IT FURIOUSLY UP-AND-DOWN & LEFT-TO-RIGHT (3.5 energetic shakes leaning joyfully
                 into a big rhythmic hip bounce showering the entire 8.0 m area in billowing baby powder!)
                 (QA PANEL 4 at f18 -> u = 17/41 = 0.4146 -> peak jolly overhead bottle-shake!)
      f30..f42 : Proud hearty belly-chuckle & grounded flat landing!
    """
    equip_end = eval_pulbos_equip(1.0)
    ready = eval_domeng_ready(0.0)

    # f4..f5: Bouncy squat anticipation loading the overhead hoist!
    hoist_dip = dict(equip_end)
    hoist_dip["pelvis_dz"] = -0.105
    hoist_dip["pelvis_pitch"] = -12.0
    hoist_dip["spine_pitch"] = -10.0
    hoist_dip["head_pitch"] = 14.0
    hoist_dip["hand_l_tgt"] = Vector(( 0.095, -0.220, 0.525))
    hoist_dip["hand_r_tgt"] = Vector((-0.095, -0.220, 0.565))
    hoist_dip["grip_l"] = 'bottle_grip'
    hoist_dip["grip_r"] = 'bottle_grip'

    def overhead_shake_pose(phase, env=1.0):
        """
        Compute dynamic overhead furious baby-powder shaking pose!
        `phase` sweeps 0 -> 6.5*pi across f11..f29 (~3.25 crisp vigorous shakes!).
        Holds the giant baby-powder bottle HIGH OVERHEAD centered between BOTH raised arms
        so NEITHER arm crosses his face — his ENTIRE joyful smiling face & powdered neck read 100% clear!
        """
        sx = math.sin(phase) * env              # furious left-right shake!
        sz = math.cos(2.0 * phase) * env        # furious double-time up-down talcum pump!
        hip = math.sin(phase - 0.45) * env      # joyful trailing hip bounce!

        # Bottle raised HIGH OVERHEAD between both raised arms (never blocks his beaming face!)
        bx = 0.048 * sx
        by = -0.114 - 0.016 * abs(sx)
        bz = 0.996 + 0.038 * sz

        # Snappy rhythmic bottle axis tilt synced to overhead sifter nozzle spray beats!
        tilt = deg(-32.0 * sx)
        bot_ax = Vector((math.sin(tilt), -0.18, math.cos(tilt))).normalized()
        side_ax = Vector((math.cos(tilt), 0.0, -math.sin(tilt))).normalized()

        # Wide open raised arms framing Domeng's smiling face cleanly while gripping opposite sides of giant bottle!
        hl = Vector((bx, by, bz)) + side_ax * 0.072 - bot_ax * 0.024
        hr = Vector((bx, by, bz)) - side_ax * 0.072 + bot_ax * 0.028

        return dict(
            pelvis_dx=0.034 * hip,
            pelvis_dy=-0.008,
            pelvis_dz=-0.060 + 0.026 * sz,
            air_lift_z=0.0,
            pelvis_pitch=3.5 + 3.5 * sz,
            pelvis_roll=-9.5 * hip,
            pelvis_yaw=-11.0 * sx,
            spine_pitch=6.5 + 4.5 * sz,
            spine_roll=11.0 * sx,
            spine_yaw=-9.0 * sx,
            head_pitch=6.5 + 4.5 * sz,           # joyful beaming face 100% open & visible between raised arms!
            head_roll=-9.0 * sx,
            head_yaw=11.0 * sx,
            clav_lift_l=32.0 + 4.0 * sz,
            clav_lift_r=32.0 + 4.0 * sz,
            clav_fwd_l=6.0,
            clav_fwd_r=6.0,
            foot_l_xy=( 0.168, -0.072),
            foot_r_xy=(-0.168,  0.068),
            foot_l_z=0.0, foot_r_z=0.0,
            foot_l_pitch=0.0, foot_r_pitch=0.0,
            foot_l_yaw=18.0, foot_r_yaw=-18.0,
            ball_l_flat=False, ball_r_flat=False,
            knee_l_bias=Vector(( 0.26, -0.37, -0.05)),
            knee_r_bias=Vector((-0.26, -0.37, -0.05)),
            hand_l_tgt=hl,
            hand_r_tgt=hr,
            elbow_l_off=Vector(( 0.34,  0.10, -0.04)),
            elbow_r_off=Vector((-0.34,  0.10, -0.04)),
            hand_aim_l=(Vector((bx, by, bz)) - hl + Vector((0.0, -0.04, 0.05))).normalized(),
            hand_aim_r=(Vector((bx, by, bz)) - hr + Vector((0.0, -0.04, 0.05))).normalized(),
            palm_l=(-side_ax + Vector((0.0, 0.22, 0.0))).normalized(),
            palm_r=( side_ax + Vector((0.0, 0.22, 0.0))).normalized(),
            hand_curl_l=0.48, hand_curl_r=0.48,
            hand_spread_l=0.22, hand_spread_r=0.22,
            grip_l='bottle_grip', grip_r='bottle_grip',
            blink_l=0.0, blink_r=0.0,
            pouch_out_deg=12.0 + 4.0 * abs(sx), pouch_back_deg=-4.0 * sz,
        )

    # f34..f37: Proud hearty belly-chuckle holding bottle snugly at chest/waist!
    chuckle_base = dict(ready)
    chuckle_base["pelvis_dz"] = -0.036
    chuckle_base["pelvis_pitch"] = 5.0
    chuckle_base["spine_pitch"] = 7.0
    chuckle_base["head_pitch"] = 10.0
    chuckle_base["head_roll"] = -8.0
    chuckle_base["hand_l_tgt"] = Vector(( 0.105, -0.215, 0.535))
    chuckle_base["hand_r_tgt"] = Vector((-0.105, -0.215, 0.555))
    chuckle_base["hand_aim_l"] = Vector((-0.55, -0.78,  0.28))
    chuckle_base["hand_aim_r"] = Vector(( 0.55, -0.78,  0.28))
    chuckle_base["grip_l"] = 'bottle_grip'
    chuckle_base["grip_r"] = 'bottle_grip'

    if u < 0.11:
        # f1..f5: Bouncy anticipation squat!
        return blend_pose_dicts(equip_end, hoist_dip, smoothstep(u / 0.11))
    elif u < 0.24:
        # f6..f10: Hoists giant baby-powder bottle high overhead!
        s = ease_out_cubic((u - 0.11) / 0.13)
        return blend_pose_dicts(hoist_dip, overhead_shake_pose(0.0, env=0.6), s)
    elif u < 0.70:
        # f11..f29: FURIOUS JOYFUL OVERHEAD SHAKE!
        # Calibrate phase so f18 (u=17/41=0.4146 -> t=(0.4146-0.24)/0.46 = 0.3796) lands cleanly on peak diagonal tilt!
        t = (u - 0.24) / 0.46
        phase = t * 6.5 * math.pi + 0.05    # at t=0.38, phase = 2.52*pi -> sin(phase) = +0.998!
        env = clamp(min(t / 0.12, (1.0 - t) / 0.12, 1.0), 0.35, 1.0)
        return overhead_shake_pose(phase, env=env)
    elif u < 0.88:
        # f30..f37: Lowers bottle into a proud hearty belly-chuckle (2 cheerful shoulder laughs!)
        s = (u - 0.70) / 0.18
        res = blend_pose_dicts(overhead_shake_pose(6.55 * math.pi, env=0.35), chuckle_base, smoothstep(s))
        laugh = math.sin(s * 2.0 * math.pi) * math.sin(s * math.pi)
        res["clav_lift_l"] += 10.0 * abs(laugh)
        res["clav_lift_r"] += 10.0 * abs(laugh)
        res["pelvis_dz"]   += 0.014 * laugh
        res["head_pitch"]  += 6.0 * laugh
        return res
    else:
        # f38..f42: Smooth grounded landing into ready stance!
        return blend_pose_dicts(chuckle_base, ready, smoothstep((u - 0.88) / 0.12))


# ===========================================================================
# SHARED TARGET CLIP #10 — AN_C12_Domeng_Target_Lubid_HookedPull (24f, SEAMLESS LOOP, 12-Kid Safe!)
# ===========================================================================
def eval_target_lubid_hooked_pull(u):
    """
    10. AN_C12_Domeng_Target_Lubid_HookedPull (1..24, SEAMLESS LOOP f1 == f24!, proportional=True):
    Hooked & yanked rapidly across the street by Domeng's thick abaca tug-of-war rope!
      - Heels digging in skidding forward (feet planted ahead of hips, grounded cleanly w/ ZERO floor clip!)
      - Torso leaning DRAMATICALLY BACKWARD fighting the unstoppable pull!
      - Both hands tugging frantically hand-over-hand at the braided rope cinching their waist!
    (QA PANEL 5 at f10 -> u = 9/23 = 0.3913 on witness C09_Manoy!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)

    # Subtle rhythmic heel-dig tilt (kept <= 12 deg w/ compensated foot_z so sole NEVER dips below Z=0!)
    lp = 7.0 + 3.0 * s1
    rp = 7.0 - 3.0 * s1
    # Lift foot_l/r slightly when heel digs (foot_pitch > 0 lifts toe, drops heel slightly -> lift by ~0.008 m!)
    lz = 0.006 + 0.004 * max(0.0, s1)
    rz = 0.006 + 0.004 * max(0.0, -s1)

    return dict(
        proportional=True,
        pelvis_dx=0.018 * s1,
        pelvis_dy=0.068 + 0.010 * c2,
        pelvis_dz=-0.088 + 0.010 * c2,
        air_lift_z=0.0,
        pelvis_pitch=22.0 + 3.0 * c2,            # DRAMATIC BACKWARD SKID LEAN!
        pelvis_roll=5.5 * s1,
        pelvis_yaw=10.0 * s1,
        spine_pitch=19.0 + 3.0 * c2,
        spine_roll=-6.5 * s1,
        spine_yaw=-14.0 * s1,
        head_pitch=-22.0 - 4.0 * c2,             # frantic alarmed chin-tuck straining backward!
        head_roll=11.0 * s1,
        head_yaw=12.0 * c1,
        clav_lift_l=14.0 + 4.0 * s2,
        clav_lift_r=14.0 - 4.0 * s2,
        clav_fwd_l=22.0 + 4.0 * s1,
        clav_fwd_r=22.0 - 4.0 * s1,
        # Heels planted stubbornly AHEAD of backward-leaning hips, skidding forward across concrete!
        foot_l_xy=( 0.132, -0.158 + 0.014 * s1),
        foot_r_xy=(-0.132, -0.132 - 0.014 * s1),
        foot_l_z=lz, foot_r_z=rz,
        foot_l_pitch=lp, foot_r_pitch=rp,
        foot_l_yaw=14.0, foot_r_yaw=-14.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.38, -0.06)),
        knee_r_bias=Vector((-0.20, -0.38, -0.06)),
        # BOTH HANDS TUGGING FRANTICALLY AT THE BRAIDED ROPE CINCHING THEIR WAIST!
        hand_l_tgt=Vector(( 0.062 + 0.016 * s1, -0.228 + 0.022 * s2, 0.488 + 0.016 * c2)),
        elbow_l_off=Vector(( 0.26,  0.14, -0.06)),
        hand_aim_l=Vector((-0.46, -0.86, -0.20)),
        palm_l=Vector((-0.88,  0.34,  0.32)),
        hand_curl_l=0.92, hand_spread_l=0.08, grip_l='rope_grip',
        hand_r_tgt=Vector((-0.062 + 0.016 * s1, -0.228 - 0.022 * s2, 0.478 - 0.016 * c2)),
        elbow_r_off=Vector((-0.26,  0.14, -0.06)),
        hand_aim_r=Vector(( 0.46, -0.86, -0.20)),
        palm_r=Vector(( 0.88,  0.34,  0.32)),
        hand_curl_r=0.92, hand_spread_r=0.08, grip_r='rope_grip',
        blink_l=0.15 * max(0.0, s2), blink_r=0.15 * max(0.0, s2),
        pouch_out_deg=15.0 + 3.0 * abs(s1), pouch_back_deg=-6.0,
        skirt_billow=13.0, skirt_swish_yaw=8.0 * s1, skirt_wave_phase=w, skirt_wave_amp=2.8,
        pigtail_sway_x=0.45 * c1, pigtail_bounce=0.35 * c2 + 0.15, pigtail_sway_y=0.55,
        pigtail_wave_phase=w, pigtail_wave_amp=0.28,
        hair_sway_x=0.38 * c1, hair_sway_y=0.50,
        hair_wave_phase=w, hair_wave_amp=0.24,
    )


# ===========================================================================
# SHARED TARGET CLIP #11 — AN_C12_Domeng_Target_Kabayo_SlamKnockback (30f, non-loop, 12-Kid Safe!)
# ===========================================================================
def eval_target_kabayo_slam_knockback(u):
    """
    11. AN_C12_Domeng_Target_Kabayo_SlamKnockback (1..30, non-loop, proportional=True):
    Blasted backward by Domeng's bouncy inflatable playhorse slam!
      f1..f10  : Comedic chest-pop airborne bounce recoil (+0.160 m vertical hop!)
      f11..f30 : Wide-legged braking skid recovery -> grounded flat soles at end!
    """
    # f1: Casual upright stance right at moment of juicy bouncy horse-nose collision!
    pre_hit = dict(
        proportional=True,
        pelvis_dx=0.0, pelvis_dy=0.0, pelvis_dz=-0.032,
        air_lift_z=0.0,
        pelvis_pitch=-3.0, pelvis_roll=0.0, pelvis_yaw=0.0,
        spine_pitch=-3.0, spine_roll=0.0, spine_yaw=0.0,
        head_pitch=2.0, head_roll=0.0, head_yaw=0.0,
        clav_lift_l=4.0, clav_lift_r=4.0, clav_fwd_l=4.0, clav_fwd_r=4.0,
        foot_l_xy=( 0.124, -0.044), foot_r_xy=(-0.124,  0.044),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=10.0, foot_r_yaw=-10.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.18, -0.38, -0.06)),
        knee_r_bias=Vector((-0.18, -0.38, -0.06)),
        hand_l_tgt=Vector(( 0.210, -0.105, 0.540)),
        elbow_l_off=Vector(( 0.24,  0.18, -0.12)),
        hand_aim_l=Vector(( 0.14, -0.70, -0.70)),
        palm_l=Vector((-0.88, -0.22, -0.22)),
        hand_curl_l=0.28, hand_spread_l=0.34, grip_l='default',
        hand_r_tgt=Vector((-0.210, -0.105, 0.540)),
        elbow_r_off=Vector((-0.24,  0.18, -0.12)),
        hand_aim_r=Vector((-0.14, -0.70, -0.70)),
        palm_r=Vector(( 0.88, -0.22, -0.22)),
        hand_curl_r=0.28, hand_spread_r=0.34, grip_r='default',
        blink_l=0.0, blink_r=0.0,
        pouch_out_deg=5.0, pouch_back_deg=1.0,
        skirt_billow=8.0, skirt_swish_yaw=0.0, skirt_wave_phase=0.0, skirt_wave_amp=1.0,
        pigtail_sway_x=0.0, pigtail_bounce=0.0, pigtail_sway_y=0.08,
        hair_sway_x=0.0, hair_sway_y=0.08,
    )

    # f6..f7 (u~0.21): COMEDIC CHEST-POP AIRBORNE BOUNCE RECOIL (+0.160 m vertical hop!)
    air_pop = dict(
        proportional=True,
        pelvis_dx=0.012, pelvis_dy=0.048, pelvis_dz=-0.048,
        air_lift_z=0.160,                         # JUICY +0.160 m BOUNCY PLAYHORSE LAUNCH!
        pelvis_pitch=20.0, pelvis_roll=-6.0, pelvis_yaw=10.0,
        spine_pitch=24.0, spine_roll=6.0, spine_yaw=-10.0,
        head_pitch=-22.0, head_roll=10.0, head_yaw=-6.0,
        clav_lift_l=26.0, clav_lift_r=26.0,
        clav_fwd_l=-8.0, clav_fwd_r=-8.0,
        # Both legs kicked startled slightly forward-up in mid-air bounce!
        foot_l_xy=( 0.148, -0.155), foot_r_xy=(-0.152, -0.115),
        foot_l_z=0.068, foot_r_z=0.042,
        foot_l_pitch=24.0, foot_r_pitch=18.0,
        foot_l_yaw=18.0, foot_r_yaw=-18.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.22, -0.38, -0.02)),
        knee_r_bias=Vector((-0.22, -0.38, -0.04)),
        # Arms flung wide-open-up in startled bouncy knockback!
        hand_l_tgt=Vector(( 0.295, -0.065, 0.785)),
        elbow_l_off=Vector(( 0.28,  0.14,  0.00)),
        hand_aim_l=Vector(( 0.74, -0.26,  0.62)),
        palm_l=Vector((-0.34, -0.86,  0.38)),
        hand_curl_l=0.02, hand_spread_l=1.00, grip_l='panic_splay',
        hand_r_tgt=Vector((-0.295, -0.085, 0.765)),
        elbow_r_off=Vector((-0.28,  0.14,  0.00)),
        hand_aim_r=Vector((-0.74, -0.26,  0.62)),
        palm_r=Vector(( 0.34, -0.86,  0.38)),
        hand_curl_r=0.02, hand_spread_r=1.00, grip_r='panic_splay',
        blink_l=0.65, blink_r=0.65,
        pouch_out_deg=18.0, pouch_back_deg=-12.0,
        skirt_billow=16.0, skirt_swish_yaw=10.0, skirt_wave_phase=2.0, skirt_wave_amp=3.6,
        pigtail_sway_x=-0.42, pigtail_bounce=0.95, pigtail_sway_y=0.58,
        hair_sway_x=-0.36, hair_sway_y=0.54,
    )

    # f15..f18 (u~0.54): Wide-legged braking skid touchdown absorbing backward momentum!
    brake_skid = dict(
        proportional=True,
        pelvis_dx=-0.010, pelvis_dy=0.018, pelvis_dz=-0.124,
        air_lift_z=0.0,
        pelvis_pitch=-16.0, pelvis_roll=4.0, pelvis_yaw=-10.0,
        spine_pitch=-15.0, spine_roll=-4.0, spine_yaw=10.0,
        head_pitch=22.0, head_roll=-6.0, head_yaw=4.0,
        clav_lift_l=12.0, clav_lift_r=12.0,
        clav_fwd_l=14.0, clav_fwd_r=14.0,
        # Wide grounded braking stance (flat soles!)
        foot_l_xy=( 0.165, -0.105), foot_r_xy=(-0.165,  0.095),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=20.0, foot_r_yaw=-22.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.25, -0.38, -0.04)),
        knee_r_bias=Vector((-0.25, -0.36, -0.05)),
        hand_l_tgt=Vector(( 0.278, -0.175, 0.505)),
        elbow_l_off=Vector(( 0.28,  0.14, -0.10)),
        hand_aim_l=Vector(( 0.72, -0.62, -0.30)),
        palm_l=Vector((-0.26, -0.32, -0.90)),
        hand_curl_l=0.14, hand_spread_l=0.78, grip_l='open',
        hand_r_tgt=Vector((-0.278, -0.175, 0.505)),
        elbow_r_off=Vector((-0.28,  0.14, -0.10)),
        hand_aim_r=Vector((-0.72, -0.62, -0.30)),
        palm_r=Vector(( 0.26, -0.32, -0.90)),
        hand_curl_r=0.14, hand_spread_r=0.78, grip_r='open',
        blink_l=0.15, blink_r=0.15,
        pouch_out_deg=13.0, pouch_back_deg=-7.0,
        skirt_billow=13.0, skirt_swish_yaw=-6.0, skirt_wave_phase=4.4, skirt_wave_amp=2.2,
        pigtail_sway_x=0.32, pigtail_bounce=-0.28, pigtail_sway_y=0.34,
        hair_sway_x=0.28, hair_sway_y=0.32,
    )

    if u < 0.22:
        # f1..f7: Snappy comedic chest-pop launch to +0.160 m airborne apex!
        s = ease_out_cubic(u / 0.22)
        res = blend_pose_dicts(pre_hit, air_pop, s)
        res["air_lift_z"] = 0.160 * math.sin(s * math.pi * 0.5)
        return res
    elif u < 0.44:
        # f8..f14: Airborne hang -> crisp touchdown into wide-legged braking skid!
        s = ease_in_cubic((u - 0.22) / 0.22)
        res = blend_pose_dicts(air_pop, brake_skid, smoothstep((u - 0.22) / 0.22))
        res["air_lift_z"] = 0.160 * math.cos(s * math.pi * 0.5)
        return res
    elif u < 0.66:
        # f15..f20: Braking skid settle absorbing inertia!
        s = (u - 0.44) / 0.22
        res = dict(brake_skid)
        dip = math.sin(s * math.pi)
        res["pelvis_dz"] = brake_skid["pelvis_dz"] - 0.016 * dip
        res["pelvis_dy"] = brake_skid["pelvis_dy"] + 0.012 * dip
        return res
    else:
        # f21..f30: Smooth upright recovery to grounded flat soles!
        return blend_pose_dicts(brake_skid, pre_hit, smoothstep((u - 0.66) / 0.34))


# ===========================================================================
# SHARED TARGET CLIP #12 — AN_C12_Domeng_Target_Pulbos_Cough (32f, SEAMLESS LOOP, 12-Kid Safe!)
# ===========================================================================
def eval_target_pulbos_cough(u):
    """
    12. AN_C12_Domeng_Target_Pulbos_Cough (1..32, SEAMLESS LOOP f1 == f32!, proportional=True):
    Caught inside Domeng's thick 8.0 m white baby-powder cloud!
      - Hunched slightly forward w/ playful rhythmic double cough bob (2 crisp comedic coughs per loop!)
      - LEFT hand covering mouth & nose via head-relative `hand_l_head_off` (100% face-safe on ALL 12 rigs!)
      - RIGHT hand frantically fanning/waving thick white talcum powder away from their face!
      - Flat grounded soles throughout!
    (QA PANEL 6 at f14 -> u = 13/31 = 0.4194 on skirted witness C05_Oriang!)
    """
    w  = u * 2.0 * math.pi
    s1 = math.sin(w)
    c1 = math.cos(w)
    s2 = math.sin(2.0 * w)
    c2 = math.cos(2.0 * w)
    # Two playful rhythmic cough bobs per 32-frame loop!
    cough = max(0.0, -c2) ** 1.35
    # Brisk side-to-side powder fanning wave in right hand (2 full vigorous waves per loop!)
    fan_x = math.sin(2.0 * w + 0.45)
    fan_z = math.cos(2.0 * w + 0.45)

    return dict(
        proportional=True,
        pelvis_dx=0.012 * s1,
        pelvis_dy=-0.012,
        pelvis_dz=-0.070 - 0.022 * cough,
        air_lift_z=0.0,
        pelvis_pitch=-11.0 - 5.0 * cough,         # hunched playfully forward coughing!
        pelvis_roll=3.5 * s1,
        pelvis_yaw=-6.5 + 4.5 * s1,
        spine_pitch=-14.0 - 9.5 * cough,          # expressive comedic double chest cough bob!
        spine_roll=-4.0 * s1,
        spine_yaw=9.0 - 4.5 * s1,
        head_pitch=-8.0 - 13.0 * cough,           # chin dipping into cupped left hand during each cough!
        head_roll=6.5 + 4.5 * cough,
        head_yaw=7.0 - 6.5 * fan_x,
        clav_lift_l=14.0 + 5.5 * cough,
        clav_lift_r=18.0 + 6.0 * abs(fan_x),
        clav_fwd_l=24.0,
        clav_fwd_r=18.0 - 5.0 * fan_x,
        foot_l_xy=( 0.130, -0.056),
        foot_r_xy=(-0.130,  0.052),
        foot_l_z=0.0, foot_r_z=0.0,
        foot_l_pitch=0.0, foot_r_pitch=0.0,
        foot_l_yaw=14.0, foot_r_yaw=-16.0,
        ball_l_flat=False, ball_r_flat=False,
        knee_l_bias=Vector(( 0.20, -0.38, -0.05)),
        knee_r_bias=Vector((-0.20, -0.38, -0.05)),
        # LEFT HAND COVERING MOUTH/NOSE cleanly via head-relative offset (ZERO face clip on ALL 12 kids!)
        hand_l_head_off=Vector(( 0.058, -0.172 - 0.008 * cough,  0.018 + 0.008 * cough)),
        elbow_l_off=Vector(( 0.26, -0.02, -0.16)),
        hand_aim_l=Vector((-0.72, -0.16,  0.67)),
        palm_l=Vector((-0.28,  0.94,  0.18)),
        hand_curl_l=0.24, hand_spread_l=0.10, grip_l='mouth_cover',
        # RIGHT HAND FRANTICALLY FANNING/WAVING THICK WHITE BABY POWDER AWAY FROM FACE!
        hand_r_tgt=Vector((-0.140 + 0.132 * fan_x, -0.268 - 0.026 * abs(fan_x), 0.728 + 0.048 * fan_z)),
        elbow_r_off=Vector((-0.28,  0.02, -0.14)),
        hand_aim_r=Vector((-0.22 + 0.48 * fan_x, -0.38,  0.86)),
        palm_r=Vector(( 0.88 * (1.0 if fan_x >= 0 else 0.6), -0.42, -0.16)),
        hand_curl_r=0.04, hand_spread_r=0.78, grip_r='powder_fan',
        blink_l=clamp(0.15 + 0.78 * cough),
        blink_r=clamp(0.15 + 0.78 * cough),       # playful squinting eyes as talcum powder tickles nose!
        pouch_out_deg=9.0 + 2.0 * cough, pouch_back_deg=-3.0,
        skirt_billow=9.0 + 2.0 * cough, skirt_swish_yaw=4.0 * s1, skirt_wave_phase=w, skirt_wave_amp=1.8,
        pigtail_sway_x=-0.26 * fan_x, pigtail_bounce=0.30 * cough + 0.10, pigtail_sway_y=0.22,
        pigtail_wave_phase=w, pigtail_wave_amp=0.18,
        hair_sway_x=-0.20 * fan_x, hair_sway_y=0.22,
        hair_wave_phase=w, hair_wave_amp=0.16,
    )


# ---------------------------------------------------------------------------
# Clip Registries & Exportable Evaluator Getters (for Unity multi-kid exporter!)
# Tuple: (action_name, n_frames, eval_fn, is_loop, check_all_frames_grounded)
# ---------------------------------------------------------------------------
DOMENG_CLIPS = [
    ("AN_C12_Domeng_Lubid_Equip",         22, eval_lubid_equip,          False, True),
    ("AN_C12_Domeng_Lubid_HoldLoop",      48, eval_lubid_hold_loop,      True,  True),
    ("AN_C12_Domeng_Lubid_ThrowPull",     36, eval_lubid_throw_pull,     False, True),
    ("AN_C12_Domeng_Kabayo_Equip",        22, eval_kabayo_equip,         False, False),
    ("AN_C12_Domeng_Kabayo_HoldLoop",     48, eval_kabayo_hold_loop,     True,  False),
    ("AN_C12_Domeng_Kabayo_ChargeLoop",   24, eval_kabayo_charge_loop,   True,  False),
    ("AN_C12_Domeng_Kabayo_SlamImpact",   26, eval_kabayo_slam_impact,   False, False),
    ("AN_C12_Domeng_Pulbos_Equip",        22, eval_pulbos_equip,         False, True),
    ("AN_C12_Domeng_Pulbos_UltShakeCast", 42, eval_pulbos_ult_shake_cast, False, True),
]

TARGET_CLIPS = [
    ("AN_C12_Domeng_Target_Lubid_HookedPull",     24, eval_target_lubid_hooked_pull,     True,  True),
    ("AN_C12_Domeng_Target_Kabayo_SlamKnockback", 30, eval_target_kabayo_slam_knockback, False, False),
    ("AN_C12_Domeng_Target_Pulbos_Cough",         32, eval_target_pulbos_cough,          True,  True),
]


def get_domeng_action_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 9 C12_Domeng hero skill clips."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in DOMENG_CLIPS}


def get_shared_target_evaluators():
    """Return {action_name: (n_frames, eval_fn, is_loop)} for all 3 shared target clips portable to all 12 Youngstars."""
    return {name: (n_f, fn, loop) for name, n_f, fn, loop, _ in TARGET_CLIPS}


# ---------------------------------------------------------------------------
# Baking + Programmatic Self-QA Engine (Incl. Real Playhorse BVH Clearance Audit!)
# ---------------------------------------------------------------------------
def bake_canonical_action(arm, mesh, action_name, n_frames, eval_fn, canonical_bones=None):
    """Bake animation onto armature with quaternion sign-continuity & ZERO .scale fcurves."""
    if canonical_bones is None:
        canonical_bones = sorted(b.name for b in arm.data.bones)

    old = bpy.data.actions.get(action_name)
    if old:
        bpy.data.actions.remove(old)
    act = bpy.data.actions.new(action_name)
    act.use_fake_user = True
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act

    sk = mesh.data.shape_keys if (mesh and mesh.data.shape_keys) else None
    sk_act = None
    if sk:
        sk_name = f"SK_{action_name}"
        old_sk = bpy.data.actions.get(sk_name)
        if old_sk:
            bpy.data.actions.remove(old_sk)
        sk_act = bpy.data.actions.new(sk_name)
        sk_act.use_fake_user = True
        if sk.animation_data is None:
            sk.animation_data_create()
        sk.animation_data.action = sk_act

    saved_loc, saved_rot = arm.location.copy(), arm.rotation_euler.copy()
    arm.location = Vector((0.0, 0.0, 0.0))
    arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()

    prev_quats = {}
    for idx in range(n_frames):
        f = idx + 1
        u = idx / float(max(1, n_frames - 1))
        params = eval_fn(u)
        apply_kid_pose(arm, mesh, **params)
        for bname in canonical_bones:
            pb = arm.pose.bones.get(bname)
            if pb is None:
                continue
            q = pb.rotation_quaternion.normalized()
            if bname in prev_quats and prev_quats[bname].dot(q) < 0.0:
                q = -q
            pb.rotation_quaternion = q
            prev_quats[bname] = q.copy()
            pb.keyframe_insert("rotation_quaternion", frame=f)
            if bname == "pelvis":
                pb.keyframe_insert("location", frame=f)
        if sk:
            if "eyeBlinkLeft" in sk.key_blocks:
                sk.key_blocks["eyeBlinkLeft"].keyframe_insert("value", frame=f)
            if "eyeBlinkRight" in sk.key_blocks:
                sk.key_blocks["eyeBlinkRight"].keyframe_insert("value", frame=f)

    strip_scale_fcurves(act)
    set_bezier_handles(act)
    if sk_act:
        set_bezier_handles(sk_act)

    arm.location = saved_loc
    arm.rotation_euler = saved_rot
    bpy.context.view_layer.update()
    return act


def _extract_skirt_and_thigh_indices(mesh):
    if mesh is None or not mesh.vertex_groups:
        return [], []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    skirt_idx, thigh_idx = [], []
    for v in mesh.data.vertices:
        sk_w = sum(g.weight for g in v.groups if vg_names[g.group].startswith("skirt_"))
        th_w = sum(g.weight for g in v.groups if vg_names[g.group].startswith("thigh_"))
        if sk_w > 0.40:
            skirt_idx.append(v.index)
        elif th_w > 0.60 and sk_w < 0.05:
            thigh_idx.append(v.index)
    return skirt_idx, thigh_idx


def _extract_hair_indices(mesh):
    if mesh is None or not mesh.vertex_groups:
        return []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    return [
        v.index for v in mesh.data.vertices
        if sum(g.weight for g in v.groups if vg_names[g.group].startswith("hair_") and vg_names[g.group] != "hair_root") > 0.45
    ]


def _extract_pigtail_indices(mesh):
    if mesh is None or not mesh.vertex_groups:
        return []
    vg_names = {vg.index: vg.name for vg in mesh.vertex_groups}
    return [
        v.index for v in mesh.data.vertices
        if sum(g.weight for g in v.groups if vg_names[g.group].startswith("pigtail_") and vg_names[g.group].endswith(("_02", "_03", "_04"))) > 0.45
    ]


def _measure_hair_back_clearance(arm, mesh, eval_mesh, hair_idx):
    if not hair_idx or "spine_05" not in arm.pose.bones:
        return None
    mw = mesh.matrix_world
    pb_sp5 = arm.pose.bones["spine_05"]
    sp5_w = (arm.matrix_world @ pb_sp5.matrix).to_3x3().normalized()
    sp5_rest = (arm.matrix_world @ pb_sp5.bone.matrix_local).to_3x3().normalized()
    torso_back = ((sp5_w @ sp5_rest.inverted()) @ Vector((0.0, 1.0, 0.0))).normalized()
    sp5_pos = arm.matrix_world @ pb_sp5.head
    sp2_pos = arm.matrix_world @ arm.pose.bones["spine_02"].head

    min_back = 1.0
    for i in hair_idx:
        p = mw @ eval_mesh.vertices[i].co
        t = clamp((0.76 - p.z) / 0.24, 0.0, 1.0)
        sp_ref = lerp_vec(sp5_pos, sp2_pos, t)
        d_back = (p - sp_ref).dot(torso_back)
        if d_back < min_back:
            min_back = d_back
    return min_back


def _measure_pigtail_clearance(arm, mesh, eval_mesh, pigtail_idx):
    if not pigtail_idx or "spine_05" not in arm.pose.bones:
        return None
    mw = mesh.matrix_world
    core_spheres = []
    for bname, rad in (("neck_01", 0.044), ("spine_05", 0.064), ("spine_04", 0.068)):
        pb_c = arm.pose.bones.get(bname)
        if pb_c is not None:
            core_spheres.append((lerp_vec(arm.matrix_world @ pb_c.head, arm.matrix_world @ pb_c.tail, 0.5), rad))
    for side in ('l', 'r'):
        pb_cl = arm.pose.bones.get(f"clavicle_{side}")
        pb_ua = arm.pose.bones.get(f"upperarm_{side}")
        if pb_cl is not None:
            core_spheres.append((lerp_vec(arm.matrix_world @ pb_cl.head, arm.matrix_world @ pb_cl.tail, 0.70), 0.044))
        if pb_ua is not None:
            core_spheres.append((arm.matrix_world @ pb_ua.head, 0.046))

    worst_clr = 1.0
    for i in pigtail_idx:
        p = mw @ eval_mesh.vertices[i].co
        for sp_c, sp_r in core_spheres:
            d = (p - sp_c).length - sp_r
            if d < worst_clr:
                worst_clr = d
    return worst_clr


def _measure_skirt_clearance(arm, mesh, eval_mesh, skirt_idx, thigh_idx):
    if not skirt_idx or not thigh_idx:
        return None
    mw = mesh.matrix_world
    pel_xy = (arm.matrix_world @ arm.pose.bones["pelvis"].head).xy
    sk_pts = [mw @ eval_mesh.vertices[i].co for i in skirt_idx]
    sk_z_min = min(p.z for p in sk_pts) + 0.015
    sk_z_max = max(p.z for p in sk_pts) - 0.012
    if sk_z_max <= sk_z_min:
        return None

    n_bins = 16
    bin_r = [[] for _ in range(n_bins)]
    for p in sk_pts:
        dx = p.x - pel_xy.x
        dy = p.y - pel_xy.y
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        b = int(((ang + math.pi) / (2.0 * math.pi)) * n_bins) % n_bins
        bin_r[b].append((p.z, r))

    worst_clear = 0.20
    for i in thigh_idx:
        p = mw @ eval_mesh.vertices[i].co
        if p.z < sk_z_min or p.z > sk_z_max:
            continue
        dx = p.x - pel_xy.x
        dy = p.y - pel_xy.y
        r_th = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        b = int(((ang + math.pi) / (2.0 * math.pi)) * n_bins) % n_bins
        near_sk = [r for z, r in bin_r[b] if abs(z - p.z) < 0.016]
        if not near_sk:
            continue
        r_sk = sum(near_sk) / len(near_sk)
        worst_clear = min(worst_clear, r_sk - r_th)
    return worst_clear


def audit_horse_clearance(dom_arm, dom_mesh, horse_arm, horse_mesh, action_name, n_frames, is_charge=False):
    """
    Programmatic 3D BVH clearance audit against the REAL SK_Prop_InflatableHorse_LOD0 mesh!
    Verifies ZERO thigh, calf, foot, and torso poke-through across every frame of mounted Kabayo clips!
    """
    act = bpy.data.actions[action_name]
    dom_arm.animation_data.action = act

    # Build horse BVH once in local horse space (transform Domeng verts into horse space each frame!)
    dg = bpy.context.evaluated_depsgraph_get()
    saved_h_loc = horse_arm.location.copy()
    horse_arm.location = Vector((0.0, 0.0, 0.0))
    bpy.context.view_layer.update()
    ev_h = horse_mesh.evaluated_get(dg)
    em_h = ev_h.to_mesh()
    bm_h = bmesh.new()
    bm_h.from_mesh(em_h)
    bmesh.ops.transform(bm_h, matrix=horse_mesh.matrix_world, verts=bm_h.verts)
    bmesh.ops.triangulate(bm_h, faces=bm_h.faces)
    bm_h.normal_update()
    bvh_h = BVHTree.FromBMesh(bm_h)
    ev_h.to_mesh_clear()

    vg_names = {vg.index: vg.name for vg in dom_mesh.vertex_groups}
    leg_torso_indices = []
    for v in dom_mesh.data.vertices:
        top_g = max(v.groups, key=lambda g: g.weight) if v.groups else None
        gn = vg_names[top_g.group] if top_g else "other"
        if gn.startswith(("thigh", "calf", "foot", "ball", "pelvis", "spine")):
            leg_torso_indices.append((v.index, gn))

    max_leg_pen_mm = 0.0
    max_torso_pen_mm = 0.0
    worst_frame = 1
    ear_err_max_mm = 0.0

    for f in range(1, n_frames + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        u = (f - 1) / float(max(1, n_frames - 1))
        hz = get_kabayo_charge_horse_z(u) if is_charge else 0.0
        horse_w = HORSE_MOUNT_OFFSET + Vector((0.0, 0.0, hz))

        dg = bpy.context.evaluated_depsgraph_get()
        ev_d = dom_mesh.evaluated_get(dg)
        em_d = ev_d.to_mesh()
        mw = dom_mesh.matrix_world

        for vi, gn in leg_torso_indices:
            p_local = (mw @ em_d.vertices[vi].co) - horse_w
            loc, norm, _, _ = bvh_h.find_nearest(p_local)
            if loc is None:
                continue
            signed = (p_local - loc).dot(norm)
            if signed < 0.0:
                pen_mm = -signed * 1000.0
                if gn.startswith(("pelvis", "spine")):
                    if pen_mm > max_torso_pen_mm:
                        max_torso_pen_mm = pen_mm
                        worst_frame = f
                else:
                    if pen_mm > max_leg_pen_mm:
                        max_leg_pen_mm = pen_mm
                        worst_frame = f

        # Measure left/right palm center distance to real ear grip center!
        ear_l_w = horse_w + HORSE_EAR_L_LOCAL
        ear_r_w = horse_w + HORSE_EAR_R_LOCAL
        pl = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_l"].head,
                      dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_l"].head, 0.72)
        pr = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_r"].head,
                      dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_r"].head, 0.72)
        ear_err_max_mm = max(ear_err_max_mm, (pl - ear_l_w).length * 1000.0, (pr - ear_r_w).length * 1000.0)
        ev_d.to_mesh_clear()

    bm_h.free()
    horse_arm.location = saved_h_loc
    bpy.context.view_layer.update()

    print(
        f"  [HORSE-BVH] {action_name:34s} | legPen={max_leg_pen_mm:4.1f}mm | "
        f"torsoPen={max_torso_pen_mm:4.1f}mm (worst f{worst_frame}) | palmToEarCenter={ear_err_max_mm:4.1f}mm"
    )
    assert max_leg_pen_mm <= 6.0, f"FAIL: {action_name} thigh/calf clipped playhorse by {max_leg_pen_mm:.1f}mm (f{worst_frame})!"
    assert max_torso_pen_mm <= 4.0, f"FAIL: {action_name} torso clipped playhorse by {max_torso_pen_mm:.1f}mm (f{worst_frame})!"
    return dict(leg_pen_mm=round(max_leg_pen_mm, 1), torso_pen_mm=round(max_torso_pen_mm, 1), palm_to_ear_mm=round(ear_err_max_mm, 1))


def audit_action(arm, mesh, action_name, n_frames, is_loop, check_all_grounded, canonical_bones, eval_fn):
    act = bpy.data.actions[action_name]
    scale_fc = 0
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                for fc in bag.fcurves:
                    if fc.data_path.endswith(".scale"):
                        scale_fc += 1

    saved_loc = arm.location.copy()
    arm.location = Vector((0.0, 0.0, 0.0))
    arm.animation_data.action = act

    skirt_idx, thigh_idx = _extract_skirt_and_thigh_indices(mesh)
    hair_idx = _extract_hair_indices(mesh)
    pigtail_idx = _extract_pigtail_indices(mesh)

    def snapshot_heads(frame):
        bpy.context.scene.frame_set(frame)
        bpy.context.view_layer.update()
        return {bn: (arm.matrix_world @ arm.pose.bones[bn].head).copy() for bn in canonical_bones if bn in arm.pose.bones}

    seam_max = 0.0
    if is_loop:
        h1 = snapshot_heads(1)
        hN = snapshot_heads(n_frames)
        seam_max = max((h1[b] - hN[b]).length for b in h1)

    max_wrist_twist_deg = 0.0
    min_knee_bend_deg = 180.0
    max_knee_angle_deg = 0.0
    max_elbow_angle_deg = 0.0
    standing_min_z_err = 0.0
    worst_floor_pen = 0.0
    worst_pen_frame = 1
    max_skirt_seg_deg = 0.0
    min_skirt_clear_m = None
    min_hair_back_m = None
    max_hair_seg_deg = 0.0
    min_pigtail_clr_m = None
    max_pigtail_seg_deg = 0.0

    for f in range(1, n_frames + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()

        for hname in ("hand_l", "hand_r"):
            pb = arm.pose.bones[hname]
            q = pb.rotation_quaternion.normalized()
            tw_len = math.hypot(q.w, q.y)
            if tw_len > 1e-6:
                tw_ang = 2.0 * math.degrees(math.atan2(abs(q.y), abs(q.w)))
                max_wrist_twist_deg = max(max_wrist_twist_deg, tw_ang)

        for side in ('l', 'r'):
            p_th = arm.matrix_world @ arm.pose.bones[f"thigh_{side}"].head
            p_cf = arm.matrix_world @ arm.pose.bones[f"calf_{side}"].head
            p_ft = arm.matrix_world @ arm.pose.bones[f"foot_{side}"].head
            v1 = (p_th - p_cf).normalized()
            v2 = (p_ft - p_cf).normalized()
            ang = math.degrees(math.acos(clamp(v1.dot(v2), -1.0, 1.0)))
            min_knee_bend_deg = min(min_knee_bend_deg, ang)
            max_knee_angle_deg = max(max_knee_angle_deg, ang)

            p_ua = arm.matrix_world @ arm.pose.bones[f"upperarm_{side}"].head
            p_la = arm.matrix_world @ arm.pose.bones[f"lowerarm_{side}"].head
            p_hd = arm.matrix_world @ arm.pose.bones[f"hand_{side}"].head
            e1 = (p_ua - p_la).normalized()
            e2 = (p_hd - p_la).normalized()
            e_ang = math.degrees(math.acos(clamp(e1.dot(e2), -1.0, 1.0)))
            max_elbow_angle_deg = max(max_elbow_angle_deg, e_ang)

        for pb in arm.pose.bones:
            if pb.name.startswith("skirt_") and pb.name != "skirt_root":
                max_skirt_seg_deg = max(max_skirt_seg_deg, math.degrees(pb.rotation_quaternion.normalized().angle))
            elif pb.name.startswith("hair_") and pb.name != "hair_root":
                max_hair_seg_deg = max(max_hair_seg_deg, math.degrees(pb.rotation_quaternion.normalized().angle))
            elif pb.name.startswith("pigtail_") and not pb.name.endswith("_root"):
                max_pigtail_seg_deg = max(max_pigtail_seg_deg, math.degrees(pb.rotation_quaternion.normalized().angle))

        u = (f - 1) / float(max(1, n_frames - 1))
        params = eval_fn(u)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        em = ev.to_mesh()
        min_z = min((mesh.matrix_world @ v.co).z for v in em.vertices)
        clr = _measure_skirt_clearance(arm, mesh, em, skirt_idx, thigh_idx)
        if clr is not None:
            min_skirt_clear_m = clr if min_skirt_clear_m is None else min(min_skirt_clear_m, clr)
        h_bk = _measure_hair_back_clearance(arm, mesh, em, hair_idx)
        if h_bk is not None:
            min_hair_back_m = h_bk if min_hair_back_m is None else min(min_hair_back_m, h_bk)
        pt_clr = _measure_pigtail_clearance(arm, mesh, em, pigtail_idx)
        if pt_clr is not None:
            min_pigtail_clr_m = pt_clr if min_pigtail_clr_m is None else min(min_pigtail_clr_m, pt_clr)
        ev.to_mesh_clear()

        if min_z < worst_floor_pen:
            worst_floor_pen = min_z
            worst_pen_frame = f

        is_flat_stand = (
            params.get("air_lift_z", 0.0) <= 0.002 and (
                (params.get("foot_l_z", 0.0) <= 0.008 and abs(params.get("foot_l_pitch", 0.0)) < 18.0)
                or (params.get("foot_r_z", 0.0) <= 0.008 and abs(params.get("foot_r_pitch", 0.0)) < 18.0)
            )
        )
        if check_all_grounded or is_flat_stand:
            standing_min_z_err = max(standing_min_z_err, abs(min_z))

    arm.location = saved_loc
    bpy.context.view_layer.update()

    extra_str = ""
    if max_skirt_seg_deg > 0.0:
        extra_str += f" | skSeg={max_skirt_seg_deg:4.1f}d"
    if min_skirt_clear_m is not None:
        extra_str += f" | skClr={min_skirt_clear_m*1000.0:+5.1f}mm"
    if min_hair_back_m is not None:
        extra_str += f" | hairBk={min_hair_back_m*1000.0:+5.1f}mm | hSeg={max_hair_seg_deg:4.1f}d"
    if min_pigtail_clr_m is not None:
        extra_str += f" | pigClr={min_pigtail_clr_m*1000.0:+5.1f}mm | pSeg={max_pigtail_seg_deg:4.1f}d"

    print(
        f"  [QA] {action_name:42s} | {n_frames:2d}f | sc={scale_fc} | seam={seam_max:.6f}m | "
        f"wrTw={max_wrist_twist_deg:4.1f}d | elbMax={max_elbow_angle_deg:5.1f}d | "
        f"knee=[{min_knee_bend_deg:5.1f},{max_knee_angle_deg:5.1f}]d | "
        f"sole={standing_min_z_err:.4f}m | minZ={worst_floor_pen:+.4f}m(f{worst_pen_frame}){extra_str}"
    )
    assert scale_fc == 0, f"FAIL: {action_name} has {scale_fc} .scale fcurves!"
    if is_loop:
        assert seam_max < 1e-4, f"FAIL: {action_name} loop seam {seam_max:.6f}m >= 1e-4!"
    assert max_wrist_twist_deg <= 68.0, f"FAIL: {action_name} wrist twist {max_wrist_twist_deg:.1f}d > 68d!"
    assert standing_min_z_err <= 0.015, f"FAIL: {action_name} standing sole err {standing_min_z_err:.4f}m > 0.015m!"
    assert worst_floor_pen >= -0.008, f"FAIL: {action_name} floor penetration {worst_floor_pen:+.4f}m (f{worst_pen_frame}) < -0.008m!"
    assert max_knee_angle_deg < 179.0, f"FAIL: {action_name} knee hyperextension {max_knee_angle_deg:.1f}d!"
    assert max_elbow_angle_deg < 179.0, f"FAIL: {action_name} elbow hyperextension {max_elbow_angle_deg:.1f}d!"
    if max_skirt_seg_deg > 0.0:
        assert max_skirt_seg_deg <= 42.0, f"FAIL: {action_name} skirt segment angle {max_skirt_seg_deg:.1f}d > 42d!"
    if min_hair_back_m is not None:
        assert min_hair_back_m >= 0.002, f"FAIL: {action_name} hair clipped forward ({min_hair_back_m*1000.0:+.1f}mm < +2mm)!"
    if min_pigtail_clr_m is not None:
        assert min_pigtail_clr_m >= 0.002, f"FAIL: {action_name} pigtail clipped ({min_pigtail_clr_m*1000.0:+.1f}mm < +2mm)!"
        assert max_pigtail_seg_deg <= 44.0, f"FAIL: {action_name} pigtail segment kink {max_pigtail_seg_deg:.1f}d > 44d!"

    return dict(
        action=action_name, frames=n_frames, is_loop=is_loop, scale_fcurves=scale_fc,
        seam_m=round(seam_max, 6), max_wrist_twist_deg=round(max_wrist_twist_deg, 1),
        max_elbow_angle_deg=round(max_elbow_angle_deg, 1),
        min_knee_angle_deg=round(min_knee_bend_deg, 1), max_knee_angle_deg=round(max_knee_angle_deg, 1),
        standing_min_z_err=round(standing_min_z_err, 4), worst_floor_pen=round(worst_floor_pen, 4),
        max_skirt_seg_deg=round(max_skirt_seg_deg, 1),
        min_skirt_clear_mm=round(min_skirt_clear_m * 1000.0, 1) if min_skirt_clear_m is not None else None,
        min_hair_back_mm=round(min_hair_back_m * 1000.0, 1) if min_hair_back_m is not None else None,
        min_pigtail_clr_mm=round(min_pigtail_clr_m * 1000.0, 1) if min_pigtail_clr_m is not None else None,
    )


# ---------------------------------------------------------------------------
# Stylized Filipino Showcase Props for C12_Domeng QA Contact Sheet (COL_Props_Domeng)
#   1. REAL Inflatable Playhorse (SK_Prop_InflatableHorse_LOD0 + ARM_InflatableHorse)
#   2. Thick Braided Abaca Tug-of-War Rope (Hero Heave + Target Waist-Cinched Lasso)
#   3. Giant Filipino Baby-Powder Bottle + Billowing White Talcum Cloud (Hero Ult + Target Cough)
# ---------------------------------------------------------------------------
def get_or_create_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def link_exclusively(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def make_principled_mat(name, base_color, roughness=0.45, metallic=0.0, coat=0.0, emission_color=None, emission_strength=0.0, alpha=1.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Alpha" in bsdf.inputs and alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(mat, "surface_render_method"):
            mat.surface_render_method = 'BLENDED'
    if emission_color is not None and emission_strength > 0.0 and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _add_tube_along_points(bm, pts, radius, segs=10, mat_idx=0, closed=False, twist_ribs=False):
    n = len(pts)
    if n < 2:
        return
    rings = []
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if t.length < 1e-6:
            t = Vector((0.0, 0.0, 1.0))
        ref = Vector((0.0, 0.0, 1.0)) if abs(t.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u_ax = t.cross(ref).normalized()
        v_ax = t.cross(u_ax).normalized()
        ring = []
        for j in range(segs):
            a = 2.0 * math.pi * j / segs
            r_eff = radius * (1.0 + 0.14 * math.sin(3.0 * a + i * 0.95)) if twist_ribs else radius
            co = p + (u_ax * math.cos(a) + v_ax * math.sin(a)) * r_eff
            ring.append(bm.verts.new(co))
        rings.append(ring)

    count = n if closed else n - 1
    for i in range(count):
        ni = (i + 1) % n
        for j in range(segs):
            nj = (j + 1) % segs
            f = bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
            f.smooth = True
            f.material_index = mat_idx
    if not closed:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.material_index = mat_idx
        f1 = bm.faces.new(rings[-1])
        f1.material_index = mat_idx


def _add_puff_sphere(bm, center, radius, scale_xyz=(1.0, 1.0, 1.0), mat_idx=0):
    m = Matrix.Translation(center) @ Matrix.Diagonal((scale_xyz[0], scale_xyz[1], scale_xyz[2], 1.0))
    ret = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius, matrix=m)
    for v in ret["verts"]:
        for f in v.link_faces:
            f.smooth = True
            f.material_index = mat_idx


def _add_cloud_cluster(bm, center, radius, mat_core=0, mat_mist=1, stretch=(1.0, 1.0, 1.0)):
    """Build an organic 5-lobe smooth billowing talcum powder cloud cluster (never a lonely geometric sphere!)."""
    lobes = [
        (Vector(( 0.00,  0.00,  0.00)), 1.00, mat_core),
        (Vector(( 0.56, -0.18,  0.14)), 0.72, mat_mist),
        (Vector((-0.54, -0.12, -0.10)), 0.76, mat_mist),
        (Vector(( 0.14,  0.24,  0.48)), 0.64, mat_core),
        (Vector((-0.20, -0.32,  0.34)), 0.58, mat_mist),
    ]
    for off, rs, mi in lobes:
        p = center + Vector((off.x * radius * stretch[0], off.y * radius * stretch[1], off.z * radius * stretch[2]))
        _add_puff_sphere(bm, p, radius * rs, scale_xyz=stretch, mat_idx=mi)


def append_real_inflatable_horse(col_props):
    """Append the ACTUAL SK_Prop_InflatableHorse_LOD0 + ARM_InflatableHorse from inflatable_playhorse.blend!"""
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(HORSE_BLEND, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in ("SK_Prop_InflatableHorse_LOD0", "ARM_InflatableHorse")]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_props)
        o.hide_viewport = False
        o.hide_render = False
    horse_arm  = next(o for o in new_objs if o.type == 'ARMATURE')
    horse_mesh = next(o for o in new_objs if o.type == 'MESH')
    horse_arm.location = HORSE_MOUNT_OFFSET.copy()
    horse_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    return horse_arm, horse_mesh


def build_dynamic_mesh_prop(name, col_props, materials):
    me = bpy.data.meshes.new(name)
    for m in materials:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    link_exclusively(ob, col_props)
    return ob


def build_giant_pulbos_bottle(col_props):
    """
    Build Domeng's iconic giant Filipino baby-powder shaker bottle (Johnson's / Tender Care inspired!):
    Rounded white oval talcum bottle (235 mm tall), classic sky-blue twist sifter cap, pastel blue & sunny gold label!
    Origin sits squarely at bottle center so both hands frame it cleanly high overhead!
    """
    mat_white = make_principled_mat("MAT_Pulbos_BottleWhite", (0.97, 0.98, 0.99), roughness=0.22, coat=0.55)
    mat_blue  = make_principled_mat("MAT_Pulbos_SkyCap",      (0.24, 0.68, 0.96), roughness=0.25, coat=0.45)
    mat_label = make_principled_mat("MAT_Pulbos_LabelBlue",   (0.54, 0.84, 0.98), roughness=0.35, coat=0.20)
    mat_gold  = make_principled_mat("MAT_Pulbos_LabelGold",   (0.98, 0.76, 0.18), roughness=0.30, coat=0.30)

    root = bpy.data.objects.new("PROP_Pulbos_Bottle_Root", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.04
    link_exclusively(root, col_props)

    bm = bmesh.new()
    # Lathe oval bottle profile along Z from -0.115 to +0.120 m (height = 0.235 m)
    profile = [
        # (z, rx, ry, mat_idx)
        (-0.115, 0.042, 0.030, 0),
        (-0.106, 0.054, 0.037, 0),
        (-0.075, 0.056, 0.038, 0),
        (-0.055, 0.057, 0.039, 2),   # pastel sky-blue front label band!
        ( 0.015, 0.057, 0.039, 2),
        ( 0.025, 0.056, 0.038, 3),   # sunny gold accent ribbon!
        ( 0.038, 0.055, 0.037, 0),
        ( 0.068, 0.044, 0.032, 0),   # curved shoulders!
        ( 0.084, 0.028, 0.024, 0),   # bottle neck
        ( 0.086, 0.030, 0.026, 1),   # sky-blue twist sifter cap!
        ( 0.114, 0.029, 0.025, 1),
        ( 0.120, 0.023, 0.020, 1),
    ]
    segs = 20
    rings = []
    for z, rx, ry, _ in profile:
        ring = []
        for j in range(segs):
            a = 2.0 * math.pi * j / segs
            ring.append(bm.verts.new((rx * math.cos(a), ry * math.sin(a), z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        m_idx = profile[i][3]
        for j in range(segs):
            nj = (j + 1) % segs
            f = bm.faces.new((rings[i][j], rings[i][nj], rings[i + 1][nj], rings[i + 1][j]))
            f.smooth = True
            f.material_index = m_idx
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_bot.material_index = 0
    f_top = bm.faces.new(rings[-1])
    f_top.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SM_Prop_Pulbos_Bottle")
    bm.to_mesh(me)
    bm.free()
    for m in (mat_white, mat_blue, mat_label, mat_gold):
        me.materials.append(m)
    ob = bpy.data.objects.new("SM_Prop_Pulbos_Bottle", me)
    link_exclusively(ob, col_props)
    ob.parent = root
    return root


def update_hero_lubid_rope(rope_obj, dom_arm):
    """Build thick braided Filipino abaca tug-of-war rope running HORIZONTALLY forward through BOTH of Domeng's fists!"""
    pl = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_l"].head,
                  dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_l"].head, 0.65)
    pr = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_r"].head,
                  dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_r"].head, 0.65)
    # True horizontal tug-of-war pull axis heading straight forward down the barangay street (-Y)!
    fwd_horiz = Vector((0.04, -1.00, -0.02)).normalized()

    bm = bmesh.new()
    # Loose trailing abaca tail looping naturally behind Domeng's right hip down to a coil on the concrete!
    p_back1 = pr + Vector((-0.07, 0.14, -0.09))
    p_back2 = Vector((p_back1.x - 0.06, p_back1.y + 0.16, 0.16))
    p_back3 = Vector((p_back2.x - 0.04, p_back2.y + 0.12, 0.015))
    pts_main = [p_back3, p_back2, p_back1, pr]
    for k in range(1, 5):
        pts_main.append(lerp_vec(pr, pl, k / 4.0))
    # Taut horizontal line shooting cleanly forward down the street toward the hooked opponent!
    for k in range(1, 16):
        pts_main.append(pl + fwd_horiz * (0.095 * k))
    _add_tube_along_points(bm, pts_main, radius=LUBID_ROPE_RAD * 1.08, segs=12, mat_idx=0, closed=False, twist_ribs=True)

    # Classic Filipino Hilahang Lubid BRIGHT RED CLOTH CENTER MARKER with two fluttering ribbon tails!
    p_flag = pl + fwd_horiz * 0.28
    flag_pts_a = [
        p_flag + Vector((0.0, 0.0, 0.012)),
        p_flag + Vector((0.018,  0.022, -0.042)),
        p_flag + Vector((0.032,  0.056, -0.106)),
        p_flag + Vector((0.042,  0.098, -0.142)),
    ]
    flag_pts_b = [
        p_flag + Vector((0.0, 0.0, 0.010)),
        p_flag + Vector((-0.016, 0.018, -0.048)),
        p_flag + Vector((-0.028, 0.046, -0.112)),
        p_flag + Vector((-0.036, 0.082, -0.150)),
    ]
    _add_tube_along_points(bm, flag_pts_a, radius=11.0 * MM, segs=8, mat_idx=1, closed=False)
    _add_tube_along_points(bm, flag_pts_b, radius=9.8 * MM, segs=8, mat_idx=1, closed=False)
    _add_tube_along_points(bm, [p_flag - fwd_horiz * 0.028, p_flag + fwd_horiz * 0.028], radius=16.5 * MM, segs=10, mat_idx=1, closed=False)

    # Coiled spare abaca rope resting cleanly on concrete behind Domeng's back foot!
    coil_c = Vector((p_back3.x - 0.05, p_back3.y + 0.06, LUBID_ROPE_RAD))
    for r_c, z_off in ((0.092, 0.0), (0.070, 0.015)):
        c_pts = [coil_c + Vector((r_c * math.cos(2 * math.pi * i / 20), r_c * math.sin(2 * math.pi * i / 20), z_off)) for i in range(20)]
        _add_tube_along_points(bm, c_pts, radius=LUBID_ROPE_RAD * 0.92, segs=8, mat_idx=0, closed=True, twist_ribs=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(rope_obj.data)
    bm.free()
    rope_obj.data.update()


def place_pulbos_bottle_and_cloud(bottle_root, cloud_obj, dom_arm):
    """Seat giant baby-powder bottle cleanly HIGH OVERHEAD above Domeng's beaming face + organic billowing talcum clouds!"""
    pl = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_l"].head,
                  dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_l"].head, 0.55)
    pr = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_r"].head,
                  dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_r"].head, 0.55)
    mid = lerp_vec(pl, pr, 0.5)

    # Tilt bottle dynamically overhead so its sky-blue sifter cap aims outward-down-right spraying talcum powder!
    cap_dir = Vector((-0.68, -0.34, -0.65)).normalized()
    x_ax = cap_dir.cross(Vector((0.0, 1.0, 0.0))).normalized()
    y_ax = cap_dir.cross(x_ax).normalized()
    rot_m = Matrix((x_ax, y_ax, cap_dir)).transposed()

    # Keep bottle elevated cleanly above his smiling head right between his raised overhead palms!
    bottle_root.location = mid + Vector((0.0, -0.008, 0.062))
    bottle_root.rotation_euler = rot_m.to_euler('XYZ')
    bottle_root.scale = Vector((1.0, 1.0, 1.0))

    # Build organic multi-lobe cottony white baby-powder puffs cascading out of the sky-blue sifter cap!
    cap_tip = bottle_root.location + cap_dir * 0.132
    bm = bmesh.new()
    # Stream of soft billowing talcum clouds pouring right out of the sifter cap!
    _add_cloud_cluster(bm, cap_tip + cap_dir * 0.07, 0.036, mat_core=0, mat_mist=1, stretch=(1.1, 1.0, 0.9))
    _add_cloud_cluster(bm, cap_tip + cap_dir * 0.19, 0.056, mat_core=0, mat_mist=1, stretch=(1.2, 1.0, 0.9))
    _add_cloud_cluster(bm, cap_tip + cap_dir * 0.34 + Vector((-0.02, -0.02, -0.05)), 0.072, mat_core=1, mat_mist=1, stretch=(1.3, 1.1, 0.85))
    # Fluffy billowing talcum mist clusters framing the sides & floor (leaving Domeng's torso & face 100% crisp!)
    _add_cloud_cluster(bm, Vector(( 0.34, -0.08, 0.86)), 0.052, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.9))
    _add_cloud_cluster(bm, Vector((-0.38, -0.12, 0.56)), 0.062, mat_core=1, mat_mist=1, stretch=(1.2, 1.1, 0.9))
    _add_cloud_cluster(bm, Vector(( 0.36, -0.10, 0.44)), 0.054, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.85))
    _add_cloud_cluster(bm, Vector((-0.34, -0.16, 0.14)), 0.068, mat_core=1, mat_mist=1, stretch=(1.5, 1.2, 0.55))
    _add_cloud_cluster(bm, Vector(( 0.33, -0.14, 0.12)), 0.062, mat_core=1, mat_mist=1, stretch=(1.5, 1.2, 0.55))
    # Tiny bright talcum powder dust sparkles drifting near the cap spray!
    for p_mote, r_m in (
        (cap_tip + Vector((-0.08, -0.04,  0.03)), 0.011),
        (cap_tip + Vector(( 0.04, -0.06, -0.04)), 0.010),
        (cap_tip + Vector((-0.14, -0.08, -0.12)), 0.013),
        (Vector(( 0.22, -0.14, 0.92)),            0.010),
        (Vector((-0.24, -0.18, 0.74)),            0.012),
    ):
        _add_puff_sphere(bm, p_mote, r_m, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cloud_obj.data)
    bm.free()
    cloud_obj.data.update()


def update_target_waist_lasso(lasso_obj, wit_arm):
    """Build thick braided abaca tug-of-war rope cinched snugly around witness's waist & between frantic hands!"""
    sp1 = wit_arm.matrix_world @ wit_arm.pose.bones["spine_01"].head
    sp2 = wit_arm.matrix_world @ wit_arm.pose.bones["spine_02"].head
    waist_c = lerp_vec(sp1, sp2, 0.55)
    sp_m = (wit_arm.matrix_world @ wit_arm.pose.bones["spine_02"].matrix).to_3x3().normalized()
    sp_rest = (wit_arm.matrix_world @ wit_arm.pose.bones["spine_02"].bone.matrix_local).to_3x3().normalized()
    td = sp_m @ sp_rest.inverted()
    t_left = (td @ Vector((1.0, 0.0, 0.0))).normalized()
    t_fwd  = (td @ Vector((0.0, -1.0, 0.0))).normalized()

    pl = lerp_vec(wit_arm.matrix_world @ wit_arm.pose.bones["hand_l"].head,
                  wit_arm.matrix_world @ wit_arm.pose.bones["middle_02_l"].head, 0.65)
    pr = lerp_vec(wit_arm.matrix_world @ wit_arm.pose.bones["hand_r"].head,
                  wit_arm.matrix_world @ wit_arm.pose.bones["middle_02_r"].head, 0.65)
    hands_mid = lerp_vec(pl, pr, 0.5)

    bm = bmesh.new()
    # Snug braided lasso cinch loop wrapping around the victim's waist!
    rx, ry = 0.124, 0.116
    loop_pts = []
    for i in range(24):
        a = 2.0 * math.pi * i / 24
        p = waist_c + t_left * (rx * math.cos(a)) + t_fwd * (ry * math.sin(a))
        loop_pts.append(p)
    _add_tube_along_points(bm, loop_pts, radius=LUBID_ROPE_RAD * 0.92, segs=10, mat_idx=0, closed=True, twist_ribs=True)

    # Big red-wrapped lasso knot right at front waist -> taut rope running straight through both tugging hands forward!
    p_knot = waist_c + t_fwd * ry
    _add_puff_sphere(bm, p_knot, 0.024, scale_xyz=(1.2, 0.95, 1.1), mat_idx=1)

    taut_dir = (hands_mid - p_knot)
    taut_dir.z = max(-0.08, taut_dir.z)
    taut_dir.normalize()
    pull_pts = [p_knot, lerp_vec(p_knot, hands_mid, 0.5), hands_mid]
    for k in range(1, 14):
        pull_pts.append(hands_mid + Vector((taut_dir.x * 0.15, -1.0, 0.04)).normalized() * (0.09 * k))
    _add_tube_along_points(bm, pull_pts, radius=LUBID_ROPE_RAD, segs=10, mat_idx=0, closed=False, twist_ribs=True)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(lasso_obj.data)
    bm.free()
    lasso_obj.data.update()


def update_target_pulbos_cloud(cloud_obj, wit_arm):
    """Build organic multi-lobe billowing white talcum powder clouds swirling around coughing witness (face & hands 100% clear!)."""
    bx = wit_arm.location.x
    hr = wit_arm.matrix_world @ wit_arm.pose.bones["hand_r"].head

    bm = bmesh.new()
    # Organic billowing talcum mist clusters pushed sideways by Oriang's fanning right hand!
    _add_cloud_cluster(bm, hr + Vector((-0.115, -0.045,  0.045)), 0.048, mat_core=0, mat_mist=1, stretch=(1.2, 1.0, 0.85))
    _add_cloud_cluster(bm, hr + Vector((-0.195, -0.010, -0.045)), 0.056, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.90))
    _add_cloud_cluster(bm, Vector((bx + 0.27, -0.14, 0.80)),      0.048, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.90))
    _add_cloud_cluster(bm, Vector((bx - 0.34, -0.08, 0.50)),      0.058, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.85))
    _add_cloud_cluster(bm, Vector((bx + 0.32, -0.10, 0.38)),      0.054, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.85))
    # Soft rolling ground talcum cloud clusters flanking her feet!
    _add_cloud_cluster(bm, Vector((bx - 0.30, -0.16, 0.11)),      0.064, mat_core=1, mat_mist=1, stretch=(1.4, 1.1, 0.55))
    _add_cloud_cluster(bm, Vector((bx + 0.30, -0.18, 0.10)),      0.060, mat_core=1, mat_mist=1, stretch=(1.4, 1.1, 0.55))
    # Bright talcum dust motes fanned sideways in the sunlit air!
    for p_mote, r_m in (
        (hr + Vector((-0.05, -0.07,  0.02)), 0.011),
        (hr + Vector((-0.10, -0.06,  0.08)), 0.012),
        (Vector((bx + 0.18, -0.20, 0.72)),   0.012),
        (Vector((bx - 0.18, -0.24, 0.64)),   0.011),
    ):
        _add_puff_sphere(bm, p_mote, r_m, mat_idx=0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(cloud_obj.data)
    bm.free()
    cloud_obj.data.update()


def set_hierarchy_visible(root_obj, visible):
    if root_obj is None:
        return
    root_obj.hide_viewport = not visible
    root_obj.hide_render = not visible
    for ch in root_obj.children:
        set_hierarchy_visible(ch, visible)


# ---------------------------------------------------------------------------
# Studio Barangay Sunlight Stage & EEVEE 2x3 QA Contact Sheet Renderer
# ---------------------------------------------------------------------------
def setup_studio_stage_and_lighting():
    col_stage = get_or_create_collection("COL_Stage_Lighting")

    old_floor = bpy.data.objects.get("SM_Showcase_Floor")
    if old_floor:
        bpy.data.objects.remove(old_floor, do_unlink=True)
    me = bpy.data.meshes.new("SM_Showcase_Floor")
    s = 18.0
    me.from_pydata([(-s, -s, 0.0), (s, -s, 0.0), (s, s, 0.0), (-s, s, 0.0)], [], [(0, 1, 2, 3)])
    me.update()
    floor = bpy.data.objects.new("SM_Showcase_Floor", me)
    link_exclusively(floor, col_stage)

    mat_f = bpy.data.materials.new("MAT_Showcase_Concrete")
    nt = mat_f.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 64.0
    checker.inputs["Color1"].default_value = (0.42, 0.43, 0.45, 1.0)
    checker.inputs["Color2"].default_value = (0.35, 0.36, 0.39, 1.0)
    nt.links.new(tex_coord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    floor.data.materials.append(mat_f)

    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("WLD_KALYEAH_Barangay")
        bpy.context.scene.world = world
    wnt = world.node_tree
    wnt.nodes.clear()
    wout = wnt.nodes.new("ShaderNodeOutputWorld")
    wbg = wnt.nodes.new("ShaderNodeBackground")
    wbg.inputs["Color"].default_value = (0.48, 0.72, 0.96, 1.0)
    wbg.inputs["Strength"].default_value = 0.92
    wnt.links.new(wbg.outputs["Background"], wout.inputs["Surface"])

    def add_light(name, ltype, energy, color, loc, rot_deg, size=2.0):
        ld = bpy.data.lights.new(name, type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == 'AREA':
            ld.size = size
        elif ltype == 'SUN':
            ld.angle = deg(3.5)
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = Euler(tuple(deg(a) for a in rot_deg), 'XYZ')
        link_exclusively(lo, col_stage)
        return lo

    add_light("LGT_Sun_Key",  'SUN',  3.5, (1.00, 0.95, 0.86), ( 2.2, -3.2, 5.0), ( 46.0,  16.0, -28.0))
    add_light("LGT_Fill_Sky", 'AREA', 105.0, (0.80, 0.91, 1.00), (-3.0, -2.5, 2.3), ( 68.0,   0.0, -52.0), size=3.6)
    add_light("LGT_Rim_Back", 'AREA',  90.0, (1.00, 0.93, 0.80), ( 0.8,  3.2, 2.5), (-62.0,   0.0,   8.0), size=2.8)

    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.fps = FPS
    sc.render.fps_base = 1.0
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    sc.view_settings.exposure = 0.10


_FONT_5X7 = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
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
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '+': ["00000","00100","00100","11111","00100","00100","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    ':': ["00000","00100","00100","00000","00100","00100","00000"],
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}


def draw_label_bar(img_rgba, text, scale=2):
    """Overlay crisp dark header banner + bold white label text + Domeng's abaca-gold to playhorse-green & pulbos-white accent strip."""
    h, w, _ = img_rgba.shape
    bar_h = 38
    bg = np.array([0.07, 0.11, 0.13, 1.0], dtype=np.float32)
    img_rgba[h - bar_h:h, :, :3] = img_rgba[h - bar_h:h, :, :3] * 0.22 + bg[:3] * 0.78
    img_rgba[h - bar_h:h, :, 3] = 1.0
    # Signature Domeng fiesta-green -> abaca-gold -> baby-powder sky-blue accent!
    t = np.linspace(0.0, 1.0, w, dtype=np.float32)
    r_col = np.clip(0.24 * (1.0 - t) + 0.94 * t, 0.0, 1.0)
    g_col = np.clip(0.84 * (1.0 - t) + 0.78 * t, 0.0, 1.0)
    b_col = np.clip(0.32 * (1.0 - t) + 0.96 * t, 0.0, 1.0)
    img_rgba[h - bar_h:h - bar_h + 2, :, 0] = r_col
    img_rgba[h - bar_h:h - bar_h + 2, :, 1] = g_col
    img_rgba[h - bar_h:h - bar_h + 2, :, 2] = b_col

    s = text.upper()
    char_w = 6 * scale
    if len(s) * char_w > w - 16:
        scale = max(1, scale - 1)
        char_w = 6 * scale
    x0 = 12
    y_top = h - 10
    for ch in s:
        glyph = _FONT_5X7.get(ch, _FONT_5X7[' '])
        for r_i, row_str in enumerate(glyph):
            for c_i, bit in enumerate(row_str):
                if bit == '1':
                    yy0 = y_top - (r_i + 1) * scale
                    yy1 = y_top - r_i * scale
                    xx0 = x0 + c_i * scale
                    xx1 = xx0 + scale
                    if 0 <= yy0 and yy1 <= h and 0 <= xx0 and xx1 <= w:
                        img_rgba[yy0:yy1, xx0:xx1, :3] = 0.98
        x0 += char_w
    img_rgba[:2, :, :3] = 0.10
    img_rgba[-2:, :, :3] = 0.10
    img_rgba[:, :2, :3] = 0.10
    img_rgba[:, -2:, :3] = 0.10


def append_witness_kid(kid, blend_path, stage_x, col_target):
    """Append a clean Youngstar witness (LOD0 + waist rope + ammo pouch) at X=stage_x for Target QA panels."""
    want = {
        f"{kid}_Armature", f"{kid}_LOD0",
        f"SM_WaistRope_{kid}_LOD0", "SOCKET_AmmoPouch_R", "SM_Prop_AmmoPouch_LOD0",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n in want]
    new_objs = [o for o in bpy.data.objects if o not in before]
    for o in new_objs:
        link_exclusively(o, col_target)
        o.hide_viewport = False
        o.hide_render = False
    w_arm  = next(o for o in new_objs if o.type == 'ARMATURE' and kid in o.name)
    w_mesh = next(o for o in new_objs if o.type == 'MESH' and f"{kid}_LOD0" in o.name)
    w_arm.location = Vector((stage_x, 0.0, 0.0))
    w_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    bpy.context.view_layer.update()
    return w_arm, w_mesh, new_objs


def render_qa_contact_sheet(dom_arm, dom_mesh, props_dict, out_png=QA_BRAIN_PNG):
    """Render sunlit 2x3 EEVEE QA contact sheet covering all 6 required Domeng hero & target panels."""
    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_wit   = get_or_create_collection("COL_Witness_Temp")

    # Append 2 clean witnesses:
    #   Panel 5: C09_Manoy -> Target_Lubid_HookedPull (f10)
    #   Panel 6: C05_Oriang (skirted 3-seg + hip bag!) -> Target_Pulbos_Cough (f14)
    wit1_arm, wit1_mesh, wit1_objs = append_witness_kid("C09_Manoy",  MANOY_BLEND,  WITNESS_LUBID_X,  col_wit)
    wit2_arm, wit2_mesh, wit2_objs = append_witness_kid("C05_Oriang", ORIANG_BLEND, WITNESS_PULBOS_X, col_wit)
    wb1 = sorted(b.name for b in wit1_arm.data.bones)
    wb2 = sorted(b.name for b in wit2_arm.data.bones)
    wit1_act = bake_canonical_action(wit1_arm, wit1_mesh, "_TMP_WIT_LUBID_PULL",  24, eval_target_lubid_hooked_pull, wb1)
    wit2_act = bake_canonical_action(wit2_arm, wit2_mesh, "_TMP_WIT_PULBOS_COUGH", 32, eval_target_pulbos_cough,      wb2)
    wit1_arm.animation_data.action = wit1_act
    wit2_arm.animation_data.action = wit2_act

    cam_data = bpy.data.cameras.new("CAM_Domeng_QA")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new("CAM_Domeng_QA", cam_data)
    link_exclusively(cam_obj, col_stage)

    sc = bpy.context.scene
    sc.camera = cam_obj
    pw, ph = 640, 480
    sc.render.resolution_x = pw
    sc.render.resolution_y = ph
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    if hasattr(sc.render.image_settings, "media_type"):
        sc.render.image_settings.media_type = 'IMAGE'
    sc.eevee.taa_render_samples = 24

    def aim_cam(loc, target):
        cam_obj.location = Vector(loc)
        d = Vector(target) - cam_obj.location
        cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    horse_arm   = props_dict["horse_arm"]
    lubid_rope  = props_dict["lubid_rope"]
    pulbos_bot  = props_dict["pulbos_bottle"]
    pulbos_cld  = props_dict["pulbos_cloud"]
    tgt_lasso   = props_dict["target_lasso"]
    tgt_cloud   = props_dict["target_cloud"]
    slingshot_root = bpy.data.objects.get("SOCKET_Slingshot_L")

    # 6 required QA panels: (label, action_name, frame, cam_loc, cam_tgt, mode)
    panels = [
        ("1. Lubid Tug-of-War Heave (f18)",      "AN_C12_Domeng_Lubid_ThrowPull",         18, ( 1.48, -1.78, 0.68), ( 0.00, -0.10, 0.46), "lubid_heave"),
        ("2. Kabayo Hold Mounted (f12)",         "AN_C12_Domeng_Kabayo_HoldLoop",         12, ( 1.62, -1.94, 0.72), ( 0.00, -0.04, 0.54), "kabayo_hold"),
        ("3. Kabayo Charge Gallop (f10)",        "AN_C12_Domeng_Kabayo_ChargeLoop",       10, ( 1.78, -2.04, 0.70), ( 0.00, -0.04, 0.58), "kabayo_charge"),
        ("4. Pulbos Ult Bottle Shake (f18)",     "AN_C12_Domeng_Pulbos_UltShakeCast",     18, ( 1.06, -2.42, 0.88), ( 0.00, -0.04, 0.62), "pulbos_ult"),
        ("5. Target Lubid HookedPull (f10)",     "AN_C12_Domeng_Target_Lubid_HookedPull", 10,
         (WITNESS_LUBID_X + 1.54, -1.72, 0.70), (WITNESS_LUBID_X - 0.02, -0.12, 0.48), "target_lubid"),
        ("6. Target Pulbos Cough (f14)",         "AN_C12_Domeng_Target_Pulbos_Cough",     14,
         (WITNESS_PULBOS_X + 1.08, -2.02, 0.76), (WITNESS_PULBOS_X - 0.02, -0.06, 0.52), "target_pulbos"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="domeng_qa_")
    rendered_arrays = []

    lod_hide = (
        "C12_Domeng_LOD1", "C12_Domeng_LOD2",
        "SM_WaistRope_C12_Domeng_LOD1", "SM_WaistRope_C12_Domeng_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    )

    for idx, (label, act_name, frame, cam_loc, cam_tgt, mode) in enumerate(panels):
        for p_obj in (horse_arm, lubid_rope, pulbos_bot, pulbos_cld, tgt_lasso, tgt_cloud):
            set_hierarchy_visible(p_obj, False)
        for o in wit1_objs + wit2_objs:
            o.hide_viewport = True
            o.hide_render = True

        is_hero = mode not in ("target_lubid", "target_pulbos")
        set_hierarchy_visible(dom_arm, is_hero)
        if slingshot_root is not None:
            set_hierarchy_visible(slingshot_root, False)
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        if is_hero:
            dom_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and dom_mesh.data.shape_keys and dom_mesh.data.shape_keys.animation_data:
                dom_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "lubid_heave":
                update_hero_lubid_rope(lubid_rope, dom_arm)
                set_hierarchy_visible(lubid_rope, True)
            elif mode == "kabayo_hold":
                horse_arm.location = HORSE_MOUNT_OFFSET.copy()
                horse_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
                bpy.context.view_layer.update()
                set_hierarchy_visible(horse_arm, True)
            elif mode == "kabayo_charge":
                u_f = (frame - 1) / float(24 - 1)
                hz = get_kabayo_charge_horse_z(u_f)
                horse_arm.location = HORSE_MOUNT_OFFSET + Vector((0.0, 0.0, hz))
                horse_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
                bpy.context.view_layer.update()
                set_hierarchy_visible(horse_arm, True)
            elif mode == "pulbos_ult":
                place_pulbos_bottle_and_cloud(pulbos_bot, pulbos_cld, dom_arm)
                set_hierarchy_visible(pulbos_bot, True)
                set_hierarchy_visible(pulbos_cld, True)
        elif mode == "target_lubid":
            for o in wit1_objs:
                o.hide_viewport = False
                o.hide_render = False
            wit1_arm.animation_data.action = wit1_act
            sk_w = bpy.data.actions.get("SK__TMP_WIT_LUBID_PULL")
            if sk_w and wit1_mesh.data.shape_keys and wit1_mesh.data.shape_keys.animation_data:
                wit1_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            update_target_waist_lasso(tgt_lasso, wit1_arm)
            set_hierarchy_visible(tgt_lasso, True)
        else:
            for o in wit2_objs:
                o.hide_viewport = False
                o.hide_render = False
            wit2_arm.animation_data.action = wit2_act
            sk_w = bpy.data.actions.get("SK__TMP_WIT_PULBOS_COUGH")
            if sk_w and wit2_mesh.data.shape_keys and wit2_mesh.data.shape_keys.animation_data:
                wit2_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            update_target_pulbos_cloud(tgt_cloud, wit2_arm)
            set_hierarchy_visible(tgt_cloud, True)

        aim_cam(cam_loc, cam_tgt)
        p_out = os.path.join(tmp_dir, f"panel_{idx}.png")
        sc.render.filepath = p_out
        bpy.ops.render.render(write_still=True)

        im = bpy.data.images.load(p_out, check_existing=False)
        arr = np.empty(pw * ph * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        panel_img = arr.reshape(ph, pw, 4)
        draw_label_bar(panel_img, label, scale=2)
        rendered_arrays.append(panel_img)

    # Restore Domeng visibility cleanly
    set_hierarchy_visible(dom_arm, True)
    if slingshot_root is not None:
        set_hierarchy_visible(slingshot_root, False)
    for lod_n in lod_hide:
        ob_l = bpy.data.objects.get(lod_n)
        if ob_l:
            ob_l.hide_viewport = True
            ob_l.hide_render = True

    # Stitch 2 rows x 3 columns (1920 x 960)
    cols, rows = 3, 2
    sheet = np.zeros((rows * ph, cols * pw, 4), dtype=np.float32)
    for i, a in enumerate(rendered_arrays):
        rr = rows - 1 - (i // cols)
        cc = i % cols
        sheet[rr * ph:(rr + 1) * ph, cc * pw:(cc + 1) * pw] = a

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im_s = bpy.data.images.new("Domeng_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    if os.path.abspath(out_png) != os.path.abspath(QA_LOCAL_PNG):
        os.makedirs(os.path.dirname(QA_LOCAL_PNG), exist_ok=True)
        shutil.copy2(out_png, QA_LOCAL_PNG)
    print(f"[QA SHEET] Rendered 2x3 sunlit EEVEE contact sheet -> {out_png} ({cols*pw}x{rows*ph})")

    # Clean up temporary witness objects & actions so C12_Domeng_AllSkills_Animations.blend stays 100% pure Domeng!
    for act_rm in ("_TMP_WIT_LUBID_PULL", "SK__TMP_WIT_LUBID_PULL", "_TMP_WIT_PULBOS_COUGH", "SK__TMP_WIT_PULBOS_COUGH"):
        a = bpy.data.actions.get(act_rm)
        if a:
            bpy.data.actions.remove(a)
    for o in wit1_objs + wit2_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    if col_wit.name in bpy.data.collections:
        bpy.data.collections.remove(col_wit)
    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    return out_png


def pose_playhorse_bones(horse_arm, mode="rest"):
    """
    Pose the REAL 10-bone ARM_InflatableHorse skeleton in Blender QA mirroring Unity's live
    DomengPlayhorseBoneAnim component (NEVER exported back to SK_Prop_InflatableHorse.fbx!):
      - 'rest':        clean neutral bind pose
      - 'charge_air':  stretched airborne gallop leap (belly_core stretched, front legs tucked forward,
                       hind legs kicked back, floppy ears swept back, head forward, happy tail wag!)
      - 'slam_squish': pneumatic vinyl front-compression squish on impact (belly_core squished flat & wide,
                       head nose-boop upturned recoil, dramatic outward ear flop, braced splayed hooves!)
    """
    for pb in horse_arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.location = Vector((0.0, 0.0, 0.0))
        pb.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
        pb.scale = Vector((1.0, 1.0, 1.0))
    bpy.context.view_layer.update()
    if mode == "rest":
        return

    def rot_b(bname, pitch_x=0.0, roll_y=0.0, yaw_z=0.0):
        pb = horse_arm.pose.bones.get(bname)
        if pb is None:
            return
        q = (Quaternion(Vector((0.0, 0.0, 1.0)), deg(yaw_z))
             @ Quaternion(Vector((0.0, 1.0, 0.0)), deg(roll_y))
             @ Quaternion(Vector((1.0, 0.0, 0.0)), deg(pitch_x)))
        apply_bone_world_delta_rot(horse_arm, pb, q)
        bpy.context.view_layer.update()

    belly = horse_arm.pose.bones.get("belly_core")
    if mode == "charge_air":
        # Airborne gallop leap: pneumatic stretch taller, eager forward pitch, legs tuck/kick, ears sweep back!
        if belly:
            belly.scale = Vector((0.93, 1.11, 1.05))   # local X=width, Y=height(+Z), Z=length(-Y)
            belly.location = Vector((0.0, 0.012, 0.0))
        rot_b("belly_core",  pitch_x=-6.0)
        rot_b("neck_head",   pitch_x=10.0, yaw_z=-4.0)
        rot_b("ear.L",       pitch_x=-28.0, roll_y=16.0)
        rot_b("ear.R",       pitch_x=-26.0, roll_y=-16.0)
        rot_b("tail",        pitch_x=16.0,  yaw_z=22.0)
        rot_b("leg_front.L", pitch_x=-38.0, roll_y=-10.0)
        rot_b("leg_front.R", pitch_x=-34.0, roll_y=10.0)
        rot_b("leg_back.L",  pitch_x=40.0,  roll_y=-8.0)
        rot_b("leg_back.R",  pitch_x=36.0,  roll_y=8.0)
    elif mode == "slam_squish":
        # Dramatic elastic rubber front-compression squish on impact!
        if belly:
            belly.scale = Vector((1.16, 0.80, 0.88))   # squashed shorter & shorter front-back, bulging wide!
            belly.location = Vector((0.0, -0.026, 0.0))
        rot_b("belly_core",  pitch_x=10.0)
        rot_b("neck_head",   pitch_x=-26.0, yaw_z=6.0)
        rot_b("ear.L",       pitch_x=16.0,  roll_y=36.0)
        rot_b("ear.R",       pitch_x=18.0,  roll_y=-36.0)
        rot_b("tail",        pitch_x=-24.0, yaw_z=-26.0)
        rot_b("leg_front.L", pitch_x=-22.0, roll_y=-20.0)
        rot_b("leg_front.R", pitch_x=-22.0, roll_y=20.0)
        rot_b("leg_back.L",  pitch_x=16.0,  roll_y=-16.0)
        rot_b("leg_back.R",  pitch_x=16.0,  roll_y=16.0)
    bpy.context.view_layer.update()


def render_v2_showcase_sheet(out_png):
    """
    Render crisp 2x3 sunlit EEVEE V2 Verification Contact Sheet (1920x960) showcasing ALL V2 upgrades:
      1. Hilahang Lubid 35+ deg Tug Heave + Dynamic Catenary Whip & Fluttering Crimson Cloth
      2. Real 10-Bone Playhorse Airborne Gallop Stretch (Kabayo_ChargeLoop f10)
      3. Real 10-Bone Playhorse Slam Vinyl Squish + Silky KabayoSlamBurst (Kabayo_SlamImpact f4)
      4. Pulbos Overhead Shake + Real SM_Prop_DomengPulbosBottle & Blue-Cap Nozzle Spray Cone
      5. Lush 26-Lobe 8m Pulbos Powder Puff Dome (SM_FX_Domeng_PulbosCloudLobe + Perimeter + Domeng!)
      6. Upgraded Target Pulbos Cough (C05_Oriang) in Billowing Talcum Cloud
    """
    bpy.ops.wm.open_mainfile(filepath=OUT_BLEND)
    dom_arm    = bpy.data.objects["C12_Domeng_Armature"]
    dom_mesh   = bpy.data.objects["C12_Domeng_LOD0"]
    horse_arm  = bpy.data.objects["ARM_InflatableHorse"]
    lubid_rope = bpy.data.objects["SM_Prop_Lubid_TugRope"]
    pulbos_cld = bpy.data.objects["SM_Prop_Pulbos_Cloud"]
    tgt_cloud  = bpy.data.objects["SM_Prop_Target_Pulbos_Cloud"]

    col_stage = get_or_create_collection("COL_Stage_Lighting")
    col_v2    = get_or_create_collection("COL_V2_QA_Temp")
    col_wit   = get_or_create_collection("COL_Witness_Temp")

    # Append actual production props/VFX from C12_Domeng_Props_VFX_Master.blend
    vfx_blend = os.path.join(CHARS_ROOT, "C12_Domeng", "C12_Domeng_Props_VFX_Master.blend")
    want_vfx = {
        "SM_Prop_DomengPulbosBottle",
        "SM_FX_Domeng_KabayoSlamBurst",
        "SM_FX_Domeng_PulbosCloudLobe",
        "SM_FX_Domeng_PulbosPerimeter",
    }
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(vfx_blend, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n in want_vfx]
    vfx_objs = {o.name: o for o in bpy.data.objects if o not in before}
    for o in vfx_objs.values():
        link_exclusively(o, col_v2)
        o.hide_viewport = True
        o.hide_render = True

    # Build lush 26-lobe 8m Pulbos Cloud Dome assembly at X = -14.0 (isolated showcase pad!)
    dome_cx = -14.0
    dome_objs = []
    perim_src = vfx_objs.get("SM_FX_Domeng_PulbosPerimeter")
    lobe_src  = vfx_objs.get("SM_FX_Domeng_PulbosCloudLobe")
    if perim_src is not None:
        perim_src.location = Vector((dome_cx, 0.0, 0.015))
        perim_src.scale = Vector((4.0, 4.0, 1.0))
        dome_objs.append(perim_src)
    if lobe_src is not None:
        lobe_me = lobe_src.data
        # Ring outer 12, mid 8, crown 6 (skip 2 front-most outer lobes slightly so Domeng inside reads clearly!)
        specs = []
        for i in range(12):
            ang = (i / 12.0) * 2.0 * math.pi
            # Leave gentle hero window facing front-right camera so Domeng & perimeter ring stay readable!
            if -1.45 < math.atan2(math.sin(ang), math.cos(ang)) < -0.35:
                continue
            lr = 6.05 + (i % 2) * 0.30
            ly = 1.15 + (i % 3) * 0.34
            xz = 2.32 + (i % 3) * 0.16
            yy = 1.88 + (i % 2) * 0.22
            specs.append(((math.cos(ang) * lr, math.sin(ang) * lr, ly), (xz, xz, yy), i * 37.0))
        for i in range(8):
            ang = (i / 8.0) * 2.0 * math.pi + 0.32
            if -1.40 < math.atan2(math.sin(ang), math.cos(ang)) < -0.40:
                continue
            lr = 3.45 + (i % 2) * 0.32
            ly = 1.42 + (i % 2) * 0.38
            xz = 2.52 + (i % 2) * 0.24
            yy = 2.00 + (i % 2) * 0.24
            specs.append(((math.cos(ang) * lr, math.sin(ang) * lr, ly), (xz, xz, yy), i * 53.0))
        for i in range(6):
            if i == 0:
                specs.append(((0.0, 0.0, 3.55), (2.95, 2.95, 2.05), 0.0))
            else:
                ang = ((i - 1) / 5.0) * 2.0 * math.pi + 0.25
                lr = 2.45
                ly = 2.48 + (i % 2) * 0.56
                xz = 2.45 + (i % 2) * 0.25
                yy = 1.76 + (i % 2) * 0.22
                specs.append(((math.cos(ang) * lr, math.sin(ang) * lr, ly), (xz, xz, yy), i * 67.0))
        for li, (pos, sc, yaw) in enumerate(specs):
            ob = bpy.data.objects.new(f"V2_PulbosLobe_{li:02d}", lobe_me)
            link_exclusively(ob, col_v2)
            ob.location = Vector((dome_cx + pos[0], pos[1], pos[2]))
            ob.rotation_euler = Euler((0.0, 0.0, deg(yaw)), 'XYZ')
            ob.scale = Vector(sc)
            ob.hide_viewport = True
            ob.hide_render = True
            dome_objs.append(ob)

    # Append C05_Oriang witness for Panel 6
    wit2_arm, wit2_mesh, wit2_objs = append_witness_kid("C05_Oriang", ORIANG_BLEND, WITNESS_PULBOS_X, col_wit)
    wb2 = sorted(b.name for b in wit2_arm.data.bones)
    wit2_act = bake_canonical_action(wit2_arm, wit2_mesh, "_TMP_V2_PULBOS_COUGH", 32, eval_target_pulbos_cough, wb2)
    wit2_arm.animation_data.action = wit2_act

    cam_data = bpy.data.cameras.new("CAM_Domeng_V2_QA")
    cam_data.lens = 48.0
    cam_obj = bpy.data.objects.new("CAM_Domeng_V2_QA", cam_data)
    link_exclusively(cam_obj, col_stage)

    sc = bpy.context.scene
    sc.camera = cam_obj
    pw, ph = 640, 480
    sc.render.resolution_x = pw
    sc.render.resolution_y = ph
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    if hasattr(sc.render.image_settings, "media_type"):
        sc.render.image_settings.media_type = 'IMAGE'
    sc.eevee.taa_render_samples = 24

    def aim_cam(loc, target, lens=48.0):
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        d = Vector(target) - cam_obj.location
        cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    slingshot_root = bpy.data.objects.get("SOCKET_Slingshot_L")
    lod_hide = (
        "C12_Domeng_LOD1", "C12_Domeng_LOD2",
        "SM_WaistRope_C12_Domeng_LOD1", "SM_WaistRope_C12_Domeng_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    )

    real_bottle = vfx_objs.get("SM_Prop_DomengPulbosBottle")
    slam_burst  = vfx_objs.get("SM_FX_Domeng_KabayoSlamBurst")

    panels = [
        ("1. V2 Lubid 35D Heave + Catenary",   "AN_C12_Domeng_Lubid_ThrowPull",     18, ( 1.48, -1.78, 0.68), ( 0.00, -0.10, 0.46), 50.0, "v2_lubid"),
        ("2. V2 10-Bone Horse Gallop Stretch", "AN_C12_Domeng_Kabayo_ChargeLoop",   10, ( 1.72, -1.96, 0.68), ( 0.00, -0.05, 0.56), 50.0, "v2_horse_air"),
        ("3. V2 10-Bone Horse Slam Squish",    "AN_C12_Domeng_Kabayo_SlamImpact",    4, ( 2.25, -2.55, 1.05), ( 0.00, -0.05, 0.42), 46.0, "v2_horse_slam"),
        ("4. V2 Pulbos Cap Nozzle Spray Cone", "AN_C12_Domeng_Pulbos_UltShakeCast", 18, ( 1.08, -2.35, 0.88), ( 0.00, -0.04, 0.64), 50.0, "v2_pulbos_spray"),
        ("5. V2 Lush 8M 26-Lobe Pulbos Dome",  "AN_C12_Domeng_Pulbos_UltShakeCast", 26, (dome_cx + 6.8, -14.8, 5.4), (dome_cx, -0.5, 1.55), 34.0, "v2_pulbos_dome"),
        ("6. V2 Target Pulbos Cough (Oriang)", "AN_C12_Domeng_Target_Pulbos_Cough", 14, (WITNESS_PULBOS_X + 1.06, -2.02, 0.76), (WITNESS_PULBOS_X - 0.02, -0.06, 0.52), 50.0, "v2_target_cough"),
    ]

    tmp_dir = tempfile.mkdtemp(prefix="domeng_v2_qa_")
    rendered_arrays = []

    for idx, (label, act_name, frame, cam_loc, cam_tgt, lens, mode) in enumerate(panels):
        # Hide everything first
        for o_name in ("ARM_InflatableHorse", "SM_Prop_Lubid_TugRope", "PROP_Pulbos_Bottle_Root",
                       "SM_Prop_Pulbos_Cloud", "SM_Prop_Target_Lubid_Lasso", "SM_Prop_Target_Pulbos_Cloud"):
            ob = bpy.data.objects.get(o_name)
            if ob:
                set_hierarchy_visible(ob, False)
        for o in vfx_objs.values():
            set_hierarchy_visible(o, False)
        for o in dome_objs:
            set_hierarchy_visible(o, False)
        for o in wit2_objs:
            o.hide_viewport = True
            o.hide_render = True

        dom_arm.location = Vector((dome_cx + 1.0, -3.4, 0.0)) if mode == "v2_pulbos_dome" else Vector((0.0, 0.0, 0.0))
        is_hero = mode != "v2_target_cough"
        set_hierarchy_visible(dom_arm, is_hero)
        if slingshot_root is not None:
            set_hierarchy_visible(slingshot_root, False)
        for lod_n in lod_hide:
            ob_l = bpy.data.objects.get(lod_n)
            if ob_l:
                ob_l.hide_viewport = True
                ob_l.hide_render = True

        pose_playhorse_bones(horse_arm, "rest")

        if is_hero:
            dom_arm.animation_data.action = bpy.data.actions[act_name]
            sk_act = bpy.data.actions.get(f"SK_{act_name}")
            if sk_act and dom_mesh.data.shape_keys and dom_mesh.data.shape_keys.animation_data:
                dom_mesh.data.shape_keys.animation_data.action = sk_act
            sc.frame_set(frame)
            bpy.context.view_layer.update()

            if mode == "v2_lubid":
                update_hero_lubid_rope(lubid_rope, dom_arm)
                set_hierarchy_visible(lubid_rope, True)
            elif mode == "v2_horse_air":
                u_f = (frame - 1) / float(24 - 1)
                hz = get_kabayo_charge_horse_z(u_f)
                horse_arm.location = HORSE_MOUNT_OFFSET + Vector((0.0, 0.0, hz))
                horse_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
                pose_playhorse_bones(horse_arm, "charge_air")
                set_hierarchy_visible(horse_arm, True)
            elif mode == "v2_horse_slam":
                horse_arm.location = HORSE_MOUNT_OFFSET.copy()
                horse_arm.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
                pose_playhorse_bones(horse_arm, "slam_squish")
                set_hierarchy_visible(horse_arm, True)
                if slam_burst is not None:
                    slam_burst.location = Vector((0.0, -0.10, 0.0))
                    slam_burst.scale = Vector((0.78, 0.78, 0.78))
                    set_hierarchy_visible(slam_burst, True)
            elif mode == "v2_pulbos_spray":
                # Seat REAL SM_Prop_DomengPulbosBottle (grounded at Z=0, cap at Z=0.265m) cleanly between hands!
                pl = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_l"].head,
                              dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_l"].head, 0.55)
                pr = lerp_vec(dom_arm.matrix_world @ dom_arm.pose.bones["hand_r"].head,
                              dom_arm.matrix_world @ dom_arm.pose.bones["middle_02_r"].head, 0.55)
                mid = lerp_vec(pl, pr, 0.5)
                cap_dir = Vector((-0.68, -0.34, -0.65)).normalized()
                x_ax = cap_dir.cross(Vector((0.0, 1.0, 0.0))).normalized()
                y_ax = cap_dir.cross(x_ax).normalized()
                rot_m = Matrix((x_ax, y_ax, cap_dir)).transposed()
                if real_bottle is not None:
                    bot_center = mid + Vector((0.0, -0.008, 0.068))
                    real_bottle.location = bot_center - cap_dir * 0.132
                    real_bottle.rotation_euler = rot_m.to_euler('XYZ')
                    real_bottle.scale = Vector((1.0, 1.0, 1.0))
                    set_hierarchy_visible(real_bottle, True)
                # Build directional nozzle spray cone cascading directly from blue scalloped cap!
                cap_tip = mid + Vector((0.0, -0.008, 0.068)) + cap_dir * 0.145
                bm = bmesh.new()
                for step_i, (dist_m, rad_m) in enumerate([(0.05, 0.030), (0.14, 0.052), (0.26, 0.078), (0.42, 0.105), (0.60, 0.132)]):
                    spread_off = Vector((-0.03 * step_i, -0.02 * step_i, -0.022 * step_i))
                    _add_cloud_cluster(bm, cap_tip + cap_dir * dist_m + spread_off, rad_m,
                                       mat_core=0 if step_i < 2 else 1, mat_mist=1, stretch=(1.25, 1.05, 0.90))
                # Surrounding airy billows framing Domeng cleanly
                _add_cloud_cluster(bm, Vector(( 0.38, -0.10, 0.86)), 0.058, mat_core=1, mat_mist=1, stretch=(1.2, 1.0, 0.9))
                _add_cloud_cluster(bm, Vector((-0.44, -0.12, 0.52)), 0.072, mat_core=1, mat_mist=1, stretch=(1.2, 1.1, 0.9))
                _add_cloud_cluster(bm, Vector(( 0.36, -0.12, 0.38)), 0.062, mat_core=1, mat_mist=1, stretch=(1.3, 1.0, 0.85))
                _add_cloud_cluster(bm, Vector((-0.36, -0.16, 0.14)), 0.082, mat_core=1, mat_mist=1, stretch=(1.5, 1.2, 0.55))
                _add_cloud_cluster(bm, Vector(( 0.34, -0.14, 0.12)), 0.072, mat_core=1, mat_mist=1, stretch=(1.5, 1.2, 0.55))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                bm.to_mesh(pulbos_cld.data)
                bm.free()
                pulbos_cld.data.update()
                set_hierarchy_visible(pulbos_cld, True)
            elif mode == "v2_pulbos_dome":
                for o in dome_objs:
                    set_hierarchy_visible(o, True)
                if real_bottle is not None:
                    pl = dom_arm.matrix_world @ dom_arm.pose.bones["hand_l"].head
                    pr = dom_arm.matrix_world @ dom_arm.pose.bones["hand_r"].head
                    real_bottle.location = lerp_vec(pl, pr, 0.5) - Vector((0.0, 0.0, 0.11))
                    real_bottle.rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
                    real_bottle.scale = Vector((1.0, 1.0, 1.0))
                    set_hierarchy_visible(real_bottle, True)
        else:
            for o in wit2_objs:
                o.hide_viewport = False
                o.hide_render = False
            wit2_arm.animation_data.action = wit2_act
            sk_w = bpy.data.actions.get("SK__TMP_V2_PULBOS_COUGH")
            if sk_w and wit2_mesh.data.shape_keys and wit2_mesh.data.shape_keys.animation_data:
                wit2_mesh.data.shape_keys.animation_data.action = sk_w
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            update_target_pulbos_cloud(tgt_cloud, wit2_arm)
            set_hierarchy_visible(tgt_cloud, True)

        aim_cam(cam_loc, cam_tgt, lens=lens)
        p_out = os.path.join(tmp_dir, f"v2_panel_{idx}.png")
        sc.render.filepath = p_out
        bpy.ops.render.render(write_still=True)

        im = bpy.data.images.load(p_out, check_existing=False)
        arr = np.empty(pw * ph * 4, dtype=np.float32)
        im.pixels.foreach_get(arr)
        bpy.data.images.remove(im)
        panel_img = arr.reshape(ph, pw, 4)
        draw_label_bar(panel_img, label, scale=2)
        rendered_arrays.append(panel_img)

    cols, rows = 3, 2
    sheet = np.zeros((rows * ph, cols * pw, 4), dtype=np.float32)
    for i, a in enumerate(rendered_arrays):
        rr = rows - 1 - (i // cols)
        cc = i % cols
        sheet[rr * ph:(rr + 1) * ph, cc * pw:(cc + 1) * pw] = a

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    im_s = bpy.data.images.new("Domeng_V2_QA_Sheet", cols * pw, rows * ph, alpha=True)
    im_s.pixels.foreach_set(sheet.ravel())
    im_s.filepath_raw = out_png
    im_s.file_format = 'PNG'
    im_s.save()
    bpy.data.images.remove(im_s)
    print(f"[V2 QA SHEET] Rendered 2x3 sunlit EEVEE showcase -> {out_png} ({cols*pw}x{rows*ph})")
    return out_png


def cross_check_shared_target_rigs():
    """Verify ALL 3 shared target clips across ALL 6 required rigs + witness C09_Manoy (7 rigs total!)."""
    print("\n--- Cross-Checking ALL 3 Shared Target Clips Across 7 Youngstar Rigs ---")
    test_rigs = [
        ("C04_Jopay",  JOPAY_BLEND),   # Shortest legs & arms (84 bones)
        ("C05_Oriang", ORIANG_BLEND),  # Tallest legs + 25-bone 3-seg skirt + hip bag (109 bones, QA Panel 6 witness!)
        ("C07_Kikay",  KIKAY_BLEND),   # 98-bone 2-seg pleated skirt + tallest shoulders
        ("C10_Tere",   TERE_BLEND),    # 102-bone long hair (21 hair bones) + pouch
        ("C11_Pamela", PAMELA_BLEND),  # 91-bone twin 4-seg pigtails + pouch
        ("C12_Domeng", DOMENG_BLEND),  # 81 canonical bones (sturdy gentle giant!)
        ("C09_Manoy",  MANOY_BLEND),   # 81 canonical bones (QA Panel 5 witness!)
    ]
    reports = {}
    for kid, blend_path in test_rigs:
        bpy.ops.wm.open_mainfile(filepath=blend_path)
        arm = bpy.data.objects[f"{kid}_Armature"]
        mesh = bpy.data.objects[f"{kid}_LOD0"]
        bones = sorted(b.name for b in arm.data.bones)
        reports[kid] = {}
        print(f"  >> Portability Rig: {kid} ({len(bones)} bones)")
        for t_name, t_frames, t_fn, t_loop, t_grounded in TARGET_CLIPS:
            tmp = f"_QA_{kid}_{t_name}"
            bake_canonical_action(arm, mesh, tmp, t_frames, t_fn, bones)
            reports[kid][t_name] = audit_action(arm, mesh, tmp, t_frames, t_loop, t_grounded, bones, t_fn)
    return reports


def build_all_domeng_props(col_props):
    # Real inflatable playhorse appended directly from inflatable_playhorse.blend!
    horse_arm, horse_mesh = append_real_inflatable_horse(col_props)

    # Thick golden-hemp Filipino abaca rope & red Hilahang Lubid ribbon materials
    mat_abaca = make_principled_mat("MAT_Lubid_AbacaRope", (0.58, 0.42, 0.20), roughness=0.88)
    mat_flag  = make_principled_mat("MAT_Lubid_RedRibbon", (0.90, 0.14, 0.14), roughness=0.55)

    # Soft billowing white talcum baby-powder cloud materials (warm-white airy powder!)
    mat_pow_core = make_principled_mat("MAT_Pulbos_CloudCore", (0.99, 0.99, 1.00), roughness=0.95, emission_color=(0.96, 0.98, 1.00), emission_strength=0.22, alpha=0.72)
    mat_pow_mist = make_principled_mat("MAT_Pulbos_CloudMist", (0.96, 0.98, 1.00), roughness=0.98, emission_color=(0.92, 0.96, 1.00), emission_strength=0.14, alpha=0.38)

    return {
        "horse_arm":     horse_arm,
        "horse_mesh":    horse_mesh,
        "lubid_rope":    build_dynamic_mesh_prop("SM_Prop_Lubid_TugRope", col_props, [mat_abaca, mat_flag]),
        "pulbos_bottle": build_giant_pulbos_bottle(col_props),
        "pulbos_cloud":  build_dynamic_mesh_prop("SM_Prop_Pulbos_Cloud", col_props, [mat_pow_core, mat_pow_mist]),
        "target_lasso":  build_dynamic_mesh_prop("SM_Prop_Target_Lubid_Lasso", col_props, [mat_abaca, mat_flag]),
        "target_cloud":  build_dynamic_mesh_prop("SM_Prop_Target_Pulbos_Cloud", col_props, [mat_pow_core, mat_pow_mist]),
    }


def run(render_qa=True, out_qa_png=QA_BRAIN_PNG):
    print("\n=================================================================================")
    print("  C12_DOMENG (CONTROLLER — HILAHANG LUBID / KABAYO-KABAYUHAN / PULBOS) 12-CLIP SUITE")
    print("=================================================================================")

    # 1. Cross-check ALL 3 shared target clips across 7 Youngstar rigs FIRST
    portability_reports = cross_check_shared_target_rigs()

    # 2. Open C12_Domeng.blend cleanly
    bpy.ops.wm.open_mainfile(filepath=DOMENG_BLEND)
    bpy.context.scene.render.fps = FPS
    bpy.context.scene.render.fps_base = 1.0

    dom_arm  = bpy.data.objects["C12_Domeng_Armature"]
    dom_mesh = bpy.data.objects["C12_Domeng_LOD0"]
    dom_bones = sorted(b.name for b in dom_arm.data.bones)
    print(f"\n[RIG] C12_Domeng_Armature loaded: {len(dom_bones)} canonical bones (height 0.984 m)")
    assert len(dom_bones) == 81, f"Expected 81 bones on C12_Domeng_Armature, got {len(dom_bones)}"

    # Hide LOD1/LOD2 + slingshot copies from showcase viewport clutter
    for lod_name in (
        "C12_Domeng_LOD1", "C12_Domeng_LOD2",
        "SM_WaistRope_C12_Domeng_LOD1", "SM_WaistRope_C12_Domeng_LOD2",
        "SM_Prop_AmmoPouch_LOD1", "SM_Prop_AmmoPouch_LOD2",
        "SM_Prop_Slingshot_LOD0", "SM_Prop_Slingshot_LOD1", "SM_Prop_Slingshot_LOD2",
    ):
        ob = bpy.data.objects.get(lod_name)
        if ob:
            ob.hide_viewport = True
            ob.hide_render = True
    ss_root = bpy.data.objects.get("SOCKET_Slingshot_L")
    if ss_root is not None:
        set_hierarchy_visible(ss_root, False)

    col_props = get_or_create_collection("COL_Props_Domeng")
    props_dict = build_all_domeng_props(col_props)
    setup_studio_stage_and_lighting()

    # 3. Bake & audit all 9 Domeng Hero Clips + 3 Shared Target Clips onto C12_Domeng_Armature (81 bones!)
    print("\n--- Baking & Auditing 9 C12_Domeng Hero Clips + 3 Shared Target Clips (81 bones) ---")
    qa_reports = []
    for name, n_frames, fn, is_loop, grounded in DOMENG_CLIPS + TARGET_CLIPS:
        bake_canonical_action(dom_arm, dom_mesh, name, n_frames, fn, dom_bones)
        qa_reports.append(audit_action(dom_arm, dom_mesh, name, n_frames, is_loop, grounded, dom_bones, fn))

    # 4. Programmatic 3D BVH Clearance Audit against REAL SK_Prop_InflatableHorse_LOD0 mesh!
    print("\n--- Real Playhorse BVH Clearance Audit (SK_Prop_InflatableHorse_LOD0 at offset (0.0, -0.056, 0.0)) ---")
    horse_bvh_reports = {
        "AN_C12_Domeng_Kabayo_HoldLoop": audit_horse_clearance(
            dom_arm, dom_mesh, props_dict["horse_arm"], props_dict["horse_mesh"],
            "AN_C12_Domeng_Kabayo_HoldLoop", 48, is_charge=False
        ),
        "AN_C12_Domeng_Kabayo_ChargeLoop": audit_horse_clearance(
            dom_arm, dom_mesh, props_dict["horse_arm"], props_dict["horse_mesh"],
            "AN_C12_Domeng_Kabayo_ChargeLoop", 24, is_charge=True
        ),
    }

    # 5. Render 2x3 sunlit EEVEE QA contact sheet
    qa_png = None
    if render_qa:
        qa_png = render_qa_contact_sheet(dom_arm, dom_mesh, props_dict, out_png=out_qa_png)

    # 6. Leave saved showcase blend cleanly posed at Kabayo_HoldLoop frame 12 astride the REAL green playhorse!
    dom_arm.animation_data.action = bpy.data.actions["AN_C12_Domeng_Kabayo_HoldLoop"]
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 48
    bpy.context.scene.frame_set(12)
    bpy.context.view_layer.update()

    for k, p_obj in props_dict.items():
        if k != "horse_mesh":
            set_hierarchy_visible(p_obj, False)
    props_dict["horse_arm"].location = HORSE_MOUNT_OFFSET.copy()
    props_dict["horse_arm"].rotation_euler = Euler((0.0, 0.0, 0.0), 'XYZ')
    set_hierarchy_visible(props_dict["horse_arm"], True)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print(f"\n[SUCCESS] Saved {OUT_BLEND} with ALL 12 clips (0 .scale fcurves, REAL playhorse BVH & ALL QA PASSED)!")
    return {
        "blend": OUT_BLEND,
        "qa_png": qa_png,
        "clips": len(qa_reports),
        "qa": qa_reports,
        "horse_bvh": horse_bvh_reports,
        "portability": portability_reports,
    }


def render_from_saved_blend(blend_path=OUT_BLEND, out_qa_png=QA_BRAIN_PNG):
    """Open already-baked C12_Domeng_AllSkills_Animations.blend and render only the 2x3 sunlit EEVEE QA sheet."""
    bpy.ops.wm.open_mainfile(filepath=blend_path)
    dom_arm  = bpy.data.objects["C12_Domeng_Armature"]
    dom_mesh = bpy.data.objects["C12_Domeng_LOD0"]
    props_dict = {
        "horse_arm":     bpy.data.objects["ARM_InflatableHorse"],
        "horse_mesh":    bpy.data.objects["SK_Prop_InflatableHorse_LOD0"],
        "lubid_rope":    bpy.data.objects["SM_Prop_Lubid_TugRope"],
        "pulbos_bottle": bpy.data.objects["PROP_Pulbos_Bottle_Root"],
        "pulbos_cloud":  bpy.data.objects["SM_Prop_Pulbos_Cloud"],
        "target_lasso":  bpy.data.objects["SM_Prop_Target_Lubid_Lasso"],
        "target_cloud":  bpy.data.objects["SM_Prop_Target_Pulbos_Cloud"],
    }
    return render_qa_contact_sheet(dom_arm, dom_mesh, props_dict, out_png=out_qa_png)


if __name__ == "__main__":
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_qa = QA_BRAIN_PNG
    if "--out-qa" in argv:
        out_qa = argv[argv.index("--out-qa") + 1]
    if "--v2-qa" in argv:
        v2_out = argv[argv.index("--v2-qa") + 1]
        render_v2_showcase_sheet(v2_out)
    elif "--render-only" in argv:
        render_from_saved_blend(OUT_BLEND, out_qa_png=out_qa)
    elif "--bake-only" in argv:
        run(render_qa=False, out_qa_png=out_qa)
    else:
        run(render_qa=True, out_qa_png=out_qa)
